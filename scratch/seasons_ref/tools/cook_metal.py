#!/usr/bin/env python3
"""Metal weathering masks and the slate roof.

  cook_metal.py SCANDIR OUTDIR [copper slate]

11_copper is no picture of copper but the raw material of every aged metal here (shaders/metal.glsl mixes the real colours: patina, brown metal, rust, dirt,
bare metal). One tile is 1.6 m of surface seen upright: red and blue = mottling of the patina, green = runs left by rain (they start at a point and fade
downward), height = where a coat flakes off first (cut it at any level and the edges stay those of the scan), normal and roughness = fine pits and blisters.
Red and blue are equal and the flake field sits in the alpha channel because that is what block compression keeps apart.
12_slate is laid: single slates cut out of CC0 roof scans (their colour over its mean, their relief), set in half bond at true size, 24 cm wide with 16 cm
showing, each with its own tilt, thickness and tail. kBond in src/world.cpp lets the shader pick another slate for every place, so nothing repeats.
SCANDIR as for cook_walls.py (CC0 entries of the MatSynth collection: acg_painted_metal_006, acg_rust_002, th_plaster_grey_004, th_roof_slates_003)."""
import os, sys, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cook_walls as W
from cook_walls import N, LUM, lin, srgb, blurw, noise, h2n
def unit(x, lo=2, hi=98): a, b = np.percentile(x, (lo, hi)); return np.clip((x - a) / (b - a), 0, 1)
def flakes(seed):
    """distance to the edge of the flaked places of a painted sheet, roughened, 0..1; .5 = the scan's own edge"""
    c = lin(W.rd("acg_painted_metal_006", "basecolor", N)); m = blurw((c[..., 0] > c[..., 1] * .8).astype(np.float32), 1.5) > .5; big = np.tile(m.astype(np.uint8), (2, 2)); d = cv2.distanceTransform(big, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - big, cv2.DIST_L2, 5)
    h = N // 2; d = d[h:h + N, h:h + N]; d = np.roll(d, (h, h), (0, 1)); return d, m
def runs(seed, n=2600):
    """rain runs: hair to finger wide, short and long, crowded in places; row 0 is the top"""
    r = np.random.default_rng(seed); o = np.zeros((N, N), np.float32); crowd = noise(5, seed + 1, 3, ax=1)[0]; crowd = np.exp(crowd * .45); crowd /= crowd.sum()
    for k in range(n):
        x = r.choice(N, p=crowd) + r.random(); w = r.choice([1.2, 2., 3.5, 7.], p=[.45, .33, .17, .05]) * r.uniform(.7, 1.4); L = int(np.clip(r.lognormal(5.4, .75), 40, 1700)); y0 = r.integers(0, N); a = r.uniform(.25, 1.) * (.55 if w > 5 else 1.); t = np.arange(L); X = x + np.cumsum(r.normal(0, .05, L)); prof = np.minimum(1, (t + 1) / 10.) * (1 - t / L) ** .7 * (1 + .25 * np.sin(t * r.uniform(.01, .05) + r.uniform(0, 6)))
        R = int(w * 3) + 2; off = np.arange(-R, R + 1); xi = (np.floor(X)[:, None] + off).astype(int) % N; g = np.exp(-((np.floor(X)[:, None] + off - X[:, None]) / w) ** 2); yi = np.repeat(((y0 + t) % N)[:, None], 2 * R + 1, 1); np.add.at(o, (yi, xi), a * prof[:, None] * g)
    return o
