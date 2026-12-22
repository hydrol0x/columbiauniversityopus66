"""Solid letters from a font whose outlines overlap. Blender's own text fill drops or smears such letters (H, E, A, K, N ... of Cinzel), so the outlines are
triangulated here and only what lies inside by the non-zero winding rule is kept.
  text_mesh(body, font_path, spacing=1.1, steps=3) -> (verts [(x, y)], front triangles, outline edges with the letter on their left), baseline at 0, size 1 em
  slab(name, pieces, depth) -> object, front face towards -Y at y = -depth; pieces = [(verts, tris, edges)] already placed in x, z"""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, interpolate_bezier

def contours(body, font, spacing, steps):
    c = bpy.data.curves.new("t", "FONT"); c.font = bpy.data.fonts.load(font, check_existing=True); c.body = body; c.size = 1; c.space_character = spacing; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o)
    for q in bpy.context.selected_objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target="CURVE"); o = bpy.context.view_layer.objects.active; out = []
    for s in o.data.splines:
        P = s.bezier_points; pts = []
        if not len(P): pts = [(p.co.x, p.co.y) for p in s.points]
        for i in range(len(P)):
            a, b = P[i], P[(i + 1) % len(P)]; d = b.co - a.co; bend = max(abs(d.x * (h.y - a.co.y) - d.y * (h.x - a.co.x)) for h in (a.handle_right, b.handle_left)) / max(d.length, 1e-6)
            pts += [(v.x, v.y) for v in (interpolate_bezier(a.co, a.handle_right, b.handle_left, b.co, steps + 1)[:-1] if bend > .002 else [a.co])]
        q = [p for k, p in enumerate(pts) if abs(p[0] - pts[k - 1][0]) + abs(p[1] - pts[k - 1][1]) > 1e-5]
        if len(q) > 2: out.append(np.array(q))
    bpy.data.objects.remove(o); return out

def text_mesh(body, font, spacing=1.1, steps=3):
    C = contours(body, font, spacing, steps); V = [Vector(p) for c in C for p in c]; E = []; n = 0
    for c in C: E += [(n + k, n + (k + 1) % len(c)) for k in range(len(c))]; n += len(c)
    v, _, f, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-6); v = np.array([(p.x, p.y) for p in v]); T = np.array([t for q in f for t in [(q[0], q[k], q[k + 1]) for k in range(1, len(q) - 1)]]); m = v[T].mean(1); w = np.zeros(len(T), int)
    for c in C:
        a, b = c, np.roll(c, -1, 0); s = np.sign((b[:, 0] - a[:, 0])[None] * (m[:, 1:2] - a[:, 1][None]) - (b[:, 1] - a[:, 1])[None] * (m[:, :1] - a[:, 0][None])); up = (a[:, 1][None] <= m[:, 1:2]) & (b[:, 1][None] > m[:, 1:2]); dn = (a[:, 1][None] > m[:, 1:2]) & (b[:, 1][None] <= m[:, 1:2]); w += ((up & (s > 0)).sum(1) - (dn & (s < 0)).sum(1))
    T = T[w != 0]; area = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]) if len(T) else np.zeros(0); T = np.where((area < 0)[:, None], T[:, ::-1], T); T = T[np.abs(area) > 1e-9]; e = {(a, b) for t in T.tolist() for a, b in zip(t, t[1:] + t[:1])}
    return v, T, [q for q in e if (q[1], q[0]) not in e]

def slab(name, pieces, depth):
    V, F = [], []
    for v, T, e in pieces: n = len(V); k = len(v); V += [(x, -depth, z) for x, z in v] + [(x, 0, z) for x, z in v]; F += [tuple(n + i for i in t) for t in T.tolist()] + [(n + b, n + a, n + a + k, n + b + k) for a, b in e]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
