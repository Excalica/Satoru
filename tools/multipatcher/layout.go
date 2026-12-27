package main

import "fmt"

// The window's pages as lists of what they hold, and the place of each thing. The texts differ in
// length from language to language, so nothing has a fixed place: a page is laid out from the top,
// every text gets the lines it needs at the page's width (measured with the window's fonts), and
// the window is as tall as its tallest page. This part does not depend on the system, so a test
// lays out every page in every language (layout_test.go); ui_windows.go makes the controls.

// The fonts of the window.
const (
	fontText  = iota // Segoe UI 15 pixels: texts, fields, buttons
	fontBold         // 16 bold: headings, the big button
	fontSmall        // 13 semibold: the tiles' names, the language chips
	fontTitle        // 22 bold: the title
)

// metrics measures texts in the window's fonts.
type metrics interface {
	width(s string, font int) int     // of one line
	height(s string, font, w int) int // wrapped to the width w
	line(font int) int                // of a line
}

// The roles of the controls, for their colours (ui_theme_windows.go).
const (
	roleHint = iota
	roleHeading
	roleNote
	roleStatus
	roleField
	roleButton
	rolePrimary
	roleCheck
	roleRadio
	roleBar
)

// The pages. The last one shares its tile with the first: tileOf.
const (
	pageBuild, pagePatch, pageSave, pageLimits, pageFolder = 0, 1, 2, 3, 4
	pageCount                                              = 5
)

func tileOf(page int) int {
	if page == pageFolder {
		return pageBuild
	}
	return page
}

// The controls' numbers (WM_COMMAND).
const (
	idChoose, idAdd, idRemove, idUp, idDown, idSaveAs, idCreate = 101, 102, 103, 104, 105, 106, 107
	idNameReset, idTranslate                                    = 108, 109
	// the patch tab
	idPatchROM, idPatch1, idPatch2, idPatch2Clear, idPatchOut, idPatchGo = 201, 202, 203, 204, 205, 206
	idAdvanced                                                           = 207
	// the saves tab
	idSaveIn, idSaveOut, idSaveROM, idSaveSav, idSaveOther, idSaveGo = 301, 302, 303, 304, 305, 306
	// the limits tab (advanced mode)
	idLimitsApply, idLimitsReset = 401, 402
	// one ROM or a whole folder
	idModeOne, idModeFolder, idFolderIn, idFolderOut, idFolderOnly, idFolderOver, idFolderGo = 501, 502, 503, 504, 505, 506, 507
)

// What a page holds.
const (
	elText      = iota // a text over the page's width
	elField            // a field with its buttons at the right
	elList             // the games list with its buttons
	elCheck            // a check box
	elRadios           // radio buttons side by side
	elBig              // the page's big button
	elCardStart        // a card behind the things up to elCardEnd
	elCardEnd
	elLimit   // a format's limit: its name, a field, the standard value
	elButtons // buttons side by side, the first the main one
	elBar     // how far something is
)

type btn struct {
	key, text string
	id        int
}

type el struct {
	kind  int
	key   string   // the control's name: the window keeps it by it
	text  string   // what it says
	alt   []string // other texts it says at times: it gets room for the tallest
	text2 string   // elLimit: the standard value
	font  int
	role  int
	lines int // room for at least so many lines
	id    int
	btns  []btn
	rows  int  // elList: the lines it shows
	edit  bool // elField: the user types in it
	on    bool // elCheck: ticked at the start
	extra bool // elText: a hint a low screen does without
}

// Sizes, in pixels.
const (
	pageW        = 800 // the window's client width
	marginX      = 20  // from the window's edge to the texts
	cardX        = 6   // from the window's edge to the cards
	fieldH       = 24  // a field (the theme draws a frame 3 pixels around it)
	frame        = 3
	btnH         = 28
	bigH         = 40
	itemH        = 24 // a line of the list
	checkH       = 22
	headerHeight = 104 // logo, title, designs, languages and tiles; the pages start under it
	tileSize     = 48  // as the menu's own
	tileTop      = 8
	swatchSize   = 14
	swatchStep   = swatchSize + 5
	swatchY      = 46
	chipW, chipH = 28, 20
	chipStep     = chipW + 4
	titleX       = 60
	listRowsMax  = 9
	listRowsMin  = 4
)

type box struct{ x, y, w, h int }

