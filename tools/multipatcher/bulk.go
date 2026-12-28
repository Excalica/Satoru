package main

import (
	"bytes"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"sync"
	"syscall"
)

// Many games at once: every Game Boy ROM in a folder, and in all the folders below it, becomes a ROM of its own under
// another folder, in folders of the same names, translated (translate.go) if there is a translation for it. The window
// and the argument "bulk" use this; nothing in here knows of either.
//
//	files, _, err := bulkScan(in, out)        the games there are, by their names alone
//	seen, _ := bulkLook(job, files)           and what is in them: bulkTotal(seen, ...) for the choices made
//	r := bulk(bulkJob{Emu: emu, In: in, Out: out, Translate: true, Progress: ...})
//	r.short(), r.text(), r.save()             what became of it, in the program's language (bulk_texts.go)
//
// What makes a ROM is makeROM, as for a single game: the files are the same ones.

// bulkFile: a game's path below the folder that is searched, and the path of its ROM below the one for the results
type bulkFile struct{ In, Out string }

type bulkResult int

const (
	bulkNot        bulkResult = iota // it was stopped before this one
	bulkTranslated                   // made, with the translation
	bulkPlain                        // made as always: there is no translation (or none is wanted, or Err: it failed its check)
	bulkLeftOut                      // no translation, and only games with one are wanted (bulkJob.Only)
	bulkThere                        // there is a file of that name: it was left alone
	bulkOld                          // the same, but the ROM would be another now (bulkState)
	bulkFailed                       // not made, Err says why
)

type bulkItem struct {
	bulkFile
	Result bulkResult
	Tempo  *trInfo // bulkTranslated: how much faster it is
	Err    error
}

type bulkJob struct {
	Emu       []byte // the Satoru file
	In, Out   string // the folders. Out may lie in In (it is not searched), and is made if it is not there
	Translate bool   // with the translation where there is one
	Only      bool   // no ROMs of games without a translation
	Overwrite bool   // replace ROMs that are there: only finished Satoru ROMs, never another file
	Workers   int    // so many games at the same time; 0: one for each processor, four at the most

	// Progress is told after every game how many are done (first: 0, all, ""), one call at a time, from other goroutines than
	// the one that called bulk. false: no more games are begun. May be nil.
	Progress func(done, all int, name string) bool
}

type bulkReport struct {
	In, Out string
	Items   []bulkItem // in the order of the folders; those that cannot be read are in here, too (bulkFailed, no Out)
	Stopped bool       // not all were begun: Progress said so, or three ROMs in a row could not be written,
	Disk    bool       // because there is no room left,
	Write   error      // or because of this
	Other   bool       // translations were wanted, but this Satoru file is none they are made for
	Left    []string   // bulkLeft
	Err     error      // why nothing was done at all
	emu     []byte     // the Satoru file, for note
}

// What went wrong with a file of a folder, for bulkItem.why
type (
	bulkReadError  struct{ error }
	bulkWriteError struct{ error }
)

func (e bulkReadError) Unwrap() error  { return e.error }
func (e bulkWriteError) Unwrap() error { return e.error }

var (
	errBulkFolder = errors.New("not a folder")
	errBulkNone   = errors.New("no games in this folder")
	errBulkEmu    = errors.New("not a Satoru file without a game")
	errBulkOther  = errors.New("another file of that name is there")
)

// bulkList: the file with the list, in the folder for the results
const bulkList = "Satoru-Multi-Patcher.txt"

// bulkOut: the folder for the results if the user names none: beside the one that is searched, or in it if that is a whole
// drive. (Never the folder itself: the ROMs would be among the games.)
func bulkOut(in string) string {
	if a, err := filepath.Abs(in); err == nil {
		in = a
	}
	if filepath.Dir(in) == in {
		return filepath.Join(in, "Satoru")
	}
	return in + " (Satoru)"
}

