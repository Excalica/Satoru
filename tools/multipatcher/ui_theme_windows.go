//go:build windows

package main

import (
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"unsafe"
)

// The window in the style of Satoru's own menu: dark, the logo and three coloured tiles at the top
// (instead of tabs), the steps on cards, and the colours of one of Satoru's menu designs, chosen
// with the swatches under the title and kept for the next start; beside the swatches the
// languages, a chip each. Everything is drawn here with
// GDI: the window paints its background, header, tiles and cards (WM_PAINT); labels, fields and
// the list get their colours from the WM_CTLCOLOR* messages; buttons, check boxes and the list's
// lines are owner-drawn (WM_DRAWITEM).

var (
	uxtheme = syscall.NewLazyDLL("uxtheme.dll")
	dwmapi  = syscall.NewLazyDLL("dwmapi.dll")

	beginPaint      = user32.NewProc("BeginPaint")
	endPaint        = user32.NewProc("EndPaint")
	invalidateRect  = user32.NewProc("InvalidateRect")
	fillRect        = user32.NewProc("FillRect")
	drawText        = user32.NewProc("DrawTextW")
	getClientRect   = user32.NewProc("GetClientRect")
	getWindowRect   = user32.NewProc("GetWindowRect")
	screenToClient  = user32.NewProc("ScreenToClient")
	isWindowVisible = user32.NewProc("IsWindowVisible")
	isWindowEnabled = user32.NewProc("IsWindowEnabled")
	createSolid     = gdi32.NewProc("CreateSolidBrush")
	createPen       = gdi32.NewProc("CreatePen")
	extCreatePen    = gdi32.NewProc("ExtCreatePen")
	deleteObject    = gdi32.NewProc("DeleteObject")
	selectObject    = gdi32.NewProc("SelectObject")
	roundRectProc   = gdi32.NewProc("RoundRect")
	polylineProc    = gdi32.NewProc("Polyline")
	setTextColor    = gdi32.NewProc("SetTextColor")
	setBkMode       = gdi32.NewProc("SetBkMode")
	setBkColor      = gdi32.NewProc("SetBkColor")
	createCompDC    = gdi32.NewProc("CreateCompatibleDC")
	createCompBmp   = gdi32.NewProc("CreateCompatibleBitmap")
	bitBlt          = gdi32.NewProc("BitBlt")
	deleteDC        = gdi32.NewProc("DeleteDC")
	setWindowTheme  = uxtheme.NewProc("SetWindowTheme")
	dwmSetAttribute = dwmapi.NewProc("DwmSetWindowAttribute")
)

const (
	wmPaint, wmEraseBkgnd, wmLButtonDown  = 0x000F, 0x0014, 0x0201
	wmDrawItem, wmMeasureItem             = 0x002B, 0x002C
	wmCtlColorEdit, wmCtlColorListBox     = 0x0133, 0x0134
	wmCtlColorBtn, wmCtlColorStatic       = 0x0135, 0x0138
	bsOwnerDraw                           = 0x000B
	lbsOwnerDrawFixed, lbsHasStrings      = 0x0010, 0x0040
	lbGetText                             = 0x0189
	emSetMargins                          = 0x00D3
	odsSelected, odsDisabled, odsFocus    = 0x0001, 0x0004, 0x0010
	dtLeft, dtCenter, dtVCenter, dtSingle = 0x0000, 0x0001, 0x0004, 0x0020
	dtEndEllipsis, dtNoPrefix             = 0x8000, 0x0800
	dtWordBreak, dtExpandTabs, dtCalcRect = 0x0010, 0x0040, 0x0400
	wsClipChildren                        = 0x02000000
)

type ctlInfo struct {
	role int
	page int
	// a field: how much higher and lower its frame reaches than the control, which is one line of
	// text high, so that a single-line edit shows its text in the middle of the frame
	padTop, padBottom int32
}

var (
	ctls      = map[uintptr]*ctlInfo{}
	checks    = map[uintptr]bool{} // the state of the owner-drawn check boxes and radio buttons
	design    int                  // index into designs
	brushes   = map[uint32]uintptr{}
	titleFont uintptr
	smallBold uintptr
	advanced  bool // the tile "Limits" is there
)

// --- colours

func rgb(r, g, b uint32) uint32 { return r | g<<8 | b<<16 }

