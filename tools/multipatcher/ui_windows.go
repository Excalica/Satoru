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
	destroyWindow  = user32.NewProc("DestroyWindow")
	getDC          = user32.NewProc("GetDC")
	releaseDC      = user32.NewProc("ReleaseDC")
	sysParamsInfo  = user32.NewProc("SystemParametersInfoW")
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

// systemLang: the language Windows shows its own texts in, as its place in langs (English if it is
// none of them).
func systemLang() int {
	id, _, _ := uiLanguage.Call()
	switch id & 0x3FF { // the primary language
	case 0x07:
		return 1 // German
	case 0x0A:
		return 2 // Spanish
	case 0x0C:
		return 3 // French
	case 0x10:
		return 4 // Italian
	}
	return 0
}

func u16(s string) *uint16 { p, _ := syscall.UTF16PtrFromString(s); return p }

var mainWnd uintptr // the window, once it exists: the owner of dialogs and message boxes

func msgBox(msg string, flags uintptr) uintptr {
	r, _, _ := messageBox.Call(mainWnd, uintptr(unsafe.Pointer(u16(msg))), uintptr(unsafe.Pointer(u16(t.title))), flags)
	return r
}

func info(msg string)     { msgBox(msg, 0x40) }             // MB_ICONINFORMATION
func fail(msg string)     { msgBox(msg, 0x10) }             // MB_ICONERROR
func ask(msg string) bool { return msgBox(msg, 0x34) == 6 } // MB_YESNO | MB_ICONWARNING, IDYES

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