type pageLayout struct {
	boxes map[string]box // by the controls' names; y from the top of the page
	cards [][2]int       // top and bottom of the cards
	h     int
}

type layout struct {
	h         int // of the pages: the tallest
	bw        int // width of the buttons at the right
	rows      int // lines of the games list
	level     int // 0: everything; 1: without the pages' introductions; 2: nor the hints under the headings; 3: and closer
	specs     [pageCount][]el
	pages     [pageCount]pageLayout
	slot      int   // width of a tile with its name
	titleFont int   // the title's: smaller if the tiles need the room
	chips     []box // the language chips, in the window
}

// sample: a text with its %s, %d and %v filled in with something of usual length.
func sample(format string, a ...any) string {
	return fmt.Sprintf(format, a...)
}

const (
	samplePath = `C:\Users\Name\Documents\Game Boy\Pokemon - Gold Version (USA, Europe).gba`
	sampleSize = "16.19 MB"
)

// pageSpecs: the pages in the language in use. rows: the lines of the games list; level: what
// a low screen does without (layout.level).
func pageSpecs(rows, level int) [pageCount][]el {
	text := func(key, s string) el { return el{kind: elText, key: key, text: s} }
	hint := func(key, s string) el { return el{kind: elText, key: key, text: s, extra: true} }
	head := func(key, s string) el { return el{kind: elText, key: key, text: s, font: fontBold, role: roleHeading} }
	note := func(key string, texts ...string) el {
		return el{kind: elText, key: key, text: texts[0], alt: texts[1:], role: roleNote}
	}
	status := func(key string, texts ...string) el {
		return el{kind: elText, key: key, alt: texts, role: roleStatus, lines: 2}
	}
	field := func(key string, btns ...btn) el { return el{kind: elField, key: key, btns: btns} }
	check := func(key, s string, id int, on bool) el { return el{kind: elCheck, key: key, text: s, id: id, on: on} }
	big := func(key, s string, id int) el { return el{kind: elBig, key: key, text: s, id: id} }
	card, end := el{kind: elCardStart}, el{kind: elCardEnd}
	intro := func(key, s string) []el {
		if level >= 1 {
			return nil
		}
		return []el{text(key, s)}
	}
	var p [pageCount][]el
	// both ways to make ROMs begin with the choice between them
	b, f := bulkT(), folderT()
	mode := func(one, all string) el {
		return el{kind: elRadios, btns: []btn{{one, f.one, idModeOne}, {all, f.all, idModeFolder}}}
	}

	nameField := field("nameEdit", btn{"nameReset", t.nameReset, idNameReset})
	nameField.edit = true
	p[pageBuild] = append(intro("intro", t.intro),
		mode("oneOne", "oneAll"),
		card, head("h1", t.h1), hint("hint1", t.hint1),
		field("emuEdit", btn{"emuBtn", t.choose, idChoose}),
		note("emuNote", t.emuNone, sample(t.emuOK, emulator, sampleSize), sample(t.emuOther, "v1.26 XMas")), end,
		card, head("h2", t.h2), hint("hint2", t.hint2),
		el{kind: elList, key: "list", rows: rows, btns: []btn{{"addBtn", t.add, idAdd}, {"removeBtn", t.remove, idRemove},
			{"upBtn", t.up, idUp}, {"downBtn", t.down, idDown}}},
		note("gamesNote", t.gamesNone, sample(t.gamesN, 88), t.total),
		text("nameLabel", t.nameLabel), nameField, end,
		card, head("h3", t.h3), hint("hint3", t.hint3),
		field("outEdit", btn{"saveAsBtn", t.saveAs, idSaveAs}), end,
		check("trBox", t.trBox, idTranslate, false),
		note("trNote", t.trNote, t.trOne, t.trOther, t.trNone, sample(t.trYes, t.trFull+" 62 → 100 %, "+t.trNormal+" 62 → 100 %"),
			sample(t.trSame, t.trFull+" 100 → 100 %, "+t.trNormal+" 100 → 100 %")),
		big("createBtn", t.create, idCreate),
		status("status", t.notReady, t.tooBig, sample(t.ready, sampleSize)+" "+t.namesOld, sample(t.created, samplePath, sampleSize)))

	p[pageFolder] = append(intro("fIntro", b.hint),
		mode("fOne", "fAll"),
		card, head("fH1", t.h1), hint("fHint1", t.hint1),
		field("fEmuEdit", btn{"fEmuBtn", t.choose, idChoose}),
		note("fEmuNote", t.emuNone, sample(t.emuOK, emulator, sampleSize), sample(t.emuOther, "v1.26 XMas"), f.pickAgain), end,
		card, head("fH2", f.h2),
		field("fInEdit", btn{"fInBtn", t.choose, idFolderIn}),
		note("fInNote", f.noFolder, f.search, sample(b.found, 3347, 288)), end,
		card, head("fH3", f.h3), hint("fHint3", f.hint3),
		field("fOutEdit", btn{"fOutBtn", t.choose, idFolderOut}), end,
		check("fOnly", b.only, idFolderOnly, false), check("fOver", b.overwrite, idFolderOver, false),
		big("fGo", sample(b.create, 3347), idFolderGo),
		el{kind: elBar, key: "fBar"},
		status("fStatus", f.notReady, f.stopping, b.noBuild, sample(f.reading, 3347, 3347), sampleReady(), sampleProgress()))

	p[pagePatch] = append(intro("pIntro", tt.pIntro),
		card, head("pH1", tt.pH1), text("pHintROM", tt.pHintROM),
		field("pROMEdit", btn{"pROMBtn", t.choose, idPatchROM}),
		text("pHintPatch", tt.pHintPatch),
		field("pPatch1Edit", btn{"pPatch1Btn", t.choose, idPatch1}), end,
		card, head("pH2", tt.pH2), hint("pHint2", tt.pHint2),
		field("pPatch2Edit", btn{"pPatch2Btn", t.choose, idPatch2}, btn{"pClearBtn", tt.clear, idPatch2Clear}), end,
		card, head("pH3", tt.pH3), hint("pHint3", tt.pHint3),
		field("pOutEdit", btn{"pOutBtn", t.saveAs, idPatchOut}), end,
		check("pFixBox", tt.pFix, 0, true), check("pUseBox", tt.pUse, 0, false),
		big("pGoBtn", tt.pGo, idPatchGo),
		status("pStatus", tt.pNotReady, sample(tt.pReady, sample(tt.pTwo, "xdelta", "Star Rod")),
			oneLine(sample(tt.pDone, samplePath, sampleSize, "xdelta")+tt.pCopier+tt.pFixed)),
		check("advBox", tt.advanced, idAdvanced, false))

	p[pageSave] = append(intro("sIntro", tt.sIntro),
		el{kind: elRadios, btns: []btn{{"sInBtn", tt.sIn, idSaveIn}, {"sOutBtn", tt.sOut, idSaveOut}}},
		card, head("sH1", tt.sH1), hint("sHint1", tt.sHint1),
		field("sROMEdit", btn{"sROMBtn", t.choose, idSaveROM}),
		note("sROMNote", sample(tt.sGame, "POKEMON_GLDAAUD", "32 KB", tt.sHasClock), sample(tt.sGameNoRAM, "POKEMON_GLDAAUD")), end,
		card, head("sH2", tt.sH2), text("sSavHint", tt.sHint2In), // (alt below)
		field("sSavEdit", btn{"sSavBtn", t.choose, idSaveSav}),
		note("sSavNote", tt.sNew, sample(tt.sHolds, 64, 100)+tt.sHoldsNot, sample(tt.sHolds, 64, 100)+tt.sHoldsYes), end,
		card, head("sH3", tt.sH3), text("sOtherHint", tt.sHint3In),
		field("sOtherEdit", btn{"sOtherBtn", t.choose, idSaveOther}), end,
		check("sClockBox", tt.sClock, 0, true), check("sStatesBox", tt.sStates, 0, false),
		big("sGoBtn", tt.sGo, idSaveGo),
		status("sStatus", tt.sNotReady, tt.sReadyIn, tt.sReadyOut))
	for i := range p[pageSave] { // the hints of the saves change with the direction
		switch p[pageSave][i].key {
		case "sSavHint":
			p[pageSave][i].alt = []string{tt.sHint2Out}
		case "sOtherHint":
			p[pageSave][i].alt = []string{tt.sHint3Out}
		}
	}

	p[pageLimits] = []el{text("lIntro", sample(tt.lIntro, maxPatched/mb))}
	for i, f := range formats {
		p[pageLimits] = append(p[pageLimits], el{kind: elLimit, key: fmt.Sprint("limit", i), text: f.label, text2: sample(tt.lStandard, limitMB(f.limit))})
	}
	last := status("lStatus", tt.lResetDone, sample(tt.lDone, "IPS, EBP 32 MB, BPS 1024 MB, xdelta (VCDIFF) 2048 MB"))
	last.lines = 3
	p[pageLimits] = append(p[pageLimits], el{kind: elButtons, btns: []btn{{"lApply", tt.lApply, idLimitsApply}, {"lReset", tt.lReset, idLimitsReset}}}, last)
	if level >= 2 {
		for i, page := range p {
			var keep []el
			for _, e := range page {
				if !e.extra {
					keep = append(keep, e)
				}
			}
			p[i] = keep
		}
	}
	return p
}

