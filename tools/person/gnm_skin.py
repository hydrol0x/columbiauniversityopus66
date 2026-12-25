#!/usr/bin/env python3
"""Skin, eyes and fine hair of the heads of gnm.py.
usage: gnm_skin.py gnm_head.npz BODY.npz SKINS[:SKINS] SCAN assets/person/face
BODY: MakeHuman's body as body.py reads it. SKINS: folders with its skins (PNG, CC0). SCAN: folder with head.OBJ, bump.png and lambertian.jpg of 'Infinite, 3D Head Scan' by Lee Perry-Smith (CC BY 3.0; docs/licences/InfiniteHeadScan.txt).
Broad colour comes from the skins drawn for MakeHuman's body, every tone from a source of its own; the light still in them is divided out. Pores, fine lines and the finest change of colour come from the scan, mirrored, only what is smaller than some 3 mm. gnm_wear.py lays both on. Gloss and the hairs of the brows are painted by places on the model itself.
skin_NAME_c/h: colour, and how much light goes under the skin there; skin_n: normal x, y, roughness (twice as fine); fine_*: eye (light of the iris, its inner colour, veins), hairs of lashes and brows"""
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
def relief(g, S, seed=1):
    """the few lines that belong to the shape (folds of lids, forehead and neck, mm), roughness by region, and what lies where, for every pixel; no colour"""
    p = S.at(g.V); x, y, z = p.T; ax = np.abs(x); F = {k: S.at(v) for k, v in fields(g, ['upper_lip', 'lower_lip', 'mouth_sock']).items()}; ear = S.at(fields(g, ['ears'], 8)['ears']); E = g.V[np.unique(g.T[g.on('skin_exterior')])]; at = lambda a, b: E[np.argmin((E[:, 0] - a) ** 2 + (E[:, 1] - b) ** 2 - .02 * E[:, 2])]; W = lambda a, r: gauss(np.sqrt((ax - a[0]) ** 2 + (y - a[1]) ** 2 + (z - a[2]) ** 2), r)
    up, lo, ca, cb = margins(g, 1); edge = np.concatenate([(lambda l: np.stack([np.interp(np.linspace(0, len(l) - 1, 400), np.arange(len(l)), l[:, k]) for k in range(3)], 1))(g.V[np.r_[ca, i, cb]]) for i in (up, lo)]); from scipy.spatial import cKDTree; ap = np.stack([ax, y, z], 1); near = ap[:, 1] > .27; dl = np.full(len(p), .05); dl[near] = np.minimum(cKDTree(edge).query(ap[near])[0], .05); above = y > np.interp(ax, g.V[lo, 0], (g.V[lo, 1] + np.interp(g.V[lo, 0], g.V[up, 0], g.V[up, 1])) / 2)
    lids = gauss(dl, .0075); tip = W(at(0, .268), .013); wing = W(at(.015, .264), .010); bridge = W(at(0, .290), .012); cheek = W(at(.046, .262), .024); chin = W(at(0, .196), .014); fore = np.clip(W(at(0, .352), .040) + W(at(.035, .348), .03), 0, 1); lip = smooth(.25, .75, np.clip(F['upper_lip'] + F['lower_lip'] + F['mouth_sock'], 0, 1)); neck = 1 - smooth(.165, .205, y + .25 * (z - .06)); h = np.zeros(len(p))
    for k, (yy, am) in enumerate(((.170, .12), (.146, .10), (.158, .04))): h -= am * gauss(y - yy - .20 * (ax ** 2) / .06 - .0016 * noise(p, 14, 90 + k), .0009) * smooth(.0, .035, z) * (.55 + .45 * smooth(-.5, .4, noise(p, 18, 94 + k)))
    R = .515 + .04 * np.clip(cheek, 0, 1) - .035 * fore - .085 * np.clip(tip + .7 * wing + .6 * bridge, 0, 1) - .04 * chin + .06 * lids + .08 * neck; R = R * (1 - lip) + lip * .37; R = np.where(F['mouth_sock'] > .5, .18, R); wet = gauss(dl, .0005) * ~above; R = R * (1 - wet) + .24 * wet
    q = BROW['x']; hw = np.interp(ax, q, BROW['w']); by = np.abs(y - np.interp(ax, q, BROW['y'])) / hw; brow = smooth(4.0, 2.6, by) * smooth(q[0] - .006, q[0], ax) * smooth(q[-1] + .016, q[-1] + .008, ax)
    beard = np.maximum(smooth(.262, .245, y) * smooth(.135, .165, y) * smooth(.0, .03, z), smooth(.052, .060, ax) * smooth(.30, .28, y) * smooth(.02, .035, z)) * (1 - lip); return dict(p=p, h=h, R=np.clip(R, .1, .9), lip=lip, sock=F['mouth_sock'], ear=ear, dl=dl, above=above, brow=brow, beard=beard, neck=neck, fore=fore, below=gauss(x, .013) * smooth(.236, .242, y) * smooth(.262, .254, y) * (1 - lip), corner=np.minimum(np.linalg.norm(ap - g.V[ca], axis=1), np.linalg.norm(ap - g.V[cb], axis=1)))