func mix(a, b uint32, f float64) uint32 {
	c := func(s uint) uint32 {
		x, y := float64(a>>s&255), float64(b>>s&255)
		return uint32(x+(y-x)*f+0.5) << s
	}
	return c(0) | c(8) | c(16)
}

func accent() uint32 { return designs[design].save[0] }
func colBg() uint32  { return mix(rgb(0x13, 0x14, 0x1b), accent(), 0.05) }
func colCard() uint32 {
	return mix(rgb(0x1c, 0x1f, 0x2b), accent(), 0.07)
}
func colField() uint32  { return rgb(0x10, 0x12, 0x19) }
func colBorder() uint32 { return mix(rgb(0x2c, 0x31, 0x45), accent(), 0.12) }
func colText() uint32   { return rgb(0xee, 0xf1, 0xfa) }
func colHint() uint32   { return rgb(0x8a, 0x92, 0xae) }
func colNote() uint32   { return rgb(0xa8, 0xb0, 0xc8) }
func colOK() uint32     { return rgb(0x5e, 0xd6, 0x92) }
func colButton() uint32 { return mix(rgb(0x2a, 0x30, 0x47), accent(), 0.15) }

// pageColour: the tile colour of a page (its big button, its check boxes).
func pageColour(page int) [2]uint32 {
	d := designs[design]
	return [][2]uint32{d.build, d.patch, d.save, d.misc}[page]
}

func brush(c uint32) uintptr {
	if b, ok := brushes[c]; ok {
		return b
	}
	b, _, _ := createSolid.Call(uintptr(c))
	brushes[c] = b
	return b
}

// --- the chosen design and language, kept in the user's settings folder

func settingFile(name string) string {
	dir, err := os.UserConfigDir()
	if err != nil {
		return ""
	}
	return filepath.Join(dir, "Satoru-Multi-Patcher", name)
}

func loadSetting(name string) string {
	if f := settingFile(name); f != "" {
		if b, err := os.ReadFile(f); err == nil {
			return strings.TrimSpace(string(b))
		}
	}
	return ""
}

func saveSetting(name, value string) {
	if f := settingFile(name); f != "" {
		os.MkdirAll(filepath.Dir(f), 0o755)
		os.WriteFile(f, []byte(value+"\n"), 0o644)
	}
}

func loadDesign() {
	name := loadSetting("design.txt")
	for i, d := range designs {
		if strings.EqualFold(d.name, name) {
			design = i
		}
	}
}

func setDesign(i int) {
	if i == design {
		return
	}
	design = i
	for c, b := range brushes {
		deleteObject.Call(b)
		delete(brushes, c)
	}
	saveSetting("design.txt", designs[i].name)
	redrawAll()
}

func redrawAll() {
	invalidateRect.Call(mainWnd, 0, 1)
	for h := range ctls {
		invalidateRect.Call(h, 0, 1)
	}
}

// --- controls

// styled: a control the theme takes over: its role, the page it belongs to, and no system look
// (its colours then come from WM_CTLCOLOR*).
func styled(hwnd uintptr, role int) {
	ctls[hwnd] = &ctlInfo{role: role, page: building}
	empty := u16("")
	setWindowTheme.Call(hwnd, uintptr(unsafe.Pointer(empty)), uintptr(unsafe.Pointer(empty)))
	if role == roleField {
		sendMessage.Call(hwnd, emSetMargins, 3, 8|8<<16) // EC_LEFTMARGIN | EC_RIGHTMARGIN
	}
}

func setRole(hwnd uintptr, role int) {
	if c := ctls[hwnd]; c != nil {
		c.role = role
	}
}

// darkTitle: the window's title bar dark too (Windows 10 2004 and later; earlier ones ignore it).
func darkTitle(hwnd uintptr) {
	on := int32(1)
	if r, _, _ := dwmSetAttribute.Call(hwnd, 20, uintptr(unsafe.Pointer(&on)), 4); r != 0 {
		dwmSetAttribute.Call(hwnd, 19, uintptr(unsafe.Pointer(&on)), 4)
	}
}

func clientRectOf(hwnd uintptr) rect {
	var r rect
	getWindowRect.Call(hwnd, uintptr(unsafe.Pointer(&r)))
	screenToClient.Call(mainWnd, uintptr(unsafe.Pointer(&r.left)))
	screenToClient.Call(mainWnd, uintptr(unsafe.Pointer(&r.right)))
	return r
}

