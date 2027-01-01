"""Blender -> engine exporter. Import from a script run with:  blender -b --python tools/blender/<script>.py -- OUTDIR
Conventions: metres, Z up, the front of a model faces -Y, origin at the centre of its footprint on the ground.
Material names are the engine's enum names without M_ (BRONZE, GRANITE, IRON, LIMESTONE, GLOBE, ...); see src/world.h.
  mat(name, tint=(r,g,b))      -> bpy material carrying engine id and an sRGB 0-255 tint multiplied onto the texture
  export(name, objs, lods=(1, .25, .05), dist=(25, 70, 400), collide=False, shadow=True, ao=1.5, ground=True)
     lods: decimation ratios (or a list of object lists for hand-made LODs); ao: occlusion ray length in metres."""
import bpy, bmesh, re, os, sys, math, struct, zlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.join(ROOT, "assets/models")
_src = open(os.path.join(ROOT, "src/world.h")).read(); _e = re.sub(r"//[^\n]*", "", _src[_src.index("enum Mat"):]); _e = _e[_e.index("{") + 1:_e.index("}")]
IDS = {}; _n = 0
for _t in [t.strip() for t in _e.split(",") if t.strip()]:
    _k = _t.split("=")[0].strip(); _n = IDS["LAYERS"] if "=" in _t else _n; IDS[_k[2:]] = _n; _n += 1

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def mat(name, tint=(255, 255, 255)):
    key = f"{name}|{tint[0]}|{tint[1]}|{tint[2]}"; m = bpy.data.materials.get(key)
    if not m:
        assert name in IDS, f"unknown engine material {name}"
        m = bpy.data.materials.new(key); base = {"BRONZE": (.16, .10, .05), "IRON": (.02, .02, .02), "GRANITE": (.5, .48, .45), "LIMESTONE": (.6, .55, .45), "VERDIGRIS": (.2, .42, .33), "GLASS": (.02, .03, .03), "GLOBE": (.9, .88, .8)}.get(name, (.6, .6, .6))
        m.diffuse_color = tuple(base[i] * (tint[i] / 255) ** 2.2 for i in range(3)) + (1,); m.metallic = 1 if name in ("BRONZE", "ALU", "CHROME") else 0; m.roughness = .45
        m.use_nodes = True; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = m.diffuse_color; b.inputs["Metallic"].default_value = m.metallic; b.inputs["Roughness"].default_value = .45
    return m

def _gather(objs, ratio):
    dg = bpy.context.evaluated_depsgraph_get(); P, N, C, M, T = [], [], [], [], []; base = 0
    for o in objs:
        mod = None
        if ratio < 1: mod = o.modifiers.new("lod", "DECIMATE"); mod.ratio = ratio; mod.use_collapse_triangulate = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        ev = o.evaluated_get(dg); me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg); me.transform(o.matrix_world)
        if o.matrix_world.determinant() < 0: me.flip_normals()
        me.calc_loop_triangles(); me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
        nl = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi); no = np.empty(nl * 3, np.float32); me.loops.foreach_get("normal", no); no = no.reshape(-1, 3)
        nt = len(me.loop_triangles); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tm = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", tm)
        ms = [s.material.name if s.material else "GRANITE|255|255|255" for s in o.material_slots] or ["GRANITE|255|255|255"]; info = [(IDS[k.split("|")[0]],) + tuple(int(x) for x in k.split("|")[1:4]) for k in ms]; info = np.array(info, np.int32)[np.clip(tm, 0, len(ms) - 1)]
        P.append(co[vi[tl]]); N.append(no[tl]); M.append(np.repeat(info, 3, 0)); bpy.data.meshes.remove(me)
        if mod: o.modifiers.remove(mod)
    return np.concatenate(P), np.concatenate(N), np.concatenate(M)

def _ao(P, N, dist, ground):
    tri = [tuple(range(i, i + 3)) for i in range(0, len(P), 3)]; V = [tuple(p) for p in P.tolist()]
    if ground: z = float(P[:, 2].min()) - .002; r = 40; b = len(V); V += [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; tri += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    t = BVHTree.FromPolygons(V, tri); key = np.round(np.concatenate([P * 2000, N * 8], 1)).astype(np.int64); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); S = 40; dirs = []
    for i in range(S): a = i * 2.39996; r = math.sqrt((i + .5) / S); dirs.append((r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r)))
    out = np.ones(len(ix), np.float32)
    for k, i in enumerate(ix):
        n = Vector(N[i]).normalized(); a = Vector((0, 0, 1)) if abs(n.z) < .9 else Vector((1, 0, 0)); tx = n.cross(a).normalized(); ty = n.cross(tx); o = Vector(P[i]) + n * .003; h = 0.
        for d in dirs:
            hit = t.ray_cast(o, tx * d[0] + ty * d[1] + n * d[2], dist)
            if hit[0] is not None: h += 1 - hit[3] / dist * .6
        out[k] = max(.08, 1 - h / S)
    return out[inv]

