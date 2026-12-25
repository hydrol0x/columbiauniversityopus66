#!/usr/bin/env python3
"""Hair of the crowd, grown strand by strand: each lock starts at its root, is combed away from a parting or back into a knot, falls under its weight, rests on head, neck and shoulders and may curl. No picture or mesh of others is in it.
usage: grow.py base.npz OUTDIR STYLE...      (STYLES below; the k-th goes to OUTDIR/hairK.npz, hairKcap.npz (what a cap leaves of it), hairK_c.png, hairK_n.png)"""
import sys, os, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import pose, cut; from skeleton import *
SHELL, LOCK = .14, 8      # of the picture: height of the strip for the thin layer on the scalp; below it upright locks side by side, the last two only wisps
# L: length on top and at the sides, metres; part: the parting, metres left of the middle; lift: how steeply it leaves the skin; vol: how far it stands off; fall: how soon its weight bends it; wave: metres to the side, and length of a wave; tie: gathered at the back (height over the eyes), tail: what hangs from there; n: locks; wide: of a lock; mess: how much each goes its own way
S = dict(
    long=dict(L=(.42, .40), part=.012, lift=.24, vol=.009, fall=.040, wave=(.0022, .16), n=300, wide=.017, mess=.10),
    waves=dict(L=(.40, .37), part=-.022, lift=.32, vol=.0125, fall=.035, wave=(.0075, .150), wavy=True, n=300, wide=.018, mess=.16),
    lob=dict(L=(.245, .215), part=.016, lift=.30, vol=.0115, fall=.042, wave=(.0035, .12), n=290, wide=.017, mess=.12),
    curls=dict(L=(.27, .24), part=-.010, lift=.75, vol=.026, fall=.050, wave=(.0070, .054), n=340, wide=.021, mess=.30, curly=True),
    pony=dict(L=(.40, .40), part=None, lift=.10, vol=.0060, fall=.05, wave=(.002, .15), n=300, wide=.015, mess=.035, tie=.060, tail=.27, loose=1.3),
    bun=dict(L=(.40, .40), part=None, lift=.24, vol=.0110, fall=.05, wave=(.002, .12), n=250, wide=.015, mess=.16, tie=.062, knot=.034, loose=1.6),
    topknot=dict(L=(.40, .40), part=None, lift=.24, vol=.0070, fall=.05, wave=(.002, .12), n=250, wide=.015, mess=.12, tie=.118, knot=.032, loose=1.),
    puff=dict(L=(.40, .40), part=None, lift=.18, vol=.0050, fall=.05, wave=(.003, .03), n=230, wide=.014, mess=.10, tie=.085, knot=.047, curly=True),
    braids=dict(L=(.40, .38), part=.006, lift=.26, vol=.010, fall=.040, wave=(.0008, .2), n=330, wide=.0095, mess=.05, plait=True),
    afro=dict(L=(.085, .070), part=None, lift=2.6, vol=.034, fall=.5, wave=(.006, .028), n=420, wide=.024, mess=.55, curly=True, free=True),
    fro=dict(L=(.040, .026), part=None, lift=2.4, vol=.014, fall=.5, wave=(.004, .02), n=420, wide=.018, mess=.55, curly=True, free=True),
    fade=dict(L=(.016, .007), part=None, lift=1.6, vol=.006, fall=.5, wave=(.0015, .012), n=420, wide=.014, mess=.5, curly=True, free=True),
    curltop=dict(L=(.060, .018), part=None, lift=.85, vol=.017, fall=.030, wave=(.0070, .028), n=430, wide=.018, mess=.55, curly=True, free=True, ahead=.55),
    side=dict(L=(.080, .021), part=.034, lift=.46, vol=.011, fall=.034, wave=(.002, .10), n=440, wide=.0145, mess=.13, ahead=.30),
    messy=dict(L=(.072, .026), part=None, lift=.60, vol=.013, fall=.022, wave=(.0050, .060), n=440, wide=.0140, mess=.36, ahead=.80),
    curtain=dict(L=(.140, .070), part=.004, lift=.80, vol=.013, fall=.038, wave=(.004, .10), n=400, wide=.0145, mess=.20),
    crop=dict(L=(.038, .013), part=None, lift=.80, vol=.007, fall=.040, wave=(.002, .06), n=470, wide=.0115, mess=.40, ahead=1.),
    short=dict(L=(.050, .016), part=.036, lift=.55, vol=.006, fall=.035, wave=(.0015, .08), n=430, wide=.0125, mess=.22, ahead=.15))
