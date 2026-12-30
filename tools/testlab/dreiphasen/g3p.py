# Three-phase game test (g3p.py EMU ROM OUT MODEL [JSON]): the same key plan in Satoru (normal and full screen) and in
# mGBA (gbref), three cycles of WIN frames compared with the reference:
#   intro     frames 0 .. INTRO                 no keys
#   (way in)  INTRO .. A0 = INTRO + NAV         Start / A every 60 frames (+ one Start at A0-12 if the game would
#                                               otherwise sit in its pause menu: pausecheck.py)
#   ingame A  A0 .. A1 = A0 + WIN               a play pattern (A, a direction, B, A + direction) every 120 frames
#   (on)      A1 .. B0 = A1 + GAP               the play pattern goes on
#   ingame B  B0 .. B1 = B0 + WIN
# The game runs three times in Satoru: a first pass in the normal screen that finds the key frames and takes the
# pictures (at every check point also the full screen picture, from the same machine state), then one undisturbed
# replay each in the normal screen and in full screen for speed and hangs.
# Before each key press Satoru looks within +-W frames for the frame whose WRAM+HRAM (at GB line 144)
# equals gbref's at that press, and presses there, so both stay in step as long as they can.
# Result (OUT/res.json): speed per cycle and mode (w0 normal, w1 full screen: GB frames per GBA frame in %), a picture
# score against the reference every CP frames of each cycle (rows: frame, normal %, full screen %), the full screen
# picture against Satoru's normal picture (fn: frame, %), how blank the pictures are (uni: frame, reference, normal),
# the state distance at every key press (kd: frame, bytes), hangs, and the checkpoints at which the GB stack pointer
# was outside RAM (spout). OUT/sheet.png: reference / normal / full screen pictures,
# one cycle a row (stays on this machine: game pictures are not published).
import sys, os, struct, subprocess, json, hashlib, time
sys.path.insert(0, os.environ["GBTEST"])
from harness import Harness, symbols, Satoru
from PIL import Image
from collections import Counter
emu, rom, out, model = sys.argv[1:5]
cfg = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
INTRO = cfg.get("intro", 1200); NAV = cfg.get("nav", 3000); WIN = cfg.get("win", 1200); GAP = cfg.get("gap", 5000)
CP = cfg.get("cp", 100); W = 8; FAR = cfg.get("far", 300)
A0 = INTRO + NAV; A1 = A0 + WIN; B0 = A1 + GAP; B1 = B0 + WIN; END = B1; PH = A0
os.makedirs(out, exist_ok=True)

def plan():
    ev = []
    for f in range(INTRO, PH, 60):
        ev += [(f, 8, 5), (f + 30, 1, 5)]
    dirs = [0x10, 0x10, 0x20, 0x40, 0x80, 0x10, 0x80, 0x40]
    for i, f in enumerate(range(PH, END - 20, 120)):
        d = dirs[i % len(dirs)]
        ev += [(f, 1, 5), (f + 20, d, 40), (f + 70, 2, 5), (f + 90, 1 | d, 20)]
    return [tuple(x) for x in cfg.get("keys", ev)]
K = plan()
# no pause menu in ingame A/B: if the way in left the game paused, one more Start just before A0 (pausecheck.py)
PAUSE = None
if "keys" not in cfg and not os.environ.get("NOPAUSECHECK"):
    import pausecheck
    K, PAUSE = pausecheck.choose(rom, model, K, A0, out + "/pc")
SH = [f for a, b in ((0, INTRO), (A0, A1), (B0, B1)) for f in range(a + CP, b + 1, CP)]
NS = 8      # reference pictures in a row at every check point: the two sides show the same moment some frames apart
NK = 8      # Satoru's normal pictures in a row (the full screen picture is compared with these)
def shotname(mode, f, k): return "%s/sat%d_%d%s.png" % (out, mode, f, "" if k == 2 else "_%d" % k)
def slot(h, c):
    # state slots 0-f (the harness reads the number as hex); a rejected command must not go unnoticed
    r = h.cmd(c)
    if r: raise RuntimeError("%s: %s" % (c, r))
