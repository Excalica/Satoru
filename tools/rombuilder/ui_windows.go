//go:build windows

package main

import (
	"os"
	"path/filepath"
	"syscall"
	"unsafe"
)

// Windows: the system's file dialogs (comdlg32) and message boxes (user32), called directly, so
// the program is one .exe with nothing to install.
const hasDialogs = true

var (
	comdlg32        = syscall.NewLazyDLL("comdlg32.dll")
	user32          = syscall.NewLazyDLL("user32.dll")
	kernel32        = syscall.NewLazyDLL("kernel32.dll")
	getOpenFileName = comdlg32.NewProc("GetOpenFileNameW")
	getSaveFileName = comdlg32.NewProc("GetSaveFileNameW")
	messageBox      = user32.NewProc("MessageBoxW")
	uiLanguage      = kernel32.NewProc("GetUserDefaultUILanguage")
)

func language() *texts {
	if id, _, _ := uiLanguage.Call(); id&0x3FF == 0x07 { // LANG_GERMAN
		return &de
	}
	return &en
}

func box(msg string, flags uintptr) uintptr {
	m, _ := syscall.UTF16PtrFromString(msg)
	c, _ := syscall.UTF16PtrFromString(t.title)
	r, _, _ := messageBox.Call(0, uintptr(unsafe.Pointer(m)), uintptr(unsafe.Pointer(c)), flags)
	return r
}

func info(msg string)     { box(msg, 0x40) }             // MB_ICONINFORMATION
func fail(msg string)     { box(msg, 0x10) }             // MB_ICONERROR
func ask(msg string) bool { return box(msg, 0x34) == 6 } // MB_YESNO | MB_ICONWARNING, IDYES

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
	tp, _ := syscall.UTF16PtrFromString(title)
	ext, _ := syscall.UTF16PtrFromString("gba")
	o := openFileName{filter: filter, file: &buf[0], maxFile: uint32(len(buf)), title: tp,
		flags: flags | ofnExplorer | ofnHideReadOnly | ofnNoChangeDir | ofnPathMustExist}
	if dir != "" {
		o.initialDir, _ = syscall.UTF16PtrFromString(dir)
	}
	if save {
		o.defExt = ext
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

func pickEmu() string {
	buf := dialog(false, t.pickEmu, filterString("Satoru (*.gba)", "*.gba", "*.*", "*.*"), exeDir(), "", ofnFileMustExist)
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
