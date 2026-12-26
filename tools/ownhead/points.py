#!/usr/bin/env python3
"""From what was learnt about the errors of the net GLR (Google, Apache 2.0) to the table that marks.py puts into the model: its points on the packed mesh, their partners on the other side, mean error, own and shared spread by turn of the head.
usage: points.py MODEL.bin GNM.npz METADATA.json USE.npy LEARNT.pkl[:KIND]... OUT.npz [--drawn SHIFT.npz]
GNM.npz: Google's head model 3.0 (its corners are those of 4.0); METADATA.json: what lies beside the net's weights: which corner each of its 729 points is; USE.npy: which of them take part (the skin that turns with the head, 552: no teeth, tongue, eyes, neck).
LEARNT.pkl: (turn, kind) -> mug n x 3 mean error along the axes of the head, metres; d, L variance and shared part along the picture, in measures of the net's own sigma; floor. turn: front (to 20 degrees), half (to 55), profile, learnt on heads turned to their own right; without a profile, half serves for all beyond 20. Several files: of each turn the first that has it. KIND: gl unless said.
Learnt on made-up heads only. --drawn: heads that were drawn with a narrower skull than the model has (tools/person/own/lab, truth.py): for measuring there, never for the page."""
import gzip, json, pickle, sys, numpy as np, marks
def nearest(p, a, b, c):      # of many triangles the closest place to p: shares, distance
    ab, ac, e = b - a, c - a, 1e-30; dot = lambda x, y: (x * y).sum(1); d1, d2, d3, d4, d5, d6 = (dot(x, p - q) for q in (a, b, c) for x in (ab, ac)); va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2; w = np.stack([va, vb, vc], 1) / np.maximum(va + vb + vc, e)[:, None]; o = 0 * d1
    for on, x in (((va <= 0) & (d4 >= d3) & (d5 >= d6), lambda k=(d4 - d3) / np.maximum(d4 - d3 + d5 - d6, e): (o, 1 - k, k)), ((vb <= 0) & (d2 >= 0) & (d6 <= 0), lambda k=d2 / np.maximum(d2 - d6, e): (1 - k, o, k)), ((vc <= 0) & (d1 >= 0) & (d3 <= 0), lambda k=d1 / np.maximum(d1 - d3, e): (1 - k, k, o)), ((d6 >= 0) & (d5 <= d6), lambda: (o, o, o + 1)), ((d3 >= 0) & (d4 <= d3), lambda: (o, o + 1, o)), ((d1 <= 0) & (d2 <= 0), lambda: (o + 1, o, o))): w[on] = np.stack(x(), 1)[on]
    return w, np.linalg.norm(w[:, :1] * a + w[:, 1:2] * b + w[:, 2:] * c - p, axis=1)
if __name__ == '__main__':
    A = sys.argv[1:]; drawn = np.load(A.pop(A.index('--drawn') + 1))['gl'] if '--drawn' in A else None; A = [a for a in A if a != '--drawn']; model, gnm, meta, use, *learnt, out = A; M = {k: v[0] for k, v in marks.unbox(gzip.open(model).read()).items()}; G = np.load(gnm); use = np.load(use); I = np.array(json.load(open(meta))['signatures'][0]['tasks'][0]['landmarks']['landmark_indices'])[use]
    P, V = M['V0'].astype(float), G['template_vertex_positions'].astype(float); T = M['cid'][M['T']].astype(int); t, b = [], []
    for p in V[I]:
        q = np.linalg.norm(P - p, axis=1); i = q.argmin()
        if q[i] < 1e-6: t.append([i] * 3); b.append([1, 0, 0])
        else: w, q = nearest(p, *(P[T[:, k]] for k in range(3))); i = q.argmin(); t.append(T[i]); b.append(w[i])
    t, b = np.array(t), np.array(b, float); off = V[I] - np.einsum('nkj,nk->nj', P[t], b); print('%d points, %d of them corners of the packed mesh, the farthest %.2f mm from it' % (len(I), (b.max(1) == 1).sum(), np.linalg.norm(off, axis=1).max() * 1000))
    where = {v: i for i, v in enumerate(I)}; mir = np.array([where[G['mirror_indices'][v]] for v in I]); E = {}
    for f in learnt: f, kind = (f.split(':') + ['gl'])[:2]; E.update({s: e for (s, k), e in pickle.load(open(f, 'rb')).items() if k == kind and s not in E})
    mu, dg, L = [], [], []; flip = np.array([-1, 1, 1.])
    turns = [(s, t) for s, t in (('front', 20), ('half', 55), ('profile', 180)) if s in E]
    for s, _ in turns: e = E[s]; m = e['mug'] + (0 if drawn is None else drawn[use]); mu.append((m[mir] * flip) + off); dg.append(e['d'].reshape(-1, 2)[mir]); L.append(e['L'].reshape(-1, len(I), 2)[:, mir] * flip[:2]); assert e['own']; print(s, 'learnt from', e['n'], 'pictures; mean error %.2f mm' % (np.linalg.norm(m, axis=1).mean() * 1000))
    np.savez(out, t=t, b=b, mir=mir, pick=np.nonzero(use)[0], told=len(use), till=np.radians([t for _, t in turns[:-1]] + [180]), mu=np.array(mu), dg=np.array(dg), L=np.array(L), least=E['front']['floor'])
