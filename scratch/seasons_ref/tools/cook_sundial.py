"""The Class of 1885 sundial on College Walk (McKim, Mead and White; bronzes by W. O. Partridge): writes assets/models/sundial.mdl.   python3 tools/cook_sundial.py [OUTDIR]
Measured from the 4K films (Dec 2021, Oct 2023) and the lidar: drum 8 ft across and 38 cm high, ring of eight stones 12 ft across and 22 cm high, on a block 3.68 m square whose south face stands free
over the steps and carries the inscription. Twelve reliefs (Partridge's hours of the day: the torches of the morning face Low, then Increase of the Dawn, Chanticleer, Sun Rise, Love Awakening ... in the sense of the sun)
alternate with twelve rosettes, each in a sunk panel. Every relief is sculpted here as a height field (centimetres), cut out along its outline and laid on the drum. Origin: axis of the drum, top of the block. North is +Y.
Vertex bytes: colour = tint; ex[0] 128; ex[2] occlusion; ex[3] kind: 0 stone, 85 green bronze, 170 worn dark plate, 255 mortar (shaders/stone.glsl, sundial())."""
import os, re, sys, math, struct, zlib, cv2, numpy as np
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets/models"); PI = math.pi
_e = re.sub(r"//[^\n]*", "", open(os.path.join(ROOT, "src/world.h")).read()); _e = _e[_e.index("enum Mat"):]; _e = _e[_e.index("{") + 1:_e.index("}")]; IDS = {}; _n = 0
for _t in [t.strip() for t in _e.split(",") if t.strip()]: _k = _t.split("=")[0].strip(); _n = IDS["LAYERS"] if "=" in _t else _n; IDS[_k[2:]] = _n; _n += 1
R1, R2, H1, H2, RD, RI, A, B0, B1 = 1.22, 1.83, .221, .605, .518, .255, 1.84, -1.90, 2.08         # drum, ring, their tops, middle disc and its inner circle, the block: half width, south and north edge
STONE, GREEN, PLATE, MORTAR = 0, 85, 170, 255
rng = np.random.default_rng(1885)

# ---- triangle soup --------------------------------------------------------------------------------------------------------------
class Soup:
    def __init__(s): s.P, s.N, s.C, s.A, s.K, s.T, s.n = [], [], [], [], [], [], 0
    def add(s, P, N, T, C=(255, 255, 255), ao=1., kind=0):
        P = np.asarray(P, float).reshape(-1, 3); k = len(P); s.P.append(P); s.N.append(np.asarray(N, float).reshape(-1, 3)); s.C.append(np.broadcast_to(np.asarray(C, float), (k, 3))); s.A.append(np.broadcast_to(np.asarray(ao, float), (k,))); s.K.append(np.full(k, kind)); s.T.append(np.asarray(T, int).reshape(-1, 3) + s.n); s.n += k
    def pack(s):
        P, N, C, Q, K, T = (np.concatenate(x) for x in (s.P, s.N, s.C, s.A, s.K, s.T)); n = np.clip(np.round(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) * 511), -511, 511).astype(np.int32) & 1023
        r = np.zeros(len(P), np.dtype([("p", "<f4", 3), ("n", "<u4"), ("uv", "<f4", 2), ("c", "u1", 3), ("m", "u1"), ("e", "u1", 4)])); r["p"] = P; r["n"] = (n[:, 0] | n[:, 1] << 10 | n[:, 2] << 20).astype(np.uint32); r["c"] = np.clip(C, 0, 255); r["m"] = IDS["SUNDIAL"]; r["e"][:, 0] = 128; r["e"][:, 2] = np.clip(Q * 255, 8, 255); r["e"][:, 3] = K
        u, inv = np.unique(r, return_inverse=True); t = inv.reshape(-1)[T].astype("<u4"); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return u, t, float(np.linalg.norm(P, axis=1).max())
def write(name, lods, dist):
    body = b""; rad = 0; c = []
    for s in lods: v, t, r = s.pack(); rad = max(rad, r); c.append((len(t), len(v))); body += struct.pack("<ii", len(v), t.size) + v.tobytes() + t.tobytes()
    d = list(dist) + [1e9] * 3; raw = struct.pack("<iffffii", len(lods), rad, d[0], d[1], d[2], 1, 1) + struct.pack("<i", 0) + body; raw += b"\0" * (-len(raw) % 32); a = np.frombuffer(raw, np.uint8).reshape(-1, 32); dl = np.diff(a.astype(np.int16), axis=0, prepend=np.zeros((1, 32), np.int16)).astype(np.uint8)
    f = os.path.join(OUT, name + ".mdl"); open(f, "wb").write(struct.pack("<II", len(raw), 32) + zlib.compress(dl.T.tobytes(), 9)); print(f"MODEL {name}: triangles, vertices {c}, radius {rad:.2f}, {os.path.getsize(f) // 1024} KB")
def grid(S, P, ao=1., C=(255, 255, 255), kind=0, crease=32, close=False):
    """P (U,V,3), normal dP/du x dP/dv; shading normals split where neighbouring quads turn by more than crease degrees"""
    P = np.asarray(P, float); U, W = P.shape[:2]; U2 = U if close else U - 1; Q = P if not close else np.concatenate([P, P[:1]]); a, b, c, d = Q[:-1, :-1], Q[1:, :-1], Q[1:, 1:], Q[:-1, 1:]; F = np.cross(c - a, d - b); L = np.linalg.norm(F, axis=2, keepdims=True); F = F / np.maximum(L, 1e-12); cs = math.cos(math.radians(crease))
    corners = [(0, 0), (1, 0), (1, 1), (0, 1)]; V = np.stack([a, b, c, d], 2); N = np.zeros_like(V); ao = np.broadcast_to(np.asarray(ao, float), (U, W)); ao = ao if not close else np.concatenate([ao, ao[:1]]); AO = np.stack([ao[:-1, :-1], ao[1:, :-1], ao[1:, 1:], ao[:-1, 1:]], 2)
    ok = L[..., 0] > 1e-12
    for k, (cu, cv) in enumerate(corners):
        for du in (0, 1):
            for dv in (0, 1):
                iu = np.arange(U2) + (du if cu else -du); iv = np.arange(W - 1) + (dv if cv else -dv); inside = np.ones((U2, W - 1), bool)
                if close: iu %= U2
                else: inside &= ((iu >= 0) & (iu < U2))[:, None]; iu = np.clip(iu, 0, U2 - 1)
                inside &= ((iv >= 0) & (iv < W - 1))[None]; iv = np.clip(iv, 0, W - 2); G = F[iu][:, iv]; w = inside & ok[iu][:, iv] & ((G * F).sum(2) > cs); N[:, :, k] += G * w[..., None]
    n = U2 * (W - 1); T = (np.arange(n)[:, None] * 4 + np.array([[0, 1, 2, 0, 2, 3]])).reshape(-1, 3); S.add(V.reshape(-1, 3), N.reshape(-1, 3), T, C, AO.reshape(-1), kind)
