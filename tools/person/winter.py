#!/usr/bin/env python3
"""Winter coats for the crowd: adds three parts to every body of assets/person/cast.bin, made of what is there already (assemble_cast.py, mend.py and under.py come before it). A second run makes them anew.
coatlong    the pullover of autumn, wider, its trunk drawn down over the thighs in one piece, wrists let out. The engine makes a wool coat, a parka or a long quilted coat of it (person.frag: greatcoat)
coatlapel   the two lapels of the wool coat, laid on its chest
coathood    the hood of the parka: that of the sweatshirt, larger, with a rim of fur
In the corners of coatlong u is how much of the sleeve a place belongs to (.02 to .22) and v how high it lies against the throat (.05 + .40 * (z - throat + 1)); on the other two v is .02.
usage: winter.py [length in metres over the knee, .05]"""
import sys, struct, zlib, numpy as np
from scipy.spatial import cKDTree
from bodies import ROOT, CORNER, NAMES, body, normals
from skeleton import ID
from mend import cloud, step, put, facing
from under import dense, sparse, links, pack
A = [k for n, k in ID.items() if n.startswith(('upperarm', 'lowerarm', 'hand'))]
def ease(x): return step(0, 1, x)
def pn(n): n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = np.round(n * 511).astype(int) & 1023; return (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20).astype('<u4')
def ring(a, r, q, wide=.30):
    """radius in the directions q out of scattered ones, even over the angle"""
    k = np.exp(-(((q[:, None] - a[None] + np.pi) % (2 * np.pi) - np.pi) / wide) ** 2) + 1e-12; return (k * r).sum(1) / k.sum(1)
def table(p, c, zs, wide, dz):
    q = np.linspace(-np.pi, np.pi, 48, endpoint=False); a = np.arctan2(p[:, 1], p[:, 0] - c); r = np.hypot(p[:, 1], p[:, 0] - c); out = []
    for z in zs: m = np.abs(p[:, 2] - z) < dz; out.append(ring(a[m], r[m], q, wide) if m.sum() > 7 else np.full(48, np.nan))
    out = np.array(out); ok = np.isfinite(out[:, 0]); return q, np.array([np.interp(zs, zs[ok], out[ok, k]) for k in range(48)]).T
def look(q, R, zs, a, z):
    x = (a + np.pi) / (2 * np.pi) * 48; i = np.floor(x).astype(int); f = x - i; y = np.interp(z, zs, np.arange(len(zs))); j = np.minimum(np.floor(y).astype(int), len(zs) - 2); g = y - j; T = lambda j_, i_: R[j_, i_ % 48]
    return (T(j, i) * (1 - f) + T(j, i + 1) * f) * (1 - g) + (T(j + 1, i) * (1 - f) + T(j + 1, i + 1) * f) * g
