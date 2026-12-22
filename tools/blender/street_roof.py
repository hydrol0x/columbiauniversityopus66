"""Rooftop and facade equipment.  blender -b --python tools/blender/street_roof.py -- OUTDIR [names]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
I = "IRON"; RST = ("SASH", (74, 62, 54)); GAL = ("SASH", (158, 160, 160))

def water_tower():
    """cedar tank on a steel dunnage frame, conical roof, about 7.2 m overall"""
    b = B(34); w = B(24); R, z0, z1 = 1.62, 2.75, 5.95; q0 = L.Q == 0; n = (40, 20, 10)[L.Q]; WD = ("WOOD", (150, 136, 124)); taper = lambda z: R - .05 * (z - z0) / (z1 - z0)
    # stand: four legs, two rings of beams, cross rods
    h = 1.2; P = [(-h, -h), (h, -h), (h, h), (-h, h)]
    for x, y in P:
        b.box((x - .2, y - .2, 0), (x + .2, y + .2, .14), "CONCRETE"); b.box((x - .13, y - .13, .14), (x + .13, y + .13, .165), RST)
        if L.Q < 2: [b.box(a, c, RST) for a, c in (((x - .08, y - .08, .16), (x + .08, y - .066, 2.38)), ((x - .08, y + .066, .16), (x + .08, y + .08, 2.38)), ((x - .007, y - .07, .16), (x + .007, y + .07, 2.38)))]
        else: b.box((x - .08, y - .08, .1), (x + .08, y + .08, 2.4), RST)
    for i in range(4):
        a, c = P[i], P[(i + 1) % 4]
        for z in (2.3, .95):
            m = .08 if z > 2 else .05; lo = (min(a[0], c[0]) - (.1 if i % 2 == 0 else .05), min(a[1], c[1]) - (.05 if i % 2 == 0 else .1), z - m); hi = (max(a[0], c[0]) + (.1 if i % 2 == 0 else .05), max(a[1], c[1]) + (.05 if i % 2 == 0 else .1), z + m); b.box(lo, hi, RST)
        if L.Q < 2: b.tube([(*a, .22), (*c, 2.2)], .014, 5, RST); b.tube([(*c, .22), (*a, 2.2)], .014, 5, RST)
    for i in range((7, 4, 0)[L.Q]): y = -1.38 + 2.76 * i / (6, 3, 1)[L.Q]; ln = sqrt(max(.1, 1.75 ** 2 - y * y)); b.box((-ln, y - .05, 2.38), (ln, y + .05, 2.6), RST if i % 2 == 0 else WD)
    b.lathe([(0, 2.6), (R + .06, 2.6), (R + .06, z0), (0, z0)], n, WD, exact=True, tol=0)
    # barrel of individual staves
    if q0:
        for i in range(n):
            a0, a1 = 2 * pi * (i + .035) / n, 2 * pi * (i + .965) / n; k = .985 + .015 * ((i * 7919) % 13) / 13; tn = ("WOOD", tuple(int(v * (.82 + .18 * ((i * 5477) % 17) / 17)) for v in (162, 146, 132)))
            v = [((taper(z) + d) * cos(a), (taper(z) + d) * sin(a), z) for z in (z0, z1) for a, d in ((a0, 0), ((a0 + a1) / 2, .006), (a1, 0))]; w.add(v, [(0, 1, 4, 3), (1, 2, 5, 4)], tn)
        w.lathe([(R - .012, z0), (taper(z1) - .012, z1)], n, "DARK", exact=True, tol=0)
    else: w.lathe([(R, z0), (taper(z1), z1)], n, WD, exact=True, tol=0)
    hoops = [z0 + .1, z0 + .28, z0 + .48, z0 + .72, z0 + 1.0, z0 + 1.32, z0 + 1.68, z0 + 2.08, z0 + 2.52, z0 + 2.98]
    for z in (hoops if q0 else hoops[::3] if L.Q == 1 else ()): r = taper(z) + .004; b.lathe([(r, z - .013), (r + .016, z - .013), (r + .016, z + .013), (r, z + .013)], n, RST, exact=True, tol=0); (b.cbox(((r + .02) * cos(z * 5), (r + .02) * sin(z * 5), z), (.06, .06, .06), RST) if q0 else None)
    # conical roof with an overhanging eave, seams, hatch and vent
    rf = B(24); Rr = R + .13; zt = z1 + .98; m = (20, 14, 10)[L.Q]; rf.lathe([(0, z1 - .02), (Rr - .03, z1 - .03), (Rr, z1), (Rr, z1 + .03), (0, zt)], m, ("SASH", (98, 96, 92)), exact=True, tol=0)
    if L.Q < 2:
        for i in range(m if q0 else 0): a = 2 * pi * (i + .5) / m; k = cos(pi / m); rf.tube([(Rr * cos(2 * pi * i / m), Rr * sin(2 * pi * i / m), z1 + .035), (.04 * cos(2 * pi * i / m), .04 * sin(2 * pi * i / m), zt - .012)], 0, 4, ("SASH", (84, 82, 80)), flat=(.03, .024))
        b.lathe([(.1, zt - .08), (.1, zt + .06), (.16, zt + .06), (.16, zt + .1), (0, zt + .2)], 12, GAL)
        with b.at(0, -.95, z1 + .465, rx=-30.5 if False else 29.2): b.box((-.3, -.3, 0), (.3, .3, .09), ("SASH", (110, 108, 104)), .01)
        # ladder with rails, riser pipes
        for x in (-.2, .2): b.tube([(x, -R - .14, .0), (x, -R - .14, z1 + .1), (x, -R + .2, z1 + .42)], .017, 6, RST)
        for i in range(18 if q0 else 8): z = .3 + i * (.33 if q0 else .75); b.tube([(-.2, -R - .14, z), (.2, -R - .14, z)], .01, 4, RST, caps=False)
        for z in (2.7, 4.2, 5.7): [b.tube([(x, -R - .14, z), (x, -R + .03, z)], .01, 4, RST) for x in (-.2, .2)]
        b.cyl(.1, 0, 2.6, 12, ("SASH", (120, 120, 116))); b.tube([(.35, .3, 0), (.35, .3, 2.6)], .05, 8, RST); b.tube([(R * .72, R * .74, 0), (R * .72, R * .74, z1 - .25), (R * .66, R * .68, z1 - .15)], .035, 7, GAL)
    return [x for x in (b, w, rf) if x.f]

def ac_unit_roof():
    """packaged condenser: louvred case, top fan and grille"""
    b = B(44); C = ("SASH", (196, 196, 188)); W, D, H = 1.05, 1.05, .98; b.box((-W / 2, -D / 2 + .1, 0), (W / 2, -D / 2 + .2, .1), ("WOOD", (150, 140, 130))); b.box((-W / 2, D / 2 - .2, 0), (W / 2, D / 2 - .1, .1), ("WOOD", (150, 140, 130)))
    if L.Q == 2: b.box((-W / 2, -D / 2, .1), (W / 2, D / 2, H), C); return b
    b.box((-W / 2 + .03, -D / 2 + .03, .12), (W / 2 - .03, D / 2 - .03, H - .1), ("SASH", (62, 66, 70)))
    for z0, z1 in ((.1, .16), (H - .14, H)): b.box((-W / 2, -D / 2, z0), (W / 2, D / 2, z1), C, .012, skip="+z" if z1 == H else "")
    for x in (-1, 1):
        for y in (-1, 1): b.box((x * W / 2, y * D / 2, .15), (x * (W / 2 - .06), y * (D / 2 - .06), H - .13), C, .008)
    for i in range(12 if L.Q == 0 else 5):
        z = .19 + i * (.055 if L.Q == 0 else .13)
        for r in range(4):
            with b.at(rz=90 * r): b.add([(-W / 2 + .06, -D / 2 + .004, z), (W / 2 - .06, -D / 2 + .004, z), (W / 2 - .06, -D / 2 + .032, z + .04), (-W / 2 + .06, -D / 2 + .032, z + .04)], [(0, 1, 2, 3)], C)
    k = 24 if L.Q == 0 else 12; out = [((W / 2 - .012) * a, (D / 2 - .012) * c) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hole = [(.41 * cos(2 * pi * i / k), .41 * sin(2 * pi * i / k)) for i in range(k)]
    with b.at(z=H - .012): b.plate(out, .012, C, holes=[hole])
    b.lathe([(.41, H), (.43, H + .012), (.41, H + .03), (.395, H + .012), (.395, H - .16)], k, C, exact=True, tol=0); b.lathe([(0, H - .17), (.41, H - .17)], k, "DARK", exact=True, tol=0)
    b.cyl(.1, H - .15, H - .06, 12, ("SASH", (60, 60, 60)))
    if L.Q == 0:
        for i in range(4):
            with b.at(rz=90 * i + 20): b.add([(.08, -.05, H - .12), (.38, -.13, H - .13), (.38, .1, H - .08), (.08, .05, H - .08)], [(0, 1, 2, 3), (3, 2, 1, 0)], ("SASH", (90, 92, 96)))
        for r in (.14, .22, .3, .37): b.tube([(r * cos(t), r * sin(t), H + .018) for t in [2 * pi * i / 18 for i in range(18)]], .004, 3, I, closed=True)
        for i in range(8): a = pi / 4 * i; b.tube([(.06 * cos(a), .06 * sin(a), H + .022), (.42 * cos(a), .42 * sin(a), H + .014)], .0045, 3, I)
    b.box((W / 2, -.2, .3), (W / 2 + .1, .1, .62), ("SASH", (150, 150, 146)), .008); b.tube(bez([(W / 2 + .05, .22, .3), (W / 2 + .2, .24, .24), (W / 2 + .24, .26, .1), (W / 2 + .24, .5, .04)], 3), .03, 6, ("RUBBER"))
    return b

def chimney_pots():
    """brick stack with stone cap and three clay pots"""
    b = B(40); W, D, H = 1.3, .56, 1.1; b.box((-W / 2, -D / 2, 0), (W / 2, D / 2, H), "BRICK_RED"); b.box((-W / 2 - .04, -D / 2 - .04, H - .2), (W / 2 + .04, D / 2 + .04, H - .12), "BRICK_RED"); b.box((-W / 2 - .08, -D / 2 - .08, H), (W / 2 + .08, D / 2 + .08, H + .1), "LIMESTONE", .02); b.box((-W / 2, -D / 2, H + .1), (W / 2, D / 2, H + .16), "CONCRETE", .03)
    for i, h in enumerate((.55, .55, .7)):
        with b.at(-.42 + .42 * i, 0, H + .14): b.lathe([(.14, 0), (.15, .05), (.135, .08), (.118, h - .12), (.13, h - .1), (.145, h - .07), (.145, h - .02), (.13, h), (.105, h), (.1, h - .15)], 16, ("TERRACOTTA", (240, 200, 180)), tol=1.5); b.lathe([(0, h - .14), (.105, h - .14)], 16, "DARK", tol=0)
    return b

def roof_vent():
    """spun aluminium turbine vent on a flashed curb"""
    b = B(44); S = GAL; b.box((-.3, -.3, 0), (.3, .3, .18), ("SASH", (120, 122, 122)), .012); b.lathe([(.23, .18), (.17, .24), (.165, .5), (.185, .51), (.185, .53)], 18, S)
    b.lathe([(.15, .52), (.17, .6), (.16, .7), (.1, .8), (0, .82)], 14, "DARK", tol=0); n = (14, 8, 0)[L.Q]
    for i in range(n):
        with b.at(rz=360 / n * i): b.add([(r * cos(a + t), r * sin(a + t), z) for a in (0, .0) for r, z, t in ((.19, .53, 0), (.235, .6, .16), (.232, .69, .2), (.16, .8, .12))] + [(r * cos(t), r * sin(t), z) for r, z, t in ((.175, .53, .24), (.21, .6, .44), (.205, .69, .48), (.13, .8, .42))], [(0, 8, 9, 1)[::-1], (1, 9, 10, 2)[::-1], (2, 10, 11, 3)[::-1]] + [(4, 8, 9, 5), (5, 9, 10, 6), (6, 10, 11, 7)], S)
    if L.Q == 2: b.lathe([(.18, .52), (.23, .62), (.15, .8), (0, .84)], 8, S)
    b.lathe([(.17, .795), (.175, .81), (.12, .84), (.03, .855), (.025, .885), (0, .89)], 16, S); return b

def ac_window():
    """window air conditioner; origin on the wall plane under the unit, body reaches out toward -y"""
    b = B(44); C = ("SASH", (206, 202, 188)); W, D, H = .62, .46, .4; b.box((-W / 2, -D, 0), (W / 2, .05, H), C, .014)
    if L.Q < 2:
        b.box((-W / 2 + .03, -D - .004, .035), (W / 2 - .03, -D + .01, H - .035), ("SASH", (48, 50, 52)))
        for i in range(15 if L.Q == 0 else 6): z = .045 + i * (.021 if L.Q == 0 else .052); b.box((-W / 2 + .03, -D - .011, z), (W / 2 - .03, -D - .003, z + .008), C)
        for s in (-1, 1):
            with b.at(s * W / 2, -.2, .24, rx=90, rz=90 * s):
                for i in range(6 if L.Q == 0 else 0): b.add([(-.15, -.05 + i * .035, .001), (.12, -.05 + i * .035, .001), (.12, -.036 + i * .035, .001), (-.15, -.036 + i * .035, .001)], [(0, 1, 2, 3)], "DARK")
            b.tube([(s * (W / 2 - .06), 0, -.26), (s * (W / 2 - .06), -D + .08, -.01)], .011, 5, GAL); b.box((s * (W / 2 - .075), -D + .04, -.018), (s * (W / 2 - .045), 0, .0), GAL)
        b.box((-W / 2 - .17, -.012, 0), (-W / 2, .008, H), ("SASH", (186, 182, 170))); b.box((W / 2, -.012, 0), (W / 2 + .17, .008, H), ("SASH", (186, 182, 170)))
        for s in (-1, 1): [b.box((s * (W / 2 + .02 + .03 * i), -.017, .01), (s * (W / 2 + .032 + .03 * i), -.01, H - .01), C) for i in range(5 if L.Q == 0 else 0)]
    return b

def fire_escape():
    """one storey: balcony slab top at z=0 against the wall plane y=0, reaching to y=-1.0; stair rises to the next balcony at z=3.2"""
    b = B(40); W, D, F = 3.4, 1.0, 3.2; x0 = -W / 2; q0 = L.Q == 0; o0, o1 = -W / 2 + .55, -W / 2 + 1.95       # stair opening in the slab, x range, outer half
    yo = (-D + .04, -D + .56)
    # frame angles and slatted deck
    for y in (-D + .02, -.06): b.box((x0, y - .02, -.09), (-x0, y + .02, 0), I)
    for x in (x0 + .02, -x0 - .02, -.02): b.box((x - .02, -D, -.09), (x + .02, 0, -.004), I)
    n = (24, 10, 0)[L.Q]
    for i in range(n):          # strap iron floor running along x, cut around the opening
        y = -D + .05 + (D - .1) * (i + .5) / n; h = (D - .1) / n * .3
        if y < yo[1]: b.box((x0, y - h, -.022), (o0, y + h, -.002), I, skip="-x+x"); b.box((o1, y - h, -.022), (-x0, y + h, -.002), I, skip="-x+x")
        else: b.box((x0, y - h, -.022), (-x0, y + h, -.002), I, skip="-x+x")
    if L.Q == 2: b.box((o1, -D, -.03), (-x0, 0, 0), I); b.box((x0, yo[1], -.03), (o1, 0, 0), I)
    for a, c in (((o0 - .02, yo[0]), (o0 + .02, yo[1] + .02)), ((o1 - .02, yo[0]), (o1 + .02, yo[1] + .02)), ((o0, yo[1] - .01), (o1, yo[1] + .03))): b.box((*a, -.06), (*c, 0), I)
    # brackets
    for x in (x0 + .12, 0, -x0 - .12): b.tube([(x, 0, -.8), (x, -.35, -.52), (x, -D + .1, -.09)], 0, 4, I, flat=(.018, .035), tol=0); (b.tube([(x + .0, -.3 + .1 * cos(a), -.25 + .1 * sin(a)) for a in [2 * pi * i / 9 for i in range(9)]], 0, 4, I, flat=(.01, .02), closed=True, tol=0) if q0 else None); b.box((x - .03, -.012, -.86), (x + .03, 0, -.0), I)
    # railing on three sides
    H = .92; path = [(x0 + .02, 0), (x0 + .02, -D + .02), (-x0 - .02, -D + .02), (-x0 - .02, 0)]
    for z, r in ((H, .017), (H * .5, .01) if L.Q == 2 else (H - .14, .01), (.1, .01)): b.tube([(*p, z) for p in path], 0, 4, I, flat=(r * 2, r * 1.3), tol=0)
    for (xa, ya), (xb, yb) in zip(path, path[1:]):
        ln = hypot(xb - xa, yb - ya); k = int(ln / (.125 if q0 else .3)) if L.Q < 2 else 0
        for i in range(k + 1 if k else 0): u = i / k; x, y = xa + (xb - xa) * u, ya + (yb - ya) * u; s = .016 if i in (0, k) else .0065; b.box((x - s, y - s, 0), (x + s, y + s, H - .01), I, skip="-z+z")
    if q0:          # diamond ornament in the frieze
        for i in range(12): x = x0 + .02 + (W - .04) * (i + .5) / 12; b.tube([(x + .06 * cos(a), -D + .02, H - .07 + .055 * sin(a)) for a in (0, pi / 2, pi, 3 * pi / 2)], 0, 4, I, flat=(.008, .008), closed=True, tol=0)
    # stair to the balcony above: arrives through its opening at the same x range
    xa, xb = -x0 - .5, o0 + .1; ys = ((yo[0] + yo[1]) / 2 - .23, (yo[0] + yo[1]) / 2 + .23)
    for y in ys: b.tube([(xa, y, 0), (xb, y, F - .02)], 0, 4, I, flat=(.03, .15) if False else (.15, .012), tol=0)
    n = (14, 7, 0)[L.Q]
    for i in range(n): u = (i + 1) / (n + 1); x = xa + (xb - xa) * u; z = (F - .02) * u; b.box((x - .09, ys[0], z - .012), (x + .09, ys[1], z + .01), I)
    for y in (ys if L.Q < 2 else ys[:1]):
        off = -.025 if y == ys[0] else .025; b.tube([(xa + .02, y + off, 0), (xa, y + off, .8), (xb + .28, y + off, F - .3), (xb + .1, y + off, F + .3), (xb + .1, y + off, F + .0)] if L.Q < 2 else [(xa, y, .8), (xb + .2, y, F - .2)], .013, 5, I)
        for i in range(4 if L.Q < 2 else 0): u = (i + 1) / 5.; x = xa + (xb - xa) * u; b.tube([(x, y + off, F * u), (x + .02, y + off, F * u + .78)], .009, 4, I)
    return b

T = dict(
    water_tower=dict(fn=water_tower, dist=(45, 150, 1500), views=[{}, {"look": (0, 0, 5.9), "r": 1.7, "d": (-.4, -1, .4)}, {"look": (0, 0, 1.9), "r": 1.8, "d": (.5, -1, .05)}]),
    ac_unit_roof=dict(fn=ac_unit_roof, dist=(30, 90, 500), views=[{"d": (.55, -1, .6)}]), chimney_pots=dict(fn=chimney_pots, dist=(35, 110, 700), views=[{}]), roof_vent=dict(fn=roof_vent, dist=(25, 80, 400), views=[{}]),
    ac_window=dict(fn=ac_window, dist=(25, 70, 350), collide=False, views=[{"nog": True}, {"nog": True, "d": (.8, -.6, -.4)}]),
    fire_escape=dict(fn=fire_escape, dist=(35, 110, 600), collide=False, views=[{"nog": True, "d": (-.6, -1, -.1)}, {"nog": True, "d": (.6, -1, .5)}]))
if __name__ == "__main__": run(T)