// The longest the folder page's last lines get: with all it can say, and with a game deep down in the folders.
const pathMax = 84

func sampleReady() string {
	f := folderT()
	return sample(f.ready, 3347, 443, 1288, "12.5 GB") + " " + sample(f.free, "988 MB") + " " + sample(f.old, 1288, bulkT().overwrite)
}

func sampleProgress() string {
	return sample(bulkT().progress, 3347, 3347, shortPath(samplePath+samplePath, pathMax))
}

// buttonWidth: the width of the buttons at the right of the fields: room for every text on them,
// and for two side by side where a field has two.
func buttonWidth(m metrics, specs [pageCount][]el) int {
	const pad = 28
	bw := 150
	for _, page := range specs {
		for _, e := range page {
			switch e.kind {
			case elField:
				need := -4
				for _, b := range e.btns {
					need += m.width(b.text, fontText) + pad + 4
				}
				bw = max(bw, need)
			case elList: // add, remove, then up and down side by side
				for _, b := range e.btns[:2] {
					bw = max(bw, m.width(b.text, fontText)+pad)
				}
				bw = max(bw, m.width(e.btns[2].text, fontText)+m.width(e.btns[3].text, fontText)+2*pad+4)
			}
		}
	}
	return bw
}

// sideBySide: n buttons in the width w, each as wide as its text needs and the first taking the rest.
func sideBySide(m metrics, btns []btn, x, y, w int, boxes map[string]box) {
	if len(btns) == 1 {
		boxes[btns[0].key] = box{x, y, w, btnH}
		return
	}
	rest := w
	right := x + w
	for i := len(btns) - 1; i > 0; i-- {
		bw := m.width(btns[i].text, fontText) + 28
		right -= bw
		boxes[btns[i].key] = box{right, y, bw, btnH}
		right -= 4
		rest -= bw + 4
	}
	boxes[btns[0].key] = box{x, y, rest, btnH}
}

