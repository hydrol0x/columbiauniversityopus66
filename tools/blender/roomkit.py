# Furniture and fittings for the rooms behind the windows (rooms.py). Metres; x to the right as seen from the street, y into the room, z up.
import bpy, math, random
from mathutils import Matrix, Vector, noise
R = random.Random(1); _m = {}; _T = [Matrix.Identity(4)]
def reset(seed): R.seed(seed); _m.clear(); _T[:] = [Matrix.Identity(4)]; bpy.ops.wm.read_factory_settings(use_empty=True)
class at:      # with at(x, y, z, turn): what is built inside stands there
    def __init__(s, x, y, z=0, a=0, k=1): s.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(k, 4)
    def __enter__(s): _T.append(_T[-1] @ s.m)
    def __exit__(s, *a): _T.pop()
def mat(col, rough=.6, kind=None, metal=0, scale=1, paint=False, emit=0):      # paint: the program may give this wall another colour; emit: a lamp
    key = (tuple(round(c, 3) for c in col), rough, kind, metal, scale, paint, emit)
    if key in _m: return _m[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; b = N['Principled BSDF']; I = b.inputs; I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; m.pass_index = 1 if paint else 0
    if emit: I['Emission Color'].default_value = (*col, 1); I['Emission Strength'].default_value = emit; I['Base Color'].default_value = (*[min(1, c) for c in col], 1) if kind == 'glow' else (.7, .7, .7, 1); m.pass_index = 2
    if kind and kind != 'glow':
        co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(co.outputs['Object'], mp.inputs[0]); mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; dark = [c * .55 for c in col]; lite = [min(1, c * 1.25) for c in col]; mix.inputs[6].default_value = (*dark, 1); mix.inputs[7].default_value = (*lite, 1); base = mix.outputs[2]
        def ramp(src, a, z, lo=0, hi=1): r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = a; r.inputs[2].default_value = z; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; L.new(src, r.inputs[0]); L.new(r.outputs[0], mix.inputs[0])
        def nz(sc, det, dist=0): t = N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; t.inputs['Distortion'].default_value = dist; L.new(mp.outputs[0], t.inputs[0]); return t
        def brick(w, h, gap, off, a, c, j): t = N.new('ShaderNodeTexBrick'); t.offset = off; I = t.inputs; I['Scale'].default_value = 1; I['Brick Width'].default_value = w; I['Row Height'].default_value = h; I['Mortar Size'].default_value = gap; I['Color1'].default_value = (*a, 1); I['Color2'].default_value = (*c, 1); I['Mortar'].default_value = (*j, 1); L.new(mp.outputs[0], I[0]); return t.outputs[0]
        if kind == 'wood': mp.inputs['Scale'].default_value = (scale, scale * 14, scale * 14); ramp(nz(1.7, 8).outputs[0], .3, .7)
        elif kind == 'planks': base = brick(1.3, .075, .0015, .5, dark, lite, (.02, .015, .01))
        elif kind == 'tile': base = brick(scale, scale, .004 * max(scale, .3), 0, [c * .88 for c in col], [min(1, c * 1.08) for c in col], [c * .45 for c in col])
        elif kind == 'brick': mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); base = brick(.2, .068, .006, .5, [c * .7 for c in col], lite, (.4, .37, .33))
        elif kind == 'check': t = N.new('ShaderNodeTexChecker'); t.inputs['Scale'].default_value = 1 / scale; t.inputs[1].default_value = (*col, 1); t.inputs[2].default_value = (*[c * .12 for c in col], 1); L.new(mp.outputs[0], t.inputs[0]); base = t.outputs[0]
        elif kind == 'stone': mp.inputs['Scale'].default_value = (scale,) * 3; ramp(nz(1.3, 12, 2.2).outputs[0], .35, .65, .35)
        elif kind == 'marble':      # slabs with open joints (rough says how blank), soft clouds and a few thin veins
            t = nz(.9 * scale, 9, .9); v = nz(1.6 * scale, 6, 1.4); ab = N.new('ShaderNodeMath'); ab.operation = 'SUBTRACT'; ab.inputs[1].default_value = .5; L.new(v.outputs[0], ab.inputs[0]); a2 = N.new('ShaderNodeMath'); a2.operation = 'ABSOLUTE'; L.new(ab.outputs[0], a2.inputs[0]); a3 = N.new('ShaderNodeMapRange'); a3.inputs[1].default_value = 0; a3.inputs[2].default_value = .035; a3.inputs[3].default_value = .30; a3.inputs[4].default_value = 0; L.new(a2.outputs[0], a3.inputs[0]); c4 = N.new('ShaderNodeMapRange'); c4.inputs[1].default_value = .3; c4.inputs[2].default_value = .7; c4.inputs[3].default_value = .52; c4.inputs[4].default_value = .82; L.new(t.outputs[0], c4.inputs[0]); a5 = N.new('ShaderNodeMath'); a5.operation = 'SUBTRACT'; L.new(c4.outputs[0], a5.inputs[0]); L.new(a3.outputs[0], a5.inputs[1]); L.new(a5.outputs[0], mix.inputs[0])
        elif kind == 'verd':      # green Connemara marble: clouds from nearly black to moss, torn by many white and pale green veins, wide and hair thin
            mp.inputs['Scale'].default_value = (scale, scale, scale * .55); mp.inputs['Rotation'].default_value = (.5, .35, 0)
            def op(o, a, b): q = N.new('ShaderNodeMath'); q.operation = o; [L.new(x, q.inputs[i]) if hasattr(x, 'node') else setattr(q.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return q.outputs[0]
            def vein(sc, w, s, dist): r = N.new('ShaderNodeMapRange'); L.new(op('ABSOLUTE', op('SUBTRACT', nz(sc, 7, dist).outputs[0], .5), 0), r.inputs[0]); r.inputs[1].default_value = 0; r.inputs[2].default_value = w; r.inputs[3].default_value = s; r.inputs[4].default_value = 0; return r.outputs[0]
            c5 = N.new('ShaderNodeMapRange'); c5.inputs[1].default_value = .35; c5.inputs[2].default_value = .75; c5.inputs[3].default_value = 0; c5.inputs[4].default_value = .16; L.new(nz(2.2, 9, 1.2).outputs[0], c5.inputs[0])
            br_ = op('GREATER_THAN', nz(1.1, 3).outputs[0], .46); L.new(op('MAXIMUM', op('MAXIMUM', op('MULTIPLY', vein(1.3, .022, .85, 2.2), br_), vein(3.4, .016, .42, 1.8)), c5.outputs[0]), mix.inputs[0]); mix.inputs[6].default_value = (*col, 1); mix.inputs[7].default_value = (.46, .52, .44, 1)
        else:      # plaster, cloth: uneven
            mp.inputs['Scale'].default_value = (scale,) * 3; t = nz(60 if kind == 'cloth' else 1.4, 6); ramp(t.outputs[0], 0, 1, .2 if kind == 'cloth' else .45, .8)
            if kind == 'cloth': bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; L.new(t.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], I['Normal'])
        L.new(base, I['Base Color'])
    _m[key] = m; return m
def add(v, f, m, bevel=0, smooth=False):
    me = bpy.data.meshes.new('o'); me.from_pydata([_T[-1] @ Vector(p) for p in v], [], f); me.materials.append(m); me.validate(); me.update(); o = bpy.data.objects.new('o', me); bpy.context.scene.collection.objects.link(o)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2
    if m.pass_index == 2: o.lightgroup = 'lamp'
    return o
F6 = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
def box(x0, x1, y0, y1, z0, z1, m, bevel=0): return add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], F6, m, bevel)
def cbox(x, y, z, w, d, h, m, bevel=0): return box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, m, bevel)
def lathe(prof, m, n=20, smooth=True):      # (radius, z) turned about z
    v = []; f = []
    for r, z in prof: v += [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for j in range(len(prof) - 1): f += [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for k in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]; return add(v, f, m, 0, smooth)
def cyl(x, y, z0, z1, r, m, n=16):
    with at(x, y): return lathe([(r, z0), (r, z1)], m, n, False)
def rod(a, b, r, m, n=8):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); v = [p + r * (math.cos(2 * math.pi * k / n) * u + math.sin(2 * math.pi * k / n) * w) for p in (a, b) for k in range(n)]; return add(v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], m, 0, True)
def ball(x, y, z, r, m, sz=1):
    with at(x, y, z): return lathe([(max(1e-3, r * math.sin(math.pi * k / 12)), -r * sz * math.cos(math.pi * k / 12)) for k in range(13)], m)
