#!/usr/bin/env python3
"""What lies under an open jacket, and the knees of trousers (assets/person/cast.bin; run after assemble_cast.py and mend.py, twice does the same as once).
Under a jacket the arm in its sleeve and most of the shirt are never seen, but come through the cloth when an elbow bends. Every body gets two more parts, handsunder and topunder: what is left of hands_summer and top_summer
without the triangles that the jacket covers, up to a few centimetres inside its edges. The engine draws them instead whenever somebody has a jacket on.
The cloth of long trousers went from the bones of the thigh to those of the shank within a few centimetres and knotted in the hollow of a bent knee: here that takes the length of a hand, up and down.
usage: under.py [look]      look: writes nothing; tells how much of skin and shirt comes through the jacket over all poses, before and after"""
import os, sys, struct, zlib, numpy as np
from scipy.spatial import cKDTree
from bodies import ROOT, CORNER, NAMES, body, normals
from skeleton import ID, PARENT
from mend import welded, cloud, step, put
EDGE = dict(topunder=.045, handsunder=.055)      # metres inside the edge of the jacket up to which the layer beneath stays
def rim(p, t):
    """points a few millimetres apart on the open edges of a mesh; hem() turns the cloth in there, so these lie a little inside"""
    s = welded(p)[t]; e = np.sort(np.concatenate([s[:, [0, 1]], s[:, [1, 2]], s[:, [2, 0]]]), 1); at = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); _, i, n = np.unique(e, axis=0, return_index=True, return_counts=True); a = at[i[n == 1]]; f = np.linspace(0, 1, 5)[None, :, None]; return (p[a[:, 0]][:, None] * (1 - f) + p[a[:, 1]][:, None] * f).reshape(-1, 3)
def covered(d, jacket, inside):
    """for every corner: does the jacket lie over it, further than that from its edge"""
    p = d['p'].astype(float); jd, jt = jacket; jp = jd['p'].astype(float); q, n, _, _ = cloud(jp, jt, 160000); far, i = cKDTree(q).query(p, k=12); out = ((q[i] - p[:, None]) * normals(d)[:, None]).sum(2); side = np.sqrt(np.maximum(far ** 2 - out ** 2, 0)); over = ((out > -.012) & (out < .060) & (side < .016)).any(1); return over & (cKDTree(rim(jp, jt)).query(p)[0] > inside)
def left(d, t, gone):
    t = t[~gone[t].all(1)]; use = np.unique(t); to = np.zeros(len(d), int); to[use] = np.arange(len(use)); return d[use].copy(), to[t]
def knees(J, d):
    """weights by the place along the leg: half way at the knee, wholly thigh or shank a hand's breadth from it"""
    p = d['p'].astype(float); b, w = d['b'].copy(), d['w'].astype(float); many = 0
    for s in '_l', '_r':
        th, ca, tw = ID['thigh' + s], ID['calf' + s], [k for n, k in ID.items() if n in ('thigh_twist' + s, 'calf_twist' + s)]; K = J[ca]; h = p[:, 2] - K[2]; of = np.where((b == th) | (b == ca), w, 0).sum(1); m = (of > 1) & (np.abs(h) < .16); k = step(.115, -.115, h)
        a = np.nonzero(m)[0]; other = np.where((b[a] == th) | (b[a] == ca), 0, w[a]); o = np.argsort(-other, 1)[:, :2]; r = np.arange(len(a))[:, None]; b[a] = np.concatenate([np.full((len(a), 1), th), np.full((len(a), 1), ca), b[a][r, o]], 1); w[a] = np.concatenate([(of[a] * (1 - k[a]))[:, None], (of[a] * k[a])[:, None], other[r, o]], 1); many += len(a)
    w = w / w.sum(1, keepdims=True) * 255; q = np.floor(w); rest = (255 - q.sum(1)).astype(int); order = np.argsort(q - w, 1)
    for e in range(4): q[np.arange(len(q)), order[:, e]] += rest > e
    d = d.copy(); d['b'], d['w'] = b, q.astype(np.uint8); return d, many
def pieces(J, up, P):
    """-> the parts as they shall be written: name -> (layer, kind, [(corners, triangles)...])"""
    out = {n: (p['layer'], p['kind'], [(d.copy(), t) for d, t in p['r']]) for n, p in P.items() if n not in EDGE}; told = []
    for n, src in (('topunder', 'top_summer'), ('handsunder', 'hands_summer')):
        if 'jacket' not in P: continue
        r = [left(d, t, covered(d, P['jacket']['r'][0], EDGE[n])) for d, t in P[src]['r']]; out[n] = (P[src]['layer'], P[src]['kind'], r); told.append('%s keeps %d of %d triangles' % (src, len(r[0][1]), len(P[src]['r'][0][1])))
    return out, told
