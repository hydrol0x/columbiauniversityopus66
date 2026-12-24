#!/usr/bin/env python3
"""Heights and crowns north of y = 640 from the 2017 NYC topobathymetric lidar -> assets/world/north_z.bin (4 m grid of the bare ground, centimetres) and RIVERCACHE/north_crowns.npy.
  cook_north_z.py LAZDIR RIVERCACHE [WORLDDIR]      (LAZDIR: tiles 992235 and 995235, as cook_riverside.py fetches them). Run before cook_north.py."""
import sys, os, struct, numpy as np, laspy
from scipy.interpolate import griddata
from scipy.ndimage import gaussian_filter, maximum_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from frame import sp2loc, FT
LAZ, RIV = sys.argv[1:3]; OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "..", "assets", "world")
P = []
for t in ("992235", "995235"):
    f = laspy.read(f"{LAZ}/{t}.laz"); x, y = sp2loc(np.asarray(f.x), np.asarray(f.y)); m = (x > -606) & (x < 206) & (y > 630) & (y < 990); P.append(np.c_[x[m], y[m], np.asarray(f.z)[m] * FT, np.asarray(f.classification)[m]])
P = np.concatenate(P)
def raster(p, x0, y0, st, w, h, q):      # quantile of the heights in every cell, nan where there are none
    i, j = np.rint((p[:, 0] - x0) / st).astype(int), np.rint((p[:, 1] - y0) / st).astype(int); m = (i >= 0) & (i < w) & (j >= 0) & (j < h); k, z = j[m] * w + i[m], p[m, 2]; o = np.lexsort((z, k)); k, z = k[o], z[o]
    u, s, c = np.unique(k, return_index=True, return_counts=True); Z = np.full(w * h, np.nan); Z[u] = z[s + ((c - 1) * q).astype(int)]; return Z.reshape(h, w)
def fill(Z): n = np.isnan(Z); J, I = np.mgrid[0:Z.shape[0], 0:Z.shape[1]]; A = griddata((I[~n], J[~n]), Z[~n], (I, J), "linear"); return np.where(np.isnan(A), griddata((I[~n], J[~n]), Z[~n], (I, J), "nearest"), A)
Z = gaussian_filter(fill(raster(P[P[:, 3] == 2], -600, 636, 2, 401, 175, .5)), .8)[::2, ::2]
with open(f"{OUT}/north_z.bin", "wb") as f: f.write(struct.pack("<fffii", -600, 636, 4, Z.shape[1], Z.shape[0]) + np.rint(Z * 100).astype("<i2").tobytes())
q = P[(P[:, 0] < -296) & (P[:, 0] > -474) & (P[:, 1] > 696) & np.isin(P[:, 3], (1, 2))]; G = fill(raster(q[q[:, 3] == 2], -474, 696, 1, 179, 290, .5)); T = raster(q, -474, 696, 1, 179, 290, .95); H = gaussian_filter(np.where(np.isnan(T), 0, np.clip(T - G, 0, 32)), 1.0)
j, i = np.nonzero((H == maximum_filter(H, 7)) & (H > 6)); np.save(os.path.join(RIV, "north_crowns.npy"), np.c_[i - 474., j + 696., H[j, i]]); print("grid", Z.shape, "crowns", len(i))
