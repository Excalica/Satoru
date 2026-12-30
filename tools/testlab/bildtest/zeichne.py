"""zeichne.py: a labelled picture for a finding: Satoru, what it should be, the difference"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from urteil import rgb
def schrift(n):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'):
        try: return ImageFont.truetype(p, n)
        except OSError: pass
    try: return ImageFont.load_default(n)
    except TypeError: return ImageFont.load_default()
def bild(titel, P, Q, box, pfad, links='Satoru', rechts='mGBA', mal=2):
    D = P != Q; y0, y1, x0, x1 = box; grau = (rgb(Q).mean(2, keepdims=True) * .35).astype(np.uint8).repeat(3, 2); u = np.where(D[..., None], np.uint8([255, 60, 60]), grau); a = [rgb(P), rgb(Q), u]; w, h = 160 * mal, 144 * mal; kopf = 40; o = Image.new('RGB', (3 * w + 16, h + kopf + 18), (250, 250, 250)); z = ImageDraw.Draw(o); z.text((4, 3), titel, fill=(0, 0, 0), font=schrift(13))
    for i, (x, t) in enumerate(zip(a, (links, rechts, 'Unterschied (rot): %d Punkte' % D.sum()))):
        o.paste(Image.fromarray(x).resize((w, h), 0), (i * (w + 8), kopf + 16)); z.text((i * (w + 8) + 2, kopf - 1), t, fill=(60, 60, 60), font=schrift(12)); e = i * (w + 8); r = (e + max(0, x0 - 3) * mal, kopf + 16 + max(0, y0 - 3) * mal, e + min(160, x1 + 4) * mal - 1, kopf + 16 + min(144, y1 + 4) * mal - 1)
        if (y1 - y0) * (x1 - x0) < 14000: z.rectangle(r, outline=(255, 220, 0))
    o.save(pfad)
