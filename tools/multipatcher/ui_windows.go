//go:build windows

package main

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

// Windows: a window of plain Win32 controls (user32), the system's file dialogs (comdlg32) and
// message boxes, called directly, so the program is one .exe with nothing to install.
const hasDialogs = true

var (
	comdlg32 = syscall.NewLazyDLL("comdlg32.dll")
	user32   = syscall.NewLazyDLL("user32.dll")
	kernel32 = syscall.NewLazyDLL("kernel32.dll")
	gdi32    = syscall.NewLazyDLL("gdi32.dll")
	shell32  = syscall.NewLazyDLL("shell32.dll")
	comctl32 = syscall.NewLazyDLL("comctl32.dll")

	getOpenFileName = comdlg32.NewProc("GetOpenFileNameW")
	getSaveFileName = comdlg32.NewProc("GetSaveFileNameW")
	messageBox      = user32.NewProc("MessageBoxW")
	uiLanguage      = kernel32.NewProc("GetUserDefaultUILanguage")

	registerClass  = user32.NewProc("RegisterClassExW")
	createWindow   = user32.NewProc("CreateWindowExW")
	defWindowProc  = user32.NewProc("DefWindowProcW")
	showWindow     = user32.NewProc("ShowWindow")
	updateWindow   = user32.NewProc("UpdateWindow")
	getMessage     = user32.NewProc("GetMessageW")
	isDialogMsg    = user32.NewProc("IsDialogMessageW")
	translateMsg   = user32.NewProc("TranslateMessage")
	dispatchMsg    = user32.NewProc("DispatchMessageW")
	postQuit       = user32.NewProc("PostQuitMessage")
	sendMessage    = user32.NewProc("SendMessageW")
	setWindowText  = user32.NewProc("SetWindowTextW")
	getWindowText  = user32.NewProc("GetWindowTextW")
	enableWindow   = user32.NewProc("EnableWindow")
	setWindowPos   = user32.NewProc("SetWindowPos")
	loadCursor     = user32.NewProc("LoadCursorW")
	loadIcon       = user32.NewProc("LoadIconW")
	adjustRect     = user32.NewProc("AdjustWindowRectEx")
	systemMetrics  = user32.NewProc("GetSystemMetrics")
	createFont     = gdi32.NewProc("CreateFontW")
	moduleHandle   = kernel32.NewProc("GetModuleHandleW")
	createActCtx   = kernel32.NewProc("CreateActCtxW")
	activateActCtx = kernel32.NewProc("ActivateActCtx")
	dragQueryFile  = shell32.NewProc("DragQueryFileW")
	dragFinish     = shell32.NewProc("DragFinish")
	initControls   = comctl32.NewProc("InitCommonControlsEx")
)

func language() *texts {
	if id, _, _ := uiLanguage.Call(); id&0x3FF == 0x07 { // LANG_GERMAN
		return &de
	}
	return &en
}

func u16(s string) *uint16 { p, _ := syscall.UTF16PtrFromString(s); return p }

var mainWnd uintptr // the window, once it exists: the owner of dialogs and message boxes

func box(msg string, flags uintptr) uintptr {
	r, _, _ := messageBox.Call(mainWnd, uintptr(unsafe.Pointer(u16(msg))), uintptr(unsafe.Pointer(u16(t.title))), flags)
	return r
}

func info(msg string)     { box(msg, 0x40) }             // MB_ICONINFORMATION
func fail(msg string)     { box(msg, 0x10) }             // MB_ICONERROR
func ask(msg string) bool { return box(msg, 0x34) == 6 } // MB_YESNO | MB_ICONWARNING, IDYES

// --- file dialogs

// OPENFILENAMEW
type openFileName struct {
	structSize    uint32
	owner         uintptr
	instance      uintptr
	filter        *uint16
	customFilter  *uint16
	maxCustFilter uint32
	filterIndex   uint32
	file          *uint16
	maxFile       uint32
	fileTitle     *uint16
	maxFileTitle  uint32
	initialDir    *uint16
	title         *uint16
	flags         uint32
	fileOffset    uint16
	fileExtension uint16
	defExt        *uint16
	custData      uintptr
	hook          uintptr
	templateName  *uint16
	reserved1     unsafe.Pointer
	reserved2     uint32
	flagsEx       uint32
}

const (
	ofnOverwritePrompt = 0x00000002
	ofnHideReadOnly    = 0x00000004
	ofnNoChangeDir     = 0x00000008
	ofnAllowMulti      = 0x00000200
	ofnPathMustExist   = 0x00000800
	ofnFileMustExist   = 0x00001000
	ofnExplorer        = 0x00080000
)

// filterString: "name\0pattern\0...\0\0" for the dialog's file type list.
func filterString(pairs ...string) *uint16 {
	var u []uint16
	for _, p := range pairs {
		u = append(u, syscall.StringToUTF16(p)...) // each with its terminating 0
	}
	u = append(u, 0)
	return &u[0]
}

func exeDir() string {
	if p, err := os.Executable(); err == nil {
		return filepath.Dir(p)
	}
	return ""
}

// dialog shows an open or save dialog. It returns the buffer the dialog filled (nil: cancelled).
func dialog(save bool, title string, filter *uint16, dir, def, ext string, flags uint32) []uint16 {
	buf := make([]uint16, 32768)
	copy(buf, syscall.StringToUTF16(def))
	o := openFileName{owner: mainWnd, filter: filter, file: &buf[0], maxFile: uint32(len(buf)), title: u16(title),
		flags: flags | ofnExplorer | ofnHideReadOnly | ofnNoChangeDir | ofnPathMustExist}
	if dir != "" {
		o.initialDir = u16(dir)
	}
	if ext != "" { // the ending a name typed without one gets
		o.defExt = u16(ext)
	}
	o.structSize = uint32(unsafe.Sizeof(o))
	proc := getOpenFileName
	if save {
		proc = getSaveFileName
	}
	if r, _, _ := proc.Call(uintptr(unsafe.Pointer(&o))); r == 0 {
		return nil
	}
	return buf
}

