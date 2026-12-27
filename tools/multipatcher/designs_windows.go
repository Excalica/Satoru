//go:build windows

package main

import (
	"bytes"
	"embed"
	"image"
	_ "image/jpeg"
	_ "image/png"
	"strings"
)

// The menu designs of Satoru, in its order and with its names (Display > Design), as the
// window uses them: the landscape of the design behind everything, the menu's own tiles, and the
// colours. The pictures come from make_look.py.
type uiDesign struct {
	name   string
	bg     uint32    // the dark ground
	light  uint32    // the bright tone: headings, frames
	accent uint32    // buttons, ticks, the chosen line
	logo   [2]uint32 // the logo's light and dark blocks
	paper  bool      // a light design: dark texts on a light ground
}

var designs = []uiDesign{
	{"Satoru", 0x261107, 0xF7D694, 0xFF8C1C, [2]uint32{0xFFC85C, 0xE0681C}, false},
	{"Berry", 0x260715, 0xDCB0FF, 0x9C50F0, [2]uint32{0xB078FF, 0xF85068}, false},
	{"Indigo", 0x28070C, 0xFFBCCD, 0xF45884, [2]uint32{0xF87890, 0xC83050}, false},
	{"Glacier", 0x1F1405, 0xFFF0B4, 0xE0A42C, [2]uint32{0xF8E090, 0xD88838}, false},
	{"Arctic", 0x381C0E, 0xFFDCBC, 0xF4944C, [2]uint32{0xF8F0E8, 0xF4944C}, false},
	{"Lime", 0x050D03, 0x84FFB4, 0x3AA024, [2]uint32{0x84FFB4, 0x38A030}, false},
	{"Sunset", 0x1C0A1F, 0x8CD4FF, 0x306CEE, [2]uint32{0x38B8F8, 0x3050E8}, false},
	{"Onyx", 0x0D080B, 0xB8B0FF, 0x5038E8, [2]uint32{0xD0C8C8, 0x3028D0}, false},
	{"Gold", 0x040A0E, 0x9CE4FF, 0x2CA0D8, [2]uint32{0x58D0F8, 0x1880B8}, false},
	{"Classic", 0x121A0F, 0x84ECDC, 0x44A06C, [2]uint32{0x84ECDC, 0x44A06C}, false},
	{"White", 0xEAF6FC, 0x105C8C, 0x2088C0, [2]uint32{0x64CCF0, 0x1E76A8}, true},
	{"Christmas", 0x0F1307, 0x7BDEFF, 0x3830E0, [2]uint32{0x7BDEFF, 0x3830E0}, false},
}

// The white design has its place among the others once extra is set.
const whiteDesign = 10

var extra bool

//go:embed look
var lookFiles embed.FS

var (
	tileSheet image.Image // the tiles: a line for each design; for each page the tile, then as chosen
	scene     *pic        // the landscape of sceneOf
	sceneOf   = -1
)

func lookPicture(name string) image.Image {
	b, err := lookFiles.ReadFile("look/" + name)
	if err != nil {
		return image.NewRGBA(image.Rect(0, 0, 1, 1))
	}
	m, _, err := image.Decode(bytes.NewReader(b))
	if err != nil {
		return image.NewRGBA(image.Rect(0, 0, 1, 1))
	}
	return m
}

// landscape: the chosen design's, h high, from its line top on: past the picture's end its last
// line goes on.
func landscape(top, h int) *pic {
	if sceneOf != design {
		m := lookPicture(strings.ToLower(designs[design].name) + ".jpg")
		scene = newPic(m.Bounds().Dx(), m.Bounds().Dy())
		scene.put(m, m.Bounds(), 0, 0, 1)
		sceneOf = design
	}
	p := newPic(pageW, h)
	p.fill(image.Rect(0, 0, pageW, h), 0, designs[design].bg, 1)
	n := min(pageW, scene.w) * 4
	for y := 0; y < h; y++ {
		sy := min(y+top, scene.h-1) * scene.w * 4
		copy(p.p[y*pageW*4:y*pageW*4+n], scene.p[sy:])
	}
	return p
}

// tilePic: the tile of a page at (x, y).
func tilePic(p *pic, page int, on bool, x, y int) {
	if tileSheet == nil {
		tileSheet = lookPicture("tiles.png")
	}
	i := page * 2
	if on {
		i++
	}
	r := image.Rect(i*tileSize, design*tileSize, (i+1)*tileSize, (design+1)*tileSize)
	if r.In(tileSheet.Bounds()) {
		p.put(tileSheet, r, x, y, 1)
	}
}
