#!/usr/bin/env python3
"""Hair for the heads of gnm.py: cards that carry a picture of strands, grown lock by lock out of the scalp of that very head.
usage: hair.py assets/person/face [NAME ...]      reads tools/person/faces/NAME.json ("hair": style, colour and its own measures) and NAME.bin, writes NAME_hair.bin; without names also the sheet of strands, hair_s.png

A lock starts at a root inside the hairline (the same line gnm_skin.py paints its short hair up to), follows the way its style combs it, falls by its weight, and is kept outside of the skull, the ears, the neck and every top the walker owns. Built in layers from the inside out, as hair cards are for games:
short dense ones on the scalp, darker; the body of the hair; loose ones on top; single stray strands; and along the hairline fine short ones that hide its edge. The same file gives the same hair.
Each corner also knows how much of the sky the hair round it leaves (light marched through a grid of how dense the hair is) and how thick the hair is over it; the skin of the head gets the shade of the hair in the same way.
Methods: layered patches, shifted highlights and shade kept at the corners from Scheuermann, "Practical Real-Time Hair Rendering and Shading" (2004); what the picture's alpha means from Wyman and McGuire, "Hashed Alpha Testing" (2017); coils that lie in step in a lock from Wu, Shi, Darke and Kim, "Curly-Cue" (2024)."""
import json, os, struct, sys, zlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.spatial import cKDTree
from gnm import EYE_E, EYE_G, HAIR, ID, NOD, SCALE, packn, smooth
from gnm_check import VT, read
from gnm_skin import hairline
KIND = 6; UP = np.array([0, 0, 1.])
# columns of the sheet: 0 dense, 1 and 2 body, 3 loose, 4 stray, 5 short, 6 coils, 7 eight patches of curls seen from outside, one below the other
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def sheet(path, size=2048):
    """red: covered; green: how light each strand is; blue: how far up it lies in its lock"""
    import cv2
    r = np.random.default_rng(5); w = size // 8; out = np.zeros((size, size, 3), np.uint8); k = 2
    for col in range(8):
        W, H = w * k, size * k; c = np.zeros((H, W), np.uint8); g = np.full((H, W), 120, np.uint8); b = np.full((H, W), 90, np.uint8); v = np.linspace(0, 1, 60)
        def strand(x, z, y, tone, high, thick):
            q = np.stack([x * W * 16, y * H * 16], 1).astype(np.int32); at = 0
            for im, val in ((c, 255), (g, tone), (b, high)): cv2.polylines(im, [q.reshape(-1, 1, 2)], False, int(val), thick, cv2.LINE_AA, 4)
        if col < 6:
            n, thick, spreadx = [(330, 4, .46), (210, 3, .47), (170, 3, .47), (60, 3, .46), (4, 13, .36), (260, 3, .47)][col]; lock = r.uniform(-1, 1, 14)
            for i in range(n):
                hi = i / n; x0 = r.uniform(-1, 1) if col in (0, 4) else np.clip(r.normal(0, .50), -1, 1); which = int((x0 + 1) * 6.99); pull = [.10, .30, .34, .40, .1, .1][col]; e = 1 - .42 * r.random() ** 1.6 * (.4 + .6 * abs(x0)) if col in (1, 2, 3) else r.uniform(.78, 1.) if col == 0 else r.uniform(.6, 1.) if col == 4 else r.uniform(.35, 1.); a = r.uniform(0, .55) if col == 5 else [.006, .050, .060, .080, .02][col] * r.random() ** 1.3;      # no hair begins where its neighbour does: a card shows no edge where it leaves the skin
                s = v
                x = x0 * (1 - pull * smooth(.35, 1., s) * .6) + pull * .35 * lock[which] * smooth(.2, 1., s) + [.010, .03, .035, .06, .35, .05][col] * (np.sin(s * r.uniform(2, 7) + r.uniform(0, 6.3)) + .4 * np.sin(s * r.uniform(9, 16) + r.uniform(0, 6.3))) * (.3 + .7 * s); y = a + (e - a) * s
                strand(.5 + spreadx * np.clip(x, -1.05, 1.05), 0, y, np.clip(r.normal(128, 46), 12, 250), 40 + 200 * hi * r.uniform(.75, 1.05), thick)
        elif col == 7:      # curls as one sees them on a head of tight coils: rings and short spirals across one another, each of a dozen hairs that run together, sparse towards the rim of the patch
            cell = H / 8; mm = W / 17.; todo = []
            for q in range(8):
                for j in range(40):
                    R = r.choice([r.uniform(.7, 1.1), r.uniform(1.2, 1.8), r.uniform(2.0, 2.9)], p=[.4, .4, .2]); a = r.uniform(0, 6.3); d = min(6.6 * r.random() ** .80, 7.0 - R); cx, cy = W / 2 + d * np.cos(a) * mm, (q + .5) * cell + d * np.sin(a) * mm * cell / W; R *= mm; turns = r.uniform(.45, 1.5); th = np.linspace(0, 2 * np.pi * turns, 40) + r.uniform(0, 6.3); way = r.uniform(0, 6.3); go = r.uniform(.4, 1.0) * mm; flat = r.uniform(.38, .85); tilt = r.uniform(0, 3.2); hand = 1 if r.random() < .5 else -1; high = r.random()
                    for i in range(int(r.integers(3, 9))):
                        R_ = R * r.normal(1, .15) * np.linspace(1, r.uniform(.45, .9), 40); w_ = th[0] + (th - th[0]) * r.uniform(.8, 1.05) + r.normal(0, .12); x, y = R_ * np.cos(w_), hand * flat * R_ * np.sin(w_); t = (th - th[0]) / 6.283; todo.append((high + r.normal(0, .03), (cx + x * np.cos(tilt) - y * np.sin(tilt) + go * t * np.cos(way) + r.normal(0, .10) * mm) / W, np.clip((cy + x * np.sin(tilt) + y * np.cos(tilt) + go * t * np.sin(way) + r.normal(0, .10) * mm), (q + .012) * cell, (q + .988) * cell) / H, np.clip(r.normal(128, 38), 12, 250)))
            for z, x, y, tone in sorted(todo, key=lambda q: q[0]): strand(x, 0, y, tone, np.clip(50 + 190 * z, 20, 250), 3)
        else:      # locks of coils: the strands of a lock run in step, some leave it
            v = np.linspace(0, 1, 420); todo = []
            for j in range(3 if col == 6 else 1):
                x0 = (-.56 + .56 * j if col == 6 else 0) + r.normal(0, .05); f = r.uniform(5.5, 7.5) if col == 6 else r.uniform(4.6, 5.4); ph = r.uniform(0, 6.3); amp = r.uniform(.28, .36) if col == 6 else .50; hand = 1 if r.random() < .5 else -1; drift = r.normal(0, .06); e0 = r.uniform(.82, 1.)
                for i in range(70 if col == 6 else 80):
                    wild = r.random() < (.22 if col == 6 else .35); dp = r.normal(0, .55 if not wild else 1.6); a = amp * r.uniform(.75, 1.15) * (1 if not wild else r.uniform(.7, 1.7)); f_ = f * (1 if not wild else r.uniform(.8, 1.25)); e = e0 * r.uniform(.8, 1.) ; th = 2 * np.pi * f_ * v + ph + dp + .8 * np.sin(v * 5 + ph); x = x0 + drift * v + r.normal(0, .02) + a * np.sin(th) * smooth(0, .05, v); z = np.cos(th) * hand; tone = np.clip(r.normal(128, 40), 12, 250)
                    y = (v + .010 * np.cos(th)) * e
                    for s in range(0, 416, 4): m = slice(s, s + 5); todo.append((z[m].mean() + r.normal(0, .05), x[m], y[m], tone))
            for z, x, y, tone in sorted(todo, key=lambda q: q[0]): strand(.5 + .47 * x, 0, np.clip(y, 0, 1), tone, np.clip(60 + 95 * (z + 1), 20, 250), 3)
        im = np.stack([c, g, b], 2); m = c > 60; im[~m, 1] = 128; im[~m, 2] = int(b[m].mean()); im = cv2.resize(im, (w, size), interpolation=cv2.INTER_AREA); e = np.minimum(np.arange(w), np.arange(w)[::-1]); im[..., 0] = im[..., 0] * np.clip(e / 5, 0, 1)[None]; out[:, col * w:(col + 1) * w] = im
        print('column %d covers %.2f' % (col, c.mean() / 255))
    cv2.imwrite(path + '.new.png', out[..., ::-1]); os.replace(path + '.new.png', path)
