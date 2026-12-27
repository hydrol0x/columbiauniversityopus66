#!/usr/bin/env python3
"""Single hairs for heads seen from near by, laid over the cards of hair.py, and how much hair there is all round every place.
usage: strands.py assets/person/face [NAME ...]      reads tools/person/faces/NAME.json and NAME.bin, writes NAME_strands.bin

A head carries some hundred thousand hairs, 150 to the square centimetre and .07 to .08 mm thick, fewer, finer and shorter in the last centimetre before the hairline (trichoscopy: doi 10.2147/CCID.S394045, PMC7035527, PMC11753574). Here a line of places stands for a wisp of one to six of them side by side;
shaders/hairs.vert makes a ribbon of it that faces the eye, hairs.frag draws the hairs in it with their true width, covered in part where they are narrower than a pixel. They lie in the file in an order of chance: the first n of them are the same hair, thinner, so the number can go down with the distance without a jump.
The grid: how many hairs a straight line crosses from a place outwards, as a function of its direction (log(1 + n), mean and three slopes). Light that comes through hair is worked out from that number, as in Zinke, Yuksel, Weber and Keyser, "Dual Scattering Approximation for Fast Multiple Scattering in Hair" (2008), as told in arXiv 2405.10565."""
import os, struct, sys, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gnm import EYE_E, smooth
from hair import Head, Shell, UP, between, combed, fade as ribbons, grow, tops, unit
CELL = .005; MOST = 4.2      # log(1 + hairs) that fills a byte
def along(L, m, bend=.075):
    """m places on each line, nearer to each other where it bends"""
    n = len(L); s = np.linalg.norm(np.diff(L, axis=1), axis=2); a = np.concatenate([np.zeros((n, 1)), np.cumsum(s, 1)], 1); d = unit(np.diff(L, axis=1) + 1e-12); t = np.concatenate([np.zeros((n, 2)), np.arccos(np.clip((d[:, 1:] * d[:, :-1]).sum(2), -1, 1)) * (s[:, 1:] > 1e-5)], 1); q = a + bend * np.cumsum(t, 1) + np.arange(L.shape[1]) * 1e-9; out = np.empty((n, m, 3)); u = np.linspace(0, 1, m)
    for i in range(n): p = np.interp(u * q[i, -1], q[i], np.arange(L.shape[1])); k = np.minimum(p.astype(int), L.shape[1] - 2); f = (p - k)[:, None]; out[i] = L[i, k] * (1 - f) + L[i, k + 1] * f
    return out
def locks(r, root, side, count):
    """which of so many locks each hair belongs to: some take a finger's breadth of the scalp, some a few millimetres"""
    from scipy.spatial import cKDTree
    c = r.choice(len(root), count, replace=False); d, i = cKDTree(np.concatenate([root[c], side[c, None] * .5], 1)).query(np.concatenate([root, side[:, None] * .5], 1), k=3); size = r.lognormal(0, .50, count); return count, np.take_along_axis(i, np.argmin(d / size[i], 1)[:, None], 1)[:, 0]
def sway(H, r, K, L, count, own):
    """every lock has its own way: a little to the side, over or under its neighbours, some turned in at the end"""
    n, m = L.shape[:2]; t = np.linspace(0, 1, m)[None]; T = unit(np.gradient(L, axis=1)); f, nn = K.at(L); B = np.cross(T, nn); a = r.normal(0, .0058, count)[own][:, None]; b = r.uniform(0, 6.3, count)[own][:, None]; w = r.uniform(2.5, 5.5, count)[own][:, None]; over = r.normal(.0006, .0020, count)[own][:, None]; flare = .003 * r.random(count)[own][:, None] * smooth(.35, 1., t); turn = r.uniform(.006, .016, count)[own][:, None] * r.uniform(.9, 1.1, n)[:, None]
    Q = L + (B * (a * smooth(.12, .7, t) * np.sin(b + w * t))[..., None]) + nn * (over * smooth(.15, .45, t) + flare - turn * smooth(.80, 1., t) ** 1.6)[..., None]; e = H.off(Q.reshape(-1, 3)); return Q + e[1].reshape(Q.shape) * (np.maximum(np.minimum(.0012, H.off(L.reshape(-1, 3))[0]) - e[0], 0) * 1.).reshape(n, m, 1)
