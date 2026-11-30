// Patching a ROM: IPS, BPS and UPS patches, told apart by their first bytes, and the two
// checksums of a Game Boy header put right afterwards. Nothing here depends on the system.
package main

import (
	"bytes"
	"errors"
	"hash/crc32"
	"path/filepath"
	"strconv"
	"strings"
)

// Errors of applyPatch; the caller words them for the user.
var (
	errNoPatch      = errors.New("not a patch of a known format")
	errPatchDamaged = errors.New("damaged patch")
	errWrongROM     = errors.New("the patch is for another ROM")
	errApplied      = errors.New("the ROM already has this patch")
	errPatchTooBig  = errors.New("the patched ROM would be too big")
)

// format: a patch format: the bytes a patch of it starts with, its name (short, and as a list
// shows it), and the longest result a patch of it may make by default: what the format can
// address, or the largest medium it is used for, so that a damaged or wrong patch cannot ask for
// all the memory there is.
type format struct {
	magic, name, label string
	limit              int
	apply              func(rom, patch []byte, limit int) ([]byte, error)
}

const mb = 1 << 20

// formats, with the standard limits. APS10 (N64) comes before APS1 (GBA), which it starts with too.
var formats = []format{
	{"PATCH", "IPS", "IPS, EBP", 16*mb + 0xFFFF, applyIPS},                // 24-bit offsets and 16-bit lengths reach no further
	{"BPS1", "BPS", "BPS", 512 * mb, applyBPS},                            // cartridges up to the DS
	{"UPS1", "UPS", "UPS", 512 * mb, applyUPS},                            //
	{"\xD6\xC3\xC4", "xdelta", "xdelta (VCDIFF)", 1024 * mb, applyVCDIFF}, // also disc images
	{"BSDIFF40", "BDF", "BDF (bsdiff)", 1024 * mb, applyBDF},              //
	{"APS10", "APS", "APS (N64)", 256 * mb, applyAPSN64},                  // N64 ROMs, expanded ones too
	{"APS1", "APS", "APS (GBA)", 32 * mb, applyAPSGBA},                    // a GBA cart
	{"NINJA2", "RUP", "RUP", 512 * mb, applyRUP},                          // cartridges
	{"PPF", "PPF", "PPF", 1024 * mb, applyPPF},                            // CD images
	{"PMSR", "Star Rod", "Star Rod (Paper Mario)", 256 * mb, applyPMSR},   // Paper Mario, expanded
}

// The limits in use: the standard ones unless changed. customLimits holds a limit per format
// that was changed (advanced mode in the window), by its place in formats; maxPatchSize, when not
// 0, replaces every format's limit (the argument --max-size).
var (
	customLimits = map[int]int{}
	maxPatchSize int
)

// limitOf: the limit in use for format i.
func limitOf(i int) int {
	limit := formats[i].limit
	if n, ok := customLimits[i]; ok {
		limit = n
	}
	if maxPatchSize != 0 {
		limit = maxPatchSize
	}
	return min(limit, maxPatched)
}

// limitMB: a limit as megabytes, rounded up (the IPS limit is 16 MB and a little).
func limitMB(n int) int { return (n + mb - 1) / mb }

// parseLimit: a limit typed in as whole megabytes, from 1 to what maxPatched allows.
func parseLimit(s string) (int, bool) {
	n, err := strconv.Atoi(strings.TrimSpace(s))
	if err != nil || n < 1 || n > maxPatched/mb {
		return 0, false
	}
	return n * mb, true
}

// setLimits: limits for all formats, in megabytes as typed, in the order of formats. A value that
// is the standard one (as limitMB shows it) leaves the standard limit. It changes nothing and
// returns the place of the first value that is no limit, or -1 when all were taken.
func setLimits(typed []string) int {
	fresh := map[int]int{}
	for i, s := range typed {
		n, ok := parseLimit(s)
		if !ok {
			return i
		}
		if n != limitMB(formats[i].limit)*mb {
			fresh[i] = n
		}
	}
	customLimits = fresh
	return -1
}

// resetLimits: the standard limits again.
func resetLimits() { customLimits = map[int]int{} }

// patchFormat: the format a patch is in, with the limit in use, or nil for anything that is no patch.
func patchFormat(p []byte) *format {
	for i := range formats {
		if bytes.HasPrefix(p, []byte(formats[i].magic)) {
			f := formats[i]
			f.limit = limitOf(i)
			return &f
		}
	}
	return nil
}

// patchKind: the format's name ("IPS", "xdelta", ...), or "" for anything that is no patch.
func patchKind(p []byte) string {
	if f := patchFormat(p); f != nil {
		return f.name
	}
	return ""
}

