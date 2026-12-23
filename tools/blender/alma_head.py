"""The head of Alma Mater on its own, modelled in the millimetres of a living head: chin at the origin, x to her left, y to the back, z up; F(x, f, z) takes the
depth forward of the ears instead of y. SCALE sets it into the figure one and a half times life size. The planes of the face are horizontal sections (ROWS), nose, eyes,
lips, neck and hair are laid on them. The proportions are those of a classical head, fitted to four solved cameras of the films (all from below, 23 to 33 degrees)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
SCALE = .00160; AT = (-.018, 1.688, 2.460); TURN = (1.0, 2.5, .9)                         # metres of B() in alma.py; pitch (chin down), yaw, roll in degrees
def F(x, f, z): return V(x, -f, z)
def line(x, y, q, mirror=False):
    """natural cubic spline y(x) at q; mirror: even about x[0]"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    if mirror: x = np.r_[2 * x[0] - x[:0:-1], x]; y = np.r_[y[:0:-1], y]
    n = len(x); h = np.diff(x); M = np.zeros((n, n)); r = np.zeros(n); M[0, 0] = M[-1, -1] = 1
    for i in range(1, n - 1): M[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; r[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(M, r); q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, n - 2); a = x[i + 1] - q; b = q - x[i]; e = h[i]
    s = (m[i] * a ** 3 + m[i + 1] * b ** 3) / (6 * e) + (y[i] / e - m[i] * e / 6) * a + (y[i + 1] / e - m[i + 1] * e / 6) * b; lo, hi = q < x[0], q > x[-1]
    return np.where(lo, y[0], np.where(hi, y[-1], s))
AX = 10.                                               # the axis of the sections, forward of the ears
ROWS = {  # height: (x, f) from the middle of the face to the side, without nose, lips and eyes
    225: ((0, 62), (20, 58), (38, 45), (50, 25), (54, 5)), 195: ((0, 82), (20, 78), (40, 64), (56, 42), (64, 5)),
    172: ((0, 93), (15, 92), (30, 87), (45, 76), (57, 58), (66, 35), (69, 5)), 150: ((0, 99), (15, 98), (30, 93.5), (45, 83), (57, 64), (65, 42), (69, 5)),
    130: ((0, 101), (15, 100), (30, 96), (45, 86), (56, 68), (62, 48), (66, 30), (69, 5)), 116: ((0, 100), (14, 99.5), (27, 97.5), (39, 91.5), (49, 81), (56, 67), (61, 50), (65, 30), (68, 5)),
    103: ((0, 97), (14, 95), (28, 91.5), (40, 85), (50, 75), (57, 61), (62, 44), (66, 25), (67, 5)), 88: ((0, 94), (12, 93), (25, 90), (38, 84.5), (49, 75), (58, 60), (63, 42), (66, 22), (67, 5)),
    74: ((0, 94), (12, 93), (25, 90), (37, 84), (48, 74.5), (57, 59), (62, 40), (64, 20), (65, 5)), 60: ((0, 95), (12, 94), (24, 89.5), (35, 81.5), (45, 70.5), (53, 55), (58.5, 36), (61, 18), (62, 5)),
    46: ((0, 97), (12, 95.5), (24, 88), (34, 77.5), (43, 65), (50, 50), (55.5, 32), (58, 16), (59, 5)), 36: ((0, 95.5), (12, 94), (23, 86.5), (33, 75), (41.5, 62), (48.5, 46), (53.5, 30), (56, 15), (57, 5)),
    24: ((0, 91.5), (12, 90), (22, 83.5), (31, 72), (39, 59), (46, 44), (51, 28), (54, 14), (55, 5)), 12: ((0, 94), (10, 92.5), (20, 85), (28.5, 73), (36.5, 58), (43.5, 43), (49, 27), (52, 14), (53, 5)),
    3: ((0, 92), (10, 90), (19, 82), (27, 70.5), (35, 56), (42, 42), (47.5, 26), (51, 14), (52, 5)), -20: ((0, 86), (10, 84), (18, 77), (26, 66), (34, 53), (41, 40), (46.5, 25), (50, 14), (51, 5))}
JAW = ((92, 0), (80, 1), (66, 4), (50, 9.5), (33, 18), (16, 30), (4, 50), (-6, 80), (-40, 130)); JAWX = ((92, 10), (80, 18), (66, 27), (50, 37), (33, 45), (16, 51), (4, 54), (-40, 60))
_T = None
def mask(P):
    """signed distance (mm) of the planes of the face"""
    global _T
    ph = np.radians(np.linspace(0, 180, 361)); zz = np.arange(-20, 225.5, .5)
    if _T is None:
        R = []
        for z in sorted(ROWS): a = A(ROWS[z], float); d = a[:, 1] - AX; R.append(line(np.r_[np.arctan2(a[:, 0], d), np.radians((125, 180))], np.r_[np.hypot(a[:, 0], d), a[-1, 0] + 4, a[-1, 0] + 12], ph, True))
        R = A(R); _T = np.stack([line(sorted(ROWS), R[:, j], zz) for j in range(len(ph))], 1)
    x, y, z = P; f = -y - AX; x = np.abs(x); r = np.sqrt(x * x + f * f); u = np.arctan2(x, f) / ph[1]; v = np.clip((z + 20) * 2, 0, len(zz) - 1.001); i = np.clip(v.astype(int), 0, len(zz) - 2); j = np.clip(u.astype(int), 0, len(ph) - 2); s, t = v - i, u - j
    a, b, c, d = _T[i, j], _T[i, j + 1], _T[i + 1, j], _T[i + 1, j + 1]; R = (a * (1 - t) + b * t) * (1 - s) + (c * (1 - t) + d * t) * s; gz = ((c - a) * (1 - t) + (d - b) * t) * 2; ga = ((b - a) * (1 - s) + (d - c) * s) / ph[1]
    m = (r - R) / np.sqrt(1 + gz * gz + (ga / np.maximum(R, 20)) ** 2); q = np.arange(-60, 111.); jz = np.interp(f + AX, q, line([a for a, _ in JAW[::-1]], [b for _, b in JAW[::-1]], q)); jx = np.interp(f + AX, *zip(*JAWX[::-1])); w = np.clip(x / jx, 0, 1.15) ** 2
    m = np.maximum(m, z - 196); return -smin(-m, -(jz * w + (1 - w) * np.minimum(jz, 2.5) - z) * .93, 15.)
def nose(P):
    """the straight ridge that runs on from the forehead, its two flanks and the plane underneath"""
    x, y, z = P; f = -y; x = np.abs(x); q = np.arange(56, 131.); g = lambda t: np.interp(z, q, line(*zip(*t), q))
    rf = g(((58, 112), (61.5, 116.4), (64.5, 117.8), (68, 117.3), (74, 115.0), (82, 111.6), (90, 108.2), (98, 105.2), (106, 103.0), (114, 101.0), (121, 98.0), (130, 92.0))); w0 = g(((58, 6.0), (66, 6.8), (74, 6.0), (82, 5.6), (90, 5.7), (98, 6.1), (106, 6.8), (114, 8.5), (130, 13))); w1 = g(((58, 15), (66, 15.2), (74, 15), (82, 14.6), (90, 14.2), (98, 13.6), (106, 13.6), (114, 17), (130, 25))); bf = g(((58, 84), (66, 80), (74, 76), (82, 73), (90, 70), (98, 68), (106, 70), (114, 80), (130, 88)))
    t = np.clip((x - w0 * .55) / (w1 - w0 * .55), 0, 1); S = t * t * (2.1 - 1.1 * t); s = (2.1 * 2 * t - 3.3 * t * t) * (rf - bf) / (w1 - w0 * .55); d = (f - rf + (rf - bf) * S) / np.sqrt(1 + s * s); d = np.maximum(d, (x - w1 - 4) * .45)
    under = 57.6 + (f - 98) * .22 + .045 * np.maximum(x - 5, 0) ** 1.5; return -smin(-np.maximum(d, z - 128), -(under - z) * .95, 5.)
def face(G):
    k = SCALE_[0]; S = (1, -1); lo, hi = F(-75, 105, -22), F(75, -45, 226); W = lambda a, b: (np.minimum(*[G.tr(q) for q in (a, b)]) - 25 * k, np.maximum(*[G.tr(q) for q in (a, b)]) + 25 * k)
    G.apply(*W(lo, hi), 12 * k, lambda P: mask(G.inv(P)) * k)
    for s in S:                                        # deep sockets under a level brow
        G.tube([F(s * 10, 94.5, 118), F(s * 23, 93.6, 125), F(s * 38, 86.6, 127), F(s * 51, 74, 120)], [2.0, 2.9, 3.0, 2.4], 15, sp=4)
        G.ell(F(s * 32, 97.0, 108.4), (19, 12.0, 11.8), 9, R=rot((0, 1, 0), -s * 4) @ rot((0, 0, 1), s * 22), cut=True); G.ell(F(s * 18.5, 95.5, 106), (6.0, 10.5, 7.5), 8, cut=True)
    G.apply(*W(F(-22, 120, 56), F(22, 84, 130)), 8 * k, lambda P: nose(G.inv(P)) * k)
    G.ell(F(0, 109.6, 65.2), (7.6, 8.4, 6.6), 5)
    for s in S:
        G.ell(F(s * 10.2, 98.6, 63.4), (3.5, 9.4, 5.0), 6.0, R=rot((0, 0, 1), s * 14)); G.tube([F(s * 10.5, 109.5, 68.5), F(s * 14.6, 103, 70.0), F(s * 16.4, 96, 67)], [.1, .3, .2], 3.5, cut=True, sp=4)
        G.ell(F(s * 5.8, 104.5, 59.2), (2.1, 5.2, 3.2), 1.4, R=rot((0, 0, 1), s * 16), cut=True)
    G.tube([F(0, 100.6, 56.5), F(0, 102.4, 48.5)], [1.4, 2.0], 3.2, cut=True)                                                           # philtrum
    for s in S:                                                                                                                       # lips: closed, level, the lower one full
        G.tube([F(s * 27.0, 83.4, 36.2), F(s * 17, 91.2, 40.6), F(s * 7, 96.4, 43.4), F(0, 96.6, 42.6)], [.4, 1.7, 2.4, 2.3], 3.6, sp=4)
        G.tube([F(s * 25.5, 83.6, 35.0), F(s * 15, 92.2, 33.9), F(s * 6.5, 96.2, 33.0), F(0, 96.6, 32.8)], [.4, 2.5, 3.8, 4.0], 3.8, sp=4)
        G.ell(F(s * 28.5, 85.5, 35.4), (2.2, 2.2, 1.4), 6, cut=True)
    q = A([(-28, 84.0, 35.7), (-17, 94.6, 37.9), (-7, 100.4, 39.3), (0, 101.0, 38.9), (7, 100.4, 39.3), (17, 94.6, 37.9), (28, 84.0, 35.7)]); G.tube(q * (1, -1, 1), [.3, 1.6, 2.5, 2.6, 2.5, 1.6, .3], 1.8, cut=True, sp=6)
    for s in S: eye(G, s)
EYE = (31.4, 73.8, 105.4); ER = 15.0
def eye(G, s):
    k = SCALE_[0]; c = F(s * EYE[0], EYE[1], EYE[2]); G.ell(c, ER, .6); g = c + F(0, 1, .02) * ER
    a = np.linspace(0, 2 * PI, 17); G.tube(np.stack([g[0] + 6.3 * np.cos(a), np.full(17, g[1] + 1.0), g[2] + 6.3 * np.sin(a)], 1), .8, .8, cut=True); G.ell(g + F(0, .5, 0), (2.3, 2.0, 2.3), .8, cut=True); G.ell(g + F(-s * 1.0 + 1.4, -.2, 1.3), .8, .4)          # the iris is a cut ring, the pupil a hole with a point of light left standing
    q = ER + 2.0
    def lid(P):
        x, y, z = G.inv(P); x = (x - c[0]) * s; y = y - c[1]; z = z - c[2]; u = x / 17.6; a = np.sqrt(x * x + y * y + z * z) - q
        up = .4 * u + 9.0 * np.maximum(1 - np.abs(u + .12) ** 2.3, 0) ** .85 - .3; lo = .4 * u - 5.6 * np.maximum(1 - np.abs(u - .12) ** 2.4, 0) ** .9 - .3; op = np.maximum(np.maximum(z - up, lo - z) * .9, np.abs(x) - 17.4); return np.maximum(np.maximum(np.maximum(a, -np.maximum(op, y)), y + 3), np.abs(z - 1) - 13.0) * k
    e = np.full(3, 19.5 * k); w = G.tr(c); G.apply(w - e, w + e, 2.2 * k, lid)
    arc = lambda dz, dr, xs: [c + F(s * x, math.sqrt(max((ER + dr) ** 2 - x * x * 1.0 - z * z, 9)), z) for x in xs for z in (dz * (1 - (x / 21) ** 2) + .02 * x,)]
    G.tube(arc(13.4, 2.0, (-13, -8, -3, 3, 9, 14)), [.2, .4, .6, .6, .5, .2], 3.6, cut=True, sp=3)                               # the fold over the upper lid
def neck(G):
    G.tube([F(0, -34, -150), F(0, -20, -95), F(0, -11, -45), F(0, -8, 5), F(0, -6, 60)], [66, 55, 51.5, 51.5, 52], 7, sp=4, seg_k=4)
    for s in (1, -1):
        G.tube([F(s * 50, -18, 58), F(s * 42, 6, 10), F(s * 29, 25, -42), F(s * 15, 27, -92), F(s * 9, 25, -112)], [7, 9, 9, 7.5, 6], 20, sp=4)                              # the two tendons from behind the ears to the pit of the throat
        G.tube([F(s * 30, -40, 0), F(s * 48, -38, -70), F(s * 95, -36, -125), F(s * 150, -34, -150)], [30, 30, 27, 22], 24, sp=4); G.tube([F(s * 8, 22, -124), F(s * 45, 24, -126), F(s * 95, 8, -120), F(s * 140, -18, -122)], [5, 6, 5.5, 5], 16, sp=4)        # shoulder line, collar bone
    G.ell(F(0, 32, -30), (11, 10, 22), 18); G.ell(F(0, -12, -168), (155, 52, 60), 26); G.ell(F(0, 38, -110), (10, 7, 9), 12, cut=True)
GUIDES = A([  # left half of the hair: from the parting over the temple and the ear to the nape; the first along the face, the last over the back of the crown
    [(1.5, 88, 184), (17, 89, 174), (37, 84, 157), (57, 66, 135), (69, 41, 110), (72, 10, 90), (62, -34, 84), (30, -78, 86)],
    [(1.5, 77, 201), (33, 77, 197), (67, 58, 180), (90, 30, 151), (91, -2, 116), (76, -36, 97), (54, -70, 92), (20, -96, 92)],
    [(1.5, 45, 221), (34, 43, 217), (72, 20, 199), (97, -10, 166), (94, -40, 131), (76, -74, 108), (47, -102, 97), (10, -113, 93)],
    [(1.5, 2, 230), (36, -4, 225), (71, -28, 202), (86, -56, 168), (77, -88, 138), (50, -111, 120), (22, -121, 111), (4, -125, 109)],
    [(1.5, -45, 224), (33, -51, 216), (58, -71, 192), (63, -95, 163), (48, -116, 142), (28, -127, 130), (14, -131, 124), (3, -132, 122)]], float)
def guide(u, n):
    v = np.clip(u, 0, 1) * (len(GUIDES) - 1); i = min(int(v), len(GUIDES) - 2); g = lerp(GUIDES[i], GUIDES[i + 1], v - i); c = spline(g, max(2, n // 7)); return np.stack([c[:, 0], -c[:, 1], c[:, 2]], 1)
def hair(G):
    """parted in the middle, combed down over the tips of the ears in broad waves and rolled up at the nape"""
    rs = np.random.RandomState(4); cen = F(0, -14, 110); G.ell(F(0, -14, 134), (86, 90, 82), 6); G.ell(F(0, -40, 112), (70, 64, 34), 10); n = 12
    for s in (1, -1):
        for j in range(n):
            u = (j + rs.uniform(-.18, .18)) / (n - 1); q = guide(u, 42); m = len(q); t = np.linspace(0, 1, m); O = q - cen; O /= np.linalg.norm(O, axis=1, keepdims=True); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, O); amp = np.clip(t / .09, 0, 1) * np.clip((1 - t) / .15, 0, 1)
            ph = 2 * PI * (t * 3.2 + .38 * u) + .5 * (s > 0) + rs.uniform(-.3, .3); q = q + W * (6.4 * amp * np.sin(ph))[:, None] + O * (4.0 * amp * np.cos(ph + 1.1) + rs.uniform(-3.0, 1.2) - 3.0)[:, None]
            r = np.clip(.30 + t / .16, 0, 1) * rs.uniform(8.5, 12.5) * (.50 + .55 * np.sin(PI * np.clip(.13 + .77 * t, 0, 1)) ** .7) * (1 + .10 * np.sin(ph * 2 + j)); G.tube(q * V(s, 1, 1), r, .8)
            for i in range(7):                                         # strands on the lock, winding a little round it
                d = lerp(-.95, .95, i / 6) + rs.uniform(-.10, .10); d = np.clip(d + .30 * np.sin(ph * .5 + i), -.97, .97); k0 = rs.randint(0, m // 5); k1 = m - rs.randint(0, m // 5); e = O * (r * np.sqrt(np.maximum(1 - d * d, .05)))[:, None] + W * (d * r)[:, None]; z = np.sin(np.linspace(0, PI, k1 - k0)) ** .30; G.tube((q + e * .95)[k0:k1] * V(s, 1, 1), .4 + rs.uniform(1.2, 2.4) * z, .8)
        G.ell(F(s * 69, 2, 62), (3.6, 5.5, 8.5), 3)                    # the lobe of the ear under the hair
    for f, z, r in ((.80, 74, 8), (.90, 82, 9), (.92, 92, 9)):
        a = np.linspace(.12, PI - .12, 21); G.tube(np.stack([70 * f * np.cos(a), 40 + 52 * f * np.sin(a) ** .8, z + 4 * np.sin(a * 6 + 9 * f)], 1), r * (1 + .18 * np.sin(a * 5 + 4 * f)), 2)
    G.ell(F(0, -118, 128), (42, 30, 30), 5)
    for j, (rx, f, z, r) in enumerate(((40, -112, 124, 12), (31, -134, 127, 12), (15, -148, 131, 11))): a = np.linspace(0, 2 * PI, 25); G.tube(np.stack([rx * np.cos(a), -f + 5 * np.sin(a * 2 + j), z + rx * .72 * np.sin(a)], 1), r * (1 + .16 * np.sin(3 * a + j)), 2)
def leaf(p, d, n, l, w, u=9, side=0.):
    """one laurel leaf as a closed skin (u + 1 rings of 8 points): long oval with a blunt point on a short stalk, a raised rib, the halves bent up, the tip bent back"""
    d = unit(d); n = unit(n - d * (n @ d)); s = np.cross(d, n); t = np.linspace(0, 1, u + 1); o = np.where(t < .10, .13, np.sin(PI * np.clip((t - .06) / .94, 0, 1) ** .95) ** .62); o[-1] = .02; R = []
    for a, b in zip(t, o):
        c = p + d * l * a + n * (l * .20 * a * a) + s * (side * l * a * a); h = b * w / 2; e = min(.9, .3 + h); R.append([c + s * h * x + n * (h * .30 * abs(x) ** 1.5 + z) for x, z in ((1, 0), (.55, e * .5), (0, e + .55 * (a < .93)), (-.55, e * .5), (-1, 0), (-.55, -e * .5), (0, -e * .9), (.55, -e * .5))])
    return A(R)
STEM = ((93, -2, 122), (95, -4, 160), (90, -7, 204), (75, -11, 248), (43, -17, 292))
def wreath(u=9, every=1):
    """two laurel sprays that rise from behind the ears and nearly meet over the crown: skins (rings, points, 3) in millimetres of the head"""
    L = []
    for s in (1, -1):
        rs = np.random.RandomState(12 if s > 0 else 7); c = spline(A([F(*p) for p in STEM]) * (s, 1, 1), 8) + V(-3 if s > 0 else -9, 0, 0) * np.linspace(.3, 1, 33)[:, None]; n = len(c); q = np.gradient(c, axis=0); r = np.linspace(2.6, 1.3, n); an = np.arange(8) * PI / 4; T = [unit(a) for a in q]; X = [unit(V(s, 0, 0) - t * (V(s, 0, 0) @ t)) for t in T]
        L.append(A([[p + k * (math.cos(a) * x + math.sin(a) * np.cross(t, x)) for a in an] for p, x, t, k in zip(c, X, T, r)]))
        def put(i, out, back, up, l, face): L.append(leaf(lerp(c[i], c[i + 1], rs.rand()), T[i] * (up + rs.uniform(-.18, .18)) + X[i] * (out + rs.uniform(-.2, .2)) + V(0, back + rs.uniform(-.2, .2), 0), V(face[0] * s + rs.uniform(-.35, .35), face[1], face[2] + rs.uniform(-.3, .3)), l * rs.uniform(.88, 1.12), rs.uniform(16.5, 20), u, rs.uniform(-.12, .12)))
        for i in range(1, n - 3, 3 * every): f = i / n; put(i, 1.15 - .45 * f, .05, .55 + .5 * f, 43, (.2, -1, .15))                 # the outer row, broad side to the front
        for i in range(3, n - 3, 3 * every): f = i / n; put(i, .55 - .3 * f, -.62, .75, 40, (.75, -.6, .5))                          # in front of the stem
        for i in range(4, n - 3, 4 * every): f = i / n; put(i, .55 - .5 * f, .75, .75, 40, (.6, .8, .1))                              # and behind it
        for i in range(17, n - 2, 4 * every): put(i, -.85, -.1, .75, 36, (-.3, -1, .2))                                             # inwards only near the top, clear of the hair
        for k in (-.55, 0, .55): L.append(leaf(c[-1], T[-1] + X[-1] * k + V(0, -.2 + .3 * k, 0), V(.2 * k, -1, 0), 42 - 8 * abs(k), 17, u))
    return L
def extra(R, t, k):
    """the wreath as points, normals and triangles"""
    P, N, Q = [], [], []; b = 0
    for g in wreath():
        w = (g * k) @ R.T + t; U, W = w.shape[:2]; a = np.gradient(w, axis=0); c = np.roll(w, -1, 1) - np.roll(w, 1, 1); n = np.cross(a, c); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9); m = w.mean(1, keepdims=True); n *= np.sign(((w - m) * n).sum(-1).mean() or 1); i, j = np.meshgrid(np.arange(U - 1), np.arange(W), indexing="ij"); v = lambda i, j: (b + i * W + j % W).ravel(); Q += [np.stack([v(i, j), v(i + 1, j), v(i + 1, j + 1)], 1), np.stack([v(i, j), v(i + 1, j + 1), v(i, j + 1)], 1)]; P.append(w.reshape(-1, 3)); N.append(n.reshape(-1, 3)); b += U * W
    return np.concatenate(P), np.concatenate(N), np.concatenate(Q).astype(np.int32)
def place(): return rot((0, 0, 1), TURN[1]) @ rot((0, 1, 0), TURN[2]) @ rot((1, 0, 0), TURN[0]), A(AT, float), SCALE
SCALE_ = [1.]
def sculpt(G, R, t, k):
    """the whole head in the volume G; world = R k p + t"""
    SCALE_[0] = k; G.local(R, t, k); face(G); neck(G); hair(G); G.world()
