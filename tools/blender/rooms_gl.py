# The pictures of rooms.py drawn by Eevee through OpenGL, for a machine without a working Cycles card: xvfb-run blender -b -P tools/blender/rooms_gl.py -- OUTDIR NAME ... Light thrown back by walls is guessed with wide weak lamps; beside Cycles the class room is hard to tell apart. Same files: NAME.{lamp,day,alb,nrm,z,mat}0001.exr, NAME.txt
import sys, os, math, json; T=os.environ.get('TOOLS') or os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
A0 = sys.argv; sys.argv = ['x', '--']; import bpy, rooms, roomkit; from mathutils import Vector; sys.argv = A0
a = [x for x in sys.argv[sys.argv.index('--') + 1:]]; out = a[0]; os.makedirs(out, exist_ok=True)
for n in [x for x in a[1:] if '/' not in x]:
    roomkit.reset(sum(ord(c) * (k + 3) for k, c in enumerate(n))); small = n in rooms.SMALL; W, D, H = {**rooms.ROOMS, **rooms.SMALL}[n](); S = bpy.context.scene; bpy.context.view_layer.update()
    for o in bpy.data.objects: o.hide_render = not o.visible_camera
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); f = 1.25 * D; co.location = (W / 2, -f, H / 2); co.rotation_euler = (math.pi / 2, 0, 0); cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = 36 * f / W; cam.clip_end = 200; S.camera = co
    rx, ry = (512 if small else 1024), 512; S.render.resolution_x, S.render.resolution_y = rx, ry; ay = (H / ry) / (W / rx); S.render.pixel_aspect_x, S.render.pixel_aspect_y = (1, ay) if ay >= 1 else (1 / ay, 1)
    # lamps: every shining thing gets a light of its strength before it
    def light(kind, loc, e, col, size, rot=(0, 0, 0), sy=None):
        L = bpy.data.lights.new('l', kind); L.energy = e; L.color = col; L.use_contact_shadow = False; o = bpy.data.objects.new('l', L); o.location = loc; o.rotation_euler = rot; S.collection.objects.link(o)
        if kind == 'AREA': L.shape = 'RECTANGLE'; L.size, L.size_y = size, sy or size
        else: L.shadow_soft_size = size
        L.specular_factor = .3; return o
    glow = [o for o in list(bpy.data.objects) if o.type == 'MESH' and o.data.materials and o.data.materials[0].pass_index == 2]; lit = []; tot = [0, 0, 0]
    for o in glow:
        I = o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs; e = I['Emission Strength'].default_value; col = tuple(I['Emission Color'].default_value)[:3]; area = sum(p.area for p in o.data.polygons); v = [o.matrix_world @ q.co for q in o.data.vertices]; lo = Vector(map(min, *v)); hi = Vector(map(max, *v)); c = (lo + hi) / 2; s = hi - lo; P = math.pi * area * e
        if P < .12: continue
        tot = [t + P * q for t, q in zip(tot, col)]
        if s.z < .06 and max(s.x, s.y) > .12: lit.append(light('AREA', (c.x, c.y, lo.z - .015), P, col, max(s.x, .05), sy=max(s.y, .05)))
        elif s.y < .03: lit.append(light('AREA', (c.x, lo.y - .02, c.z), P, col, max(s.x, .05), (-math.pi / 2, 0, 0), max(s.z, .05)))
        else: lit.append(light('POINT', (c.x, c.y, c.z if s.z > .5 else lo.z - .03), P, col, max(s.x, .04)))
    m = max(tot) or 1; tone = tuple(t / m for t in tot)
    # what the walls throw back: wide weak lamps on floor and ceiling without shadows
    def fill(p, col):
        q = []
        for y in (.2, .5, .8):
            for z, r in ((.25, math.pi), (H - .15, 0)): o = light('AREA', (W / 2, D * y, z), p / (4 if z < 1 else 7), col, W * .9, (r, 0, 0), D * .3); o.data.use_shadow = False; o.data.specular_factor = 0; q.append(o)
        for y in (-.3, D * .35): o = light('AREA', (W / 2, y, H * .5), p * .16, col, W * .9, (math.pi / 2, 0, 0), H * .8); o.data.use_shadow = False; o.data.specular_factor = 0; q.append(o)      # what faces the street
        return q
    back = fill(.55 * m, tone); day = [light('AREA', (W / 2, .01, H * .56), 10 * W * H, (.92, .97, 1), W * .92, (math.pi / 2, 0, 0), H * .62)]; day += fill(2.4 * W * H, (.95, .97, 1)); print('LIGHTS', n, len(lit), round(m, 1), flush=True)
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; S.world = w; S.render.engine = 'BLENDER_EEVEE'; E = S.eevee; E.taa_render_samples = 96; E.use_gtao = True; E.gtao_distance = .8; E.gtao_factor = 1.3; E.use_soft_shadows = True; E.shadow_cube_size = '512'; E.use_shadow_high_bitdepth = True; E.light_threshold = .002; E.use_ssr = True; E.use_ssr_refraction = False
    S.view_settings.view_transform = 'Raw'; F = S.render.image_settings; F.file_format = 'OPEN_EXR'; F.color_depth = '16'; F.color_mode = 'RGB'; F.exr_codec = 'ZIP'
    def shot(tag): S.render.filepath = f'{out}/{n}.{tag}0001.exr'; bpy.ops.render.render(write_still=True)
    def show(L, on): 
        for o in L: o.hide_render = not on
    show(day, False); shot('lamp'); show(day, True); show(lit + back, False); keep = {}
    for M in bpy.data.materials:
        if M.pass_index == 2: q = M.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; keep[M.name] = q.default_value; q.default_value = 0
    shot('day')
    # depth and marks without smoothing of edges
    E.taa_render_samples = 1; S.render.filter_size = 0; E.use_gtao = False; E.use_ssr = False; show(day, False)
    def paint(tag, node):      # every material shows one value
        for M in bpy.data.materials:
            if not M.use_nodes: continue
            N = M.node_tree.nodes; q = N.get('Q') or N.new('ShaderNodeEmission'); q.name = 'Q'; O = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); node(M, N, M.node_tree.links, q); M.node_tree.links.new(q.outputs[0], O.inputs[0])
        shot(tag)
    def zed(M, N, L, q): c = N.new('ShaderNodeCameraData'); L.new(c.outputs['View Z Depth'], q.inputs[0])
    def mark(M, N, L, q): [L.remove(k) for k in list(q.inputs[0].links)]; q.inputs[0].default_value = (M.pass_index,) * 3 + (1,)
    def alb(M, N, L, q):
        i = N['Principled BSDF'].inputs['Base Color']; [L.remove(k) for k in list(q.inputs[0].links)]
        if i.links: L.new(i.links[0].from_socket, q.inputs[0])
        else: q.inputs[0].default_value = i.default_value
    def nrm(M, N, L, q): g = N.new('ShaderNodeNewGeometry'); [L.remove(k) for k in list(q.inputs[0].links)]; L.new(g.outputs['Normal'], q.inputs[0])
    paint('mat', mark); paint('alb', alb); paint('nrm', nrm); paint('z', zed); open(f'{out}/{n}.txt', 'w').write(f'{W} {D} {H}\n'); print('DONE', n, flush=True)