def run_to(h, s, f):
    # run to GB frame f -> False if the game stands still (fewer than 30 GB frames in 3000 GBA frames)
    while s.gb_frame() < f:
        g = s.gb_frame()
        if not s.run_gb_frames(min(f, g + 100), absolute=True, max_gba_frames=3000) and s.gb_frame() < g + 30: return False
    return True
def hsh(w, hr): return hashlib.md5(w[0x100:0x1f00] + hr).hexdigest()

# --- reference
cmds = []; cur = 0
ev = sorted([(f, 0, "peek C000 8192") for f, m, l in K] + [(f, 1, "peek FF80 127") for f, m, l in K] +
            [(f, 2, "keys %x" % m) for f, m, l in K] + [(f + l, 2, "keys 0") for f, m, l in K] +
            [(f + k, 3, "shot %s/ref_%d%s.png" % (out, f, "_%d" % k if k else "")) for f in SH for k in range(NS)])
for f, _, c in ev:
    if f > cur: cmds.append("frames %d" % (f - cur)); cur = f
    cmds.append(c)
cmds.append("quit")
try:
    r = subprocess.run([os.environ["GBTEST"] + "/build/gbref", rom, model], input="\n".join(cmds) + "\n",
                       capture_output=True, text=True, timeout=cfg.get("reftimeout", 1800)).stdout.split("\n")
except subprocess.TimeoutExpired:   # the reference hangs on the ROM (Kou Dai Yao Guai - Bai Jin Ban): Satoru alone
    r = ["reference timed out"]
pk = [l for l in r if len(l) in (16384, 254)]
NOREF = len(pk) < 2 * len(K)    # the reference could not run the ROM (mGBA: "cannot create core"): Satoru alone,
if NOREF:                       # the key plan by frame number, speed and hangs only, no picture comparison
    why = [l for l in r if l.strip()][:1]
    print("NOREF", (why or ["no output"])[0][:80], file=sys.stderr)
refst = [] if NOREF else [bytes.fromhex(pk[2 * i])[0xa0:0x1f00] + bytes.fromhex(pk[2 * i + 1])[:0x70] for i in range(len(K))]

def game_image(path, out):
    """the ROM as the Satoru-Multi-Patcher builds it (rom.go gameImage, via $GAMEIMAGE; not set: as it is)"""
    import subprocess, os as _os
    if not _os.environ.get("GAMEIMAGE"): return open(path, "rb").read()
    o = out + "/gameimage.bin"
    e = dict(_os.environ, GAMEIMAGE_IN=path, GAMEIMAGE_OUT=o)
    r = subprocess.run([_os.environ["GAMEIMAGE"], "-test.run", "TestGameImageCLI"], env=e, capture_output=True)
    return open(o, "rb").read() if r.returncode == 0 and _os.path.exists(o) else open(path, "rb").read()
