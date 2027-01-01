#!/usr/bin/env python3
"""web/portraits/<id>.jpg from what --shots tests/portraits.txt DIR has drawn: <id>.png with the character and <id>_bg.png without. The background goes out of focus, as behind a portrait lens at f/2.8,
the picture is cut (CUT: left, top, width) and developed a little darker and firmer than the camera of the walk does it; 960 x 1200, saved so that the start page loads quickly.  usage: portraits.py DIR [KB for each, 120]"""
import glob, io, os, re, sys, numpy as np
from PIL import Image
DIR = sys.argv[1]; MOST = float(sys.argv[2]) if len(sys.argv) > 2 else 120; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web', 'portraits')
def load(f): p = f + '.png' if os.path.exists(f + '.png') else f + '.jpg'; c = np.asarray(Image.open(p).convert('RGB'), np.float32) / 255; return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def spread(a, k): k = np.pad(k, [(0, a.shape[0] + 2 * PAD - k.shape[0]), (0, a.shape[1] + 2 * PAD - k.shape[1])]); r = PAD; b = np.pad(a, [(r, r), (r, r)], mode='edge'); f = np.fft.irfft2(np.fft.rfft2(b) * np.fft.rfft2(k), b.shape); s = R; return f[r + s:r + s + a.shape[0], r + s:r + s + a.shape[1]]
def grown(seen, free, starts):      # everything in `free` that hangs together with one of the starts
    q = [p for p in starts if free[p]]
    for p in q: seen[p] = True
    while q:
        i, j = q.pop()
        for p in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= p[0] < free.shape[0] and 0 <= p[1] < free.shape[1] and free[p] and not seen[p]: seen[p] = True; q.append(p)
    return seen
CUT = {'man': (0, 112, 870), 'woman': (0, 112, 870), 'nonbinary': (0, 112, 870)}; R = max(3, round(9 * Image.open(glob.glob(DIR + '/*_bg.[pj][np]g')[0]).size[0] / 960)); PAD = 24; y, x = np.mgrid[-R:R + 1, -R:R + 1]; DISC = np.clip(R - .5 - np.hypot(x, y) + .5, 0, 1); DISC /= DISC.sum(); SOFT = np.exp(-(x * x + y * y) / (2 * 1.2 ** 2)); SOFT /= SOFT.sum(); WIDE = np.exp(-(x * x + y * y) / (2 * 4. ** 2)); WIDE /= WIDE.sum()
for n in sorted({os.path.basename(f).rsplit('.', 1)[0] for f in glob.glob(DIR + '/*.[pj][np]g')} - {k + '_bg' for k in CUT}):      # the characters, and their other outfits (portraits_list.py): man, man1 ...
    kind = re.sub(r'\d+$', '', n); c, b = load(f'{DIR}/{n}'), load(f'{DIR}/{kind}_bg'); rows = slice(0, c.shape[0] // 8); s = np.median(c[rows].reshape(-1, 3) / np.maximum(b[rows].reshape(-1, 3), 1e-3), 0); b = b * s      # the meter sees the character, too: the empty view is a little lighter or darker
    d = np.abs(np.log(c + .01) - np.log(b + .01)).max(-1); a = np.clip((d - .10) / .25, 0, 1); sure = spread(a, WIDE); a = np.where(sure > .75, 1, np.where(sure < .06, 0, a)); body = a > .5      # in the middle of the body everything belongs to it, single leaves that the wind moved do not
    thick = spread((sure > .86).astype(np.float32), WIDE); core = body & (thick > .8);      # leaves that the wind moves change in specks, a person all over
    seen = grown(np.zeros_like(body), core, [(body.shape[0] - 2, k) for k in range(0, body.shape[1], 8)]); solid = seen.copy()
    for row in [*solid, *solid.T, *solid]:      # a cheek may have the colour of the steps behind it: what lies between two edges of somebody belongs to them
        w = np.flatnonzero(row)
        for i in np.flatnonzero((np.diff(w) > 1) & (np.diff(w) < body.shape[1] // 7)): row[w[i]:w[i + 1]] = True
    a = np.where(solid & ~seen, 1, a); body = body | solid; seen = solid; near = spread(seen.astype(np.float32), WIDE); near = np.clip(spread((near > .02).astype(np.float32), WIDE), 0, 1)      # the character: what hangs together from the lower edge upwards, and a few pixels round it for the ends of the hair
    out = grown(np.zeros_like(body), ~(body & (near > .3)), [(0, k) for k in range(0, body.shape[1], 8)] + [(k, e) for k in range(0, body.shape[0], 8) for e in (0, body.shape[1] - 1)]); a = np.where(~out, 1, a)      # no holes in it
    a = np.clip(spread(a, SOFT), 0, 1)[..., None]; near = near[..., None]; far = np.stack([spread(b[..., k], DISC) for k in range(3)], -1); o = np.clip((c + (1 - a) * (far - b)) * near + far * (1 - near), 0, 1); y = (o @ [.2126, .7152, .0722])[..., None]; k = .80 * y ** 1.10 / np.maximum(y, 1e-4) * 1.05; o = np.clip(o * k, 0, 1); o = np.where(o < .0031308, o * 12.92, 1.055 * o ** (1 / 2.4) - .055)
    x0, y0, w = (v * c.shape[1] // 960 for v in CUT[kind]); im = Image.fromarray(np.uint8(o * 255 + .5)).crop((x0, y0, x0 + w, y0 + w * 5 // 4)).resize((c.shape[1], c.shape[0]), Image.LANCZOS); quality = 90
    while True:
        f = io.BytesIO(); im.save(f, 'JPEG', quality=quality, optimize=True, progressive=True)
        if f.tell() < MOST * 1000 or quality < 60: break
        quality -= 2
    open(f'{OUT}/{n}.jpg', 'wb').write(f.getvalue()); print(n, im.size, 'quality', quality, f.tell() // 1000, 'KB')