class Head:
    """scalp, places for roots, and what hair cannot go through"""
    def __init__(s, at, name, c, tops):
        _, _, look, s.R = read('%s/%s.bin' % (at, name)); v, t, solid, _ = s.R[0]; v0 = read(at + '/face.bin')[3][0][0]; assert len(v0) == len(v); s.look = look; s.c = c; t = t[:solid]; t = t[(v['x'][t][:, :, 0] == 0).all(1)]; p = v['p'].astype(float)
        a, q = np.cos(-NOD), np.sin(-NOD); d = v0['p'].astype(float) - EYE_E; d = np.stack([d[:, 1], d[:, 2], d[:, 0]], 1) / SCALE; s.m0 = np.stack([d[:, 0], d[:, 1] * a - d[:, 2] * q, d[:, 1] * q + d[:, 2] * a], 1) + EYE_G
        r = np.random.default_rng(3); A = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1); k = r.choice(len(t), 260000, p=A / A.sum()); b = r.random((len(k), 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); mix = lambda x: (x[t[k]] * b[..., None]).sum(1)
        n = np.zeros_like(p); a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); [np.add.at(n, t[:, e], a) for e in range(3)]; s.p, s.n = mix(p), unit(mix(unit(n))); s.per = A.sum() / 2 / len(k)
        h = c.get('hair', {}); s.wave = c['rng']('hairline').uniform(.1, 6.3, 3); s.in_ = hairline(mix(s.m0), (h.get('recede', 0), h.get('lower', 0)), s.wave); o = mix(s.m0); s.ear = np.zeros(len(s.p)); s.o = o
        s.all = np.concatenate([s.p, *[q for q, _ in tops]]); s.alln = np.concatenate([s.n, *[m for _, m in tops]]); s.tree = cKDTree(s.all); s.skin = cKDTree(s.p); e = (np.abs(s.p[:, 1]) > np.quantile(np.abs(s.p[s.in_ > .01][:, 1]), .995) - .001) & (np.abs(s.p[:, 2] - EYE_E[2] + .012) < .045) & (s.in_ < .004); s.lobes = cKDTree(s.p[e]); s.mid = np.array([s.p[s.in_ > .01][:, 0].mean(), 0, EYE_E[2] + .012])
    def off(s, p, tree=None):
        """how far outside of everything, and which way is out"""
        d, i = s.tree.query(p, k=6); w = 1 / (d + .002) ** 2; w /= w.sum(1, keepdims=True); q = (s.all[i] * w[..., None]).sum(1); n = unit((s.alln[i] * w[..., None]).sum(1)); return ((p - q) * n).sum(1), n
    def roots(s, r, n, dens, even=True):
        """n places on the scalp as dens (for each place of the cloud) says, no two close together"""
        w = np.maximum(dens, 0); m = min(int(n * 6), int((w > 0).sum())); k = r.choice(len(s.p), m, replace=False, p=w / w.sum())
        if even:      # the fullest gaps first: of six times as many those that keep the greatest distance
            keep = []; t = cKDTree(s.p[k]); area = s.per * np.maximum(w.sum() / w.max(), 1); rad = .78 * (area / n) ** .5; dead = np.zeros(m, bool)
            for i in range(m):
                if dead[i]: continue
                keep.append(i); dead[t.query_ball_point(s.p[k[i]], rad * (w.max() / max(w[k[i]], 1e-6)) ** .25)] = True
                if len(keep) == n: break
            k = k[keep]
        return k
def grow(H, r, k, d0, length, step, lift, way, stiff, floor=None, wob=0., ears=0., cling=0.):
    """locks from the roots k: d0 their first direction, length each one's, lift(t) how far off the skin; way(p, d, t) -> where to it would go. -> places n x m x 3"""
    p = H.p[k] - H.n[k] * .001; d = unit(d0); m = int(np.ceil(length.max() / step)) + 1; out = [p.copy()]; gone = np.zeros(len(k)); alive = np.ones(len(k), bool); ph = r.uniform(0, 6.3, (len(k), 2)); fr = r.uniform(.6, 1.4, (len(k), 2))
    for j in range(1, m):
        t = np.minimum(j * step / length, 1); l = np.minimum(step, np.maximum(length - gone, 0)) * alive; want = way(p, d, t, gone); d = unit(d * stiff + want * (1 - stiff))
        if wob: side = unit(np.cross(d, H.n[k])); d = unit(d + wob * (side * np.sin(gone * 60 * fr[:, 0] + ph[:, 0])[:, None] + H.n[k] * .6 * np.sin(gone * 55 * fr[:, 1] + ph[:, 1])[:, None]))
        q = p + d * l[:, None]; h, n = H.off(q); need = lift(gone + l) + (ears * smooth(.060, .015, H.lobes.query(q)[0]) if ears else 0);      # over an ear hair rises early and gently: it stood out like a shelf
        push = np.maximum(need - h, 0); q = q + n * (push - cling * np.maximum(h - need - .003, 0) * smooth(-.1, .3, n[:, 2]) * smooth(EYE_E[2] - .01, EYE_E[2] + .04, q[:, 2]) * (h < .04))[:, None];      # cling: what stands off the crown is laid down on it
        d = np.where((l > 1e-5)[:, None], unit(q - p), d)
        if floor is not None: alive &= ~(q[:, 2] < floor) & ~((push > 0) & (n[:, 2] > .62) & (q[:, 2] < 1.53))      # what comes down on a shoulder ends there
        gone += l; p = np.where((l > 1e-5)[:, None], q, p); out.append(p.copy())
    return np.stack(out, 1), gone