def _pack(P, N, M, A, UV=None):
    n = np.clip(np.round(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) * 511), -511, 511).astype(np.int32) & 1023; pn = (n[:, 0] | n[:, 1] << 10 | n[:, 2] << 20).astype(np.uint32)
    rec = np.zeros(len(P), np.dtype([("p", "<f4", 3), ("n", "<u4"), ("uv", "<f4", 2), ("c", "u1", 3), ("m", "u1"), ("e", "u1", 4)])); rec["p"] = P; rec["n"] = pn; rec["c"] = M[:, 1:4]; rec["m"] = M[:, 0]; rec["e"][:, 0] = 128; rec["e"][:, 2] = np.clip(A * 255, 0, 255); rec["uv"] = 0 if UV is None else UV
    u, inv = np.unique(rec, return_inverse=True); inv = inv.reshape(-1).astype(np.uint32); tri = inv.reshape(-1, 3); ok = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2]); return u, tri[ok].reshape(-1)

def export(name, objs, lods=(1, .25, .05), dist=(25, 70, 400), collide=False, shadow=True, ao=1.5, ground=True, paint=None, least=None):
    """Writes OUT/name.mdl and returns triangle counts per LOD. paint(P, N, A) -> (n, 3) factors on the vertex tint (dirt in hollows, runs, moss): positions, normals, openness 0..1.
    least(P, N) -> n: how open car paint counts at least; a plate or a handle close to one corner of a large panel would else darken all of it."""
    objs = [o for o in objs if o.type in ("MESH", "CURVE", "FONT", "META", "SURFACE")]; body = b""; counts = []; rad = 0
    for l in lods:
        P, N, M = _gather(l if isinstance(l, (list, tuple)) else objs, 1 if isinstance(l, (list, tuple)) else l); A = _ao(P, N, ao, ground) if ao else np.ones(len(P)); A = A if least is None else np.where(M[:, 0] == IDS["CARPAINT"], np.maximum(A, least(P, N)), A); M = M if paint is None else np.concatenate([M[:, :1], np.clip(np.round(M[:, 1:4] * paint(P, N, A)), 0, 255).astype(np.int32)], 1); v, i = _pack(P, N, M, A); rad = max(rad, float(np.linalg.norm(P, axis=1).max())); body += struct.pack("<ii", len(v), len(i)) + v.tobytes() + i.astype("<u4").tobytes(); counts.append(len(i) // 3)
    d = list(dist) + [1e9] * 3; raw = struct.pack("<iffffii", len(lods), rad, d[0], d[1], d[2], int(collide), int(shadow)) + struct.pack("<i", 0) + body
    raw += b"\0" * (-len(raw) % 32); a = np.frombuffer(raw, np.uint8).reshape(-1, 32); dl = np.diff(a.astype(np.int16), axis=0, prepend=np.zeros((1, 32), np.int16)).astype(np.uint8); os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, name + ".mdl"), "wb").write(struct.pack("<II", len(raw), 32) + zlib.compress(dl.T.tobytes(), 9)); print(f"MODEL {name}: {counts} tris, radius {rad:.2f}, {os.path.getsize(os.path.join(OUT, name + '.mdl')) // 1024} KB", flush=True); return counts

def preview(path, objs=None, cam=None, look=None, res=(900, 900), samples=24, lens=50, shift=0):
    """quick Cycles render for checking a model against reference photos"""
    sc = bpy.context.scene; objs = objs or [o for o in sc.objects if o.type != "CAMERA"]; lo = Vector((1e9,) * 3); hi = -lo
    for o in objs:
        for c in o.bound_box: w = o.matrix_world @ Vector(c); lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    c = (lo + hi) / 2; r = (hi - lo).length / 2; cam = Vector(cam) if cam else c + Vector((-.55, -1, .28)).normalized() * r * 3.1; look = Vector(look) if look else c; cd = bpy.data.cameras.new("c"); shift and (setattr(cd, 'sensor_fit', 'HORIZONTAL'), setattr(cd, 'shift_y', shift)); cd.lens = lens; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); co.location = cam; co.rotation_euler = (look - cam).to_track_quat("-Z", "Y").to_euler(); sc.camera = co
    w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .62, .72, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8; sd = bpy.data.lights.new("s", "SUN"); sd.energy = 3.2; sd.angle = .03; so = bpy.data.objects.new("s", sd); so.rotation_euler = (math.radians(48), 0, math.radians(-38)); sc.collection.objects.link(so)
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = path; sc.view_settings.view_transform = "Filmic"; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(co); bpy.data.objects.remove(so)