def noise1(t, k, seed):                       # periodic wavy line round the drum, about -1..1
    r = np.random.default_rng(seed); return sum(r.normal() * np.cos(q * t + r.uniform(0, 6.28)) for q in range(max(1, k // 2), k + 1)) / math.sqrt((k - max(1, k // 2) + 1) / 2) * .5

# ---- sculpting: height fields in centimetres -------------------------------------------------------------------------------------
RES = .05
class Relief:
    def __init__(s, w=11.5, h=12.5): s.x = np.arange(-w, w + RES / 2, RES); s.y = np.arange(-h, h + RES / 2, RES); s.X, s.Y = np.meshgrid(s.x, s.y); s.H = np.zeros_like(s.X)
    def up(s, v, inside, blend=0.): s.H = np.where(inside, np.maximum(s.H, v), s.H); return s
    def ell(s, cx, cy, rx, ry, a=0., h=.7, b=.35):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = (s.X - cx) * c + (s.Y - cy) * q, -(s.X - cx) * q + (s.Y - cy) * c; d = (u / rx) ** 2 + (v / ry) ** 2; return s.up(b + h * np.sqrt(np.maximum(0, 1 - d)), d < 1)
    def seg(s, p, q):
        p, q = np.asarray(p, float), np.asarray(q, float); e = q - p; L = e @ e + 1e-9; t = np.clip(((s.X - p[0]) * e[0] + (s.Y - p[1]) * e[1]) / L, 0, 1); return np.hypot(s.X - p[0] - t * e[0], s.Y - p[1] - t * e[1]), t
    def cap(s, pts, r, h=None, b=.35):
        r = np.broadcast_to(np.asarray(r, float), (len(pts),))
        for i in range(len(pts) - 1): d, t = s.seg(pts[i], pts[i + 1]); rr = r[i] + (r[i + 1] - r[i]) * t; s.up(b + (rr * .62 if h is None else h * rr / r.max()) * np.sqrt(np.maximum(0, 1 - (d / rr) ** 2)), d < rr)
        return s
    def poly(s, pts, h=.5, bev=.35):
        m = np.zeros(s.X.shape, np.uint8); cv2.fillPoly(m, [np.round(np.stack([(np.asarray(pts, float)[:, 0] - s.x[0]) / RES, (np.asarray(pts, float)[:, 1] - s.y[0]) / RES], 1) * 16).astype(np.int32)], 1, shift=4); d = distance_transform_edt(m) * RES; t = np.clip(d / bev, 0, 1); return s.up(h * (.45 + .55 * np.sqrt(1 - (1 - t) ** 2)), m > 0)
    def cut(s, pts, w=.12, d=.18):            # a drawn line
        e = np.min([s.seg(pts[i], pts[i + 1])[0] for i in range(len(pts) - 1)], 0); s.H = np.where(s.H > 0, np.maximum(.12, s.H - d * np.exp(-(e / w) ** 2)), 0); return s
    def dent(s, cx, cy, r, d): e = np.hypot(s.X - cx, s.Y - cy); s.H = np.where(s.H > 0, np.maximum(.12, s.H - d * np.exp(-(e / r) ** 2)), 0); return s
    def add(s, cx, cy, r, d): return s.dent(cx, cy, r, -d)
    def hole(s, pts):
        m = np.zeros(s.X.shape, np.uint8); cv2.fillPoly(m, [np.round(np.stack([(np.asarray(pts, float)[:, 0] - s.x[0]) / RES, (np.asarray(pts, float)[:, 1] - s.y[0]) / RES], 1)).astype(np.int32)], 1); s.H = np.where(m > 0, 0, s.H); return s
    def head(s, cx, cy, r=1.6, look=0., hair=True, seed=0, h=1.0):
        """child's head: skull, curls, brow, eyes, nose, cheeks, mouth; look -1..1 turns it"""
        q = np.random.default_rng(seed + 5); s.ell(cx, cy, r * .92, r * 1.06, 0, h, .55); u = r * .28 * look
        if hair:
            for a in np.linspace(-20, 200, 9): t = math.radians(a + q.uniform(-6, 6)); s.ell(cx + r * .80 * math.cos(t) - u * .8, cy + r * .20 + r * .84 * math.sin(t), r * .33, r * .30, q.uniform(0, 180), .42, .85 + .15 * math.sin(t))
            for a in np.linspace(20, 160, 6): t = math.radians(a + q.uniform(-8, 8)); s.ell(cx + r * .50 * math.cos(t) - u * .8, cy + r * .28 + r * .52 * math.sin(t), r * .27, r * .25, 0, .36, 1.18)
        f = r / 1.6
        for e in (-1, 1): s.dent(cx + u * 1.6 + e * .50 * f, cy + .06 * f, .24 * f, .30); s.add(cx + u * 1.2 + e * .62 * f, cy - .50 * f, .36 * f, .13)
        s.add(cx + u * 2.1, cy - .22 * f, .20 * f, .26); s.cut([(cx + u * 1.9 - .34 * f, cy - .80 * f), (cx + u * 1.9 + .34 * f, cy - .80 * f)], .10 * f, .22); return s
    def wing(s, x, y, a, L, n=5, spread=70, side=1, w=.62, h=.42):
        """feathers fanning out from a shoulder; a: direction of the leading edge"""
        for i in range(n): t = i / max(1, n - 1); g = math.radians(a + side * spread * t); l = L * (1 - .45 * t); s.cap([(x, y), (x + l * .55 * math.cos(g), y + l * .55 * math.sin(g)), (x + l * math.cos(g + side * .18), y + l * math.sin(g + side * .18))], [w * .6, w, w * .55], h, .30 + .05 * (n - i))
        return s.ell(x + .16 * L * math.cos(math.radians(a + side * spread * .4)), y + .16 * L * math.sin(math.radians(a + side * spread * .4)), L * .26, L * .2, a, .5, .45)
    def limb(s, *p, r=(.95, .75, .5), b=.45): return s.cap(p, r[:len(p)], None, b)
    def torso(s, neck, hip, r=1.7, b=.45): n, q = np.asarray(neck, float), np.asarray(hip, float); a = math.degrees(math.atan2(*(q - n)[::-1])); c = (n + q) / 2; L = np.linalg.norm(q - n); s.cap([n * 1.0, n + (n - q) / L * r * .85], [r * .62, r * .42], None, b); s.ell(*(n * .7 + q * .3), r, r * .95, a, r * .60, b); s.ell(*(n * .3 + q * .7), L * .42, r * .98, a, r * .66, b); s.cut([tuple(n * .75 + q * .25), tuple(n * .15 + q * .85)], .16, .10); return s.dent(*(n * .35 + q * .65), .18, .22)
    def leafpath(s, pts, n, size=.7, spread=42, h=.45, b=.3, seed=0):
        """leaves laid in pairs along a path: laurel"""
        P = np.asarray(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.random.default_rng(seed)
        for t in np.linspace(0, d[-1], n):
            x, y = np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1]); x2, y2 = np.interp(min(t + .3, d[-1] + .01), d, P[:, 0]), np.interp(min(t + .3, d[-1]), d, P[:, 1]); a = math.degrees(math.atan2(y2 - y, x2 - x)) if t < d[-1] - .2 else a
            for e in (-1, 1): g = math.radians(a + e * (spread + q.uniform(-10, 10))); l = size * q.uniform(.85, 1.15); s.ell(x + l * .8 * math.cos(g), y + l * .8 * math.sin(g), l, l * .42, math.degrees(g), h, b + q.uniform(0, .12)); s.cut([(x, y), (x + l * 1.5 * math.cos(g), y + l * 1.5 * math.sin(g))], .05, .09)
        return s
    def cloud(s, blobs, h=.55, b=.35):
        for x, y, r in blobs: s.ell(x, y, r, r * .85, 0, h, b)
        for i, (x, y, r) in enumerate(blobs): a = np.linspace(0, 200, 10) + 150 * math.sin(i * 2.4); s.cut([(x + r * (.80 - .5 * j / 9) * math.cos(math.radians(t)), y + r * (.72 - .45 * j / 9) * math.sin(math.radians(t))) for j, t in enumerate(a)], .24, .30)
        return s
    def done(s, seed=0, rough=.022):
        q = np.random.default_rng(seed + 99); n = sum(gaussian_filter(q.normal(size=s.H.shape), k) * k * w for k, w in ((3, 1.), (7, 1.3), (16, 1.2))); m = gaussian_filter((s.H > 0).astype(float), 1.6) > .5; H = np.where(m, np.maximum(s.H, .3), 0); g = gaussian_filter(H, 1.0) / np.maximum(gaussian_filter(m.astype(float), 1.0), .25); s.H = np.where(m, np.maximum(.22, g + rough * n * 2.5), 0); return s

def torches():                                # k 0: Torches of the Morning, towards Low
    s = Relief(); t = np.radians(np.linspace(118, 422, 40)); w = np.stack([5.5 * np.cos(t), -3.7 + 5.5 * np.sin(t)], 1); s.cap(w, .78, .42, .30); s.leafpath(w, 24, .85, 38, .42, .42, 1)
    for e in (-1, 1):
        s.cap([(-7.6 * e, -8.3), (-3.6 * e, -4.4), (5.9 * e, 5.0)], [.62, .85, 1.38], .72, .42)
        for k in (-.55, 0, .55): s.cut([(-7.0 * e + k * .5, -7.7 - k * .5 * e), (5.4 * e + k * 1.0, 4.5 - k * 1.0 * e)], .09, .17)
        for f in (.42, .93): x, y = -7.6 * e + 13.5 * e * f, -8.3 + 13.3 * f; s.cap([(x - 1.0 * e * f - .1 * e, y + 1.0 * f + .1), (x + 1.0 * e * f + .1 * e, y - 1.0 * f - .1)], [.36, .36], .42, .85)
        for a, l, w in ((44, 3.3, .75), (66, 2.6, .62), (22, 2.9, .62), (86, 1.7, .5), (4, 1.8, .5)): g = math.radians(a); s.cap([(6.2 * e, 5.4), (6.2 * e + e * l * .6 * math.cos(g), 5.4 + l * .6 * math.sin(g)), (6.2 * e + e * l * math.cos(g + .22), 5.4 + l * math.sin(g + .22))], [w * .9, w, w * .35], .50, .40)
    s.torso((0, 6.6), (0, .4), 2.15, .75); s.ell(0, 1.0, 1.75, 1.5, 0, 1.2, .8)
    for e in (-1, 1): s.limb((1.6 * e, 5.4), (2.5 * e, 3.2), (1.0 * e, 1.6), r=(.85, .72, .5), b=.95); s.limb((.9 * e, .6), (2.0 * e, -1.0), (.7 * e, -2.0), r=(1.0, .8, .5), b=.65)
    return s.head(0, 8.7, 1.9, 0, True, 1, 1.15).done(1)
def dawn():                                   # k -2: Increase of the Dawn: a cloaked figure seen from behind between two children
    s = Relief(); s.poly([(-5.4, 1.0), (-4.4, 2.8), (-1.2, 4.4), (2.4, 4.2), (4.2, 2.8), (3.8, .2), (2.2, -2.4), (1.4, -4.6), (2.6, -6.6), (1.6, -8.2), (-3.6, -7.8), (-3.8, -6.2), (-2.6, -4.8), (-4.2, -2.8), (-6.2, -1.0)], .85, 1.2); s.ell(-.4, 1.6, 3.6, 2.9, 4, .9, .5); s.ell(-.7, -4.4, 1.9, 2.8, 0, .7, .45)
    for k, (x0, y0, xm, ym, x1, y1) in enumerate(((-4.0, 2.9, -.8, .6, 3.6, 2.7), (-5.0, 1.4, -.8, -1.0, 3.6, 1.2), (-5.4, -.4, -1.0, -2.4, 2.9, -.6), (-4.4, -2.2, -.9, -3.7, 1.9, -2.2))): t = np.linspace(0, 1, 14)[:, None]; s.cap((1 - t) ** 2 * np.array([x0, y0]) + 2 * t * (1 - t) * np.array([xm, 2 * ym - (y0 + y1) / 2]) + t * t * np.array([x1, y1]), .30 + .34 * np.sin(np.pi * t[:, 0]), .42, 1.12 - .16 * k)
    for x in (-1.7, -.7, .4): s.cap([(x, -4.2), (x * 1.35 - .1, -7.0)], [.34, .5], .36, .95)
    s.cap([(-1.6, 5.8), (-3.0, 5.2)], [.8, .32], .6, .85)
    s.cap([(-3.0, 3.0), (-5.0, 2.6), (-7.4, 1.0)], [.9, .8, .55], .6, .8); s.ell(.2, 5.9, 2.6, 2.5, 0, 1.2, .7); s.ell(.5, 6.6, 2.75, 1.9, 18, .75, 1.25); s.cut([(-2.2, 5.6), (-.4, 5.1), (2.4, 6.4)], .15, .28); s.cut([(-1.6, 7.4), (.6, 7.0), (2.4, 7.8)], .10, .18)
    s.torso((-7.2, 1.8), (-5.2, -2.2), 1.35, .6); s.limb((-5.0, -2.0), (-3.6, -4.2), (-4.8, -6.4), r=(1.0, .8, .5)); s.limb((-6.6, 1.0), (-4.6, .9), (-3.4, 1.9), r=(.7, .6, .45), b=.8); s.head(-7.9, 3.6, 1.55, .5, True, 2, .8); s.wing(-7.6, .6, 200, 2.8, 4, 60, 1, .5)
    s.torso((5.2, 4.9), (5.5, 0), 1.5, .65); s.limb((4.4, 4.2), (3.2, 3.2), (2.0, 3.4), r=(.75, .62, .45), b=.95); s.limb((6.2, 4.2), (7.7, 3.4), (8.6, 4.4), r=(.75, .6, .45), b=.7); s.head(4.8, 6.9, 1.75, -.5, True, 3, .9)
    s.poly([(4.0, .4), (7.0, .6), (8.7, -1.4), (8.4, -4.2), (6.4, -6.2), (3.4, -7.4), (2.0, -6.4), (4.2, -4.2), (4.5, -1.8)], .95, 1.2)
    for a in ((4.9, 0, 4.9, -4.8), (6.1, 0, 6.3, -4.6), (7.0, -.4, 7.5, -3.2)): s.cut([a[:2], ((a[0] + a[2]) / 2 + .4, (a[1] + a[3]) / 2), a[2:]], .18, .28)
    s.cloud([(6.6, -3.4, 1.7), (5.0, -5.2, 1.7), (2.9, -6.6, 1.5)], .6, .55); return s.cloud([(-3.7, -7.4, 1.4), (-1.9, -8.7, 1.4), (.5, -8.9, 1.4)], .6, .6).done(2)
def rooster():                                # k -4: Chanticleer
    s = Relief(); s.ell(4.5, 3.0, 2.2, 3.7, -14, .35, .34); s.ell(-.3, -.5, 3.7, 3.0, -28, 1.2, .5); s.cap([(-3.5, 6.6), (-3.2, 3.6), (-1.6, .8)], [1.05, 1.75, 2.7], 1.15, .5); s.ell(-1.9, .5, 2.4, 2.7, 0, 1.3, .5)
    for x0, y0, x1, y1, x2, y2, x3, y3, w in ((1.6, -.6, 2.6, 4.6, 4.6, 6.0, 6.2, 3.0, .75), (1.6, -.8, 3.4, 3.4, 5.4, 4.6, 6.6, .8, .8), (1.7, -1.0, 3.6, 2.2, 5.2, 2.6, 5.9, -1.4, .75), (1.6, -1.2, 3.2, .9, 4.4, .8, 4.9, -2.6, .65), (1.4, -.4, 1.9, 4.4, 3.3, 6.6, 5.1, 6.0, .6)):
        t = np.linspace(0, 1, 12)[:, None]; P = np.array([[x0, y0], [x1, y1], [x2, y2], [x3, y3]], float); c = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]; s.cap(c, w * np.r_[np.linspace(.9, 1, 7), np.linspace(1, .4, 5)], .55, .45); s.cut(c, .08, .16)
    for i in range(6): s.cut([(-2.8 + i * .5, 2.4 - i * .7), (-1.2 + i * .45, .3 - i * .62), (1.6 + i * .1, -.6 - i * .55)], .13, .24)
    for i in range(5): s.cut([(-4.3 + i * .5, 6.0 - .1 * i), (-4.1 + i * .55, 3.6 - .1 * i), (-3.4 + i * .6, 1.4 - .2 * i)], .12, .18)
    s.ell(-3.7, 7.7, 1.25, 1.2, 0, .85, .5); s.poly([(-5.7, 7.5), (-4.6, 8.2), (-4.5, 7.2)], .6, .3); s.cap([(-4.7, 8.8), (-4.2, 9.5), (-3.5, 9.6), (-2.6, 9.1), (-2.2, 8.3)], [.42, .6, .62, .58, .4], .4, .5); s.cap([(-4.3, 6.9), (-4.5, 6.0)], [.5, .45], .4, .7); s.dent(-3.9, 7.9, .2, .3)
    s.cap([(-.9, -3.0), (-1.2, -4.8), (-1.0, -6.8)], [.95, .42, .38], .5, .4); s.cap([(.6, -3.0), (.5, -4.8), (.7, -6.8)], [.9, .42, .38], .5, .4)
    for x in (-1.0, .7): s.cap([(x - 1.0, -7.1), (x, -6.8), (x + .9, -7.2)], [.25, .36, .25], .4, .9)
    s.ell(-2.4, -7.7, 2.8, 1.15, -6, .6, .4); s.ell(1.6, -8.0, 3.2, 1.2, -4, .6, .45); s.ell(4.0, -8.4, 1.9, .8, 8, .5, .4)
    for i in range(6): s.cut([(-4.4 + i * 1.6, -7.2 - .12 * i), (-3.0 + i * 1.5, -8.3 - .10 * i)], .12, .22)
    return s.done(3)
def sunrise():                                # k -6: Sun Rise
    s = Relief(); c = (-2.6, .2); s.ell(*c, 4.5, 4.5, 0, .12, .24)
    for i in range(18): a = 2 * PI * i / 18; l = 5.7 if i % 2 else 5.3; s.cap([(c[0] + 2.4 * math.cos(a), c[1] + 2.4 * math.sin(a)), (c[0] + 4.2 * math.cos(a), c[1] + 4.2 * math.sin(a)), (c[0] + l * math.cos(a + .05), c[1] + l * math.sin(a + .05))], [.62, .82, .42], .5, .32); s.cut([(c[0] + 2.6 * math.cos(a), c[1] + 2.6 * math.sin(a)), (c[0] + 5.0 * math.cos(a), c[1] + 5.0 * math.sin(a))], .07, .13)
    s.ell(*c, 2.65, 2.65, 0, .9, .75); s.cut([(c[0] + 2.45 * math.cos(t), c[1] + 2.45 * math.sin(t)) for t in np.linspace(0, 6.3, 30)], .12, .28)
    for e in (-1, 1): s.dent(c[0] + e * .85, c[1] + .45, .34, .32); s.add(c[0] + e * .85, c[1] + .40, .16, .14); s.add(c[0] + e * 1.1, c[1] - .6, .5, .15); s.cut([(c[0] + e * .35, c[1] + 1.1), (c[0] + e * 1.4, c[1] + 1.05)], .12, .16)
    s.add(c[0], c[1] - .1, .26, .34); s.cut([(c[0] - .7, c[1] - 1.05), (c[0], c[1] - 1.25), (c[0] + .7, c[1] - 1.05)], .12, .26)
    s.ell(-4.6, 7.4, 2.3, 1.55, 30, .7, .4); s.ell(.2, 7.0, 2.4, 1.6, -25, .7, .45); s.cut([(-6.2, 6.6), (-3.2, 8.2)], .1, .2); s.cut([(-1.6, 7.6), (2.0, 6.2)], .1, .2); s.cap([(-3.0, 6.2), (-1.4, 5.0), (1.2, 5.4)], [.8, 1.0, .8], .6, .45); s.cap([(.8, 5.6), (2.0, 3.0), (3.0, .2), (3.6, -4.0)], [.42, .45, .5, .5], .5, .8)
    s.torso((4.2, .2), (2.4, -4.6), 1.65, .75); s.limb((3.4, -.2), (2.2, 1.6), (1.0, 3.0), r=(.75, .62, .42), b=.95); s.limb((2.6, -4.6), (4.6, -5.8), (6.4, -7.4), r=(1.1, .85, .5), b=.65); s.limb((1.8, -4.8), (1.6, -6.8), (3.2, -8.2), r=(1.0, .8, .5), b=.7); s.wing(5.2, -1.0, 330, 3.6, 5, 62, -1, .55); s.head(5.1, 2.0, 1.75, -.4, True, 4, .95)
    return s.cloud([(-5.4, -6.0, 1.5), (-3.2, -7.0, 1.6), (-.8, -7.4, 1.6), (1.4, -8.0, 1.4), (4.4, -8.0, 1.3)], .55, .35).done(4)
def awakening():                              # k -8: Love Awakening
    s = Relief(); a = np.linspace(0, 1, 9); t = np.radians(np.linspace(172, 372, 40)); s.poly([(.2 + 7.3 * math.cos(q), .4 + 7.0 * math.sin(q) + .35 * math.sin(q * 9)) for q in t] + [(6.4, 2.0), (5.0, 1.4), (3.4, -1.6), (.4, -2.8), (-2.2, -2.6), (-4.6, -1.0), (-6.0, .2)], .95, 1.5); s.cloud([(-6.5, -1.2, 1.5), (6.6, .4, 1.6)], .55, .45)
    for i, q in enumerate(np.radians(np.linspace(192, 346, 9))): r0, r1 = 2.4 + .6 * (i % 2), 6.1; e = np.linspace(0, 1, 9); s.cap([(.2 + (r0 + (r1 - r0) * u) * math.cos(q + .34 * math.sin(2.6 * u)), .2 + (r0 + (r1 - r0) * u) * .95 * math.sin(q + .34 * math.sin(2.6 * u))) for u in e], np.linspace(.45, 1.0, 9), .60, .75)
    s.torso((-4.6, 4.8), (-3.4, -.4), 1.7, .8); s.wing(-3.6, 4.0, 62, 4.0, 6, 88, -1, .6, .5); s.limb((-5.6, 4.0), (-7.0, 1.6), (-7.6, .4), r=(.8, .65, .45), b=.7); s.limb((-3.6, -.2), (-1.4, -1.4), (-2.6, -3.4), r=(1.15, .9, .55), b=.95); s.head(-5.0, 6.7, 1.6, -.5, True, 5, .95)
    s.torso((3.0, .6), (4.6, -2.6), 1.6, .8); s.limb((2.2, .4), (.8, .9), (-.8, 1.6), r=(.75, .62, .42), b=.9); s.limb((4.2, .6), (5.6, .9), (6.8, .2), r=(.75, .6, .42), b=.95); s.head(2.8, 2.6, 1.75, .1, True, 6, .95); s.hole([(-2.0, 1.6), (-.9, .9), (-.5, -.6), (-1.4, -.9), (-2.4, .4)]); return s.done(5)
def crowning():                               # k -12: Love Crowning the Hours: an hour-glass under a tablet, a winged child on either side
    s = Relief(); s.poly([(-5.6, 9.2), (5.6, 9.2), (5.9, 8.3), (5.2, 7.5), (-5.2, 7.5), (-5.9, 8.3)], .95, .35); s.poly([(-4.6, 7.6), (4.6, 7.6), (4.1, 6.8), (-4.1, 6.8)], .75, .3); s.cut([(-5.6, 8.3), (5.6, 8.3)], .10, .22)
    s.poly([(-3.7, 6.9), (3.7, 6.9), (2.6, 2.6), (1.0, 1.5), (-1.0, 1.5), (-2.6, 2.6)], .7, .8); s.ell(0, 3.9, 2.5, 3.0, 0, .75, .55); s.ell(0, -3.2, 2.7, 4.3, 0, .95, .45); s.poly([(-3.3, -3.0), (3.3, -3.0), (4.6, -7.4), (-4.6, -7.4)], .55, .4); s.poly([(-5.6, -7.2), (5.0, -7.2), (5.4, -8.8), (-6.0, -8.8)], .85, .35); s.cut([(-5.4, -8.0), (5.0, -8.0)], .10, .22)
    s.cut([(2.4 * math.cos(t), -4.6 + 5.2 * math.sin(t)) for t in np.linspace(.25, 2.9, 16)], .12, .16)
    for e, sd in ((-1, 7), (1, 8)): s.torso((5.5 * e, 3.6), (5.6 * e, -1.0), 1.45, .85); s.wing(6.6 * e, 3.4, 20 if e > 0 else 160, 3.4, 5, 75, -e, .55); s.limb((4.8 * e, 3.0), (3.2 * e, 1.7), (.8 * e, 1.6), r=(.75, .62, .42), b=1.0); s.limb((5.2 * e, -1.0), (4.8 * e, -4.2), (5.4 * e, -7.0 - .7 * (e > 0)), r=(1.05, .8, .48), b=.85); s.limb((6.2 * e, -1.0), (6.7 * e, -4.4), (6.4 * e, -7.6 - 1.6 * (e > 0)), r=(1.05, .8, .48), b=.7); s.head(5.4 * e, 5.6, 1.7, -.6 * e, True, sd, .95)
    s.cloud([(3.3, -2.6, .9)], .5, 1.0); return s.done(6)
def owls():                                   # k 2: Voices of the Night: an owl on a bough and a child whispering to it
    s = Relief(); s.poly([(-5.6, 7.0), (-4.6, 7.2), (-2.6, 6.2), (.2, 6.3), (2.0, 7.9), (2.8, 7.2), (2.6, 4.0), (1.6, 1.0), (1.2, -3.6), (-3.0, -4.6), (-7.4, -5.4), (-9.6, -6.6), (-9.2, -4.4), (-7.6, -.4), (-6.0, 3.4), (-5.9, 5.4)], .85, 1.2); s.ell(-3.2, .2, 3.6, 5.2, -24, .9, .55); s.ell(-1.5, 4.4, 3.5, 2.3, 0, .6, .9)
    for x in (-3.2, .1): s.ell(x, 4.7, 1.35, 1.25, 0, .30, 1.15); s.dent(x, 4.7, .42, .55); s.add(x, 4.7, .20, .4); s.cut([(x + 1.3 * math.cos(t), 4.7 + 1.2 * math.sin(t)) for t in np.linspace(0, 6.3, 16)], .10, .2)
    s.cap([(-1.55, 4.8), (-1.6, 3.4)], [.32, .22], .35, 1.45); s.cut([(-5.2, 6.4), (-3.2, 5.8), (-1.6, 5.4)], .14, .25); s.cut([(2.2, 7.2), (.2, 5.9), (-1.4, 5.4)], .14, .25)
    for i in range(6):
        for j in range(6): x, y = -4.6 + j * 1.05 - i * .85, 1.4 - i * 1.15 - j * .20; s.cut([(x - .45, y + .15), (x, y - .30), (x + .45, y + .15)], .09, .17)
    s.cut([(-5.6, 2.6), (-6.9, -1.0), (-8.6, -4.8)], .16, .3); s.cap([(-7.0, -2.6), (-8.8, -5.4)], [.6, .5], .4, .6)
    s.cap([(-9.6, -8.4), (-6.4, -7.0), (-1.0, -6.4), (4.2, -6.4), (7.4, -4.4)], [.85, .9, 1.0, 1.0, .8], .7, .45); s.ell(-9.5, -8.3, 1.1, .9, 30, .5, .5); s.cut([(-8.6, -8.0), (-1.0, -6.6), (5.8, -5.6)], .09, .16)
    for x in (-3.2, -1.2): s.cap([(x, -4.4), (x, -6.0)], [.6, .5], .5, .8)
    s.cloud([(5.2, -3.4, 2.1), (7.4, -2.9, 1.6), (3.6, -4.9, 1.5), (6.4, -4.8, 1.6)], .55, .35); s.torso((5.4, 3.8), (5.6, -.6), 1.7, .75); s.limb((4.6, 3.2), (3.0, 3.4), (1.6, 3.0), r=(.72, .60, .45), b=.95); s.limb((5.4, -.8), (3.6, -2.8), (4.6, -5.2), r=(1.15, .92, .55), b=.95); s.limb((6.4, -1.0), (8.2, -2.4), (7.0, -4.6), r=(1.1, .85, .5), b=.75); s.wing(6.8, 3.0, 300, 3.8, 5, 60, 1, .55); s.head(5.1, 5.9, 1.85, -.5, True, 9, 1.0)
    s.hole([(1.9, 1.8), (3.0, 1.9), (3.6, .4), (2.4, -2.0), (2.6, -4.6), (1.9, -4.8), (1.6, -2.0)]); s.hole([(-2.6, -4.7), (-1.8, -4.7), (-1.8, -5.5), (-2.6, -5.5)]); return s.done(7)
def crescent(c, r, d, a, w=0):                # points of a new moon
    t = np.linspace(-1, 1, 40); th = math.radians(a); o = np.array([math.cos(th), math.sin(th)]); g = math.acos(np.clip((r * r + d * d - (r * .86) ** 2) / (2 * r * d), -1, 1)); g2 = math.acos(np.clip((d * d + (r * .86) ** 2 - r * r) / (2 * d * r * .86), -1, 1)); u = th + g + (2 * PI - 2 * g) * (t + 1) / 2; v = th + PI + g2 - 2 * g2 * (t + 1) / 2 if False else None
    out = [(c[0] + r * math.cos(q), c[1] + r * math.sin(q)) for q in u]; c2 = np.array(c) + o * d; a0 = math.atan2(out[-1][1] - c2[1], out[-1][0] - c2[0]); a1 = math.atan2(out[0][1] - c2[1], out[0][0] - c2[0]); a1 = a1 if a1 < a0 else a1 - 2 * PI; return out + [(c2[0] + r * .86 * math.cos(q), c2[1] + r * .86 * math.sin(q)) for q in np.linspace(a0, a1, 40)][1:-1]
def moon():                                   # k 4: Love Piping to the Moon
    s = Relief(); s.poly(crescent((.6, -.4), 8.0, 2.9, 96), 1.05, 1.5); s.cut([(.6 + 7.1 * math.cos(t), -.4 + 7.1 * math.sin(t)) for t in np.linspace(2.6, 6.9, 40)], .10, .16)
    s.torso((-1.6, 1.6), (.2, -3.2), 1.7, .8); s.wing(-.4, .6, 40, 4.2, 6, 80, -1, .6, .5); s.limb((-2.4, 1.0), (-4.0, .2), (-4.2, 2.4), r=(.75, .62, .42), b=.9); s.cap([(-3.4, 2.9), (-5.9, 1.4), (-6.8, .9)], [.26, .30, .48], .4, 1.1); s.limb((.2, -3.0), (-2.6, -3.8), (-4.0, -5.8), r=(1.15, .9, .52), b=.95); s.limb((.8, -3.4), (-.8, -5.4), (-1.6, -7.8), r=(1.1, .85, .5), b=1.0); s.head(-2.2, 3.8, 1.75, -.7, True, 10, .95)
    s.cloud([(-4.2, -7.4, 1.5), (-1.8, -8.4, 1.5), (1.0, -8.8, 1.5), (3.6, -8.0, 1.4)], .5, .4); return s.done(8)
def star():                                   # k 6: The Evening Star: a ring with horns, the star hung in it, a child holding on
    s = Relief(); c = (.8, 1.1); t = np.linspace(0, 2 * PI, 60); s.cap([(c[0] + 5.6 * math.cos(q), c[1] + 6.0 * math.sin(q)) for q in t], 1.0, .7, .4)
    for r in (5.1, 6.1): s.cut([(c[0] + r * math.cos(q), c[1] + (r + .4) * math.sin(q)) for q in t], .09, .16)
    s.cap([(-2.0, 6.4), (-2.6, 8.4), (-2.2, 9.6)], [.9, .6, .2], .5, .4); s.cap([(3.6, 6.4), (4.6, 7.9), (4.9, 8.7)], [.9, .6, .2], .5, .4); s.cap([(-1.6, 7.2), (1.0, 7.6), (3.6, 7.0)], [.7, .8, .7], .5, .6)
    p = []
    for i in range(10): a = PI / 2 + i * PI / 5; r = 3.5 if i % 2 == 0 else 1.45; p.append((1.4 + r * math.cos(a), 1.7 + r * math.sin(a)))
    s.poly(p, 1.05, 1.0); [s.cut([(1.4, 1.7), p[i]], .10, .2) for i in range(1, 10, 2)]; s.ell(1.4, 1.7, 1.0, 1.0, 0, .5, .9); s.cap([(1.2, 5.0), (1.0, 6.8)], [.4, .4], .4, .5)
    s.torso((-4.8, 2.4), (-4.4, -2.0), 1.55, .75); s.limb((-4.0, 2.0), (-2.6, 1.0), (-1.2, .9), r=(.72, .6, .42), b=.95); s.limb((-4.4, -2.0), (-2.6, -3.6), (-3.8, -5.8), r=(1.1, .85, .5), b=.85); s.wing(-5.8, 1.6, 175, 3.2, 5, 70, 1, .55); s.head(-4.7, 4.4, 1.65, .5, True, 11, .95)
    s.cloud([(-2.4, -4.8, 1.3), (-.4, -5.4, 1.4), (1.8, -5.2, 1.4), (3.8, -4.4, 1.2)], .55, .5); s.ell(-.6, -6.3, 1.0, 1.4, 0, .7, .5); s.ell(1.9, -6.3, 1.0, 1.4, 0, .7, .5); s.cap([(.7, -6.2), (.7, -9.2)], [.5, .42], .5, .5); s.cap([(-.4, -8.0), (1.8, -8.0)], [.4, .4], .4, .5); return s.done(9)
def pot():                                    # k -10, name known, picture guessed: Boiling the Pot
    s = Relief(); s.ell(.6, -.6, 3.9, 3.5, 0, 1.2, .55); s.cap([(-3.0, 2.2), (.6, 2.7), (4.2, 2.2)], [.6, .7, .6], .5, 1.0); s.cut([(-2.9, .6), (.6, .1), (4.1, .6)], .12, .2)
    for x in (-1.6, .6, 2.8): s.cap([(x, -3.0), (x * 1.25 - .2, -5.6)], [.5, .38], .4, .5)
    for i, a in enumerate((60, 78, 96, 114, 40)): g = math.radians(a); s.cap([(.6 - 2 + i, 3.0), (.4 - 2 + i + 1.6 * math.cos(g), 5.4), (.8 - 2 + i + 2.6 * math.cos(g), 7.2 + (i % 2))], [.7, .8, .3], .5, .4)
    for i in range(7): x = -2.8 + i * 1.1; s.cap([(x, -7.4), (x + .3 * (-1) ** i, -6.0), (x - .2, -4.6 - (i % 2) * .5)], [.7, .6, .18], .5, .45)
    s.cap([(-5.6, -8.0), (6.0, -8.2)], [.8, .8], .5, .4); s.torso((-6.0, 1.6), (-6.4, -3.0), 1.6, .75); s.limb((-5.2, 1.0), (-3.8, .2), (-2.6, 1.6), r=(.75, .6, .42), b=1.0); s.limb((-6.2, -3.0), (-4.2, -4.6), (-5.2, -7.2), r=(1.15, .9, .52), b=.85); s.wing(-7.2, 1.0, 160, 3.2, 5, 70, 1, .55); s.head(-5.6, 3.7, 1.7, .6, True, 12, .95); return s.done(10)
def play():                                   # k 10, guessed: Love at Play: two children with a hoop
    s = Relief(); t = np.linspace(0, 2 * PI, 50); s.cap([(5.6 * math.cos(q), .4 + 5.6 * math.sin(q)) for q in t], .62, .5, .35)
    for e, sd in ((-1, 13), (1, 14)): s.torso((4.0 * e, 3.8), (4.4 * e, -.8), 1.6, .8); s.limb((3.2 * e, 3.2), (1.6 * e, 2.2), (.4 * e, 3.6), r=(.75, .6, .42), b=1.0); s.limb((5.0 * e, 3.0), (6.8 * e, 1.8), (6.0 * e, .2), r=(.75, .6, .42), b=.8); s.limb((4.0 * e, -1.0), (2.2 * e, -3.6), (3.6 * e, -6.6), r=(1.1, .85, .5), b=.95); s.limb((5.0 * e, -1.0), (6.4 * e, -3.8), (6.8 * e, -7.0), r=(1.1, .85, .5), b=.8); s.wing(5.2 * e, 3.6, 30 if e > 0 else 150, 3.4, 5, 70, -e, .55); s.head(3.6 * e, 5.8, 1.7, -.5 * e, True, sd, .95)
    return s.cloud([(-6.4, -7.8, 1.3), (-4.0, -8.3, 1.4), (-1.4, -8.5, 1.4), (1.2, -8.5, 1.4), (3.8, -8.3, 1.4), (6.2, -7.8, 1.3)], .5, .4).done(11)
def wind():                                   # k 8, guessed: Love Tempers the Night Wind: a blowing face in the clouds and a child with a cloak against it
    s = Relief(); s.cloud([(4.6, 5.6, 1.7), (6.8, 3.6, 1.6), (7.2, 1.0, 1.5), (6.2, -1.2, 1.4), (2.6, 6.4, 1.5)], .6, .4); s.head(3.8, 2.6, 2.5, -.7, False, 15, 1.1); s.ell(1.9, 1.4, 1.0, .9, 0, .5, .95)
    for i in range(4): s.cap([(1.0, 1.3 - .2 * i), (-1.6, 1.8 - 1.0 * i), (-3.4, 1.5 - 1.5 * i)], [.22, .42, .2], .35, .45)
    s.poly([(-2.6, 5.8), (-4.8, 6.4), (-7.8, 3.6), (-8.4, -2.6), (-7.2, -6.6), (-3.8, -6.0), (-4.4, -1.0), (-3.2, 2.6)], .7, 1.0)
    for a in ((-5.0, 5.4, -6.6, -5.6), (-6.4, 4.2, -7.6, -4.0), (-3.8, 4.8, -5.2, -5.2)): s.cut([a[:2], a[2:]], .2, .3)
    s.torso((-4.4, 2.6), (-4.0, -2.0), 1.55, .9); s.limb((-3.6, 2.4), (-2.4, 3.8), (-2.4, 5.6), r=(.75, .6, .42), b=1.0); s.limb((-3.8, -2.0), (-2.0, -4.2), (-3.0, -6.8), r=(1.1, .85, .5), b=.95); s.limb((-4.8, -2.0), (-5.6, -4.8), (-5.0, -7.4), r=(1.1, .85, .5), b=.9); s.head(-4.2, 4.8, 1.65, .6, True, 16, 1.0)
    return s.cloud([(-6.0, -8.0, 1.3), (-3.6, -8.4, 1.4), (-1.0, -8.0, 1.4), (1.4, -7.0, 1.4), (3.6, -5.6, 1.5), (5.4, -3.6, 1.4)], .5, .4).done(12)
def textfield(txt, em, spacing=.1, fat=0, font="tools/fonts/Cinzel-SemiBold.ttf"):
    """capitals em centimetres high, V grooved the other way round: raised with a sloping edge. Returns pieces (one per glyph run) as (H, x0, y0, res)"""
    k = 200; f = ImageFont.truetype(os.path.join(ROOT, font), k); cap = f.getbbox("H")[3] - f.getbbox("H")[1]; sc = em / cap; x = 0.; out = []
    for ch in txt:
        w = f.getlength(ch); bb = f.getbbox(ch)
        if ch == "·": out.append((None, x + w * .5 * 1.2, cap * .5)); x += w * 1.3 + spacing * k; continue
        if ch != " ": im = Image.new("L", (bb[2] - bb[0] + 24, bb[3] - bb[1] + 24)); ImageDraw.Draw(im).text((12 - bb[0], 12 - bb[1]), ch, 255, f); out.append((cv2.dilate(np.asarray(im)[::-1], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * fat + 1, 2 * fat + 1))) if fat else np.asarray(im)[::-1], x + bb[0] - 12, f.getbbox("H")[3] - bb[3] - 12))
        x += w + spacing * k
    return out, sc, x * sc

