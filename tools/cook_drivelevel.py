#!/usr/bin/env python3
"""True heights of Morningside Drive between 110th Street and y = -250, for src/area_drivelevel.cpp.

  cook_lidar_ground.py DIR 990230.laz 990232.laz 992230.laz 992232.laz 995230.laz 995232.laz      (995230 is the tile that the terrain never saw)
  GROUNDDUMP=DIR/ground.dump LEVELDUMP="286 -626 1.5 131 260 DIR/level.dump" NODRIVELEVEL=1 ./build/morningside --walk /dev/null
  cook_drivelevel.py DIR
A smooth sheet is laid through the ground returns on carriageways and pavements (pavements less their
kerb of 15 cm). Its weight is 1 on those streets and falls to 0 within 1.5 m on the side of the park and of the Cathedral Close, whose own surfaces were
surveyed with the right tile, within 7.5 m on the plots of the houses, and along the streets at the edges of the patch.
Writes assets/world/drive_level.bin: x0 y0 step w h, int16 centimetres, uint8 weights. Needs numpy and scipy."""
import sys, os, struct
import numpy as np
from scipy.sparse import coo_matrix, diags, eye, kron
from scipy.sparse.linalg import splu
from scipy.ndimage import distance_transform_edt, map_coordinates, binary_opening
X0, Y0, ST, W, H = 286., -626., 1.5, 131, 260
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = sys.argv[1]; FS = .5; FW, FH = int(W * ST / FS), int(H * ST / FS)      # the fine raster that knows which ground lies where
T = np.fromfile(f"{D}/level.dump", np.float32).reshape(H, W)
terr = lambda x, y: map_coordinates(T, [(y - Y0) / ST, (x - X0) / ST], order=1, mode="nearest")

def raster(tris):
    Z = np.full((FH, FW), np.nan); xs, ys = X0 + FS * np.arange(FW), Y0 + FS * np.arange(FH)
    for t in tris.astype(float):
        a, b, c = t; A = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        i0, i1 = np.searchsorted(xs, [t[:, 0].min(), t[:, 0].max()]); j0, j1 = np.searchsorted(ys, [t[:, 1].min(), t[:, 1].max()])
        if abs(A) < 1e-9 or i1 <= i0 or j1 <= j0: continue
        x, y = np.meshgrid(xs[i0:i1], ys[j0:j1]); u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / A; v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / A; w = 1 - u - v
        k = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6); q = Z[j0:j1, i0:i1]; q[k] = np.fmax(q[k], (u * a[2] + v * b[2] + w * c[2])[k])
    return Z
G = {}
with open(f"{D}/ground.dump", "rb") as f:
    while l := f.readline():
        n, c = l.decode().split(); a = np.frombuffer(f.read(int(c) * 36), np.float32).reshape(-1, 3, 3)
        if n in ("road", "sidewalk"): G[n] = raster(a[(a[:, :, 0].max(1) > X0) & (a[:, :, 0].min(1) < X0 + W * ST) & (a[:, :, 1].max(1) > Y0) & (a[:, :, 1].min(1) < Y0 + H * ST)])
S = np.where(np.isnan(G["road"]), G["sidewalk"], G["road"]); fx, fy = np.meshgrid(X0 + FS * np.arange(FW), Y0 + FS * np.arange(FH))
west = np.interp(fy, [-580, -473, -262], [387.5, 356.5, 309])                      # the house side of the Drive's western pavement
S[(fx < west - 1) & (fy > -577) & (fy < -470)] = np.nan                            # the walks inside the Close
on = binary_opening(~np.isnan(S), iterations=1)
L = np.load(f"{D}/lidar_ground.npy").astype(float); L = L[(L[:, 0] > X0) & (L[:, 0] < X0 + ST * (W - 1)) & (L[:, 1] > Y0) & (L[:, 1] < Y0 + ST * (H - 1))]
i, j = np.clip(np.round((L[:, 0] - X0) / FS).astype(int), 0, FW - 1), np.clip(np.round((L[:, 1] - Y0) / FS).astype(int), 0, FH - 1); k = on[j, i]; L, i, j = L[k], i[k], j[k]
t = L[:, 2] - .15 * np.isnan(G["road"])[j, i]
u, v = (L[:, 0] - X0) / ST, (L[:, 1] - Y0) / ST; p, q = u.astype(int), v.astype(int); a, b = u - p, v - q; n = np.arange(len(L)); q = q * W + p
A = coo_matrix((np.r_[(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b], (np.r_[n, n, n, n], np.r_[q, q + 1, q + W, q + W + 1])), (len(L), W * H)).tocsr()
D2 = lambda c: diags([1., -2., 1.], [0, 1, 2], (c - 2, c)); D1 = lambda c: diags([-1., 1.], [0, 1], (c - 1, c))
Q = sum(c * (B.T @ B) for B, c in ((kron(eye(H), D2(W)), 1), (kron(D2(H), eye(W)), 1), (kron(D1(H), D1(W)), 2))) * 4.
wt = np.ones(len(L))
for it in range(8): z = splu((A.T @ diags(wt) @ A + Q + 1e-7 * eye(W * H)).tocsc()).solve(A.T @ (wt * t) + 1e-7 * T.ravel()); e = A @ z - t; wt = 1 / (1 + (e / .06) ** 2)
Z = z.reshape(H, W); e0 = terr(L[:, 0], L[:, 1]) - t; print(f"{len(L)} square metres of lidar on the streets: mean size of the error {np.abs(e0).mean():.3f} m before, {np.abs(e).mean():.3f} after; over 25 cm {100 * np.mean(np.abs(e0) > .25):.1f} % before, {100 * np.mean(np.abs(e) > .25):.1f} % after")
gx, gy = np.meshgrid(X0 + ST * np.arange(W), Y0 + ST * np.arange(H)); d = distance_transform_edt(~on) * FS; d = map_coordinates(d, [(gy - Y0) / FS, (gx - X0) / FS], order=1, mode="nearest")
plot = (gx < np.interp(gy, [-580, -473, -262], [387.5, 356.5, 309])) & (gy > -392); reach = np.where(plot, 7.5, 1.5)
K = np.clip(1 - (d - 1.1) / reach, 0, 1)      # the ring of grid points just outside still carries the street's own edge
ramp = lambda s, lo, hi: np.clip((s - lo) / (hi - lo), 0, 1)
K *= ramp(gx, X0 + 1.5, X0 + 12) * ramp(-gx, -(X0 + ST * (W - 2)), -(X0 + ST * (W - 2) - 20)) * ramp(gy, Y0 + 1.5, Y0 + 13) * ramp(-gy, -(Y0 + ST * (H - 2)), -(Y0 + ST * (H - 2) - 14))
K = K * K * (3 - 2 * K); Z = np.where(K > 0, Z, 0); print("lift", (K * (Z - T)).min(), (K * (Z - T)).max())
if len(sys.argv) > 2: np.savez(sys.argv[2], L=L, e=e, t=t)
f = f"{R}/assets/world/drive_level.bin"
with open(f + ".new", "wb") as o: o.write(struct.pack("<fffii", X0, Y0, ST, W, H)); o.write(np.round(Z * 100).astype("<i2").tobytes()); o.write(np.round(K * 255).astype(np.uint8).tobytes())
os.replace(f + ".new", f); print(os.path.getsize(f), "bytes")
