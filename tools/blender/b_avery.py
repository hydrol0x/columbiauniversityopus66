"""Carved and cast parts of Avery Hall, sized from the walking tour (338, 360 and 362 seconds):
   blender -b --python tools/blender/b_avery.py -- assets/models [names] [--shot DIR]
Wall pieces have their back plane at y = 0, face -Y and sit on z = 0."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from courtlib import *
import columns as col, glyphs, bpy
from ornaments import lobe, spiral_relief
LIME = "LIMESTONE"
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b

# portico column: Ionic, fluted from the base; the flutes of the lower third are filled to half their depth
_shaft = col.shaft
def shaft(b, r0, r1, z0, z1, fluted, lod):
    H = z1 - z0; zs = z0 + .335 * H; R = lambda z: r0 - (r0 - r1) * max(0, ((z - z0) / H - .25) / .75) ** 1.55
    if lod == 2: return _shaft(b, r0, r1, z0, z1, False, 2)
    seg = (48, 24)[lod]; ap = .10 * r0; b.lathe([(r0 * 1.075, z0), (r0 * 1.02, z0 + .4 * ap), (r0, z0 + ap)], seg)
    # the fluted part keeps the taper of the whole shaft; its foot is not flared
    nf = 24; w = math.pi / nf * .80; inner = (A([-1, -.62, 0, .62, 1]), A([-1, 0, 1]))[lod]; an = 2 * math.pi * np.arange(nf) / nf; rows = []; L = 1.5 * w * r0
    def ring(z, t, off=0., k=1.):
        q = math.sqrt(max(0, 1 - (1 - t) ** 2)); r = R(z) + off; a = (an[:, None] + inner[None] * w * max(q, .02)).reshape(-1); d = np.tile(.40 * w * r0 * 1.45 * np.sqrt(np.maximum(0, 1 - inner ** 2)) ** .9 * q * k, nf); rows.append(np.stack([(r - d) * np.cos(a), (r - d) * np.sin(a), np.full(len(a), z)], 1))
    ends = (0., .1, .4, 1.) if lod == 0 else (0, 1.); mid = (4, 2)[lod]; a, c = zs - .5 * L, z1 - ap; ring(z0 + ap, 0); g = z0 + ap + .06
    for t in ends: ring(g + L * t, t, 0, .55)
    ring(zs - .01, 1, 0, .55); ring(zs + .03, 1)
    for i in range(1, mid): ring(lerp(a + L, c - L, i / mid), 1)
    for t in ends[::-1]: ring(c - L * t, t)
    if lod == 0: ring(z1 - .4 * ap, 0, .015 * r0)
    ring(z1, 0, .05 * r0); b.grid(np.stack(rows, 1), cu=True)
col.shaft = shaft

def key(l):
    """keystone over the entrance: a scrolled block with an acanthus leaf, .62 wide, .95 high, standing .34 out of the wall"""
    b = new(); H = .95; m = (18, 8, 3)[l]; z = np.linspace(0, H, m + 1); t = z / H; y = -(.17 + .15 * np.exp(-((t - .86) / .16) ** 2) + .05 * np.exp(-((t - .10) / .12) ** 2)); hw = .20 + .11 * t; nx = (12, 6, 2)[l]; u = np.linspace(-1, 1, nx + 1); rib = .022 * np.cos(u * PI * 2) * (l < 2)
    b.grid(np.stack([u[:, None] * hw, y[None] - rib[:, None], z[None] + 0 * u[:, None]], 2))
    for s in (0, -1): f = np.stack([u[s] * hw, y, z], 1); k = np.stack([u[s] * hw, 0 * y, z], 1); b.grid(np.stack([f, k], 0), flip=s == 0)
    b.box((-.36, -.36, H), (.36, 0, H + .08)); b.ngon([(-.20, 0, 0), (.20, 0, 0), (.20, float(y[0]), 0), (-.20, float(y[0]), 0)])
    if l < 2:
        for s in (1, -1): spiral_relief(b, (s * .20, .78), .11, 1.3, .05, .05, (12, 7)[l], 90, -s, -.30, l == 0)
        for x, a, L in ((0, 90, .50), (-.10, 105, .38), (.10, 75, .38)): lobe(b, (x, .12), a, L, .13, .05, 0, (6, 4)[l], -.22)
    return b.obj("key", 45)

def tablet(l):
    """bronze memorial in the south bay of the portico: an upright oval in a scrolled frame, .95 wide and 1.80 high"""
    br = (92, 90, 96); b = new("BRONZE", br); n = (40, 20, 10)[l]; a = 2 * PI * np.arange(n) / n; c = 1.0; R = lambda k, y: np.stack([.36 * k * np.cos(a), np.full(n, y), c + .60 * k * np.sin(a)], 1)
    prof = [(1.24, 0), (1.24, -.05), (1.16, -.09), (1.04, -.085), (1.0, -.045), (.96, -.04), (.80, -.046), (.62, -.052), (.44, -.056), (.24, -.058), (0, -.06)] if l < 2 else [(1.24, 0), (1.16, -.09), (.96, -.05), (.02, -.06)]
    b.grid(np.stack([R(k, y) for k, y in prof], 1), cu=True)
    b.box((-.30, -.10, 1.66), (.30, 0, 1.80)); b.box((-.24, -.07, 1.58), (.24, 0, 1.66)); b.box((-.34, -.09, .10), (.34, 0, .24)); b.box((-.20, -.06, 0), (.20, 0, .10))
    if l < 2:
        for s in (1, -1): spiral_relief(b, (s * .31, 1.63), .11, 1.2, .05, .05, (18, 7)[l], 90, -s, -.05, l == 0); spiral_relief(b, (s * .31, .33), .11, 1.2, .05, .05, (18, 7)[l], 90, s, -.05, l == 0)
        if l == 0:
            for r in range(9):      # low lettering, too small to read: words as short raised strips
                z = 1.42 - .10 * r; w = .30 * math.sqrt(max(.1, 1 - ((z - 1.0) / .56) ** 2)); x = -w + .03 * (r % 3)
                for q in range(6):
                    L = .05 + .035 * ((r * 5 + q * 3) % 4)
                    if x + L > w: break
                    b.box((x, -.0665, z), (x + L, -.05, z + .042), "b"); x += L + .025
    return b.obj("tab", 40)

STONE, CREAM, COPPER = (252, 246, 238), (232, 226, 210), (222, 220, 206)
def nz(P, f, s=0):
    """cheap value noise 0..1 at points P with f cells per metre"""
    q = P * f + s * 7.3; i = np.floor(q); u = smooth(q - i); h = lambda a, b, c: np.modf(np.abs(np.sin((i[:, 0] + a) * 127.1 + (i[:, 1] + b) * 311.7 + (i[:, 2] + c) * 74.7 + s) * 43758.5453))[0]; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h(a, b, c) * (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
    return o
def fine(b, x0, x1, prof, d):
    """horizontal moulding cut every d metres so that paint and rust can change along it; prof [(y, z)] from the foot up"""
    n = max(1, int(round((x1 - x0) / d))); b.grid(A([[(x, y, z) for y, z in prof] for x in np.linspace(x0, x1, n + 1)]))
def spandrel(l):
    """cast iron between the attic storeys, 2.86 by .80 m, and the colonnettes over and under it (2.16 down, 2.64 up); origin at the middle of the sash plane"""
    b = new("PAINT", CREAM); W = 1.43; d = (.045, .12, 3)[l]
    fine(b, -W, W, [(0, -.62), (-.05, -.62), (-.055, -.585), (-.085, -.56), (-.085, -.52), (-.04, -.50), (-.03, -.47), (-.03, -.36), (-.03, -.26), (-.03, -.16), (-.045, -.14), (-.05, -.10), (-.10, -.06), (-.155, -.04), (-.16, .0), (-.175, .02), (-.17, .055), (-.05, .075), (0, .08)] if l < 2 else [(0, -.62), (-.085, -.55), (-.03, -.48), (-.03, -.16), (-.165, -.04), (-.17, .055), (0, .08)], d)
    sg = (10, 6, 4)[l]
    for z0, z1 in ((-2.72, -.62), (.08, 2.76)):
        n = (24, 8, 1)[l]; z = [z0, z0 + .05, z0 + .10] + list(np.linspace(z0 + .14, z1 - .16, n + 1)) + [z1 - .12, z1 - .06, z1]; r = [.060, .060, .044] + [.036] * (n + 1) + [.046, .056, .056]
        b.lathe(list(zip(r, z)), sg, (0, -.055, 0), PI, 2 * PI); b.box((-.085, -.055, z0), (.085, 0, z1), "btd")
    if l == 0:
        for x in np.linspace(-W + .06, W - .06, 34): b.ball((x, -.095, -.095), (.024, .022, .030), 5, 3)
    b.box((-.07, -.12, -.62), (.07, -.02, .02), "b"); return b.obj("spandrel", 35)
def rust(P, N, A_):
    k = np.clip((P[:, 2] + .62) / .7, 0, 1); col_ = (np.abs(P[:, 0]) < .1); w = .62 * nz(P * [1, 1, 1.0], 9, 1) + .38 * nz(P, 24, 2); st = nz(P * [1, 1, .22], 17, 3); edge = np.exp(-((P[:, 2] - .03) / .07) ** 2) + .8 * np.exp(-((P[:, 2] + .53) / .06) ** 2); th = .60 - .13 * edge - .10 * col_ - .10 * (st > .6)
    a = np.clip((w - th) * 9, 0, 1)[:, None]; b_ = np.clip((w - th + .09) * 7, 0, 1)[:, None] * (1 - a); deep = nz(P, 30, 5)[:, None]; return (1 - a - b_) * (1 - .16 * st[:, None]) + b_ * A([.92, .80, .60]) + a * (A([.56, .36, .22]) * (.6 + .7 * deep))
def lion(l):
    """copper pier of the gutter wall: a lion's head under a small capital with a crown of palmettes; stands on z = 0, .92 m high, wall at y = 0"""
    b = new("COPPER", COPPER); b.box((-.27, -.07, 0), (.27, 0, .66), "bd"); b.box((-.30, -.10, .66), (.30, .05, .70)); b.box((-.33, -.13, .70), (.33, .06, .745)); b.box((-.27, -.09, .0), (.27, 0, .06), "bd")
    if l == 2: b.box((-.17, -.24, .24), (.17, -.07, .60), "b"); b.box((-.12, -.08, .745), (.12, .02, .95), "b"); return [b.obj("p", 35)]
    for i in range(5): a = 90 + (i - 2) * 34; r = math.radians(a); acan(b, [(.03 * math.cos(r), -.05, .755), (.12 * math.cos(r), -.085, .755 + .12 * math.sin(r)), (.215 * math.cos(r), -.06, .755 + .20 * math.sin(r))], (0, -1, 0), [.06, .09, .02], 2, 1)
    for s in (1, -1): acan(b, [(s * .16, -.10, .75), (s * .28, -.13, .79), (s * .36, -.12, .77), (s * .39, -.10, .72)], (0, -.5, 1), [.09, .12, .09, .02], 2, 1)
    G = Grid((-.24, -.36, .10), (.24, -.0, .66), .0085); G.ell((0, -.11, .40), (.175, .10, .205), .02)
    for i in range(16): a = 2 * PI * i / 16; G.tube([(.115 * math.cos(a), -.15, .41 + .14 * math.sin(a)), (.175 * math.cos(a), -.13, .41 + .195 * math.sin(a)), (.195 * math.cos(a + .2), -.09, .40 + .225 * math.sin(a + .2))], [.030, .034, .014], .012, sp=3)
    G.ell((0, -.19, .42), (.105, .080, .125), .02); G.ell((0, -.265, .365), (.062, .060, .050), .018); G.tube([(0, -.235, .49), (0, -.285, .405)], [.026, .024], .012); G.ell((0, -.235, .295), (.050, .045, .034), .012)
    for s in (1, -1): G.ell((s * .043, -.262, .445), (.024, .018, .014), .006, cut=True); G.ell((s * .043, -.248, .444), (.017, .015, .012), .003); G.ell((s * .045, -.255, .475), (.034, .018, .014), .010); G.ell((s * .036, -.292, .350), (.032, .028, .026), .008); G.ell((s * .115, -.13, .535), (.034, .030, .036), .012)
    G.ell((0, -.292, .318), (.052, .030, .010), .004, cut=True); return [b.obj("p", 35), G.mesh("head", mat("COPPER", COPPER), (2200, 560)[l])]
