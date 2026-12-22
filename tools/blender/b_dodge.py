"""Dodge Hall and Miller Theatre: name letters. blender -b --python tools/blender/b_dodge.py -- assets/models
Each model is a flat group of letters, front towards -Y, origin in the middle of the group. A line is (text, cap height, x, z, length to fit, font)."""
import bpy, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
SERIF, SANS = "Cinzel-SemiBold.ttf", "Oswald-Medium.ttf"
# name: (lines, turned a quarter clockwise, depth, material, view distance)
T = {
    "txt_dg_dodge": ([("DODGE HALL", .27, 0, 0, 2.9, SERIF)], False, .02, "PAINT", 90),
    "txt_dg_miller": ([("MILLER THEATRE", .165, 0, 0, 1.80, SERIF)], False, .004, "PAINT", 90),
    "txt_dg_arts": ([("COLUMBIA UNIVERSITY", .20, 0, .16, 2.70, SANS), ("SCHOOL OF THE ARTS   MILLER THEATRE", .115, 0, -.13, 2.84, SANS)], False, .018, "PAINT", 90),
    "txt_dg_banner": ([("MILLER THEATRE", .215, 0, .37, 2.72, SANS), ("COLUMBIA UNIVERSITY", .150, 0, .08, 2.72, SANS), ("SCHOOL OF THE ARTS", .105, 0, -.15, 2.55, SANS)], True, .001, "FABRIC", 90),
}
for name, (lines, turn, depth, m, dist) in T.items():
    mx.reset(); out = []
    for s, cap, x0, z0, W, font in lines:
        c = bpy.data.curves.new("t", "FONT"); c.font = bpy.data.fonts.load(os.path.join(mx.ROOT, "tools/fonts", font)); c.body = s; c.size = 1; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = 1.12 if font == SANS else 1.06; c.extrude = .001; c.resolution_u = 2
        o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
        X = [v.co.x for v in me.vertices]; Y = [v.co.y for v in me.vertices]; kx = W / (max(X) - min(X)); ky = cap / (max(Y) - min(Y)); xc = (max(X) + min(X)) / 2; yc = (max(Y) + min(Y)) / 2
        for v in me.vertices:
            x, z = (v.co.x - xc) * kx + x0, (v.co.y - yc) * ky + z0; y = -depth if v.co.z > 0 else 0; v.co = (z, y, -x) if turn else (x, y, z)
        me.materials.clear(); me.materials.append(mx.mat(m)); q = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(q); out.append(q)
    mx.export(name, out, lods=(1,), dist=(dist,), collide=False, shadow=False, ao=.05, ground=False)
