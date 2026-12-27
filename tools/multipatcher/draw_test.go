package main

import (
	"image"
	"testing"
)

// The shapes: full inside, nothing outside, soft at the corners, and never past the picture.
func TestShapes(t *testing.T) {
	p := newPic(40, 30)
	at := func(x, y int) byte { return p.p[(y*p.w+x)*4] }
	p.fill(image.Rect(5, 5, 35, 25), 8, 0xFFFFFF, 1)
	if at(20, 15) != 255 || at(5, 15) != 255 || at(4, 15) != 0 || at(5, 5) != 0 || at(20, 25) != 0 {
		t.Error("a filled box is not where it should be")
	}
	soft := 0
	for i := 5; i < 14; i++ {
		if v := at(i, 6); v > 0 && v < 255 {
			soft++
		}
	}
	if soft == 0 {
		t.Error("the corners have no soft pixels")
	}
	q := p.cut(image.Rect(10, 10, 20, 20))
	if q.w != 10 || q.h != 10 || q.p[0] != 255 {
		t.Error("cut: the wrong part")
	}
	p.fill(image.Rect(-20, -20, 100, 100), 5, 0, .5) // (must not panic)
	p.edge(image.Rect(-4, -4, 60, 60), 9, 1, 0xFF, 1)
	p.line(-5, -5, 50, 50, 3, 0xFF)
	e := newPic(20, 20)
	e.edge(image.Rect(0, 0, 20, 20), 4, 1, 0xFFFFFF, 1)
	if e.p[(10*20+0)*4] != 255 || e.p[(10*20+19)*4] != 255 || e.p[(10*20+10)*4] != 0 || e.p[(10*20+2)*4] != 0 {
		t.Error("an edge is a line, not an area")
	}
}

func TestMix(t *testing.T) {
	if mix(0, 0xFFFFFF, .5) != 0x808080 || mix(0x123456, 0, 0) != 0x123456 || luma(0xFFFFFF) < 254 || luma(0) != 0 {
		t.Error("mix or luma")
	}
}
