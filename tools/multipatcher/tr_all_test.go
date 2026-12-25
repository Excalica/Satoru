package main

import (
	"os"
	"path/filepath"
	"testing"
	"time"
)

// TestTranslateAll: TR_EMU=satoru.gba[,...] TR_ROMS=folder: every game of the folder that there is a translation for is translated
func TestTranslateAll(t *testing.T) {
	roms, _ := filepath.Glob(os.Getenv("TR_ROMS") + "/*.gb*")
	for _, e := range filepath.SplitList(os.Getenv("TR_EMU")) {
		emu, err := os.ReadFile(e)
		if err != nil {
			t.Fatal(err)
		}
		n, bad := 0, 0
		for _, p := range roms {
			g, err := os.ReadFile(p)
			if err != nil {
				continue
			}
			i, why := trLookup(emu, g)
			if why != trYes {
				continue
			}
			t0 := time.Now()
			out, err := trTranslate(emu, g, nil)
			n++
			if err != nil {
				bad++
				t.Errorf("%s: %s: %v", e, i.Title, err)
				continue
			}
			t.Logf("%s: %d bytes in %.1f s", i.Title, len(out), time.Since(t0).Seconds())
		}
		t.Logf("%s: %d games, %d wrong", e, n, bad)
	}
}
