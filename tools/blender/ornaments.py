"""Lamps, urns, carved stone details and the geometric sculptures:
   blender -b --python tools/blender/ornaments.py -- assets/models [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
UP = V(0, 0, 1)
def arc(cx, cz, r, a0, a1, n, rz=None): return [(cx + r * math.cos(math.radians(a)), cz + (rz or r) * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]
def strip(b, path, nrm, width, thick, cup=.0, rib=.0, nu=5):
    """leaf: path (N,3), nrm (N,3) outward normals, width per point; closed section so it is solid from both sides"""
    path = np.asarray(path, float); T = np.gradient(path, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); S = np.cross(T, nrm); S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-9); w = np.broadcast_to(np.asarray(width, float), (len(path),)); us = np.linspace(-1, 1, nu); P = []
    for p, n, s, wd in zip(path, nrm, S, w):
        k = min(1, wd / max(w.max(), 1e-9) * 2.5); row = [p + s * u * wd * .5 + n * (thick + rib * max(0, 1 - 2.5 * abs(u)) - cup * u * u) * (1 if abs(u) < 1 else (thick - cup) / max(thick, 1e-9) * 0 + 1) * k for u in us]; P.append(row + [p + s * u * wd * .3 - n * (thick * .3 + cup * .4) * k for u in (.8, -.8)])
    b.grid(A(P), cv=True, flip=False)
def leafring(b, n, prof, wid, ph=0., thick=.012, cup=.02, rib=.012, nu=5, c=(0, 0, 0)):
    """n leaves round an axis, each following prof [(r,z)] from root to tip"""
    pr = np.asarray(prof, float); d = np.gradient(pr, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    for i in range(n): a = 2 * PI * (i + ph) / n; o = V(math.cos(a), math.sin(a), 0); strip(b, [V(*c) + o * r + UP * z for r, z in pr], A([o * dz - UP * dr for dr, dz in d]), wid, thick, cup, rib, nu)
def scroll(b, c, u, v, r0, r1, turns, half, thick, n, ph=0., side=None):
    """rolled band: spiral in the plane (u,v) about c, half-width along u x v"""
    u, v, c = A(u, float), A(v, float), A(c, float); s = np.cross(u, v); t = np.linspace(0, 1, n); q = r1 + (r0 - r1) * (1 - t) ** .85; g = ph + t * turns * 2 * PI; pts = c + (q * np.cos(g))[:, None] * u + (q * np.sin(g))[:, None] * v; T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); m = np.cross(s, T); b.grid(A([[p - s * half + k * thick, p + s * half + k * thick, p + s * half - k * thick, p - s * half - k * thick] for p, k in zip(pts, m)]), cv=True); return pts

# ---- candelabrum on the cheek walls of Low's steps ---------------------------------------------------------------------------
CAND = dict(ring=.385, zr=2.93, rr=.135, zt=3.155, rt=.155)
def candelabra(lod):
    b = Build(); g = mat("VERDIGRIS"); gd = mat("VERDIGRIS", (168, 176, 172)); s = (40, 20, 10)[lod]; b.mat(g)
    b.rect([(.10, 0), (.10, .05), (.075, .07), (.06, .12), (.025, .15), (.0, .19), (-.045, .80), (-.02, .83), (.03, .87), (.035, .90), (.085, .925), (.09, .975), (.06, 1.0), (.0, 1.03), (-.07, 1.10), (-.09, 1.15)] if lod < 2 else [(.10, 0), (.10, .06), (0, .18), (-.045, .82), (.085, .92), (.09, .98), (-.09, 1.15)], .34, .34)
    if lod == 0:
        for i in range(4):                                                                                             # framed panel with a torch-and-ribbon relief on each side
            b.at(rot((0, 0, 1), 90 * i)); y = lambda z: -.34 + .045 * (z - .19) / .61
            fr = [(-.23, .25), (.23, .25), (.215, .74), (-.215, .74)]; P = []
            for k in range(4): x, z = fr[k]; P.append([(x * f, y(z) - d, .495 + (z - .495) * f) for f, d in ((1.05, 0.0), (1.03, .016), (.95, .016), (.93, .001))])
            b.grid(A(P), cu=True); P = []
            for k, (a0, l, w) in enumerate([(90, .19, .05), (55, .16, .05), (125, .16, .05), (20, .13, .045), (160, .13, .045), (-90, .17, .035), (-60, .10, .04), (-120, .10, .04)]):
                a = math.radians(a0); d = V(math.cos(a), .0, math.sin(a)); t = np.linspace(0, 1, 5); pts = [V(0, y(.47 + l * q * d[2]) - .004, .47) + d * l * q + V(.03 * math.sin(q * PI) * math.copysign(1, d[0]) * (abs(d[0]) > .1), 0, 0) for q in t]; strip(b, pts, np.repeat(V(0, -1, 0)[None], 5, 0), w * np.sin(np.clip(t * 1.0 + .12, 0, 1) * PI) ** .7, .016, .006, .010)
        b.at(); b.ball((0, -.335, .47), .03, 10, 5)
    # standard: calyx, leafy bulb, neck, two drip collars, dish
    b.lathe([(.25, 1.13), (.265, 1.16), (.25, 1.19), (.20, 1.21), (.185, 1.25), (.20, 1.30), (.235, 1.40), (.265, 1.46), (.25, 1.50), (.25, 1.53), (.285, 1.60), (.29, 1.68), (.255, 1.76), (.21, 1.80), (.20, 1.83), (.225, 1.85), (.225, 1.88), (.195, 1.90), (.18, 1.95), (.195, 2.02), (.25, 2.06), (.255, 2.09), (.20, 2.13), (.175, 2.18), (.185, 2.26), (.23, 2.29), (.23, 2.32), (.20, 2.35), (.205, 2.42), (.27, 2.48), (.28, 2.52), (.30, 2.56), (.42, 2.60), (.50, 2.67), (.54, 2.73), (.56, 2.735), (.565, 2.765), (.545, 2.78), (.55, 2.80), (.565, 2.81), (.565, 2.835), (.53, 2.84), (.47, 2.80), (.0, 2.78)][::(1, 1, 2)[lod]] + ([(0, 2.78)] if lod == 2 else []), s)
    if lod < 2:
        nu = (5, 3)[lod]; f = lambda n: (n, max(6, n * 3 // 4))[lod]
        leafring(b, f(10), [(.20, 1.22), (.225, 1.30), (.265, 1.40), (.315, 1.46), (.34, 1.44)], [.10, .13, .13, .09, .01], 0, .012, .015, .012, nu)
        leafring(b, f(8), [(.265, 1.50), (.31, 1.58), (.315, 1.68), (.28, 1.77), (.24, 1.82)], [.10, .17, .18, .12, .02], .5, .016, .02, .015, nu)
        for z, r, w, n in ((2.10, .375, .19, 9), (2.545, .44, .20, 10)): leafring(b, f(n), [(.20, z - .03), (r * .70, z + .045), (r * .92, z + .035), (r * 1.02, z - .03), (r * .98, z - .10)], [w * .8, w * 1.15, w * 1.1, w * .8, .02], 0, .010, .012, .012, nu)
        leafring(b, f(12), [(.215, 2.60 - .24), (.25, 2.42), (.30, 2.50), (.34, 2.52)], [.08, .10, .08, .01], .5, .010, .01, .01, nu)
        for i in range(4):                                                                                             # rams-horn scrolls on the bulb
            a = PI / 4 + i * PI / 2; o = V(math.cos(a), math.sin(a), 0); scroll(b, o * .345 + UP * 1.655, o, UP, .125, .02, 1.45, .055, .014, (26, 12)[lod], math.radians(120)); b.tube([o * .345 + UP * 1.655 + np.cross(o, UP) * q for q in (-.07, .07)], .032, (10, 6)[lod]); scroll(b, o * .285 + UP * 1.49, o, -UP, .075, .015, 1.2, .045, .012, (18, 9)[lod], math.radians(120))
        if lod == 0:
            for i in range(40): a = 2 * PI * i / 40; b.ball((.535 * math.cos(a), .535 * math.sin(a), 2.705), (.022, .022, .022), 6, 3)     # bead course under the rim
    else: b.lathe([(.36, 1.52), (.44, 1.62), (.36, 1.78)], s); b.lathe([(.36, 2.02), (.36, 2.10), (.2, 2.16)], s); b.lathe([(.42, 2.44), (.43, 2.56), (.2, 2.62)], s)
    # globes: four round the dish on short stems, one raised in the middle
    C = CAND
    for i in range(5):
        a = PI / 4 + i * PI / 2; x, y, z, r = (C["ring"] * math.cos(a), C["ring"] * math.sin(a), C["zr"], C["rr"]) if i < 4 else (0, 0, C["zt"], C["rt"]); b.mat(g)
        if lod < 2: b.lathe([(r * .72, 2.79), (r * .45, 2.80), (r * .35, z - r * 1.12)] * (i < 4) + [(.10, 2.78), (.07, 2.82), (.055, 2.90), (.07, 2.945)] * (i == 4) + [(r * .62, z - r * .98), (r * .70, z - r * .84), (r * .62, z - r * .76)], (14, 8)[lod], (x, y, 0))
        b.mat(mat("GLOBE")); b.ball((x, y, z), r, (22, 12, 8)[lod], (13, 7, 4)[lod], -.86 if lod < 2 else -1)
    return b.obj("cand", 42)

# ---- limestone urn with garlands and horned heads --------------------------------------------------------------------------------
def horned_head(m, tris):
    """satyr / ram mask facing +X, head height about .3, origin at the point where it meets the bowl"""
    G = Grid((-.12, -.15, -.22), (.24, .15, .20), .0045); G.ell((.03, 0, .03), (.10, .095, .13), .02); G.ell((.09, 0, -.03), (.075, .06, .10), .03); G.tube([(.12, 0, .06), (.17, 0, .01), (.185, 0, -.035)], [.022, .026, .03], .02); G.ell((.165, 0, -.075), (.03, .045, .018), .012); G.tube([(.19, -.035, -.06), (.175, 0, -.066), (.19, .035, -.06)], .006, .006, cut=True)
    for s in (1, -1):
        G.tube([(.135, s * .012, .075), (.13, s * .05, .085), (.09, s * .085, .06)], [.016, .018, .012], .015); G.ell((.133, s * .042, .048), (.022, .024, .015), .012, cut=True); G.ell((.118, s * .042, .048), (.018, .019, .015), .003); G.ell((.105, s * .055, .0), (.04, .03, .03), .02); G.tube([(.04, s * .085, .06), (.03, s * .13, .05), (.045, s * .15, .02)], [.02, .022, .008], .012, flat=((0, 0, 1), 1.5))
        for k, (y, z, l) in enumerate([(.015, -.10, .11), (.04, -.085, .10), (.062, -.05, .09), (.075, -.01, .08)]): G.tube([(.14 - .02 * k, s * y, z), (.155 - .025 * k, s * (y + .012), z - l * .5), (.13 - .025 * k, s * (y + .002), z - l)], [.022, .02, .006], .008, sp=4)
        for k in range(4): G.tube([(.10 - .035 * k, s * .02, .13), (.085 - .035 * k, s * .07, .125), (.055 - .03 * k, s * .10, .08)], [.018, .022, .014], .008, sp=3)
    G.tube([(.15, 0, -.09), (.165, 0, -.15), (.14, 0, -.205)], [.03, .026, .008], .01); return G.mesh("head", m, tris)
def garland(m, tris, a, r, z, sag):
    """one festoon between knots at angles +-a/2 on radius r, plus a grape pendant at one end"""
    p = [V(r * math.cos(t) * (1 - .02), r * math.sin(t) * (1 - .02), z - sag * (1 - (2 * t / a) ** 2)) for t in np.linspace(-a / 2, a / 2, 13)]; e = p[0]; lo = np.min(p, 0) - .09; hi = np.max(p, 0) + .09; lo[2] = z - sag - .16; G = Grid(lo, hi, .0055); rs = np.random.RandomState(3)
    C = spline(p, 4); rad = lambda t: .018 + .024 * math.sin(PI * t) ** .8
    for i, q in enumerate(C):
        t = i / (len(C) - 1); o = unit(V(q[0], q[1], 0)); 
        for k in range(4): d = rs.randn(3); d = unit(d + o * .7); R = rad(t); s = R * rs.uniform(.38, .62); G.ell(q + d * R * .8 + o * .012, (s, s, s) if k % 2 else (s * .7, s * 1.2, s), .004)
    G.tube(np.array(C) + 0, [rad(i / (len(C) - 1)) * .9 for i in range(len(C))], .004); o = unit(V(e[0], e[1], 0)); G.ell(e + o * .015 + UP * .01, (.04, .04, .04), .004); G.ell(e + o * .05 + UP * .01, (.018, .018, .018), .004); G.tube([e, e - UP * .10 + o * .02], [.012, .02], .006)
    for i in range(30): t = rs.uniform(0, 1) ** .9; w = .045 * (1 - t) ** .6 + .010; an = rs.uniform(-PI / 2, PI / 2); s = V(-o[1], o[0], 0); G.ell(e + o * (.02 + w * math.cos(an) * .7) + s * w * math.sin(an) - UP * (.075 + .145 * t), .0165, .003)
    return G.mesh("gar", m, tris)
def urn(lod):
    b = Build(); m = mat("LIMESTONE"); b.mat(m); seg = (48, 28, 14)[lod]; ng = 32; b.rect([(.0, 0), (.0, .20), (-.015, .215)], .515, .515)
    b.lathe([(.44, .215), (.475, .235), (.49, .28), (.475, .33), (.44, .345), (.415, .35), (.41, .375), (.36, .40), (.29, .45), (.225, .515), (.185, .58), (.165, .63)] if lod < 2 else [(.47, .215), (.48, .33), (.29, .45), (.165, .63)], seg if lod == 0 else seg // (2 if lod else 1))
    b.lathe([(.165, .63), (.17, .66), (.185, .685), (.225, .69), (.235, .715), (.225, .74), (.195, .75), (.185, .77), (.20, .80), (.225, .81)] if lod < 2 else [(.165, .63), (.23, .71), (.2, .81)], seg if lod == 0 else seg // (2 if lod else 1))
    if lod == 0: leafring(b, 14, [(.225, .505), (.185, .575), (.175, .64), (.20, .675), (.215, .665)], [.08, .075, .07, .05, .01], 0, .012, .008, .010)
    gad = [(.20, .81), (.27, .835), (.345, .89), (.40, .96), (.435, 1.05), (.447, 1.14), (.44, 1.195), (.425, 1.215)]
    if lod == 0: b.lathe(gad, ng * 5, mod=lambda a, r, z: r * (1 - .055 * (1 - np.sqrt(np.abs(np.cos(a * ng / 2)) + .02)) * 1.4 * (z < 1.21) * smooth((z - .80) / .06)))
    elif lod == 1: b.lathe(gad, ng * 2, mod=lambda a, r, z: r * (1 - .03 * (np.cos(a * ng) < 0) * (z < 1.2) * (z > .82)))
    else: b.lathe(gad[::2] + gad[-1:], seg)
    b.lathe([(.425, 1.215), (.445, 1.225), (.445, 1.245), (.425, 1.255), (.42, 1.30), (.425, 1.45), (.44, 1.62), (.465, 1.73), (.52, 1.82), (.60, 1.875), (.655, 1.89)] if lod < 2 else [(.425, 1.215), (.44, 1.62), (.52, 1.82), (.655, 1.89)], seg)
    lip = [(.655, 1.89), (.69, 1.905), (.70, 1.94), (.685, 1.975), (.65, 1.995), (.60, 1.99), (.50, 1.90), (.43, 1.74)]
    if lod < 2: b.lathe(lip, (120, 40)[lod], mod=(lambda a, r, z: r * (1 + .022 * (np.sqrt(np.abs(np.cos(a * 20))) - .6) * (z > 1.9) * (r > .62))) if lod == 0 else None)
    else: b.lathe([lip[0], lip[2], lip[4], lip[-1]], seg)
    b.mat(mat("LIMESTONE", (120, 108, 92))); b.lathe([(.43, 1.74), (.0, 1.72)], max(seg // 2, 12)); out = [b.obj("urn", 40)]; gt, ht = ((820, 1500), (170, 330), (0, 60))[lod]
    if gt:
        o = garland(m, gt, 2 * PI / 6, .455, 1.77, .19)
        for i in range(6): q = bpy.data.objects.new("g", o.data); bpy.context.scene.collection.objects.link(q); q.rotation_euler[2] = 2 * PI * (i + 0) / 6; out.append(q)
        bpy.data.objects.remove(o)
    hd = horned_head(m, ht); hb = Build(); hb.mat(mat("VERDIGRIS"))
    for s in (1, -1): hb.tube(spline([(.05, s * .045, .12), (.09, s * .06, .20), (.095, s * .07, .31), (.075, s * .078, .39), (.085, s * .082, .43)], (4, 2, 1)[lod]), np.interp(np.linspace(0, 1, 4 * (4, 2, 1)[lod] + 1), [0, .7, .92, 1], [.034, .024, .021, .012]), (9, 6, 4)[lod])
    hh = hb.obj("horn", 60)
    for i in range(2):
        for d in (hd.data, hh.data): q = bpy.data.objects.new("h", d); bpy.context.scene.collection.objects.link(q); q.rotation_euler[2] = PI * i; q.location = ((.425 if i == 0 else -.425), 0, 1.06); out.append(q)
    bpy.data.objects.remove(hd); bpy.data.objects.remove(hh); bpy.context.view_layer.update(); return out

# ---- small carved stone ------------------------------------------------------------------------------------------------------
def lobe(b, base, ang, l, w, h, bend=0., n=5, y0=0.):
    """petal with a central ridge lying on the plane y=y0, ang from +X in the XZ plane"""
    a = math.radians(ang); t = np.linspace(0, 1, n); g = a + math.radians(bend) * t; d = np.stack([np.cos(g), 0 * t, np.sin(g)], 1); p = V(base[0], y0, base[1]) + np.concatenate([[V(0, 0, 0)], np.cumsum((d[1:] + d[:-1]) / 2 * (l / (n - 1)), 0)]); s = np.stack([-d[:, 2], 0 * t, d[:, 0]], 1); wd = w * np.sin(np.clip(.12 + .80 * t ** 1.3, 0, 1) * PI) ** .8 * .5; wd[-1] = .001; hh = h * (.55 + .45 * np.sin(t * PI * .9)); hh[-1] *= .5; Y = V(0, -1, 0); b.grid(np.stack([p + s * wd[:, None], p + s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None]], 1), flip=False)
def spiral_relief(b, c, r, turns, w, h, n, ph=0., sgn=1, y0=0., eye=True):
    """raised fillet spiral on the plane y=y0"""
    t = np.linspace(0, 1, n); q = r * (1 - t) ** .9 + r * .16; g = math.radians(ph) + sgn * t * turns * 2 * PI; m = np.stack([np.cos(g), 0 * t, np.sin(g)], 1); P = V(c[0], y0, c[1]) + m * q[:, None]; Y = V(0, -1, 0); k = w * (1 - .5 * t)[:, None]; b.grid(np.stack([P + m * k * .5, P + m * k * .35 + Y * h, P - m * k * .35 + Y * h, P - m * k * .5], 1), flip=sgn < 0)
    if eye: s = 8; e = r * .22; b.at(None if b.xf is None else b.xf[0], (0, 0, 0) if b.xf is None else b.xf[1]); f = lambda q, y: [(c[0] + q * math.cos(2 * PI * i / s), y0 - y, c[1] + q * math.sin(2 * PI * i / s)) for i in range(s)]; b.grid(A([f(e, 0), f(e * .8, h * 1.1)]).transpose(1, 0, 2), cu=True); b.ngon(f(e * .8, h * 1.1))
def antefix(lod, m):
    b = Build(); b.mat(mat(m)); pts = [(-.17, 0), (.17, 0), (.165, .06), (.20, .10), (.195, .17), (.16, .19), (.175, .28), (.14, .35), (.08, .40), (0, .45)]; pts = pts + [(-x, z) for x, z in pts[-2:1:-1]]; b.extrude(pts, -.02, .06, .008 if lod == 0 else 0)
    if lod < 2:
        n = (5, 3)[lod]
        for ang, l, w, bd in [(90, .285, .075, 0), (68, .27, .066, 6), (112, .27, .066, -6), (46, .235, .062, 14), (134, .235, .062, -14), (22, .19, .055, 24), (158, .19, .055, -24)][:(7, 7)[lod]]: a = math.radians(ang); lobe(b, (.03 * math.cos(a), .135 + .03 * math.sin(a)), ang, l, w, .034, bd, n, -.02)
        for s in (1, -1): spiral_relief(b, (s * .105, .055), .045, 1.1, .022, .022, (9, 5)[lod], 90, -s, -.02, lod == 0)
        if lod == 0: lobe(b, (0, .03), 90, .10, .06, .04, 0, 4, -.02)
    return b.obj("antefix", 38)

def bracket_profile(c1, r1, c2, r2, top, back, n):
    """(y,z) outline of an S-scroll: along the top to the front, round scroll 1, S-curve into scroll 2, back to the wall.  y grows to the back"""
    P = [(back, top), (c1[0], top)]; P += [(c1[0] - r1 * math.sin(t), c1[1] + r1 * math.cos(t)) for t in np.linspace(.2, PI * 1.02, n)]; e = P[-1]; s = (c2[0] - r2 * 1.0, c2[1] + r2 * .1); k = max(2, n // 2)
    for t in np.linspace(0, 1, k + 2)[1:-1]: P.append((lerp(e[0], s[0], t) + .16 * (s[0] - e[0]) * math.sin(t * PI) * 1.2, lerp(e[1], s[1], t) - .0 * t))
    P += [(c2[0] - r2 * math.cos(t), c2[1] - r2 * math.sin(t)) for t in np.linspace(-.1, PI * .55, max(3, n * 2 // 3))]; P.append((back, c2[1] - r2 * .9)); return P
def bracket(lod, w, c1, r1, c2, r2, top, back, plate, m="LIMESTONE", n=9, leaf=True, groove=True, taper=0.):
    """S-scroll bracket (modillion / console), attached at y=back and z=top"""
    b = Build(); b.mat(mat(m)); n = (n, max(4, n // 2), 3)[lod]; P = np.array(bracket_profile(c1, r1, c2, r2, top - plate, back, n)); hw = w / 2; k = lambda z: 1 - taper * (top - z) / top; xs = [(-1, 0), (-1, 0), (-.80, 0), (-.72, -.018), (.72, -.018), (.80, 0), (1, 0)] if (groove and lod == 0) else [(-1, 0), (1, 0)]; d = np.gradient(P, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); nr = np.stack([d[:, 1], -d[:, 0]], 1) * -1; R = []
    for p, q in zip(P, nr): R.append([(x * hw * k(p[1]), p[0] - q[0] * o * -1, p[1] - q[1] * o * -1) for x, o in xs])
    b.grid(A(R)); side = lambda x: [(x * hw * k(z), y, z) for y, z in P]; b.ngon(side(-1)); b.ngon(side(1), flip=True)
    pw = hw + .015; b.box((-pw, min(P[:, 0].min(), c1[0] - r1) - .015, top - plate), (pw, back, top), skip="b" if lod else "b")
    if lod < 2:
        for sx in (-1, 1):
            for c, r, sg in ((c1, r1, 1), (c2, r2, -1)):
                q = (18, 8)[lod]; q = q if r > .1 else q * 2 // 3; x = sx * hw * k(c[1]); b.at(A([[0, -sx * 1., 0], [1, 0, 0], [0, 0, 1.]]), (x, c[0], c[1])); spiral_relief(b, (0, 0), r * .80, 1.7 if lod == 0 else 1.1, r * .26, .020, q, 90 if sg > 0 else -90, -1 if sg > 0 else -1, .004, lod == 0)
        b.at()
        if leaf:                                                                                                         # acanthus lying along the lower face
            i0 = 2 + n // 2; q = P[i0:-1][::(1, 2)[lod]]; nn = nr[i0:-1][::(1, 2)[lod]]; t = np.linspace(0, 1, len(q)); strip(b, np.stack([0 * t, q[:, 0], q[:, 1]], 1)[::-1] , np.stack([0 * t, nn[:, 0], nn[:, 1]], 1)[::-1], (w * .78 * np.sin(np.clip(.98 - t * .86, 0, 1) * PI) ** .45 * (1 + .10 * np.cos(t * 6 * PI) * (lod == 0)))[::-1], .020, .012, .016)
    return b.obj("br", 40)
def modillion(lod): return bracket(lod, .32, (.125, .165), .10, (.415, .150), .135, .35, .55, .04, "LIMESTONE", 8, False, True)
def console(lod): return bracket(lod, .28, (.175, .69), .155, (.44, .14), .10, .90, .55, .055, "LIMESTONE", 12, True, True, .12)
def baluster(lod):
    b = Build(); b.mat(mat("LIMESTONE")); b.rect([(0, 0), (0, .06)], .085, .085); b.rect([(0, .755), (0, .82)], .08, .08, bottom=True); pr = [(.075, .06), (.078, .085), (.055, .10), (.045, .125), (.058, .15), (.092, .22), (.100, .28), (.088, .36), (.058, .48), (.044, .58), (.043, .64), (.060, .655), (.060, .675), (.046, .69), (.066, .73), (.070, .755)]; b.lathe(pr if lod == 0 else pr[::2] + pr[-1:] if lod == 1 else [(.07, .06), (.05, .12), (.10, .28), (.045, .6), (.07, .755)], (14, 8, 5)[lod]); return b.obj("bal", 50)
def keystone(lod):
    b = Build(); b.mat(mat("LIMESTONE")); H = .55; t = np.linspace(0, 1, (12, 6, 2)[lod]); hw = lambda z: .135 + .035 * z / H; f = lambda z: -.13 - .055 * math.sin(z / H * PI * .5) - (.02 * math.sin(z / H * 2 * PI) if lod < 2 else 0); xs = [-1, -.80, -.74, -.34, -.28, .28, .34, .74, .80, 1] if lod == 0 else [-1, -.78, -.70, .70, .78, 1] if lod == 1 else [-1, 1]; dp = [0, 0, .014, .014, 0, 0, .014, .014, 0, 0] if lod == 0 else [0, 0, .014, .014, 0, 0] if lod == 1 else [0, 0]
    P = [[(x * hw(z), f(z) + d, z) for z in t * (H - .06)] for x, d in zip(xs, dp)]; b.grid(A(P)); S = A([[(sx * hw(z), y, z) for z in t * (H - .06)] for sx in (1, -1) for y in (None,) for y in [0]]); 
    for sx in (1, -1): b.grid(A([[(sx * hw(z), f(z), z) for z in t * (H - .06)], [(sx * hw(z), .0, z) for z in t * (H - .06)]]), flip=sx < 0)
    b.ngon([(x * hw(0), f(0) + d, 0) for x, d in zip(xs, dp)] + [(hw(0), 0, 0), (-hw(0), 0, 0)], flip=True); b.rect([(0, H - .06), (.0, H - .045), (.012, H - .03), (.012, H)], .165, .10, (0, -.10, 0), bottom=True)
    if lod < 2:
        for ang, l in [(90, .20), (62, .16), (118, .16), (35, .11), (145, .11)]: lobe(b, (0, .27), ang, l, .06, .03, 0, (5, 3)[lod], f(.33) + .012)
    return b.obj("key", 40)
def wreath(lod):
    b = Build(); b.mat(mat("LIMESTONE")); n = (18, 13, 12)[lod]; R = .375; rs = np.random.RandomState(1); seg = (28, 20, 12)[lod]; b.grid(A([[(( R + q * math.cos(g)) * math.cos(a), -.028 - q * math.sin(g) * .8, (R + q * math.cos(g)) * math.sin(a)) for g, q in ((-.6, .055), (.5, .05), (1.57, .045), (2.6, .05), (3.7, .055))] for a in 2 * PI * np.arange(seg) / seg]), cu=True, flip=True)
    if lod < 2:
        for i in range(n):
            u = (i + .5) / n; half = 1 if u < .5 else -1; a = -PI / 2 + half * (u if u < .5 else 1 - u) * 2 * PI; tang = V(-math.sin(a), 0, math.cos(a)) * half; rad = V(math.cos(a), 0, math.sin(a))
            for k, (dr, tilt, h) in enumerate([(.030, 32, .02), (-.028, -32, .02), (0, 0, .045)][:(3, 2)[lod]]):
                d = unit(tang * math.cos(math.radians(tilt)) + rad * math.sin(math.radians(tilt))); L = .185 * rs.uniform(.92, 1.06); t = np.linspace(0, 1, (5, 4)[lod]); p = rad * (R + dr) + V(0, -.045 - h * .6, 0); pts = [p + d * L * q + V(0, -.022 * math.sin(q * PI * .8), 0) for q in t]; strip(b, pts, np.repeat(V(0, -1, 0)[None], len(t), 0), .070 * np.sin(np.clip(.15 + .85 * t, 0, 1) * PI) ** .75 + .001, .009, .004, .008, 3)
        for s in (1, -1): t = np.linspace(0, 1, 6); strip(b, [V(s * (.02 + .17 * q), -.05 - .015 * math.sin(q * 9), -R - .045 - .02 * math.sin(q * 5)) for q in t], np.repeat(V(0, -1, 0)[None], 6, 0), .05 + .012 * t, .008)
        b.ball((0, -.055, -R), (.045, .03, .05), 10, 5)
    return b.obj("wreath", 45)
def cartouche(tris):
    """oval shield in a frame of rolled strapwork; back plane y=0"""
    G = Grid((-.56, -.30, -.02), (.56, .02, 1.42), .008); m = mat("LIMESTONE"); G.ell((0, .02, .70), (.36, .10, .50), .02); 
    G.apply((-.40, -.2, .15), (.40, .02, 1.25), .01, lambda P: np.maximum(np.abs(np.sqrt((P[0] / .345) ** 2 + ((P[2] - .70) / .49) ** 2) - 1) * .36 - .022, np.abs(P[1] + .055) - .055) - .008)
    for s in (1, -1):
        def sp(c, r, turns, ph, sg, y, w, k=26):                                                                   # rolled scroll: rising spiral tube flattened in depth
            t = np.linspace(0, 1, k); q = r * (1 - t) ** .8 + r * .12; g = math.radians(ph) + sg * t * turns * 2 * PI; return np.stack([s * (c[0] + q * np.cos(g)), y - .05 * t, c[1] + q * np.sin(g)], 1), w * (1 - .45 * t)
        for c, r, tu, ph, sg, y, w in [((.27, 1.20), .125, 1.35, 200, -1, -.10, .045), ((.45, .93), .085, 1.3, 100, -1, -.07, .036), ((.44, .42), .095, 1.3, 250, 1, -.07, .038), ((.17, .13), .10, 1.3, 160, 1, -.09, .040)]: p, wd = sp(c, r, tu, ph, sg, y, w); G.tube(p, wd, .008, flat=((0, 1, 0), 1.7))
        G.tube([(s * .36, -.05, .52), (s * .42, -.07, .68), (s * .38, -.06, .85)], [.03, .05, .03], .02, sp=5, flat=((0, 1, 0), 1.3)); G.tube([(0, -.09, 1.33), (s * .10, -.10, 1.28), (s * .20, -.10, 1.31)], [.05, .045, .03], .02, sp=5); G.tube([(0, -.07, .05), (s * .10, -.07, .035), (s * .20, -.08, .06)], [.045, .035, .025], .02, sp=5)
        for i, (x, z, x1, z1) in enumerate([(.10, .20, .30, .26), (.12, 1.16, .02, 1.02)]): G.tube([(s * x, -.10, z), (s * lerp(x, x1, .5), -.13, lerp(z, z1, .5) + .02), (s * x1, -.10, z1)], [.02, .032, .006], .01, sp=5)
    for a in (-60, -30, 0, 30, 60): t = math.radians(a); G.tube([(0, -.13, 1.24), (.09 * math.sin(t), -.17, 1.24 + .09 * math.cos(t)), (.15 * math.sin(t), -.15, 1.24 + .15 * math.cos(t))], [.018, .030, .010], .006, sp=4)
    G.ell((0, -.15, 1.23), .032, .006); G.ell((0, -.10, .10), (.05, .05, .09), .01)
    return G.mesh("cart", m, tris)
def lionmask(tris):
    """lion's face in relief, back plane near y=0: broad muzzle, open mouth, heavy brow, two rows of mane locks lying close to the wall"""
    G = Grid((-.23, -.25, -.23), (.23, .03, .23), .0042); m = mat("LIMESTONE"); G.ell((0, .0, 0), (.185, .055, .195), .02); G.ell((0, -.03, .01), (.125, .085, .145), .03)
    for s in (1, -1):
        for k, (n, r0, r1, y, w) in enumerate([(9, .125, .205, -.030, .034), (8, .095, .165, -.062, .028)]):
            for i in range(n): a = math.radians((i + .5 * (k == 0) + .1) * 172 / n); d = V(s * math.sin(a), 0, math.cos(a)); q = V(-d[2], 0, d[0]) * s * -1; G.tube([d * r0 + V(0, y - .008, 0), d * lerp(r0, r1, .5) + q * .016 + V(0, y - .018, 0), d * lerp(r0, r1, .85) + q * .004 + V(0, y - .006, 0), d * r1 - q * .012 + V(0, y + .006, 0)], [w * .7, w, w * .7, .008], .005, sp=4, flat=((0, 1, 0), .75))
        G.ell((s * .088, -.075, .135), (.030, .022, .034), .008); G.ell((s * .088, -.094, .135), (.016, .012, .020), .006, cut=True)
    G.ell((0, -.095, .035), (.082, .055, .095), .03); G.ell((0, -.135, -.035), (.060, .055, .045), .025); G.tube([(0, -.125, .085), (0, -.165, .035), (0, -.190, -.005)], [.030, .027, .032], .02); G.ell((0, -.208, -.010), (.032, .014, .017), .006)
    for s in (1, -1):
        G.ell((s * .034, -.180, -.048), (.040, .034, .030), .010); G.tube([(s * .012, -.142, .092), (s * .042, -.146, .092), (s * .080, -.112, .072)], [.016, .021, .014], .012); G.ell((s * .046, -.158, .056), (.022, .022, .013), .008, cut=True); G.ell((s * .045, -.137, .054), .0155, .002); G.ell((s * .070, -.105, .005), (.036, .035, .035), .02); G.ell((s * .013, -.212, -.014), (.007, .010, .006), .003, cut=True)
    G.ell((0, -.165, -.095), (.045, .055, .020), .006, cut=True); G.ell((0, -.130, -.122), (.045, .050, .024), .012); G.ell((0, -.150, -.106), (.026, .04, .010), .004)
    for x in (-.032, 0, .032): G.tube([(x, -.13, -.130), (x * 1.3, -.12, -.170), (x * .8, -.08, -.205)], [.020, .020, .007], .006, sp=4)
    return G.mesh("lion", m, tris)

