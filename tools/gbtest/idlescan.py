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
  D  a wait (A, B or E) that steps a cell or register meanwhile (a random number, a time-out)
  ?  idle, never left in the blocks              X  work (not counted as idle)
Cycles are shares of the GB's time; HALT is counted apart (Satoru skips it already) and so are the
interrupt routines.

Each loop is named: its code, what ends it (the read that changed when it was left, with the interrupt
routine and instruction that wrote the cell), how often it is entered a frame and how long it turns.

Out: DIR/<game>.json per game, DIR/summary.txt (all games, their loops, and the loop shapes by number of games: a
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


R8 = ["b", "c", "d", "e", "h", "l", "[hl]", "a"]
R16 = ["bc", "de", "hl", "sp"]
R16P = ["bc", "de", "hl", "af"]
CC = ["nz", "z", "nc", "c"]
ALU = ["add a,", "adc a,", "sub ", "sbc a,", "and ", "xor ", "or ", "cp "]
IO = {0x00: "P1", 0x01: "SB", 0x02: "SC", 0x04: "DIV", 0x05: "TIMA", 0x06: "TMA", 0x07: "TAC", 0x0F: "IF", 0x40: "LCDC",
      0x41: "STAT", 0x42: "SCY", 0x43: "SCX", 0x44: "LY", 0x45: "LYC", 0x46: "DMA", 0x4D: "KEY1", 0x4F: "VBK",
      0x55: "HDMA5", 0x70: "SVBK", 0xFF: "IE"}


def ioname(a):
    return IO.get(a & 0xFF, "$%04x" % a) if a >= 0xFF00 else "$%04x" % a


def disasm(b, org):
    """SM83 code as text: [(address, instruction)]"""
    out, i = [], 0
    while i < len(b):
        o = b[i]
        n = LEN[o]
        if i + n > len(b):
            break
        d8 = b[i + 1] if n > 1 else 0
        d16 = b[i + 1] | b[i + 2] << 8 if n > 2 else 0
        rel = org + i + 2 + (d8 - 256 if d8 > 127 else d8)
        x, y, z, p, q = o >> 6, (o >> 3) & 7, o & 7, (o >> 4) & 3, (o >> 3) & 1
        if o == 0xCB:
            c = d8
            t = (["rlc", "rrc", "rl", "rr", "sla", "sra", "swap", "srl"][(c >> 3) & 7] + " " + R8[c & 7]) if c < 0x40 else \
                "%s %d,%s" % (["", "bit", "res", "set"][c >> 6], (c >> 3) & 7, R8[c & 7])
        elif x == 1:
            t = "halt" if o == 0x76 else "ld %s,%s" % (R8[y], R8[z])
        elif x == 2:
            t = ALU[y] + R8[z]
        elif x == 0:
            if z == 0:
                t = ["nop", "ld [$%04x],sp" % d16, "stop", "jr $%04x" % rel][y] if y < 4 else "jr %s,$%04x" % (CC[y - 4], rel)
            elif z == 1:
                t = "add hl,%s" % R16[p] if q else "ld %s,$%04x" % (R16[p], d16)
            elif z == 2:
                m = ["[bc]", "[de]", "[hl+]", "[hl-]"][p]
                t = "ld a,%s" % m if q else "ld %s,a" % m
            elif z == 3:
                t = ("dec " if q else "inc ") + R16[p]
            elif z == 4:
                t = "inc " + R8[y]
            elif z == 5:
                t = "dec " + R8[y]
            elif z == 6:
                t = "ld %s,$%02x" % (R8[y], d8)
            else:
                t = ["rlca", "rrca", "rla", "rra", "daa", "cpl", "scf", "ccf"][y]
        else:
            if z == 0:
                t = "ret " + CC[y] if y < 4 else ["ldh [%s],a" % ioname(0xFF00 | d8), "add sp,$%02x" % d8,
                                                  "ldh a,[%s]" % ioname(0xFF00 | d8), "ld hl,sp+$%02x" % d8][y - 4]
            elif z == 1:
                t = ["ret", "reti", "jp hl", "ld sp,hl"][p] if q else "pop " + R16P[p]
            elif z == 2:
                t = "jp %s,$%04x" % (CC[y], d16) if y < 4 else ["ldh [c],a", "ld [%s],a" % ioname(d16), "ldh a,[c]",
                                                              "ld a,[%s]" % ioname(d16)][y - 4]
            elif z == 3:
                t = {0: "jp $%04x" % d16, 6: "di", 7: "ei"}.get(y, "db $%02x" % o)
            elif z == 4:
                t = "call %s,$%04x" % (CC[y], d16) if y < 4 else "db $%02x" % o
            elif z == 5:
                t = "call $%04x" % d16 if o == 0xCD else "push " + R16P[p] if not q else "db $%02x" % o
            elif z == 6:
                t = ALU[y] + "$%02x" % d8
            else:
                t = "rst $%02x" % (y * 8)
        out.append((org + i, t))
        i += n
    return out


VEC = {0x40: "VBlank", 0x48: "STAT", 0x50: "Timer", 0x58: "Serial", 0x60: "Joypad"}


def describe(h, d):
    """a loop in words: what it is and what ends it"""
    code = "; ".join(t for _, t in disasm(bytes.fromhex(d["bytes"]), int(h.split(":")[1], 16))) if d["bytes"] else ""
    ex = sorted(d.get("exits") or [], key=lambda e: (not (e["vec"] or e["addr"] >= 0xFF00), -e["n"]))
    what = []
    for e in ex[:2]:
        a = e["addr"]
        if a in (0xFF44, 0xFF41):
            what.append("%s %02x>%02x" % (ioname(a), e["from"], e["to"]))
        elif e["vec"]:
            what.append("[%s] %02x>%02x, written by the %s routine at $%04x" % (ioname(a), e["from"], e["to"],
                                                                              VEC.get(e["vec"], "$%02x" % e["vec"]), e["pc"]))
        else:
            what.append("[%s] %02x>%02x" % (ioname(a), e["from"], e["to"]))
    kind = {"A": "waits for the display or a timer", "B": "waits for an interrupt routine", "E": "waits for a key",
            "C": "counts", "D": "waits and counts meanwhile", "?": "idles (never left in the scan)"}[d["cls"]]
    if d["cls"] == "A" and ex and ex[0]["addr"] == 0xFF44:
        kind = "waits for line LY=$%02x" % ex[0]["to"]
    elif d["cls"] == "A" and ex and ex[0]["addr"] == 0xFF41:
        kind = "waits for LCD mode %d" % (ex[0]["to"] & 3)
    elif d["cls"] in "BD" and ex and ex[0]["vec"]:
        kind = "waits for the %s interrupt routine" % VEC.get(ex[0]["vec"], "$%02x" % ex[0]["vec"]) + \
               (", counting meanwhile" if d["cls"] == "D" else "")
    elif d["cls"] == "C" and h.split(":")[1] >= "ff80" and "dec a" in code:
        kind = "counts (sprite DMA wait in HRAM)"
    elif d["cls"] == "C" and ("[hl+]" in code or "[de]" in code):
        kind = "counts (copies or fills memory)"
    if "halt" in code:
        kind += ", with HALT"
    return kind, "; ".join(what), code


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
                 entries=int(q[26]), caller=q[28], exits=[], bytes=q[32] if len(q) > 32 else "")
        if q[30] != "-":
            for x in q[30].split(","):
                a, n, ft, vec, pc = x.split(":")
                d["exits"].append(dict(addr=int(a, 16), n=int(n), **{"from": int(ft[:2], 16)}, to=int(ft[3:], 16),
                                       vec=int(vec, 16), pc=int(pc, 16)))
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
                                       ev=[0] * 7, bytes="", end="", blocks=0, entries=0, caller="", exits={}))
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
                        for x in d["exits"]:
                            e = a["exits"].setdefault(x["addr"], dict(x, n=0))
                            e.update(x, n=e["n"] + x["n"])
                        a["caller"] = d["caller"]
                        for k2 in ("iters", "idle", "count", "idlecyc", "countcyc", "workcyc", "haltcyc", "entries"):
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
            if a["exits"]:
                # what ended it: an interrupt routine's cell, a clock or the keys (not the cell it counts itself)
                w = None
                for top in sorted(a["exits"].values(), key=lambda e: -e["n"]):
                    w = "B" if top["vec"] else "E" if top["addr"] == 0xFF00 else \
                        "A" if top["addr"] in (0xFF41, 0xFF44, 0xFF04, 0xFF05, 0xFF0F) else None
                    if w:
                        break
                if cls == "?" and w:
                    cls = w
                elif cls == "C" and w:
                    cls = "D"       # a wait that counts meanwhile
            frames = len(res["blocks"]) * block
            d = dict(cls=cls, exit=evn[exit_], share=(a["idlecyc"] + a["countcyc"]) / T["total"],
                     idle=a["idlecyc"], count=a["countcyc"], work=a["workcyc"], halt=a["haltcyc"],
                     iters=a["iters"], entries=a["entries"], entries_per_frame=round(a["entries"] / frames, 2),
                     iters_per_entry=round(a["iters"] / max(a["entries"], 1), 1), caller=a["caller"],
                     exits=sorted(a["exits"].values(), key=lambda e: -e["n"]),
                     bytes=a["bytes"], shape=shape(a["bytes"]) if a["bytes"] else "", found=a["found"])
            d["kind"], d["until"], d["code"] = describe(h, d)
            res["heads"][h] = d
        res["status"] = "OK"
    except Exception as e:
        res["status"] = "ERROR %s" % e
    finally:
        r.close()
    json.dump(res, open(os.path.join(out, name + ".json"), "w"), indent=1)
    return name, res