# ---- height field -> mesh ----------------------------------------------------------------------------------------------------------
def mesh(H, x0, y0, res, s, eps, wall=.1, blur=1., fine=0, tol=.03, edge=None):
    """outline and inner points of the raised part of H, points added where the surface or its hollows are missed most until there are fine of them: top (x, y, h, normal, cavity), triangles, vertical rim"""
    m = H > 0; h = gaussian_filter(H, blur) / np.maximum(gaussian_filter(m.astype(float), blur), .3); hs = np.where(m, h, 0); g1 = np.where(m, h, 0); W = np.maximum(gaussian_filter(m.astype(float), 2.5 * .05 / res), .2); W2 = np.maximum(gaussian_filter(m.astype(float), 7 * .05 / res), .2)
    cav = (h - gaussian_filter(g1, 2.5 * .05 / res) / W) / .05 + (h - gaussian_filter(g1, 7 * .05 / res) / W2) / .22; gy, gx = np.gradient(h, res); cs, hi = cv2.findContours(m.astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); dist = distance_transform_edt(m) * res; L = []
    for c in cs:
        if cv2.contourArea(c) * res * res < (edge or s) ** 2 * .6: continue
        a = cv2.approxPolyDP(c, eps / res, True)[:, 0].astype(float)
        if len(a) >= 3: L.append(a)
    if not L: return None
    yy, xx = np.mgrid[0:H.shape[0] * res:s * .866, 0:H.shape[1] * res:s]; xx = xx + (np.arange(len(xx)) % 2)[:, None] * s / 2; q = np.stack([xx.ravel(), yy.ravel()], 1) / res; q = q[(q[:, 0] < H.shape[1] - 1) & (q[:, 1] < H.shape[0] - 1)]; q = q[map_coordinates(dist, q.T[::-1], order=1) > s * .55]
    # outline points in between, so that long edges follow the field
    B = []; loops = []
    for a in L:
        r = []
        for i in range(len(a)):
            p, n = a[i], a[(i + 1) % len(a)]; k = max(1, math.ceil(np.linalg.norm(n - p) * res / (edge or s * 1.6))); r += [p + (n - p) * t / k for t in range(k)]
        loops.append((len(B), len(r))); B += r
    B = np.array(B); P = np.concatenate([B, q])
    if fine:
        py, px = np.nonzero(dist > .12); px = np.stack([px, py], 1); want = h[py, px[:, 0]] + .055 * np.clip(cav[py, px[:, 0]], -3, 2)
        while len(P) < fine:
            D = Delaunay(P); f = map_coordinates(h, P.T[::-1], order=1, mode='nearest') + .055 * np.clip(map_coordinates(cav, P.T[::-1], order=1, mode='nearest'), -3, 2); t = D.find_simplex(px); X = D.transform[t]; b2 = np.einsum('nij,nj->ni', X[:, :2], px - X[:, 2]); w = np.c_[b2, 1 - b2.sum(1)]; e = np.abs((f[D.simplices[t]] * w).sum(1) - want); o = np.lexsort((-e, t)); first = np.r_[True, t[o][1:] != t[o][:-1]]; o = o[first]; o = o[e[o] > tol]; o = o[np.argsort(-e[o])][:max(1, min(fine - len(P), len(P) // 2))]
            if not len(o): break
            P = np.concatenate([P, px[o].astype(float)])
    T = Delaunay(P + rng.normal(size=P.shape) * 1e-3).simplices; c = P[T].mean(1); keep = map_coordinates(m.astype(float), c.T[::-1], order=1) > .5; e = (P[T] + P[np.roll(T, 1, 1)]) / 2; keep &= (np.stack([map_coordinates(m.astype(float), e[:, i].T[::-1], order=1) for i in range(3)]).min(0) > .05); T = T[keep]
    a = P[T]; cr = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); T[cr < 0] = T[cr < 0][:, ::-1]; T = T[abs(cr) > 1e-3]
    f = lambda F, Q: map_coordinates(F, Q.T[::-1], order=1, mode="nearest"); n = np.stack([-f(gx, P), -f(gy, P), np.ones(len(P))], 1); hh = f(hs, P); inner = f(h, P); hh[:len(B)] = inner[:len(B)]; cv = f(cav, P); rim = []
    for b0, k in loops:                                                                       # rim: outward normal from the mask
        for i in range(k):
            p, q2 = B[b0 + i], B[b0 + (i + 1) % k]; d = q2 - p; o = np.array([d[1], -d[0]]); o /= max(np.linalg.norm(o), 1e-9); mid = (p + q2) / 2
            if f(m.astype(float), (mid + o * 2.2)[None])[0] > .5: o = -o
            rim.append((b0 + i, b0 + (i + 1) % k, o))
    xy = P * res + [x0, y0]; return dict(xy=xy, h=hh, n=n, c=cv, T=T, rim=rim, wall=wall)
def lay(S, M, place, tone, kind, base=0., sink=.1, ao=1.):
    """put a mesh() on a surface: place(xy cm, h cm, n) -> metres, normals"""
    if M is None: return
    P, N = place(M["xy"], M["h"] + base, M["n"]); S.add(P, N, M["T"], tone(M["c"], M["h"], M["xy"]), np.clip(ao * (.92 + .10 * np.clip(M["c"], -4, 1)), .35, 1), kind); i = np.array([(a, b) for a, b, _ in M["rim"]]); o = np.array([q for *_, q in M["rim"]]); xa, xb = M["xy"][i[:, 0]], M["xy"][i[:, 1]]; nn = np.concatenate([o, np.full((len(o), 1), .25)], 1)
    V = np.stack([np.concatenate([xa, xb]), np.concatenate([xb, xa])], 1); a, na = place(xa, M["h"][i[:, 0]] + base, nn); b, nb = place(xb, M["h"][i[:, 1]] + base, nn); c, nc = place(xa, np.full(len(xa), -sink), nn); d, nd = place(xb, np.full(len(xa), -sink), nn); k = len(xa); idx = np.arange(k); T = np.concatenate([np.stack([idx, idx + 2 * k, idx + 3 * k], 1), np.stack([idx, idx + 3 * k, idx + k], 1)]); Q = np.concatenate([a, b, c, d]); NN = np.concatenate([na, nb, nc, nd]); g = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]]); fl = (g * NN[T[:, 0]]).sum(1) < 0; T[fl] = T[fl][:, ::-1]; col = np.concatenate([tone(np.full(k, -1.2), 0, xa)] * 2 + [tone(np.full(k, -3.), 0, xa)] * 2); S.add(Q, NN, T, col, np.r_[np.full(2 * k, .8 * ao), np.full(2 * k, .45 * ao)], kind)