// applyPatch: rom with the patch applied, as a new slice.
func applyPatch(rom, patch []byte) ([]byte, error) {
	f := patchFormat(patch)
	if f == nil {
		return nil, errNoPatch
	}
	out, err := f.apply(rom, patch, f.limit)
	if err == nil && len(out) > f.limit {
		return nil, errPatchTooBig
	}
	return out, err
}

// applyIPS: "PATCH", then records of a 3-byte offset, a 2-byte length and that many bytes (length
// 0: a 2-byte count and one byte to repeat), then "EOF" and, in some patches, the 3-byte length
// the result is cut to. An EBP patch is an IPS patch with a text in braces after the EOF. An IPS
// patch has no checksums: it applies to any file.
func applyIPS(rom, patch []byte, limit int) ([]byte, error) {
	out := append([]byte(nil), rom...)
	p := patch[5:]
	for {
		if len(p) < 3 {
			return nil, errPatchDamaged
		}
		if string(p[:3]) == "EOF" && (len(p) == 3 || len(p) == 6 || (p[3] == '{' && bytes.HasSuffix(bytes.TrimSpace(p), []byte("}")))) {
			if len(p) == 6 {
				if n := int(p[3])<<16 | int(p[4])<<8 | int(p[5]); n < len(out) {
					out = out[:n]
				}
			}
			return out, nil
		}
		if len(p) < 5 {
			return nil, errPatchDamaged
		}
		off := int(p[0])<<16 | int(p[1])<<8 | int(p[2])
		n := int(p[3])<<8 | int(p[4])
		p = p[5:]
		var data []byte
		if n == 0 {
			if len(p) < 3 {
				return nil, errPatchDamaged
			}
			data = bytes.Repeat(p[2:3], int(p[0])<<8|int(p[1]))
			p = p[3:]
		} else {
			if len(p) < n {
				return nil, errPatchDamaged
			}
			data, p = p[:n], p[n:]
		}
		if end := off + len(data); end > len(out) {
			out = append(out, make([]byte, end-len(out))...)
		}
		copy(out[off:], data)
	}
}

// reader: the body of a BPS or UPS patch, with their numbers of 7 bits a byte.
type reader struct {
	d   []byte
	bad bool
}

func (r *reader) byte() byte {
	if len(r.d) == 0 {
		r.bad = true
		return 0x80 // ends a number
	}
	b := r.d[0]
	r.d = r.d[1:]
	return b
}

func (r *reader) number() int {
	n, shift := 0, 1
	for {
		b := r.byte()
		n += int(b&0x7F) * shift
		if b&0x80 != 0 || r.bad {
			return n
		}
		shift <<= 7
		n += shift
		if shift > 1<<40 {
			r.bad = true
			return 0
		}
	}
}

func le32(d []byte) uint32 {
	return uint32(d[0]) | uint32(d[1])<<8 | uint32(d[2])<<16 | uint32(d[3])<<24
}

// footer: the three checksums that end a BPS or UPS patch (source, target, the patch itself), and
// whether the patch is whole.
func footer(patch []byte) (src, dst uint32, ok bool) {
	if len(patch) < 4+12 {
		return 0, 0, false
	}
	f := patch[len(patch)-12:]
	return le32(f), le32(f[4:]), crc32.ChecksumIEEE(patch[:len(patch)-4]) == le32(f[8:])
}

// applyBPS: "BPS1", the source's and the target's size, a text, then actions that copy from the
// source, the patch or the target written so far.
func applyBPS(rom, patch []byte, limit int) ([]byte, error) {
	srcSum, dstSum, ok := footer(patch)
	if !ok {
		return nil, errPatchDamaged
	}
	r := &reader{d: patch[4 : len(patch)-12]}
	srcSize, dstSize := r.number(), r.number()
	meta := r.number()
	if r.bad || meta > len(r.d) {
		return nil, errPatchDamaged
	}
	r.d = r.d[meta:]
	if dstSize > limit {
		return nil, errPatchTooBig
	}
	if srcSize != len(rom) || crc32.ChecksumIEEE(rom) != srcSum {
		if dstSize == len(rom) && crc32.ChecksumIEEE(rom) == dstSum {
			return nil, errApplied
		}
		return nil, errWrongROM
	}
	out := make([]byte, 0, dstSize)
	srcAt, dstAt := 0, 0
	for len(r.d) > 0 {
		n := r.number()
		action, length := n&3, n>>2+1
		if r.bad || len(out)+length > dstSize {
			return nil, errPatchDamaged
		}
		switch action {
		case 0: // the source at the same place
			if len(out)+length > len(rom) {
				return nil, errPatchDamaged
			}
			out = append(out, rom[len(out):len(out)+length]...)
		case 1: // bytes of the patch
			if length > len(r.d) {
				return nil, errPatchDamaged
			}
			out = append(out, r.d[:length]...)
			r.d = r.d[length:]
		default: // the source or the target from a place that moves
			n := r.number()
			by := n >> 1
			if n&1 != 0 {
				by = -by
			}
			if action == 2 {
				srcAt += by
				if r.bad || srcAt < 0 || srcAt+length > len(rom) {
					return nil, errPatchDamaged
				}
				out = append(out, rom[srcAt:srcAt+length]...)
				srcAt += length
			} else {
				dstAt += by
				if r.bad || dstAt < 0 || dstAt >= len(out) {
					return nil, errPatchDamaged
				}
				for ; length > 0; length-- { // may run into what it writes
					out = append(out, out[dstAt])
					dstAt++
				}
			}
		}
	}
	if len(out) != dstSize || crc32.ChecksumIEEE(out) != dstSum {
		return nil, errPatchDamaged
	}
	return out, nil
}