# ---- Curl, sundial, fountain ----------------------------------------------------------------------------------------------
def curl(lod):
    """square beams: a C-shaped curl cut flat at the upper right, running out along the ground into a short stub; the long bar flies off up to the left"""
    b = Build(); b.mat(mat("IRON", (235, 238, 255))); s = 1.12; R = .90; c = V(.35, 0, R + s / 2); n = (56, 24, 10)[lod]; ch = .012; vel = lambda a: V(-math.sin(a), 0, math.cos(a)); pt = lambda a: c + R * V(math.cos(a), 0, math.sin(a)); sec = [(-1, -1, 1, 0), (-1, -1, 0, 1), (-1, 1, 0, -1), (-1, 1, 1, 0), (1, 1, -1, 0), (1, 1, 0, -1), (1, -1, 0, 1), (1, -1, -1, 0)] if lod == 0 else [(-1, -1, 0, 0), (-1, 1, 0, 0), (1, 1, 0, 0), (1, -1, 0, 0)]
    def beam(P, T, W):
        rows = []
        for p, t, w in zip(P, T, W): m = unit(np.cross(t, w)); rows.append([p + m * (u * s / 2 + cu * ch) + w * (v * s / 2 + cv * ch) for u, v, cu, cv in sec])
        b.grid(A(rows), cv=True, flip=True); b.ngon(rows[0]); b.ngon(rows[-1], flip=True)
    Y = V(0, 1, 0); a0, a1 = math.radians(48), math.radians(302); an = np.linspace(a0, a1, n); P = [pt(a) for a in an]; T = [vel(a) for a in an]; W = [Y] * n; t = T[-1]; yaw = rot((0, 0, 1), -16); P += [P[-1] + t * .05, P[-1] + t * .05 + (yaw @ t) * 1.05]; T += [t, yaw @ t]; W += [Y, yaw @ Y]; beam(P, T, W)
    a = math.radians(236); d = -vel(a); yw = rot((0, 0, 1), -10); d = yw @ d; p = pt(a); beam([p - d * .55, p + d * 2.65], [d, d], [yw @ Y] * 2)
    o = b.obj("curl", 30); v = A([q.co for q in o.data.vertices]); recentre(o, (-(v[:, 0].min() + v[:, 0].max()) / 2, -(v[:, 1].min() + v[:, 1].max()) / 2, -v[:, 2].min())); return o