sy = symbols(emu.replace(".gba", ".elf"))
open(out + "/x.gba", "wb").write(open(emu, "rb").read() + game_image(rom, out))
res = {"pause": PAUSE}
presses = []
for mode in (() if NOREF else (0,)):
    sav = out + "/x.sav"
    if os.path.exists(sav): os.remove(sav)
    h = Harness(out + "/x.gba", save=sav, sram_kb=64); s = Satoru(h, sy)
    h.frames(120); h.write(sy["stretchmode"], bytes([1 if mode == 2 else mode])); h.frames(2)
    CORE = [False]   # the last at144 stopped at line 144, in the emulator core (elsewhere r11 is not the GB SP)
    def at144(f):
        if s.gb_frame() >= f: CORE[0] = False; return True
        if s.gb_frame() < f - 2 and not run_to(h, s, f - 2):
            print("RUN-TIMEOUT", mode, f, s.gb_frame(), h.frame(), ["%x"%x for x in h.regs()], file=sys.stderr)
            h.shot("%s/stuck%d.png" % (out, mode)); return False
        # LCD off: no line 144 in that frame; then stop at the frame start instead
        slot(h, "ssave e")
        if h.until(sy["line144"], 60, (10, Satoru.OFF_FRAME, f & 0xff)) and s.gb_frame() == f: CORE[0] = True; return True
        slot(h, "sload e")
        CORE[0] = False
        return run_to(h, s, f)
    def step(n):
        # n GBA frames, and at least n GB frames where the game runs below full speed
        g = s.gb_frame() + n
        h.frames(n)
        if s.gb_frame() < g: s.run_gb_frames(g, absolute=True, step=1, max_gba_frames=40 * n); h.frames(1)
    def state():
        w = b"".join(s.gb_read(0xC000 + a, 256) for a in range(0, 0x1000, 256)) + \
            b"".join(s.gb_read(0xD000 + a, 256) for a in range(0, 0x1000, 256))
        return w[0xa0:0x1f00] + s.gb_read(0xFF80, 0x70)
    def idx(a): return a - 0xC0A0 if 0xC0A0 <= a < 0xDF00 else (a - 0xFF80 + 0x1e60 if 0xFF80 <= a < 0xFFF0 else None)
    def search(i, centre, ww):
        # the frame in centre-ww .. centre+ww whose state is nearest to the reference's at key press i (the bytes around
        # the stack pointer don't count) -> (bytes that differ, frame), kept in slot 0; None: the game stopped
        c0 = max(centre - ww, s.gb_frame() + 1)
        best = None
        for c in range(c0, c0 + 2 * ww + 1):
            if not at144(c): return None
            sp = h.regs()[11] >> 16
            st = bytearray(state())
            for a in range(sp - 0x40, sp + 0x8):
                k = idx(a & 0xffff)
                if k is not None and k < len(refst[i]): st[k] = refst[i][k]
            d = sum(1 for x, y in zip(st, refst[i]) if x != y)
            if best is None or d < best[0] or (d == best[0] and abs(c - centre) < abs(best[1] - centre)):
                best = (d, c)
                slot(h, "ssave 0")
                if d == 0 and c >= centre: break   # a state that stands still matches many frames: the one nearest to the centre
        return best
    koff = None; exact = 0; near = 0; hang = None; diffs = []; spout = []; kt = []
    # how many frames Satoru is behind the reference (boot): from the first key press, so that the intro's pictures
    # are compared at the same moment; then back to the start
    slot(h, "ssave d")
    b = search(0, K[0][0], 150)
    if b and b[0] <= 32: koff = b[1] - K[0][0]
    slot(h, "sload d")
    t0g, t0f = s.gb_frame(), h.frame(); gph = fph = None
    ev = sorted([(f, 0, i) for i, (f, m, l) in enumerate(K)] + [(f, 1, i) for i, f in enumerate(SH)])
    rel = None
    for f, t, i in ev:
        # the key is let go before the next press is looked for; a check picture during a press comes first
        if rel is not None and (t == 0 or rel <= f + (koff or 0)):
            if not at144(rel): hang = f; break
            h.cmd("keys 0"); rel = None
        if t == 0:
            fm, m, l = K[i]
            if koff is not None: slot(h, "ssave c")
            best = search(i, f + (koff if koff is not None else 0), 150 if koff is None else W)
            if best is None: hang = f; break
            if koff is not None and best[0] > FAR:
                # nothing like the reference's state within W frames (Shantae: the nearest one led into its pause
                # menu): the game has gone its own way, the key is pressed at the reference's frame
                slot(h, "sload c")
                if not at144(f + koff): hang = f; break
                best = (best[0], f + koff)
            else:
                slot(h, "sload 0")
            koff = best[1] - f; diffs.append(best[0]); kt.append((f, koff))
            if os.environ.get("DBG"):
                st = state(); dd = [k for k, (x, y) in enumerate(zip(st, refst[i])) if x != y]
                print("DBG", f, best, ["%04x:%02x/%02x" % ((0xC0A0 + k) if k < 0x1e60 else (0xFF80 + k - 0x1e60), st[k], refst[i][k]) for k in dd[:12]], file=sys.stderr)
            exact += best[0] == 0; near += best[0] <= 32
            if gph is None and f >= PH: gph, fph = s.gb_frame(), h.frame()
            h.cmd("keys %x" % m); rel = best[1] + l
            presses.append((best[1], m, l))
        else:
            kt.append((f, koff or 0))
            if not at144(f + (koff or 0)): hang = f; break
            if CORE[0] and not 0xC000 <= (h.regs()[11] >> 16) <= 0xFFFE: spout.append(f)
            slot(h, "ssave f")
            for k in range(1, NK + 1):
                step(1); h.shot(shotname(0, f, k))
            slot(h, "sload f")
            # the full screen picture of the same moment: the mode is switched here (its first whole picture comes
            # 4 frames later and shows what the normal screen shows then), and the state taken back
            h.write(sy["stretchmode"], b"\x01"); h.frames(1)
            h.write(sy["FS_STATE"] + sy["FS_FORCE"], struct.pack("<I", 1))
            step(4); h.shot(shotname(2, f, 2)); step(2); h.shot(shotname(2, f, 6))
            slot(h, "sload f")
    res["kd"] = [[K[j][0], d] for j, d in enumerate(diffs)]
    res["hang%d" % mode] = hang
    res["spout"] = spout
    res["exact%d" % mode] = "%d/%d" % (exact, len(K))
    res["near%d" % mode] = "%d/%d" % (near, len(K))
    res["koff%d" % mode] = koff
    res["firstbad%d" % mode] = next((K[j][0] for j, d in enumerate(diffs) if d > 32), None)
    g1, f1 = s.gb_frame(), h.frame()
    res["speed%d" % mode] = round(100.0 * (g1 - t0g) / max(1, f1 - t0f), 1)
    res["speedph%d" % mode] = round(100.0 * (g1 - gph) / max(1, f1 - fph), 1) if gph else None
    h.close()

