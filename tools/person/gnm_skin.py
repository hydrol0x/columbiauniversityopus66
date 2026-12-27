#!/usr/bin/env python3
"""Skin, eyes and fine hair of the heads of gnm.py.
usage: gnm_skin.py gnm_head.npz BODY.npz SKINS[:SKINS] SCAN assets/person/face [tools/person/faces/NAME.json ...]      --half: pictures half as wide, for the many heads of the crowd (assets/person/face/more.txt)
Without names: what all share (skin_n, fine_*). With names: the pictures of these people out of their files of controls.
BODY: MakeHuman's body as body.py reads it. SKINS: folders with its skins (PNG, CC0). SCAN: folder with head.OBJ, bump.png and lambertian.jpg of 'Infinite, 3D Head Scan' by Lee Perry-Smith (CC BY 3.0; docs/licences/InfiniteHeadScan.txt).
Broad colour comes from the skins drawn for MakeHuman's body, every person from one source of their own; the light still in them is divided out. Where skin is redder, yellower or greyer is the mean of all of them, both halves of the face alike, and to a part what the own source has. Pores, fine lines and the finest change of colour come from the scan, mirrored, only what is smaller than some 3 mm. gnm_wear.py lays both on. Gloss and the hairs of the brows are painted by places on the model itself.
NAME_c/h: colour, and how much light goes under the skin there; NAME_n: folds and marks of the person, normal x, y, and how much rougher (half as fine); skin_n: the pores of all, normal x, y, roughness (twice as fine); fine_*: eye (light of the iris, its inner colour, veins), hairs of lashes and brows"""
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
        x = np.asarray(x, np.float32); im = np.zeros(s.on.shape + x.shape[1:], np.float32); im[s.on] = x; a = im; w = s.on.astype(np.float32)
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
    q = np.stack(P, 1); side = 1 if roots[:, 0].mean() > 0 else -1; tri, sh = onskin(g, g.V0, q.reshape(-1, 2), side); ok = sh.min(1).reshape(n, -1).min(1) > -.02; px = sheet.spot(tri, sh).reshape(n, steps + 1, 2); lo = np.floor(px[ok].min((0, 1)) - 4).astype(int); hi = np.ceil(px[ok].max((0, 1)) + 4).astype(int); im = np.zeros(((hi[1] - lo[1]) * up, (hi[0] - lo[0]) * up), np.uint8)
    for l, w in zip(px[ok], width[ok]):
        z = ((l - lo + .5) * up * 16).astype(np.int32)
        for k in range(steps): cv2.line(im, tuple(z[k].tolist()), tuple(z[k + 1].tolist()), 255, max(1, int(round(w * (1 - .55 * k / steps)))), cv2.LINE_AA, 4)
    a = cv2.resize(im.astype(np.float32) / 255, (int(hi[0] - lo[0]), int(hi[1] - lo[1])), interpolation=cv2.INTER_AREA); out = np.zeros((sheet.size,) * 2, np.float32); out[lo[1]:hi[1], lo[0]:hi[0]] = a; return out
def relief(g, S, seed=1):
    """the few lines that belong to the shape (folds of lids, forehead and neck, mm), roughness by region, and what lies where, for every pixel; no colour"""
    p = S.at(g.V); x, y, z = p.T; ax = np.abs(x); F = {k: S.at(v) for k, v in fields(g, ['upper_lip', 'lower_lip', 'mouth_sock']).items()}; ear = S.at(fields(g, ['ears'], 8)['ears']); E = g.V[np.unique(g.T[g.on('skin_exterior')])]; at = lambda a, b: E[np.argmin((E[:, 0] - a) ** 2 + (E[:, 1] - b) ** 2 - .02 * E[:, 2])]; W = lambda a, r: gauss(np.sqrt((ax - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2), r)
    up, lo, ca, cb = margins(g, 1); edge = np.concatenate([(lambda l: np.stack([np.interp(np.linspace(0, len(l) - 1, 400), np.arange(len(l)), l[:, k]) for k in range(3)], 1))(g.V[np.r_[ca, i, cb]]) for i in (up, lo)]); from scipy.spatial import cKDTree; ap = np.stack([ax, y, z], 1); near = ap[:, 1] > .27; dl = np.full(len(p), .05); dl[near] = np.minimum(cKDTree(edge).query(ap[near])[0], .05); above = y > np.interp(ax, g.V[lo, 0], (g.V[lo, 1] + np.interp(g.V[lo, 0], g.V[up, 0], g.V[up, 1])) / 2)
    lids = gauss(dl, .0075); tip = W(at(0, .268), .013); wing = W(at(.015, .264), .010); bridge = W(at(0, .290), .012); cheek = W(at(.046, .262), .024); chin = W(at(0, .196), .014); fore = np.clip(W(at(0, .352), .040) + W(at(.035, .348), .03), 0, 1); lip = smooth(.25, .75, np.clip(F['upper_lip'] + F['lower_lip'] + F['mouth_sock'], 0, 1)); neck = 1 - smooth(.165, .205, y + .25 * (z - .06)); h = np.zeros(len(p))
    for k, (yy, am) in enumerate(((.170, .12), (.146, .10), (.158, .04))): h -= am * gauss(y - yy - .20 * (ax ** 2) / .06 - .0016 * noise(p, 14, 90 + k), .0009) * smooth(.0, .035, z) * (.55 + .45 * smooth(-.5, .4, noise(p, 18, 94 + k)))
    R = .515 + .04 * np.clip(cheek, 0, 1) - .035 * fore - .085 * np.clip(tip + .7 * wing + .6 * bridge, 0, 1) - .04 * chin + .06 * lids + .08 * neck; R = R * (1 - lip) + lip * .42; R = R + .055 * smooth(.262, .254, y) * smooth(.226, .236, y) * smooth(.034, .022, ax) * smooth(.05, .07, z) * (1 - lip);      # between nose and lip skin is dull
    R = np.where(F['mouth_sock'] > .5, .18, R); wet = gauss(dl, .0005) * ~above; R = R * (1 - wet) + .24 * wet
    beard = np.maximum(smooth(.262, .245, y) * smooth(.135, .165, y) * smooth(.0, .03, z), smooth(.052, .060, ax) * smooth(.30, .28, y) * smooth(.02, .035, z)) * (1 - lip); return dict(p=p, h=h, R=np.clip(R, .1, .9), lip=lip, lipraw=np.clip(F['upper_lip'] + F['lower_lip'] + F['mouth_sock'], 0, 1), upper=smooth(-.15, .15, F['upper_lip'] - F['lower_lip']), sock=F['mouth_sock'], ear=ear, dl=dl, above=above, beard=beard, neck=neck, fore=fore, below=gauss(x, .013) * smooth(.236, .242, y) * smooth(.262, .254, y) * (1 - lip), corner=np.minimum(np.linalg.norm(ap - g.V[ca], axis=1), np.linalg.norm(ap - g.V[cb], axis=1)))
linear = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32); LUM = np.array([.2126, .7152, .0722], np.float32)
def take(im, u, v):
    """the picture im (rows, columns, colours) at places u, v from 0 to 1"""
    n, w = len(u), 4096; m = -(-n // w) * w; f = lambda x, k: np.pad((x * k - .5).astype(np.float32), (0, m - n)).reshape(-1, w); return cv2.remap(im, f(u, im.shape[1]), f(v, im.shape[0]), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).reshape(-1, im.shape[2])[:n]
def soft(S, x, w, mm):
    """x blurred over the skin by so many millimetres, counting each place by w"""
    k = mm / 297 * S.size; d = max(1, int(k / 6)); f = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=1 / d, fy=1 / d, interpolation=cv2.INTER_AREA), (0, 0), k / d); back = lambda a: cv2.resize(a, S.on.shape[::-1], interpolation=cv2.INTER_LINEAR); q = np.zeros(S.on.shape + x.shape[1:], np.float32); q[S.on] = x * w.reshape((-1,) + (1,) * (x.ndim - 1)); m = np.zeros(S.on.shape, np.float32); m[S.on] = w; a, b = f(q), f(m); return back(a / np.maximum(b, 1e-6).reshape(b.shape + (1,) * (x.ndim - 1)))[S.on]