// layoutPage: the places of a page's things, from the top. level: with smaller gaps between them
// from 2 on (a low screen).
func layoutPage(m metrics, els []el, bw, level int) pageLayout {
	p := pageLayout{boxes: map[string]box{}}
	gap := func(n int) int { return n * []int{8, 8, 5, 3}[level] / 8 }
	w := pageW - 2*marginX
	fw := w - 12 - bw // the fields, with their frames
	bx := marginX + fw + 12
	y, cardTop := 10, 0
	for _, e := range els {
		switch e.kind {
		case elText:
			h := 0
			for _, s := range append([]string{e.text}, e.alt...) {
				h = max(h, m.height(s, e.font, w))
			}
			h = max(h, e.lines*m.line(e.font), m.line(e.font)) + 2
			p.boxes[e.key] = box{marginX, y, w, h}
			y += h
			if e.role == roleHeading {
				y += 2
			} else {
				y += gap(6)
			}
		case elField:
			y += frame
			p.boxes[e.key] = box{marginX + 4, y, fw - 8, fieldH}
			sideBySide(m, e.btns, bx, y-2, bw, p.boxes)
			y += fieldH + frame + gap(8)
		case elList:
			y += frame
			h := max(e.rows*itemH+2, 3*btnH+2*6-2*frame)
			p.boxes[e.key] = box{marginX + 4, y, fw - 8, h}
			by := y - frame
			p.boxes[e.btns[0].key] = box{bx, by, bw, btnH}
			p.boxes[e.btns[1].key] = box{bx, by + btnH + 6, bw, btnH}
			half := (bw - 4) / 2
			p.boxes[e.btns[2].key] = box{bx, by + 2*(btnH+6), half, btnH}
			p.boxes[e.btns[3].key] = box{bx + half + 4, by + 2*(btnH+6), bw - half - 4, btnH}
			y += h + frame + gap(8)
		case elCheck:
			h := max(checkH, m.height(e.text, fontText, w-26)+2)
			p.boxes[e.key] = box{marginX, y, w, h}
			y += h + 4
		case elRadios:
			x := marginX
			for _, b := range e.btns {
				rw := 26 + m.width(b.text, fontText) + 8
				p.boxes[b.key] = box{x, y, rw, checkH}
				x += rw + 24
			}
			y += checkH + gap(8)
		case elBig:
			y += 4
			p.boxes[e.key] = box{marginX, y, w, bigH}
			y += bigH + 8
		case elBar:
			p.boxes[e.key] = box{marginX, y, w, 10}
			y += 10 + 6
		case elCardStart:
			cardTop = y
			y += gap(8)
		case elCardEnd:
			p.cards = append(p.cards, [2]int{cardTop, y})
			y += gap(8)
		case elLimit:
			lw := 0
			for _, f := range formats {
				lw = max(lw, m.width(f.label, fontText))
			}
			lw += 16
			p.boxes[e.key+"L"] = box{marginX, y + frame + 2, lw, m.line(fontText) + 2}
			p.boxes[e.key] = box{marginX + lw + 4, y + frame, 90, fieldH}
			p.boxes[e.key+"S"] = box{marginX + lw + 4 + 90 + 14, y + frame + 2, w - lw - 108, m.line(fontText) + 2}
			y += fieldH + 2*frame + 4
		case elButtons:
			y += 8
			x := marginX
			for _, b := range e.btns {
				wide := max(180, m.width(b.text, fontBold)+48)
				p.boxes[b.key] = box{x, y, wide, 34}
				x += wide + 16
			}
			y += 34 + 12
		}
	}
	p.h = y + 4
	return p
}