def make(J, P, over):
    hip, knee, c = J[ID['thigh_l']][2], J[ID['calf_l']][2], J[ID['pelvis']][0] - .005; z0 = hip + .175; zs = z0 + .06; end = knee + over; B = len(J); old = P['coat']['r'][0][0]; op = old['p'].astype(float); low = op[op[:, 2] < z0 - .02]; zz = np.linspace(end - .02, z0, 16); Q, R = table(low, c, zz, .20, .03)
    strap = cKDTree(P['bag_autumn']['r'][0][0]['p'].astype(float)); ls = []; throat = None
    for lod, (d, t) in enumerate(P['top_autumn']['r']):
        d = d.copy(); p = d['p'].astype(float); s, e = links(p, t); W = dense(d, B); arm = W[:, A].sum(1); n = facing(p, t, s)
        for g in ('_l', '_r'):      # across() of more.py: on sleeves square to the arm
            b, h = J[ID['lowerarm' + g]], J[ID['hand' + g]]; k = np.clip(W[:, [ID[x + g] for x in ('lowerarm', 'lowerarm_twist', 'hand')]].sum(1), 0, 1)[:, None]; D = (h - b) / np.linalg.norm(h - b); r = p - b - np.outer((p - b) @ D, D); r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9); r *= np.sign((r * n).sum(1, keepdims=True) + .3); n = n * (1 - k) + r * k
        lie = ease((strap.query(p)[0] - .012) / .045); v = p + n * (.004 + .009 * lie)[:, None]
        for g in ('_l', '_r'):      # the ribbed cuff let out: a straight sleeve
            b, h = J[ID['lowerarm' + g]], J[ID['hand' + g]]; L = np.linalg.norm(h - b); D = (h - b) / L; w = W[:, [ID[x + g] for x in ('lowerarm', 'lowerarm_twist', 'hand')]].sum(1); x = ((v - b) @ D) / L; m = (w > .5) & (x > .35); mid = b + np.outer((v - b) @ D, D); mid += np.stack([np.polyval(np.polyfit(x[m], (v - mid)[m][:, j], 1), x) for j in range(3)], 1); r = np.linalg.norm(v - mid, axis=1); bins = np.linspace(.35, 1.1, 12); prof = np.array([np.percentile(r[m & (np.abs(x - y) < .06)], 75) if (m & (np.abs(x - y) < .06)).sum() > 3 else np.nan for y in bins]); ok = np.isfinite(prof); prof = np.interp(x, bins[ok], prof[ok]); f = np.maximum(1, .84 * np.interp(.55, x[m][np.argsort(x[m])], prof[m][np.argsort(x[m])]) / prof); v = np.where((m & (r < .10))[:, None], mid + (v - mid) * (1 + (f - 1) * ease((x - .40) / .25))[:, None], v)
        # (way, edge: the hem of the pullover goes up and down a little, but drawn out so far it would be torn)
        trunk = arm < .35; a = np.arctan2(v[:, 1], v[:, 0] - c); r = np.hypot(v[:, 1], v[:, 0] - c); hem = np.percentile(p[trunk][:, 2], .3); way = np.linspace(-np.pi, np.pi, 72, endpoint=False); a0 = np.arctan2(p[:, 1], p[:, 0] - c); edge = np.array([p[trunk & (np.cos(a0 - x) > np.cos((.16, .24, .40)[lod]))][:, 2].min() for x in way]); edge = np.fft.ifft(np.fft.fft(edge) * (np.minimum(np.arange(72), 72 - np.arange(72)) < 6)).real; edge = np.interp(a0, way, edge, period=2 * np.pi); tt = np.clip((zs - p[:, 2]) / (zs - edge), 0, 1); m = trunk & (tt > 0); k_ = (zs - hem) / (zs - end); z = np.where(m, zs - (zs - end) * (k_ * tt + (1 - k_) * tt ** 2), v[:, 2])
        q0 = np.linspace(hem - .01, zs + .02, 12); _, R0 = table(v[trunk & ((n[:, 0] * np.cos(a) + n[:, 1] * np.sin(a)) > .2)], c, q0, .30, .035); own = r - look(Q, R0, q0, a, p[:, 2]); inner = m & ((n[:, 0] * np.cos(a) + n[:, 1] * np.sin(a)) < -.1) & (tt > .75); goal = look(Q, R, zz, a, z) + .006 + np.clip(own, -.012, .012) * .45 * (1 - ease(tt)) * ~inner - .014 * inner
        k = np.where(m, ease((z0 + .03 - z) / .14), 0); r2 = r + (goal - r) * k; r2 = np.where(m, np.maximum(r2, 0), r); v[:, 0] = np.where(m, c + np.cos(a) * r2, v[:, 0]); v[:, 1] = np.where(m, np.sin(a) * r2, v[:, 1]); v[:, 2] = z
        k = (ease((hip + .03 - z) / .16) * m)[:, None]; side = ease(.5 + v[:, 1] / .27); b = .5 * ease((knee - z + .06) / .20); L = np.zeros_like(W)
        for g, h in (('_l', side), ('_r', 1 - side)): L[:, ID['thigh' + g]] = h * (1 - b); L[:, ID['calf' + g]] = h * b
        W = W * (1 - k) + L * k; N = np.zeros((s.max() + 1, 3)); cnt = np.bincount(s)[:, None]; np.add.at(N, s, v); v = (N / cnt)[s]
        d['p'] = np.round(v * 8192) / 8192; f = facing(v, t, s); d['n'] = pn(f); sparse(d, W)
        if throat is None: front = (np.abs(v[:, 1]) < .02) & (v[:, 0] > J[ID['neck_01']][0]); throat = v[front][:, 2].max()
        d['uv'] = np.round(np.stack([.02 + .20 * np.clip(arm, 0, 1), .05 + .40 * np.clip(z - throat + 1, 0, 1.05)], 1) * 65535); x = np.array(d['x']); far, i = cKDTree(op).query(v); x[:, 2] = np.where(m & (z < z0 - .02), np.minimum(x[:, 2], old['x'][i][:, 2]), x[:, 2]); x[:, 0] = P['coat']['layer']; x[:, 3] = 2; d['x'] = x; ls.append((d, t))
    return ls, throat
