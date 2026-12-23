#!/usr/bin/env python3
"""Bare-earth heights for the street grid, from the 2017 NYC topobathymetric classified lidar.

  cook_lidar_ground.py RAWDIR LAZ [LAZ ...]
Tiles 990230 990232 992230 992232 992235 995232 995235 cover the detailed streets; tools/cook_riverside.py shows how to read
single tiles out of the published zip by HTTP range (LAZURL, lidar_tiles). Writes RAWDIR/lidar_ground.npy: one row (x, y, z, n) in the
local frame per square metre that holds at least two ground returns (class 2), z being their median, which tools/cook_world.py fits its
terrain grid to. Needs numpy, laspy and lazrs."""
import sys, os
import numpy as np, laspy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import sp2loc, FT
O = []
for f in sys.argv[2:]:
    with laspy.open(f) as l:
        for c in l.chunk_iterator(3000000):
            m = np.asarray(c.classification) == 2; x, y = sp2loc(np.asarray(c.x)[m], np.asarray(c.y)[m]); z = np.asarray(c.z)[m] * FT
            k = (x > -660) & (x < 490) & (y > -720) & (y < 660) & (z > -2); O.append(np.stack([x[k], y[k], z[k]], 1).astype(np.float32))
P = np.concatenate(O); key = np.floor(P[:, 1] + 720).astype(np.int64) * 2000 + np.floor(P[:, 0] + 660).astype(np.int64)
o = np.lexsort((P[:, 2], key)); P, key = P[o], key[o]; u, s, n = np.unique(key, return_index=True, return_counts=True); k = n > 1; s, n = s[k], n[k]
A = np.stack([P[s + n // 2, 0], P[s + n // 2, 1], P[s + n // 2, 2], n.astype(np.float32)], 1)
np.save(f"{sys.argv[1]}/lidar_ground.npy", A); print(len(P), "ground returns", len(A), "cells", A.min(0), A.max(0))
