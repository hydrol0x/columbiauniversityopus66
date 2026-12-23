"""Carving shared by the three halls round the Avery court (b_fayerweather, b_schermerhorn, b_avery): acanthus leaves, scrolled consoles, dirt.
  acan      lobed leaf with a midrib along a centre line          sconsole  S-shaped bracket with a hanging leaf, wall at y = 0, top at z = 0
  dirt      paint function for mexport.export: dark hollows, rain-washed tops"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
def sm(a, b, x): return smooth((np.asarray(x, float) - a) / (b - a))
def acan(b, P, N, W, lob=4, l=0, ser=.42, cup=.22, back=.010, rel=1., rib=.10):
    """P (k,3) centre line, N (k,3) or (3,) outward normals, W (k,) full widths. Outline in lob pairs of lobes that point to the tip, a raised midrib, a hollow between the lobes"""
    P = A(P, float); N = np.broadcast_to(A(N, float), P.shape); W = np.broadcast_to(np.asarray(W, float), (len(P),)); m = (lob * 6 + 1, lob * 3 + 1, max(4, lob + 2))[l]; nu = (9, 5, 3)[l]; q = np.linspace(0, len(P) - 1, len(P)); t = np.linspace(0, 1, m); C = spline(np.column_stack([P, N, W]), 12); f = np.linspace(0, len(C) - 1, m); C = np.stack([np.interp(f, np.arange(len(C)), C[:, i]) for i in range(7)], 1); P, N, W = C[:, :3], C[:, 3:6], np.maximum(C[:, 6], .002)
    T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); S = np.cross(N, T); S /= np.maximum(np.linalg.norm(S, axis=1, keepdims=True), 1e-9); N = np.cross(T, S); u = np.linspace(-1, 1, nu); G = np.zeros((m, nu, 3)); wm = W.max()
    for j, x in enumerate(u):
        a = abs(x); ph = (t * lob - .30 * a) % 1; saw = np.where(ph < .72, ph / .72, (1 - ph) / .28); e = 1 - ser * (1 - saw) * a ** 2; fade = np.clip((1 - t) * 6, 0, 1); h = wm * rel * (rib * math.exp(-(x / .16) ** 2) + .10 * (saw - .5) * a * fade - cup * .5 * a * a + .05 * math.sin(a * PI)) * np.minimum(1, W / wm * 1.6)
        G[:, j] = P + S * (x * .5 * W * e)[:, None] + T * (.20 * a * W * saw * fade * ser)[:, None] + N * h[:, None]
    b.grid(G)
    if back: b.grid(G - N[:, None] * (back + .02 * W)[:, None, None], flip=True)
def relief(b, Q, w, h, n):
    """raised fillet along the polyline Q (k,3) lying in a plane with normal n"""
    Q = A(Q, float); T = np.gradient(Q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); n = unit(n); S = np.cross(np.repeat(n[None], len(Q), 0), T); w = np.broadcast_to(np.asarray(w, float), (len(Q),))[:, None]; b.grid(np.stack([Q - S * w * .5, Q - S * w * .3 + n * h, Q + S * w * .3 + n * h, Q + S * w * .5], 1))
def spath(U, ru, Vc, rv, turns, l):
    """centre line of an S scroll in the plane (out, up): eye of the upper volute, over its top and front, back in and round the lower one; returns points, index of the top, index of the foot"""
    k = (16, 9, 5)[l]; out = []; t = np.linspace(0, 1, int(k * turns * 1.6))[:-1]; g = np.radians(90 + 360 * turns * (1 - t)); r = ru * (.13 + .87 * t ** .9); out += [(U[0] + a * math.cos(c), U[1] + a * math.sin(c)) for a, c in zip(r, g)]; i0 = len(out)
    g0, g1 = -38, 150; out += [(U[0] + ru * math.cos(c), U[1] + ru * math.sin(c)) for c in np.radians(np.linspace(90, g0, k))]; a = V(*out[-1]); q = math.radians(g1); c = V(Vc[0] + rv * math.cos(q), Vc[1] + rv * math.sin(q)); ta = V(math.sin(math.radians(g0)), -math.cos(math.radians(g0))); tc = V(-math.sin(q), math.cos(q)); L = np.linalg.norm(c - a) * 1.15
    for s in np.linspace(0, 1, k + 1)[1:-1]: h = [2 * s ** 3 - 3 * s * s + 1, s ** 3 - 2 * s * s + s, -2 * s ** 3 + 3 * s * s, s ** 3 - s * s]; p = h[0] * a + h[1] * ta * L + h[2] * c + h[3] * tc * L; out.append((p[0], p[1]))
    out += [(Vc[0] + rv * math.cos(x), Vc[1] + rv * math.sin(x)) for x in np.radians(np.linspace(g1, 270, max(3, k // 3)))]; i1 = len(out) - 1; t = np.linspace(0, 1, int(k * (turns * .8) * 1.5))[1:]; g = np.radians(270 + 360 * turns * .8 * t); r = rv * (1 - .85 * t ** 1.1); out += [(Vc[0] + a * math.cos(x), Vc[1] + a * math.sin(x)) for a, x in zip(r, g)]; return A(out, float), i0, i1
def sconsole(b, l, w, H, U, ru, Vc, rv, leaf=.6, turns=1.6, taper=.10, cheek=True, xf=None):
    """w: width; H: height of the scroll; U, Vc: centres (out, up from the top) of the volutes; leaf: length of the acanthus hanging under it; xf(P) maps (across, out, up) to the model"""
    Q, i0, i1 = spath(U, ru, Vc, rv, turns, l); f = xf or (lambda p: p * [1, -1, 1]); n = len(Q); T = np.gradient(Q, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); M = np.stack([-T[:, 1], T[:, 0]], 1); hw = w * .5 * (1 - taper * np.clip(-Q[:, 1] / H, 0, 1))      # M: outward (left of the run is outside: the run turns clockwise round the upper volute)
    pr = [(-1, -.010), (-1, 0), (-.80, .004), (-.74, -.020), (-.40, .006), (0, .016), (.40, .006), (.74, -.020), (.80, .004), (1, 0), (1, -.010)] if l == 0 else [(-1, 0), (-.7, -.012), (0, .012), (.7, -.012), (1, 0)] if l == 1 else [(-1, 0), (1, 0)]; k = w / .42
    a, z = (0, n) if l < 2 else (i0, n); R = np.zeros((z - a, len(pr), 3))
    for j, (x, h) in enumerate(pr): R[:, j] = np.column_stack([x * hw[a:z], Q[a:z] + M[a:z] * h * k])
    det = np.linalg.det(np.stack([f(V(1, 0, 0)) - f(V(0, 0, 0)), f(V(0, 1, 0)) - f(V(0, 0, 0)), f(V(0, 0, 1)) - f(V(0, 0, 0))])); sg = det > 0; b.grid(f(R), flip=sg)
    for e in (1, -1):
        O = Q[i0:i1 + 1]; x = e * hw[i0:i1 + 1]; g = np.stack([np.column_stack([x, 0 * x, O[:, 1]]), np.column_stack([x, O])], 1); b.grid(f(g), flip=(e < 0) ^ sg); c = [(e * hw[i1], Vc[0] + rv * math.cos(q), Vc[1] + rv * math.sin(q)) for q in np.radians(np.arange(0, 360, (20, 36, 60)[l]))]; b.ngon(f(A(c)), flip=(e > 0) ^ sg)
        if l < 2:
            Z = np.column_stack([e * (hw + .0005), Q]); d = np.concatenate([np.linspace(.35, 1, i0), np.ones(i1 - i0), np.linspace(1, .35, n - i1)]); I = Q - M * (.5 * .034 * k * d)[:, None]; relief_x(b, np.column_stack([e * hw, I]), .034 * k * d, .016 * k, e, f, sg)
            for c, r in ((U, ru), (Vc, rv)): q = f(V(e * w * .49, *c)); b.ball(q, r * .17, (8, 5)[l], (5, 3)[l])
            if cheek and l == 0:
                y0, z0 = Vc[0] * .55, Vc[1] + rv * .6; y1, z1 = U[0] * .72, U[1] - ru * 1.02; X = e * w * (.5 - .5 * taper * .7) ; pts = [(X, y0, z0), (X + e * .016, (y0 + y1) / 2 * .98, (z0 + z1) / 2), (X + e * .022, y1, z1)]; acan(b, [f(V(*p)) for p in pts], f(V(e, 0, 0)) - f(V(0, 0, 0)), A([.10, .17, .05]) * k, 3, 1, back=.0)
    if leaf:
        z = Vc[1] - rv; o = Vc[0]; k2 = w / .42; F = lambda x, y, z: f(V(x, y, z)); y = f(V(0, 1, 0)) - f(V(0, 0, 0)); X = f(V(1, 0, 0)) - f(V(0, 0, 0)); L = leaf; c = lambda *p: [F(*q) for q in p]
        acan(b, c((0, o * .62, z + .02), (0, o * .98, z - .10 * L), (0, o * .92, z - .42 * L), (0, o * .52, z - .78 * L), (0, o * .50, z - .97 * L), (0, o * .74, z - 1.0 * L)), [y + UP3 * .5, y + UP3 * .2, y - UP3 * .2, y - UP3 * .3, y + UP3 * .2, UP3], A([.24, .36, .34, .26, .18, .03]) * k2, 5 if l == 0 else 3, l, ser=.5, cup=.5)
        if l < 2:
            acan(b, c((0, o * .7, z + .03), (0, o * 1.20, z - .10 * L), (0, o * 1.18, z - .30 * L), (0, o * 1.28, z - .42 * L)), [y + UP3 * .6, y, y - UP3 * .2, y + UP3 * .4], A([.18, .24, .18, .03]) * k2, 3, l, ser=.5, cup=.45)
            for e in (1, -1): acan(b, c((e * .10 * k2, o * .4, z + .02), (e * .17 * k2, o * .55, z - .16 * L), (e * .15 * k2, o * .50, z - .50 * L), (e * .19 * k2, o * .52, z - .66 * L)), [y * .5 + X * e] * 4, A([.18, .26, .20, .03]) * k2, 4 if l == 0 else 2, l, ser=.5, cup=.4)
        b.box(tuple(np.minimum(F(-.11 * k2, 0, z - .80 * L), F(.11 * k2, o * .45, z + .02))), tuple(np.maximum(F(-.11 * k2, 0, z - .80 * L), F(.11 * k2, o * .45, z + .02))), "")
UP3 = V(0, 0, 1)
def relief_x(b, Q, w, h, e, f, sg):
    """fillet on a cheek: Q (x, out, up), raised along x by h"""
    T = np.gradient(Q[:, 1:], axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); S = np.stack([0 * T[:, 0], -T[:, 1], T[:, 0]], 1); w = np.asarray(w)[:, None]; n = V(e, 0, 0); g = np.stack([Q - S * w * .5, Q - S * w * .28 + n * h, Q + S * w * .28 + n * h, Q + S * w * .5], 1); b.grid(f(g), flip=(e > 0) ^ sg)
def dirt(dark=(.30, .27, .25), k=1.6, wash=.0, extra=None):
    """hollows go dark, faces turned to the sky stay clean; extra(P, N, A) -> more factors"""
    d = A(dark, float)
    def fn(P, N, A_):
        a = np.clip(A_ + wash * np.clip(N[:, 2], 0, 1), 0, 1); t = np.clip((1 - a) * k, 0, 1)[:, None]; out = 1 - t * (1 - d); return out if extra is None else out * extra(P, N, A_)
    return fn
