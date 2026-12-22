"""Wrought-iron lanterns, the stone clock face over the gateway and the door names of Hartley and Wallach Halls:
   blender -b --python tools/blender/b_hartley.py -- assets/models [--shot DIR]
Measured in the walking footage at 1402, 1448, 1504, 1524 and 1526 s."""
import os, sys, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, mexport as mx
from mathutils import Vector as Vec
PI = math.pi; FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
class B:
    """plain polygon collector: every surface is a grid of points; smooth shading is set per grid"""
    def __init__(s): s.v = []; s.f = []; s.m = []; s.sm = []; s.mats = []; s.cur = 0
    def mat(s, *a):
        m = mx.mat(*a)
        if m not in s.mats: s.mats.append(m)
        s.cur = s.mats.index(m)
    def grid(s, P, cu=False, cv=False, smooth=True, flip=False):
        n, k = len(P), len(P[0]); b = len(s.v); s.v += [tuple(q) for r in P for q in r]
        for i in range(n if cu else n - 1):
            for j in range(k if cv else k - 1):
                q = [b + i * k + j, b + ((i + 1) % n) * k + j, b + ((i + 1) % n) * k + (j + 1) % k, b + i * k + (j + 1) % k]; s.f.append(q[::-1] if flip else q); s.m.append(s.cur); s.sm.append(smooth)
    def poly(s, P): b = len(s.v); s.v += [tuple(q) for q in P]; s.f.append(list(range(b, b + len(P)))); s.m.append(s.cur); s.sm.append(False)
    def lathe(s, pr, seg, c=(0, 0, 0), smooth=True, ph=0.): s.grid([[(c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z) for r, z in pr] for a in [2 * PI * (i + ph) / seg for i in range(seg)]], cu=True, smooth=smooth)
    def tube(s, path, rad, seg=6):
        p = [Vec(q) for q in path]; rad = [rad] * len(p) if np.isscalar(rad) else rad; R = []; up = Vec((.31, .17, .93))
        for i, q in enumerate(p):
            t = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized(); u = t.cross(up).normalized(); w = t.cross(u); R.append([q + (u * math.cos(2 * PI * k / seg) + w * math.sin(2 * PI * k / seg)) * rad[i] for k in range(seg)])
        s.grid(R, cv=True); s.poly(R[0]); s.poly(R[-1][::-1])
    def box(s, a, b):
        x0, y0, z0 = a; x1, y1, z1 = b
        for q in (((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), ((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), ((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), ((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), ((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0))): s.poly(q)
    def slab(s, out, y0, y1):
        """outline (x, z) counter-clockwise seen from the front, extruded from y0 (front) to y1"""
        s.poly([(x, y0, z) for x, z in out]); s.poly([(x, y1, z) for x, z in out[::-1]]); s.grid([[(x, y0, z), (x, y1, z)] for x, z in out], cu=True, smooth=False)
    def obj(s, name, sharp=40):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.sm); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.0004); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT"); o.select_set(False)
        if hasattr(me, "use_auto_smooth"): me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(sharp)
        else:
            for e in me.edges: pass
            bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sharp)); o.select_set(False)
        return o
