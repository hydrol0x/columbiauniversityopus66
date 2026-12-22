"""Carved and cast parts of Avery Hall, sized from the walking tour (338, 360 and 362 seconds):
   blender -b --python tools/blender/b_avery.py -- assets/models [names] [--shot DIR]
Wall pieces have their back plane at y = 0, face -Y and sit on z = 0."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
import columns as col, bpy
from ornaments import lobe, spiral_relief
LIME = "LIMESTONE"
def new(m=LIME, t=(255, 255, 255)): b = Build(); b.mat(mat(m, t)); return b

# portico column: Ionic, smooth on the lower third and fluted above it
_shaft = col.shaft
def shaft(b, r0, r1, z0, z1, fluted, lod):
    H = z1 - z0; zs = z0 + .335 * H; R = lambda z: r0 - (r0 - r1) * max(0, ((z - z0) / H - .25) / .75) ** 1.55
    if lod == 2: return _shaft(b, r0, r1, z0, z1, False, 2)
    seg = (48, 24)[lod]; ap = .10 * r0; b.lathe([(r0 * 1.075, z0), (r0 * 1.02, z0 + .4 * ap), (r0, z0 + ap), (R(zs), zs), (R(zs) - .004, zs + .02)], seg)
    # the fluted part keeps the taper of the whole shaft; its foot is not flared
    nf = 24; w = math.pi / nf * .80; inner = (A([-1, -.62, 0, .62, 1]), A([-1, 0, 1]))[lod]; an = 2 * math.pi * np.arange(nf) / nf; rows = []; L = 1.5 * w * r0
    def ring(z, t, off=0.):
        q = math.sqrt(max(0, 1 - (1 - t) ** 2)); r = R(z) + off; a = (an[:, None] + inner[None] * w * max(q, .02)).reshape(-1); d = np.tile(.40 * w * r0 * 1.45 * np.sqrt(np.maximum(0, 1 - inner ** 2)) ** .9 * q, nf); rows.append(np.stack([(r - d) * np.cos(a), (r - d) * np.sin(a), np.full(len(a), z)], 1))
    ends = (0., .1, .4, 1.) if lod == 0 else (0, 1.); mid = (4, 2)[lod]; a, c = zs + .10, z1 - ap; ring(zs + .02, 0)
    for t in ends: ring(a + L * t, t)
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

three = lambda f: [f(i) for i in range(3)]
M = {"av_column": (lambda: [col.column("av_column", "ionic", 10.62, .565, .485, True, LIME, LIME, lod=i) for i in range(3)], (30, 110, 1e9), dict(ao=.8)),
     "av_key": (lambda: three(key), (22, 70, 1e9), dict(ao=.4, ground=False)),
     "av_tablet": (lambda: three(tablet), (18, 60, 1e9), dict(ao=0, ground=False))}
if __name__ == "__main__":
    want, shot = args()
    for n, (f, d, o) in M.items():
        if want and n not in want: continue
        reset(); L = f(); ship(n, L, dist=d, **o)
        if shot:
            for q in L[1:]: q.hide_render = True
            if n == "av_column": preview(f"{shot}/{n}.png", [L[0]], cam=(-5, -14, 4), look=(0, 0, 5.3), res=(500, 900), samples=12); preview(f"{shot}/{n}_cap.png", [L[0]], cam=(-1.6, -4.4, 8.6), look=(0, 0, 10.0), res=(600, 500), samples=12)
            else: preview(f"{shot}/{n}.png", [L[0]], cam=(-1.0, -2.8, 1.2), look=(0, 0, .7 if n == "av_tablet" else .45), res=(600, 600), samples=12)