def soft(x0, x1, y0, y1, z0, z1, m, r=.05, lump=.012):      # a cushion, a mattress: rounded and a little uneven
    nx, ny = max(4, int((x1 - x0) / .06)), max(4, int((y1 - y0) / .06)); v = []; s = R.random() * 99
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny; e = min(x - x0, x1 - x, y - y0, y1 - y); k = min(1, e / r); h = math.sqrt(max(0, 1 - (1 - k) ** 2)); v.append((x, y, z0 + (z1 - z0) * (.35 + .65 * h) + lump * 2 * noise.noise((x * 5 + s, y * 5, 0)) + lump * noise.noise((x * 13, y * 13 + s, 3))))
    f = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    ring = [i for i in range(nx + 1)] + [j * (nx + 1) + nx for j in range(1, ny + 1)] + [ny * (nx + 1) + i for i in range(nx - 1, -1, -1)] + [j * (nx + 1) for j in range(ny - 1, 0, -1)]; b = len(v); v += [(v[i][0], v[i][1], z0) for i in ring]; n = len(ring); f += [(ring[k], b + k, b + (k + 1) % n, ring[(k + 1) % n]) for k in range(n)]; return add(v, f, m, 0, True)
# ---- colours
OAK, WALNUT, PINE, MAHOG = (.42, .26, .13), (.16, .085, .045), (.62, .44, .25), (.20, .075, .035); STEEL, BLACK, WHITE = (.55, .56, .57), (.015, .015, .017), (.80, .79, .76)
def wood(c, r=.45): return mat(c, r, 'wood')
def cloth(c): return mat(c, .95, 'cloth')
def metal(c=STEEL, r=.35): return mat(c, r, None, 1)
def lamp(c, e): return mat(c, .5, emit=e)
def aglow(c, e):      # something bright that is still a thing and not a lamp: coloured glass, a lit sign
    m = mat(c, .3, 'glow', emit=e); m.pass_index = 0; return m