# Skins drawn for MakeHuman's body, given away by their makers (CC0, docs/licences/MakeHuman-skins.txt): the picture, the mean light it throws back on the face (linear), hair, and how much of the slow change of hue over it is taken out (the dark ones were lit by lamps of two colours)
TONES = dict(light=('young_lightskinned_male_diffuse', (.445, .282, .190), (.050, .033, .023), .48), olive=('young_lightskinned_male_diffuse3', (.335, .205, .130), (.018, .014, .011), .65), brown=('young_darkskinned_female_diffuse', (.190, .102, .060), (.014, .011, .010), .8), dark=('young_darkskinned_male_diffuse', (.092, .050, .030), (.012, .010, .009), .85))
linear = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4).astype(np.float32); LUM = np.array([.2126, .7152, .0722], np.float32)
def take(im, u, v):
    """the picture im (rows, columns, colours) at places u, v from 0 to 1"""
    n, w = len(u), 4096; m = -(-n // w) * w; f = lambda x, k: np.pad((x * k - .5).astype(np.float32), (0, m - n)).reshape(-1, w); return cv2.remap(im, f(u, im.shape[1]), f(v, im.shape[0]), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).reshape(-1, im.shape[2])[:n]
def soft(S, x, w, mm):
    """x blurred over the skin by so many millimetres, counting each place by w"""
    k = mm / 297 * S.size; d = max(1, int(k / 6)); f = lambda a: cv2.GaussianBlur(cv2.resize(a, None, fx=1 / d, fy=1 / d, interpolation=cv2.INTER_AREA), (0, 0), k / d); back = lambda a: cv2.resize(a, (S.size, S.size), interpolation=cv2.INTER_LINEAR); q = np.zeros((S.size, S.size) + x.shape[1:], np.float32); q[S.on] = x * w.reshape((-1,) + (1,) * (x.ndim - 1)); m = np.zeros((S.size, S.size), np.float32); m[S.on] = w; a, b = f(q), f(m); return back(a / np.maximum(b, 1e-6).reshape(b.shape + (1,) * (x.ndim - 1)))[S.on]
def borrow(S, K, uv, far, path, mean, hairy, even):
    """colour of a drawn skin for every pixel, without the light that was in the photographs it was drawn from. -> colour, how much hair of the scalp"""
    c = np.maximum(take(linear(cv2.imread(path)[..., ::-1].astype(np.float32) / 255), uv[:, 0], uv[:, 1]), .0005); p = K['p']; inner = K['inner']
    good = ((far < .004) | (K['ear'] > .3) & (far < .009)) & ~inner; c0 = soft(S, c, good + 1e-5, 2.5); a = smooth(.6, .95, soft(S, good * 1., np.ones(len(p)), .5)) * good; c = c * a[:, None] + c0 * (1 - a[:, None])
    L = c @ LUM; face = (p[:, 2] > .07) & (p[:, 1] > .20) & (p[:, 1] < .352) & (np.abs(p[:, 0]) < .062) & (K['lip'] < .1) & (K['dl'] > .004) & good; m = np.median(L[face])
    if even > .6:      # dark skin shines: grey and blue light from its surface lies over its own colour. Each pixel is so much of the one and so much of the other
        q = c[face] / L[face][:, None]; red = q[:, 0] - q[:, 2]; own = np.median(q[red > np.quantile(red, .70)], axis=0); shine = np.array([.86, 1.02, 1.22]); shine = shine / (shine @ LUM); A = np.stack([own, shine], 1); w_ = np.array([1., 1., 1.]) / own; x = c * w_ @ np.linalg.pinv(A * w_[:, None]).T; over = np.clip(x[:, 1], 0, .8 * L) * smooth(.30, .55, L / m); over = np.where(K['ear'] > .3, over * .6, over); c = np.maximum(c - over[:, None] * shine * .85, .0005).astype(np.float32); L = c @ LUM; m = np.median(L[face])
    temple = smooth(.056, .064, np.abs(p[:, 0])) * smooth(.255, .275, p[:, 1]) * (1 - smooth(.5, .9, K['ear'])) * (even > .6); hair = np.maximum(K['scalpzone'], temple) * smooth(*((1.0, .68) if even < .6 else (.62, .28)), soft(S, L, good + 1e-5, 5.) / m)
    # The light in it: what changes over 2 cm and more nearly all, sheen and shadow over some millimetres by a part; all colours by one factor, so the red stays
    w = good * (1 - K['lip']) * np.clip(1 - 1.5 * hair, .001, 1) * smooth(.002, .005, K['dl']) * (1 - smooth(.2, .5, K['ear'])) + 1e-5; broad = soft(S, L, w, 20.); mid = soft(S, L, w, 4.) / broad; keep = (1 - .85 * K['scalpzone']) * np.clip(1 - hair, 0, 1) * (1 - K['lip'] * .6); f = (m / broad) ** (.8 * keep); f *= np.where(mid < 1, np.maximum(mid, .5) ** -.28, np.maximum(mid, .5) ** -.75) ** ((1 - K['lip']) * (1 - .8 * hair) * (1 - .5 * smooth(.2, .5, K['ear']))); c = c * f[:, None]; t = soft(S, c / (c @ LUM)[:, None], w, 16.); t0 = np.median((c / (c @ LUM)[:, None])[face], axis=0); c *= (t0 / np.maximum(t, .05)) ** ((even + (1 - even) * K['neck']) * (1 - smooth(.4, .9, hair)) * (1 - .5 * K['lip']))[:, None]
    for q, mm in ((K['neck'] * (1 - hair), 7.), (K['below'], 5.)): near = soft(S, c, w, mm); c *= 1 - .75 * q[:, None] * (1 - np.clip(soft(S, c, w * (1 - .98 * K['below']), 22.) / near, .6, 1.6))      # red bands of the neck, the shadow of the nose on the lip
    if even > .6: l = np.maximum(c @ LUM, 1e-4)[:, None]; c = l * soft(S, c / l, good * (1 - K['lip'] * .9) + 1e-4, 1.6)      # the red and green grain of a strongly packed picture
    if even > .6: e = K['ear'] > .6; c *= (1 + (min(1., .95 * np.median(c[face] @ LUM) / np.median(c[e] @ LUM)) - 1) * smooth(.1, .5, K['ear']))[:, None]      # their ears were drawn too light
    c *= np.array(mean) / c[face].mean(0); lum = (c @ LUM)[:, None]; lip = np.array([1.12, .84, .86]); lip = lip / (lip * np.array(mean) @ LUM) * mean; q = K['lip'][:, None] * (.30 + .5 * (even - .45)); c = c * (1 - q) + lum * lip * q      # lips: their own light and dark, the hue between that of the source and that of the skin with more blood in it
    if even > .6:      # the cropped hair is painted anew: fine even stubble that thins out towards the edge; that of the source is in blots
        hs = smooth(.10, .90, soft(S, hair, np.ones(len(p)), 6.)); w = (1 - hair) ** 4 * good * (1 - K['ear']) + 1e-4; near = soft(S, c, w, 12.); sure = smooth(.02, .3, soft(S, w, np.ones(len(p)), 12.))[:, None]; under = near * sure + np.array(mean) * .8 * (1 - sure); n = noise(p, .00050, 21) + .6 * noise(p, .00030, 22); n /= n.std(); cov = smooth(-1.1, 1.1, n + 4.4 * hs - 2.5) * smooth(0, .10, hs); a = np.maximum(K['scalpzone'] * smooth(.0, .06, np.maximum(hs, hair)), temple); new = under * (1 - .90 * cov[:, None]) + np.array(hairy) * 1.1 * .90 * cov[:, None]; return (c * (1 - a[:, None]) + new * a[:, None]).astype(np.float32), (hs * a).astype(np.float32)
    q = K['scalpzone'][:, None] * smooth(.02, .5, hair)[:, None] * .75; h = np.array(hairy) / (np.array(hairy) @ LUM); return (c * (1 - q) + lum * (h * .5 + .5 * np.array(mean) / (np.array(mean) @ LUM)) * q).astype(np.float32), hair
def scanned(S, K, uv, far, folder, size):
    """the finest relief (mm) and colour (factors) of scanned skin, size x size; nothing in it is broader than some 3 mm, and single marks are held down, so no face can be read in it"""
    M = cv2.resize(S.picture(uv), (size, size), interpolation=cv2.INTER_LINEAR) if size != S.size else S.picture(uv); big = lambda x: cv2.resize(S.picture(np.asarray(x, np.float32)), (size, size), interpolation=cv2.INTER_LINEAR); look = lambda im: cv2.remap(im, M[..., 0] * im.shape[1] - .5, M[..., 1] * im.shape[0] - .5, cv2.INTER_CUBIC)
    good = big(smooth(.006, .003, far) * smooth(.0010, .0022, K['dl']) * smooth(.003, .006, K['corner']) * (1 - smooth(.05, .25, K['ear'])) * (1 - K['sock']) * (1 - K['brow']) * ~K['inner'] * (1 - .78 * smooth(.034, .022, K['dl'])))      # round the eyes little of it: the creases there are one person's own
    b = cv2.imread(folder + '/bump.png', cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535; px = b.shape[0] / 4096 / .118; hp = b - cv2.GaussianBlur(b, (0, 0), .85 * px); hp = cv2.GaussianBlur(hp, (0, 0), .8); n = b.shape[0] // 4; long_ = cv2.GaussianBlur(hp[:n], (0, 0), sigmaX=3.2 * px, sigmaY=.22 * px); size_ = np.sqrt(cv2.GaussianBlur(np.minimum(np.abs(hp[:n]), .02) ** 2, (0, 0), 5 * px)); g_ = cv2.GaussianBlur(np.abs(long_), (0, 0), .5 * px) / np.maximum(size_, 1e-5); hp[:n] = (hp[:n] - long_) / (1 + (g_ / .30) ** 4); del long_, size_, g_      # the furrows of that forehead go, only its fine net stays
    rms = np.sqrt(cv2.GaussianBlur(np.minimum(np.abs(hp), .02) ** 2, (0, 0), 5 * px)); h = look(hp); r = np.maximum(look(rms), 1e-5); del b, hp, rms; h = r * 1.9 * np.tanh(h / (1.9 * r)); unit = float(np.median(r[good > .8])); level = np.clip(r / unit, .45, 1.5) ** .6; h = h / r * level * good; del r
    c = linear(cv2.imread(folder + '/lambertian.jpg')[..., ::-1].astype(np.float32) / 255); px = c.shape[0] / 4096 / .118; l = c @ LUM; dark = np.minimum(l, cv2.GaussianBlur(l, (0, 0), 1.2 * px) * 1.04) / l; c = c * dark[..., None]; q = c / cv2.GaussianBlur(c, (0, 0), 1.7 * px); t = q @ LUM; q = np.clip(q / t[..., None], .955, 1.045) * (1 + .11 * np.tanh((t - 1) / .11))[..., None]; q = look(q.astype(np.float32)); q = 1 + (q - 1) * (good * (1 - .72 * big(K['beard'])))[..., None]; return h, q, big
def slopes(S, V, h):
    """normals of a height (mm, picture of any size) over the true surface, against the tangents gnm.py gives every corner"""
    P = cv2.resize(S.picture(S.at(V) * 1000), h.shape[::-1], interpolation=cv2.INTER_LINEAR); r = 5 * h.shape[0] // S.size | 1; du = lambda a: cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3, scale=.125); dv = lambda a: cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3, scale=.125); Pu, Pv = cv2.blur(du(P), (r, r)), cv2.blur(dv(P), (r, r)); del P; hu, hv = du(h), dv(h); lu = np.linalg.norm(Pu, axis=2); T = Pu / np.maximum(lu, 1e-6)[..., None]; k = (Pv * T).sum(2); lb = np.linalg.norm(Pv - T * k[..., None], axis=2); gx = hu / np.maximum(lu, 1e-3); gy = (hv - gx * k) / np.maximum(lb, 1e-3); s = 1 / np.sqrt(1 + gx * gx + gy * gy); edge = cv2.resize(cv2.erode(S.on.astype(np.uint8), np.ones((5, 5))), h.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0; return np.where(edge, -gx * s, 0), np.where(edge, -gy * s, 0)
def write(path, im, q=93): ok, b = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111]); open(path + '.new', 'wb').write(b.tobytes()); os.replace(path + '.new', path); print(os.path.basename(path), len(b) // 1024, 'KB')
b8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
def brow_hairs(g, S, r):
    """-> how much of each pixel the hairs of the brows cover, and how light they are there: many fine ones, some strong, of two shades, thinning out and standing up at the inner end"""
    cov = np.zeros((S.size,) * 2, np.float32); tone = np.ones_like(cov); k0 = S.size / 2048
    for side in (1, -1):
        for n, wide, ln, sd, dark, shade in ((800, (.28, .55), .0050, .62, .55, 1.7), (700, (.30, .60), .0060, .55, .65, 1.0), (620, (.40, .75), .0070, .50, .80, .8), (300, (.35, .65), .0068, .48, .75, 1.9), (240, (.65, 1.0), .0078, .40, .90, .75), (420, (.25, .45), .0032, 1.0, .45, 1.4)):
            t = r.random(n); h = np.clip(r.normal(0, sd, n), -1.9, 1.7); X = np.interp(t, np.linspace(0, 1, 6), BROW['x']) + r.normal(0, .0016, n) * (1 - t); hw = np.interp(X, BROW['x'], BROW['w']); Y = np.interp(X, BROW['x'], BROW['y']) + h * hw; keep = r.random(n) < np.interp(t, [0, .08, .20, .38, .85, 1], [.10, .26, .60, .92, .88, .45]); dx, dy = browdir(t, h); an = r.normal(0, 1, n) * np.interp(t, [0, .25, 1], [.42, .24, .18]); d = np.stack([dx * np.cos(an) - dy * np.sin(an), dx * np.sin(an) + dy * np.cos(an)], 1) * [side, 1]; l = ln * np.interp(t, [0, .2, .7, 1], [.7, .95, 1., .75]) * r.uniform(.45, 1.2, n)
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
DEPTH = .032      # mm: how far the pores of the scan go up and down, by the middle of the face
def main(model, body, skins, scan, out, size=2048, fine=4096):
    from gnm_wear import Drawn, Scan, wear
    g = Gnm(model); laid = []
    for o in (Drawn(body), Scan(scan + '/head.OBJ')): Y = wear(g, o); laid.append((o, Y, vnormals(Y, g.T)))
    wake(g); V = to_engine(g.V); S = Sheet(g, V, size); (uv, far), (suv, sfar) = (o.uv(S.at(Y).astype(float), S.at(N).astype(float)) for o, Y, N in laid); K = relief(g, S); p = K['p']; K['inner'] = (S.at((g.G['skin_exterior'] > .5) * 1.) < .5) | (K['sock'] > .35); K['scalpzone'] = smooth(.26, .33, p[:, 1] + .12 * smooth(.06, .0, p[:, 2])) * (1 - smooth(.15, .4, K['ear']))
    r = np.random.default_rng(3); bp, bt = brow_hairs(g, S, r); brow = bp[S.on]; bt = bt[S.on][:, None]; shade = cv2.GaussianBlur(bp, (0, 0), 9 * size / 2048)[S.on]; names = {os.path.splitext(f)[0]: os.path.join(d, f) for q in skins.split(':') for d, _, fs in os.walk(q) for f in fs if f.endswith('.png')}; H, Q, big = scanned(S, K, suv, sfar, scan, fine); q = cv2.resize(Q, (size, size), interpolation=cv2.INTER_AREA)[S.on]; del Q; pit = np.clip(-cv2.resize(H, (size, size), interpolation=cv2.INTER_AREA)[S.on], 0, 2.5); hh = np.zeros(len(p))
    for name, (src, mean, hairy, even) in TONES.items():
        c, hair = borrow(S, K, uv, far, names[src], mean, hairy, even); hh = np.maximum(hh, hair); c = c * (1 + (q - 1) * (1 - hair[:, None])) * (1 - .045 * pit * (1 - hair))[:, None]; inner = K['inner'][:, None]; mouth = np.array([.30, .085, .07]) * min(1, mean[0] / .3); rim = c * [1.0, .66, .62]; c = np.where(inner, np.where((K['sock'] > .35)[:, None], mouth, np.where((K['dl'] < .012)[:, None], rim, c * [.55, .36, .34])), c); c *= 1 - .25 * (gauss(K['dl'], .0007) * K['above'])[:, None]
        c *= 1 - np.clip(shade * .42, 0, .28)[:, None] * [.85, 1, 1.05]; c = c * (1 - brow[:, None]) + np.array(hairy) * bt * brow[:, None]; deep = np.clip(1 - .8 * brow - .55 * hair, 0, 1); write('%s/skin_%s_c.jpg' % (out, name), b8(srgb(S.picture(c)))[..., ::-1]); write('%s/skin_%s_h.jpg' % (out, name), b8(S.picture(deep)))
    R = np.clip(K['R'] + hh * .14 + brow * .12 + .06 * (pit - .3) * (1 - hh), .1, .9); H = H * DEPTH * (1 - .5 * big(K['beard'] * .6 + K['neck'] * .4 + K['fore'] * .55)) * (1 - big(hh)) + big(K['h'] + .05 * brow); nx, ny = slopes(S, V, H); del H
    print('mean slope on the face %.3f' % np.hypot(nx, ny)[big((p[:, 2] > .09) & (p[:, 1] > .22) & (p[:, 1] < .30) & ~K['inner'] & (K['lip'] < .1)) > .9].mean()); write(out + '/skin_n.jpg', b8(np.stack([nx * .5 + .5, ny * .5 + .5, big(R)], -1))[..., ::-1], 92); write(out + '/fine_0eye_n.jpg', b8(eye())[..., ::-1]); write(out + '/fine_1hair_n.jpg', b8(hairsheet())[..., ::-1], 95)
if __name__ == '__main__': main(*sys.argv[1:6])
