//go:build windows

package main

import (
	"image"
	"os"
	"path/filepath"
	"strings"
	"syscall"
	"unsafe"
)

// The window in the style of Satoru's own menu: the landscape of one of its eleven designs behind
// everything, the menu's tiles at the top (instead of tabs), the steps on dark glass cards. The
// design is chosen with the swatches under the title and kept for the next start; beside the
// swatches the languages, a chip each. All of it is drawn here: base() paints the window into a
// picture (draw.go), WM_PAINT shows it with the texts of the header; labels have that picture as
// their background brush and fields and the list their colours from the WM_CTLCOLOR* messages;
// buttons, check boxes and the list's lines are owner-drawn (WM_DRAWITEM).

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
	deleteObject    = gdi32.NewProc("DeleteObject")
	selectObject    = gdi32.NewProc("SelectObject")
	setTextColor    = gdi32.NewProc("SetTextColor")
	setBkMode       = gdi32.NewProc("SetBkMode")
	setBkColor      = gdi32.NewProc("SetBkColor")
	createCompDC    = gdi32.NewProc("CreateCompatibleDC")
	createCompBmp   = gdi32.NewProc("CreateCompatibleBitmap")
	createPattern   = gdi32.NewProc("CreatePatternBrush")
	setBrushOrg     = gdi32.NewProc("SetBrushOrgEx")
	setDIBits       = gdi32.NewProc("SetDIBitsToDevice")
	trackMouse      = user32.NewProc("TrackMouseEvent")
	redrawWindow    = user32.NewProc("RedrawWindow")
	bitBlt          = gdi32.NewProc("BitBlt")
	deleteDC        = gdi32.NewProc("DeleteDC")
	setWindowTheme  = uxtheme.NewProc("SetWindowTheme")
	dwmSetAttribute = dwmapi.NewProc("DwmSetWindowAttribute")
)

const (
	wmPaint, wmEraseBkgnd, wmLButtonDown  = 0x000F, 0x0014, 0x0201
	wmMouseMove, wmMouseLeave             = 0x0200, 0x02A3
	wmRButtonDown, wmKeyDown              = 0x0204, 0x0100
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

	basePic   *pic    // the window without its texts, as it is now (nil: to be painted anew)
	baseBmp   uintptr // the same as a bitmap,
	baseBrush uintptr // and as the brush of the labels
	hot       = -1    // what of the header the mouse is on: a tile, from 100 a swatch, from 200 a chip
)

// --- colours

func accent() uint32 { return designs[design].accent }
func bright() uint32 { return designs[design].light }
func colBg() uint32  { return designs[design].bg }
func paper() bool    { return designs[design].paper }
func colField() uint32 {
	if paper() {
		return mix(colBg(), rgb(255, 255, 255), 0.7)
	}
	return mix(colBg(), 0, 0.45)
}
func colText() uint32 {
	if paper() {
		return rgb(0x3a, 0x28, 0x06)
	}
	return rgb(0xf4, 0xf6, 0xfc)
}

// ring: the frame of what is chosen or under the mouse.
func ring() uint32 {
	if paper() {
		return bright()
	}
	return rgb(255, 255, 255)
}
func colHint() uint32   { return mix(colText(), colBg(), 0.30) }
func colNote() uint32   { return mix(colText(), colBg(), 0.16) }
func colButton() uint32 { return mix(colBg(), accent(), 0.42) }

