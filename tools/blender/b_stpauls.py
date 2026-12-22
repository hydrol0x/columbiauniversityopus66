"""Carved and cast parts of St Paul's Chapel after the walk-through (324, 860, 892, 894, 900, 936, 968 seconds): block capitals with winged
cherub heads, the verdigris candelabra of the porch, door hoods, scrolls and rosettes, the shell roundels of the apse, the gable cross.
   blender -b --python tools/blender/b_stpauls.py -- assets/models [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
LS = lambda b: b.mat(mat("LIMESTONE")); VG = lambda b: b.mat(mat("VERDIGRIS"))
def cap(lod):
    """round necking flaring into a square block 1.3 m wide; a winged head on each face, a leaf under each corner; origin under the lintel"""
    b = LS(Build()); S = (40, 20, 12)[lod]; an = 2 * PI * np.arange(S) / S + PI / S; rows = []; b.lathe([(.462, -.46), (.50, -.445), (.505, -.42), (.49, -.40), (.462, -.395)], (28, 16, 10)[lod])
    sq = 1 / np.maximum(np.abs(np.cos(an)), np.abs(np.sin(an))); K = (6, 3, 2)[lod]
    for t in np.linspace(0, 1, K + 1): r = .462 * (1 - smooth(t) ** 1.3) + .60 * np.minimum(sq, 1.33) * smooth(t) ** 1.3; rows.append(np.stack([r * np.cos(an), r * np.sin(an), np.full(S, -.395 + .275 * t ** .8)], 1))
    b.grid(np.stack(rows, 1), cu=True); b.rect([(.01, -.125), (.03, -.11), (.03, -.095)], .60, .60, top=False, bottom=True); b.rect([(.05, -.095), (.05, 0)], .60, .60, bottom=True)
    if lod < 2:
        for k in range(4):
            a = k * PI / 2; b.at(rot((0, 0, 1), math.degrees(a))); b.ball((0, -.535, -.235), (.085, .10, .11), (12, 7)[lod], (7, 4)[lod])
            if lod == 0:
                b.ball((0, -.625, -.245), (.018, .022, .024), 6, 4); [b.ball((s * .038, -.60, -.262), (.03, .025, .028), 6, 4) for s in (-1, 1)]; [b.ball((.085 * math.cos(q), -.545, -.225 + .10 * math.sin(q)), (.034, .05, .034), 6, 4) for q in np.linspace(.25, PI - .25, 7)]
            for s in (-1, 1):
                for i, (dz, l, w) in enumerate(((0, .52, .036), (-.055, .42, .034), (-.10, .30, .030))[:3 if lod == 0 else 1]):
                    p = [(s * .09, -.49, -.25 + dz * .8), (s * (.09 + l * .35), -.505, -.255 + dz), (s * (.09 + l * .72), -.535, -.205 + dz * .9), (s * (.09 + l), -.58, -.15 + dz * .8)]; b.tube(spline(p, 3), np.concatenate([np.linspace(w, w * 1.15, 6), np.linspace(w, .008, 4)]) if lod == 0 else np.linspace(.05, .02, 10), (6, 4)[lod], ell=1.4)
        b.xf = None
    return b.obj("cap", 42)
def lamp(lod):
    """candelabrum: three clawed scrolls about a tapering, ringed shaft with five bulbs; 2.66 m high"""
    b = VG(Build()); S = (20, 12, 7)[lod]; b.lathe([(.36, 0), (.38, .03), (.36, .07), (.24, .11), (.20, .22), (.25, .36), (.22, .48), (.165, .62), (.145, .80), (.16, .86), (.19, .89), (.19, .94), (.15, .97), (.125, 1.05), (.15, 1.10), (.175, 1.13), (.175, 1.17), (.13, 1.20), (.115, 1.34), (.135, 1.38), (.135, 1.42), (.10, 1.46), (.082, 1.80), (.072, 2.12), (.105, 2.17), (.105, 2.21), (.07, 2.25), (.13, 2.33), (.15, 2.37), (.05, 2.41), (.045, 2.46), (0, 2.46)] if lod < 2 else [(.38, 0), (.34, .08), (.23, .15), (.24, .40), (.15, .75), (.18, .92), (.13, 1.05), (.16, 1.15), (.10, 1.45), (.07, 2.2), (.13, 2.36), (0, 2.42)], S)
    for k in range(4):
        b.at(rot((0, 0, 1), 45 + 90 * k)); n = (14, 7, 4)[lod]; t = np.linspace(0, 1, n); sp = [(0, -(.16 + .06 * u), .62 - .40 * u) for u in t[: n // 2 + 1]] + [(0, -.40 + .09 * math.cos(q), .13 + .09 * math.sin(q)) for q in np.linspace(1.9, -4.2, n)]
        b.tube(sp, np.linspace(.05, .038, len(sp)), (7, 5, 3)[lod], ell=1.5)
        if lod == 0: b.ball((0, -.40, .13), (.075, .045, .045), 8, 5); [b.tube([(s * .02, -.20, .52), (s * .11, -.27, .40), (s * .14, -.31, .27), (s * .08, -.36, .18)], (.02, .03, .03, .012), 5) for s in (-1, 1)]
        if lod < 2: b.tube([(0, -.10, 2.33), (0, -.17, 2.31), (0, -.215, 2.36)], .022, 5)
    b.mat(mat("GLOBE")); r = .098; sg = ((12, 7), (8, 5), (6, 4))[lod]
    for k in range(4): b.at(rot((0, 0, 1), 45 + 90 * k)); b.ball((0, -.215, 2.445), (r, r, r * 1.12), *sg)
    b.xf = None; b.ball((0, 0, 2.57), (r, r, r * 1.15), *sg); return b.obj("lamp", 45)
def scroll(lod):
    """console .9 high and .2 wide: S-curve with a volute at the head and a smaller one at the foot; origin at the wall under the foot"""
    b = LS(Build()); n = (20, 10, 5)[lod]; t = np.linspace(0, 1, n + 1); y = .05 + .19 * smooth(t) ** 1.6 + .03 * np.sin(t * PI * 2); hw = .085 + .02 * t; m = 5 if lod == 0 else 3; us = np.linspace(-1, 1, m); rows = [[(u * h, -yy - (.012 * math.cos(u * PI) if lod == 0 else 0), .05 + .82 * tt) for u in us] for yy, tt, h in zip(y, t, hw)]
    b.grid(A(rows).transpose(1, 0, 2)); [b.grid(np.stack([A([(s * h, .02, .05 + .82 * q) for q, h in zip(t, hw)]), A([(s * h, -yy, .05 + .82 * q) for yy, q, h in zip(y, t, hw)])], 1), flip=s < 0) for s in (1, -1)]
    S = (16, 9, 6)[lod]
    for zc, r, yc, h in ((.80, .095, -.19, .125), (.09, .06, -.07, .10)):
        ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-h, yc + r * p, zc + r * q) for p, q in ring]); Rt = A([(h, yc + r * p, zc + r * q) for p, q in ring]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
        if lod == 0: [b.ball((s * h, yc, zc), (.02, r * .4, r * .4), 8, 5) for s in (-1, 1)]
    b.box((-.125, -.30, .885), (.125, .02, .92), "b"); return b.obj("con", 42)
def flower(lod):
    """five-petalled rosette, 0.24 across; origin on the wall"""
    b = LS(Build()); n = 6
    if lod == 0:
        for k in range(n): a = 2 * PI * k / n + .3; b.at(rot((0, 1, 0), math.degrees(a))); b.ball((0, -.012, .072), (.036, .028, .046), 8, 5)
        b.xf = None; b.ball((0, -.03, 0), (.032, .024, .032), 8, 5)
    else: b.ngon([(.115 * math.cos(a), -.018, .115 * math.sin(a)) for a in np.linspace(0, 2 * PI, 7)[:6]]); b.ball((0, -.018, 0), (.05, .02, .05), 5, 3)
    return b.obj("fl", 50)
def vine(lod):
    """one motif of the door frame, a third of a metre long: a leaf between two curling stems over a sunk ground; origin on the face"""
    b = LS(Build()); n = (12, 7, 4)[lod]; k = (6, 4, 3)[lod]
    for s in (-1, 1):
        t = np.linspace(0, 1, n); a = 2.6 - 4.6 * t; r = .062 * (1 - .45 * t); b.tube([(s * (.062 + rr * math.cos(q)), -.014, .045 + rr * math.sin(q)) for q, rr in zip(a, r)], np.linspace(.016, .010, n), k)
        if lod < 2: b.tube([(s * .004, -.01, -.13), (s * .035, -.022, -.09), (s * .085, -.02, -.055), (s * .125, -.008, -.075)], (.014, .024, .022, .005), k, ell=1.4); b.ball((s * .062, -.016, .042), (.022, .018, .022), 6, 4)
    b.tube([(0, -.012, -.15), (0, -.024, -.06), (0, -.03, .04), (0, -.012, .15)], (.012, .028, .034, .006), k, ell=1.5); return b.obj("vn", 45)
def long_scroll(lod):
    """flat bracket beside the great door, 1.9 high: scroll at the head, long tapering shaft, leaf drop at the foot; origin at the wall under the foot"""
    b = LS(Build()); S = (16, 9, 6)[lod]; b.box((-.13, -.10, .42), (.13, .02, 1.70), "bt"); b.box((-.085, -.13, .50), (.085, -.09, 1.62), "b")
    for zc, r, yc, h in ((1.74, .13, -.15, .16), (.47, .075, -.09, .145), (1.36, .035, -.12, .14)):
        R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, S, endpoint=False)]; Lf = A([(-h, yc + r * p, zc + r * q) for p, q in R]); Rt = A([(h, yc + r * p, zc + r * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
    b.box((-.18, -.30, 1.86), (.18, .02, 1.92), "b"); b.tube([(0, .0, .42), (0, -.05, .32), (0, -.055, .18), (0, -.01, .02)], (.11, .115, .08, .02), (8, 6, 4)[lod], ell=2.0 if lod == 0 else 1.5); return b.obj("lcon", 42)
def hood(lod):
    """semicircular stone hood over a side door: moulded arch ending on two scrolled brackets; origin at the springing"""
    b = LS(Build()); S = (28, 14, 8)[lod]; an = np.linspace(0, PI, S + 1); pr = [(.72, .02), (.72, -.16), (.76, -.22), (.84, -.25), (.88, -.33), (.99, -.36), (1.03, -.34), (1.03, .02)]; b.grid(A([[(r * math.cos(a), y, r * math.sin(a)) for r, y in pr] for a in an]), flip=True)
    for s in (-1, 1):
        x = s * .875; b.box((x - .175, -.37, -.16), (x + .175, .02, .0), "b"); b.box((x - .14, -.28, -.28), (x + .14, .02, -.16), "bt")
        S2 = (14, 8, 5)[lod]; R = [(math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * PI, S2, endpoint=False)]; Lf = A([(x - .15, -.24 + .10 * p, -.21 + .10 * q) for p, q in R]); Rt = A([(x + .15, -.24 + .10 * p, -.21 + .10 * q) for p, q in R]); b.grid(np.stack([Lf, Rt], 1), cu=True, flip=True); b.ngon(Lf); b.ngon(Rt, flip=True)
    return b.obj("hood", 40)
def shell(lod):
    """stone roundel of the apse, 1.46 across: a fluted shell in a round frame; origin at the wall"""
    b = LS(Build()); S = (48, 24, 14)[lod]; an = np.linspace(0, 2 * PI, S, endpoint=False); pr = [(.75, .02), (.75, -.05), (.72, -.085), (.66, -.085), (.625, -.06), (.61, -.0), (.60, .03)]; b.grid(A([[(r * math.cos(a), y, r * math.sin(a)) for r, y in pr] for a in an]), cu=True, flip=True)
    F = 9; n = (F * 6, F * 2, F)[lod]; m = (8, 4, 3)[lod]; fan = np.linspace(-1.22, 1.22, n + 1); rows = []
    for f in fan:
        d = V(math.sin(f), math.cos(f)); o = V(0, -.60); L = -(o @ d) + math.sqrt(max(0, (o @ d) ** 2 - (o @ o) + .605 ** 2)); u = np.linspace(.04, 1, m); q = (f + 1.22) / 2.44 * F; rib = abs(math.sin(q * PI)) ; rows.append([(o[0] + d[0] * L * k, .035 - .075 * math.sin(min(1, k * 1.02) * PI) ** .8 * (.55 + .45 * rib) - .02 * rib * k, o[1] + d[1] * L * k) for k in u])
    b.grid(A(rows), flip=False); b.ngon([(.61 * math.cos(a), .045, .61 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)[:24]]); b.ball((0, .0, -.54), (.10, .06, .07), 8, 5); return b.obj("shell", 60)
def finial(lod):
    """stone cross of the west gable, .92 high, arms flaring at their ends"""
    b = LS(Build()); hw = lambda t: .085 + .055 * t ** 2; q = []; c = .50
    arms = ((0, 1, .40), (-1, 0, .40), (0, -1, .50), (1, 0, .40)); P = []
    for dx, dz, L in arms: n = V(-dz, dx); d = V(dx, dz); [P.append(V(0, c) + d * (.09 + (L - .09) * t) - n * hw(t) * 1.) for t in ()]; P += [V(0, c) + d * .09 - n * .085, V(0, c) + d * L * .7 - n * hw(.7), V(0, c) + d * L - n * hw(1.1), V(0, c) + d * L + n * hw(1.1), V(0, c) + d * L * .7 + n * hw(.7), V(0, c) + d * .09 + n * .085]
    P = A(P); ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if ar > 0 else P[::-1]; b.extrude([tuple(p) for p in P], -.09, .09, .02 if lod == 0 else 0); return b.obj("fin", 35)
def relief(lod):
    """very low relief in the great roundel over the porch: a cross with flaring arms between four discs"""
    b = LS(Build()); y = -.012
    for k in range(4):
        b.at(rot((0, 1, 0), 90 * k)); b.extrude([(-.10, .10), (.10, .10), (.20, 1.12), (-.20, 1.12)], y, .02, .006 if lod == 0 else 0, back=False); a = PI / 4; b.lathe([(.0, 0)], 4) if False else None
        if lod < 2: b.ball((.52, 0, .52), (.20, .014, .20), 14, 5)
    b.xf = None; b.ball((0, 0, 0), (.24, .02, .24), 16, 6); return b.obj("rel", 40)
def ship(name, f, dist, n=3, **kw): export(name, [], lods=[[f(l)] for l in range(n)], dist=dist, collide=False, **kw)
P = {"sp_cap": lambda: ship("sp_cap", cap, (22, 60, 600), ao=0, ground=False), "sp_lamp": lambda: ship("sp_lamp", lamp, (18, 55, 700), ao=.3), "sp_console": lambda: ship("sp_console", scroll, (18, 50, 400), ao=.15, ground=False),
     "sp_flower": lambda: ship("sp_flower", flower, (18, 250), 2, ao=0, ground=False), "sp_vine": lambda: ship("sp_vine", vine, (12, 30, 160), ao=.08, ground=False), "sp_longscroll": lambda: ship("sp_longscroll", long_scroll, (22, 60, 400), ao=.2, ground=False), "sp_hood": lambda: ship("sp_hood", hood, (25, 70, 500), ao=.25, ground=False),
     "sp_shell": lambda: ship("sp_shell", shell, (30, 80, 600), ao=.2, ground=False), "sp_finial": lambda: ship("sp_finial", finial, (40, 700), 2, ao=.1, ground=False), "sp_relief": lambda: ship("sp_relief", relief, (40, 500), 2, ao=.1, ground=False)}
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; shot = a[a.index("--shot") + 1] if "--shot" in a else None; want = [q for q in a[1:] if not q.startswith("--") and q != shot]
    for n, f in P.items():
        if want and n not in want: continue
        reset(); f()
        if shot:
            o = [q for q in bpy.context.scene.objects if q.type == "MESH"]
            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(620, 560), samples=10)