def borrow(S, K, uv, far, path):
    """a drawn skin for every pixel, without the light that was in the photographs it was drawn from. -> its colour without the slow changes, and those by themselves: hue (of 16 mm and more; three factors round 1) and light (12 mm and more); hair of the scalp"""
    c = np.maximum(take(linear(cv2.imread(path)[..., ::-1].astype(np.float32) / 255), uv[:, 0], uv[:, 1]), .0005); p = K['p']; inner = K['inner']; dark = 'darkskinned' in path
    good = ((far < .004) | (K['ear'] > .3) & (far < .009)) & ~inner; c0 = soft(S, c, good + 1e-5, 2.5); a = smooth(.6, .95, soft(S, good * 1., np.ones(len(p)), .5)) * good; c = c * a[:, None] + c0 * (1 - a[:, None])
    L = c @ LUM; face = K['face'] & good; m = np.median(L[face])
    if dark:      # dark skin shines: grey and blue light from its surface lies over its own colour. Each pixel is so much of the one and so much of the other
        q = c[face] / L[face][:, None]; red = q[:, 0] - q[:, 2]; own = np.median(q[red > np.quantile(red, .70)], axis=0); shine = np.array([.86, 1.02, 1.22]); shine = shine / (shine @ LUM); A = np.stack([own, shine], 1); w_ = np.array([1., 1., 1.]) / own; x = c * w_ @ np.linalg.pinv(A * w_[:, None]).T; over = np.clip(x[:, 1], 0, .8 * L) * smooth(.30, .55, L / m); over = np.where(K['ear'] > .3, over * .6, over); c = np.maximum(c - over[:, None] * shine * .85, .0005).astype(np.float32); L = c @ LUM; m = np.median(L[face])
    temple = smooth(.056, .064, np.abs(p[:, 0])) * smooth(.255, .275, p[:, 1]) * (1 - smooth(.5, .9, K['ear'])) * dark; hair = np.maximum(K['scalpzone'], temple) * smooth(*((.62, .28) if dark else (1.0, .68)), soft(S, L, good + 1e-5, 5.) / m); hair = np.maximum(hair, .98 * K['hairy'])
    # The light in it: what changes over 2 cm and more nearly all, sheen and shadow over some millimetres by a part; all colours by one factor, so the red stays
    w = good * (1 - K['lip']) * np.clip(1 - 1.5 * hair, .001, 1) * smooth(.002, .005, K['dl']) * (1 - smooth(.2, .5, K['ear'])) + 1e-5; broad = soft(S, L, w, 20.); mid = soft(S, L, w, 4.) / broad; f = (m / broad) ** .8; f *= np.where(mid < 1, np.maximum(mid, .5) ** -.28, np.maximum(mid, .5) ** -.75) ** ((1 - K['lip']) * (1 - .5 * smooth(.2, .5, K['ear']))); f = f ** (1 - K['lip'] * .6); c = c * f[:, None]; t = soft(S, c / (c @ LUM)[:, None], w, 16.); t0 = np.median((c / (c @ LUM)[:, None])[face], axis=0); hue = np.maximum(t, .05) / t0; c = c / np.where(K['lip'][:, None] > .5, hue ** .5, hue)
    for q, mm in ((K['neck'], 7.), (K['below'], 5.)): near = soft(S, c, w, mm); c *= 1 - .75 * q[:, None] * (1 - np.clip(soft(S, c, w * (1 - .98 * K['below']), 22.) / near, .6, 1.6))      # red bands of the neck, the shadow of the nose on the lip
    if dark: l = np.maximum(c @ LUM, 1e-4)[:, None]; c = l * soft(S, c / l, good * (1 - K['lip'] * .9) + 1e-4, 1.6)      # the red and green grain of a strongly packed picture
    e = K['ear'] > .6; c *= (1 + (np.clip(.97 * np.median(c[face] @ LUM) / np.median(c[e] @ LUM), .4, 1.3) - 1) * smooth(.1, .5, K['ear']))[:, None]      # ears as light as the face
    c /= np.median(c[face], axis=0); return c.astype(np.float32), hue.astype(np.float32), hair.astype(np.float32), (soft(S, L, w, 9.) / broad).astype(np.float32)
def layout(S, K, uv, far, paths):
    """where skin is redder, yellower and greyer: the mean of the light skins drawn, the same left and right; three factors round 1 for each pixel"""
    a = 0
    for f in paths: h = borrow(S, K, uv, far, f)[1]; a = a + np.log(np.clip(h, .6, 1.7)); print('hue of', os.path.basename(f), zones(K, h))
    im = S.picture(np.exp(a / len(paths)).astype(np.float32)); return ((im + im[:, ::-1]) / 2)[S.on]
def zones(K, x): p = K['p']; at = lambda a, r: np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - np.array(a), axis=1) < r; return {n: [round(float(q), 2) for q in x[m & ~K["inner"]].mean(0)] for n, m in dict(nose=at((0, .268, .145), .008), cheek=at((.045, .268, .108), .010), forehead=at((0, .350, .118), .015), chin=at((0, .200, .128), .010), jaw=at((.048, .215, .080), .010), under=at((.031, .285, .112), .006), lid=at((.031, .309, .114), .004), ear=(K['ear'] > .7), temple=at((.062, .325, .085), .008)).items()}
def scanned(S, K, uv, far, folder, size):
    """the finest relief (mm) and colour (factors) of scanned skin, size x size; nothing in it is broader than some 3 mm, and single marks are held down, so no face can be read in it"""
    M = cv2.resize(S.picture(uv), (size, size), interpolation=cv2.INTER_LINEAR) if size != S.size else S.picture(uv); big = lambda x: cv2.resize(S.picture(np.asarray(x, np.float32)), (size, size), interpolation=cv2.INTER_LINEAR); look = lambda im: cv2.remap(im, M[..., 0] * im.shape[1] - .5, M[..., 1] * im.shape[0] - .5, cv2.INTER_CUBIC)
    good = big(smooth(.006, .003, far) * smooth(.0010, .0022, K['dl']) * smooth(.003, .006, K['corner']) * (1 - smooth(.05, .25, K['ear'])) * (1 - K['sock']) * ~K['inner'] * (1 - .78 * smooth(.034, .022, K['dl'])))      # round the eyes little of it: the creases there are one person's own
    b = cv2.imread(folder + '/bump.png', cv2.IMREAD_UNCHANGED); b = b if size > S.size else cv2.resize(b, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); b = b.astype(np.float32) / 65535; px = b.shape[0] / 4096 / .118; hp = b - cv2.GaussianBlur(b, (0, 0), .85 * px); hp -= .72 * cv2.GaussianBlur(hp, (0, 0), .30 * px); hp = cv2.GaussianBlur(hp, (0, 0), .6); n = b.shape[0] // 4; long_ = cv2.GaussianBlur(hp[:n], (0, 0), sigmaX=3.2 * px, sigmaY=.22 * px); size_ = np.sqrt(cv2.GaussianBlur(np.minimum(np.abs(hp[:n]), .02) ** 2, (0, 0), 5 * px)); g_ = cv2.GaussianBlur(np.abs(long_), (0, 0), .5 * px) / np.maximum(size_, 1e-5); clean = np.ones(b.shape, np.float32); clean[:n] = 1 / (1 + (g_ / .30) ** 4); hp[:n] = (hp[:n] - long_) * clean[:n]; del long_, size_, g_      # the furrows of that forehead go, only its fine net stays
    # (Most of what is 2 to 4 mm wide is held back above: those cobbles of equal size made faces of leather. Pores are some tenths of a millimetre wide.)
    rms = np.sqrt(cv2.GaussianBlur(np.minimum(np.abs(hp), .02) ** 2, (0, 0), 5 * px)); h = look(hp); r = np.maximum(look(rms), 1e-5); cl = np.clip(look(clean), 0, 1); del b, hp, rms, clean; h = r * 1.9 * np.tanh(h / (1.9 * r)); unit = float(np.median(r[good > .8])); level = np.clip(r / unit, .45, 1.5) ** .6; h = h / r
    # Where the furrows were, bare bands were left, smooth as rubber and still in the shape of those furrows; the bridge of the nose has the seams of the scan and drawn-out pores, which stood up as ridges; round eyes and on ears there is nothing. All these places get the net of the brow, laid over itself several times so that no place of it can be known again
    fore = big(smooth(.318, .326, K['p'][:, 1]) * smooth(.030, .045, K['p'][:, 2])); px = size / 297; h = np.clip(h, -2.2, 2.2); from_ = cl * good * fore; h0 = h * from_
    def net(*shifts):
        add = np.zeros_like(h); ws = np.full_like(h, 1e-4)
        for dx, dy in shifts: v = (int(dy * px), int(dx * px)); add += np.roll(h0, v, (0, 1)); ws += np.roll(from_, v, (0, 1)) ** 2
        return add / np.sqrt(np.maximum(ws, .25))
    ax, y_, z_ = np.abs(K['p'][:, 0]), K['p'][:, 1], K['p'][:, 2]; own = cl ** 2; mix = fore * np.clip(1.15 - own, .35, 1); h = (h * own * (1 - mix) + net((23, 9), (-19, 14), (8, -21), (-31, -11), (37, -5), (-9, 27)) * mix) / np.sqrt(own ** 2 * (1 - mix) ** 2 + mix ** 2 + 1e-3); h = h * level * good; del own, mix
    eye = big(smooth(.036, .026, K['dl']) * smooth(.0025, .006, K['dl']) * (1 - K['lip']) * smooth(.04, .06, z_) * smooth(.012, .018, ax)) * (good > .02); h = h * (1 - .6 * eye) + .8 * eye * net((14, -47), (-17, -52), (3, -58)); del eye
    nose = big(smooth(.026, .018, ax) * smooth(.238, .248, y_) * smooth(.330, .312, y_) * smooth(.095, .108, z_) * (1 - K['sock']) * ~K['inner'] * (1 - K['lip'])); h = h * (1 - nose) + nose * net((9, -46), (-12, -57), (4, -66), (-6, -78), (14, -88), (-16, -99)); del nose
    ear = big(smooth(.15, .5, K['ear']) * ~K['inner']); h = h * (1 - ear) + ear * net((104, -30), (-104, -30), (96, -44), (-96, -44), (112, -18), (-112, -18)); del r, ear, h0, from_, cl
    c = cv2.imread(folder + '/lambertian.jpg')[..., ::-1]; c = c if size > S.size else cv2.resize(c, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); c = linear(c.astype(np.float32) / 255); px = c.shape[0] / 4096 / .118; l = c @ LUM; dark = np.minimum(l, cv2.GaussianBlur(l, (0, 0), 1.2 * px) * 1.04) / l; c = c * dark[..., None]; q = c / cv2.GaussianBlur(c, (0, 0), 1.7 * px); t = q @ LUM; q = np.clip(q / t[..., None], .955, 1.045) * (1 + .11 * np.tanh((t - 1) / .11))[..., None]; q = look(q.astype(np.float32)); q = 1 + (q - 1) * (good * (1 - .72 * big(K['beard'])))[..., None]; return h, q, big
