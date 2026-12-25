#!/usr/bin/env python3
"""The pictures of the heads, once more after skin.py and assemble_cast.py: their colour wandered between green and red in patches as wide as an eye (make-up and mould on a light face), which skin does not. What differs from the
middle of the face in hue keeps a third of it, except lips, lids and hair; brightness stays, and so does the colour in the middle (FACE in src/look.cpp). The brows get ends that thin out; the long hair of the second of the cast has
a gap over the forehead through which her scalp was seen: the line where hair begins is drawn into it.  usage: even.py DIR (with the pictures as those two tools leave them; run on its own work it would take away more)"""
import sys, numpy as np
from PIL import Image
from bodies import ROOT, linear, srgb
IN = sys.argv[1]; HEADS = ['00_head'] + ['cast/%s_head' % n for n in ('ada', 'mei', 'ruth', 'ines', 'kofi', 'jun', 'walt')]; L = np.array([.2126, .7152, .0722])
def blur(a, s):
    f = lambda n: np.exp(-2 * (np.pi * s * np.fft.fftfreq(n)) ** 2); k = f(a.shape[0])[:, None] * f(a.shape[1])[None]; return np.stack([np.fft.ifft2(np.fft.fft2(a[..., c]) * k).real for c in range(a.shape[2])], -1)
def step(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
g = np.random.default_rng(7)
for f in HEADS:
    im = Image.open('%s/%s_c.jpg' % (IN, f)); q = im.quantization; c = linear(np.asarray(im.convert('RGB'), float) / 255); n = c.shape[0]; v, u = (np.mgrid[0:n, 0:n] + .5) / n; w = np.abs(v - .498); y = c @ L; mid = (np.abs(u - .53) < .09) & (w < .15); m0 = np.median(c[mid], 0); ym = np.median(y[mid])
    bare = step(.45, .70, y / ym) * step(.30, .345, u + .10 * step(.16, .24, w)); hue = np.log(np.maximum(c, 1e-4) / np.maximum(y, 1e-4)[..., None]); h0 = np.median(hue[mid], 0)      # skin, not hair, nostrils and the slit of the mouth
    wide = blur((hue - h0) * bare[..., None], 7 * n / 1024) / np.maximum(blur(bare[..., None], 7 * n / 1024), .05); lips = np.exp(-(((u - .712) / .040) ** 2 + (w / .046) ** 2) ** 2); lids = np.exp(-(((u - .474) / .024) ** 2 + ((w - .083) / .036) ** 2) ** 2)
    keep = 1 - .68 * bare * (1 - lips) * (1 - .6 * lids); fine = (hue - h0) - wide; new = h0 + wide * keep[..., None] + fine * (1 - .35 * bare * (1 - lips))[..., None]; k = np.exp(new); k *= (y / np.maximum((k * y[..., None]) @ L, 1e-6))[..., None]; out = k * y[..., None]; out = np.where((y > 2e-3)[..., None], out, c); out *= m0 / np.median(out[mid], 0)
    Image.fromarray(np.uint8(np.clip(srgb(out), 0, 1) * 255 + .5)).save('%s/%s_c.jpg' % (ROOT, f), quality=90, subsampling=0); print(f, 'middle', m0.round(3), '->', np.median(out[mid], 0).round(3), 'hue wanders', np.std(wide[mid], 0).round(3), '->', np.std((wide * keep[..., None])[mid], 0).round(3))
# where her hair begins: channel 3 of the normals is the roughness, and what is as rough as can be has the colour of the hair (person.frag)
r = np.asarray(Image.open(IN + '/cast/mei_head_n.jpg').convert('RGB')).copy(); n = r.shape[0]; v, u = (np.mgrid[0:n, 0:n] + .5) / n; s = blur(np.repeat(g.random((n, n // 40 + 1)), 40, 1)[:, :n, None], .8)[..., 0]; s = np.stack([np.convolve(q, np.hanning(41) / 20, 'same') for q in s]); s = (s - s.mean()) / s.std(); w = np.abs(v - .5)
edge = .258 + .050 * np.exp(-(w / .036) ** 4); new = 1 - step(-.010, .012, u - edge - .010 * s); r[..., 2] = np.maximum(r[..., 2], np.uint8(new * (u > .2) * 255)); Image.fromarray(r).save(ROOT + '/cast/mei_head_n.jpg', quality=88, subsampling=0)
# brows: their inner ends were cut off straight, as stencils are, and their rims were as thick as their middle
a = np.asarray(Image.open(IN + '/03_eyes_h.jpg').convert('L'), float) / 255; n = a.shape[0]; h = n // 2; b = a[:h, h:].copy(); y, x = (np.mgrid[0:h, 0:h] + .5) / n; full = blur(b[..., None], 4)[..., 0]; full /= full.max(); inner = np.where(y < .265, x - .015, .487 - x)      # the upper one begins on the left, the lower one on the right
b *= (.30 + .70 * step(0, .075, inner)) * (.45 + .75 * step(.25, .85, full)); a[:h, h:] = b; Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255 + .5)).save(ROOT + '/03_eyes_h.jpg', quality=93)