// bulkScan: the games in the folder in and in all below it, by their files' types (gameExts), with the names of their ROMs. Not
// in out, if that is one of them. bad: the folders that cannot be read. err: in itself cannot be, or is no folder.
func bulkScan(in, out string) (files []bulkFile, bad []bulkItem, err error) {
	if r, e := filepath.EvalSymlinks(in); e == nil {
		in = r // (WalkDir does not go into a link)
	}
	if st, e := os.Stat(in); e != nil {
		return nil, nil, bulkReadError{e}
	} else if !st.IsDir() {
		return nil, nil, errBulkFolder
	}
	err = filepath.WalkDir(in, func(path string, d fs.DirEntry, e error) error {
		rel, _ := filepath.Rel(in, path)
		name := filepath.Base(path)
		switch {
		case e != nil && rel == ".":
			return bulkReadError{e}
		case e != nil:
			bad = append(bad, bulkItem{bulkFile{In: rel}, bulkFailed, nil, bulkReadError{e}})
			if d != nil && d.IsDir() {
				return fs.SkipDir
			}
		case d.IsDir():
			if rel != "." && (sameFile(path, out) || name == "System Volume Information" || strings.HasPrefix(name, "$")) {
				return fs.SkipDir // (Windows' own folders, if it is a whole drive)
			}
		case !d.Type().IsRegular() && d.Type()&fs.ModeSymlink == 0:
		case strings.HasPrefix(name, "._"): // what a Mac puts beside a file on a card
		case slices.Contains(gameExts, strings.ToLower(filepath.Ext(name))):
			files = append(files, bulkFile{In: rel})
		}
		return nil
	})
	bulkNames(files)
	return files, bad, err
}

// bulkNames: the ROMs' paths for the games'. Several games of the same name in one folder (Game.gb, Game.gbc) all get their files'
// types into it: Game (GB).gba, Game (GBC).gba. If the first one kept the name alone, a game that is put beside another later would
// take its ROM for its own.
func bulkNames(files []bulkFile) {
	key := strings.ToLower // (Windows takes big and small letters for the same)
	base := func(f bulkFile) string { return strings.TrimSuffix(f.In, filepath.Ext(f.In)) }
	same, taken := map[string]int{}, map[string]bool{}
	for _, f := range files {
		same[key(base(f))]++
	}
	for _, alone := range []bool{true, false} {
		for i, f := range files {
			b := base(f)
			if (same[key(b)] == 1) != alone {
				continue
			}
			out, ext := b+".gba", strings.ToUpper(filepath.Ext(f.In)[1:])
			if !alone {
				out = fmt.Sprintf("%s (%s).gba", b, ext)
			}
			for n := 2; taken[key(out)]; n++ {
				out = fmt.Sprintf("%s (%s %d).gba", b, ext, n)
			}
			taken[key(out)] = true
			files[i].Out = out
		}
	}
}

// bulkSeen: what is known of a game before its ROM is made
type bulkSeen struct {
	bulkFile
	Tempo       *trInfo // there is a translation
	Size        int64   // of its ROM without one. 0: this file is no game, or cannot be read
	There, Ours bool    // there is a file with the ROM's name, and it is a finished Satoru ROM
	Old         bool    // it would be another now (bulkState)
}

// bulkMore: so much longer is a ROM with its translation (1.4 MB on average, 2.2 MB at the most), bulkRoom: and so much room is lost
// at a file's end on a card. Both are only for bulkTotal
const bulkMore, bulkRoom = 3 << 19, 64 << 10