// onCard: whether a control lies on one of its page's cards (its background is then the card's).
func onCard(hwnd uintptr) bool {
	c := ctls[hwnd]
	if c == nil || c.page < 0 {
		return false
	}
	r := clientRectOf(hwnd)
	for _, k := range lay.pages[c.page].cards {
		if int(r.top) >= k[0]+headerHeight && int(r.bottom) <= k[1]+headerHeight {
			return true
		}
	}
	return false
}

// ctlColor: the colours of a label, field or list (WM_CTLCOLOR*).
func ctlColor(dc, hwnd uintptr) uintptr {
	c := ctls[hwnd]
	bg := colBg()
	if onCard(hwnd) {
		bg = colCard()
	}
	fg := colHint()
	if c != nil {
		switch c.role {
		case roleHeading:
			fg = colText()
		case roleNote:
			fg = colNote()
		case roleStatus:
			fg = colNote()
		case roleField:
			fg, bg = colText(), colField()
		case roleCheck, roleRadio:
			fg = colText()
		}
	}
	setTextColor.Call(dc, uintptr(fg))
	setBkColor.Call(dc, uintptr(bg))
	return brush(bg)
}

// --- drawing helpers

func roundRect(dc uintptr, r rect, radius int, fill, border uint32) {
	pen, _, _ := createPen.Call(0, 1, uintptr(border))
	op, _, _ := selectObject.Call(dc, pen)
	ob, _, _ := selectObject.Call(dc, brush(fill))
	roundRectProc.Call(dc, uintptr(r.left), uintptr(r.top), uintptr(r.right), uintptr(r.bottom), uintptr(radius), uintptr(radius))
	selectObject.Call(dc, ob)
	selectObject.Call(dc, op)
	deleteObject.Call(pen)
}

func fill(dc uintptr, r rect, c uint32) {
	fillRect.Call(dc, uintptr(unsafe.Pointer(&r)), brush(c))
}

func text(dc uintptr, s string, r rect, f uintptr, c uint32, flags uintptr) {
	of, _, _ := selectObject.Call(dc, f)
	setBkMode.Call(dc, 1) // TRANSPARENT
	setTextColor.Call(dc, uintptr(c))
	u, _ := syscall.UTF16FromString(s)
	drawText.Call(dc, uintptr(unsafe.Pointer(&u[0])), uintptr(len(u)-1), uintptr(unsafe.Pointer(&r)), flags|dtNoPrefix)
	selectObject.Call(dc, of)
}

type point struct{ x, y int32 }

// lines: a thick white line through the points, with round ends (the tiles' pictures).
func lines(dc uintptr, w int, c uint32, pts ...point) {
	lb := struct {
		style uint32
		color uint32
		hatch uintptr
	}{0, c, 0}
	pen, _, _ := extCreatePen.Call(0x00010000|0x0000|0x0000, uintptr(w), uintptr(unsafe.Pointer(&lb)), 0, 0) // PS_GEOMETRIC, round caps and joins
	op, _, _ := selectObject.Call(dc, pen)
	polylineProc.Call(dc, uintptr(unsafe.Pointer(&pts[0])), uintptr(len(pts)))
	selectObject.Call(dc, op)
	deleteObject.Call(pen)
}

// --- the window's own painting: background, header, tiles, cards, the fields' frames

func tileCount() int {
	if advanced {
		return 4
	}
	return 3
}

func tileRect(i, cw int) rect {
	n := tileCount()
	x := cw - 16 - n*lay.slot + i*lay.slot
	return rect{int32(x), 0, int32(x + lay.slot), headerHeight - 6}
}

func swatchRect(i int) rect {
	x := titleX + i*swatchStep
	return rect{int32(x), swatchY, int32(x + swatchSize), swatchY + swatchSize}
}

func chipRect(i int) rect {
	c := lay.chips[i]
	return rect{int32(c.x), int32(c.y), int32(c.x + c.w), int32(c.y + c.h)}
}

