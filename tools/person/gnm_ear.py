"""The folds of the outer ear. GNM Head has the rim and the hollow and little between them: no fork of the inner fold (antihelix), no lid before the opening (tragus) and no notch under it. They are built here as height in millimetres over the ear of the model as it comes,
a little different for every person and for left and right. gnm.py moves the corners by it (so thickness and shade follow), gnm_skin.py draws into the normals what the net of some 3 mm is too coarse for.
Places: millimetres from the middle of the ear, forward and up."""
import numpy as np
MID = np.array([.27207, .01820])      # up, forward: the middle of the ear of the model, metres
gauss = lambda d, r: np.exp(-(d / r) ** 2)
def along(q, line, n=60):
    """distance to a smooth line through the places given, and where on it (0..1)"""
    from scipy.interpolate import CubicSpline
    line = np.array(line, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]; P = CubicSpline(t / t[-1], line)(np.linspace(0, 1, n)); d = np.full(len(q), 1e9); at = np.zeros(len(q))
    for i in range(n - 1): e = P[i + 1] - P[i]; f = np.clip((q - P[i]) @ e / (e @ e), 0, 1); k = np.linalg.norm(q - P[i] - f[:, None] * e, axis=1); m = k < d; d[m] = k[m]; at[m] = (i + f[m]) / (n - 1)
    return d, at
def build(c, side):
    """what is this person's own in an ear: how strong each fold is and where it lies"""
    r, s = c['rng']('ear folds'), c['rng']('ear folds ' + side); return dict(k=r.uniform(.70, 1.25, 9) * s.uniform(.90, 1.10, 9), at=r.normal(0, .55, (9, 2)) + s.normal(0, .25, (9, 2)))
def folds(p, b):
    """height, mm, for places p of the model (metres, x to the left, y up, z ahead); b: build(). Only the front of an ear is meant, see front()"""
    q = np.stack([p[:, 2] - MID[1], p[:, 1] - MID[0]], 1) * 1000; h = np.zeros(len(p)); m = np.linalg.norm(q, axis=1) < 45; q = q[m]; k, a = b['k'], np.clip(b['at'], -1.1, 1.1); fork = np.array([-6.6, 9.]) + a[0]; e = lambda t, x, y: np.clip(np.minimum(t / x if x else 1, (1 - t) / y if y else 1), 0, 1) ** .7
    d, t = along(q, [(1.5, -10.5), (-3.6, -8.), (-7.0, -1.5), fork]); body = 3.1 * k[0] * gauss(d, 2.4) * e(t, .12, 0)
    d, t = along(q, [fork, (-6.4, 14.), (-4.4, 18.2), (-1.2, 21.6)] + a[1] * [[0], [.4], [1], [1]]); up = 2.3 * k[1] * gauss(d, 2.6) * (1 - .45 * t) * e(t, 0, .2)
    d, t = along(q, [fork, (-3.2, 12.4), (1.2, 14.6), (5.2, 18.)] + a[2] * [[0], [.4], [1], [.5]]); low = 2.9 * k[2] * gauss(d, 1.9) * (1 - .3 * t) * e(t, 0, .2)
    d, t = along(q, [(-9.0, -10.), (-11.8, -3.), (-12.2, 6.), (-10.4, 14.5), (-5.4, 22.2)]); groove = -1.9 * k[3] * gauss(d, 1.9) * e(t, .3, .15)
    w = lambda x, y, u, v, an=0.: (lambda z: np.exp(-((z[:, 0] * np.cos(an) + z[:, 1] * np.sin(an)) / u) ** 2 - ((z[:, 1] * np.cos(an) - z[:, 0] * np.sin(an)) / v) ** 2))(q - np.array([x, y]))
    fossa = -1.9 * k[4] * w(-.8 + a[4][0] * .5, 17.6, 3.0, 2.6); lid = 2.6 * k[5] * w(10.4, -1.6 + a[5][1], 3.0, 4.6, .2); notch = -1.7 * k[6] * w(6.4 + a[6][0] * .5, -9.6, 2.0, 2.4); knob = 2.3 * k[7] * w(.6 + a[7][0], -10.4 + a[7][1] * .4, 2.9, 2.2); hole = -1.8 * k[8] * w(5.2, -2.6, 2.6, 3.4)
    d, t = along(q, [(10.5, 9.5), (6.6, 5.6), (1.6, 3.6)]); root = 1.1 * gauss(d, 2.0) * e(t, .3, .35)
    h[m] = (body ** 5 + up ** 5 + low ** 5 + 1e-9) ** .2 + np.minimum(groove, fossa) + lid + notch + knob + hole + root; return h
def front(g, V):
    """the outer side of an ear, 0..1 for every corner, and the way out of it"""
    from gnm_shape import vnormals
    T = g.T[g.on('skin')]; n = vnormals(V, T); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); w = np.bincount(E[:, 0], minlength=len(V))[:, None]; s = n.copy()
    face = np.clip((np.abs(n[:, 0]) * np.sign(n[:, 0] * V[:, 0]) + .55 * n[:, 2] + .15) / .5, 0, 1)
    for _ in range(4): s = .4 * s + .6 * np.stack([np.bincount(E[:, 0], s[E[:, 1], k], minlength=len(V)) for k in range(3)], 1) / np.maximum(w, 1)
    for _ in range(2): face = .4 * face + .6 * np.bincount(E[:, 0], face[E[:, 1]], minlength=len(V)) / np.maximum(w[:, 0], 1)
    return face, s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-9)
def heights(g, c):
    """for every corner of the model, mm"""
    h = np.zeros(len(g.V0)); near = np.nonzero((g.G['ears'] > .02) | (np.abs(g.V0[:, 0]) > .05) & (np.linalg.norm(g.V0[:, 1:] - MID, axis=1) < .034))[0]; face, _ = front(g, g.V0)
    for side in ('left', 'right'): i = near[(g.V0[near, 0] > 0) == (side == 'left')]; h[i] = folds(g.V0[i], build(c, side)) * face[i]
    T = g.T[g.on('skin')]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); l = 1 / np.maximum(np.linalg.norm(g.V0[E[:, 0]] - g.V0[E[:, 1]], axis=1), 3e-4); w = np.maximum(np.bincount(E[:, 0], l, minlength=len(h)), 1e-9)
    for _ in range(3): h = .45 * h + .55 * np.bincount(E[:, 0], l * h[E[:, 1]], minlength=len(h)) / w      # neighbours on a steep wall must not go different ways, that made the edge of the hollow ragged
    return h
def sculpt(g, V, c):
    """the head with its ears folded"""
    _, out = front(g, V); return V + out * (heights(g, c) * .001)[:, None]
def rest(g, S, c):
    """what the net leaves out of the folds, mm, for every place of the picture S: goes into the normals"""
    p = S.at(g.V0).astype(float); face = S.at(front(g, g.V0)[0]); near = np.nonzero((np.abs(p[:, 0]) > .05) & (np.linalg.norm(p[:, 1:] - MID, axis=1) < .034) & (face > .02))[0]; h = np.zeros(len(p), np.float32)
    for side in ('left', 'right'): i = near[(p[near, 0] > 0) == (side == 'left')]; h[i] = folds(p[i], build(c, side)) * face[i]
    return h - S.at(heights(g, c)).astype(np.float32)
