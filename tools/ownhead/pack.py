#!/usr/bin/env python3
"""What the page needs of Google's GNM Head (Apache 2.0) to make a head from a photograph, in one file of some 4 MB: assets/ownhead/model.bin (gzip).
usage: pack.py LAB OUT      LAB: the working place of tools/person/own/lab (its README): lab/gnm, lab/A (side A's tools and pictures), lab/w (calibration, error model)
A small box of named arrays: u32 "OWNM", u32 number, then for each: u8 length of the name, name, u8 kind (b i8, B u8, H u16, h i16, i i32, f f32), u8 dimensions, u32 each, f32 scale; the numbers begin at the next multiple of 4.
Shapes are kept in 8 bits, each with a scale of its own, as differences from corner to corner. The points of the other net are not in it: marks.py takes them over from the model.bin that was there before."""
import gzip, os, sys, struct, numpy as np
LAB, OUT = sys.argv[1], sys.argv[2]; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../person/own/lab'))
import skin; from fit import *; from make import *; from ship import corners; from skinbase import make as skinbase; import rest, lock
EXS, STEP = int(os.environ.get('EXS', 350)), float(os.environ.get('STEP', 1e-5))
SET = 2      # the same number as in src/head.h and web/ownhead/make.js: one higher in all three whenever program, model or page no longer understand the older ones of the others
def box(d):
    o = [struct.pack('<II', 0x4d4e574f, len(d))]; n = 8
    for k, v in d.items():
        s = 1.
        if isinstance(v, tuple): v, s = v
        v = np.ascontiguousarray(v); c = {'i1': 'b', 'u1': 'B', 'u2': 'H', 'i2': 'h', 'i4': 'i', 'f4': 'f'}[v.dtype.str[1:]]; h = struct.pack('<B', len(k)) + k.encode() + c.encode() + struct.pack('<B', v.ndim) + struct.pack('<%dI' % v.ndim, *v.shape) + struct.pack('<f', s); pad = -(n + len(h)) % 4; b = v.tobytes(); o += [h, b'\0' * pad, b]; n += len(h) + pad + len(b)
        e = -n % 4; o.append(b'\0' * e); n += e
    return b''.join(o)