class Cards:
    def __init__(s, flow=0.): s.bare = None; s.lod = [[], [], []]; s.flow = flow; s.shell = None; s.bent = 0      # flow: over how many metres the gleam is made to run on from card to card
    def add(s, H, r, line, length, seg, wide, col, twist, thin=(1., .45), round_=.55, uneven=1., layer=0, cell=None, taper=0., lit=1., sub=None):
        """line: n x m x 3 places at even steps; a strip of seg pieces along each"""
        n, m = line.shape[:2]; acc = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(line, axis=1), axis=2), axis=1)], 1); L = np.maximum(acc[:, -1], 1e-4); wide = np.broadcast_to(wide, (n,)) * r.uniform(1 - .25 * uneven, 1 + .25 * uneven, n); col = np.asarray(col)[r.integers(0, np.size(col), n)] if np.ndim(col) else np.full(n, col); tw = r.normal(0, 1, n) * twist; seed = r.integers(0, 256, n); order = r.permutation(n)
        for l, (part, wider, per) in enumerate(((1, 1, 1), (.42, 1.65, .55), (.13, 3.1, .34))):
            i = order[:max(1, int(round(n * part)))]; g = max(2 if l < 2 else 1, int(round(seg * per))); u = np.linspace(0, 1, g + 1); P, us = [], []
            for j in i:      # shorter pieces where the lock bends: a centimetre of way counts as much as 14 degrees
                a = acc[j] + np.arange(m) * 1e-9; d = unit(np.diff(line[j], axis=0) + 1e-12); turn = np.concatenate([[0, 0], np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))]) * (np.concatenate([[0], np.diff(acc[j])]) > 1e-6); q = acc[j] + (.10 if s.shell else .075) * np.cumsum(turn) + (.10 * smooth(-.05, .10, acc[j]) if s.shell else 0) + taper * 1.5 * smooth(0, .02, acc[j]); a_ = np.interp(u * q[-1], q + np.arange(m) * 1e-9, a); a_ = u * a[-1] if s.shell and np.diff(a_).min() < .3 * a[-1] / g else a_; us.append(a_ / max(a[-1], 1e-9)); P.append(np.stack([np.interp(a_, a, line[j, :, e]) for e in range(3)], 1))
            P = np.stack(P); us = np.stack(us).clip(0, 1)
            if s.shell and g > 2:
                fold = lambda: (lambda d: (d[:, 1:] * d[:, :-1]).sum(2).min(1) < .5)(unit(np.diff(P, axis=1)))
                for _ in range(12): b_ = fold(); P[b_, 1:-1] = P[b_, 1:-1] * .5 + (P[b_, :-2] + P[b_, 2:]) * .25
                ok = ~fold(); s.bent += (~ok).sum() * (l == 0)
                if (~ok).any() and l == 0 and os.environ.get('TELL'): print('folded at', P[~ok][:, 0].round(3).tolist()[:12], 'whorl near', H.mid.round(3))
                P, us, i = P[ok], us[ok], i[ok]      # folded back on itself, as it can be over the whorl: drawn smooth, and if that does not help left out
            T = np.gradient(P, axis=1); T = unit(T); h, nn = s.shell.at(P.reshape(-1, 3)) if s.shell else H.off(P.reshape(-1, 3)); N = nn.reshape(P.shape); N = unit(N - T * (N * T).sum(2, keepdims=True) + 1e-5); B = np.cross(T, N); a = tw[i][:, None, None] * (.35 + .65 * us[:, :, None]); W = B * np.cos(a) + N * np.sin(a); w = (wide[i][:, None] * wider * (thin[0] + (thin[1] - thin[0]) * us ** 2) / 2 * (1 if not taper else 1 - .8 * smooth(taper, 0, us * L[i][:, None])))[..., None]
            s.lod[l].append(dict(P=P, T=T, W=W, w=w, u=us if cell is None else (cell[i][:, None] + .01 + .98 * us) / 8, col=col[i], seed=seed[i], layer=layer, round=round_, flip=r.random(len(i)) < .5, len=L[i], lit=np.broadcast_to(lit, (n,))[i], sub=sub, at=r.random(len(i))))
# ---- styles. Each: (Head, chance, its measures) -> Cards
class Shell:
    """a smooth skin round head, ears, neck and shirt: hollows narrower than twice the ball are closed and the rest is evened, so hair glides over an ear instead of being pushed off it point by point"""
    def __init__(s, H, ball=.045, g=.004):
        from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as soft, label
        use = H.p[:, 2] > 1.505; tree = cKDTree(H.p[use]); nn = H.n[use]; pp = H.p[use]; s.g = g; s.lo = np.array([H.mid[0] - .16, -.15, 1.38]); hi = np.array([H.mid[0] + .16, .15, H.p[:, 2].max() + .08]); n = np.ceil((hi - s.lo) / g).astype(int); q = s.lo + np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * g
        d, i = tree.query(q.reshape(-1, 3), distance_upper_bound=.06); far = ~np.isfinite(d); d[far] = .06; i[far] = 0; in_ = ~far & (((q.reshape(-1, 3) - pp[i]) * nn[i]).sum(1) < 0); wall = (d < g * .9).reshape(n); out, _ = label(~wall); air = out == out[0, 0, -1]; solid = ~air | in_.reshape(n) & (d < .01).reshape(n)
        fat = edt(~solid) * g < ball; s.F = soft(np.where(fat, -edt(fat), edt(~fat)) * g + ball, 1.8); s.G = np.stack(np.gradient(s.F, g), -1); s.H = H      # the ball has rolled round it: what it could not reach counts as filled
        for _ in range(3):      # on the scalp the shell is the skin; nothing of ears and neck stands out of it
            f = s.at(pp)[0]; k = f > -.004; a, b = np.zeros(n), np.zeros(n); c = tuple(np.clip(np.round((pp[k] - s.lo) / g).astype(int), 0, n - 1).T); np.add.at(a, c, f[k]); np.add.at(b, c, 1.); a, b = soft(a, 1.8), soft(b, 1.8); s.F = s.F - np.where(b > 1e-4, a / np.maximum(b, 1e-4), 0) * smooth(0, .3, b); s.F = soft(s.F, .7)
        s.G = np.stack(np.gradient(s.F, g), -1); f = s.at(pp)[0]; k = H.in_[use] > .002; print('shell: scalp %.1f..%.1f mm, highest skin %.1f mm' % (*(np.quantile(f[k], [.02, .98]) * 1000), f.max() * 1000))
    def at(s, p, v=None):
        from scipy.ndimage import map_coordinates as m
        q = ((p.reshape(-1, 3) - s.lo) / s.g).T; f = m(s.F, q, order=1, mode='nearest'); n = unit(np.stack([m(s.G[..., e], q, order=1, mode='nearest') for e in range(3)], 1)); return f.reshape(p.shape[:-1]), n.reshape(p.shape)