LOW = 0.      # metres by which the hairline over the forehead lies lower than in cut.py
def inside(x, J): e = J[ID['eye_l']]; return cut.inside(x, J) + LOW * cut.smooth(e[2] + .035, e[2] + .060, x[..., 2]) * cut.smooth(e[0] - .10, e[0] - .05, x[..., 0]) * cut.smooth(.080, .0, np.abs(x[..., 1]))
smooth = cut.smooth; unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
class Head:
    """the skin of head, neck and shoulders as many points with their normals; below the collar the clothes lie on it"""
    def __init__(s, d):
        import pack; V, J = d['vp'], d['joints']; G = list(d['groups']); f = d['f'][d['g'] == G.index('body')][..., 0]; T = np.concatenate([f[:, [0, 1, 2]], f[f[:, 3] >= 0][:, [0, 2, 3]]]); N = pack.normals(V, T); s.J, s.V, s.N, s.W = J, V, N, d['W']; arm = d['W'][:, [i for i, b in enumerate(BONES) if 'lowerarm' in b or 'hand' in b]].sum(1); T = T[(V[T][:, :, 2].min(1) > 1.15) & (arm[T].max(1) < .3)]
        e = J[ID['eye_l']]; m = V[T].mean(1); hid = (np.abs(m[:, 1]) < .03) & (m[:, 0] < e[0] + .012) & (m[:, 0] > e[0] - .05) & (np.abs(m[:, 2] - e[2] + .065) < .03); T = T[~hid]      # not the hollow of the mouth
        s.T = T; g = np.random.default_rng(1); a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); i = g.choice(len(T), 90000, p=a / a.sum()); k = g.dirichlet([1, 1, 1], len(i)); s.p = np.einsum('ij,ijk->ik', k, V[T[i]]); s.n = unit(np.einsum('ij,ijk->ik', k, N[T[i]])); s.i = T[i, k.argmax(1)]; s.tree = cKDTree(s.p)
    def at(s, x):      # foot on the skin, its normal, height over it (less what is worn there)
        e, j = s.tree.query(x, 6); w = 1 / (e + .002) ** 2; w /= w.sum(1, keepdims=True); n = unit((s.n[j] * w[..., None]).sum(1)); q = (s.p[j] * w[..., None]).sum(1); h = ((x - q) * n).sum(1); return x - n * h[:, None], n, h, s.i[j[:, 0]]
    def worn(s, z): return .024 * smooth(s.J[ID['neck_01']][2] + .035, s.J[ID['neck_01']][2] - .03, z)
