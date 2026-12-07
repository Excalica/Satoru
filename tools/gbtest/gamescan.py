#!/usr/bin/env python3
"""Compare two Satoru builds over many games and say what kind of difference each game shows.

Each game is run in the normal picture and in full screen, with the same keys at the same GB
frames. Every STEP GB frames a checkpoint notes
  - the GB's state (work RAM, VRAM, OAM, HRAM, CGB palettes), one hash per region,
  - the picture (a hash, a hash per band of 8 rows, a coarse 8x6 grid, the number of colours),
  - the busy GBA cycles since the last checkpoint.
A build's records are cached by the hash of its .gba, so a build is measured once.

  gamescan.py run    --emu A.gba --elf A.elf --games LIST --cache DIR
  gamescan.py check  --emu A.gba --elf A.elf --games LIST --cache DIR --out DIR [--profile]
  gamescan.py diff   --old A.gba --old-elf A.elf --new B.gba --new-elf B.elf --games LIST --cache DIR --out DIR
  gamescan.py locate --old A.gba --old-elf A.elf --new B.gba --new-elf B.elf --games LIST --game NAME [--mode full]

check holds one build against fixed limits: runs that stop, hit an instruction the GB does not have, stand
still or stay blank; a full screen that shows something else than the normal picture; windows over real time
(280,896 busy cycles per GB frame), with --profile sorted by what the time goes to in the worst window.

diff sorts each game into classes and groups the games with the same signature:
  state        the GB's state differs: emulation or timing (first frame and regions given; "locate" narrows it
               to the GB frame and the addresses)
  picture      same state, other picture: the GBA side (the bands that differ are given), or a difference
               around the GB's picture (the border of the normal picture)
  full!=normal within one build the full screen shows something else than the normal picture (blank, other
               colours) at two checkpoints in a row: "new" if only the new build does it, "both" if the old did too
  phase        the full screen's picture depends on the GBA frame the mode was entered at (--phases)
  tempo        busy cycles per GB frame: whole run and the worst window between two checkpoints
  ref          (--ref N, check only) the normal picture is unlike the one of mGBA's GB core, which runs the same
               keys beside Satoru: compared up to recolouring, with the frame of mGBA that fits best within a
               few frames (the two do not count frames alike); 3 % of the picture at two checkpoints in a row
  render       (--render N) the normal picture is not what the GB's state asks for: gbrender.py draws BG, window
               and sprites from VRAM, OAM, the palettes and the display registers followed line by line through
               the frame, and the colours of the picture must follow that; by layer, with the bands
LIST is a JSON list of {"name", "path"} or a directory of .gb/.gbc files. ROMs and pictures are never written
to --out, only names and numbers.
"""
import argparse, hashlib, json, os, re, struct, subprocess, sys, tempfile, shutil, multiprocessing, zlib
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from harness import Harness, Satoru, symbols
import pngdec

REAL_TIME = 280896
REGIONS = ("wram", "xram", "vram", "oam", "hram", "pal")


def games_of(arg):
    if os.path.isdir(arg):
        out = []
        for root, _, files in os.walk(arg):
            for f in sorted(files):
                if f.lower().endswith((".gb", ".gbc")):
                    out.append(dict(name=os.path.splitext(f)[0], path=os.path.join(root, f)))
        return out
    return [dict(name=g["name"], path=g["path"]) for g in json.load(open(arg))]


def sha12(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:12]


def key_plan(frames, phase):
    """(GB frame, GBA key mask) events: from frame 600 on Start, then A, before every 300th frame."""
    ev = []
    for f in range(600, frames + 1, 300):
        ev += [(f - 12 + phase, 8), (f - 8 + phase, 0), (f - 6 + phase, 1), (f - 2 + phase, 0)]
    return ev


PLANS, PLAN_TAG = {}, ""    # --plans: ROM path -> key events found by `explore`; their mark in the cache


def plan_for(rom_path, frames, phase):
    """the key events of a game: its own plan (--plans) or key_plan's"""
    if rom_path in PLANS:
        return [(f + phase, k) for f, k in PLANS[rom_path] if f <= frames]
    return key_plan(frames, phase)


def load_plans(a, games):
    global PLAN_TAG
    if not getattr(a, "plans", None):
        return
    d = json.load(open(a.plans))
    for g in games:
        if "events" in d.get(g["name"], ()):
            PLANS[g["path"]] = [tuple(e) for e in d[g["name"]]["events"]]
    PLAN_TAG = "_k" + hashlib.sha1(open(a.plans, "rb").read()).hexdigest()[:8]


def raw_rows(path):
    """The harness's screenshots: 8-bit RGB, no row filter. -> w, h, rows as bytes (pngdec for anything else)."""
    data = open(path, "rb").read()
    w, h, depth, ctype = struct.unpack(">IIBB", data[16:26])
    pos, idat = 8, b""
    while pos < len(data):
        n, typ = struct.unpack(">I4s", data[pos:pos + 8])
        if typ == b"IDAT":
            idat += data[pos + 8:pos + 8 + n]
        pos += 12 + n
    raw = zlib.decompress(idat)
    stride = 1 + w * 3
    if depth != 8 or ctype != 2 or len(raw) != h * stride or any(raw[y * stride] for y in range(h)):
        w, h, rows = pngdec.decode(path)
        return w, h, [bytes(c for px in r for c in px) for r in rows]
    return w, h, [raw[y * stride + 1:(y + 1) * stride] for y in range(h)]


