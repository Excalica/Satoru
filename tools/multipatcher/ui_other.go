//go:build !windows

package main

import (
	"fmt"
	"os"
	"strings"
)

// Without Windows: no dialogs, messages on the terminal.
const hasDialogs = false

func systemLang() int {
	for _, v := range []string{"LC_ALL", "LC_MESSAGES", "LANG"} {
		if s := os.Getenv(v); s != "" {
			return max(langByCode(s), 0)
		}
	}
	return 0
}

func plain(s string) string { return strings.Join(strings.Fields(s), " ") }

func info(msg string)          { fmt.Println(plain(msg)) }
func fail(msg string)          { fmt.Fprintln(os.Stderr, plain(msg)) }
func ask(msg string) bool      { return true }
func window(args []string) int { return 2 }