WARM, SOFT, COOL, NEUT = (1, .62, .30), (1, .74, .46), (.86, .96, 1), (1, .90, .74)
BOOKS = [(.30, .05, .04), (.06, .10, .22), (.05, .14, .09), (.45, .36, .22), (.55, .52, .46), (.10, .08, .08), (.35, .18, .07), (.60, .45, .12), (.16, .16, .20), (.70, .68, .64), (.12, .24, .32), (.24, .03, .08)]
_shades = {}
def spine():      # colours of book backs, few enough to share their materials
    c = R.choice(BOOKS); k = R.choice((.7, .85, 1, 1.2)); return mat(tuple(a * k for a in c), .6)
# ---- things
def books(x0, x1, y, z, h, depth=.17, fill=.95):      # a row of books from x0 to x1, their backs towards -y; one mesh for each colour
    x = x0; by = {}
    while x < x1 - .02:
        if R.random() > fill: x += R.uniform(.05, .25); continue
        run = R.randint(2, 7) if R.random() < .3 else 1; m = spine(); t = R.uniform(.018, .05); hh = h * R.uniform(.66, .95); dd = depth * R.uniform(.75, 1)
        for _ in range(run):
            if x + t > x1: break
            by.setdefault(m, []).append((x, x + t * .95, y + (.19 - dd) * .3, y + dd, z, z + hh)); x += t
    for m, L in by.items():
        v = []; f = []
        for a, b, c, d, e, g in L: n = len(v); v += [(a, c, e), (b, c, e), (b, d, e), (a, d, e), (a, c, g), (b, c, g), (b, d, g), (a, d, g)]; f += [tuple(n + i for i in q) for q in F6]
        add(v, f, m)
def bookcase(w=1.0, h=2.1, d=.30, m=None, n=6, fill=.93, stuff=.12):      # its back at y = d, open towards -y
    m = m or wood(WALNUT); box(0, .025, 0, d, 0, h, m); box(w - .025, w, 0, d, 0, h, m); box(0, w, d - .012, d, 0, h, m); step = (h - .08) / n; box(0, w, .01, d, 0, .07, m)
    for k in range(n + 1): z = .07 + k * step; box(.02, w - .02, .005, d, z - .012, z + .012, m)
    for k in range(n):
        z = .082 + k * step
        if R.random() < stuff:
            for q in range(R.randint(1, 3)): cbox(.15 + q * .26, d * .45, z, R.uniform(.1, .22), .2, step * R.uniform(.3, .75), mat(R.choice(BOOKS + [WHITE, WHITE, (.4, .3, .2)]), .6), .004)
        else: books(.035, w - .035, .035, z, step - .03, .2, fill)
