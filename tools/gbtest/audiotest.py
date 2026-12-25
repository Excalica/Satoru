#!/usr/bin/env python3
"""Records the sound of games in Satoru and in mGBA's GB core, and compares: before, after, reference.

    audiotest.py --emu satoru.gba --elf satoru.elf --out DIR [--base-emu OLD.gba --base-elf OLD.elf]
                 [--res N] [--from S] [--seconds S] ROM.gb [ROM.gbc ...]

"After" is --emu, "before" --base-emu (none: only --emu against the reference). Every game gets the same keys at the
same GB frames (gametests.py's start-a). Recorded are the writes to the sound registers with their times (audiolog.h);
apurender makes the sound from them:

  before/after   as a GBA puts it out: sampled and cut to fewer bits as SOUNDBIAS says ("hw")
  reference      mGBA's GB, with a perfect output stage

Per game in DIR: NAME.before.wav, .after.wav, .reference.wav, NAME.png (spectrograms, left channel) and a line of
results.json; report.html has them all with players. The numbers:

  writes       the reference's register writes Satoru makes too, in the same order (%)
  jitter       how far they are from their place (ms: half of them, 95 %, the worst), from the delay around them
  behind       how much later than at the start of the part Satoru is at its end (ms: slow frames, loading)
  output dB    signal to error of the output stage alone: the build's sound against the same writes put out perfectly
  spectrum dB  mean difference of the loudness in third octaves, 21 ms at a time, against the reference (at the place the writes say)
  level dB     how much louder or softer than the reference
  silent %     of the part in the reference: with much of it the other numbers say little (choose --from)

--res N: "after" is the same build with SOUNDBIAS's resolution fixed at N (what another one would do, without a build).
Needs numpy, Pillow and the tools of build.sh."""
import argparse, base64, concurrent.futures, json, os, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import harness, gametests
from harness import Harness, Satoru, symbols

LOG = np.dtype([("t", "<u8"), ("frame", "<u4"), ("reg", "u1"), ("val", "u1"), ("zero", "<u2")])
RATE, CLOCK = 48000, 16777216.0
SCRIPT = gametests.SCRIPTS["start-a"]


def tool(name): return os.path.join(harness.HERE, "build", name)


def run_satoru(emu, elf, rom, log, frames):
    img = log + ".gba"
    with open(img, "wb") as f:
        f.write(open(emu, "rb").read() + open(rom, "rb").read())
    sy = symbols(elf)
    h = Harness(img)
    g = Satoru(h, sy)
    g.boot()
    if h.read(sy["_autoborderstate"], 1)[0] == 1:       # (the SGB border's dry run first: gametests.py run_game)
        for _ in range(4000):
            if h.read(sy["_autoborderstate"], 1)[0] != 1 and g.gb_frame() < 8:
                break
            h.stepframes(1)
    start = h.cycles() / CLOCK
    model = "CGB"
    keys = 0
    for f, _, action, arg in gametests.schedule(SCRIPT):
        if f > frames:
            break
        if action == "shot":
            continue
        g.run_gb_frames(f, absolute=True, max_gba_frames=4 * frames)
        keys = keys | gametests.KEYS[arg] if action == "press" else 0
        h.cmd("keys %x" % keys)
    g.run_gb_frames(frames, absolute=True, max_gba_frames=4 * frames)
    gbc, sgb = h.read(sy["_gbcmode"], 2)
    gba = h.read(sy["_gbamode"], 1)[0]                  # (games that see a GBA play samples another way: 3D Pocket Pool)
    model = ("AGB" if gba else "CGB") if gbc else "SGB" if sgb else "DMG"
    h.cmd("audiolog " + log)
    h.close()
    os.remove(img)
    return start, model


def run_reference(rom, model, log, frames):
    r = gametests.Reference(rom, model)
    keys = 0
    for f, _, action, arg in gametests.schedule(SCRIPT):
        if f > frames:
            break
        if action == "shot":
            continue
        r.run_to(f)
        keys = keys | gametests.KEYS[arg] if action == "press" else 0
        r.cmd("keys %x" % keys)
    r.run_to(frames)
    r.cmd("audiolog " + log)
    r.close()


