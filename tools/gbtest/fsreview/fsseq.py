#!/usr/bin/env python3
"""Shoot a short sequence of frames from a game in normal or full screen mode, to compare builds.

    python3 tools/gbtest/fsreview/fsseq.py --emu satoru.gba --rom game.gbc --at 990 --full --force --out DIR

Plays the fixed key plan of the 10k-frame game runs (Start at 300, 360, ...; A 30 frames later; from frame
3000 A, a direction, B and A+direction every 120 frames) up to GB frame --at, then takes --count shots
--step GB frames apart (DIR/shot_NN.png). --full switches to full screen 2 frames after boot (stretchmode 1),
--force sets fs_rate to 60 so every frame is drawn. Screenshots of commercial games stay local (AGENTS.md).
"""
import argparse, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from harness import Harness, symbols, Satoru

ap = argparse.ArgumentParser()
ap.add_argument("--emu", required=True); ap.add_argument("--rom", required=True)
ap.add_argument("--out", required=True); ap.add_argument("--at", type=int, required=True)
ap.add_argument("--count", type=int, default=6); ap.add_argument("--step", type=int, default=4)
ap.add_argument("--full", action="store_true"); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
img = os.path.join(a.out, "x.gba")
open(img, "wb").write(open(a.emu, "rb").read() + open(a.rom, "rb").read())
sy = symbols(a.emu[:-4] + ".elf"); h = Harness(img); s = Satoru(h, sy)
h.frames(120)
if a.full:
    h.write(sy["stretchmode"], bytes([1])); h.frames(2)
    if a.force: h.write(sy["fs_rate"], bytes([1]))   # (FS_FORCE is in VRAM, which takes no byte writes)
ev = []
for f in range(300, 3000, 60): ev += [(f, 8, 5), (f + 30, 1, 5)]
dirs = [0x10, 0x10, 0x20, 0x40, 0x80, 0x10, 0x80, 0x40]
for i, f in enumerate(range(3000, a.at, 120)):
    d = dirs[i % 8]; ev += [(f, 1, 5), (f + 20, d, 40), (f + 70, 2, 5), (f + 90, 1 | d, 20)]
for f, m, l in sorted(ev):
    if f >= a.at: break
    s.run_gb_frames(f, absolute=True); h.cmd("keys %x" % m); s.run_gb_frames(l); h.cmd("keys 0")
s.run_gb_frames(a.at, absolute=True)
for i in range(a.count):
    s.run_gb_frames(a.step); h.shot(os.path.join(a.out, "shot_%02d.png" % i))
h.close()