// bulkLook reads the games of a scan, some hundred a second: for how many is there a translation, and how much room do they take?
// Emu, In, Out, Workers and Progress of the job count. false: Progress stopped it.
func bulkLook(j bulkJob, files []bulkFile) (seen []bulkSeen, ok bool) {
	seen = make([]bulkSeen, len(files))
	_, ok = bulkEach(&j, len(files), func(i int) (more bool) {
		more = true
		s := &seen[i]
		s.bulkFile = files[i]
		defer func() { _ = recover() }() // (bulk says what is wrong with it)
		if d, err := bulkRead(filepath.Join(j.In, s.In)); err == nil && isGame(d) {
			if game, info, _ := lookup(j.Emu, d); game != nil {
				s.Tempo, s.Size = info, int64(len(j.Emu)+len(game))
				s.There, s.Ours, s.Old = bulkState(filepath.Join(j.Out, s.Out), j.Emu, game, info != nil)
			}
		}
		return more
	}, func(i int) string { return files[i].In })
	return seen, ok
}

// bulkTotal: how many ROMs will be made with these choices (as in bulkJob), how many of them translated, how many are left as they
// are because there is a file of that name, how many of these are out of date, and how much room the new ones take at the most
// (about: a little more than it will be)
func bulkTotal(seen []bulkSeen, translate, only, overwrite bool) (roms, translated, there, old int, size int64) {
	for _, s := range seen {
		yes := translate && s.Tempo != nil
		switch {
		case s.Size == 0 || only && !yes:
		case s.There && !(overwrite && s.Ours):
			there++
			if s.Old {
				old++
			}
		default:
			roms++
			size += s.Size + bulkRoom
			if yes {
				translated++
				size += bulkMore
			}
		}
	}
	return
}

// bulkEach calls do(i) for every i < n, some at the same time, and tells the job's Progress. It ends early if do or Progress says
// false; how many were done, and whether that was all
func bulkEach(j *bulkJob, n int, do func(i int) bool, name func(i int) string) (done int, all bool) {
	workers := j.Workers
	if workers <= 0 {
		workers = min(runtime.NumCPU(), 4)
	}
	var mu sync.Mutex
	next, stop := 0, j.Progress != nil && !j.Progress(0, n, "")
	var wg sync.WaitGroup
	for w := min(workers, n); w > 0; w-- {
		wg.Add(1)
		go func() {
			defer wg.Done()
			mu.Lock()
			defer mu.Unlock()
			for !stop && next < n {
				i := next
				next++
				mu.Unlock()
				more := do(i)
				mu.Lock()
				done++
				if j.Progress != nil {
					more = j.Progress(done, n, name(i)) && more
				}
				stop = stop || !more
			}
		}()
	}
	wg.Wait()
	return done, done == n
}

// bulk does the job. It returns when all games are done, or when it was stopped and those that were begun are.
func bulk(j bulkJob) bulkReport {
	r := bulkReport{In: j.In, Out: j.Out, emu: j.Emu}
	if !isSatoru(j.Emu) || holdsTranslation(j.Emu) || holdsGame(j.Emu) {
		r.Err = errBulkEmu
		return r
	}
	files, bad, err := bulkScan(j.In, j.Out)
	if err == nil && len(files) == 0 {
		err = errBulkNone
	}
	if err != nil {
		r.Items, r.Err = bad, err
		return r
	}
	if j.Translate {
		_, _, why := lookup(j.Emu, bulkProbe)
		r.Other = why == trOtherBuild
	}
	if r, e := filepath.EvalSymlinks(j.In); e == nil {
		j.In = r
	}
	items := make([]bulkItem, len(files))
	var mu sync.Mutex
	lost := 0 // so many could not be written, one after the other, and not for their names
	_, all := bulkEach(&j, len(files), func(i int) bool {
		it := j.one(files[i])
		items[i] = it
		mu.Lock()
		defer mu.Unlock()
		if it.Result == bulkTranslated || it.Result == bulkPlain {
			lost = 0
		} else if errors.As(it.Err, new(bulkWriteError)) && !bulkErrno(it.Err, syscall.ENAMETOOLONG, 123, 206) {
			if lost++; lost == 3 { // the card is full, write-protected or was taken out: it will be so for the rest
				if r.Disk = bulkErrno(it.Err, syscall.ENOSPC, 39, 112); !r.Disk {
					r.Write = it.Err
				}
			}
		}
		return !r.Disk && r.Write == nil
	}, func(i int) string { return files[i].In })
	r.Stopped = !all
	for i := range items { // (those it did not get to have no name yet)
		items[i].bulkFile = files[i]
	}
	r.Items = append(items, bad...)
	r.Left = bulkLeft(files, j.Out)
	return r
}

