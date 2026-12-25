#!/usr/bin/env python3
"""Pictures of the four posters in the cases before Fairchild (src/b_fairchild.cpp): all of our own making. The words are set by the program over them.
  python3 tools/cook_bills.py ROBOT RIVER STEPS     writes assets/type/art1.png and its four lines in assets/type/art.txt
ROBOT: from tools/blender/bill_robot.py. RIVER, STEPS: two pictures of our own world, 760 x 1360 (morningside --shots): `river at:1021-1640:fair -200 260 260 -100 -12 40` and
`steps at:1021-1630:fair -3 -95 48 90 9 34`. Each picture is 1020 x 1020 texels for a sheet of 0.79 x 1.44 m and stands with its foot in the first row."""
import os, sys
import numpy as np, cv2
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); W, H = 1020, 1860; R = np.random.default_rng(5); X, Y = np.meshgrid(np.arange(W) / W, np.arange(H) / W)      # drawn at 1.29 texels to the millimetre, then the height is halved
lin = lambda c: (np.asarray(c, float) / 255) ** 2.2
def ramp(g, stops):      # a grey picture printed in two or three inks
    g = np.clip(g, 0, 1); p = [s[0] for s in stops]; return np.stack([np.interp(g, p, [lin(s[1])[k] for s in stops]) for k in range(3)], -1)
def grey(f): a = cv2.imread(f).astype(float) / 255; return a ** 2.2 @ [.0722, .7152, .2126]
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(n, seed): return cv2.resize(np.random.default_rng(seed).random((max(2, int(n * H / W)), n)), (W, H), interpolation=cv2.INTER_CUBIC)
def level(g, lo, hi, gam): a, b = np.percentile(g, [lo, hi]); return np.clip((g - a) / (b - a), 0, 1) ** gam
def caustics():      # light on the floor of a pool: rays bent by a field of small waves and counted where they land, in three colours that are bent a little differently
    N = 3; x, y = np.meshgrid(np.linspace(-.15, 1.15, W * N), np.linspace(-.15, H / W + .15, H * N)); gx = gy = 0; r = np.random.default_rng(11)
    for k in range(46): a = r.uniform(0, 6.283); f = r.uniform(9, 52); p = r.uniform(0, 6.283); am = .030 / f ** .55; c = np.cos(f * (np.cos(a) * x + np.sin(a) * y) + p) * am; gx = gx + c * np.cos(a); gy = gy + c * np.sin(a)
    o = []
    for d in (.92, 1., 1.08):
        u = ((x + gx * d) * W).astype(int); v = ((y + gy * d) * W).astype(int); ok = (u >= 0) & (u < W) & (v >= 0) & (v < H); h = np.bincount(v[ok] * W + u[ok], minlength=W * H).reshape(H, W).astype(float); o.append(cv2.GaussianBlur(h, (0, 0), 1.6))
    o = np.stack(o, -1); return o / o.mean()
def water(f):
    g = cv2.resize(grey(f), (W, int(1360 * W / 760)), interpolation=cv2.INTER_CUBIC)[:H]; g = np.pad(g, ((0, H - g.shape[0]), (0, 0)), mode="edge"); top = ramp(level(g, 1, 99.4, .62), [(0, (4, 18, 34)), (.35, (14, 66, 92)), (.75, (112, 176, 180)), (1, (236, 240, 226))])
    q = caustics(); deep = smooth(1.82, .8, Y); c = lin((8, 72, 98)) * (.35 + .75 * deep[..., None]) * (.40 + .62 * (1 + (q ** 1.15 - 1) * (.10 + .90 * deep[..., None]))) + lin((190, 226, 214)) * (np.clip(q - 1.7, 0, 9) * .11) * (.04 + .96 * deep[..., None])
    edge = 1.03 + .030 * np.sin(X * 7.3 + .6) + .012 * np.sin(X * 19. + 2) + .010 * (noise(30, 3) - .5); t = smooth(-.006, .006, Y - edge)[..., None]; line = np.exp(-((Y - edge) / .006) ** 2)[..., None]; dark = smooth(.42, .0, Y)[..., None] * .72      # the water stands before the city as in a tank, its surface a bright line
    return (top * (1 - dark)) * (1 - t) + c * t + line * lin((210, 236, 226)) * .55
def robots(f):
    a = cv2.imread(f)[..., ::-1].astype(float) / 255; k = W / a.shape[1]; a = cv2.resize(a ** 2.2, (W, int(a.shape[0] * k)), interpolation=cv2.INTER_CUBIC); o = np.zeros((H, W, 3)); s = 120; n = min(H, a.shape[0] - s); o[:n] = a[s:s + n]
    glow = np.exp(-(((X - .5) / .42) ** 2 + ((Y - .82) / .55) ** 2)); return o + glow[..., None] * lin((92, 14, 16)) * .8 + lin((14, 11, 13)) + (noise(200, 7)[..., None] - .5) * .0015
