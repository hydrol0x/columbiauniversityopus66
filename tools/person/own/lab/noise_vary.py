#!/usr/bin/env python3
# noise_vary.py MODEL.bin OUT.bin run.pkl...: MediaPipe's errors learnt from the heads of vary.py: their mean, 60 directions in which they go together, what is left for each number. Written over mu, Ld, Lds and dg of the model, nothing else.
# Each head counts twice, once mirrored; the few on which the net was quite wrong (more than 2.2 times the median) are left out. A mean for each turn of the head was tried: 3.49 mm instead of 3.51, so there is one for all.
import sys, os, gzip, pickle
A_ = sys.argv; sys.argv = A_[:1]; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../ownhead')]
from fit import *; import noise as NZ, marks as MK
def errors(D):      # in the axes of the head, metres
    o = []
    for q in D: P = NZ.truth(q); S = q['size']; R, t, f = NZ.split(P, S); Q = q['V'] @ R.T + t; z = -Q[:, 2]; u = np.stack([S / 2 + f * Q[:, 0] / z, S / 2 - f * Q[:, 1] / z], 1); s = f / z.mean(); p = q['P']; o.append(np.stack([(p[:, 0] - u[:, 0]) / s, -(p[:, 1] - u[:, 1]) / s, -(p[:, 2] - p[:, 2].mean()) / s - (Q[:, 2] - Q[:, 2].mean())], 1) @ R)
    return np.array(o)
def learn(E, k=60):
    r = np.sqrt((E ** 2).sum(2)).mean(1); E = E[r < np.median(r) * 2.2]; E = np.concatenate([E, E[:, np.load(L + 'w/mp_mirror.npy')[:468]] * np.array([-1, 1, 1])]); mu = E.mean(0); F = (E - mu).reshape(len(E), -1); U, S, Vt = np.linalg.svd(F / np.sqrt(len(F) - 1), full_matrices=False); l = Vt[:k] * S[:k, None]; d = np.maximum((F ** 2).mean(0) - (l ** 2).sum(0), .0004 ** 2) * 1.5 + .0018 ** 2; return mu, l * np.sqrt(1.1), d
if __name__ == '__main__':
    mu, l, d = learn(errors(sum((pickle.load(open(f, 'rb')) for f in A_[3:]), []))); m = MK.unbox(gzip.open(A_[1]).read()); s = np.abs(l).max(1) / 127
    for k, v in dict(mu=mu.astype('f4'), Ld=np.round(l / s[:, None]).astype('i1'), Lds=s.astype('f4'), dg=d.astype('f4')).items(): assert v.shape == m[k][0].shape, k; m[k] = (v, m[k][1])
    z = gzip.compress(MK.box(m), 9, mtime=0); open(A_[2], 'wb').write(z); print('%.2f MB' % (len(z) / 1e6))