WIDTHS = (.5, 1., 2.)      # mm
SLOPES = dict(cheek=(4.5, 1.5, .6, .3), brow=(4.0, 1.2, .5, .25), temple=(4.0, 1.2, .4, .2), nose=(3.0, .8, .3, .12), tip=(4.2, 1.2, .3, .15), chin=(4.8, 1.6, .5, .25), neck=(5.0, 2.0, 1.0, .5), ear=(3.0, 1.0, .4, .2), lip=(2.5, .8, .3, .15))      # how steep the relief of young skin may be, in percent, by its width (under .5 mm, to 1, to 2, above): fine pores, and hardly any lumps
def tamed(K, h, big):
    """the relief, mm, with every width of it held to what SLOPES allows for the place; what is less stays as it is. And how much of its unevenness went that way, for the gloss"""
    p = K['p']; ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; W = dict(brow=np.clip(K['fore'] * 1.5, 0, 1), temple=smooth(.044, .058, ax) * smooth(.290, .305, y), nose=smooth(.024, .016, ax) * smooth(.246, .256, y) * smooth(.330, .315, y) * smooth(.095, .108, z), chin=smooth(.235, .222, y) * smooth(.03, .06, z), neck=K['neck'], ear=smooth(.1, .4, K['ear']), lip=smooth(.1, .6, K['lip'])); W['tip'] = W['nose'] * smooth(.285, .272, y)
    px = h.shape[0] / 297; T = []
    for i in range(4):
        t = np.full(len(p), SLOPES['cheek'][i], np.float32)
        for k in ('brow', 'temple', 'chin', 'neck', 'nose', 'tip', 'ear', 'lip'): t = t * (1 - W[k]) + SLOPES[k][i] * W[k]
        T.append(t / 100)
    out = np.zeros_like(h); lost = np.zeros_like(h); low = h
    for i in range(4):
        nxt = cv2.GaussianBlur(low, (0, 0), WIDTHS[i] * px * .30) if i < 3 else 0 * low; b = low - nxt; low = nxt; gy, gx = np.gradient(b); q = cv2.blur((gx * gx + gy * gy) * px * px, (int(5 * px) | 1,) * 2); q = cv2.blur(q, (int(5 * px) | 1,) * 2); f = np.minimum(1, big(T[i]) / np.sqrt(np.maximum(q, 1e-10))); out += b * f; lost += q * (1 - f * f); del b, gx, gy, q, f
    return out, lost
def slopes(S, V, h):
    """normals of a height (mm, picture of any size) over the true surface, against the tangents gnm.py gives every corner"""
    P = cv2.resize(S.picture(S.at(V) * 1000), h.shape[::-1], interpolation=cv2.INTER_LINEAR); r = 5 * h.shape[0] // S.size | 1; du = lambda a: cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3, scale=.125); dv = lambda a: cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3, scale=.125); Pu, Pv = cv2.blur(du(P), (r, r)), cv2.blur(dv(P), (r, r)); del P; hu, hv = du(h), dv(h); lu = np.linalg.norm(Pu, axis=2); T = Pu / np.maximum(lu, 1e-6)[..., None]; k = (Pv * T).sum(2); lb = np.linalg.norm(Pv - T * k[..., None], axis=2); gx = hu / np.maximum(lu, 1e-3); gy = (hv - gx * k) / np.maximum(lb, 1e-3); s = 1 / np.sqrt(1 + gx * gx + gy * gy); edge = cv2.resize(cv2.erode(S.on.astype(np.uint8), np.ones((5, 5))), h.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0; return np.where(edge, -gx * s, 0), np.where(edge, -gy * s, 0)
