#!/usr/bin/env python3
"""Ground, bark and planting layers.

  cook_ground.py SCANDIR OUTDIR [layer names]
SCANDIR holds 2048 px maps of CC0 scans (ambientCG, Poly Haven, ShareTextures through the MatSynth collection) as
NAME.basecolor|normal|roughness|displacement.png, displacement kept at 16 bits (tools/fetch_scans.py writes them).
Ivy, yew, turf and fallen leaves are not scanned: single leaves and shoots are modelled as small height fields and laid over each other.

Every scan is first evened out: brightness changes larger than a hand are divided away, so what is kept is the colour over its
mean, the slopes, the height and the roughness. Paving is then laid paver by paver at its true size, each face cut from a random
clean piece of a scan, so joints, sizes and heights are exact and the pattern repeats without a seam. Loose materials are woven:
pieces of one scan, turned and shifted, are let into another along the lines where their heights cross.
Each layer keeps the mean colour of the one it replaces, because those were matched to the 2021 footage.

Layer NN_name: _c.jpg albedo, _n.jpg R = nx, G = ny, B = roughness, _h.jpg height (1 = highest). The engine loads pictures without turning them over and
lets v grow with the rows, so ny points DOWN the picture here (scans have it pointing up)."""
import sys, os, math, numpy as np, cv2
cv2.setNumThreads(2); SCAN, OUT = (sys.argv + ["", ""])[1:3]; N = 2048; F = np.float32
LUM = np.array([.3, .59, .11], F)
def lum(c): return c @ LUM
def lin(c): return np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4).astype(F)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055).astype(F)
def blurw(x, s):
    if s < 24: p = int(s * 3) + 2; y = np.pad(x, [(p, p), (p, p)] + [(0, 0)] * (x.ndim - 2), mode="wrap"); return cv2.GaussianBlur(y, (0, 0), s)[p:-p, p:-p]
    k = max(1, int(s / 8)); k = next(q for q in (32, 16, 8, 4, 2, 1) if q <= k); d = cv2.resize(x, (x.shape[1] // k, x.shape[0] // k), interpolation=cv2.INTER_AREA); d = blurw(d, s / k); p = 3
    return cv2.resize(np.pad(d, [(p, p), (p, p)] + [(0, 0)] * (x.ndim - 2), mode="wrap"), None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[p * k:-p * k, p * k:-p * k]
def wnoise(cells, seed, octaves=4, gain=.5, size=N):
    """tileable smooth noise, mean 0, deviation about 1"""
    r = np.random.default_rng(seed); out = np.zeros((size, size), F); a = 1; tot = 0
    for o in range(octaves):
        c = cells * 2 ** o
        if c > size // 2: break
        g = np.pad(r.standard_normal((c, c)).astype(F), 3, mode="wrap"); n = int(round((c + 6) * size / c)); b = cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC); k = int(round(3 * size / c)); out += a * b[k:k + size, k:k + size]; tot += a * a; a *= gain
    out -= out.mean(); return out / (out.std() + 1e-6)
def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Mat:
    """c colour (sRGB 0..1), h height in millimetres, r roughness"""
    def __init__(s, c, h, r): s.c, s.h, s.r = c.astype(F), h.astype(F), r.astype(F)
    def roll(s, dy, dx): return Mat(*(np.roll(q, (dy, dx), (0, 1)) for q in (s.c, s.h, s.r)))
    def upright(s): return Mat(*(q[::-1].copy() for q in (s.c, s.h, s.r)))      # rows turned over, so that the top of the scan is up on a trunk or wall
    def turn(s, k, flip=False): return Mat(*((np.rot90(q[:, ::-1] if flip else q, k)).copy() for q in (s.c, s.h, s.r)))
    def scaled(s, n): f = lambda q: cv2.resize(q, (n, n), interpolation=cv2.INTER_AREA); return Mat(f(s.c), f(s.h), f(s.r))
def scan(name, relief, even=90, evc=.85, size=N):
    """read a scan; relief: height range in mm between its 1st and 99th percentile; even: largest feature kept, in pixels"""
    def rd(k): return cv2.imread(f"{SCAN}/{name}.{k}.png", cv2.IMREAD_UNCHANGED)
    c = rd("basecolor"); c = c[..., ::-1].astype(F) / (65535 if c.dtype == np.uint16 else 255); h = rd("displacement"); r = rd("roughness"); n = rd("normal")
    if h is None or h.std() < 1e-3: n = n[..., ::-1].astype(F) / 127.5 - 1; n[..., 1] *= -1 if name.startswith("st_") else 1; h = integrate(n)      # ShareTextures' green points down the picture
    h = h.astype(F); lo, hi = np.percentile(h[::4, ::4], (1, 99)); h = (h - lo) / max(hi - lo, 1e-6) * relief; r = np.full(c.shape[:2], .85, F) if r is None else (r if r.ndim == 2 else r[..., 0]).astype(F) / 255
    if even: L = lum(c)[..., None]; g = blurw(L[..., 0], even)[..., None]; c = c * (L.mean() / np.maximum(g, .02)) ** evc; cm = c.reshape(-1, 3).mean(0); c = c * (cm / np.maximum(blurw(c, even * 1.5), .02)) ** (evc * .6); h = h - blurw(h, even * 1.4)
    m = Mat(c, h, r); return m if size == N else m.scaled(size)
def integrate(n):
    p = -n[..., 0] / np.maximum(n[..., 2], .2); q = n[..., 1] / np.maximum(n[..., 2], .2); fy = np.fft.fftfreq(p.shape[0])[:, None] * 2j * np.pi; fx = np.fft.rfftfreq(p.shape[1])[None] * 2j * np.pi
    P, Q = np.fft.rfft2(p - p.mean()), np.fft.rfft2(q - q.mean()); d = np.abs(fx) ** 2 + np.abs(fy) ** 2; d[0, 0] = 1; H = (np.conj(fx) * P + np.conj(fy) * Q) / d; H[0, 0] = 0; return np.fft.irfft2(H, p.shape)
def tile(m, n):
    """repeat a small tileable material over an n x n canvas"""
    k = -(-n // m.h.shape[0]); return Mat(*(np.tile(q, (k, k) + (1,) * (q.ndim - 2))[:n, :n] for q in (m.c, m.h, m.r)))
def weave(ms, seed, cells=5, lead=2.5, soft=.8):
    """let turned and shifted pieces of several scans into each other; borders follow where the heights cross. lead: how far (mm) the winning piece is lifted, soft: width of the crossing (mm)"""
    rg = np.random.default_rng(seed); W = []; P = []
    for k, m in enumerate(ms): q = m.turn(int(rg.integers(4)), bool(rg.integers(2))).roll(int(rg.integers(N)), int(rg.integers(N))); P.append(q); W.append(q.h + lead * wnoise(cells, seed * 7 + k, 4, .55))
    W = np.stack(W); W = np.exp((W - W.max(0)) / soft); W /= W.sum(0); f = lambda a: sum(w[..., None] * q if q.ndim == 3 else w * q for w, q in zip(W, a)); return Mat(f([p.c for p in P]), f([p.h for p in P]), f([p.r for p in P]))
def normals(h, mmpx, k=1.):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * (.5 * k / mmpx); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * (.5 * k / mmpx); l = 1 / np.sqrt(gx * gx + gy * gy + 1); return np.stack([-gx * l, -gy * l], -1)
def save(i, name, m, T, depth, mean=None, nk=1., cav=.25, q=90, nq=90, rough=None, n=None):
    """T tile size in metres, depth: height range in mm that the engine marches (kDepth in world.cpp); mean: linear albedo to keep (None: that of the layer being replaced, read once and remembered in MEAN)"""
    mm = T * 1000 / N; c = m.c; h = m.h; d = h - blurw(h, 14 / mm); s = np.percentile(np.abs(d), 90) + 1e-4; c = c * np.clip(1 + cav * np.clip(d / s, -2.5, .6), .35, 1.3)[..., None]
    L = lin(np.clip(c, 0, 1)); t = np.array(mean if mean is not None else MEAN[i], F)
    for _ in range(4): L = np.clip(L * (t / L.reshape(-1, 3).mean(0)), 0, 1)
    c = srgb(L); n = normals(h, mm, nk) if n is None else n; r = m.r if rough is None else m.r - m.r.mean() + rough; r = np.clip(r, .05, 1); hi = np.percentile(h[::4, ::4], 99.6); H = np.clip(1 + (h - hi) / depth, 0, 1)
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_c.jpg", (c[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])
    p = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, r], -1); cv2.imwrite(f"{OUT}/{i:02d}_{name}_n.jpg", (np.clip(p, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, nq, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])
    cv2.imwrite(f"{OUT}/{i:02d}_{name}_h.jpg", (H * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(f"{i:02d}_{name}: mean {np.round(t, 4)} height below 0: {(H <= 0).mean() * 100:.1f}% " + " ".join(f"{os.path.getsize(f'{OUT}/{i:02d}_{name}_{k}.jpg') / 1e6:.1f}MB" for k in "cnh"), flush=True)
# linear mean albedo of the layers as they were matched to the footage on the 22nd of December
MEAN = {7: (.15200, .07450, .08650), 8: (.10322, .10313, .10861), 9: (.09561, .09561, .09849), 10: (.32452, .30641, .27389), 13: (.32864, .30201, .18450), 14: (.11344, .09348, .07853), 15: (.10724, .09619, .08282), 16: (.08029, .09986, .02185), 17: (.02135, .04160, .00704), 18: (.05082, .02605, .00990), 19: (.39948, .38744, .36127), 24: (.11667, .04297, .02057)}

# ---- faces cut from scans ----------------------------------------------------------------------------------------------
class Faces:
    """clean rectangular pieces of a scan. mask: where the scan shows paver faces rather than joints; rects: the scan's own bricks (y, x, height, width), when they are known"""
    def __init__(s, m, mask, w, h, seed, rects=None):
        s.m, s.w, s.h, s.r = m, w, h, np.random.default_rng(seed); s.at = []
        for y, x, a, b in rects or []:
            cw, ch, k = (w, h, 0) if b > a else (h, w, 1); s.at += [(int(y + s.r.uniform(0, max(a - ch, 1))), int(x + s.r.uniform(0, max(b - cw, 1))), k) for _ in range(6)] if a >= ch and b >= cw else []
        for (cw, ch, k) in ((w, h, 0), (h, w, 1)) if not rects else ():
            I = cv2.integral((~mask).astype(np.uint8)); bad = I[ch:, cw:] - I[:-ch, cw:] - I[ch:, :-cw] + I[:-ch, :-cw]; y, x = np.where(bad <= .002 * cw * ch); s.at += [(int(a), int(b), k) for a, b in zip(y, x)] if len(y) < 4000 else [(int(y[i]), int(x[i]), k) for i in s.r.integers(0, len(y), 4000)]
        if not s.at: raise SystemExit("no clean faces in scan")
    def cut(s):
        y, x, k = s.at[s.r.integers(len(s.at))]; cw, ch = (s.w, s.h) if k == 0 else (s.h, s.w); f = lambda q: q[y:y + ch, x:x + cw]; c, h, r = f(s.m.c), f(s.m.h), f(s.m.r)
        if k: c, h, r = (np.rot90(q) for q in (c, h, r))
        if s.r.random() < .5: c, h, r = (q[::-1] for q in (c, h, r))
        if s.r.random() < .5: c, h, r = (q[:, ::-1] for q in (c, h, r))
        return c, h - np.median(h), r
def lay(pavers, T, sdf, pad, faces, tone, joint, base, seed, bevel, chip, chipN, tiltmm, liftmm, jointmm, rot=.35, slip=.7):
    """lay pavers one by one. pavers: (x, y, angle) of the centres in metres; sdf(u, v) in mm, negative inside; faces.cut() gives each its own surface; joint: Mat for the sand; base(rg): colour of one paver"""
    mm = T * 1000 / N; C = joint.c.copy(); H = joint.h - jointmm; R = joint.r.copy(); rg = np.random.default_rng(seed); D = np.full((N, N), 99., F); n1 = chipN[0]; n2 = chipN[1]
    for x, y, a in pavers:
        a += math.radians(rg.normal(0, rot)); cx, cy = (x * 1000 + rg.normal(0, slip)) / mm, (y * 1000 + rg.normal(0, slip)) / mm; x0, y0 = int(cx) - pad, int(cy) - pad; ii = np.arange(y0, y0 + 2 * pad); jj = np.arange(x0, x0 + 2 * pad); Y, X = np.meshgrid(ii, jj, indexing="ij"); dx, dy = (X + .5 - cx) * mm, (Y + .5 - cy) * mm
        u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); ix = np.ix_(ii % N, jj % N); wear = chip * (.4 + 1.2 * rg.random()); d = sdf(u, v) + wear * np.maximum(0, n1[ix] - .5) + .5 * chip * np.maximum(0, n2[ix] - .9) + .25 * n2[ix]
        e = np.minimum(d, 0); c, h, r = faces.cut(); fh, fw = h.shape; U = np.clip(u / mm + fw / 2, 0, fw - 1).astype(F); V = np.clip(v / mm + fh / 2, 0, fh - 1).astype(F); f = lambda q: cv2.remap(np.ascontiguousarray(q).astype(F), U, V, cv2.INTER_LINEAR)
        hh = f(h) - bevel * np.exp(np.minimum(e, 0) / (bevel * 1.1)) + (u * rg.normal(0, tiltmm) + v * rg.normal(0, tiltmm)) / 100 + rg.normal(0, liftmm); cc = f(c) * base(rg); cc = cc * (1 + tone * np.exp(e / 6))[..., None]; w = step(.5 * mm, -.8 * mm, d); hj = H[ix]
        w = w * step(-.6, .6, hh - hj); H[ix] = hj * (1 - w) + hh * w; C[ix] = C[ix] * (1 - w[..., None]) + cc * w[..., None]; R[ix] = R[ix] * (1 - w) + f(r) * w; D[ix] = np.minimum(D[ix], d)
    return Mat(C, H, R), D
def sand(seed, col, mm):
    f = wnoise(512, seed, 2, .8); g = wnoise(64, seed + 1, 4, .7); b = wnoise(7, seed + 2, 3); c = np.array(col, F) * (1 + .22 * f + .16 * g + .1 * b)[..., None]; return Mat(np.clip(c, .01, 1), .7 * f + 1.1 * g + 1.6 * b, .95 + .02 * f)
# ---- paving ------------------------------------------------------------------------------------------------------------
# College Walk's pavers (Pine Hall brick) stand on edge in a herringbone. A sharp photograph of the Broadway gate (Library of Congress vrg 21926), rectified on
# the bond itself, gives length : height = 3.517 +- .01, that is bricks of 57 x 203 mm with joints of 2 to 3 mm; faces flat and even (one brick to the next +-3 %,
# +-3 % in hue). The 4K film of 2021 (sec 190, 384, 392, 1284, 1866 set square on; its bond gives length : height = 3.44) shows how they have worn: corners rounded to about a
# centimetre, arrises wavy, joints dark and uneven, shut in one place and open to 6 to 12 mm in the next, widest where three corners meet.
HB_W, HB_L = .0590, .2065; HB_T = 14 * HB_W * math.sqrt(2)
def herringbone():
    T = HB_T; mm = T * 1000 / N; s2 = math.sqrt(.5); P = []
    for i in range(14):
        for j in range(4):
            for t in (0, 1): a, b = (HB_L / 2 + i * HB_W + j * HB_L, HB_W / 2 - i * HB_W + j * HB_L) if t == 0 else (HB_L + HB_W / 2 + i * HB_W + j * HB_L, HB_L / 2 - i * HB_W + j * HB_L); P.append((((a - b) * s2) % T, ((a + b) * s2) % T, math.pi / 4 + t * math.pi / 2))
    W, L = int(HB_W * 1000 / mm) + 2, int(HB_L * 1000 / mm) + 2; src = scan("acg_paving_stones_026", 7., 60, .9).scaled(2460); u = 2460 / 12; q = 14; B = []      # basket weave of 12 x 12 half bricks
    for k in range(6):
        for m3 in range(4):
            o = 3 * m3 + (k & 1); v = 3 * m3 + (0 if k & 1 else 2); B += [(2 * k * u + q, o * u + q, u - 2 * q, 2 * u - 2 * q), ((2 * k + 1) * u + q, o * u + q, u - 2 * q, 2 * u - 2 * q), (2 * k * u + q, v * u + q, 2 * u - 2 * q, u - 2 * q)]
    fc = Faces(src, None, L, W, 5, B); fc.m.h = (fc.m.h - blurw(fc.m.h, 22)) * .55; fm = fc.m.c.reshape(-1, 3).mean(0); g = lum(fc.m.c)[..., None] / lum(fm); fc.m.c = fm * (1 + .62 * (.18 * (fc.m.c / fm - 1) + .82 * (g - 1))); hw, hl = (HB_W * 1000 - 3.0) / 2, (HB_L * 1000 - 3.6) / 2; ro = np.random.default_rng(77)
    pit = wnoise(500, 45, 2, .8, 2460); fc.m.c = fc.m.c * (1 + .022 * pit - .10 * (pit > 2.5))[..., None]; fc.m.h -= .35 * blurw((pit > 2.5).astype(F), 1.); fc.m.r = .60 + .5 * (fc.m.r - fc.m.r.mean()) + .015 * pit
    def sdf(u, v): r = ro.uniform(5, 11); qx, qy = np.abs(u) - hl + r, np.abs(v) - hw + r; return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r + ro.uniform(-.2, .7)
    def base(rg):
        t = math.exp(rg.normal(0, .027)) * (1 if rg.random() > .03 else .88); h = rg.normal(0, .014); return np.array([1 + h, 1 - .1 * h, 1 - .9 * h], F) * t      # mauve to red
    dirt = sand(31, (.19, .115, .115), mm); dirt.h *= .32; n2 = wnoise(130, 42, 3, .6) + 1.6 * wnoise(26, 43, 2, .6)
    m, D = lay(P, T, sdf, int(HB_L * 1000 / mm * .5) + 14, fc, -.16, dirt, base, 9, 1.6, 1.1, (wnoise(30, 41, 3, .6) - .6, n2 * .7), .2, .22, 4., rot=.42, slip=.8)
    m.r = np.where(D < -1., np.minimum(m.r, .9), np.maximum(m.r, .92)).astype(F); b = wnoise(7, 51, 5, .6); m.c = m.c * (1 + .02 * b)[..., None]; save(7, "herringbone", m, T, 4.5, nk=.8, cav=.10, q=91)
# asphalt block pavers, 203 mm across the flats (rectified frames: 191 to 217, mean 205), two flats facing across the walk
HX_A = .2035; HX_T = 7 * HX_A
def grain(name, relief, even, size=N, con=.24):
    """an asphalt or concrete scan reduced to its grain: grey level with a fixed spread about 1, colour nearly neutral, so that several scans can be let into each other unseen"""
    m = scan(name, relief, even, .95, size); L = np.log(np.maximum(lum(m.c), .02)); L = L - blurw(L, even); L = np.clip(L * (con / L.std()), -3.2 * con, 3.0 * con); g = np.exp(L); hue = m.c / np.maximum(lum(m.c), .02)[..., None]; hue = np.clip(1 + (hue / hue.reshape(-1, 3).mean(0) - 1) * .5, .8, 1.25); m.c = (.36 * g / g.mean())[..., None] * hue; m.r = np.clip(m.r - m.r.mean(), -.15, .15); return m
def hexpaver():
    """pressed asphalt blocks after decades of feet and service cars: faces rubbed down to their pale chips, laid tight; how dark and wide a joint looks is set by the shader"""
    T = HX_T; mm = T * 1000 / N; P = [((k + .5) * T / 8, ((q + .25 + .5 * (k & 1)) * HX_A) % T, 0.) for k in range(8) for q in range(7)]; w = int(HX_A * 1000 / mm * 1.2) + 6
    a, b = grain("acg_asphalt_010", 1.5, 40, 1500, .20), grain("acg_asphalt_015", 1.8, 40, 1100, .18); f1, f2 = Faces(a, np.ones(a.h.shape, bool), w, w, 3), Faces(b, np.ones(b.h.shape, bool), min(w, 540), min(w, 540), 4)
    class Two:
        r = np.random.default_rng(8)
        def cut(s): c, h, r = (f1 if s.r.random() < .7 else f2).cut(); c = c / c.reshape(-1, 3).mean(0); c = c * (1 + .5 * np.clip(lum(c) - 1.20, 0, .8))[..., None]; c = c / c.reshape(-1, 3).mean(0) * .36; return c, h * .55, r * .4 + .66
    R = HX_A * 500 - 2.6
    def sdf(u, v): x, y = np.abs(u), np.abs(v); return np.maximum(np.maximum(y, x * .8660254 + y * .5) - R, np.hypot(x, y) - R * 1.1547 + 3.)      # corners rubbed off by 3 mm
    def base(rg): t = math.exp(rg.normal(0, .020)); return np.array([t, t, t], F) * (1 + rg.normal(0, .004, 3))
    m, D = lay(P, T, sdf, int(HX_A * 1000 / mm * .6) + 14, Two(), .03, sand(33, (.285, .268, .245), mm), base, 10, 3.2, 3.2, (wnoise(26, 43, 4, .65), wnoise(170, 44, 3, .7)), .45, .5, 4.6, rot=.5, slip=1.)
    b = wnoise(8, 52, 5, .6); m.c = m.c * (1 + .02 * b)[..., None]; save(8, "hexpaver", m, T, 10., nk=.8, cav=.13, q=90, rough=.70)
AS_T = 2.6
def asphalt():
    """worn wearing course: fine stone rubbed grey in dark binder, the same everywhere; what a street adds (seams, patches, tar, oil) is drawn by the shader so that it never repeats"""
    a, b, c = grain("acg_asphalt_010", 1.6, 34, con=.15), grain("acg_asphalt_025_a", 1.4, 34, con=.15), tile(grain("acg_asphalt_015", 1.8, 30, 1024, .15), N)
    m = weave([a, b, a, c, b], 5, 12, 1.1, .9); st = np.clip(lum(c.roll(300, 811).c) / .36 - 1.42, 0, 1.) + np.clip(lum(a.roll(911, 170).c) / .36 - 1.75, 0, .8); m.c = m.c * (1 + .20 * st)[..., None]; x = wnoise(9, 61, 5, .6); m.c = m.c * (1 + .022 * x)[..., None]; save(9, "asphalt", m, AS_T, 5., nk=.75, cav=.20, q=88, nq=88, rough=.80)
SW_T = 1.8
def sidewalk():
    """city sidewalk: grey-olive concrete worn down to its sand and to a scatter of dark and tan stones 4 to 12 mm across (compare the pavements of Broadway at 110th Street in the C. J. Vergara photographs); joints, gum and patches are drawn by the shader"""
    a = scan("th_granular_concrete", 1.0, 120, .95, 1920); a = tile(a, N) if a.h.shape[0] == N else Mat(*(cv2.resize(q, (N, N), interpolation=cv2.INTER_CUBIC) for q in (a.c, a.h, a.r))); m = weave([a, a, a], 71, 6, .8, .5); g = lum(m.c)[..., None]; m.c = g + (m.c - g) * .62; m.c = m.c / m.c.reshape(-1, 3).mean(0) * np.array([.60, .583, .548], F)
    f = wnoise(420, 72, 3, .8); b = wnoise(5, 73, 5, .6); m.c = m.c * (1 + .03 * f + .02 * b)[..., None]; m.h = m.h + .06 * f; save(10, "sidewalk", m, SW_T, 3., nk=1., cav=.12, q=88, rough=.82)
def slab():
    """poured slabs of the engineering plaza and the ramps: floated smooth, drawn over once with a soft broom, a faint cloud from the curing; near neutral and pale, no stones showing"""
    T = 2.4; a = scan("acg_concrete_016", .5, 46, .97); L = np.log(np.maximum(lum(a.c), .05)); L = L - blurw(L, 46); L = np.clip(L, -.22, .10); f = wnoise(500, 171, 3, .85); s = wnoise(230, 172, 3, .8); cl = wnoise(6, 173, 5, .55)
    rg = np.random.default_rng(27); k = np.fft.rfft2(rg.standard_normal((N, N)).astype(F)); fy = np.abs(np.fft.fftfreq(N))[:, None] * N; fx = np.fft.rfftfreq(N)[None] * N; k *= np.exp(-(fx / 34.) ** 2) * np.exp(-((fy - 420.) / 260.) ** 2); br = np.fft.irfft2(k, (N, N)).astype(F); br /= br.std(); br *= .6 + .4 * np.clip(wnoise(7, 174, 3), -1, 1)      # broom strokes: long along x, 4 to 9 mm apart
    pit = wnoise(300, 175, 2, .6) > 3.0; pit = blurw(pit.astype(F), .9); g = np.exp(.70 * L + .012 * f + .014 * s + .015 * br + .024 * cl) * (1 - .30 * np.clip(pit * 1.6, 0, 1)); c = np.array([.60, .60, .588], F) * g[..., None]; c[..., 2] *= 1 - .006 * cl; h = .05 * f + .09 * br + .5 * a.h * .5 + .05 * s - .8 * pit; save(29, "slab", Mat(c, h, .74 + .03 * f + .02 * br - .02 * cl), T, 2., mean=(.300, .300, .290), nk=1., cav=.05, q=90, nq=88)
# ---- bark ---------------------------------------------------------------------------------------------------------------
def desat(c, k): g = lum(c)[..., None]; return g + (c - g) * k
def bark_plane():
    """London plane, limbs and upper trunk: cream where a plate has just come off, olive where it did last year, grey-brown where the old plates still hang on. The scan lies on its side; upright its plates run up the trunk
    as in the footage (348 s). The height channel holds the age of each plate instead of a height (too thin to march): gbuffer.frag lets old bark creep over the foot of a trunk plate by plate with it."""
    a = scan("acg_bark_009", 1.6, 620, .45).turn(1); L = lum(lin(np.clip(a.c, 0, 1))); flat = cv2.bilateralFilter(cv2.medianBlur(np.clip(L / L.mean() * .4, 0, 1), 5), 15, .10, 7); flat = cv2.medianBlur(flat, 5); age = 1 - step(.17, .62, flat)      # 0 fresh, 1 old
    ramp = np.array([(.565, .512, .400), (.405, .378, .282), (.250, .229, .173), (.132, .111, .086)], F); t = np.clip(age * 3, 0, 2.999); k = t.astype(int); f = (t - k)[..., None]; c = ramp[k] * (1 - f) + ramp[k + 1] * f; d = np.clip(cv2.GaussianBlur(L, (0, 0), .8) / np.maximum(blurw(L, 14), .02), .5, 1.6)
    c = c * (d ** .8)[..., None] * (1 + .035 * wnoise(7, 131, 4, .6))[..., None]; m = Mat(srgb(c), a.h + 1.5 * age, .74 + .14 * age); save(13, "bark_plane", m, 1.2, 6., mean=c.reshape(-1, 3).mean(0), nk=1., cav=.10, q=91, nq=89); cv2.imwrite(f"{OUT}/13_bark_plane_h.jpg", (age * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
def upright_run(m, k, lean, seed):
    """a bark scan laid k times over the sheet and sheared by lean (tangent, positive when its ridges lean to the right going up), so that they stand upright; the sheet closes again over a band where one run hands over to the next along its ridges"""
    n = N // k; t = tile(m.scaled(n), N); rg = np.random.default_rng(seed); t = t.roll(int(rg.integers(N)), int(rg.integers(N))); band = 420; W = N + band; y = np.arange(W)
    f = lambda q: np.stack([np.roll(q[i % N], int(round(lean * i)), 0) for i in range(W)]); c, h, r = f(t.c), f(t.h), f(t.r); w = np.clip((y[:band] + .5) / band, 0, 1)[:, None]; d = h[:band] - h[N:]; w = step(.38, .62, w + 4 * w * (1 - w) * (.22 * wnoise(24, seed + 7, 3, .6)[:band] + .12 * d / (d.std() + 1e-6))); w3 = w[..., None]
    o = [c[:N].copy(), h[:N].copy(), r[:N].copy()]; o[0][:band] = c[:band] * w3 + c[N:] * (1 - w3); o[1][:band] = h[:band] * w + h[N:] * (1 - w); o[2][:band] = r[:band] * w + r[N:] * (1 - w); return Mat(*o)
def graft(ms, seed, cells=(3, 1), soft=1.2, lead=5.):
    """weave for bark: nothing is turned, and the pieces are long upright strips, handing over where their heights cross"""
    W = []; r = np.random.default_rng(seed)
    for k, m in enumerate(ms): g = np.pad(r.standard_normal((cells[1] * 2, cells[0] * 2)).astype(F), 3, mode="wrap"); g = cv2.resize(g, None, fx=N / cells[0] / 2, fy=N / cells[1] / 2, interpolation=cv2.INTER_CUBIC); y, x = int(3 * N / cells[1] / 2), int(3 * N / cells[0] / 2); W.append(m.h + lead * (g[y:y + N, x:x + N] + .35 * wnoise(9, seed * 7 + k, 3, .6)))
    W = np.stack(W); W = np.exp((W - W.max(0)) / soft); W /= W.sum(0); f = lambda a: sum(w[..., None] * q if q.ndim == 3 else w * q for w, q in zip(W, a)); return Mat(f([m.c for m in ms]), f([m.h for m in ms]), f([m.r for m in ms]))
def mirror(m): return Mat(*(q[:, ::-1].copy() for q in (m.c, m.h, m.r)))
def furrows(across, along, seed):
    """long upright furrows that wander, split and join: 0 in the crack, 1 on the ridge; wraps round"""
    r = np.random.default_rng(seed); g = np.pad(r.standard_normal((along, across)).astype(F), 3, mode="wrap"); g = cv2.resize(g, None, fx=N / across, fy=N / along, interpolation=cv2.INTER_CUBIC); y, x = int(3 * N / along), int(3 * N / across); g = g[y:y + N, x:x + N]; yy, xx = np.mgrid[0:N, 0:N].astype(F); g = np.pad(g, 64, mode="wrap")
    g = cv2.remap(g, xx + 64 + 16 * np.clip(wnoise(7, seed + 1, 3, .5), -3, 3), yy + 64, cv2.INTER_LINEAR); d = np.gradient(np.pad(g, 1, mode="wrap"), axis=1)[1:-1, 1:-1]; d = np.abs(d) / d.std(); return 1 - (1 - step(0, 19, np.abs(g) / (np.maximum(d, .3) * np.abs(np.gradient(g, axis=1)).std()) + 3 * wnoise(60, seed + 2, 2, .5))) * step(.25, .95, d + .25 * wnoise(17, seed + 3, 2, .5))      # by the distance to the crack, so that all are of one width; they peter out where they would turn level
def bark_rough():
    """elm, oak, locust: long upright ridges 3 to 5 cm apart, broken by short cross cracks, as on the elms of College Walk at 38, 46 and 2120 s; brown-grey in the furrows, greyer on the worn ridges"""
    def rd(n, relief, k): a = scan(n, relief, 260, .75); g = lum(a.c); g = g / g.mean(); a.c = np.array([.60, .575, .53], F) * ((g ** .9)[..., None]) * (1 + .08 * (a.c / np.maximum(lum(a.c)[..., None], .02) - 1)); return a
    a = rd("st_tree_bark_011", 16., 2); b = rd("st_bark_012", 13., 2); m = graft([upright_run(a, 2, .185, 1), upright_run(mirror(a), 2, -.185, 2), upright_run(b, 1, -.157, 3), upright_run(mirror(b), 1, .157, 4)], 5); f = furrows(38, 5, 141); m.h = m.h + 7 * (f - 1); m.c = m.c * (.58 + .42 * f)[..., None]; t = step(2., 15., m.h - np.percentile(m.h, 5)); m.c = m.c * (np.array([1.06, .97, .86], F) * (1 - t[..., None]) + np.array([1., .995, .97], F) * t[..., None])
    save(14, "bark_rough", m, 1.2, 22., mean=(.285, .262, .222), nk=.75, cav=.30, q=88, nq=88, rough=.88)
def bark_smooth():
    """cherry, magnolia, hornbeam: tight satin skin, grey, with rows of short level pores, faint rings and here and there a grown-out crack"""
    def rd(n, relief, sat, even): a = scan(n, relief, even, .8); g = lum(a.c); a.c = (g / g.mean())[..., None] * (1 + sat * (a.c / np.maximum(g[..., None], .02) - 1)); a.c = a.c / a.c.reshape(-1, 3).mean(0) * np.array([.52, .485, .445], F); return a
    a = rd("th_sakura_bark", 2.2, .28, 200); b = rd("acg_bark_010", 2.0, .05, 200); b.c = .55 * b.c + .45 * b.c.reshape(-1, 3).mean(0); m = graft([upright_run(a, 2, 0, 11), upright_run(b, 1, 0, 13), upright_run(mirror(b), 1, 0, 14)], 15, (2, 2), .5, 2.)
    rg = np.random.default_rng(151); k = np.zeros((N, N), F); row = wnoise(5, 152, 3, .6)
    for y in np.cumsum(rg.uniform(14, 46, 90)):      # lenticels: corky level dashes, in loose rows
        if y > N - 8: break
        for x in rg.random(rg.integers(8, 34)) * N:
            q = (int(x), int(y + rg.normal(0, 4))); L = int(rg.uniform(4, 15) * (1.2 if row[q[1] % N, q[0] % N] > .3 else .8)); v = float(rg.uniform(.4, 1))
            for ox in (0, N, -N): cv2.ellipse(k, (q[0] + ox, q[1]), (L, int(rg.integers(1, 3))), rg.normal(0, 3), 0, 360, v, -1, cv2.LINE_AA)
    k = cv2.GaussianBlur(k, (0, 0), .9); m.c = m.c * (1 + .30 * k[..., None] * np.array([1.15, 1, .85], F)); m.h = m.h + .5 * k
    save(15, "bark_smooth", m, 1.2, 4., mean=(.170, .155, .136), nk=.9, cav=.12, q=89, nq=89, rough=.66)

# ---- planting -------------------------------------------------------------------------------------------------------------
class Carpet:
    """leaves laid over each other: colour, height (mm), slopes and cover, on a canvas that wraps round (or not)"""
    def __init__(s, n, mm, wrap=True): s.n, s.mm, s.wrap = n, mm, wrap; s.c = np.zeros((n, n, 3), F); s.z = np.full((n, n), -99., F); s.g = np.zeros((n, n, 2), F); s.a = np.zeros((n, n), F)
    def put(s, q, x, y, ang, k, z0, tu, tv, tone):
        """q: sprite (n x n x 7: colour, cover, height, slopes); x, y in pixels; k size; tu, tv: tilt along and across the leaf; tone: factor on the colour"""
        S = q.shape[0]; r = int(S * k * .5 * 1.42) + 2; W = 2 * r; x0, y0 = int(x) - r, int(y) - r; ca, sa = math.cos(ang), math.sin(ang); M = np.array([[ca / k, sa / k, S / 2 - (ca * (x - x0) + sa * (y - y0)) / k], [-sa / k, ca / k, S / 2 - (-sa * (x - x0) + ca * (y - y0)) / k]], F)
        f = cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR; w = cv2.warpAffine(q[..., :4], M, (W, W), flags=f); e = cv2.warpAffine(q[..., 4:], M, (W, W), flags=f); A = w[..., 3]; yy, xx = np.mgrid[0:W, 0:W].astype(F); dx, dy = (xx + x0 - x) * s.mm, (yy + y0 - y) * s.mm; u, v = ca * dx + sa * dy, -sa * dx + ca * dy
        z = e[..., 0] / np.maximum(A, .3) * k + z0 + u * tu + v * tv; gu, gv = e[..., 1] / np.maximum(A, .3) + tu, e[..., 2] / np.maximum(A, .3) + tv; gx, gy = ca * gu - sa * gv, sa * gu + ca * gv
        if s.wrap: I = np.ix_((np.arange(W) + y0) % s.n, (np.arange(W) + x0) % s.n); J = slice(None), slice(None)
        else: a0, a1, b0, b1 = max(0, y0), min(s.n, y0 + W), max(0, x0), min(s.n, x0 + W); I = np.s_[a0:a1, b0:b1]; J = np.s_[a0 - y0:a1 - y0, b0 - x0:b1 - x0]
        A, z = A[J], z[J]; o = A * (z > s.z[I]); o3 = o[..., None]; s.c[I] = s.c[I] * (1 - o3) + (w[..., :3][J] / np.maximum(A, .02)[..., None]) * tone * o3; h = o > .5; s.z[I] = np.where(h, z, s.z[I]); s.g[I] = s.g[I] * (1 - o3) + np.stack([gx[J], gy[J]], -1) * o3; s.a[I] = np.maximum(s.a[I], o)
    def ao(s, reach=(4, 11, 28), k=.55):
        z = np.maximum(s.z, 0); o = np.ones_like(z)
        for r in reach: q = r / s.mm; b = blurw(z, q) if s.wrap else cv2.GaussianBlur(z, (0, 0), q); o *= 1 - np.clip((b - z) / (r * 1.6), 0, 1) * k
        return o
    def normal(s, k=1.): g = np.clip(s.g, -1.6, 1.6) * k; l = 1 / np.sqrt((g * g).sum(-1) + 1); return -g * l[..., None]
def blade(P, x0, y0, ang, L, hw, col, z0, rise, curl, ridge=.5, tip=1.4, base=.25, teeth=0., vein=None):
    """draw one narrow leaf into sprite P, over what is there. hw half width; rise, curl: height along it = rise t - curl t^2; ridge: height of the midrib over the edges"""
    S = P.shape[0]; ca, sa = math.cos(ang), math.sin(ang); xs, ys = sorted((x0, x0 + ca * L)), sorted((y0, y0 + sa * L)); a0, a1, b0, b1 = max(0, int(ys[0] - hw - 2)), min(S, int(ys[1] + hw + 3)), max(0, int(xs[0] - hw - 2)), min(S, int(xs[1] + hw + 3))
    if a1 <= a0 or b1 <= b0: return
    yy, xx = np.mgrid[a0:a1, b0:b1].astype(F); t = ((xx - x0) * ca + (yy - y0) * sa) / L; w = -(xx - x0) * sa + (yy - y0) * ca; tc = np.clip(t, 0, 1); W = hw * np.minimum(1, (tc / base + .02) ** .6) * np.clip((1 - tc) * tip * 1.6, 0, 1) ** .7
    if teeth: W = W * (1 + teeth * (np.abs(((tc * 9) % 1) - .3) - .35) * (tc > .3))
    A = np.clip(W - np.abs(w) + .5, 0, 1) * (t > 0) * (t < 1); r = np.clip(np.abs(w) / np.maximum(W, .5), 0, 1); z = z0 + rise * tc - curl * tc * tc + ridge * (1 - r); c = np.array(col, F) * (1 - .10 * r + .10 * (tc - .5))[..., None]
    if vein: c = c * (1 + vein * np.exp(-(w / max(.8, hw * .10)) ** 2))[..., None]
    q = P[a0:a1, b0:b1]; A3 = A[..., None]; new = np.dstack([c, np.ones_like(z), z, (rise - 2 * curl * tc) / L * 1., -np.sign(w) * ridge / hw]).astype(F); q[...] = q * (1 - A3) + new * A3
def yewshoot(rg, S, mm, len_=46.):
    """a clipped yew shoot: flat needles in two ranks, bright midrib, paler new tips"""
    P = np.zeros((S, S, 7), F); L = len_ / mm; x0, y = S / 2 - L * .62, S / 2; n = int(len_ / 1.75); bend = rg.normal(0, .10); blade(P, x0, y, bend * .5, L * .97, 1.0 / mm, (.30, .25, .14), 0, .5, 0, .6, 3.)
    for k in rg.permutation(n * 2):
        t = (k // 2 + rg.random()) / n; sd = 1 if k & 1 else -1; a = sd * math.radians(rg.normal(62 - 26 * t, 7)) + bend * t; l = rg.normal(20, 2.2) * (1 - .45 * abs(t - .45) ** 1.6 * 2) / mm; g = rg.random(); c = np.array([.225, .285, .125]) * rg.uniform(.78, 1.2) * (1 + .22 * max(0, t - .75) * 4 * np.array([1.25, 1.1, .7])); c = c if g > .02 else np.array([.42, .33, .17]) * rg.uniform(.8, 1.1)
        blade(P, x0 + L * t * .97, y + L * t * bend * .5, a, l, 1.12 / mm, c, .8 + rg.random(), 3.5, 4.5 * rg.random(), .45, 1.9, .10, 0, .22)
    return P
def lobed(rg, S, mm, size, lobes, col, veincol, z=6., fold=.16, brown=0., stem=True):
    """a broad leaf: union of tapering lobes (angle, length, half width, taper), with veins, a fold along each lobe and a curled edge"""
    yy, xx = (np.mgrid[0:S, 0:S].astype(F) - S / 2) * mm / size; xx = xx + .38; A = np.zeros((S, S), F); D = np.full((S, S), -9., F); V = np.zeros((S, S), F); jit = wnoise(9, int(rg.integers(1 << 30)), 3, .6, S) * .018
    for a, l, w, tp in lobes: a = math.radians(a + rg.normal(0, 4)); l *= rg.normal(1, .06); t = (xx * math.cos(a) + yy * math.sin(a)) / l; v = -xx * math.sin(a) + yy * math.cos(a); tc = np.clip(t, 0, 1); d = w * np.minimum(1, (tc / .28 + .05) ** .7) * (1 - tc) ** tp * 1.5 - np.abs(v) - 9 * np.maximum(0, -t) - 9 * np.maximum(0, t - 1) + jit; D = np.maximum(D, d); V = np.maximum(V, np.exp(-(v / (.012 + .010 * (1 - tc))) ** 2) * (t > 0) * (t < .96)); side = np.abs(((t * 6 - np.abs(v) / w * 1.1) % 1) - .5); V = np.maximum(V, .45 * np.exp(-((side - .0) / .07) ** 2) * (np.abs(v) < w) * (t > .08) * (t < .9))
    A = np.clip(D * size / mm + .5, 0, 1); n = wnoise(5, int(rg.integers(1 << 30)), 4, .6, S); e = np.clip(D / .12, 0, 1); h = z * (.45 * np.sqrt(e) + .25 * n * .5 - .10 * V) - z * fold * 6 * np.abs(yy) * .3 - z * (xx - .4) ** 2 * .9; c = np.array(col, F) * (1 + .07 * n)[..., None]; c = c * (1 - V[..., None]) + np.array(veincol, F) * V[..., None]
    if brown: c = c * (1 - brown * np.clip(1 - e + .25 * n, 0, 1))[..., None]
    gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.)); P = np.dstack([c * A[..., None], A, h * A, gx / mm * A, gy / mm * A]).astype(F)
    if stem: Q = np.zeros_like(P); blade(Q, S / 2 - (.38 + .55) * size / mm, S / 2, 0, .62 * size / mm, max(.7, .9 / mm), np.array(veincol) * .9, -2, 3, 0, .5, 9); k = Q[..., 3:4] * (1 - P[..., 3:4]); P = P + Q * k
    return P
IVYL = [(0, 1.0, .25, .75), (52, .74, .21, .75), (-52, .74, .21, .75), (108, .50, .20, .6), (-108, .50, .20, .6)]; OVAL = [(0, 1., .24, .55)]; PLANE = [(0, 1., .33, .62), (46, .88, .29, .66), (-46, .88, .29, .66), (102, .64, .23, .6), (-102, .64, .23, .6)]
def ivyset(rg, mm, S0):
    """small leaved ground ivy, dull green: against the 0.45 m chain posts at 40 to 42 s a leaf is 25 to 35 mm wide"""
    g = lambda: np.array([.262, .318, .178]) * rg.uniform(.88, 1.12) * [rg.uniform(.92, 1.10), 1, rg.uniform(.88, 1.1)]
    return [lobed(rg, S0, mm, rg.uniform(17, 26), IVYL, g(), (.37, .42, .27), 4.) for _ in range(12)] + [lobed(rg, S0, mm, rg.uniform(22, 31), OVAL, g() * [1.05, 1.05, .95], (.36, .41, .25), 4.) for _ in range(4)]
def lawn():
    """December turf: short blades standing in a felt of straw and moss, thin where it is walked on. Mean stays that of the summer layer; the shader turns it olive and straw in winter"""
    T = 1.7; mm = T * 1000 / N; s = scan("ms_ground_037__stylized_15_grass", 7., 110, .95); rg = np.random.default_rng(16); K = Carpet(N, mm); sp = []
    for _ in range(28):
        P = np.zeros((96, 96, 7), F)
        for _ in range(26): t = rg.random(); c = (np.array([.36, .42, .17]) if t < .72 else np.array([.55, .49, .29])) * rg.uniform(.82, 1.15); a = rg.random() * 6.283; r = rg.random() ** .6 * 13 / mm; blade(P, 48 + r * math.cos(a), 48 + r * math.sin(a), a + rg.normal(0, .9), rg.uniform(13, 27) / mm, 1.25 / mm, c, 1., rg.uniform(7, 14), rg.uniform(2, 11), .4, 1.2, .15)
        sp.append(P)
    dens = wnoise(5, 91, 5, .6) * .7 + wnoise(26, 92, 3, .6) * .5; xy = rg.random((5200, 2)) * N
    for x, y in xy:
        d = dens[int(y), int(x)]
        if rg.random() < step(-1.5, .7, d) * .97 + .03: K.put(sp[rg.integers(28)], x, y, rg.random() * 6.283, rg.uniform(.75, 1.2) * (.9 + .08 * min(d, 1.5)), rg.uniform(-1, 3), 0, 0, rg.uniform(.88, 1.1))
    w = K.a * step(-3, 2, K.z - s.h); W = w[..., None]; ao = K.ao((3, 9), .6); c = s.c / s.c.reshape(-1, 3).mean(0) * np.array([.37, .37, .19], F); c = c * (1 - W) * (.72 + .28 * ao)[..., None] + K.c * W * (.45 + .55 * ao)[..., None]; h = np.where(w > .5, K.z, s.h); n = normals(s.h, mm, .7) * (1 - W) + K.normal(.6) * W; save(16, "lawn", Mat(c, h, np.full((N, N), .88, F)), T, 18., cav=.08, q=87, nq=86, n=n)
def rosette(rg, S, mm):
    """pachysandra: a whorl of six to eight spoon-shaped leaves, toothed towards the tip, round a tuft of younger, paler ones"""
    P = np.zeros((S, S, 7), F); g = np.array([.300, .395, .150]) * rg.uniform(.88, 1.12) * [rg.uniform(.92, 1.12), 1, rg.uniform(.85, 1.1)]; c = S / 2
    for ring, (n, l, hw, z0, rise, curl, up) in enumerate(((rg.integers(6, 9), 58, 12.5, 6, 9, 17, .86), (rg.integers(3, 5), 33, 8, 13, 11, 10, 1.10), (2, 17, 4.6, 19, 7, 4, 1.18))):
        a0 = rg.random() * 6.283
        for k in rg.permutation(n): a = a0 + 6.283 * k / n + rg.normal(0, .20); q = rg.uniform(.78, 1.12); blade(P, c + 5 / mm * math.cos(a) * (ring == 0), c + 5 / mm * math.sin(a) * (ring == 0), a, l * q / mm, hw * rg.uniform(.85, 1.1) / mm, g * up * rg.uniform(.86, 1.14) * [1 + .05 * ring, 1, 1 - .04 * ring], z0 + rg.random() * 2, rise * rg.uniform(.6, 1.3), curl * rg.uniform(.6, 1.3), 1.8, 1.62, .66, .24, .16)
    return P
def ivy():
    """ground cover of the beds along College Walk (38 to 78, 1290 to 1300 s): whorls of pachysandra a hand wide, close together, bright on top, dark between, small ivy running through, a few brown leaves"""
    T = 1.5; mm = T * 1000 / N; rg = np.random.default_rng(17); K = Carpet(N, mm); sp = [rosette(rg, 230, mm) for _ in range(16)]; iv = ivyset(rg, mm, 80); d = wnoise(9, 93, 4, .6); gap = np.percentile(d, [.3, 1.5, 5, 12]); br = [(.36, .26, .18), (.27, .20, .15), (.44, .34, .24)]
    dead = [lobed(rg, 128, mm, rg.uniform(30, 52), PLANE if k % 2 else OVAL, np.array(br[k % 3]) * rg.uniform(.9, 1.1), br[1], 7., .6, .3) for k in range(10)]
    for x, y in rg.random((700, 2)) * N: K.put(dead[rg.integers(10)], x, y, rg.random() * 6.283, rg.uniform(.7, 1.1), rg.normal(0, 1), rg.normal(0, .15), rg.normal(0, .15), rg.uniform(.7, 1.0))
    for x, y in rg.random((2600, 2)) * N: K.put(iv[rg.integers(len(iv))], x, y, rg.random() * 6.283, rg.uniform(.8, 1.2), 4 + rg.normal(0, 2), rg.normal(.03, .18), rg.normal(0, .20), rg.uniform(.62, .84))
    for lv in range(4):
        pts = rg.random((2400, 2)) * N; kept = np.zeros((0, 2)); r = (88 - 6 * lv) / mm
        for x, y in pts:
            if len(kept) and (((np.abs(kept - (x, y)) + N / 2) % N - N / 2) ** 2).sum(1).min() < r * r * rg.uniform(.7, 1.1): continue      # each whorl keeps its distance from its neighbours of the same height
            kept = np.vstack([kept, (x, y)])
            if d[int(y), int(x)] > gap[lv]: K.put(sp[rg.integers(16)], x, y, rg.random() * 6.283, rg.uniform(.72, 1.08), 5 + 9 * lv + 5 * d[int(y), int(x)] + rg.normal(0, 3), rg.normal(0, .22), rg.normal(0, .22), rg.uniform(.86, 1.14) * (.66 + .115 * lv))
    s = scan("ms_ground_037__stylized_15_grass", 8., 90, .9); w = K.a[..., None]; ao = K.ao((4, 11, 28), .56); c = s.c * .45 * (1 - w) + K.c * w; save(17, "ivy", Mat(c * (.32 + .68 * ao)[..., None], np.maximum(K.z, 0) + 8, .60 + .28 * (1 - K.a)), T, 46., mean=(.094, .150, .040), cav=.0, q=89, nq=89, n=K.normal(.8))
def crumple(P, rg, mm, bend=5., hump=3., torn=.10):
    """what makes a drawn leaf a dead one: its outline pulled out of shape by bend mm, bumps of hump mm, a share torn away, blotches"""
    S = P.shape[0]; q = lambda c, o=3: wnoise(c, int(rg.integers(1 << 30)), o, .55, S); yy, xx = np.mgrid[0:S, 0:S].astype(F); k = max(2, int(S * mm / 45)); P = cv2.remap(P[..., :4], xx + q(k) * bend / mm, yy + q(k) * bend / mm, cv2.INTER_LINEAR); e = cv2.remap(P[..., 3], xx, yy, cv2.INTER_LINEAR)
    t = q(k * 2); A = e * np.clip((np.percentile(t, 100 - 100 * torn) - t) * 9 + .5, 0, 1); f = (A / np.maximum(e, 1e-3))[..., None]; h = q(k * 2) * hump + q(k * 5, 2) * hump * .35; g = cv2.GaussianBlur(A, (0, 0), 7 / mm); h = h + 9 * (1 - g); gy, gx = np.gradient(cv2.GaussianBlur(h, (0, 0), 1.2)); tone = 1 + .13 * q(k * 3)
    return np.dstack([P[..., :3] * f * tone[..., None], A, h * A, gx / mm * A, gy / mm * A]).astype(F)      # the rim curls up
def curl(rg, S, mm, col):
    """a dead leaf that has rolled itself up lengthwise: dark in the hollow, pale along the back"""
    P = np.zeros((S, S, 7), F); L = rg.uniform(38, 82) / mm; hw = rg.uniform(6, 13) / mm; c = np.array(col, F); blade(P, S / 2 - L / 2, S / 2, 0, L, hw, c * .66, 2, 3, 3, -5., 3., .2); blade(P, S / 2 - L / 2, S / 2 + hw * .5, 0, L * rg.uniform(.75, 1.), hw * .55, c * 1.12, 6, 6, 6, 5., 3., .25, 0, -.10); return crumple(P, rg, mm, 7., 2., .06)
def litter():
    """the cover of the plane beds in the film (282 to 290, 348 to 362 s, at 4K): whole dead plane leaves of 9 to 13 cm, buff, salmon and here and there red-brown, over many smaller rolled-up ones and grey-brown soil"""
    T = 2.; mm = T * 1000 / N; s = scan("th_wood_chips", 14., 90, .9); s.c = desat(s.c, .30) * .80; rg = np.random.default_rng(18); K = Carpet(N, mm); d = wnoise(6, 71, 4, .6); pal = [(.61, .48, .39), (.60, .45, .37), (.64, .53, .43), (.57, .43, .35), (.53, .44, .38), (.52, .33, .26), (.48, .37, .31)]
    col = lambda: np.array(pal[rg.choice(7, p=[.2, .2, .17, .15, .1, .08, .1])]) * rg.uniform(.85, 1.12); one = lambda n, a, b, shape, z, bend=11.: crumple((lambda c: lobed(rg, n, mm, rg.uniform(a, b), shape, c, c * 1.18, z, 1., .3))(col()), rg, mm, bend, 4., rg.uniform(.0, .10)); sp = [one(288, 84, 128, PLANE, 30.) for _ in range(20)] + [one(192, 52, 84, PLANE, 18.) for _ in range(12)] + [one(160, 40, 70, OVAL, 14.) for _ in range(4)] + [curl(rg, 160, mm, col()) for _ in range(22)]
    small = [one(80, 18, 34, OVAL, 7., 5.) for _ in range(10)]
    for lv in range(6):
        for x, y in rg.random((400, 2)) * N:
            if rg.random() < .70 + .30 * d[int(y), int(x)]: K.put(sp[rg.integers(len(sp))], x, y, rg.random() * 6.283, rg.uniform(.78, 1.10), 3 + 5 * lv + rg.normal(0, 5), rg.normal(0, .36), rg.normal(0, .36), rg.uniform(.78, 1.14))
        for x, y in rg.random((420, 2)) * N: K.put(small[rg.integers(10)], x, y, rg.random() * 6.283, rg.uniform(.7, 1.2), 4 * lv + rg.normal(0, 3), rg.normal(0, .3), rg.normal(0, .3), rg.uniform(.55, 1.1))
    w = K.a * step(-1, 1.5, K.z - s.h * .5 + 2); W = w[..., None]; ao = K.ao((5, 14, 26), .30); n = normals(s.h, mm, .7) * (1 - W) + K.normal(.62) * W; print("litter cover", round(float(w.mean()), 2)); save(18, "litter", Mat((s.c * 2.4 * (1 - W) + K.c * W) * (.40 + .60 * ao)[..., None], np.where(w > .5, np.percentile(K.z, 99) * (np.clip(K.z / np.percentile(K.z, 99), 0, 1.2) ** .6) * .42, s.h * .3), np.full((N, N), .9, F)), T, 26., mean=(.045, .0298, .0200), cav=0., q=88, nq=88, n=n)
def mulch():
    """shredded bark round the trees and in the shrub beds, weathered to a dark red-brown (46, 78, 1300 s): chips and fibres of 1 to 5 cm, matted"""
    def rd(q): s = scan("th_wood_chips", 9., 140, .9); g = lum(s.c); h = s.c / np.maximum(g[..., None], .02); s.c = np.array([.42, .30, .25], F) * (np.clip(g / g.mean(), .1, 2.1) ** .85)[..., None] * (1 + .45 * (h / h.reshape(-1, 3).mean(0) - 1)); return s.turn(q)
    a = rd(0); m = weave([a, rd(1).roll(500, 900), a.turn(2).roll(1300, 300), rd(3).roll(100, 1500)], 27, 6, 6., 1.); save(27, "mulch", m, 1.0, 14., mean=(.060, .038, .030), nk=.8, cav=.35, q=88, nq=88, rough=.93)
def hedge():
    """clipped yew seen square on: shoots pointing up and outwards, cut to one face, dark gaps between"""
    T = .9; mm = T * 1000 / N; rg = np.random.default_rng(26); K = Carpet(N, mm); sp = [yewshoot(rg, 150, mm) for _ in range(16)]; d = wnoise(9, 94, 4, .6)
    for lv in range(4):
        for x, y in rg.random((620, 2)) * N: K.put(sp[rg.integers(16)], x, y, math.pi / 2 + rg.normal(0, .75) + (math.pi if rg.random() < .12 else 0), rg.uniform(.75, 1.15), 6 + 9 * lv + 6 * d[int(y), int(x)] + rg.normal(0, 3), rg.uniform(.0, .5), rg.normal(0, .25), rg.uniform(.82, 1.18) * (.66 + .115 * lv))
    w = K.a[..., None]; ao = K.ao((4, 11, 28), .66); c = np.array([.10, .085, .055], F) * (1 - w) + K.c * w; save(26, "hedge", Mat(c * (.18 + .82 * ao)[..., None], np.maximum(K.z, 0), .62 + .2 * (1 - K.a)), T, 42., mean=(.034, .039, .0165), cav=0., q=89, nq=88, n=K.normal(.7))
def sheet(i, name, sprites, mm, S, count, spread, seed, mean, droop=0., size=(.8, 1.1), margin=.155):
    """alpha card 1024 px square: shoots fanned out from the bottom edge to a rounded outline"""
    rg = np.random.default_rng(seed); K = Carpet(S, mm, False)
    for k in range(count):
        r = math.sqrt(rg.random()) * spread; a = rg.normal(0, .62); x, y = S / 2 + math.sin(a) * r * S * .92, S * .94 - math.cos(a) * r * S * .86; m = margin * S
        while margin != .155 and not (m < x < S - m and m < y < S - m and ((x / S - .5) / .44) ** 4 + ((y / S - .5) / .44) ** 4 < 1): x, y = rg.random(2) * S      # spread evenly, not fanned
        K.put(sprites[rg.integers(len(sprites))], np.clip(x, m, S - m), np.clip(y, m, S - m), a - math.pi / 2 + rg.normal(0, .45 + droop), rg.uniform(*size), rg.uniform(0, 26), rg.normal(0, .3), rg.normal(0, .3), rg.uniform(.82, 1.16))
    c = K.c * (.30 + .70 * K.ao((3, 9), .6))[..., None]; a = K.a; ab = (a > .4).astype(F); cb = c / np.maximum(a, .4)[..., None] * ab[..., None]; c = np.where(ab[..., None] > 0, cb, 0)
    L = lin(np.clip(cb, 0, 1)); cb = srgb(L * (np.array(mean, F) / L[ab > .5].mean(0))) * ab[..., None]; c = cb.copy()      # to the colour measured in the footage
    for q in (2, 6, 20, 60): k = cv2.GaussianBlur(cb, (0, 0), q); g = cv2.GaussianBlur(ab, (0, 0), q); c = np.where((ab < .5)[..., None] & (g[..., None] > .003), k / np.maximum(g, 1e-4)[..., None], c)
    cv2.imwrite(f"{OUT}/leaf{i}_{name}.png", (np.clip(np.dstack([c[..., ::-1], a]), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9]); L = lin(np.clip(c, 0, 1))[a > .5]; print(f"leaf{i}_{name}: cover {(a > .5).mean():.2f} mean {L.mean(0).round(4)} {os.path.getsize(f'{OUT}/leaf{i}_{name}.png') / 1e6:.1f}MB", flush=True)
def cards():
    rg = np.random.default_rng(6); mm = 210 / 1024; sheet(6, "yew", [yewshoot(rg, 320, mm, 54.) for _ in range(9)], mm, 1024, 46, .92, 61, (.092, .103, .049)); mm = 95 / 1024; sheet(7, "ivy", ivyset(rg, mm, 460), mm, 1024, 15, 1.6, 62, (.128, .190, .067), .6, margin=.16)
def gravel():
    a = scan("th_gravel_stones", 12., 120, .9); b = a.turn(1).roll(700, 411); a.c = desat(a.c, .5); b.c = desat(b.c, .5); m = weave([a, b, a], 6, 4, 6., 1.); save(19, "gravel", m, 1.1, 14., nk=.55, cav=.35, q=88, nq=88)
def grainnoise(cx, cy, seed, octaves=1, gain=.5):
    """tileable noise with cx cells across the grain and cy along it (the grain runs up the picture), deviation 1"""
    r = np.random.default_rng(seed); out = np.zeros((N, N), F); a = 1
    for o in range(octaves):
        x, y = min(cx * 2 ** o, N), min(cy * 2 ** o, N); g = np.pad(r.standard_normal((y, x)).astype(F), 3, mode="wrap"); sx, sy = N / x, N / y; b = cv2.resize(g, (int(round((x + 6) * sx)), int(round((y + 6) * sy))), interpolation=cv2.INTER_CUBIC); out += a * b[int(round(3 * sy)):, int(round(3 * sx)):][:N, :N]; a *= gain
    out -= out.mean(); return out / (out.std() + 1e-6)
def wood():
    """stained and varnished oak, plain sawn: growth rings cut at a slant draw long arches, their porous spring wood takes more of the stain; the fibre comes from a scan"""
    a = scan("acg_wood_053", 1.5, 60, .8); rings = 150 * np.arange(N, dtype=F)[None] / N + 10.5 * grainnoise(5, 1, 3) + 2.6 * grainnoise(9, 3, 4) + .35 * grainnoise(40, 12, 5); f = rings - np.floor(rings); rid = np.floor(rings).astype(int) % 150; wide = np.clip(1 / np.maximum(np.hypot(*np.gradient(rings)), .02) / 26, 0, 1)
    v = np.random.default_rng(8).standard_normal(150)[rid].astype(F); early = (1 - step(.22, .50, f)) * step(0, .05, f); fib = grainnoise(1024, 26, 11, 2, .7); fine = grainnoise(700, 90, 12)
    pore = step(1.05, 1.9, grainnoise(1700, 200, 13) + .9 * early * (1.1 + .2 * v) + .3 * fib) * (.25 + .75 * early); ray = step(2.1, 2.9, grainnoise(420, 60, 14)) * (1 - early) * .6; tone = grainnoise(4, 2, 15, 3); scr = step(2.6, 3.2, grainnoise(90, 900, 16)) * step(.4, 1.2, wnoise(3, 17))
    L = 1 + .055 * tone + .045 * v * wide - .15 * early * (.5 + .5 * wide) + .055 * fib + .035 * fine - .34 * pore + .10 * ray + .10 * scr + .45 * (lum(a.c) / lum(a.c).mean() - 1)
    c = cv2.GaussianBlur(a.c / np.maximum(lum(a.c), .02)[..., None], (0, 0), 9) * lum(a.c).mean() * np.clip(L, .25, 1.6)[..., None] * np.stack([1 + .03 * tone, np.ones((N, N), F), 1 - .05 * tone], -1); h = -.16 * pore + .02 * fib - .03 * early + .05 * (a.h - a.h.mean()); save(24, "wood", Mat(c, h, np.clip(.46 + .16 * pore + .05 * fib - .04 * tone + .08 * scr, .3, .9) + .04), 1.6, 2., nk=3., cav=0)      # normals three times too steep: the row in world.cpp takes that back, eight bits are too few for so smooth a surface
LAYERS = [herringbone, hexpaver, asphalt, sidewalk, slab, bark_plane, bark_rough, bark_smooth, lawn, ivy, litter, gravel, wood, hedge, mulch, cards]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); sel = set(sys.argv[3:])
    for f in LAYERS:
        if not sel or f.__name__ in sel: f()