def pack(J, up, parts):
    raw = [struct.pack('<HH', len(parts), len(J))] + [struct.pack('<3fh', *J[k], up[k]) for k in range(len(J))]
    for n, (layer, kind, r) in parts.items(): raw += [bytes([len(n)]), n.encode(), bytes([layer, kind, len(r)])] + [struct.pack('<II', len(d), t.size) for d, t in r]; raw += [x for d, t in r for x in (d.tobytes(), t.astype('<u4').tobytes())]
    return b''.join(raw)
def bend(J, d, G, hip):
    """corners as the bones take them. G: world rotations, hip: where the pelvis is"""
    P = J.copy(); P[0] = hip
    for b, p in enumerate(PARENT):
        if p >= 0: P[b] = P[p] + G[p] @ (J[b] - J[p])
    v = d['p'].astype(float); w = d['w'] / 255.; o = np.zeros_like(v)
    for e in range(4): b = d['b'][:, e]; o += w[:, e:e + 1] * (np.einsum('nij,nj->ni', G[b], v - J[b]) + P[b])
    return o
def shows(J, under, over, G, hip):
    """share of the layer beneath that stands out of the jacket in this pose, and by how much at most (mm)"""
    (ud, ut), (jd, jt) = under, over; q, n, _, _ = cloud(bend(J, jd, G, hip), jt, 40000); p, pn, _, _ = cloud(bend(J, ud, G, hip), ut, 9000); far, i = cKDTree(q).query(p, k=6); side = pn * 1.; h = ((p[:, None] - q[i]) * n[i]).sum(2); lat = np.sqrt(np.maximum(far ** 2 - h ** 2, 0)); m = (lat < .006) & ((n[i] * side[:, None]).sum(2) > .3) & (h > .0005) & (h < .05); out = m.any(1); return out.mean() * len(ut), (1000 * np.where(m, h, 0).max() if out.any() else 0)
if __name__ == '__main__':
    look = sys.argv[1:] == ['look']; d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes(); people, pics = struct.unpack_from('<HH', raw, 4); o = 8
    for _ in range(pics): o += 1 + raw[o]
    new = [raw[:o]]; clips = []
    if look:
        import poses; clips = [(c['name'], *poses.world(c)) for f in ('clips.bin', 'clips_people.bin') for c in poses.read(ROOT + '/' + f) if not c['name'].startswith('raw')]
    for k in range(people):
        l, = struct.unpack_from('<I', raw, o); head, (J, up, P) = raw[o + 4:o + 8], body(raw, o + 8); o += 4 + l; parts, told = pieces(J, up, P); n_ = 0
        for n in ('legs', 'legswide', 'legsfit'):
            if n in parts: a = [knees(J, x) for x, _ in parts[n][2]]; n_ += a[0][1]; parts[n] = (*parts[n][:2], [(x, t) for (x, _), (_, t) in zip(a, parts[n][2])])
        print('%-7s' % NAMES[k + 1], '; '.join(told), '; knees: %d corners' % n_); b = head + pack(J, up, parts); new += [struct.pack('<I', len(b)), b]
        for src, n in (('hands_summer', 'handsunder'), ('top_summer', 'topunder')) if look else ():
            was, now = [], []
            for name, G, hip in clips:
                for q in range(0, len(G), max(1, len(G) // 3)): was.append((*shows(J, parts[src][2][0], parts['jacket'][2][0], G[q], hip[q]), name)); now.append((*shows(J, parts[n][2][0], parts['jacket'][2][0], G[q], hip[q]), name))
            for what, a in (('before', was), ('now', now)): m = max(a); print('   %-12s %-6s out of the jacket in %d of %d poses, worst: %d triangles, %.0f mm (%s)' % (src, what, sum(x[0] > .5 for x in a), len(a), m[0], m[1], m[2]))
    if not look: raw = b''.join(new); raw += bytes(-len(raw) % st); q = np.frombuffer(raw, np.uint8).reshape(-1, st); q = np.diff(q, axis=0, prepend=np.zeros((1, st), np.uint8)); put(ROOT + '/cast.bin', struct.pack('<II', len(raw), st) + zlib.compress(q.T.tobytes(), 9))
