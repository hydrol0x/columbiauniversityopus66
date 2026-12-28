#!/usr/bin/env python3
"""Can the engine read every packed model and head? It turns a file down whose head says another length than the unpacked bytes have,
and then only a line in the log tells that a statue is missing. Silent when all is well: python3 tools/check_packs.py"""
import glob, struct, sys, zlib
bad = 0
for f in sorted(glob.glob('assets/models/*.mdl') + glob.glob('assets/person/face/*.bin') + glob.glob('assets/person/*.bin')):
    d = open(f, 'rb').read()
    if len(d) < 10 or d[8] != 0x78: continue      # not packed
    n, step = struct.unpack('<II', d[:8]); real = len(zlib.decompress(d[8:])); why = ''
    if real != n: why = f'says {n} bytes, has {real}'
    elif not step or n % step: why = f'{n} bytes are no whole rows of {step}'
    elif f.endswith('.mdl') and step == 32:
        raw = zlib.decompress(d[8:]); rows = n // 32; b = bytearray(n); 
        for k in range(32):
            a = 0; col = raw[k * rows:(k + 1) * rows]; out = bytearray(rows)
            for i, x in enumerate(col): a = (a + x) & 255; out[i] = a
            b[k::32] = out
        o = 32
        for lod in range(struct.unpack_from('<i', b, 0)[0]):
            nv, ni = struct.unpack_from('<ii', b, o); o += 8 + nv * 32
            if o + ni * 4 > n: why = f'version {lod} runs past the end'; break
            top = max(struct.unpack_from(f'<{ni}I', b, o), default=0); o += ni * 4
            if ni % 3 or (ni and top >= nv): why = f'version {lod}: triangles to corners that are not there'; break
    if why: print(f, why); bad += 1
sys.exit(bad > 0)
