"""Church of Notre Dame, Morningside Drive: the fluted Corinthian columns of the portico and the capital of its pilasters (the head of the same column, pressed flat; its back lies in the wall, y = 0 the face of the pilaster).
blender -b -P tools/blender/b_notredame.py -- OUTDIR"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newblender
from columns import *
reset(); ship("nd_col", [column("nd_col", "corinthian", 11.7, .62, .54, True, "LIMESTONE", "LIMESTONE", l) for l in range(3)], dist=(18, 70, 1e9), ao=.8)
reset(); L = []
for l in range(3):
    b = Build(); b.mat(mat("LIMESTONE")); r = .50; corinthian_capital(b, r, 0, l); o = b.obj("nd_pilcap", 40); o.data.transform(mathutils.Matrix.Diagonal((1.10, .42, 1.09, 1))) if "mathutils" in globals() else [setattr(v, "co", (v.co.x * 1.10, v.co.y * .42, v.co.z * 1.09)) for v in o.data.vertices]
    import bmesh; m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.delete(m, geom=[f for f in m.faces if min(v.co.y for v in f.verts) > .03], context="FACES"); m.to_mesh(o.data); m.free(); L.append(o)
ship("nd_pilcap", L, dist=(18, 60, 1e9), ao=.6)
