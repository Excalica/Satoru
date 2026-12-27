package main

import (
	"encoding/json"
	"fmt"
	"os"
	"reflect"
	"regexp"
	"strings"
	"testing"
)

// testMetrics measures with the widths of DejaVu Sans (widths_test.go) and the line heights the
// window's fonts have in Windows: its texts come out wider than in the window.
type testMetrics struct{}

func (testMetrics) line(font int) int { return []int{20, 22, 18, 30}[font] }

func (testMetrics) width(s string, font int) int {
	w := 0
	for _, r := range s {
		c, ok := testWidths[font][r]
		if !ok {
			c = testWidths[font]['M']
		}
		w += c
	}
	return w
}

// wrap: the lines of s at the width w, broken at spaces as DrawText does.
func (m testMetrics) wrap(s string, font, w int) []string {
	var lines []string
	for _, para := range strings.Split(s, "\n") {
		line := ""
		for _, word := range strings.Split(para, " ") {
			if line != "" && m.width(line+" "+word, font) > w {
				lines = append(lines, line)
				line = word
			} else if line == "" {
				line = word
			} else {
				line += " " + word
			}
		}
		lines = append(lines, line)
	}
	return lines
}

func (m testMetrics) height(s string, font, w int) int {
	return len(m.wrap(s, font, w)) * m.line(font)
}

// Every text of every language is there, with the same %-verbs as the English one.
func TestLanguagesComplete(t0 *testing.T) {
	verbs := regexp.MustCompile(`%[-0-9.]*[a-zA-Z%]`)
	check := func(name string, base, other reflect.Value) {
		for i := 0; i < base.NumField(); i++ {
			field := base.Type().Field(i).Name
			a, b := base.Field(i).String(), other.Field(i).String()
			if b == "" {
				t0.Errorf("%s: %s is empty", name, field)
			}
			if va, vb := verbs.FindAllString(a, -1), verbs.FindAllString(b, -1); !reflect.DeepEqual(va, vb) {
				t0.Errorf("%s: %s has %v, English %v", name, field, vb, va)
			}
			if strings.Count(a, "\n") != strings.Count(b, "\n") && field != "advWarn" {
				t0.Errorf("%s: %s has other line breaks than English", name, field)
			}
		}
	}
	for _, l := range langs[1:] {
		check(l.code, reflect.ValueOf(en), reflect.ValueOf(*l.t))
		check(l.code+" tools", reflect.ValueOf(enTools), reflect.ValueOf(*l.tt))
	}
	if len(folderLangs) != len(langs) {
		t0.Fatalf("%d languages for the folders, %d in all", len(folderLangs), len(langs))
	}
	for i, l := range langs[1:] {
		check(l.code+" folders", reflect.ValueOf(folderLangs[0]), reflect.ValueOf(folderLangs[i+1]))
	}
}