def bundle(r, L, root, side, count, pull, near=.012, own=None):
    """hairs draw together into locks towards their ends: each goes part of the way to the lock its root lies nearest to"""
    from scipy.spatial import cKDTree
    c = r.choice(len(L), min(count, len(L)), replace=False); d, i = cKDTree(np.concatenate([root[c], side[c, None] * .5], 1)).query(np.concatenate([root, side[:, None] * .5], 1)); D = L[c][i] - L; far = np.linalg.norm(D, axis=2).max(1); t = np.linspace(0, 1, L.shape[1])[None, :, None]
    if own is not None: mid = np.stack([np.stack([np.bincount(own, L[:, j, e], count) for e in range(3)], 1) for j in range(L.shape[1])], 1) / np.maximum(np.bincount(own, minlength=count), 1)[:, None, None]; D = mid[own] - L; far = np.linalg.norm(D, axis=2).max(1)
    return L + D * (pull * smooth(.04, 1., t)) * smooth(near * 2.2, near, far)[:, None, None] * r.uniform(.75, 1., len(L))[:, None, None]
def pick(H, r, n, dens): w = np.maximum(dens, 0); return r.choice(len(H.p), min(int(n), int((w > 0).sum())), replace=False, p=w / w.sum())
class Out:
    short = 99      # from which group on the hair is cropped
    def __init__(s): s.g = []
    def add(s, P, wide, hairs, thick, taper=.6, lit=0., soft=.90):
        """wide: of the ribbon, m; hairs: at most so many in it; thick: across a hair, m; lit: so much of what is shaded from the sky gets light all the same"""
        n, m = P.shape[:2]; t = np.linspace(0, 1, m)[None]; s.g.append(dict(P=P, w=np.broadcast_to(wide, (n,))[:, None] * (1 - (1 - taper) * smooth(soft, 1., t)), hairs=hairs, thick=thick, lit=np.broadcast_to(lit, (n,))))