// tiles: how many tiles the header has (three, and "Limits" in advanced mode).
func tileNames() []string {
	return []string{tt.tabBuild, tt.tabPatch, tt.tabSave, tt.tabLimits}
}

// makeLayout: the layout in the language in use. avail: the most the pages may be high (0: as
// much as they like): the games list gets fewer lines for it, then the pages lose their
// introductions, then the hints under the headings, and at last some of their gaps. tiles: 3 or 4.
func makeLayout(m metrics, avail, tiles int) layout {
	var l layout
search:
	for level := 0; level <= 3; level++ {
		for rows := listRowsMax; rows >= listRowsMin; rows-- {
			l = layout{rows: rows, level: level, specs: pageSpecs(rows, level)}
			l.bw = buttonWidth(m, l.specs)
			for i := range l.specs {
				l.pages[i] = layoutPage(m, l.specs[i], l.bw, level)
				l.h = max(l.h, l.pages[i].h)
			}
			if avail == 0 || l.h <= avail {
				break search
			}
		}
	}
	// the header: the tiles at the right, each as wide as the longest name needs; the title in its
	// big font if that leaves it room
	for _, n := range tileNames() {
		l.slot = max(l.slot, m.width(n, fontSmall)+8)
	}
	l.slot = max(l.slot, 92)
	tilesLeft := pageW - 16 - tiles*l.slot
	l.titleFont = fontTitle
	if titleX+m.width(en.title, fontTitle)+10 > tilesLeft {
		l.titleFont = fontBold
	}
	// the language chips: beside the designs where the tiles leave room, else under them
	x, y := titleX+swatches*swatchStep+9, swatchY+swatchSize/2-chipH/2
	if x+len(langs)*chipStep-4 > tilesLeft-12 {
		x, y = titleX, swatchY+swatchSize+8
	}
	for i := range langs {
		l.chips = append(l.chips, box{x + i*chipStep, y, chipW, chipH})
	}
	return l
}

// designNames: the designs' names, in Satoru's order (the window has their colours:
// designs_windows.go).
var designNames = []string{"Satoru", "Berry", "Indigo", "Glacier", "Arctic", "Lime", "Sunset", "Onyx", "Gold", "Classic", "Christmas"}

// swatches: how many of the designs the header shows.
var swatches = len(designNames)
