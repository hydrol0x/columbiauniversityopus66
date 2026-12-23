"""Things made for MakeHuman's base mesh (.mhclo beside .obj) put on the body of base.npz: each point hangs on a triangle of the base mesh."""
import numpy as np
def load(stem, base):
    raw, k, org, dx = base['raw'], float(base['k']), base['org'], float(base['dx']); sc = np.ones(3); R = []; on = False
    for l in open(stem + '.mhclo'):
        a = l.split()
        if not a or a[0][0] == '#': continue
        if a[0] in ('x_scale', 'y_scale', 'z_scale'): i = 'xyz'.index(a[0][0]); sc[i] = abs(raw[int(a[1]), i] - raw[int(a[2]), i]) / float(a[3])
        elif a[0].startswith('verts'): on = True
        elif on and a[0].lstrip('-').isdigit(): R.append([float(x) for x in a] if len(a) >= 9 else [float(a[0])] * 3 + [1, 0, 0, 0, 0, 0])
        elif R: on = False
    R = np.array(R); I = R[:, :3].astype(int); p = sum(raw[I[:, j]] * R[:, 3 + j:4 + j] for j in range(3)) + R[:, 6:9] * sc; vt, F = [], []
    for l in open(stem + '.obj'):
        a = l.split()
        if a and a[0] == 'vt': vt.append([float(a[1]), float(a[2])])
        elif a and a[0] == 'f': F.append([tuple(int(x) - 1 for x in q.split('/')[:2]) for q in a[1:]])
    p = (p - org) * k; p = np.stack([p[:, 2] - dx, p[:, 0], p[:, 1]], -1); w = sum(base['w'][I[:, j]] * R[:, 3 + j:4 + j].clip(0, 1) for j in range(3)); w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    return dict(v=p, vt=np.array(vt), f=F, w=w)
