"""Small modelling kit shared by the street_*.py scripts: closed, bevelled primitives gathered into Blender objects,
hand-made LODs through the global detail level Q (0 full, 1 medium, 2 far) and a command line driver.
  blender -b --python tools/blender/street_X.py -- OUTDIR [name ...]        (env STREET_PREVIEW=dir also renders each model)"""
import bpy, bmesh, os, sys, math, fcntl, contextlib
import numpy as np
from math import pi, sin, cos, sqrt, radians, atan2, hypot
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
if "--" in sys.argv: mx.OUT = os.path.abspath(mx.OUT)
Q = 0
SHOW = dict(IRON=(.03, .031, .033), SASH=(.8,) * 3, PAINT=(.8,) * 3, ALU=(.55,) * 3, CHROME=(.8,) * 3, GLASS=(.02, .024, .024), GLOBE=(.85, .84, .8), LAMPGLOW=(.8,) * 3, CARPAINT=(1,) * 3, CARGLASS=(.02, .022, .024), RUBBER=(.02,) * 3, FABRIC=(.9,) * 3, SIGN=(1,) * 3,
            TAIL=(.35, .02, .02), HEAD=(.8,) * 3, DARK=(.008,) * 3, GRANITE=(.46, .43, .41), CONCRETE=(.5, .49, .46), WOOD=(.32, .2, .11), VERDIGRIS=(.2, .42, .33), BRONZE=(.42, .27, .13), SIDEWALK=(.5,) * 3, LITTER=(.2, .14, .08))
RGH = dict(CARPAINT=.18, CARGLASS=.05, GLASS=.06, CHROME=.12, ALU=.36, RUBBER=.8, DARK=.95, HEAD=.1, TAIL=.2, GLOBE=.35, GRANITE=.8, CONCRETE=.9, WOOD=.7, FABRIC=.9, IRON=.45, SIGN=.5)
PREV = os.environ.get("STREET_PREVIEW")