def replay(mode):
    sav = out + "/x.sav"
    if os.path.exists(sav): os.remove(sav)
    h = Harness(out + "/x.gba", save=sav, sram_kb=64); s = Satoru(h, sy)
    h.frames(120); h.write(sy["stretchmode"], bytes([mode])); h.frames(2)
    def at144(f):
        if s.gb_frame() >= f: return True
        if s.gb_frame() < f - 2 and not run_to(h, s, f - 2): return False
        slot(h, "ssave e")
        if h.until(sy["line144"], 60, (10, Satoru.OFF_FRAME, f & 0xff)) and s.gb_frame() == f: return True
        slot(h, "sload e")
        return run_to(h, s, f)
    ko = res["koff0"] or 0
    def kat(f):
        # Satoru's frame for the reference's frame f: the offset the first pass had there
        x = [k for g, k in kt if g <= f]
        return f + (x[-1] if x else (kt[0][1] if kt else 0))
    ev = sorted([(f, 0, (m, l)) for f, m, l in presses] +
                [(30, 2, "i0")] + [(kat(f), 2, n) for n, f in (("i1", INTRO), ("a0", A0), ("a1", A1), ("b0", B0), ("b1", B1))],
                key=lambda e: (e[0], e[1]))
    g0, f0 = s.gb_frame(), h.frame(); hang = None; rel = None; marks = {}
    for f, t, x in ev:
        if rel is not None and rel <= f:
            if not at144(rel): hang = rel; break
            h.cmd("keys 0"); rel = None
        if not at144(f): hang = f; break
        if t == 0:
            h.cmd("keys %x" % x[0]); rel = f + x[1]
        else:
            marks[x] = (s.gb_frame(), h.frame())
    if hang is None and not at144(kat(END)): hang = END
    if hang is not None:
        h.shot("%s/stuck%d.png" % (out, mode)); print("HANG", mode, hang, s.gb_frame(), file=sys.stderr)
    res["rhang%d" % mode] = hang
    res["rspeed%d" % mode] = round(100.0 * (s.gb_frame() - g0) / max(1, h.frame() - f0), 1)
    res["frames%d" % mode] = s.gb_frame()
    def sp(a, b):
        a, b = marks.get(a), marks.get(b)
        return round(100.0 * (b[0] - a[0]) / max(1, b[1] - a[1]), 1) if a and b else None
    res["w%d" % mode] = dict(intro=sp("i0", "i1"), a=sp("a0", "a1"), b=sp("b0", "b1"))
    h.close()
