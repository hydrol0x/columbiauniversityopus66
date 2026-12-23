"""The Peace Fountain beside the cathedral (Greg Wyatt, bronze, 1985): a crab on a twisted shaft, the smiling sun with the sleeping moon behind it, giraffes, and the Archangel Michael over Satan's head.
Shapes after two photographs seen from the south (Library of Congress 15537, Wikimedia "Saint John the Divine wall"); the back is made up. Metres; -y is the south side, z = 0 the floor of the basin.
Run: blender -b -P tools/blender/b_peacefountain.py -- assets/models [--shot DIR]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clothlib import *
from sculptlib import *
from sculptlib import ship as ship_
import bpy, mathutils
def fountain():
    G = Grid((-5.2, -3.4, -.1), (4.4, 3.4, 11.8), .052); rs = np.random.RandomState(4); T = lambda p, r, k=.12, **q: G.tube(p, r, k, **q)
    # shaft: strands winding like a double helix, out of a swirl of water at its foot
    T([(0, 0, 0), (0, 0, 1.6), (0, 0, 3.6)], [1.15, .70, .95], .2)
    for i in range(6):
        a0 = i * math.pi / 3; T([((1.55 - 1.05 * min(1, t * 1.25) + .55 * max(0, t - .7) * 3) * math.cos(a0 + 3.6 * t), (1.55 - 1.05 * min(1, t * 1.25) + .55 * max(0, t - .7) * 3) * math.sin(a0 + 3.6 * t), .1 + 3.5 * t) for t in np.linspace(0, 1, 9)], [.34, .28, .24, .22, .22, .22, .24, .28, .30], .08, sp=3)
    # crab: shell, legs hooked over the rim, claws to both sides
    G.ell((0, 0, 3.75), (2.35, 1.75, .55), .15)
    for i in range(15): a = i / 15 * 2 * math.pi; T([(2.2 * math.cos(a), 1.62 * math.sin(a), 3.75), (2.62 * math.cos(a + .07), 1.95 * math.sin(a + .07), 3.98), (2.78 * math.cos(a + .12), 2.08 * math.sin(a + .12), 4.32)], [.20, .13, .02], .05, sp=3)
    for s in (1, -1):
        for k in range(4): y = -1.1 + .75 * k; T([(s * 1.7, y * .8, 3.6), (s * 2.7, y * 1.25, 3.75), (s * 3.25, y * 1.5, 3.2), (s * 3.2, y * 1.55, 2.5)], [.24, .19, .14, .03], .06, sp=4)
        T([(s * 1.7, -1.0, 3.7), (s * 2.9, -1.75, 3.7), (s * 3.5, -1.9, 4.25)], [.28, .27, .30], .1, sp=4); T([(s * 3.45, -1.9, 4.2), (s * 3.95, -1.95, 4.6), (s * 3.75, -1.9, 5.25)], [.36, .28, .04], .08, sp=4); T([(s * 3.4, -1.9, 4.35), (s * 3.3, -1.9, 4.75), (s * 3.55, -1.9, 5.15)], [.22, .17, .03], .05, sp=4)
    # cone of ropes from the shell up to the archangel
    T([(.1, .1, 3.9), (.55, .15, 6.0), (1.05, .1, 7.8)], [1.65, 1.25, .72], .3, sp=4)
    for i in range(13): a0 = i / 13 * 2 * math.pi; T([(.1 + .95 * t + (1.75 - 1.0 * t) * math.cos(a0 + 2.3 * t), .1 + (1.55 - .85 * t) * math.sin(a0 + 2.3 * t), 4.05 + 3.7 * t) for t in np.linspace(0, 1, 7)], [.13] * 7, .05, sp=3)
    # sun to the south-west, moon behind
    for f, (c, nx, ny, R) in enumerate(((V(-1.15, -1.25, 5.75), -.35, -.94, 1.50), (V(1.0, 1.35, 5.5), .45, .89, 1.25))):
        n = unit(V(nx, ny, .16)); u = unit(np.cross(n, V(0, 0, 1))); v = np.cross(u, n); at = lambda a, b, d: tuple(c + u * a * R + v * b * R + n * d * R)
        for j in range(40): t = math.acos(1 - 2 * (j + .5) / 40); q = j * 2.399; G.ell(at(.66 * math.sin(t) * math.cos(q), .66 * math.sin(t) * math.sin(q), -.10), (.25 * R,) * 3, .10)
        G.ell(at(0, 0, .05), (.90 * R, .36 * R, .90 * R), .08, R=np.column_stack([u, n, v])); T([at(0, .30, .44), at(0, .02, .62), at(0, -.10, .56)], [.07 * R, .12 * R, .10 * R], .06, sp=3); [G.ell(at(s * .10, -.10, .50), (.08 * R,) * 3, .04) for s in (1, -1)]
        for s in (1, -1):
            T([at(s * .10, .30, .46), at(s * .34, .42, .40), at(s * .60, .28, .24)], [.05 * R, .075 * R, .03 * R], .05, sp=4); G.ell(at(s * .32, .22, .38), (.15 * R, .10 * R, .085 * R), .03); T([at(s * .16, .20, .44), at(s * .32, .13 if f else .16, .44), at(s * .50, .21, .30)], [.025 * R, .03 * R, .02 * R], .015, sp=3); G.ell(at(s * .46, -.12, .30), (.24 * R, .20 * R, .20 * R), .12)
            T([at(0, -.33 + .03 * f, .50), at(s * .22, -.31 + .02 * f, .44), at(s * (.42 - .12 * f), -.20 - .08 * f, .30)], [.055 * R, .05 * R, .015 * R], .02, sp=4); T([at(0, -.47, .46), at(s * .18, -.43, .42), at(s * .32, -.33, .34)], [.07 * R, .055 * R, .02 * R], .02, sp=3)
        G.ell(at(0, -.68, .36), (.20 * R, .16 * R, .14 * R), .08)
        for j in range(18): a = j / 18 * 2 * math.pi; w = .10 * (-1) ** j; T([at(.88 * math.cos(a), .88 * math.sin(a), .0), at(1.10 * math.cos(a + w), 1.10 * math.sin(a + w), .08), at((1.36 + .10 * (j % 2)) * math.cos(a - w * .4), (1.36 + .10 * (j % 2)) * math.sin(a - w * .4), .0)], [.12 * R, .085 * R, .015 * R], .03, sp=3)
    # giraffes: the leaping one towards the west, one in the archangel's arm, small ones round the ropes
    def giraffe(o, yaw, s, pose=0):
        cs, sn = math.cos(yaw), math.sin(yaw); q = lambda x, y, z: (o[0] + s * (x * cs - y * sn), o[1] + s * (x * sn + y * cs), o[2] + s * z); t = lambda p, r, k=.05: T([q(*a) for a in p], [b * s for b in r], k * s, sp=4)
        t([(-.55, 0, 1.55), (0, 0, 1.75), (.5, 0, 1.95)], [.30, .33, .30]); t([(.5, 0, 2.0), (.95, 0, 2.65 - pose * .5), (1.45, 0, 3.3 - pose * 1.0)], [.27, .15, .115]); t([(1.40, 0, 3.32 - pose), (1.62, 0, 3.36 - pose), (1.95, 0, 3.16 - pose)], [.14, .135, .075]); [t([(1.45, e * .06, 3.42 - pose), (1.42, e * .09, 3.62 - pose)], [.035, .04], .02) for e in (1, -1)]; [t([(1.42, e * .10, 3.38 - pose), (1.34, e * .26, 3.44 - pose)], [.05, .015], .02) for e in (1, -1)]
        for e in (1, -1): t([(.45, e * .16, 1.85), (.75 + .2 * e, e * .17, 1.15), (.55 + .3 * e, e * .16, .55), (.65 + .3 * e, e * .16, .05)], [.17, .095, .06, .075]); t([(-.55, e * .16, 1.55), (-.72 - .12 * e, e * .17, .95), (-.60 - .15 * e, e * .16, .45), (-.68 - .15 * e, e * .16, .0)], [.19, .10, .06, .075])
        t([(-.80, 0, 1.60), (-1.0, 0, 1.25), (-.98, 0, .85)], [.05, .03, .045])
    giraffe((-1.15, .0, 6.45), math.pi * .97, .92); giraffe((.15, -.35, 7.35), .12, .52, .4)
    for i, (a, z, s) in enumerate(((.4, 5.2, .42), (1.3, 6.0, .38), (2.2, 5.0, .44), (5.4, 5.3, .40), (4.9, 6.9, .34))): r = 1.75 - .32 * (z - 4); giraffe((.1 + .25 * (z - 4) + r * math.cos(a), .1 + r * math.sin(a), z), a + 1.4, s, .3 * (i % 2))
    # archangel: standing, bowed to the east over the giraffe; wings thrown up to the west
    T([(.95, .15, 7.6), (1.05, .10, 8.5), (1.25, .02, 9.2), (1.55, -.10, 9.85)], [.52, .50, .46, .52], .15, sp=4); T([(1.55, -.12, 9.95), (1.78, -.18, 10.25)], [.20, .17], .06); G.ell((1.95, -.22, 10.42), (.25, .24, .30), .05); [G.ell((1.95 + .22 * math.cos(a) * .9, -.18 + .22 * math.sin(a), 10.52 + .10 * math.sin(3 * a)), (.12, .12, .13), .03) for a in np.linspace(.6, 5.6, 10)]
    for s in (1, -1): T([(1.45, -.05 - s * .48, 9.95), (1.75, -.15 - s * .72, 9.35), (2.15, -.45 - s * .30, 8.95), (1.9, -.65, 8.85)], [.23, .19, .14, .10], .08, sp=4); T([(1.0, .1 - s * .25, 8.1), (1.15 + .15 * s, -.15 - s * .32, 7.3), (1.2 + .1 * s, -.05 - s * .35, 6.4)], [.30, .24, .15], .08, sp=4)
    for i in range(9): a = i * .7; T([(1.0 + .5 * math.cos(a), .1 + .46 * math.sin(a), 8.7), (1.0 + .62 * math.cos(a + .2), .1 + .56 * math.sin(a + .2), 7.7), (1.0 + .85 * math.cos(a + .5), .1 + .72 * math.sin(a + .5), 6.9)], [.10, .13, .06], .05, sp=4)
    for w, (oy, ty) in enumerate(((-.25, -.9), (.45, 1.1))):              # two wings, each three rows of feathers
        root = V(1.05, oy, 9.7); T([tuple(root), (.45, oy + ty * .25, 10.6), (-.5, oy + ty * .45, 11.05)], [.34, .30, .18], .1, sp=4)
        for r, (n, L0, L1, wd) in enumerate(((13, 4.6, 1.5, .23), (11, 2.6, 1.0, .20), (10, 1.4, .7, .17))):
            for i in range(n):
                t = i / (n - 1); p = root + (V(-.55, oy + ty * .45, 11.05) - root) * (1 - t) * .92; an = 2.62 + 1.15 * t; ln = L0 + (L1 - L0) * t; d = V(math.cos(an), ty * .12, math.sin(an)); e = p + d * ln; m = p + d * ln * .55 + V(0, 0, .16 * ln * (1 - t) * .6); y = -math.copysign(.055 * (r + 1), 1) * (1 if w == 0 else -1); T([(p[0], p[1] + y, p[2]), (m[0], m[1] + y, m[2]), (e[0], e[1] + y * .5, e[2])], [wd * .9, wd, wd * .35], .025, sp=6, flat=((0, 1, 0), .30))
    # Satan's body hanging over the edge to the south-east, sword beside it
    T([(1.9, -.9, 6.3), (2.05, -1.35, 5.6), (1.85, -1.65, 5.0), (1.35, -1.85, 4.6)], [.34, .42, .36, .26], .12, sp=4); T([(2.0, -1.1, 6.1), (2.7, -1.0, 6.3), (2.75, -1.35, 5.4), (2.6, -1.4, 4.7)], [.24, .20, .15, .09], .08, sp=4); T([(1.7, -1.7, 4.9), (2.2, -2.15, 4.55), (2.0, -2.35, 4.15)], [.17, .13, .08], .06, sp=3); G.ell((1.0, -2.15, 3.98), (.27, .27, .33), .06); T([(1.2, -1.95, 4.3), (1.02, -2.1, 4.1)], [.15, .14], .06); [T([(1.0 + s * .14, -2.2, 3.82), (1.0 + s * .30, -2.3, 3.62)], [.07, .015], .03) for s in (1, -1)]
    T([(2.35, -.55, 8.35), (3.05, -.85, 5.0)], [.085, .03], .02); T([(2.05, -.45, 8.05), (2.75, -.75, 8.2)], [.055, .055], .02)
    G.warp(5, .012, .3) if hasattr(G, "warp") else None
    out = [[o] for o in G.mesh("peace", mat("BRONZE", (92, 108, 98)), [26000, 6500, 1100])]; return ship_("peace_fountain", out, (22, 70, 400), ao=.45, ground=False)
if __name__ == "__main__":
    names, shot = args(); reset(); fountain()
    if shot:
        ob = [o for o in bpy.context.scene.objects if o.type == "MESH"]
        for o in ob: o.hide_render = not o.name.endswith("_0")
        preview(os.path.join(shot, "peace.png"), [o for o in ob if not o.hide_render][:1], (-2.5, -17, 5.0), (-.3, 0, 6.0), (760, 860), 12)
