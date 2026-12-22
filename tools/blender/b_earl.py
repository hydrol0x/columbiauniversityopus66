"""Carved and cast parts of Earl Hall, sized from the 1903 Library of Congress view (camera resected on the surveyed corners, 1 px = 1.1 cm):
   blender -b --python tools/blender/b_earl.py -- assets/models [names] [--shot DIR]
  earl_acro   shell on running scrolls over the ridge of the porch, foot on the apex, its wings follow the slopes
  earl_crest  shell and scrolls lying on the cornice of the campus door, back plane at y = 0
  earl_lamp   bronze standard with five globes on the cheek walls of the steps
  earl_name   the name on the frieze        earl_text   the dedication over the door in its four lines (both centred on the origin, letters stand 3 mm proud)"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ["ONLY"] = "-"
from sculptlib import *
import ornaments as orn, glyphs, bpy
from ornaments import spiral_relief
FONT_ = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"); SL = .378
def new(m="LIMESTONE", t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b
def petal(b, base, ang, l, w, h, n=5, y0=0.):
    """petal with a central ridge on the plane y = y0, ang from +X in the XZ plane (ornaments.lobe winds the other way round and is culled when seen from the front)"""
    a = math.radians(ang); t = np.linspace(0, 1, n); d = V(math.cos(a), 0, math.sin(a)); s = V(-math.sin(a), 0, math.cos(a)); p = V(base[0], y0, base[1]) + d * (t * l)[:, None]; wd = w * np.sin(np.clip(.12 + .80 * t ** 1.3, 0, 1) * PI) ** .8 * .5; wd[-1] = .001; hh = h * (.55 + .45 * np.sin(t * PI * .9)); hh[-1] *= .5; Y = V(0, -1, 0)
    F = np.stack([p + s * wd[:, None], p + s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None] * .35 + Y * hh[:, None], p - s * wd[:, None]], 1); b.grid(F, flip=True); b.grid(F * [1, 0, 1] + [0, y0 + .05, 0])
def palmette(b, c, r, h, y0, lod, n=9, span=200):
    """fan of petals on a smaller half disc; c is the foot of the fan"""
    m = 14 if lod == 0 else 8; a = np.radians(np.linspace(-span / 2, span / 2, m + 1)); q = r * .74; b.extrude([(c[0] + q * math.sin(t) * .92, c[1] + r * .22 + q * .78 * math.cos(t)) for t in a][::-1], y0, y0 + .10, 0); k = n if lod < 2 else 5
    for i in range(k): t = lerp(-span / 2, span / 2, (i + .5) / k); g = math.radians(90 - t); petal(b, (c[0] + r * .10 * math.cos(g), c[1] + r * .22 + r * .10 * math.sin(g)), 90 - t, r * (.88 - .10 * abs(t) / 100), r * 2.3 / k, h, (6, 4, 3)[lod], y0 - .004)
def scroll(b, c, r, l, sgn, y0, h=.05):
    if l == 0: spiral_relief(b, c, r, 1.35, r * .42, h, 16, 200 if sgn > 0 else -20, sgn, y0)
    b.ball((c[0], y0 - h * .4, c[1]), (r * .30, h * 1.1, r * .30), (10, 6, 4)[l], (4, 3, 2)[l])
def disk(b, c, r, y0, y1, n): b.extrude([(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in 2 * PI * np.arange(n) / n], y0, y1, .012 if n > 8 else 0)
def acro(l):
    b = new(); n = (18, 10, 6)[l]; m = (16, 8, 4)[l]
    for s in (1, -1):
        x = np.linspace(0, .98, m + 1); top = .27 - .30 * x - .07 * np.sin(np.clip((x - .30) / .68, 0, 1) * 2 * PI) - .04 * x; top = np.maximum(top, -SL * x + .055); P = [(s * a, -SL * a - .04) for a in x] + [(s * a, z) for a, z in zip(x[::-1], top[::-1])]; b.extrude(P if s > 0 else P[::-1], -.06, .16, .0)
        for c, r in (((s * .30, .115), .165), ((s * .60, -.085), .125), ((s * .86, -.215), .085)): disk(b, c, r, -.085, .16, n); scroll(b, c, r * .92, l, s, -.085, .045)
        if l < 2:
            for a, L, w in ((150, .16, .09), (115, .13, .07), (40, .15, .07)): petal(b, (s * .48, .02), a if s > 0 else 180 - a, L, w, .05, 4 if l == 0 else 3, -.06)
    b.extrude([(-.22, -.05), (.22, -.05), (.17, .24), (-.17, .24)], -.10, .16, .015); palmette(b, (0, .20), .58, .075, -.07, l, 9, 205)
    if l == 0: petal(b, (0, .05), 90, .24, .14, .06, 5, -.10)
    return b.obj("acro", 45)
def crest(l):
    b = new(); n = (14, 8, 5)[l]; b.box((-1.0, -.07, 0), (1.0, 0, .035)); R = [(.16, .105, .085), (.36, .095, .075), (.58, .085, .062), (.88, .085, .068)]
    for s in (1, -1):
        for x, z, r in R: disk(b, (s * x, z), r, -.075, 0, n); scroll(b, (s * x, z), r * .92, l, s if x != .36 else -s, -.075, .03)
        for a, c in zip(R, R[1:]):
            t = np.linspace(0, 1, 5 if l == 0 else 3); p = np.stack([s * lerp(a[0], c[0], t), 0 * t - .045, lerp(a[1] + a[2] * .8, c[1] - c[2] * .7, t)], 1); b.tube(p, .020, 5 if l == 0 else 3)
        if l < 2: petal(b, (s * .94, .09), 25 if s > 0 else 155, .13, .07, .035, 3, -.05)
    palmette(b, (0, .10), .29, .045, -.03, l, 9, 215); return b.obj("crest", 45)
def lamp(l):
    b = new("VERDIGRIS", (150, 146, 134)); s = (28, 14, 8)[l]; b.box((-.27, -.27, 0), (.27, .27, .07)); b.box((-.24, -.24, .07), (.24, .24, .13)); wav = lambda n, h: (lambda a, r, z: r * (1 + h * np.cos(n * a)))
    b.lathe([(.235, .13), (.25, .16), (.235, .19), (.17, .26), (.14, .31), (.15, .34)], s, mod=wav(8, .045) if l == 0 else None); b.lathe([(.14, .33), (.21, .37), (.255, .45), (.265, .54), (.25, .63), (.205, .72), (.19, .76)], s, mod=wav(8, .03) if l == 0 else None)
    b.lathe([(.19, .755), (.23, .78), (.29, .815), (.315, .845), (.30, .86), (.20, .865), (.195, .90), (.215, .93), (.20, .96), (.17, .98)], s); b.lathe([(.168, .98), (.166, 1.2), (.158, 1.5), (.146, 1.85), (.142, 1.98)], s)
    if l < 2:
        k = 8 if l == 0 else 6
        for i in range(k):                                                                         # acanthus on the vase, vine tendrils winding up the shaft
            a = 2 * PI * i / k; o = V(math.cos(a), math.sin(a), 0); z = np.linspace(0, 1, 6 if l == 0 else 4); pr = np.interp(z, [0, .3, .6, .85, 1], [.16, .262, .278, .262, .30]); orn.strip(b, [o * r + V(0, 0, .35 + .36 * q) for r, q in zip(pr, z)], A([o] * len(z)), .085 * np.sin(np.clip(z * .85 + .15, 0, 1) * PI) ** .6 + .004, .014, .012, .010, 5 if l == 0 else 3)
    if l == 0:
        for i in range(3): t = np.linspace(0, 1, 40); a = 2 * PI * (i / 3 + t * 1.1); r = np.interp(t, [0, 1], [.170, .146]); b.tube(np.stack([r * np.cos(a), r * np.sin(a), 1.0 + t * .95], 1), .013, 4)
        for i in range(24): a = 2 * PI * (i / 3 + (i // 3) / 8 * 1.1 + .06); z = 1.03 + (i // 3) * .115; o = V(math.cos(a), math.sin(a), 0); b.ball(o * .163 + V(0, 0, z), (.034, .034, .028), 6, 3)
    b.lathe([(.142, 1.97), (.165, 1.985), (.165, 2.01), (.145, 2.03), (.16, 2.05), (.25, 2.075), (.265, 2.095), (.25, 2.11), (.09, 2.12), (.05, 2.16), (.038, 2.22), (.034, 2.45), (.055, 2.49), (.075, 2.53), (.05, 2.55)], s); R = .275
    for i in range(4):
        a = PI / 2 * i + PI / 4; o = V(math.cos(a), math.sin(a), 0)
        if l < 2: b.tube([o * .03 + V(0, 0, 2.17), o * .14 + V(0, 0, 2.13), o * .24 + V(0, 0, 2.15), o * R + V(0, 0, 2.215)], .014, 5 if l == 0 else 3)
        b.lathe([(.03, 2.195), (.06, 2.215), (.066, 2.235), (.05, 2.245)], (10, 6, 4)[l], c=tuple(o * R))
    b.mat(mat("PAINT", (222, 218, 206)))                      # the film shows no light on these steps at dusk: opal globes, unlit
    for i in range(4): a = PI / 2 * i + PI / 4; b.ball((R * math.cos(a), R * math.sin(a), 2.35), .128, (16, 10, 6)[l], (10, 6, 4)[l])
    b.ball((0, 0, 2.70), .163, (18, 12, 8)[l], (12, 8, 5)[l]); return b.obj("lamp", 40)
def letters(lines, cap, width, pitch, sp, depth=.0015):
    P = []; em = cap / .70
    for t in lines: v, T, e = glyphs.text_mesh(t, FONT_, sp, 1 if len(lines) > 1 else 3); v = v * em; P.append([v - (v.min(0) + v.max(0)) / 2, T, e])
    k = width / max(float(np.ptp(v[:, 0])) for v, _, _ in P); n = len(P); o = glyphs.slab("t", [([(x * k, y + ((n - 1) / 2 - i) * pitch) for x, y in v.tolist()], T, e) for i, (v, T, e) in enumerate(P)], 2 * depth); o.data.materials.append(mat("LIMESTONE")); return o
TEXT = ["ERECTED FOR THE STUDENTS", "THAT RELIGION AND LEARNING", "MAY GO HAND IN HAND AND", "CHARACTER GROW WITH KNOWLEDGE"]
M = {"earl_acro": (lambda: [acro(l) for l in range(3)], (30, 90, 1e9), {}), "earl_crest": (lambda: [crest(l) for l in range(3)], (20, 60, 400), dict(shadow=False, ao=.10)), "earl_lamp": (lambda: [lamp(l) for l in range(3)], (22, 70, 1e9), dict(ground=True)),
     "earl_name": (lambda: [letters(["EARL HALL"], .27, 1.92, 1, 1.12)], (260,), dict(shadow=False, ao=0)), "earl_text": (lambda: [letters(TEXT, .108, 2.36, .175, 1.08)], (70,), dict(shadow=False, ao=0))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist, kw) in M.items():
        if want and name not in want: continue
        reset(); lods = [[o] for o in f()]; k = dict(ao=.4, ground=False); k.update(kw); print(name, ship(name, lods, dist=dist, **k))
        if shot:
            for j, l in enumerate(lods):
                for o in l: o.hide_render = j != 0
            preview(f"{shot}/{name}.png", lods[0], res=(640, 640), samples=12)