def side_of(H, p, line, whorl): return np.where(p[:, 0] > whorl[0], np.sign(p[:, 1] - line(p[:, 0])), 0)
def combed(H, r, h, K, step=.006):
    """guides: some two hundred strands, each on its own way over the shell from the parting to the ends. -> roots' numbers, places n x m x 3, what else the cards need to know"""
    part = h.get('part', .022); end = h.get('end', 1.490); body = h.get('body', 1.3); whorl = np.array([H.mid[0] - .046, part * .5, 0]); line = lambda x: part + .0011 * np.sin(x * 62 + 1) + .0005 * np.sin(x * 170); long_ = h.get('length', .42)
    k = H.roots(r, h.get('guides', 240), smooth(-.002, .003, H.in_)); n = len(k); p = H.p[k].copy(); sd = np.where(p[:, 1] > line(p[:, 0]), 1., -1.); m = int(long_ / step) + 1; f0, nn = K.at(p); nn_ = nn; arc = lambda g, near: smooth(0, .020, g) * (1 + .35 * 0 * near); rim = smooth(.030, .004, H.in_[k]) * smooth(.004, .020, np.abs(p[:, 1] - part)) * smooth(H.mid[0] - .01, H.mid[0] + .03, p[:, 0]); out = [p.copy()]; d = None; lift = .004 * body * (1 + .45 * smooth(.30, .85, nn_[:, 2]))
    for j in range(1, m):
        g = j * step; f, nn = K.at(p); rad = p - whorl; rad[:, 2] = 0; b = smooth(.020, -.026, p[:, 0] - whorl[0])[:, None]; side = np.stack([-.32 - 1.3 * rim * smooth(.05, 0, np.full(n, g)), sd, 0 * sd], 1); back = unit(rad) * [1, .85, 1] + [-.40, 0, -.35]; c = unit(side) * (1 - b) + unit(back) * b; c = unit(c - nn * (c * nn).sum(1, keepdims=True))
        tuck = smooth(end + .10, end, p[:, 2]); fall = smooth(.60, .05, nn[:, 2])[:, None]; down = np.stack([-.10 - .7 * rim * smooth(.12, .03, np.full(n, g)) - (.20 * smooth(.03, .06, p[:, 0]) + 5 * h.get('close', 0) * smooth(H.mid[0] + .010, H.mid[0] + .050, p[:, 0])) - .4 * (p[:, 0] - H.mid[0]) * tuck / .09, -(.18 * tuck + h.get('close', 0) * smooth(EYE_E[2] + .005, EYE_E[2] - .045, p[:, 2]) * smooth(H.mid[0] + .050, H.mid[0] + .015, p[:, 0])) * np.sign(p[:, 1]), -np.ones(n)], 1); want = unit(c * (1 - fall) + unit(down) * fall); d = want if d is None else unit(d * .45 + want * .55)
        q = p + d * step; f, nn = K.at(q); aim = f0 * (1 - smooth(0, .02, g)) + lift * arc(g, 0); over = f - aim; free = smooth(EYE_E[2] + .035, EYE_E[2] - .02, q[:, 2]); q = q - nn * (np.minimum(over, 0) + np.maximum(over, 0) * (1 - free) * .6)[:, None]; d = unit(q - p); p = q; out.append(p.copy())      # on the head a strand lies on the shell, below the ear it only may not go inside
    Q = np.stack(out, 1)
    for _ in range(3): Q[:, 2:-1] = Q[:, 2:-1] * .5 + (Q[:, 1:-2] + Q[:, 3:]) * .25
    return dict(layers=h.get('layers', 0), top=h.get('top', .10), rise=h.get('rise', .048), even=h.get('even', .10), k=k, Q=Q, sd=sd, line=line, whorl=whorl, end=end, body=body, step=step, part=part, arc=arc)
def between(H, r, K, G, k, up, share=1., rough=.0, root=None, ends=.008, wave=None, look=0.):
    """cards from the roots k: each runs between its nearest guides (looked for so much further back: look), so neighbours run side by side. up: how far over the guides' level; share: how much of the way it goes, from the root; wave: (height, length) of waves, for styles that have them"""
    Q = G['Q']; gp = H.p[G['k']]; p = H.p[k] if root is None else root; sd = np.where(p[:, 1] > G['line'](p[:, 0]), 1., -1.); split = smooth(G['whorl'][0] - .012, G['whorl'][0] + .004, p[:, 0] - look)[:, None] * smooth(G['whorl'][0] - .012, G['whorl'][0] + .004, gp[:, 0])[None]; D = np.linalg.norm((p - [look, 0, 0])[:, None] - gp[None], axis=2) + 1. * split * (sd[:, None] != G['sd'][None]); i = np.argsort(D, 1)[:, :5]; d = np.take_along_axis(D, i, 1); w = np.maximum(d[:, 4:] * 1.02 - d, 0) ** 2 / (d ** 2 + 1e-6); w /= w.sum(1, keepdims=True); M = (Q[i] * w[..., None, None]).sum(1); n, m = M.shape[:2]; g = np.arange(m) * G['step']; keep = 1 - .5 * smooth(.05, .30, g); L = M + (p - M[:, 0])[:, None] * keep[None, :, None]
    f0 = K.at(p)[0]; f, nn = K.at(L); u = np.broadcast_to(np.asarray(up, float), (n,))[:, None] * smooth(0, .030, g)[None] + .0004; hi = 1 + G['top'] * smooth(.30, .85, nn[..., 2]); even_ = 1 + G['even'] * np.tanh((L[..., 1] - G['part']) / .008) * np.sign(G['part'] + 1e-9) * smooth(.30, .75, nn[..., 2]) * smooth(G['whorl'][0] - .015, G['whorl'][0] + .015, L[..., 0])      # beside a parting that is not in the middle one side climbs over the top of the skull and the other falls: less air under the one, more under the other
    flat = 1 - .80 * np.exp(-((L[..., 0] - G['whorl'][0]) ** 2 + (L[..., 1] - G['part']) ** 2) / .024 ** 2)      # over the whorl, where all ways part, it lies close, or one looks in between
    near = (smooth(.075, .015, np.abs(p[:, 1] - G['line'](p[:, 0]))) * smooth(G['whorl'][0] - .01, G['whorl'][0] + .01, p[:, 0]))[:, None]; slow = 1 - near * (1 - (1 - np.exp(-g / G['rise']))[None]); aim = f0[:, None] * (1 - smooth(0, .02, g))[None] + ((.0040 * G['body'] * smooth(0, .020, g)[None] * hi + u) * even_ * flat) * slow      # beside the parting the hair lies nearly flat and rises over some centimetres
    free = smooth(EYE_E[2] + .035, EYE_E[2] - .02, L[..., 2]); over = f - aim; L = L - nn * (np.minimum(over, 0) + np.maximum(over, 0) * (1 - free))[..., None] + nn * (u * free)[..., None]
    T = unit(np.gradient(L, axis=1)); B = np.cross(T, nn); ph = r.uniform(0, 6.3, (n, 2)); L = L + B * (rough * (np.sin(g[None] * 38 + ph[:, :1]) + .6 * np.sin(g[None] * 71 + ph[:, 1:])) * smooth(.01, .12, g)[None])[..., None]
    if wave: a = wave[0] * smooth(.02, .10, g)[None]; q = 6.283 * g[None] / wave[1] + 40 * p[:, :1] + 25 * p[:, 1:2] + r.normal(0, .5, (n, 1)); L = L + (B * np.sin(q)[..., None] + nn * .6 * (np.cos(q)[..., None] + 1)) * a[..., None]
    fl = G['end'] + .012 * smooth(H.mid[0] + .02, H.mid[0] - .05, p[:, 0]) + G['layers'] * (.6 * np.sin(p[:, 0] * 170 + 1) + .7 * np.sin(p[:, 1] * 210 + p[:, 2] * 90) + 2.2 * smooth(H.mid[0] + .02, H.mid[0] + .09, p[:, 0])) + r.normal(0, ends, n); h, m_ = H.off(L[:, 8:].reshape(-1, 3)); hit = (h < .004).reshape(n, -1) & (m_[:, 2] > .55).reshape(n, -1) & (L[:, 8:, 2] < 1.53) | (h < .0015).reshape(n, -1) & (L[:, 8:, 2] < 1.545); stop = (L[:, 8:, 2] < fl[:, None]) | hit; e = np.where(stop.any(1), stop.argmax(1) + 8, m - 1) * np.broadcast_to(share, (n,)); t = np.linspace(0, 1, 44)[None] * np.maximum(e, 1.2)[:, None]; a = np.minimum(t.astype(int), m - 2); b = (t - a)[..., None]; j = np.arange(n)[:, None]; L = L[j, a] * (1 - b) + L[j, a + 1] * b; h = H.off(L[:, 6:].reshape(-1, 3))[0]; G['told'] = G.get('told', []) + [h]; return L