// applyUPS: "UPS1", the two sizes, then runs: how far to skip, and bytes to XOR with the source up
// to a 0. The same patch would turn the target back into the source; here it only goes forward.
func applyUPS(rom, patch []byte, limit int) ([]byte, error) {
	srcSum, dstSum, ok := footer(patch)
	if !ok {
		return nil, errPatchDamaged
	}
	r := &reader{d: patch[4 : len(patch)-12]}
	srcSize, dstSize := r.number(), r.number()
	if r.bad {
		return nil, errPatchDamaged
	}
	if dstSize > limit {
		return nil, errPatchTooBig
	}
	if srcSize != len(rom) || crc32.ChecksumIEEE(rom) != srcSum {
		if dstSize == len(rom) && crc32.ChecksumIEEE(rom) == dstSum {
			return nil, errApplied
		}
		return nil, errWrongROM
	}
	out := make([]byte, dstSize)
	copy(out, rom)
	at := 0
	for len(r.d) > 0 {
		at += r.number()
		for {
			if r.bad {
				return nil, errPatchDamaged
			}
			b := r.byte()
			if at < len(out) {
				out[at] ^= b
			}
			at++
			if b == 0 {
				break
			}
		}
	}
	if r.bad || crc32.ChecksumIEEE(out) != dstSum {
		return nil, errPatchDamaged
	}
	return out, nil
}

// fixHeader puts the header checksum (0x14D: a Game Boy refuses to start without it) and the
// checksum of the whole ROM (0x14E, 0x14F) of a Game Boy ROM right, in place. It reports whether
// either was wrong; anything that is not a Game Boy ROM is left alone.
func fixHeader(rom []byte) bool {
	if !hasLogo(rom, 0x104) || len(rom) < 0x150 {
		return false
	}
	var x byte
	for i := 0x134; i <= 0x14C; i++ {
		x = x - rom[i] - 1
	}
	changed := rom[0x14D] != x
	rom[0x14D] = x
	var sum uint16
	for i, b := range rom {
		if i != 0x14E && i != 0x14F {
			sum += uint16(b)
		}
	}
	hi, lo := byte(sum>>8), byte(sum)
	changed = changed || rom[0x14E] != hi || rom[0x14F] != lo
	rom[0x14E], rom[0x14F] = hi, lo
	return changed
}

// patchResult: what patchROM did besides applying the patches.
type patchResult struct {
	rom         []byte
	copier      bool // a copier's 512-byte header was removed first
	headerFixed bool // the header's checksums were wrong afterwards and were put right
	failedAt    int  // on an error: the patch it was (0 = the first)
}

// patchROM: the ROM with the patches applied one after the other (the second on the result of the
// first, as for a translation of a hack). A Game Boy ROM loses a copier's header first, as patches
// are made for the plain ROM, and with fix gets its header checksums put right at the end.
func patchROM(rom []byte, patches [][]byte, fix bool) (patchResult, error) {
	var res patchResult
	if !hasLogo(rom, 0x104) && hasLogo(rom, 0x304) {
		rom, res.copier = rom[512:], true
	}
	out := append([]byte(nil), rom...)
	for i, p := range patches {
		var err error
		if out, err = applyPatch(out, p); err != nil {
			res.failedAt = i
			return res, err
		}
	}
	if fix {
		res.headerFixed = fixHeader(out)
	}
	res.rom = out
	return res, nil
}

// patchedName: the name the patched ROM gets if the user gives none: the ROM's with " (patched)"
// before the ending, in the ROM's folder.
func patchedName(rom string) string {
	ext := filepath.Ext(rom)
	return strings.TrimSuffix(rom, ext) + " (patched)" + ext
}
