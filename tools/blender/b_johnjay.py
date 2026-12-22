"""Ironwork and carving of John Jay Hall's campus entrance, after the footage at 1528 to 1548 seconds and a 1964 press photograph
(Library of Congress 00652487) that shows the lanterns, tracery, scrolled keystones and pilaster caps close by.
   blender -b --python tools/blender/b_johnjay.py -- assets/models [names] [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
IRON = (74, 68, 64); UP = V(0, 0, 1); STONE = (222, 226, 226)
def flat(b, p, q, w, y=0., t=.02, solid=True):
    """bar of width w from p to q in the wall plane (x,z), front face at y - t"""
    p, q = A(p, float), A(q, float); d = unit(q - p); n = V(-d[1], d[0]) * w / 2; c = [p - n, q - n, q + n, p + n]; f = [(x, y - t, z) for x, z in c]; b.ngon(f)
    if solid: g = [(x, y, z) for x, z in c]; b.grid(np.stack([A(g), A(f)], 1), cu=True)
def arcbar(b, r0, r1, z, n, y=0., t=.02, solid=True, a0=0., a1=PI):
    an = np.linspace(a0, a1, n + 1); P = lambda r, yy: np.stack([r * np.cos(an), np.full(n + 1, yy), z + r * np.sin(an)], 1); rows = [P(r0, y), P(r0, y - t), P(r1, y - t), P(r1, y)] if solid else [P(r0, y - t), P(r1, y - t)]; b.grid(np.stack(rows, 1), flip=True)
def vine(b, path, w, lod):
    """running scroll between two edge bars along a plane path of (x,z) points"""
    P = np.asarray(path, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda t: V(np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])); L = s[-1]; n = max(1, round(L / (w * .92)))
    for k in range(n):
        t = (k + .5) * L / n; c = at(t); d = unit(at(min(L, t + .02)) - at(max(0, t - .02))); m = V(-d[1], d[0]); g = 1 if k % 2 else -1; h = w * .40
        if lod == 0:
            sp = []
            for u in np.linspace(0, 1, 9): a = -.6 + u * 2 * PI * 1.15; r = h * (1 - .74 * u); q = c + d * r * math.cos(a) + m * g * r * math.sin(a); sp.append((q[0], -.012, q[1]))
            b.tube(sp, np.linspace(.011, .008, 9), 3, caps=False)
            for a, l in ((2.4, .52), (3.9, .5), (5.4, .5)): e = d * math.cos(a) + m * g * math.sin(a); o = c + e * h * .82; q = V(-e[1], e[0]) * w * .10; b.ngon([(o[0], -.016, o[1]), (o[0] + e[0] * w * .14 + q[0], -.03, o[1] + e[1] * w * .14 + q[1]), (o[0] + e[0] * w * .30, -.014, o[1] + e[1] * w * .30), (o[0] + e[0] * w * .14 - q[0], -.03, o[1] + e[1] * w * .14 - q[1])])
        else:
            q = [c + d * h * .9, c + m * h * .9, c - d * h * .9, c - m * h * .9]; q = q if np.cross(q[1] - q[0], q[2] - q[1]) > 0 else q[::-1]; b.ngon([(x, -.012, z) for x, z in q])
def tracery(hw, zs, zb, lod, lintel=True, hub=True):
    """grille of a round-headed opening: hw half width, springing at zs, foot at zb, all relative to the springing at 0"""
    b = Build(); b.mat(mat("IRON", IRON)); S = (32, 16, 9)[lod]; so = lod < 2; bw = .17 if hw > 1 else .13; ri = hw - bw
    if lod < 2:
        an = np.linspace(0, PI, 25); vine(b, [((hw - bw / 2) * math.cos(a), (hw - bw / 2) * math.sin(a)) for a in an], bw, lod); arcbar(b, ri - .018, ri + .018, 0, S, solid=so); arcbar(b, hw - .025, hw + .01, 0, S, solid=so)
    else: arcbar(b, ri + .02, hw, 0, S, solid=False)
    for f in (.52,): arcbar(b, ri * f - .011, ri * f + .011, 0, S, t=.018, solid=lod == 0)
    n = 7 if hw > 1 else 6
    for k in range(1, n): a = PI * k / n; c = V(math.cos(a), math.sin(a)); flat(b, c * .10 * hw, c * ri, .016 if lod < 2 else .024, solid=lod == 0)
    if lod == 0:                                                     # shell of small scrolls at the hub
        for k in range(9): a = PI * (k + .5) / 9; c = V(math.cos(a), math.sin(a)); r = .24 * hw; t = [c * r * u for u in (.2, .6, .9, 1.02)]; e = V(-c[1], c[0]) * .035; p = [t[0], t[1], t[2] + e, t[3] + e * .2, t[2] - e * .7]; b.tube([(q[0], -.03, q[1]) for q in p], .009, 3, caps=False)
    else: arcbar(b, 0, .15 * hw, 0, 6, t=.03, solid=False)
    h = .27 if hw > 1 else .23; flat(b, (-hw, .01), (hw, .01), .035, t=.03, solid=so)
    if zb < -.05:
        if lod < 2: vine(b, [(-hw + .02, -h / 2), (hw - .02, -h / 2)], h, lod); flat(b, (-hw, -h), (hw, -h), .03, solid=so)
        else: flat(b, (-hw, -h / 2), (hw, -h / 2), h * .8, solid=False)
        if zb < -h - .1:
            for s in (-1, 1):
                if lod < 2: vine(b, [(s * (hw - bw / 2), -h), (s * (hw - bw / 2), zb)], bw, lod); flat(b, (s * ri, zb), (s * ri, -h), .03, solid=so)
                else: flat(b, (s * (hw - bw / 2), zb), (s * (hw - bw / 2), -h), bw * .8, solid=False)
            n = max(3, round(2 * ri / .36))
            for k in range(1, n): x = -ri + 2 * ri * k / n; flat(b, (x, zb), (x, -h), .016 if lod < 2 else .022, solid=lod == 0)
    if hw > 1 and lintel and lod < 2:                                # swan-neck pediment with a finial on the door head
        for s in (-1, 1):
            p = [(s * x, -.04, zb + z) for x, z in ((1.02, .02), (.80, .07), (.58, .16), (.40, .27), (.27, .32), (.18, .28), (.17, .20), (.23, .17), (.27, .21))]; b.tube(p, np.linspace(.022, .03, 9), (6, 4)[lod]); b.ngon([(q[0], -.03, q[2]) for q in (p[:6] + [(s * .18, 0, zb)])][:: s]); 
        b.lathe([(.05, 0), (.05, .06), (.025, .09), (.045, .16), (.02, .24), (.05, .30), (.03, .36), (0, .44)], (8, 5)[lod], (0, -.05, zb))
    return b.obj("tr", 30)
def lantern(lod):
    """octagonal lantern on a stem over an iron bracket, with eight long thorn leaves as its crown; origin on the wall at the foot of the glass"""
    b = Build(); g = mat("IRON", (84, 84, 86)); b.mat(g); c = V(0, -.46, 0); o = lambda *q: tuple(c + V(*q)); S = 8
    pr = [(.02, -.50), (.075, -.24)] # bracket: a deep tapering block with a moulded top
    x = .11; y1 = -.62; top = -.36; b.grid(A([[(sx * x, .02, z0), (sx * x, y1, z1)] for sx, z0, z1 in ((-1, top - .30, top - .13), (1, top - .30, top - .13), (1, top, top), (-1, top, top))], float), cu=True, flip=False); b.ngon([(-x, y1, top - .13), (x, y1, top - .13), (x, y1, top), (-x, y1, top)]); b.box((-x - .025, y1 - .03, top - .045), (x + .025, .02, top + .01), "b")
    b.lathe([(.075, top), (.075, top + .03), (.035, top + .06), (.03, top + .10), (.055, top + .13), (.05, top + .15), (.085, top + .20), (.13, top + .27), (.145, top + .31), (.17, top + .33), (.17, top + .36)] if lod < 2 else [(.07, top), (.035, top + .09), (.17, top + .33), (.17, top + .36)], (16, 8, 8)[lod], tuple(c))
    rot8 = lambda k, r, z: o(r * math.cos((k + .5) * PI / 4), r * math.sin((k + .5) * PI / 4), z)
    r0, r1, H = .165, .245, .62; b.mat(mat("LAMPGLOW")); b.grid(A([[rot8(k, r0 - .018, .0), rot8(k, r1 - .018, H)] for k in range(8)]), cu=True); b.mat(g)
    for k in range(8): b.tube([rot8(k, r0, -.01), rot8(k, r1, H)], .016, (6, 4, 3)[lod], caps=False)
    ring8 = lambda prof: b.grid(A([[rot8(k, r, z) for r, z in prof] for k in range(8)]), cu=True); ring8([(r0 - .03, -.035), (r0 + .03, -.03), (r0 + .035, .0), (r0 + .015, .025), (r0 - .03, .025)]); ring8([(r1 - .03, H - .03), (r1 + .02, H - .025), (r1 + .05, H + .01), (r1 + .055, H + .05), (r1 + .02, H + .065), (r1 - .05, H + .07)])
    b.lathe([(r1 - .04, H + .06), (.19, H + .12), (.17, H + .20), (.12, H + .27), (.05, H + .31), (.03, H + .36), (.045, H + .39), (.0, H + .44)] if lod < 2 else [(r1 - .04, H + .06), (.16, H + .20), (0, H + .40)], (16, 8, 6)[lod], tuple(c))
    for k in range(8):                                              # thorn leaves: stand up from the rim, lean out and curl at the tip
        a = (k + .5) * PI / 4; d = V(math.cos(a), math.sin(a), 0); s = V(-d[1], d[0], 0); n = (7, 4, 2)[lod]; rows = []
        for u in np.linspace(0, 1, n + 1): r = r1 + .01 + .05 * u + .07 * u ** 4; z = H + .06 + .44 * u; w = .036 * (1 - u) ** .8 + .003; p = c + d * r + UP * z; rows.append([p - s * w, p + d * .014, p + s * w, p - d * .010])
        b.grid(A(rows), cv=True, flip=False)
        if lod == 0: b.ball(o(d[0] * (r1 + .035), d[1] * (r1 + .035), H + .10), .028, 6, 3)
    b.tube([(0, .02, H + .03), (0, -.46 + r1, H + .03)], .012, 4, caps=False); return b.obj("lant", 38)
def keystone(lod, h0):
    """scrolled console: origin at the wall in the middle of its foot, 1 high and 2 h0 wide; the volute at the head stands out"""
    b = Build(); b.mat(mat("LIMESTONE", STONE)); n = (18, 8, 4)[lod]; t = np.linspace(0, 1, n + 1); z = t; y = .08 + .035 * np.sin(t * PI * 2.1 + .3) + .15 * smooth((t - .45) / .55); hw = h0 + .06 * t
    m = (9, 5, 2)[lod]; us = np.linspace(-1, 1, m + 1 - (m % 2)); rows = []
    for yy, zz, h in zip(y, z, hw): rows.append([(u * h, -yy - (.018 * abs(math.cos(u * PI * 1.5)) if lod == 0 else 0), zz) for u in us])
    b.grid(A(rows).transpose(1, 0, 2)); [b.grid(np.stack([A([(s * h, .02, zz) for zz, h in zip(z, hw)]), A([(s * h, -yy, zz) for yy, zz, h in zip(y, z, hw)])], 1), flip=s < 0) for s in (1, -1)]
    S = (14, 8, 5)[lod]
    for zc, r, yc, h in ((.09, .085, -.12, h0 + .025), (.94, .07, -.195, h0 + .085)):
        ring = [(math.cos(a), math.sin(a)) for a in np.linspace(0, 2 * PI, S, endpoint=False)]; L = A([(-h, yc + r * p, zc + r * q) for p, q in ring]); R = A([(h, yc + r * p, zc + r * q) for p, q in ring]); b.grid(np.stack([L, R], 1), cu=True, flip=True); b.ngon(L[::-1] if False else L, flip=False); b.ngon(R, flip=True)
    b.box((-h0 - .1, -.29, 1.0), (h0 + .1, .02, 1.06), "b"); return b.obj("key", 40)
def cap(lod):
    """pilaster cap .6 wide: moulding over a band of eight tongues over three small rosettes; origin at the wall, on the underside of the architrave"""
    b = Build(); b.mat(mat("LIMESTONE", STONE)); hw = .30; f = -.12
    for z0, z1, p in ((-.045, 0, .09), (-.075, -.045, .06), (-.30, -.285, .02)): b.box((-hw - p, f - p, z0), (hw + p, .02, z1), "b")
    b.box((-hw, f, -.30), (hw, .02, -.07), "btd")
    if lod == 0:
        for k in range(9): x = -hw + (k + .5) * 2 * hw / 9; b.lathe([(.0, -.19), (.026, -.17), (.030, -.13), (.030, -.07)], 8, (x, f, 0), PI, 2 * PI)
        for x in (-.18, 0, .18): b.ball((x, f, -.235), (.03, .018, .03), 8, 5)
    return b.obj("cap", 35)
def crest(lod):
    """low carved cresting on the middle of the parapet: an oval shield between two scrolls that run out along the rail"""
    b = Build(); b.mat(mat("LIMESTONE", (255, 255, 255))); half = [(.0, .40), (.10, .39), (.17, .33), (.21, .24), (.27, .22), (.35, .26), (.43, .22), (.47, .14), (.58, .10), (.68, .04), (.70, -.02)]
    if lod: half = half[::2]
    b.extrude([(x, z) for x, z in half[::-1]] + [(-x, z) for x, z in half[1:]], -.09, .09, .025 if lod == 0 else 0)
    if lod < 2:
        S = (10, 5)[lod]; b.ball((0, -.09, .19), (.115, .055, .165), S, S // 2)
        for s in (-1, 1): b.tube([(s * (.35 + r * math.cos(a)), -.10, .14 + r * math.sin(a)) for a, r in zip(np.linspace(-.6, 7.2, (14, 7)[lod]), np.linspace(.105, .02, (14, 7)[lod]))], .020, (5, 3)[lod]); b.tube([(s * .44, -.10, .10), (s * .56, -.10, .07), (s * .67, -.09, .01)], (.022, .02, .01), (5, 3)[lod])
    return b.obj("crest", 40)
def drop(lod):
    """carved pendant under the sill of the middle window on the 114th Street wings: a scrolled bracket ending in a tassel; origin at the wall under the sill"""
    b = Build(); b.mat(mat("LIMESTONE", STONE)); S = (10, 6)[lod]; b.box((-.20, -.13, -.05), (.20, .02, 0), "b"); b.lathe([(.0, -.52), (.022, -.49), (.034, -.45), (.020, -.41), (.055, -.36), (.075, -.29), (.13, -.18), (.165, -.10), (.17, -.05)], S, (0, .02, 0), PI, 2 * PI)
    if lod == 0:
        for s in (-1, 1): b.tube([(s * (.14 + r * math.cos(a)), -.08, -.12 + r * math.sin(a)) for a, r in zip(np.linspace(1.2, 7.4, 10), np.linspace(.06, .012, 10))], .013, 4)
        for x in (-.05, 0, .05): b.tube([(x * 1.8, -.12 + abs(x), -.12), (x, -.07, -.30), (x * .3, -.03, -.42)], .012, 4, caps=False)
    return b.obj("drop", 40)
def letters(txt, cap_h, maxw, sp=1.12, depth=.014):
    f = bpy.data.fonts.load(os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), check_existing=True); c = bpy.data.curves.new("t", "FONT"); c.font = f; c.body = txt; c.size = cap_h / .70; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = sp; c.extrude = depth / 2; c.resolution_u = 3
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = A([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); k = min(1, maxw / (hi - lo)[0]); P -= (lo + hi) / 2
    b = Build(); b.mat(mat("LIMESTONE", (146, 146, 142))); v = b.verts(np.stack([P[:, 0] * k, -depth / 2 - P[:, 2], P[:, 1] * k], 1))
    for p in me.polygons:
        if p.normal.z > -.5: b.face(*[v + i for i in p.vertices])
    bpy.data.objects.remove(o); return b.obj("t", 30)
def ship(name, objs, dist, **kw): export(name, objs, lods=[[o] for o in objs], dist=dist, collide=False, **kw)
P = {"txt_john_jay": lambda: ship("txt_john_jay", [letters("JOHN JAY", .125, .86)], (160,), shadow=False, ao=0, ground=False),
     "jj_lantern": lambda: ship("jj_lantern", [lantern(l) for l in range(3)], (18, 60, 900), ao=.25, ground=False),
     "jj_tracery3": lambda: ship("jj_tracery3", [tracery(1.325, 0, -.95, l) for l in range(3)], (24, 60, 700), ao=0, ground=False, shadow=False),
     "jj_tracery2": lambda: ship("jj_tracery2", [tracery(.95, 0, -.92, l) for l in range(3)], (24, 60, 700), ao=0, ground=False, shadow=False),
     "jj_tracery0": lambda: ship("jj_tracery0", [tracery(.95, 0, -.24, l) for l in range(3)], (24, 60, 700), ao=0, ground=False, shadow=False),
     "jj_key3": lambda: ship("jj_key3", [keystone(l, .36) for l in range(3)], (22, 70, 600), ao=.25, ground=False),
     "jj_key2": lambda: ship("jj_key2", [keystone(l, .18) for l in range(3)], (22, 70, 600), ao=.25, ground=False),
     "jj_crest": lambda: ship("jj_crest", [crest(l) for l in range(3)], (30, 80, 600), ao=.2, ground=False),
     "jj_drop": lambda: ship("jj_drop", [drop(l) for l in range(2)], (40, 500), ao=.15, ground=False),
     "jj_cap": lambda: ship("jj_cap", [cap(l) for l in range(2)], (45, 600), ao=.04, ground=False)}
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; shot = a[a.index("--shot") + 1] if "--shot" in a else None; want = [q for q in a[1:] if not q.startswith("--") and q != shot]
    for n, f in P.items():
        if want and n not in want: continue
        reset(); f()
        if shot:
            o = [q for q in bpy.context.scene.objects if q.type == "MESH"]
            for q in o[1:]: q.location.x = 1e3; q.hide_render = True
            preview(f"{shot}/{n}.png", [o[0]], res=(620, 560), samples=10)
