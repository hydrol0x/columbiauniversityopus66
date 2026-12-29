#!/usr/bin/env python3
# truth.py OWN.so OUTDIR [front turned webcam]: heads whose shape is known, drawn, sent through the maker as photographs are, and how far each part of the face is from the truth, in mm.
# Who they are: people of GNM's own space (170 numbers for the shape at .95 of its spread, 350 for the expression at .35, the mouth's in three of five), one of six drawn skins, no hair. Seeds: SEEDS below, one generator (numpy default_rng) a kind, drawn from in the order of the lines in person() and picture(): the same numbers give the same heads everywhere.
# How it is measured: the made head and the true one, both without expression ("rest") and as seen ("seen"), laid on each other by turning, moving and one size over the skin of the face; then the root mean square of the distances over the corners of each part, and the mean of that over all heads.
# "mean" beside each is what is reached by giving everybody the average head: what is not clearly below it is not known from the photograph.
# The profile is the middle line from the brow to under the chin (within 2 mm of the middle), by its distances in height and depth only.
import sys, os
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'tools/ownhead'), os.path.dirname(os.path.abspath(__file__))]
import skin; from fit import *; from make import *; import rest as rest_      # in this order: there are several files of these names
import own; own.lib(sys.argv[1])
from synth import eyes_front
SEEDS = {'front': (4242, 60), 'turned': (4243, 40), 'webcam': (4244, 40)}; NAMES = ('arjun', 'jiwon', 'kwame', 'rosa', 'samira', 'tobin'); g = G(); m = ids()
def person(r):
    c = r.normal(size=m.sum()) * .95; ex = np.zeros(len(g.en)); eye = r.normal(size=100) * .35; other = r.normal(size=100) * .1; low = r.normal(size=150) * .35 * (r.random() < .6)
    for s, v in (('left_eye', eye), ('right_eye', eye + other), ('lower', low)): k = [i for i, n in enumerate(g.en) if n.startswith(s)]; ex[k] = v
    rest = g.V0 + np.tensordot(c.astype('f4'), g.B[m], 1); return rest, eyes_front(g.settle(rest + np.tensordot(ex.astype('f4'), g.E, 1)))
def picture(r, V, kind):
    n = NAMES[r.integers(6)]; h = Head(quick(V), FA + n + '_c.jpg', FA + n + '_n.jpg'); dist = float(np.exp(r.uniform(np.log(.4), np.log(2.)))); yaw = r.normal() * 8 if kind != 'turned' else r.choice([-1, 1]) * r.uniform(20, 42); pit = r.normal() * 6; fov = 2 * np.degrees(np.arctan(.19 / dist)); M, e = view(yaw, pit, dist, fov); S = 1024
    im = b8(srgb(np.clip(draw(h, M, e, (S, S), light=('neutral', 'flat', 'side')[r.integers(3)])[..., :3] * r.uniform(.9, 1.5), 0, 1))); h.free(); noise = r.normal(size=(480, 480, 3))
    if kind == 'webcam': l = (cv2.resize(im, (480, 480), interpolation=cv2.INTER_AREA) / 255.) ** 2.2 * .3; l = cv2.GaussianBlur(l, (0, 0), .7); l = l + noise * np.sqrt(l * .0012 + .00006); im = cv2.imdecode(cv2.imencode('.jpg', (np.clip(l, 0, 1) ** (1 / 2.2) * 255).astype('u1')[..., ::-1], [1, 60])[1], 1)[..., ::-1].copy()
    return im, abs(yaw)
def lay(a, b, on):
    X, Y = a[on], b[on]; mx, my = X.mean(0), Y.mean(0); U, S, V = np.linalg.svd((Y - my).T @ (X - mx)); D = np.array([1, 1, np.sign(np.linalg.det(U @ V))]); R = (U * D) @ V; return (a - mx) @ R.T * ((S * D).sum() / ((X - mx) ** 2).sum()) + my
if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True); keep = None; T = {}
    for kind in sys.argv[3:] or SEEDS:
        r = np.random.default_rng(SEEDS[kind][0]); R = []; lost = 0
        for i in range(SEEDS[kind][1]):
            rest, V = person(r); im, yaw = picture(r, V, kind); f = '%s/%s%02d.png' % (out, kind, i); cv2.imwrite(f, im[..., ::-1]); q = own.look(im); o = own.make(q, steps=4) if q is not None else None
            if o is None: lost += 1; continue
            if keep is None:      # which of GNM's corners the maker works with: those it holds, as in tools/ownhead/pack.py
                from gnm import margins; N, cid, *_ = rest_.neutral(); g.become(g.V0); c = cid[0]; back = np.nonzero(g.on('eye_exteriors', False) & (g.V0[:, 2] < .105))[0][::2]; edge = np.concatenate([np.r_[u, l, x, y] for u, l, x, y in (margins(g, 1), margins(g, -1))]).astype(int); keep = np.unique(np.r_[c[c >= 0], lm().t.ravel(), back, edge]); assert len(keep) == len(own.get('seen', 'f4')) // 3
                P0 = g.V0[keep]; w = lambda *s: np.max([g.G[k][keep] for k in s], 0) > .5; skin = w('skin_exterior') & ~w('ears') & ~w('eye_sockets', 'mouth_sock'); face = skin & (P0[:, 2] > .05) & (P0[:, 1] > .185) & (P0[:, 1] < .36); side = lambda *k: skin & w(*['%s_%s_region' % (s, p) for p in k for s in ('left', 'right')])
                jaw = skin & (P0[:, 1] > .185) & (P0[:, 1] < .245) & (P0[:, 2] > .0) & (w('chin_region') | w('left_parotid_region', 'right_parotid_region')); PART = {'whole face': face, 'jaw and chin': jaw, 'cheeks': side('cheek', 'zygomatic', 'infraorbital'), 'nose': skin & w('nose_region'), 'lips': w('upper_lip', 'lower_lip') & (P0[:, 2] > .09), 'eyes': side('orbital'), 'brow and forehead': skin & w('forehead_region', 'middle_brow_region'), 'profile': skin & (np.abs(P0[:, 0]) < .002) & (P0[:, 2] > .05) & (P0[:, 1] > .18) & (P0[:, 1] < .36)}; print({k: int(v.sum()) for k, v in PART.items()}, flush=True)
            a = {'seen': (own.get('seen', 'f4').reshape(-1, 3), V[keep]), 'mean, seen': (P0, V[keep]), 'rest': (own.get('rest', 'f4').reshape(-1, 3), rest[keep]), 'mean, rest': (P0, rest[keep])}; row = []
            for w_, (x, y) in a.items():
                d = lay(x, y, face) - y; row.append([np.sqrt((d[p][:, 1 if k == 'profile' else 0:] ** 2).sum(1).mean()) * 1000 for k, p in PART.items()])
            R.append(row)
        A = np.array(R).mean(0); T[kind] = A; print('\n%s, seed %d: %d heads, %d not taken; root mean square in mm' % (kind, SEEDS[kind][0], len(R), lost)); print('%-20s' % '' + ''.join('%12s' % k for k in a)); [print('%-20s' % k + ''.join('%12.2f' % v for v in A[:, j])) for j, k in enumerate(PART)]; sys.stdout.flush()
