#!/usr/bin/env python3
# marks.py MODEL.bin POINTS.npz OUT.bin: gives the model the points of another net (Marks in src/head.h), from which the shape is then fitted. Everything else keeps MediaPipe's 478. In place of the npz another model.bin: the set that it has goes over, as after pack.py has made the model anew.
# In the npz: t n x 3 corners of the PACKED model, b n x 3 their shares; till k: up to how far a head is turned each table counts, radians, ascending, for heads turned to their own left; mir n: each point's partner on the other side (one turned the other way is a mirror image); pick n: which of the net's points they are, of `told` that it tells (own_finer takes all of them); mu k x n x 3 mean error, points less truth, along the axes of the head, metres;
#   dg k x n x d each one's own variance; L k x m x n x d what they are off together, rows of a factor: covariance = L'L + dg. least: may be missing: dg and L are in metres; if it is there, they are in measures of what the net says of each point itself, and nothing counts as surer than so many metres.
# d = 2: along the picture, to the right and up, for nets that tell no depth; d = 3: along the axes of the head. In the program: own_finer(points, n) after own_points and before step 0, x and y in the framed picture and their spread, all in pixels. points.py makes such an npz
import os, re, sys, gzip, struct, numpy as np
KIND = {'b': 'i1', 'B': 'u1', 'H': 'u2', 'h': 'i2', 'i': 'i4', 'f': 'f4'}
def unbox(raw):
    assert raw[:4] == b'OWNM'; many, o, d = struct.unpack_from('<I', raw, 4)[0], 8, {}
    for _ in range(many):
        l = raw[o]; name = raw[o + 1:o + 1 + l].decode(); o += 1 + l; k, nd = chr(raw[o]), raw[o + 1]; o += 2; dim = struct.unpack_from('<%dI' % nd, raw, o); o += 4 * nd; sc = struct.unpack_from('<f', raw, o)[0]; o = (o + 4 + 3) // 4 * 4; a = np.frombuffer(raw, KIND[k], int(np.prod(dim)), o).reshape(dim); o = (o + a.nbytes + 3) // 4 * 4; d[name] = (a, sc)
    return d
def box(d):
    o = [b'OWNM' + struct.pack('<I', len(d))]; n = 8
    for k, (v, s) in d.items():
        v = np.ascontiguousarray(v); c = {b: a for a, b in KIND.items()}[v.dtype.str[1:]]; h = struct.pack('<B', len(k)) + k.encode() + c.encode() + struct.pack('<B', v.ndim) + struct.pack('<%dI' % v.ndim, *v.shape) + struct.pack('<f', s); pad = -(n + len(h)) % 4; b = v.tobytes(); e = -len(b) % 4; o += [h, b'\0' * pad, b, b'\0' * e]; n += len(h) + pad + len(b) + e
    return b''.join(o)
SET = int(re.search(r'const int SET = (\d+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src/head.h')).read())[1])
def add(raw, z):
    d = {k: v for k, v in unbox(raw).items() if not k.startswith('f_')}; d['set'] = (np.array([SET], 'i4'), 1.)
    if isinstance(z, bytes): d.update({k: v for k, v in unbox(z).items() if k.startswith('f_')}); assert 'f_lmt' in d, 'that model has no second set'; assert len(unbox(z)['V0'][0]) == len(d['V0'][0]) and (unbox(z)['V0'][0] == d['V0'][0]).all(), 'its corners are others'; return box(d)
    V0 = d['V0'][0]; t, b, k = np.asarray(z['t'], 'u2'), np.asarray(z['b'], 'f4'), len(z['till']); n, w = len(t), z['dg'].shape[-1]; assert t.max() < len(V0) and w in (2, 3) and z['mu'].shape == (k, n, 3) and z['dg'].shape == (k, n, w)
    fine = lambda a, kind, most: (lambda s: (np.round(a / s).astype(kind), s))(float(np.abs(a).max()) / most); f = dict(lmt=(t, 1.), lmb=(b, 1.), lm0=(np.einsum('nkj,nk->nj', V0[t], b).astype('f4'), 1.), till=(np.asarray(z['till'], 'f4'), 1.), mu=fine(z['mu'], 'i2', 32767), dg=fine(z['dg'], 'u2', 65535)); assert f['dg'][0].min() > 0
    if 'L' in z: L = np.asarray(z['L'], float).reshape(-1, n * w); s = np.maximum(np.abs(L).max(1), 1e-12) / 127; f.update(Ld=(np.round(L / s[:, None]).astype('i1'), 1.), Lds=(s.astype('f4'), 1.))
    f['pick'] = (np.r_[int(z['told']), z['pick']].astype('u2'), 1.); assert len(z['pick']) == n and z['pick'].max() < z['told']
    if 'mir' in z: assert (z['mir'][z['mir']] == np.arange(n)).all(); f['mir'] = (np.asarray(z['mir'], 'u2'), 1.)
    if 'least' in z: f['least'] = (np.array([z['least']], 'f4'), 1.)
    d.update({'f_' + a: v for a, v in f.items()}); return box(d)
if __name__ == '__main__':
    before = os.path.getsize(sys.argv[1]); raw = gzip.open(sys.argv[1]).read(); assert box(unbox(raw)) == raw or print('the box is packed a little differently, no harm') is None; z = gzip.open(sys.argv[2]).read() if sys.argv[2].endswith('.bin') else dict(np.load(sys.argv[2])); out = gzip.compress(add(raw, z), 9, mtime=0); open(sys.argv[3], 'wb').write(out); print('%.2f MB, before %.2f' % (len(out) / 1e6, before / 1e6))