def grow(H, st, seed, steps=26):
    """-> paths (n, steps + 1, 3), and for each lock: normal at its root, how high on the head, layer 0 (inmost) to 1"""
    g = np.random.default_rng(seed); J = H.J; e = J[ID['eye_l']]; top = H.V[:, 2].max(); s_ = inside(H.p, J); ok = np.nonzero(s_ > .001 + (.007 * g.random(len(s_)) ** 1.3 + .0025 * (np.sin(H.p[:, 1] * 230) + np.sin(H.p[:, 1] * 107 + 1)) if 'fine' in st else 0))[0]; ok = g.permutation(ok); keep = []; n = st['n']; r = .0
    f = H.T[(inside(H.V[H.T], J) > 0).all(1)]; area = np.linalg.norm(np.cross(H.V[f[:, 1]] - H.V[f[:, 0]], H.V[f[:, 2]] - H.V[f[:, 0]]), axis=1).sum() / 2; space = .83 * np.sqrt(area / n); grid = {}      # evenly strewn roots
    for i in ok:
        c = tuple((H.p[i] / space).astype(int)); near = [q for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for q in grid.get((c[0] + x, c[1] + y, c[2] + z), ())]
        if near and np.min(((H.p[near] - H.p[i]) ** 2).sum(1)) < space ** 2: continue
        grid.setdefault(c, []).append(i); keep.append(i)
    if max(st['L']) > .1:      # many small locks right on the line over the forehead and the temples: they are what one sees of it
        for i in ok[(s_[ok] < .006) & (H.p[ok, 0] > e[0] - .085) & (H.p[ok, 2] > e[2] + .01)]:
            near = keep[-90:]
            if np.min(((H.p[near] - H.p[i]) ** 2).sum(1)) > (.0055 / st.get('fine', 1) ** .5) ** 2: keep.append(i)
    i = np.array(keep); p, m = H.p[i], H.n[i]; s = s_[i]; k = len(i); hi = smooth(.030, .080, p[:, 2] - e[2] + .10 * np.minimum(0, e[0] - .10 - p[:, 0])); layer = g.random(k); front = smooth(e[0] - .085, e[0] - .02, p[:, 0]); az = cut.around(p, J)
    crown = np.array([e[0] - .135, .008, top - .004]); away = unit(p - crown); tie = st.get('tie'); L = (st['L'][1] * (1 - hi) + st['L'][0] * hi) * g.uniform(.86, 1.08, k) * (1 if tie or st['L'][1] < .3 else .60 + .40 * smooth(95, 135, az));      # cut in steps: beside the face it ends at the collar, behind it goes on down the back
    free = st.get('free', False)
    if not tie and st['L'][1] < .05: L = L * (.55 + .45 * smooth(0, .02, s)); L = np.where(hi > .5, L * (1 - .25 * smooth(e[0] - .10, e[0] - .17, p[:, 0])), L)      # short sides, shorter still along the line
    down = np.array([0, 0, -1.]); rough = unit(g.normal(size=(k, 3))) * st['mess']; sd = np.where(p[:, 1] > (st['part'] or 0), 1., -1.)
    if tie: at = np.array([e[0] - .175, 0, e[2] + tie]); f, nn, _, _ = H.at(at[None]); at = f[0] + nn[0] * .010; comb = unit(at - p)
    elif st['part'] is not None: fr = smooth(e[0] - .165, e[0] - .09, p[:, 0]); comb = unit(np.stack([-.55 + .25 * front + st.get('ahead', 0) * .9 * front, sd * (.12 + .93 * fr), -.45 - .8 * (1 - hi)], 1))
    elif free and not st.get('ahead'): comb = away * .6
    else: comb = unit(away * [1, 1, .4] * (1 - hi)[:, None] + hi[:, None] * np.array([st.get('ahead', .3), .30, -.1])) * 1.
    if not tie: low = 1 - hi; comb = unit(comb * (1 - .75 * low)[:, None] + low[:, None] * np.array([-.32, 0, -1.]) * .75) if st['L'][1] < .05 else comb
    comb = comb + rough; comb -= m * (comb * m).sum(1)[:, None]; comb = unit(comb); up = st['lift'] * (g.uniform(.6, 1.25, k) if not tie else g.uniform(.5, 1.2, k)) * (1 if free and not st.get('ahead') else .35 + .65 * hi); d = unit(comb + m * up[:, None]); x = p - m * .0012; P = [x]; h = L / steps; clear = .0014 + st['vol'] * (.12 + .88 * layer) * (.45 + .55 * hi) * smooth(0, .022, s); fwd = np.where(az < 52, 1., -1.) if not tie else np.full(k, -1.)
    lim = lambda z: np.interp(z - e[2], [-.13, -.09, -.05, 0, .035, .06], [.050, .064, .073, .074, .066, .02])      # how far from the middle locks stay clear of the face
    if tie:      # over the skin to the knot
        for j in range(steps):
            t = (j + 1) / steps; q = p + (at - p) * t; f, nn, hh, _ = H.at(q); lift = clear * np.sin(np.pi * np.minimum(1, .1 + t * .95)) + .0015; far = np.linalg.norm(q - np.array([e[0] - .083, 0, e[2] + .02]), axis=1); x = f + nn * lift[:, None]; end = smooth(.72, 1., t); x = x * (1 - end) + at * end + (0 if not end else unit(x - at) * .010 * end); P.append(x)
    else:
        for j in range(steps):
            q, nn, hh, _ = H.at(x); fall = 1 - np.exp(-h * j / (st['fall'] * (.6 + .8 * hi))); T = down * 1.0 + comb * .10 + (np.stack([fwd * .75, -np.sign(x[:, 1]) * 1.6 * smooth(.085, .125, np.abs(x[:, 1])), 0 * x[:, 0]], 1) * smooth(e[2] - .09, e[2] - .16, x[:, 2])[:, None]); g_ = (h / .030) * (.25 + 1.1 * fall) * (0 if free and not st.get('ahead') else 1); T = T - (0 if free and not st.get('ahead') else (nn * smooth(0, .020, hh - 1.4 * clear - H.worn(x[:, 2]) - .003)[:, None] * 1.1)); d = unit(d + T * g_[:, None] * .55 + g.normal(size=(k, 3)) * .05 * st['mess'] * 2); x = x + d * h[:, None]
            q, nn, hh, _ = H.at(x); c = clear * min(1, (j + 1.6) / 4) + H.worn(x[:, 2]); put = hh < c; x = np.where(put[:, None], q + nn * c[:, None], x); into = np.minimum(0, (d * nn).sum(1)); d = np.where(put[:, None], unit(d - nn * into[:, None] * 1.0), d)
            if L.max() > .1:      # beside the face, not over it
                l = lim(x[:, 2]) * (x[:, 0] > e[0] - .062) * smooth(e[0] - .066, e[0] - .045, x[:, 0]) * (inside(x, J) < .012); y = np.maximum(np.abs(x[:, 1]), l); side = np.where(j < 3, sd, np.sign(x[:, 1]) + (x[:, 1] == 0)); x = np.stack([np.where(y > np.abs(x[:, 1]) + 1e-6, x[:, 0] - .3 * (y - np.abs(x[:, 1])), x[:, 0]), side * y if j > 2 else x[:, 1], x[:, 2]], 1)
            P.append(x)
    P = np.stack(P, 1); P[:, 1:-1] = P[:, 1:-1] * .5 + .25 * (P[:, :-2] + P[:, 2:]); info = dict(root=H.i[i], m=m, hi=hi, layer=layer, s=s, front=front, g=g, L=L)
    if tie:      # what comes after the knot
        more = []; c = at + [.010 if 'tail' in st else -.003, 0, 0]
        if 'tail' in st:
            for q in range(150 if 'fine' in st else 64):
                a_ = g.uniform(0, 2 * np.pi); o = np.array([-.35, np.cos(a_) * .8, np.sin(a_) * .8]); x = c + o * .010; d = unit(np.array([-1., 0, .15]) + o * .5); Lq = st['tail'] * g.uniform(.72, 1.08); line = [x]
                for j in range(steps):
                    d = unit(d + down * (Lq / steps) / .055 + g.normal(size=3) * .03); x = x + d * Lq / steps; f, nn, hh, _ = H.at(x[None]); w = .004 + .014 * g.random() * (j / steps) + float(H.worn(x[2])); x = f[0] + nn[0] * max(hh[0], w); line.append(x)
                more.append((np.array(line), 1.))
        else:
            R = st['knot']; c = at + [-.42 * R, 0, 0]; info['ball'] = (c, R)
            for q in range(84):      # wound round and round, each turn its own way
                ax = unit(np.array([1., 0, 0]) * (1.6 if q % 3 else .4) + g.normal(size=3) * .75); u = unit(np.cross(ax, g.normal(size=3))); v = np.cross(ax, u); a0, a1 = g.uniform(0, 6.3), g.uniform(1.7, 2.9); lat = g.uniform(-.75, .75); rr = R * g.uniform(.86, 1.06); a_ = a0 + np.linspace(0, a1, steps + 1); wob = 1 + .06 * np.sin(np.linspace(0, 5, steps + 1) + q); more.append((c + (ax * lat + np.sqrt(1 - lat * lat) * (np.cos(a_)[:, None] * u + np.sin(a_)[:, None] * v)) * rr * wob[:, None] * [.88, 1.05, 1.], 2.))
        z = len(more); P = np.concatenate([P, [q for q, _ in more]]); info['kind'] = np.r_[np.zeros(k), [q for _, q in more]]; r_ = int(np.argmin(((H.V - at) ** 2).sum(1))); info.update(root=np.r_[info['root'], np.full(z, r_)], hi=np.r_[hi, np.ones(z)], layer=np.r_[layer, g.random(z)], s=np.r_[s, np.full(z, .05)], front=np.r_[front, np.zeros(z)], m=np.concatenate([m, np.repeat([[-1., 0, 0]], z, 0)]), L=np.r_[L, np.full(z, .15)])
        w = [];      # a few hairs that got away, before the ears and at the neck
        for q in range(34):
            sg = 1 if q % 2 else -1; back = q > 25; o = np.array([e[0] - (.155 if back else g.uniform(.052, .072)) + g.normal() * .004, sg * (g.uniform(.01, .045) if back else .070), e[2] + (-.045 if back else g.uniform(.030, .062))]); f, nn, _, ri = H.at(o[None]); x = f[0] + nn[0] * .001; d = unit(down + nn[0] * .5 + np.array([-.2 if back else .25, 0, 0]) + g.normal(size=3) * .2); Lq = g.uniform(.05, .13) * (.5 if back else st.get('loose', .7)); line = [x]
            for j in range(steps): d = unit(d + down * .10 + g.normal(size=3) * .04); x = x + d * Lq / steps; f, nn, hh, _ = H.at(x[None]); x = f[0] + nn[0] * max(hh[0], .0015); line.append(x)
            w.append((line, ri[0], nn[0]))
        z = len(w); P = np.concatenate([P, [q[0] for q in w]]); info['kind'] = np.r_[info['kind'], np.full(z, 3.)]; info.update(root=np.r_[info['root'], [q[1] for q in w]], hi=np.r_[info['hi'], np.zeros(z)], layer=np.r_[info['layer'], np.ones(z)], s=np.r_[info['s'], np.full(z, .01)], front=np.r_[info['front'], np.zeros(z)], m=np.concatenate([info['m'], [q[2] for q in w]]), L=np.r_[info['L'], np.full(z, .1)])
    else:      # a lock that slid out onto the top of the shoulder would lie there like a rope
        info['kind'] = np.zeros(k); out = ((np.abs(P[..., 1]) > .118) & (P[..., 2] < e[2] - .15)).any(1); P = P[~out]; info = {a: b if a == 'g' else b[~out] for a, b in info.items()}
    return P, info