def drum(th, zc, r0):                          # the side of the drum: x to the right seen from outside, y up
    def f(xy, h, n):
        x, y = xy[:, 0] / 100, xy[:, 1] / 100; a = th + x / R1; r = r0 + h / 100; c, s = np.cos(a), np.sin(a); er = np.stack([c, s, 0 * c], 1); et = np.stack([-s, c, 0 * c], 1); return np.stack([r * c, r * s, zc + y], 1), et * n[:, :1] + np.array([0, 0, 1.]) * n[:, 1:2] + er * n[:, 2:]
    return f
def flat(o, u, v, w):
    o, u, v, w = (np.asarray(q, float) for q in (o, u, v, w)); return lambda xy, h, n: (o + xy[:, :1] / 100 * u + xy[:, 1:2] / 100 * v + np.asarray(h)[:, None] / 100 * w, n[:, :1] * u + n[:, 1:2] * v + n[:, 2:] * w)
def arc(r, th):                                # text bent along a circle on the top, its head to the middle
    def f(xy, h, n): a = th + xy[:, 0] / 100 / r; q = r - xy[:, 1] / 100; c, s = np.cos(a), np.sin(a); er = np.stack([c, s, 0 * c], 1); et = np.stack([-s, c, 0 * c], 1); return np.stack([q * c, q * s, H2 + np.asarray(h) / 100], 1), et * n[:, :1] - er * n[:, 1:2] + np.array([0, 0, 1.]) * n[:, 2:]
    return f
