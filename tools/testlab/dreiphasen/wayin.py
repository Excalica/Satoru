#!/usr/bin/env python3
"""wayin.py LIST.json OUT.json [--jobs N] [--tries N] [--filter REGEX]: a way into each game for perf.py.

perf.py's own way in (Start / A every 60 frames from INTRO to A0) leaves many games in a menu, at a name entry or
in a demo. Here mGBA (gbref) tries that and TRIES random ways in (presses of Start, A, B, Select and directions
over INTRO .. A0-60, as gamescan's explore makes them), each followed by perf.py's play pattern. What counts is
whether the game then answers the keys: the same way in is played again without any key after A0, and the two
runs are compared every STEP frames over A0+60 .. A0+PROBE. `resp` is the mean share of the picture that differs
between them: a game one plays differs a lot, a menu a little, a demo or a text screen not at all. (A way in
whose pictures hardly move is left out: two different still screens would count as a full answer.)
A random way in is taken only if it answers clearly more than perf.py's own (twice as much and 1 % of the picture
more); perf.py's own counts with the better of its two forms, as it is and with the Start press pausecheck.py
may add before A0. OUT.json: {id: {"wayin": [[frame, keys, length]...], "wayin_info": {...}}}, the form run3.py hands to
perf.py; games that keep the default way in have only wayin_info. Games already in OUT.json are skipped.
"""
import argparse, json, os, random, re, shutil, subprocess, sys, tempfile, zlib
from multiprocessing import Pool
GBREF = os.environ["GBTEST"] + "/build/gbref"
INTRO, NAV = 1200, 3000
A0 = INTRO + NAV
PROBE, STEP = 900, 15
KEYS = [(8, 3), (1, 6), (2, 1), (0x10, 3), (0x20, 1), (0x80, 2), (0x40, 1), (0x11, 2), (4, 1)]   # gamescan EXPLORE_KEYS


def default_way():
    ev = []
    for f in range(INTRO, A0, 60):
        ev += [(f, 8, 5), (f + 30, 1, 5)]
    return ev


def random_way(rnd):
    keys = [k for k, w in KEYS for _ in range(w)]
    ev, t = [], INTRO + rnd.randrange(60)
    while t < A0 - 60:
        hold = rnd.choice((4, 4, 8, 20, 40))
        ev.append((t, rnd.choice(keys), hold))
        t += hold + rnd.randrange(10, 70)
    return ev


def play():
    dirs = [0x10, 0x10, 0x20, 0x40, 0x80, 0x10, 0x80, 0x40]
    ev = []
    for i, f in enumerate(range(A0, A0 + PROBE, 120)):
        d = dirs[i % len(dirs)]
        ev += [(f, 1, 5), (f + 20, d, 40), (f + 70, 2, 5), (f + 90, 1 | d, 20)]
    return ev


def pictures(rom, model, keys, d):
    """mGBA's pictures at A0+60 .. A0+PROBE under these presses, or None"""
    os.makedirs(d, exist_ok=True)
    frames = list(range(A0 + 60, A0 + PROBE + 1, STEP))
    ev = sorted([(f, 0, "keys %x" % m) for f, m, l in keys] + [(f + l, 0, "keys 0") for f, m, l in keys] +
                [(f, 1, "shot %s/p%d.png" % (d, f)) for f in frames])
    cmds, cur = [], 0
    for f, _, c in ev:
        if f > A0 + PROBE:
            break
        if f > cur:
            cmds.append("frames %d" % (f - cur))
            cur = f
        cmds.append(c)
    cmds.append("quit")
    try:
        subprocess.run([GBREF, rom, model], input="\n".join(cmds) + "\n", capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return None
    from PIL import Image
    out = []
    for f in frames:
        p = "%s/p%d.png" % (d, f)
        if not os.path.exists(p):
            return None
        out.append(Image.open(p).convert("L").tobytes())
    shutil.rmtree(d, ignore_errors=True)
    return out


def differ(a, b):
    return sum(1 for x, y in zip(a, b) if x != y) / float(len(a))


def measure(rom, model, way, d):
    p = pictures(rom, model, way + play(), d + "/k")
    q = pictures(rom, model, way, d + "/n")
    if p is None or q is None:
        return None
    return dict(resp=round(sum(differ(a, b) for a, b in zip(p, q)) / len(p), 4),
                move=round(sum(differ(a, b) for a, b in zip(p, p[1:])) / (len(p) - 1), 4), distinct=len(set(p)))


def job(t):
    g, tries = t
    tmp = tempfile.mkdtemp()
    try:
        rnd = random.Random(zlib.crc32(g["name"].encode()))
        base = measure(g["path"], g["model"], default_way(), tmp)
        if base is None:
            return g["id"], dict(wayin_info=dict(error="no reference"))
        # perf.py's pausecheck may add a Start just before A0 to leave a pause menu: the default counts with it too
        b2 = measure(g["path"], g["model"], default_way() + [(A0 - 12, 8, 5)], tmp)
        if b2 and b2["resp"] > base["resp"]:
            base = dict(b2, unpaused=True)
        best = None
        for n in range(tries):
            way = random_way(rnd)
            m = measure(g["path"], g["model"], way, tmp)
            # two still screens that differ from one another answer "fully" too: the picture must also move
            if m and m["distinct"] >= 15 and m["move"] >= 0.01 and (best is None or m["resp"] > best[0]["resp"]):
                best = (m, way, n)
        info = dict(default=base, best=best[0] if best else None, chosen=False)
        if best and best[0]["resp"] > max(2 * base["resp"], base["resp"] + 0.01):
            info["chosen"] = True
            return g["id"], dict(wayin=best[1], wayin_info=info)
        return g["id"], dict(wayin_info=info)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("list")
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--tries", type=int, default=5)
    ap.add_argument("--filter")
    a = ap.parse_args()
    games = json.load(open(a.list))
    res = json.load(open(a.out)) if os.path.exists(a.out) else {}
    todo = [g for g in games if g["id"] not in res and (not a.filter or re.search(a.filter, g["name"]))]
    print("%d games to do" % len(todo), flush=True)
    with Pool(a.jobs) as pool:
        for n, (id, r) in enumerate(pool.imap_unordered(job, [(g, a.tries) for g in todo]), 1):
            res[id] = r
            if n % 50 == 0 or n == len(todo):
                json.dump(res, open(a.out + ".tmp", "w"))
                os.replace(a.out + ".tmp", a.out)
                print("  %d/%d, %d with a way in of their own" % (n, len(todo), sum("wayin" in v for v in res.values())), flush=True)


if __name__ == "__main__":
    main()