def lapels(J, coat, throat, layer):
    d, t = coat; p = d['p'].astype(float); q, n, k, b = cloud(p, t, 160000); m = (n[:, 0] > .15) & (q[:, 0] > J[ID['neck_01']][0] - .02) & (np.abs(q[:, 1]) < .17) & (q[:, 2] > throat - .34); q, n, k, b = q[m], n[m], k[m], b[m]; tree = cKDTree(q[:, 1:]); W = dense(d, len(J)); out = []
    for many, wide in ((16, 6), (8, 3), (4, 2)):
        V, T, H = [], [], []
        for g in (1, -1):
            f = np.linspace(0, 1, many); z = .012 - .262 * f; inner = np.interp(f, [0, .25, 1], [.062, .050, -.004 if g > 0 else .010]); outer = np.interp(f, [0, .10, .17, .24, .6, 1], [.098, .104, .122, .108, .066, .022 if g < 0 else .008]); notch = np.interp(f, [0, .10, .17, .24], [0, 0, -.012, 0]); o = sum(len(x) for x in V); u = np.linspace(0, 1, wide)
            Y = inner[:, None] * (1 - u) + outer[:, None] * u; Z = throat + z[:, None] + notch[:, None] * u * 0 + 0 * u; h = .0045 + .0075 * np.sin(np.pi * np.clip(u * .9 + .04, 0, 1)) ** .7 * (1 - .4 * f[:, None]); h[:, -1] = .0045; Y = np.concatenate([Y, Y[:, -1:] - .001], 1); Z = np.concatenate([Z, Z[:, -1:]], 1); h = np.concatenate([h, np.full((many, 1), -.002)], 1); h[:, 0] = -.002; w = wide + 1
            V.append(np.stack([h.ravel(), g * Y.ravel(), Z.ravel()], 1)); T += [x for i in range(many - 1) for j in range(w - 1) for x in ((o + i * w + j, o + i * w + w + j, o + i * w + w + j + 1), (o + i * w + j, o + i * w + w + j + 1, o + i * w + j + 1))]; H.append(np.tile(np.r_[u, 1], many))
        V = np.concatenate(V); T = np.array(T); far, i = tree.query(V[:, 1:], 24); x = q[i, 0].mean(1); M = n[i].mean(1); M /= np.linalg.norm(M, axis=1, keepdims=True); v = np.stack([x, V[:, 1], V[:, 2]], 1) + M * V[:, :1]; N = np.cross(v[T[:, 1]] - v[T[:, 0]], v[T[:, 2]] - v[T[:, 0]]); T = np.where(N[:, :1] < 0, T[:, ::-1], T); s, _ = links(v, T); w = np.einsum('ke,keb->kb', b[i[:, 0]], W[t[k[i[:, 0]]]]); e = np.zeros(len(v), CORNER); e['p'] = np.round(v * 8192) / 8192; f = facing(v, T, s); f[f[:, 0] < 0] *= -1; e['n'] = pn(f); e['uv'] = np.round(np.array([.22, .02]) * 65535); e['x'] = [layer, 12, 250, 2]; sparse(e, w); out.append((e, T))
    return out
def hood(J, P, coat):
    d0, t0 = coat; q, n, _, _ = cloud(d0['p'].astype(float), t0, 120000); tree = cKDTree(q); c = J[ID['neck_01']]; out = []
    for d, t in P['topb_autumn']['r']:
        d = d.copy(); p = d['p'].astype(float); s, e = links(p, t); back = ease((c[0] + .02 - p[:, 0]) / .10); mid = np.array([c[0] - .06, 0, c[2] - .02]); v = p + (p - mid) * (.05 + .10 * back)[:, None]
        for _ in range(4): far, i = tree.query(v); h = ((v - q[i]) * n[i]).sum(1); v = v + n[i] * np.where(far < .06, np.clip(.003 - h, 0, .03), 0)[:, None]
        N = np.zeros((s.max() + 1, 3)); np.add.at(N, s, v); v = (N / np.bincount(s)[:, None])[s]; d['p'] = np.round(v * 8192) / 8192; d['n'] = pn(facing(v, t, s)); x = np.array(d['x']); x[:, 0] = P['coat']['layer']; x[:, 3] = 2; d['x'] = x; d['uv'] = np.round(np.array([.22, .02]) * 65535); out.append((d, t))
    return out
if __name__ == '__main__':
    over = float(sys.argv[1]) if sys.argv[1:] else .05; d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes(); people, pics = struct.unpack_from('<HH', raw, 4); o = 8
    for _ in range(pics): o += 1 + raw[o]
    new = [raw[:o]]
    for k in range(people):
        l, = struct.unpack_from('<I', raw, o); head, (J, up, P) = raw[o + 4:o + 8], body(raw, o + 8); o += 4 + l; parts = {n: (p['layer'], p['kind'], p['r']) for n, p in P.items() if n not in ('coatlong', 'coatlapel', 'coathood')}; layer = P['coat']['layer']; long, throat = make(J, P, over)
        parts['coatlong'] = (layer, 5, long); parts['coatlapel'] = (layer, 5, lapels(J, long[0], throat, layer)); parts['coathood'] = (layer, 5, hood(J, P, long[0])); print('%-7s' % NAMES[k + 1], 'throat %.3f, hem %.3f,' % (throat, long[0][0]['p'][:, 2].min()), {n: [len(t) for _, t in parts[n][2]] for n in ('coatlong', 'coatlapel', 'coathood')}); b = head + pack(J, up, parts); new += [struct.pack('<I', len(b)), b]
    raw = b''.join(new); raw += bytes(-len(raw) % st); q = np.frombuffer(raw, np.uint8).reshape(-1, st); q = np.diff(q, axis=0, prepend=np.zeros((1, st), np.uint8)); put(ROOT + '/cast.bin', struct.pack('<II', len(raw), st) + zlib.compress(q.T.tobytes(), 9))