func paint(hwnd uintptr) {
	var ps [72]byte // PAINTSTRUCT
	dc0, _, _ := beginPaint.Call(hwnd, uintptr(unsafe.Pointer(&ps[0])))
	var cr rect
	getClientRect.Call(hwnd, uintptr(unsafe.Pointer(&cr)))
	cw, ch := int(cr.right), int(cr.bottom)
	dc, _, _ := createCompDC.Call(dc0)
	bmp, _, _ := createCompBmp.Call(dc0, uintptr(cw), uintptr(ch))
	ob, _, _ := selectObject.Call(dc, bmp)

	fill(dc, cr, colBg())
	d := designs[design]

	// the logo: the S of the menu, 3x5 blocks in the design's two logo colours
	shape := []int{1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2}
	for i, s := range shape {
		if s != 0 {
			x, y := 18+(i%3)*10, 14+(i/3)*10
			fill(dc, rect{int32(x), int32(y), int32(x + 8), int32(y + 8)}, d.logo[s-1])
		}
	}
	text(dc, t.title, rect{titleX, 10, tileRect(0, cw).left - 6, 40}, fontOf(lay.titleFont), colText(), dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
	// the designs: a swatch each (its logo colours), the chosen one framed
	for i, x := range designs {
		r := swatchRect(i)
		if i == design {
			roundRect(dc, rect{r.left - 3, r.top - 3, r.right + 3, r.bottom + 3}, 6, colBg(), colText())
		}
		fill(dc, rect{r.left, r.top, r.right, r.top + swatchSize/2}, x.logo[0])
		fill(dc, rect{r.left, r.top + swatchSize/2, r.right, r.bottom}, x.logo[1])
	}
	// the languages: a chip each, the one in use framed like the chosen design
	for i, l := range langs {
		r := chipRect(i)
		fc, bc, tc := colField(), colBorder(), colHint()
		if i == langNow {
			fc, bc, tc = mix(colBg(), accent(), 0.35), colText(), colText()
		}
		roundRect(dc, r, 8, fc, bc)
		text(dc, l.code, r, smallBold, tc, dtCenter|dtSingle|dtVCenter)
	}

	// the tiles: a rounded square with its lower edge darker, a picture, the name under it
	for i := 0; i < tileCount(); i++ {
		tr := tileRect(i, cw)
		c := pageColour(i)
		top, bot := c[0], c[1]
		if i != shown {
			top, bot = mix(top, colBg(), 0.45), mix(bot, colBg(), 0.45)
		}
		x := (tr.left + tr.right - tileSize) / 2
		r := rect{x, tileTop, x + tileSize, tileTop + tileSize}
		roundRect(dc, r, 14, bot, bot)
		roundRect(dc, rect{r.left, r.top, r.right, r.bottom - 4}, 14, top, top)
		icon(dc, i, int(x)+tileSize/2, tileTop+tileSize/2-2)
		nc := colHint()
		if i == shown {
			nc = colText()
		}
		text(dc, tileNames()[i], rect{tr.left, tileTop + tileSize + 4, tr.right, tileTop + tileSize + 24}, smallBold, nc, dtCenter|dtSingle|dtVCenter)
		if i == shown {
			fill(dc, rect{tr.left + 8, headerHeight - 9, tr.right - 8, headerHeight - 6}, accent())
		}
	}
	fill(dc, rect{16, headerHeight - 6, int32(cw - 16), headerHeight - 5}, colBorder())

	// the cards of the page shown, and the frames of its fields and list
	for _, k := range lay.pages[shown].cards {
		roundRect(dc, rect{cardX, int32(k[0] + headerHeight), int32(cw - cardX), int32(k[1] + headerHeight)}, 14, colCard(), colBorder())
	}
	for h, c := range ctls {
		if c.page != shown || c.role != roleField {
			continue
		}
		if v, _, _ := isWindowVisible.Call(h); v == 0 {
			continue
		}
		r := clientRectOf(h)
		roundRect(dc, rect{r.left - 4, r.top - 3 - c.padTop, r.right + 4, r.bottom + 3 + c.padBottom}, 10, colField(), colBorder())
	}

	bitBlt.Call(dc0, 0, 0, uintptr(cw), uintptr(ch), dc, 0, 0, 0x00CC0020) // SRCCOPY
	selectObject.Call(dc, ob)
	deleteObject.Call(bmp)
	deleteDC.Call(dc)
	endPaint.Call(hwnd, uintptr(unsafe.Pointer(&ps[0])))
}

// icon: the picture on tile i, centred on (x, y): a ROM with an arrow into it, a plaster, two
// arrows (a save goes both ways), sliders (the limits).
func icon(dc uintptr, i, x, y int) {
	p := func(dx, dy int) point { return point{int32(x + dx), int32(y + dy)} }
	w := rgb(255, 255, 255)
	switch i {
	case 0:
		lines(dc, 3, w, p(-7, -10), p(7, -10), p(7, 10), p(-7, 10), p(-7, -10))
		lines(dc, 3, w, p(0, -5), p(0, 4))
		lines(dc, 3, w, p(-4, 1), p(0, 5), p(4, 1))
	case 1:
		lines(dc, 3, w, p(-9, 4), p(4, -9), p(9, -4), p(-4, 9), p(-9, 4))
		lines(dc, 2, w, p(-1, -1), p(1, 1))
	case 2:
		lines(dc, 3, w, p(-8, -4), p(8, -4))
		lines(dc, 3, w, p(4, -8), p(8, -4), p(4, 0))
		lines(dc, 3, w, p(8, 5), p(-8, 5))
		lines(dc, 3, w, p(-4, 1), p(-8, 5), p(-4, 9))
	case 3:
		for k, at := range []int{-3, 4, -1} {
			yy := -7 + k*7
			lines(dc, 2, w, p(-9, yy), p(9, yy))
			lines(dc, 5, w, p(at, yy), p(at, yy))
		}
	}
}

// click: a click on the window itself: a tile shows its page, a swatch takes its design.
func click(lParam uintptr) {
	x, y := int(int16(lParam)), int(int16(lParam>>16))
	var cr rect
	getClientRect.Call(mainWnd, uintptr(unsafe.Pointer(&cr)))
	for i := 0; i < tileCount(); i++ {
		r := tileRect(i, int(cr.right))
		if x >= int(r.left) && x < int(r.right) && y >= int(r.top) && y < int(r.bottom) {
			if i != shown {
				show(i)
			}
			return
		}
	}
	for i := range designs {
		r := swatchRect(i)
		if x >= int(r.left)-2 && x < int(r.right)+2 && y >= int(r.top)-2 && y < int(r.bottom)+2 {
			setDesign(i)
			return
		}
	}
	for i := range langs {
		r := chipRect(i)
		if x >= int(r.left)-1 && x < int(r.right)+1 && y >= int(r.top)-1 && y < int(r.bottom)+1 {
			setLanguage(i)
			return
		}
	}
}

// --- owner-drawn buttons, check boxes, radio buttons and the list's lines

// drawItemStruct: DRAWITEMSTRUCT
type drawItemStruct struct {
	ctlType, ctlID, itemID, itemAction, itemState uint32
	hwndItem, hDC                                 uintptr
	rc                                            rect
	itemData                                      uintptr
}

// measureItemStruct: MEASUREITEMSTRUCT
type measureItemStruct struct {
	ctlType, ctlID, itemID, itemWidth, itemHeight uint32
	itemData                                      uintptr
}

func windowText(hwnd uintptr) string {
	buf := make([]uint16, 512)
	getWindowText.Call(hwnd, uintptr(unsafe.Pointer(&buf[0])), uintptr(len(buf)))
	return syscall.UTF16ToString(buf)
}

func drawItem(lParam uintptr) {
	di := *(**drawItemStruct)(unsafe.Pointer(&lParam)) // (lParam points to it; vet-clean)
	c := ctls[di.hwndItem]
	if c == nil {
		return
	}
	dc, r := di.hDC, di.rc
	bg := colBg()
	if onCard(di.hwndItem) {
		bg = colCard()
	}
	disabled := di.itemState&odsDisabled != 0
	switch c.role {
	case roleField: // a line of the games list: a chip like Satoru's game list, the text
		fill(dc, r, colField())
		if int32(di.itemID) < 0 {
			return
		}
		if int(di.itemID) >= len(games) {
			return
		}
		g := games[di.itemID]
		fg, fg2 := colText(), colHint()
		if di.itemState&odsSelected != 0 {
			roundRect(dc, rect{r.left + 2, r.top + 1, r.right - 2, r.bottom - 1}, 8, mix(colField(), accent(), 0.45), mix(colField(), accent(), 0.45))
			fg, fg2 = rgb(255, 255, 255), mix(colNote(), rgb(255, 255, 255), 0.4)
		}
		d := designs[design]
		cy := (r.top + r.bottom) / 2
		fill(dc, rect{r.left + 8, cy - 4, r.left + 16, cy + 1}, d.logo[0])
		fill(dc, rect{r.left + 8, cy + 1, r.left + 16, cy + 4}, d.logo[1])
		// the name as Satoru's list will show it, then the file and its size
		name := g.shown()
		text(dc, name, rect{r.left + 24, r.top, r.right - 6, r.bottom}, font, fg, dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
		x := r.left + 24 + int32(max(gdiMetrics{}.width(name, fontText)+16, 210))
		if x < r.right-40 {
			text(dc, describe(g), rect{x, r.top, r.right - 6, r.bottom}, font, fg2, dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
		}
	case roleCheck, roleRadio:
		fill(dc, r, bg)
		on := checks[di.hwndItem]
		cy := (r.top + r.bottom) / 2
		flags := uintptr(dtLeft | dtSingle | dtVCenter | dtEndEllipsis)
		if r.bottom-r.top > checkH+4 { // a text of two lines: the box beside the first
			cy = r.top + checkH/2
			flags = dtLeft | dtWordBreak
		}
		box := rect{r.left, cy - 8, r.left + 16, cy + 8}
		col := pageColour(c.page)[0]
		if on {
			roundRect(dc, box, 6, col, col)
			if c.role == roleCheck {
				lines(dc, 2, rgb(255, 255, 255), point{box.left + 4, cy}, point{box.left + 7, cy + 3}, point{box.left + 12, cy - 3})
			} else {
				roundRect(dc, rect{box.left + 5, cy - 3, box.left + 11, cy + 3}, 6, rgb(255, 255, 255), rgb(255, 255, 255))
			}
		} else {
			radius := 6
			if c.role == roleRadio {
				radius = 16
			}
			roundRect(dc, box, radius, colField(), colBorder())
		}
		fg := colText()
		if disabled {
			fg = colHint()
		}
		text(dc, windowText(di.hwndItem), rect{box.right + 8, r.top, r.right, r.bottom}, font, fg, flags)
		if di.itemState&odsFocus != 0 { // keyboard focus: a line under the text
			fill(dc, rect{box.right + 8, r.bottom - 2, r.right - 4, r.bottom - 1}, col)
		}
	default: // a button: rounded, in the page's colour for the big ones
		fill(dc, r, bg)
		f := font
		fc, bc := colButton(), mix(colButton(), colText(), 0.12)
		if c.role == rolePrimary {
			pc := pageColour(c.page)
			fc, bc = pc[0], pc[1]
			f = bold
		}
		if disabled {
			fc, bc = mix(fc, bg, 0.6), mix(bc, bg, 0.6)
		}
		if di.itemState&odsSelected != 0 {
			fc = mix(fc, rgb(0, 0, 0), 0.2)
		}
		if c.role == rolePrimary {
			roundRect(dc, r, 18, bc, bc)
			roundRect(dc, rect{r.left, r.top, r.right, r.bottom - 4}, 18, fc, fc)
		} else {
			roundRect(dc, r, 12, fc, bc)
		}
		if di.itemState&odsFocus != 0 && !disabled {
			roundRect(dc, rect{r.left + 3, r.top + 3, r.right - 3, r.bottom - 3}, 10, fc, mix(fc, colText(), 0.5))
		}
		fg := colText()
		if c.role == rolePrimary {
			fg = rgb(255, 255, 255)
		}
		if disabled {
			fg = mix(fg, bg, 0.5)
		}
		tr := r
		if c.role == rolePrimary {
			tr.bottom -= 4
		}
		text(dc, windowText(di.hwndItem), tr, f, fg, dtCenter|dtSingle|dtVCenter)
	}
}

func measureItem(lParam uintptr) {
	mi := *(**measureItemStruct)(unsafe.Pointer(&lParam))
	mi.itemHeight = itemH
}

// clicked: a click on an owner-drawn check box or radio button changes its state (as the system's
// own do by themselves); the command it sends follows.
func clicked(hwnd uintptr) {
	c := ctls[hwnd]
	if c == nil {
		return
	}
	switch c.role {
	case roleCheck:
		checks[hwnd] = !checks[hwnd]
	case roleRadio:
		for h, o := range ctls {
			if o.role == roleRadio && o.page == c.page {
				checks[h] = h == hwnd
				invalidateRect.Call(h, 0, 1)
			}
		}
		checks[hwnd] = true
	default:
		return
	}
	invalidateRect.Call(hwnd, 0, 1)
}