def oct_ring(r, z, c, n=8, ph=.5): return [(c[0] + r * math.cos(2 * PI * (i + ph) / n), c[1] + r * math.sin(2 * PI * (i + ph) / n), z) for i in range(n)]
AY = -.50                                                                                      # lantern axis in front of the wall
def lantern(l):
    b = B(); c = (0, AY, 0); IR = ("IRON", (92, 90, 90)); b.mat(*IR); s = (8, 8, 8)[l]
    # bracket: heavy wedge, deep at the wall, curling up under the lantern
    out = [(0, .02), (0, -.37), (-.05, -.39), (-.10, -.37), (-.14, -.32), (-.30, -.24), (-.50, -.17), (-.62, -.17), (-.70, -.13), (-.72, -.06), (-.68, 0), (-.60, .02)]; out = [(y * .79, z) for y, z in out]
    for w, g in ((.065, 1.), (.085, .72)):
        cy = sum(q[0] for q in out) / len(out); cz = sum(q[1] for q in out) / len(out); P = [(cy + (y - cy) * g, cz + (z - cz) * g) for y, z in out]; b.poly([(-w, y, z) for y, z in P]); b.poly([(w, y, z) for y, z in P[::-1]]); b.grid([[(-w, y, z), (w, y, z)] for y, z in P], cu=True, smooth=False)
    b.box((-.13, -.035, -.42), (.13, 0, .06)); b.box((-.10, -.57, 0), (.10, -.02, .035))
    n0 = len(b.v)
    # stem: knop, open cage of eight little bars, collar with a leaf edge
    b.lathe([(0, .03), (.085, .03), (.095, .06), (.05, .09), (.045, .13), (.075, .16), (.075, .185), (.04, .21), (.03, .40)], (14, 8, 6)[l], c)
    if l < 2:
        for i in range(8): a = 2 * PI * (i + .5) / 8; b.tube([(c[0] + r * math.cos(a), c[1] + r * math.sin(a), z) for r, z in ((.07, .18), (.115, .22), (.125, .28), (.115, .35), (.15, .42))], .010, (5, 3)[l])
    else: b.lathe([(.07, .18), (.12, .24), (.12, .35), (.15, .42)], 8, c)
    b.lathe([(.05, .40), (.15, .41), (.19, .45), (.235, .47), (.245, .50), (.235, .53), (.215, .55), (.225, .60), (.205, .62), (.05, .62)], 8, c, smooth=False, ph=.5)
    if l == 0:
        for i in range(16): a = 2 * PI * i / 16; b.lathe([(0, -.045), (.022, -.03), (.022, 0), (0, .012)], 5, (c[0] + .222 * math.cos(a), c[1] + .222 * math.sin(a), .465))
    # glazing: eight tapering panes with stout ribs and a thin middle bar
    b.mat("LAMPGLOW"); g0 = oct_ring(.190, .62, c); g1 = oct_ring(.262, 1.19, c); b.grid([[p, q] for p, q in zip(g0, g1)], cu=True, smooth=False); b.mat(*IR)
    for i in range(8):
        p, q = Vec(g0[i]), Vec(g1[i]); b.tube([p, q], .0165, (5, 4, 3)[l]); 
        if l == 0: n = (i + 1) % 8; b.tube([(p + Vec(g0[n])) / 2 + Vec((0, 0, 0)), (q + Vec(g1[n])) / 2], .006, 4)
    # crown: moulded cap with a scalloped lip
    b.lathe([(.20, 1.17), (.275, 1.18), (.285, 1.21), (.325, 1.235), (.345, 1.27), (.345, 1.31), (.315, 1.335), (.30, 1.36), (.31, 1.40), (.285, 1.42), (.15, 1.47), (.05, 1.50), (0, 1.51)], (16, 8, 8)[l], c, smooth=l == 0, ph=.5)
    if l < 2:
        for i in range((24, 12)[l]): a = 2 * PI * i / (24, 12)[l]; x, y = c[0] + .335 * math.cos(a), c[1] + .335 * math.sin(a); b.lathe([(0, -.05), (.03, -.028), (.034, .01), (.018, .045), (0, .055)], (6, 4)[l], (x, y, 1.285))
    # spikes: eight long flame-like points, alternately taller, bending out at the tip, and one in the middle
    for i in range(8):
        a = 2 * PI * (i + .5) / 8; h = (.40, .56)[i % 2]; d = Vec((math.cos(a), math.sin(a), 0)); P = []; R = []
        for k in range((9, 6, 3)[l]): t = k / ((9, 6, 3)[l] - 1); P.append(Vec((c[0], c[1], 1.39)) + d * (.285 + .035 * math.sin(t * PI) - .05 * math.sin(t * PI * .5) + .085 * max(0, t - .72) / .28) + Vec((0, 0, h * t))); R.append(.019 * (1 - t) ** .75 + .0035)
        b.tube(P, R, (6, 4, 3)[l])
        if l == 0:                                                                             # small curled leaves at the root of each spike
            for e in (-1, 1): sd = Vec((-d.y, d.x, 0)) * e; b.tube([Vec((c[0], c[1], 1.39)) + d * .285 + sd * x + Vec((0, 0, z)) for x, z in ((0, 0), (.02, .06), (.055, .10), (.075, .085), (.066, .062))], [.012, .011, .009, .007, .004], 5)
    b.tube([(c[0], c[1], 1.48), (c[0], c[1], 1.70), (c[0], c[1], 1.86), (c[0], c[1], 2.08)], [.03, .018, .014, .003], (8, 5, 3)[l])
    # heights and girth as measured at 1524 and 1528 s (glass .51 high, crown .55 across)
    kz = [(0, 0), (.40, .17), (.62, .44), (1.19, .95), (1.31, 1.07), (1.51, 1.17), (1.95, 1.50), (2.08, 1.62)]
    def fz(z):
        for (a, p), (q, r) in zip(kz, kz[1:]):
            if z <= q: return p + (z - a) / (q - a) * (r - p)
        return kz[-1][1]
    b.v[:] = [(x, y, z * .86) if i < n0 else (c[0] + (x - c[0]) * .80, c[1] + (y - c[1]) * .80, fz(z)) for i, (x, y, z) in enumerate(b.v)]
    return b.obj(f"lantern{l}")