def straight(H, r, h, O):
    """long hair, well kept: in one lock the ends lie within a few millimetres (blunt), from lock to lock a little more (layers, both shares of the length); one hair in a hundred leaves its lock"""
    K = Shell(H); G = combed(H, H.c['rng']('hair cards'), h, K); line, whorl, part = G['line'], G['whorl'], G['part']; X, Y = H.p[:, 0], H.p[:, 1]; body = G['body']; off = np.abs(Y - line(X)) / (.35 + .65 * smooth(whorl[0] + .01, whorl[0] + .10, X)) + .05 * smooth(whorl[0] + .002, whorl[0] - .006, X); gap = h.get('gap', .0027)
    def lay(k, up, ends, share=1., rough=.0010, wave=h.get('wave'), root=None): return between(H, r, K, G, k, up * body, share, rough, root, ends, wave)
    side = lambda p: np.where(p[:, 1] > line(p[:, 0]), 1., -1.)
    dens = smooth(.0015, .013, H.in_) * smooth(gap * .35, gap * .8, off); k = pick(H, r, h.get('strands', 8200), dens); n = len(k); up = .0060 * r.random(n) ** .75 + .0002; big, own = locks(r, H.p[k], side(H.p[k]), h.get('locks', 190)); L = lay(k, up, .0015, 1 - r.uniform(0, h.get('blunt', .008), n) - (h.get('layers', .010) * r.random(big))[own], .0003); even, L_ = up < np.quantile(up, .26), L; L = bundle(r, L, H.p[k], side(H.p[k]), 1600, .55, .008); L = sway(H, r, K, bundle(r, L, H.p[k], side(H.p[k]), big, .40, .027, own), big, own); L[even] = L_[even]      # a quarter, next to the skin, lies evenly beneath the locks: through the gaps between them one saw a white shirt as a line of dots
    t_ = smooth(.86, 1., np.linspace(0, 1, L.shape[1]))[None, :, None]; c_ = L[:, -1:] - [H.mid[0], 0, 0]; c_[..., 2] = 0; L = clear(H, L - unit(c_) * h.get('bevel', .007) * t_)      # the hem turns in a little
    if h.get('curl'):      # locks that wind, each in its own time, wider and closer towards the ends (radius, length of a turn, metres)
        rad, turn = h['curl']; few = r.permutation(n)[:3500]; L, own = along(L[few], 30, 0.), own[few]; T = unit(np.gradient(L, axis=1)); a = unit(np.cross(T, UP + [.2, .1, 0])); b = np.cross(T, a); g = np.concatenate([np.zeros((len(L), 1)), np.cumsum(np.linalg.norm(np.diff(L, axis=1), axis=2), 1)], 1); f = r.random((big, 3)); th = 6.283 * (f[own, :1] + g / (turn * (.8 + .5 * f[own, 1:2]))) * np.where(f[own, 2:] > .5, 1, -1) + r.normal(0, .10, (len(L), 1)); w = rad * smooth(.02, .11, g) * (.75 + .5 * f[own, 1:2]) * r.uniform(.88, 1.1, (len(L), 1)); L = clear(H, L + (a * np.cos(th)[..., None] + b * np.sin(th)[..., None]) * w[..., None]); O.add(L, r.uniform(.0010, .0017, len(L)), 8, .000085)
    else: O.add(along(L, 13), r.uniform(.0008, .0015, n), 7, .000082, .92, soft=.97)
    front = X[(H.in_ > .0005) & (np.abs(Y - part) < .004)].max(); up_ = H.p[:, 2] > EYE_E[2] + .05; z = H.p[up_]; from scipy.spatial import cKDTree; T = cKDTree(z[:, :2])
    def on(x, y): q = np.stack([x, y], 1); d, i = T.query(q); a = z[i].copy(); a[d < .002, :2] = q[d < .002]; return a
    n = 1500; x = r.uniform(whorl[0] - .002, front, n); e = r.choice([-1., 1.], n); q = on(x, line(x) + e * (gap * (.28 + 1.05 * smooth(whorl[0] + .01, front, x)) * .5 * r.uniform(.10, 1.1, n) + r.gamma(1.1, .0009, n))); L = lay(None, .0008 * r.random(n) + .0002, .002, 1 - r.uniform(0, .06, n), .0003, root=q); O.add(along(L, 10), r.uniform(.0003, .0008, n), 4, .000075)      # out of the skin along the parting
    k = pick(H, r, 70, smooth(.006, .02, H.in_) * (smooth(.040, .004, off) + .2)); n = len(k); L = lay(k, r.uniform(.0062, .0088, n), .004, r.uniform(.88, .97, n), .0012); O.add(along(L, 10), .0003, 1, .000070, .8)      # what will not lie down
    k = pick(H, r, 22, smooth(.0035, .0010, np.abs(Y - line(X))) * smooth(whorl[0], whorl[0] + .01, X) * smooth(.004, .010, H.in_) * (H.n[:, 2] > .3)); n = len(k); short(H, r, O, K, G, k, r.uniform(.008, .035, n), .9, r.uniform(.03, .16, n), .000055)      # a few that lie across it
    # the last centimetre: short hairs, each its own way, thinner and rarer outwards; and the ones that stand up out of the crown, new or broken
    d = smooth(-.0070, .006, H.in_) ** 1.5 * smooth(.016, .007, H.in_) * smooth(.001, .004, off); k = pick(H, r, 3000, d); n = len(k); u = smooth(-.007, .010, H.in_[k]); short(H, r, O, K, G, k, .006 + .050 * u * r.random(n) ** .8, .16, .05 + .10 * r.random(n), .000028 + .000030 * u)
    k = pick(H, r, 45, smooth(.010, .03, H.in_) * smooth(.1, .5, H.n[:, 2])); n = len(k); short(H, r, O, K, G, k, r.uniform(.04, .09, n), .08, r.uniform(.02, .06, n), .000060, out=.004)
def short(H, r, O, K, G, k, length, stray, rise, thick, m=5, out=.0):
    """single short hairs that go the way of their neighbours by and large"""
    n = len(k); L = between(H, r, K, G, k, .0004 + out, 1., .0, None, .002, None); s = np.linalg.norm(np.diff(L, axis=1), axis=2); a = np.concatenate([np.zeros((n, 1)), np.cumsum(s, 1)], 1); t = np.linspace(0, 1, m); P = np.stack([np.stack([np.interp(t * l, q, p[:, e]) for e in range(3)], 1) for l, q, p in zip(length, a, L)]); T = unit(P[:, 1] - P[:, 0]); nn = H.n[k]; B = np.cross(nn, T); g = (t[None] * length[:, None])[..., None]; P = P + B[:, None] * g * (r.normal(0, stray, n)[:, None, None] * (1 - .35 * t[None, :, None])) + nn[:, None] * g * (rise[:, None, None] * (1 - .55 * t[None, :, None])); O.add(P, .0003, 1, thick, .5)