def flow():      # streamlines round a row of posts, drawn by smearing grains along the current (line integral convolution)
    u, v = np.ones((H, W)), np.zeros((H, W)); C = [(.27, .34, .105), (.66, .56, .075), (.80, .20, .05)]; solid = np.zeros((H, W)); z = X + 1j * Y; w = np.ones((H, W), complex)
    for x, y, r in C: w = w - r * r / (z - (x + 1j * y) + 1e-9) ** 2 * 1.0; solid = np.maximum(solid, smooth(r + .003, r, np.abs(z - (x + 1j * y))))
    for x, y, g in ((.44, .30, .040), (.53, .39, -.040), (.81, .60, .028), (.88, .52, -.028)): w = w - 1j * g / (z - (x + 1j * y) + .012 * (1 + 1j))
    u, v = w.real, -w.imag; s = np.hypot(u, v) + 1e-6; u, v = (u / s).astype(np.float32), (v / s).astype(np.float32); n = R.random((H, W)).astype(np.float32); n = cv2.GaussianBlur((n > .93).astype(np.float32), (0, 0), 1.1); acc = np.zeros((H, W), np.float32); base = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    for sg in (1, -1):
        px, py = base[0].copy(), base[1].copy()
        for k in range(60): acc += cv2.remap(n, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * (1 - k / 60) ; du, dv = cv2.remap(u, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), cv2.remap(v, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); px += sg * 1.6 * du; py += sg * 1.6 * dv
    g = level(acc, 4, 99.6, .95); sp = np.clip((s - .3) / 1.6, 0, 1)[..., None]; ink = lin((66, 92, 112)) * (1 - sp) + lin((236, 172, 96)) * sp; f = smooth(.80, .52, Y)[..., None]; return lin((27, 30, 35)) + g[..., None] * ink * 1.0 * f * (1 - solid[..., None]) + solid[..., None] * lin((226, 104, 52)) * .75 * f
def steps(f):
    g = grey(f); h = g.shape[0]; g = g[int(.415 * h):int(.995 * h), 40:747]; n = int(g.shape[0] * W / g.shape[1]); g = cv2.resize(g, (W, n), interpolation=cv2.INTER_CUBIC); p = ramp(level(g, 1.5, 99, .74), [(0, (38, 4, 14)), (.40, (138, 16, 34)), (.80, (232, 122, 104)), (1, (250, 224, 200))]); o = np.zeros((H, W, 3)) + lin((132, 14, 32)); o[:min(n, H)] = p[:H]; y0, y1, x0, x1 = 806, 838, 655, 778; m = cv2.GaussianBlur(np.pad(np.ones((y1 - y0 - 16, x1 - x0 - 16)), 8), (0, 0), 3)[..., None]; q = o[y0:y1, x0:x1]; o[y0:y1, x0:x1] = q * (1 - m) + np.median(q[q.mean(-1) > np.median(q.mean(-1))], 0) * m      # no words on the pedestal
    o[n:n + 14] = lin((240, 222, 196)); return o
if __name__ == "__main__":
    robot, river, stp = sys.argv[1:4]; S = np.full((2048, 2048, 3), 128, np.uint8); L = []
    for k, (nm, im) in enumerate((("bill_water", water(river)), ("bill_flow", flow()), ("bill_robot", robots(robot)), ("bill_steps", steps(stp)))):
        im = np.clip(cv2.resize(im, (W, W), interpolation=cv2.INTER_AREA), 0, 1) ** (1 / 2.2); im = np.clip(np.round(im * 255 + R.uniform(-.5, .5, (W, W, 1))), 0, 255).astype(np.uint8); x, y = 2 + (k & 1) * 1024, 2 + (k >> 1) * 1024; S[y - 2:y + W + 2, x - 2:x + W + 2] = cv2.copyMakeBorder(im[::-1], 2, 2, 2, 2, cv2.BORDER_REPLICATE); L.append(f"{nm} 1 {x} {y} {x + W} {y + W}")
    t = os.path.join(ROOT, "assets/type/art1.png"); cv2.imwrite(t, S[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 9]); f = os.path.join(ROOT, "assets/type/art.txt"); old = [q for q in open(f).read().split("\n") if q and not q.startswith("bill_")]; open(f + ".new", "w").write("\n".join(old + L) + "\n"); os.replace(f + ".new", f); print(os.path.getsize(t) // 1024, "KB")
