#!/usr/bin/env python3
"""Packs the houses (assets/inside/*.pak) tighter without changing a value: src/inside_pack.cpp writes its streams with stb's fixed code tables, zlib fits them to what is there. The program reads both alike.
tools/web_bundle.py does it with every house on its way to the browser, so the files in the repository need not change with it.
  python3 tools/pack_rooms.py [NAME ...]     tells how much it is; every stream is unpacked again and compared"""
import os, struct, sys, zlib
from concurrent.futures import ProcessPoolExecutor
AT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'inside'); OLD, NEW = 0x34534E49, 0x35534E49

def best(raw, slowly=None):
    if not raw: return b''
    c = [slowly(raw)] if slowly else []
    for level, mem, how in ((9, 9, zlib.Z_DEFAULT_STRATEGY), (9, 8, zlib.Z_DEFAULT_STRATEGY), (9, 9, zlib.Z_FILTERED), (9, 9, zlib.Z_HUFFMAN_ONLY), (6, 9, zlib.Z_FILTERED), (9, 7, zlib.Z_FILTERED)):
        z = zlib.compressobj(level, zlib.DEFLATED, 15, mem, how); c.append(z.compress(raw) + z.flush())
    return min(c, key=len)

def tight(d, slowly=None):
    o = bytearray(); a = 0
    def take(n):
        nonlocal a
        if a + n > len(d): raise ValueError('a house that ends too soon')
        r = d[a:a + n]; a += n; o.extend(r); return r
    def stream():
        nonlocal a
        size, kind, n = struct.unpack('<3I', d[a:a + 12]); z = d[a + 12:a + 12 + n]; a += 12 + n
        if n:
            raw = zlib.decompress(z); t = best(raw, slowly)
            if len(raw) != size or zlib.decompress(t) != raw: raise ValueError('a stream does not come out as it went in')
            if len(t) < n: z = t
        o.extend(struct.pack('<3I', size, kind, len(z)) + z)
    magic, parts, things, _, mirrors = struct.unpack('<5I', take(20))
    if magic not in (OLD, NEW): raise ValueError('not a house')
    take(4)
    if magic == NEW: take(4)
    for _ in range(parts):
        take(32)
        for _ in range(6): stream()
    for _ in range(things):
        take(take(1)[0]); take(12 + 4 + 4 + 4 + 12 + 12)
        for _ in range(3): stream()
    stream()
    for _ in range(mirrors): take(24 + 12 + 24 + 8); stream(); stream()
    take(36); stream(); take(16); stream(); stream(); o.extend(d[a:])      # and its picture, if it has one
    return bytes(o) if len(o) < len(d) else d

def told(path): d = open(path, 'rb').read(); return os.path.basename(path)[:-4], len(d), len(tight(d))

if __name__ == '__main__':
    f = [os.path.join(AT, n + '.pak') for n in sys.argv[1:]] or sorted(os.path.join(AT, n) for n in os.listdir(AT) if n.endswith('.pak')); was = now = 0
    with ProcessPoolExecutor(3) as ex:
        for n, a, b in ex.map(told, f): was += a; now += b; print(f'{n:<22} {a / 1e6:6.2f} -> {b / 1e6:6.2f} MB')
    print(f'{"all":<22} {was / 1e6:6.2f} -> {now / 1e6:6.2f} MB')
