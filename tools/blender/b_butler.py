"""Carved and cast parts of Butler Library:  blender -b --python tools/blender/b_butler.py -- assets/models [names] [--shot DIR]
Sizes come from the walking-tour frames 1744 to 1764 (close, posed by bundle adjustment) and 154 (the whole front).
Fronts face -Y with the wall plane at y = 0; the origin is the middle of the part's lower edge."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns
from ornaments import strip
DK = (92, 74, 66)                                     # weathered bronze of the reading-room windows, painted dark
def box(b, x0, x1, y0, y1, z0, z1, skip="b"): b.box((x0, y0, z0), (x1, y1, z1), skip)
def bar(b, p, q, w, y0, y1, lod):
    """flat bar between two points of the window plane, p and q = (x, z)"""
    p, q = A(p, float), A(q, float); d = unit(q - p); n = V(-d[1], d[0]) * w / 2; c = [p - n, q - n, q + n, p + n]
    f = [(k[0], y0, k[1]) for k in c]
    if np.cross(q - p, n) < 0: f = f[::-1]
    b.ngon(f)
    if lod == 0:
        g = [(k[0], y1, k[1]) for k in c]
        for i in (0, 2): b.ngon([f[i], g[i], g[(i + 1) % 4], f[(i + 1) % 4]])
def disc(b, x, y, z, prof, seg):
    """turned boss on the wall: prof [(radius, projection)] from the wall outwards"""
    an = 2 * PI * np.arange(seg) / seg; b.grid(np.stack([np.stack([x + r * np.sin(an), np.full(seg, y - p), z + r * np.cos(an)], 1) for r, p in prof], 1), cu=True, flip=True)
    r, p = prof[-1]
    if r > 1e-3: b.ngon([(x + r * math.sin(a), y - p, z + r * math.cos(a)) for a in an[::-1]])

# ---- reading-room window: three lights wide, a lattice of eight-rayed panes 0.835 m high behind heavy transoms ----------------
GW, GH = 2.36, 7.93
def grille(lod):
    b = Build(); b.mat(mat("SASH", DK)); x1 = GW / 2; w = .075
    for s in (-1, 1): box(b, s * x1 - (w if s > 0 else 0), s * x1 + (0 if s > 0 else w), -.06, .06, 0, GH, "btd")
    box(b, -x1, x1, -.06, .06, 0, .09); box(b, -x1, x1, -.06, .06, GH - .09, GH)
    for x in (-.393, .393): box(b, x - .038, x + .038, -.075, .05, 0, GH, "btd")
    for z in (1.47, 3.05, 4.69, 6.33): box(b, -x1, x1, -.07, .05, z - .05, z + .05, "blr")
    p = .835; z = .045 + p
    while z < GH - .1:
        if lod < 2: box(b, -x1, x1, -.035, .02, z - .017, z + .017, "blr")
        else: b.ngon([(-x1, -.03, z - .02), (x1, -.03, z - .02), (x1, -.03, z + .02), (-x1, -.03, z + .02)])
        z += p
    if lod < 2:
        for c in (-.780, 0, .780):
            k = 0
            while .045 + k * p < GH - .3:
                z0 = .045 + k * p; z1 = min(z0 + p, GH - .05); zc = z0 + p / 2; hx, hz = .352, p / 2 - .017; k += 1
                if zc > GH - .1: continue
                for dx, dz in ((hx, 0), (0, hz), (hx, hz), (-hx, hz)): bar(b, (c - dx, zc - dz), (c + dx, min(zc + dz, z1)), .020 if lod == 0 else .024, -.030 + .001 * (dx == 0), .0, lod)
                if lod == 0: disc(b, c, -.028, zc, [(.066, 0), (.066, .012), (.045, .020), (.040, .034), (.016, .042)], 8)
                else: disc(b, c, -.028, zc, [(.066, .012)], 6)
    b.mat(mat("VERDIGRIS", (120, 132, 128)))                                                                       # palmette standing on the sill
    if lod == 2: b.ngon([(-.27, -.12, .06), (.27, -.12, .06), (.26, -.12, .52), (0, -.12, .86), (-.26, -.12, .52)])
    else:
        n = 9; rs = (8, 5)[lod]
        for i in range(n):
            a = math.radians(-104 + 208 * i / (n - 1)); L = .56 - .16 * abs(i - (n - 1) / 2) / ((n - 1) / 2); d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); o = V(0, -.10, .30); t = np.linspace(0, 1, rs)
            pts = [o + d * L * s + V(0, -.05 * math.sin(s * PI) - .03 * s, 0) for s in t]; wd = [.018 + .062 * math.sin(min(1, s * 1.02) * PI * .78) ** 1.2 for s in t]
            b.grid(A([[p - q * e, p - q * e * .45 + V(0, -.028, 0), p + V(0, -.040, 0), p + q * e * .45 + V(0, -.028, 0), p + q * e] for p, e in zip(pts, wd)]), flip=False)
        for s in (-1, 1):                                                                                           # scrolls at its foot
            t = np.linspace(0, 1, (22, 12)[lod]); g = -PI / 2 + s * t * 2.6 * PI; r = .135 * (1 - t) ** .8 + .02; b.tube(np.stack([s * .14 + r * np.cos(g), np.full(len(t), -.12), .16 + r * np.sin(g)], 1), .026 * (1 - .4 * t), 5)
        disc(b, 0, -.10, .30, [(.06, 0), (.06, .05), (.03, .08)], 8); box(b, -.27, .27, -.17, .0, 0, .05)
    return b.obj("grille", 30)

# ---- garland frieze over the ground-floor windows, one unit of 1.23 m -----------------------------------------------------------
PW = 1.23
def swag(lod):
    """crescent of overlapping leaves and fruit hung from two ribbon bows (each unit carries half of both bows)"""
    b = Build(); b.mat(mat("LIMESTONE", (208, 200, 192) if lod == 2 else (166, 158, 149))); rs = np.random.RandomState(7); up = V(0, 0, 1)
    hm = lambda u: max(0, 1 - u * u) ** .60; cen = lambda u: V(u * .455, 0, .115 - .150 * hm(u)); th = lambda u: .018 + .142 * hm(u)      # nearly level along the top, round below
    U = np.linspace(-1, 1, (17, 11, 7)[lod]); sec = np.linspace(-PI / 2, PI / 2, (7, 5, 3)[lod])
    b.grid(A([[cen(u) + V(0, -.012 - .058 * math.cos(t) * (th(u) / .12) ** .6, .045 + th(u) * math.sin(t)) for t in sec] for u in U]), flip=False)
    b.mat(mat("LIMESTONE", (238, 232, 226)))
    if lod < 2:
        for r, (n, off, l, w, h) in enumerate([(17, -.82, .100, .056, .040), (15, -.46, .105, .060, .056), (13, -.08, .105, .060, .062), (13, .30, .095, .056, .058), (15, .74, .075, .046, .042)][:5 if lod == 0 else 4]):
            b.mat(mat("LIMESTONE", ((234, 227, 219), (212, 205, 197), (240, 233, 225), (216, 209, 201), (236, 229, 221))[r]))
            for i in range(n if lod == 0 else n * 2 // 3):
                nn = n if lod == 0 else n * 2 // 3; u = -.93 + 1.86 * (i + .5 * (r % 2) + .25) / nn; T = unit(cen(min(1, u + .02)) - cen(max(-1, u - .02))); k = th(u); o = cen(u) + V(0, -h * (k / .12) ** .5, .045 + k * off); a = math.radians(rs.uniform(-16, 16) + (-62 if u < 0 else 62) * (abs(u) ** .6) + 0)
                d = unit(V(math.sin(-a), 0, -math.cos(a)) * (1 if off < .3 else -.8)); q = V(d[2], 0, -d[0]); t = np.linspace(0, 1, 5 if lod == 0 else 4); z = k / .12 * .5 + .5
                strip(b, [o + d * l * z * (s - .35) + V(0, -.016 * math.sin(s * PI), 0) for s in t], np.repeat(V(0, -1, 0)[None], len(t), 0), w * z * np.sin(np.clip(.12 + .88 * t, 0, 1) * PI) ** .7 + .002, .010, .008, .010, 3)
        for i in range(13 if lod == 0 else 6):
            u = rs.uniform(-.8, .8); k = th(u); r = rs.uniform(.017, .026); c = cen(u) + V(0, -.078 * (k / .12) ** .5, .045 + k * rs.uniform(-.55, .75)); b.ball(c, r, 7 if lod == 0 else 5, 3)
    b.mat(mat("LIMESTONE", (222, 215, 208)))
    for s in (-1, 1):
        n = (9, 6, 3)[lod]; ex = lambda pts, w: strip(b, spline(A(pts, float), max(1, n // len(pts) + 1)), np.repeat(V(0, -1, 0)[None], len(spline(A(pts, float), max(1, n // len(pts) + 1))), 0), w, .010, .006, .0, 3)
        ex([(s * .455, -.024, .150), (s * .53, -.026, .152), (s * .612, -.022, .152)], .016)
        if lod < 2:
            b.ball((s * .608, -.020, .150), (.022, .022, .024), 8, 4)
            ex([(s * .605, -.018, .145), (s * .560, -.022, .06), (s * .590, -.018, -.05), (s * .540, -.022, -.130), (s * .46, -.018, -.165), (s * .38, -.022, -.155), (s * .30, -.016, -.172)], .020)
    for q in b.P: q[:, 1] = q[:, 1] * .8 - .006                                                                     # shallow relief
    return b.obj("swag", 40)

# ---- wrought-iron lantern on its bracket; z = 0 is the foot of the wall bracket ---------------------------------------------------------
def hexring(R, z, y, off=0.): return [(R * math.cos(math.radians(60 * i + 30 + off)), y + R * math.sin(math.radians(60 * i + 30 + off)), z) for i in range(6)]
def lantern(lod):
    b = Build(); I = mat("IRON"); b.mat(I); Y = -.98
    for x in (-.035, .035): pass
    pr = [(0, .0), (-.10, .03), (-.13, .16), (-.22, .19), (-.27, .33), (-.45, .42), (-.56, .56), (-.80, .63), (-1.06, .70), (-1.06, .80), (0, .93)]     # cut plate bracket standing out from the wall
    f = [[(x, y, z) for y, z in pr] for x in (-.035, .035)]; b.ngon(f[0], flip=True); b.ngon(f[1]); b.grid(np.stack([A(f[0]), A(f[1])], 1), cu=True); b.box((-.09, -.03, -.04), (.09, 0, .98), "b")
    seg = (6, 6, 6)[lod]
    def hexl(prof): b.grid(np.stack([A(hexring(r, z, Y)) for r, z in prof], 1), cu=True)
    hexl([(.0, .60), (.07, .62), (.085, .70), (.05, .76), (.05, .98), (.09, 1.02), (.05, 1.08), (.045, 1.16)])
    if lod < 2:
        for i in range(6): a = math.radians(60 * i + 30); d = V(math.cos(a), math.sin(a), 0); t = np.linspace(0, 1, 9 if lod == 0 else 5); b.tube(np.stack([V(0, Y, 1.02) + d * (.04 + .22 * math.sin(q * PI * .62)) + V(0, 0, .26 * q ** 1.2) for q in t]), .018, 5 if lod == 0 else 4, False)
    hexl([(.10, 1.20), (.25, 1.26), (.27, 1.30), (.255, 1.33), (.30, 1.38), (.315, 1.42), (.30, 1.46), (.265, 1.47), (.265, 1.56)])
    R0, R1, z0, z1 = .262, .292, 1.56, 2.30
    b.mat(mat("PAINT", (236, 242, 250))); b.grid(np.stack([A(hexring(R0 - .03, z0, Y)), A(hexring(R1 - .03, z1 + .1, Y))], 1), cu=True); b.mat(I); lo, hi = A(hexring(R0, z0, Y)), A(hexring(R1, z1 + .12, Y)); C = lambda z: V(0, Y, z)
    for i in range(6):
        b.tube([lo[i], hi[i]], .026, 4 if lod else 6, False); j = (i + 1) % 6
        if lod < 2:                                                                                                    # arched head of each pane
            n = 7 if lod == 0 else 4; m = [lerp(lo[i], lo[j], q) for q in (0, 1)]; top = [lerp(hi[i], hi[j], q) for q in np.linspace(.10, .90, n)]; arch = [p - V(0, 0, .03 + .13 * (1 - math.sin(PI * q))) for p, q in zip(top, np.linspace(0, 1, n))]; b.grid(A([arch, top]), flip=False); b.grid(A([[lerp(lo[i], lo[j], .5) * 1, lerp(lo[i], lo[j], .5) + V(0, 0, .03)]] * 2))
        else: b.ngon([lerp(lo[i], hi[i], .86), lerp(lo[j], hi[j], .86), hi[j], hi[i]])
    hexl([(R1, z1 + .02), (.31, z1 + .06), (.31, z1 + .12), (.345, z1 + .16), (.36, z1 + .22), (.34, z1 + .26), (.30, z1 + .27), (.20, z1 + .36), (.06, z1 + .46), (.03, z1 + .48)])
    for i in range(6):                                                                                                 # fleur-de-lis cresting and the long curved horns
        a = math.radians(60 * i + 30); d = V(math.cos(a), math.sin(a), 0); o = V(0, Y, z1 + .25) + d * .33; t = np.linspace(0, 1, (8, 5, 3)[lod]); b.tube(np.stack([o + d * (.03 - .05 * math.sin(q * PI) * (1 - q) + .15 * q * q) + V(0, 0, .56 * q) for q in t]), .017 * (1 - .75 * t) + .002, 5 if lod == 0 else 3, False)
        if lod < 2:
            am = math.radians(60 * i + 60); dm = V(math.cos(am), math.sin(am), 0); q = V(-dm[1], dm[0], 0)
            for k in ((-.10, .0, .10) if lod == 0 else (0,)):
                c = V(0, Y, z1 + .25) + dm * .30 + q * k; h = .17 if k == 0 else .12
                b.tube([c, c + V(0, 0, h * .55), c + V(0, 0, h)], [.013, .020, .003], 5, False)
                for s in (-1, 1): b.tube([c + V(0, 0, h * .4), c + q * s * .035 + V(0, 0, h * .62), c + q * s * .048 + V(0, 0, h * .42)], [.008, .011, .005], 4, False)
    b.tube([V(0, Y, z1 + .45), V(0, Y, z1 + .62), V(0, Y, z1 + .95)], [.022, .026, .004], 6 if lod == 0 else 4, False)
    for x, za, zw in ((.92, z1 + .10, 2.52), (-.92, z1 + .10, 2.52), (.50, 1.42, 1.56), (-.50, 1.42, 1.56)):           # stays back to the wall
        s = 1 if x > 0 else -1; b.tube([V(s * .28, Y + .10, za), V(x, -.02, zw)], .013, 5 if lod == 0 else 3, False)
        if lod < 2: disc(b, x, 0, zw, [(.055, 0), (.055, .02), (.03, .05)], 8)
    return b.obj("lantern", 32)

# ---- entrance: carved architrave with rosettes and beads, hood; bronze screen and doors half a metre inside; z = 0 is the terrace ------
OW, OH = 1.195, 4.53
def door(lod):
    b = Build(); S = mat("LIMESTONE", (240, 230, 222)); b.mat(S)
    prof = [(0, -.50), (0, .015), (.07, .015), (.085, .035), (.16, .035), (.17, .05), (.225, .05), (.24, .085), (.275, .085), (.29, .06), (.315, .045), (.60, .045), (.615, .075), (.68, .075), (.70, .03), (.73, 0)] if lod < 2 else [(0, -.50), (0, .02), (.22, .05), (.6, .05), (.7, .05), (.73, 0)]
    path = lambda o: [(-OW - o, -.02), (-OW - o, OH + o), (OW + o, OH + o), (OW + o, -.02)]; b.grid(A([[(x, -p, z) for x, z in path(o)] for o, p in prof]), flip=True)
    if lod < 2:
        step = .062 if lod == 0 else .124
        for off, p, r in ((.257, .085, .021), (.648, .075, .023)):                                                    # bead mouldings
            q = path(off); L = [length2(q[i], q[i + 1]) for i in range(3)]
            for i in range(3):
                n = max(1, int(L[i] / step)); dx, dz = (q[i + 1][0] - q[i][0]) / n, (q[i + 1][1] - q[i][1]) / n
                for k in range(n): bead(b, q[i][0] + dx * (k + .5), -p, q[i][1] + dz * (k + .5), r if lod == 0 else r * 1.3)
        rz = OH + .455; xs = OW + .455
        for k in range(10):
            for s in (-1, 1): rosette(b, s * xs, -.045, rz - .53 * k, .088, lod)
        for k in range(1, 6): rosette(b, -xs + 2 * xs * k / 6, -.045, rz, .088, lod)
    # hood on consoles: fillets, bead row, soffit and a leafy cyma with a stone gutter edge
    hw = OW + .74; z = OH + .73; pr = [(0, 0), (.06, .0), (.06, .05), (.10, .055), (.10, .12), (.15, .13), (.15, .20), (.22, .215), (.44, .225), (.44, .27), (.47, .285), (.50, .34), (.53, .43), (.565, .54), (.565, .60), (.0, .66)]
    if lod == 2: pr = [(0, 0), (.10, .1), (.15, .21), (.44, .225), (.5, .34), (.565, .6), (0, .66)]
    cut = [pr] if lod == 2 else [pr[:11], pr[10:14], pr[13:]]
    for q, tn in zip(cut, ((255, 255, 255), (150, 143, 133), (204, 198, 188))): b.mat(mat("LIMESTONE", tn)); b.grid(A([[(-hw - o, 0, z + h), (-hw - o, -o, z + h), (hw + o, -o, z + h), (hw + o, 0, z + h)] for o, h in q]).transpose(1, 0, 2), flip=False)      # the hollow behind the leaves is darker with age
    b.mat(S)
    if lod < 2:
        n = 60 if lod == 0 else 30
        for k in range(n): bead(b, -hw - .1 + (2 * hw + .2) * (k + .5) / n, -.10, z + .088, .024 if lod == 0 else .03)
        n = 34 if lod == 0 else 17
        for k in range(n): x = -hw - .14 + (2 * hw + .28) * (k + .5) / n; w = (hw + .14) / n * .62; box(b, x - w, x + w, -.19, -.14, z + .135, z + .195)
        n = 25                                                                                                          # upright leaves on the cyma
        if lod == 0:
            for k in range(n):
                x = -hw - .42 + (2 * hw + .84) * (k + .5) / n; w = .085; t = np.linspace(0, 1, 5); b.grid(A([[(x + u * w * math.sin(min(1, q * 1.05 + .18) * PI * .86), -.500 - .062 * q - .036 * (1 - u * u) * math.sin(q * PI * .8 + .4), z + .30 + .235 * q) for u in (-1, -.5, 0, .5, 1)] for q in t]), flip=True)
        for k in range(-4, 5):                                                                                          # anthemion in the middle of the hood
            if lod == 0: a = math.radians(k * 21); L = .27 - .016 * abs(k); d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); o = V(0, -.60, z + .30); b.grid(A([[o + d * L * t - q * w, o + d * L * t + V(0, -.03, 0), o + d * L * t + q * w] for t, w in ((0, .008), (.4, .02), (.75, .034), (.95, .02), (1, .002))]), flip=True)
    # ---- bronze work
    B = mat("BRONZE", (92, 82, 76)); b.mat(B); y = .42; w = .135
    for s in (-1, 1):
        x0, x1 = (OW - w, OW) if s > 0 else (-OW, -OW + w); box(b, x0, x1, y - .10, y + .1, 0, 3.27, "btd"); box(b, x0 - .02, x1 + .02, y - .13, y, 0, .22); box(b, x0 + .035, x1 - .035, y - .115, y - .10, .34, 2.86); box(b, x0, x1, y, y + .06, 3.27, OH, "btd")
        x0, x1 = (OW - w - .13, OW - w) if s > 0 else (-OW + w, -OW + w + .13); box(b, x0, x1, y - .02, y + .1, 0, 3.0, "btd")
    for o, h, q in ((.13, 2.93, .06), (.15, 2.99, .16), (.20, 3.15, .035), (.25, 3.185, .05), (.30, 3.235, .05)): box(b, -OW, OW, y - o, y + .05, h, h + q)
    xi = OW - w - .13; box(b, -xi, xi, y - .02, y + .06, 2.80, 2.94); box(b, -xi, xi, y - .035, y + .06, 1.98, 2.10); box(b, -.055, .055, y - .03, y + .06, 0, 2.85, "btd")
    for s in (-1, 1):                                                                                                  # sash of each leaf and of the light above it
        a, c = (.055, xi) if s > 0 else (-xi, -.055)
        for zz0, zz1, st in ((2.10, 2.80, .045), (.03, 1.98, .075)):
            box(b, a, a + st, y - .005, y + .05, zz0, zz1, "btd"); box(b, c - st, c, y - .005, y + .05, zz0, zz1, "btd"); box(b, a, c, y - .005, y + .05, zz1 - st, zz1); box(b, a, c, y - .005, y + .05, zz0, zz0 + st)
        if lod < 2:
            for q in (.24, .76): box(b, lerp(a, c, q) - .008, lerp(a, c, q) + .008, y + .0, y + .03, 2.12, 2.78, "btd")
            for zz in (.93, 1.09): b.tube([(a + .05, y - .09, zz), (c - .05, y - .09, zz)], .016, 6 if lod == 0 else 4)
            for xx in (a + .06, c - .06): box(b, xx - .02, xx + .02, y - .10, y, .90, 1.12, "")
    b.mat(mat("VERDIGRIS", (128, 140, 144)))
    for s in (-1, 1): a, c = (.055, xi) if s > 0 else (-xi, -.055); box(b, a + .01, c - .01, y - .02, y + .0, .03, .30)
    # transom screen: fish-scale lattice before a dark board, gilt name
    zt0, zt1 = 3.285, OH; b.mat(mat("PAINT", (222, 216, 210))); b.ngon([(-OW, y + .025, zt0), (OW, y + .025, zt0), (OW, y + .025, zt1), (-OW, y + .025, zt1)]); b.mat(B); box(b, -OW + w, OW - w, y - .02, y + .04, zt1 - .07, zt1); box(b, -OW + w, OW - w, y - .02, y + .04, zt0, zt0 + .04); X = OW - w; nx, nz = 17, 9; dx = 2 * X / nx; dz = (zt1 - zt0 - .11) / nz
    if lod == 0:
        for j in range(nz + 1):
            for i in range(nx + (j % 2)):
                cx = -X + dx * (i + (.5 if j % 2 == 0 else 0)); cz = zt0 + .04 + dz * j; an = np.linspace(PI * .5, -PI * .5, 7) if False else np.linspace(0, PI, 7); r0, r1 = dx * .50, dx * .50 - .020
                P = [[(cx + r * math.cos(a), y - .012, cz + r * math.sin(a) * dz / dx * 2 * .98) for r in (r0, r1)] for a in an]; P = A(P)
                P[:, :, 0] = np.clip(P[:, :, 0], -X, X); P[:, :, 2] = np.clip(P[:, :, 2], zt0, zt1 - .02); b.grid(P, flip=False)
    else:
        for i in range(-nz // 2, nx + nz // 2 + 1, 1 if lod == 1 else 2):
            for s in (-1, 1):
                x0 = -X + dx * i; p = [(x0, zt0 + .04), (x0 + s * dx * nz / 2, zt1 - .07)]
                if min(p[0][0], p[1][0]) < -X or max(p[0][0], p[1][0]) > X: continue
                bar(b, p[0], p[1], .024, y - .012, y, 1)
    if lod < 2:
        for x in (-.63, .63): box(b, x - .02, x + .02, y - .03, y + .04, zt0, zt1, "btd")
        b.mat(mat("PAINT", (214, 166, 92))); b.text("BUTLER", .26, (0, y - .035, 3.94), .02, 1.10, (.90, .175), res=2); b.text("LIBRARY", .26, (0, y - .035, 3.69), .02, 1.10, (.98, .175), res=2)
        for x, zz, wd, h, c in ((-.46, 1.52, .13, .20, (52, 66, 120)), (.40, 1.42, .13, .20, (52, 66, 120)), (-.46, 1.52, .13, .16, (170, 40, 44)), (-.46, 1.24, .10, .13, (228, 226, 220)), (.40, 1.42, .13, .16, (70, 150, 60)), (.40, 1.13, .12, .09, (232, 230, 226))): b.mat(mat("PAINT", c)); q = y + (.014 if c[2] == 120 else .010); b.ngon([(x - wd, q, zz - h), (x + wd, q, zz - h), (x + wd, q, zz + h), (x - wd, q, zz + h)])      # notices taped inside the glass
    b.mat(mat("GRANITE")); box(b, -OW, OW, -.02, .52, -.05, .02)
    return b.obj("door", 32)
def length2(p, q): return math.hypot(q[0] - p[0], q[1] - p[1])
def bead(b, x, y, z, r):
    k = b.verts([(x - r, y, z - r), (x + r, y, z - r), (x + r, y, z + r), (x - r, y, z + r), (x, y - r * 1.1, z)])
    for i in range(4): b.face(k + i, k + (i + 1) % 4, k + 4)
def rosette(b, x, y, z, r, lod):
    if lod: return disc(b, x, y, z, [(r, 0), (r, .018), (r * .8, .012), (r * .3, .02), (r * .25, .034)], 10)
    disc(b, x, y, z, [(r, 0), (r, .016), (r * .93, .022), (r * .84, .010)], 20)
    for i in range(8):
        a = 2 * PI * i / 8; d = V(math.sin(a), 0, math.cos(a)); q = V(d[2], 0, -d[0]); o = V(x, y - .010, z); b.grid(A([[o + d * r * t - q * w * r, o + d * r * t + V(0, -h, 0), o + d * r * t + q * w * r] for t, w, h in ((.2, .05, .014), (.5, .20, .024), (.72, .22, .020), (.86, .04, .004))]))
    disc(b, x, y - .010, z, [(r * .24, 0), (r * .24, .016), (r * .12, .026)], 8)

# ---- framed relief of the seal under each of the three middle windows ----------------------------------------------------------------------
def seal(tris):
    W, H = 2.05, 1.62; G = Grid((-W / 2 - .02, -.16, -.02), (W / 2 + .02, .02, H + .02), .0105); m = mat("LIMESTONE")
    G.apply((-W / 2, -.03, 0), (W / 2, .015, H), 0, lambda P: np.maximum(np.maximum(np.abs(P[0]) - W / 2, np.abs(P[2] - H / 2) - H / 2), np.abs(P[1]) - .012))
    c = (0, .84); G.apply((-.6, -.1, .2), (.6, .01, 1.5), .006, lambda P: np.maximum(np.abs(np.hypot(P[0] - c[0], P[2] - c[1]) - .53) - .030, np.abs(P[1] + .02) - .045))
    G.apply((-.6, -.1, .2), (.6, .01, 1.5), .006, lambda P: np.maximum(np.abs(np.hypot(P[0] - c[0], P[2] - c[1]) - .37) - .012, np.abs(P[1] + .015) - .035))
    for i in range(34): a = 2 * PI * i / 34; G.ell((c[0] + .45 * math.cos(a), -.018, c[1] + .45 * math.sin(a)), (.016, .014, .034), .003, rot((0, -1, 0), math.degrees(a) - 90) if True else None)
    for p, r in (((0, .70), (.16, .05, .20)), ((0, .92), (.085, .05, .13)), ((0, 1.09), (.042, .045, .055))): G.ell((p[0], -.03, p[1]), r, .03)                 # seated figure with children at her knee
    for s in (-1, 1):
        G.tube([(s * .07, -.05, .98), (s * .17, -.07, .92), (s * .24, -.05, 1.02)], [.03, .026, .02], .012, sp=5); G.tube([(s * .06, -.07, .72), (s * .09, -.08, .58), (s * .08, -.05, .50)], [.055, .045, .03], .015, sp=5); G.ell((s * .20, -.035, .60), (.035, .03, .10), .01); G.ell((s * .20, -.04, .72), (.026, .026, .030), .006)
        for k in range(6):                                                                                                                                         # branches filling the corners
            a = math.radians(18 + 24 * k); o = V(s * (.62 + .035 * k), -.02, .28 + .19 * k); G.tube([o, o + V(s * .09, -.025, .055), o + V(s * .17, -.005, .10)], [.012, .034, .006], .008, sp=4, flat=((0, 1, 0), .5)); G.tube([o, o + V(-s * .0, -.025, .09), o + V(s * .05, -.005, .17)], [.012, .030, .006], .008, sp=4, flat=((0, 1, 0), .5))
        G.tube([(s * .56, -.02, .22), (s * .70, -.025, .55), (s * .78, -.02, .95), (s * .84, -.02, 1.32)], [.016, .016, .013, .008], .008, sp=6)
    return G.mesh("seal", m, tris)

# ---- small hanging drop beside the pavilion arches -------------------------------------------------------------------------------------------------
def drop(tris):
    G = Grid((-.14, -.10, -.02), (.14, .02, .72), .005); m = mat("LIMESTONE"); rs = np.random.RandomState(3)
    for k in range(26): t = rs.uniform(0, 1); w = .075 * math.sin(PI * (.15 + .8 * t)) ** .8; G.ell((rs.uniform(-1, 1) * w, -.03 - rs.uniform(0, .02), .06 + .5 * t), (.026, .024, .030), .006)
    G.ell((0, -.01, .32), (.07, .035, .27), .02); G.tube([(0, -.02, .56), (0, -.03, .62), (0, -.02, .68)], [.012, .018, .010], .006, sp=4)
    for s in (-1, 1): G.tube([(0, -.03, .62), (s * .07, -.04, .67), (s * .10, -.03, .60), (s * .03, -.03, .60)], [.010, .018, .014, .008], .006, sp=5, flat=((0, 1, 0), .5))
    return G.mesh("drop", m, tris)

# ---- stone bench beside the door ---------------------------------------------------------------------------------------------------------------------
def bench(lod):
    b = Build(); b.mat(mat("LIMESTONE", (176, 164, 150))); L = 1.32
    b.rect([(-.06, .36), (-.02, .375), (.0, .40), (.0, .47), (-.015, .485)] if lod < 2 else [(0, .37), (0, .485)], L, .24, (0, -.36, 0), bottom=True)
    for s in (-1, 1):
        x = s * .92; pr = [(-.20, 0), (.20, 0), (.20, .06), (.13, .09), (.10, .18), (.15, .29), (.20, .33), (.20, .37), (-.20, .37), (-.20, .33), (-.15, .29), (-.10, .18), (-.13, .09), (-.20, .06)]
        f = [[(x + e, -.36 + y, z) for y, z in pr] for e in (-.09, .09)]; b.ngon(f[0], flip=True); b.ngon(f[1]); b.grid(np.stack([A(f[0]), A(f[1])], 1), cu=True)
    return b.obj("bench", 35)

# ---- carved names ---------------------------------------------------------------------------------------------------------------------------------------
CINZEL = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
def letters(txt, cap, maxw, sp=1.10, depth=.014):
    f = bpy.data.fonts.load(CINZEL, check_existing=True); c = bpy.data.curves.new("t", "FONT"); c.font = f; c.body = txt; c.size = cap / .70; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = sp; c.extrude = depth / 2; c.resolution_u = 2; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = A([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); k = min(1, maxw / (hi - lo)[0]); P -= (lo + hi) / 2; b = Build(); b.mat(mat("LIMESTONE")); v = b.verts(np.stack([P[:, 0] * k, -depth / 2 - P[:, 2], P[:, 1]], 1))
    for p in me.polygons:
        if p.normal.z > -.5: b.face(*[v + i for i in p.vertices])
    bpy.data.objects.remove(o); return b.obj("t", 30)
def worn(lod):
    """two lines of small worn capitals under each reading-room window: strokes only, because the footage does not resolve the names"""
    b = Build(); b.mat(mat("LIMESTONE", (206, 199, 186))); rs = np.random.RandomState(11); cap = .125
    for z, words in ((.21, (4, 8)), (0., (3, 7))):
        n = sum(words) + 1; x = -n * .118 / 2
        for wd in words:
            for k in range(wd):
                g = rs.randint(5); bars = ((0, .02, 0, 1), (.055, .075, 0, 1), (0, .075, .42, .56)) if g == 0 else ((0, .02, 0, 1), (0, .07, 0, .14), (0, .06, .86, 1), (0, .05, .43, .57)) if g == 1 else ((.03, .05, 0, 1), (0, .08, .86, 1)) if g == 2 else ((0, .02, 0, 1), (.055, .075, 0, 1), (0, .075, 0, .13), (0, .075, .87, 1)) if g == 3 else ((0, .02, 0, 1), (0, .07, 0, .14))
                for a, c, lo, hi in bars: b.ngon([(x + a, -.004, z + lo * cap), (x + c, -.004, z + lo * cap), (x + c, -.004, z + hi * cap), (x + a, -.004, z + hi * cap)])
                x += .118
            x += .118
    return b.obj("worn", 30)
FRONT = ["HOMER", "HERODOTUS", "SOPHOCLES", "PLATO", "ARISTOTLE", "DEMOSTHENES", "CICERO", "VERGIL"]
SIDES = ["HORACE", "TACITUS", "ST AUGUSTINE", "AQUINAS", "DANTE", "CERVANTES", "SHAKESPEARE", "MILTON", "VOLTAIRE", "GOETHE"]

def one(name, f, dist, **kw): ship(name, f, dist=dist, **kw)
P = {"butler_col": lambda: one("butler_col", [columns.column("butler_col", "ionic", 11.0, .62, .535, True, "LIMESTONE", "LIMESTONE", l) for l in range(3)], (34, 115, 1e9), ao=.8),
     "butler_grille": lambda: one("butler_grille", [grille(l) for l in range(3)], (24, 75, 1e9), ao=0, shadow=False),
     "butler_swag": lambda: one("butler_swag", [swag(l) for l in range(3)], (14, 42, 1e9), ao=0, ground=False, shadow=False),
     "butler_lantern": lambda: one("butler_lantern", [lantern(l) for l in range(3)], (16, 60, 1e9), ao=.10, ground=False),
     "butler_door": lambda: one("butler_door", [door(l) for l in range(3)], (15, 50, 1e9), ao=.16, collide=True),
     "butler_seal": lambda: one("butler_seal", [seal(t) for t in (5000, 1500, 400)], (22, 60, 1e9), ao=.15, ground=False, shadow=False),
     "butler_drop": lambda: one("butler_drop", [drop(t) for t in (900, 250)], (25, 1e9), ao=.12, ground=False, shadow=False),
     "butler_worn": lambda: one("butler_worn", [worn(0)], (60,), ao=0, ground=False, shadow=False),
     "butler_bench": lambda: one("butler_bench", [bench(l) for l in (0, 2)], (20, 1e9), ao=.5, collide=True)}
for n in FRONT + SIDES: P["butler_n_" + n.replace(" ", "_").lower()] = (lambda n=n: one("butler_n_" + n.replace(" ", "_").lower(), [letters(n, .62, 9.0)], (700,), ao=0, ground=False, shadow=False))
if __name__ == "__main__":
    want, shot = args()
    for n, f in P.items():
        if want and n not in want and not any(w.endswith("*") and n.startswith(w[:-1]) for w in want): continue
        reset(); f()
        if shot:
            o = [q for q in bpy.context.scene.objects if q.type == "MESH"]
            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(900, 760), samples=14)
