"""Tables, stools and chairs that stand outdoors on the campus, measured in the 4K films (see each function).
  blender -b --python tools/blender/tables.py -- assets/models [name ...]        (env STREET_PREVIEW=dir also renders each model)
Placed by src/area_tables.cpp. Long pieces lie along Y so that the grain of the engine's wood sheet runs with the boards."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; ZINC = ("ALU", (150, 150, 152)); RUBBER = "RUBBER"; FR = ("IRON", (216, 216, 220))      # duller paint than the round tables have (tableCoat in gbuffer.frag)

def fillet(P, R, n=8):
    """corners of a path in a plane rounded with the radii R (one for each inner corner)"""
    n = (n, max(2, n // 2), 2)[L.Q]; o = [tuple(P[0])]
    for a, b, c, r in zip(P, P[1:], P[2:], R):
        a, b, c = (Vector(q) for q in (a, b, c)); u, w = (a - b).normalized(), (c - b).normalized(); th = u.angle(w)
        if r <= 0 or th > pi - .01: o.append(tuple(b)); continue
        t = min(r / math.tan(th / 2), (a - b).length * .98, (c - b).length * .98); r = t * math.tan(th / 2); m = b + (u + w).normalized() * (r / sin(th / 2)); p, q = b + u * t - m, b + w * t - m; ph = p.angle(q)
        o += [tuple(m + (p * sin(ph * (1 - i / n)) + q * sin(ph * i / n)) / sin(ph)) for i in range(n + 1)]
    return o + [tuple(P[-1])]

def strap(b, path, w, t, m=I, r=.0022):
    """flat bar w wide (along local Y) and t thick laid along a path of (x, z): edges rolled at full detail, a box farther off, a two-sided ribbon far away"""
    P = [Vector((p[0], p[1])) for p in path]; k = len(P)
    sec = [(-w / 2 + r, -t / 2), (w / 2 - r, -t / 2), (w / 2, -t / 2 + r), (w / 2, t / 2 - r), (w / 2 - r, t / 2), (-w / 2 + r, t / 2), (-w / 2, t / 2 - r), (-w / 2, -t / 2 + r)] if L.Q == 0 else [(-w / 2, -t / 2), (w / 2, -t / 2), (w / 2, t / 2), (-w / 2, t / 2)]
    n = len(sec); v = []
    for i in range(k):
        a = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized(); c = (P[i + 1] - P[i]).normalized() if i < k - 1 else a; d = (a + c).normalized(); q = 1 / max(.5, d.dot(a)); nx, nz = -d.y * q, d.x * q
        v += [(P[i].x + nx * h, y, P[i].y + nz * h) for y, h in sec]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)] + [tuple(reversed(range(n))), tuple((k - 1) * n + j for j in range(n))]
    b.add(v, f, m)

def bolt(b, r=.0085, h=.006):
    """round head on the local XY plane, facing +z"""
    if L.Q == 0: b.lathe([(r * 1.25, 0), (r * 1.25, .0015), (r, .0018), (r * .92, h * .6), (r * .55, h), (0, h * 1.1)], 10, I, exact=True, tol=0)

def spun_top(b, R, H, rim=.045):
    """sheet steel top, spun: flat with a turned down rolled rim, a hole for a parasol in the middle"""
    p = [(.0215, H - rim), (R - .035, H - rim + .012), (R - .030, H - rim + .002), (R - .022, H - rim), (R - .006, H - rim), (R - .001, H - rim + .003), (R, H - rim + .008), (R, H - .012), (R - .0012, H - .007), (R - .0045, H - .0028), (R - .010, H - .0006), (R - .016, H)]
    b.lathe(p + [(R * .55, H), (.026, H), (.0225, H - .002), (.0215, H - .006), (.0215, H - rim)] if L.Q < 2 else [(0, H - rim + .01), (R, H - rim), (R, H - .008), (R - .01, H), (0, H)], 84, I, exact=False)
    if L.Q == 2: return
    b.cyl(.027, H - rim - .12 if R < .4 else .43, H - rim + .012, 14, I)

def strap_table(feet=True):
    """36 inch round table with three curved seats of thirteen flat bars, six bent tubes of 60 mm: fitted to tour 552, 600, 648 and 1392 (pads under the ends of the
    tubes) and kid 2710 (feet=False: low round glides instead)"""
    b = B(48); H = .775; ring = .126; tr = .030; zb = tr + (.008 if feet else .014); a = radians(30)
    spun_top(b, .457, H); b.cyl(.17, H - .052, H - .034, 24, I, .002) if L.Q < 2 else None
    leg = fillet([(.755, 0, .305), (1.12, 0, zb), (ring, 0, zb), (ring, 0, H - .045)], (.088, .105), 9)
    for k in range(6):
        with b.at(rz=30 + 60 * k):
            b.tube(leg, tr, 16, I, tol=.7)
            if L.Q < 2:         # gusset under the end of the seat, the cross bar on it, the pads on the ground
                with b.at(0, .004, 0, rx=90): b.plate([(.655, .372), (.885, .372), (.875, .352), (.812, .272), (.735, .272), (.668, .352)], .008, I, bev=.0015)
                b.box((.605, -.026, .3665), (1.0, .026, .3745), I, .002)
                if feet:
                    for r0, r1 in ((.80, .985), (.062, .235)):
                        with b.at((r0 + r1) / 2, 0, 0): b.plate(rrect(r1 - r0, .046, .020, 4), .008, I, bev=.0015)
                    if L.Q == 0:
                        with b.at(.955, 0, .008): b.lathe([(.011, 0), (.011, .0065), (.0098, .008), (0, .008)], 6, ZINC, exact=True, tol=0)
            elif feet: b.box((.80, -.022, 0), (.985, .022, .008), I, skip="-z")
            if not feet and L.Q < 2:
                for r in (.84, .22):
                    with b.at(r, 0, 0): b.lathe([(0, 0), (.020, 0), (.022, .002), (.020, .017), (0, .017)], 12, RUBBER)
        with b.at(rz=60 * k):       # plates that tie each tube to the next
            x = ring * cos(a); w = ring - 2 * tr + .022
            for z0, z1 in ((.60, .728), (.487, .555)): b.box((x - .004, -w / 2, z0), (x + .004, w / 2, z1), I, .0012, skip="" if L.Q < 2 else "+z-z")
            for z in (.672, .521):
                with b.at(x + .004, 0, z, ry=90): bolt(b)
    si, so, hs, t, w, rn = .592, 1.012, .432, .006, .038, .030; ha = .512; n = 13; zt = hs - t / 2; m = (7, 2, 1)[L.Q]
    ro, ri = so - t / 2 - rn, si + t / 2 + rn
    P = [(ri + .03, zt - 2 * rn), (ri, zt - 2 * rn)] + [(ri - rn * sin(pi * i / m / 1), zt - rn - rn * cos(pi * i / m)) for i in range(1, m)] + [(ri, zt), ((ri + ro) / 2, zt), (ro, zt)] + [(ro + rn * sin(pi * i / m), zt - rn + rn * cos(pi * i / m)) for i in range(1, m)] + [(ro, zt - 2 * rn), (ro - .03, zt - 2 * rn)]
    if L.Q: P = [P[1]] + [(si + t, zt - rn * 1.5), (si + t, zt - rn * .5), (ri - rn * .5, zt), (ro + rn * .5, zt), (so - t, zt - rn * .5), (so - t, zt - rn * 1.5)] + [P[-2]] if L.Q == 1 else [(si + .01, zt - .05), (si + .01, zt), (so - .01, zt), (so - .01, zt - .05)]
    for k in range(3):
        for i in range(n):
            with b.at(rz=120 * k + math.degrees(-ha + 2 * ha * i / (n - 1))): strap(b, P, w, t)
        for r in (ri, ro) if L.Q < 2 else (so - .02,):   # round bars inside the two noses
            b.tube([(r * cos(2 * pi * k / 3 + q), r * sin(2 * pi * k / 3 + q), zt - 2 * rn + .0145) for q in [(-ha - .012 / r) + 2 * (ha + .012 / r) * i / (14, 7, 3)[L.Q] for i in range((14, 7, 3)[L.Q] + 1)]], .0115, 9, I, tol=.4)
    return b

def cafe_table():
    """round table on four bent bars gathered by a plate at the waist, a peg under each foot: strip of setts before Greene Hall (tour 1072, 1076, 1144), Furnald garden"""
    b = B(48); H = .745; spun_top(b, .457, H, .042); b.cyl(.16, H - .050, H - .032, 20, I, .002) if L.Q < 2 else None
    P = bez([(.150, 0, H - .036), (.118, 0, .60), (.085, 0, .46), (.076, 0, .34), (.106, 0, .235), (.180, 0, .140), (.285, 0, .075), (.435, 0, .040)], (6, 3, 1)[L.Q])
    for k in range(4):
        with b.at(rz=45 + 90 * k):
            b.tube(P, .0135, 10, I, tol=.6)
            if L.Q < 2: b.tube([(.295, 0, .008), (.295, 0, .068)], .010, 8, I)
            if L.Q == 0:
                with b.at(.295, 0, 0): b.lathe([(0, 0), (.014, 0), (.016, .003), (.014, .012), (0, .012)], 10, RUBBER)
    with b.at(0, 0, .298, rz=0): b.plate(rrect(.142, .142, .022, 3), .034, I, bev=.002) if L.Q < 2 else b.box((-.06, -.06, 0), (.06, .06, .034), I)
    return b

def arm_chair():
    """stacking armchair of flat bars that run from the top rail down the back and over the seat; arms curl over the front posts (tour 1072, 1076, 1080; feb21 1640)"""
    b = B(48); X = .262; w, t = .038, .004
    def bar(p, r=.0125, tol=.6): b.tube([(x, y, z) for x, y, z in p], r, 8, I, tol=tol)
    for s in (-1, 1):
        rear = bez([(s * (X + .022), .325, .012), (s * (X + .010), .278, .16), (s * X, .246, .34), (s * X, .243, .46), (s * X, .262, .64), (s * X, .315, .872)], (5, 2, 1)[L.Q]); front = bez([(s * (X + .012), -.262, .012), (s * (X + .004), -.246, .16), (s * X, -.232, .36), (s * X, -.228, .598)], (5, 2, 1)[L.Q])
        bar(rear); bar(front)
        for y, x in ((.325, X + .022), (-.262, X + .012)):
            if L.Q < 2:
                with b.at(s * x, y, 0): b.lathe([(0, 0), (.014, 0), (.0165, .003), (.0165, .016), (.012, .022), (0, .022)], 10, RUBBER)
        # arm: flat bar that rises to the front and curls down round the post
        c = (-.226, .606); n = (9, 4, 2)[L.Q]; arm = bez([(.252, .575), (.14, .592), (.0, .618), (-.13, .638), (-.215, .6395)], (4, 2, 1)[L.Q]) + [(c[0] - .0335 * sin(q), c[1] + .0335 * cos(q)) for q in [pi * 1.35 * i / n for i in range(1, n + 1)]]
        with b.at(s * X, 0, 0, rz=90): strap(b, [(y, z) for y, z in arm], .030, .006)
        # side rail of the seat with a round nose
        with b.at(s * (X - .015) - .005, 0, 0, rx=90, rz=90): b.plate([(.250, .386), (.250, .430), (-.262, .430)] + [(-.262 - .021 * sin(q), .409 + .021 * cos(q)) for q in [pi * i / 6 for i in range(1, 6)]] + [(-.262, .388)] if L.Q < 2 else [(.25, .388), (.25, .43), (-.28, .43), (-.28, .388)], .010, I, bev=.0015)
    n = 8; P = fillet([(-.274, .372), (-.274, .436), (-.02, .420), (.150, .430), (.300, .866)], (.030, .5, .075), 7) if L.Q == 0 else [(-.274, .39), (-.266, .425), (-.02, .422), (.13, .43), (.175, .47), (.300, .866)] if L.Q == 1 else [(-.27, .428), (.145, .428), (.300, .866)]
    for i in range(n):
        with b.at(-.217 + .434 * i / (n - 1), 0, 0, rz=90): strap(b, P, w, t)
    for y, z, k in ((-.262, .402, 1), (.03, .407, 0), (.205, .408, 1)):                          # cross bars under the seat
        if L.Q < 2 or k: b.box((-X, y - .003 if k else y - .015, z - (.018 if k else .003)), (X, y + .003 if k else y + .015, z + (.018 if k else .003)), I, .001)
    with b.at(0, .3095, .855, rx=-18.8): b.box((-X - .013, -.004, -.020), (X + .013, .004, .021), I, .002)
    if L.Q == 0:
        for s in (-1, 1):
            with b.at(s * .205, .3095, .855, rx=-18.8):
                with b.at(0, .004, 0, rx=-90): b.lathe([(.0075, 0), (.0075, .003), (.004, .005), (0, .0055)], 10, ZINC, exact=True, tol=0)
    return b

GREY = [(187, 184, 179), (172, 169, 165), (197, 194, 188), (179, 176, 173), (164, 161, 157), (191, 189, 184)]
def planks(b, W, Ln, z, n, th=.025, gap=.005, seed=0):
    """n boards, wide and narrow in turn (sept 904 rectified: 89 and 64 mm, the trade's 1 x 4 and 1 x 3 inch), about 5 mm apart, 25 mm thick against legs of 50 (tour 1006)"""
    if L.Q == 2: b.box((-W / 2, -Ln / 2, z - th), (W / 2, Ln / 2, z), ("WOOD", GREY[0])); return
    rs = np.random.RandomState(seed); k = (W - gap * (n - 1)) / (.089 * ((n + 1) // 2) + .064 * (n // 2)); x = -W / 2
    for i in range(n):
        w = (.064 if i & 1 else .089) * k; e = rs.uniform(-.0025, .0025); dz = rs.uniform(-.0014, .0008); g = GREY[(i * 5 + i // 3 + seed) % 6]
        if L.Q == 0:            # board with worn, rounded edges
            with b.at(x + w / 2, -Ln / 2 + e, z - th / 2 + dz, rx=-90): b.plate(rrect(w, th, .004, 2), Ln, ("WOOD", g))
        else: b.box((x, -Ln / 2 + e, z - th + dz), (x + w, Ln / 2 + e, z + dz), ("WOOD", g))
        if i < n - 1: b.add([(x + w - .001, -Ln / 2 + .01, z - .014), (x + w + gap + .001, -Ln / 2 + .01, z - .014), (x + w + gap + .001, Ln / 2 - .01, z - .014), (x + w - .001, Ln / 2 - .01, z - .014)], [(0, 1, 2, 3)], ("WOOD", (52, 48, 44)))      # dirt that lies in the gaps
        x += w + gap

def plank_frame(b, W, Ln, z, leg, seed, n):
    """black frame of square tube: legs in the corners up to the boards, rails a finger's width lower, held by spacers"""
    planks(b, W, Ln, z, n, seed=seed); zt = z - .025; x, y = W / 2 - leg / 2 - .004, Ln / 2 - leg / 2 - .012; bv = .003; r0, r1 = zt - .068, zt - .026
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * x, sy * y); b.box((c[0] - leg / 2, c[1] - leg / 2, .006 if L.Q == 0 else 0), (c[0] + leg / 2, c[1] + leg / 2, zt), FR, bv)
            if L.Q == 0: b.box((c[0] - leg / 2 - (.026 if sx > 0 else .002), c[1] - leg / 2 - .002, 0), (c[0] + leg / 2 + (.026 if sx < 0 else .002), c[1] + leg / 2 + .002, .006), FR)      # flat plate welded under the foot, a tongue of it towards the middle (tour 1184, sept 902)
        b.box((sx * (x + leg / 2) - (.030 if sx > 0 else 0), -y, r0), (sx * (x + leg / 2) + (0 if sx > 0 else .030), y, r1), FR, bv if L.Q == 0 else 0)
        if L.Q < 2: b.box((sx * (x + leg / 2 - .015) - .012, -.018, r1), (sx * (x + leg / 2 - .015) + .012, .018, zt), FR)
    for sy in (-1, 1):
        b.box((-x, sy * (y + leg / 2) - (.030 if sy > 0 else 0), r0), (x, sy * (y + leg / 2) + (0 if sy > 0 else .030), r1), FR, bv if L.Q == 0 else 0)
        if L.Q < 2: b.box((-W / 2 + .02, sy * (y - leg) - .02, zt - .006), (W / 2 - .02, sy * (y - leg) + .02, zt), FR)       # flat bar that takes the screws
    if L.Q < 2: b.box((-W / 2 + .02, -.02, zt - .006), (W / 2 - .02, .02, zt), FR)
    if L.Q == 0:                # heads of the screws, one or two in a board
        k = (W - .005 * (n - 1)) / (.089 * ((n + 1) // 2) + .064 * (n // 2)); q = -W / 2
        for i in range(n):
            w = (.064 if i & 1 else .089) * k
            for yy in (-y + leg, 0, y - leg):
                for d in ((0,) if i & 1 else (-.28, .28)):
                    with b.at(q + (.5 + d) * w, yy, z - .0008): b.lathe([(.0042, 0), (.0036, .0008), (0, .0009)], 5, ("ALU", (120, 118, 116)), exact=True, tol=0)
            q += w + .005
    return b
def plank_table(): return plank_frame(B(40), .90, 1.80, .745, .050, 1, 11)
def plank_bench(): return plank_frame(B(40), .415, 1.80, .445, .045, 2, 5)

V = [{}, {"d": (.2, -1, .9)}, {"d": (-.3, -1, .1), "look": (0, -.5, .25), "r": .7}, {"d": (.5, -.6, .7), "look": (.75, 0, .4), "r": .45}]
T = dict(
    tb_strap3=dict(fn=strap_table, dist=(9, 34, 300), views=V),
    tb_cafe=dict(fn=cafe_table, dist=(9, 34, 280), views=V[:3]),
    tb_chair=dict(fn=arm_chair, dist=(9, 34, 260), views=[{}, {"d": (.9, .6, .3)}, {"d": (1, 0, .05)}, {"d": (.2, -1, .8)}]),
    tb_plank=dict(fn=plank_table, dist=(10, 40, 340), views=[{}, {"d": (1, -.4, .25)}]),
    tb_pbench=dict(fn=plank_bench, dist=(10, 40, 340), views=[{}, {"d": (1, -.4, .25)}]))
if __name__ == "__main__": run(T)