// bulkErrno: is this what the system says went wrong? Its number, and those Windows has for it
func bulkErrno(err error, no syscall.Errno, windows ...syscall.Errno) bool {
	var n syscall.Errno
	return errors.As(err, &n) && (n == no || runtime.GOOS == "windows" && slices.Contains(windows, n))
}

// bulkProbe: any game, to ask whether there are translations for a Satoru file at all
var bulkProbe = func() []byte {
	d := make([]byte, 0x8000)
	copy(d[0x104:], logo)
	return d
}()

// one makes a game's ROM.
func (j *bulkJob) one(f bulkFile) (it bulkItem) {
	it.bulkFile = f
	defer func() { // one bad game must not take the others with it
		if e := recover(); e != nil {
			it.Result, it.Err = bulkFailed, fmt.Errorf("%v", e)
		}
	}()
	out := filepath.Join(j.Out, f.Out)
	there, ours := bulkIsThere(out)
	if there && !ours {
		it.Result, it.Err = bulkThere, errBulkOther
		return it
	}
	d, err := bulkRead(filepath.Join(j.In, f.In))
	if err == nil && !isGame(d) {
		err = errNoGame
	}
	if err != nil {
		it.Result, it.Err = bulkFailed, err
		return it
	}
	games, wanted := [][]byte{d}, j.Translate
	if wanted {
		it.Tempo, _ = translation(j.Emu, games)
	}
	if it.Tempo == nil && j.Only {
		if _, err := gameImage(d); err != nil {
			it.Result, it.Err = bulkFailed, err
		} else {
			it.Result = bulkLeftOut
		}
		return it
	}
	if there && !j.Overwrite {
		it.Result = bulkThere
		if game, err := gameImage(d); err == nil {
			if _, _, old := bulkState(out, j.Emu, game, it.Tempo != nil); old {
				it.Result = bulkOld
			}
		}
		it.Tempo = nil
		return it
	}
	var names []string
	if n := fileTitle(f.In, d); n != "" { // a cart whose header has no title to show: its file's name
		names = []string{n}
	}
	rom, translated, err := makeROM(j.Emu, games, names, wanted)
	if err == errTranslate && !j.Only { // better without than not at all. The list says so
		it.Err = err
		rom, translated, err = makeROM(j.Emu, games, names, false)
	}
	if err == nil {
		err = bulkWrite(out, rom)
	}
	switch {
	case err != nil:
		it.Result, it.Err = bulkFailed, err
	case translated:
		it.Result = bulkTranslated
	default:
		it.Result = bulkPlain
	}
	if !translated {
		it.Tempo = nil
	}
	return it
}

// bulkIsThere: is there a file (or a folder) of that name, and is it a ROM made with this program?
func bulkIsThere(path string) (there, ours bool) {
	if _, err := os.Lstat(path); err != nil {
		return false, false
	}
	f, err := os.Open(path)
	if err != nil {
		return true, false
	}
	defer f.Close()
	head := make([]byte, 0xC0)
	_, err = io.ReadFull(f, head)
	return true, err == nil && isSatoru(head)
}

