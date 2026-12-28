//go:build windows

package main

import (
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"sync"
	"syscall"
	"time"
	"unsafe"
)

// The page "Whole folder": a ROM of every game in a folder and all folders in it (bulk.go). It shares its tile with the page for
// one ROM, and the radio buttons at the top of both lead from one to the other. Folders dropped on the window or the .exe open it.
//
// Looking for the games, reading them and making the ROMs is done by other threads, so the window stays alive. They write down how
// far they are in a folderWork and tell the window so (wmFolder); only its own thread touches the controls.

const (
	wmClose  = 0x0010
	wmFolder = 0x8001 // WM_APP + 1
)

var (
	ole32 = syscall.NewLazyDLL("ole32.dll")

	postMessage   = user32.NewProc("PostMessageW")
	diskFree      = kernel32.NewProc("GetDiskFreeSpaceExW")
	itemFromName  = shell32.NewProc("SHCreateItemFromParsingName")
	coInitialize  = ole32.NewProc("CoInitializeEx")
	coUninit      = ole32.NewProc("CoUninitialize")
	coCreate      = ole32.NewProc("CoCreateInstance")
	coTaskMemFree = ole32.NewProc("CoTaskMemFree")
)

var (
	folderOn   bool   // the tile "Create ROM" shows this page
	fIn, fOut  string // the folders
	fOutChosen bool   // the user named the second one
	fEmu       string // the Satoru file the games were read for
	fFiles     []bulkFile
	fSeen      []bulkSeen  // what is known of them; nil: not yet
	fResult    string      // what became of the last ROMs, until something else is chosen
	fWork      *folderWork // what the other threads do; nil: nothing
	fClosing   bool        // the window goes when they are done
)

// folderWork: something other threads do for this page
type folderWork struct {
	making bool // ROMs; else the games are looked for and read

	mu        sync.Mutex // for all of this:
	done, all int
	name      string
	stop      bool // the window wants it to end
	over      bool // it has
	posted    bool // the window has been told and has not looked yet
	last      time.Time
	files     []bulkFile
	seen      []bulkSeen
	err       error
	report    bulkReport
}

// tell writes something down with set and tells the window.
func (w *folderWork) tell(set func()) {
	w.mu.Lock()
	set()
	post := !w.posted && (w.over || w.all == 0 || time.Since(w.last) > 40*time.Millisecond) // (it is to be read, too)
	if post {
		w.posted, w.last = true, time.Now()
	}
	w.mu.Unlock()
	if post {
		postMessage.Call(mainWnd, wmFolder, 0, 0)
	}
}

// progress is bulkJob.Progress.
func (w *folderWork) progress(done, all int, name string) bool {
	w.tell(func() { w.done, w.all, w.name = done, all, name })
	w.mu.Lock()
	defer w.mu.Unlock()
	return !w.stop
}

func (w *folderWork) end() {
	w.mu.Lock()
	w.stop = true
	w.mu.Unlock()
}

// making: ROMs are being made. Nothing else can be done in the window then but to stop it.
func making() bool { return fWork != nil && fWork.making }

// showBuild: the page for one ROM or the one for a whole folder.
func showBuild(folder bool) {
	folderOn = folder
	folderModes()
	if folder {
		show(pageFolder)
	} else {
		show(pageBuild)
	}
}

// folderModes: on each of the two pages its own radio button is on.
func folderModes() {
	for key, on := range map[string]bool{"oneOne": true, "oneAll": false, "fOne": false, "fAll": true} {
		setCheck(ctl[key], on)
	}
}

func isFolder(path string) bool {
	st, err := os.Stat(path)
	return err == nil && st.IsDir()
}

// folderTake: a folder with games, chosen or dropped.
func folderTake(path string) {
	fIn = path
	if !fOutChosen {
		fOut = bulkOut(path)
	}
	folderSearch()
}