def horn(l):
    """leaf of the gutter's outer corners, two sprays and a bud; stands on z = 0 at the corner, looks along (-1, -1)"""
    b = new("COPPER", COPPER)
    for (dx, dy) in ((1, 0), (0, 1)): d = V(dx, dy, 0); n = V(-dy if dy else 0, -1 if dx else 0, 0); acan(b, [d * .03 + n * .02, d * .16 + n * .05 + UP3 * .16, d * .34 + n * .06 + UP3 * .26, d * .46 + n * .03 + UP3 * .20], n, [.16, .24, .18, .03], 4, l)
    q = V(-.7, -.7, 0); acan(b, [q * .02, q * .10 + UP3 * .20, q * .16 + UP3 * .38, q * .26 + UP3 * .44], q, [.20, .26, .18, .03], 4, l); b.box((-.05, -.05, -.02), (.12, .12, .20)); return b.obj("horn", 40)
def medal(l):
    """sunk square with a laurel ring round a rosette, over the end columns of the portico, .86 m"""
    b = new(LIME, STONE); h = .43
    for k, (o, y) in enumerate(((0, -.022), (.035, -.012))): q = h - o; [b.box(*(((-q, y, q - .035), (q, 0, q)), ((-q, y, -q), (q, 0, -q + .035)), ((-q, y, -q + .035), (-q + .035, 0, q - .035)), ((q - .035, y, -q + .035), (q, 0, q - .035)))[i], "b") for i in range(4)]
    n = (22, 12, 0)[l]; seg = (36, 20, 12)[l]; b.grid(A([[((.265 + r) * math.cos(a), y, (.265 + r) * math.sin(a)) for r, y in ((-.075, 0), (-.05, -.035), (0, -.05), (.05, -.035), (.075, 0))] for a in 2 * PI * np.arange(seg) / seg]), cu=True, flip=True)
    for i in range(n):
        for s in (1, -1): a = PI * (i + .5) / n * s - PI / 2; d = V(math.cos(a), 0, math.sin(a)); t = V(-math.sin(a), 0, math.cos(a)) * s; acan(b, [d * (.265 + e * .02) - t * .03 + V(0, -.045, 0) for e in (0,)] + [d * (.265 + .055 * (1 if i % 2 else -1)) + t * .05 + V(0, -.05, 0)], (0, -1, 0), [.05, .004], 1, 2)
    for i in range(6 if l < 2 else 0): a = 2 * PI * i / 6; acan(b, [(.02 * math.cos(a), -.02, .02 * math.sin(a)), (.08 * math.cos(a), -.045, .08 * math.sin(a)), (.135 * math.cos(a), -.02, .135 * math.sin(a))], (0, -1, 0), [.04, .09, .02], 1, 1)
    b.ball((0, -.02, 0), (.032, .03, .032), 8, 4); return b.obj("medal", 40)
