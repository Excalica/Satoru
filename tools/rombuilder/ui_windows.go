//go:build windows

package main

import (
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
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
	enableWindow   = user32.NewProc("EnableWindow")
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
func dialog(save bool, title string, filter *uint16, dir, def string, flags uint32) []uint16 {
	buf := make([]uint16, 32768)
	copy(buf, syscall.StringToUTF16(def))
	o := openFileName{owner: mainWnd, filter: filter, file: &buf[0], maxFile: uint32(len(buf)), title: u16(title),
		flags: flags | ofnExplorer | ofnHideReadOnly | ofnNoChangeDir | ofnPathMustExist}
	if dir != "" {
		o.initialDir = u16(dir)
	}
	if save {
		o.defExt = u16("gba")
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
	buf := dialog(false, t.pickEmu, filterString("Satoru (*.gba)", "*.gba", "*.*", "*.*"), dir, "", ofnFileMustExist)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

func pickGames(dir string) []string {
	buf := dialog(false, t.pickGames, filterString("Game Boy (*.gb;*.gbc;*.sgb;*.cgb)", "*.gb;*.gbc;*.sgb;*.cgb", "*.*", "*.*"),
		dir, "", ofnFileMustExist|ofnAllowMulti)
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
	buf := dialog(true, t.pickOut, filterString("GBA ROM (*.gba)", "*.gba"), filepath.Dir(def), filepath.Base(def), ofnOverwritePrompt)
	if buf == nil {
		return ""
	}
	return syscall.UTF16ToString(buf)
}

// --- the window

const (
	wsChild, wsVisible, wsTabStop, wsVScroll = 0x40000000, 0x10000000, 0x00010000, 0x00200000
	wsMain                                   = 0x00CA0000 // caption, system menu, minimise box: not sizable
	wsExClientEdge, wsExAcceptFiles          = 0x00000200, 0x00000010
	esAutoHScroll, esReadOnly                = 0x0080, 0x0800
	lbsNotify, lbsNoIntegralHeight           = 0x0001, 0x0100
	bsDefPushButton                          = 0x0001

	wmDestroy, wmSetFont, wmCommand, wmDropFiles = 0x0002, 0x0030, 0x0111, 0x0233
	lbAddString, lbResetContent                  = 0x0180, 0x0184
	lbSetCurSel, lbGetCurSel                     = 0x0186, 0x0188

	idChoose, idAdd, idRemove, idUp, idDown, idSaveAs, idCreate = 101, 102, 103, 104, 105, 106, 107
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
	f, err := os.CreateTemp("", "satoru-rom-builder-*.manifest")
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
	icc := struct{ size, classes uint32 }{8, 0x4000} // ICC_STANDARD_CLASSES
	if comctl32.Load() == nil {
		initControls.Call(uintptr(unsafe.Pointer(&icc)))
	}
}

func control(class, text string, style, exStyle uintptr, x, y, w, h int, id uintptr, f uintptr) uintptr {
	hwnd, _, _ := createWindow.Call(exStyle, uintptr(unsafe.Pointer(u16(class))), uintptr(unsafe.Pointer(u16(text))),
		wsChild|wsVisible|style, uintptr(x), uintptr(y), uintptr(w), uintptr(h), mainWnd, id, instance, 0)
	sendMessage.Call(hwnd, wmSetFont, f, 1)
	return hwnd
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
		take(syscall.UTF16ToString(buf), true, true)
	}
	dragFinish.Call(hDrop)
	refresh(len(games) - 1)
}

func wndProc(hwnd uintptr, msg uint32, wParam, lParam uintptr) uintptr {
	switch msg {
	case wmCommand:
		if wParam>>16 == 0 && lParam != 0 { // BN_CLICKED of a control
			command(int(wParam & 0xFFFF))
			return 0
		}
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
	themed()
	instance, _, _ = moduleHandle.Call(0)
	newFont := func(height, weight uintptr) uintptr {
		f, _, _ := createFont.Call(height, 0, 0, 0, weight, 0, 0, 0, 1, 0, 0, 5, 0, uintptr(unsafe.Pointer(u16("Segoe UI"))))
		return f
	}
	font, bold = newFont(^uintptr(14), 400), newFont(^uintptr(15), 700) // -15, -16 pixels

	className := u16("SatoruRomBuilder")
	cursor, _, _ := loadCursor.Call(0, 32512) // IDC_ARROW
	// The program's own icon (resource 1, linked in by build.sh); Windows picks the small size from
	// it. A plain go build has no resources and shows the system's.
	icon, _, _ := loadIcon.Call(instance, 1)
	if icon == 0 {
		icon, _, _ = loadIcon.Call(0, 32512) // IDI_APPLICATION
	}
	wc := wndClassEx{wndProc: syscall.NewCallback(wndProc), instance: instance, icon: icon, cursor: cursor,
		background: 16, className: className} // COLOR_BTNFACE + 1
	wc.size = uint32(unsafe.Sizeof(wc))
	if a, _, _ := registerClass.Call(uintptr(unsafe.Pointer(&wc))); a == 0 {
		return 1
	}
	const cw, ch = 640, 560 // the client area
	r := rect{0, 0, cw, ch}
	adjustRect.Call(uintptr(unsafe.Pointer(&r)), wsMain, 0, wsExAcceptFiles)
	w, h := int(r.right-r.left), int(r.bottom-r.top)
	sw, _, _ := systemMetrics.Call(0) // SM_CXSCREEN
	sh, _, _ := systemMetrics.Call(1) // SM_CYSCREEN
	x, y := (int(sw)-w)/2, (int(sh)-h)/2
	if x < 0 || y < 0 {
		x, y = 0, 0
	}
	mainWnd, _, _ = createWindow.Call(wsExAcceptFiles, uintptr(unsafe.Pointer(className)), uintptr(unsafe.Pointer(u16(t.title))),
		wsMain, uintptr(x), uintptr(y), uintptr(w), uintptr(h), 0, 0, instance, 0)
	if mainWnd == 0 {
		return 1
	}

	// The texts get room for a second line: a hint cut off in the middle is not read either.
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

	for _, a := range args {
		take(a, true, true)
	}
	refresh(len(games) - 1)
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
