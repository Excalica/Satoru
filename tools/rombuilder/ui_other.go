//go:build !windows

package main

import (
	"fmt"
	"os"
	"strings"
)

// Without Windows: no dialogs, messages on the terminal.
const hasDialogs = false

func language() *texts {
	for _, v := range []string{"LC_ALL", "LC_MESSAGES", "LANG"} {
		if s := os.Getenv(v); s != "" {
			if strings.HasPrefix(strings.ToLower(s), "de") {
				return &de
			}
			return &en
		}
	}
	return &en
}

func plain(s string) string { return strings.Join(strings.Fields(s), " ") }

func info(msg string)               { fmt.Println(plain(msg)) }
func fail(msg string)               { fmt.Fprintln(os.Stderr, plain(msg)) }
func ask(msg string) bool           { return true }
func pickEmu() string               { return "" }
func pickGames(dir string) []string { return nil }
func pickOut(def string) string     { return "" }