def cards(H, st, P, I, pick, segs, fat, curl=True):
    """ribbons along the paths"""
    J = H.J; e = J[ID['eye_l']]; g = np.random.default_rng(3); n, S_ = len(pick), P.shape[1] - 1; at = np.linspace(0, S_, segs + 1); lo = np.floor(at).astype(int).clip(0, S_ - 1); fr = (at - lo)[None, :, None]; Q = P[pick]; Q = Q[:, lo] * (1 - fr) + Q[:, lo + 1] * fr; t = np.gradient(Q, axis=1); t = unit(t); kd = I['kind'][pick]; mid = np.array([e[0] - .085, 0, e[2] + .015]); out = Q - mid; out[..., 2] = np.where(out[..., 2] < 0, out[..., 2] * .15, out[..., 2]); out = unit(out)
    if 'ball' in I: c, R = I['ball']; out = np.where((kd == 2)[:, None, None], unit(Q - c), out)
    if 'tail' in st: c = Q[kd == 1].mean(0) if (kd == 1).any() else 0; out = np.where((kd == 1)[:, None, None], unit(Q - c + np.array([-.004, 0, 0])), out)
    out0 = out; out = unit(out - t * (out * t).sum(-1, keepdims=True)); side = np.cross(out, t); roll = (np.array(I['roll'])[pick])[:, None, None]; side = side * np.cos(roll) + out * np.sin(roll); s = np.linspace(0, 1, segs + 1)[None, :]; L = I['L'][pick][:, None]
    if curl:      # neighbours curl together
        A, lam = st['wave']; ph = I['phase'][pick][:, None]; w = s * L / lam * 2 * np.pi * I['pace'][pick][:, None] + ph; a = A * smooth(0, .055, s * L) * (kd != 2)[:, None] * np.where(kd == 3, .5, 1.)[:, None]; Q = Q + side * (a * np.sin(w))[..., None] + out * (a * .6 * (np.cos(w)) * smooth(.0, .05, s * L))[..., None]
    wd = st['wide'] / 2 * fat * I['w'][pick][:, None] * np.interp(s, [0, .15, .6, 1], [.75, 1, 1.05, .95 if max(st['L']) > .1 else .62] if 'fine' not in st else [.25, 1, 1.05, .80 if max(st['L']) > .1 else .22]) * np.where(kd == 3, .62, 1.)[:, None]; k = I['lock'][pick]; k = np.where(kd == 3, 6 + k % 2, k); u0 = (k + .04)[:, None] / LOCK; du = .92 / LOCK; fl = I['flip'][pick][:, None]
    v = np.stack([Q - side * wd[..., None], Q + side * wd[..., None]], 2).reshape(-1, 3); uv = np.stack([np.stack([u0 + du * (0 + fl), u0 + du * (1 - fl)], 2) * np.ones((1, segs + 1, 1)), np.repeat((SHELL + .012 + (.985 - SHELL - .012) * np.minimum(1, (I['v0'][pick][:, None] + (I['v1'][pick] - I['v0'][pick])[:, None] * s)))[..., None], 2, 2)], -1).reshape(-1, 2)
    nl = unit(np.stack([out0 - side * .34 + t * .12, out0 + side * .34 + t * .12], 2)).reshape(-1, 3); deep = I['layer'][pick][:, None]; sh = (.62 + .38 * deep) * (.74 + .26 * smooth(0, .3, s)) if not st.get('free') else (.30 + .70 * s ** .8); sh = np.where(kd[:, None] == 2, .6 + .4 * deep, sh); sh = np.repeat(sh[..., None], 2, 2).reshape(-1); b = (np.arange(n) * 2 * (segs + 1))[:, None, None] + (np.arange(segs) * 2)[None, :, None]; tri = np.concatenate([b + [0, 1, 3], b + [0, 3, 2]], 1).reshape(-1, 3)
    bad = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); flip = (bad * nl[tri].sum(1)).sum(1) < 0; tri[flip] = tri[flip][:, ::-1]; return dict(v=v, uv=uv, n=nl, tri=tri, shade=np.clip(sh, 0, 1), root=np.repeat(I['root'][pick], 2 * (segs + 1)))