def write(path, im, q=93): ok, b = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, q, getattr(cv2, 'IMWRITE_JPEG_SAMPLING_FACTOR', 7), 0x111111]); open(path + '.new', 'wb').write(b.tobytes()); os.replace(path + '.new', path); print(os.path.basename(path), len(b) // 1024, 'KB')
b8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def brow_hairs(g, S, r, B):
    """-> how much of each pixel the hairs of the brows cover, and how light they are there: many fine ones, some strong, of two shades, thinning out and standing up at the inner end"""
    cov = np.zeros((S.size,) * 2, np.float32); tone = np.ones_like(cov); k0 = S.size / 2048
    for side in (1, -1):
        for n, wide, ln, sd, dark, shade in ((int(n * B['dense']), *q) for n, *q in ((800, (.28, .55), .0050, .62, .55, 1.7), (700, (.30, .60), .0060, .55, .65, 1.0), (620, (.40, .75), .0070, .50, .80, .8), (300, (.35, .65), .0068, .48, .75, 1.9), (240, (.65, 1.0), .0078, .40, .90, .75), (420, (.25, .45), .0032, 1.0, .45, 1.4))):
            t = r.random(n); h = np.clip(r.normal(0, sd, n), -1.9, 1.7); X = np.interp(t, np.linspace(0, 1, 6), B['x']) + r.normal(0, .0016, n) * (1 - t); hw = np.interp(X, B['x'], B['w']); Y = np.interp(X, B['x'], B['y']) + h * hw; keep = r.random(n) < np.interp(t, [0, .08, .20, .38, .85, 1], [.10, .26, .60, .92, .88, .45]); dx, dy = browdir(t, h); an = r.normal(0, 1, n) * np.interp(t, [0, .25, 1], [.42, .24, .18]); d = np.stack([dx * np.cos(an) - dy * np.sin(an), dx * np.sin(an) + dy * np.cos(an)], 1) * [side, 1]; l = ln * np.interp(t, [0, .2, .7, 1], [.7, .95, 1., .75]) * r.uniform(.45, 1.2, n)
            c = hairs(S, np.stack([X * side, Y], 1)[keep], d[keep], l[keep], (r.uniform(*wide, n) * 1.6 * k0)[keep], (r.normal(-.35, .45, n) * side)[keep]) * dark; cov = 1 - (1 - cov) * (1 - c); tone = tone * (1 - c) + shade * c
    return cov, tone
# eyes, hairs, pores: shared by all
def eye(size=1024, half=14.0, iris=5.9):
    """seen from in front, millimetres from the middle; r: light of the iris, g: how much of its inner colour, b: veins"""
    a = (np.arange(size) + .5) / size * 2 * half - half; X, Y = np.meshgrid(a, a); r = np.hypot(X, Y); th = np.arctan2(Y, X); t = np.clip((r - 1.6) / (iris - 1.6), 0, 1); P = lambda f, k: np.stack([np.cos(th) * f, np.sin(th) * f, r * k], -1) * .001
    fib = sum(w * noise(P(f, k), 1., s) for f, k, w, s in ((26, .30, .5, 1), (48, .35, .35, 2), (90, .5, .25, 3), (11, .5, .35, 4))); fib2 = np.abs(noise(P(34, .22), 1., 5)); col = .30 + .05 * noise(P(5, .1), 1., 7); base = .62 + .55 * fib * smooth(0, .12, t) - .30 * np.clip(.22 - fib2, 0, 1) * 4 * smooth(.2, .5, t); base *= 1 + .35 * gauss(t - col, .07); d, own = cells(np.stack([np.cos(th) * 6, np.sin(th) * 6, t * 7], -1) * .001, 1., 9); base *= 1 - .55 * smooth(.34, .20, d) * (own > .72) * smooth(.30, .45, t) * smooth(.95, .8, t); base *= 1 - .22 * (np.abs(np.sin(t * 11 + .5 * noise(P(4, .1), 1., 12))) < .10) * smooth(.6, .75, t); base *= 1 - .50 * smooth(.62, 1.05, t); base *= 1 - .5 * smooth(.06, 0, t); inner = np.clip(smooth(col + .16, col - .04, t + .06 * fib), 0, 1)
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
        for k in range(r.integers(4, 7)):      # brow: v from 0 (root) to .5
            x0 = W * (c + r.uniform(.12, .88)); y0 = n * .012 + n * r.uniform(0, .10); L = n * r.uniform(.24, .44); s = W * r.normal(0, .16); b = W * r.normal(0, .10); curve([(np.clip(x0 + s * t + b * np.sin(t * 3), W * (c + .04), W * (c + .96)), min(y0 + L * t, n * .492)) for t in np.linspace(0, 1, 9)], up * r.uniform(1.8, 3.6), int(r.integers(70, 200)))
        m = (4 if c % 2 else 5) if c < 4 else (2 if c % 2 else 1)
        for k in range(m):      # lashes: in groups that lean together at the tips
            x0 = W * (c + (k + .5 + r.uniform(-.25, .25)) / m * .84 + .08); tip = W * (c + .5 + r.normal(0, .13 if c < 4 else .34)); L = n * (.46 if c < 4 else .36) * r.uniform(.55, 1.); curve([(x0 + (tip - x0) * (.35 + .3 * (k % 2)) * t ** 1.5, n * .505 + L * t) for t in np.linspace(0, 1, 9)], up * (4.0 if c < 4 else 1.9), int(r.integers(60, 150)))
    f = lambda a: cv2.resize(a, (size, size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; return np.stack([f(tone), f(cov), f(tone)], -1)
DEPTH = .055      # mm: how far the pores of the scan go up and down, by the middle of the face
def hairline(p, recede=0., wave=(0, 0, 0)):
    """how far inside the hair a place of the scalp lies, metres; the ears cut out"""
    recede, low = recede if np.ndim(recede) else (recede, 0.); ax = np.abs(p[:, 0]); th = np.arctan2(ax, p[:, 2] - .015); y = np.interp(th, [0, .22, .42, .56, .66, .74, .82, .90, .96, 1.02, 1.10, 1.18, 1.30, 1.55, 1.85, 2.15, 2.6, 3.15], [.3745, .3760, .3750, .3660, .3500, .3350, .3215, .3110, .3030, .2960, .2860, .2850, .3060, .3050, .2820, .2450, .2150, .2060]); y = y + .0024 * np.sin(th * 8 + wave[0]) * (wave[0] != 0) + .0014 * np.sin(np.sign(p[:, 0]) * th * 21 + wave[1]) * (wave[1] != 0); y = y + recede * .001 * np.exp(-((th - .42) / .26) ** 2) + .4 * recede * .001 * np.exp(-(th / .3) ** 2); return p[:, 1] - y + low * .001 * smooth(1.05, .70, th)      # low: millimetres by which it stands lower over the brow and the temples
def strokes(S, g, r, n, dens, way, length, wide, up=2):
    """n short hairs strewn over the skin, as many of them kept as dens (0..1, for places) says; way: their directions on the model. -> how much of every pixel they cover, their shade"""
    t = S.T; V = g.V0; A = np.linalg.norm(np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]), axis=1); mid = V[t].mean(1); w = A * (dens(mid) > 0); k = r.choice(len(t), n, p=w / w.sum()); b = r.random((n, 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; T = V[t[k]]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; p = T[:, 0] + e1 * b[:, :1] + e2 * b[:, 1:]; keep = r.random(n) < dens(p); d = way(p) + r.normal(0, .28, (n, 3)); d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); q1, q2 = (d * e1).sum(1), (d * e2).sum(1); D = np.maximum(d11 * d22 - d12 ** 2, 1e-20); u, v = (d22 * q1 - d12 * q2) / D, (d11 * q2 - d12 * q1) / D; l = np.linalg.norm(e1 * u[:, None] + e2 * v[:, None], axis=1); L = length * r.uniform(.5, 1.2, n) / np.maximum(l, 1e-9); X = S.X[k]; x1, x2 = X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]; a = X[:, 0] + x1 * b[:, :1] + x2 * b[:, 1:]; z = a + (x1 * u[:, None] + x2 * v[:, None]) * L[:, None]; ok = keep & (np.linalg.norm(z - a, axis=1) < 60)
    seam = (np.abs(p[:, 0]) < .004) & (p[:, 2] < -.03) & (np.arange(n) % 4 == 0); a = np.where(seam[:, None], 2 * a - z, a)      # down the back of the head the picture is cut: what should come over from the other side is missing there, so one in four of the hairs beside the cut begins farther back (all of them made a dark line, none a light one)
    cov = np.zeros((S.size * up,) * 2, np.uint8); q = ((np.stack([a, z], 1)[ok] + .5) * up * 16).astype(np.int32); sh = r.integers(110, 256, len(q))
    for (o, e), c in zip(q, sh * wide): cv2.line(cov, tuple(o.tolist()), tuple(e.tolist()), int(min(255, c)), 1, cv2.LINE_AA, 4)
    return cv2.resize(cov, (S.size, S.size), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
class Marks:
    """freckles, moles, spots and scars, put down one by one by the person's own chance"""
    def __init__(s, S, g, K): s.S, s.g, s.P = S, g, S.picture(K['p']); s.K = K; i = np.unique(S.T[g.on('skin_exterior')[g.on('skin')]]) if len(S.T) == g.on('skin').sum() else np.unique(S.T); s.i = i[(g.G['eye_sockets'][i] < .5) & (g.G['mouth_sock'][i] < .5) & (g.G['upper_lip'][i] < .5) & (g.G['lower_lip'][i] < .5) & (g.G['ears'][i] < .5)]; s.px = np.zeros((len(g.V), 2)); s.px[S.T.ravel()] = S.X.reshape(-1, 2)
    def window(s, v, mm): c = np.round(s.px[v]).astype(int); r = int(mm / 297 * s.S.size * 1.6) + 3; x0, y0 = np.maximum(c - r, 0); x1, y1 = np.minimum(c + r, s.S.size); w = (slice(y0, y1), slice(x0, x1)); return w, (s.P[w] - s.g.V0[v]) * 1000
    def blob(s, r, v, mm, edge=.35):
        """a spot of uneven outline, 0..1"""
        w, d = s.window(v, mm); n = s.g.N0[v]; u = np.cross(n, [0, 1., .1]); u /= np.linalg.norm(u); k = np.cross(n, u); off = r.normal(0, 1.2, 2); x, y = d @ u - off[0], d @ k - off[1]; an = np.arctan2(y, x); R = mm / 2 * (1 + sum(r.normal(0, .16 / k_) * np.cos(k_ * an + r.uniform(0, 6.3)) for k_ in (2, 3, 4, 5))); return w, smooth(1 + edge, 1 - edge, np.hypot(x * r.uniform(.8, 1.2), y) / np.maximum(R, .2)).astype(np.float32)
    def some(s, r, n, f): q = s.g.V0[s.i]; w = f(np.abs(q[:, 0]), q[:, 1], q[:, 2]); return r.choice(s.i, n, p=w / w.sum())
def gristle(g, K, r):
    """how much of the light an ear lets through on its way, 0..1 for each pixel, from its build: the plate of gristle in the middle holds back more than rim and lobe, and some fine veins run out through it. And its colours by the same build: rim and lobe full of blood, the hollow yellower; factors round 1"""
    p, on = K['p'], K['ear'] > .05; out = np.ones(len(p), np.float32); hue = np.ones((len(p), 3), np.float32); v = g.V0[g.G['ears'] > .6]
    for s_ in (-1, 1):
        w = v[v[:, 0] * s_ > 0][:, 1:]; mid = w.mean(0); a = lambda q: (np.arctan2(q[:, 1], q[:, 0]) + np.pi) / (2 * np.pi) * 24; d = w - mid; k = a(d).astype(int) % 24; far = np.array([np.linalg.norm(d[k == i], axis=1).max() if (k == i).any() else 0 for i in range(24)]); far = np.maximum(np.maximum(far, np.roll(far, 1)), np.roll(far, -1))
        i = np.nonzero(on & (p[:, 0] * s_ > 0))[0]; q = p[i, 1:] - mid; rho = np.linalg.norm(q, axis=1) / np.interp(a(q), np.arange(25), np.append(far, far[0])); x = 1 - .42 * smooth(.88, .55, rho) * smooth(-.020, -.008, q[:, 0])
        vein = np.zeros(len(i)); todo = [(np.array([r.uniform(-.010, .012), .012]), r.uniform(2.2, 4.1), 1., 13) for _ in range(4)]
        while todo:
            at, an, thick, n = todo.pop()
            for _ in range(n):
                an += r.normal(0, .26); to = at + .0021 * np.array([np.cos(an), np.sin(an)]); e = to - at; f = np.clip((q - at) @ e / (e @ e), 0, 1); vein = np.maximum(vein, gauss(np.linalg.norm(q - at - f[:, None] * e, axis=1), .00036 * thick + .00012) * thick); at = to
                if r.random() < .16 and thick > .45: todo.append((at, an + r.choice([-1, 1]) * r.uniform(.4, .9), thick * .65, n // 2 + 2))
        out[i] = x * (1 - .38 * vein); red = np.clip(smooth(.74, .95, rho) + .9 * smooth(-.008, -.022, q[:, 0]), 0, 1); pale = smooth(.62, .35, rho) * (1 - red); hue[i] = np.array([1.05, .80, .77]) ** red[:, None] * np.array([1.0, 1.03, .90]) ** pale[:, None] * np.array([1.0, .86, .90]) ** vein[:, None]; hue[i] **= K['ear'][i][:, None]
    return out, hue
LAB = lambda c: cv2.cvtColor(np.asarray(c, np.float32).reshape(1, -1, 3), cv2.COLOR_LRGB2Lab)[0]
RGB = lambda c: cv2.cvtColor(np.asarray(c, np.float32).reshape(1, -1, 3), cv2.COLOR_Lab2LRGB)[0]
def lips(S, K, col, mean, *a, **o):
    """mouth(), worked out on the window of the sheet round the mouth alone"""
    import copy
    y, x = np.nonzero(S.on); m = K['lipraw'] > .3; e = int(16 * S.size / 297); box = (max(0, y[m].min() - e), y[m].max() + e, max(0, x[m].min() - e), x[m].max() + e); i = np.nonzero((y >= box[0]) & (y < box[1]) & (x >= box[2]) & (x < box[3]))[0]; del y, x, m
    W = copy.copy(S); W.on = S.on[box[0]:box[1], box[2]:box[3]]; c, h_, r_ = mouth(W, {k: v[i] for k, v in K.items() if getattr(v, 'shape', (0,))[:1] == (len(col),)}, col[i], mean, *a, **o); h = np.zeros(len(col), np.float32); r = h.copy(); col = col.copy(); col[i], h[i], r[i] = c, h_, r_; return col, h, r
def mouth(S, K, col, mean, dep, amount, r):
    """red of the lips, their edge, folds and damp. -> colour, height mm, change of the roughness
    Colour: bare lower lips of 514 women of four groups (PMC12877972) lie at L* 46, C* 27, h 32 for the lightest skin and 33, 16, 37 for dark, spread 3 to 5, 3 to 6 and 4; the upper lip is some 4 darker and 4 duller, 3 yellower (PMC10410235). Each person is drawn from that spread. Folds: straight, half way, forked, crossing, net, all in one mouth (PMC3722715)"""
    mm = S.size / 297; p = K['p']; ax = np.abs(p[:, 0]); x_ = p[:, 0] * 1000; ones = np.ones(len(p), np.float32); up = K['upper']; dt = lambda m: cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)[S.on] / mm
    red_, in_side = K['lipraw'].astype(np.float32), ((K['sock'] > .35) | K['inner'] & (K['lipraw'] > .3)).astype(np.float32)
    red_, in_side = soft(S, red_, ones, 1.25) + .05 * smooth(.016, .026, ax), soft(S, in_side, ones, .7)      # the net of the head is 3 mm wide: without this the edge is a row of steps
    on, inner = S.picture((red_ > .5) * 1.) > .5, S.picture((in_side > .5) * 1.) > .5; in_ = dt(on); out = dt(~on)
    u_ = S.picture((up > .5) * 1.) > .5; cut = np.zeros_like(u_); cut[1:] = (u_[1:] != u_[:-1]); inner = (inner | cut) & (S.picture(red_) > .5)      # the lips meet along a cut of the sheet, where upper turns into lower
    sd = np.where(in_ > 0, in_ - .5 / mm, .5 / mm - out); seam = dt(~inner)
    soft_ = np.where(up > .5, .30 + .8 * smooth(.008, .024, ax), .75 + .35 * smooth(.012, .024, ax)); m = smooth(-soft_, soft_, sd) * (p[:, 2] > .06); run = seam / np.maximum(seam + np.maximum(in_, 0), .5); corner = smooth(.016, .025, ax)
    base = LAB(mean)[0]; mix = lambda light, dark: np.array(light) * dep + np.array(dark) * (1 - dep); a = 1 + .16 * amount; own = np.clip(r.normal(0, 1, 3), -1.6, 1.6); mid = gauss(p[:, 0], .010)
    k = base[0] - 40; lch = lambda L, C, h: np.array([L, C * np.cos(np.radians(h)), C * np.sin(np.radians(h))]); L_, C_, h_ = 33.5 + (.5 if k > 0 else .75) * k + 2.2 * own[0], np.clip(19 + .35 * k, 17, 27.5) + 1.3 * own[1] + 1.6 * amount, 35 - .2 * k + 1.6 * own[2]; br = 1 - dep; L_, C_, h_ = L_ - 1. - 8.7 * br, C_ * .92 - 1.5 * br, h_ + 5 + 7 * br; lo, hi = lch(L_, C_, h_ + 6 * dep), lch(L_ - 4 + 6.4 * br, C_ - 3 + 2 * br, h_ + 2 - 7 * br); rosy = (br * (1 - up) * gauss(x_, 8.) * smooth(.70, .12, run))[:, None] * (lch(L_ + 3, C_ + 2.5, h_ - 13) - lo)      # as it comes out in the pictures of the engine: its sky is bluer than the lamp of the measurements, and a lower lip lies in far more light than the upper one: measured under a grey sky the dark one came out 16 lighter where people have 4
    t = lo + (hi - lo) * up[:, None] + ((1 - up) * mid * np.sin(np.pi * np.clip(run, 0, 1)))[:, None] * np.array([2.5, 2., -.5]) * (.4 + .6 * dep) + rosy + (smooth(.62, 1., run) * .8)[:, None] * mix((2, -4, .5), (-3, -2, 1)) - ((1 - dep) * up * gauss(in_ - .7, .8))[:, None] * np.array([4., .5, .5], np.float32)      # dark skin: brown, darkest along the rim of the upper lip, rosy only in the middle of the lower one towards the line
    q = np.log(np.maximum(soft(S, col.astype(np.float32), m + 1e-4, .9), 1e-3) / np.maximum(soft(S, col.astype(np.float32), m + 1e-4, 3.5), 1e-3)); q = q @ np.array([[.33, -1., .3], [.33, 1.2, .3], [.33, -.2, -.6]]); q = q - q[m > .5].mean(0); q = q / np.maximum(np.sqrt((q[m > .5] ** 2).mean(0)), 1e-4); t = t + np.clip(q, -2, 2) * (C_ / 30) * np.array([1.3, 1.5, .8])      # uneven by a few units, as the drawn skin has it
    thin = 1 - .72 * smooth(.0150, .0245, ax); seam_ = seam / thin; deep = smooth(1.6, .2, seam)[:, None] * mix((-8, 3, 0), (-5, 1.5, -1)); shade = ones
    deep = deep * .5 + ((.45 * smooth(2.6, 1.2, seam_) + .55 * smooth(1.6, .4, seam_)) * (1 - .55 * corner))[:, None] * np.array([-17., -3, -2]) * (.55 + .45 * dep); shade = 1 - .22 * smooth(4.2, 1.5, seam) * (1 - up)      # a dark closed line, deepest at the corners, and the shade of the upper lip on the lower one
    t = (t + deep).astype(np.float32); near = np.nonzero((m > .02) & (seam < 14))[0]; x, side, rn = x_[near], up[near], run[near]; f = np.zeros(len(near), np.float32); fold = np.zeros(len(p), np.float32)
    def line(way, a0, a1, w, d, u): return gauss(x - way, w * (1 - .45 * rn)) * smooth(a0 - .05, a0 + .12, rn) * smooth(a1 + .05, a1 - .22, rn) * d * (side if u else 1 - side)
    many = float(dep) * np.array([.24, .30, .22, .12, .12]) + (1 - float(dep)) * np.array([.08, .38, .32, .10, .12]); many /= many.sum()      # how often: straight, half way, forked, crossing, net
    for u in (0, 1):
        at = -25. + r.uniform(0, .6)
        while at < 25:
            fan = at * (1 + (.10 + .012 * abs(at)) * rn) + r.normal(0, .30) * np.sin(rn * r.uniform(1.5, 5) + r.uniform(0, 6)); w = r.gamma(6., .035 if u else .043) * (1.5 - .5 * dep); d = r.beta(1.4, 1.6) * (.75 if u else 1.); kind = r.choice(5, p=many); lean = r.uniform(.6, 1.6) * r.choice([-1, 1])
            if kind == 0: got = [line(fan, -.1, .90, w, d, u)]
            elif kind == 1: a0 = r.choice([-.1, r.uniform(.1, .45)]); got = [line(fan, a0, a0 + r.uniform(.3, .6), w, d, u)]
            elif kind == 2: s_ = r.uniform(.25, .55); got = [line(fan, -.1, s_ + .08, w, d, u), line(fan + lean * np.maximum(rn - s_, 0) * 1.4, s_, .92, w * .8, d * .8, u), line(fan - lean * np.maximum(rn - s_, 0) * r.uniform(.3, 1.4), s_, .85, w * .7, d * .7, u)]
            elif kind == 3: got = [line(fan + lean * (rn - .45), .05, .88, w * .8, d * .8, u), line(fan - lean * (rn - .45), .1, .8, w * .8, d * .7, u)]
            else: got = [line(fan + q_ + lean * .5 * (rn - .5) * (-1) ** n_, a_, a_ + r.uniform(.2, .4), w * .7, d * .6, u) for n_, (q_, a_) in enumerate(zip(r.uniform(-.8, .8, 5), r.uniform(0, .6, 5)))]
            f = np.maximum(f, np.max(got, 0)); at += r.gamma(1.9, .52 if u else .60) + .16
    fold[near] = f; l = np.maximum(soft(S, (col @ LUM).astype(np.float32), m + 1e-4, .35), 1e-4); grain = np.clip(l / np.maximum(soft(S, l, m + 1e-4, 3.), 1e-4), .8, 1.15)
    rim = smooth(3.2, 1.6, out) * (1 - m) * (p[:, 2] > .06) * (in_ <= 0); w_ = ((out > 2.6) & (out < 9) & ~K['inner']).astype(np.float32) + 1e-4; own_ = np.maximum(soft(S, col.astype(np.float32), 1 - m + 1e-4, .5), 1e-4); far_ = soft(S, col.astype(np.float32), w_, 2.2); col = col * (1 + .9 * rim[:, None] * (np.clip(far_ / own_, .6, 1.05 + .45 * dep) - 1))      # the drawn lip of the source ends elsewhere and left a pale band outside ours
    c = np.maximum(RGB(t), .003); del t; c = c * (grain * shade * (1 - (.14 + .12 * dep) * fold))[:, None]; col = col * (1 - .96 * m[:, None]) + c * .96 * m[:, None]
    roll = gauss(out - .95, .55) * up * (1 - m) * smooth(.014 + .016 * dep, .005 + .011 * dep, ax); col = col * (1 + .075 * roll)[:, None]      # the fine lighter roll above the red
    # the closed line runs on some 4 mm into the skin as a fine crease, a little downward
    for s_ in (-1, 1):
        i = np.nonzero((x_ * s_ > 0) & (seam < 1.2) & (m > .5))[0]; e_ = np.quantile(x_[i] * s_, .985); y_ = np.median(p[i[x_[i] * s_ > e_ - 1.5], 1]) * 1000; d_ = x_ * s_ - e_; crease_ = .30 * gauss(p[:, 1] * 1000 - y_ + .28 * np.maximum(d_, 0), .42 - .05 * np.clip(d_, 0, 4)) * smooth(-2.0, .2, d_) * smooth(4.2, .6, d_) * (p[:, 2] > .06); col = col * (1 - crease_[:, None] * np.array([.8, 1., 1.05], np.float32))
    wet = smooth(3.6, 2.2, seam) * (1 - .45 * up); want = .545 - .045 * dep - (.045 + .045 * dep) * (1 - up) * gauss(run - .34, .22 + .08 * dep) * (1 - .5 * corner) + .10 * fold - (.05 + .08 * dep) * wet      # the root of the light the sky throws back falls steeply from .42 to .55 (light.frag); on dark skin it is all one sees
    h = .16 * roll - .17 * fold * m
    bell = lambda at_, w_: gauss(run - at_, w_); h = h + m * (.42 * up * gauss(p[:, 0], .0040) * bell(.30, .34) + (1 - up) * (.40 * gauss(ax - .0068, .0052) * bell(.45, .36) - .10 * gauss(p[:, 0], .0014) * bell(.4, .35)) - .12 * gauss(ax - .0245, .0035))      # the small bead in the middle of the upper lip, two pads in the lower one, sunken corners
    return col.astype(np.float32), h.astype(np.float32), ((want - .42) * m).astype(np.float32)
def heal(im, spots, bad):
    """places where the drawn source left a mark: their broad colour is taken from the sound skin round about, only the finest detail stays. spots: x, y, half width, half height in the picture of 2048, turned by degrees, how much; bad: where nothing is taken from"""
    size = im.shape[0]; k = size / 2048
    for x, y, rx, ry, turn, much in spots:
        X, Y, a = x * k, y * k, np.radians(turn); r = int(2.6 * max(rx, ry) * k + 40 * k); x0, y0 = max(0, int(X) - r), max(0, int(Y) - r); c = im[y0:int(Y) + r, x0:int(X) + r]; v, u = np.mgrid[:c.shape[0], :c.shape[1]].astype(np.float32); u += x0 - X; v += y0 - Y
        d = np.hypot((u * np.cos(a) + v * np.sin(a)) / (rx * k), (-u * np.sin(a) + v * np.cos(a)) / (ry * k)); m = np.clip((1.18 - d) / .36, 0, 1); m = m * m * (3 - 2 * m); w = (d > 1.12).astype(np.float32)
        w *= ~bad[y0:int(Y) + r, x0:int(X) + r]; m = m * cv2.GaussianBlur((~bad[y0:int(Y) + r, x0:int(X) + r]).astype(np.float32), (0, 0), 2 * k)
        G = lambda q, s: cv2.GaussianBlur(q.astype(np.float32), (0, 0), s * k); s = .55 * min(rx, ry); b, n = G(c * w[..., None], s), G(w, s); wide = 2.2 * s; b2, n2 = G(c * w[..., None], wide), G(w, wide); base = (b + .02 * b2) / (n + .02 * n2 + 1e-6)[..., None]; fine = np.clip(c / np.maximum(G(c, 2.), 1e-4), .955, 1.045); q = (m * much)[..., None]; im[y0:int(Y) + r, x0:int(X) + r] = c * (1 - q) + G(base, 3.) * fine * q
    return im
def person(g, S, K, src, H, uv, far, Q, pit, mean_hue, c, out):
    """the three pictures of one person"""
    n0 = c['name']; sk = c['skin']; p = K['p']; mean = np.array(skin_mean(c), np.float32); dep = np.clip((mean[0] - .06) / .30, 0, 1); hairy = np.array(HAIR[c.get('hair', {}).get('colour', 'brown')], np.float32) * (.38 if c.get('hair', {}).get('style') == 'twists' else 1); browc = np.array(HAIR[c.get('brows', {}).get('colour', c.get('hair', {}).get('colour', 'brown'))], np.float32); r = c['rng']; size = S.size; B = browof(c.get('brows', {})); age = np.clip((c['age'] - 28) / 32, 0, 1.3)      # between twists one sees short hair standing up, which is darker than hair that lies flat
    f, hue, hair0, lum = borrow(S, K, uv, far, src[sk['from']]); dull = f @ LUM; near = np.maximum(soft(S, dull, np.clip(dull, 0, 1) ** 2 * ~K['inner'] + 1e-4, 5.), .3); f = f * (np.maximum(dull, .62 * near * (K['dl'] > .005) * (1 - K['lip'])) / np.maximum(dull, 1e-4))[:, None];      # no black holes beside the nostrils
    own = sk.get('own', .35); hue = np.clip(hue, .75, 1.3) ** own * mean_hue ** (sk.get('flush', 1.) * (.55 + .45 * dep)); hue = hue * K['blood'] ** (sk.get('flush', 1.) * (.45 + .55 * dep)); hue = hue * (1 - K['scalp'][:, None]) + K['scalp'][:, None]; hue /= (hue @ (mean * LUM) / (mean @ LUM))[:, None] ** .8; col = f * hue * mean * (np.clip(lum, .8, 1.15) ** .35)[:, None]; low = 1 - .10 * K['under'] * (1 + 1.6 * c.get('tired', 0) + .8 * age) - .10 * K['lid']; col *= low[:, None] ** np.array([.9, 1.12, 1.0])
    l = (col @ LUM)[:, None]; lip = np.array([1.12, .84, .86] if dep > .3 else [1.06, .92, .94]) * np.array([1 + .05 * sk.get('lips', 0), 1 - .10 * sk.get('lips', 0), 1 - .08 * sk.get('lips', 0)]); lip = lip / (lip * mean @ LUM) * mean; q = K['lip'][:, None] * (.35 + .3 * (1 - dep)); col = col * (1 - q) + l * lip * q; col *= 1 + (Q - 1) * (1 + .4 * age); col *= (1 - .045 * pit)[:, None]
    # wrinkles as the source has them: darker lines are lower
    L = soft(S, f @ LUM, np.ones(len(p)), .5); band = np.log(np.maximum(L, .05) / np.maximum(soft(S, f @ LUM, (1 - K['lip']) + 1e-3, 2.6), .05)); band = np.sign(band) * np.maximum(np.abs(band) - .045, 0); h = np.clip(band, -.5, .25) * (.25 + 1.4 * age) * (1 - K['lip']) * (1 - smooth(.2, .5, K['ear'])) * smooth(.0012, .004, K['dl']) * (1 - K['neck'] * .6) * (1 - .9 * smooth(0., .4, hair0)); rough = np.zeros(len(p), np.float32)
    # folds that belong to age and to a tired face
    x, y, z = p.T; ax = np.abs(x); mm = 1000; jit = lambda k: (np.sin(ax * 190 + k * 2.1) * .8 + np.sin(x * 97 + k) * .9) * .001
    for k, (yy, dpt) in enumerate(((.334, .8), (.343, 1.), (.353, .9), (.364, .6))): h -= .22 * max(0, age - .15) * dpt * gauss(y - yy - .05 * ax - jit(k), .0011) * smooth(.050, .030, ax) * (z > .07)
    for k, an in enumerate((-.55, -.25, .05, .35, .65)): dx, dy = ax - .0475, y - .2995; along = dx * np.cos(an) + dy * np.sin(an); cross = -dx * np.sin(an) + dy * np.cos(an) + 6 * along ** 2 * np.sign(an); h -= .24 * max(0, age - .05) * gauss(cross, .0007) * smooth(.001, .005, along) * smooth(.019, .008, along) * (z > .05)
    for s_ in (-.0055, .0050): h -= .25 * max(0, age - .1) * gauss(x - s_ - .15 * (y - .322) * np.sign(s_), .0009) * smooth(.311, .316, y) * smooth(.334, .327, y) * (z > .1)
    left = smooth(.80, .55, soft(S, f @ LUM, np.ones(len(p)), .8)) * smooth(-.030, -.012, hairline(p)) * (1 - smooth(.80, .97, K['ear'])) * smooth(.004, .008, K['dl'])      # painted hair of the source outside of ours
    left = np.clip(soft(S, left, np.ones(len(p)), 1.5) * 2.2, 0, 1); sc = np.maximum(K['scalp'], left); under = soft(S, col.astype(np.float32), (1 - np.clip(sc * 1.2, 0, 1)) * (1 - K['ear']) + 1e-4, 14.); h *= 1 - sc; sc = sc[:, None]; deep_ = (.5 * smooth(.004, .030, hairline(p)) * (1 - K['ear']))[:, None]; col = col * (1 - sc) + (under * (1 + .6 * (Q - 1)) * (1 - deep_) + mean * deep_) * sc      # scalp: plain skin, the hair is drawn below
    ring = np.clip(soft(S, sc[:, 0], np.ones(len(p)), 7.) * 2.2, 0, 1) * smooth(.330, .352, p[:, 1]) * (1 - K['ear']); c_ = col.astype(np.float32); near_ = soft(S, c_, np.ones(len(p)), 3.5); wide_ = soft(S, c_, (1 - np.clip(sc[:, 0] * 1.2, 0, 1)) * (1 - K['ear']) * smooth(.325, .335, p[:, 1]) + 1e-5, 15.)
    fine_ = np.roll(S.picture(np.clip(c_ / np.maximum(near_, 1e-4), .6, 1.5)), int(.066 * size), 0)[S.on]; col = col * np.where(ring[:, None] > 0, np.clip(wide_ / np.maximum(near_, 1e-4), .7, 1.5) ** ring[:, None], 1) * fine_ ** (sc * ring[:, None])      # no step where the hair of the source ended: broad colour of the forehead goes on, small mottling is taken from the middle of the forehead
    lc = (col @ LUM)[:, None]; q = (smooth(.05, .4, K['ear']) * smooth(1.25, 1.7, col[:, 0] / np.maximum(col[:, 1], 1e-4) / (mean[0] / mean[1])))[:, None]; col = col * (1 - q) + lc * .72 * np.array([1.25, .90, .82]) * mean / (mean @ LUM) * q      # inside of the ear: in shade, not red
    k_ = (mean[0] / mean[1]); g_ = np.minimum(col[:, 1], col[:, 0] / (.975 * k_)); col[:, 1] = np.where(K['ear'] < .5, g_, col[:, 1]); b_ = mean[2] / mean[1]; col[:, 2] = np.where((K['ear'] < .5) & (K['lip'] < .3), np.minimum(col[:, 2], col[:, 1] * b_ * 1.07), col[:, 2])      # no green skin and no violet
    q = (.85 * smooth(.15, .6, K['ear']))[:, None]; col = col * (1 - q) + soft(S, col.astype(np.float32), (K['ear'] > .1) + 1e-4, 6.) * q      # the drawn ears have their own folds, which do not lie where ours do
    b_ = np.log(np.maximum(soft(S, f, w_ := (1 - K['lip']) * ~K['inner'] * (1 - np.clip(sc[:, 0], 0, 1)) + 1e-4, 1.8), .02) / np.maximum(soft(S, f, w_, 6.5), .02)) @ np.array([-.4, 1., .4]); b_ = b_ * (1 - K['lip']) * (1 - smooth(.1, .5, K['ear'])) * smooth(.003, .008, K['dl']); b_ = np.clip(b_ * np.clip(.030 / b_[K['face']].std(), .5, 4.), -.075, .075); print('patches of 5 to 20 mm: %.3f' % b_[K['face']].std()); col = col * np.exp(b_[:, None] * np.array([.25, 1., .9]))      # the unevenness of the blood under the skin, as strong as in life; where it lies is taken from the drawn skin
    # along the jaw and under the chin skin has less blood and a cool, faintly blue cast; hair cut short under it adds to that. On dark skin hardly to be seen
    J = np.array([(.0585, .237, .031), (.047, .213, .072), (.022, .199, .112), (0, .196, .121)]); q = p * np.array([1, 1, 1.]); q[:, 0] = ax_ = np.abs(q[:, 0]); d_ = np.full(len(p), 1.)
    for a_, b_ in zip(J[:-1], J[1:]): e_ = b_ - a_; f_ = np.clip((q - a_) @ e_ / (e_ @ e_), 0, 1); d_ = np.minimum(d_, np.linalg.norm(q - a_ - f_[:, None] * e_, axis=1))
    jaw = (gauss(d_, .017) * (1 - K['ear']) * (1 - K['lip']) * (.25 + .75 * dep))[:, None]; col = col * np.array([.925, .985, 1.045]) ** jaw
    # the inside of the nose lies in the dark: neither daylight nor light through the wings gets there
    dark_ = K['inner'] * (p[:, 1] > .250) * (p[:, 1] < .300) * (p[:, 2] > .075) * (ax_ < .024); dark_ = np.clip(soft(S, dark_.astype(np.float32), np.ones(len(p)), .8) * 1.5, 0, 1); col = col * (1 - dark_[:, None] * (1 - np.array([.22, .10, .08])))
    del hue, f, lum, dull, near, l, sc, ring, z, jit, x, y, b_, left, low, q, along, cross, under, deep_, c_, near_, wide_, fine_, lc, g_, d_, f_, jaw, L, band, dx, dy; col = col.astype(np.float32); h = h.astype(np.float32)      # each of them is thirty to ninety megabytes
    thru, ehue = gristle(g, K, r('ears')); thru = thru * (1 - .95 * dark_) * (1 - .92 * np.clip(soft(S, K['lipraw'].astype(np.float32), np.ones(len(p)), 1.) * 1.6, 0, 1)) * (1 - .55 * smooth(.016, .008, K['dl']));      # lips lie on teeth, no sun shines through them, and little through the lids
    pore_ = np.clip(gauss(np.linalg.norm(p - np.array([0, .268, .143]), axis=1), .016) + .45 * gauss(np.linalg.norm(np.stack([ax_, p[:, 1], p[:, 2]], 1) - np.array([.026, .278, .118]), axis=1), .013), 0, 1) * (1 - K['lip']) * ~K['inner']; col = col * np.exp(-(.16 * np.clip(pit - .35, 0, 1.6) * pore_)[:, None] * np.array([.8, 1., 1.05]))      # the pores of nose and inner cheeks are seen as fine darker points more than as holes
    thru = np.clip(thru, .3, 1); col = col * ehue ** (.35 + .35 * dep); rl = r('lips'); col, lh, lr = lips(S, K, col, mean, dep, sk.get('lips', 0) + rl.uniform(-.7, .7), rl); h = h * (1 - .8 * K['lip']) + lh; im = S.picture(col.astype(np.float32)); hm = S.picture(h.astype(np.float32)); rg = S.picture(lr); M = Marks(S, g, K); front = lambda a, b, d: (d > .05) * (b > .19)
    q = r('freckles'); a = sk.get('freckles', 0)
    if a:
        w_ = lambda x_, y_, z_: (z_ > .055) * (y_ > .20) * (.10 + 1.6 * np.exp(-((y_ - .272) / .020) ** 2) + .16 * np.exp(-((y_ - .35) / .03) ** 2))
        for v in M.some(q, int(600 * a), w_): w, b = M.blob(q, v, q.gamma(1.5, .75) + .4, .95); im[w] *= 1 - b[..., None] * (.05 + .42 * q.beta(1.2, 2.4)) * np.array([.42, .86, 1.12])
    q = r('moles'); had = []
    for v in M.some(q, sk.get('moles', 0), lambda x_, y_, z_: (z_ > .0) * (y_ > .13) * (np.hypot(x_ - .032, y_ - .300) > .018) * (np.hypot(x_ * .7, y_ - .233) > .020) * 1.): d = q.uniform(1.3, 3.6); near_ = any(np.linalg.norm(g.V0[v] - o) < .026 for o in had); had.append(g.V0[v]); w, b = M.blob(q, v, d, .3); b = b * (not near_); im[w] *= 1 - b[..., None] * q.uniform(.34, .64) * np.array([.75, .92, 1.]); hm[w] += b * .14 * (q.random() < .2); rg[w] += .03 * b
    q = r('spots')
    for v in M.some(q, sk.get('spots', 0), lambda x_, y_, z_: (z_ > .05) * (y_ > .185) * (.25 + np.exp(-((y_ - .215) / .02) ** 2) + np.exp(-((x_ - .042) / .012) ** 2 - ((y_ - .25) / .02) ** 2) + .7 * np.exp(-((y_ - .35) / .015) ** 2))): d = q.uniform(2.2, 5.); w, b = M.blob(q, v, d, .8); am = q.uniform(.25, .8); im[w] *= 1 + b[..., None] * am * np.array([-.06, -.34, -.30])
    q = r('age spots')
    for v in M.some(q, int(26 * age * sk.get('sun', 1)), lambda x_, y_, z_: (z_ > .02) * (y_ > .22) * (.3 + (x_ > .035))): d = q.uniform(2.5, 8.); w, b = M.blob(q, v, d, .5); im[w] *= 1 - b[..., None] * q.uniform(.08, .26) * np.array([.7, .95, 1.])
    scar = np.zeros_like(hm)
    for t in sk.get('scars', []):      # from, to: millimetres on the model as it comes (x to the own left, y up)
        a_, b_ = np.array(t['from']) / mm, np.array(t['to']) / mm; P = S.picture(p); d = b_ - a_; f_ = np.clip(((P[..., 0] - a_[0]) * d[0] + (P[..., 1] - a_[1]) * d[1]) / (d @ d), 0, 1); e = np.hypot(P[..., 0] - a_[0] - f_ * d[0] - .0006 * np.sin(f_ * 7), P[..., 1] - a_[1] - f_ * d[1]) * mm; scar = np.maximum(scar, .45 * smooth(1.6 * t.get('wide', 1.4), 0, e) * (P[..., 2] > .06) * smooth(0, .12, np.minimum(f_, 1 - f_) + .06))
    pale = mean * 1.35 + .02; im = im * (1 - .32 * scar[..., None]) + pale * .32 * scar[..., None]; hm -= .14 * scar; rg -= .08 * scar
    # inside of nose, mouth, eyelids
    c1 = im[S.on]; inner = K['inner'][:, None]; F = lambda *q: np.array(q, np.float32); mouth = F(.30, .085, .07) * np.float32(min(1, mean[0] / .3)); rim = c1 * F(1.0, .66, .62); c1 = np.where(inner, np.where((K['sock'] > .35)[:, None], mouth, np.where((K['dl'] < .012)[:, None], rim, c1 * F(.55, .36, .34))), c1); c1 = c1 * (1 - .25 * (gauss(K['dl'], .0007) * K['above'])[:, None]).astype(np.float32); im = S.picture(c1)
    if sk.get('heal'): im = heal(im.astype(np.float32), sk['heal'], ~S.on | (S.picture(K['inner'].astype(np.float32)) > .5))
    # hair: brows, what is cropped on the head, what grows on a shaved chin
    bp, bt = brow_hairs(g, S, r('brows'), B); bp *= 1 - .85 * smooth(.2, .6, scar); shade = cv2.GaussianBlur(bp, (0, 0), 9 * size / 2048); im *= 1 - np.clip(shade * .42, 0, .28)[..., None] * F(.85, 1, 1.05); im = im * (1 - bp[..., None]) + browc * bt[..., None] * bp[..., None]; im = im.astype(np.float32); bp = bp.astype(np.float32); del c1, rim, shade, bt
    ha = c.get('hair', {}); rec = (ha.get('recede', 0), ha.get('lower', 0)); seam = ha.get('seam', 1.); mmh = ha.get('mm', 2.5); wave = r('hairline').uniform(.1, 6.3, 3); cards = .006 if ha.get('style') in ('straight', 'coils') else 0; inn = lambda q_: smooth(-.006 + cards, .017 + cards, hairline(q_, rec, wave)) ** 1.5; # under cards of hair (hair.py) what is painted begins further in: it showed at the temples
    parted = lambda e: (1 if seam == 1 else .45) * smooth(.0034 * seam, .0016 * seam, np.abs(e[:, 1] - ha.get('part', .022) - .0011 * np.sin(e[:, 0] * 62 + 1) - .0005 * np.sin(e[:, 0] * 170))) * smooth(EYE_E[2] + .04, EYE_E[2] + .055, e[:, 2]) * smooth(-.052, -.040, e[:, 0] - ha.get('mid', 0))      # nothing is painted along a parting (the line of hair.py's combed): bare skin shows there
    ears = g.G['ears'] > .5; from scipy.spatial import cKDTree; et = cKDTree(g.V0[ears]); dens = lambda q_: inn(q_) * smooth(.0035, .0075, et.query(q_)[0]) * ha.get('dense', 1.) * (.02 + .98 * smooth(-.054, .020, to_engine(q_)[:, 2] - EYE_E[2] - ha.get('low', .018)) ** 2.2 if ha.get('style') == 'fade' else 1) * (1 - parted(to_engine(q_)) if ha.get('style') == 'straight' else 1); crown = np.array([.006, .400, -.035])
    def grow(q_): d = q_ - crown; d = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); return d + np.array([0, -.35, .25])
    if ha.get('mm', 2.5) > 0: cov = strokes(S, g, r('hair'), 260000, dens, grow, mmh * .001, .95).astype(np.float32); cov = np.where(S.on, cov, S.picture(cov[S.on])).astype(np.float32); dd = np.zeros(len(p), np.float32); top = p[:, 1] > .19; dd[top] = dens(p[top]); soft_ = S.picture(dd)
    else: cov = np.zeros((size,) * 2, np.float32); soft_ = cov
    if ha.get('colour') == 'salt': white = strokes(S, g, r('white hair'), 170000, dens, grow, mmh * .001, .95)
    else: white = None
    fill = np.clip((.96 - 1.3 * hairy[0] ** .5) * soft_ * (.95 * soft_ if ha.get('style') == 'fade' else 1) * min(1, mmh / 2.5), 0, .85).astype(np.float32); a = 1 - (1 - cov * .92) * (1 - fill); im = im * (1 - a[..., None]) + hairy * (.75 + .5 * cov[..., None]) * a[..., None]; q_ = to_engine(p)[:, 2] - EYE_E[2] - ha.get('low', .018) if ha.get('style') == 'fade' else None; im = im if q_ is None else im + (F(*ha.get('tip', hairy)) - im) * (.40 * S.picture((smooth(-.002, .014, hairline(p, rec, wave)) * smooth(-.050, -.010, q_) * smooth(.060, .030, q_)).astype(np.float32)))[..., None]      # the cropped sides are as dark as the hair above them
    im = im if white is None else im * (1 - .6 * white[..., None]) + F(.33, .312, .285) * .6 * white[..., None]
    fh = c.get('facial_hair', {}); bd = fh.get('stubble', 0); bcov = np.zeros_like(cov)
    if bd:
        way = lambda q_: np.stack([np.sign(q_[:, 0]) * .25, -np.ones(len(q_)), np.zeros(len(q_))], 1); lipc = cKDTree(p[K['lip'] > .35][::7])
        def bdens(q_): x_, y_, z_ = np.abs(q_[:, 0]), q_[:, 1], q_[:, 2]; line = np.interp(x_, [0, .012, .022, .032, .045, .058, .068, .08], [.2445, .2470, .2400, .2290, .2300, .2520, .2850, .29]); side = smooth(.030, .045, z_) * (x_ > .055) + (x_ <= .055); return bd * smooth(.013, -.008, y_ - line) * smooth(.135, .165, y_) * side * smooth(.0004, .0025, lipc.query(q_)[0]) * (.75 + .25 * smooth(.03, .0, x_)) * smooth(-.0, .02, z_)
        bcov = strokes(S, g, r('beard'), 60000, bdens, way, fh.get('mm', .7) * .001, .8); dd = np.zeros(len(p), np.float32); low_ = (p[:, 1] < .30) & (p[:, 1] > .12); dd[low_] = bdens(p[low_]); bf = S.picture(dd); im = im * (1 - np.clip(bf / bd, 0, 1)[..., None] * [.13, .085, .045]); a = 1 - (1 - bcov * .8) * (1 - .32 * bf); im = im * (1 - a[..., None]) + (hairy * 1.3 + .05 * mean) * a[..., None]
    deep = np.clip(1 - .8 * bp - .6 * np.maximum(soft_ * .8, cov) - .4 * bcov, 0, 1) * S.picture(thru); write('%s/%s_c.jpg' % (out, n0), b8(srgb(im.astype(np.float32)))[..., ::-1], 92); write('%s/%s_h.jpg' % (out, n0), b8(deep), 88)
    shine = sk.get('shine', 0); rg = rg - S.picture((.30 * gauss(K['dl'] - .0005, .0005) * (1 - K['above']) * ~K['inner']).astype(np.float32)) + S.picture((K['oily'] * -.05 * shine + .03 * age).astype(np.float32)) + .26 * soft_ + .12 * bp + .08 * S.picture(K['ear'].astype(np.float32)) + .36 * S.picture(dark_.astype(np.float32)); hm = hm + .05 * bp + .10 * cov; hs = cv2.resize(cv2.GaussianBlur(hm, (0, 0), .7), (size // 2, size // 2), interpolation=cv2.INTER_AREA); nx, ny = slopes(S, to_engine(g.V0), hs); write('%s/%s_n.jpg' % (out, n0), b8(np.stack([nx * .5 + .5, ny * .5 + .5, np.clip(.5 + cv2.resize(rg, hs.shape[::-1], interpolation=cv2.INTER_AREA) / .6, 0, 1)], -1))[..., ::-1], 92); print(n0, 'mean', np.round(im[S.on][K['face']].mean(0), 3), zones(K, (im[S.on] / mean).astype(np.float32)))
def main(model, body, skins, scan, out, *people, size=2048, fine=4096):
    from gnm_wear import Drawn, Scan, wear; from gnm_shape import controls
    g = Gnm(model); laid = []; g.look = {}
    for o in (Drawn(body), Scan(scan + '/head.OBJ')): Y = wear(g, o); laid.append((o, Y, vnormals(Y, g.T)))
    wake(g); g.N0 = vnormals(g.V0, g.T); V = to_engine(g.V); S = Sheet(g, V, size); (uv, far), (suv, sfar) = (o.uv(S.at(Y).astype(float), S.at(N).astype(float)) for o, Y, N in laid); K = relief(g, S); p = S.at(g.V0); K['p'] = p; ax = np.abs(p[:, 0]); K['inner'] = (S.at((g.G['skin_exterior'] > .5) * 1.) < .5) | (K['sock'] > .35); K['scalpzone'] = smooth(.26, .33, p[:, 1] + .12 * smooth(.06, .0, p[:, 2])) * (1 - smooth(.15, .4, K['ear']))
    K['face'] = (p[:, 2] > .07) & (p[:, 1] > .20) & (p[:, 1] < .352) & (ax < .062) & (K['lip'] < .1) & (K['dl'] > .004) & ~K['inner']; spot = lambda a, r_: gauss(np.linalg.norm(np.stack([ax, p[:, 1], p[:, 2]], 1) - np.array(a), axis=1), r_)
    K['scalp'] = smooth(-.012, .004, hairline(p)) * (1 - smooth(.1, .4, K['ear'])); K['hairy'] = smooth(-.004, .004, hairline(p)) * (1 - smooth(.1, .4, K['ear'])); K['under'] = np.clip(spot((.030, .284, .112), .008) + .7 * spot((.022, .288, .110), .006), 0, 1); K['lid'] = np.clip(spot((.031, .309, .113), .008) + spot((.040, .306, .108), .006), 0, 1); K['oily'] = np.clip(spot((0, .268, .145), .014) + spot((0, .345, .118), .03) + spot((0, .20, .128), .012), 0, 1)
    # where blood runs near below: nose, the middle of the cheeks, ears, chin; the forehead is yellower, the lower lids bluish. Soft places of the anatomy, the grain in them is that of the source
    z_ = lambda m, t: np.array(t) ** m[:, None]; K['blood'] = (z_(np.clip(spot((0, .268, .143), .013) + spot((.014, .262, .126), .009), 0, 1), (1.06, .895, .875)) * z_(np.clip(spot((.044, .264, .108), .021) + .4 * spot((.030, .250, .118), .014), 0, 1), (1.065, .915, .875)) * z_(smooth(.3, .9, K['ear']), (1.07, .87, .85)) * z_(spot((0, .203, .128), .014), (1.03, .97, .95)) * z_(np.clip(K['fore'], 0, 1), (.99, 1.01, .94)) * z_(K['under'], (.965, .97, 1.02)) * z_(K['lid'], (1.03, .93, .925))).astype(np.float32)
    for k in K: K[k] = K[k].astype(np.float32) if getattr(K[k], 'dtype', None) == np.float64 else K[k]      # some forty fields of four million places
    uv, far, suv, sfar = (a.astype(np.float32) for a in (uv, far, suv, sfar))
    H, Q, big = scanned(S, K, suv, sfar, scan, size if people else fine); q = cv2.resize(Q, (size, size), interpolation=cv2.INTER_AREA)[S.on]; del Q; pit = np.clip(-cv2.resize(H, (size, size), interpolation=cv2.INTER_AREA)[S.on], 0, 2.5)
    if not people:
        R = np.clip(K['R'] + .07 * (pit - .3), .1, .9); H, lost = tamed(K, H * DEPTH, big); H = H  * (1 - .8 * big(K['hairy'])) + big(K['h']); nx, ny = slopes(S, V, H); del H; print('mean slope on the face %.3f' % np.hypot(nx, ny)[big((p[:, 2] > .09) & (p[:, 1] > .22) & (p[:, 1] < .30) & ~K['inner'] & (K['lip'] < .1)) > .9].mean()); write(out + '/skin_n.jpg', b8(np.stack([nx * .5 + .5, ny * .5 + .5, np.clip((big(R) ** 4 + np.minimum(lost, .03) * .6) ** .25, .1, .9)], -1))[..., ::-1], 92); write(out + '/fine_0eye_n.jpg', b8(eye())[..., ::-1]); write(out + '/fine_1hair_n.jpg', b8(hairsheet())[..., ::-1], 95); return
    del H, big, suv, sfar; src = {os.path.basename(d): os.path.join(d, f) for q_ in skins.split(':') for d, _, fs in os.walk(q_) for f in fs if f.endswith('.png') and 'NRM' not in f and 'SPEC' not in f}; many = layout(S, K, uv, far, [src[n] for n in LAYOUT]); print('mean of them', zones(K, many))
    for f in people: person(g, S, K, src, None, uv, far, q, pit, many, controls(f), out)
LAYOUT = ('young_caucasian_male', 'middleage_caucasian_female', 'middleage_asian_male', 'young_asian_male', 'onlytheghosts_young_eurasian_female', 'toigo_light_skin_male_freckles')
if __name__ == '__main__': half = '--half' in sys.argv; main(*[a for a in sys.argv[1:] if a != '--half'], **(dict(size=1024) if half else {}))
