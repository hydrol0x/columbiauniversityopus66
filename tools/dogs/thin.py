"""blender -b -P thin.py -- IN.npz OUT.npz n1 n2 ...: the same skin with fewer triangles; w: where they matter more"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; d = np.load(a[0]); out = {}
for k, n in enumerate(a[2:]):
    bpy.ops.wm.read_factory_settings(use_empty=True); m = bpy.data.meshes.new("d"); m.from_pydata(d["p"].tolist(), [], d["f"].tolist()); o = bpy.data.objects.new("d", m); bpy.context.collection.objects.link(o); g = o.vertex_groups.new(name="w")
    for v in np.unique(d["w"]): g.add(np.nonzero(d["w"] == v)[0].tolist(), float(v), "REPLACE")
    e = o.modifiers.new("x", "DECIMATE"); e.ratio = int(n) / (2 * len(d["f"])); e.vertex_group = "w"; e.invert_vertex_group = False; e.vertex_group_factor = 2.; e.use_symmetry = True; e.symmetry_axis = "Y"
    q = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); out["p%d" % k] = np.array([v.co[:] for v in q.vertices]); out["f%d" % k] = np.array([t.vertices[:] for t in q.loop_triangles])
np.savez(a[1], **out)
