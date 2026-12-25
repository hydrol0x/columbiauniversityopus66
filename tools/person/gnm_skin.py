#!/usr/bin/env python3
"""Skin, eyes and fine hair of the heads of gnm.py: pictures worked out from the shape alone, no photograph in them.
usage: gnm_skin.py gnm_head.npz assets/person/face [SIZE]
Everything is painted by places on the model itself (its corners and their groups), not on one face, so the same strokes fit any face made from it.
Colour: how much melanin and how much blood lie in each place, turned into what is thrown back (Beer and Lambert), as in Jimenez and others 2010, A Practical Appearance Model for Dynamic Facial Color. Heights in millimetres become the normals.
skin_NAME_c/h: colour, and how much light goes under the skin there; skin_n: normal x, y, roughness; fine_*: eye (light of the iris, its inner colour, veins), hairs of lashes and brows, pores (normal x, y, depth)"""
import os, sys, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gnm import *
def hash3(i, seed):
    h = (i[..., 0] * 374761393 + i[..., 1] * 668265263 + i[..., 2] * 2147483647 + seed * 1274126177).astype(np.int64) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff).astype(np.float32) / 0xffffff
def noise(p, mm, seed=0):
    """-1..1, features of about so many millimetres; p in metres"""
    q = (p * (1000. / mm)).astype(np.float32) + 100; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * f * (f * (f * 6 - 15) + 10); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + hash3(i + [a, b, c], seed) * np.where(a, f[..., 0], 1 - f[..., 0]) * np.where(b, f[..., 1], 1 - f[..., 1]) * np.where(c, f[..., 2], 1 - f[..., 2])
    return out * 2 - 1
def fbm(p, mm, seed=0, n=3, gain=.5): return sum(noise(p, mm / 2 ** k, seed + k * 7) * gain ** k for k in range(n)) / sum(gain ** k for k in range(n))
def cells(p, mm, seed=0):
    """way to the nearest of points strewn one to a box, in boxes, and a number of that point's own"""
    q = (p * (1000. / mm)).astype(np.float32) + 100; i = np.floor(q).astype(np.int64); best = np.full(q.shape[:-1], 9., np.float32); own = np.zeros_like(best)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                j = i + [a, b, c]; o = np.stack([hash3(j, seed + k) for k in range(3)], -1); d = ((j + o - q) ** 2).sum(-1); m = d < best; best = np.where(m, d, best); own = np.where(m, hash3(j, seed + 9), own)
    return np.sqrt(best), own
