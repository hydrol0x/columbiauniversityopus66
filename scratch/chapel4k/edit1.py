import re
p='tools/blender/b_stpauls.py'; t=open(p).read()
a=t.index('def vine_sdf('); b=t.index('def long_scroll(')
new='''def vleaf(g, c, th, r, y=0.):
    """five-lobed vine leaf lying on the field: middle c, tip towards the angle th, drilled holes between the lobes, cut veins"""
    c = V(c[0], y, c[1]); D = lambda q: V(math.cos(math.radians(q)), 0, math.sin(math.radians(q))); g.ell(c + V(0, -.010, 0), (r * .45, .014, r * .45), .010)
    for a, l in ((0, 1.), (52, .88), (-52, .88), (112, .66), (-112, .66)): d = D(th + a); g.tube([c + V(0, -.012, 0), c + d * r * l * .55 + V(0, -.021, 0), c + d * r * l + V(0, -.004, 0)], (r * .15, r * .27, r * .06), .005, flat=((-d[2], 0, d[0]), 1.15), sp=2)
    for a, l in ((0, 1.), (52, .88), (-52, .88)): d = D(th + a); g.tube([c + V(0, -.034, 0), c + d * r * l * .8 + V(0, -.030, 0)], .0045, .003, cut=True)
    for a, l in ((26, .74), (-26, .74), (82, .62), (-82, .62)): g.ell(c + D(th + a) * r * l + V(0, -.012, 0), (.0085, .034, .0085), .003, cut=True)
def bunch(g, x, z, w, h, r, y=0.):
    """hanging bunch of grapes w by h, berries of radius r standing free of each other"""
    n = int(round(h / (r * 1.75)))
    for j in range(n):
        t = j / max(n - 1, 1); hw = w / 2 * (1 - .62 * t ** 1.3); m = max(1, int(round(2 * hw / (r * 2.0)))); 
        for i in range(m): u = 0 if m == 1 else -1 + 2 * i / (m - 1); g.ell((x + u * (hw - r), y - .020 - .012 * (1 - u * u), z + h / 2 - r - j * (h - 2 * r) / max(n - 1, 1)), r, .0015)
def field(g, w, h):      # worn low ground between the leaves
    g.box((0, .016, 0), (w, .012, h), .004, .004)
def vines():
    """one repeat of the great door's jamb, .69 long: two bunches side by side under crossing stems, big leaves above and below; origin in the middle, on the face"""
    g = Grid((-.165, -.075, -.352), (.165, .03, .352), .0043); field(g, .15, .36)
    for s in (-1, 1):
        bunch(g, s * .078, -.012, .125, .16, .0175); g.tube([(-s * .03, -.012, .165), (s * .012, -.026, .115), (s * .078, -.018, .075)], (.009, .011, .009), .003, sp=3)
        vleaf(g, (s * .072, .205), 90 - s * 62, .098); vleaf(g, (s * .070, -.185), -90 + s * 48, .092); t = np.linspace(0, 1, 8); a = .6 + 4.6 * t; g.tube([(s * (.055 + .036 * (1 - .5 * q) * math.cos(e)), -.016, .312 + .030 * (1 - .5 * q) * math.sin(e)) for q, e in zip(t, a)], .0095, .003)
        g.tube([(0, -.012, -.352), (s * .03, -.022, -.315), (s * .10, -.012, -.29)], (.011, .011, .007), .004, sp=3)
    vleaf(g, (0, -.285), -90, .066, .004); g.tube([(0, -.010, .10), (0, -.018, .20), (0, -.010, .352)], .010, .005, sp=2); g.ell((0, -.02, -.115), (.024, .018, .032), .004)
    return [[o] for o in g.mesh("vn", mat("LIMESTONE"), [5200, 1300, 220])]
def vineh():
    """one repeat of the lintel over the great door, .68 long: a bunch in the middle, leaves to both sides, curls low down at the ends"""
    g = Grid((-.352, -.075, -.155), (.352, .03, .155), .0043); field(g, .36, .135); bunch(g, -.032, -.04, .11, .17, .0185); bunch(g, .045, -.03, .11, .19, .0185, -.004)
    for s in (-1, 1): vleaf(g, (s * .165, .035), 90 - s * 74, .105); vleaf(g, (s * .19, -.062), -90 + s * 80, .080, .003); g.tube([(0, -.012, .12), (s * .10, -.022, .125), (s * .345, -.012, .10)], (.010, .012, .009), .004, sp=3); g.tube([(s * .34, -.015, .02), (s * .29, -.022, .0), (s * .31, -.018, -.045), (s * .345, -.015, -.03)], .011, .003, sp=3); g.ell((s * .325, -.014, -.095), (.024, .016, .022), .003); g.ell((s * .275, -.012, -.11), (.016, .014, .016), .003)
    g.tube([(0, -.012, .125), (.004, -.03, .085), (0, -.022, .05)], (.018, .016, .010), .004, sp=2); return [[o] for o in g.mesh("vh", mat("LIMESTONE"), [5000, 1250, 210])]
'''
t=t[:a]+new+t[b:]
t=t.replace('def ship(name, f, dist, n=3, **kw): export(name, [], lods=[[f(l)] for l in range(n)] if callable(f) else f, dist=dist, collide=False, **kw)','''LAST = []
def ship(name, f, dist, n=3, **kw): L = [[f(l)] for l in range(n)] if callable(f) else f; LAST[:] = L[0]; export(name, [], lods=L, dist=dist, collide=False, **kw)''')
t=t.replace('"sp_longscroll": lambda','"sp_vineh": lambda: ship("sp_vineh", vineh(), (9, 26, 160), ao=.06, ground=False), "sp_longscroll": lambda')
t=t.replace('''            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(620, 560), samples=10)''','''            for q in o:
                if q not in LAST: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", LAST, res=(620, 560), samples=10)''')
open(p,'w').write(t)