def straight(H, r, h):
    """long hair combed down from a parting: guides first, then the cards between them"""
    h_ = h; K = Shell(H); G = combed(H, r, h, K); C = Cards(flow=.016); C.shell = K; C.bare = lambda p: smooth(.0034 * h_.get('seam', 1.), .0014 * h_.get('seam', 1.), np.abs(p[:, 1] - G['line'](p[:, 0]))) * smooth(G['whorl'][0] - .004, G['whorl'][0] + .004, p[:, 0]) * (p[:, 2] > EYE_E[2] + .04); line, whorl = G['line'], G['whorl']; X, Y = H.p[:, 0], H.p[:, 1]; body = G['body']; wave = h.get('wave'); off = np.abs(Y - line(X)) / (.35 + .65 * smooth(whorl[0] + .01, whorl[0] + .10, X)) + .05 * smooth(whorl[0] + .002, whorl[0] - .006, X); gap = h.get('gap', .0027); inside = smooth(.001, .007, H.in_)
    def lay(n, dens, up, wide, seg, col, layer, share=1., rough=.0010, thin=(1, .85), twist=.05, root=None, taper=0., sub=None, ends=.003, lit=1., look=0.):
        k = H.roots(r, n, dens) if root is None else None; L = between(H, r, K, G, k, up * body * (r.uniform(.75, 1.25, len(k) if root is None else len(root))), share(k) if callable(share) else share, rough, root, ends, wave, look); C.add(H, r, L, None, seg, wide, col, twist, thin, layer=layer, taper=taper, sub=sub, uneven=.6, lit=lit)
    lay(150, smooth(.006, .015, H.in_) * smooth(gap * .5 + .001, gap * .5 + .005, off), .0000, .0185, 8, 0, 0, ends=.006); lay(370, smooth(.003, .012, H.in_) * smooth(gap * .5 + .001, gap * .5 + .006, off), .0018, .0084, 10, (0, 1, 2), 1); lay(270, smooth(.006, .014, H.in_) * smooth(.003, .010, off), .0036, .0074, 10, (1, 2), 2, rough=.0008); lay(40, smooth(.012, .022, H.in_) * smooth(.006, .016, off), .0048, .0060, 9, 3, 3, rough=.0008, twist=.06)
    front = X[(H.in_ > .0005) & (np.abs(Y - G['part']) < .004)].max(); x = np.arange(whorl[0] - .002, front, .0015); e = np.repeat([-1., 1.], len(x)); x = np.tile(x, 2) + r.uniform(-.0007, .0007, len(x) * 2); wide_ = lambda x: gap * (.28 + 1.05 * smooth(whorl[0] + .01, front, x)); up_ = H.p[:, 2] > EYE_E[2] + .05; z = H.p[up_]; T = cKDTree(z[:, :2])
    def on(x, y): q = np.stack([x, y], 1); d, i = T.query(q); a = z[i].copy(); a[d < .002, :2] = q[d < .002]; return a
    q = on(x, line(x) + e * (wide_(x) * .5 + r.gamma(1.2, .00035, len(x)))); near_ = q[:, 0] > front - .008; lay(0, None, .0008, .0064, 10, (0, 0, 1), 1, root=q[~near_], twist=.03)      # both sides of the parting, root by root along the line
    k = r.integers(0, near_.sum(), h_.get('front', 80)); y = q[near_][k]; y = on(y[:, 0] + r.uniform(-.0015, .0015, len(k)), y[:, 1] + np.sign(y[:, 1] - line(y[:, 0])) * r.gamma(1.1, .0011 if len(k) < 100 else .0024, len(k))); lay(0, None, .0006, .0034, 7, (1, 2, 3), 1, root=y, twist=.05, sub=.32, rough=.0008, thin=(1, 1.7))      # at the forehead in wisps, or bare skin shows between the first broad card and the hairline
    n = 26; x = r.uniform(whorl[0] + .01, front - .003, n); e = r.choice([-1., 1.], n); t = np.linspace(0, 1, 7)[None]; l = r.uniform(.014, .030, n)[:, None]; bend = r.normal(0, .0015, n)[:, None]; a = np.stack([x[:, None] - l * t, line(x)[:, None] + e[:, None] * (-.0030 + .0085 * t ** 1.3) + bend * np.sin(3.1 * t), np.zeros((n, 7))], 2); a = on(*a.reshape(-1, 3).T[:2]).reshape(a.shape); a = a + K.at(a)[1] * (.0006 + .0022 * np.sin(3.1 * t))[..., None]; C.add(H, r, a, l[:, 0], 5, .0011, 3, .2, (1, .8), layer=3, sub=.10, lit=.6)      # single hairs that lie across it
    lay(120, inside * np.exp(-((X - whorl[0] - .002) ** 2 + (Y - line(X)) ** 2) / .021 ** 2) * smooth(gap * .4, gap * .4 + .001, off), .0008, .0130, 8, 0, 1, twist=.03, lit=.35); lay(26, inside * np.exp(-((X - whorl[0] - .001) ** 2 + (Y - line(X)) ** 2) / .006 ** 2), .0012, .0095, 9, (0, 0, 1), 1, twist=.03, look=.022, lit=.35)      # and over the whorl, where all ways part
    edge = smooth(-.002, .003, H.in_) * smooth(.014, .006, H.in_); lay(560, edge, .0010, .0028, 6, (1, 2, 3), 2, sub=.30, rough=.0012, thin=(1, 1.6)); fine = smooth(-.0060, .003, H.in_) ** 2 * smooth(.008, .002, H.in_) * smooth(.002, .005, off); lay(700, fine, .0002, .0022, 3, 3, 2, share=lambda k: (.016 + .07 * smooth(-.006, .003, H.in_[k])) / .40 * r.uniform(.6, 1.4, len(k)), sub=.14, rough=.0020, thin=(1, .7), lit=.7)      # the hairline: wisps of a few hairs, shorter and rarer outwards
    lay(6, smooth(.014, .03, H.in_) * smooth(.035, .055, off) * smooth(.9, .6, H.n[:, 2]), .0052, .0070, 11, 4, 3, rough=.0012, twist=.06); h = np.concatenate(G['told']); print('cards: %.2f %% inside skin or shirt, deepest %.1f mm; %d left out, folded back on themselves' % (100 * (h < 0).mean(), h.min() * 1000, C.bent)); thin_out(C, H, h_.get('most', 26600), lambda p: p[:, 0] < H.mid[0]); return C