def shell(H, st, fine, press=1., hat=False):      # with long hair it stops short of the line: there the locks themselves begin
    """the layer on the scalp that lets no skin through: a net from the crown down to the hairline. fine: meshes round and down"""
    J = H.J; e = J[ID['eye_l']]; na, nh = fine; mid = np.array([e[0] - .083, 0, e[2] + .01]); a = np.arange(na) * 2 * np.pi / na; a = a - .55 * np.sin(a); el = np.radians(np.linspace(88, -62, 46)); D = np.stack([np.cos(a)[:, None] * np.cos(el), np.sin(a)[:, None] * np.cos(el), np.ones((na, 1)) * np.sin(el)], -1); r = np.full(D.shape[:2], .11)
    for _ in range(6): x = mid + D * r[..., None]; q, n, h, _ = H.at(x.reshape(-1, 3)); c = np.maximum((n * D.reshape(-1, 3)).sum(1), .35); r = np.clip(r - (h / c).reshape(r.shape) * .8, .03, .2)
    x = mid + D * r[..., None]; s = inside(x, J); X = np.zeros((na, nh + 1, 3))
    if hat: s = np.where(x[..., 2] > cut.rim(x, J) + .012, 9, s)
    for i in range(na):
        ok = s[i] < 9; k0 = int(np.argmax(ok)) if hat else 0; under = np.nonzero(s[i, k0:] < -.007)[0]; k1 = k0 + (under[0] if len(under) else len(el) - 1 - k0); f = k0 + (max(k1 - k0, 0)) * np.linspace(0, 1, nh + 1); l = np.floor(f).astype(int).clip(0, len(el) - 2); X[i] = x[i, l] * (1 - (f - l))[:, None] + x[i, l + 1] * (f - l)[:, None]
    x = X.reshape(-1, 3); q, m, _, ids = H.at(x); s = inside(q, J); free = st.get('free') and not st.get('ahead'); hi = smooth(.03, .08, q[:, 2] - e[2]); th = (.0010 + smooth(0, .028, s) * (st['vol'] * (.75 if free else .07 if max(st['L']) > .1 else .28) * (1 if free else (.25 + .75 * hi)))) * press; i, j = np.meshgrid(np.arange(na), np.arange(nh), indexing='ij'); i, j = i.ravel(), j.ravel(); w = nh + 1; A, B, C_, D_ = i * w + j, (i + 1) % na * w + j, (i + 1) % na * w + j + 1, i * w + j + 1; tri = np.concatenate([np.stack([A, D_, C_], 1), np.stack([A, C_, B], 1)])
    p = q + m * th[:, None]; nt = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]); tri = tri[np.linalg.norm(nt, axis=1) > 1e-9]
    return dict(v=p, uv=np.stack([.004 + .992 * cut.around(q, J) / 180, (SHELL - .006) * (1 - np.clip((s + .008 - (.007 if max(st['L']) > .1 and not hat else 0) * smooth(e[0] - .10, e[0] - .06, q[:, 0])) / .150, 0, 1)) + .002], 1), n=m, tri=tri, shade=np.full(len(x), .36), root=ids)