def ringtext(b, txt, size, r, z, depth, a_mid=-90., spacing=1.12):
    """raised letters bent round a vertical drum of radius r"""
    k = len(b.P); b.text(txt, size, (0, 0, z), depth, spacing)
    P = b.P[k]; a = math.radians(a_mid) + P[:, 0] / r; q = r - P[:, 1]; b.P[k] = np.stack([q * np.cos(a), q * np.sin(a), P[:, 2]], 1)
def sundial(lod):
    """what is left of the Class of 1885 sundial, measured from the video: a broad round step, a drum with twelve bronze reliefs and a flat top with hour arcs; front (-Y) faces Butler"""
    b = Build(); s = (72, 36, 18)[lod]; top = mat("GRANITE", (236, 214, 208)); side = mat("PINKGRANITE", (176, 132, 122)); R, z0, z1 = 1.28, .30, .66
    b.mat(side); b.lathe([(1.99, -1.4), (1.99, .245), (1.98, .268)], s); b.lathe([(R + .012, z0), (R, z0 + .02), (R, z1 - .03), (R - .008, z1 - .012)], s)
    b.mat(top); b.lathe([(1.98, .268), (1.955, .284), (1.90, .29), (R, z0)], s); b.lathe([(R - .008, z1 - .012), (R - .03, z1), (1.0, z1), (.56, z1)], s)
    b.mat(mat("PINKGRANITE", (255, 226, 214))); b.lathe([(.555, z1 - .004), (.30, z1 + .002), (0, z1 + .002)], s)
    if lod == 2: return b.obj("sundial", 32)
    def sector(r0, r1, a0, a1, z, n):
        a = np.radians(np.linspace(a0, a1, n)); t = np.linspace(0, 1, n); w = np.minimum(1, np.minimum(t, 1 - t) * 14 + .55)[:, None]; mid = (r0 + r1) / 2; h = (r1 - r0) / 2 * w
        o = np.stack([np.cos(a), np.sin(a), a * 0], 1); b.grid(A([o * (mid - h) + V(0, 0, z), o * (mid + h) + V(0, 0, z)]))
    n = (24, 10)[lod]; g = mat("VERDIGRIS"); b.mat(mat("SLATE", (150, 156, 150))); sector(.74, 1.09, -20, 62, z1 + .003, n); sector(.74, 1.09, 170, 246, z1 + .003, n)
    b.mat(g); sector(.735, .75, -20, 62, z1 + .005, n); sector(.735, .75, 170, 246, z1 + .005, n)
    for a in (-90 + 14,): sector(.80, 1.08, a - 13, a + 13, z1 + .007, 7)                          # bronze plate
    for k in range(16): a = 2 * PI * k / 16; b.mat(mat("IRON")); sector(.10, .552, math.degrees(a) - .35, math.degrees(a) + .35, z1 + .0035, 2) if lod == 0 else None
    b.mat(g)
    for k in range(24):                                                                                # reliefs: a small shield with a raised figure
        a = 2 * PI * (k + .5) / 24; b.at(np.array([[-math.sin(a), math.cos(a) * -1, 0], [math.cos(a), math.sin(a) * -1, 0], [0, 0, 1.]]), (R * math.cos(a), R * math.sin(a), z0 + .19)); q = (14, 8)[lod]
        th = np.linspace(0, 2 * PI, q + 1); rr = .078 * (1 + .14 * np.cos(3 * th + k)); b.grid(A([[(r * f * math.cos(t), -d, r * f * 1.12 * math.sin(t)) for t, r in zip(th, rr)] for f, d in ((1, -.002), (.94, .014), (.6, .017), (.01, .02))]), flip=True)
        if lod == 0: b.ball((0, -.018, .034), (.026, .018, .030), 8, 5); b.ball((0, -.016, -.022), (.040, .016, .040), 8, 5); [b.ball((x, -.016, .004), (.022, .012, .013), 6, 4) for x in (-.05, .05)]
    b.at(); return b.obj("sundial", 32)
