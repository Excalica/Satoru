#!/usr/bin/env python3
"""Idle loops of Game Boy games, found on the reference core (gbref idlescan).

    idlescan.py ROM_OR_DIR... --out DIR [--block 600] [--max-blocks 20] [--quiet 3] [--jobs N]

Each game runs the gametests start-a script (title screens and menus) to GB frame 2400, then blocks of
--block frames with changing input (a held direction, A and B taps, now and then Start). gbref's idlescan
looks at every instruction of each block and reports its loops. A game is done when --quiet blocks in a
row found no new loop head worth 0.5 % of a block's time (the loop heads are saturated), or after
--max-blocks blocks.

Classes (a loop's idle iterations: registers, writes and reads as the iteration before, the clocks aside):
  A  waits for LY/STAT, DIV/TIMA or IF          B  waits for a cell an interrupt routine writes
  E  waits for the keys                          C  counter: one register or cell steps the same each time
  ?  idle, the exit not seen in the blocks       X  work (not counted as idle)
Cycles are shares of the GB's time; HALT is counted apart (Satoru skips it already) and so are the
interrupt routines.

Out: DIR/<game>.json per game, DIR/summary.txt (all games, and the loop shapes by number of games: a
shape is the loop's instructions with their operands blanked)."""
import argparse, json, os, subprocess, sys, hashlib, concurrent.futures
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
GBREF = os.path.join(HERE, "build", "gbref")

# SM83 instruction lengths (CB-prefixed: 2)
LEN = [1] * 256
for o in (0x06, 0x0E, 0x16, 0x1E, 0x26, 0x2E, 0x36, 0x3E, 0x18, 0x20, 0x28, 0x30, 0x38, 0xC6, 0xCE, 0xD6, 0xDE,
          0xE6, 0xEE, 0xF6, 0xFE, 0xE0, 0xF0, 0xE8, 0xF8, 0xCB, 0x10):
    LEN[o] = 2
for o in (0x01, 0x11, 0x21, 0x31, 0x08, 0xC2, 0xC3, 0xCA, 0xD2, 0xDA, 0xC4, 0xCC, 0xCD, 0xD4, 0xDC, 0xEA, 0xFA):
    LEN[o] = 3
# operands that matter for the shape (I/O ports): kept
KEEP_IO = (0xE0, 0xF0)


def shape(hexbytes):
    """the loop's instructions, operands blanked (high-page I/O ports kept: ldh a,[$44] is not ldh a,[$80])"""
    b = bytes.fromhex(hexbytes)
    out, i = [], 0
    while i < len(b):
        o = b[i]
        n = LEN[o]
        if o in KEEP_IO and i + 1 < len(b) and b[i + 1] < 0x80:
            out.append("%02x%02x" % (o, b[i + 1]))
        elif o == 0xCB and i + 1 < len(b):
            out.append("cb%02x" % b[i + 1])
        else:
            out.append("%02x" % o + "__" * (n - 1))
        i += n
    return " ".join(out)


class Ref:
    def __init__(self, rom, model):
        self.p = subprocess.Popen([GBREF, rom, model], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True, bufsize=1)

    def cmd(self, line):
        self.p.stdin.write(line + "\n")
        self.p.stdin.flush()
        out = []
        while True:
            l = self.p.stdout.readline()
            if not l:
                raise RuntimeError("gbref died during %r" % line)
            l = l.rstrip("\n")
            if l == "ok":
                return out
            if l.startswith("error"):
                raise RuntimeError(l)
            out.append(l)

    def close(self):
        try:
            self.cmd("quit")
        except Exception:
            pass
        self.p.kill()


def parse(path):
    lines = open(path).read().split("\n")
    q = lines[0].split()
    tot = dict(total=int(q[1]), isr=int(q[3]), halt=int(q[5]))
    heads = {}
    for l in lines[1:]:
        if not l:
            continue
        q = l.split()
        d = dict(end=q[2], iters=int(q[4]), idle=int(q[6]), count=int(q[8]), idlecyc=int(q[10]),
                 countcyc=int(q[12]), workcyc=int(q[14]), haltcyc=int(q[16]), ev=[int(x) for x in q[18:25]],
                 bytes=q[26] if len(q) > 26 else "")
        heads[q[0]] = d
    return tot, heads


def model_of(rom):
    h = open(rom, "rb").read(0x150)
    return "CGB" if h[0x143] in (0x80, 0xC0) else "DMG"