def gather(r, root, lines, at, size, pull, loose=.0, stray=.0):
    """each root goes the way of the nearest of some leading lines, side by side with it at first and closer and closer: a tuft that ends in a point. size: how much each leader takes, pull: how close they come. -> places, which leader"""
    from scipy.spatial import cKDTree
    m = lines.shape[1]; d, i = cKDTree(at).query(root, k=5); own = i[np.arange(len(root)), np.argmin(d / size[i] * (1 + loose * r.random(d.shape)), 1)]; t = np.linspace(0, 1, m)[None, :, None]; off = (root - at[own])[:, None]; return lines[own] + off * (1 - pull * np.where(r.random(len(root)) < stray, .6, 1)[:, None, None] * smooth(0, .95, t) ** .8), own
def cut(L, share):
    """lines cut off after that share of their length"""
    m = L.shape[1]; t = np.linspace(0, 1, m)[None] * share[:, None] * (m - 1); a = np.minimum(t.astype(int), m - 2); b = (t - a)[..., None]; j = np.arange(len(L))[:, None]; return L[j, a] * (1 - b) + L[j, a + 1] * b
def clear(H, L, least=.0006):
    """nothing goes into the skin"""
    P = L[:, 1:].reshape(-1, 3); h, n = H.off(P); L = L.copy(); L[:, 1:] = (P + n * np.maximum(least - h, 0)[:, None]).reshape(len(L), -1, 3); return L
