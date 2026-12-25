/*
 * The few system calls that newlib asks for, for compilers without devkitPro's libraries (build_release.sh).
 * The heap starts behind the program's data and ends at the end of the GBA's 256 KB work RAM, or where gba_crt0_my.s
 * puts it with fake_heap_start and fake_heap_end.
 *
 * Copyright (C) 2026 Excalica. Free software under the GNU General Public License, version 2 or later; see LICENSE.
 */
#include <stddef.h>
#include <errno.h>
#include <sys/types.h>
#include <sys/stat.h>

extern char __end__[];
char *fake_heap_start, *fake_heap_end;

void *_sbrk(ptrdiff_t n)
{
	static char *heap;
	char *old, *top;
	if (!heap)
		heap = fake_heap_start ? fake_heap_start : __end__;
	old = heap;
	top = fake_heap_end ? fake_heap_end : (char *)0x02040000;
	if (old + n > top) {
		errno = ENOMEM;
		return (void *)-1;
	}
	heap = old + n;
	return old;
}

/* there are no files */
int _write(int fd, const void *p, size_t n) { return n; }
int _read(int fd, void *p, size_t n) { return 0; }
int _close(int fd) { return -1; }
off_t _lseek(int fd, off_t at, int from) { return 0; }
int _fstat(int fd, struct stat *st) { return -1; }
int _isatty(int fd) { return 1; }
int _getpid(void) { return 1; }
int _kill(int pid, int sig) { return -1; }
void _exit(int code) { for (;;) ; }
