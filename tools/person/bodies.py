"""Reads what the engine reads: assets/person/body.bin and cast.bin (pack.py, assemble_cast.py) back into arrays, and draws a mesh into a picture. For the tools that make the web page's faces and portraits."""
import os, struct, zlib, numpy as np
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'person')
CORNER = np.dtype([('p', '<3f4'), ('n', '<u4'), ('uv', '<2u2'), ('b', '4u1'), ('w', '4u1'), ('x', '4u1')])
NAMES = ['player', 'ada', 'mei', 'ruth', 'ines', 'kofi', 'jun', 'walt']
GAZE = [[-.0146, -.0091, .0139, -.0048], [-.0013, -.0020, .0009, .0022], [-.0036, -.0048, .0030, .0002], [-.0022, -.0061, .0017, -.0018], [-.0019, -.0064, .0014, -.0021], [-.0210, -.0134, .0202, -.0092], [.0011, -.0090, -.0016, -.0043], [-.0069, -.0219, .0061, -.0172]]
def gaze(n, d):      # the uv of the eyes of body n so that they look straight ahead, as loadPeople() in src/person.cpp moves them
    g = np.array(GAZE[n]).reshape(2, 2); return np.clip(np.round(d['uv'] - 65535 * g[np.where(d['p'][:, 1] > 0, 0, 1)]), 0, 65535).astype('<u2')
def body(b, o=0):
    """-> rest places of the bones, parents, {part: dict(layer, kind, r=[(corners, triangles)...])}"""
    parts, bones = struct.unpack_from('<HH', b, o); o += 4; J = np.zeros((bones, 3)); up = []; out = {}
    for k in range(bones): *J[k], u = struct.unpack_from('<3fh', b, o); up.append(u); o += 14
    for _ in range(parts):
        l = b[o]; name = b[o + 1:o + 1 + l].decode(); o += 1 + l; layer, kind, n = b[o:o + 3]; o += 3; s = np.frombuffer(b, '<u4', 2 * n, o).reshape(-1, 2); o += 8 * n; r = []
        for nv, ni in s: d = np.frombuffer(b, CORNER, nv, o); o += 32 * int(nv); r.append((d, np.frombuffer(b, '<u4', ni, o).reshape(-1, 3).astype(np.int64))); o += 4 * int(ni)
        out[name] = dict(layer=layer, kind=kind, r=r)
    return J, up, out
def everybody():
    """a list: the player, then the cast; each (J, parents, parts, pictures by layer: file names without their _c.jpg)"""
    a = open(ROOT + '/body.bin', 'rb').read(); J, up, P = body(a, 4); own = {}; [own.setdefault(p['layer'], '%02d_%s' % (p['layer'], n)) for n, p in P.items()]; all_ = [(J, up, P, own)]
    d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes(); assert raw[:4] == b'CAST'
    people, pics = struct.unpack_from('<HH', raw, 4); o = 8; names = {}
    for k in range(pics): l = raw[o]; q = raw[o + 1:o + 1 + l].decode(); o += 1 + l; names[k] = own[P[q[1:]]['layer']] if q[0] == '=' else q
    for _ in range(people): l, = struct.unpack_from('<I', raw, o); all_.append((*body(raw, o + 8), names)); o += 4 + l
    return all_
def normals(d):
    n = d['n'].astype(np.int64); q = np.stack([n & 1023, n >> 10 & 1023, n >> 20 & 1023], 1); q = np.where(q > 511, q - 1024, q) / 511.; return q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
def picture(name, what='c', size=None):
    from PIL import Image
    im = Image.open('%s/%s_%s.jpg' % (ROOT, name, what)); im = im.resize((size, size), Image.BOX) if size and im.size[0] != size else im; return np.asarray(im.convert('L' if what == 'h' else 'RGB'), np.float32) / 255
def linear(c): c = np.asarray(c, float); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def draw(xy, z, tri, size, zbuf=None):
    """xy: places in pixels, z: nearer is larger. -> which triangle is seen at the middle of each pixel (-1: none), its weights, depth"""
    W, H = size; idx = np.full((H, W), -1, np.int32); bar = np.zeros((H, W, 3), np.float32); Z = np.full((H, W), -1e9, np.float64) if zbuf is None else zbuf
    A, B, C = xy[tri[:, 0]], xy[tri[:, 1]], xy[tri[:, 2]]; lo = np.floor(np.minimum(np.minimum(A, B), C) - .5).astype(int); hi = np.ceil(np.maximum(np.maximum(A, B), C) - .5).astype(int); det = (B[:, 0] - A[:, 0]) * (C[:, 1] - A[:, 1]) - (C[:, 0] - A[:, 0]) * (B[:, 1] - A[:, 1])
    for k in np.nonzero((np.abs(det) > 1e-12) & (hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < W) & (lo[:, 1] < H))[0]:
        x0, y0, x1, y1 = max(lo[k, 0], 0), max(lo[k, 1], 0), min(hi[k, 0], W - 1), min(hi[k, 1], H - 1)
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); a, b, c = A[k], B[k], C[k]; u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det[k]; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det[k]; w = 1 - u - v; d = w * z[tri[k, 0]] + u * z[tri[k, 1]] + v * z[tri[k, 2]]; s = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6) & (d > Z[y0:y1 + 1, x0:x1 + 1])
        if s.any(): idx[y0:y1 + 1, x0:x1 + 1][s] = k; Z[y0:y1 + 1, x0:x1 + 1][s] = d[s]; bar[y0:y1 + 1, x0:x1 + 1][s] = np.stack([w[s], u[s], v[s]], 1)
    return idx, bar, Z
