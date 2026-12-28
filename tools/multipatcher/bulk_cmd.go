package main

import (
	"fmt"
	"os"
	"os/signal"
)

// runBulk: the argument "bulk" (bulk.go):
//
//	satoru-multi-patcher bulk satoru.gba FOLDER [-o FOLDER2] [--no-translator | --only-translated] [--overwrite]
func runBulk(args []string) int {
	j := bulkJob{}
	var plain, yes bool
	rest, ok := flags(args, map[string]*bool{"--no-translator": &plain, "--translator": &yes, "--only-translated": &j.Only, "--overwrite": &j.Overwrite},
		map[string]*string{"-o": &j.Out})
	if !ok || len(rest) != 2 || plain && (yes || j.Only) {
		fmt.Fprint(os.Stderr, bulkT().usage)
		return 2
	}
	j.Translate = !plain
	if st, err := os.Stat(rest[0]); err == nil && st.IsDir() { // (whichever comes first)
		rest[0], rest[1] = rest[1], rest[0]
	}
	d, err := os.ReadFile(rest[0])
	switch {
	case err != nil:
		fail(fmt.Sprintf(t.readErr, rest[0], err))
		return 1
	case !isSatoru(d):
		fail(fmt.Sprintf(t.noEmu, rest[0]))
		return 1
	case !belongs(satoruVersion(d)): // (it may do all the same: said, not refused)
		fmt.Fprintln(os.Stderr, emuText(t, d))
	}
	j.Emu, j.In = d, rest[1]
	if j.Out == "" {
		j.Out = bulkOut(j.In)
	}
	stop := make(chan os.Signal, 1) // Ctrl+C: those that are begun are finished, and there is a list
	signal.Notify(stop, os.Interrupt)
	defer signal.Stop(stop)
	j.Progress = func(done, all int, name string) bool {
		if done > 0 {
			fmt.Printf(bulkT().progress+"\n", done, all, name)
		}
		return len(stop) == 0
	}
	r := bulk(j)
	if r.Err != nil {
		fail(r.short())
		return 1
	}
	fmt.Println(r.short())
	if path, err := r.save(); err != nil {
		fail(fmt.Sprintf(t.writeErr, path, err))
	} else {
		fmt.Printf(bulkT().list+"\n", path)
	}
	if s := r.note(); s != "" {
		fmt.Println(s[1:])
	}
	if r.Stopped || r.count(bulkFailed) > 0 {
		return 1
	}
	return 0
}
