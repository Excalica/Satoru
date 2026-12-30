"""plan.py: the games and their keys. ROMS: a folder with the library, or files; keys: werkzeug/tastenplaene/plaene.json.gz"""
import os, sys, json, gzip, hashlib
def plaene(p): return json.load(gzip.open(p))
def tasten(P, rom):
    """-> [(GB frame, mask)] for a ROM (bytes) or None"""
    h = hashlib.sha1(rom).hexdigest()[:8]; a = '_cgb' if rom[0x143] & 0x80 else '_dmg'; e = P.get(h + a) or P.get(h + ('_dmg' if a == '_cgb' else '_cgb'))
    if e is None: return None
    d = {}
    for f, m, n in sorted(e['ev']): d[f] = m; d.setdefault(f + n, 0)
    out = sorted(d.items()); return [t for i, t in enumerate(out) if i == 0 or t[1] != out[i - 1][1] or t[1]]
def andere(k, ab=4200):
    """other ways into a game that stands still behind its plan (a pause, a menu): [(name, keys)]"""
    vor, spiel = [t for t in k if t[0] < ab - 12], [t for t in k if t[0] >= ab]; tip = lambda f, m, n=6: [(f, m), (f + n, 0)]; spaet = lambda f: [t for t in spiel if t[0] >= f]
    return [('Start vor dem Spiel', vor + tip(ab - 10, 8) + spiel), ('A und Start', vor + [x for f in range(ab - 10, ab + 480, 40) for x in tip(f, 8 if (f - ab + 10) % 240 == 200 else 1)] + spaet(ab + 500)),
            ('B, dann Start', vor + tip(ab - 10, 2) + tip(ab + 40, 8) + spaet(ab + 80)), ('Start und A von vorn', [x for f in range(1200, ab, 60) for x in tip(f, 8, 5) + tip(f + 30, 1, 5)] + spiel)]