def desk(w=1.4, d=.7, m=None, h=.74, leg=None, drawers=True):
    m = m or wood(OAK); leg = leg or m; box(0, w, 0, d, h - .035, h, m, .004)
    for x in (.03, w - .07): box(x, x + .04, .04, d - .04, 0, h - .035, leg)
    box(.06, w - .06, d - .06, d - .04, .3, h - .035, leg)
    if drawers:
        for k in range(3): box(w - .46, w - .08, .03, .06, .08 + k * .205, .27 + k * .205, m, .004); box(w - .32, w - .22, .015, .03, .17 + k * .205, .185 + k * .205, metal())
def monitor(x, y, z=.74, a=0, w=.54):
    with at(x, y, z, a): k = mat(BLACK, .4); cbox(0, 0, 0, .24, .18, .012, k); cbox(0, .02, 0, .05, .02, .2, k); box(-w / 2, w / 2, -.012, .012, .11, .11 + w * .6, k, .004); box(-w / 2 + .01, w / 2 - .01, -.0135, -.013, .12, .10 + w * .6, mat((.02, .022, .027), .15)); cbox(0, -.25, 0, .42, .13, .02, k, .004)
def clutter(w, d, z=.74, n=8):      # papers, books, cups
    for _ in range(n):
        x, y = R.uniform(.12, w - .12), R.uniform(.1, d - .1); q = R.random()
        with at(x, y, z, R.uniform(-25, 25)):
            if q < .5: cbox(0, 0, 0, .21, .29, R.choice([.002, .006, .02, .05]), mat((.78, .77, .73), .8))
            elif q < .75:
                h = 0
                for _ in range(R.randint(1, 5)): t = R.uniform(.015, .04); cbox(R.uniform(-.01, .01), 0, h, R.uniform(.14, .2), R.uniform(.2, .27), t, spine()); h += t
            elif q < .9: lathe([(.034, 0), (.04, .1)], mat(R.choice([WHITE, (.1, .2, .4), (.5, .1, .08), (.05, .05, .05)]), .3), 14)
            else: lathe([(.04, 0), (.045, .11)], mat((.1, .1, .11), .5), 14); [rod((0, 0, .02), (R.uniform(-.05, .05), R.uniform(-.05, .05), .2), .004, spine()) for _ in range(5)]
def taskchair(c=(.05, .05, .06), a=0):      # looks towards +y at a = 0
    with at(0, 0, 0, a):
        k = mat(BLACK, .4); [rod((0, 0, .09), (.28 * math.cos(q * 1.2566), .28 * math.sin(q * 1.2566), .05), .018, k) for q in range(5)]; cyl(0, 0, .08, .42, .025, metal()); soft(-.24, .24, -.24, .24, .42, .52, cloth(c), .08, .004); rod((0, -.22, .44), (0, -.27, .72), .02, k); box(-.22, .22, -.29, -.25, .60, 1.02, cloth(c), .03)
        for s in (-1, 1): box(s * .27 - .025, s * .27 + .025, -.12, .14, .64, .665, k, .008); rod((s * .27, 0, .45), (s * .27, 0, .65), .012, k)
def chair(m=None, seat=None, a=0):      # plain wooden chair, looks towards +y
    m = m or wood(OAK)
    with at(0, 0, 0, a):
        box(-.21, .21, -.20, .22, .43, .455, seat or m, .008); [rod((sx * .18, sy, 0), (sx * .175, sy * .95, .44), .016, m) for sx in (-1, 1) for sy in (.18, -.18)]; [rod((s * .18, -.18, .44), (s * .19, -.25, .86), .014, m) for s in (-1, 1)]; box(-.20, .20, -.255, -.235, .72, .87, m, .006); [rod((x, -.2, .45), (x, -.245, .73), .007, m) for x in (-.1, 0, .1)]
def tabletchair(c=(.10, .16, .30), a=0):      # a lecture chair with a writing board
    with at(0, 0, 0, a):
        s = metal(); [rod((x, y, 0), (x, y * .9, .44), .011, s) for x in (-.2, .2) for y in (-.2, .2)]; box(-.22, .22, -.2, .2, .43, .455, mat(c, .45), .01); box(-.21, .21, -.235, -.215, .56, .84, mat(c, .45), .01); [rod((x, -.2, .44), (x, -.225, .8), .011, s) for x in (-.18, .18)]; box(.08, .38, .06, .40, .68, .70, mat((.62, .50, .34), .4), .01); rod((.24, .1, .44), (.24, .1, .68), .011, s)