def ball(H, st, I, n):
    c, R = I['ball']; a = np.linspace(0, np.pi, n + 1); b = np.arange(2 * n) * np.pi / n; v = np.array([[np.cos(x), np.sin(x) * np.cos(y), np.sin(x) * np.sin(y)] for x in a for y in b]); m = 2 * n; t = np.array([q for i in range(n) for j in range(m) for q in ((i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m), (i * m + j, i * m + m + (j + 1) % m, i * m + m + j))]); p = c + v * R * .86 * [.88, 1.05, 1.]; uv = np.stack([.1 + .8 * (np.arange(len(v)) % m) / m, np.full(len(v), SHELL * .3)], 1); nt = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); f = (nt * v[t].sum(1)).sum(1) < 0; t[f] = t[f][:, ::-1]; return dict(v=p, uv=uv, n=v, tri=t, shade=np.full(len(v), .5), root=np.full(len(v), int(I['root'][I['kind'] > 0][0])))
def join(q): o = np.cumsum([0] + [len(x['v']) for x in q[:-1]]); return {k: np.concatenate([x[k] + (o_ if k == 'tri' else 0) for x, o_ in zip(q, o)]) for k in q[0]}
def make(H, name, seed):
    global LOW; st = dict(S[name]); fine = 1 if any(q in st for q in ('curly', 'plait', 'free')) else 2.6;      # seen from an arm's length broad ribbons are shards: many narrow ones, and only farther off fewer and broader
    if fine > 1: st.update(n=int(st['n'] * fine), wide=st['wide'] * .52, fine=fine)
    long_ = max(st['L']) > .1; LOW = .011 if max(st['L']) > .1 else .005; P, I = grow(H, st, seed); n = len(P); g = np.random.default_rng(seed + 9); cell = np.floor(P[:, 0] / .022).astype(int); ph = ((cell * [73, 151, 283]).sum(1) % 97) / 97 * 2 * np.pi; cur = st.get('curly'); I['phase'] = ph + g.normal(size=n) * (.9 if cur else .45); I['pace'] = g.uniform(.80, 1.25, n) if cur else g.uniform(.9, 1.1, n); I['roll'] = g.normal(size=n) * (.55 if cur else .22 if fine == 1 else .13); I['w'] = g.uniform(.70, 1.30, n) * np.where((I['kind'] == 1) & (fine > 1), 1.3, np.where((I['kind'] == 2) & (fine > 1), 1.9, 1.)) * np.where((I['s'] < .006) & (I['front'] > .3) & (I['kind'] == 0) & long_, .60 if fine == 1 else .45, 1.) * np.where((I['L'] < .036) & (fine > 1), .50, 1.); I['lock'] = np.where(g.random(n) < .16, 6 + g.integers(2, size=n), g.integers(6, size=n)); I['flip'] = g.integers(2, size=n); I['v0'] = np.where((I['kind'] > 0) | (I['s'] < .006) & (fine == 1), .13, g.uniform(0, .04 if fine > 1 else .10, n)) if long_ else g.uniform(.12, .40, n) if fine == 1 else g.uniform(0, .06, n); I['v1'] = np.where((I['kind'] == 0) | (I['kind'] == 2), np.where(I['kind'] == 2, .60, .42), 1.) if 'tie' in st else np.ones(n)
    order = g.permutation(n); order = order[np.argsort(I['kind'][order] == 3, kind='stable')]; z = (I['kind'] != 3).sum(); third = order[:z][::int(3 * fine)]; few = order[:z][::int(10 * fine)]; thick = 1 if fine == 1 else 1.95; segs = (9 if cur else 11, 5, 3) if long_ else (5 if cur else 6, 3, 2); segs = (16, 7, 3) if name == 'curls' else (12, 6, 3) if name == 'waves' else segs; H_ = lambda *q: list(q); out = []
    for i, (pick, sg, fat) in enumerate(((order, segs[0], 1.), (third, segs[1], 1.75 * thick), (few, segs[2], 3.0 * thick))):
        q = [shell(H, st, ((40, 11), (22, 7), (12, 4))[i]), cards(H, st, P, I, pick, sg, fat, curl=i < 2)]
        if 'ball' in I: q.append(ball(H, st, I, (8, 5, 3)[i]))
        out.append(join(q))
    # under a cap: only what comes out below its rim, pressed to the head there
    J = H.J; rim = cut.rim(P, J); above = P[..., 2] - rim; first = np.argmax(above < .004, 1); has = (above < .004).any(1); C = P.copy(); keep = has & ((P[:, -1, 2] < rim[:, -1] - .008))
    for i in np.nonzero(keep)[0]: a = max(first[i] - 1, 0); t = np.linspace(a, P.shape[1] - 1, P.shape[1]); l = np.floor(t).astype(int).clip(0, P.shape[1] - 2); f_ = (t - l)[:, None]; C[i] = P[i][l] * (1 - f_) + P[i][l + 1] * f_
    ids = np.nonzero(keep)[0]; q, nn, hh, _ = H.at(C[ids].reshape(-1, 3)); near = smooth(-.05, .0, C[ids].reshape(-1, 3)[:, 2] - cut.rim(C[ids].reshape(-1, 3), J)); C[ids] = (q + nn * (hh * (1 - near) + near * np.minimum(hh, .0030))[:, None]).reshape(len(ids), -1, 3); hat = []; o2 = order[keep[order]]
    for i, (pick, sg, fat) in enumerate(((o2, segs[0], 1.), (o2[::int(3 * fine)], segs[1], 1.75 * thick), (o2[::int(10 * fine)], segs[2], 3. * thick))):
        q = [shell(H, st, ((40, 6), (22, 4), (12, 2))[i], .5, True)] + ([cards(H, st, C, I, pick, sg, fat, curl=i < 2)] if len(pick) else [])
        if 'ball' in I and I['ball'][0][2] < cut.rim(I['ball'][0], J): q.append(ball(H, st, I, (8, 5, 3)[i]))
        hat.append(join(q))
    return st, out, hat