// onAccent: black or white, whichever reads better on the accent.
func onAccent() uint32 {
	if luma(accent()) > 150 {
		return mix(colBg(), 0, 0.5)
	}
	return rgb(255, 255, 255)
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
	extra = designs[design].paper || loadSetting("more.txt") != ""
	if extra {
		swatches = len(designs)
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
	basePic = nil
	saveSetting("design.txt", designs[i].name)
	redrawAll()
}

func redrawAll() {
	basePic = nil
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

// ctlColor: the colours of a label, field or list (WM_CTLCOLOR*). A label shows the window's
// picture behind its text: the picture is its brush, moved to where the label is.
func ctlColor(dc, hwnd uintptr) uintptr {
	c := ctls[hwnd]
	fg := colHint()
	if c != nil {
		switch c.role {
		case roleHeading:
			fg = bright()
		case roleNote, roleStatus:
			fg = colNote()
		case roleField:
			setTextColor.Call(dc, uintptr(colText()))
			setBkColor.Call(dc, uintptr(colField()))
			return brush(colField())
		}
	}
	setTextColor.Call(dc, uintptr(fg))
	base()
	r := clientRectOf(hwnd)
	setBkMode.Call(dc, 1) // TRANSPARENT
	setBrushOrg.Call(dc, uintptr(-r.left), uintptr(-r.top), 0)
	return baseBrush
}

// --- drawing helpers

func area(r rect) image.Rectangle {
	return image.Rect(int(r.left), int(r.top), int(r.right), int(r.bottom))
}

// show the picture p at (x, y) of a device context.
func blit(dc uintptr, p *pic, x, y int32) {
	bi := struct {
		size                   uint32
		w, h                   int32
		planes, bits           uint16
		compression, sizeImage uint32
		xppm, yppm             int32
		used, important        uint32
	}{size: 40, w: int32(p.w), h: -int32(p.h), planes: 1, bits: 32} // BITMAPINFOHEADER, the top line first
	setDIBits.Call(dc, uintptr(x), uintptr(y), uintptr(p.w), uintptr(p.h), 0, 0, 0, uintptr(p.h),
		uintptr(unsafe.Pointer(&p.p[0])), uintptr(unsafe.Pointer(&bi)), 0)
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
	if i >= whiteDesign && !extra {
		x -= swatchStep
	}
	return rect{int32(x), swatchY, int32(x + swatchSize), swatchY + swatchSize}
}

func chipRect(i int) rect {
	c := lay.chips[i]
	return rect{int32(c.x), int32(c.y), int32(c.x + c.w), int32(c.y + c.h)}
}

// base: the window without its texts: the landscape, the header's things, the cards of the page
// shown and the frames of its fields. Kept until something of it changes.
func base() {
	if basePic != nil {
		return
	}
	var cr rect
	getClientRect.Call(mainWnd, uintptr(unsafe.Pointer(&cr)))
	cw, ch := pageW, max(int(cr.bottom), headerHeight)
	p := landscape(0, ch)
	d := designs[design]
	white := rgb(255, 255, 255)

	// the logo: the S of the menu, 3x5 blocks in the design's two logo colours, each with the
	// menu's light upper edge
	shape := []int{1, 1, 1, 1, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2, 2}
	for i, s := range shape {
		if s != 0 {
			x, y := 16+(i%3)*11, 14+(i/3)*11
			p.fill(image.Rect(x, y, x+10, y+10), 0, d.logo[s-1], 1)
			p.fill(image.Rect(x, y, x+10, y+2), 0, white, 0.35)
		}
	}
	// the designs: a swatch each (its logo colours), the chosen one framed; the languages: a chip
	// each, the one in use in the accent
	for i, x := range designs {
		if x.paper && !extra {
			continue
		}
		r := area(swatchRect(i))
		if i == design {
			p.fill(r.Inset(-3), 6, colBg(), 0.9)
			p.edge(r.Inset(-3), 6, 1.5, ring(), 1)
		} else if hot == 100+i {
			p.edge(r.Inset(-2), 5, 1, ring(), 0.8)
		}
		p.fill(r, 3, x.logo[1], 1)
		for y := r.Min.Y; y < r.Min.Y+swatchSize/2; y++ {
			for q := r.Min.X; q < r.Max.X; q++ {
				p.dot(q, y, x.logo[0], round(q, y, r, 3))
			}
		}
	}
	for i := range langs {
		r := area(chipRect(i))
		if i == langNow {
			p.fill(r, 5, accent(), 1)
		} else {
			p.fill(r, 5, colBg(), 0.72)
			a := 0.35
			if hot == 200+i {
				a = 0.9
			}
			p.edge(r, 5, 1, bright(), a)
		}
	}
	// the tiles, the menu's own: the chosen page's as the menu shows a chosen one
	for i := 0; i < tileCount(); i++ {
		tr := tileRect(i, cw)
		x := int(tr.left+tr.right-tileSize) / 2
		if i == tileOf(shown) {
			p.fill(image.Rect(int(tr.left)+3, 2, int(tr.right)-3, headerHeight-6), 9, colBg(), 0.45)
			p.fill(image.Rect(int(tr.left)+12, headerHeight-10, int(tr.right)-12, headerHeight-6), 2, bright(), 1)
		} else {
			// the name stands on the landscape: a dark ground under it
			p.fill(image.Rect(int(tr.left)+3, tileTop+tileSize+7, int(tr.right)-3, tileTop+tileSize+26), 6, colBg(), 0.62)
			if hot == i {
				p.edge(image.Rect(int(tr.left)+3, 2, int(tr.right)-3, headerHeight-9), 9, 1.5, bright(), 0.8)
			}
		}
		tilePic(p, i, i == tileOf(shown), x, tileTop)
	}
	p.fill(image.Rect(0, headerHeight-6, cw, headerHeight-5), 0, bright(), 0.28)
	p.shade(image.Rect(0, headerHeight-5, cw, headerHeight+7), 0, 0, 0, 0.18)

	// the cards, and a darker ground under what stands above and below them
	pl := lay.pages[shown]
	glass := func(y0, y1 int, a, e float64) {
		r := image.Rect(cardX, y0+headerHeight, cw-cardX, y1+headerHeight)
		p.fill(r, 10, colBg(), a)
		if e > 0 {
			p.edge(r, 10, 1, bright(), e)
			p.fill(image.Rect(r.Min.X+10, r.Min.Y+1, r.Max.X-10, r.Min.Y+2), 0, white, 0.10)
		}
	}
	first, last := pl.h, 0
	for _, k := range pl.cards {
		first, last = min(first, k[0]), max(last, k[1])
	}
	top, bottom, end := pl.h, 0, 0
	for _, b := range pl.boxes {
		if len(pl.cards) == 0 || b.y+b.h <= first {
			top, bottom = min(top, b.y), max(bottom, b.y+b.h)
		} else if b.y >= last {
			end = max(end, b.y+b.h)
		}
	}
	if len(pl.cards) == 0 {
		glass(top-6, bottom+6, 0.80, 0.30)
	} else {
		if bottom > 0 {
			glass(top-5, min(bottom+3, first-3), 0.62, 0)
		}
		if end > 0 {
			glass(last+5, end+4, 0.62, 0)
		}
	}
	for _, k := range pl.cards {
		glass(k[0], k[1], 0.80, 0.30)
	}
	for h, c := range ctls {
		if c.page != shown || c.role != roleField {
			continue
		}
		r := clientRectOf(h)
		f := area(rect{r.left - 4, r.top - 3 - c.padTop, r.right + 4, r.bottom + 3 + c.padBottom})
		p.fill(f, 6, colField(), 1)
		p.edge(f, 6, 1, bright(), 0.34)
	}

	basePic = p
	if baseBrush != 0 {
		deleteObject.Call(baseBrush)
		deleteObject.Call(baseBmp)
	}
	dc, _, _ := getDC.Call(mainWnd)
	mem, _, _ := createCompDC.Call(dc)
	baseBmp, _, _ = createCompBmp.Call(dc, uintptr(p.w), uintptr(p.h))
	ob, _, _ := selectObject.Call(mem, baseBmp)
	blit(mem, p, 0, 0)
	selectObject.Call(mem, ob)
	deleteDC.Call(mem)
	releaseDC.Call(mainWnd, dc)
	baseBrush, _, _ = createPattern.Call(baseBmp)
}

func paint(hwnd uintptr) {
	var ps [72]byte // PAINTSTRUCT
	dc0, _, _ := beginPaint.Call(hwnd, uintptr(unsafe.Pointer(&ps[0])))
	if titleOn {
		blit(dc0, titlePage(), 0, 0)
		endPaint.Call(hwnd, uintptr(unsafe.Pointer(&ps[0])))
		return
	}
	base()
	cw, ch := basePic.w, basePic.h
	dc, _, _ := createCompDC.Call(dc0)
	bmp, _, _ := createCompBmp.Call(dc0, uintptr(cw), uintptr(ch))
	ob, _, _ := selectObject.Call(dc, bmp)
	blit(dc, basePic, 0, 0)

	// the header's texts, each with a shadow: they stand on the landscape
	shadow := func(s string, r rect, f uintptr, c uint32, flags uintptr) {
		under := mix(colBg(), 0, 0.5)
		if paper() {
			under = rgb(255, 255, 255)
		}
		text(dc, s, rect{r.left + 1, r.top + 1, r.right + 1, r.bottom + 1}, f, under, flags)
		text(dc, s, r, f, c, flags)
	}
	shadow(t.title, rect{titleX, 10, tileRect(0, cw).left - 6, 40}, fontOf(lay.titleFont), colText(), dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
	for i, l := range langs {
		c := colNote()
		if i == langNow {
			c = onAccent()
		}
		text(dc, l.code, chipRect(i), smallBold, c, dtCenter|dtSingle|dtVCenter)
	}
	for i := 0; i < tileCount(); i++ {
		tr := tileRect(i, cw)
		c := colNote()
		if i == tileOf(shown) {
			c = colText()
		}
		shadow(tileNames()[i], rect{tr.left, tileTop + tileSize + 5, tr.right, tileTop + tileSize + 27}, smallBold, c, dtCenter|dtSingle|dtVCenter)
	}

	bitBlt.Call(dc0, 0, 0, uintptr(cw), uintptr(ch), dc, 0, 0, 0x00CC0020) // SRCCOPY
	selectObject.Call(dc, ob)
	deleteObject.Call(bmp)
	deleteDC.Call(dc)
	endPaint.Call(hwnd, uintptr(unsafe.Pointer(&ps[0])))
}

// under: what of the header lies at (x, y): a tile's number, 100 and a swatch's, 200 and a chip's,
// -1 nothing.
func under(x, y int) int {
	in := func(r rect, by int) bool { return image.Pt(x, y).In(area(r).Inset(-by)) }
	for i := 0; i < tileCount(); i++ {
		if in(tileRect(i, pageW), 0) {
			return i
		}
	}
	for i := range designs {
		if (extra || !designs[i].paper) && in(swatchRect(i), 2) {
			return 100 + i
		}
	}
	for i := range langs {
		if in(chipRect(i), 1) {
			return 200 + i
		}
	}
	return -1
}

// mouse: the mouse moved over the header (or left the window, n -1): what lies under it lights up.
func mouse(n int) {
	if n == hot || titleOn {
		return
	}
	if hot < 0 { // Windows says when it leaves only if asked
		e := struct {
			size, flags uint32
			hwnd        uintptr
			time        uint32
		}{flags: 2, hwnd: mainWnd} // TRACKMOUSEEVENT, TME_LEAVE
		e.size = uint32(unsafe.Sizeof(e))
		trackMouse.Call(uintptr(unsafe.Pointer(&e)))
	}
	hot, basePic = n, nil
	r := rect{0, 0, pageW, headerHeight}
	invalidateRect.Call(mainWnd, uintptr(unsafe.Pointer(&r)), 0)
}

// click: a click on the window itself: a tile shows its page, a swatch takes its design, a chip
// its language.
func click(lParam uintptr) {
	if titleOn {
		titleClose()
		return
	}
	if onLogo(lParam) {
		step(false)
		return
	}
	switch n := under(int(int16(lParam)), int(int16(lParam>>16))); {
	case n >= 100 && n < 200:
		setDesign(n - 100)
	case making(): // (the ROMs of a whole folder: only the colours may change)
	case n >= 200:
		setLanguage(n - 200)
	case n == pageBuild && folderOn:
		show(pageFolder)
	case n >= 0 && n != shown:
		show(n)
	}
}

// --- the design's title picture

var (
	titleOn bool // it fills the window
	steps   int
)

func onLogo(lParam uintptr) bool {
	return image.Pt(int(int16(lParam)), int(int16(lParam>>16))).In(image.Rect(12, 10, 52, 72))
}

// step: right and left by turns, as in Satoru's menu.
func step(right bool) {
	switch {
	case right == (steps&1 == 0):
		steps++
	case right:
		steps = 1
	default:
		steps = 0
	}
	if steps == 8 {
		steps = 0
		titleOpen()
	}
}

func titlePage() *pic {
	var cr rect
	getClientRect.Call(mainWnd, uintptr(unsafe.Pointer(&cr)))
	p := landscape(headerHeight, max(int(cr.bottom), headerHeight))
	p.fill(image.Rect(0, 0, p.w, p.h), 0, colBg(), 0.45)
	m := lookPicture("t_" + strings.ToLower(designs[design].name) + ".jpg")
	b := m.Bounds()
	y := (p.h - b.Dy()) * 2 / 5
	p.shade(image.Rect(0, y-22, p.w, y), 0, colBg(), 0, 0.35)
	p.put(m, b, 0, y, 1)
	p.fill(image.Rect(0, y-3, p.w, y), 0, bright(), 1)
	p.fill(image.Rect(0, y+b.Dy(), p.w, y+b.Dy()+3), 0, bright(), 1)
	return p
}

func titleOpen() {
	titleOn, hot = true, -1
	for h := range ctls {
		showWindow.Call(h, 0) // SW_HIDE
	}
	invalidateRect.Call(mainWnd, 0, 1)
}

func titleClose() {
	titleOn = false
	if !extra {
		extra, swatches = true, len(designs)
		saveSetting("more.txt", "1")
	}
	sendMessage.Call(mainWnd, 0x000B, 0, 0) // WM_SETREDRAW: not while the controls are made
	makePages()
	sendMessage.Call(mainWnd, 0x000B, 1, 0)
	basePic = nil
	redrawWindow.Call(mainWnd, 0, 0, 0x0181) // RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW
}

// key: a key pressed in the window; true: it is dealt with.
func key(hwnd, k uintptr) bool {
	if titleOn {
		titleClose()
		return true
	}
	if c := ctls[hwnd]; c == nil || c.role != roleField || hwnd == list {
		switch k {
		case 'R', 'L':
			step(k == 'R')
		default:
			steps = 0
		}
	}
	return false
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
	disabled := di.itemState&odsDisabled != 0
	white := rgb(255, 255, 255)
	if c.role == roleField { // a line of the games list: a chip like Satoru's game list, the text
		p := newPic(int(r.right-r.left), int(r.bottom-r.top))
		all := image.Rect(0, 0, p.w, p.h)
		p.fill(all, 0, colField(), 1)
		if int32(di.itemID) < 0 || int(di.itemID) >= len(games) {
			blit(dc, p, r.left, r.top)
			return
		}
		g := games[di.itemID]
		fg, fg2 := colText(), colHint()
		if di.itemState&odsSelected != 0 {
			p.fill(image.Rect(2, 1, p.w-2, p.h-1), 5, mix(colBg(), accent(), 0.75), 1)
			fg, fg2 = white, mix(accent(), white, 0.78)
			if onAccent() != white || paper() {
				p.fill(image.Rect(2, 1, p.w-2, p.h-1), 5, accent(), 1)
				fg, fg2 = onAccent(), mix(onAccent(), accent(), 0.22)
			}
		}
		d := designs[design]
		cy := p.h / 2
		p.fill(image.Rect(8, cy-4, 16, cy+1), 0, d.logo[0], 1)
		p.fill(image.Rect(8, cy+1, 16, cy+4), 0, d.logo[1], 1)
		p.edge(image.Rect(7, cy-5, 17, cy+5), 0, 1, colBg(), 0.7)
		blit(dc, p, r.left, r.top)
		// the name as Satoru's list will show it, then the file and its size
		name := g.shown()
		text(dc, name, rect{r.left + 24, r.top, r.right - 6, r.bottom}, font, fg, dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
		x := r.left + 24 + int32(max(gdiMetrics{}.width(name, fontText)+16, 210))
		if x < r.right-40 {
			text(dc, describe(g), rect{x, r.top, r.right - 6, r.bottom}, font, fg2, dtLeft|dtSingle|dtVCenter|dtEndEllipsis)
		}
		return
	}

	// the others stand on the window's picture
	base()
	at := clientRectOf(di.hwndItem)
	p := basePic.cut(area(at))
	switch c.role {
	case roleBar: // nothing while nothing is done
		if part, on := folderPart(); on {
			p.fill(image.Rect(0, 0, p.w, p.h), 5, colField(), 1)
			p.edge(image.Rect(0, 0, p.w, p.h), 5, 1, bright(), 0.34)
			if x := int(float64(p.w-4) * part); x > 5 {
				p.fill(image.Rect(2, 2, 2+x, p.h-2), 3, accent(), 1)
			}
		}
		blit(dc, p, r.left, r.top)
	case roleCheck, roleRadio:
		on := checks[di.hwndItem]
		cy := p.h / 2
		flags := uintptr(dtLeft | dtSingle | dtVCenter | dtEndEllipsis)
		if p.h > checkH+4 { // a text of two lines: the box beside the first
			cy = checkH / 2
			flags = dtLeft | dtWordBreak
		}
		box, rad := image.Rect(0, cy-8, 16, cy+8), 4.0
		if c.role == roleRadio {
			rad = 8
		}
		if on {
			p.fill(box, rad, accent(), 1)
			if c.role == roleCheck {
				y := float64(cy)
				p.line(4, y, 7, y+3, 2, onAccent())
				p.line(7, y+3, 12, y-3, 2, onAccent())
			} else {
				p.fill(image.Rect(5, cy-3, 11, cy+3), 3, onAccent(), 1)
			}
		} else {
			p.fill(box, rad, colField(), 1)
			p.edge(box, rad, 1, bright(), 0.6)
		}
		if di.itemState&odsFocus != 0 { // keyboard focus: a line under the text
			p.fill(image.Rect(24, p.h-2, p.w-4, p.h-1), 0, bright(), 0.9)
		}
		blit(dc, p, r.left, r.top)
		fg := colText()
		if disabled {
			fg = colHint()
		}
		text(dc, windowText(di.hwndItem), rect{r.left + 24, r.top, r.right, r.bottom}, font, fg, flags)
	default: // a button: rounded, in the accent for the big ones, with a lower edge like the tiles
		all := image.Rect(0, 0, p.w, p.h)
		pressed := di.itemState&odsSelected != 0
		f, fg, ty := font, colText(), int32(0)
		if c.role == rolePrimary {
			f, fg = bold, onAccent()
			face := all
			face.Max.Y -= 4
			a := 1.0
			if disabled {
				a, fg = 0.30, mix(colText(), colBg(), 0.45)
			}
			p.fill(all, 9, mix(accent(), 0, 0.45), a)
			if pressed {
				face = face.Add(image.Pt(0, 2))
			}
			p.shade(face, 9, mix(accent(), white, 0.16), mix(accent(), 0, 0.06), a)
			if !disabled {
				p.fill(image.Rect(9, face.Min.Y+1, p.w-9, face.Min.Y+2), 0, white, 0.35)
			}
			ty = int32(face.Min.Y+face.Max.Y-p.h) / 2
		} else {
			a, e := 0.92, 0.45
			if disabled {
				a, e, fg = 0.35, 0.16, mix(colText(), colBg(), 0.5)
			}
			top, low := mix(colButton(), white, 0.07), mix(colButton(), 0, 0.10)
			if pressed {
				top, low = low, colButton()
			}
			p.shade(all, 7, top, low, a)
			p.edge(all, 7, 1, bright(), e)
		}
		if di.itemState&odsFocus != 0 && !disabled {
			p.edge(all.Inset(3), 5, 1, fg, 0.6)
		}
		blit(dc, p, r.left, r.top)
		text(dc, windowText(di.hwndItem), rect{r.left, r.top + ty, r.right, r.bottom + ty}, f, fg, dtCenter|dtSingle|dtVCenter)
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