def door(x, y, w=.92, h=2.1, a=0, m=None, frame=None, glass=False, knob=1):
    m = m or wood(OAK); fr = frame or mat(WHITE, .5)
    with at(x, y, 0, a):
        box(-w / 2 - .09, -w / 2, -.03, .02, 0, h + .09, fr, .004); box(w / 2, w / 2 + .09, -.03, .02, 0, h + .09, fr, .004); box(-w / 2, w / 2, -.03, .02, h, h + .09, fr, .004); box(-w / 2 + .004, w / 2 - .004, -.006, .02, .005, h - .004, m)
        if glass: box(-w / 2 + .13, w / 2 - .13, -.010, -.006, 1.0, h - .16, mat((.03, .035, .04), .08))
        else: [box(-w / 2 + .12, w / 2 - .12, -.012, -.006, z0, z1, m, .004) for z0, z1 in ((.18, .85), (1.0, h - .16))]
        ball(knob * (w / 2 - .07), -.045, 1.0, .028, metal((.7, .55, .28)))
def board(x, y, z, w, h, a=0, c=(.03, .075, .055), chalk=True, frame=None):      # chalkboard or whiteboard, written on
    with at(x, y, z, a):
        f = frame or wood(OAK); box(-w / 2 - .04, w / 2 + .04, -.015, 0, -.04, h + .04, f, .004); box(-w / 2, w / 2, -.018, -.014, 0, h, mat(c, .55, 'plaster', scale=1.5)); box(-w / 2, w / 2, -.07, -.015, -.06, -.04, f); ink = [(.75, .76, .74)] if chalk else [(.03, .05, .2), (.3, .03, .03), (.02, .02, .03)]
        for _ in range(int(w * 5)):
            u, v = R.uniform(-w / 2 + .1, w / 2 - .5), R.uniform(.1, h - .12); im = mat(R.choice(ink), .9)
            for k in range(R.randint(4, 14)):
                if u + k * .035 > w / 2 - .1: break
                p = Vector((u + k * .035, -.0195, v + R.uniform(-.02, .02))); rod(p, p + Vector((R.uniform(-.015, .03), 0, R.uniform(-.03, .04))), .0025, im, 4)
def pinboard(x, y, z, w, h, a=0, n=9, back=(.40, .27, .15)):
    with at(x, y, z, a):
        box(-w / 2, w / 2, -.02, 0, 0, h, cloth(back), .004)
        for _ in range(n): pw, ph = R.choice([(.2, .28), (.28, .4), (.2, .28), (.13, .18)]); u, v = R.uniform(-w / 2 + pw / 2, w / 2 - pw / 2), R.uniform(0, max(.01, h - ph)); c = R.choice([WHITE, WHITE, (.7, .6, .2), (.55, .2, .15), (.2, .35, .55), (.4, .6, .5)]); box(u - pw / 2, u + pw / 2, -.024 - R.random() * .004, -.02, v, v + ph, mat(c, .7)); box(u - pw * .35, u + pw * .35, -.0295, -.028, v + ph * .55, v + ph * .85, mat(tuple(k * .35 for k in c), .7))
def picture(x, y, z, w, h, a=0, frame=None, pal=None):      # a framed print of blocks and bands of our own making
    with at(x, y, z, a):
        box(-w / 2, w / 2, -.025, 0, 0, h, frame or mat(BLACK, .4), .003); box(-w / 2 + .02, w / 2 - .02, -.027, -.025, .02, h - .02, mat((.75, .73, .68), .7)); pal = pal or R.choice([[(.10, .16, .30), (.6, .4, .2), (.5, .5, .45)], [(.45, .10, .06), (.7, .5, .2), (.08, .08, .1)], [(.15, .28, .2), (.55, .58, .5), (.25, .2, .12)], [(.12, .12, .13), (.35, .35, .36), (.6, .6, .6)]]); ww, hh = w * .78, h * .78; z0 = h * .11
        for k in range(R.randint(2, 6)): u0, u1 = sorted((R.uniform(-ww / 2, ww / 2), R.uniform(-ww / 2, ww / 2))); v0, v1 = sorted((R.uniform(0, hh), R.uniform(0, hh))); box(u0, u1, -.0275 - k * .0004, -.027, z0 + v0, z0 + v1, mat(R.choice(pal), .7))