def mat(spec):
    name, tint = (spec, (255, 255, 255)) if isinstance(spec, str) else spec
    m = mx.mat(name, tint); b = m.node_tree.nodes.get("Principled BSDF"); c = SHOW.get(name, (.6,) * 3)
    b.inputs["Base Color"].default_value = tuple(c[i] * (tint[i] / 255) ** 2.2 for i in range(3)) + (1,); b.inputs["Metallic"].default_value = 1 if name in ("ALU", "CHROME", "BRONZE") else 0; b.inputs["Roughness"].default_value = RGH.get(name, .5)
    if name == "CARPAINT": b.inputs["Coat Weight"].default_value = 1
    if name == "CARPAINT" and os.environ.get("STREET_ZEBRA"):      # striped light tunnel mirrored in the skin: shows every dent and crease
        nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); ma = [nt.nodes.new("ShaderNodeMath") for _ in range(3)]; em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tc.outputs["Reflection"], sp.inputs[0]); nt.links.new(sp.outputs[2], ma[0].inputs[0]); ma[0].operation = "ARCSINE"; ma[1].operation = "MULTIPLY"; ma[1].inputs[1].default_value = 5; ma[2].operation = "FRACT"; nt.links.new(ma[0].outputs[0], ma[1].inputs[0]); nt.links.new(ma[1].outputs[0], ma[2].inputs[0]); r = nt.nodes.new("ShaderNodeMath"); r.operation = "GREATER_THAN"; r.inputs[1].default_value = .5; nt.links.new(ma[2].outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m

def seg(n, lo=4): return max(lo, int(round(n / (1, 1.9, 3.6)[Q])))
def rdp(p, tol):
    """Douglas-Peucker in any dimension"""
    p = [tuple(q) for q in p]
    if tol <= 0 or len(p) < 3: return p
    a, b = np.array(p[0], float), np.array(p[-1], float); q = np.array(p, float); d = b - a; L = np.linalg.norm(d)
    if L < 1e-9: e = np.linalg.norm(q - a, axis=1)
    else: t = np.clip((q - a) @ d / L ** 2, 0, 1); e = np.linalg.norm(q - (a + t[:, None] * d), axis=1)
    k = int(e.argmax())
    return p if len(p) < 3 else ([p[0], p[-1]] if e[k] <= tol else rdp(p[:k + 1], tol)[:-1] + rdp(p[k:], tol))
def tolq(scale=1.): return (0, .006, .02)[Q] * scale

def arc(cx, cy, r, a0, a1, n, r2=None):
    return [(cx + r * cos(a0 + (a1 - a0) * i / n), cy + (r2 or r) * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
def bez(p, n=8):
    """catmull-rom through points"""
    P = [Vector(q) for q in p]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(P[-2])]
def rrect(w, h, r, n=4, cx=0, cy=0):
    n = max(1, (n, n // 2, 1)[Q]) if r > 0 else 0; o = []
    if r <= 0: return [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    for sx, sy, a in ((1, -1, -pi / 2), (1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi)): o += arc(cx + sx * (w / 2 - r), cy + sy * (h / 2 - r), r, a, a + pi / 2, n)
    return o
def area2(p): return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2
def offset(poly, d):
    """offset a closed 2D polygon inward by d (mitred)"""
    n = len(poly); s = 1 if area2(poly) > 0 else -1; o = []
    for i in range(n):
        a, b, c = (Vector(poly[j % n][:2]) for j in (i - 1, i, i + 1)); u = (b - a).normalized(); v = (c - b).normalized(); nu = Vector((-u.y, u.x)) * s; nv = Vector((-v.y, v.x)) * s; m = nu + nv; k = m.dot(nu)
        o.append(tuple(b + m * (d / max(k, .3))))
    return o

class B:
    """mesh collector; faces keep a material each, normals come from face-area weighting inside smoothing groups split at `ang` degrees"""
    def __init__(s, ang=42): s.v, s.f, s.m, s.mats, s.ang, s.T = [], [], [], [], ang, Matrix()
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, sc=1):
        o = s.T; S = Matrix.Diagonal((*(sc if hasattr(sc, "__len__") else (sc,) * 3), 1)); s.T = o @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(rz), 4, "Z") @ Matrix.Rotation(radians(ry), 4, "Y") @ Matrix.Rotation(radians(rx), 4, "X") @ S
        yield s; s.T = o
    def add(s, v, f, m):
        if m not in s.mats: s.mats.append(m)
        k = s.mats.index(m); n = len(s.v); s.v += [s.T @ Vector(p) for p in v]; fl = s.T.determinant() < 0
        for q in f: s.f.append(tuple(n + i for i in (reversed(q) if fl else q))); s.m.append(k)
    def box(s, lo, hi, m, bev=0, skip=""):
        lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
        if Q or bev <= 0:
            v = [(hi[0] if i & 1 else lo[0], hi[1] if i & 2 else lo[1], hi[2] if i & 4 else lo[2]) for i in range(8)]
            F = {"-z": (0, 2, 3, 1), "+z": (4, 5, 7, 6), "-y": (0, 1, 5, 4), "+y": (2, 6, 7, 3), "-x": (0, 4, 6, 2), "+x": (1, 3, 7, 5)}; s.add(v, [q for k, q in F.items() if k not in skip], m); return
        bev = min(bev, *[(h - l) * .49 for l, h in zip(lo, hi)]); v = []; ix = {}
        for c in range(8):
            for a in range(3):
                p = []
                for k in range(3): u = c >> k & 1; p.append((hi[k] if u else lo[k]) + (0 if k == a else (-bev if u else bev)))
                ix[c, a] = len(v); v.append(p)
        f = []
        def face(q, n):
            a, b, c = (Vector(v[i]) for i in q[:3]); f.append(q if (b - a).cross(c - a).dot(n) > 0 else q[::-1])
        for a in range(3):
            i, j = (a + 1) % 3, (a + 2) % 3
            for u in (0, 1):
                b = u << a; n = Vector((0, 0, 0)); n[a] = 2 * u - 1
                if ("+" if u else "-") + "xyz"[a] in skip: continue
                face([ix[b, a], ix[b | 1 << i, a], ix[b | 1 << i | 1 << j, a], ix[b | 1 << j, a]], n)
            for ui in (0, 1):
                for uj in (0, 1):
                    b = ui << i | uj << j; n = Vector((0, 0, 0)); n[i] = 2 * ui - 1; n[j] = 2 * uj - 1; face([ix[b, i], ix[b | 1 << a, i], ix[b | 1 << a, j], ix[b, j]], n)
        for c in range(8): face([ix[c, 0], ix[c, 1], ix[c, 2]], Vector([2 * (c >> k & 1) - 1 for k in range(3)]))
        s.add(v, f, m)
    def cbox(s, c, d, m, bev=0): s.box([a - b / 2 for a, b in zip(c, d)], [a + b / 2 for a, b in zip(c, d)], m, bev)
    def lathe(s, prof, n, m, a0=0, a1=2 * pi, rf=None, exact=False, tol=1.):
        """profile of (r, z) going up with the outside on its right; rf(angle, r, z) -> r allows flutes; exact keeps the segment count"""
        prof = rdp(prof, tolq(tol)); n = n if exact else seg(n); full = abs(a1 - a0 - 2 * pi) < 1e-6; k = n if full else n + 1; v, rows, f = [], [], []
        for r, z in prof:
            if r < 1e-6: rows.append([len(v)] * k); v.append((0, 0, z)); continue
            rows.append(list(range(len(v), len(v) + k)))
            for j in range(k): a = a0 + (a1 - a0) * j / n; q = rf(a, r, z) if rf else r; v.append((q * cos(a), q * sin(a), z))
        for a, b in zip(rows, rows[1:]):
            for j in range(n):
                q = (a[j], a[(j + 1) % k], b[(j + 1) % k], b[j]); q = tuple(dict.fromkeys(q))
                if len(q) > 2: f.append(q)
        s.add(v, f, m)
    def cyl(s, r, z0, z1, n, m, bev=0, r1=None):
        r1 = r if r1 is None else r1; bev = 0 if Q else bev; p = [(0, z0), (r - bev, z0)] + ([(r, z0 + bev), (r1, z1 - bev)] if bev else [(r1, z1)]) + ([(r1 - bev, z1)] if bev else []) + [(0, z1)]; s.lathe(p, n, m, tol=0)
    def ball(s, c, r, n, m, rz=None, z0=-1, z1=1):
        n = seg(n, 5); h = max(2, n // 2); t0, t1 = math.asin(z0), math.asin(z1); p = [(r * cos(t0 + (t1 - t0) * i / h), (rz or r) * sin(t0 + (t1 - t0) * i / h)) for i in range(h + 1)]; p = ([(0, p[0][1])] if z0 > -1 else []) + p + ([(0, p[-1][1])] if z1 < 1 else [])
        with s.at(*c): s.lathe(p, n, m, exact=True, tol=0)
    def rod(s, a, b, r, n, m, r1=None, caps=True): s.tube([a, b], r if r1 is None else [r, r1], n, m, caps=caps)
    def tube(s, path, r, n, m, closed=False, caps=True, tol=1., flat=None):
        """round (or flat=(w,h) rectangular) bar along a 3D path with parallel transported frames"""
        path = [tuple(p) for p in path]
        if not hasattr(r, "__len__"):
            if closed: path = rdp(path + path[:1], tolq(tol))[:-1] if tolq(tol) else path
            else: path = rdp(path, tolq(tol))
            r = [r] * len(path)
        if flat: sec = [(-flat[0] / 2, -flat[1] / 2), (flat[0] / 2, -flat[1] / 2), (flat[0] / 2, flat[1] / 2), (-flat[0] / 2, flat[1] / 2)]; n = 4
        else: n = max(3, n if n <= 4 else seg(n, 3 if n < 7 else 4)); sec = [(cos(2 * pi * (j + .5) / n), sin(2 * pi * (j + .5) / n)) for j in range(n)]
        P = [Vector(p) for p in path]; k = len(P); T = []
        for i in range(k):
            a = P[i] - P[i - 1] if i or closed else P[1] - P[0]; b = P[(i + 1) % k] - P[i] if i < k - 1 or closed else P[-1] - P[-2]; a.normalize(); b.normalize(); t = a + b; T.append((t.normalized() if t.length > 1e-6 else b, 1 / max(.35, sqrt(max(0, (1 + a.dot(b)) / 2))), (b - a)))
        t = T[0][0]; u = (Vector((0, 0, 1)) if abs(t.z) < .95 else Vector((1, 0, 0))); x = t.cross(u).normalized(); y = x.cross(t); v = []
        for i in range(k):
            t2 = T[i][0]; rot = t.rotation_difference(t2); x = rot @ x; y = rot @ y; t = t2; bd = T[i][2]
            for a, b in sec:
                o = x * a + y * b
                if bd.length > 1e-4: d = bd - t2 * bd.dot(t2); d.normalize(); o += d * o.dot(d) * (T[i][1] - 1)
                v.append(P[i] + o * (1 if flat else r[i]))
        f = [(i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j) for i in range(k if closed else k - 1) for j in range(n)]
        if caps and not closed: f += [tuple(reversed(range(n))), tuple((k - 1) * n + j for j in range(n))]
        s.add(v, f, m)
    def sweep(s, path, sec, m, closed=False, caps=True, tol=1.):
        """section (a: to the right of travel, b: up) along a path lying in a horizontal plane, mitred"""
        path = [Vector((*p[:2], p[2] if len(p) > 2 else 0)) for p in (rdp(path, tolq(tol)) if not closed else path)]; k = len(path); n = len(sec); v = []
        for i in range(k):
            a = (path[i] - path[i - 1]) if i or closed else path[1] - path[0]; b = (path[(i + 1) % k] - path[i]) if i < k - 1 or closed else path[-1] - path[-2]; a.normalize(); b.normalize(); t = (a + b).normalized(); r = Vector((t.y, -t.x, 0)); q = 1 / max(.3, Vector((a.y, -a.x, 0)).dot(r))
            v += [path[i] + r * (p[0] * q) + Vector((0, 0, p[1])) for p in sec]
        f = [(i * n + (j + 1) % n, i * n + j, (i + 1) % k * n + j, (i + 1) % k * n + (j + 1) % n) for i in range(k if closed else k - 1) for j in range(n)]
        if caps and not closed: f += [tuple(range(n)), tuple((k - 1) * n + j for j in reversed(range(n)))]
        s.add(v, f, m)
    def plate(s, out, t, m, holes=(), bev=0, m2=None):
        """polygon (XY) extruded from z=0 to z=t, optional holes and chamfered outer edge"""
        out = [tuple(p[:2]) for p in out]; out = out if area2(out) > 0 else out[::-1]; hs = [[tuple(p[:2]) for p in (h if area2(h) < 0 else h[::-1])] for h in holes]; v, f = [], []; bev = 0 if Q else bev; top = [offset(out, bev) if bev else out] + hs
        def ring(p, z): i = len(v); v.extend((x, y, z) for x, y in p); return list(range(i, i + len(p)))
        def wall(a, b): f.extend((a[i], a[(i + 1) % len(a)], b[(i + 1) % len(a)], b[i]) for i in range(len(a)))
        o0 = [ring(p, 0) for p in top]; o1 = [ring(p, t) for p in top]
        if bev: a = ring(out, bev); b = ring(out, t - bev); wall(o0[0], a); wall(a, b); wall(b, o1[0])
        else: wall(o0[0], o1[0])
        for a, b in zip(o0[1:], o1[1:]): wall(a, b)
        tr = tessellate_polygon([[Vector((x, y, 0)) for x, y in p] for p in top]); fl = sum(top, []) if hs else top[0]; nn = len(fl)
        for q in tr:
            a, b, c = (Vector(fl[i]) for i in q); q = q if (b - a).cross(c - a) > 0 else q[::-1]; j0 = [i for r in o0 for i in r]; j1 = [i for r in o1 for i in r]; f.append(tuple(j1[i] for i in q)); f.append(tuple(j0[i] for i in reversed(q)))
        s.add(v, f, m)
    def face(s, out, m, z=0):
        """single-sided flat polygon in XY facing +z"""
        out = [tuple(p[:2]) for p in out]; out = out if area2(out) > 0 else out[::-1]; s.add([(x, y, z) for x, y in out], [q if (Vector(out[q[1]]) - Vector(out[q[0]])).cross(Vector(out[q[2]]) - Vector(out[q[0]])) > 0 else q[::-1] for q in tessellate_polygon([[Vector((x, y, 0)) for x, y in out]])], m)
    def text(s, t, size, m, z=.0015, align="CENTER", bold=False, res=2, sx=1., ls=1., font=None):
        """flat lettering in the local XY plane, facing +z, vertically centred on the capitals"""
        if Q > 1: return
        c = bpy.data.curves.new("t", "FONT"); c.body = t; c.size = size; c.align_x = align; c.resolution_u = max(2, res); c.space_line = ls; p = font or "/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf" % ("Bold" if bold else "Regular")
        if os.path.exists(p): c.font = bpy.data.fonts.load(p, check_existing=True)
        o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.ensure_lookup_table()
        nl = t.count("\n"); y0 = -size * .36 + nl * size * ls * .5; s.add([(v.co.x * sx, v.co.y + y0, z) for v in bm.verts], [tuple(v.index for v in (f.verts if f.normal.z > 0 else reversed(f.verts))) for f in bm.faces], m); bm.free(); o.to_mesh_clear(); bpy.data.objects.remove(o)
    def obj(s, name="o"):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v], [], s.f)
        for k in s.mats: me.materials.append(mat(k))
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", [True] * len(s.f)); bm = bmesh.new(); bm.from_mesh(me); fix(bm); a = radians(s.ang)
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(9) < a
        bm.to_mesh(me); bm.free(); me.use_auto_smooth = True; me.auto_smooth_angle = pi; o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.mode = "FACE_AREA"; w.weight = 50; return o

def fix(bm):
    """turn closed islands that are inside out"""
    seen = set()
    for f0 in bm.faces:
        if f0.index in seen: continue
        isl, st = [], [f0]; seen.add(f0.index); cl = True
        while st:
            f = st.pop(); isl.append(f)
            for e in f.edges:
                if len(e.link_faces) != 2: cl = False
                for g in e.link_faces:
                    if g.index not in seen: seen.add(g.index); st.append(g)
        if cl:
            c = isl[0].verts[0].co.copy(); vol = 0
            for f in isl:
                q = [v.co - c for v in f.verts]
                for i in range(1, len(q) - 1): vol += q[0].dot(q[i].cross(q[i + 1]))
            if vol < 0: bmesh.ops.reverse_faces(bm, faces=isl)

def index(name):
    p = os.path.join(mx.OUT, "street_index.txt")
    with open(p, "a+") as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0)
        if name not in f.read().split(): f.write(name + "\n")

def views(name, objs, vs, res=(520, 520), samples=12, lens=50):
    g = bpy.data.meshes.new("g"); g.from_pydata([(-60, -60, -.002), (60, -60, -.002), (60, 60, -.002), (-60, 60, -.002)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new("g", g); m = bpy.data.materials.new("gm"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.3, .29, .28, 1); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9; g.materials.append(m); bpy.context.scene.collection.objects.link(go); fs = []
    lo = np.min([np.min([list(o.matrix_world @ Vector(c)) for c in o.bound_box], 0) for o in objs], 0); hi = np.max([np.max([list(o.matrix_world @ Vector(c)) for c in o.bound_box], 0) for o in objs], 0); c = Vector((lo + hi) / 2); r = float(np.linalg.norm(hi - lo)) / 2
    if any("sky" in v for v in vs):         # graded sky with a bright horizon so paint has something to reflect
        w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); cr = nt.nodes.new("ShaderNodeValToRGB"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = .49; e[0].color = (.09, .085, .08, 1); e[1].position = .5; e[1].color = (.16, .15, .14, 1)
        for ps, cc in ((.545, (.2, .18, .17, 1)), (.56, (.95, .97, 1, 1)), (.68, (.55, .68, .9, 1)), (1, (.16, .3, .62, 1))): e.new(ps).color = cc
        nt.links.new(cr.outputs[0], nt.nodes["Background"].inputs[0])
    for i, v in enumerate(vs):
        ln = v.get("lens", lens); d = Vector(v.get("d", (-.55, -1, .28))).normalized(); look = Vector(v["look"]) if "look" in v else c; rr = v.get("r", r); f = os.path.join(PREV, f"{name}_{i}.png"); go.hide_render = v.get("nog", False) or d.z < 0
        mx.preview(f, objs, cam=look + d * rr * 2.05 * ln / 36 * 1.02, look=look, res=v.get("res", res), samples=v.get("samples", samples), lens=ln); fs.append(f)
    bpy.data.objects.remove(go)
    try:
        from PIL import Image
        im = [Image.open(f) for f in fs]; nc = 2 if len(im) == 4 else len(im); cw, ch = max(i.size[0] for i in im), max(i.size[1] for i in im); W = Image.new("RGB", (cw * nc, ch * ((len(im) + nc - 1) // nc)))
        for k, i in enumerate(im): W.paste(i, (k % nc * cw, k // nc * ch))
        W.save(os.path.join(PREV, name + ".jpg"), quality=90); [os.remove(f) for f in fs]
    except ImportError: pass

def run(table):
    """table: name -> dict(fn=callable returning B or list of B/objects, dist, collide, ao, views)"""
    global Q
    a = sys.argv[sys.argv.index("--") + 2:] if "--" in sys.argv else []; names = [n for n in a if n in table] or list(table)
    for n in names:
        t = table[n]; mx.reset(); L = []
        for q in range(t.get("lods", 3)):
            Q = q; sys.modules["street_lib"].Q = q; r = t["fn"](); r = r if isinstance(r, (list, tuple)) else [r]; L.append([x.obj(n) if isinstance(x, B) else x for x in r])
        Q = 0; sys.modules["street_lib"].Q = 0; bpy.context.view_layer.update(); print("PARTS", [[sum(len(p.vertices) - 2 for p in o.data.polygons) for o in l] for l in L])
        mx.export(n, L[0], lods=tuple(L), dist=t.get("dist", (22, 65, 260)), collide=t.get("collide", True), ao=t.get("ao", 1.2), least=t.get("least")); index(n); P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in L[0]]); print("BOX %s min %s max %s" % (n, np.round(P.min(0), 3), np.round(P.max(0), 3)), flush=True)
        if PREV:
            k = int(os.environ.get("STREET_LOD", 0)); [bpy.data.objects.remove(o) for j, l in enumerate(L) if j != k for o in l]; views(n, L[k], t.get("views", [{}]))
