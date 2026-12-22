"""Carved inscriptions as letter meshes: blender -b --python tools/blender/letters.py -- assets/models"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mexport as mx
import glyphs
FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
LOW = ["KING’S COLLEGE FOUNDED IN THE PROVINCE OF NEW YORK", "BY ROYAL CHARTER IN THE REIGN OF GEORGE II", "PERPETUATED AS COLUMBIA COLLEGE BY THE PEOPLE OF THE STATE OF NEW YORK", "WHEN THEY BECAME FREE AND INDEPENDENT – MAINTAINED AND CHERISHED FROM GENERATION TO GENERATION", "FOR THE ADVANCEMENT OF THE PUBLIC GOOD AND THE GLORY OF ALMIGHTY GOD"]
# name: (lines, cap height, max width, line pitch, letter spacing, depth, material)
T = {
    "txt_low_attic": (LOW, .34, 27.6, .56, 1.12, .012, "LIMESTONE"), "txt_low_frieze": (["THE LIBRARY OF COLUMBIA UNIVERSITY"], .72, 19.2, 1, 1.1, .02, "LIMESTONE"), "txt_low_date1": (["MDCCLIV"], .50, 3.2, 1, 1.05, .02, "LIMESTONE"), "txt_low_date2": (["MDCCCXCVII"], .50, 3.4, 1, 1.05, .02, "LIMESTONE"),
    "txt_butler_frieze": (["HOMER     HERODOTUS     SOPHOCLES     PLATO     ARISTOTLE     DEMOSTHENES     CICERO     VERGIL"], .86, 57.0, 1, 1.08, .02, "LIMESTONE"), "txt_butler": (["BUTLER LIBRARY"], .34, 6, 1, 1.12, .015, "LIMESTONE"),
    "txt_kent": (["KENT HALL"], .46, 9, 1, 1.2, .015, "LIMESTONE"), "txt_hamilton": (["HAMILTON HALL"], .62, 12, 1, 1.2, .015, "LIMESTONE"), "txt_journalism": (["JOURNALISM"], .60, 12, 1, 1.25, .015, "LIMESTONE"), "txt_philosophy": (["PHILOSOPHY"], .50, 9, 1, 1.25, .015, "LIMESTONE"), "txt_avery": (["AVERY LIBRARY"], .48, 9, 1, 1.2, .015, "LIMESTONE"),
    "txt_schermerhorn": (["SCHERMERHORN"], .27, 3.1, 1, 1.1, .012, "LIMESTONE"), "txt_natural_science": (["FOR THE ADVANCEMENT", "OF NATURAL SCIENCE", "SPEAK TO THE EARTH AND", "IT SHALL TEACH THEE"], .17, 2.7, .34, 1.08, .01, "LIMESTONE"),
    "txt_lerner": (["ALFRED LERNER HALL"], .32, 7, 1, 1.15, .04, "BRONZE"), "txt_earl": (["ERECTED FOR THE STUDENTS THAT RELIGION AND LEARNING MAY GO HAND IN HAND"], .30, 12.6, 1, 1.05, .012, "LIMESTONE"), "txt_stpauls": (["PRO    ECCLESIA    DEI"], .60, 8.5, 1, 1.12, .014, "LIMESTONE"),
    "txt_barnard": (["BARNARD COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_teachers": (["TEACHERS COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_class1929": (["PRESENTED BY THE", "CLASS OF 1929"], .115, 2.5, .175, 1.35, .005, "PAINT"), "txt_grant": (["LET US HAVE PEACE"], .50, 7.5, 1, 1.15, .015, "LIMESTONE"),
}
def make(name, spec):
    lines, cap, maxw, pitch, sp, depth, m = spec; mx.reset(); em = cap / .70; P = []
    for s in lines:                                                      # outlines are triangulated in glyphs.py: Blender's own fill smears Cinzel's H, E, A, K, N
        v, t, e = glyphs.text_mesh(s, FONT, sp, 3 if len(s) < 14 else 2 if len(s) < 40 else 1); v = v * em; P.append((v - (v.min(0) + v.max(0)) / 2, t, e))
    k = min(1, maxw / max(float(np.ptp(v[:, 0])) for v, _, _ in P)); n = len(P)
    o = glyphs.slab(name, [([(x * k, y * k + ((n - 1) / 2 - i) * pitch * (k if n == 1 else 1)) for x, y in v.tolist()], t, e) for i, (v, t, e) in enumerate(P)], 2 * depth); o.data.materials.append(mx.mat(m))
    mx.export(name, [o], lods=(1,), dist=(900 if cap > .4 else 220,), collide=False, shadow=False, ao=.05, ground=False)
# letters cut into the stone: name: (cap height, thinning of the strokes, [(word, from, to)], [triangular dots])
CUT = {"txt_sp_frieze": (.54, .012, [("PRO", -4.35, -2.92), ("ECCLESIA", -1.95, 2.08), ("DEI", 3.02, 4.28)], [-4.98, -2.45, 2.50, 4.93]), "txt_sp_lumen": (.165, .010, [("IN", -1.49, -1.37), ("LVMINE", -1.21, -.67), ("TVO", -.51, -.15), ("VIDEBIMVS", -.02, .865), ("LVMEN", 1.037, 1.563)], [])}
def cut(name, spec):
    """flat letters whose shading normals lean inwards from both edges, as the sides of a V-shaped groove do"""
    cap, thin, words, dots = spec; mx.reset(); V, F, N = [], [], []
    def add(v, t, e):
        q = np.zeros_like(v)
        for a, b in e: d = v[b] - v[a]; k = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9); q[a] += k; q[b] += k
        q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); return q
    for s, x0, x1 in words:
        v, t, e = glyphs.text_mesh(s, FONT, 1.06, 3); q = add(v, t, e); v = v + q * thin; lo, hi = v.min(0), v.max(0); v = (v - (lo + hi) / 2) * np.array([(x1 - x0) / (hi[0] - lo[0]), cap / .70]) + np.array([(x0 + x1) / 2, 0]); n = len(V)
        V += [(x, 0, z) for x, z in v]; N += [(a * .72, -.70, b * .72) for a, b in q]; F += [tuple(n + i for i in k) for k in t.tolist()]
    for x in dots: r = cap * .075; n = len(V); V += [(x - r, 0, -r * .8), (x + r, 0, -r * .8), (x, 0, r)]; N += [(.55, -.7, .4), (-.55, -.7, .4), (0, -.7, -.7)]; F += [(n, n + 1, n + 2)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.use_auto_smooth = True; me.auto_smooth_angle = np.pi; me.update(); me.normals_split_custom_set_from_vertices(N); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); me.materials.append(mx.mat("LIMESTONE"))
    mx.export(name, [o], lods=(1,), dist=(900 if cap > .4 else 160,), collide=False, shadow=False, ao=0, ground=False)
only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
for n, s in T.items():
    if not only or n in only: make(n, s)
for n, s in CUT.items():
    if not only or n in only: cut(n, s)