def plant(h=.9, pot=(.35, .17, .10), leaf=(.05, .13, .035), n=26, r=.35, blade=False):
    lathe([(h * .11, 0), (h * .15, h * .26), (h * .13, h * .26)], mat(pot, .6)); v = []; f = []
    for k in range(n):
        a = R.uniform(0, 6.283); e = R.uniform(.35, 1.35); l = h * R.uniform(.4, .8); w = l * (.05 if blade else .17); z = h * R.uniform(.22, .5); p = Vector((0, 0, z)); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); s = Vector((-math.sin(a), math.cos(a), 0)); b = len(v)
        for j in range(6): t = j / 5; q = p + d * l * t * (r / .35) + Vector((0, 0, -l * .35 * t * t)); ww = w * math.sin(math.pi * min(1, .06 + t * .97)) + .002; v += [tuple(q - s * ww), tuple(q + s * ww)]
        f += [(b + 2 * j, b + 2 * j + 1, b + 2 * j + 3, b + 2 * j + 2) for j in range(5)]
    add(v, f, mat(leaf, .4), 0, True)
def sofa(w=1.9, c=(.22, .23, .26), a=0, d=.88, seats=3):      # its back at y = 0, one looks towards -y
    with at(0, 0, 0, a):
        m = cloth(c); box(-w / 2, w / 2, -d, -.02, .12, .30, m, .03); box(-w / 2, w / 2, -.22, 0, .12, .80, m, .05); [box(s * (w / 2 - .09) - .09, s * (w / 2 - .09) + .09, -d, -.02, .12, .60, m, .05) for s in (-1, 1)]; s = (w - .38) / seats
        for k in range(seats): x = -w / 2 + .19 + k * s; soft(x + .01, x + s - .01, -d + .02, -.20, .30, .46, m, .06, .006); box(x + .02, x + s - .02, -.34, -.20, .44, .82, m, .06)
        [cbox(sx * (w / 2 - .1), -d + .08 if sy else -.1, 0, .05, .05, .12, wood(WALNUT)) for sx in (-1, 1) for sy in (0, 1)]
        if w > 1.2: [cbox(R.uniform(-w / 2 + .35, w / 2 - .35), -.42, .46, .4, .14, .38, cloth(R.choice([(.5, .2, .1), (.55, .5, .4), (.1, .2, .3), (.5, .4, .1)])), .06) for _ in range(R.randint(1, 3))]
def bed(w=.95, l=2.0, c=(.35, .40, .50), a=0, frame=None):      # head at y = 0, foot towards -y
    with at(0, 0, 0, a):
        m = frame or wood(PINE); box(-w / 2 - .03, w / 2 + .03, -.04, 0, 0, .95, m, .01); box(-w / 2 - .03, w / 2 + .03, -l - .06, -l - .02, 0, .55, m, .01); [box(s * (w / 2 + .01) - .015, s * (w / 2 + .01) + .015, -l, 0, .25, .40, m) for s in (-1, 1)]
        soft(-w / 2, w / 2, -l, -.04, .32, .54, mat((.75, .75, .74), .9), .05, .004); soft(-w / 2 - .06, w / 2 + .06, -l + .02, -.55, .40, .64, cloth(c), .10, .05); soft(-w / 2 + .1, w / 2 - .1, -.5, -.08, .52, .68, mat((.78, .78, .77), .9), .12, .02)
def shade(x, y, z, r=.17, h=.22, e=9, c=SOFT, taper=.72):      # a cloth shade, lit from inside, its foot at z
    with at(x, y, z): lathe([(r, 0), (r * taper, h)], lamp(c, e), 24)