def load(log, start=0.0):
    a = np.fromfile(log, LOG)
    a = a[a["t"] >= start * CLOCK]
    a = a[(a["reg"] >= 0x10) & (a["reg"] <= 0x26)]
    v = a["val"].copy()
    v[a["reg"] == 0x1A] &= 0x80                         # (NR30: the GBA's has its bank bit too)
    v[a["reg"] == 0x1C] &= 0x60
    s3 = np.flatnonzero(a["reg"] == 0x1A)               # (off for a moment as channel 3 starts, for the copy of the
    off = s3[:-1][(v[s3[:-1]] == 0) & (np.diff(a["t"][s3].astype(np.int64)) < 400)]      # wave, _FF1EW: not the game's)
    v[off] = 0x80
    k = a["reg"].astype(np.int64) << 8 | v
    old, keep = {}, np.ones(len(k), bool)               # NR50, NR51 written again as they are (every frame): nothing new.
    for i in np.flatnonzero((a["reg"] == 0x24) | (a["reg"] == 0x25) | (a["reg"] == 0x1A)):   # NR30: _FF30W's bank switch
        keep[i] = old.get(k[i] >> 8) != k[i]
        old[k[i] >> 8] = k[i]
    return a["t"][keep] / CLOCK, k[keep]


def match(ref, sat):
    """the writes both have in the same order: (times in ref, times in sat). Found from the runs of writes that
    are there once in both, each with the writes between it and the next (difflib's way, on the whole)"""
    (tr, kr), (ts, ks) = [(t[k >> 8 != 0x25], k[k >> 8 != 0x25]) for t, k in (ref, sat)]     # (NR51: Satoru writes it too)
    import difflib
    a, b = [], []
    def once(k, n):
        d = {}
        for i in range(len(k) - n + 1):
            g = k[i:i + n].tobytes()
            d[g] = i if g not in d else -1
        return d
    for n in (24, 12, 6):
        dr, ds = once(kr, n), once(ks, n)
        pairs = [(i, ds[g]) for g, i in dr.items() if i >= 0 and ds.get(g, -1) >= 0]
        if len(pairs) >= 8:
            break
    pairs.sort()
    best, back = [], []                                 # the longest run of pairs that goes up in both
    import bisect
    ends, prev = [], [-1] * len(pairs)
    for q, (i, m) in enumerate(pairs):
        at = bisect.bisect_left(ends, m)
        if at == len(ends):
            ends.append(m); best.append(q)
        else:
            ends[at] = m; best[at] = q
        prev[q] = best[at - 1] if at else -1
    chain, q = [], best[-1] if best else -1
    while q >= 0:
        chain.append(pairs[q]); q = prev[q]
    chain = [(-1, -1)] + chain[::-1] + [(len(kr), len(ks))]
    for (i0, j0), (i1, j1) in zip(chain, chain[1:]):
        if 0 <= i0:
            a.append(i0); b.append(j0)
        x, y = kr[i0 + 1:i1], ks[j0 + 1:j1]
        if len(x) and len(y) and len(x) * len(y) >= 4e6:     # (a tune that repeats itself: by the time)
            delay = ts[max(j0, 0)] - tr[max(i0, 0)]
            where = {}
            for q, k in enumerate(y.tolist()):
                where.setdefault(k, []).append(j0 + 1 + q)
            where = {k: np.array(v) for k, v in where.items()}
            j = j0 + 1
            for i in range(i0 + 1, i1):
                q = where.get(int(kr[i]))
                if q is None:
                    continue
                m = int(q[np.argmin(np.abs(ts[q] - tr[i] - delay))])
                if m >= j and abs(ts[m] - tr[i] - delay) < 0.05:
                    a.append(i); b.append(m); j = m + 1
                    delay += 0.2 * (ts[m] - tr[i] - delay)
        elif len(x) and len(y):
            for blk in difflib.SequenceMatcher(None, x.tolist(), y.tolist(), autojunk=False).get_matching_blocks():
                a += range(i0 + 1 + blk.a, i0 + 1 + blk.a + blk.size)
                b += range(j0 + 1 + blk.b, j0 + 1 + blk.b + blk.size)
    return tr[np.array(a, int)], ts[np.array(b, int)]


def delays(tr, ts, width=41):
    """the delay around each write (a running median): games fall behind while they load"""
    d = ts - tr
    if len(d) < width:
        return np.full(len(d), np.median(d)) if len(d) else d
    p = np.pad(d, width // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(p, width), axis=1)


def render(log, wav, start, seconds, *how):
    subprocess.run([tool("apurender"), log, wav, "%.6f" % start, "%.3f" % seconds, *how], check=True)
    w = wave.open(wav)
    return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float64)