// The pages in every language: every text has its room, nothing reaches past the page or into the
// next thing, the buttons hold their texts, the tiles and chips stay clear of each other, and the
// window fits a screen of 1080 lines nearly as it is and one of 768 with a shorter list.
func TestLayoutFits(t0 *testing.T) {
	m := testMetrics{}
	defer setLang(0)
	for li, l := range langs {
		setLang(li)
		for _, tiles := range []int{3, 4} {
			for _, avail := range []int{0, 1040 - 40 - headerHeight, 728 - 40 - headerHeight} {
				lay := makeLayout(m, avail, tiles)
				name := fmt.Sprintf("%s, %d tiles, %d", l.code, tiles, avail)
				if avail != 0 && lay.h > avail {
					t0.Errorf("%s: the pages are %d high", name, lay.h)
				}
				if avail == 1040-40-headerHeight && (lay.rows < 7 || lay.level != 0) {
					t0.Errorf("%s: %d rows, level %d on a screen of 1080 lines", name, lay.rows, lay.level)
				}
				for pi, page := range lay.pages {
					for key, b := range page.boxes {
						if b.x < marginX || b.x+b.w > pageW-marginX || b.y < 0 || b.y+b.h > page.h {
							t0.Errorf("%s, page %d: %s at %v leaves the page", name, pi, key, b)
						}
					}
					for _, e := range lay.specs[pi] {
						for _, b := range e.btns {
							bb, ok := page.boxes[b.key]
							pad := 16
							if e.kind == elRadios {
								pad = 26
							}
							if !ok || m.width(b.text, fontText)+pad > bb.w {
								t0.Errorf("%s, page %d: button %q does not fit %v", name, pi, b.text, bb)
							}
						}
						if e.kind == elText {
							b := page.boxes[e.key]
							for _, s := range append([]string{e.text}, e.alt...) {
								if h := m.height(s, e.font, b.w); h > b.h {
									t0.Errorf("%s, page %d: %s needs %d of %d: %q", name, pi, e.key, h, b.h, s)
								}
							}
						}
						if e.kind == elBig && m.width(e.text, fontBold)+40 > page.boxes[e.key].w {
							t0.Errorf("%s, page %d: %q does not fit its button", name, pi, e.text)
						}
					}
					// no two things of a page overlap
					keys := make([]string, 0, len(page.boxes))
					for k := range page.boxes {
						keys = append(keys, k)
					}
					for i, a := range keys {
						for _, c := range keys[i+1:] {
							x, y := page.boxes[a], page.boxes[c]
							if x.x < y.x+y.w && y.x < x.x+x.w && x.y < y.y+y.h && y.y < x.y+x.h {
								t0.Errorf("%s, page %d: %s %v and %s %v overlap", name, pi, a, x, c, y)
							}
						}
					}
				}
				// the header
				tilesLeft := pageW - 16 - tiles*lay.slot
				for _, n := range tileNames()[:tiles] {
					if m.width(n, fontSmall)+8 > lay.slot {
						t0.Errorf("%s: tile %q does not fit %d", name, n, lay.slot)
					}
				}
				if titleX+m.width(en.title, lay.titleFont)+10 > tilesLeft {
					t0.Errorf("%s: the title reaches the tiles at %d", name, tilesLeft)
				}
				last := lay.chips[len(lay.chips)-1]
				if last.x+last.w+8 > tilesLeft || last.y+last.h > headerHeight-8 {
					t0.Errorf("%s: the language chips %v reach the tiles at %d or the header's end", name, last, tilesLeft)
				}
				for _, c := range langs {
					if m.width(c.code, fontSmall)+6 > chipW {
						t0.Errorf("%s does not fit its chip", c.code)
					}
				}
			}
		}
	}
}

// MOCK=dir go test -run TestLayoutMock: the layouts as JSON, for a picture of them (mock.py).
func TestLayoutMock(t0 *testing.T) {
	dir := os.Getenv("MOCK")
	if dir == "" {
		t0.Skip("MOCK not set")
	}
	m := testMetrics{}
	defer setLang(0)
	type item struct {
		Kind, Key, Text string
		Font, Role      int
		Box             [4]int
		Lines           []string
	}
	for li, l := range langs {
		setLang(li)
		lay := makeLayout(m, 0, 3)
		out := map[string]any{"h": lay.h, "w": pageW, "header": headerHeight, "slot": lay.slot, "tiles": tileNames()[:3],
			"title": t.title, "bw": lay.bw, "rows": lay.rows}
		var chips [][4]int
		for _, c := range lay.chips {
			chips = append(chips, [4]int{c.x, c.y, c.w, c.h})
		}
		out["chips"] = chips
		var pages []any
		for pi, page := range lay.pages {
			var items []item
			add := func(kind, key, text string, font, role int) {
				b := page.boxes[key]
				w := b.w
				if kind == "check" {
					w -= 26
				}
				items = append(items, item{kind, key, text, font, role, [4]int{b.x, b.y, b.w, b.h}, m.wrap(text, font, w)})
			}
			for _, e := range lay.specs[pi] {
				switch e.kind {
				case elText:
					s := e.text
					for _, a := range e.alt {
						if m.height(a, e.font, pageW-2*marginX) > m.height(s, e.font, pageW-2*marginX) || s == "" {
							s = a
						}
					}
					add("text", e.key, s, e.font, e.role)
				case elField, elList:
					add("field", e.key, "", 0, 0)
					for _, b := range e.btns {
						add("button", b.key, b.text, 0, 0)
					}
				case elCheck:
					add("check", e.key, e.text, 0, 0)
				case elRadios:
					for _, b := range e.btns {
						add("check", b.key, b.text, 0, 0)
					}
				case elBig:
					add("big", e.key, e.text, fontBold, 0)
				case elLimit:
					add("text", e.key+"L", e.text, 0, 0)
					add("field", e.key, "", 0, 0)
					add("text", e.key+"S", e.text2, 0, 0)
				case elButtons:
					for _, b := range e.btns {
						add("button", b.key, b.text, 0, 0)
					}
				}
			}
			pages = append(pages, map[string]any{"items": items, "cards": page.cards})
		}
		out["pages"] = pages
		b, _ := json.MarshalIndent(out, "", " ")
		if err := os.WriteFile(dir+"/layout_"+l.code+".json", b, 0o644); err != nil {
			t0.Fatal(err)
		}
	}
}