def gauss(x, s): return np.exp(-(x / s) ** 2)
class Sheet:
    """every pixel of the picture: where it lies on the model"""
    def __init__(s, g, V, size):
        s.g, s.size = g, size; m = g.on('skin'); s.T, U = g.T[m], warp(g.U)[m]; s.tri = np.full((size, size), -1, np.int32); s.w = np.zeros((size, size, 3), np.float32); X = np.stack([U[..., 0] * size - .5, U[..., 1] * size - .5], -1); s.X = X      # row = v: the engine's pictures begin with v = 0
        for t, p in enumerate(X):
            x0, y0 = np.maximum(np.floor(p.min(0) - .6).astype(int), 0); x1, y1 = np.minimum(np.ceil(p.max(0) + .6).astype(int), size - 1); gx = np.arange(x0, x1 + 1)[None]; gy = np.arange(y0, y1 + 1)[:, None]; A = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
            if abs(A) < 1e-9: continue
            w1 = ((gx - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (gy - p[0, 1])) / A; w2 = ((p[1, 0] - p[0, 0]) * (gy - p[0, 1]) - (gx - p[0, 0]) * (p[1, 1] - p[0, 1])) / A; w = np.stack([1 - w1 - w2, w1, w2], -1); e = w.min(-1); old = s.tri[y0:y1 + 1, x0:x1 + 1]; on = (e >= -1e-4) | ((e > -.6) & (old < 0) & (np.abs(e) * np.sqrt(abs(A)) < 1.))
            s.tri[y0:y1 + 1, x0:x1 + 1][on] = t; s.w[y0:y1 + 1, x0:x1 + 1][on] = w[on]
        s.on = s.tri >= 0; s.t = s.T[s.tri[s.on]]; s.b = s.w[s.on]; s.V = V
    def at(s, x): return np.einsum('nk,nk...->n...', s.b, np.asarray(x, np.float32)[s.t])
    def picture(s, x):
        """back into the picture, its edges drawn out over what is empty"""
        x = np.asarray(x, np.float32); im = np.zeros((s.size, s.size) + x.shape[1:], np.float32); im[s.on] = x; a = im; w = s.on.astype(np.float32)
        for k in range(9):
            r = 2 ** k * 2 + 1; aa, ww = cv2.blur(a, (r, r)), cv2.blur(w, (r, r)); new = (w <= 0) & (ww > 1e-6); f = aa / (np.maximum(ww, 1e-6)[..., None] if im.ndim == 3 else np.maximum(ww, 1e-6)); a[new] = f[new]; w = np.where(new, 1, w).astype(np.float32)
        return a
    def spot(s, tri, sh):
        """pixel of a place given by corners of the model and shares"""
        if not hasattr(s, 'uv'): s.uv = np.zeros((len(s.g.V), 2)); s.uv[s.T.ravel()] = s.X.reshape(-1, 2)
        return np.einsum('ni,nij->nj', sh, s.uv[tri])
def fields(g, names, turns=3): return {n: spread(g, g.G[n][:, None].astype(float), np.ones(len(g.V)), turns)[:, 0] for n in names}
def hairs(sheet, roots, dirs, lengths, width, bend, up=4):
    """single hairs drawn into the picture: roots and ways on the model's front (x, y), lengths in metres. -> how much of each pixel they cover"""
    g = sheet.g; n = len(roots); steps = 6; P = [roots]; d = dirs.copy()
    for k in range(steps): an = bend / steps; c, s_ = np.cos(an)[:, None], np.sin(an)[:, None]; d = np.concatenate([d[:, :1] * c - d[:, 1:] * s_, d[:, :1] * s_ + d[:, 1:] * c], 1); P.append(P[-1] + d * (lengths / steps)[:, None])
    q = np.stack(P, 1); side = 1 if roots[:, 0].mean() > 0 else -1; tri, sh = onskin(g, g.V, q.reshape(-1, 2), side); ok = sh.min(1).reshape(n, -1).min(1) > -.02; px = sheet.spot(tri, sh).reshape(n, steps + 1, 2); lo = np.floor(px[ok].min((0, 1)) - 4).astype(int); hi = np.ceil(px[ok].max((0, 1)) + 4).astype(int); im = np.zeros(((hi[1] - lo[1]) * up, (hi[0] - lo[0]) * up), np.uint8)
    for l, w in zip(px[ok], width[ok]):
        z = ((l - lo + .5) * up * 16).astype(np.int32)
        for k in range(steps): cv2.line(im, tuple(z[k].tolist()), tuple(z[k + 1].tolist()), 255, max(1, int(round(w * (1 - .55 * k / steps)))), cv2.LINE_AA, 4)
    a = cv2.resize(im.astype(np.float32) / 255, (int(hi[0] - lo[0]), int(hi[1] - lo[1])), interpolation=cv2.INTER_AREA); out = np.zeros((sheet.size,) * 2, np.float32); out[lo[1]:hi[1], lo[0]:hi[0]] = a; return out
def hairline(p):
    """how far inside the hair a place is, metres; by the height at which it begins on every side of the head"""
    ph = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 2] - .02)); y = np.interp(ph, [0, 15, 32, 46, 56, 64, 72, 80, 92, 104, 118, 135, 155, 180], [.3780, .3785, .3800, .3730, .3560, .3400, .2960, .2870, .3130, .2960, .2560, .2260, .2110, .2080]); return p[:, 1] - y
