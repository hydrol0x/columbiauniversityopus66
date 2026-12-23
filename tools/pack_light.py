#!/usr/bin/env python3
"""Packs the baked light tighter, without changing a value: the engine writes assets/light/*.pak with fixed code tables, zlib with fitted ones. Run after `morningside --bake gi` or `--bake basis`."""
import glob, os, struct, zlib
from concurrent.futures import ThreadPoolExecutor

def pack(path):
    raw = open(path, 'rb').read(); size, stride = struct.unpack('II', raw[:8])
    if size == 0x32594B53: return path, len(raw), len(raw)      # a sky picture, already compressed
    body = zlib.decompress(raw[8:]); out = raw[:8] + zlib.compress(body, 9)
    if len(body) == size and len(out) < len(raw):
        with open(path + '.new', 'wb') as f: f.write(out)
        os.replace(path + '.new', path)
    return path, len(raw), min(len(out), len(raw))

if __name__ == '__main__':
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'light')
    with ThreadPoolExecutor() as ex:
        for p, a, b in ex.map(pack, sorted(glob.glob(root + '/gi*.pak') + glob.glob(root + '/sun*.pak'))): print('%-22s %6.2f -> %6.2f MB' % (os.path.basename(p), a / 1e6, b / 1e6))