def picture(N, curly=False, plait=False, wavy=False):
    """N x N, grey and cover"""
    g = np.random.default_rng(7); C, A = np.full((N, N), .42), np.zeros((N, N)); hs = int(N * SHELL); x = np.arange(N); y = np.arange(hs)[:, None] / hs; lanes = []
    for k, b in ((2, 1), (5, .8), (17, 1.5)):
        f = g.normal(size=N); bend = sum(g.normal() * (9 if curly else 3) * np.sin(y * q + g.uniform(0, 6)) for q in ((9, 17, 31) if curly else (3, 7, 13))); lanes.append(np.interp(np.mod(x[None] + bend * b, N), x, np.convolve(np.tile(f, 3), np.ones(k) / k, 'same')[N:2 * N] * np.sqrt(k)))
    C[:hs] = np.clip(.34 + .075 * lanes[0] + .05 * lanes[1] + .015 * lanes[2], .14, .7); far = (1 - y) * .150 - .008; A[:hs] = np.clip((far - .0062 - .0030 * lanes[0] - .0022 * lanes[1] - .0008 * lanes[2]) / .009, 0, 1)
    top, wd = hs + int(N * .006), N // LOCK; H = N - top; y = (np.arange(H) + .5) / H; xx = np.arange(wd)[None] + .5; px = N / 1024
    for k in range(LOCK):
        thin = k >= LOCK - 2; c_, a_ = np.zeros((H, wd)), np.zeros((H, wd)); sl = slice(k * wd, k * wd + wd)
        if plait:      # three strands over one another
            for q in range(2):
                m = (.27 + .46 * q) * wd; w = wd * .19 * np.clip((1 - y) / .04, 0, 1) ** .5; r = np.abs(xx - m) / w[:, None]; z = (y * 46 + q * .5)[:, None] + np.where(xx > m, .5, 0) + .35 * r; t = .20 + .42 * np.abs(np.sin(z * np.pi)) ** .7 * (1 - .4 * r ** 2); a = np.clip((1 - r) * 5, 0, 1); c_ = np.where(a > 0, t, c_); a_ = np.maximum(a_, a)
            C[top:, sl] = np.where(a_ > .02, c_, .4); A[top:, sl] = a_; continue
        n = (90 if curly else 165) if not thin else 13; m_ = (7 if curly else 10) if not thin else 5; clump = [((q + .5 + g.uniform(-.3, .3)) / m_, g.normal() * .07, g.uniform(.74, 1.), g.uniform(.70, 1.35), g.uniform(0, 6.3), g.uniform(26, 44)) for q in range(m_)]
        for q in np.sort(g.random(n)):
            c0, bow, end, shine, ph, fr = clump[g.integers(m_)]; r0 = np.clip(c0 + g.normal() * (.05 if not curly else .07), .05, .95); r1 = np.clip(.5 + (c0 - .5) * .92 + g.normal() * .03, .05, .95); L = np.clip(end * g.uniform(.72, 1.02), .3, .995); a0 = g.uniform(0, .10); m = r0 + (r1 - r0) * y ** 1.3 + bow * np.sin(y * np.pi) * .6 + g.normal() * .02 * np.sin(y * g.uniform(4, 9))
            if wavy: m = m + .060 * np.sin(y * 17 + ph) + .018 * np.sin(y * 31 + ph * 2)
            if curly: m = m + (.085 + .04 * g.random()) * np.sin(y * fr + ph + g.normal() * .35) * np.minimum(1, y * 8 + .3)
            th = px * g.uniform(.65, 1.15) * (1.25 if curly else 1.) * np.clip((L - y) / .18, 0, 1) ** .5 * np.clip((y - a0) / .05, 0, 1) ** .5; a = np.clip(th[:, None] + .5 - np.abs(xx - m[:, None] * wd), 0, 1) * (th > 0)[:, None]; t = (.25 + .34 * q) * g.uniform(.85, 1.15) * shine
            if curly: t = np.clip(t * (1 + .35 * np.cos(y * fr + ph)), .1, .8)[:, None]
            c_ = c_ * (1 - a) + t * a; a_ = np.maximum(a_, a)
        C[top:, sl] = np.where(a_ > .02, c_ / np.maximum(a_, .25), .40); A[top:, sl] = a_
    return np.clip(C, .12, .8), A
