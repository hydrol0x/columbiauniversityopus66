#!/usr/bin/env python3
"""Parts of the player taken back out of assets/person/body.bin, as warp.py reads them, when the files they were made of are not at hand.
usage: unpack.py assets/person/body.bin OUTDIR part..."""
import sys, struct, numpy as np
from skeleton import *
b = open(sys.argv[1], 'rb').read(); SOLE = .022; o = 8; parts, bones = struct.unpack('<HH', b[4:8]); o += 14 * bones; C = np.dtype([('p', '<3f4'), ('n', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])
for _ in range(parts):
    l = b[o]; name = b[o + 1:o + 1 + l].decode(); o += 1 + l; n = b[o + 2]; o += 3; sizes = np.frombuffer(b, '<u4', 2 * n, o).reshape(-1, 2); o += 8 * n; r = dict(n=n)
    for i, (nv, ni) in enumerate(sizes):
        d = np.frombuffer(b, C, nv, o); o += C.itemsize * nv; t = np.frombuffer(b, '<u4', ni, o).reshape(-1, 3).astype(np.int64); o += 4 * ni; w = np.zeros((nv, bones)); [np.add.at(w, (np.arange(nv), d['b'][:, j]), d['w'][:, j] / 255.) for j in range(4)]
        r.update({'v%d' % i: d['p'] - np.array([0, 0, SOLE]), 'uv%d' % i: d['uv'] / 65535., 'tri%d' % i: t, 'w%d' % i: w})
    if name in sys.argv[3:]: np.savez_compressed('%s/%s.npz' % (sys.argv[2], name), **r); print(name, [int(s[1]) // 3 for s in sizes])
