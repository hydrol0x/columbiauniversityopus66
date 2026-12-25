"""Two wheels at the kerb: a step-through moped and a delivery rider's electric bicycle.  blender -b --python tools/blender/street_two.py -- OUTDIR [names]      front is -y, origin on the ground between the wheels; both lean on their stand"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import street_lib as L
from street_lib import *
BK = ("SASH", (22, 22, 24)); PLA = ("SASH", (44, 45, 48)); STL = ("ALU", (150, 152, 156)); RB = "RUBBER"; SEAT = ("SASH", (30, 28, 27))
def tyre(b, y, r, w, rr, spokes, m):
    n = (28, 14, 8)[L.Q]
    with b.at(0, y, r, ry=90):
        b.lathe([(rr, -w * .42), (r - w * .45, -w * .5), (r - w * .12, -w * .36), (r, 0), (r - w * .12, w * .36), (r - w * .45, w * .5), (rr, w * .42)], n, RB, exact=True, tol=0); b.lathe([(rr, w * .42), (rr - .018, w * .3), (rr - .018, -w * .3), (rr, -w * .42)], n, m, exact=True, tol=0); b.lathe([(.034, .055), (.034, -.055), (0, -.055)], (10, 6, 4)[L.Q], STL, exact=True, tol=0); b.lathe([(0, .055), (.034, .055)], (10, 6, 4)[L.Q], STL, exact=True, tol=0)
        if L.Q < 2:
            for i in range(spokes if L.Q == 0 or spokes < 8 else spokes // 2):
                a = 2 * pi * i / spokes; e = .30 if spokes > 8 and i % 2 else -.30 if spokes > 8 else 0; z = .03 * (1 if i % 4 < 2 else -1) if spokes > 8 else 0; b.rod((.03 * cos(a + e), .03 * sin(a + e), z), ((rr - .01) * cos(a), (rr - .01) * sin(a), 0), .0014 if spokes > 8 else .016, 3 if spokes > 8 else 5, m)
def moped(col=(178, 24, 26)):
    """a 50 cc scooter of 1.85 m: round shield, flat foot board, long seat, a top case"""
    b = B(48); q = L.Q; P = ("SASH", col); n = (14, 8, 5)[q]
    with b.at(ry=5):
        for y in (-.64, .62): tyre(b, y, .235, .11, .155, 6, STL)
        b.rod((.07, -.64, .235), (.07, -.50, .62), .022, 6, STL); b.rod((-.07, -.64, .235), (-.07, -.50, .62), .022, 6, STL)
        sec = lambda w, h, c=.55: [(w * math.copysign(abs(cos(a)) ** c, cos(a)), h * math.copysign(abs(sin(a)) ** c, sin(a))) for a in [2 * pi * i / n for i in range(n)]]
        def loft(rows, m):      # rows: y, z, half width, half height, tilt
            v = []; k = len(rows)
            for y, z, w, h, t in rows: v += [(x, y - u * sin(t), z + u * cos(t)) for x, u in sec(w, h)]
            b.add(v, [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(k - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))], m)
        loft([(-.90, .42, .03, .02, 0), (-.80, .46, .085, .025, .1), (-.64, .50, .10, .03, 0), (-.46, .44, .09, .03, -.4), (-.40, .34, .06, .02, -.8)], P)      # front mudguard
        loft([(-.40, .30, .17, .03, -1.3), (-.44, .48, .21, .05, -1.45), (-.50, .72, .19, .06, -1.35), (-.56, .90, .13, .05, -1.2), (-.56, .97, .06, .03, -1.)], P)      # leg shield
        loft([(-.44, .30, .16, .035, 0), (-.10, .28, .17, .035, 0), (.16, .30, .15, .04, 0)], PLA)
        loft([(.06, .34, .13, .07, .3), (.16, .52, .16, .16, .2), (.40, .60, .17, .13, 0), (.70, .66, .13, .09, 0), (.90, .70, .07, .04, 0)], P)
        loft([(.02, .74, .10, .025, .2), (.12, .77, .14, .045, 0), (.40, .775, .15, .05, 0), (.62, .80, .14, .05, 0), (.80, .81, .09, .03, 0)], SEAT)
        loft([(.20, .27, .10, .07, 0), (.44, .26, .12, .09, 0), (.62, .25, .08, .07, 0)], PLA)
        b.rod((0, -.50, .62), (0, -.42, 1.04), .024, 6, PLA); b.tube([(-.36, -.30, 1.06), (-.20, -.42, 1.05), (.20, -.42, 1.05), (.36, -.30, 1.06)], .013, 6, BK)
        loft([(-.53, 1.02, .05, .04, 0), (-.47, 1.04, .10, .07, 0), (-.38, 1.05, .09, .05, 0)], P)
        with b.at(0, -.535, 1.02, rx=90): b.lathe([(.060, 0), (.058, .012), (0, .02)], n, "GLASS", exact=True, tol=0)
        for s in (-1, 1):
            b.rod((s * .36, -.30, 1.06), (s * .25, -.375, 1.055), .019, 6, BK)
            if q < 2: b.rod((s * .22, -.42, 1.06), (s * .30, -.44, 1.26), .006, 4, BK); b.cbox((s * .32, -.44, 1.29), (.11, .03, .07), BK, .012 if q == 0 else 0)
        b.cbox((0, .92, .98), (.38, .36, .30), BK, .05 if q == 0 else 0); b.box((-.10, .70, .84), (.10, 1.0, .86), PLA); b.cbox((0, .97, .66), (.16, .04, .07), "TAIL", .01 if q == 0 else 0); b.cbox((0, 1.00, .52), (.18, .008, .13), ("SIGN", (236, 236, 231)))
        b.rod((.13, .30, .24), (.13, .86, .33), .042, n, STL)
    b.rod((.03, .10, .26), (.20, .02, .012), .011, 5, STL); return b
def ebike(ride=False):
    """what the delivery riders use: thick frame with the battery behind the seat tube, fat tyres, mitts on the bars, an insulated box; ride: upright, stand folded away, cranks level (person.cpp, personRide)"""
    b = B(48); q = L.Q; F = ("SASH", (28, 30, 33)); r = .30; f, k = -.56, .54; n = (8, 6, 4)[q]
    with b.at(ry=0 if ride else 6):
        for y in (f, k): tyre(b, y, r, .075, r - .062, 20, BK)
        head0, head1 = (0, -.40, .82), (0, -.44, .62); bb = (0, .10, .29); seat = (0, .26, .74)
        b.rod(head1, bb, .034, n, F); b.rod((0, -.405, .78), (0, .20, .60), .022, n, F); b.rod(bb, seat, .021, n, F); b.rod(head0, head1, .027, n, F)
        for s in (-1, 1): b.rod((s * .045, k, r), (s * .03, .11, .30), .012, 5, F); b.rod((s * .045, k, r), (s * .02, .22, .62), .009, 5, F); b.rod((s * .055, -.45, .60), (s * .055, f, r), .017, 6, F); b.box((s * .055 - .02, -.475, .58), (s * .055 + .02, -.425, .61), F)
        b.cbox((0, .228, .575), (.075, .075, .26), BK, .015 if q == 0 else 0); b.rod(seat, (0, .29, .86), .015, 6, STL)
        v = [(0, .10, .885), (.045, .14, .895), (.11, .36, .90), (.07, .44, .90), (-.07, .44, .90), (-.11, .36, .90), (-.045, .14, .895)]; b.add(v + [(x * .8, y, z - .06) for x, y, z in v], [tuple(range(7))] + [(i, 7 + i, 7 + (i + 1) % 7, (i + 1) % 7) for i in range(7)], SEAT)
        b.rod(head0, (0, -.375, .96), .016, 6, BK); b.tube([(-.33, -.24, 1.02), (-.18, -.37, 1.0), (.18, -.37, 1.0), (.33, -.24, 1.02)], .012, 6, BK)
        for s in (-1, 1): b.tube([(s * .19, -.40, 1.0), (s * .28, -.34, 1.0), (s * .36, -.20, 1.01), (s * .38, -.12, 1.0)], [.05, .075, .07, .045], (8, 6, 4)[q], BK)      # mitts
        for y in (f, k):
            if q < 2: a = lin(20, 160, 7); b.tube([(0, y + (r + .035) * cos(math.radians(t)), r + (r + .035) * sin(math.radians(t))) for t in a], 0, 4, BK, flat=(.045, .004), tol=0)
        b.box((-.07, .34, .665), (.07, .92, .685), BK)
        for s in (-1, 1): b.rod((s * .06, .80, .67), (s * .05, k, r), .006, 4, BK)
        b.cbox((0, .66, .91), (.44, .44, .44), ("FABRIC", (196, 62, 30)), .03 if q == 0 else 0); b.cbox((0, .66, 1.13), (.45, .45, .03), BK, .01 if q == 0 else 0); b.cbox((0, .885, .95), (.36, .006, .05), ("SIGN", (200, 204, 206)))
        with b.at(.06, .10, .29, ry=90): b.lathe([(.085, -.006), (.085, .006), (0, .006)], (16, 8, 6)[q], STL, exact=True, tol=0)
        for s, u, w in ((1, -.177, 0), (-1, .177, 0)) if ride else ((1, .122, -.125), (-1, -.122, .125)):
            if q < 2: b.rod((s * .075, .10, .29), (s * .085, .10 + u, .29 + w), .009, 5, STL); b.cbox((s * .13, .10 + u, .29 + w), (.09, .07, .02), BK)
        b.cbox((0, -.47, .90), (.06, .05, .05), BK); b.cbox((0, -.498, .90), (.045, .006, .038), ("SASH", (210, 212, 214))); b.cbox((0, .93, .64), (.06, .02, .035), ("SIGN", (170, 20, 18)))
    if not ride: b.rod((.05, .20, .28), (.20, .30, .012), .010, 5, BK)
    return b
def lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
VS = [dict(d=(-.75, -1, .28), lens=60, r=2.6, res=(800, 480), sky=1)]; TD = dict(dist=(9, 26, 95), ao=1.2, views=VS)
T = dict(moped=dict(TD, fn=moped), moped_b=dict(TD, fn=lambda: moped((36, 58, 92))), ebike=dict(TD, fn=ebike), ebike_ride=dict(TD, fn=lambda: ebike(True)))
if __name__ == "__main__": run(T)