def coils(H, r, h):
    """tight coils, grown out all round, shaped: longer on top"""
    C = Cards(); L0 = h.get('length', .050); z = H.p[:, 2]; hgt = smooth(EYE_E[2] - .045, EYE_E[2] + .085, z); back = smooth(H.mid[0] + .03, H.mid[0] - .06, H.p[:, 0]); tall = (h.get('side', .42) + (1 - h.get('side', .42)) * hgt) * smooth(-.002, .022, H.in_) ** .6; blob = lambda p: 1 + .10 * np.sin(p[:, 0] * 95 + p[:, 2] * 40) * np.sin(p[:, 1] * 88 + 1) + .06 * np.sin(p @ np.array([210, 160, 190.])); inside = smooth(.000, .006, H.in_)
    def layer(n, dens, share, wide, seg, col, twist, lean, curl, thin=(.8, 1.), lay=0, jit=.45, round_=.80):
        k = H.roots(r, n, dens); n = len(k); L = np.maximum(L0 * tall[k] * blob(H.p[k]) * share * r.uniform(.82, 1.12, n), .007); nn = H.n[k]; side = unit(np.cross(nn, unit(r.normal(0, 1, (n, 3))))); d0 = unit(nn * (1 - lean) + side * lean + r.normal(0, jit * .3, (n, 3))); out = unit(H.p[k] - H.mid)
        def way(p, d, t, g): return unit(d * .4 + out * (.7 - curl * t[:, None]) + side * (lean + curl * t[:, None] * 1.5) + UP * (-.10 - .25 * t[:, None]))
        q, g = grow(H, r, k, d0, L, .005, lambda g: np.minimum(.0015 + g * .35, .006), way, .55, None, .30); C.add(H, r, q, L, seg, wide, col, twist, thin, round_, layer=lay)
    def patches(n, dens, share, wide, lay, jit):      # curls seen from outside, laid over the locks like shingles that do not lie flat
        k = H.roots(r, n, dens); n = len(k); hgt = np.maximum(L0 * tall[k] * blob(H.p[k]) * share * r.uniform(.86, 1.12, n), .003); out = unit(H.p[k] - H.mid); nn = unit(H.n[k] * .7 + out * .3); c = H.p[k] + nn * hgt[:, None] - UP * (hgt * .12)[:, None]; a = unit(np.cross(nn, unit(r.normal(0, 1, (n, 3))))); a = unit(a + nn * r.normal(0, jit, n)[:, None]); w = np.minimum(wide * r.uniform(.75, 1.35, n), .010 + hgt * .7); t = np.linspace(-.5, .5, 5)[None, :, None]; q = c[:, None] + a[:, None] * t * w[:, None, None] - nn[:, None] * (t * w[:, None, None]) ** 2 / .024
        C.add(H, r, q, w, 2, w, 7, jit, (1, 1), .88, 0, lay, r.integers(0, 8, n))
    layer(420, inside * (1 + 1.2 * smooth(EYE_E[2] + .01, EYE_E[2] - .05, z)), .58, .020, 3, (6, 6, 5), .5, .85, .35, (.9, 1.), 0); layer(330, inside, .85, .014, 3, (6, 6), .9, .35, .75, (.9, 1.1), 1)
    patches(560, inside, .45, .025, 1, .35); patches(760, inside, .70, .022, 2, .75); patches(1250, inside, .92, .0165, 3, 1.15); layer(60, inside, .98, .007, 4, 6, 1.0, .15, .8, (.8, 1.1), 3)
    edge = smooth(-.002, .001, H.in_) * smooth(.014, .006, H.in_); patches(170, edge, .35, .012, 2, .3); layer(120, edge, .45, .008, 2, (5, 6), .7, .75, .6, (1, .9), 3); down_ = smooth(-.0075, .003, H.in_) ** 2 * smooth(.012, .005, H.in_); k = H.roots(r, 620, down_); nn = H.n[k]; a = unit(np.cross(nn, unit(r.normal(0, 1, (len(k), 3))))); a = unit(a - .5 * UP + .25 * nn); t = np.linspace(0, 1, 5)[None, :, None]; l = r.uniform(.006, .011, len(k))[:, None, None]; C.add(H, r, H.p[k][:, None] + nn[:, None] * .0006 + a[:, None] * t * l + unit(np.cross(a, nn))[:, None] * t * t * l * r.normal(0, .5, len(k))[:, None, None], l[:, 0, 0], 2, .0026, 3, .3, (1, .6), .8, 1., 2, lit=.35); return C      # fine short hairs tie the edge to the skin
def fade(H, r, h, tops=True):
    """short, longer on top and pushed to one side, the sides run out to nothing over the ears and in the nape"""
    C = Cards(); whorl = np.array([H.mid[0] - .050, -.010, 0]); L0 = h.get('length', .042); z = H.p[:, 2]; low = EYE_E[2] + h.get('low', .018); u = np.clip((z - low - .012 * smooth(H.mid[0], H.mid[0] - .08, H.p[:, 0]) * -1) / .058, 0, 1.); top = smooth(.72, 1., u) * smooth(.004, .012, H.in_) * smooth(.80, .30, np.abs(H.p[:, 1]) / .085); inside = smooth(.000, .005, H.in_); sideL = .003 + .016 * u ** 1.4
    def layer(n, dens, L, lie, wide, seg, col, twist, sweep, thin=(1, .6), lay=0, high=.004, jit=.16, lit=1., uneven=1., whirl=1.):
        k = H.roots(r, n, dens); n = len(k); l = L[k] * (r.uniform(.42, 1.28, n) if lay else r.uniform(.8, 1.15, n)); nn = H.n[k]; d = np.stack([np.full(n, sweep[0]), sweep[1] + 0 * l, np.full(n, sweep[2])], 1); a = H.p[k] - whorl; a[:, 2] = 0; b = smooth(.050, .012, np.linalg.norm(a, axis=1))[:, None] * (H.p[k, 2:] > EYE_E[2] + .05) * whirl; a = unit(a + 1e-6); d = unit(d) * (1 - b) + unit(a + np.cross(UP, a) * 1.1) * b; d = d + r.normal(0, jit, (n, 3)); d = unit(d - nn * (d * nn).sum(1, keepdims=True)); d0 = unit(d * lie + nn * (1 - lie))
        def way(p, dd, t, g): h_, m = H.off(p); e = unit(d - m * (d * m).sum(1, keepdims=True)); return unit(e + m * (1 - lie) * (1 - 1.3 * t[:, None]) - UP * .15 * t[:, None])
        q, g = grow(H, r, k, d0, l, max(.002, l.max() / 14), lambda g: .0006 + high * smooth(0, .012, g), way, .6, None, .10); C.add(H, r, q, l, seg, wide if np.isscalar(wide) else wide[k], col, twist, thin, uneven=uneven, layer=lay, lit=lit * (1 - .7 * np.exp(-(np.linalg.norm((H.p[k] - whorl)[:, :2], axis=1) / .011) ** 2)))      # in the middle of the whorl one looks down between the hairs
    sides = inside * (1 - top) * smooth(.22, .72, u); layer(1300, sides, .006 + .012 * u ** 1.4, .92, .0022 + .0052 * smooth(.35, .85, u), 2, 3, .15, (-.55, 0, -.75), (1, .7), 0, .0008, .10, lit=.45); layer(700, sides * smooth(.3, .6, u), sideL * 1.25, .74, .0065, 3, (5, 1), .35, (-.6, 0, -.6), (1, .8), 1, .003)
    front = smooth(H.mid[0] - .02, H.mid[0] + .07, H.p[:, 0]); T = L0 * (.72 + .28 * front)
    if tops: layer(380, top, T * .75, .82, .0090, 4, (0, 0, 1), .25, (.25, -.75, 0), (1, .9), 0, .004); layer(860, top, T, .62, .0043, 3, (1, 2), .30, (.42, -.62, 0), (1, .9), 1, .009, .15, uneven=1.6); layer(820, top, T * 1.1, .54, .0035, 4, (3, 2, 3), .40, (.5, -.55, 0), (1, .9), 2, .011, .17, uneven=1.7); layer(50, top, T * 1.05, .60, .007, 5, 3, .3, (.5, -.55, 0), (1, .8), 3, .010, .15)
    mid = np.exp(-((H.p[:, 0] - whorl[0] + .003) ** 2 + (H.p[:, 1] - whorl[1] - .005) ** 2) / .0085 ** 2) * (z > EYE_E[2] + .05); layer(46, mid, T * .55, .84, .0052, 3, (0, 1), .3, (.42, -.62, 0), (1, .8), 1, .004, .22, whirl=0.)      # and a few that cross the middle of the whorl, where the others leave the skin bare
    edge = smooth(-.001, .002, H.in_) * smooth(.012, .005, H.in_) * smooth(.8, 1., u); layer(130, edge, np.full(len(z), .013), .72, .008, 3, (5, 3), .3, (.1, -.4, .3), (1, .6), 3, .003, .3); return C