// folderSearch looks for the games in the folder, then reads them: for how many is there a translation, how much room do they need?
func folderSearch() {
	if fWork != nil {
		fWork.end() // (what it still has to say is not listened to any more)
	}
	fWork, fFiles, fSeen, fResult, fEmu = nil, nil, nil, "", emuPath
	if fIn != "" {
		w := &folderWork{}
		fWork = w
		job := bulkJob{Emu: emuData, In: fIn, Out: fOut, Progress: w.progress}
		go func() {
			files, _, err := bulkScan(job.In, job.Out)
			if err == nil && len(files) == 0 {
				err = errBulkNone
			}
			w.tell(func() { w.files, w.err = files, err })
			var seen []bulkSeen
			if err == nil && folderEmuOK(job.Emu) {
				if s, ok := bulkLook(job, files); ok {
					seen = s
				}
			}
			w.tell(func() { w.seen, w.over = seen, true })
		}()
	}
	folderRefresh()
}

// folderEmuOK: bulk takes this Satoru file.
func folderEmuOK(d []byte) bool { return d != nil && !holdsGame(d) && !holdsTranslation(d) }

// folderTold: wmFolder: the other threads have something new.
func folderTold() {
	w := fWork
	if w == nil {
		return
	}
	w.mu.Lock()
	w.posted = false
	over, files, seen, err, report := w.over, w.files, w.seen, w.err, w.report
	w.mu.Unlock()
	switch {
	case w.making && over:
		fWork = nil
		folderMade(&report)
		return
	case w.making:
	case err != nil:
		in := fIn
		fWork, fIn = nil, ""
		if !fOutChosen {
			fOut = ""
		}
		folderRefresh()
		fail(bulkError(in, err))
		return
	default:
		fFiles = files
		if over {
			fSeen, fWork = seen, nil
		}
	}
	folderRefresh()
}

// folderRefresh: the page shows what is chosen, and how far the work is.
func folderRefresh() {
	if ctl["fGo"] == 0 {
		return
	}
	if fIn != "" && fEmu != emuPath && !making() { // another Satoru file: other translations
		folderSearch()
		return
	}
	b, f, busy := bulkT(), folderT(), making()
	say(ctl["fEmuEdit"], emuPath)
	switch {
	case emuData == nil:
		say(ctl["fEmuNote"], t.emuNone)
	case !folderEmuOK(emuData):
		say(ctl["fEmuNote"], f.pickAgain)
	default:
		say(ctl["fEmuNote"], emuText(t, emuData))
	}
	say(ctl["fInEdit"], fIn)
	say(ctl["fOutEdit"], fOut)
	switch {
	case fIn == "":
		say(ctl["fInNote"], f.noFolder)
	case fFiles == nil:
		say(ctl["fInNote"], f.search)
	default:
		say(ctl["fInNote"], bulkFound(fFiles))
	}
	none := false // no translations for this Satoru file
	if folderEmuOK(emuData) {
		_, _, why := lookup(emuData, bulkProbe)
		none = why == trOtherBuild
	}
	for _, key := range []string{"fEmuBtn", "fInBtn", "fOutBtn", "fOver", "fOne", "fAll"} {
		enable(ctl[key], !busy)
	}
	enable(ctl["fOnly"], !busy && !none)

	roms, translated, there, old, size := len(fFiles), 0, 0, 0, int64(0)
	if fSeen != nil {
		roms, translated, there, old, size = bulkTotal(fSeen, true, folderOnly(), checked(ctl["fOver"]))
	}
	ready := folderEmuOK(emuData) && fFiles != nil
	done, all, name, stopping := 0, 0, "", false
	if w := fWork; w != nil {
		w.mu.Lock()
		done, all, name, stopping = w.done, w.all, w.name, w.stop
		w.mu.Unlock()
	}
	switch {
	case stopping:
		say(ctl["fStatus"], f.stopping)
	case busy && done == 0:
		say(ctl["fStatus"], "")
	case busy:
		say(ctl["fStatus"], fmt.Sprintf(b.progress, done, all, shortPath(name, pathMax)))
	case fResult != "":
		say(ctl["fStatus"], fResult)
	case !ready:
		say(ctl["fStatus"], f.notReady)
	case fSeen == nil:
		say(ctl["fStatus"], fmt.Sprintf(f.reading, done, max(all, len(fFiles))))
	default:
		s := fmt.Sprintf(f.ready, roms, translated, there, roomText(size))
		if n, ok := freeRoom(fOut); ok && n < size {
			s += " " + fmt.Sprintf(f.free, roomText(n))
		}
		if old > 0 {
			s += " " + fmt.Sprintf(f.old, old, b.overwrite)
		} else if none {
			s += " " + b.noBuild
		}
		say(ctl["fStatus"], s)
	}
	if busy {
		say(ctl["fGo"], b.stop)
		enable(ctl["fGo"], !stopping)
	} else {
		s := fmt.Sprintf(b.create, roms)
		if fFiles == nil { // (no number yet)
			s = strings.TrimSuffix(s, " (0)")
		}
		say(ctl["fGo"], s)
		enable(ctl["fGo"], ready && roms > 0)
	}
	invalidateRect.Call(ctl["fBar"], 0, 0)
}

