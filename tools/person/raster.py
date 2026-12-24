"""Triangles drawn into their own uv square: what stands at every texel. Used to bake folds, openness and painted detail."""
import numpy as np
def draw(uv, tri, attr, n):
    """uv 0..1 (v downwards), attr: points x k -> n x n x k and the mask"""
    out = np.zeros((n, n, attr.shape[1]), np.float32); hit = np.zeros((n, n), bool); P = uv * n - .5
    for t in tri:
        a, b, c = P[t]; lo = np.maximum(np.floor(np.minimum(np.minimum(a, b), c)), 0).astype(int); hi = np.minimum(np.ceil(np.maximum(np.maximum(a, b), c)), n - 1).astype(int)
        if (hi < lo).any(): continue
        D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        x = np.arange(lo[0], hi[0] + 1)[None]; y = np.arange(lo[1], hi[1] + 1)[:, None]; u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / D; v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / D; m = (u > -.02) & (v > -.02) & (u + v < 1.02)
        if not m.any(): continue
        yy, xx = np.nonzero(m); w = np.stack([1 - u[m] - v[m], u[m], v[m]], -1); out[yy + lo[1], xx + lo[0]] = w @ attr[t]; hit[yy + lo[1], xx + lo[0]] = True
    return out, hit
def spread(img, hit, n=12):
    """colour carried over the edges of the pieces, so that small copies of the picture do not bleed"""
    img = img.copy(); hit = hit.copy()
    for _ in range(n):
        s = np.zeros_like(img); c = np.zeros(hit.shape)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)): h = np.roll(hit, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1)) * h[..., None]; c += h
        new = ~hit & (c > 0); img[new] = s[new] / c[new][:, None]; hit |= new
    if (~hit).any(): img[~hit] = img[hit].mean(0) if hit.any() else 0
    return img
def frames(v, n, uv, tri):
    """per triangle: the frame person.frag makes from derivatives, before the normal is taken into account: gradients of u and of v (upwards)"""
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]; e1, e2 = b - a, c - a; du1, du2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]; N = np.cross(e1, e2); A = (N * N).sum(1, keepdims=True) + 1e-20; g1, g2 = np.cross(e2, N) / A, np.cross(N, e1) / A
    return g1 * du1[:, :1] + g2 * du2[:, :1], -(g1 * du1[:, 1:] + g2 * du2[:, 1:])
def bake(vl, nl, uvl, tl, want, hit, n):
    """normal map: `want` is the picture of the fine normals, the low mesh gives the frame"""
    T, B = frames(vl, nl, uvl, tl); k = tl.ravel(); flat = np.arange(len(k)).reshape(-1, 3); at = np.concatenate([nl[k], np.repeat(T, 3, 0), np.repeat(B, 3, 0)], 1); img, h2 = draw(uvl[k], flat, at, n); N = img[..., :3]; N = N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    def perp(X): return X - (X * N).sum(-1, keepdims=True) * N
    T, B = perp(img[..., 3:6]), perp(img[..., 6:9]); s = 1 / np.sqrt(np.maximum(np.maximum((T * T).sum(-1, keepdims=True), (B * B).sum(-1, keepdims=True)), 1e-20)); M = np.stack([T * s, B * s, N], -1); ok = h2 & hit; out = np.zeros((n, n, 3), np.float32); out[..., 2] = 1; m = M[ok]; good = np.abs(np.linalg.det(m)) > .05; r = np.zeros((len(m), 3)); r[:, 2] = 1; r[good] = np.linalg.solve(m[good], want[ok][good][..., None])[..., 0]; r[:, :2] = np.clip(r[:, :2], -.9, .9); out[ok] = r; return out, ok