def floorlamp(x, y, h=1.6, e=9, c=WARM): k = metal((.1, .09, .08)); cyl(x, y, 0, .025, .14, k); rod((x, y, .02), (x, y, h - .15), .012, k); shade(x, y, h - .22, .2, .26, e, c)
def bust(x, y, z, m, h=.95):      # a helmeted goddess, looking towards -y: simple bodies melted into one and smoothed
    s = h / .95; parts = []
    def e(p, r, rx=0, rz=0): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, location=(0, 0, 0)); o = bpy.context.object; o.data.transform(Matrix.Translation(Vector(p)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Diagonal((*r, 1))); parts.append(o)
    e((0, .01, .05), (.105, .095, .06)); e((0, .01, .15), (.125, .10, .13)); e((0, .02, .27), (.185, .115, .13)); e((0, .02, .345), (.13, .088, .085)); e((0, .01, .47), (.062, .066, .13))
    for q in (-1, 1): [e((q * (.05 + .034 * i), .025, .405 - .0032 * i * i), (.062, .070 - .003 * i, .056)) for i in range(6)]      # shoulders falling away from the neck
    for j in range(5):      # the cloak hangs in curves from shoulder to shoulder, each lower and wider than the last
        for i in range(25): u = (i - 12) / 12; e((u * (.115 + .017 * j), -.075 - .032 * math.cos(u * 1.4) + .055 * u * u - .004 * j, .385 - .012 * j - (.045 + .034 * j) * (1 - u * u)), (.017, .013, .011))
    e((0, .0, .635), (.080, .098, .105)); e((0, -.035, .575), (.055, .062, .058)); e((0, -.100, .625), (.0125, .022, .036), -.25); e((0, -.084, .665), (.058, .022, .014)); e((0, -.092, .580), (.024, .014, .009)); e((0, -.082, .548), (.022, .020, .018)); [e((q * .036, -.074, .612), (.022, .020, .024)) for q in (-1, 1)]
    [e((q * .078, .03, .56 - .035 * i), (.026, .040, .034)) for q in (-1, 1) for i in range(4)]
    e((0, .022, .705), (.098, .128, .092), -.35); e((0, -.075, .728), (.076, .052, .022), .5); [e((0, .02 + .135 * math.sin(a), .70 + .135 * math.cos(a)), (.017, .036, .034), -a) for a in [-.55 + .2 * i for i in range(14)]]
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); o = bpy.context.object
    q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .0065; q.use_smooth_shade = True; q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = 5
    o.data.materials.clear(); o.data.materials.append(m); o.matrix_world = _T[-1] @ Matrix.Translation((x, y, z)) @ Matrix.Scale(s, 4); return o
def tablelamp(x, y, z, e=9, c=WARM, k=1):
    with at(x, y, z, 0, k): lathe([(.07, 0), (.075, .02), (.02, .05), (.06, .14), (.05, .22), (.012, .28), (.012, .34)], mat(R.choice([(.6, .55, .45), (.1, .2, .25), (.3, .1, .06)]), .25)); shade(0, 0, .29, .16, .2, e, c)
def tube(x, y, z, l=1.2, e=22, c=COOL, along='x', top=None):      # a hung fluorescent fitting
    with at(x, y, 0, 0 if along == 'x' else 90):
        if top: [rod((s * l * .35, 0, z), (s * l * .35, 0, top), .005, metal()) for s in (-1, 1)]
        box(-l / 2, l / 2, -.10, .10, z + .02, z + .07, mat((.75, .75, .73), .5), .01); box(-l / 2 + .01, l / 2 - .01, -.095, .095, z - .035, z + .02, lamp(c, e), .02)
def troffer(x, y, z, w=.6, l=1.2, e=18, c=COOL, cells=3): box(x - w / 2 - .02, x + w / 2 + .02, y - l / 2 - .02, y + l / 2 + .02, z - .012, z, mat((.78, .78, .77), .5)); box(x - w / 2, x + w / 2, y - l / 2, y + l / 2, z - .016, z - .013, lamp(c, e)); [box(x - w / 2 + w * k / cells - .006, x - w / 2 + w * k / cells + .006, y - l / 2, y + l / 2, z - .026, z - .012, mat((.7, .7, .69), .4)) for k in range(1, cells)]
def downlight(x, y, z, e=60, c=NEUT, r=.07):
    with at(x, y, z): lathe([(r + .02, -.004), (r + .02, 0)], mat((.7, .7, .7), .4)); lathe([(r, -.007), (r, -.005)], lamp(c, e))
def unseen(o): o.visible_camera = False; return o      # gives light and stands in mirrors; the program draws it itself (globes in shaders/rooms.glsl)
def globe(x, y, z, r=.16, e=14, c=SOFT, top=3, own=False): g = metal((.35, .25, .12)); rod((x, y, z + r), (x, y, top), .008, g); cyl(x, y, z + r * .9, z + r * 1.25, r * .4, g); (unseen if own else (lambda o: o))(ball(x, y, z, r, lamp(c, e))); cyl(x, y, top - .03, top, .07, g)
def chandelier(x, y, z, r=.42, n=6, e=16, top=3, c=WARM):
    g = metal((.45, .32, .14)); rod((x, y, z), (x, y, top), .012, g); ball(x, y, z, .06, g); ball(x, y, z + .22, .045, g)
    for k in range(n): a = 6.283 * k / n; p = (x + r * math.cos(a), y + r * math.sin(a)); m = (x + r * .55 * math.cos(a), y + r * .55 * math.sin(a)); rod((x, y, z), (*m, z - .08), .009, g); rod((*m, z - .08), (*p, z + .02), .009, g); cyl(*p, z + .02, z + .10, .011, mat((.8, .76, .65), .5)); ball(*p, z + .14, .035, lamp(c, e * 3), 1.4)