if NOREF:
    res.update(noref=(why or ["no output"])[0][:80], koff0=0, hang0=None, spout=[], kd=[], exact0=None, near0=None, firstbad0=None)
    kt = []
    presses = [(f, m, l) for f, m, l in K]
json.dump(presses, open(out + "/presses.json", "w"))
replay(0); replay(1)
if NOREF:
    res.update(rows=[], fn=[], uni=[], plan=dict(intro=INTRO, a0=A0, a1=A1, b0=B0, b1=B1, cp=CP))
    json.dump(res, open(out + "/res.json", "w"))
    print(os.path.basename(rom)[:40], json.dumps(res))
    sys.exit(0)

IDX2 = [((y * 231) >> 8) * 160 + ((x * 171) >> 8) for y in range(160) for x in range(240)]
def px(im): return list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
def score(a, mode, b):
    # a: Satoru's screen (mode 0: 240x160 with the GB picture at 40,8; mode 2: full screen), b: a 160x144 picture.
    # Each colour of a counts as the colour of b it meets most often; -> % of the points where b has another one
    lb = px(b)
    if mode == 0: la = px(a.crop((40, 8, 200, 152)))
    else: la = px(a); lb = [lb[i] for i in IDX2]
    c = Counter(zip(la, lb)); m = {}; ok = 0
    for (pa, pb), n in c.most_common():
        if m.setdefault(pa, pb) == pb: ok += n
    return (len(la) - ok) * 100.0 / len(la)
def best(a, mode, others):
    # the smallest difference to any of the pictures (the first one that fits ends the search)
    m = None
    for b in others:
        x = score(a, mode, b); m = x if m is None else min(m, x)
        if m <= 1.0: break
    return None if m is None else round(m, 1)
def share(a):
    # part of the picture that has its most frequent colour (1.0: blank)
    return round(max(n for n, c in a.getcolors(160 * 144)) / float(160 * 144), 3)
rows = []; fn = []; uni = []
def opn(p): return Image.open(p).convert("RGB") if os.path.exists(p) else None
for f in SH:
    refs = [x for x in (opn("%s/ref_%d%s.png" % (out, f, "_%d" % k if k else "")) for k in range(NS)) if x]
    nrm = [x for x in (opn(shotname(0, f, k)) for k in [2, 4, 6] + [k for k in range(1, NK + 1) if k not in (2, 4, 6)]) if x]
    full = [x for x in (opn(shotname(2, f, k)) for k in (6, 2)) if x]
    rows.append([f, best(nrm[0], 0, refs[:4]) if nrm and refs else None,
                 min(best(x, 2, refs[3:] + refs[:3]) for x in full) if full and refs else None])
    if nrm and refs:
        crops = [x.crop((40, 8, 200, 152)) for x in nrm]
        uni.append([f, share(refs[0]), share(crops[0])])
        # full screen against Satoru's own normal picture: the same game state, whatever the reference does
        if full: fn.append([f, min(best(x, 2, crops[1:] + crops[:1]) for x in full)])
res["rows"] = rows
res["fn"] = fn
res["uni"] = uni
res["plan"] = dict(intro=INTRO, a0=A0, a1=A1, b0=B0, b1=B1, cp=CP)
json.dump(res, open(out + "/res.json", "w"))
n = len(SH); cols = WIN // CP; Wd, Hd = 162, 146
im = Image.new("RGB", (cols * Wd, ((n + cols - 1) // cols) * (3 * Hd + 5)), (60, 60, 60))
for i, f in enumerate(SH):
    x = (i % cols) * Wd; y = (i // cols) * (3 * Hd + 5)
    for j, p in enumerate(["%s/ref_%d.png" % (out, f), shotname(0, f, 2), shotname(2, f, 6)]):
        if not os.path.exists(p): continue
        a = Image.open(p).convert("RGB")
        if j == 1: a = a.crop((40, 8, 200, 152))
        if j == 2: a = a.resize((160, 144))
        im.paste(a, (x, y + j * Hd))
im.save(out + "/sheet.png")
print(os.path.basename(rom)[:40], json.dumps({k: v for k, v in res.items() if k not in ("rows", "kd", "fn", "uni")}))
for r in rows: print("  %5d N %s F %s" % tuple(r))
