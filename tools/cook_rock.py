#!/usr/bin/env python3
"""Layer 32, "rock": the bare face of Manhattan schist, synthesised (no scan used).

  cook_rock.py [TEXTUREDIR]
A sheet of 2 m by 2 m. The foliation runs along u: thin wavy partings and mica films, drawn out about eight to one and crumpled by small folds; flat lenses of
quartz along it; rusty films of iron; garnets of 2 to 5 mm that stand proud; crusts of pale lichen and dark stains. v counts across the foliation. Mean albedo
.145 .143 .135, so the tint of a stone or a rock is its colour against that. Heights in kDepth[L_ROCK] = 24 mm."""
import os, sys, numpy as np, cv2
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures"); N = 2048; F = np.float32; R = np.random.default_rng(1883)
def noise(cu, cv, seed, oct=4, gain=.5):                      # tileable, cu by cv cells in the first octave
    r = np.random.default_rng(seed); o = np.zeros((N, N), F); a = 1; t = 0
    for k in range(oct):
        U, V = cu * 2 ** k, cv * 2 ** k
        if max(U, V) > N // 2: break
        g = np.pad(r.standard_normal((V, U)).astype(F), 3, mode="wrap"); y, x = (np.arange(N) + .5) * V / N + 2.5, (np.arange(N) + .5) * U / N + 2.5; X, Y = np.meshgrid(x.astype(F), y.astype(F)); o += a * cv2.remap(g, X, Y, cv2.INTER_CUBIC); t += a * a; a *= gain
    return o / np.sqrt(t)
def warp(im, du, dv): x, y = np.meshgrid(np.arange(N, dtype=F), np.arange(N, dtype=F)); p = np.pad(im, 1, mode="wrap"); return cv2.remap(p, ((x + du) % N + 1).astype(F), ((y + dv) % N + 1).astype(F), cv2.INTER_LINEAR)
def blur(x, s): k = int(s * 3) + 1; return cv2.GaussianBlur(np.pad(x, k, mode="wrap"), (0, 0), s)[k:-k, k:-k]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
fold = 40 * noise(3, 3, 1, 3, .5) + 12 * noise(11, 9, 2, 4, .6); slip = 30 * noise(5, 5, 3, 3)
s = [noise(5, 15, 10, 4, .65), noise(17, 54, 11, 3, .7), noise(64, 120, 12, 2, .8), noise(190, 260, 13, 1)]
s = [warp(a, slip, fold) for a in s]; grain = noise(500, 640, 20, 2, .7)
lay = .55 * s[0] + .45 * s[1] + .30 * s[2]                         # layers that weather back or stand out
f0 = lay * 1.5 + .2 * noise(6, 6, 21); step = np.floor(f0) + ss(.0, .30, f0 - np.floor(f0))      # small ledges where a parting has let go
step = blur(step, 1.4)
part = np.exp(-((f0 - np.floor(f0)) / .05) ** 2) * ss(-.3, .9, warp(noise(7, 30, 22, 2), slip, fold))      # open partings
pit = ss(1.1, 2.4, noise(70, 90, 24, 3, .7)); h = 3.0 * step + .8 * s[1] + .30 * s[2] + .12 * s[3] + .20 * grain + 5.0 * noise(4, 6, 23, 6, .58) - 4 * part - 1.8 * pit
q = ss(1.75, 2.15, warp(noise(5, 44, 30, 2, .5), slip, fold)); q = q * ss(-.4, .5, noise(9, 9, 31)); h += 1.6 * q               # quartz
g = np.zeros((N, N), F); m = R.integers(0, N, (520, 2)); keep = noise(4, 4, 32)
for y, x in m:
    if keep[y, x] > .1: cv2.circle(g, (int(x), int(y)), int(R.integers(1, 3)), 1., -1, cv2.LINE_AA)
g = blur(g, .8); h += 2.2 * g
L = np.exp(.13 * s[0] + .10 * s[1] + .07 * s[2] + .06 * s[3] + .20 * grain + .24 * noise(4, 5, 33, 6, .62) - .35 * pit); c = np.stack([L * 1.00, L * .985, L * .95], -1)
bt = ss(.2, 1.8, warp(noise(6, 40, 34, 3), slip, fold))[..., None]; c *= 1 - bt * np.array([.42, .44, .45], F)      # biotite-rich films, near black
rust = (ss(.9, 2.6, .9 * noise(4, 8, 35, 5, .65) + .4 * s[1]))[..., None]; c *= 1 + rust * (np.array([1.22, .98, .70], F) - 1) * .8
c = c * (1 - q[..., None]) + q[..., None] * np.array([2.15, 2.10, 1.95], F) * np.exp(.12 * grain)[..., None]; c *= 1 - g[..., None] * np.array([.35, .6, .6], F)
li = noise(38, 38, 40, 4, .62) + .8 * noise(4, 4, 41, 2); li = ss(2.0, 2.5, li)[..., None]; c = c * (1 - .72 * li) + .72 * li * np.array([1.75, 1.85, 1.55], F) * np.exp(.2 * grain)[..., None]; h += .5 * li[..., 0]
dk = ss(.5, 1.9, noise(5, 4, 42, 5, .6))[..., None]; c *= 1 - .34 * dk
d = h - blur(h, 9); c *= np.clip(1 + .20 * np.clip(d / (np.percentile(np.abs(d), 90) + 1e-4), -2.4, .7), .45, 1.2)[..., None]; c *= (1 - .55 * part * (1 - q))[..., None]
c = c / c.reshape(-1, 3).mean(0) * np.array([.145, .143, .135], F); c = np.clip(c, .012, .62)
mica = (np.random.default_rng(50).random((N, N)) < .02).astype(F); mica = blur(mica, .6); mica /= mica.max(); mica *= ss(-.6, .8, s[1]) * (1 - li[..., 0]); c *= (1 + .8 * mica)[..., None]
r = np.clip(.80 + .06 * grain * .4 + .10 * li[..., 0] - .12 * bt[..., 0] - .40 * mica - .16 * q, .2, 1); mm = 2000 / N; k = .75 / mm
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; l = 1 / np.sqrt(gx * gx + gy * gy + 1); n = np.stack([-gx * l, gy * l], -1)
hi, D = np.percentile(h[::4, ::4], 99.5), 24.; H = np.clip(1 + (h - hi) / D, 0, 1); srgb = np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); p = np.dstack([n * .5 + .5, r])
W = lambda a, x, q, o=[]: cv2.imwrite(f"{OUT}/32_rock_{a}.jpg", (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q, *o])
W("c", srgb[..., ::-1], 88); W("n", p[..., ::-1], 84, [cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); W("h", H, 86)
print("mean albedo", c.reshape(-1, 3).mean(0).round(4), "below 0", (H <= 0).mean().round(4), [os.path.getsize(f"{OUT}/32_rock_{a}.jpg") // 1024 for a in "cnh"], "KB")