def text(s, cap, depth, m, xf):
    f = bpy.data.fonts.get("Cinzel-SemiBold") or bpy.data.fonts.load(FONT, check_existing=True); c = bpy.data.curves.new("t", "FONT"); c.font = f; c.body = s; c.size = cap / .70; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = 1.12; c.extrude = depth; c.resolution_u = 2; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new("txt", me); bpy.context.collection.objects.link(q); zs = [v.co.y for v in me.vertices]; xs = [v.co.x for v in me.vertices]; zc = (min(zs) + max(zs)) / 2; xc = (min(xs) + max(xs)) / 2
    for v in me.vertices: x, y, z = v.co; v.co = xf(x - xc, y - zc, z)
    me.materials.clear(); me.materials.append(m); return q
def dial(l):
    b = B(); st = ("LIMESTONE", (222, 214, 202)); b.mat("LIMESTONE", (244, 242, 236)); R = .73; cz = 1.03; n = (48, 24, 14)[l]; circ = lambda r, k=n: [(r * math.cos(2 * PI * i / k), cz + r * math.sin(2 * PI * i / k)) for i in range(k)]
    # drum with a rolled rim, sunk ring for the hours, raised middle
    pr = [(0, -.225), (.30, -.225), (.33, -.215), (.345, -.195), (.40, -.195), (.60, -.195), (.615, -.20), (.63, -.235), (.665, -.255), (.705, -.25), (R, -.22), (R, .16), (.62, .20), (0, .20)]
    b.grid([[(r * math.cos(2 * PI * i / n), y, cz + r * math.sin(2 * PI * i / n)) for r, y in pr] for i in range(n)], cu=True)
    # plinth and shoulders: a scroll sweeps down from the dial to a little block at each end
    b.mat(*st); b.slab([(-.66, 0), (.66, 0), (.62, .55), (-.62, .55)], -.20, .20); half = [(.55, 0), (1.45, 0), (1.45, .30), (1.40, .36), (1.33, .36), (1.29, .30), (1.29, .22), (1.18, .21), (1.05, .25), (.95, .34), (.88, .46), (.80, .55), (.70, .60), (.60, .60)]
    b.slab(half, -.15, .17); b.slab([(-x, z) for x, z in half[::-1]], -.15, .17); b.box((-1.50, -.24, 0), (1.50, .22, .07))
    if l < 2:
        for e in (-1, 1):                                                                      # volute on the face of each shoulder
            P = [];
            for k in range((26, 12)[l]): t = k / ((26, 12)[l] - 1); a = t * 2 * PI * 1.35; r = .135 * (1 - t) ** .8 + .018; P.append((e * (.86 + r * math.cos(a)), -.155, .30 + r * math.sin(a)))
            b.tube(P, .022, (6, 4)[l]); b.lathe([(0, 0), (.035, .0), (.03, .02), (0, .03)], 8, (e * .86, -.16, .30))
    o = [b.obj(f"dial{l}")]
    if l < 2:
        dk = mx.mat("COPPERDARK", (120, 150, 142))
        for i, s in enumerate(["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]): a = PI / 2 - i * PI / 6; o.append(text(s, .185, .016, dk, lambda x, y, z, a=a: (x * .74 + .490 * math.cos(a), -.195 - max(0, z) * 1.2, y + cz + .490 * math.sin(a))))
        g = B(); g.mat("BRONZE", (120, 130, 116)); g.tube([(0, -.22, cz), (.02, -.34, cz + .03), (.30, -.24, cz + .30)], .009, 5); g.lathe([(0, 0), (.05, 0), (.04, .03), (0, .04)], 10, (0, -.0, 0)); q = g.obj(f"gn{l}")
        o.append(q)
    return o
if __name__ == "__main__":
    shot = sys.argv[sys.argv.index("--shot") + 1] if "--shot" in sys.argv else None; only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None; want = lambda n: not only or n in only
    if want("ha_lantern"):
        mx.reset(); L = [[lantern(l)] for l in range(3)]; mx.export("ha_lantern", [], lods=L, dist=(14, 45, 600), shadow=True, ao=.25, ground=False)
        if shot: [setattr(q, "hide_render", True) for o in L[1:] for q in o]; mx.preview(os.path.join(shot, "bl_lantern.png"), L[0], res=(600, 900), cam=(-2.6, -4.6, 0.2), look=(0, -.45, .75), lens=60)
    if want("ha_dial"):
        mx.reset(); L = [dial(l) for l in range(3)]; mx.export("ha_dial", [], lods=L, dist=(30, 90, 900), shadow=True, ao=.5, ground=False)
        if shot: [setattr(q, "hide_render", True) for o in L[1:] for q in o]; mx.preview(os.path.join(shot, "bl_dial.png"), L[0], res=(800, 600), cam=(-1.6, -6, -1.2), look=(0, 0, .8), lens=60)
    for n, s in (("txt_hartley", "HARTLEY"), ("txt_wallach", "WALLACH")):
        if want(n): mx.reset(); o = text(s, .115, .008, mx.mat("BRONZE", (150, 146, 140)), lambda x, y, z: (x, -(z + .008) if z > 0 else 0, y)); mx.export(n, [o], lods=(1,), dist=(90,), shadow=False, ao=0, ground=False)
