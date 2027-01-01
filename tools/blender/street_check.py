"""Surface check of the finished cars: glossy grey bodies under zebra stripes and under one long strip light, the same cameras for every car.
  blender -b --python tools/blender/street_check.py -- OUTDIR zebra|strip|grey [car_sedan ...]      (env CHECK_RES=900x560, CHECK_SAMPLES=24, CHECK_VIEWS=side,front,...)
Reads assets/models/*.mdl as the engine does, with the normals of the file: what is judged is what is drawn. Stripes that kink at a gap or wobble within a panel show a fault of the surface."""
import bpy, os, sys, struct, zlib, re, math
import numpy as np
from mathutils import Vector
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); ARG = sys.argv[sys.argv.index("--") + 1:]; OUT, MODE = ARG[0], ARG[1]
NAMES = ARG[2:] or ["car_sedan", "car_sedan_b", "car_hatch", "car_suv", "car_suv_b", "car_suvl", "car_taxi", "car_minivan", "car_pickup"]
VIEWS = dict(side=(-1, 0, .10), front=(0, -1, .10), rear=(0, 1, .10), front34=(-.8, -1, .32), rear34=(-.8, 1, .32), top=(0, -.001, 1))
_s = open(os.path.join(ROOT, "src/world.h")).read(); _e = re.sub(r"//[^\n]*", "", _s[_s.index("enum Mat"):]); _e = _e[_e.index("{") + 1:_e.index("}")]; ID = {}; _n = 0
for t in [t.strip() for t in _e.split(",") if t.strip()]: _n = ID["LAYERS"] if "=" in t else _n; ID[t.split("=")[0].strip()[2:]] = _n; _n += 1
VERT = np.dtype([("p", "<f4", 3), ("n", "<u4"), ("uv", "<f4", 2), ("c", "u1", 3), ("m", "u1"), ("e", "u1", 4)])

def load(name):
    f = open(os.path.join(os.environ.get("CHECK_MODELS", os.path.join(ROOT, "assets/models")), name + ".mdl"), "rb").read(); st = struct.unpack("<2I", f[:8])[1]
    d = np.cumsum(np.frombuffer(zlib.decompress(f[8:]), np.uint8).reshape(st, -1), 1, dtype=np.uint8).T.tobytes(); nv, ni = struct.unpack_from("<2i", d, 32)
    V = np.frombuffer(d, VERT, nv, 40); F = np.frombuffer(d, "<u4", ni, 40 + nv * 32).reshape(-1, 3); g = lambda s: ((((V["n"] >> s) & 1023).astype(np.int32) + 512) % 1024 - 512) / 511.
    return V["p"], np.stack([g(0), g(10), g(20)], 1), V["m"], F

def surface(name, col, rough, coat=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    if coat: b.inputs["Metallic"].default_value = 1. if MODE == "zebra" else 0.
    return m

def world():
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True; n = w.node_tree.nodes; l = w.node_tree.links; bg = n["Background"]
    if MODE != "zebra": bg.inputs[0].default_value = (.012, .012, .013, 1) if MODE == "strip" else (.62, .64, .68, 1); return
    tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0])      # bands along the car, equal steps of the angle round its long axis
    at = n.new("ShaderNodeMath"); at.operation = "ARCTAN2"; l.new(sp.outputs["Z"], at.inputs[0]); l.new(sp.outputs["X"], at.inputs[1])
    mu = n.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 36; l.new(at.outputs[0], mu.inputs[0])
    si = n.new("ShaderNodeMath"); si.operation = "SINE"; l.new(mu.outputs[0], si.inputs[0]); r = n.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = -.12; r.inputs["From Max"].default_value = .12; r.inputs["To Min"].default_value = .02; r.inputs["To Max"].default_value = 1; l.new(si.outputs[0], r.inputs["Value"]); l.new(r.outputs[0], bg.inputs[0])

def build(name):
    P, N, M, F = load(name); F = F[(P[F][:, :, 2].max(1) > .03) | (M[F[:, 0]] != ID["RUBBER"])]; f = M[F[:, 0]];      # without the contact shadow on the road
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], F.tolist()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    mats = dict(CARPAINT=0, CARGLASS=1, RUBBER=2); idx = np.full(len(F), 3, np.int32)
    for k, i in mats.items(): idx[f == ID[k]] = i
    for m in (surface("paint", (.62, .62, .64) if MODE == "zebra" else (.10, .10, .105) if MODE == "strip" else (.34, .34, .35), .03 if MODE != "grey" else .32, True), surface("glass", (.015, .016, .018), .05), surface("rubber", (.02,) * 3, .8), surface("rest", (.09,) * 3, .45)): me.materials.append(m)
    me.polygons.foreach_set("material_index", idx); me.normals_split_custom_set_from_vertices(N.tolist()); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return P[M == ID["CARPAINT"]]

def shoot(name):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; world(); P = build(name); lo, hi = P.min(0), P.max(0); c = Vector((0, float(lo[1] + hi[1]) / 2, .78)); half = float(hi[1] - lo[1]) / 2
    if MODE != "zebra": bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(surface("ground", (.05,) * 3, .9))
    if MODE == "strip":      # one tube 14 m long, 6 cm wide, high beside the car and one over the middle line: their pictures must run along the flank and the bonnet as calm curves
        for p, r in (((-3.4, 0, 2.2), (0, math.radians(-68), 0)), ((0, 0, 4.2), (0, 0, 0)), ((3.4, 0, 2.2), (0, math.radians(68), 0))):
            a = bpy.data.lights.new("strip", "AREA"); a.shape = "RECTANGLE"; a.size = .06; a.size_y = 14; a.energy = 90; o = bpy.data.objects.new("strip", a); o.location = p; o.rotation_euler = r; bpy.context.collection.objects.link(o)
    elif MODE == "grey": s = bpy.data.lights.new("sun", "SUN"); s.energy = 2.2; s.angle = .05; o = bpy.data.objects.new("sun", s); o.rotation_euler = (.75, -.45, 0); bpy.context.collection.objects.link(o)
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(os.environ.get("CHECK_SAMPLES", 24)); sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; rx, ry = map(int, os.environ.get("CHECK_RES", "900x560").split("x")); sc.render.resolution_x, sc.render.resolution_y = rx, ry; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 92
    for v in os.environ.get("CHECK_VIEWS", ",".join(VIEWS)).split(","):
        d = Vector(VIEWS[v]).normalized(); cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); bpy.context.collection.objects.link(cam); cam.data.lens = 100; cam.data.lens = 100 / float(os.environ.get("CHECK_WIDE", 1)); dist = 100 / 36 * 6.6 if v not in ("front", "rear") else 100 / 36 * 3.6 + half      # one distance for all: the cars keep their sizes
        cam.location = c + d * dist; cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam; sc.render.filepath = os.path.join(OUT, f"{name}_{MODE}_{v}.jpg"); bpy.ops.render.render(write_still=True)

os.makedirs(OUT, exist_ok=True)
for n in NAMES: shoot(n)