def ironwin(l):
    """leaded casement in a wrought frame between the columns of the portico, .92 wide, 2.05 high with its crest; foot at z = 0"""
    K = (58, 60, 68); b = new("PAINT", K); W, H = .36, 1.62
    for s in (1, -1):
        b.box(tuple(sorted((s * W, s * (W - .075))))[:1] + (-.085, .10), (max(s * W, s * (W - .075)), 0, H), "b"); acan(b, [(s * W, -.05, .16), (s * (W + .085), -.06, .34), (s * (W + .055), -.05, .62), (s * (W + .10), -.06, .88), (s * (W + .05), -.05, 1.16), (s * (W + .085), -.055, 1.38), (s * W, -.05, 1.56)], (0, -1, 0), [.05, .12, .08, .14, .08, .11, .04], 6, l, ser=.35)
    b.box((-W - .004, -.090, H - .08), (W + .004, 0, H - .002), "b"); b.box((-W - .004, -.090, .102), (W + .004, 0, .19), "b"); b.box((-W - .05, -.11, H), (W + .05, 0, H + .05), "b"); b.box((-W - .05, -.12, .04), (W + .05, 0, .10), "b"); b.box((-W + .03, -.08, 0), (W - .03, 0, .04), "b")
    if l < 2:
        for a, q in ((90, .30), (55, .24), (125, .24), (20, .22), (160, .22)): r = math.radians(a); acan(b, [(.05 * math.cos(r), -.05, H + .05), (.55 * q * math.cos(r), -.075, H + .05 + .55 * q * math.sin(r)), (q * math.cos(r) * 1.3, -.05, H + .05 + q * math.sin(r))], (0, -1, 0), [.05, .10, .015], 2, l)
        b.box((-W + .075, -.055, .86), (W - .075, -.03, .90), "b"); x1, z0, z1 = W - .075, .19, H - .08; p = .118
        for s in (1, -1):
            for k in range(-4, 20):                                                             # leading set diagonally
                c = z0 + k * p * 1.55; t0, t1 = -x1, x1; f = lambda x: c + s * x * 1.55; lo, hi = (z0 - c) / 1.55 * s, (z1 - c) / 1.55 * s; t0, t1 = max(t0, min(lo, hi)), min(t1, max(lo, hi))
                if t1 - t0 > .03: q = unit(V(-1.55 * s, 0, 1)) * .0065; b.ngon([V(t0, -.050, f(t0)) - q, V(t1, -.050, f(t1)) - q, V(t1, -.050, f(t1)) + q, V(t0, -.050, f(t0)) + q])
    return b.obj("ironwin", 35)