def fade(H, r, h, O):
    """short sides, longer on top. The hair on top stands in tufts, as in photographs of such cuts: 1 to 2 cm wide, 3 to 5 cm long, every one with its own way, length and lift, each of some ten thinner locks that end in points; between them it is dark"""
    whorl = np.array([H.mid[0] - .050, -.010, 0]); L0 = h.get('length', .042); z = H.p[:, 2]; low = EYE_E[2] + h.get('low', .018); u = np.clip((z - low + .012 * smooth(H.mid[0], H.mid[0] - .08, H.p[:, 0])) / .058, 0, 1.); top = smooth(.60, 1., u) * smooth(.84, .40, np.abs(H.p[:, 1]) / .085); front = smooth(H.mid[0] - .02, H.mid[0] + .07, H.p[:, 0]); line = smooth(-.004, .009, H.in_)
    def ways(k, l, lie, high, jit, sweep, wob=.06, whirl=1.):
        n = len(k); nn = H.n[k]; d = np.broadcast_to(np.array(sweep, float), (n, 3)); a = H.p[k] - whorl; a[:, 2] = 0; b = whirl * smooth(.062, .014, np.linalg.norm(a, axis=1))[:, None] * (H.p[k, 2:] > EYE_E[2] + .05); a = unit(a + 1e-6); d = unit(d) * (1 - b) + unit(a + np.cross(UP, a) * 1.0) * b; slow = .22 * np.stack([np.sin(H.p[k] @ np.array(f) + q) for f, q in (((70, 41, 0), 1.), ((37, -66, 0), 2.), ((55, 60, 0), 0.))], 1); d = d + slow + r.normal(0, jit, (n, 3)); d = unit(d - nn * (d * nn).sum(1, keepdims=True)); lie = np.clip(r.normal(lie, .10, n), .15, .97)[:, None]; d0 = unit(d * lie + nn * (1 - lie)); over = high * r.random(n) ** .7
        def way(p, dd, t, g): h_, q = H.off(p); e = unit(d - q * (d * q).sum(1, keepdims=True)); return unit(e + q * (1 - lie) * (1 - 1.4 * t[:, None]) - UP * .20 * t[:, None])
        q, g = grow(H, r, k, d0, l, l.max() / 14, lambda g: .0004 + over * smooth(0, .012, g), way, .6, None, wob); return along(q, 15)
    def layer(n, dens, L, lie, high, jit, wide, hairs, thick, m, sweep, locks=0, pull=.5, taper=.5):
        k = pick(H, r, n, dens); n = len(k); q = ways(k, L[k] * np.clip(1 - r.gamma(1.2, .13, n), .35, 1.), lie, high, jit, sweep); q = clear(H, bundle(r, q, H.p[k], np.zeros(n), locks, pull, .010)) if locks else q; O.add(along(q, m), wide * r.uniform(.6, 1.2, n), hairs, thick, taper)
    # the ribbons of hair.py's cut lead the way: some three hundred of them, well spread, each a lock of ten thinner ones that starts as wide as its share of the skin and gathers to a point
    C = ribbons(H, H.c['rng']('hair cards'), h); q = [c for c in C.lod[0] if c['layer'] in (1, 2, 3) and c['len'].max() > .03]; G = np.concatenate([along(c['P'], 15) for c in q]); long_ = np.concatenate([c['len'] for c in q]); at = G[:, 0]; o = r.permutation(len(G)); o = o[np.argsort(-long_[o] * (.7 + .6 * r.random(len(o))), kind='stable')]; keep = []; from scipy.spatial import cKDTree; T_ = cKDTree(at); dead = np.zeros(len(G), bool); room = h.get('lock', .0085)
    for e in o:
        if not dead[e]: keep.append(e); dead[T_.query_ball_point(at[e], room * r.uniform(.7, 1.45))] = True
    # the ribbons lie across, in rows: half of the locks are laid anew, in one stream from the whorl forwards and a little to the side; a third of these take the way of the one before them and run on over it
    up_ = (z - low + .012 * smooth(H.mid[0], H.mid[0] - .08, H.p[:, 0])) / .058; edge_ = .30 + .70 * smooth(.66, 1.32, up_) * smooth(.92, .58, np.abs(H.p[:, 1]) / .085); crown = smooth(.075, .030, np.linalg.norm(H.p[:, :2] - whorl[:2], axis=1)); far = np.maximum(front, .85 * crown); keep = np.array(keep); keep = keep[r.random(len(keep)) < .08]; mm = cKDTree(H.p).query(at[keep])[1]; G, l0 = G[keep], long_[keep]; want = np.minimum(l0, (.022 + .036 * far[mm]) * edge_[mm]); G = cut(G, np.clip(want / l0, .25, 1))
    a = H.roots(r, h.get('stream', 270), top * line * (.5 + .5 * far)); la = (.018 + .037 * far[a] * r.uniform(.80, 1.05, len(a))) * edge_[a]; A = ways(a, la, .76, .009, .045, (.80, -.40, 0), .04); f = r.choice(len(a), len(a) // 3, replace=False); d, j = cKDTree(H.p[a]).query(H.p[a[f]], k=4); j = j[np.arange(len(f)), r.integers(1, 4, len(f))]; way_ = A[j] - A[j][:, :1]; A[f] = clear(H, H.p[a[f]][:, None] + way_ * r.uniform(.85, 1.08, len(f))[:, None, None] + H.n[a[f]][:, None] * (.0018 * np.sin(np.linspace(0, 2.2, 15)))[None, :, None])
    b = pick(H, r, 11, smooth(.002, .006, H.in_) * smooth(.016, .010, H.in_) * smooth(.7, 1., front) * smooth(.052, .040, np.abs(H.p[:, 1]))); B_ = ways(b, r.uniform(.022, .044, len(b)), .84, .004, .18, (.55, -.45, -.30), .10)      # points of the fringe on the forehead
    G = np.concatenate([G, A, B_]); at = G[:, 0]; long_ = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1); keep = np.arange(len(G)); print('  locks', len(keep), 'length %.0f to %.0f mm' % tuple(np.quantile(long_[keep], [.1, .9]) * 1000)); dens = top * line
    s_ = pick(H, r, 10 * len(keep), dens); S1, own = gather(r, H.p[s_], G, at, r.lognormal(0, .22, len(at)), .55, .15, .03); S1 = cut(S1, np.clip(1 - r.gamma(1.3, .05, len(s_)), .6, 1)); S1 = S1 + (r.normal(0, .0007, (len(s_), 1, 3)) * np.linspace(0, 1, 15)[None, :, None])
    k = pick(H, r, 13700, dens); n = len(k); P, o2 = gather(r, H.p[k], S1, H.p[s_], np.ones(len(s_)), .74, .12, .03); e_ = r.random(n) < .32; P[e_] = gather(r, H.p[k[e_]], G, at, np.ones(len(at)), .12, .1)[0]      # a third lies evenly combed between the locks and closes them
    def level(P, k): h_, n_ = H.off(P.reshape(-1, 3)); most = np.repeat(.0140 - .0060 * crown[k] + .0080 * front[k], 15); return (P.reshape(-1, 3) - n_ * np.maximum(h_ - most * np.tanh(np.maximum(h_, 0) / most), 0)[:, None]).reshape(P.shape)      # cut to one height: no tuft stands out of the outline
    P = level(P, k); q_ = P.reshape(-1, 3); h_, n_ = H.off(q_); foot = q_ - n_ * h_[:, None]; o_ = r.permutation(len(q_))[:40000]; near = np.sort(h_[o_][cKDTree(foot[o_]).query(foot, k=48)[1]], 1)[:, 39]; P = (q_ - n_ * np.maximum(h_ - near - .0012, 0)[:, None]).reshape(P.shape)      # nor out of its neighbours: one lock that lay over all others stood up against the sky
    H.tufts = level(G, cKDTree(H.p).query(at)[1]), P, e_      # for the cards of hair.py
    P = cut(P, np.clip(1 - r.gamma(1.2, .022, n), .7, 1)); P = clear(H, P + r.normal(0, .0002, (n, 1, 3)) * np.linspace(0, 1, 15)[None, :, None]); O.add(along(P, 7), .0005 * r.uniform(.6, 1.2, n), 4, .000070, .40, soft=.62); layer(12, dens * (1 - crown), L0 * edge_, .90, .002, .06, .0003, 1, .000062, 6, (.7, -.45, 0)); layer(5, smooth(.001, .004, H.in_) * smooth(.010, .006, H.in_) * smooth(.8, 1., front) * smooth(.045, .035, np.abs(H.p[:, 1])), np.full(len(z), .046), .86, .003, .40, .0003, 1, .000060, 6, (.5, -.35, -.5))
    O.short = len(O.g); sides = (1 - .75 * smooth(.35, 1., top)) * (top < .98) * smooth(.02, .85, u) * line; layer(6000, sides * smooth(1.1, .40, u), .0022 + .012 * u ** 1.4, .86, .0014, .045, .0004, 2, .000054, 4, (-.55, 0, -.75), 0, 0, .9); layer(6800, sides * smooth(.25, .60, u), .0040 + .018 * u ** 1.6 + .010 * smooth(.9, 1.3, up_), .78, .0036, .07, .0005, 3, .000060, 4, (-.30, 0, -.60), 300, .66, .9)
    edge = smooth(-.006, .004, H.in_) ** 1.5 * smooth(.012, .005, H.in_) * smooth(.75, 1., u); layer(1200, edge, np.full(len(z), .010), .78, .002, .12, .0003, 1, .000040, 4, (.25, -.45, 0))
