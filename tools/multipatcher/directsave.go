package main

import "math/bits"

// A save that Satoru for SuperChis and SuperCard writes with SuperFW's Direct-Save (src/directsave.c): 128KB, the 64KB of GBA SRAM and
// behind them room for new data, in sectors of 4KB. New data go there first and then to their places, and the last sector says where that
// is (ds_head). If the GBA is switched off meanwhile, Satoru finishes it at its next start.
const (
	sdSize   = 0x20000
	sdSector = 0x1000
	sdHead   = 31 * sdSector
	sdMagic  = 0x314A5344 // "DSJ1"
)

// finishSD does the same (ds_redo), so that the save shown here is the one the game will have, and Satoru does not put the rest over
// what is changed here. Without such new data, whole and with the right sums, it is the same file. If the file was changed since then
// the new data are not used, but they are gone, too.
func finishSD(file []byte) []byte {
	if len(file) != sdSize || le.Uint32(file[sdHead:]) != sdMagic {
		return file
	}
	head := append([]byte(nil), file[sdHead:sdHead+160]...)
	sum := le.Uint32(head[140:])
	le.PutUint32(head[140:], 0)
	if sum != sdSum(head) {
		return file
	}
	out := append([]byte(nil), file...)
	mask, from, missing, changed := le.Uint32(head[4:]), int(le.Uint32(head[8:])), false, 0
	for i := 0; i < 16; i++ {
		old, fresh, now := le.Uint32(head[12+4*i:]), le.Uint32(head[76+4*i:]), sdSum(file[i*sdSector:(i+1)*sdSector])
		if mask>>i&1 == 0 {
			if fresh != 0 && now != fresh { // (0: not known)
				changed = 2
			}
			continue
		}
		if from < 16 || from > 30 {
			return file
		}
		data := file[from*sdSector : (from+1)*sdSector]
		from++
		if sdSum(data) != fresh {
			return file
		}
		switch {
		case now != fresh: // it is as before, or was being written: one of them
			if old != 0 && now != old {
				changed++
			}
			missing = true
			copy(out[i*sdSector:], data)
		case missing && old != 0 && now != old: // they are written in this order
			changed = 2
		}
	}
	if changed > 1 {
		copy(out, file)
	}
	clear(out[sdHead:])
	return out
}

// sdSum: directsave.s ds_sum
func sdSum(d []byte) uint32 {
	h := uint32(0x9E3779B1)
	for ; len(d) >= 4; d = d[4:] {
		h = (bits.RotateLeft32(h, -15) ^ le.Uint32(d)) * 0x85EBCA77
	}
	return h
}
