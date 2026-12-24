"""blender -b -P decimate.py -- IN.npz OUT.npz : thins the fine rock meshes of tools/cook_outcrops.py to three levels each"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; Z = np.load(a[0]); out = {}
for nm in Z["names"]:
    p, q = Z[f"{nm}_p"], Z[f"{nm}_q"]; me = bpy.data.meshes.new("m"); me.from_pydata(p.tolist(), [], q.tolist()); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); n = len(q) * 2
    want = (n * .12, n * .03, n * .007) if "cliff" in str(nm) else (1100, 260, 60)
    for l, w in enumerate(want):
        m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1, max(w, 24) / n); m.use_collapse_triangulate = True; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", v); t = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get("vertices", t); out[f"{nm}_p{l}"] = v.reshape(-1, 3); out[f"{nm}_t{l}"] = t.reshape(-1, 3); o.modifiers.remove(m)
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
np.savez(a[1], **out); print("decimated", len(Z["names"]))
