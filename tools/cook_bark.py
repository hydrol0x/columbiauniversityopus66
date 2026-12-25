#!/usr/bin/env python3
"""Bark with real relief.

  cook_bark.py SCANDIR OUTDIR [rough shag scale]
Two sheets, 1.2 m round the trunk and 2.4 m up it (2048 px each way, so a pixel is .59 x 1.17 mm), and one 1.2 m square:
  14 bark_rough  elm, linden, oak, pagoda tree: upright ridges that split and join, a hand or two long, flat on top, with furrows between them down to the inner bark (4K film at 46, 1290, 1438, 1520 s)
  30 bark_shag   the shaggy conifer beside Butler (1700 s), honey locust: long thin plates lying over each other, loose at their edges
  31 bark_scale  the old bark low on a London plane: thin scales, nearly flat, with short level ledges that catch the light and throw a shadow below them (292, 358, 410 s)
The plates are laid out here (cells drawn out along the grain, each with its own height, tilt and frayed rim); grain, scales and lichen come from CC0 scans (Poly Haven bark_willow_02, ShareTextures bark_12, read by
tools/fetch_scans.py). src/trunk.h moves the vertices of the near trunks by the same heights: bark_relief.bin holds them, 256 x 256 bytes a sheet in the order rough, shag, scale, 0 the deepest furrow, 255 the highest plate; buildOf in trees.cpp and kDepth in world.cpp give the metres."""
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]; sys.argv = [sys.argv[0]] + A[:2]; from cook_ground import *; from scipy.spatial import cKDTree
WX, WY = 1.2, 2.4; MX, MY = WX * 1000 / N, WY * 1000 / N      # millimetres a pixel
def anoise(cx, cy, seed, oct=3, gain=.5):
    """tileable noise with cx cells across and cy up the sheet, deviation 1"""
    r = np.random.default_rng(seed); out = np.zeros((N, N), F); a = 1.
    for o in range(oct):
        x, y = min(N // 2, cx * 2 ** o), min(N // 2, cy * 2 ** o); g = np.pad(r.standard_normal((y, x)).astype(F), 3, mode="wrap"); b = cv2.resize(g, (int(round((x + 6) * N / x)), int(round((y + 6) * N / y))), interpolation=cv2.INTER_CUBIC); i, j = int(round(3 * N / y)), int(round(3 * N / x)); out += a * b[i:i + N, j:j + N]; a *= gain
    out -= out.mean(); return out / out.std()
def plates(w, l, seed, warp, relax=3):
    """long cells w x l metres: distance to the next cell (mm, measured across the grain), distance to the cell's own axis -1..1, its number"""
    r = np.random.default_rng(seed); nx, ny = int(round(WX / w)), int(round(WY / l)); s = l / w * .92; p = np.stack([(np.repeat(np.arange(nx)[None], ny, 0) + r.uniform(-.38, .38, (ny, nx)) + .5 * (np.arange(ny)[:, None] % 2)).ravel() / nx * WX, (np.repeat(np.arange(ny)[:, None], nx, 1) + r.uniform(-.5, .5, (ny, nx)) + (np.arange(nx) % 3 / 3)[None]).ravel() / ny * WY / s], 1); H = WY / s
    wrap = lambda q: np.concatenate([q + [i * WX, j * H] for j in (-1, 0, 1) for i in (-1, 0, 1)]); p %= [WX, H]
    g = np.stack(np.meshgrid((np.arange(256) + .5) / 256 * WX, (np.arange(256) + .5) / 256 * H), -1).reshape(-1, 2)
    for _ in range(relax):      # evens the sizes out a little
        o = cKDTree(wrap(p)).query(g)[1]; k = o % len(p); q = g - (wrap(p)[o] - p[k]); c = np.bincount(k, minlength=len(p)); m = np.stack([np.bincount(k, q[:, d], len(p)) / np.maximum(c, 1) for d in (0, 1)], 1); p = np.where(c[:, None] > 0, p + .6 * (m - p), p) % [WX, H]
    y, x = np.mgrid[0:N, 0:N].astype(F); X = np.stack([(x + .5) / N * WX + warp / 1000, (y + .5) / N * H], -1).reshape(-1, 2); P = wrap(p); d, k = cKDTree(P).query(X, k=3, workers=-1); a = P[k[:, 0]]; e = np.full(len(X), 9., F)
    for j in (1, 2): b = P[k[:, j]]; v = b - a; L = np.linalg.norm(v, axis=1); e = np.minimum(e, (((a + b) / 2 - X) * v).sum(1) / L)
    return (e.reshape(N, N) * 1000).astype(F), (((X[:, 0] - a[:, 0]) / w * 2).reshape(N, N)).astype(F), (k[:, 0] % len(p)).reshape(N, N), ((X[:, 1] - a[:, 1]) * s / l).reshape(N, N).astype(F)
def rnd(n, seed): return np.random.default_rng(seed).random(4096).astype(F)[n]
def stretched(m, kx, ky, seed):
    """a scan drawn over the sheet: kx times across, ky times up; whole numbers keep it seamless"""
    f = lambda q: np.tile(cv2.resize(q, (N // kx, N // ky), interpolation=cv2.INTER_AREA), (ky, kx) + (1,) * (q.ndim - 2)); r = np.random.default_rng(seed); return Mat(f(m.c), f(m.h), f(m.r)).roll(int(r.integers(N)), int(r.integers(N)))
def store(k, name, c, h, rough, depth, mean, nk=1., cav=.35):
    """h in millimetres; albedo is brought to its mean, darkened where the sky does not reach"""
    lo, hi = np.percentile(h, (.4, 99.7)); h = np.clip(h, lo - .15 * (hi - lo), hi); h = (h - h.min()) / (h.max() - h.min()); mm = depth * 1000; H = h * mm
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * MX); gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * MY); n = np.stack([-gx * nk, -gy * nk, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    big = blurw(H, 9) * .5 + blurw(H, 26) * .5; c = c * np.exp(cav * np.clip((H - big) / (.16 * mm), -2.2, .8))[..., None]; c = c * (np.array(mean, F) / c.reshape(-1, 3).mean(0))
    J = lambda q, i, s: cv2.imwrite(f"{OUT}/{k}_{name}_{s}.jpg", i, [cv2.IMWRITE_JPEG_QUALITY, q]); J(89, (srgb(np.clip(c, 0, 1))[..., ::-1] * 255 + .5).astype(np.uint8), "c"); J(89, np.stack([rough * 255, n[..., 1] * 127.5 + 127.5, n[..., 0] * 127.5 + 127.5], -1).clip(0, 255).astype(np.uint8), "n"); J(93, (h * 255 + .5).astype(np.uint8), "h")
    q = cv2.resize(cv2.GaussianBlur(np.pad(h, 32, mode="wrap"), (0, 0), 3.2)[32:-32, 32:-32], (256, 256), interpolation=cv2.INTER_AREA); print(name, "mean", c.reshape(-1, 3).mean(0).round(3), "height mean", h.mean().round(3), "slopes", np.abs(gx).mean().round(3)); return (q.clip(0, 1) * 255 + .5).astype(np.uint8)
def rough_():
    warp = 7 * anoise(5, 3, 1, 2) + 4.2 * anoise(15, 9, 2, 2, .5) + 1.7 * anoise(46, 34, 27, 2, .6) + 1.0 * anoise(110, 80, 3, 3, .7); e, t, n, u = plates(.041, .50, 4, warp); r1, r2, r3 = rnd(n, 5), rnd(n, 6), rnd(n, 7)
    fray = 1.7 * anoise(110, 60, 8, 3, .75); wd = 12.5 + 4.5 * anoise(11, 6, 9, 2); d = np.clip((e + fray) / np.maximum(wd, 4.5), 0, 1.6)      # furrow walls: steep near the top, running out in the bottom
    top = np.sin(np.clip(d, 0, 1) * 1.5708) ** 1.15; fill = step(.9, 2.0, anoise(20, 14, 28, 2)); top = np.maximum(top, fill * .62 + .1 * fray * fill); h = 17 * top * (.66 + .34 * r1) + 2.4 * (r2 - .5) * t * top + 1.4 * np.clip(1 - t * t, 0, 1) * top
    # the ridge itself: strips that split lengthwise and break across, scaling off in thin steps
    e2, t2, n2, u2 = plates(.017, .085, 11, warp * .8 + 1.6 * anoise(150, 40, 12, 3, .7), 1); crack = step(0, 3.6, e2 + .8 * anoise(200, 90, 13, 2)); q1 = rnd(n2, 14); h = h - 2.6 * (1 - crack) * step(.35, .9, top) + 2.4 * (q1 - .5) * top; lay = anoise(60, 22, 15, 4, .62); h += 1.1 * (np.floor(lay * 2.2) / 2.2 + .35 * (lay - np.floor(lay * 2.2) / 2.2)) * top
    cross = 1 - step(0, 2.4, np.abs(anoise(26, 60, 16, 2)) * 9 + .7 * np.abs(anoise(150, 60, 17, 2))); h -= 1.9 * cross * step(.6, 1, top) * step(.35, .6, rnd(n, 18))
    a = scan("st_bark_012", 1., 200, .9); b = scan("th_bark_willow_002", 1., 150, .9); A1, B1 = upright_run(a, 1, -.157, 21), stretched(b, 2, 2, 22); a1, b1 = lum(A1.c), lum(B1.c); a1 = np.log(np.maximum(a1 / blurw(a1, 14), .25)); b1 = np.log(np.maximum(b1 / blurw(b1, 22), .3)); fib = anoise(420, 60, 23, 2, .7)
    h += 1.1 * a1 + .9 * b1 * top + .28 * fib; g = np.exp(.42 * np.clip(a1, -1.2, .75) + .38 * b1 + .05 * fib + .16 * (r3 - .5) + .14 * (q1 - .5) * top)      # the scans' pale specks stay below the ridge's own tone
    worn = step(.55, 1.15, d) * step(-.6, 1.2, anoise(7, 5, 24, 3)); hue = np.array([.250, .205, .160], F) * (1 - top[..., None]) + top[..., None] * (np.array([.215, .196, .168], F) * (1 - worn[..., None]) + np.array([.300, .286, .258], F) * worn[..., None]); lich = step(1.35, 2.1, anoise(36, 30, 25, 4, .7)) * top; hue = hue * (1 - .55 * lich[..., None]) + np.array([.330, .350, .300], F) * .55 * lich[..., None]
    return store(14, "bark_rough", hue * g[..., None], h, np.clip(.93 - .10 * worn, 0, 1), .021, (.225, .206, .176), cav=.30)
def shag():
    b = scan("th_bark_willow_002", 1., 170, .85); B1, B2 = stretched(b, 1, 1, 31), stretched(b, 2, 1, 32); h = np.zeros((N, N), F); own = np.zeros((N, N), F); tone = np.zeros((N, N), F); edge = np.zeros((N, N), F)
    base = 3 * anoise(6, 3, 33, 2)      # the trunk under the plates is fluted
    for k, (w, l, lift, th) in enumerate(((.105, .95, 6., 4.0), (.070, .62, 6.5, 3.6), (.048, .40, 6.5, 3.0))):      # three coats of plates, each covering part of the one below; every plate hangs by one side and stands off at the other
        warp = 8 * anoise(5, 3, 40 + k, 2) + 3.2 * anoise(17, 9, 44 + k, 3, .6) + 1.2 * anoise(110, 36, 48 + k, 3, .7); e, t, n, u = plates(w, l, 52 + k, warp, 1); q, v, z = rnd(n, 56 + k), rnd(n, 60 + k), rnd(n, 64 + k); side = np.where(z < .5, 1., -1.).astype(F)
        gap = e + 1.1 * anoise(170, 40, 68 + k, 3, .75) - 1.5; on = (gap > 0) & ((q > (.0, .30, .52)[k])); rim = np.clip(gap / 2.2, 0, 1); p = base * .6 + th * k * .9 + lift * (.35 + .5 * np.clip(.5 + .5 * t * side, 0, 1) ** 1.6 + .30 * np.clip(-u * 1.6, 0, 1) ** 2) * rim ** .6 + 2.2 * (v - .5); on &= p > h; h = np.where(on, p, h); own = np.where(on, v, own); tone = np.where(on, q, tone); edge = np.where(on, np.clip(1 - gap / 5, 0, 1), edge * .85)
    split = 1 - step(0, 1.5, np.abs(anoise(34, 4, 71, 2)) * 13 + .5 * np.abs(anoise(200, 30, 72, 2))); h -= 3.2 * split * step(.2, .5, own)      # they split along the grain
    w = step(-.4, .4, anoise(5, 3, 73, 3, .6)); c1, c2 = lum(B1.c), lum(B2.c); c = np.log(np.maximum((c1 / blurw(c1, 40)) * w + (c2 / blurw(c2, 40)) * (1 - w), .3)); hs = B1.h * w + B2.h * (1 - w); fib = anoise(500, 26, 74, 3, .75); h += 3.4 * (hs - blurw(hs, 60)) + .30 * fib
    lum1 = np.exp(.80 * np.clip(c, -1.1, .8) + .09 * fib + .40 * (own - .5) + .22 * edge); hue = np.array([.200, .150, .118], F) * (1 - tone[..., None]) + np.array([.245, .222, .200], F) * tone[..., None]      # grey where the weather has been, red-brown where a plate has just gone
    return store(30, "bark_shag", hue * lum1[..., None], h, np.clip(.90 + .0 * h, 0, 1), .026, (.200, .180, .160), cav=.32)
def scale():
    global WY, MY; WY, MY = 1.2, 1200 / N; r = np.random.default_rng(80); a = scan("st_bark_012", 1., 200, .9); a1 = stretched(a, 2, 2, 81); a1 = lum(a1.c); a1 = np.log(np.maximum(a1 / blurw(a1, 10), .4))
    h = 1.6 * anoise(6, 4, 82, 2) + .8 * anoise(22, 14, 83, 3, .6); tone = np.zeros((N, N), F); shed = np.zeros((N, N), F); gapd = np.zeros((N, N), F)
    for k, (w, l, th) in enumerate(((.085, .15, 1.5), (.050, .085, 1.3), (.028, .045, 1.1))):      # thin scales, each coat covering part of the one below; their rims curl a little
        warp = 9 * anoise(9, 9, 84 + k, 3, .6) + 2.2 * anoise(60, 60, 88 + k, 3, .7); e, t, n, u = plates(w, l, 92 + k, warp, 1); q, v = rnd(n, 96 + k), rnd(n, 100 + k); gap = e + 1.6 * anoise(90, 80, 104 + k, 3, .75) - 2.4; on = (gap > 0) & (q > (.10, .42, .62)[k]); lift = th * (.6 + .8 * v) + .9 * np.exp(-gap / 2.6) * step(0, .6, gap); h = np.where(on, h + lift, h); tone = np.where(on, v - .5, tone); shed = np.where(on, np.exp(-gap / 1.8), shed * .8); gapd = np.maximum(gapd * (1 - on), np.exp(-np.clip(-gap, 0, 9) / 1.6) * (~on))
    y, x = np.mgrid[0:N, 0:N].astype(F); led = np.zeros((N, N), F); under = np.zeros((N, N), F); wob = 5.0 * anoise(16, 8, 110, 3, .6) + 1.6 * anoise(70, 40, 111, 2)
    for k in range(64):      # ledges: folds the bark is pushed into as the trunk settles; rows run up the trunk, so the lip looks to the lower rows
        cx, cy, hw, hh, bow = r.uniform(0, N), r.uniform(0, N), r.uniform(18, 46) * (1.9 if k % 7 == 0 else 1.), r.uniform(3.0, 7.0) * (1.5 if k % 7 == 0 else 1.), r.uniform(-.10, .16)
        X = (np.mod(x - cx + N / 2, N) - N / 2) * MX; Y = (np.mod(y - cy + N / 2, N) - N / 2) * MY + wob + bow * X * X / hw * .35; m = np.exp(-(X / hw) ** 4 * 1.2) ; p = np.where(Y > 0, np.exp(-Y / (9 + hh * 1.7)), np.exp(-(Y / 2.6) ** 2)); led = np.maximum(led, hh * m * p); under = np.maximum(under, m * np.exp(-((Y + 6) / 5.) ** 2) * (Y < 1))
    h = h + led; fib = anoise(300, 90, 112, 3, .7); h += .16 * fib + .8 * a1
    mot = step(-.7, .8, anoise(4, 3, 113, 4, .6)); red = step(.2, 1.3, anoise(9, 7, 114, 4, .62)); hue = np.array([.215, .198, .135], F) * (1 - mot[..., None]) + np.array([.240, .200, .148], F) * mot[..., None]; hue = hue * (1 - .45 * red[..., None]) + np.array([.228, .194, .166], F) * .45 * red[..., None]; pale = step(.9, 1.8, anoise(30, 34, 115, 4, .7)); hue = hue * (1 - .4 * pale[..., None]) + np.array([.30, .29, .25], F) * .4 * pale[..., None]
    g = np.exp(.22 * tone + .10 * fib + .50 * np.clip(a1, -.9, .6) + .12 * shed - .30 * gapd - .40 * under + .20 * np.clip(led / 6, 0, 1) - .22 * step(1.5, 2.4, anoise(70, 60, 116, 3, .7)))
    c = store(31, "bark_scale", hue * g[..., None], h, np.clip(.90 + .04 * mot, 0, 1), .0125, (.232, .204, .150), cav=.22); WY, MY = 2.4, 2400 / N; return c
if __name__ == "__main__":
    p = f"{OUT}/bark_relief.bin"; old = np.fromfile(p, np.uint8).reshape(-1, 256, 256) if os.path.exists(p) else np.zeros((0, 256, 256), np.uint8); old = np.concatenate([old, np.zeros((3, 256, 256), np.uint8)])[:3]; want = A[2:] or ["rough", "shag", "scale"]
    for k, (n, f) in enumerate((("rough", rough_), ("shag", shag), ("scale", scale))):
        if n in want: old[k] = f()
    old.tofile(p)
