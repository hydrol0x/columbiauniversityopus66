"""Carved lettering of John Jay Hall: blender -b --python tools/blender/b_johnjay.py -- assets/models"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
def letters(txt, cap, maxw, sp=1.12, depth=.014):
    f = bpy.data.fonts.load(os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), check_existing=True); c = bpy.data.curves.new("t", "FONT"); c.font = f; c.body = txt; c.size = cap / .70; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = sp; c.extrude = depth / 2; c.resolution_u = 3
    o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P = A([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); k = min(1, maxw / (hi - lo)[0]); P -= (lo + hi) / 2
    b = Build(); b.mat(mat("LIMESTONE", (150, 142, 128))); v = b.verts(np.stack([P[:, 0] * k, -depth / 2 - P[:, 2], P[:, 1] * k], 1))
    for p in me.polygons:
        if p.normal.z > -.5: b.face(*[v + i for i in p.vertices])
    bpy.data.objects.remove(o); return b.obj("t", 30)
if __name__ == "__main__":
    reset(); export("txt_john_jay", [letters("JOHN JAY", .20, 1.5)], lods=(1,), dist=(160,), collide=False, shadow=False, ao=0, ground=False)
