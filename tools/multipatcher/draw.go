package main

import (
	"image"
	"math"
)

// The window's shapes with smooth edges: GDI draws round corners in steps, so the theme
// (ui_theme_windows.go) paints its background, cards, buttons and boxes into a picture of its own
// with these few functions and hands that to the system. Nothing here depends on the system.

// pic: a picture as Windows takes it: 4 bytes a pixel (blue, green, red, unused), the top line first.
type pic struct {
	w, h int
	p    []byte
}

func newPic(w, h int) *pic { return &pic{w, h, make([]byte, w*h*4)} }

// colours are COLORREFs: 0xBBGGRR
func rgb(r, g, b uint32) uint32 { return r | g<<8 | b<<16 }

func mix(a, b uint32, f float64) uint32 {
	c := func(s uint) uint32 {
		x, y := float64(a>>s&255), float64(b>>s&255)
		return uint32(x+(y-x)*f+0.5) << s
	}
	return c(0) | c(8) | c(16)
}

// luma: how bright a colour is, 0 to 255.
func luma(c uint32) float64 {
	return .299*float64(c&255) + .587*float64(c>>8&255) + .114*float64(c>>16&255)
}

// dot: colour c over the pixel, a: how much of it (0 to 1).
func (p *pic) dot(x, y int, c uint32, a float64) {
	if x < 0 || y < 0 || x >= p.w || y >= p.h || a <= 0 {
		return
	}
	a = min(a, 1)
	q := p.p[(y*p.w+x)*4:]
	for i, v := range [3]uint32{c >> 16 & 255, c >> 8 & 255, c & 255} {
		q[i] = byte(float64(q[i]) + (float64(v)-float64(q[i]))*a + .5)
	}
}

// round: how much of the pixel (x, y) lies in the rectangle r with corners of the radius rad.
func round(x, y int, r image.Rectangle, rad float64) float64 {
	hw, hh := float64(r.Dx())/2, float64(r.Dy())/2
	rad = min(rad, hw, hh)
	dx := math.Abs(float64(x)+.5-float64(r.Min.X)-hw) - hw + rad
	dy := math.Abs(float64(y)+.5-float64(r.Min.Y)-hh) - hh + rad
	d := math.Hypot(max(dx, 0), max(dy, 0)) + min(max(dx, dy), 0) - rad
	return max(0, min(1, .5-d))
}

// shade fills a rounded rectangle, from the colour top at its upper edge to bottom at its lower.
func (p *pic) shade(r image.Rectangle, rad float64, top, bottom uint32, a float64) {
	for y := max(r.Min.Y, 0); y < min(r.Max.Y, p.h); y++ {
		c := top
		if top != bottom {
			c = mix(top, bottom, (float64(y-r.Min.Y)+.5)/float64(r.Dy()))
		}
		for x := max(r.Min.X, 0); x < min(r.Max.X, p.w); x++ {
			p.dot(x, y, c, a*round(x, y, r, rad))
		}
	}
}

func (p *pic) fill(r image.Rectangle, rad float64, c uint32, a float64) { p.shade(r, rad, c, c, a) }

// edge: a line of the width w along the inside of a rounded rectangle.
func (p *pic) edge(r image.Rectangle, rad, w float64, c uint32, a float64) {
	in := r.Inset(int(math.Ceil(w)))
	for y := max(r.Min.Y, 0); y < min(r.Max.Y, p.h); y++ {
		for x := max(r.Min.X, 0); x < min(r.Max.X, p.w); x++ {
			if (image.Point{X: x, Y: y}).In(in.Inset(int(rad))) {
				x = in.Max.X - int(rad) - 1
				continue
			}
			p.dot(x, y, c, a*(round(x, y, r, rad)-round(x, y, in, max(rad-w, 0))))
		}
	}
}

// line: a line of the width w with round ends.
func (p *pic) line(x0, y0, x1, y1, w float64, c uint32) {
	for y := int(min(y0, y1) - w - 1); y <= int(max(y0, y1)+w+1); y++ {
		for x := int(min(x0, x1) - w - 1); x <= int(max(x0, x1)+w+1); x++ {
			px, py := float64(x)+.5-x0, float64(y)+.5-y0
			dx, dy := x1-x0, y1-y0
			f := 0.0
			if l := dx*dx + dy*dy; l > 0 {
				f = max(0, min(1, (px*dx+py*dy)/l))
			}
			p.dot(x, y, c, w/2+.5-math.Hypot(px-f*dx, py-f*dy))
		}
	}
}

// put: the part r of the picture src at (x, y), with its transparency.
func (p *pic) put(src image.Image, r image.Rectangle, x, y int, a float64) {
	for j := 0; j < r.Dy(); j++ {
		for i := 0; i < r.Dx(); i++ {
			cr, cg, cb, ca := src.At(r.Min.X+i, r.Min.Y+j).RGBA()
			if ca == 0 {
				continue
			}
			p.dot(x+i, y+j, rgb(cr*255/ca, cg*255/ca, cb*255/ca), a*float64(ca)/65535)
		}
	}
}

// cut: a copy of a part of the picture (outside it: black).
func (p *pic) cut(r image.Rectangle) *pic {
	q := newPic(r.Dx(), r.Dy())
	for y := 0; y < q.h; y++ {
		if sy := y + r.Min.Y; sy >= 0 && sy < p.h && r.Min.X >= 0 && r.Max.X <= p.w {
			copy(q.p[y*q.w*4:(y+1)*q.w*4], p.p[(sy*p.w+r.Min.X)*4:])
		}
	}
	return q
}