def cropped(H, r, h):
    """the cards of the short cut: sides as in fade, on top the same locks as in strands.py, so that nothing moves where one gives way to the other"""
    import strands; C = fade(H, r, h, False); strands.fade(H, H.c['rng']('strands'), h, strands.Out()); G, P, flat = H.tufts; far = lambda q: np.linalg.norm(np.diff(q, axis=1), axis=2).sum(1); o = r.permutation(len(P)); lock, base = o[~flat[o]][:1300], o[flat[o]][:380]
    for q, wide, col, lay, twist in ((G, .0095, (0, 0, 1), 0, .12), (P[base], .0060, (0, 1), 0, .12), (P[lock[:600]], .0046, (1, 2), 1, .20), (P[lock[600:]], .0036, (3, 2, 3), 2, .24)): C.add(H, r, q, far(q), 4, wide, col, twist, (1, .55), uneven=1.2, layer=lay)
    return C
STYLES = dict(straight=straight, coils=coils, fade=cropped)      # and those of styles.py: main
def light(C, H):
    """a grid of how much hair there is (its own surface in a cube of 4 mm) and the light that comes through it"""
    G = .004; q = C.lod[0]; pts, w = [], []; cover = np.array([.86, .62, .58, .34, .07, .6, .7, .6])
    for c in q:
        P = c['P']; seg = np.linalg.norm(np.diff(P, axis=1), axis=2); mid = (P[:, 1:] + P[:, :-1]) / 2
        for f in (-.3, 0, .3): Wm = (c['W'][:, 1:] + c['W'][:, :-1]) / 2; ww = (c['w'][:, 1:] + c['w'][:, :-1]) / 2; pts.append((mid + Wm * ww * 2 * f).reshape(-1, 3)); w.append((seg * ww[..., 0] * 2 / 3 * cover[c['col']][:, None]).ravel())
    pts = np.concatenate(pts); w = np.concatenate(w); lo = pts.min(0) - .03; n = np.ceil((pts.max(0) + .03 - lo) / G).astype(int) + 1; D = np.zeros(n); np.add.at(D, tuple(((pts - lo) / G).astype(int).T), w / G ** 3); from scipy.ndimage import gaussian_filter; D = gaussian_filter(D, .8); a = np.arange(48) + .5; z = 1 - 2 * a / 48; ph = a * 2.399963; dirs = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1)
    def through(p, nn, skull=True):
        tau = np.zeros((len(p), 48))
        for j in range(1, 13): s = p[:, None] + dirs[None] * (.0045 * j); i = ((s - lo) / G).astype(int); ok = ((i >= 0) & (i < n)).all(2); i = np.clip(i, 0, n - 1); tau += D[i[..., 0], i[..., 1], i[..., 2]] * ok * .0045 * .5      # half of the cards' surface stands across a ray
        t = np.exp(-tau); c = nn @ dirs.T
        if skull: t = t * smooth(-.25, .15, c)
        return t, c
    return through
def thin_out(C, H, most, where):
    """no more than so many triangles near by: cards that others hide go first, sooner those whose root lies where 'where' says"""
    count = lambda: sum(q['P'].shape[0] * (q['P'].shape[1] - 1) * 2 for q in C.lod[0]); gone = 0
    while count() > most:
        through = light(C, H); seen = []
        for j, q in enumerate(C.lod[0]):
            P = q['P']; h, n = H.off(P.reshape(-1, 3)); t, c = through(P.reshape(-1, 3), n); v = (t * np.maximum(c, 0) ** 2).sum(1) / (np.maximum(c, 0) ** 2).sum(1); v = v.reshape(P.shape[:2])[:, 1:].max(1) + .12 * ~where(P[:, 0]) + 9. * (q['layer'] > 2); seen += [(a, j, k) for k, a in enumerate(v)]
        seen.sort(); left = count() - most; out = [[] for _ in C.lod[0]]; n = 0
        for a, j, k in seen:
            if left <= 0 or n >= 40: break      # a few at a time: what hid behind them is seen a little more then
            out[j].append(k); left -= (C.lod[0][j]['P'].shape[1] - 1) * 2; n += 1; last = a
        for q, k in zip(C.lod[0], out):
            keep = np.setdiff1d(np.arange(len(q['P'])), k)
            for e in 'P T W w u col seed flip len at lit'.split(): q[e] = q[e][keep]
        gone += n
    if gone: print('%d hidden cards left out, the last of them got %.0f %% of the light' % (gone, 100 * last))
