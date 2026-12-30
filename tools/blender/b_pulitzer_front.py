"""Carvings on the south front of Pulitzer Hall:  blender -b --python tools/blender/b_pulitzer_front.py -- assets/models [names] [--shot DIR]
  pz_wreath     over each arch of the portico: a plain oval in a raised rim that reaches up into the scroll band, between two open branches crossed below it; origin on the wall at the crown of the arch
  pz_cartouche  on the hood over the middle door: an oval shield leaning on two volutes whose arms run down to the ends of the hood; origin on the wall at the top of the hood
Read from frames set upright with their solved cameras (winter film at 1674 and 1670 s, 2 and 3 mm a pixel). Fronts face -Y, the wall lies at y = 0."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
def leaf(G, o, a, l, w, lift=.030, y=0., cup=1.):
    """a plump laurel leaf from o = (x, z), pointing a degrees from +X: swells to a third of its length, runs out into a point that turns back to the wall, with a groove for its rib"""
    d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); p = V(o[0], y, o[1]); q = [p, p + d * l * .22 + V(0, -lift * .7, 0), p + d * l * .52 + V(0, -lift * cup, 0), p + d * l * .80 + V(0, -lift * .62, 0), p + d * l + V(0, -lift * .05, 0)]
    G.tube(q, [w * .22, w * .43, w * .50, w * .33, w * .04], .003, sp=3, flat=((0, 1, 0), .42)); G.tube([v + V(0, -w * .235, 0) for v in q[:4]], [.0035, .0040, .0036, .0015], .002, cut=True, sp=3)
def domed(c, rx, rz, y0, rim, dome, w, lean=0.):
    """distance to an oval shield: a round rim of half width w about a gently swelling field; lean: how far out its head stands before its foot"""
    def f(P):
        x, y, z = P; q = np.sqrt(((x - c[0]) / rx) ** 2 + ((z - c[1]) / rz) ** 2); g = np.sqrt(((x - c[0]) / rx ** 2) ** 2 + ((z - c[1]) / rz ** 2) ** 2); d = np.where(q > 1e-4, (q - 1) * q / np.maximum(g, 1e-4), -min(rx, rz)); yy = y + lean * (z - c[1] + rz)
        field = np.maximum(d + w, y0 - dome * np.clip(1 - q * q * 1.05, 0, 1) ** .8 - yy); torus = np.sqrt((d + w) ** 2 + ((yy - y0) * (w / rim)) ** 2) - w; back = np.maximum(d + w * .3, y0 - yy); return np.maximum(np.minimum(np.minimum(field, torus), back), y - .03) * .8
    return f
def wreath(tris):
    G = Grid((-.62, -.20, -.10), (.62, .035, 1.30), .0056); m = mat("LIMESTONE", (226, 222, 220)); rs = np.random.RandomState(4); lo, hi = V(-.32, -.20, .24), V(.32, .03, 1.29); G.apply(lo, hi, .004, domed((0, .765), .277, .490, -.075, .026, .040, .024, .035))
    for s in (1, -1):
        way = spline(A([(-.10, .215), (.10, .235), (.27, .330), (.385, .480), (.440, .660), (.440, .850), (.400, 1.02), (.350, 1.13)], float), 10); n = len(way); T = unit_rows(np.gradient(way, axis=0)); G.tube([(s * x, -.030, z) for x, z in way[::3]], list(np.linspace(.017, .008, len(way[::3]))), .004)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))]); at = lambda t: (np.array([np.interp(t * L[-1], L, way[:, k]) for k in (0, 1)]), math.degrees(math.atan2(*[np.interp(t * L[-1], L, T[:, k]) for k in (1, 0)])))
        for i in range(12):      # in pairs along the branch, one to either side, a third between them on top
            t = .18 + .75 * i / 11; (x, z), g = at(t); k = 1 - .18 * t
            for e, da, ll in ((1, 34, .172), (-1, 36, .160)):
                a = g + e * (da + rs.uniform(-7, 7)); o = V(x + .004 * rs.randn(), 0, z); a = a if s > 0 else 180 - a; leaf(G, (s * o[0], o[2]), a, ll * k * rs.uniform(.92, 1.08), .084 * k * rs.uniform(.9, 1.08), .042, -.022 - .010 * (i % 2))
            if i % 2 == 0: a = g + rs.uniform(-9, 9); a = a if s > 0 else 180 - a; leaf(G, (s * x, z), a, .150 * k, .070 * k, .050, -.040)
            if i in (1, 3, 5, 7): q = V(x, 0, z) + rot((0, 1, 0), -g) @ V(.035, 0, (1 if i % 4 == 1 else -1) * .060); G.ell((s * q[0], -.055, q[2]), (.019, .019, .023), .004)
        (x, z), g = at(.97)
        for da in (-20, 6, 30): a = g + da; a = a if s > 0 else 180 - a; leaf(G, (s * x, z), a, .115, .052, .030, -.020)
        for x, z, a, l in ((.08, .20, 8, .20), (.12, .17, -8, .21), (.17, .24, 24, .17), (.16, .13, -28, .19), (.09, .13, -48, .16), (.24, .20, 2, .18), (.30, .29, 14, .17), (.03, .27, 62, .17), (.13, .29, 78, .16)): leaf(G, (s * x, z), a if s > 0 else 180 - a, l, .076, .045, -.030)      # the loose sprays that spread over the edge of the arch below the crossing
        for x, z in ((.205, .035), (.31, .10), (.045, .085)): G.ell((s * x, -.055, z), (.021, .020, .026), .004)
        G.tube([(s * .012, -.070, .215), (s * .045, -.080, .262), (s * .085, -.075, .250), (s * .060, -.072, .212), (s * .010, -.070, .205)], [.010, .013, .013, .011, .008], .004, sp=5, flat=((0, 1, 0), .7))      # the bow that ties them
    G.ell((0, -.070, .210), (.026, .026, .022), .006); G.rough(.0009, 60, 5); return G.mesh("wreath", m, tris)
def unit_rows(v): return v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
def drum(G, x, z, r, y0, y1, k=.006, cut=False, taper=0.):
    G.apply(V(x - r, y0, z - r), V(x + r, y1, z + r), k, lambda P: np.maximum(np.sqrt((P[0] - x) ** 2 + (P[2] - z) ** 2) - r + taper * (P[1] - y1), np.abs(P[1] - (y0 + y1) / 2) - (y1 - y0) / 2), cut)
ARM = A([(.20, .455), (.385, .462), (.52, .452), (.64, .415), (.76, .350), (.88, .275), (1.02, .205), (1.18, .162), (1.34, .148), (1.47, .160), (1.57, .200)], float)
def volute(G, x, z, r, y, turns, s, ph, grow=1.):
    """a rolled end: a drum with a spiral channel round a raised eye"""
    drum(G, x, z, r, y, -.03, .004); t = np.linspace(0, 1, int(22 * turns) + 6); q = r * (.86 - .56 * t); a = ph + s * t * turns * 2 * PI; G.tube([(x + b * math.cos(g), y - .004, z + b * math.sin(g)) for b, g in zip(q, a)], list(r * (.115 - .030 * t)), .003, cut=True, flat=((0, 1, 0), 1.3)); G.ell((x, y - .004, z), (r * .30, r * .22, r * .30), .004)
def cartouche(tris):
    G = Grid((-1.68, -.50, -.10), (1.68, .03, 1.13), .0105); m = mat("LIMESTONE", (222, 214, 204)); G.box((0, -.19, -.01), (1.62, .20, .062), .004, .006)      # the blocking it stands on
    f = lambda x: np.interp(x, ARM[:, 0], ARM[:, 1])
    def field(P): ax = np.abs(P[0]); return np.maximum(np.maximum((P[2] - f(ax)) * .8, .0 - P[2]), np.maximum(np.abs(P[1] + .105) - .115, ax - 1.56))
    G.apply(V(-1.6, -.24, 0), V(1.6, .02, .48), .006, field)
    def band(P): ax = np.abs(P[0]); return np.maximum(np.abs(P[2] - f(ax) + .004) * .82 - .024, np.maximum(np.abs(P[1] + .155) - .165, np.maximum(ax - 1.585, .26 - ax)))
    G.apply(V(-1.62, -.33, .10), V(1.62, .02, .50), .006, band)
    def lip(P): ax = np.abs(P[0]); return np.maximum(np.abs(P[2] - f(ax) - .012) * .82 - .010, np.maximum(np.abs(P[1] + .165) - .172, np.maximum(ax - 1.585, .30 - ax)))
    G.apply(V(-1.62, -.35, .10), V(1.62, .02, .52), .003, lip)
    for s in (1, -1):
        volute(G, s * .385, .310, .155, -.345, 1.5, -s, PI / 2); volute(G, s * .335, .550, .060, -.300, 1.1, s, -PI / 2); G.tube([(s * .350, -.20, .505), (s * .375, -.20, .470), (s * .42, -.20, .45)], [.030, .032, .024], .008, sp=4, flat=((0, 1, 0), 3.2))
        volute(G, s * 1.555, .250, .066, -.315, 1.1, s, -PI / 2)
        for a, l in ((-34, .33), (-50, .31), (-67, .29), (-85, .27), (-104, .25)):      # the fan of leaves that fills the corner under the arm, tied at its upper end
            q = V(.585, 0, .365); d = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); y = -.232; G.tube([(s * (q + d * l * u)[0], y - .034 * math.sin(PI * min(1, u * 1.05)) * (1 if u < 1 else .4), (q + d * l * u)[2]) for u in (.06, .34, .66, .92)], [.012, .022, .033, .021], .002, sp=3, flat=((0, 1, 0), .8)); G.tube([(s * (q + d * l * u)[0], y - .040, (q + d * l * u)[2]) for u in (.2, .5, .8)], [.004, .006, .004], .003, cut=True, sp=3)
        G.ell((s * .585, -.250, .375), (.030, .030, .036), .006); volute(G, s * .865, .180, .040, -.270, .9, -s, 0.)
    lo, hi = V(-.33, -.50, .10), V(.33, .02, 1.12); G.apply(lo, hi, .006, domed((0, .612), .276, .466, -.300, .030, .075, .022, .070)); G.box((0, -.13, .60), (.13, .14, .34), .05, .02); G.rough(.0011, 42, 2); return G.mesh("cartouche", m, tris)
def noise(P, k, s=0): return .5 + .25 * np.sin(P[:, 0] * k * 1.9 + s + 2.1 * np.sin(P[:, 2] * k * 1.3 + s)) + .25 * np.sin(P[:, 2] * k * 2.7 + 1.7 * np.sin(P[:, 0] * k * 2.1 + 2 * s))
def soot(P, N, ao):
    """a century of black crust wherever the rain does not wash: only the swell of the shield is still pale, with a brown edge"""
    q = np.sqrt((P[:, 0] / .276) ** 2 + ((P[:, 2] - .612) / .466) ** 2); front = P[:, 1] < -.24; n = noise(P, 5.); c = np.clip((q + .10 * (n - .5) - .62) / .30, 0, 1)[:, None]; shield = (1 - c) * A([.92, .91, .90]) + c * A([.56, .50, .44]); r = np.clip((q - .97) / .05, 0, 1)[:, None]; shield = shield * (1 - r) + A([.36, .34, .33]) * r
    k = (.44 + .16 * n + .14 * np.clip(N[:, 2], 0, 1) * n - .10 * np.clip(-N[:, 2], 0, 1))[:, None] * A([1., .985, .965]); on = ((q < 1.10) & front)[:, None]; return np.where(on, shield, k)
def dust(P, N, ao):
    k = np.clip(.10 * (-N[:, 2]) + .06 * noise(P, 9.) + .10 * np.clip((P[:, 1] + .03) / .03, 0, 1), 0, .3)[:, None]; return 1 - k * A([.8, 1., 1.2])
M = {"pz_wreath": (lambda: wreath([15000, 3600, 700]), (16, 50, 400), dict(ao=.10, paint=dust)), "pz_cartouche": (lambda: cartouche([17000, 4200, 900]), (18, 55, 500), dict(ao=.20, paint=soot))}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, dist, kw) in M.items():
        if want and n not in want: continue
        reset(); o = f(); ship(n, o, dist=dist, ground=False, **kw)
        if shot:
            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(1100, 800), samples=12)
