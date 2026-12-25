"""Classical columns:  blender -b --python tools/blender/columns.py -- assets/models [names] [--shot DIR]
One line per column in TABLE; everything (three LODs, entasis, flutes, Attic base, capital) is generated from it."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
#  name                  order          height r0   r1   fluted shaft          stone
TABLE = [("col_ionic_low", "ionic", 11.2, .75, .655, True, "LIMESTONE", "LIMESTONE"),
         ("col_ionic_butler", "ionic", 9.6, .62, .54, True, "LIMESTONE", "LIMESTONE"),
         ("col_ionic_earl", "ionic", 7.4, .42, .36, False, "LIMESTONE", "LIMESTONE"),
         ("col_ionic_small", "ionic", 4.2, .26, .22, False, "LIMESTONE", "LIMESTONE"),
         ("col_corinthian_chapel", "corinthian", 6.2, .40, .35, False, "PINKGRANITE", "LIMESTONE"),
         ("col_corinthian_barnard", "corinthian", 13.0, .61, .54, False, "LIMESTONE", "LIMESTONE")]

def arc(cx, cz, r, a0, a1, n, rz=None): return [(cx + r * math.cos(math.radians(a)), cz + (rz or r) * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]
def attic(r, lod):
    """Attic base profile above the plinth, height .70 r: lower torus, fillet, scotia, fillet, upper torus, apophyge"""
    n = (7, 4, 2)[lod]; t0, t1 = .125 * r, .085 * r; z = 0; P = arc(1.36 * r - t0, t0, t0, -80, 90, n); z = 2 * t0; P += [(1.225 * r, z), (1.225 * r, z + .04 * r)]; z += .04 * r
    if lod < 2: P += arc(1.235 * r, z + .085 * r, .085 * r, 262, 118, n, .085 * r)
    z += .17 * r; P += [(1.14 * r, z), (1.14 * r, z + .035 * r)]; z += .035 * r; P += arc(1.19 * r - t1, z + t1, t1, -80, 90, n); z += 2 * t1; P += [(1.075 * r, z), (1.075 * r, z + .05 * r)]; return P, z + .05 * r

def shaft(b, r0, r1, z0, z1, fluted, lod):
    """entasis: straight lower third, then a cosine taper. Flutes: fillet edge, 3 inner points, fillet edge"""
    H = z1 - z0; R = lambda z: r0 - (r0 - r1) * max(0, ((z - z0) / H - .25) / .75) ** 1.55; ap = .10 * r0; nf = 24
    if not fluted or lod == 2:
        seg = (48, 24, 12)[lod]; k = (6, 3, 1)[lod]; zz = [z0, z0 + .4 * ap, z0 + ap] + list(np.linspace(z0 + ap, z1 - ap, k + 1)[1:]) + [z1 - .4 * ap, z1]; of = [.075, .02, 0] + [0] * k + [.015, .05]
        if lod == 2: zz, of = [z0, z0 + H * .33, z0 + H * .7, z1], [0] * 4
        b.lathe([(R(z) + o * r0, z) for z, o in zip(zz, of)], seg); return
    w = math.pi / nf * .80; inner = (A([-1, -.62, 0, .62, 1]), A([-1, 0, 1]))[lod]; an = 2 * math.pi * np.arange(nf) / nf; L = 1.5 * w * r0; ends = (.0, .1, .4, 1.) if lod == 0 else (0, 1.); mid = (4, 2)[lod]; rows = []
    def ring(z, t, off=0.):
        """t in 0..1 flute opening at an end"""
        q = math.sqrt(max(0, 1 - (1 - t) ** 2)); r = R(z) + off; a = (an[:, None] + inner[None] * w * max(q, .02)).reshape(-1); d = np.tile(.40 * w * r0 * 1.45 * np.sqrt(np.maximum(0, 1 - inner ** 2)) ** .9 * q, nf); rows.append(np.stack([(r - d) * np.cos(a), (r - d) * np.sin(a), np.full(len(a), z)], 1))
    ring(z0, 0, .075 * r0)
    if lod == 0: ring(z0 + .4 * ap, 0, .02 * r0)
    a, c = z0 + 1.1 * ap, z1 - 1.0 * ap
    for t in ends: ring(a + L * t, t)
    for i in range(1, mid): ring(lerp(a + L, c - L, i / mid), 1)
    for t in ends[::-1]: ring(c - L * t, t)
    if lod == 0: ring(z1 - .4 * ap, 0, .015 * r0)
    ring(z1, 0, .05 * r0); b.grid(np.stack(rows, 1), cu=True)

def volute_radius(t, R, turns, eye): return (R - eye) * (1 - t / (2 * PI * turns)) ** 1.35 + eye      # t: angle swept from the top
PLAIN = False      # True: no palmettes and a smooth abacus
def ionic_capital(b, r, z0, lod, seg=(20, 10, 6), bol=(24, 12, 7), eh=.42):
    """r: upper shaft radius; z0: volute bottom; seg, bol: points on one turn of a volute and round a bolster; eh: height of the echinus in r. Volutes on the front and back faces, bolsters at the sides. Returns top z."""
    R = .60 * r; eye = .095 * r; turns = 2.55; ex = 1.12 * r; yf = 1.06 * r; n = seg[lod]; rr = lambda t: volute_radius(t, R, turns, eye); ez = z0 + rr(PI); T = np.arange(0, 2 * PI * turns + 1e-6, 2 * PI / n); top = ez + R
    band = lambda t: rr(t) - max(rr(t + 2 * PI) if t < 2 * PI * (turns - 1) else eye * .8, eye * .8)
    # cross-section across the band: (fraction inward, relief): raised fillet, hollow channel, next fillet
    prof = ([(0, 0), (.0, 1), (.17, 1), (.24, .35), (.52, .0), (.86, .42), (1.0, .62)], [(0, 0), (0, 1), (.5, .1), (1., .62)], [(0, 0), (0, .6), (1, .5)])[lod]; dep = .085 * r
    for sy in (1, -1):
        for sx in (1, -1):
            b.at(np.diag([sx, sy, 1.]))
            rows = []; bw = band(0)
            for x in ((0, .5 * ex, ex) if lod == 0 else (0, ex)):          # straight channel from the middle, sagging a little
                sag = .10 * r * (1 - (x / ex) ** 2) if lod < 2 else 0; rows.append([(x, -yf - dep * h, top - f * bw - sag * f) for f, h in prof])
            if lod == 2: T2 = np.linspace(0, 2 * PI, 9)
            else: T2 = T[1:]
            if lod == 2:
                pts = [(ex + rr(t * .9) * math.sin(t), -yf - .5 * dep, ez + rr(t * .9) * math.cos(t)) for t in T2[:-1]]; b.ngon(pts); b.grid(A([[(p[0], -yf, p[2]), p] for p in A(pts)]), cu=True, flip=False)
                b.grid(A(rows), flip=True); continue
            for t in T2: q = rr(t); bw = band(t); out = 1 + .55 * t / (2 * PI * turns); rows.append([(ex + (q - f * bw) * math.sin(t), -yf - dep * (h * out if h else 0) - (.02 * r * t / (2 * PI * turns) if h else 0), ez + (q - f * bw) * math.cos(t)) for f, h in prof])
            b.grid(A(rows), flip=True)
            c = V(ex, -yf - dep * 1.15, ez); k = (12, 6)[lod]; e = eye * 1.0                                                                                          # eye boss
            ring = lambda q, y: [(c[0] + q * math.sin(2 * PI * i / k), c[1] + y, c[2] + q * math.cos(2 * PI * i / k)) for i in range(k)]; b.grid(A([ring(e, .10 * r), ring(e, 0), ring(e * .72, -.025 * r)]).transpose(1, 0, 2), cu=True, flip=True); b.ngon(ring(e * .72, -.025 * r))
    # bolsters: outer turn of the volute carried from front to back with a belted waist
    m = bol[lod]; tt = np.linspace(0, 2 * PI, m + 1)[:-1]; ys = [(-1, 1), (-.92, .985), (-.90, .95), (-.78, .87), (-.55, .75), (-.30, .69), (-.19, .68), (-.18, .76), (-.12, .79), (-.06, .76), (-.05, .73), (0, .73)] if lod == 0 else [(-1, 1), (-.6, .72), (0, .70)] if lod == 1 else [(-1, 1), (0, .8)]; ys = ys + [(-y, q) for y, q in ys[-2::-1]]
    for sx in (1, -1):
        b.at(np.diag([sx, 1., 1.])); P = []
        for t in tt:
            q = rr(t * .97); row = []
            for y, k in ys: lf = 1; row.append((ex + q * k * lf * math.sin(t), y * (yf), ez + (1 - k) * .28 * R + q * k * lf * math.cos(t)))
            P.append(row)
        b.grid(A(P), cu=True)
    b.at()
    # echinus with egg-and-dart, astragal below it
    ze = ez - .22 * r; ne = 16; hw = eh * r
    if lod == 0:
        seg = ne * 9
        def eggs(a, rad, z):
            u = (a * ne / (2 * PI)) % 1 - .5; v = (z - ze) / hw; e = np.clip(1 - (u / .33) ** 2 - ((v - .66) / .60) ** 2, 0, None) ** .5; d = np.exp(-((np.abs(u) - .5) / .07) ** 2) * .55 * (v < .97); s = (v > .02) & (v < .99); return rad + r * .16 * (e + d - .5) * s
        b.lathe([(1.0 * r, ze - .0 * r)] + [(r * (1.02 + .24 * math.sin(v * PI / 2)), ze + hw * v) for v in (.08, .16, .3, .46, .62, .78, .92, 1.)], seg, mod=eggs)
        b.lathe(arc(1.0 * r, ze - .055 * r, .055 * r, -90, 90, 5), 56)
    else: b.lathe([(1.0 * r, ze - .1 * r), (1.08 * r, ze - .05 * r), (1.02 * r, ze)] * (lod < 2) + [(1.04 * r, ze), (1.18 * r, ze + hw * .5), (1.26 * r, ze + hw)], (24, 24, 10)[lod])
    # palmette where the volute springs from the echinus
    if lod == 0 and not PLAIN:
        for sy in (1, -1):
            for sx in (1, -1):
                b.at(np.diag([sx, sy, 1.])); o = V(ex - R * .74, -yf - .06 * r, top - .50 * R)
                for i, (a, l) in enumerate([(-100, .22), (-72, .26), (-46, .28), (-22, .28)]):
                    d = V(-math.cos(math.radians(a)) * -1, 0, math.sin(math.radians(a))); d = V(-abs(math.cos(math.radians(a))), 0, math.sin(math.radians(a))); nrm = V(-d[2], 0, d[0]); L = l * r; cen = [(0, .02, 0), (.4, .05, .03), (.8, .05, .035), (.96, .03, .03), (1, 0, .015)]; pts = []
                    for f, wd, h in cen: p = o + d * L * f; pts.append([p + nrm * wd * r - V(0, 0, 0), p + V(0, -(h + .03) * r, 0), p - nrm * wd * r])
                    b.grid(A(pts), flip=False)
        b.at()
    # abacus: cavetto + ovolo with a leaf moulding
    za = top; hx = 1.40 * r; hy = 1.20 * r; h = .17 * r
    b.box((-ex + .2 * R, -yf * .97, top - .5 * R), (ex - .2 * R, yf * .97, top), skip="t")
    b.rect([(-.10 * r, za), (-.10 * r, za + .02 * r), (-.05 * r, za + .06 * r), (-.03 * r, za + .11 * r), (.02 * r, za + .115 * r), (.02 * r, za + h)] if lod < 2 else [(-.08 * r, za), (0, za + .1 * r), (0, za + h)], hx, hy, bottom=lod < 2)
    if lod == 0 and not PLAIN:
        for ax in range(4):
            half, off = ((hx, hy) if ax % 2 == 0 else (hy, hx)); k = 9 if ax % 2 == 0 else 8; b.at(rot((0, 0, 1), 90 * ax))
            for i in range(k):
                x = (i + .5) / k * 2 * half - half; wd = half / k * .82; pts = [[(x + u * wd * (1 - .75 * (1 - v) ** 3), -off + .075 * r - (.105 * math.sin(v * 1.9) ** .8 * (1 - .5 * u * u)) * r, za + (.005 + .115 * v) * r) for v in (1, .7, .4, .15, 0)] for u in (-1, -.6, 0, .6, 1)]; b.grid(A(pts), flip=True)
        b.at()
    return za + h

def leaf_relief(u, t):
    """Byzantine acanthus on a flat blank: u -1..1 across, t 0..1 up; scalloped outline, raised rib, fanned drill veins, nodding tip"""
    wid = np.clip(1.02 - .55 * t ** 3 - .45 * np.clip((t - .8) / .2, 0, 1) ** 2, .02, None) * (.94 + .06 * np.cos(t * 2 * PI * 2.5)); e = np.clip(1 - np.abs(u) / wid, 0, 1); body = smooth(e * 3.2) * (t < 1) * (t >= 0)
    vein = np.cos((np.abs(u) * 1.7 / wid - t * 1.9) * 2 * PI) * np.clip(e * 3, 0, 1) * np.clip((np.abs(u) - .12) * 5, 0, 1); rib = np.exp(-(u / .10) ** 2) * (1 - .4 * t); nod = smooth((t - .55) / .33) * np.clip(1 - (t - .90) / .12, 0, 1) * np.sqrt(np.clip(1 - (u / wid) ** 2, 0, 1)); return body * (.075 + .024 * vein + .05 * rib) + .20 * nod * body
def corinthian_capital(b, r, z0, lod):
    """Byzantine basket: bell running from circle to square, two tiers of acanthus in relief, corner volutes, heavy abacus with bosses"""
    H = 2.25 * r; seg, k = ((160, 32), (48, 9), (12, 2))[lod]; an = 2 * PI * np.arange(seg) / seg; v = np.linspace(0, 1, k + 1)[None]; a = an[:, None]; up = V(0, 0, 1); sq = 1 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))); rad = r * (1.0 + .10 * v + .22 * v ** 3) * (1 + (np.minimum(sq, 1.28) - 1) * .95 * smooth((v - .4) / .6))
    if lod < 2:
        h = 0
        for n, top, ph in ((8, .72, 0.), (8, .44, .5)): x = a * n / (2 * PI) + ph; u = (x + .5) % 1 * 2 - 1; h = np.maximum(h + 0 * u, leaf_relief(u * 1.0, v / top) * (1 if top > .5 else 1.15) + (.03 if top < .5 else 0) * (v < top))
        q = (a * 4 / (2 * PI) + .5) % 1 - .5; w = np.hypot(q * 5.2, (v - .82) * 5.5); h = h + (.07 * np.exp(-((w - .62) / .16) ** 2) + .10 * np.exp(-(w / .25) ** 2)); rad = rad + h * r                       # wreathed boss on each face
    P = np.stack([rad * np.cos(a), rad * np.sin(a), z0 + H * .88 * v + 0 * a], 2); b.grid(P, cu=True); b.lathe(arc(1.02 * r, z0 - .02 * r, .07 * r, -90, 90, (5, 3, 2)[lod]), (48, 24, 12)[lod])
    for i in range(4):                                                                                                    # corner volutes
        ca = PI / 4 + i * PI / 2; o = V(math.cos(ca), math.sin(ca), 0); s = V(-math.sin(ca), math.cos(ca), 0); c = o * 1.56 * r + up * (z0 + H * .70); n = (30, 12, 7)[lod]; pts = [o * 1.10 * r + up * (z0 + H * .40), o * 1.25 * r + up * (z0 + H * .60)]
        for t in np.linspace(0, 1, n): q = .27 * r * (1 - t) ** .8 + .035 * r; g = PI * .80 - t * 2 * PI * (1.7 if lod == 0 else 1.); pts.append(c + o * q * math.cos(g) + up * q * math.sin(g))
        T = np.gradient(A(pts), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); th = .04 * r; nr = np.cross(np.repeat(s[None], len(pts), 0), T); w = [.20 * r * (1 - .15 * j / len(pts)) for j in range(len(pts))]; b.grid(A([[p - s * e + m * th, p + s * e + m * th, p + s * e - m * th, p - s * e - m * th] for p, m, e in zip(pts, nr, w)]), cv=True)
        if lod == 0: b.at(np.stack([o, -s, up], 1)); b.tube([(1.56 * r, y, z0 + H * .70) for y in (-.23 * r, .23 * r)], .075 * r, 10); b.at()
    zt = z0 + H * .88; m = (8, 3, 1)[lod]; pr = [(1.26, -.04), (1.32, .04), (1.33, .10), (1.42, .13), (1.42, .27)] if lod < 2 else [(1.32, 0), (1.42, .27)]; R = []                 # concave-sided abacus
    for f, z in pr:
        loop = []
        for i in range(4):
            a0 = -PI / 4 + i * PI / 2; c0 = V(math.cos(a0), math.sin(a0)) * f * 1.40 * r; c1 = V(math.cos(a0 + PI / 2), math.sin(a0 + PI / 2)) * f * 1.40 * r; mid = V(math.cos(a0 + PI / 4), math.sin(a0 + PI / 4))
            for t in np.linspace(.05, .95, m + 1): p = lerp(c0, c1, t) - mid * .13 * r * (1 - (2 * t - 1) ** 2); loop.append((p[0], p[1], zt + z * r))
        R.append(loop)
    b.grid(A(R).transpose(1, 0, 2), cu=True); b.ngon(R[-1]); b.ngon(R[0], flip=True); return zt + .27 * r

def column(name, order, H, r0, r1, fluted, sm, bm, lod):
    b = Build(); st = mat(bm); hp = .30 * r0; b.mat(st); b.rect([(0, 0), (0, hp)], 1.37 * r0, 1.37 * r0); pr, zb = attic(r0, lod); b.lathe([(r, z + hp) for r, z in pr], (64, 28, 12)[lod]); zb += hp
    probe = Build(); probe.mat(st); cap = (ionic_capital if order == "ionic" else corinthian_capital); hc = cap(probe, r1, 0, 2); zc = H - hc; neck = .13 * r1 if order == "ionic" else -.10 * r1
    b.mat(mat(sm)); shaft(b, r0, r1, zb, zc + neck, fluted, lod); b.mat(st); top = cap(b, r1, zc, lod); assert abs(top - H) < 1e-6; return b.obj(name, 40)

if __name__ == "__main__":
    want, shot = args()
    for row in TABLE:
        if want and row[0] not in want: continue
        reset(); L = [column(*row, lod=i) for i in range(3)]; H = row[2]; ship(row[0], L, dist=(max(14, 3.2 * H), 11 * H, 1e9), ao=.8)
        if shot:
            for o in L[1:]: o.location.x = 1e3; o.hide_render = True
            r = row[4]; preview(f"{shot}/{row[0]}_cap.png", [L[0]], cam=(-3.0 * r, -8.6 * r, H - 3.2 * r), look=(0, 0, H - .9 * r), res=(760, 620), samples=20); preview(f"{shot}/{row[0]}_base.png", [L[0]], cam=(-3.5 * r, -9 * r, 3.4 * r), look=(0, 0, 1.0 * r), res=(620, 480), samples=16)
            for i in (1, 2): L[i].hide_render = False; L[0].hide_render = True; L[i].location.x = 0; L[3 - i].hide_render = True; preview(f"{shot}/{row[0]}_l{i}.png", [L[i]], cam=(-3.0 * r, -8.6 * r, H - 3.2 * r), look=(0, 0, H - .9 * r), res=(380, 310), samples=12)
