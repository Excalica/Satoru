# pausecheck.py: is the game paused (pause menu open) at the start of ingame A?  Used by perf.py.
# The way in ends with Start / A presses; if the game was already running, the last Start may have opened a pause
# menu, and ingame A/B would measure a menu. Here the reference (mGBA) plays the way in twice: as planned, and with
# one more Start press just before A0; after that the same play pattern in both. A paused game barely moves on
# screen: the variant with clearly more movement in A0+60 .. A0+PROBE is the one that plays.
import os, subprocess, shutil
from PIL import Image
GBREF = __import__("os").environ["GBTEST"] + "/build/gbref"
PROBE = 900; STEP = 10
def activity(rom, model, keys, a0, d):
    os.makedirs(d, exist_ok=True)
    ev = sorted([(f, 0, "keys %x" % m) for f, m, l in keys] + [(f + l, 0, "keys 0") for f, m, l in keys if f + l <= a0 + PROBE] +
                [(f, 1, "shot %s/p%d.png" % (d, f)) for f in range(a0 + 60, a0 + PROBE + 1, STEP)])
    cmds = []; cur = 0
    for f, _, c in ev:
        if f > a0 + PROBE: break
        if f > cur: cmds.append("frames %d" % (f - cur)); cur = f
        cmds.append(c)
    cmds.append("quit")
    try: subprocess.run([GBREF, rom, model], input="\n".join(cmds) + "\n", capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired: return None
    prev = None; ch = []; seen = set()
    for f in range(a0 + 60, a0 + PROBE + 1, STEP):
        p = "%s/p%d.png" % (d, f)
        if not os.path.exists(p): return None
        im = Image.open(p).convert("RGB"); b = im.tobytes(); seen.add(hash(b))
        if prev is not None: ch.append(sum(1 for i in range(0, len(b), 3) if b[i:i+3] != prev[i:i+3]) / (160 * 144.0))
        prev = b
    shutil.rmtree(d, ignore_errors=True)
    return dict(move=round(sum(ch) / len(ch), 4), distinct=len(seen))
def choose(rom, model, keys, a0, d):
    """-> (keys to use, info). Extra Start at a0-12 only when that variant moves clearly more."""
    k1 = sorted(list(keys) + [(a0 - 12, 8, 5)])
    x0 = activity(rom, model, keys, a0, d + "/v0"); x1 = activity(rom, model, k1, a0, d + "/v1")
    info = dict(v0=x0, v1=x1, unpause=False)
    if x0 and x1 and x1["move"] > max(2 * x0["move"], x0["move"] + 0.01) and x1["distinct"] > x0["distinct"]:
        info["unpause"] = True; return k1, info
    return keys, info