// What the dialogs offer: only the file types each place opens (lang.go), no "*.*".
var (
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
	ssNoPrefix, ssOwnerDraw                  = 0x0080, 0x000D // a text shows its "&" (file names)
	lbsNotify, lbsNoIntegralHeight           = 0x0001, 0x0100
	bsDefPushButton                          = 0x0001

	wmDestroy, wmSetFont, wmCommand, wmDropFiles = 0x0002, 0x0030, 0x0111, 0x0233
	wmNotify                                     = 0x004E
	bmGetCheck, bmSetCheck                       = 0x00F0, 0x00F1
	esNumber                                     = 0x2000
	emSetLimitText                               = 0x00C5
	enChange, lbnSelChange                       = 0x0300, 1
	lbAddString, lbResetContent                  = 0x0180, 0x0184
	lbSetCurSel, lbGetCurSel                     = 0x0186, 0x0188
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

// A game of the list: its file, the title Satoru's game list shows for it by itself, the name the
// user gave it instead ("" none), and how many games it is there (a multicart that is split).
type game struct {
	path  string
	data  []byte
	title string
	name  string
	count int
	size  int // of its image in the result
}

func newGame(path string, d []byte) game {
	g := game{path: path, data: d, count: gameCount(d)}
	if img, err := gameImage(d); err == nil {
		g.title, g.size = headerName(img), len(img)
	}
	g.name = fileTitle(path, d)
	return g
}

// shown: the name the list shows for the game: as Satoru's will.
func (g game) shown() string {
	switch {
	case g.count > 1:
		return fmt.Sprintf("%s  (+%d)", g.title, g.count-1)
	case g.name != "":
		return g.name
	}
	return g.title
}

// What the window holds.
var (
	instance                                              uintptr
	font, bold                                            uintptr
	emuEdit, emuNote, list, gamesNote, outEdit, createBtn uintptr
	removeBtn, upBtn, downBtn, status                     uintptr
	nameEdit, nameResetBtn, trBox, trSays                 uintptr
	trFound                                               *trInfo // what the translator has for the files chosen
	trFor                                                 string  // these files
	settingName                                           bool    // the program is writing the name field itself
	emuPath, outPath                                      string
	emuData                                               []byte
	games                                                 []game
	outChosen                                             bool // the user named the result (Save as...)

	// The pages: tiles at the top choose one; each page's controls are shown while it is chosen.
	building = -1 // the page whose controls are being made (-1: belongs to none)
	shown    int
	pages    [pageCount][]uintptr
	lay      layout                 // where everything is, in the language in use (layout.go)
	ctl      = map[string]uintptr{} // the controls by their names in the layout
)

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

// commonControls: the control classes that are comctl32's, with or without the styles.
func commonControls() {
	icc := struct{ size, classes uint32 }{8, 0x4008} // ICC_STANDARD_CLASSES | ICC_TAB_CLASSES
	if comctl32.Load() == nil {
		initControls.Call(uintptr(unsafe.Pointer(&icc)))
	}
}

// gdiMetrics: texts measured in the window's fonts, as the system will draw them (layout.go).
type gdiMetrics struct{}

func fontOf(f int) uintptr { return []uintptr{font, bold, smallBold, titleFont}[f] }

func measure(s string, f, w int, flags uintptr) (int, int) {
	dc, _, _ := getDC.Call(0)
	old, _, _ := selectObject.Call(dc, fontOf(f))
	r := rect{0, 0, int32(w), 0}
	u, _ := syscall.UTF16FromString(s)
	drawText.Call(dc, uintptr(unsafe.Pointer(&u[0])), uintptr(len(u)-1), uintptr(unsafe.Pointer(&r)), flags|dtCalcRect|dtNoPrefix)
	selectObject.Call(dc, old)
	releaseDC.Call(0, dc)
	return int(r.right), int(r.bottom)
}

func (gdiMetrics) width(s string, f int) int {
	w, _ := measure(s, f, 0, dtSingle)
	return w
}

func (gdiMetrics) height(s string, f, w int) int {
	if s == "" {
		return 0
	}
	_, h := measure(s, f, w-2, dtWordBreak|dtExpandTabs) // (as a label breaks its lines)
	return h
}

func (gdiMetrics) line(f int) int {
	_, h := measure("Ag", f, 0, dtSingle)
	return h
}

func control(class, text string, style, exStyle uintptr, b box, id uintptr, f uintptr) uintptr {
	if building >= 0 {
		b.y += headerHeight
	}
	// the theme's look (ui_theme_windows.go): no sunken frames (it draws its own), owner-drawn
	// buttons, check boxes, radio buttons and list lines
	role := roleHint
	var padT, padB int
	exStyle &^= wsExClientEdge
	switch class {
	case "STATIC":
		style |= ssNoPrefix
		if f == bold {
			role = roleHeading
		}
	case "EDIT":
		role = roleField
		// a single-line edit draws its text at its top: the control gets one line's height, in the
		// middle of the field's box, and the theme draws the frame around the whole box
		if h := (gdiMetrics{}).line(fontText) + 2; h < b.h {
			padT = (b.h - h) / 2
			padB = b.h - h - padT
			b.y += padT
			b.h = h
		}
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
		wsChild|wsVisible|style, uintptr(b.x), uintptr(b.y), uintptr(b.w), uintptr(b.h), mainWnd, id, instance, 0)
	sendMessage.Call(hwnd, wmSetFont, f, 1)
	styled(hwnd, role)
	if c := ctls[hwnd]; c != nil {
		c.padTop, c.padBottom = int32(padT), int32(padB)
	}
	if building >= 0 {
		pages[building] = append(pages[building], hwnd)
	}
	return hwnd
}

func setCheck(hwnd uintptr, on bool) { // (owner-drawn: the state is the theme's)
	checks[hwnd] = on
	invalidateRect.Call(hwnd, 0, 1)
}
func checked(hwnd uintptr) bool { return checks[hwnd] }

// show: the controls of page n, and no others.
func show(n int) {
	shown = n
	basePic = nil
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

// windowSize: the window's size for the pages' height, and how much of it is not the pages.
func windowSize() (w, h, around int) {
	r := rect{0, 0, pageW, int32(headerHeight + lay.h)}
	adjustRect.Call(uintptr(unsafe.Pointer(&r)), wsMain|wsClipChildren, 0, wsExAcceptFiles)
	return int(r.right - r.left), int(r.bottom - r.top), int(r.bottom-r.top) - lay.h
}

// workArea: the screen without the taskbar.
func workArea() rect {
	var r rect
	if ok, _, _ := sysParamsInfo.Call(0x0030, 0, uintptr(unsafe.Pointer(&r)), 0); ok == 0 || r.bottom <= r.top { // SPI_GETWORKAREA
		sw, _, _ := systemMetrics.Call(0) // SM_CXSCREEN
		sh, _, _ := systemMetrics.Call(1) // SM_CYSCREEN
		r = rect{0, 0, int32(sw), int32(sh)}
	}
	return r
}

// relayout: the layout for the language in use and the screen's height.
func relayout() {
	lay.h = 0
	_, _, around := windowSize()
	wa := workArea()
	lay = makeLayout(gdiMetrics{}, int(wa.bottom-wa.top)-around-8, tileCount())
}

// makePages: the pages' controls in the language in use, where the layout puts them, and the
// window as tall as they need. At the start, and again when the language changes: the controls
// are made anew, and show what the program holds.
func makePages() {
	keep := map[string]bool{}
	for key, h := range ctl {
		if c := ctls[h]; c != nil && c.role == roleCheck {
			keep[key] = checks[h]
		}
	}
	sel := -1
	if list != 0 {
		sel = selected()
	}
	for h := range ctls {
		destroyWindow.Call(h)
	}
	ctls, checks, ctl = map[uintptr]*ctlInfo{}, map[uintptr]bool{}, map[string]uintptr{}
	pages, lEdits = [pageCount][]uintptr{}, nil

	relayout()
	w, h, _ := windowSize()
	var wr rect
	getWindowRect.Call(mainWnd, uintptr(unsafe.Pointer(&wr)))
	wa := workArea()
	y := int(wr.top)
	if y+h > int(wa.bottom) {
		y = max(int(wa.top), int(wa.bottom)-h)
	}
	setWindowPos.Call(mainWnd, 0, uintptr(wr.left), uintptr(y), uintptr(w), uintptr(h), 0x0014) // SWP_NOZORDER | SWP_NOACTIVATE

	for p, els := range lay.specs {
		building = p
		at := lay.pages[p].boxes
		group := uintptr(0) // (the control after radio buttons starts a new group)
		for _, e := range els {
			switch e.kind {
			case elText:
				f := font
				if e.font == fontBold {
					f = bold
				}
				ctl[e.key] = control("STATIC", e.text, 0, 0, at[e.key], 0, f)
				setRole(ctl[e.key], e.role)
			case elField:
				var style uintptr = esAutoHScroll | esReadOnly
				if e.edit {
					style = esAutoHScroll | wsTabStop
				}
				ctl[e.key] = control("EDIT", "", style, 0, at[e.key], 0, font)
				for _, b := range e.btns {
					ctl[b.key] = control("BUTTON", b.text, wsTabStop|group, 0, at[b.key], uintptr(b.id), font)
					group = 0
				}
			case elList:
				ctl[e.key] = control("LISTBOX", "", wsTabStop|wsVScroll|lbsNotify|lbsNoIntegralHeight, 0, at[e.key], 0, font)
				for _, b := range e.btns {
					ctl[b.key] = control("BUTTON", b.text, wsTabStop, 0, at[b.key], uintptr(b.id), font)
				}
			case elCheck:
				ctl[e.key] = control("BUTTON", e.text, wsTabStop|bsAutoCheckBox, 0, at[e.key], uintptr(e.id), font)
				on, kept := keep[e.key]
				if !kept {
					on = e.on
				}
				setCheck(ctl[e.key], on)
			case elRadios:
				group = wsGroup
				for _, b := range e.btns {
					ctl[b.key] = control("BUTTON", b.text, wsTabStop|bsAutoRadioButton|group, 0, at[b.key], uintptr(b.id), font)
					group = 0
				}
				group = wsGroup
			case elBig:
				ctl[e.key] = control("BUTTON", e.text, wsTabStop, 0, at[e.key], uintptr(e.id), bold)
			case elLimit:
				control("STATIC", e.text, 0, 0, at[e.key+"L"], 0, font)
				ctl[e.key] = control("EDIT", "", wsTabStop|esAutoHScroll|esNumber, 0, at[e.key], 0, font)
				lEdits = append(lEdits, ctl[e.key])
				control("STATIC", e.text2, 0, 0, at[e.key+"S"], 0, font)
			case elButtons:
				for i, b := range e.btns {
					f := font
					if i == 0 {
						f = bold
					}
					ctl[b.key] = control("BUTTON", b.text, wsTabStop, 0, at[b.key], uintptr(b.id), f)
				}
			case elBar:
				ctl[e.key] = control("STATIC", "", ssOwnerDraw, 0, at[e.key], 0, font)
				setRole(ctl[e.key], roleBar)
			}
		}
	}
	building = -1
	basePic = nil // (what of it was painted while the controls were being made)

	emuEdit, emuNote, list, gamesNote = ctl["emuEdit"], ctl["emuNote"], ctl["list"], ctl["gamesNote"]
	outEdit, createBtn, status = ctl["outEdit"], ctl["createBtn"], ctl["status"]
	removeBtn, upBtn, downBtn = ctl["removeBtn"], ctl["upBtn"], ctl["downBtn"]
	nameEdit, nameResetBtn = ctl["nameEdit"], ctl["nameReset"]
	trBox, trSays = ctl["trBox"], ctl["trNote"]
	sendMessage.Call(nameEdit, emSetLimitText, nameMax, 0)
	pROMEdit, pPatch1Edit, pPatch2Edit, pOutEdit = ctl["pROMEdit"], ctl["pPatch1Edit"], ctl["pPatch2Edit"], ctl["pOutEdit"]
	pClearBtn, pFixBox, pUseBox, pGoBtn, pStatus = ctl["pClearBtn"], ctl["pFixBox"], ctl["pUseBox"], ctl["pGoBtn"], ctl["pStatus"]
	advBox = ctl["advBox"]
	sInBtn, sOutBtn, sROMEdit, sROMNote = ctl["sInBtn"], ctl["sOutBtn"], ctl["sROMEdit"], ctl["sROMNote"]
	sSavEdit, sSavNote, sSavHint = ctl["sSavEdit"], ctl["sSavNote"], ctl["sSavHint"]
	sOtherEdit, sOtherHint = ctl["sOtherEdit"], ctl["sOtherHint"]
	sClockBox, sStatesBox, sGoBtn, sStatus = ctl["sClockBox"], ctl["sStatesBox"], ctl["sGoBtn"], ctl["sStatus"]
	lStatus = ctl["lStatus"]
	setCheck(sInBtn, sIn)
	setCheck(sOutBtn, !sIn)
	setCheck(advBox, advanced)
	folderModes()

	limitsFill()
	refresh(sel)
	patchRefresh()
	saveRefresh()
	show(shown)
}

// setLanguage: the window in another language, kept for the next start.
func setLanguage(i int) {
	if i == langNow {
		return
	}
	setLang(i)
	saveSetting("language.txt", langs[i].code)
	makePages()
	redrawAll()
}

// describe: what a game's line in the list says behind its name: the file, the size it takes, and
// what was done to it.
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

// ownNames: the names of the list's games as the user gave them, one per game of Satoru's list;
// nil if no game has one.
func ownNames() []string {
	var all []string
	some := false
	for _, g := range games {
		if g.count == 1 && g.name != "" {
			all, some = append(all, g.name), true
		} else {
			for k := 0; k < max(g.count, 1); k++ {
				all = append(all, "")
			}
		}
	}
	if !some {
		return nil
	}
	return all
}

// nameShow: the name field shows the chosen game's name in Satoru's list.
func nameShow() {
	sel := selected()
	s, on := "", false
	if sel >= 0 && sel < len(games) {
		g := games[sel]
		if g.count > 1 {
			s = t.nameMulti
		} else {
			s, on = g.shown(), true
		}
	}
	if getText(nameEdit) != s {
		settingName = true
		setText(nameEdit, s)
		settingName = false
	}
	sendMessage.Call(nameEdit, 0x00CF, boolParam(!on), 0) // EM_SETREADONLY
	enable(nameResetBtn, on && games[sel].name != "")
}

func boolParam(b bool) uintptr {
	if b {
		return 1
	}
	return 0
}

// nameTyped: the user changed the name field: the chosen game's name (the header's title typed
// again is no name of its own).
func nameTyped() {
	sel := selected()
	if settingName || sel < 0 || sel >= len(games) || games[sel].count > 1 {
		return
	}
	n := cleanName(getText(nameEdit))
	if n == games[sel].title {
		n = ""
	}
	games[sel].name = n
	enable(nameResetBtn, n != "")
	invalidateRect.Call(list, 0, 1)
	refreshStatus()
}

// total: the size of the result, and whether it is to be had.
func total() (int, bool) {
	n := len(emuData)
	for _, g := range games {
		n += g.size
	}
	if names := ownNames(); names != nil && takesNames(emuData) {
		n += len(namesTable(names))
	}
	return n, emuData != nil && len(games) > 0 && n <= maxSize
}

func refreshStatus() {
	n, ok := total()
	enable(createBtn, ok)
	switch {
	case ok && trFound != nil && checked(trBox):
		setText(status, t.trReady)
	case ok && ownNames() != nil && !takesNames(emuData):
		setText(status, fmt.Sprintf(t.ready, sizeText(n))+" "+t.namesOld)
	case ok:
		setText(status, fmt.Sprintf(t.ready, sizeText(n)))
	case n > maxSize:
		setText(status, t.tooBig)
	default:
		setText(status, t.notReady)
	}
}

// refresh: the window shows what is chosen.
func refresh(sel int) {
	if emuData == nil {
		setText(emuEdit, "")
		setText(emuNote, t.emuNone)
	} else {
		setText(emuEdit, emuPath)
		setText(emuNote, emuText(t, emuData))
	}
	sendMessage.Call(list, lbResetContent, 0, 0)
	var paths []string
	for _, g := range games { // (the theme draws the lines from games itself)
		sendMessage.Call(list, lbAddString, 0, uintptr(unsafe.Pointer(u16(g.shown()))))
		paths = append(paths, g.path)
	}
	if sel >= len(games) {
		sel = len(games) - 1
	}
	if sel < 0 && len(games) > 0 {
		sel = 0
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
	enable(removeBtn, len(games) > 0)
	enable(upBtn, len(games) > 1)
	enable(downBtn, len(games) > 1)
	nameShow()
	var data [][]byte // (the translator looks at the whole files: here, not at every key typed as in refreshStatus)
	for _, g := range games {
		data = append(data, g.data)
	}
	var says string
	trFound, says = translation(emuData, data)
	setText(trSays, says)
	enable(trBox, trFound != nil)
	if f := strings.Join(append([]string{emuPath}, paths...), "\n"); f != trFor { // other files: the box as it is best for them
		trFor = f
		setCheck(trBox, trFound != nil && trFound.worth())
	}
	outShow()
	refreshStatus()
	folderRefresh()
}

// outShow: the result's name, unless the user has chosen one: another if the game is to be translated (trName)
func outShow() {
	if !outChosen {
		outPath = ""
		var paths []string
		for _, g := range games {
			paths = append(paths, g.path)
		}
		if len(paths) > 0 {
			outPath = outName(paths, trFound != nil && checked(trBox))
		}
	}
	setText(outEdit, outPath)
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
	case asEmu && isSatoru(d) && holdsTranslation(d):
		fail(fmt.Sprintf(t.trHolds, path))
	case asEmu && isSatoru(d) && holdsGame(d) && shown == pageFolder:
		fail(bulkT().emu)
	case asEmu && isSatoru(d):
		if !holdsGame(d) || ask(fmt.Sprintf(t.holds, path)) {
			emuPath, emuData = path, d
		}
	case asGame && isGame(d):
		if _, err := gameImage(d); err != nil {
			fail(gameError(path, err))
		} else {
			games = append(games, newGame(path, d))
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
	var names []string
	paths := []string{emuPath}
	for _, g := range games {
		data = append(data, g.data)
		names = append(names, g.name)
		paths = append(paths, g.path)
	}
	if in := overwrites(outPath, paths); in != "" {
		fail(fmt.Sprintf(t.outIsIn, in))
		return
	}
	wanted := trFound != nil && checked(trBox)
	if wanted {
		setText(status, t.trReady)
	}
	rom, translated, err := makeROM(emuData, data, names, wanted)
	if err != nil {
		path := ""
		if e, ok := err.(noEndError); ok {
			path = games[e.game].path
		}
		fail(gameError(path, err))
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
	entries := 0 // of Satoru's list: a multicart that is split is its games
	for _, g := range games {
		entries += max(g.count, 1)
	}
	if translated {
		info(fmt.Sprintf(t.done, outPath, sizeText(len(rom))) + "\n\n" + t.trDone + " " + tempoMessage(trFound) + doneNote(emuData))
	} else if entries > 1 {
		info(fmt.Sprintf(t.doneN, outPath, sizeText(len(rom)), entries) + doneNote(emuData))
	} else {
		info(fmt.Sprintf(t.done, outPath, sizeText(len(rom))) + doneNote(emuData))
	}
}

func command(id int) {
	if id >= idModeOne && id <= idFolderGo {
		folderCommand(id)
		return
	}
	if making() {
		return
	}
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
	case idNameReset:
		if sel >= 0 && sel < len(games) {
			games[sel].name = ""
		}
	case idSaveAs:
		def := outPath
		if def == "" {
			def = filepath.Join(startDir(), "game.gba")
		}
		if p := pickOut(def); p != "" {
			outPath, outChosen = p, true
		}
	case idTranslate:
		outShow()
		refreshStatus()
		return
	case idCreate:
		create()
		return
	default:
		return
	}
	refresh(sel)
}

func dropped(hDrop uintptr) {
	if making() {
		dragFinish.Call(hDrop)
		return
	}
	if titleOn {
		titleClose()
	}
	n, _, _ := dragQueryFile.Call(hDrop, 0xFFFFFFFF, 0, 0)
	buf := make([]uint16, 32768)
	for i := uintptr(0); i < n; i++ {
		dragQueryFile.Call(hDrop, i, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
		path := syscall.UTF16ToString(buf)
		if tileOf(shown) == pageBuild && isFolder(path) {
			showBuild(true)
			folderTake(path)
			continue
		}
		switch shown {
		case pagePatch:
			patchTake(path)
		case pageSave:
			saveTake(path)
		case pageLimits: // the limits take no files
		case pageFolder:
			take(path, true, false)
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
		switch code := wParam >> 16 & 0xFFFF; {
		case lParam == 0:
		case code == lbnSelChange && lParam == list:
			nameShow()
			return 0
		case code == enChange && lParam == nameEdit:
			nameTyped()
			return 0
		case code == 0 && lParam != list: // BN_CLICKED of a button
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
	case wmRButtonDown:
		if titleOn {
			titleClose()
		} else if onLogo(lParam) {
			step(true)
		}
		return 0
	case wmMouseMove:
		mouse(under(int(int16(lParam)), int(int16(lParam>>16))))
		return 0
	case wmMouseLeave:
		mouse(-1)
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
	case wmFolder:
		folderTold()
		return 0
	case wmClose:
		if folderClose() {
			return 0
		}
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
	if i := langByCode(loadSetting("language.txt")); i >= 0 { // the language chosen in the window before
		setLang(i)
	}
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
	// The window is as tall as its pages in the language in use (makePages sets that again), in the
	// middle of the screen.
	relayout()
	w, h, _ := windowSize()
	wa := workArea()
	x, y := (int(wa.left+wa.right)-w)/2, (int(wa.top+wa.bottom)-h)/2
	x, y = max(x, int(wa.left)), max(y, int(wa.top))
	mainWnd, _, _ = createWindow.Call(wsExAcceptFiles, uintptr(unsafe.Pointer(className)), uintptr(unsafe.Pointer(u16(programName(t)))),
		wsMain|wsClipChildren, uintptr(x), uintptr(y), uintptr(w), uintptr(h), 0, 0, instance, 0)
	if mainWnd == 0 {
		return 1
	}
	darkTitle(mainWnd)
	// The pages are chosen with the tiles at the top (ui_theme_windows.go: paint, click).

	// Files given: a patch among them means patching (the ROM with it is the one to patch), a
	// folder all the games in it.
	first := pageBuild
	for _, a := range args {
		if d, err := os.ReadFile(a); err == nil && patchKind(d) != "" {
			first = pagePatch
		} else if isFolder(a) {
			first, folderOn = pageFolder, true
		}
	}
	shown = first
	makePages()
	for _, a := range args {
		switch {
		case first == pagePatch:
			patchTake(a)
		case isFolder(a):
			folderTake(a)
		default:
			take(a, true, first != pageFolder)
		}
	}
	refresh(len(games) - 1)
	patchRefresh()
	saveRefresh()
	showWindow.Call(mainWnd, 5) // SW_SHOW
	updateWindow.Call(mainWnd)

	var msg msgT
	for {
		r, _, _ := getMessage.Call(uintptr(unsafe.Pointer(&msg)), 0, 0, 0)
		if int32(r) <= 0 {
			break
		}
		if msg.message == wmKeyDown && key(msg.hwnd, msg.wParam) {
			continue
		}
		if d, _, _ := isDialogMsg.Call(mainWnd, uintptr(unsafe.Pointer(&msg))); d == 0 { // Tab between the controls
			translateMsg.Call(uintptr(unsafe.Pointer(&msg)))
			dispatchMsg.Call(uintptr(unsafe.Pointer(&msg)))
		}
	}
	return 0
}

// --- the page "Patch ROM"

var (
	pROMEdit, pPatch1Edit, pPatch2Edit, pOutEdit uintptr
	pClearBtn, pFixBox, pUseBox, pGoBtn, pStatus uintptr
	pROM, pOut                                   string
	pPatch                                       [2]string // the paths; "" none
	pKind                                        [2]string // "IPS", ...
	pOutChosen                                   bool
)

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
			games = append(games, newGame(pOut, rom))
			refresh(len(games) - 1)
		}
	}
	info(msg)
}

// --- the page "Saves"

var (
	sInBtn, sOutBtn, sROMEdit, sROMNote, sSavEdit, sSavNote, sSavHint uintptr
	sOtherEdit, sOtherHint, sClockBox, sStatesBox, sGoBtn, sStatus    uintptr
	sROM, sSav, sOther                                                string
	sROMData                                                          []byte
	sIn                                                               = true // into Satoru; false: out of it
	sOtherChosen                                                      bool
)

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

// --- advanced mode: the page "Limits"

var (
	advBox, lStatus uintptr
	lEdits          []uintptr // a field per format, in the order of formats
)

func getText(hwnd uintptr) string {
	buf := make([]uint16, 128)
	getWindowText.Call(hwnd, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
	return syscall.UTF16ToString(buf)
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

// setAdvanced: advanced mode on (after a warning the user has to agree to) or off. On, the page
// "Limits" exists; off, it is gone and the standard limits are in use again. The header makes room
// for the fourth tile (the title, the language chips).
func setAdvanced(on bool) {
	if on {
		if !ask(tt.advWarn) {
			setCheck(advBox, false)
			return
		}
		advanced = true // the tile "Limits"
		limitsFill()
	} else {
		resetLimits()
		advanced = false
		if shown == pageLimits {
			show(pagePatch)
		}
	}
	h := makeLayout(gdiMetrics{}, 0, tileCount())
	lay.slot, lay.titleFont, lay.chips = h.slot, h.titleFont, h.chips
	invalidateRect.Call(mainWnd, 0, 1)
}
