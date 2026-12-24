"""Bronzes of Morningside Park:  blender -b --python tools/blender/park_statues.py -- assets/models [names] [--shot DIR]
mp_schurz: Carl Schurz (Karl Bitter, 1913), in a long open overcoat, hat in his right hand. mp_lafayette: Lafayette and Washington (Bartholdi, 1900) clasping hands before two flags.
mp_bear: the bear on its ledge above the hiding faun (Edgar Walter, 1914). Modelled free hand after the photographs of the landmark report LP-2254; feet at z = 0, facing -y."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b_statues as bs, gents
from b_statues import *
from clothlib import *
import mathutils
T3 = lambda n, a=.24, c=.05: [int(n), int(n * a), int(n * c)]
class Set3:
    def __init__(s, m): s.l = [[], [], []]; s.m = m; s.T = None
    def put(s, g, name, n, w=None):
        obs = g.mesh(name, s.m, T3(n), weight=w)
        for i, o in enumerate(obs):
            if s.T is not None: o.data.transform(s.T)
            s.l[i].append(o)
    def poly(s, f):
        for i in range(3): s.l[i].append(f(i))
def start(name, col): reset(); GRIDS.clear(); MARK.clear(); m = mat("BRONZE", (77, 77, 77)); MARK[(77, 77, 77)] = painted(col); return Set3(m)
BROWN = weathered((40, 33, 26), (58, 46, 35), (104, 90, 70), (24, 20, 17), .75); GREEN = weathered((38, 44, 40), (52, 64, 57), (98, 122, 108), (24, 26, 23), .85)

def schurz(shot=None):
    S = start("mp_schurz", BROWN); G = Grid((-.75, -.60, -.01), (.75, .55, 2.30), .0068)
    for s, hp, kn, an, toe in ((-1, (-.115, .01, 1.30), (-.125, -.06, .74), (-.135, -.03, .13), (-.20, -.42, .035)), (1, (.115, .01, 1.30), (.135, -.13, .74), (.150, -.12, .13), (.24, -.50, .035))):      # trousers falling straight on the shoes
        hp, kn, an = V(*hp), V(*kn), V(*an); wrap(G, hp, kn, (.150, .128, .112), .006, 3, (0, -1, 0), (.4, 1.), 3 + s, .03); wrap(G, kn, an - V(0, 0, .03), (.112, .106, .112), .010, 3.2, (0, -1, 0), (.8, 1.2), 5 + s, .03); shoe(G, an - V(0, 0, .02), V(*toe), .40, s, buckle=False)
    body = [(1.10, 0, .01, .255, .200), (1.36, 0, .0, .262, .212), (1.58, 0, -.005, .248, .200), (1.80, 0, -.012, .250, .190), (1.99, 0, .005, .232, .150), (2.09, 0, .03, .155, .105), (2.20, 0, .04, .09, .085)]; cloth(G, body, lambda th, z: .006 * np.sin(z * 30 + 1.5 * np.cos(th * 2)) * np.exp(-((z - 1.45) / .16) ** 2))
    op = lambda z: np.interp(z, [.5, 1.0, 1.5, 1.8, 2.0, 2.1], [.95, .80, .62, .46, .40, .6]); pl = pleats(11, lambda z: np.interp(z, [.45, 1.1, 1.5, 1.8, 2.1], [.046, .030, .012, .006, .003]), 7, .30, .8)
    coat = [(.30, 0, .040, .385, .310), (.85, 0, .035, .355, .285), (1.25, 0, .020, .325, .252), (1.58, 0, .008, .298, .228), (1.82, 0, .0, .295, .212), (1.99, 0, .012, .284, .178), (2.09, 0, .03, .220, .134), (2.17, 0, .045, .135, .108)]
    cloth(G, coat, lambda th, z: pl(th, z) * (.35 + .65 * np.clip((np.abs(th) - op(z)) / .5, 0, 1)), lambda z: (op(z), np.full_like(z, 9.)), .034, gents.rag(5, .010, 4)); edge(G, coat, lambda z: float(op(z)) + .02, .33, 1.95, .009, 24, .001)
    cloth(G, [(z, x, y, a + .020, b + .022) for z, x, y, a, b in coat if z > 1.2], lambda th, z: .012 * np.clip((np.abs(th) - op(z)) / .5, 0, 1), lambda z: (op(z) - .04, op(z) + np.interp(z, [1.3, 1.6, 1.9, 2.05], [.04, .34, .52, .45])), .030, k=.004)       # wide lapels
    G.tube([(-.14, -.06, 2.05), (-.155, .035, 2.14), (-.10, .125, 2.19), (0, .155, 2.20), (.10, .125, 2.19), (.155, .035, 2.14), (.14, -.06, 2.05)], [.022, .036, .042, .044, .042, .036, .022], .012, sp=4, flat=((0, 0, 1), 1.9)); G.tube([(0, .035, 2.10), (0, .0, 2.22)], [.105, .095], .012); G.box((0, -.115, 2.10), (.075, .012, .028), .008, .006)
    for i in range(6): h, ok = G.hit(V(.0, -1, 1.30 + i * .11), (0, 1, 0)); G.ell(h[0], (.012, .008, .012), .002)
    shR, elR, wrR = (-.280, .02, 2.02), (-.405, .070, 1.60), (-.400, -.130, 1.26); shL, elL, wrL = (.280, .02, 2.02), (.420, .080, 1.60), (.335, -.180, 1.42)
    for sh, el, wr, k in ((shR, elR, wrR, 11), (shL, elL, wrL, 21)): G.tube([V(*sh) + V(-.05 * np.sign(sh[0]), 0, .018), V(*sh), lerp(V(*sh), V(*el), .2)], [.09, .104, .10], .06); sleeve(G, sh, el, wr, r=(.112, .108, .106, .096, .088), amp=.010, seed=k, end=.94)
    G.apply(V(-.62, -.40, .86), V(-.22, .05, 1.24), .01, lambda P: np.minimum(d_ell(P, V(-.43, -.17, 1.06), V(.060, .165, .165)), d_seg(P, V(-.40, -.17, 1.06), V(-.385, -.17, 1.06), .225, .225) * .0 + np.maximum(np.sqrt(((P[1] + .17) / 1.0) ** 2 + (P[2] - 1.06) ** 2) - .235, np.abs(P[0] + .385) - .012)))      # soft hat, held against the thigh by its brim
    hd = V(.0, -.050, 2.240); H = Grid(hd + V(-.23, -.29, -.24), hd + V(.23, .30, .42), .0044); R = rot((0, 0, 1), 6) @ rot((1, 0, 0), -4); head(H, R, hd, .345, fem=0, age=.8, eyes=2, es=1.05, neck=False, deep=.012); H.local(R, hd, .345); H.tube([(0, .10, .34), (0, .13, -.12)], [.185, .20], .08); H.ell((0, .10, .69), (.300, .345, .305), .05); rs = np.random.RandomState(2)
    for s in (1, -1):
        for i, P in enumerate([[(.12, -.28, .92), (.24, -.12, .97), (.31, .10, .84), (.24, .32, .56)], [(.23, -.23, .80), (.32, -.06, .80), (.35, .12, .64), (.20, .36, .42)], [(.28, -.10, .62), (.345, .02, .60), (.33, .20, .44), (.14, .38, .28)]]): lock(H, [(s * a, b, c) for a, b, c in P], [.045, .062, .060, .034], (0, .10, .60), n=4, k=.030, groove=.0065, seed=i + (7 if s > 0 else 0), wave=.05)
        lock(H, [(s * .012, -.42, .285), (s * .09, -.42, .262), (s * .17, -.35, .20), (s * .20, -.27, .10)], [.020, .036, .032, .014], (0, -.1, .3), n=4, k=.016, groove=.006, seed=3 + s)
        for i in range(6): x = .05 + .045 * i; lock(H, [(s * x, -.36 + .30 * x, .16 + .30 * x), (s * (x + .010), -.40 + .32 * x, .05 + .27 * x), (s * (x * .95), -.41 + .36 * x, -.06 + .32 * x), (s * x * .8, -.38 + .3 * x, -.15 + .36 * x)], [.036, .050, .044, .018], (0, -.05, .2), n=3, k=.030, groove=.007, seed=i * 2 + (s > 0), wave=.06)      # full beard
    H.world(); S.put(G, "coat", 13000, lambda p: .25 + .35 * (p[:, 2] > 1.5)); S.put(H, "head", 5200, lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02))
    gents.hands(lambda g, n, k, w: S.put(g, n, k, w), ((wrR, (.05, -.25, -1.), (-1., .0, .1), -1, (.75, .75, .8, .85)), (wrL, (-.70, -.60, -.10), (-.2, .35, -1.), 1, (.35, .40, .45, .55)))); GRIDS.extend([G, H])
    S.poly(lambda l: (lambda b: (b.mat(S.m), b.rect([(0, -.10), (0, .0), (-.012, .012)], .42, .40), b.obj("plinth", 35))[-1])(Build())); [o.data.transform(mathutils.Matrix.Translation((0, 0, .1)) @ mathutils.Matrix.Scale(1.07, 4)) for l in S.l for o in l]
    ship2("mp_schurz", S.l, (24, 80, 1e9)); return S.l[0]

def officer(S, yaw, at, wash):
    """one of the two generals: uniform coat, sash, sword; right hand held out to the other"""
    S.T = mathutils.Matrix.Translation(at) @ mathutils.Matrix.Rotation(math.radians(yaw), 4, "Z") @ mathutils.Matrix.Scale(1.06 if wash else 1.02, 4); G = Grid(*gents.SIZE, .0085); lean = lambda z: (0. * z, -.02 * smooth(np.float64((z - 1.3) / .7)))
    st = -.30 if not wash else -.18; gents.limbs(G, dict(R=((-.115, -.01, 1.34), (-.120, st + .02, .745), (-.135, st + .06, .14), (-.215, st - .30, .035), (-.2, -1, 0)), L=((.115, .02, 1.34), (.150, .10, .735), (.170, .22, .135), (.30, -.10, .035), (.35, -1, 0))), None)
    for s, a, b in ((-1, V(-.128, st + .03, .70), V(-.135, st + .06, .18)), (1, V(.155, .125, .70), V(.170, .22, .18))): wrap(G, a, b, (.098, .088, .080), .007, 3, (0, -1, 0), (1, 1), 4 + s, .02); G.tube([a - V(0, 0, .0), a - V(0, 0, .06)], .102, .01)      # riding boots
    gents.dress(G, dict(lean=lean, neck=V(0, -.02, 0), rag=.010, buttons=7, coat=[(.78, 0, .090, .330, .260, 1), (1.05, 0, .065, .305, .235, 1), (1.32, 0, .030, .275, .208, 1), (1.56, 0, .012, .248, .192, 1), (1.82, 0, .0, .278, .202, 1), (1.99, 0, .012, .282, .176, 1), (2.09, 0, .03, .215, .130, 1), (2.16, 0, .045, .130, .105, 1)],
        open=lambda z: np.interp(z, [.8, 1.1, 1.40, 1.62, 1.86, 2.0, 2.1], [1.25, 1.05, .70, .45, .28, .30, .60]), pleats=pleats(11, lambda z: np.interp(z, [.76, 1.25, 1.50, 1.75, 2.1], [.044, .028, .010, .005, .003]), 5 + wash, .30, .8), lapel=lambda z: np.interp(z, [1.55, 1.70, 1.86, 1.98, 2.10], [.30, .46, .55, .50, .40])))
    for s in (1, -1): G.ell((s * .285, .015, 2.105), (.075, .085, .026), .01); [G.tube([(s * (.30 + .035 * math.cos(t)), .015 + .06 * math.sin(t), 2.095), (s * (.345 + .03 * math.cos(t)), .015 + .075 * math.sin(t), 2.02)], .012, .008) for t in np.linspace(-1.4, 1.4, 6)]      # epaulettes
    G.tube([(-.23, -.12, 1.50), (0, -.225, 1.45), (.24, -.12, 1.42), (.29, .04, 1.40)], [.035, .040, .038, .032], .012, sp=4, flat=((0, 0, 1), 1.6)); G.tube([(.33, -.05, 1.36), (.40, .20, .95), (.47, .44, .50)], [.022, .020, .013], .01); G.tube([(.33, -.05, 1.36), (.30, -.16, 1.50)], [.018, .016], .008); G.ell((.315, -.10, 1.43), (.05, .04, .02), .01)
    shR, elR, wrR = (-.268, .0, 2.040), *(((-.390, -.130, 1.70), (-.150, -.450, 1.50)) if wash else ((-.330, -.130, 1.70), (-.030, -.430, 1.56))); shL, elL, wrL = ((.275, .005, 2.045), (.460, .070, 1.70), (.350, -.170, 1.50)) if wash else ((.275, .005, 2.045), (.42, -.18, 2.22), (.37, -.40, 2.46))
    gents.armpit(G, shR, elR, wrR, 11); gents.armpit(G, shL, elL, wrL, 21); hd = V(0, -.055, 2.240); H = gents.face(hd, rot((0, 0, 1), -8 if wash else 10) @ rot((1, 0, 0), 2 if wash else -4), .350, True); S.put(G, "coat", 12000, lambda p: .25 + .35 * (p[:, 2] > 1.5)); S.put(H, "head", 3800, lambda p: .2 + .5 * (p[:, 1] < hd[1] - .02))
    gents.hands(lambda g, n, k, w: S.put(g, n, 1100, w), ((wrR, (.25, -1, -.05), (1, .2, 0), -1, (.35, .4, .45, .5)), (wrL, (-.2, -.5, .8) if not wash else (-.5, -.4, -.7), (-.9, .1, .1), 1, (.8, .85, .9, .95))))
def lafayette(shot=None):
    S = start("mp_lafayette", GREEN); officer(S, 74, (-.50, .0, 0), False); officer(S, -60, (.50, .0, 0), True); S.T = None; G = Grid((-.75, -.35, .0), (.75, .75, 3.60), .0125)      # the flags stand behind them, furled round their staffs
    f = pleats(9, lambda z: np.interp(z, [.1, 1.5, 2.4, 3.0], [.085, .062, .045, .020]), 3, 1.1, .7, .4, .6); cloth(G, [(.06, -.02, .16, .34, .22), (.7, .0, .20, .28, .20), (1.5, .0, .24, .21, .17), (2.2, .0, .26, .15, .13), (2.65, .0, .26, .085, .080), (2.95, .0, .27, .075, .065), (3.12, .0, .27, .040, .040)], f, None, None, gents.rag(5, .05, 2), k=.02)
    a, b = V(-.03, .22, .1), V(.01, .29, 3.24); G.tube([a, b], .028, .01); G.ell(b + V(0, 0, .10), (.055, .022, .13), .01); G.ell(b, (.045, .045, .04), .01)
    S.put(G, "flags", 7000); GRIDS.append(G); S.poly(lambda l: (lambda b: (b.mat(S.m), b.rect([(0, -.12), (0, .0), (-.02, .02)], 1.30, .85), b.obj("plinth", 35))[-1])(Build())); [o.data.transform(mathutils.Matrix.Translation((0, 0, .12))) for l in S.l for o in l]; ship2("mp_lafayette", S.l, (26, 90, 1e9)); return S.l[0]

def bear(shot=None):
    S = start("mp_bear", GREEN); G = Grid((-1.25, -.85, -.05), (1.15, .85, 2.35), .0105); rs = np.random.RandomState(5)
    G.ell((.08, -.08, .20), (1.02, .72, .46), .1); G.ell((.05, .36, .85), (.62, .26, .85), .22); G.ell((.66, .10, .95), (.17, .36, .62), .20, R=rot((0, 1, 0), 8)); G.tube([(-.22, .05, .35), (-.38, .05, .90), (-.58, -.05, 1.36), (-.92, -.18, 1.70)], [.42, .30, .24, .13], .18, sp=4, flat=((0, 1, 0), 1.5)); G.ell((-.12, .02, 1.50), (.98, .54, .15), .16, R=rot((0, 1, 0), 9)); G.ell((.55, -.12, 1.32), (.36, .36, .13), .14, R=rot((0, 1, 0), 28)); G.ell((.20, -.30, .92), (.40, .42, .40), .12, cut=True)      # foot, curling back and the overhanging lip of the rock
    w, P = G.win((-1.25, -.85, 0), (1.15, .85, 2.0), 0); u = P[2] * 1.0 + .38 * P[0] + .10 * np.sin(P[0] * 3.1 + 1) + .07 * np.sin(P[1] * 4.3 + P[0] * 2); G.f[w] += (.010 * np.abs(np.sin(u * 14 + 1.6 * np.sin(P[0] * 5 + P[2] * 3))) * (.4 + .6 * np.sin(P[0] * 2.3 + P[2] * 1.7 + 1) ** 2) + .005 * np.sin(u * 37 + 2 * np.sin(P[1] * 6)) + .012 * np.sin(P[0] * 6 + P[1] * 5) * np.sin(P[2] * 7)).astype(np.float32)      # the modelling runs in long hollows like water-worn strata
    for p, q, r0, r1 in (((.42, .12, 1.62), (-.38, .02, 1.96), .23, .29), ((-.42, -.05, 1.98), (-.40, -.40, 1.84), .23, .15)): G.tube([p, lerp(V(*p), V(*q), .5) + V(0, 0, .04), q], [r0, (r0 + r1) / 2 + .02, r1], .10, sp=4)       # bear: trunk, neck bent over the edge
    hc = V(-.38, -.52, 1.72); Rb = rot((1, 0, 0), 52); G.local(Rb, hc, 1.); G.ell((0, 0, 0), (.150, .175, .140), .06); G.tube([(0, -.10, -.02), (0, -.27, -.04)], [.092, .062], .05); G.ell((0, -.315, -.02), (.034, .025, .025), .01); [G.ell((s_ * .125, .06, .10), (.050, .025, .05), .02) for s_ in (-1, 1)]; [G.ell((s_ * .058, -.13, .070), .013, .006, cut=True) for s_ in (-1, 1)]; G.world()
    for P, R in (([(-.56, -.10, 1.92), (-.80, -.40, 1.74), (-.84, -.56, 1.42)], [.14, .115, .085]), ([(-.12, -.15, 1.90), (-.05, -.44, 1.78), (-.14, -.58, 1.66)], [.13, .11, .08]), ([(.38, -.12, 1.62), (.40, -.38, 1.58), (.22, -.48, 1.50)], [.17, .13, .085]), ([(.45, .25, 1.56), (.74, .28, 1.42), (.86, .08, 1.30)], [.16, .12, .08])): G.tube(P, R, .06, sp=4); G.ell(P[-1], (R[-1] * 1.15,) * 3, .03); [G.tube([V(*P[-1]) + V(-.05 + .035 * j, -.06, -.04), V(*P[-1]) + V(-.05 + .035 * j, -.095, -.09)], [.016, .006], .008) for j in range(4)]
    # the faun crouches in the hollow under the ledge
    o = V(.33, .08, .04); c = lambda *a: V(*a) + o; G.tube([c(-.10, -.36, .52), c(-.12, -.40, .74), c(-.16, -.44, .95)], [.120, .108, .115], .04, sp=3, flat=((1, 0, 0), 1.25)); hd = c(-.18, -.52, 1.02); Rf = rot((0, 0, 1), -30) @ rot((1, 0, 0), 10); head(G, Rf, hd, .215, fem=.3, age=0, eyes=1); G.local(Rf, hd, .215)
    for i in range(18): t = rs.uniform(-1.6, 1.6); G.ell((.29 * math.sin(t), .10 + .26 * rs.uniform(-1, 1), .78 + .22 * math.cos(t)), rs.uniform(.07, .11), .02)
    for s in (1, -1): G.tube([(s * .30, .06, .47), (s * .44, .10, .60)], [.05, .015], .02); G.tube([(s * .12, -.22, .95), (s * .16, -.27, 1.12)], [.045, .02], .02)
    G.world(); arm(G, c(-.28, -.42, .90), c(-.40, -.56, .72), c(-.20, -.70, .62), .55); arm(G, c(-.02, -.42, .90), c(.14, -.44, .70), c(.24, -.54, .44), .55)
    for a, b, d in ((c(-.20, -.42, .50), c(-.30, -.74, .62), c(-.22, -.82, .20)), (c(0, -.42, .50), c(-.06, -.78, .60), c(-.12, -.84, .16))): G.tube([a, lerp(a, b, .5), b], [.105, .095, .068], .03); G.tube([b, lerp(b, d, .4) + V(0, .03, 0), d], [.064, .054, .034], .03, sp=3); G.ell(d + V(0, -.04, -.03), (.032, .060, .028), .02); [G.tube([lerp(a, b, t) + V(-.05, -.02, .03), lerp(a, b, t + .16) + V(.04, -.04, -.02)], [.012, .02], .02, sp=3) for t in (.1, .25, .4, .55, .7)]
    w, P = G.win((-1.2, -.8, 1.45), (.9, .6, 2.3), 0); G.f[w] += (.010 * np.sin(P[0] * 47 + 6 * np.sin(P[2] * 9)) * np.sin(P[2] * 21 + P[1] * 17 + 3 * np.sin(P[0] * 7))).astype(np.float32) * (P[2] > 1.72 - .25 * P[0])      # shaggy coat
    S.put(G, "group", 26000, lambda p: .3 + .5 * ((np.abs(p[:, 0] - .18) < .40) & (p[:, 1] < -.35) & (p[:, 2] > .4)) + .3 * (p[:, 2] > 1.6)); GRIDS.append(G); ship2("mp_bear", S.l, (20, 60, 400), collide=True); return S.l[0]
def preview(path, o):
    """like mx.preview, with a pale clay so that the forms can be judged"""
    m = bpy.data.materials.new("clay"); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.35, .36, .33, 1)
    for q in o: q.data.materials.clear(); [q.data.materials.append(m) for _ in range(4)]
    mx.preview(path, o, res=(700, 900), samples=16)
def granite_dark(P, N, A):
    n = fbm(P, 60, 3); c = mix(rgb(122, 116, 108), rgb(156, 149, 140), (n - .3) * 2.2); return mix(c, rgb(74, 70, 66), np.clip(1.15 - A * 1.2, 0, .7))
def relief_slab(shot=None):
    """the shallow carving on the front of the Schurz pedestal: people at either side of an inscribed stone"""
    S = start("mp_relief", BROWN); g = mat("GRANITE", (78, 78, 78)); S.m = g; MARK[(78, 78, 78)] = granite_dark; G = Grid((-.70, -.13, -.70), (.70, .10, .70), .0065); G.box((0, .04, 0), (.66, .05, .66), .004, 0); G.box((0, -.012, -.08), (.27, .030, .42), .006, .004); G.box((0, -.018, .36), (.30, .034, .035), .006, .004); G.box((0, -.018, -.52), (.31, .034, .035), .006, .004)
    G.local(np.diag([1., .34, 1.]), (0, -.012, 0), 1.); rs = np.random.RandomState(4)
    for x, s_, ph, h in ((-.52, 1, 0, .98), (-.38, 1, 1, .90), (.50, -1, 2, 1.0), (.36, -1, 3, .84)):
        z0 = -.62; G.tube([(x, 0, z0 + .46 * h), (x + .01 * s_, -.02, z0 + .60 * h), (x, 0, z0 + .84 * h)], [.085, .078, .095], .03, sp=3); G.ell((x + .015 * s_, -.02, z0 + .98 * h), (.056, .070, .074), .015); G.tube([(x, 0, z0 + .86 * h), (x + .008 * s_, -.01, z0 + .93 * h)], .035, .01)
        for k, (dx, r) in enumerate(((-.035, .058), (.045, .055))): G.tube([(x + dx * .7, 0, z0 + .46 * h), (x + dx + .035 * s_ * (k - .3), -.04 * k, z0 + .25 * h), (x + dx * 1.2, 0, z0 + .02)], [r * 1.2, r, r * .62], .02, sp=3); G.ell((x + dx * 1.2 + .035 * s_, -.02, z0 + .015), (.055, .05, .022), .01)
        G.tube([(x + .06 * s_, -.05, z0 + .80 * h), (x + .13 * s_, -.10, z0 + .64 * h), (x + .20 * s_, -.08, z0 + (.74 if ph % 2 else .56) * h)], [.034, .029, .020], .012, sp=3)
        for i in range(7): a = rs.uniform(-.07, .07); G.tube([(x + a, -.09, z0 + .78 * h), (x + a * .6 + .02 * s_, -.10, z0 + .5 * h), (x + a * 1.4, -.07, z0 + .12)], [.006, .012, .010], .012, cut=bool(i % 2), sp=4)
    G.world(); S.put(G, "relief", 9000); GRIDS.append(G)
    ship2("mp_relief", S.l, (10, 35, 200), stone=.9); return S.l[0]
ALL = {"mp_relief": relief_slab, "mp_schurz": schurz, "mp_lafayette": lafayette, "mp_bear": bear}
if __name__ == "__main__" and "--" in sys.argv:
    names, shot = args()
    for n in names or ALL: o = ALL[n](shot); shot and preview(os.path.join(shot, n + '.png'), o)