def write(out, k, H, name, seed):
    st, L, hat = make(H, name, seed); W = H.W; e = H.J[ID['eye_l']]
    for q, ls in (('', L), ('cap', hat)):
        for l in ls: r = l.pop('root'); up = np.clip((H.V[r, 2] - e[2]) / .10, 0, 1)[:, None]; w = np.zeros((len(r), len(BONES)), np.float32); w[:, ID['head']] = 1 - .6 * up[:, 0]; w[:, ID['hair']] = .6 * up[:, 0]; l['w'] = w
        np.savez_compressed('%s/hair%d%s.npz' % (out, k, q), n=len(ls), **{a + str(i): (x[a].astype(np.float32) if a != 'tri' else x[a]) for i, x in enumerate(ls) for a in x})
    if os.path.exists('%s/hair%dtop.npz' % (out, k)): os.remove('%s/hair%dtop.npz' % (out, k))
    N = 512; l, a = picture(N * 2, st.get('curly', False), st.get('plait', False), st.get('wavy', False)); l = (l * a).reshape(N, 2, N, 2).sum((1, 3)) / np.maximum(a.reshape(N, 2, N, 2).sum((1, 3)), 1e-3) * (a.reshape(N, 2, N, 2).sum((1, 3)) > .01) + .4 * (a.reshape(N, 2, N, 2).sum((1, 3)) <= .01); a = a.reshape(N, 2, N, 2).mean((1, 3)); a = np.clip(a * 1.25, 0, 1); b = l - (np.roll(l, 3, 1) + np.roll(l, -3, 1)) / 2; gx = np.clip(np.gradient(l, axis=1) * 2.2, -.5, .5); img = lambda q: Image.fromarray(np.uint8(np.clip(q, 0, 1) * 255 + .5))
    img(np.dstack([np.clip(l[..., None] * (.30 / l[a > .5].mean()) * np.array([1.01, .99, .96]) * 1.5, 0, 1), a])).save('%s/hair%d_c.png' % (out, k)); img(np.dstack([.5 - gx * .5, np.full((N, N), .5), np.full((N, N), .58)])).save('%s/hair%d_n.png' % (out, k)); print(os.path.basename(out), k, name, [len(x['tri']) for x in L], [len(x['tri']) for x in hat], flush=True)
if __name__ == '__main__':
    H = Head(pose.bound(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for k, name in enumerate(sys.argv[3:]): write(out, k, H, name, 11 + k + sum(map(ord, os.path.basename(out.rstrip('/')))))