def block_keys(i):
    """input of block i (start-a is over): a held direction, taps of A and B, Start every 7th block"""
    d = [0x40, 0x10, 0x80, 0x20][i % 4]
    ev = [(0, d)]
    for k in range(0, 600, 50):
        ev.append((k + 20, d | (0x01 if (k // 50) % 2 == 0 else 0x02)))
        ev.append((k + 26, d))
    if i % 7 == 6:
        ev.append((300, 0x08))
        ev.append((306, d))
    return ev


def scan_game(rom, out, block, max_blocks, quiet, tmp):
    name = os.path.splitext(os.path.basename(rom))[0]
    model = model_of(rom)
    r = Ref(rom, model)
    res = dict(file=os.path.basename(rom), model=model, blocks=[], heads={})
    try:
        # start-a (gametests): Start / A every 120 frames from 360
        for i in range(11):
            f = 360 + 120 * i
            r.cmd("frames %d" % (f - int(r.cmd("frame")[0])))
            r.cmd("keys %x" % (0x08 if i % 3 == 0 else 0x01))
            r.cmd("frames 6")
            r.cmd("keys 0")
        r.cmd("frames %d" % (2400 - int(r.cmd("frame")[0])))
        agg = defaultdict(lambda: dict(iters=0, idle=0, count=0, idlecyc=0, countcyc=0, workcyc=0, haltcyc=0,
                                       ev=[0] * 7, bytes="", end="", blocks=0))
        T = Counter()
        still = 0
        for b in range(max_blocks):
            path = os.path.join(tmp, "%s.%d.txt" % (hashlib.sha1(rom.encode()).hexdigest()[:10], b))
            # the block's input in pieces between key changes, each scanned
            ev = block_keys(b) + [(block, None)]
            new = 0
            bt = Counter()
            for (f0, k), (f1, _) in zip(ev, ev[1:]):
                if k is not None:
                    r.cmd("keys %x" % k)
                if f1 > f0:
                    r.cmd("idlescan %d %s" % (f1 - f0, path))
                    tot, heads = parse(path)
                    bt.update(tot)
                    for h, d in heads.items():
                        a = agg[h]
                        first = a["blocks"] == 0 and (d["idlecyc"] + d["countcyc"]) > 0
                        for k2 in ("iters", "idle", "count", "idlecyc", "countcyc", "workcyc", "haltcyc"):
                            a[k2] += d[k2]
                        a["ev"] = [x + y for x, y in zip(a["ev"], d["ev"])]
                        a["bytes"], a["end"] = d["bytes"], d["end"]
                        if d["idlecyc"] + d["countcyc"] > 0:
                            a["blocks"] += 1
                        a.setdefault("found", b)
                        if first:
                            a["_new"] = b
            os.remove(path)
            # new heads worth 0.5 % of the block
            new = sum(1 for h, a in agg.items() if a.get("_new") == b and a["idlecyc"] + a["countcyc"] > 0.005 * bt["total"])
            T.update(bt)
            res["blocks"].append(dict(block=b, new=new, **{k: bt[k] for k in ("total", "isr", "halt")}))
            still = still + 1 if new == 0 else 0
            if still >= quiet:
                break
        res["saturated"] = still >= quiet
        res["total"] = T["total"]
        res["isr"] = T["isr"]
        res["halt"] = T["halt"]
        for h, a in agg.items():
            a.pop("_new", None)
            if a["idlecyc"] + a["countcyc"] == 0:
                continue
            ev = a["ev"]
            evn = ("ly", "timer", "if", "keys", "isr", "other", "none")
            exit_ = max(range(7), key=lambda j: (ev[j], -j)) if sum(ev) else 6
            cls = "C" if a["countcyc"] > a["idlecyc"] else {0: "A", 1: "A", 2: "A", 3: "E", 4: "B"}.get(exit_, "?")
            res["heads"][h] = dict(cls=cls, exit=evn[exit_], share=(a["idlecyc"] + a["countcyc"]) / T["total"],
                                   idle=a["idlecyc"], count=a["countcyc"], work=a["workcyc"], halt=a["haltcyc"],
                                   iters=a["iters"], bytes=a["bytes"], shape=shape(a["bytes"]) if a["bytes"] else "",
                                   found=a["found"])
        res["status"] = "OK"
    except Exception as e:
        res["status"] = "ERROR %s" % e
    finally:
        r.close()
    json.dump(res, open(os.path.join(out, name + ".json"), "w"), indent=1)
    return name, res


def summary(results, out):
    lines = ["%-40s %5s %6s %6s %6s %6s %6s %6s %6s %4s %s" % ("game", "model", "idle%", "A", "B", "C", "E", "?", "halt%",
                                                                "blk", "status")]
    shapes = defaultdict(lambda: [set(), 0.0])
    for name, r in sorted(results, key=lambda x: x[0].lower()):
        if not r.get("total"):
            lines.append("%-40s %5s %s" % (name[:40], r.get("model", ""), r.get("status")))
            continue
        c = Counter()
        for h, d in r["heads"].items():
            c[d["cls"]] += d["share"]
            if d["shape"]:
                shapes[d["shape"]][0].add(name)
                shapes[d["shape"]][1] += d["share"]
        lines.append("%-40s %5s %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f %4d %s%s" % (
            name[:40], r["model"], 100 * sum(c.values()), 100 * c["A"], 100 * c["B"], 100 * c["C"], 100 * c["E"],
            100 * c["?"], 100 * r["halt"] / r["total"], len(r["blocks"]), r["status"],
            "" if r.get("saturated") else " (not saturated)"))
    lines.append("")
    lines.append("loop shapes by number of games (share: summed over the games, % of one game's time)")
    for s, (g, sh) in sorted(shapes.items(), key=lambda x: (-len(x[1][0]), -x[1][1]))[:60]:
        lines.append("%4d %7.1f  %s" % (len(g), 100 * sh, s))
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines[:len(results) + 1]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roms", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--block", type=int, default=600)
    ap.add_argument("--max-blocks", type=int, default=20)
    ap.add_argument("--quiet", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    a = ap.parse_args()
    roms = []
    for p in a.roms:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                roms += [os.path.join(root, f) for f in sorted(files) if f.lower().endswith((".gb", ".gbc", ".sgb"))]
        else:
            roms.append(p)
    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, "tmp")
    os.makedirs(tmp, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(lambda r: scan_game(r, a.out, a.block, a.max_blocks, a.quiet, tmp), roms))
    summary(results, a.out)


if __name__ == "__main__":
    main()
