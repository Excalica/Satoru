#!/usr/bin/env python3
"""Speed of a game over the key plan of fsseq.py: busy GBA cycles per GB frame for each 1000 GB frames.

    python3 tools/gbtest/fsreview/fsspeed.py satoru.gba satoru.elf game.gbc MODE FRAMES [FSRATE]

MODE 0 normal screen, 1 full screen (2: 4:3, 3: 10:9). FSRATE: every N-th frame drawn instead of Auto, which
draws more frames when drawing gets cheaper: compare the cost of two builds with FSRATE 2. Keys are set at exact GB frames, so two builds and
both screens play the same game (with keys set every few GBA frames instead, a game ends up in other scenes
and the numbers say nothing). Prints one JSON line: "win" the windows, "sync" the share (%) of samples, one
every 50 frames, with the lines drawn as they start (FS_SYNC, fullscreen.s; 0 in builds without it).
280,896 cycles are one GBA frame: above that the game is slower than real time."""
import os, sys, struct, tempfile, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from harness import Harness, symbols, Satoru
emu, elf, rom, mode, total = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
img = os.path.join(tempfile.mkdtemp(), "x.gba")
open(img, "wb").write(open(emu, "rb").read() + open(rom, "rb").read())
sy = symbols(elf); h = Harness(img); s = Satoru(h, sy); s.boot()
if mode:
    h.write(sy["stretchmode"], bytes([mode]))
    h.write(sy["fs_rate"], bytes([int(sys.argv[6]) if len(sys.argv) > 6 else 0]))
ev = []
for f in range(300, 3000, 60): ev += [(f, 8, 5), (f + 30, 1, 5)]
dirs = [0x10, 0x10, 0x20, 0x40, 0x80, 0x10, 0x80, 0x40]
for i, f in enumerate(range(3000, total, 120)):
    d = dirs[i % 8]; ev += [(f, 1, 5), (f + 20, d, 40), (f + 70, 2, 5), (f + 90, 1 | d, 20)]
ke = []
for f, m, l in sorted(ev): ke += [(f, m), (f + l, 0)]
ke.sort(); ki = 0
h.stats(); win = []; sync = 0; n = 0; f0 = s.gb_frame()
has_sync = mode and "FS_SYNC" in sy
marks = sorted(set([k[0] for k in ke] + list(range(1000, total + 1, 1000)) + list(range(50, total, 50))))
for mk in marks:
    if mk > total: break
    s.run_gb_frames(mk, absolute=True, max_gba_frames=4000)
    while ki < len(ke) and ke[ki][0] <= mk: h.cmd("keys %x" % ke[ki][1]); ki += 1
    if has_sync:
        n += 1; sync += struct.unpack("<I", h.read(sy["FS_STATE"] + sy["FS_SYNC"], 4))[0] != 0
    if mk % 1000 == 0:
        tot, idle = h.stats(); win.append((tot - idle) / max(1, s.gb_frame() - f0)); f0 = s.gb_frame()
h.close()
print(json.dumps(dict(rom=os.path.basename(rom), mode=mode, win=[round(x) for x in win], sync=round(100 * sync / max(n, 1)))))
