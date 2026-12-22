"""Carved inscriptions as letter meshes: blender -b --python tools/blender/letters.py -- assets/models"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
LOW = ["KING’S COLLEGE FOUNDED IN THE PROVINCE OF NEW YORK", "BY ROYAL CHARTER IN THE REIGN OF GEORGE II", "PERPETUATED AS COLUMBIA COLLEGE BY THE PEOPLE OF THE STATE OF NEW YORK", "WHEN THEY BECAME FREE AND INDEPENDENT – MAINTAINED AND CHERISHED FROM GENERATION TO GENERATION", "FOR THE ADVANCEMENT OF THE PUBLIC GOOD AND THE GLORY OF ALMIGHTY GOD"]
# name: (lines, cap height, max width, line pitch, letter spacing, depth, material)
T = {
    "txt_low_attic": (LOW, .34, 27.6, .56, 1.12, .012, "LIMESTONE"), "txt_low_frieze": (["THE LIBRARY OF COLUMBIA UNIVERSITY"], .72, 19.2, 1, 1.1, .02, "LIMESTONE"), "txt_low_date1": (["MDCCLIV"], .50, 3.2, 1, 1.05, .02, "LIMESTONE"), "txt_low_date2": (["MDCCCXCVII"], .50, 3.4, 1, 1.05, .02, "LIMESTONE"),
    "txt_butler_frieze": (["HOMER     HERODOTUS     SOPHOCLES     PLATO     ARISTOTLE     DEMOSTHENES     CICERO     VERGIL"], .86, 57.0, 1, 1.08, .02, "LIMESTONE"), "txt_butler": (["BUTLER LIBRARY"], .34, 6, 1, 1.12, .015, "LIMESTONE"),
    "txt_kent": (["KENT HALL"], .46, 9, 1, 1.2, .015, "LIMESTONE"), "txt_hamilton": (["HAMILTON HALL"], .62, 12, 1, 1.2, .015, "LIMESTONE"), "txt_journalism": (["JOURNALISM"], .60, 12, 1, 1.25, .015, "LIMESTONE"), "txt_philosophy": (["PHILOSOPHY"], .50, 9, 1, 1.25, .015, "LIMESTONE"), "txt_avery": (["AVERY LIBRARY"], .48, 9, 1, 1.2, .015, "LIMESTONE"),
    "txt_schermerhorn": (["SCHERMERHORN"], .27, 3.1, 1, 1.1, .012, "LIMESTONE"), "txt_natural_science": (["FOR THE ADVANCEMENT", "OF NATURAL SCIENCE", "SPEAK TO THE EARTH AND", "IT SHALL TEACH THEE"], .17, 2.7, .34, 1.08, .01, "LIMESTONE"),
    "txt_lerner": (["ALFRED LERNER HALL"], .32, 7, 1, 1.15, .04, "BRONZE"), "txt_earl": (["ERECTED FOR THE STUDENTS THAT RELIGION AND LEARNING MAY GO HAND IN HAND"], .30, 12.6, 1, 1.05, .012, "LIMESTONE"), "txt_stpauls": (["PRO    ECCLESIA    DEI"], .60, 8.5, 1, 1.12, .014, "LIMESTONE"),
    "txt_barnard": (["BARNARD COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_teachers": (["TEACHERS COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_grant": (["LET US HAVE PEACE"], .50, 7.5, 1, 1.15, .015, "LIMESTONE"),
}
def make(name, spec):
    lines, cap, maxw, pitch, sp, depth, m = spec; mx.reset(); f = bpy.data.fonts.load(FONT); objs = []; ws = []
    for k, s in enumerate(lines):
        c = bpy.data.curves.new(f"t{k}", "FONT"); c.font = f; c.body = s; c.size = cap / .70; c.align_x = "CENTER"; c.align_y = "CENTER"; c.space_character = sp; c.extrude = depth; c.resolution_u = 3 if len(s) < 14 else 2 if len(s) < 40 else 1; o = bpy.data.objects.new(f"t{k}", c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); ws.append(o.dimensions.x); objs.append(o)
    k = min(1, maxw / max(ws)); n = len(lines); dg = bpy.context.evaluated_depsgraph_get(); out = []
    for i, o in enumerate(objs):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new(f"m{i}", me); bpy.context.collection.objects.link(q); bpy.data.objects.remove(o)
        zs = [v.co.y for v in me.vertices]; zc = (min(zs) + max(zs)) / 2
        for v in me.vertices: x, y, z = v.co; v.co = (x * k, -(z + depth) if z > 0 else 0, (y - zc) * k + ((n - 1) / 2 - i) * pitch * (k if n == 1 else 1))
        me.materials.clear(); me.materials.append(mx.mat(m)); out.append(q)
    mx.export(name, out, lods=(1,), dist=(900 if cap > .4 else 220,), collide=False, shadow=False, ao=.05, ground=False)
only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
for n, s in T.items():
    if not only or n in only: make(n, s)