// bulkState: bulkIsThere, and would the ROM be another if it were made now, with this Satoru file and from this game (as gameImage
// gives it)? That is so if it does not begin with this file, if another game is in it, if there is a translation now and it has none, or
// if its end is missing (a copy that was broken off).
func bulkState(path string, emu, game []byte, translate bool) (there, ours, old bool) {
	if there, ours = bulkIsThere(path); !ours {
		return there, ours, false
	}
	f, err := os.Open(path)
	if err != nil {
		return true, true, false
	}
	defer f.Close()
	const part = 64 << 10 // (a ROM with another Satoru file is told by the first of them)
	b := make([]byte, part)
	has := false // a translation
	slay := 0    // where the translations are noted (holdsTranslation): the only words of the Satoru file that a finished ROM may have changed
	for at := 0; at < len(emu); at += part {
		want := emu[at:min(at+part, len(emu))]
		if _, err := io.ReadFull(f, b[:len(want)]); err != nil {
			return true, true, true
		}
		if bytes.Equal(b[:len(want)], want) {
			continue
		}
		if slay == 0 {
			if slay = translationNote(emu); slay < 0 {
				return true, true, true
			}
		}
		for i := range want {
			if b[i] != want[i] && (at+i < slay || at+i >= slay+8) {
				return true, true, true
			}
		}
		has = true
	}
	n, _ := io.ReadFull(f, b) // the game, known by its header: at once, or behind the names for Satoru's list, or what a translation leaves free
	at := -1
	if n >= 0x150 {
		at = bytes.Index(b[0x100:n], game[0x100:0x150]) // (not before 0x100: one has it at 0x80, too)
	}
	st, err := f.Stat()
	if at < 0 || err != nil || st.Size() < int64(len(emu)+at+len(game)) {
		return true, true, true
	}
	if has { // (trRoom)
		return true, true, st.Size()%trBlock != 0
	}
	return true, true, translate || at > 0 && !bytes.HasPrefix(b, []byte(namesMagic[:14]))
}

// bulkLeft: finished ROMs from before a second game of their name came: that has another name now (bulkNames), and nothing is made there
func bulkLeft(files []bulkFile, out string) (left []string) {
	key, taken := strings.ToLower, map[string]bool{}
	for _, f := range files {
		taken[key(f.Out)] = true
	}
	for _, f := range files {
		p := strings.TrimSuffix(f.In, filepath.Ext(f.In)) + ".gba"
		if taken[key(p)] {
			continue
		}
		taken[key(p)] = true
		if _, ours := bulkIsThere(filepath.Join(out, p)); ours {
			left = append(left, p)
		}
	}
	return left
}

func bulkRead(path string) ([]byte, error) {
	if st, err := os.Stat(path); err == nil && st.Size() > maxSize {
		return nil, errTooBig
	}
	d, err := os.ReadFile(path)
	if err != nil {
		return nil, bulkReadError{err}
	}
	return d, nil
}

// bulkWrite: the whole file or none: what is stopped in the middle must not look like a finished ROM the next time.
func bulkWrite(path string, d []byte) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return bulkWriteError{err}
	}
	f, err := os.CreateTemp(filepath.Dir(path), "satoru-*.part") // (a short name: the ROM's may be as long as the system takes)
	if err != nil {
		return bulkWriteError{err}
	}
	_, err = f.Write(d)
	f.Chmod(0o644) // (CreateTemp keeps it from others; where there is no such thing it does not matter)
	if e := f.Close(); err == nil {
		err = e
	}
	if err == nil {
		err = os.Rename(f.Name(), path)
	}
	if err != nil {
		os.Remove(f.Name())
		return bulkWriteError{err}
	}
	return nil
}

// count: how many there are with this result
func (r *bulkReport) count(what bulkResult) (n int) {
	for _, i := range r.Items {
		if i.Result == what {
			n++
		}
	}
	return n
}

// save writes the list beside the ROMs. Its path, or why it could not be written.
func (r *bulkReport) save() (string, error) {
	path := filepath.Join(r.Out, bulkList)
	s := "\uFEFF" + strings.ReplaceAll(r.text(), "\n", "\r\n") // (Notepad)
	if err := os.MkdirAll(r.Out, 0o755); err != nil {
		return path, err
	}
	return path, os.WriteFile(path, []byte(s), 0o644)
}