def deep(O, H):
    """1 on the ridge of a lock, down to .4 in the hollows and at the roots: how high a place lies over the skin against the highest within some 7 mm"""
    from scipy.spatial import cKDTree
    P = np.concatenate([g['P'].reshape(-1, 3) for g in O.g]); h, n = H.off(P); h = np.maximum(h, 0); foot = P - n * h[:, None]; i = np.random.RandomState(0).permutation(len(P))[:60000]; T = cKDTree(foot[i]); out = np.empty(len(P))
    for s in np.array_split(np.arange(len(P)), max(1, len(P) // 20000)): d, j = T.query(foot[s], k=40, distance_upper_bound=.009); v = np.where(np.isfinite(d), h[i][np.minimum(j, len(i) - 1)], 0); v.sort(1); out[s] = v[:, -4]
    return np.where(out < .0035, 1, .40 + .60 * smooth(.12, .80, h / np.maximum(out, .0035)))
SKULL = 260.; LOCKS = ('fade', 'swept', 'twists', 'coils')      # short enough that the hollows between their locks show
import styles
STYLES = {**dict(straight=straight, fade=fade), **{k: (lambda H, r, h, O, k=k: styles.strands(H, r, h, O, k)) for k in ('coils', *styles.STYLES)}}
def crossed(O, true, H):
    """the grid. true: hairs that grow on such a head; the lines drawn stand for them all"""
    pts, w = [], []; ours = sum(len(g['P']) * (1 + g['hairs']) / 2 for g in O.g)
    for g in O.g: P = g['P']; e = np.linalg.norm(np.diff(P, axis=1), axis=2); [(pts.append((P[:, :-1] * (1 - f) + P[:, 1:] * f).reshape(-1, 3)), w.append((e * g['thick'] * (1 + g['hairs']) / 2 / 6 if np.isscalar(g['thick']) else e * g['thick'][:, None] * (1 + g['hairs']) / 2 / 6).ravel())) for f in (np.arange(6) + .5) / 6]
    from scipy.ndimage import gaussian_filter as soft, binary_dilation as wider, distance_transform_edt as edt
    pts = np.concatenate(pts); w = np.concatenate(w) * true / ours; lo = pts.min(0) - .02; n = np.ceil((pts.max(0) + .02 - lo) / CELL).astype(int) + 1; D = np.zeros(n); np.add.at(D, tuple(np.floor((pts - lo) / CELL + .5).astype(int).T), w * .8 / CELL ** 3); D = soft(D, .6)      # crossings a metre
    a = np.arange(64) + .5; z = 1 - 2 * a / 64; ph = a * 2.399963; dirs = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); G_ = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * CELL + lo; solid = np.concatenate([H.off(q)[0] for q in np.array_split(G_, 1 + len(G_) // 20000)]).reshape(n); solid = SKULL * np.clip(-(solid + .001) / CELL + .5, 0, 1); use = wider(D > 1., iterations=2); at = np.argwhere(use); F = np.zeros((*n, 4)); F2 = F.copy(); steps = (np.arange(1, 25) + .1) * CELL * .8      # not the nearest 5 mm: the hairs one sees lie on top of those
    for c in np.array_split(at, max(1, len(at) // 4000)):
        tau = np.zeros((len(c), 64)); bone = tau.copy()
        for s in steps: q = np.round(c[:, None] + dirs[None] * (s / CELL)).astype(int); ok = ((q >= 0) & (q < n)).all(2); q = np.clip(q, 0, n - 1); bone += solid[q[..., 0], q[..., 1], q[..., 2]] * ok * CELL * .8; tau += D[q[..., 0], q[..., 1], q[..., 2]] * ok * CELL * .8 * np.exp(-s / .022)      # what lies far off counts less and less: light finds its way round. The head itself counts as SKULL hairs a metre, which makes its shade run out softly: the shadow map of the cards cut the crown along a line
        f = np.log1p(tau); F[c[:, 0], c[:, 1], c[:, 2]] = np.concatenate([f.mean(1, keepdims=True), 3 * f @ dirs / 64], 1); f = np.minimum(np.log1p(tau + bone), MOST); F2[c[:, 0], c[:, 1], c[:, 2]] = np.concatenate([f.mean(1, keepdims=True), 3 * f @ dirs / 64], 1)
    i = edt(~use, return_distances=False, return_indices=True); return lo, n, F[tuple(i)], D, F2[tuple(i)]
def write(path, O, H, r, h):
    lo, n, F, D, F2 = crossed(O, h.get('true', 100000), H); from scipy.ndimage import map_coordinates as m; a = np.arange(48) + .5; z = 1 - 2 * a / 48; ph = a * 2.399963; dirs = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); P = np.concatenate([g['P'].reshape(-1, 3) for g in O.g]); p0, p1 = P.min(0) - .001, P.max(0) + .001; raw = [struct.pack('<4sI', b'STRN', 1), np.array([*p0, *(p1 - p0), *(lo - CELL * .5), CELL], '<f4').tobytes(), np.array(n, '<u4').tobytes(), struct.pack('<fI', h.get('under', 0. if h['style'] in LOCKS else .50), len(O.g))]; tri = 0
    low = deep(O, H) if h['style'] in LOCKS else np.ones(len(P)); done = 0; low[sum(g['P'].shape[0] * g['P'].shape[1] for g in O.g[:O.short]):] *= .62 + .30 * smooth(EYE_E[2] + .048, EYE_E[2] + .078, P[sum(g['P'].shape[0] * g['P'].shape[1] for g in O.g[:O.short]):, 2])      # cropped sides: no ridges, darker than locks that stand in the sun
    for g in O.g:
        o = r.permutation(len(g['P'])); Q = g['P'][o]; k, e = Q.shape[:2]; q = Q.reshape(-1, 3); c = ((q - lo) / CELL).T; f = np.stack([m(F[..., j], c, order=1, mode='nearest') for j in range(4)], 1); ao = np.empty(len(q)); nn = unit(-f[:, 1:] + 1e-6)
        for s in np.array_split(np.arange(len(q)), max(1, len(q) // 20000)): t = np.maximum(np.expm1(np.maximum(f[s, :1] + f[s, 1:] @ dirs.T, 0)), 0); w = np.maximum(nn[s] @ dirs.T + .25, 0); ao[s] = (np.exp(-.75 * t) * w).sum(1) / w.sum(1)
        ao = 1 - (1 - ao) * (1 - np.repeat(g['lit'][o], e)); th = np.broadcast_to(np.asarray(g['thick']), (k,)); v = np.zeros((k * e, 4), '<u2'); v[:, :3] = np.round((q - p0) / (p1 - p0) * 65535); dk = low[done:done + k * e].reshape(k, e)[o].ravel(); done += k * e; v[:, 3] = np.floor(np.clip(ao, 0, 1) * 15 + r.random(len(q)) * .999) + 16 * np.floor(np.clip(dk, 0, 1) * 15 + r.random(len(q)) * .999) + 256 * np.round(np.clip(g['w'][o].ravel() * 1e5, 1, 255)); raw += [struct.pack('<IIIf', k, e, g['hairs'], float(th.mean())), v.tobytes()]; tri += k * (e - 1) * 2; print('  %d lines of %d, up to %d hairs, light from the sky %s' % (k, e, g['hairs'], np.quantile(ao, [.1, .5, .9]).round(2)))
    v = np.concatenate([F2[..., :1] / MOST, F2[..., 1:] / (2 * MOST) + .5], 3); raw.append(np.round(np.clip(v, 0, 1) * 255).astype('u1').transpose(2, 1, 0, 3).tobytes()); raw = b''.join(raw); raw += bytes(-len(raw) % 8); a = np.frombuffer(raw, np.uint8).reshape(-1, 8); q = a.copy(); q[1:] -= a[:-1]; open(path + '.new', 'wb').write(struct.pack('<II', a.size, 8) + zlib.compress(q.T.tobytes(), 9)); os.replace(path + '.new', path); print(path, 'triangles', tri, 'grid', n, 'hairs a metre', np.quantile(D[D > 1], [.5, .95, 1]).round(), os.path.getsize(path) // 1024, 'KB')
def main(at, *names):
    from gnm_shape import controls; T = tops()
    for n in names or open(at + '/people.txt').read().split():
        c = controls(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces', n + '.json')); h = c.get('hair', {})
        if h.get('style') not in STYLES: continue
        H = Head(at, n, c, T); O = Out(); r = c['rng']('strands'); STYLES[h['style']](H, r, h, O)
        from scipy.spatial import cKDTree; bald = cKDTree(H.p)
        for g in O.g if h.get('close') else ():      # hairs that dive into the forehead or lie flat on it, well before the hairline, look like scratches: left out
            p = g['P'][:, 1:]; q = H.off(p.reshape(-1, 3))[0].reshape(p.shape[:2]); bare = H.in_[bald.query(p.reshape(-1, 3))[1]].reshape(q.shape) < -.008; bad = (((q < .0002) & (p[..., 0] > H.mid[0] + .035) | (q < .003) & bare & (p[..., 0] > H.mid[0] + .02)) & (np.abs(p[..., 1]) < .062) & (p[..., 2] > EYE_E[2] + .012)).any(1); print('  %d of %d left out, on or in the forehead' % (bad.sum(), len(bad)))
            for k in g: g[k] = g[k][~bad] if np.ndim(g[k]) and len(g[k]) == len(bad) else g[k]
        d = [H.off(g['P'][:, 1:].reshape(-1, 3))[0] * 1000 for g in O.g]; print('  inside skin or shirt: ' + ', '.join('%.1f %% (deepest %.0f mm)' % (100 * (q < -.3).mean(), -q.min()) for q in d)); write('%s/%s_strands.bin' % (at, n), O, H, r, h)
if __name__ == '__main__': main(*sys.argv[1:])
