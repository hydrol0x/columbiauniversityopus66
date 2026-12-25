# Picture for the poster "Robots" of tools/cook_bills.py: a jointed hand reaching for a ball. blender -b -P tools/blender/bill_robot.py -- robot.png
import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, metal, rough, bump=0, scale=60):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Metallic"].default_value = metal; b.inputs["Roughness"].default_value = rough; N = m.node_tree; t = N.nodes.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; r = N.nodes.new("ShaderNodeMapRange"); r.inputs[3].default_value = rough * .7; r.inputs[4].default_value = rough * 1.5; N.links.new(t.outputs["Fac"], r.inputs[0]); N.links.new(r.outputs[0], b.inputs["Roughness"])
    if bump: u = N.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = .002; N.links.new(t.outputs["Fac"], u.inputs["Height"]); N.links.new(u.outputs[0], b.inputs["Normal"])
    return m
STEEL, WHITE, BLACK, RED = mat("s", (.62, .63, .66), 1, .22, .1), mat("w", (.78, .78, .76), 0, .28), mat("b", (.012, .012, .014), 0, .38, .3, 220), mat("r", (.75, .03, .02), 0, .25)
def fin(o, m, bev=.012):
    o.data.materials.append(m); b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 3; b.limit_method = "ANGLE"; [setattr(p, "use_smooth", True) for p in o.data.polygons]; o.data.use_auto_smooth = True; return o
def rod(a, b, r, m, bev=.012):
    a, b = Vector(a), Vector(b); d = b - a; bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=d.length, location=(a + b) / 2); o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y"); return fin(o, m, bev)
def slab(a, b, w, t, m, bev=.02):
    a, b = Vector(a), Vector(b); d = b - a; bpy.ops.mesh.primitive_cube_add(size=1, location=(a + b) / 2); o = bpy.context.object; o.scale = (w, t, d.length); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((d.x, d.y, d.z)).to_track_quat("Z", "Y"); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); return fin(o, m, bev)
Y = Vector((0, 1, 0))
def knuckle(p, r, w): 
    p = Vector(p); rod(p - Y * w, p + Y * w, r, BLACK); rod(p - Y * (w + .012), p + Y * (w + .012), r * .62, STEEL, .006); rod(p - Y * (w + .022), p + Y * (w + .022), r * .22, BLACK, .003)
# hand seen from the side, hanging from above
rod((0, 0, 3.4), (0, 0, 2.0), .34, WHITE, .03); rod((0, 0, 2.02), (0, 0, 1.94), .36, RED, .01); rod((0, 0, 1.94), (0, 0, 1.78), .30, BLACK); rod((0, 0, 1.78), (0, 0, 1.70), .37, STEEL)
for k in range(12): a = k * math.pi / 6; rod((.31 * math.cos(a), .31 * math.sin(a), 1.71), (.31 * math.cos(a), .31 * math.sin(a), 1.675), .022, BLACK, .004)
slab((0, 0, 1.70), (0, 0, 1.12), .92, .62, WHITE, .09); slab((0, -.32, 1.60), (0, -.32, 1.24), .46, .02, BLACK, .008); rod((0, -.33, 1.42), (0, -.345, 1.42), .085, STEEL, .004); slab((-.0, 0, 1.13), (0, 0, 1.05), .84, .56, BLACK, .02)
F = [(-1, -.20, .0), (-1, .20, .10), (1, -.20, -.02), (1, .20, .12), (1, 0, .05)]
for s, y, q in F:
    o = Vector((.40 * s, y, 1.02)); a1 = math.radians(28 + 40 * q); p1 = o + Vector((s * math.sin(a1), 0, -math.cos(a1))) * .56; a2 = math.radians(-14 + 30 * q); p2 = p1 + Vector((s * math.sin(a2), 0, -math.cos(a2))) * .44; a3 = math.radians(-50 + 20 * q); p3 = p2 + Vector((s * math.sin(a3), 0, -math.cos(a3))) * .30
    for p, r in ((o, .105), (p1, .088), (p2, .072)): knuckle(p, r, .075)
    for a, b, w, m in ((o, p1, .125, WHITE), (p1, p2, .105, WHITE), (p2, p3, .088, BLACK)): d = (b - a).normalized(); slab(a + d * .08, b - d * (.07 if m is WHITE else 0), w, .11, m, .02)
    n = Vector((s, 0, .3)).normalized() * .085; rod(o + n + Vector((0, .05, .02)), p1 + n * .9 + Vector((0, .05, 0)), .013, STEEL, .002); rod(o + n + Vector((0, -.05, .02)), p1 + n * .9 + Vector((0, -.05, 0)), .013, RED, .002)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=.21, location=(0, 0, .12)); o = bpy.context.object; o.data.materials.append(RED); [setattr(p, "use_smooth", True) for p in o.data.polygons]
# cables
for k in range(3):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .026; sp = c.splines.new("BEZIER"); sp.bezier_points.add(1); P = sp.bezier_points; P[0].co = (.36 + .05 * k, .12 * k - .1, 3.3); P[1].co = (.44, .12 * k - .1, 1.5); P[0].handle_right = (.75 + .2 * k, .1, 2.7); P[1].handle_left = (.95 + .12 * k, 0, 1.7); P[0].handle_left = (.3, 0, 3.6); P[1].handle_right = (.2, 0, 1.4); o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); c.materials.append(BLACK if k else RED)
def light(loc, at, size, e, col):
    l = bpy.data.lights.new("l", "AREA"); l.size = size; l.energy = e; l.color = col; o = bpy.data.objects.new("l", l); o.location = loc; o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
light((-3.2, -2.2, 3.0), (0, 0, 1), 1.6, 260, (1, .96, .90)); light((3.0, 1.6, 1.0), (0, 0, 1), 1.2, 420, (1, .10, .05)); light((-2.0, 2.6, .2), (0, 0, 1), 1.0, 160, (.25, .45, 1)); light((0, -3, -2.2), (0, 0, .4), 1.5, 40, (1, .3, .2))
W = bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.0025, .002, .003, 1)
cam = bpy.data.cameras.new("c"); cam.lens = 70; cam.dof.use_dof = True; cam.dof.focus_distance = 7.55; cam.dof.aperture_fstop = .5; co = bpy.data.objects.new("c", cam); co.location = (-2.6, -7.2, .55); co.rotation_euler = (Vector((0, 0, 1.02)) - co.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = "CYCLES"; sc.cycles.samples = 90; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = 700, 1260; sc.view_settings.view_transform = "Filmic"; sc.view_settings.look = "High Contrast"; sc.render.filepath = sys.argv[-1]; sc.render.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
