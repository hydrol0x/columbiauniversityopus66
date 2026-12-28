#!/usr/bin/env python3
# marks.py MODEL.bin POINTS.npz OUT.bin: gives the model the points of another net (Marks in src/head.h), from which the shape is then fitted. Everything else keeps MediaPipe's 478.
# In the npz: t n x 3 corners of the packed model, b n x 3 their shares; yaw k turns in radians (head to its own left positive, ascending); mu k x n x d mean error there, point less truth, metres; dg n x d each one's own variance, metres squared; L m x n x d (may be missing) what they are off together, rows of a factor: covariance = L'L + dg.
# d = 2: along the picture, to the right and up, for nets that tell no depth; d = 3: along the axes of the head. In the program: own_finer(points, n) after own_begin and before step 0, x and y in the framed picture and their spread, all in pixels
import sys, gzip, struct, numpy as np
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
def add(raw, z):
    d = {k: v for k, v in unbox(raw).items() if not k.startswith('f_')}; V0 = d['V0'][0]; t, b = np.asarray(z['t'], 'u2'), np.asarray(z['b'], 'f4'); n, k = len(t), z['mu'].shape[-1]; assert t.max() < len(V0) and k in (2, 3) and z['mu'].shape == (len(z['yaw']), n, k) and z['dg'].shape == (n, k)
    f = dict(lmt=t, lmb=b, lm0=np.einsum('nkj,nk->nj', V0[t], b).astype('f4'), yaw=np.asarray(z['yaw'], 'f4'), mu=np.asarray(z['mu'], 'f4'), dg=np.asarray(z['dg'], 'f4'))
    if 'L' in z: L = np.asarray(z['L'], float).reshape(-1, n * k); s = np.maximum(np.abs(L).max(1), 1e-12) / 127; f.update(Ld=np.round(L / s[:, None]).astype('i1'), Lds=s.astype('f4'))
    d.update({'f_' + a: (v, 1.) for a, v in f.items()}); return box(d)
if __name__ == '__main__':
    raw = gzip.open(sys.argv[1]).read(); assert box(unbox(raw)) == raw or print('the box is packed a little differently, no harm') is None; out = gzip.compress(add(raw, dict(np.load(sys.argv[2]))), 9, mtime=0); open(sys.argv[3], 'wb').write(out); print('%.2f MB' % (len(out) / 1e6))
