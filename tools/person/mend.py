#!/usr/bin/env python3
"""Goes once more over the finished people (assets/person/body.bin and cast.bin, as pack.py and assemble_cast.py leave them): where skin came out through a top, round the neckline and on the shoulders, the cloth is lifted
until it lies over it; lips that stood open are closed, and the corners of the mouth, which hung, are raised. Nothing is added or taken away, corners only move; a second run finds hardly anything left to do.  usage: mend.py [look]   (look: says what it finds, writes nothing)"""
import os, sys, struct, zlib, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d, minimum_filter
from bodies import ROOT, CORNER, NAMES, normals, draw
TOPS = ('top_summer', 'top_autumn', 'top_winter', 'topvest', 'coatup', 'jacket'); OVER = .0018
def cloud(p, t, n):
    a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); l = np.linalg.norm(a, axis=1); g = np.random.default_rng(1); k = g.choice(len(t), n, p=l / l.sum()); b = g.random((n, 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); return np.einsum('kj,kjc->kc', b, p[t[k]]), a[k] / np.maximum(l[k], 1e-12)[:, None], k, b
def lift(d, t, skin):
    """moves the corners d['p'] in place; -> how high the skin stood over the cloth, before and after (mm, share of the places looked at)"""
    p = d['p'].astype(float); _, same = np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True); same = same.ravel(); near = (p[t][:, :, 2] > 1.34).all(1) & (np.abs(p[t][:, :, 1]) < .24).all(1); T = t[near]
    if not len(T): return None
    sp, sn = skin; tree = cKDTree(sp); told = []
    for turn in range(9):
        c, cn, k, b = cloud(p, T, 60000); dist, i = tree.query(c, k=5); w = 1 / (dist + 1e-4); w /= w.sum(1, keepdims=True); q = (sp[i] * w[..., None]).sum(1); n = (sn[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); h = ((c - q) * n).sum(1); m = (dist[:, 0] < .022) & (h > -.018); under = np.where(m, OVER - h, 0); told.append((float((m & (h < 0)).mean()), float(-1000 * min(0, h[m].min() if m.any() else 0))))
        if turn == 8 or not (under > .0003).any(): break
        # each corner goes as far as the lowest place of the triangles round it asks for, all corners at one place together
        far = np.zeros(same.max() + 1); way = np.zeros((len(far), 3)); u = np.maximum(under, 0)
        for e in range(3): j = same[T[k, e]]; np.maximum.at(far, j, u * (b[:, e] > .12)); np.add.at(way, j, n * u[:, None])
        l = np.linalg.norm(way, axis=1, keepdims=True); p += (way / np.maximum(l, 1e-12) * far[:, None])[same]
    d['p'][:] = p; return told[0], told[-1]
def step(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def seam(d, t, px=1e-4):
    """the line between the lips, seen from in front, at places from the middle to the corner: height, and how high the gap is where it is more than 2 mm deep; both sides together"""
    p = d['p'].astype(float); q = p[t]; f = p[:, 0].max(); m = (q[:, :, 0] > f - .10).all(1) & (np.abs(q[:, :, 1]) < .045).all(1) & (q[:, :, 2] > 1.53).all(1) & (q[:, :, 2] < 1.64).all(1)
    _, _, Z = draw(np.stack([400 + p[:, 1] / px, (1.63 - p[:, 2]) / px], 1), p[:, 0], t[m], (800, 1000)); Z[Z < -1] = f - .05; ys = np.arange(0, .0241, .002); out = []
    for y in ys:
        w = []
        for e in (-1, 1):
            c = Z[:, int(400 + e * y / px)]; a = maximum_filter1d(c, 45, origin=22); b = maximum_filter1d(c, 45, origin=-22); notch = np.minimum(a, b) - c; k = 380 + int(np.argmax(notch[380:760])); g = np.nonzero(notch > .002)[0]; g = g[np.abs(g - k) < 40]; w.append((1.63 - (g.mean() if len(g) > 2 else k) * px, len(g) * px, notch[k]))
        out.append(np.mean(w, 0))
    return ys, np.array(out)
def mouth(name, P):
    ys, s = seam(*P['head'][0]); mid = np.median(s[:3, 0]); ok = s[:, 2] > .0008; z = np.interp(ys, ys[ok], s[ok, 0]); z = np.convolve(np.pad(z, 1, 'edge'), [.25, .5, .25], 'valid'); g = np.convolve(np.pad(s[:, 1], 1, 'edge'), [.25, .5, .25], 'valid'); end = z[(ys > .017) & ok].mean() if ((ys > .017) & ok).any() else z[-3]; up = max(0, .0016 - (end - mid)); shut = np.maximum(0, g - .0009)
    if up < .0002: up = 0
    if shut.max() < .0004: shut[:] = 0
    if not up and not shut.any(): return False
    def dz(y, h):
        a = np.abs(y); c = np.interp(a, ys, z); w = np.interp(a, ys, shut) * step(.034, .022, a); v = h - c; o = np.where(v > 0, -.4, .6) * step(0, .0005, np.abs(v)) * step(.015, .006, np.abs(v)) * w; return o + up * step(.007, .021, a) * step(.044, .025, a) * np.exp(-(v / .015) ** 2)
    for d, t in P['head']:
        p = d['p'].astype(float); m = p[:, 0] > p[:, 0].max() - .075; y, h = p[m, 1], p[m, 2]; e = 1e-4; n = normals(d)[m]; gy, gz = (dz(y + e, h) - dz(y - e, h)) / (2 * e), (dz(y, h + e) - dz(y, h - e)) / (2 * e); k = n[:, 2] / np.maximum(1 + gz, .5); n = np.stack([n[:, 0], n[:, 1] - gy * k, k], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = np.round(np.nan_to_num(n) * 511).astype(int) & 1023; w = d['n'].copy(); w[m] = (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (w[m] >> 30) << 30).astype('<u4'); far = np.abs(dz(y, h)) > 2e-5; keep = d['n'].copy(); keep[np.nonzero(m)[0][far]] = w[np.nonzero(m)[0][far]]; d['n'][:] = keep; new = d['p'].copy(); new[m, 2] += dz(y, h); d['p'][:] = new
    print('%-7s lips: open by %.1f mm, corners %.1f mm above the middle; the corners raised by %.1f mm' % (name, 1000 * g.max(), 1000 * (end - mid), 1000 * up)); return True
def within(name, P, px=5e-4):      # what lies inside the head (the lower rim of its picture) stays 6 mm behind the skin of the face: beside an old nose it came out
    any_ = False
    for r, (d, t) in enumerate(P['head']):
        p = d['p'].astype(float); deep = d['uv'][:, 1] > 65200; q = p[t]; m = ~deep[t].any(1) & (q[:, :, 0] > .02).all(1); xy = np.stack([160 + p[:, 1] / px, (1.72 - p[:, 2]) / px], 1); i, _, Z = draw(xy, p[:, 0], t[m], (320, 400)); Z = minimum_filter(np.where(i < 0, 9., Z), 9); k = np.nonzero(deep & (p[:, 0] > .02))[0]; a = np.round(xy[k]).astype(int).clip(0, [319, 399]); f = Z[a[:, 1], a[:, 0]]; over = np.where(f < 8, p[k, 0] - (f - .006), 0); b = over > 1e-5
        if b.any(): new = d['p'].copy(); new[k[b], 0] -= over[b]; d['p'][:] = new; any_ = True; r or print('%-7s %d corners from inside the head lay in its skin, up to %.1f mm too far out' % (name, b.sum(), 1000 * over.max()))
    return any_
def parts_of(b, o=0):
    """the same walk as bodies.body, but with views that can be written: b is a bytearray"""
    parts, bones = struct.unpack_from('<HH', b, o); o += 4 + 14 * bones; out = {}
    for _ in range(parts):
        l = b[o]; name = b[o + 1:o + 1 + l].decode(); o += 1 + l; n = b[o + 2]; o += 3; s = struct.unpack_from('<%dI' % (2 * n), b, o); o += 8 * n; r = []
        for q in range(n): d = np.frombuffer(b, CORNER, s[2 * q], o); o += 32 * s[2 * q]; r.append((d, np.frombuffer(b, '<u4', s[2 * q + 1], o).reshape(-1, 3).astype(np.int64))); o += 4 * s[2 * q + 1]
        out[name] = r
    return out
def person(name, P):
    d, t = P['hands'][0]; v = d['p'].astype(float); near = (v[t][:, :, 2] > 1.30).all(1); p, n, _, _ = cloud(v, t[near], 250000); skin = p, n; any_ = within(name, P) | mouth(name, P)
    for k in TOPS:
        for r, (d, t) in enumerate(P.get(k, ())):
            old = d['p'].copy(); told = lift(d, t, skin); 
            if told is None: continue
            far = np.abs(d['p'] - old).max() * 1000; any_ |= far > .05
            if r == 0: print('%-7s %-11s skin over the cloth: %.2f %% of it, up to %.1f mm; now %.2f %%, %.1f mm; a corner moved %.1f mm at most' % (name, k, 100 * told[0][0], told[0][1], 100 * told[1][0], told[1][1], far))
    return any_
def put(path, data): open(path + '.t', 'wb').write(data); os.replace(path + '.t', path)      # never in place: the working trees share their files
if __name__ == '__main__':
    look = sys.argv[1:] == ['look']; a = bytearray(open(ROOT + '/body.bin', 'rb').read()); new = person(NAMES[0], parts_of(a, 4))
    if new and not look: put(ROOT + '/body.bin', bytes(a))
    d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = bytearray(np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes()); people, pics = struct.unpack_from('<HH', raw, 4); o = 8; new = False
    for _ in range(pics): o += 1 + raw[o]
    for k in range(people): l, = struct.unpack_from('<I', raw, o); new |= person(NAMES[k + 1], parts_of(raw, o + 8)); o += 4 + l
    if new and not look: q = np.frombuffer(raw, np.uint8).reshape(-1, st); q = np.diff(q, axis=0, prepend=np.zeros((1, st), np.uint8)); put(ROOT + '/cast.bin', d[:8] + zlib.compress(q.T.tobytes(), 9))