def word(): v, t, e = glyphs.text_mesh("AVERY", os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf"), 1.75, 2); lo, hi = v.min(0), v.max(0); o = glyphs.slab("n", [((v - (lo + hi) / 2) * [2.98 / (hi - lo)[0], .345 / (hi - lo)[1]], t, e)], .004); o.data.materials.append(mat(LIME, (255, 255, 255))); return o
three = lambda f: [f(i) for i in range(3)]
M = {"av_column": (lambda: [col.column("av_column", "ionic", 10.62, .565, .485, True, LIME, LIME, lod=i) for i in range(3)], (30, 110, 1e9), dict(ao=.8)),
     "av_key": (lambda: three(key), (22, 70, 1e9), dict(ao=.4, ground=False)),
     "av_tablet": (lambda: three(tablet), (18, 60, 1e9), dict(ao=0, ground=False)), "txt_avery": (lambda: [word()], (120,), dict(ao=0, shadow=False, ground=False)),
     "av_spandrel": (lambda: three(spandrel), (26, 70, 1e9), dict(ao=0, ground=False, paint=rust)), "av_lion": (lambda: three(lion), (26, 70, 1e9), dict(ao=.25, ground=False, paint=dirt((.42, .50, .47), 1.5, .2))), "av_horn": (lambda: three(horn), (26, 70, 1e9), dict(ao=.25, ground=False, paint=dirt((.42, .50, .47), 1.5, .2))),
     "av_medal": (lambda: three(medal), (24, 70, 1e9), dict(ao=.2, ground=False, paint=dirt((.40, .36, .33), 1.6))), "av_ironwin": (lambda: three(ironwin), (24, 70, 1e9), dict(ao=.15, ground=False))}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, d, o) in M.items():
        if want and n not in want: continue
        reset(); L = f(); ship(n, L, dist=d, **o)
        if shot:
            for q in L[1:]:
                for u in (q if isinstance(q, list) else [q]): u.hide_render = True
            L[0] = L[0] if isinstance(L[0], list) else [L[0]]
            if n == "av_column": preview(f"{shot}/{n}.png", L[0], cam=(-5, -14, 4), look=(0, 0, 5.3), res=(500, 900), samples=12); preview(f"{shot}/{n}_cap.png", L[0], cam=(-1.6, -4.4, 8.6), look=(0, 0, 10.0), res=(600, 500), samples=12)
            else: preview(f"{shot}/{n}.png", L[0], cam=(-1.0, -2.8, 1.2) if n != "av_spandrel" else (-1, -5, 0), look=(0, 0, .7 if n in ("av_tablet", "av_ironwin") else 0 if n in ("av_medal", "av_spandrel", "txt_avery") else .45), res=(600, 600), samples=12)