def skin(g, S, seed=1):
    """melanin and blood, height (mm), roughness and what covers it, for every pixel; the same for all tones"""
    p = S.at(g.V); x, y, z = p.T; ax = np.abs(x); F = {k: S.at(v) for k, v in fields(g, ['upper_lip', 'lower_lip', 'mouth_sock']).items()}; F1 = {k: S.at(v) for k, v in fields(g, ['ears'], 14).items()}
    E = g.V[np.unique(g.T[g.on('skin_exterior')])]; at = lambda a, b: E[np.argmin((E[:, 0] - a) ** 2 + (E[:, 1] - b) ** 2 - .02 * E[:, 2])]; W = lambda a, r: gauss(np.sqrt((ax - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2), r)
    up, lo, ca, cb = margins(g, 1); edge = np.concatenate([(lambda l: np.stack([np.interp(np.linspace(0, len(l) - 1, 400), np.arange(len(l)), l[:, k]) for k in range(3)], 1))(g.V[np.r_[ca, i, cb]]) for i in (up, lo)]); from scipy.spatial import cKDTree; ap = np.stack([ax, y, z], 1); near = ap[:, 1] > .27; dl = np.full(len(p), .05); dl[near] = np.minimum(cKDTree(edge).query(ap[near])[0], .05); above = y > np.interp(ax, g.V[lo, 0], (g.V[lo, 1] + np.interp(g.V[lo, 0], g.V[up, 0], g.V[up, 1])) / 2)
    lids = gauss(dl, .0075); under = gauss(dl - .006, .007) * ~above * smooth(.012, .02, ax); tip = W(at(0, .268), .013); wing = W(at(.015, .264), .010); cheek = W(at(.046, .262), .021); cheek2 = W(at(.034, .250), .016); chin = W(at(0, .196), .014); fore = np.clip(W(at(0, .352), .040) + W(at(.035, .348), .03), 0, 1.2); glab = W(at(0, .318), .012)
    n30, n12, n5, n2, n1, n05 = (fbm(p, s, seed + k * 31, 2) for k, s in enumerate((30, 12, 5, 2.2, 1.0, .45)))
    lipm = np.clip(F['upper_lip'] + F['lower_lip'] + F['mouth_sock'], 0, 1); lip = smooth(.22, .80, lipm + .16 * n1 + .10 * n2 + .08 * n05); low = F['lower_lip'] > F['upper_lip']
    ear = F1['ears']; neck = 1 - smooth(.165, .205, y + .25 * (z - .06)); hair = hairline(p) + .0025 * n5 + .0015 * n1; scalp = smooth(-.007, .024, hair + .004 * n5 + .003 * n1) * (1 - smooth(.25, .6, ear))
    beard = smooth(.262, .245, y) * smooth(.150, .185, y) * smooth(.010, .040, z + .012); beard *= 1 - gauss(np.hypot(ax - .040, y - .250), .015) * .9; tache = smooth(.0265, .0225, ax) * smooth(.253, .249, y) * smooth(.2385, .241, y); beard = np.maximum(beard * smooth(.2385, .228, y - .10 * smooth(.028, .04, ax)), tache); side_ = smooth(.052, .062, ax) * smooth(.295, .28, y) * smooth(.030, .040, z) * (1 - smooth(.075, .09, z)); beard = np.clip(np.maximum(beard, side_ * .9), 0, 1) * (1 - smooth(.2, .6, ear)) * (1 - lip)
    # blood
    vein = lambda mm, sd: gauss(noise(p + .002 * np.stack([noise(p, 6, sd + 1), noise(p, 6, sd + 2), noise(p, 6, sd + 3)], 1), mm, sd), .10)
    H = .27 * (1 + .24 * n30 + .24 * n12 + .16 * n5 + .15 * n2 + .12 * n1) + .20 * tip + .26 * wing + .13 * cheek * (1 + .5 * n5 + .4 * n12) + .08 * cheek2 + .08 * chin + .30 * ear + .06 * glab + .12 * lids - .07 * fore - .05 * neck; H += .10 * vein(3.2, 90) * np.clip(wing + .7 * cheek + .5 * tip, 0, 1) * smooth(-.3, .5, n12); H += lip * np.where(low, .37, .33) * (1 + .10 * n2) * (1 - .15 * gauss(y - .2335, .0012)); H += F['mouth_sock'] * .5; H += .35 * gauss(dl, .0011) * smooth(.018, .022, ax)
    # melanin
    M = 1 + .06 * n30 + .05 * n12 + .04 * n5 + .05 * n2 + .07 * n1 + .06 * n05 + .10 * lids * above + .13 * under - .06 * neck * smooth(.0, .04, z) + .05 * fore + .06 * smooth(.02, -.03, z); d, own = cells(p, 2.6, seed + 50); M += .22 * smooth(.30, .12, d) * (own > .90) * smooth(-.2, .6, n30) * np.clip(cheek + cheek2 + tip + .6 * fore, 0, 1)      # a few pale freckles
    r = np.random.default_rng(seed + 5); sp = [(.0365, .2465, 1.0), (-.052, .268, .75), (-.021, .2085, .8), (.0245, .344, .6), (-.0475, .338, .65), (.052, .223, .9), (-.036, .160, 1.1), (.030, .150, .8)]; mole = np.zeros(len(p)); bump = np.zeros(len(p))
    for a, b, s_ in sp: c = at(a, b); q = np.sqrt(((p - c) ** 2).sum(1)) * 1000 / s_ * (1 + .12 * noise(p, 1., 70)); mole += smooth(1.15, .75, q) * r.uniform(.5, 1); bump += .10 * np.clip(1 - q * q, 0, 1) * (s_ > .85)
    M += 1.9 * np.clip(mole, 0, 1); blue = .10 * under * (1 + .5 * n5) + .055 * vein(9, 120) * (gauss(np.hypot(ax - .060, y - .325), .018) + .7 * neck * smooth(.02, .05, z) + .35 * lids * above) + .07 * beard * (1 + .3 * n5)
    # heights, millimetres
    c1, o1 = cells(p, .95, 5); coarse = np.clip(tip + wing + .9 * cheek2 + .6 * cheek + .5 * chin + .5 * fore + .5 * glab, 0, 1); h = .045 * fbm(p, 5, 11, 2) + .042 * n2 * (1 - .4 * lids) + .020 * n1; h -= .046 * coarse * smooth(.42, .08, c1) * (.5 + o1)
    stripe = lambda f, sd: 1 - np.abs(noise(np.stack([x * f, y * .16 + .004 * np.sin(x * 300), z * .1], 1), 1.0, sd)) * 2.2; crease = np.clip(stripe(1., 41), 0, 1) ** 2 * .75 + np.clip(stripe(1.8, 47), 0, 1) ** 2 * .35; h -= lip * .105 * crease * (1 - .5 * gauss(y - .2335, .001)); h += .05 * lipm * (1 - lipm) * 4 * (1 - F['mouth_sock'])
    can = g.V[cb]; dx, dy = ax - can[0], y - can[1]; rr = np.hypot(dx, dy); th = np.arctan2(dy, dx); crow = gauss(rr - .014, .009) * smooth(1.05, .5, np.abs(th)) * (dx > 0); h -= .028 * crow * np.clip(np.cos(th * 13 + .8 * n12 + np.sin(rr * 500)), 0, 1) ** 4
    par = gauss(dl - .0052, .0045) * ~above; h -= .022 * par * np.clip(np.cos(dl * 4200 + ax * 260 + 1.3 * n5), 0, 1) ** 3 + .015 * lids * (np.abs(noise(p * [1, 1.6, 1], 1.1, 61)) < .16)
    for k, (yy, am) in enumerate(((.336, .020), (.3475, .030), (.360, .022))): h -= am * gauss(y - yy - .0018 * np.sin(x * 70 + k * 2) - .0011 * noise(p, 9, 80 + k) - .10 * x * x / .05, .0007) * smooth(.045, .02, ax) * (.5 + .5 * smooth(-.4, .3, noise(p, 14, 84 + k)))
    for k, (yy, am) in enumerate(((.170, .16), (.146, .13), (.158, .05))): h -= am * gauss(y - yy - .20 * (ax ** 2) / .06 - .0016 * noise(p, 14, 90 + k), .0009) * smooth(.0, .035, z) * (.55 + .45 * smooth(-.5, .4, noise(p, 18, 94 + k)))
    lattice = np.minimum(np.abs(noise(p * [1.4, .8, 1], 1.3, 101)), np.abs(noise(p * [.7, 1.5, 1.1], 1.3, 102))); h -= .016 * neck * (lattice < .09) + .008 * (1 - neck) * (lattice < .07); h += bump
    # gloss
    R = .47 + .035 * n2 + .03 * n5 - .055 * np.clip(fore, 0, 1) - .10 * tip - .06 * wing - .04 * chin - .05 * glab + .03 * cheek - .06 * lids * above + .05 * neck - .02 * ear; R = R * (1 - lip) + lip * (.36 + .05 * n1 + .10 * crease); R = np.where(F['mouth_sock'] > .5, .18, R); wet = gauss(dl, .0007) * ~above; R = R * (1 - wet) + .16 * wet; R += .03 * coarse * smooth(.42, .1, c1)
    return dict(p=p, M=M, H=H, blue=blue, h=h, R=np.clip(R, .1, .9), scalp=scalp, beard=beard, lip=lip, low=low, margin=gauss(dl, .0008) * above)
SIGMA = dict(mel=np.array([1, 1.58, 2.70]), more=np.array([1, 1.15, 1.30]), blood=np.array([.12, 1, .75]), blue=np.array([1.0, .62, .30])); BACK = np.array([.72, .70, .68])
TONES = dict(light=dict(mel=.375, more=0, blood=1., hair=(.030, .021, .016), brow=(.060, .038, .025)), dark=dict(mel=.45, more=1.28, blood=.75, hair=(.012, .010, .009), brow=(.014, .012, .011)))
def colour(K, t):
    lips = K['lip'][:, None] * (np.where(K['low'], -.20, -.04)[:, None]) * t['more']; m = K['M'][:, None]; D = m * t['mel'] * SIGMA['mel'] + (1 + (m - 1) * .5) * t['more'] * SIGMA['more'] + lips * SIGMA['more'] + K['H'][:, None] * t['blood'] * SIGMA['blood'] + K['blue'][:, None] * SIGMA['blue']; return BACK * np.exp(-D)
def normals_of(S, V, h):
    """slopes of the height over the true surface, against the tangents gnm.py gives every corner"""
    P = S.picture(S.at(V) * 1000); hh = S.picture(h); du = lambda a: cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3, scale=.125); dv = lambda a: cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3, scale=.125); Pu, Pv = cv2.blur(du(P), (5, 5)), cv2.blur(dv(P), (5, 5)); hu, hv = du(hh), dv(hh); lu = np.linalg.norm(Pu, axis=2); T = Pu / np.maximum(lu, 1e-6)[..., None]; k = (Pv * T).sum(2); B = Pv - T * k[..., None]; lb = np.linalg.norm(B, axis=2); gx = hu / np.maximum(lu, 1e-3); gy = (hv - gx * k) / np.maximum(lb, 1e-3); s = 1 / np.sqrt(1 + gx * gx + gy * gy); edge = cv2.erode(S.on.astype(np.uint8), np.ones((5, 5))) > 0; return np.where(edge, -gx * s, 0), np.where(edge, -gy * s, 0)