def flows(C, H):
    """the direction of the hair and the way out, evened over the neighbours: light runs over a head of straight hair as one band, and broke up on every single card"""
    P = np.concatenate([q['P'].reshape(-1, 3) for q in C.lod[0] if q['col'][0] != 4]); T = np.concatenate([q['T'].reshape(-1, 3) for q in C.lod[0] if q['col'][0] != 4]); k = np.random.default_rng(4).permutation(len(P))[:len(P) // 7]; P, T = P[k], T[k]      # one in seven: the nearest of all lie within millimetres and even out nothing
    tree = cKDTree(P); h, n = C.shell.at(P) if C.shell else H.off(P); n = unit(n * .8 + unit((P - H.mid) * [1, 1, .4]) * .2)
    def even(p, t):      # c: how far the neighbours agree; over the whorl they do not, and each keeps its own way
        d, i = tree.query(p.reshape(-1, 3), k=48); t0 = t.reshape(-1, 3); w = np.exp(-.5 * (d / C.flow) ** 2) * np.maximum((T[i] * t0[:, None]).sum(2), 0) ** 2 + 1e-9; a = (T[i] * w[..., None]).sum(1); c = smooth(.80, .97, np.linalg.norm((T[i] * np.exp(-.5 * (d / C.flow) ** 2)[..., None]).sum(1), axis=1) / np.exp(-.5 * (d / C.flow) ** 2).sum(1))[:, None]; a = unit(a); c = c * smooth(.75, .95, (a * t0).sum(1))[:, None]; m = unit((n[i] * w[..., None]).sum(1)); return unit(t0 * (1 - .88 * c) + a * .88 * c).reshape(t.shape), m.reshape(t.shape)
    return even
def write(path, C, H, c):
    h = c.get('hair', {}); through = light(C, H); col = np.array(HAIR[h.get('colour', 'brown')]); tip = np.array(h['tip']) if 'tip' in h else col ** .93 * np.array([1.12, 1.03, .93]); even = flows(C, H) if C.flow else None; raw = [struct.pack('<4sI', b'HAIR', 1), np.array([*col * .82, *tip * 1.06, {'salt': .45, 'greying': .16}.get(h.get('colour'), h.get('grey', 0))], '<f4').tobytes()]; told = []
    for l in range(3):
        V, I, count = [], [], 0
        for q in C.lod[l]:
            P, T, W, w, u = (q[k] for k in 'PTWwu'); n, m = P.shape[:2]; flip = q['flip'][:, None]; c0 = (q['col'] / 8)[:, None]; a, b = c0 + .125 * (.02 + .96 * flip), c0 + .125 * (.98 - .96 * flip)
            if q['sub']: a = c0 + .125 * (.06 + (.88 - q['sub']) * q['at'][:, None]); b = a + .125 * q['sub']      # a wisp takes only a few strands of the picture
            e = np.stack([P - W * w, P + W * w], 2); h_, out = H.off(P.reshape(-1, 3)); out = out.reshape(P.shape); ball = unit(P - H.mid - np.array([0, 0, 0])); far = smooth(.0, .02, h_).reshape(n, m)[..., None]; vol = unit(out * (1 - .5 * far) + ball * .5 * far)
            if m > 6:      # the gleam follows the sweep of the hair, not every dent over an ear
                for _ in range(3): T = unit(T + .5 * (T[:, np.maximum(np.arange(m) - 1, 0)] + T[:, np.minimum(np.arange(m) + 1, m - 1)]))
            if even: T, vol = even(P, T)
            N0 = np.cross(W, T); N0 *= np.sign((N0 * vol).sum(2, keepdims=True) + 1e-9); N = unit(N0 * (1 - (.94 if even else q['round'])) + vol * (.94 if even else q['round']))[:, :, None] + np.stack([-W, W], 2) * (.08 if even else .22); N = unit(N); d = np.zeros((n, m, 2), VT); d['p'] = e; d['n'] = packn(N.reshape(-1, 3)).reshape(n, m, 2); d['t'] = packn(np.repeat(T, 2, axis=1).reshape(-1, 3) if 0 else np.stack([T, T], 2).reshape(-1, 3)).reshape(n, m, 2)
            d['uv'][..., 0] = np.round(np.stack([np.broadcast_to(a, (n, m)), np.broadcast_to(b, (n, m))], 2) * 65535); d['uv'][..., 1] = np.round(np.clip(u[..., None] * .985 + .008, 0, 1) * 65535); t, cs = through(P.reshape(-1, 3), vol.reshape(-1, 3)); ao = (t * np.maximum(.35 + .65 * cs, 0)).sum(1) / np.maximum(.35 + .65 * cs, 0).sum(1); deep = (t * np.maximum(cs, 0) ** 4).sum(1) / (np.maximum(cs, 0) ** 4).sum(1)
            d['x'][..., 0] = KIND; d['x'][..., 1] = np.round(np.clip(ao / .9, 0, 1) * 255).reshape(n, m)[..., None]; d['x'][..., 2] = np.round(np.clip(deep * (q['lit'][:, None] + (1 - q['lit'][:, None]) * smooth(.05, .30, u * q['len'][:, None])).ravel(), 0, 1) * 255).reshape(n, m)[..., None]; d['x'][..., 3] = q['seed'][:, None, None]
            f = smooth(1.535, 1.43, P[..., 2]) * .55; d['b'][..., 0] = ID['head']; d['b'][..., 1] = ID['neck_01']; d['b'][..., 2] = ID['spine_03']; w1 = np.round(255 * f * .45).astype(int); w2 = np.round(255 * f * .55).astype(int); d['w'][..., 0] = (255 - w1 - w2)[..., None]; d['w'][..., 1] = w1[..., None]; d['w'][..., 2] = w2[..., None]
            j = np.arange(n * m * 2).reshape(n, m, 2) + count; quad = np.stack([j[:, :-1, 0], j[:, :-1, 1], j[:, 1:, 1], j[:, :-1, 0], j[:, 1:, 1], j[:, 1:, 0]], 2); V.append(d.reshape(-1)); I.append((q['layer'], quad.reshape(-1, 3))); count += n * m * 2
        V = np.concatenate(V); I = np.concatenate([t for _, t in sorted(I, key=lambda q: -q[0])]); v, t, solid, _ = H.R[l]; t = t[:solid]; p = v['p'].astype(float); k = np.zeros_like(p); a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); [np.add.at(k, t[:, e], a) for e in range(3)]; k = unit(k); s = np.ones(len(p)); z = p[:, 2] > 1.42; tt, cs = through(p[z] + k[z] * .002, k[z]); cs = np.maximum(cs, 0); s[z] = (tt * cs).sum(1) / np.maximum((smooth(-.25, .15, k[z] @ np.eye(3)[2])[:, None] * 0 + cs * smooth(-.25, .15, cs)).sum(1), 1e-6); s[z] *= 1 - (.42 * smooth(.001, .010, H.in_[H.skin.query(p[z])[1]]) if C.shell else 0); s[z] = np.maximum(s[z], .80 * C.bare(p[z])) if C.bare else s[z]      # in the parting the light falls straight in; skin between hairs lies deeper than the grid of 4 mm can see
        raw += [struct.pack('<III', len(V), I.size, len(s)), V.tobytes(), I.astype('<u4').tobytes(), np.round(np.clip(s, 0, 1) * 255).astype('u1').tobytes() + bytes(-len(s) % 4)]; told.append(len(I))
    raw = b''.join(raw); a = np.frombuffer(raw + bytes(-len(raw) % 36), np.uint8).reshape(-1, 36); q = a.copy(); q[1:] -= a[:-1]; open(path + '.new', 'wb').write(struct.pack('<II', a.size, 36) + zlib.compress(q.T.tobytes(), 9)); os.replace(path + '.new', path); print(path, 'triangles', told, os.path.getsize(path) // 1024, 'KB')
def tops():
    """the walker's shirts as clouds, for hair that reaches the shoulders"""
    import mend; from bodies import normals; a = bytearray(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/person/body.bin'), 'rb').read()); P = mend.parts_of(a, 4); out = []
    for k in ('top_summer', 'top_autumn'):
        d, t = P[k][0]; t = t[(d['p'][t][:, :, 2] > 1.25).all(1)]; q = mend.cloud(d['p'].astype(float), t, 40000); out.append((q[0], q[1]))
    return out
def main(at, *names):
    from gnm_shape import controls
    if not names: sheet(at + '/hair_s.png'); names = [n for n in open(at + '/people.txt').read().split()]
    import styles; STYLES.update({k: (lambda H, r, h, k=k: styles.cards(H, r, h, k)) for k in styles.STYLES}); T = tops()
    for n in names:
        c = controls(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'faces', n + '.json')); h = c.get('hair', {})
        if h.get('style') not in STYLES: continue
        H = Head(at, n, c, T); write('%s/%s_hair.bin' % (at, n), STYLES[h['style']](H, c['rng']('hair cards'), h), H, c)
if __name__ == '__main__': main(*sys.argv[1:])