def green(seed, lo=(30, 47, 41), mid=(104, 155, 134), hi=(164, 210, 186)):        # patina: dark in the hollows, pale on what the rain washes
    q = np.random.default_rng(seed); ph = q.uniform(0, 6, 6)
    def f(c, h, xy):
        w = np.clip((np.asarray(c) + 1.7) / 2.3, 0, 1)[:, None]; e = np.clip((np.asarray(c) - .35) / 1.6, 0, 1)[:, None]; n = .5 + .25 * (np.sin(xy[:, 0] * 1.7 + ph[0] + 1.3 * np.sin(xy[:, 1] * .9 + ph[1])) + np.sin(xy[:, 1] * 2.1 + ph[2] + 1.1 * np.sin(xy[:, 0] * 1.3 + ph[3]))); n = n[:, None]
        return (np.array(lo) * (1 - w) + np.array(mid) * w) * (1 - e) + np.array(hi) * e * (.94 + .06 * n) + (n - .5) * np.array([-26, -12, -10]) * w
    return f

# ---- parts -------------------------------------------------------------------------------------------------------------------------
def side_ao(h, k=.28, l=.12): return 1 - k * np.exp(-np.maximum(h, 0) / l)
def stone(S, lod):
    HW, Z0, Z1, SINK, BV = 5.6, .316, .566, .0055, .0035 / R1 * 180 / PI                       # half width of a panel in degrees, its foot and head, depth, breadth of its splay
    # drum: sides with 24 sunk panels, worn arris
    if lod == 0: u = np.unique(np.round(np.r_[0, 2.6, HW - BV, HW, HW + .3, 7.5], 4)); u = np.unique(np.r_[-u[:-1], u]); th = np.radians((np.arange(24)[:, None] * 15 + u[None]).ravel() + 90); z = np.r_[H1 - .03, H1, .265, Z0, Z0 + .0032, Z1 - .0032, Z1, .585]
    elif lod == 1: u = np.array([-7.5 + .4, -HW, -HW + BV, 0, HW - BV, HW]); th = np.radians((np.arange(24)[:, None] * 15 + u[None]).ravel() + 90); z = np.r_[H1 - .03, H1, Z0, Z0 + .0032, Z1 - .0032, Z1]
    else: th = np.radians(np.arange(0, 360, 6.)); z = np.r_[H1 - .03, H1, .4]
    d = np.abs((np.degrees(th) - 90 + 7.5) % 15 - 7.5); e = np.minimum((HW - d) / BV, 1); chip = np.zeros(len(th)) if lod == 2 else np.clip(noise1(th, 90, 3) * 1.2 + noise1(th, 37, 4) - .9, 0, 1) * .006 + .0012 * noise1(th, 24, 5)
    rows = []; ao = []
    for zz in z: s = np.clip(np.minimum(e, min(zz - Z0, Z1 - zz) / .0032), 0, 1) if lod < 2 else 0 * th; r = R1 - SINK * s; rows.append(np.stack([r * np.cos(th), r * np.sin(th), 0 * th + zz], 1)); ao.append(side_ao(zz - H1 + 0 * th, .28, .08) * (1 - .10 * s))
    m = (6, 3, 2)[lod]
    for a in np.linspace(0, PI / 2, m): c = .007; r = R1 - c + c * math.cos(a) - chip * (.5 + .5 * math.sin(2 * a)); rows.append(np.stack([r * np.cos(th), r * np.sin(th), 0 * th + H2 - c + c * math.sin(a) - chip * .8 * math.cos(a) ** 2], 1)); ao.append(np.ones(len(th)))
    for r in ((1.17, 1.06, .92, .78, .65, RD, .38, RI, .12, .001) if lod < 2 else (.6, .001)): rows.append(np.stack([r * np.cos(th), r * np.sin(th), 0 * th + H2], 1)); ao.append(np.ones(len(th)))
    grid(S, np.stack(rows, 1), np.stack(ao, 1), close=True)
    # ring: eight stones, open joints between them
    J = .0045 / R2 * 180 / PI; hh = rng.uniform(-.0015, .0015, 8)
    for k in range(8):
        n = (24, 10, 7)[lod]; a = np.radians(np.r_[J, J * 1.9, np.linspace(J * 4, 45 - J * 4, n), 45 - J * 1.9, 45 - J] + 22.5 + 45 * k); lo = np.r_[.003, .0008, np.zeros(n), .0008, .003] if lod == 0 else np.zeros(n + 4); w = np.clip(noise1(a, 70, 7) + noise1(a, 31, 8) - .9, 0, 1) * .008; c = .008; pr = []
        for zz in (-.06, .02, .11, H1 - c): pr.append((R2, zz, 0, 0, side_ao(zz, .30, .08)))
        for q in np.linspace(0, PI / 2, (5, 3, 2)[lod])[1:]: pr.append((R2 - c + c * math.cos(q), H1 - c + c * math.sin(q), .5 + .5 * math.sin(2 * q), .7 * math.cos(q) ** 2, 1.))
        for r in ((1.70, 1.55, 1.40, 1.30, 1.25, 1.19) if lod < 2 else (1.4, 1.19)): pr.append((r, H1 + .006 * (R2 - r) / .6, 0, 0, 1 - .34 * math.exp(-max(0, r - R1) / .11)))
        P = [np.stack([(r - lo - w * f) * np.cos(a), (r - lo - w * f) * np.sin(a), 0 * a + z0 + hh[k] - lo * (z0 > .2) - w * g], 1) for r, z0, f, g, _ in pr]; grid(S, np.stack(P, 1), np.stack([0 * a + q for *_, q in pr], 1))
        if lod == 0:                                                                                                  # what fills the joint, below the faces
            t = math.radians(22.5 + 45 * k); o = np.array([math.cos(t), math.sin(t), 0]); s = np.array([-o[1], o[0], 0]) * .008; up = np.array([0, 0, 1.]); L = [(R2 - .006, -.05), (R2 - .006, H1 - .009), (R2 - .010, H1 - .0045), (R2 - .05, H1 - .0025), (1.2, H1 + .0040)]; grid(S, np.array([[o * r + up * zz - s, o * r + up * zz + s] for r, zz in L]).transpose(1, 0, 2), .62, (100, 108, 116), MORTAR)
    # the pointing round the foot of the drum and of the ring, partly fallen out
    if lod < 2:
        t = np.radians(np.arange(0, 360, (1.5, 5)[lod]))
        for r, zz, w0, sd in ((R1, H1 + .006, .0065, 11), (R2, .001, .008, 12)):
            w = np.maximum(0, w0 * (.75 + (1.0 * noise1(t, 40, sd) + .6 * noise1(t, 9, sd + 1)) * (1, .25)[lod])); P = np.stack([np.stack([(r + x * w + .0005) * np.cos(t), (r + x * w + .0005) * np.sin(t), zz - .002 + y * np.minimum(w * .8, .008)], 1) for x, y in ((1.0, -.2), (.75, .35), (.35, .8), (-.3, 1.1))], 1); grid(S, P, .72, (150, 148, 143), MORTAR, 60, close=True)
    # the block: top flush with the paving, three faces with a base course
    c = .008; up = lambda x, y, n: np.stack(np.meshgrid(np.linspace(*x, n[0]), np.linspace(*y, n[1]), indexing="ij"), 2)
    n = (30, 12, 2)[lod]; T0 = .012; yj = -.07
    for y in ((B0 + c, yj - .003), (yj + .003, B1)): q = up((-A + c, A - c), y, (n, n if lod < 2 else 2)); r = np.hypot(q[..., 0], q[..., 1]); grid(S, np.concatenate([q, np.full(q.shape[:2] + (1,), T0)], 2), 1 - .34 * np.exp(-np.maximum(r - R2, 0) / .09))
    def face(o, u, w, L, i):
        o, u, w = (np.asarray(v, float) for v in (o, u, w)); s = np.linspace(0, L, (40, 14, 2)[lod]); pr = [(c, T0), (c * .45, T0 - .0016), (.0016, T0 - c * .5), (0, T0 - c), (0, -.20), (0, -.492), (.004, -.497), (.012, -.499), (.012, -.507), (-.004, -.509), (-.010, -.515), (-.011, -.60), (-.011, -.85), (-.011, -1.5)]; w1 = np.clip(noise1(s / L * 6.28, 60, 20 + i) + noise1(s / L * 6.28, 23, 30 + i) - .8, 0, 1) * .008
        grid(S, np.stack([o + s[:, None] * u - (d + (w1[:, None] if 0 < d < c * .6 or zz == T0 - c else 0)) * w + np.array([0, 0, zz]) for d, zz in pr], 1)[:, ::-1], np.array([1, 1, 1, 1, .95, .86, .5, .35, .35, .6, .85, .72, .62, .6])[None, ::-1].repeat(len(s), 0))
    face((-A, B0, 0), (1, 0, 0), (0, -1, 0), 2 * A, 0); face((A, B0, 0), (0, 1, 0), (1, 0, 0), B1 - B0, 1); face((-A, B1, 0), (0, -1, 0), (-1, 0, 0), B1 - B0, 2)