def spectra(x, late=None, size=2048, hop=1024):
    """dB per third octave (50 Hz - 16 kHz) and time; late: (times, how much later x has what belongs there)"""
    m = x.mean(axis=1) if x.ndim == 2 else x
    at = hop * np.arange(max(1, (len(m) - size) // hop + 1))
    if late is not None and len(late[0]):
        at = np.clip(at + (np.interp((at + size / 2) / RATE, *late) * RATE).astype(int), 0, len(m) - size)
    idx = np.arange(size)[None] + at[:, None]
    p = np.abs(np.fft.rfft(m[idx] * np.hanning(size), axis=1)) ** 2
    f = np.fft.rfftfreq(size, 1 / RATE)
    edges = 50 * 2 ** (np.arange(0, 26) / 3)
    bands = [p[:, (f >= lo) & (f < hi)].sum(axis=1) for lo, hi in zip(edges, edges[1:]) if ((f >= lo) & (f < hi)).any()]
    return 10 * np.log10(np.array(bands).T + 1e3)


def rms_db(x): return 10 * np.log10(np.mean(x ** 2) + 1e-9)


def distance(a, b):
    n = min(len(a), len(b))
    a, b = a[:n], b[:n]
    top = max(a.max(), b.max())
    loud = np.maximum(a, b) > top - 50
    return float(np.abs(np.maximum(a, top - 60) - np.maximum(b, top - 60))[loud].mean()) if loud.any() else 0.0


def picture(path, rows, seconds):
    W, H, L = 1200, 170, 110
    im = Image.new("RGB", (W + L, (H + 8) * len(rows) + 20), (16, 18, 24))
    d = ImageDraw.Draw(im)
    size, hop = 2048, max(1, int(seconds * RATE) // W)
    f = np.geomspace(60, 18000, H)[::-1]
    bins = np.clip((f * size / RATE).astype(int), 1, size // 2)
    top = None
    for k, (name, x) in enumerate(rows):
        m = np.pad(x[:, 0], (size // 2, size))
        n = min(W, (len(m) - size) // hop)
        idx = np.arange(size)[None] + hop * np.arange(n)[:, None]
        p = 20 * np.log10(np.abs(np.fft.rfft(m[idx] * np.hanning(size), axis=1)) + 1)
        top = p.max() if top is None else top
        v = np.clip((p[:, bins].T - top + 75) / 75, 0, 1)
        rgb = np.stack([np.clip(v * 2.2 - .5, 0, 1), np.clip(v * 1.9 - .8, 0, 1), np.clip(np.sin(v * 3.0) * .8, 0, 1)], -1)
        im.paste(Image.fromarray((rgb * 255).astype(np.uint8)), (L, k * (H + 8)))
        d.text((6, k * (H + 8) + 4), name, fill=(235, 235, 240))
        for hz in (100, 1000, 10000):
            y = int(np.argmin(np.abs(f - hz))) + k * (H + 8)
            d.text((L - 44, y - 5), "%d Hz" % hz if hz < 1000 else "%d kHz" % (hz // 1000), fill=(150, 155, 165))
    for s in range(0, int(seconds) + 1, 2):
        d.text((L + int(s * W / seconds), (H + 8) * len(rows) + 4), "%d s" % s, fill=(150, 155, 165))
    im.save(path)


def game(a, rom):
    name = os.path.splitext(os.path.basename(rom))[0]
    out = os.path.join(a.out, name)
    frames = int((a.start + a.seconds + 1) * 59.7275)
    tmp = tempfile.mkdtemp(dir=a.out)
    builds = [("after", a.emu, a.elf)]
    if a.base_emu:
        builds.insert(0, ("before", a.base_emu, a.base_elf))
    res = dict(game=os.path.basename(rom))
    sat = {}
    for tag, emu, elf in builds:
        log = os.path.join(tmp, tag)
        t0, model = run_satoru(emu, elf, rom, log, frames)
        sat[tag] = (log, t0)
    if a.res is not None and not a.base_emu:
        sat["before"] = sat["after"]
    log_r = os.path.join(tmp, "ref")
    run_reference(rom, model, log_r, frames)
    ref = load(log_r)
    x_ref = render(log_r, out + ".reference.wav", a.start, a.seconds, "gb", "ideal")
    s_ref = spectra(x_ref)
    res.update(model=model, nr50=sorted({int(k) & 255 for k in ref[1] if k >> 8 == 0x24}),
               noise=sorted({int(k) & 255 for k in ref[1] if k >> 8 == 0x22}))
    rows = [("reference", x_ref)]
    for tag in ("before", "after"):
        if tag not in sat:
            continue
        log, t0 = sat[tag]
        tr, ts = match(ref, load(log, t0))
        part = (tr >= a.start) & (tr < a.start + a.seconds)
        tr, ts, writes = tr[part], ts[part], np.sum((ref[1] >> 8 != 0x25) & (ref[0] >= a.start) & (ref[0] < a.start + a.seconds))
        run = delays(tr, ts)
        delay = float(run[0]) if len(tr) else t0
        middle = float(np.median(run)) if len(tr) else t0
        if abs(delay - middle) > 1:                    # a write before the first note, matched with the wrong one
            delay = middle
        late = np.abs(ts - tr - run) * 1000 if len(tr) else np.zeros(1)
        warp = (tr - a.start, run - delay)
        how = "res=%d" % a.res if tag == "after" and a.res is not None else "hw"
        x = render(log, out + ".%s.wav" % tag, a.start + delay, a.seconds, "gba", how)
        ideal = render(log, os.path.join(tmp, "ideal.wav"), a.start + delay, a.seconds, "gba", "ideal")
        err = x - ideal
        res[tag] = dict(writes=round(100 * len(tr) / max(1, writes), 1),
                        jitter=[round(float(np.percentile(late, p)), 2) for p in (50, 95, 100)],
                        behind=round(float(run[-1] - run[0]) * 1000, 1) if len(tr) else 0,
                        output=round(rms_db(ideal) - rms_db(err), 1), spectrum=round(distance(spectra(x, warp), s_ref), 2),
                        ideal_spectrum=round(distance(spectra(ideal, warp), s_ref), 2), level=round(rms_db(x) - rms_db(x_ref), 2))
        rows.insert(-1, (tag, x))
    res["rms"] = round(rms_db(x_ref), 1)
    res["silent"] = round(100 * float(np.mean(s_ref.max(axis=1) < s_ref.max() - 50)))
    picture(out + ".png", rows, a.seconds)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    return res


def report(a, results):
    b64 = lambda p: base64.b64encode(open(p, "rb").read()).decode()
    def sound(wav):                                     # (lossless and half the size, if ffmpeg is there)
        flac = wav[:-3] + "flac"
        try:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, flac], check=True)
            data = "audio/flac;base64," + b64(flac)
            os.remove(flac)
            return data
        except (OSError, subprocess.CalledProcessError):
            return "audio/wav;base64," + b64(wav)
    h = ["<!doctype html><meta charset=utf-8><title>Satoru sound</title><style>body{font:15px system-ui;background:#14161c;"
         "color:#e8e8ee;max-width:1340px;margin:24px auto;padding:0 16px}table{border-collapse:collapse;margin:8px 0}td,th{padding:4px 12px;"
         "border-bottom:1px solid #333;text-align:right}td:first-child,th:first-child{text-align:left}img{max-width:100%}"
         "audio{height:32px;vertical-align:middle}</style><h1>Satoru sound: before, after, reference</h1>"]
    for r in results:
        name = os.path.join(a.out, os.path.splitext(r["game"])[0])
        if "error" in r:
            h.append("<h2>%s</h2><p>%s" % (r["game"], r["error"]))
            continue
        h.append("<h2>%s (%s)%s</h2><table><tr><th><th>listen<th>writes %%<th>jitter ms (50 / 95 / 100 %%)<th>behind ms<th>output dB<th>spectrum dB<th>level dB"
                 % (r["game"], r["model"], ", %d %% silent" % r["silent"] if r["silent"] >= 20 else ""))
        for t in ("before", "after", "reference"):
            if t != "reference" and t not in r:
                continue
            v = r.get(t)
            h.append("<tr><td>%s<td><audio controls preload=none src='data:%s'></audio>" % (t, sound(name + "." + t + ".wav")))
            h.append("<td>%s<td>%s<td>%s<td>%s<td>%s<td>%+.2f" % (v["writes"], " / ".join(map(str, v["jitter"])), v["behind"], v["output"], v["spectrum"], v["level"]) if v else "<td><td><td><td><td><td>")
        h.append("</table><img src='data:image/png;base64,%s'>" % b64(name + ".png"))
    open(os.path.join(a.out, "report.html"), "w").write("\n".join(h))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--emu", required=True); p.add_argument("--elf", required=True)
    p.add_argument("--base-emu"); p.add_argument("--base-elf")
    p.add_argument("--out", required=True)
    p.add_argument("--res", type=int, choices=range(4))
    p.add_argument("--from", dest="start", type=float, default=8); p.add_argument("--seconds", type=float, default=16)
    p.add_argument("--jobs", type=int, default=os.cpu_count())
    p.add_argument("roms", nargs="+")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    def one(rom):
        try:
            return game(a, rom)
        except Exception as e:
            return dict(game=os.path.basename(rom), error="%s: %s" % (type(e).__name__, e))
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        results = list(ex.map(one, a.roms))
    for r in results:
        print(json.dumps(r))
    json.dump(results, open(os.path.join(a.out, "results.json"), "w"), indent=1)
    report(a, results)


if __name__ == "__main__":
    main()
