"""The Rolling Bench round Grant's Tomb (Pedro Silva and neighbours, 1972 to 1974): seventeen lengths of cast concrete bench with a rolling back, covered with broken tile.
blender -b --python tools/blender/b_rollingbench.py -- assets/models [numbers] [--shot DIR]
Course and heights of the back follow the city's lidar; the pictures in tile are our own, in the spirit of the neighbourhood's (fish, sun, flowers, houses, waves).
A model runs along +X, its seat faces -Y, origin on the ground at the beginning of the length."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
LEN = 7.3; N = 9        # nine lengths, placed seventeen times; all begin and end with the same section
C = dict(w=(222, 218, 206), b=(44, 82, 150), s=(110, 168, 206), t=(38, 128, 132), g=(62, 124, 66), l=(150, 178, 70), y=(226, 186, 58), o=(214, 112, 44), r=(176, 44, 40), p=(204, 118, 134), v=(104, 64, 120), k=(38, 38, 42), n=(120, 78, 50), c=(196, 172, 132), e=(150, 150, 146))
def hs(k, n): v = math.sin(k * 12.9898 + n * 78.233) * 43758.5453; return v - math.floor(v)
def top(k, x):      # height of the back: .4 to 1.4 m in the lidar, in long rolls
    t = x / LEN; w = math.sin(PI * t) ** 2; return .74 + .10 * math.cos(2 * PI * t) + w * (.30 + .26 * math.sin(2 * PI * t * (1 + int(hs(k, 1) * 2)) + 6.28 * hs(k, 2)) + .14 * math.sin(2 * PI * t * 3 + 6.28 * hs(k, 3)))
def sway(k, x): t = x / LEN; return .22 * math.sin(2 * PI * t) * (1 if k % 2 else -1) * (.4 + .6 * hs(k, 5)) + .10 * math.sin(4 * PI * t + 6.28 * hs(k, 6)) * math.sin(PI * t)
def section(k, x):
    """outline from the ground in front over the seat and the back to the ground behind: rows of (y, z)"""
    h = top(k, x); q = sway(k, x); f = -.62; lean = .10 + .05 * math.sin(2 * PI * x / LEN); r = min(.13, h * .12)
    return A([(f + .04, -.10), (f + .02, .10), (f - .02, .34), (f + .01, .41), (f + .07, .445), (f + .25, .43), (f + .44, .425), (f + .53, .46), (f + .58, .56), (f + .58 + lean * .5, .56 + (h - .56) * .5), (f + .60 + lean, h - r * 1.2), (f + .60 + lean + r * .35, h - r * .3), (f + .60 + lean + r, h), (f + .60 + lean + r * 1.65, h - r * .3), (f + .60 + lean + r * 2, h - r * 1.2), (f + .62 + lean * .6 + r * 2, h * .5), (f + .72 + r * 2, -.10)]) + V(q, 0)
class Skin:
    """the surface as (s along, a across) in metres"""
    def __init__(s, k, L):
        s.x = np.linspace(0, L, 61); P = []
        for x in s.x: q = spline(section(k, x), 5); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); t = np.linspace(0, d[-1], 90); P.append(np.stack([np.full(90, x), np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])], 1))
        s.P = np.stack(P); s.W = np.linalg.norm(np.diff(s.P, axis=1), axis=2).sum(1).mean(); s.L = L
        du = np.gradient(s.P, axis=0); dv = np.gradient(s.P, axis=1); n = np.cross(dv, du); s.N = -n / np.linalg.norm(n, axis=2, keepdims=True); s.N *= np.sign((s.N[30, 20] * V(0, -1, .5)).sum())
    def at(s, u, v, o=0.):
        fu = np.clip(np.asarray(u) / s.L, 0, 1) * (s.P.shape[0] - 1); fv = np.clip(np.asarray(v) / s.W, 0, 1) * (s.P.shape[1] - 1); i = np.minimum(fu.astype(int), s.P.shape[0] - 2); j = np.minimum(fv.astype(int), s.P.shape[1] - 2); a = (fu - i)[:, None]; b = (fv - j)[:, None]
        f = lambda Q: (Q[i, j] * (1 - a) * (1 - b) + Q[i + 1, j] * a * (1 - b) + Q[i, j + 1] * (1 - a) * b + Q[i + 1, j + 1] * a * b); return f(s.P) + f(s.N) * o
def cells(L, W, c, seed):
    """broken tiles: Voronoi cells of a shaken grid, shrunk by the width of the joint"""
    rs = np.random.RandomState(seed); nx, ny = int(L / c), int(W / c); out = []; X = np.empty((nx + 2, ny + 2, 2))
    for i in range(nx + 2):
        for j in range(ny + 2): X[i, j] = ((i - .5 + .5 * (j % 2)) * L / nx, (j - .5) * W / ny) + rs.uniform(-.36, .36, 2) * c * (0 if False else 1)
    def cut(p, m, n):
        o = []
        for a, b in zip(p, p[1:] + p[:1]):
            da, db = (a - m) @ n, (b - m) @ n
            if da <= 0: o.append(a)
            if (da < 0) != (db < 0) and abs(da - db) > 1e-12: o.append(a + (b - a) * da / (da - db))
        return o
    for i in range(nx + 2):
        for j in range(ny + 2):
            c0 = X[i, j]; p = [c0 + V(a, b) * c * 1.6 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for a in range(max(0, i - 2), min(nx + 2, i + 3)):
                for b in range(max(0, j - 2), min(ny + 2, j + 3)):
                    if (a, b) != (i, j) and p: d = X[a, b] - c0; q = np.linalg.norm(d); n = d / q; p = cut(p, c0 + n * (q / 2 - .0030), n)
            for m, n in ((V(0, 0), V(-1, 0)), (V(L, 0), V(1, 0)), (V(0, 0), V(0, -1)), (V(0, W), V(0, 1))):
                if p: p = cut(p, m, n)
            if len(p) > 2:
                q = [p[0]]
                for a in p[1:]:
                    if np.linalg.norm(a - q[-1]) > .008: q.append(a)
                if np.linalg.norm(q[0] - q[-1]) <= .008: q.pop()
                if len(q) > 2: out.append((np.mean(q, 0), q))
    return out
# ---- pictures: colour letter for a place (u along, v across from the front foot), per length; H = v of the upper edge of the back
def ground(k, u, v, W): t = k % 6; w = math.sin(u * 2.3 + k) * .12; return ["bsbt", "yoyc", "glgt", "wews", "rorp", "csyw"][t][int((v + w) / .16) % 4]
def disc(u, v, c, r): return math.hypot(u - c[0], v - c[1]) < r
def picture(k, u, v, W, L, rs):
    seat = v < 1.02; bv = v - 1.02; back = W * .60; q = k % 6; e = ground(k, u, v, W)
    if u < .10 or u > L - .10: return "k" if int(v / .14) % 2 else "w"
    if seat:
        if q == 0: return "w" if (int(u / .30) + int(v / .30)) % 2 else "b"
        if q == 1: return "royg"[int((u + .5 * abs(((v / .5) % 1) - .5)) / .22) % 4]
        if q == 2: return "l" if disc(u % .6, v % .5, (.3, .25), .13) else "g"
        if q == 3: return "k" if abs(math.sin(u * 5) * .12 + .72 - v) < .05 else "e" if v > .5 else "s"
        if q == 4: return "p" if disc(u % .5, v % .45, (.25, .22), .10) else "r" if disc(u % .5, v % .45, (.25, .22), .17) else "w"
        return "c" if int(u / .45) % 2 else "n"
    if v > W - .10 - .02 or abs(bv - 0) < .06: return "k" if rs.uniform() < .5 else "b"
    if bv < W * .26 or True:
        x = u; m = L / 2
        if q == 0:                                                                                                       # fish in the sea
            for c, s, a, b in ((1.5, 1, "o", "y"), (4.0, -1, "r", "p"), (6.2, 1, "y", "o")):
                d = (x - c) * s; h = bv - .42 - .05 * math.sin(c * 3)
                if (d / .52) ** 2 + (h / .20) ** 2 < 1: return "k" if disc(d, h, (.32, .05), .05) else (a if int((d + 1) / .12) % 2 else b)
                if -.80 < d < -.45 and abs(h) < (-.40 - d) * .62: return a
            return "s" if math.sin(x * 4 + bv * 9) > .72 else "w" if math.sin(x * 4 + bv * 9) > .60 else e
        if q == 1:                                                                                                       # sun with rays over hills
            r = math.hypot(x - m, bv - .30); a = math.atan2(bv - .30, x - m)
            if r < .27: return "y"
            if r < .33: return "r"
            if r < .95 and bv > .1: return "o" if int(a / .26 + 40) % 2 else "y"
            return "g" if bv < .25 + .12 * math.sin(x * 1.7) else "s" if rs.uniform() < .8 else "w"
        if q == 2:                                                                                                       # flowers on stalks
            i = int(x / .92); cx = (i + .5) * .92; cz = .38 + .10 * math.sin(i * 2.2); d = V(x - cx, bv - cz); r = np.linalg.norm(d); a = math.atan2(d[1], d[0])
            if r < .085: return "y" if i % 2 else "k"
            if r < .25 + .06 * math.cos(6 * a): return "rpvo"[i % 4]
            if abs(d[0]) < .035 and d[1] < 0: return "g"
            if math.hypot(abs(d[0]) - .14, d[1] + .30) < .09: return "l"
            return "w" if rs.uniform() < .82 else "c"
        if q == 3:                                                                                                       # houses of the neighbourhood
            i = int(x / .66); hx = x - i * .66; h = (.42, .62, .34, .70, .50, .58)[(i * 5 + k) % 6]
            if bv < h: return ("y" if (i + int(bv / .13)) % 3 else "k") if (.11 < hx % .30 < .22 and .05 < bv % .17 < .13) else "rnoebc"[(i * 7 + k) % 6]
            return "w" if disc(x, bv, (5.9, .72), .10) else "b"
        if q == 4:                                                                                                       # snake
            c = .40 + .17 * math.sin(x * 2.4 + 1)
            if abs(bv - c) < .115: return "k" if int(x / .16) % 3 == 0 else "g" if int(x / .16) % 3 == 1 else "y"
            return "p" if disc(x % .7, bv % .5, (.35, .25), .06) else "w" if rs.uniform() < .15 else "t"
        r = [math.hypot(x - c, bv - .40) for c in (1.2, 3.0, 4.8, 6.4)]; i = int(np.argmin(r)); r = r[i]                                      # rings and spirals
        if r < .52: return "wrbyok"[int((r + .055 * math.atan2(bv - .40, x - (1.2, 3.0, 4.8, 6.4)[i]) / PI) / .09 + i) % 6]
        return "c" if rs.uniform() < .8 else "w"
def bench(k, lod):
    L = LEN; S = Skin(k, L); W = S.W; b = Build(); rs = np.random.RandomState(k); gr = mat("CONCRETE", (176, 170, 158)); c = (.098, .19, .42)[lod]; b.mat(gr)
    nu, nv = ((30, 26), (16, 13), (8, 8))[lod]; U, Q = np.meshgrid(np.linspace(0, L, nu + 1), np.linspace(0, W, nv + 1), indexing="ij"); P = S.at(U.ravel(), Q.ravel(), -.010 if lod < 2 else -.03).reshape(nu + 1, nv + 1, 3); a = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]); f = a @ (S.N[0, 0]) < 0
    if lod < 2: b.grid(P, flip=f)
    for e in ((0, L) if lod < 2 else ()): m = S.at(np.full(25, e), np.linspace(0, W, 25), -.004); b.ngon(m, flip=(e == 0) ^ True ^ f ^ f) if False else b.ngon(m if e > 0 else m[::-1])
    for m, p in cells(L, W, c, 100 + k):
        p = A(p); t = C[picture(k, m[0], m[1], W, L, rs)]; j = rs.uniform(.86, 1.08); q = int(j * 4) / 4. if lod else round(j * 12) / 12; b.mat(mat("PAINT", tuple(int(min(255, x * q)) for x in t)))
        P = S.at(p[:, 0], p[:, 1], .0); n = np.cross(P[1] - P[0], P[2] - P[0]); g = S.at(m[None, 0], m[None, 1], .01)[0] - S.at(m[None, 0], m[None, 1])[0]; tilt = rs.uniform(-.0022, .0022, 3) if lod == 0 else 0; b.ngon(P + (p - m) @ rs.uniform(-.03, .03, (2, 3)) if lod == 0 else P, flip=(n @ g) < 0)
    return b.obj("bench", 25 if lod == 0 else 40)
if __name__ == "__main__":
    want, shot = args()
    for k in range(N):
        if want and str(k) not in want: continue
        reset(); L = [bench(k, l) for l in range(3)]; ship(f"grant_bench{k}", L, dist=(13, 45, 1e9), ao=.5, collide=True)
        if shot:
            for o in L[1:]: o.hide_render = True
            preview(f"{shot}/bench{k}.png", [L[0]], cam=(LEN / 2 + 1.0, -6.0, 1.7), look=(LEN / 2, 0, .5), lens=38, res=(1200, 500), samples=16)