def copper(i, name, T, seed):
    mm = T / N; A = W.scanf("acg_painted_metal_006", 2048, 160); d, m = flakes(seed); ga = np.clip(np.where(blurw(m.astype(np.float32), 4) > .05, 0, A[..., :3] @ LUM), -.9, .5); b = W.weave(W.scanf("acg_rust_002", 2048, 220), None, seed + 1, 800, 1.5); p = W.weave(W.scanf("th_plaster_grey_004", 2048, 120), None, seed + 7, 420)
    gb = np.clip(b[..., :3] @ LUM, -1.2, 1.2); gp = np.clip(p[..., :3] @ LUM, -.7, .7); cl = noise(4, seed + 2, 8, .74); mot = unit(.42 * cl + 1.1 * ga + .75 * gb + 1.0 * gp, 1, 99)
    s = runs(seed + 3); s = np.minimum(1, s * .75 + .10 * np.clip(noise(90, seed + 4, 3, .7, ax=30), 0, 2)); s = s * (.75 + .5 * unit(gp)); fl = np.clip(.42 + .30 * np.tanh(d / 80) + .11 * noise(34, seed + 5, 6, .8) + .08 * gb, 0, 1)
    H = (A[..., 3] * .6 + b[..., 3] * .55 + p[..., 3] * .35) * mm + noise(300, seed + 6, 3, .7) * .012; n = h2n(blurw(H, .6), 1.4 / mm); r = np.clip(.5 + .30 * (b[..., 4] + A[..., 4]) + .10 * (mot - .5), 0, 1)
    f = lambda a: a[::-1]; c = np.stack([mot, np.clip(s, 0, 1), mot], -1); cv2.imwrite(f"{OUT}/{i:02d}_{name}_c.jpg", (f(c)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 82, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
    q = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, r], -1); cv2.imwrite(f"{OUT}/{i:02d}_{name}_n.jpg", (np.clip(f(q), 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 80, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); cv2.imwrite(f"{OUT}/{i:02d}_{name}_h.jpg", (f(fl) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 84])
    print(name, "means (linear)", lin(c).reshape(-1, 3).mean(0).round(4), "flakes above .5:", round(float((fl > .5).mean()), 3), ".7:", round(float((fl > .7).mean()), 3)); return name
def cut_slates():
    """single slates of the scan: courses from the relief, joints from dark upright lines; returns the evened scan and boxes in pixels"""
    n, Z = "th_roof_slates_003", 4096; c, H, ro = lin(W.rd(n, "basecolor", Z)), W.integrate(W.rd(n, "normal", Z), 60), W.rd(n, "roughness", Z); L = np.log(c @ LUM + .01); e = blurw(H, 1.5); st = np.maximum(e - np.roll(e, -7, 0), 0).mean(1); st = np.convolve(st, np.hanning(15) / 7, "same"); rows = [y for y in range(70, Z - 70) if st[y] == st[y - 60:y + 61].max() and st[y] > np.median(st) * 2]; box = []
    for a, b in zip(rows[:-1], rows[1:]):
        if not 110 < b - a < 170: continue
        v = L[a + 24:b - 18]; dk = np.minimum(np.median(v - cv2.blur(v, (41, 1)), 0), 0); h = np.abs(np.median(np.diff(H[a + 24:b - 18], axis=1, append=H[a + 24:b - 18, -1:]), 0)); q = -dk / dk.std() + h / h.std(); q = np.convolve(q, np.ones(5) / 5, "same"); js = [x for x in range(50, Z - 50) if q[x] == q[x - 45:x + 46].max() and q[x] > q.mean() + 2. * q.std()]
        box += [(x0, x1, a, b) for x0, x1 in zip(js[:-1], js[1:]) if 150 < x1 - x0 < 250]
    return c, H, ro, box
def slate(i, name, P, C, w, seed):
    """P slates of w mm in a course, C courses, half bond. Relief in mm: every slate lies on the one below, so its face rises towards the tail and drops there by its thickness"""
    rg = np.random.default_rng(seed); T = P * w; mm = T / N; ch = T / C; c, H, ro, box = cut_slates(); print(name, len(box), "slates cut from the scan; laid", P, "x", C, f"at {w} x {ch:.0f} mm, {mm:.2f} mm per pixel", flush=True); k0 = 5900 / 4096.; col = np.zeros((N, N, 3), np.float32); hh = np.zeros((N, N), np.float32); rr = np.full((N, N), .8, np.float32); bag = []; tail = noise(110, seed + 1, 4, .7); side = noise(70, seed + 2, 3, .6)
    top = 6.5                                                            # mm from one face to the next at the tail
    for r in range(C):                                                   # row 0 = top of the picture = up the slope
        for p in range(P):
            if not bag: bag = list(rg.permutation(len(box)))
            x0, x1, a, b = box[bag.pop()]; cx = (p + .5 + .5 * (r & 1)) * w + rg.normal(0, 1.2); y1 = (r + 1) * ch + rg.normal(0, 2.2); half = w / 2 - 1.6 + rg.normal(0, .8); rot = rg.normal(0, .004); u0, u1, v0, v1 = int((cx - w / 2) / mm) - 2, int((cx + w / 2) / mm) + 3, int((y1 - ch) / mm) - 6, int(y1 / mm) + 6; yy, xx = np.mgrid[v0:v1, u0:u1].astype(np.float32); dx = (xx + .5) * mm - cx; dy = (yy + .5) * mm - y1 + dx * rot      # dy: 0 at the tail, negative up the slope
            J = np.ix_(np.arange(v0, v1) % N, np.arange(u0, u1) % N); clip = np.zeros_like(dx)
            if rg.random() < .30: s = rg.choice([-1, 1]); g = rg.uniform(8, 26); clip = np.maximum(0, (s * dx - half) + g - np.maximum(0, -dy) * rg.uniform(.5, 1.2))                    # a corner gone
            e = np.minimum(half - np.abs(dx) + side[J] * .7, -dy + tail[J] * 1.3 - clip); f = np.clip(e / mm + .5, 0, 1); fl = rg.choice([-1, 1]); mx = ((x0 + x1) / 2 + fl * dx / k0 * min(1., (x1 - x0 - 14) * k0 / w)).astype(np.float32); my = (b - 9 + dy / k0 * min(1., (b - a - 14) * k0 / ch)).astype(np.float32); my = np.maximum(my, a + 5); g = lambda im: cv2.remap(im, mx, my, cv2.INTER_LINEAR)
            cc = g(c); mu = c[a + 20:b - 16, x0 + 12:x1 - 12].reshape(-1, 3).mean(0); q = cc / mu; lum = (q @ LUM)[..., None]; q = lum ** .85 * (1 + (q / lum - 1) * .7); hc = g(H) * k0; hc = np.clip(hc - np.median(hc), -1.5, 1.5) * .8
            d = rg.normal(0, .15); z = rg.random(); hue = np.array([.93, 1.03, 1.01]) if z < .16 else np.array([1.07, .975, 1.03]) if z < .20 else np.array([.97, 1., 1.05]) if z < .60 else np.array([1., 1., 1.]); tone = np.exp(d) * hue
            if rg.random() < .05: tone = tone * rg.choice([.62, 1.45])       # a new slate among the old, or a bleached one
            wash = 1 + .10 * np.clip(-dy / ch, 0, 1) - .20 * np.exp(-np.maximum(e, 0) / 5.); hs = top * (1 + dy / ch) + rg.normal(0, .5) + dx * rg.normal(0, .004) - .8 * np.exp(-np.maximum(e, 0) / 1.6); f0 = f[..., None]
            col[J] = col[J] * (1 - f0) + q * tone * wash[..., None] * f0; hh[J] = hh[J] * (1 - f) + (hs + hc) * f; rr[J] = rr[J] * (1 - f) + (.68 + .7 * (g(ro) - ro.mean()) + .06 * d) * f
    sh = np.clip((blurw(hh, 5 / mm) - hh - .5) / 4., 0, 1); drop = np.clip((np.maximum.reduce([np.roll(hh, k, 0) for k in range(1, int(9 / mm) + 1)]) - hh - 2.) / 4., 0, 1); drop = blurw(drop, 1.2); g = noise(3, seed + 5, 6, .6); run = np.clip(blurw(W.noise(60, seed + 6, 3, .6, ax=14), .8), -2, 2)
    col = np.where(col.sum(-1, keepdims=True) < 1e-4, .3, col) * (1 - .62 * drop - .25 * sh)[..., None] * np.clip(1 + .06 * g + .05 * run, .6, 1.4)[..., None] * np.array([.0741, .0762, .0844], np.float32)
    return W.save(i, name, col, hh - np.percentile(hh, 99.7), np.clip(rr + .05 * g, .35, .95), mm, 11, nk=.9, soft=.5, qc=88, qn=84, qh=84, mean=(.0741, .0762, .0844))
J = [(copper, (11, "copper", 1600, 71)), (slate, (12, "slate", 10, 14, 240, 91))]
if __name__ == "__main__":
    W.SCAN = sys.argv[1]; OUT = W.OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True); sel = set(sys.argv[3:])
    for j in J:
        if not sel or j[1][1] in sel: j[0](*j[1])