def summary(results, out):
    lines = ["%-40s %5s %6s %6s %6s %6s %6s %6s %6s %6s %4s %s" % ("game", "model", "idle%", "A", "B", "C", "D", "E", "?", "halt%",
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
        lines.append("%-40s %5s %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f %6.1f %4d %s%s" % (
            name[:40], r["model"], 100 * sum(c.values()), 100 * c["A"], 100 * c["B"], 100 * c["C"], 100 * c["D"], 100 * c["E"],
            100 * c["?"], 100 * r["halt"] / r["total"], len(r["blocks"]), r["status"],
            "" if r.get("saturated") else " (not saturated)"))
    lines.append("")
    lines.append("the loops, 1 % of a game's time or more (share, class, bank:address, entries a frame x iterations an entry)")
    for name, r in sorted(results, key=lambda x: x[0].lower()):
        hs = sorted(((h, d) for h, d in r.get("heads", {}).items() if d["share"] >= 0.01), key=lambda x: -x[1]["share"])
        if hs:
            lines.append(name)
        for h, d in hs:
            lines.append("  %5.1f %% %s %s  %.2f x %.1f  %s%s" % (100 * d["share"], d["cls"], h, d["entries_per_frame"],
                                                              d["iters_per_entry"], d["kind"],
                                                              (": " + d["until"]) if d["until"] else ""))
            code = d["code"] if len(d["code"]) <= 150 else d["code"][:150] + " ..."
            lines.append("           %s%s" % (code or "(longer than 256 bytes)", "   (called from $%s)" % d["caller"] if d["caller"] not in ("", "0000") else ""))
    lines.append("")
    lines.append("loop shapes by number of games (share: summed over the games, % of one game's time)")
    for s, (g, sh) in sorted(shapes.items(), key=lambda x: (-len(x[1][0]), -x[1][1]))[:60]:
        lines.append("%4d %7.1f  %s" % (len(g), 100 * sh, s))
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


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