def main():
    g = G(); m = lm(); N, cid, P0, la0, V0 = rest.neutral(); g.become(g.V0); D = {}
    # corners: those that the finest range of face.bin shows, those round the 478 places, some of the back of the eyes (their middle is found by them). The mesh to reckon on is that range, its corners in one place joined
    v, tri, solid, _ = N.r[0]; c = cid[0]; T = tri[:solid]; T = T[(c[T] >= 0).all(1)]; back = np.nonzero(g.on('eye_exteriors', False) & (g.V0[:, 2] < .105))[0][::2]; from gnm import margins; edge = np.concatenate([np.r_[u, l, x, y] for u, l, x, y in (margins(g, 1), margins(g, -1))]).astype(int); keep = np.unique(np.r_[c[c >= 0], m.t.ravel(), back, edge]); new = np.full(len(g.V0), -1); new[keep] = np.arange(len(keep)); old = keep; print('corners', len(keep), 'triangles', len(T))
    # each corner is foretold by one beside it that stands before it in the file
    t = np.concatenate([new[c[T]], new[m.t]]); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.r_[e, e[:, ::-1]]; e = e[e[:, 0] > e[:, 1]]; d = np.linalg.norm(g.V0[keep][e[:, 0]] - g.V0[keep][e[:, 1]], axis=1); par = np.maximum(np.arange(len(keep)) - 1, 0); o = np.argsort(-d); par[e[o, 0]] = e[o, 1]
    D['n'] = np.array([len(keep), len(T)], 'i4'); D['V0'] = g.V0[keep].astype('f4'); D['par'] = par.astype('u2'); D['T'] = T.astype('u2'); D['cuv'] = np.asarray(v['uv'], 'u2')
    names = ['skin', 'skin_exterior', 'ears', 'eye_sockets', 'mouth_sock', 'left_eye', 'right_eye', 'eye_exteriors', 'teeth', 'gums', 'tongue', 'upper_lip', 'lower_lip', 'upper_teeth_and_gums']; f = np.zeros(len(keep), 'i4')
    for k, s in enumerate(names): f |= ((g.G[s][keep] > .5).astype('i4') << k)
    D['group'] = f; print('groups', names); D['wh'] = np.clip(g.W[1] + g.W[2] + g.W[3], 0, 1)[keep].astype('f4')
    def shapes(X, k):      # (many, corners, 3)
        X = X[:, old]; s = np.maximum(np.abs(X).max((1, 2)) / 127, STEP); q = np.round(X / s[:, None, None]).astype(np.int8); d = q - q[:, par]; d[:, 0] = q[:, 0]; print(k, 'lost mm', np.sqrt((((q * s[:, None, None] - X) ** 2).sum((0, 2))).mean()) * 1000); D[k] = d.transpose(0, 2, 1); D[k + 's'] = s.astype('f4'); return q * s[:, None, None]
    B = np.array(g.B[m.id]); shapes(B, 'B'); E = np.array(g.E[m.ex]); o = np.sort(np.argsort(-np.linalg.norm(E, axis=(1, 2)))[:EXS]); shapes(E[o], 'E'); side = np.where(m.left, 1, np.where(m.right, 2, 0))[o]; D['Eside'] = side.astype('u1')
    # the 478 places, and both sets of shapes at them in full
    D['lmt'] = new[m.t].astype('u2'); D['lmb'] = m.b.astype('f4')
    D['lm0'] = m.v0.astype('f4')
    z = np.load(L + 'w/noise_low.npz'); D['mu'] = z['mu'].astype('f4').reshape(-1, 3); s = np.abs(z['L']).max(1) / 127; D['Ld'] = np.round(z['L'] / s[:, None]).astype(np.int8); D['Lds'] = s.astype('f4'); D['dg'] = z['d'].astype('f4')
    # side A's finest range: the same corners out of this program at the mean head, so that only differences are written; lashes: what the dice said when they were put on
    D['cid'] = np.where(c >= 0, new[np.maximum(c, 0)], -1).astype('i2'); D['ckind'] = v['x'][:, 0].astype('u1'); D['lite'] = v['x'][:, 2].astype('u1'); D['cp'] = v['p'].astype('f4'); D['la0'] = la0.astype('f4'); D['pivot'] = np.asarray(N.pivot, 'f4'); D['Vrest'] = V0[keep].astype('f4')
    r = np.random.default_rng(5); q = []
    for sd in (1, -1):
        for n in (26, 18): q += [r.uniform(-.006, .006, n), r.uniform(.88, 1.1, n), r.uniform(.9, 1.1, n)]; r.integers(0, 4, n); [r.random() for _ in range(n)]
    D['dice'] = np.concatenate(q).astype('f4')
    # the lids of the mean head as they close (both blinks, corners that go half a millimetre or more), in steps of .02 mm, difference to the corner before: LIDS is worked out against them
    e = N.r[0][3]; lid = [[np.nonzero(np.abs(e[i][:, 0, :3]).max(1) >= 250)[0]] for i in (0, 1)]; D['lidn'] = np.array([len(q[0]) for q in lid], 'i4'); D['lidc'] = np.concatenate([q[0] for q in lid]).astype('u2'); q = np.concatenate([np.round(e[i][lid[i][0], 0, :3] / 10.) for i in (0, 1)]).astype('i2'); D['lidd'] = np.diff(q, axis=0, prepend=q[:1] * 0).astype('i2').T; print('corners of the lids', D['lidn'])
    # its two halves of a smile the same way, .04 mm: with them LIDS says how the smile of a picture goes away
    q = [np.nonzero(np.abs(e[i][:, 0, :3]).max(1) >= 40)[0] for i in (2, 3)]; D['smin'] = np.array([len(k) for k in q], 'i4'); D['smic'] = np.concatenate(q).astype('u2'); k = np.concatenate([np.round(e[i][q[i - 2], 0, :3] / 20.) for i in (2, 3)]).astype('i2'); D['smid'] = np.diff(k, axis=0, prepend=k[:1] * 0).astype('i2').T; print('corners of the smile', D['smin'], 'mm at most', np.abs(k).max() * .04)
    from gnm import margins; M = []
    for sd in (1, -1):
        up, lo, x, y = margins(g, sd); M += [len(up), len(lo), x, y] + list(up) + list(lo)
    k = 0; out = []
    for sd in (0, 1): nu, nl = M[k], M[k + 1]; out += [nu, nl] + [int(new[i]) for i in M[k + 2:k + 4 + nu + nl]]; k += 4 + nu + nl
    assert min(out) >= 0; D['margins'] = np.array(out, 'i4'); b = rest.make._B if hasattr(rest, 'make') and hasattr(rest.make, '_B') else __import__('make')._B; d = b.__dict__; D['collar'] = np.interp(np.arange(-180, 181), np.arange(-180, 181), b.collar(np.stack([-.013 + .05 * np.cos(np.radians(np.arange(-180, 181))), .05 * np.sin(np.radians(np.arange(-180, 181))), 0 * np.arange(361.)], 1))).astype('f4'); t = np.asarray(b.tree.data); t = t[t[:, 2] > 1.38]; q = np.unique(np.floor(t / .0025).astype(int), axis=0, return_index=True)[1]; D['neck'] = t[q].astype('f4'); print('places on the neck', len(q))
    D['scalp'] = np.clip(np.round(lock.scalp_of(None)[keep] * 255), 0, 255).astype('u1')
    # the mean skin: colour in measures of each tone, pores, folds and gloss, how much light comes through
    a0, tone, pore, nrm, thin = skinbase(1024); lo, hi = -2.2, 1.0; import cv2; q8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8); D['tones'] = tone.astype('f4'); print('mean skin from', a0.min(), 'to', a0.max(), 'pores', pore.min(), pore.max())
    jpg = lambda im, q: np.frombuffer(cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, q, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, 0x111111])[1].tobytes(), 'u1')
    for name, im, q in (('skin', q8((a0 - lo) / (hi - lo))[..., ::-1], 92), ('pore', q8((pore.mean(2) + .25) / .5), 80), ('fold', nrm, 88)): open(os.path.join(os.path.dirname(OUT), name + '.jpg'), 'wb').write(jpg(im, q).tobytes()); print(name, len(jpg(im, q)) // 1024, 'KB')
    s_ = os.path.join(os.path.dirname(OUT), 'skin.jpg'); __import__('subprocess').run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../person/own/lab/skin_cast.py'), s_, s_], check=True)      # the bluish cast of the scans' shaven jaws goes
    D['set'] = np.array([SET], 'i4'); raw = box(D); z = gzip.compress(raw, 9, mtime=0); open(OUT, 'wb').write(z); print('%.2f MB, unpacked %.2f' % (len(z) / 1e6, len(raw) / 1e6)); big = sorted(((np.asarray(v[0] if isinstance(v, tuple) else v).nbytes, k) for k, v in D.items()), reverse=True)[:8]; print(big)
if __name__ == '__main__': main()