// strings0: the 0-separated strings at the start of buf, up to the empty one.
func strings0(buf []uint16) []string {
	var out []string
	for start := 0; start < len(buf); {
		end := start
		for end < len(buf) && buf[end] != 0 {
			end++
		}
		if end == start {
			break
		}
		out = append(out, syscall.UTF16ToString(buf[start:end]))
		start = end + 1
	}
	return out
}

func pickEmu(dir string) string {
	buf := dialog(false, t.pickEmu, filterString("Satoru (*.gba)", "*.gba"), dir, "", "", ofnFileMustExist)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

func pickGames(dir string) []string {
	buf := dialog(false, t.pickGames, filterString(gameFilter...),
		dir, "", "", ofnFileMustExist|ofnAllowMulti)
	if buf == nil {
		return nil
	}
	s := strings0(buf) // one file: its path. Several: the folder, then the names
	if len(s) <= 1 {
		return s
	}
	var out []string
	for _, n := range s[1:] {
		out = append(out, filepath.Join(s[0], n))
	}
	return out
}

func pickOut(def string) string {
	buf := dialog(true, t.pickOut, filterString("GBA ROM (*.gba)", "*.gba"), filepath.Dir(def), filepath.Base(def), "gba", ofnOverwritePrompt)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

// pickFile: one file to open; with mayBeNew also a name that does not exist yet.
func pickFile(title string, filter *uint16, dir string, mayBeNew bool, ext string) string {
	var flags uint32 = ofnFileMustExist
	if mayBeNew {
		flags = 0
	}
	buf := dialog(false, title, filter, dir, "", ext, flags)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

// pickSave: where to save a file; def: the name offered.
func pickSave(title string, filter *uint16, def, ext string) string {
	buf := dialog(true, title, filter, filepath.Dir(def), filepath.Base(def), ext, ofnOverwritePrompt)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

// The file types each place opens, and no others: the dialogs offer only these (no "*.*"), and a
// file of another type dropped on the window or named on its command line is refused (badExt).
var (
	emuExts   = []string{".gba"}
	gameExts  = []string{".gb", ".gbc", ".sgb", ".cgb", ".gbx"} // .gbx: Sintax dumps (sintax.go)
	romExts   = []string{".gb", ".gbc", ".sgb", ".cgb", ".gbx", ".gba", ".z64", ".n64", ".v64", ".bin", ".iso"}
	patchExts = []string{".ips", ".ebp", ".bps", ".ups", ".xdelta", ".vcdiff", ".bdf", ".bsdiff", ".aps", ".rup", ".ppf", ".mod"}
	saveExts  = []string{".sav", ".srm", ".ram", ".sa1"}

	romFilter   = []string{"ROM (" + patterns(romExts) + ")", patterns(romExts)}
	patchFilter = []string{"Patch (*.ips;*.bps;*.ups;*.xdelta;...)", patterns(patchExts)}
	gameFilter  = []string{"Game Boy (" + patterns(gameExts) + ")", patterns(gameExts)}
	saveFilter  = []string{"Save (" + patterns(saveExts) + ")", patterns(saveExts)}
)

// patterns: "*.gb;*.gbc;..." for a dialog's file type list.
func patterns(exts ...[]string) string {
	var p []string
	for _, l := range exts {
		for _, e := range l {
			p = append(p, "*"+e)
		}
	}
	return strings.Join(p, ";")
}

// badExt: whether path has none of the endings (then says so).
func badExt(path string, exts ...[]string) bool {
	e := strings.ToLower(filepath.Ext(path))
	for _, l := range exts {
		for _, x := range l {
			if e == x {
				return false
			}
		}
	}
	fail(fmt.Sprintf(t.badExt, path, strings.ReplaceAll(strings.ReplaceAll(patterns(exts...), "*", ""), ";", ", ")))
	return true
}

// --- the window

const (
	wsChild, wsVisible, wsTabStop, wsVScroll = 0x40000000, 0x10000000, 0x00010000, 0x00200000
	wsGroup, wsClipSiblings                  = 0x00020000, 0x04000000
	bsAutoCheckBox, bsAutoRadioButton        = 0x0003, 0x0009
	wsMain                                   = 0x00CA0000 // caption, system menu, minimise box: not sizable
	wsExClientEdge, wsExAcceptFiles          = 0x00000200, 0x00000010
	esAutoHScroll, esReadOnly                = 0x0080, 0x0800
	lbsNotify, lbsNoIntegralHeight           = 0x0001, 0x0100
	bsDefPushButton                          = 0x0001

	wmDestroy, wmSetFont, wmCommand, wmDropFiles = 0x0002, 0x0030, 0x0111, 0x0233
	wmNotify                                     = 0x004E
	bmGetCheck, bmSetCheck                       = 0x00F0, 0x00F1
	tcmInsertItem, tcmGetCurSel, tcmSetCurSel    = 0x133E, 0x130B, 0x130C // TCM_INSERTITEMW
	tcmDeleteItem                                = 0x1308
	esNumber                                     = 0x2000
	lbAddString, lbResetContent                  = 0x0180, 0x0184
	lbSetCurSel, lbGetCurSel                     = 0x0186, 0x0188

	idChoose, idAdd, idRemove, idUp, idDown, idSaveAs, idCreate = 101, 102, 103, 104, 105, 106, 107
	idTab                                                       = 100
	// the patch tab
	idPatchROM, idPatch1, idPatch2, idPatch2Clear, idPatchOut, idPatchGo = 201, 202, 203, 204, 205, 206
	idAdvanced                                                           = 207
	// the limits tab (advanced mode)
	idLimitsApply, idLimitsReset = 401, 402
	// the saves tab
	idSaveIn, idSaveOut, idSaveROM, idSaveSav, idSaveOther, idSaveGo = 301, 302, 303, 304, 305, 306
)

type wndClassEx struct {
	size       uint32
	style      uint32
	wndProc    uintptr
	clsExtra   int32
	wndExtra   int32
	instance   uintptr
	icon       uintptr
	cursor     uintptr
	background uintptr
	menuName   *uint16
	className  *uint16
	iconSm     uintptr
}

type msgT struct {
	hwnd    uintptr
	message uint32
	wParam  uintptr
	lParam  uintptr
	time    uint32
	x, y    int32
	private uint32
}

type rect struct{ left, top, right, bottom int32 }

type actCtx struct {
	size         uint32
	flags        uint32
	source       *uint16
	arch         uint16
	langID       uint16
	assemblyDir  *uint16
	resourceName *uint16
	appName      *uint16
	module       uintptr
}

// TCITEMW
type tcItem struct {
	mask      uint32
	state     uint32
	stateMask uint32
	text      *uint16
	textMax   int32
	image     int32
	param     uintptr
}

type game struct {
	path string
	data []byte
}

// What the window holds.
var (
	instance                                              uintptr
	font, bold                                            uintptr
	emuEdit, emuNote, list, gamesNote, outEdit, createBtn uintptr
	removeBtn, upBtn, downBtn, status                     uintptr
	emuPath, outPath                                      string
	emuData                                               []byte
	games                                                 []game
	outChosen                                             bool // the user named the result (Save as...)

	// The tabs: a strip at the top; each tab's controls are shown while it is chosen.
	tab      uintptr
	building = -1 // the tab whose controls are being made (-1: belongs to none)
	lower    int  // how much further down the controls being made go
	shown    int
	pages    [4][]uintptr
)

const tabsHeight = headerHeight // what a page's controls are moved down by (ui_theme_windows.go)

// themed: the visual styles of the system (comctl32 version 6) for this thread's controls, from a
// manifest written to a temporary file. If that fails the controls just look as they did in
// Windows 2000.
func themed() {
	const manifest = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
<dependency><dependentAssembly><assemblyIdentity type="win32" name="Microsoft.Windows.Common-Controls"
 version="6.0.0.0" processorArchitecture="*" publicKeyToken="6595b64144ccf1df" language="*"/>
</dependentAssembly></dependency></assembly>`
	f, err := os.CreateTemp("", "satoru-multi-patcher-*.manifest")
	if err != nil {
		return
	}
	name := f.Name()
	f.WriteString(manifest)
	f.Close()
	defer os.Remove(name)
	c := actCtx{source: u16(name)}
	c.size = uint32(unsafe.Sizeof(c))
	h, _, _ := createActCtx.Call(uintptr(unsafe.Pointer(&c)))
	if h == 0 || h == ^uintptr(0) {
		return
	}
	var cookie uintptr
	activateActCtx.Call(h, uintptr(unsafe.Pointer(&cookie)))
}

// commonControls: the control classes that are comctl32's (the tabs), with or without the styles.
func commonControls() {
	icc := struct{ size, classes uint32 }{8, 0x4008} // ICC_STANDARD_CLASSES | ICC_TAB_CLASSES
	if comctl32.Load() == nil {
		initControls.Call(uintptr(unsafe.Pointer(&icc)))
	}
}

func control(class, text string, style, exStyle uintptr, x, y, w, h int, id uintptr, f uintptr) uintptr {
	if building >= 0 {
		y += tabsHeight + lower
	}
	// the theme's look (ui_theme_windows.go): no sunken frames (it draws its own), owner-drawn
	// buttons, check boxes, radio buttons and list lines
	role := roleHint
	exStyle &^= wsExClientEdge
	switch class {
	case "STATIC":
		if f == bold {
			role = roleHeading
		}
	case "EDIT":
		role = roleField
	case "LISTBOX":
		role = roleField
		style |= lbsOwnerDrawFixed | lbsHasStrings
	case "BUTTON":
		switch style & 0xF {
		case bsAutoCheckBox:
			role = roleCheck
		case bsAutoRadioButton:
			role = roleRadio
		default:
			role = roleButton
			if f == bold {
				role = rolePrimary
			}
		}
		style = style&^0xF | bsOwnerDraw
	}
	hwnd, _, _ := createWindow.Call(exStyle, uintptr(unsafe.Pointer(u16(class))), uintptr(unsafe.Pointer(u16(text))),
		wsChild|wsVisible|style, uintptr(x), uintptr(y), uintptr(w), uintptr(h), mainWnd, id, instance, 0)
	sendMessage.Call(hwnd, wmSetFont, f, 1)
	styled(hwnd, role)
	if building >= 0 {
		pages[building] = append(pages[building], hwnd)
	}
	return hwnd
}

func edit(x, y, w int) uintptr {
	return control("EDIT", "", esAutoHScroll|esReadOnly, wsExClientEdge, x, y, w, 24, 0, font)
}
func checkbox(text string, x, y, w int, on bool) uintptr {
	h := button(text, x, y, w, 22, 0, bsAutoCheckBox)
	setCheck(h, on)
	return h
}
func setCheck(hwnd uintptr, on bool) { // (owner-drawn: the state is the theme's)
	checks[hwnd] = on
	invalidateRect.Call(hwnd, 0, 1)
}
func checked(hwnd uintptr) bool { return checks[hwnd] }

// show: the controls of tab n, and no others.
func show(n int) {
	shown = n
	for i, p := range pages {
		var cmd uintptr // SW_HIDE
		if i == n {
			cmd = 5 // SW_SHOW
		}
		for _, h := range p {
			showWindow.Call(h, cmd)
		}
	}
	invalidateRect.Call(mainWnd, 0, 1) // the tiles and the page's cards
}

func label(text string, x, y, w, h int, f uintptr) uintptr {
	return control("STATIC", text, 0, 0, x, y, w, h, 0, f)
}
func button(text string, x, y, w, h int, id uintptr, style uintptr) uintptr {
	return control("BUTTON", text, wsTabStop|style, 0, x, y, w, h, id, font)
}
func setText(hwnd uintptr, s string) {
	setWindowText.Call(hwnd, uintptr(unsafe.Pointer(u16(s))))
}
func enable(hwnd uintptr, on bool) {
	var v uintptr
	if on {
		v = 1
	}
	enableWindow.Call(hwnd, v)
}

// describe: a game's line in the list: its name, the size it takes, and what was done to it.
func describe(g game) string {
	d := g.data
	var notes []string
	if !hasLogo(d, 0x104) && hasLogo(d, 0x304) {
		d = d[512:]
		notes = append(notes, t.copier)
	}
	want := 0x8000 << d[0x148]
	if oddSize(d) {
		want = (len(d) + 0x7FFF) &^ 0x7FFF
	}
	if _, bigger := biggerThanHeader(d); bigger && !oddSize(d) {
		want = len(d)
		notes = append(notes, t.whole)
	}
	if len(d) < want {
		notes = append(notes, t.padded)
	} else if len(d) > want {
		notes = append(notes, t.cut)
	}
	s := filepath.Base(g.path) + "   (" + sizeText(want)
	if len(notes) > 0 {
		s += ", " + strings.Join(notes, ", ")
	}
	return s + ")"
}

// refresh: the window shows what is chosen.
func refresh(sel int) {
	if emuData == nil {
		setText(emuEdit, "")
		setText(emuNote, t.emuNone)
	} else {
		setText(emuEdit, emuPath)
		setText(emuNote, fmt.Sprintf(t.emuOK, sizeText(len(emuData))))
	}
	sendMessage.Call(list, lbResetContent, 0, 0)
	total := len(emuData)
	var paths []string
	for _, g := range games {
		sendMessage.Call(list, lbAddString, 0, uintptr(unsafe.Pointer(u16(describe(g)))))
		img, _ := gameImage(g.data)
		total += len(img)
		paths = append(paths, g.path)
	}
	if sel >= len(games) {
		sel = len(games) - 1
	}
	if sel >= 0 {
		sendMessage.Call(list, lbSetCurSel, uintptr(sel), 0)
	}
	switch len(games) {
	case 0:
		setText(gamesNote, t.gamesNone)
	case 1:
		setText(gamesNote, t.total)
	default:
		setText(gamesNote, fmt.Sprintf(t.gamesN, len(games)))
	}
	if !outChosen {
		outPath = ""
		if len(games) > 0 {
			outPath = outName(paths)
		}
	}
	setText(outEdit, outPath)
	enable(removeBtn, len(games) > 0)
	enable(upBtn, len(games) > 1)
	enable(downBtn, len(games) > 1)
	ok := emuData != nil && len(games) > 0 && total <= maxSize
	enable(createBtn, ok)
	switch {
	case ok:
		setText(status, fmt.Sprintf(t.ready, sizeText(total)))
	case total > maxSize:
		setText(status, t.tooBig)
	default:
		setText(status, t.notReady)
	}
}

// take: a file the user chose or dropped: the emulator or a game, by its header. asEmu/asGame say
// what it was chosen as (a dropped file may be either).
func take(path string, asEmu, asGame bool) {
	var allowed [][]string
	if asEmu {
		allowed = append(allowed, emuExts)
	}
	if asGame {
		allowed = append(allowed, gameExts)
	}
	if badExt(path, allowed...) {
		return
	}
	d, err := os.ReadFile(path)
	switch {
	case err != nil:
		fail(fmt.Sprintf(t.readErr, path, err))
	case asEmu && isSatoru(d):
		if !holdsGame(d) || ask(fmt.Sprintf(t.holds, path)) {
			emuPath, emuData = path, d
		}
	case asGame && isGame(d):
		if _, err := gameImage(d); err != nil {
			fail(gameError(path, err))
		} else {
			games = append(games, game{path, d})
		}
	case asEmu && !asGame:
		fail(fmt.Sprintf(t.noEmu, path))
	case asGame && !asEmu:
		fail(fmt.Sprintf(t.noGame, path))
	default:
		fail(fmt.Sprintf(t.what, path))
	}
}

func selected() int {
	r, _, _ := sendMessage.Call(list, lbGetCurSel, 0, 0)
	return int(int32(r))
}

func startDir() string {
	if emuPath != "" {
		return filepath.Dir(emuPath)
	}
	return exeDir()
}

func create() {
	var data [][]byte
	for _, g := range games {
		data = append(data, g.data)
	}
	rom, err := build(emuData, data)
	if err != nil {
		fail(gameError("", err))
		return
	}
	if !outChosen { // a name the user did not pick in the save dialog, which asks itself
		if _, err := os.Stat(outPath); err == nil && !ask(fmt.Sprintf(t.exists, outPath)) {
			return
		}
	}
	if err := os.WriteFile(outPath, rom, 0o644); err != nil {
		fail(fmt.Sprintf(t.writeErr, outPath, err))
		return
	}
	setText(status, fmt.Sprintf(t.created, outPath, sizeText(len(rom))))
	if len(games) > 1 {
		info(fmt.Sprintf(t.doneN, outPath, sizeText(len(rom)), len(games)))
	} else {
		info(fmt.Sprintf(t.done, outPath, sizeText(len(rom))))
	}
}

func command(id int) {
	if id == idLimitsApply || id == idLimitsReset {
		limitsCommand(id)
		return
	}
	if id >= idPatchROM && id <= idAdvanced {
		patchCommand(id)
		return
	}
	if id >= idSaveIn && id <= idSaveGo {
		saveCommand(id)
		return
	}
	sel := selected()
	switch id {
	case idChoose:
		if p := pickEmu(startDir()); p != "" {
			take(p, true, false)
		}
	case idAdd:
		for _, p := range pickGames(startDir()) {
			take(p, false, true)
		}
		sel = len(games) - 1
	case idRemove:
		if sel >= 0 && sel < len(games) {
			games = append(games[:sel], games[sel+1:]...)
		}
	case idUp:
		if sel > 0 && sel < len(games) {
			games[sel-1], games[sel] = games[sel], games[sel-1]
			sel--
		}
	case idDown:
		if sel >= 0 && sel < len(games)-1 {
			games[sel+1], games[sel] = games[sel], games[sel+1]
			sel++
		}
	case idSaveAs:
		def := outPath
		if def == "" {
			def = filepath.Join(startDir(), "game.gba")
		}
		if p := pickOut(def); p != "" {
			outPath, outChosen = p, true
		}
	case idCreate:
		create()
		return
	default:
		return
	}
	refresh(sel)
}

func dropped(hDrop uintptr) {
	n, _, _ := dragQueryFile.Call(hDrop, 0xFFFFFFFF, 0, 0)
	buf := make([]uint16, 32768)
	for i := uintptr(0); i < n; i++ {
		dragQueryFile.Call(hDrop, i, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
		switch path := syscall.UTF16ToString(buf); shown {
		case 1:
			patchTake(path)
		case 2:
			saveTake(path)
		case 3: // the limits take no files
		default:
			take(path, true, true)
		}
	}
	dragFinish.Call(hDrop)
	refresh(len(games) - 1)
	patchRefresh()
	saveRefresh()
}

func wndProc(hwnd uintptr, msg uint32, wParam, lParam uintptr) uintptr {
	switch msg {
	case wmCommand:
		if wParam>>16 == 0 && lParam != 0 { // BN_CLICKED of a control
			clicked(lParam)
			command(int(wParam & 0xFFFF))
			return 0
		}
	case wmPaint:
		paint(hwnd)
		return 0
	case wmEraseBkgnd:
		return 1 // (paint draws all of it)
	case wmLButtonDown:
		click(lParam)
		return 0
	case wmDrawItem:
		drawItem(lParam)
		return 1
	case wmMeasureItem:
		measureItem(lParam)
		return 1
	case wmCtlColorStatic, wmCtlColorEdit, wmCtlColorListBox, wmCtlColorBtn:
		return ctlColor(wParam, lParam)
	case wmDropFiles:
		dropped(wParam)
		return 0
	case wmDestroy:
		postQuit.Call(0)
		return 0
	}
	r, _, _ := defWindowProc.Call(hwnd, uintptr(msg), wParam, lParam)
	return r
}

// window: the program as a window. args: files to start with (given on the command line, or
// dropped on the .exe).
func window(args []string) int {
	runtime.LockOSThread() // windows and their messages belong to the thread that made them
	loadDesign()
	themed()
	commonControls()
	instance, _, _ = moduleHandle.Call(0)
	newFont := func(height, weight uintptr) uintptr {
		f, _, _ := createFont.Call(height, 0, 0, 0, weight, 0, 0, 0, 1, 0, 0, 5, 0, uintptr(unsafe.Pointer(u16("Segoe UI"))))
		return f
	}
	font, bold = newFont(^uintptr(14), 400), newFont(^uintptr(15), 700)           // -15, -16 pixels
	titleFont, smallBold = newFont(^uintptr(21), 700), newFont(^uintptr(12), 600) // -22, -13

	className := u16("SatoruMultiPatcher")
	cursor, _, _ := loadCursor.Call(0, 32512) // IDC_ARROW
	// The program's own icon (resource 1, linked in by build.sh); Windows picks the small size from
	// it. A plain go build has no resources and shows the system's.
	icon, _, _ := loadIcon.Call(instance, 1)
	if icon == 0 {
		icon, _, _ = loadIcon.Call(0, 32512) // IDI_APPLICATION
	}
	wc := wndClassEx{wndProc: syscall.NewCallback(wndProc), instance: instance, icon: icon, cursor: cursor,
		className: className} // no background: paint draws it
	wc.size = uint32(unsafe.Sizeof(wc))
	if a, _, _ := registerClass.Call(uintptr(unsafe.Pointer(&wc))); a == 0 {
		return 1
	}
	const cw, ch = 640, 576 + tabsHeight // the client area
	r := rect{0, 0, cw, ch}
	adjustRect.Call(uintptr(unsafe.Pointer(&r)), wsMain|wsClipChildren, 0, wsExAcceptFiles)
	w, h := int(r.right-r.left), int(r.bottom-r.top)
	sw, _, _ := systemMetrics.Call(0) // SM_CXSCREEN
	sh, _, _ := systemMetrics.Call(1) // SM_CYSCREEN
	x, y := (int(sw)-w)/2, (int(sh)-h)/2
	if x < 0 || y < 0 {
		x, y = 0, 0
	}
	mainWnd, _, _ = createWindow.Call(wsExAcceptFiles, uintptr(unsafe.Pointer(className)), uintptr(unsafe.Pointer(u16(t.title+" "+version))),
		wsMain|wsClipChildren, uintptr(x), uintptr(y), uintptr(w), uintptr(h), 0, 0, instance, 0)
	if mainWnd == 0 {
		return 1
	}
	darkTitle(mainWnd)
	// The pages are chosen with the tiles at the top (ui_theme_windows.go: paint, click).

	// The texts get room for a second line: a hint cut off in the middle is not read either.
	building = 0
	const m, bw = 16, 150    // margin, width of the buttons at the right
	const fw = cw - 3*m - bw // width of the fields left of them
	const bx = m + fw + m
	label(t.intro, m, 12, cw-2*m, 56, font)

	label(t.h1, m, 76, cw-2*m, 20, bold)
	label(t.hint1, m, 98, cw-2*m, 36, font)
	emuEdit = control("EDIT", "", esAutoHScroll|esReadOnly, wsExClientEdge, m, 136, fw, 24, 0, font)
	button(t.choose, bx, 135, bw, 26, idChoose, 0)
	emuNote = label("", m, 164, cw-2*m, 18, font)

	label(t.h2, m, 194, cw-2*m, 20, bold)
	label(t.hint2, m, 216, cw-2*m, 36, font)
	list = control("LISTBOX", "", wsTabStop|wsVScroll|lbsNotify|lbsNoIntegralHeight, wsExClientEdge, m, 254, fw, 88, 0, font)
	button(t.add, bx, 253, bw, 26, idAdd, 0)
	removeBtn = button(t.remove, bx, 283, bw, 26, idRemove, 0)
	upBtn = button(t.up, bx, 313, bw/2-2, 26, idUp, 0)
	downBtn = button(t.down, bx+bw/2+2, 313, bw/2-2, 26, idDown, 0)
	gamesNote = label("", m, 346, cw-2*m, 18, font)

	label(t.h3, m, 376, cw-2*m, 20, bold)
	label(t.hint3, m, 398, cw-2*m, 36, font)
	outEdit = control("EDIT", "", esAutoHScroll|esReadOnly, wsExClientEdge, m, 436, fw, 24, 0, font)
	button(t.saveAs, bx, 435, bw, 26, idSaveAs, 0)

	createBtn = control("BUTTON", t.create, wsTabStop|bsDefPushButton, 0, m, 472, cw-2*m, 38, idCreate, bold)
	status = label("", m, 518, cw-2*m, 36, font)
	setRole(emuNote, roleNote)
	setRole(gamesNote, roleNote)
	setRole(status, roleStatus)

	building = 1
	patchControls(cw, m, bw)
	building = 2
	saveControls(cw, m, bw)
	building = 3
	limitsControls(cw, m)
	building = -1

	// Files given: a patch among them means patching (the ROM with it is the one to patch).
	first := 0
	for _, a := range args {
		if d, err := os.ReadFile(a); err == nil && patchKind(d) != "" {
			first = 1
		}
	}
	for _, a := range args {
		if first == 1 {
			patchTake(a)
		} else {
			take(a, true, true)
		}
	}
	refresh(len(games) - 1)
	patchRefresh()
	saveRefresh()
	show(first)
	showWindow.Call(mainWnd, 5) // SW_SHOW
	updateWindow.Call(mainWnd)

	var msg msgT
	for {
		r, _, _ := getMessage.Call(uintptr(unsafe.Pointer(&msg)), 0, 0, 0)
		if int32(r) <= 0 {
			break
		}
		if d, _, _ := isDialogMsg.Call(mainWnd, uintptr(unsafe.Pointer(&msg))); d == 0 { // Tab between the controls
			translateMsg.Call(uintptr(unsafe.Pointer(&msg)))
			dispatchMsg.Call(uintptr(unsafe.Pointer(&msg)))
		}
	}
	return 0
}

// --- the tab "Patch ROM"

var (
	pROMEdit, pPatch1Edit, pPatch2Edit, pOutEdit uintptr
	pClearBtn, pFixBox, pUseBox, pGoBtn, pStatus uintptr
	pROM, pOut                                   string
	pPatch                                       [2]string // the paths; "" none
	pKind                                        [2]string // "IPS", ...
	pOutChosen                                   bool
)

func patchControls(cw, m, bw int) {
	fw := cw - 3*m - bw
	bx := m + fw + m
	label(tt.pIntro, m, 12, cw-2*m, 56, font) // three lines in German
	lower = 16
	defer func() { lower = 0 }()

	label(tt.pH1, m, 62, cw-2*m, 20, bold)
	label(tt.pHintROM, m, 86, cw-2*m, 18, font)
	pROMEdit = edit(m, 106, fw)
	button(t.choose, bx, 105, bw, 26, idPatchROM, 0)
	label(tt.pHintPatch, m, 138, cw-2*m, 18, font)
	pPatch1Edit = edit(m, 158, fw)
	button(t.choose, bx, 157, bw, 26, idPatch1, 0)

	label(tt.pH2, m, 198, cw-2*m, 20, bold)
	label(tt.pHint2, m, 220, cw-2*m, 36, font)
	pPatch2Edit = edit(m, 258, fw)
	button(t.choose, bx, 257, bw/2+12, 26, idPatch2, 0)
	pClearBtn = button(tt.clear, bx+bw/2+16, 257, bw/2-16, 26, idPatch2Clear, 0)

	label(tt.pH3, m, 298, cw-2*m, 20, bold)
	label(tt.pHint3, m, 320, cw-2*m, 18, font)
	pOutEdit = edit(m, 342, fw)
	button(t.saveAs, bx, 341, bw, 26, idPatchOut, 0)

	pFixBox = checkbox(tt.pFix, m, 378, cw-2*m, true)
	pUseBox = checkbox(tt.pUse, m, 402, cw-2*m, false)
	pGoBtn = control("BUTTON", tt.pGo, wsTabStop, 0, m, 436, cw-2*m, 38, idPatchGo, bold)
	pStatus = label("", m, 482, cw-2*m, 44, font)
	setRole(pStatus, roleStatus)
	advBox = button(tt.advanced, m, 532, cw-2*m, 22, idAdvanced, bsAutoCheckBox)
}

func patchRefresh() {
	setText(pROMEdit, pROM)
	setText(pPatch1Edit, pPatch[0])
	setText(pPatch2Edit, pPatch[1])
	if !pOutChosen {
		pOut = ""
		if pROM != "" {
			pOut = patchedName(pROM)
		}
	}
	setText(pOutEdit, pOut)
	enable(pClearBtn, pPatch[1] != "")
	ok := pROM != "" && pPatch[0] != ""
	enable(pGoBtn, ok)
	switch {
	case !ok:
		setText(pStatus, tt.pNotReady)
	case pPatch[1] != "":
		setText(pStatus, fmt.Sprintf(tt.pReady, fmt.Sprintf(tt.pTwo, pKind[0], pKind[1])))
	default:
		setText(pStatus, fmt.Sprintf(tt.pReady, pKind[0]))
	}
}

// patchSet: a chosen file as patch n, if it is a patch.
func patchSet(n int, path string) {
	if badExt(path, patchExts) {
		return
	}
	d, err := os.ReadFile(path)
	switch {
	case err != nil:
		fail(fmt.Sprintf(t.readErr, path, err))
	case patchKind(d) == "":
		fail(fmt.Sprintf(tt.pNoPatch, path))
	default:
		pPatch[n], pKind[n] = path, patchKind(d)
	}
}

// patchTake: a dropped file: a patch (the first, then the second) or the ROM.
func patchTake(path string) {
	if badExt(path, romExts, patchExts) {
		return
	}
	d, err := os.ReadFile(path)
	switch {
	case err != nil:
		fail(fmt.Sprintf(t.readErr, path, err))
	case patchKind(d) != "" && pPatch[0] == "":
		pPatch[0], pKind[0] = path, patchKind(d)
	case patchKind(d) != "":
		pPatch[1], pKind[1] = path, patchKind(d)
	default:
		pROM = path
	}
}

func patchDir() string {
	for _, p := range []string{pROM, pPatch[0], pPatch[1]} {
		if p != "" {
			return filepath.Dir(p)
		}
	}
	return startDir()
}

func patchCommand(id int) {
	switch id {
	case idPatchROM:
		if p := pickFile(tt.pickROM, filterString(romFilter...), patchDir(), false, ""); p != "" && !badExt(p, romExts) {
			if d, err := os.ReadFile(p); err == nil && patchKind(d) != "" {
				fail(fmt.Sprintf(tt.pIsPatch, p))
			} else {
				pROM = p
			}
		}
	case idPatch1, idPatch2:
		if p := pickFile(tt.pickPatch, filterString(patchFilter...), patchDir(), false, ""); p != "" {
			patchSet(id-idPatch1, p)
		}
	case idPatch2Clear:
		pPatch[1], pKind[1] = "", ""
	case idPatchOut:
		def := pOut
		if def == "" {
			def = filepath.Join(patchDir(), "patched.gbc")
		}
		ext := strings.TrimPrefix(filepath.Ext(def), ".")
		if p := pickSave(tt.pickPatched, filterString("ROM (*."+ext+")", "*."+ext), def, ext); p != "" {
			pOut, pOutChosen = p, true
		}
	case idPatchGo:
		patchGo()
		return
	case idAdvanced:
		setAdvanced(checked(advBox))
		return
	}
	patchRefresh()
}

func patchGo() {
	if !pOutChosen { // a name the user did not pick in the save dialog, which asks itself
		if _, err := os.Stat(pOut); err == nil && !ask(fmt.Sprintf(t.exists, pOut)) {
			return
		}
	}
	patches := []string{pPatch[0]}
	if pPatch[1] != "" {
		patches = append(patches, pPatch[1])
	}
	rom, msg, err := patchFiles(pROM, patches, pOut, checked(pFixBox))
	if err != nil {
		fail(err.Error())
		return
	}
	setText(pStatus, oneLine(msg))
	if checked(pUseBox) && isGame(rom) {
		if _, err := gameImage(rom); err == nil {
			games = append(games, game{pOut, rom})
			refresh(len(games) - 1)
		}
	}
	info(msg)
}

// --- the tab "Saves"

var (
	sInBtn, sOutBtn, sROMEdit, sROMNote, sSavEdit, sSavNote, sSavHint uintptr
	sOtherEdit, sOtherHint, sClockBox, sStatesBox, sGoBtn, sStatus    uintptr
	sROM, sSav, sOther                                                string
	sROMData                                                          []byte
	sIn                                                               = true // into Satoru; false: out of it
	sOtherChosen                                                      bool
)

func saveControls(cw, m, bw int) {
	fw := cw - 3*m - bw
	bx := m + fw + m
	label(tt.sIntro, m, 12, cw-2*m, 40, font)
	sInBtn = button(tt.sIn, m, 58, 200, 22, idSaveIn, bsAutoRadioButton|wsGroup)
	sOutBtn = button(tt.sOut, m+220, 58, 200, 22, idSaveOut, bsAutoRadioButton)
	setCheck(sInBtn, true)

	label(tt.sH1, m, 90, cw-2*m, 20, bold)
	label(tt.sHint1, m, 112, cw-2*m, 36, font)
	sROMEdit = edit(m, 150, fw)
	button(t.choose, bx, 149, bw, 26, idSaveROM, wsGroup)
	sROMNote = label("", m, 178, cw-2*m, 18, font)

	label(tt.sH2, m, 204, cw-2*m, 20, bold)
	sSavHint = label("", m, 226, cw-2*m, 36, font)
	sSavEdit = edit(m, 264, fw)
	button(t.choose, bx, 263, bw, 26, idSaveSav, 0)
	sSavNote = label("", m, 292, cw-2*m, 18, font)

	label(tt.sH3, m, 318, cw-2*m, 20, bold)
	sOtherHint = label("", m, 340, cw-2*m, 36, font)
	sOtherEdit = edit(m, 378, fw)
	button(t.choose, bx, 377, bw, 26, idSaveOther, 0)

	sClockBox = checkbox(tt.sClock, m, 410, cw-2*m, true)
	sStatesBox = checkbox(tt.sStates, m, 434, cw-2*m, false)
	sGoBtn = control("BUTTON", tt.sGo, wsTabStop, 0, m, 464, cw-2*m, 38, idSaveGo, bold)
	sStatus = label("", m, 508, cw-2*m, 48, font)
	setRole(sStatus, roleStatus)
	setRole(sROMNote, roleNote)
	setRole(sSavNote, roleNote)
}

func saveRefresh() {
	if !sIn && !sOtherChosen { // the plain save's usual name: the ROM's with .sav
		sOther = ""
		if sROM != "" {
			sOther = strings.TrimSuffix(sROM, filepath.Ext(sROM)) + ".sav"
		}
	}
	setText(sROMEdit, sROM)
	setText(sSavEdit, sSav)
	setText(sOtherEdit, sOther)
	if sIn {
		setText(sSavHint, tt.sHint2In)
		setText(sOtherHint, tt.sHint3In)
	} else {
		setText(sSavHint, tt.sHint2Out)
		setText(sOtherHint, tt.sHint3Out)
	}
	setText(sROMNote, gameNote(sROMData))
	note := ""
	if sSav != "" {
		note = savNote(sSav, sROMData)
	}
	setText(sSavNote, note)
	g, err := gameROM(sROMData)
	hasRAM := err == nil && plainSize(g) > 0
	enable(sClockBox, err == nil && cartHasClock(g))
	enable(sStatesBox, sIn)
	ok := hasRAM && sSav != "" && sOther != ""
	enable(sGoBtn, ok)
	switch {
	case !ok:
		setText(sStatus, tt.sNotReady)
	case sIn:
		setText(sStatus, tt.sReadyIn)
	default:
		setText(sStatus, tt.sReadyOut)
	}
}

func saveSetROM(path string, d []byte) {
	if _, err := gameROM(d); err != nil {
		fail(fmt.Sprintf(tt.sNoROM, path))
		return
	}
	sROM, sROMData = path, d
}

// saveTake: a dropped file: the game, Satoru's save, or the other save.
func saveTake(path string) {
	if badExt(path, gameExts, saveExts) {
		return
	}
	d, err := os.ReadFile(path)
	switch {
	case err != nil:
		fail(fmt.Sprintf(t.readErr, path, err))
	case isGame(d):
		saveSetROM(path, d)
	case !sIn || (isSatoruSave(d) && sSav == ""):
		sSav = path
	default:
		sOther, sOtherChosen = path, true
	}
}

func saveDir() string {
	for _, p := range []string{sSav, sOther, sROM} {
		if p != "" {
			return filepath.Dir(p)
		}
	}
	return startDir()
}

func saveCommand(id int) {
	switch id {
	case idSaveIn, idSaveOut:
		if in := id == idSaveIn; in != sIn { // the other save is now another file
			sIn, sOther, sOtherChosen = in, "", false
		}
	case idSaveROM:
		if p := pickFile(tt.pickGame, filterString(gameFilter...), saveDir(), false, ""); p != "" && !badExt(p, gameExts) {
			if d, err := os.ReadFile(p); err != nil {
				fail(fmt.Sprintf(t.readErr, p, err))
			} else {
				saveSetROM(p, d)
			}
		}
	case idSaveSav:
		if p := pickFile(tt.pickSatoruSave, filterString(saveFilter...), saveDir(), sIn, "sav"); p != "" && !badExt(p, saveExts) {
			sSav = p
		}
	case idSaveOther:
		if sIn {
			if p := pickFile(tt.pickPlainIn, filterString(saveFilter...), saveDir(), false, ""); p != "" && !badExt(p, saveExts) {
				sOther, sOtherChosen = p, true
			}
		} else {
			def := sOther
			if def == "" {
				def = filepath.Join(saveDir(), "game.sav")
			}
			if p := pickSave(tt.pickPlainOut, filterString(saveFilter...), def, "sav"); p != "" {
				sOther, sOtherChosen = p, true
			}
		}
	case idSaveGo:
		saveGo()
	}
	saveRefresh()
}

func saveGo() {
	var msg string
	var err error
	if sIn {
		opt := importOptions{clock: checked(sClockBox), deleteStates: checked(sStatesBox)}
		msg, err = importFile(sSav, sROM, sOther, "", opt, time.Now())
	} else {
		if !sOtherChosen { // a name the user did not pick in the save dialog, which asks itself
			if _, e := os.Stat(sOther); e == nil && !ask(fmt.Sprintf(t.exists, sOther)) {
				return
			}
		}
		msg, err = exportFile(sSav, sROM, sOther, checked(sClockBox), time.Now())
	}
	if err != nil {
		fail(err.Error())
		return
	}
	info(msg)
}

// --- advanced mode: the tab "Limits"

var (
	advBox, lStatus uintptr
	lEdits          []uintptr // a field per format, in the order of formats
)

func getText(hwnd uintptr) string {
	buf := make([]uint16, 64)
	getWindowText.Call(hwnd, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
	return syscall.UTF16ToString(buf)
}

func limitsControls(cw, m int) {
	label(fmt.Sprintf(tt.lIntro, maxPatched/mb), m, 12, cw-2*m, 56, font)
	for i, f := range formats {
		y := 76 + i*32
		label(f.label, m, y+3, 220, 20, font)
		lEdits = append(lEdits, control("EDIT", "", wsTabStop|esAutoHScroll|esNumber, wsExClientEdge, m+230, y, 90, 24, 0, font))
		label(fmt.Sprintf(tt.lStandard, limitMB(f.limit)), m+330, y+3, cw-2*m-330, 20, font)
	}
	y := 76 + len(formats)*32 + 12
	control("BUTTON", tt.lApply, wsTabStop, 0, m, y, 200, 34, idLimitsApply, bold)
	button(tt.lReset, m+216, y, 200, 34, idLimitsReset, 0)
	lStatus = label("", m, y+46, cw-2*m, 72, font)
	setRole(lStatus, roleStatus)
}

// limitsFill: the fields show the limits in use.
func limitsFill() {
	for i, h := range lEdits {
		setText(h, fmt.Sprint(limitMB(limitOf(i))))
	}
	if c := changedLimits(); c != "" {
		setText(lStatus, fmt.Sprintf(tt.lDone, c))
	} else {
		setText(lStatus, tt.lResetDone)
	}
}

func limitsCommand(id int) {
	if id == idLimitsReset {
		resetLimits()
	} else {
		var typed []string
		for _, h := range lEdits {
			typed = append(typed, getText(h))
		}
		if bad := setLimits(typed); bad >= 0 {
			fail(fmt.Sprintf(tt.lBad, formats[bad].label, typed[bad], maxPatched/mb))
			return
		}
	}
	limitsFill()
}

// setAdvanced: advanced mode on (after a warning the user has to agree to) or off. On, the tab
// "Limits" exists; off, it is gone and the standard limits are in use again.
func setAdvanced(on bool) {
	if on {
		if !ask(tt.advWarn) {
			setCheck(advBox, false)
			return
		}
		advanced = true // the tile "Limits"
		limitsFill()
		invalidateRect.Call(mainWnd, 0, 1)
		return
	}
	resetLimits()
	advanced = false
	invalidateRect.Call(mainWnd, 0, 1)
	if shown == 3 {
		show(1)
	}
}