def picture(path, full):
    """-> hash, band hashes, 8x6 grid of greys and colours (up to 64) of the GB's picture in a harness
    screenshot, and a hash of what lies around it (normal picture: the border)."""
    w, h, rows = raw_rows(path)
    if full:
        x0, y0, pw, ph = 0, 0, w, h
    else:
        x0, y0, pw, ph = (w - 160) // 2, (h - 144) // 2, 160, 144
    area = [r[x0 * 3:(x0 + pw) * 3] for r in rows[y0:y0 + ph]]
    edge = hashlib.md5(b"".join(rows[:y0] + rows[y0 + ph:] +
                                [r[:x0 * 3] + r[(x0 + pw) * 3:] for r in rows[y0:y0 + ph]])).hexdigest()[:6]
    bands = [hashlib.md5(b"".join(area[y:y + 8])).hexdigest()[:3] for y in range(0, ph, 8)]
    grid = []
    for gy in range(6):
        ya, yb = gy * ph // 6, (gy + 1) * ph // 6
        for gx in range(8):
            xa, xb = gx * pw // 8 * 3, (gx + 1) * pw // 8 * 3
            s = n = 0
            for r in area[ya:yb:2]:
                seg = r[xa:xb]
                s += sum(seg)
                n += len(seg)
            grid.append(s // n)
    cols = set()
    for r in area[::3]:
        cols.update(r[i:i + 3] for i in range(0, len(r), 9))
        if len(cols) > 64:
            break
    return hashlib.md5(b"".join(area)).hexdigest()[:10], bands, bytes(grid).hex(), min(len(cols), 64), edge


class Run:
    """One game in one build and mode, stopped at GB frames."""
    def __init__(self, emu, elf, rom_path, full, phase=0):
        self.dir = tempfile.mkdtemp()
        img = os.path.join(self.dir, "x.gba")
        open(img, "wb").write(open(emu, "rb").read() + open(rom_path, "rb").read())
        self.rom = rom_path
        self.sy = symbols(elf)
        self.h = Harness(img)
        self.s = Satoru(self.h, self.sy)
        self.full = full = full is True
        self.s.boot()
        if full:
            self.h.frames(phase)                 # the mode is entered at another GBA frame
            self.h.write(self.sy["stretchmode"], b"\x01")
            self.h.frames(2)
        self.h.stats()

    def close(self):
        self.h.close()
        shutil.rmtree(self.dir, True)

    def regions(self):
        s, h, sy = self.s, self.h, self.sy
        r = dict(wram=s.gb_read(0xC000, 0x1000) + s.gb_read(0xD000, 0x1000),
                 vram=h.read(sy["XGB_VRAM"], 0x4000),
                 oam=s.gb_read(0xFE00, 0xA0), hram=s.gb_read(0xFF80, 0x7F),
                 pal=h.read(sy["gbc_palette"], 0x80))
        if "GBC_EXRAM" in sy:
            r["xram"] = h.read(sy["GBC_EXRAM"], 0x6000)
        return r

    REG_AT = dict(lcdc=0, scx=2, scy=3, bgp=7, obp0=8, obp1=9, wx=10, wy=11)   # from lcdctrl on (equates.h)

    def render_check(self):
        """The picture of the next GB frame against gbrender's from the GB's state: the display registers
        are followed line by line through that frame (they and `scanline` lie in 12 bytes: `watch` stops at
        every change), VRAM, OAM and the palettes are taken at its end. -> gbrender.compare's result for the
        screenshot that fits best among the next four GBA frames, with the number of register writes seen.
        A register write lands on the line it was seen in or the next one, by its place in the line; as that
        place is not exact, each line may also take the registers of the line before or after it. The OAM
        is followed line by line too (sprites moved within the frame). None: nothing to hold the picture
        against (Satoru's own screens over the game, the game's LCD off, an SGB screen freeze)."""
        import gbrender
        h, sy, g = self.h, self.sy, self.s.g
        if "darkness" in sy and h.read(sy["darkness"], 1)[0]:
            return None                         # the loading screen or the ROM menu, not the game
        if "sgb_mask" in sy and h.read(g + sy["sgb_mask"], 1)[0]:
            return None
        oamp = sy.get("_gb_oam_buffer_writing")
        oams = [None] * 144
        base = g + sy["lcdctrl"]
        cur = list(h.read(base, 12))
        oampos = self.h.u32(g + sy["scanline_oam_position"])
        oampos -= (oampos & 0x80000000) << 1
        lines, low, writes, pal0, linepal = [None] * 144, False, 0, None, False
        for _ in range(1500):
            r = h.cmd("watch %x 12 2" % base)
            m = re.match(r"pc=\w+ offset=(\d+) (\w\w)->(\w\w)", r[0]) if r and r[-1] == "hit" else None
            if not m:
                break
            off, new = int(m.group(1)), int(m.group(3), 16)
            cur[off] = new
            if off == 4:                        # scanline: a new line starts with the registers as they are
                if new < 144:
                    lines[new], low = tuple(cur), True
                    if oamp:
                        oams[new] = h.read(h.u32(oamp), 0xA0)
                    p = h.read(sy["gbc_palette"], 0x80)
                    linepal = linepal or (pal0 is not None and p != pal0)
                    pal0 = p
                elif low:
                    break
                continue
            writes += 1
            ly = cur[4]
            if ly < 144 and lines[ly] is not None:
                c = re.search(r"r8=(\w+)", r[0])
                cyc = int(c.group(1), 16) if c else 0
                cyc -= (cyc & 0x80000000) << 1
                if cyc >= oampos:               # not yet in HBlank: this line still shows it
                    lines[ly] = tuple(cur)
        if not low:
            return None
        last = None
        for y in range(144):
            last = lines[y] = lines[y] or last or tuple(cur)
        if not any(v[0] & 0x80 for v in lines):
            return None                         # the game's LCD is off
        screen = h.read(h.u32(sy["_gb_oam_buffer_screen"]), 0xA0)
        moved = oamp and len({o for o in oams if o}) > 1   # the OAM changed within the frame
        if "cgbp_state" in sy and h.read(sy["cgbp_state"] + 4, 8) != bytes(8):
            linepal = True                      # Satoru shows per-line palettes (CP_SHOW, CP_DISPLAY): a
                                                # game may write them every other frame only
        st = dict(vram=h.read(sy["XGB_VRAM"], 0x4000), oam=screen,
                  pal=h.read(sy["gbc_palette"], 0x80), cgb=h.read(g + sy["gbcmode"], 1)[0] != 0,
                  sgb=h.read(g + sy["sgbmode"], 1)[0] != 0,
                  linepal=linepal)              # the palettes changed from one line to another
        regs = [{k: v[o] for k, o in self.REG_AT.items()} for v in lines]
        last = screen
        for y in range(144):
            last = oams[y] = oams[y] or last
        variants = []
        for d in (0, -1, 1):
            at = [min(max(y + d, 0), 143) for y in range(144)]
            variants.append(gbrender.render(dict(st, lines=[regs[y] for y in at])))
            if oamp and (moved or oams[0] != screen):   # the OAM the game sees, line by line, too
                variants.append(gbrender.render(dict(st, lines=[regs[y] for y in at],
                                                     oams=[oams[y] for y in at])))
        shot, best = os.path.join(self.dir, "r.png"), None
        for k in range(4):
            h.shot(shot)
            w, hh, rows = raw_rows(shot)
            x0, y0 = (w - 160) // 2, (hh - 144) // 2
            pic = [r[x0 * 3:(x0 + 160) * 3] for r in rows[y0:y0 + 144]]
            c = gbrender.best_of([gbrender.compare(k, l, pic) for k, l in variants])
            del c["lines"]
            if best is None or c["miss"] < best["miss"]:
                best = dict(c, shot=k)
            if c["miss"] == 0:
                break
            h.frames(1)
        best["writes"], best["linepal"], best["oam"] = writes, linepal, bool(moved)
        return best

    def to(self, gbf):
        """Runs to GB frame gbf exactly, stopped at the GB's line 144 (newframe_vblank): the same instant of
        the GB in every build and mode. In full screen a GBA frame can hold no GB frame or two, and ends
        anywhere within one."""
        vbl = self.sy.get("newframe_vblank")
        if vbl is None:
            return self.s.run_gb_frames(gbf, absolute=True, max_gba_frames=1200)
        if gbf - self.s.gb_frame() > 3 and not self.s.run_gb_frames(gbf - 3, absolute=True, max_gba_frames=1200):
            return False
        for _ in range(8):
            if self.s.gb_frame() >= gbf:
                break
            if not self.h.until(vbl, 30):
                return False
            self.h.step(1)
        return self.s.gb_frame() >= gbf

    def play(self, frames, step, phase, on_checkpoint):
        """Runs to GB frame `frames` with the key plan; on_checkpoint(frame) at every step-th frame."""
        ev = plan_for(self.rom, frames, phase if not self.full else 0)
        todo = sorted(set([f for f, _ in ev] + list(range(step, frames + 1, step))))
        keys = dict(ev)
        for f in todo:
            if not self.to(f):
                return False
            if f in keys:
                self.h.cmd("keys %x" % keys[f])
            if f % step == 0:
                on_checkpoint(f)
        return True


REF_LIMIT = 120                                 # seconds gbref has for one command (150 frames: under 1 s)


class Ref:
    """mGBA's GB core (build/gbref) run beside Satoru: the same game, model and keys."""
    def __init__(self, rom_path, model, tmp):
        self.p = subprocess.Popen([os.path.join(HERE, "build", "gbref"), rom_path, model], stdin=subprocess.PIPE,
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.at, self.tmp, self.keys = 0, tmp, []

    def cmd(self, line):
        """one command and its answer. gbref gets REF_LIMIT seconds for it: mGBA never comes back from some
        dumps that lock up (Kou Dai Yao Guai - Bai Jin Ban), and a whole run would wait for it."""
        late = []
        timer = threading.Timer(REF_LIMIT, lambda: (late.append(1), self.p.kill()))
        timer.start()
        try:
            self.p.stdin.write(line + "\n")
            self.p.stdin.flush()
            out = []
            while True:
                l = self.p.stdout.readline()
                if not l:
                    break
                l = l.rstrip("\n")
                if l == "ok":
                    return out
                out.append(l)
        except OSError:                         # it is gone already: the write finds the pipe closed
            pass
        finally:
            timer.cancel()
        raise RuntimeError("gbref %s during %r" % ("gave no answer in %d s" % REF_LIMIT if late else "died", line))

    def to(self, frame):
        """runs to its frame `frame`, pressing the keys due on the way (self.keys: [(frame, mask)], sorted)"""
        while self.at < frame:
            nxt = min([f for f, _ in self.keys if f > self.at] + [frame])
            self.cmd("frames %d" % (min(nxt, frame) - self.at))
            self.at = min(nxt, frame)
            for f, k in self.keys:
                if f == self.at:
                    self.cmd("keys %x" % k)

    def rows(self):
        path = os.path.join(self.tmp, "ref.png")
        self.cmd("shot %s" % path)
        return raw_rows(path)[2]

    def vram(self):
        path = os.path.join(self.tmp, "ref.vram")
        self.cmd("vram %s" % path)
        return open(path, "rb").read()

    def close(self):
        try:
            self.p.stdin.write("quit\n")
            self.p.stdin.flush()
        except Exception:
            pass
        self.p.kill()
        for f in (self.p.stdin, self.p.stdout):
            try:
                f.close()
            except Exception:                   # what was still to be written to a gbref that died
                pass
        self.p.wait()


def unlike(a, b):
    """two 160x144 pictures (rows of RGB bytes), up to recolouring: the pixels (%) that do not have the colour
    most pixels of their colour in the other picture have; the smaller of both directions, so the picture with
    more colours (Satoru's DMG palettes, an SGB palette) may split the other one's"""
    def one(x, y):
        seen = {}
        for r, q in zip(x, y):
            for i in range(0, 480, 3):
                d = seen.setdefault(r[i:i + 3], {})
                c = q[i:i + 3]
                d[c] = d.get(c, 0) + 1
        return sum(sum(d.values()) - max(d.values()) for d in seen.values())
    return round(min(one(a, b), one(b, a)) / 230.4, 2)


def ref_record(emu, elf, rom_path, frames, step):
    """Satoru's normal picture and VRAM at every checkpoint against mGBA's, which runs the same keys. The two
    do not count frames alike (boot, a frame of lag here or there): mGBA's frame that fits best is looked for
    around the last offset found, and kept. -> cps: f, miss (% of the picture unlike mGBA's best frame), off
    (mGBA frame - Satoru frame there), vram (bytes that differ at that frame), blank (one colour)"""
    try:
        run = Run(emu, elf, rom_path, False)
    except Exception as ex:
        return dict(error=str(ex)[:200], cps=[])
    h, sy, g = run.h, run.sy, run.s.g
    cps, ref, off = [], None, 0
    plan = plan_for(rom_path, frames, 0)
    shot = os.path.join(run.dir, "s.png")

    def checkpoint(f):
        nonlocal ref, off
        if ref is None:
            gbc = h.read(g + sy["gbcmode"], 1)[0]
            sgb = h.read(g + sy["sgbmode"], 1)[0]
            ref = Ref(rom_path, "CGB" if gbc else "SGB" if sgb else "DMG", run.dir)
        if ("darkness" in sy and h.read(sy["darkness"], 1)[0]) or h.read(g + sy["sgb_mask"], 1)[0]:
            return                              # Satoru's own screen, or an SGB screen freeze
        h.shot(shot)
        w, hh, rows = raw_rows(shot)
        x0, y0 = (w - 160) // 2, (hh - 144) // 2
        mine = [r[x0 * 3:(x0 + 160) * 3] for r in rows[y0:y0 + 144]]
        ref.keys = [(kf + off, k) for kf, k in plan]
        best = None
        for span in (2, 10):                    # near the last offset first, wider if nothing fits
            lo = max(f + off - span, ref.at)
            for rf in range(lo, f + off + span + 1):
                ref.to(rf)
                m = unlike(mine, ref.rows())
                if best is None or m < best[0]:
                    best = (m, rf - f, ref.vram())
                if m == 0:
                    break
            if best[0] < 3:
                break
        off = best[1] if best[0] < 3 else off
        vram = h.read(sy["XGB_VRAM"], 0x4000)
        cps.append(dict(f=f, miss=best[0], off=best[1], vram=sum(1 for a, b in zip(vram, best[2]) if a != b),
                        blank=len(set(mine)) == 1 and len(set(mine[0][i:i + 3] for i in range(0, 480, 3))) == 1))
    try:
        ok = run.play(frames, step, 0, checkpoint)
        out = dict(cps=cps, **({} if ok else {"error": "stopped"}))
    except Exception as ex:
        out = dict(error=str(ex)[:200], cps=cps)
    if ref:
        ref.close()
    run.close()
    return out


def record(emu, elf, rom_path, full, frames, step, phase):
    if full == "ref":
        return ref_record(emu, elf, rom_path, frames, step)
    try:
        run = Run(emu, elf, rom_path, full, phase)
    except Exception as ex:
        return dict(error=str(ex)[:200], cps=[])
    cps = []
    shot = os.path.join(run.dir, "s.png")

    def render_checkpoint(f):
        cps.append(dict(f=f, gbf=run.s.gb_frame(), rend=run.render_check()))

    def checkpoint(f):
        tot, idle = run.h.stats()
        run.h.shot(shot)
        ph, bands, grid, cols, edge = picture(shot, full)
        st = {k: hashlib.md5(v).hexdigest()[:8] for k, v in run.regions().items()}
        cps.append(dict(f=f, gbf=run.s.gb_frame(), gba=run.h.frame(), st=st, pic=ph, bands=bands, grid=grid,
                        cols=cols, edge=edge, busy=tot - idle))
    try:
        if full == "render":
            ok = run.play(frames, step, phase, render_checkpoint)
            run.close()
            return dict(cps=cps, **({} if ok else {"error": "stopped"}))
        ok = run.play(frames, step, phase, checkpoint)
        out = dict(cps=cps)
        if not ok:
            out["error"] = "stopped at GB frame %d" % run.s.gb_frame()
        tail = cps[-6:]
        if len(tail) == 6 and all(c["st"] == tail[0]["st"] and c["pic"] == tail[0]["pic"] for c in tail):
            # nothing moves any more, keys or not: an instruction the GB does not have (_lockup), or waiting
            lock = "_lockup" in run.sy and run.h.until(run.sy["_lockup"], 2)
            out["still"] = "lockup" if lock else "waiting"
        if len(tail) == 6 and all(c["cols"] <= 1 for c in tail):
            out["blank"] = True
    except Exception as ex:
        out = dict(error=str(ex)[:200], cps=cps)
    run.close()
    return out


RENDER_VERSION = 2          # of render_check: its records are cached under this number


def mode_name(full, phase):
    if full == "render":
        return "render%d" % RENDER_VERSION + PLAN_TAG
    if full == "ref":
        return "ref" + PLAN_TAG
    return ("full" if full else "normal") + ("_p%d" % phase if phase else "") + PLAN_TAG


def cache_path(cache, emu_sha, rom_path, name, full, frames, step, phase):
    d = os.path.join(cache, emu_sha, "%s_%d_%d" % (mode_name(full, phase), frames, step))
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, hashlib.sha1(name.encode()).hexdigest()[:12] + ".json")


def job(a):
    emu, elf, emu_sha, g, full, frames, step, phase, cache = a
    p = cache_path(cache, emu_sha, g["path"], g["name"], full, frames, step, phase)
    if not os.path.exists(p):
        r = record(emu, elf, g["path"], full, frames, step, phase)
        r["name"] = g["name"]
        json.dump(r, open(p + ".tmp", "w"))
        os.replace(p + ".tmp", p)
    return p


def step_of(a, full):
    return a.render if full == "render" else a.ref if full == "ref" else a.step


def measure(emu, elf, games, a, modes):
    emu_sha = sha12(emu)
    todo = [(emu, elf, emu_sha, g, full, a.frames, step_of(a, full), phase, a.cache)
            for g in games for full, phase in modes]
    todo = [t for t in todo if not os.path.exists(cache_path(a.cache, emu_sha, t[3]["path"], t[3]["name"], t[4],
                                                              t[5], t[6], t[7]))]
    if todo:
        print("%s: %d runs to do" % (os.path.basename(emu), len(todo)), flush=True)
        with multiprocessing.Pool(a.jobs) as pool:
            for n, _ in enumerate(pool.imap_unordered(job, todo), 1):
                if n % 200 == 0:
                    print("  %d/%d" % (n, len(todo)), flush=True)
    return emu_sha


def load(cache, emu_sha, g, full, a, phase=0):
    return json.load(open(cache_path(cache, emu_sha, g["path"], g["name"], full, a.frames,
                                     step_of(a, full), phase)))


def ref_faults(r):
    """checkpoints of a ref run where the picture is unlike mGBA's (3 % or more, not a blank screen), if two
    follow one another: -> (worst %, GB frames, the frames mGBA is ahead there, bytes of VRAM that differ)"""
    cps = r["cps"]
    bad = [c for c in cps if c["miss"] >= 3.0 and not c["blank"]]
    if not any(a["miss"] >= 3.0 and b["miss"] >= 3.0 and not a["blank"] and not b["blank"]
               for a, b in zip(cps, cps[1:])):
        return None
    w = max(bad, key=lambda c: c["miss"])
    return w["miss"], [c["f"] for c in bad], w["off"], w["vram"]


def render_faults(r):
    """checkpoints of a render run where the picture is not what the GB's state asks for (1 % of the pixels
    or more), if there are two: -> (layer most of it is in, worst %, GB frames, bands) or None"""
    bad = [c for c in r["cps"] if c.get("rend") and c["rend"]["miss"] >= 1.0]
    if len(bad) < 2:
        return None
    worst = max(bad, key=lambda c: c["rend"]["miss"])["rend"]
    layer = max(("bg", "win", "obj"), key=lambda k: sum(c["rend"][k] for c in bad))
    name = dict(bg="background", win="window", obj="sprites")[layer]
    if all(c["rend"].get("linepal") for c in bad):
        name += ", palettes change per line"
    elif all(c["rend"]["writes"] for c in bad):
        name += ", registers change during the frame"
    return name, worst["miss"], [c["f"] for c in bad], worst["bands"]


def modes_of(a):
    return [(False, 0), (True, 0)] + [(True, k) for k in range(1, a.phases)] + ([("render", 0)] if a.render else [])


# --- classes ---------------------------------------------------------------

def grid_diff(ga, gb):
    a, b = bytes.fromhex(ga), bytes.fromhex(gb)
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def mismatch_cps(normal, full):
    """checkpoints (their GB frames) where the full screen shows something else than the normal picture,
    two in a row: blank against a picture, or a coarse grid far off."""
    bad = []
    for n, f in zip(normal["cps"], full["cps"]):
        if n["gbf"] != f["gbf"]:
            bad.append(False)
            continue
        blank = f["cols"] <= 2 and n["cols"] > 4
        bad.append(blank or grid_diff(n["grid"], f["grid"]) > 40)
    return [normal["cps"][i]["f"] for i in range(1, len(bad)) if bad[i] and bad[i - 1]]


def bands_text(idx, n):
    if not idx:
        return "-"
    if len(idx) == n:
        return "all"
    runs, a = [], idx[0]
    for x, y in zip(idx, idx[1:] + [None]):
        if y != x + 1:
            runs.append("%d" % a if a == x else "%d-%d" % (a, x))
            a = y
    return ",".join(runs)


def tempo(old, new):
    """-> whole run %, worst window % and its GB frame, busy per GB frame old and new"""
    ca, cb = old["cps"], new["cps"]
    n = min(len(ca), len(cb))
    if n < 2:
        return None
    ta = sum(c["busy"] for c in ca[:n]) / max(1, ca[n - 1]["gbf"])
    tb = sum(c["busy"] for c in cb[:n]) / max(1, cb[n - 1]["gbf"])
    worst, at = 0.0, 0
    for i in range(n):
        da, db = ca[i]["gbf"] - (ca[i - 1]["gbf"] if i else 0), cb[i]["gbf"] - (cb[i - 1]["gbf"] if i else 0)
        if da != db or da <= 0 or ca[i]["busy"] < 1000:
            continue
        d = (cb[i]["busy"] - ca[i]["busy"]) / ca[i]["busy"] * 100
        if abs(d) > abs(worst):
            worst, at = d, ca[i]["f"]
    return (tb - ta) / ta * 100 if ta else 0.0, worst, at, ta, tb


def classify(g, a, so, sn):
    """-> list of (class signature, detail) for one game"""
    out = []
    rec = {}
    for full in (False, True):
        o, n = load(a.cache, so, g, full, a), load(a.cache, sn, g, full, a)
        rec[full] = (o, n)
        m = "full" if full else "normal"
        if o.get("error") or n.get("error"):
            if o.get("error") != n.get("error") or len(o["cps"]) != len(n["cps"]):
                out.append(("run %s: old %s / new %s" % (m, "ok" if not o.get("error") else "stopped",
                                                         "ok" if not n.get("error") else "stopped"),
                            "old: %s; new: %s" % (o.get("error", "-"), n.get("error", "-"))))
        cps = [(x, y) for x, y in zip(o["cps"], n["cps"]) if x["gbf"] == y["gbf"]]
        first = next((i for i, (x, y) in enumerate(cps) if x["st"] != y["st"]), None)
        if first is not None:
            x, y = cps[first]
            regs = [r for r in REGIONS if x["st"].get(r) != y["st"].get(r)]
            later = sum(1 for p, q in cps[first:] if p["st"] != q["st"])
            kind = "lasting" if later == len(cps) - first else "passing" if later <= 2 else "repeated"
            out.append(("state %s: %s" % (m, kind), "from GB frame %d, %s, %d of %d checkpoints" %
                        (x["f"], "+".join(regs), later, len(cps))))
        same_state = [(x, y) for x, y in cps if x["st"] == y["st"] and x["pic"] != y["pic"]]
        if same_state:
            nb = len(same_state[0][0]["bands"])
            idx = sorted({i for x, y in same_state for i in range(nb) if x["bands"][i] != y["bands"][i]})
            out.append(("picture %s: bands %s" % (m, bands_text(idx, nb)),
                        "%d checkpoints, first GB frame %d" % (len(same_state), same_state[0][0]["f"])))
        edge = [x["f"] for x, y in cps if x.get("edge") != y.get("edge")]
        if edge:
            out.append(("picture %s: around the GB's picture" % m,
                        "%d checkpoints, first GB frame %d" % (len(edge), edge[0])))
        t = tempo(o, n)
        if t and (abs(t[0]) > a.tempo or abs(t[1]) > 5 * a.tempo or (t[3] <= REAL_TIME) != (t[4] <= REAL_TIME)):
            cross = " now over real time" if t[3] <= REAL_TIME < t[4] else " now under real time" if t[4] <= REAL_TIME < t[3] else ""
            out.append(("tempo %s: %s%s" % (m, "slower" if t[0] > 0 or t[1] > 5 * a.tempo else "faster", cross),
                        "%+.1f %% (%.0fk -> %.0fk), worst window %+.1f %% at GB frame %d" %
                        (t[0], t[3] / 1000, t[4] / 1000, t[1], t[2])))
    if a.render:
        fo, fn = render_faults(load(a.cache, so, g, "render", a)), render_faults(load(a.cache, sn, g, "render", a))
        if fo or fn:
            f = fn or fo
            out.append(("render normal %s: %s" % ("new" if not fo else "both" if fn else "old only (gone)", f[0]),
                        "up to %.1f %% of the picture, GB frames %s, bands %s" %
                        (f[1], ",".join(map(str, f[2][:6])), bands_text(f[3], 18))))
    mo = set(mismatch_cps(rec[False][0], rec[True][0]))
    mn = set(mismatch_cps(rec[False][1], rec[True][1]))
    if mn - mo:
        out.append(("full!=normal: new", "GB frames %s" % ",".join(map(str, sorted(mn - mo)[:8]))))
    if mo & mn:
        out.append(("full!=normal: both", "GB frames %s" % ",".join(map(str, sorted(mo & mn)[:8]))))
    if mo - mn:
        out.append(("full!=normal: old only (gone)", "GB frames %s" % ",".join(map(str, sorted(mo - mn)[:8]))))
    for k in range(1, a.phases):
        base, other = rec[True][1], load(a.cache, sn, g, True, a, k)
        bad = [x["f"] for x, y in zip(base["cps"], other["cps"])
               if x["gbf"] == y["gbf"] and x["st"] == y["st"] and
               ((x["cols"] <= 2) != (y["cols"] <= 2) or grid_diff(x["grid"], y["grid"]) > 40)]
        if len(bad) >= 2:
            out.append(("phase: full screen differs with the mode entered %d frames later" % k,
                        "GB frames %s" % ",".join(map(str, bad[:8]))))
    return out


FAMILIES = (("CGB palettes per line", r"^(cgbp_|FF69|FF6B|FF68|FF6A|d1h|h36|_D1h|_C1h|_36h|copy_gbc_palette|transfer_palette)"),
            ("DMG/SGB palettes per line", r"^(bgp_|FF47|FF48|FF49|sgb_bgp)"),
            ("full screen renderer", r"^(fs_|full_)"),
            ("sprites", r"^(ob_|objl_|oband|copyoam|OAM_|oam_|display_sprites|mode3_)"),
            ("HDMA / DMA", r"^(hdma|start_hdma|FF55|FF46|mbc6_hdma|ob_dma)"),
            ("tiles and maps", r"^(vram_W|recent_tiles|store_dirty|consume_|build_chr|render_|dirty_|flush_)"),
            ("line events and interrupts", r"^(timeout|line_|checkIRQ|checkMasterIRQ|irq|vblank|vcount|hblank|hbl_|tima|div_|newframe|scanline|full_line_hook|default_scanlinehook)"),
            ("STAT / LY polls", r"^(FF41|FF44|ff44_|hram_poll|_BE_poll|_FA_poll|_E6_poll)"),
            ("sound", r"^(_FF1|_FF2|_FF3|sound|snd)"),
            ("display registers", r"^(FF4[0-9A-B]|display_frame|tobuffer|entermode|update_lcdhack)"),
            ("start: scan of the ROM for known loops (once)", r"^(hack_|wayforward|_pokevram|loadcart|find_)"),
            ("start or save: copying and compression", r"^(lzo|debugwait|sram_|memcpy|memset|bytecopy|__memcpy|__memset)"),
            ("GB CPU (the game's code)", r"^(_[0-9A-F]{2}h?$|_CB|nobranch|writemem|readmem|mem[RW]|IO_|HRAM_|ram_|rom_R|map|joy)"))


def family(sym):
    for name, rx in FAMILIES:
        if re.search(rx, sym):
            return name
    return "other: " + sym


def profile_window(emu, elf, g, full, at, step, gba_frames=45):
    """Busy cycles by family of emulator code over gba_frames from GB frame `at` on (as profile.py)."""
    import bisect, subprocess
    from harness import NM
    run = Run(emu, elf, g["path"], full)
    keys = dict(plan_for(g["path"], at + step, 0))
    for f in sorted(k for k in keys if k <= at) + [at]:
        if not run.to(f):
            break
        if f in keys:
            run.h.cmd("keys %x" % keys[f])
    hist = os.path.join(run.dir, "hist.txt")
    f0 = run.s.gb_frame()
    run.h.cmd("profile %d %s" % (gba_frames, hist))
    gbf = run.s.gb_frame() - f0
    syms = []
    for l in subprocess.run([NM, "-n", elf], capture_output=True, text=True).stdout.splitlines():
        p = l.split()
        if len(p) == 3 and p[1] in "tTwW":
            syms.append((int(p[0], 16), p[2]))
    addrs = [s[0] for s in syms]
    fam, top = {}, {}
    for l in open(hist):
        pc, cyc, cnt = l.split()
        pc, cyc, cnt = int(pc, 16), int(cyc), int(cnt)
        if pc == 0xFFFFFFFE or cyc / cnt > 1000:
            continue
        i = bisect.bisect_right(addrs, pc) - 1
        s = syms[i][1] if i >= 0 and addrs[i] >> 24 == pc >> 24 else "(%08x)" % pc
        fam[family(s)] = fam.get(family(s), 0) + cyc
        top[s] = top.get(s, 0) + cyc
    run.close()
    busy = sum(fam.values()) or 1
    return dict(per_frame=busy / max(gbf, 1),
                fam=sorted(((v * 100 / busy, k) for k, v in fam.items()), reverse=True)[:6],
                top=sorted(((v * 100 / busy, k) for k, v in top.items()), reverse=True)[:6])


def prof_job(a):
    emu, elf, g, full, at, step = a
    try:
        return g["name"], full, profile_window(emu, elf, g, full, at, step)
    except Exception as ex:
        return g["name"], full, dict(error=str(ex)[:120])


def cmd_check(a):
    """One build against fixed limits: runs that stop, stand still or stay blank, a full screen that shows
    something else than the normal picture, windows over real time and what the time goes to."""
    games = [g for g in games_of(a.games) if not a.filter or re.search(a.filter, g["name"])]
    sha = measure(a.emu, a.elf, games, a, [(False, 0), (True, 0)] + ([("render", 0)] if a.render else []) +
                  ([("ref", 0)] if a.ref else []))
    groups, slow = {}, []
    for g in games:
        rec = {full: load(a.cache, sha, g, full, a) for full in (False, True)}
        mf = ref_faults(load(a.cache, sha, g, "ref", a)) if a.ref else None
        if mf:
            groups.setdefault("ref normal: the picture is unlike mGBA's", []).append(
                (g["name"], "up to %.1f %% of the picture, GB frames %s, VRAM %d bytes apart there" %
                 (mf[0], ",".join(map(str, mf[1][:8])), mf[3])))
        rf = render_faults(load(a.cache, sha, g, "render", a)) if a.render else None
        if rf:
            groups.setdefault("render normal: %s" % rf[0], []).append(
                (g["name"], "up to %.1f %% of the picture, GB frames %s, bands %s" %
                 (rf[1], ",".join(map(str, rf[2][:6])), bands_text(rf[3], 18))))
        for full, r in rec.items():
            m = "full" if full else "normal"
            if r.get("error"):
                groups.setdefault("run %s: stopped" % m, []).append((g["name"], r["error"]))
            if r.get("still") == "lockup":
                groups.setdefault("run %s: an instruction the GB does not have (lockup)" % m, []).append((g["name"], ""))
            elif r.get("still") and not full:
                groups.setdefault("run normal: stands still at the end (waiting, or hung)", []).append((g["name"], ""))
            if r.get("blank") and not full:
                groups.setdefault("picture normal: blank at the end", []).append((g["name"], ""))
            over, worst, at, prev = 0, 0, 0, 0
            for c in r["cps"]:
                n = c["gbf"] - prev
                prev = c["gbf"]
                if n <= 0:
                    continue
                per = c["busy"] / n
                over += per > REAL_TIME
                if per > worst:
                    worst, at = per, c["f"]
            if over:
                slow.append((g, full, over, len(r["cps"]), worst, at))
        bad = mismatch_cps(rec[False], rec[True])
        if bad:
            groups.setdefault("full!=normal", []).append((g["name"], "GB frames %s" % ",".join(map(str, bad[:8]))))
    profs = {}
    if a.profile and slow:
        todo = [(a.emu, a.elf, g, full, max(0, at - a.step), a.step) for g, full, *_ , at in slow]
        print("profiling %d windows" % len(todo), flush=True)
        with multiprocessing.Pool(a.jobs) as pool:
            for name, full, p in pool.imap_unordered(prof_job, todo):
                profs[name, full] = p
    for g, full, over, n, worst, at in slow:
        m = "full" if full else "normal"
        detail = "%d of %d windows, worst %.0f %% of real time at GB frame %d" % (over, n, worst * 100 / REAL_TIME, at)
        p = profs.get((g["name"], full))
        cause = ""
        if p and "fam" in p:
            lead = next(((s, k) for s, k in p["fam"] if not k.startswith("GB CPU") and s >= 10), None)
            cause = ": " + (lead[1] if lead else "the game's own code")
            detail += "; " + ", ".join("%s %.0f %%" % (k, s) for s, k in p["fam"][:3])
        groups.setdefault("over real time %s%s" % (m, cause), []).append((g["name"], detail))
    os.makedirs(a.out, exist_ok=True)
    lines = ["%d games, build %s, %d GB frames each" % (len(games), sha, a.frames), ""]
    for sig, items in sorted(groups.items(), key=lambda kv: (kv[0].split(":")[0].split(" ")[0], -len(kv[1]))):
        lines.append("%4d  %s" % (len(items), sig))
        for name, detail in sorted(items)[:a.show]:
            lines.append("        %-56s %s" % (name[:56], detail))
        if len(items) > a.show:
            lines.append("        ... %d more (check.json)" % (len(items) - a.show))
    open(os.path.join(a.out, "check.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(dict(build=sha, games=len(games), groups=groups,
                   profiles={"%s|%s" % (k[0], "full" if k[1] else "normal"): v for k, v in profs.items()}),
              open(os.path.join(a.out, "check.json"), "w"), indent=1)
    print("\n".join(lines))


def cmd_run(a):
    games = [g for g in games_of(a.games) if not a.filter or re.search(a.filter, g["name"])]
    measure(a.emu, a.elf, games, a, modes_of(a))
    print("done: %d games" % len(games))


def cmd_diff(a):
    games = [g for g in games_of(a.games) if not a.filter or re.search(a.filter, g["name"])]
    so = measure(a.old, a.old_elf, games, a, [(False, 0), (True, 0)] + ([("render", 0)] if a.render else []))
    sn = measure(a.new, a.new_elf, games, a, modes_of(a))
    groups, per_game, clean = {}, {}, 0
    for g in games:
        c = classify(g, a, so, sn)
        if not c:
            clean += 1
            continue
        per_game[g["name"]] = c
        for sig, detail in c:
            groups.setdefault(sig, []).append((g["name"], detail))
    os.makedirs(a.out, exist_ok=True)
    lines = ["%d games, %d without any difference, %d with" % (len(games), clean, len(per_game)), ""]
    for sig, items in sorted(groups.items(), key=lambda kv: (kv[0].split(":")[0], -len(kv[1]))):
        lines.append("%4d  %s" % (len(items), sig))
        for name, detail in sorted(items)[:a.show]:
            lines.append("        %-56s %s" % (name[:56], detail))
        if len(items) > a.show:
            lines.append("        ... %d more (report.json)" % (len(items) - a.show))
    open(os.path.join(a.out, "report.txt"), "w").write("\n".join(lines) + "\n")
    json.dump(dict(old=so, new=sn, frames=a.frames, step=a.step, games=len(games), clean=clean, groups=groups),
              open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print("\n".join(lines))


def cmd_locate(a):
    g = next(x for x in games_of(a.games) if x["name"] == a.game)
    full = a.mode == "full"
    so, sn = sha12(a.old), sha12(a.new)
    try:
        o, n = load(a.cache, so, g, full, a), load(a.cache, sn, g, full, a)
        first = next(x["f"] for x, y in zip(o["cps"], n["cps"]) if x["st"] != y["st"])
    except (OSError, StopIteration):
        first = a.frames
    lo = max(0, first - a.step) if a.at is None else a.at
    print("%s (%s): looking from GB frame %d on" % (g["name"], a.mode, lo))
    ra, rb = Run(a.old, a.old_elf, g["path"], full), Run(a.new, a.new_elf, g["path"], full)
    keys = dict(plan_for(g["path"], a.frames, 0))
    for f in sorted(k for k in keys if k <= lo):
        for r in (ra, rb):
            r.to(f)
            r.h.cmd("keys %x" % keys[f])
    for f in range(lo, first + 1):
        for r in (ra, rb):
            r.to(f)
            if f in keys:
                r.h.cmd("keys %x" % keys[f])
        x, y = ra.regions(), rb.regions()
        bad = [k for k in REGIONS if x.get(k) != y.get(k)]
        if bad:
            print("first difference at GB frame %d (GBA frame old %d, new %d): %s" %
                  (f, ra.h.frame(), rb.h.frame(), ", ".join(bad)))
            base = dict(wram=0xC000, vram=0x8000, oam=0xFE00, hram=0xFF80, pal=0, xram=0)
            for k in bad:
                d = [i for i in range(len(x[k])) if x[k][i] != y[k][i]]
                print("  %-5s %d bytes: %s" % (k, len(d), " ".join("%04x:%02x/%02x" % (base[k] + i, x[k][i], y[k][i])
                                                                      for i in d[:12])))
            break
    else:
        print("no difference in the GB's state up to GB frame %d" % first)
    ra.close()
    rb.close()


EXPLORE_KEYS = [(8, 3), (1, 6), (2, 1), (0x10, 3), (0x20, 1), (0x80, 2), (0x40, 1), (0x11, 2), (4, 1)]


def screens(rom_path, model, events, frames, tmp):
    """the different screens mGBA shows under these key events: its picture every 30 frames from frame 300,
    as a 8x6 grid of brightness in 8 steps (an animation on one screen counts once, mostly)"""
    ref = Ref(rom_path, model, tmp)
    ref.keys = sorted(events)
    seen = set()
    try:
        for f in range(300, frames + 1, 30):
            ref.to(f)
            rows = ref.rows()
            sig = []
            for gy in range(6):
                for gx in range(8):
                    t = 0
                    for y in range(gy * 24 + 4, gy * 24 + 24, 8):
                        r = rows[y]
                        for x in range(gx * 20 + 2, gx * 20 + 20, 6):
                            t += r[x * 3] + r[x * 3 + 1] + r[x * 3 + 2]
                    sig.append(t // (9 * 3 * 32))
            seen.add(tuple(sig))
    finally:
        ref.close()
    return len(seen)


def explore_job(t):
    g, frames, tries = t
    import random
    rom = open(g["path"], "rb").read(0x150)
    model = "CGB" if rom[0x143] & 0x80 else "SGB" if rom[0x146] == 3 else "DMG"
    tmp = tempfile.mkdtemp()
    rnd = random.Random(zlib.crc32(g["name"].encode()))
    best = None
    try:
        for n in range(tries):
            if n == 0:
                ev = key_plan(frames, 0)
            else:
                ev, t = [], 300 + rnd.randrange(60)
                keys = [k for k, w in EXPLORE_KEYS for _ in range(w)]
                while t < frames - 50:
                    hold = rnd.choice((4, 4, 8, 20, 40))
                    ev += [(t, rnd.choice(keys)), (t + hold, 0)]
                    t += hold + rnd.randrange(10, 70)
            n_scr = screens(g["path"], model, ev, frames, tmp)
            if n == 0:
                first = n_scr
            if best is None or n_scr > best[0]:
                best = (n_scr, ev)
    except Exception as ex:
        return g["name"], dict(error=str(ex)[:200])
    finally:
        shutil.rmtree(tmp, True)
    return g["name"], dict(events=best[1], screens=best[0], default=first, model=model)


def cmd_explore(a):
    """For every game the key events, among `--tries` random ones and the default plan, that show the most
    different screens in mGBA (fast: no Satoru in it). The file goes to run/check/diff with --plans."""
    games = [g for g in games_of(a.games) if not a.filter or re.search(a.filter, g["name"])]
    out = json.load(open(a.out)) if os.path.exists(a.out) else {}
    todo = [(g, a.frames, a.tries) for g in games if g["name"] not in out]
    with multiprocessing.Pool(a.jobs) as pool:
        for n, (name, r) in enumerate(pool.imap_unordered(explore_job, todo), 1):
            out[name] = r
            if n % 100 == 0 or n == len(todo):
                json.dump(out, open(a.out + ".tmp", "w"))
                os.replace(a.out + ".tmp", a.out)
                print("  %d/%d" % (n, len(todo)), flush=True)
    ok = [r for r in out.values() if "events" in r]
    more = sum(1 for r in ok if r["screens"] > r["default"])
    print("%d games: %d with a plan that shows more screens than the default one; screens %d -> %d in all" %
          (len(ok), more, sum(r["default"] for r in ok), sum(r["screens"] for r in ok)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--games", required=True, help="JSON list of {name, path} or a directory of ROMs")
        p.add_argument("--cache", default=os.path.join(HERE, "build", "gamescan"))
        p.add_argument("--frames", type=int, default=1800, help="GB frames a game is run for")
        p.add_argument("--step", type=int, default=60, help="GB frames between checkpoints")
        p.add_argument("--phases", type=int, default=1,
                       help="full screen also with the mode entered 1..N-1 GBA frames later")
        p.add_argument("--render", type=int, default=0, metavar="N",
                       help="every N GB frames hold the normal picture against gbrender's from the GB's state (0: off)")
        p.add_argument("--ref", type=int, default=0, metavar="N",
                       help="every N GB frames hold the normal picture against mGBA's GB core run with the same "
                            "keys (build/gbref), up to recolouring and a few frames either way (0: off; check only)")
        p.add_argument("--plans", help="key events per game, from `explore` (default: Start and A now and then)")
        p.add_argument("--jobs", type=int, default=os.cpu_count())
        p.add_argument("--filter", help="regex on the game's name")
    p = sub.add_parser("explore")
    p.add_argument("--games", required=True); p.add_argument("--out", required=True, help="plans file (JSON)")
    p.add_argument("--frames", type=int, default=1800); p.add_argument("--tries", type=int, default=12)
    p.add_argument("--jobs", type=int, default=os.cpu_count()); p.add_argument("--filter")
    p = sub.add_parser("run"); common(p)
    p.add_argument("--emu", required=True); p.add_argument("--elf", required=True)
    p = sub.add_parser("check"); common(p)
    p.add_argument("--emu", required=True); p.add_argument("--elf", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--profile", action="store_true", help="profile the worst window of every game over real time")
    p.add_argument("--show", type=int, default=8, help="games listed per group")
    for name in ("diff", "locate"):
        p = sub.add_parser(name); common(p)
        p.add_argument("--old", required=True); p.add_argument("--old-elf", required=True)
        p.add_argument("--new", required=True); p.add_argument("--new-elf", required=True)
        if name == "diff":
            p.add_argument("--out", required=True)
            p.add_argument("--tempo", type=float, default=1.0, help="%% of busy cycles that counts as a change")
            p.add_argument("--show", type=int, default=8, help="games listed per group")
        else:
            p.add_argument("--game", required=True)
            p.add_argument("--mode", choices=("normal", "full"), default="normal")
            p.add_argument("--at", type=int, help="GB frame to start looking at (default: from the cache)")
    a = ap.parse_args()
    if a.cmd != "explore":
        load_plans(a, games_of(a.games))
    dict(run=cmd_run, check=cmd_check, diff=cmd_diff, locate=cmd_locate, explore=cmd_explore)[a.cmd](a)


if __name__ == "__main__":
    main()