def follicles(p, mm, seed, size): d, own = cells(p, mm, seed); return smooth(size * 1.25, size * .6, d) * (.45 + .55 * own)
def write(path, im, q=93): ok, b = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); open(path + '.new', 'wb').write(b.tobytes()); os.replace(path + '.new', path); print(os.path.basename(path), len(b) // 1024, 'KB')
b8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def brow_hairs(g, S, r):
    cov = np.zeros((S.size,) * 2, np.float32); k0 = S.size / 2048
    for side in (1, -1):
        for n, wide, ln, lo, hi in ((520, (.8, 1.4), .0066, -1., 1.), (130, (.6, 1.), .0040, -1.7, 1.5)):
            t = r.random(n) ** .92; h = np.clip(r.normal(0, .52, n), lo, hi); X = np.interp(t, np.linspace(0, 1, 6), BROW['x']); hw = np.interp(X, BROW['x'], BROW['w']); Y = np.interp(X, BROW['x'], BROW['y']) + h * hw; keep = r.random(n) < np.interp(t, [0, .10, .25, .85, 1], [.22, .55, 1, .9, .6]); dx, dy = browdir(t, h); an = r.normal(0, .16, n); d = np.stack([dx * np.cos(an) - dy * np.sin(an), dx * np.sin(an) + dy * np.cos(an)], 1) * [side, 1]; l = ln * np.interp(t, [0, .2, .7, 1], [.75, 1, .95, .7]) * r.uniform(.6, 1.15, n)
            c = hairs(S, np.stack([X * side, Y], 1)[keep], d[keep], l[keep], (r.uniform(*wide, n) * 1.6 * k0)[keep], (r.normal(-.35, .25, n) * side)[keep]); cov = 1 - (1 - cov) * (1 - c * .92)
    return cov
# eyes, hairs, pores: shared by all
def eye(size=1024, half=14.0, iris=5.9):
    """seen from in front, millimetres from the middle; r: light of the iris, g: how much of its inner colour, b: veins"""
    a = (np.arange(size) + .5) / size * 2 * half - half; X, Y = np.meshgrid(a, a); r = np.hypot(X, Y); th = np.arctan2(Y, X); t = np.clip((r - 1.6) / (iris - 1.6), 0, 1); P = lambda f, k: np.stack([np.cos(th) * f, np.sin(th) * f, r * k], -1) * .001
    fib = sum(w * noise(P(f, k), 1., s) for f, k, w, s in ((26, .30, .5, 1), (48, .35, .35, 2), (90, .5, .25, 3), (11, .5, .35, 4))); fib2 = np.abs(noise(P(34, .22), 1., 5)); col = .30 + .05 * noise(P(5, .1), 1., 7); base = .62 + .55 * fib * smooth(0, .12, t) - .30 * np.clip(.22 - fib2, 0, 1) * 4 * smooth(.2, .5, t); base *= 1 + .35 * gauss(t - col, .07); d, own = cells(np.stack([np.cos(th) * 6, np.sin(th) * 6, t * 7], -1) * .001, 1., 9); base *= 1 - .55 * smooth(.34, .20, d) * (own > .72) * smooth(.30, .45, t) * smooth(.95, .8, t); base *= 1 - .22 * (np.abs(np.sin(t * 11 + .5 * noise(P(4, .1), 1., 12))) < .10) * smooth(.6, .75, t); base *= 1 - .72 * smooth(.74, 1.0, t); base *= 1 - .5 * smooth(.06, 0, t); inner = np.clip(smooth(col + .16, col - .04, t + .06 * fib), 0, 1)
    rng = np.random.default_rng(4); im = np.zeros((size, size), np.uint8); px = lambda q: tuple(((q + half) / (2 * half) * size * 16).astype(int).tolist())
    for k in range(120):
        an = rng.normal(0, .55) + (np.pi if k % 2 else 0); q = np.array([np.cos(an), np.sin(an)]) * 14.; w = rng.uniform(60, 200); stop = rng.uniform(6.6, 10.5); wav = rng.uniform(1.5, 2.2)
        while np.hypot(*q) > stop: h = np.arctan2(q[1], q[0]) + np.pi + .8 * np.sin(np.hypot(*q) * wav + k) + rng.normal(0, .3); q1 = q + .35 * np.array([np.cos(h), np.sin(h)]); cv2.line(im, px(q), px(q1), int(w), 1 if w < 150 else 2, cv2.LINE_AA, 4); q = q1; w *= .985
    v = cv2.GaussianBlur(im.astype(np.float32) / 255, (0, 0), .8); v = np.clip(v * 1.4 + .35 * cv2.GaussianBlur(v, (0, 0), 14), 0, 1); return np.stack([np.clip(base, 0, 1), inner, v], -1)
def hairsheet(size=1024, up=3):
    """eight kinds side by side: below the locks of a brow, above the lashes, four of the upper lid and four of the lower. r, b: the shade of each hair, g: covered"""
    n = size * up; cov = np.zeros((n, n), np.uint8); tone = np.full((n, n), 128, np.uint8); r = np.random.default_rng(8); W = n / 8
    def curve(pts, w, t):
        q = (np.array(pts) * 16).astype(np.int32); m = len(q) - 1
        for k in range(m): th = max(1, int(round(w * (1 - (k / m) ** 1.6 * .85)))); cv2.line(cov, tuple(q[k].tolist()), tuple(q[k + 1].tolist()), 255, th, cv2.LINE_AA, 4); cv2.line(tone, tuple(q[k].tolist()), tuple(q[k + 1].tolist()), t, th + 2, cv2.LINE_AA, 4)
    for c in range(8):
        for k in range(r.integers(5, 8)):      # brow: v from 0 (root) to .5
            x0 = W * (c + r.uniform(.12, .88)); y0 = n * .012 + n * r.uniform(0, .10); L = n * r.uniform(.24, .44); s = W * r.normal(0, .16); b = W * r.normal(0, .10); curve([(np.clip(x0 + s * t + b * np.sin(t * 3), W * (c + .04), W * (c + .96)), min(y0 + L * t, n * .492)) for t in np.linspace(0, 1, 9)], up * 6., int(r.integers(70, 200)))
        m = (4 if c % 2 else 5) if c < 4 else (3 if c % 2 else 2)
        for k in range(m):      # lashes: in groups that lean together at the tips
            x0 = W * (c + (k + .5 + r.uniform(-.25, .25)) / m * .84 + .08); tip = W * (c + .5 + r.normal(0, .13)); L = n * (.46 if c < 4 else .42) * r.uniform(.62, 1.); curve([(x0 + (tip - x0) * (.35 + .3 * (k % 2)) * t ** 1.5, n * .505 + L * t) for t in np.linspace(0, 1, 9)], up * (4.6 if c < 4 else 3.2), int(r.integers(60, 150)))
    f = lambda a: cv2.resize(a, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return np.stack([f(tone), f(cov), f(tone)], -1)
def pores(size=1024, mm=22.):
    """a patch of skin that repeats: pores of different size, joined by a net of the finest lines"""
    r = np.random.default_rng(21); F = np.full((size, size), 9., np.float32); F2 = F.copy(); own = np.zeros((size, size), np.float32); m = int(mm / .82); step = mm / m; pts = (np.stack(np.meshgrid(np.arange(m), np.arange(m)), -1).reshape(-1, 2) + .5 + r.uniform(-.42, .42, (m * m, 2))) * step; o = r.random(len(pts)); rad = int(1.6 / mm * size)
    for (cx, cy), k in zip(pts, o):
        ix, iy = int(cx / mm * size), int(cy / mm * size); jx = np.arange(ix - rad, ix + rad); jy = np.arange(iy - rad, iy + rad); dx = (jx + .5) / size * mm - cx; dy = (jy + .5) / size * mm - cy; d = np.hypot(dx[None] * (1 + .25 * (k - .5)), dy[:, None]).astype(np.float32); q = np.ix_(jy % size, jx % size); f, f2, w = F[q], F2[q], own[q]; n = d < f; f2 = np.where(n, f, np.minimum(f2, d)); w = np.where(n, k, w); f = np.minimum(f, d); F[q], F2[q], own[q] = f, f2, w
    rr = .10 + .13 * own; pit = np.exp(-(F / rr) ** 2) * (.45 + .55 * own); net = np.exp(-((F2 - F) / .055) ** 2)
    def tile(s, sd): q = np.random.default_rng(sd).random((s, s)).astype(np.float32); q = np.pad(q, 4, mode='wrap'); k = size // s; return cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)[4 * k:-4 * k, 4 * k:-4 * k] * 2 - 1
    h = -.050 * pit - .0105 * net + .010 * tile(64, 1) + .006 * tile(128, 2) + .004 * tile(256, 3); h = cv2.GaussianBlur(np.pad(h, 8, mode='wrap'), (0, 0), 1.)[8:-8, 8:-8]; px = mm / size; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px); return np.stack([.5 - gx * .5, .5 - gy * .5, np.clip(1 + h * 12, 0, 1)], -1)
def main(model, out, size=2048):
    g = Gnm(model); wake(g); V = to_engine(g.V); S = Sheet(g, V, size); K = skin(g, S); r = np.random.default_rng(3); brow = brow_hairs(g, S, r)[S.on]; p = K['p']
    h = K['h'] + .06 * brow; nx, ny = normals_of(S, V, h); R = K['R']; fol = np.maximum(follicles(p * [1, .62, .8], .80, 200, .30), .8 * follicles(p * [1, .62, .8], .74, 230, .26)); bst = follicles(p, .95, 300, .17); sc = K['scalp']; cover = np.clip(np.where(fol > .02, fol * smooth(0, .35, sc + .3 * fol - .15), 0) * .85 + sc * .26, 0, .92); bcov = K['beard'] * bst * .62; R = np.clip(R + sc * .14 + brow * .12, .1, .9); deep = np.clip(1 - .8 * brow - .7 * cover, 0, 1)
    for name, t in TONES.items():
        c = colour(K, t); hc = np.array(t['hair']); c = c * (1 - bcov[:, None]) + (hc * 1.6) * bcov[:, None]; c = c * (1 - cover[:, None]) + (hc * 1.25 + c * .08) * cover[:, None]; under = np.clip(cv2.GaussianBlur(S.picture(brow), (0, 0), 7 * size / 2048)[S.on] * .60, 0, .34); c *= 1 - under[:, None]; c = c * (1 - brow[:, None]) + np.array(t['brow']) * brow[:, None]; c *= 1 - .55 * K['margin'][:, None]
        write('%s/skin_%s_c.jpg' % (out, name), b8(srgb(S.picture(c)))[..., ::-1]); write('%s/skin_%s_h.jpg' % (out, name), b8(S.picture(deep))); face = (p[:, 2] > .09) & (p[:, 1] > .2) & (p[:, 1] < .36); print(name, 'mean colour of the face', np.round(c[face].mean(0), 3))
    write(out + '/skin_n.jpg', b8(np.stack([nx * .5 + .5, ny * .5 + .5, S.picture(R)], -1))[..., ::-1], 95); write(out + '/fine_0eye_n.jpg', b8(eye())[..., ::-1]); write(out + '/fine_1hair_n.jpg', b8(hairsheet())[..., ::-1], 95); write(out + '/fine_2pore_n.jpg', b8(pores())[..., ::-1], 95)
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2048)