def radiator(x, y, w=1.0, h=.62, a=0):
    with at(x, y, 0, a): m = mat((.66, .65, .61), .45); [box(-w / 2 + k * .06, -w / 2 + k * .06 + .045, -.2, -.05, .08, h, m, .015) for k in range(int(w / .06))]
def cabinet(x, y, w=.46, h=1.32, a=0, c=(.42, .42, .40), n=4):      # filing cabinet
    with at(x, y, 0, a):
        m = mat(c, .45); box(-w / 2, w / 2, -.6, 0, 0, h, m, .004)
        for k in range(n): box(-w / 2 + .012, w / 2 - .012, -.615, -.6, .03 + k * (h - .04) / n, .015 + (k + 1) * (h - .04) / n, m, .003); box(-.06, .06, -.632, -.615, (k + .68) * (h - .04) / n, (k + .72) * (h - .04) / n, metal())
def table(w, d, h=.75, m=None, leg=None, t=.035): m = m or wood(OAK); box(-w / 2, w / 2, -d / 2, d / 2, h - t, h, m, .006); [cbox(sx * (w / 2 - .07), sy * (d / 2 - .07), 0, .05, .05, h - t, leg or m) for sx in (-1, 1) for sy in (-1, 1)]
def rug(x0, x1, y0, y1, c, c2):
    box(x0, x1, y0, y1, .001, .012, cloth(c)); box(x0 + .12, x1 - .12, y0 + .12, y1 - .12, .012, .014, cloth(c2)); box(x0 + .2, x1 - .2, y0 + .2, y1 - .2, .014, .016, cloth(c)); nx, ny = max(2, int((x1 - x0) / .45)), max(2, int((y1 - y0) / .45))
    for i in range(nx):
        for j in range(ny):
            with at(x0 + .32 + (x1 - x0 - .64) * i / (nx - 1), y0 + .32 + (y1 - y0 - .64) * j / (ny - 1), 0, 45): cbox(0, 0, .016, .13, .13, .002, cloth(c2 if (i + j) % 2 else (.5, .42, .28)))
def exitsign(x, y, z, a=0):
    with at(x, y, z, a): box(-.16, .16, -.05, 0, 0, .2, mat((.7, .7, .68), .5), .004); s = lamp((1, .05, .03), 5); [box(-.12 + k * .062, -.075 + k * .062, -.054, -.05, .05, .15, s) for k in range(4)]
def extinguisher(x, y):
    with at(x, y, .9): lathe([(.055, 0), (.06, .02), (.06, .36), (.02, .43), (.02, .47)], mat((.5, .02, .02), .35), 14)
# ---- the shell
def shell(W, D, H, wall, floor, ceil, base=.12, crown=0, trim=None, wall2=None, glazed=.4):
    t = trim or mat(WHITE, .5); w2 = wall2 or wall
    add([(0, D, 0), (W, D, 0), (W, D, H), (0, D, H)], [(0, 1, 2, 3)], wall); add([(0, 0, 0), (0, D, 0), (0, D, H), (0, 0, H)], [(0, 1, 2, 3)], w2); add([(W, 0, 0), (W, D, 0), (W, D, H), (W, 0, H)], [(3, 2, 1, 0)], w2); add([(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)], [(0, 1, 2, 3)], floor); add([(0, 0, H), (W, 0, H), (W, D, H), (0, D, H)], [(3, 2, 1, 0)], ceil)
    if base: box(0, W, D - .018, D, 0, base, t); box(0, .018, 0, D, 0, base, t); box(W - .018, W, 0, D, 0, base, t)
    if crown: box(0, W, D - crown, D, H - crown, H, t, crown * .3); box(0, crown, 0, D, H - crown, H, t, crown * .3); box(W - crown, W, 0, D, H - crown, H, t, crown * .3)
    o = add([(0, -.02, 0), (W, -.02, 0), (W, -.02, H), (0, -.02, H)], [(0, 1, 2, 3)], mat((.6 * (1 - glazed), .58 * (1 - glazed), .54 * (1 - glazed)), .8)); o.visible_camera = False      # the wall one looks through
def paint(c): return mat(c, .85, 'plaster', paint=True)
def tiles(c=(.68, .68, .66), s=.6): return mat(c, .85, 'tile', scale=s)
