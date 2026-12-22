"""Storefront lettering for the real businesses around campus: blender -b --python tools/blender/shopsigns.py -- assets/models"""
import bpy, os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
SANS, SERIF = os.path.join(mx.ROOT, "tools/fonts/Oswald-Medium.ttf"), os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
f = json.load(open(os.path.join(mx.ROOT, "assets/world/features.json"))); seen = set()
for n in f["names"] + [["Tom's Restaurant", -116, -416, "restaurant"], ["Halal Food", 0, 0, ""], ["Deli Grocery", 0, 0, ""], ["Pharmacy", 0, 0, ""], ["Laundry", 0, 0, ""], ["Wines & Liquors", 0, 0, ""], ["Pizza", 0, 0, ""], ["Nails & Spa", 0, 0, ""], ["Hardware", 0, 0, ""], ["Barber Shop", 0, 0, ""], ["Bank", 0, 0, ""]]:
    s = n[0].strip(); slug = "sgn_" + re.sub(r"[^a-z0-9]+", "_", s.lower().replace("é", "e")).strip("_")
    if not s or slug in seen or s == "LinkNYC" or abs(n[1]) > 330 or abs(n[2]) > 480: continue
    seen.add(slug); mx.reset(); c = bpy.data.curves.new("t", "FONT"); c.font = bpy.data.fonts.load(SERIF if len(s) % 4 == 0 else SANS); c.body = s.upper() if len(s) % 3 else s; c.size = .5; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .02; c.resolution_u = 2; o = bpy.data.objects.new("t", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new("m", me); bpy.context.collection.objects.link(q); xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]; k = min(1.0, 4.6 / max(.1, max(xs) - min(xs))); yc = (min(ys) + max(ys)) / 2
    for v in me.vertices: x, y, z = v.co; v.co = (x * k, -(z + .02) if z > 0 else 0, (y - yc) * k)
    me.materials.clear(); me.materials.append(mx.mat("SIGN")); mx.export(slug, [q], lods=(1,), dist=(160,), collide=False, shadow=False, ao=.03, ground=False)
print("signs", len(seen))