// folderOnly: only games with a translation (without any there is nothing to choose)
func folderOnly() bool {
	on, _, _ := isWindowEnabled.Call(ctl["fOnly"])
	return checked(ctl["fOnly"]) && (on != 0 || making())
}

// say: setText, if it is something new (else the text would flicker)
func say(hwnd uintptr, s string) {
	if windowText(hwnd) != s {
		setText(hwnd, s)
		invalidateRect.Call(hwnd, 0, 1)
	}
}

// folderPart: how much of the work is done, for the bar; false: there is none
func folderPart() (float64, bool) {
	w := fWork
	if w == nil {
		return 0, false
	}
	w.mu.Lock()
	defer w.mu.Unlock()
	return float64(w.done) / float64(max(w.all, 1)), w.all > 0
}

func folderCommand(id int) {
	if making() && id != idFolderGo {
		folderModes() // (the click has changed the radio buttons)
		return
	}
	switch id {
	case idModeOne, idModeFolder:
		showBuild(id == idModeFolder)
		return
	case idFolderIn:
		if p := pickFolder(bulkT().pickIn, fIn); p != "" {
			folderTake(p)
		}
		return
	case idFolderOut:
		if p := pickFolder(bulkT().pickOut, fOut); p != "" {
			fOut, fOutChosen = p, true
			folderSearch() // (it may lie among the games, and hold ROMs already)
			return
		}
	case idFolderOnly, idFolderOver:
		fResult = ""
	case idFolderGo:
		folderGo()
		return
	}
	folderRefresh()
}

// folderGo: the big button: begin, or stop.
func folderGo() {
	if making() {
		fWork.end()
		folderRefresh()
		return
	}
	job := bulkJob{Emu: emuData, In: fIn, Out: fOut, Translate: true, Only: folderOnly(), Overwrite: checked(ctl["fOver"])}
	if fWork != nil {
		fWork.end()
	}
	w := &folderWork{making: true, all: len(fFiles)}
	job.Progress = w.progress
	fWork, fResult = w, ""
	go func() {
		r := bulk(job)
		w.tell(func() { w.report, w.over = r, true })
	}()
	folderRefresh()
}

// folderMade: the ROMs are made, or it was stopped.
func folderMade(r *bulkReport) {
	msg, bad := r.short(), r.Err != nil || r.Disk || r.Write != nil
	result := oneLine(msg)
	if r.Err == nil {
		if path, err := r.save(); err != nil {
			msg += "\n\n" + fmt.Sprintf(t.writeErr, path, err)
		} else {
			msg += "\n\n" + fmt.Sprintf(bulkT().list, path)
		}
		msg += r.note()
	}
	if fClosing {
		destroyWindow.Call(mainWnd)
		return
	}
	folderSearch() // (how many are there now)
	fResult = result
	folderRefresh()
	if bad {
		fail(msg)
	} else {
		info(msg)
	}
}

// folderClose: the window is to be closed. true: not yet, the games that are begun are finished first (a second or so): what is
// written is whole then, and there is a list of it.
func folderClose() bool {
	if !making() {
		return false
	}
	fClosing = true
	fWork.end()
	folderRefresh()
	return true
}

// freeRoom: how much is free where a folder is or will be
func freeRoom(path string) (int64, bool) {
	for !isFolder(path) {
		up := filepath.Dir(path)
		if up == path {
			return 0, false
		}
		path = up
	}
	var free int64
	r, _, _ := diskFree.Call(uintptr(unsafe.Pointer(u16(path))), uintptr(unsafe.Pointer(&free)), 0, 0)
	return free, r != 0
}