def letters(S, lines, place, tone, kind, em, spacing, pitch, h, s, eps, dy=0., base=0., center=True, width=None, fat=0):
    for i, t in enumerate(lines):
        G, sc, W = textfield(t, em, spacing, fat); k = (width[i] / W if width else 1); y0 = dy - i * pitch
        for im, x, y in G:
            x1 = x * sc * k - (W * k / 2 if center else 0)
            if im is None: a = np.linspace(0, 2 * PI, 7)[:-1]; g = np.zeros((41, 41)); yy, xx = np.mgrid[-1:1:41j, -1:1:41j]; g[abs(xx) + abs(yy) < .95] = h; r = em * .11; M = mesh(g, x1 - r, y0 + y * sc - r, 2 * r / 40, r * .9, r * .1, blur=.8)
            else: g = cv2.resize(im, (max(8, round(im.shape[1] * k)), im.shape[0]), interpolation=cv2.INTER_AREA).astype(float); m = g > 128; d = distance_transform_edt(m); M = mesh(np.where(m, h * np.minimum(1, .55 + .45 * d / 7), 0), x1, y0 + y * sc, sc, s, eps, blur=.8, edge=em * (.11 if s < 3 else .2))
            lay(S, M, place, tone, kind, base)
def bronze(S, lod):
    s, eps = ((.40, .07), (.85, .16), (1.8, .32))[lod]; zc = .4405
    dirt = lambda c, h, xy: np.full((len(xy), 3), 255.) * [.21, .19, .175]
    # twelve hours
    for i, f in enumerate((torches, dawn, rooster, sunrise, awakening, pot, crowning, play, wind, star, moon, owls)):
        r = f() if lod == 0 else CACHE[i]; CACHE[i] = r; q = np.array([(1, 1), (.95, .97), (1, 1), (1, 1), (1, 1), (.98, .98), (.84, .93), (.98, .98), (.98, .98), (.90, .92), (.95, .95), (1, .97)][i]); M = mesh(r.H, r.x[0], r.y[0], RES, (.9, .95, 1.8)[lod], eps, blur=(.8, 2.4, 7.)[lod], fine=(2500, 700, 0)[lod]); M["xy"] = M["xy"] * q; lay(S, M, drum(PI / 2 - i * PI / 6, zc, R1 - .0055), green(i), GREEN)
        if lod < 2: g = gaussian_filter((r.H > 0).astype(float), 5); M = mesh(np.where(g > .13, .05, 0), r.x[0], r.y[0], RES, 1.6, .12); M["xy"] = M["xy"] * q; lay(S, M, drum(PI / 2 - i * PI / 6, zc, R1 - .0055), dirt, PLATE, -.01, .02)
    # twelve rosettes: sixteen petals round a boss
    n = (80, 48, 16)[lod]; a = np.linspace(0, 2 * PI, n, endpoint=False); pr = np.array([(.02, .60), (1.50, .58), (1.72, .44), (1.90, .57), (2.70, .57), (2.95, .34), (3.15, .51), (4.4, .55), (5.8, .60), (6.35, .48), (6.5, -.1)]) if lod == 0 else np.array([(.02, .6), (1.7, .5), (2.8, .56), (3.0, .38), (4.4, .56), (6.2, .54), (6.5, -.1)]) if lod == 1 else np.array([(.02, .55), (6.2, .5), (6.5, -.1)])
    for k in range(12):
        g = green(40 + k); t = PI / 2 - (k * 2 + 1) * PI / 12; ph = rng.uniform(0, .39); u = (a * 8 / PI + ph) % 1; v = np.abs(u - .5) * 2; P, N, C, AO = [], [], [], []
        def hgt(rr, h0): p = np.clip((rr - 3.0) / .5, 0, 1); w = np.clip((v - .80) / .16, 0, 1) if lod < 2 else 0 * v; rim = np.exp(-((v - .72) / .10) ** 2) * .07 if lod == 0 else 0; return h0 - p * (.26 * w - rim * (rr < 6.3))
        G = np.stack([np.stack([(r - (.32 * np.clip(v - .55, 0, 1) ** 2 * 3 if r > 5.5 else 0)) * np.cos(a), (r - (.32 * np.clip(v - .55, 0, 1) ** 2 * 3 if r > 5.5 else 0)) * np.sin(a), hgt(r, h0)], 1) for r, h0 in pr], 1); T = Soup(); grid(T, G[:, ::-1], close=True, crease=50); xy, h, nn = T.P[0][:, :2], T.P[0][:, 2], T.N[0]; rr = np.hypot(*xy.T); av = np.arctan2(xy[:, 1], xy[:, 0]) % (2 * PI); vv = np.abs((av * 8 / PI + ph) % 1 - .5) * 2; cav = np.where(rr > 3.05, np.where(vv > .93, -1.6, np.where(vv > .66, 1.0, .15)), .3) - 1.9 * np.exp(-((rr - 2.95) / .16) ** 2) - 1.4 * np.exp(-((rr - 1.72) / .13) ** 2) + .9 * (rr > 5.9) * (vv < .85) - 3 * (h < .05); p, nn = drum(t, .446, R1 - .0055)(xy, h, nn); S.add(p, nn, T.T[0], g(cav, h, xy), np.clip(.9 + .1 * cav, .4, 1), GREEN)
        if lod < 2: a2 = np.linspace(0, 2 * PI, 49); ring = np.stack([np.stack([rr * np.cos(a2), rr * np.sin(a2)], 1) for rr in (6.2, 6.9)], 1); p, nn = drum(t, .446, R1 - .0055)(ring.reshape(-1, 2), np.full(98, .04), np.tile([0, 0, 1.], (98, 1))); q = np.arange(48) * 2; S.add(p, nn, np.concatenate([np.stack([q, q + 1, q + 3], 1), np.stack([q, q + 3, q + 2], 1)]), dirt(0, 0, ring.reshape(-1, 2)), .6, PLATE)
    # noon plates let into the top, with scrolled ends; the plate with the motto
    dark = green(77, (70, 74, 70), (112, 116, 110), (128, 132, 124)); dk = lambda c, h, xy: np.full((len(xy), 3), 255.) * [.20, .20, .19]
    gb = green(78, (52, 78, 68), (104, 150, 132), (134, 176, 158)); gr = lambda c, h, xy: (lambda k: gb(c, h, xy) * k + np.array([98., 100, 95]) * (1 - k))(np.clip(np.exp(-np.maximum(xy[:, :1] - 1.6, 0) / 1.7) * .66 + .14, 0, 1)); RO, RN = 1.063, .772
    for mid in (28.7, 197.5):
        n = (44, 16, 6)[lod]; a = np.radians(np.linspace(mid - 41, mid + 41, n)); t = .0035; e = .0025
        def ribbon(prof, col, kind, ao): grid(S, np.stack([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], 1) for r, z in prof], 1)[:, ::-1], ao, col, kind, 40)
        ribbon([(RN - .005, H2 + .0004), (RO + .006, H2 + .0004)], (52, 52, 48), PLATE, .5); ribbon([(RN - .0005, H2), (RN, H2 + t - .001), (RN + e, H2 + t), (.86, H2 + t), (.96, H2 + t), (RO - e, H2 + t), (RO, H2 + t - .001), (RO + .0005, H2)], (88, 85, 81), PLATE, 1.)
        for e2 in (-1, 1):                                                                         # scrolled end: moulded cross-bar, a volute at the outer corner, a small leaf at the inner one. x away from the plate, y towards the middle
            r = Relief(9.5, 18); yo, yi = -(RO - .9175) * 100, (.9175 - RN) * 100; q = lambda c, r0, a0, a1, n=12: [(c[0] + r0 * math.cos(math.radians(t)), c[1] + r0 * math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]
            r.poly([(-.4, yo - .15)] + q((6.3, yo + 4.3), 4.4, -90, 78) + q((11.0, yo + 14.6), 6.3, 245, 165, 10) + [(4.6, yi - 5.4), (6.2, yi - 3.2)] + q((9.6, yi - 1.8), 1.3, -80, 95, 6) + [(4.6, yi - .2), (1.6, yi + .15), (-.4, yi + .15)], .44, .22); d = np.hypot(r.X - 6.3, r.Y - yo - 4.3); r.H = np.where((r.H > 0) & (d < 3.5), r.H - .05 + .05 * np.cos(d * 3.2), r.H)
            for x in (.5, 1.2): r.cut([(x, yo), (x, yi)], .10, .16)
            r.done(60 + e2, .008); th = math.radians(mid + e2 * 41); o = np.array([math.cos(th), math.sin(th), 0]); u = np.array([-o[1], o[0], 0]) * e2; M = mesh(r.H, r.x[0], r.y[0], RES, max(s * 1.5, .5), eps * 1.5, blur=(1., 3., 7.)[lod]); fl = lambda sc: flat(o * .9175 + np.array([0, 0, H2]), u, -o, (0, 0, 1)); 
            M["xy"] = np.stack([np.where(M["xy"][:, 0] > 2, 2 + (M["xy"][:, 0] - 2) * 1.22, M["xy"][:, 0]), M["xy"][:, 1]], 1)
            if e2 < 0: M["T"] = M["T"][:, ::-1]
            lay(S, M, fl(1), gr, GREEN, -.1)
            if lod < 2: g = gaussian_filter((r.H > 0).astype(float), 7); K = mesh(np.where(g > .06, .05, 0), r.x[0], r.y[0], RES, 1.4, .1); K["xy"] = np.stack([np.where(K["xy"][:, 0] > 2, 2 + (K["xy"][:, 0] - 2) * 1.22, K["xy"][:, 0]), K["xy"][:, 1]], 1); K["T"] = K["T"][:, ::-1] if e2 < 0 else K["T"]; lay(S, K, fl(1), dk, PLATE, -.02, .02)
    if lod == 0:
        ink = lambda c, h, xy: np.full((len(xy), 3), 78.); N0 = -12.3
        for mid in (28.7, 197.5):
            for i, m in enumerate(("IVLY", "AVG", "SEPT", "OCT", "NOV", "DEC")): letters(S, [m], arc(.985, math.radians(mid - 5.0 + (i - .5) * 8.6)), ink, PLATE, 1.5, .16, 1, .02, 2., .07, base=.345)
            for i, m in enumerate(("IVNE", "MAY", "APR", "MAR", "FEB", "IAN")): letters(S, [m], arc(.855, math.radians(mid - 5.0 + (i - .5) * 8.6)), ink, PLATE, 1.2, .16, 1, .02, 2., .07, base=.345)
    th = math.radians(-65.5); o = np.array([math.cos(th), math.sin(th), 0]); u = np.array([-o[1], o[0], 0]); r = Relief(37, 15); r.poly([(-17.6, 13.0), (0, 12.6), (17.6, 13.0), (18.4, 12.2), (17.9, 0), (18.4, -12.2), (17.6, -13.0), (0, -12.6), (-17.6, -13.0), (-18.4, -12.2), (-17.9, 0), (-18.4, 12.2)], .45, .25)
    for e in (-1, 1):
        d1, d2 = np.hypot(r.X - 27.0 * e, r.Y), np.hypot(r.X - 32.2 * e, r.Y); t = np.minimum(12.6 - d1, d2 - 10.3); r.up(.34 + .22 * np.sqrt(np.clip(t / 1.6, 0, 1)), (t > 0) & (abs(r.X) < 35.8)); r.poly([(17.2 * e, 10.4), (20.4 * e, 7.0), (20.4 * e, -7.0), (17.2 * e, -10.4)][::int(e)], .5, .5)
        for x in (18.7, 19.7): r.cut([(x * e, -8.6), (x * e, 8.6)], .12, .18)
    r.cut([(-17.0, 11.8), (17.0, 11.8), (17.0, -11.8), (-17.0, -11.8), (-17.0, 11.8)], .12, .12); r.done(70, .008); top = flat(o * .905 + np.array([0, 0, H2]), u, -o, (0, 0, 1)); lay(S, mesh(r.H, r.x[0], r.y[0], RES, max(1.1, s), eps * 1.3, blur=(1., 3., 7.)[lod]), top, (lambda g: lambda c, h, xy: (lambda k: g(c, h, xy) * k + np.array([84., 92, 86]) * (1 - k))(np.clip((23.5 - np.abs(xy[:, :1])) / 5, .12, 1)))(green(79, (50, 78, 68), (104, 160, 138), (140, 190, 168))), GREEN, -.1)
    if lod < 2: g = gaussian_filter((r.H > 0).astype(float), 7); lay(S, mesh(np.where(g > .06, .05, 0), r.x[0], r.y[0], RES, 2.5, .12), top, dk, PLATE, -.02, .02)
    if lod == 0: letters(S, ["HORAM", "EXPECTA", "VENIET"], top, green(80, (60, 96, 84), (140, 190, 170), (170, 214, 196)), GREEN, 5.4, .13, 7.4, .24, 2.0, .08, 4.8, .30)
    # raised bronze letters on the south face
    if lod < 2: letters(S, ["PRESENTED·BY", "THE CLASS OF 1885·COLVMBIA·COLLEGE", "ON THEIR TWENTY·FIFTH·ANNIVERSARY", "IVNE·1·1910"], flat((0, B0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)), green(81, (84, 124, 104), (140, 188, 160), (168, 212, 186)), GREEN, 5.5, .10, 9.2, .55, (2.2, 4.0)[lod], (.055, .13)[lod], -13.0, 0, True, [66., 194., 194., 50.], 3)
CACHE = {}
if __name__ == "__main__":
    L = []
    for lod in range(3): S = Soup(); stone(S, lod); k = sum(len(t) for t in S.T); bronze(S, lod); print("lod", lod, "stone", k, "bronze", sum(len(t) for t in S.T) - k); L.append(S)
    write("sundial", L, (6.5, 24, 1e9))
    if "--sheet" in sys.argv:                  # height fields as pictures, to judge the sculpture
        P = [np.pad(np.clip((np.stack([(gaussian_filter(CACHE[i].H, 1) - gaussian_filter(CACHE[i].H, 1)[np.maximum(np.arange(CACHE[i].H.shape[0]) - 3, 0)][:, np.maximum(np.arange(CACHE[i].H.shape[1]) - 3, 0)]) * 260 + 110 + CACHE[i].H * 30]) * (CACHE[i].H > 0))[0][::-1], 0, 255), 4) for i in range(12)]; cv2.imwrite(sys.argv[sys.argv.index("--sheet") + 1], np.vstack([np.hstack(P[i:i + 4]) for i in range(0, 12, 4)]).astype(np.uint8))