def fountain(lod):
    """Low Plaza fountain, dry as in winter: sandstone basin 4.8 m across, red granite drum and wide bowl with a ball on top (sizes from the aerial and seconds 204 and 208)"""
    b = Build(); tan = mat("LIMESTONE", (226, 186, 140)); red = mat("PINKGRANITE", (226, 150, 122)); s = (96, 48, 20)[lod]; b.mat(tan)
    b.lathe([(2.36, 0), (2.36, .10), (2.31, .13), (2.24, .18), (2.215, .30), (2.24, .40), (2.33, .48), (2.40, .54), (2.42, .61), (2.40, .68), (2.33, .725), (2.22, .74), (2.08, .725), (2.00, .69), (1.965, .63), (1.95, .50), (1.86, .34), (1.66, .24), (.60, .20)] if lod < 2 else [(2.36, 0), (2.24, .18), (2.24, .40), (2.42, .60), (2.33, .73), (2.05, .72), (1.92, .4), (.6, .2)], s)
    b.mat(red); b.box((-.56, -.56, .18), (.56, .56, .34), skip="b") if lod < 2 else None
    b.lathe([(.52, .30), (.52, .40), (.50, .44), (.455, .47), (.45, .96), (.47, 1.00), (.50, 1.03), (.50, 1.10), (.45, 1.13), (.36, 1.17), (.33, 1.22), (.325, 1.60), (.35, 1.70), (.42, 1.78), (.50, 1.82), (.50, 1.86), (.70, 1.90), (1.05, 1.965), (1.34, 2.05), (1.47, 2.11), (1.50, 2.16), (1.50, 2.21), (1.46, 2.245), (1.38, 2.25), (1.30, 2.22), (1.05, 2.14), (.60, 2.08), (.30, 2.07)] if lod < 2 else [(.52, .30), (.45, .5), (.45, 1.0), (.33, 1.2), (.33, 1.65), (.50, 1.84), (1.34, 2.05), (1.50, 2.17), (1.42, 2.25), (.3, 2.07)], s)
    b.lathe([(.27, 2.05), (.27, 2.36), (.29, 2.38), (.29, 2.42), (.25, 2.44), (.25, 2.46), (.30, 2.50), (.335, 2.57), (.34, 2.65), (.31, 2.74), (.24, 2.80), (.14, 2.83), (.12, 2.84), (.12, 2.87), (.0, 2.88)] if lod < 2 else [(.27, 2.05), (.27, 2.44), (.34, 2.6), (.24, 2.8), (0, 2.88)], s // 3)
    return b.obj("fountain", 38)

def lods(f, *a): return [f(i, *a) for i in range(3)]
M = {"candelabra": (lambda: lods(candelabra), (22, 70, 1e9)), "urn_garland": (lambda: lods(urn), (16, 50, 1e9)),
     "antefix": (lambda: lods(antefix, "LIMESTONE"), (22, 60, 1e9)), "antefix_copper": (lambda: lods(antefix, "COPPER"), (22, 60, 1e9)), "modillion": (lambda: lods(modillion), (18, 50, 1e9)),
     "baluster": (lambda: lods(baluster), (18, 50, 1e9)), "console": (lambda: lods(console), (18, 55, 1e9)), "keystone": (lambda: lods(keystone), (18, 55, 1e9)), "wreath": (lambda: lods(wreath), (18, 55, 1e9)),
     "cartouche": (lambda: cartouche([4000, 1100, 260]), (18, 55, 1e9)), "lionmask": (lambda: lionmask([1500, 450, 120]), (14, 40, 1e9)),
     "curl": (lambda: lods(curl), (40, 120, 1e9)), "sundial": (lambda: lods(sundial), (22, 70, 1e9)), "fountain": (lambda: lods(fountain), (30, 90, 1e9))}
WALL = ("antefix", "antefix_copper", "modillion", "console", "keystone", "wreath", "cartouche", "lionmask")          # origin: bottom centre of the bounding box, back plane at +depth/2
def recentre(o, d):
    import mathutils; o.data.transform(mathutils.Matrix.Translation(d))
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M.items():
        if want and name not in want: continue
        reset(); L = [l if isinstance(l, list) else [l] for l in f()]
        if name in WALL: P = A([v.co for o in L[0] for v in o.data.vertices]); lo, hi = P.min(0), P.max(0); [recentre(o, (-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])) for l in L for o in l]; print(name, "size", np.round(hi - lo, 3))
        if name == "wreath": import mathutils; [o.data.transform(mathutils.Matrix.Diagonal((.907, 1.12, .907, 1))) for l in L for o in l]                # .95 m across, .12 deep
        ship(name, L, dist=dist, ao=.6 if name in ("candelabra", "urn_garland", "curl", "fountain", "sundial") else .3, ground=name in ("candelabra", "urn_garland", "curl", "fountain", "sundial", "baluster"))
        if shot:
            for i in range(3):
                for j, l in enumerate(L):
                    for o in l: o.hide_render = j != i
                if i == 0 or "lods" in shot: preview(f"{shot}/{name}_{i}.png", L[i], res=(640, 640), samples=20)