// --- the system's dialog for a folder: the one for files (IFileOpenDialog), told to take folders

type guid struct {
	a    uint32
	b, c uint16
	d    [8]byte
}

var (
	clsidOpenDialog = guid{0xDC1C5A9C, 0xE88A, 0x4DDE, [8]byte{0xA5, 0xA1, 0x60, 0xF8, 0x2A, 0x20, 0xAE, 0xF7}}
	iidOpenDialog   = guid{0xD57C7288, 0xD4AD, 0x4768, [8]byte{0xBE, 0x02, 0x9D, 0x96, 0x95, 0x32, 0xD9, 0x60}}
	iidShellItem    = guid{0x43826D1E, 0xE718, 0x42EE, [8]byte{0xBC, 0x55, 0xA1, 0xE2, 0x61, 0xC3, 0x7B, 0xFE}}
)

// comObject: an object of the system's, its functions by their places in its table
type comObject struct{ table *[32]uintptr }

const (
	comRelease                                = 2
	dlgShow, dlgSetOptions, dlgGetOptions     = 3, 9, 10
	dlgSetFolder, dlgSetTitle, dlgGetResult   = 12, 17, 20
	itemGetName                               = 5
	fosNoChangeDir, fosPickFolders, fosOnDisk = 0x8, 0x20, 0x40
	nameFilePath                              = 0x80058000 // SIGDN_FILESYSPATH
)

func (o *comObject) call(n int, args ...uintptr) bool {
	r, _, _ := syscall.SyscallN(o.table[n], append([]uintptr{uintptr(unsafe.Pointer(o))}, args...)...)
	return int32(r) >= 0
}

// pickFolder: a folder the user chooses; start: where the dialog begins (or the nearest folder over it). "": none.
func pickFolder(title, start string) string {
	if r, _, _ := coInitialize.Call(0, 2|4); int32(r) >= 0 { // COINIT_APARTMENTTHREADED | COINIT_DISABLE_OLE1DDE
		defer coUninit.Call()
	}
	var dlg, item, chosen *comObject
	if r, _, _ := coCreate.Call(uintptr(unsafe.Pointer(&clsidOpenDialog)), 0, 1, // CLSCTX_INPROC_SERVER
		uintptr(unsafe.Pointer(&iidOpenDialog)), uintptr(unsafe.Pointer(&dlg))); int32(r) < 0 || dlg == nil {
		return ""
	}
	defer dlg.call(comRelease)
	var options uint32
	dlg.call(dlgGetOptions, uintptr(unsafe.Pointer(&options)))
	dlg.call(dlgSetOptions, uintptr(options|fosPickFolders|fosOnDisk|fosNoChangeDir))
	dlg.call(dlgSetTitle, uintptr(unsafe.Pointer(u16(title))))
	if start == "" {
		start = startDir()
	}
	for start != "" && !isFolder(start) && filepath.Dir(start) != start {
		start = filepath.Dir(start)
	}
	if start != "" {
		itemFromName.Call(uintptr(unsafe.Pointer(u16(start))), 0, uintptr(unsafe.Pointer(&iidShellItem)), uintptr(unsafe.Pointer(&item)))
		if item != nil {
			dlg.call(dlgSetFolder, uintptr(unsafe.Pointer(item)))
			defer item.call(comRelease)
		}
	}
	if !dlg.call(dlgShow, mainWnd) || !dlg.call(dlgGetResult, uintptr(unsafe.Pointer(&chosen))) || chosen == nil {
		return ""
	}
	defer chosen.call(comRelease)
	var name *uint16
	if !chosen.call(itemGetName, nameFilePath, uintptr(unsafe.Pointer(&name))) || name == nil {
		return ""
	}
	defer coTaskMemFree.Call(uintptr(unsafe.Pointer(name)))
	n := 0
	for *(*uint16)(unsafe.Add(unsafe.Pointer(name), 2*n)) != 0 {
		n++
	}
	return syscall.UTF16ToString(unsafe.Slice(name, n))
}
