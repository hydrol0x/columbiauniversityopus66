#!/usr/bin/env python3
"""Goes once more over the finished people (assets/person/body.bin and cast.bin, as pack.py and assemble_cast.py leave them): where skin came out through a top, round the neckline and on the shoulders, the cloth is lifted
until it lies over it; the collar of the walker is drawn up to the neck; lips that stood open are closed, and the corners of the mouth, which hung, are raised. Nothing is added or taken away, corners only move; a second run finds hardly anything left to do.  usage: mend.py [look]   (look: says what it finds, writes nothing)"""
import os, sys, struct, zlib, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d, minimum_filter
from bodies import ROOT, CORNER, NAMES, normals, draw
TOPS = ('top_summer', 'top_autumn', 'top_winter', 'topvest', 'coatup', 'jacket'); OVER = .0018
def cloud(p, t, n):
    a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); l = np.linalg.norm(a, axis=1); g = np.random.default_rng(1); k = g.choice(len(t), n, p=l / l.sum()); b = g.random((n, 2)); f = b.sum(1) > 1; b[f] = 1 - b[f]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); return np.einsum('kj,kjc->kc', b, p[t[k]]), a[k] / np.maximum(l[k], 1e-12)[:, None], k, b
def welded(p): return np.unique(np.round(p / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
def facing(p, t, same):      # the normal of the shape itself in every corner, the same where corners lie in one place
    a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); n = np.zeros((same.max() + 1, 3)); [np.add.at(n, same[t[:, e]], a) for e in range(3)]; return (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15))[same]
def turn(d, was, now):      # the normals of the corners go round with the shape
    n = normals(d).astype(float); v = np.cross(was, now); c = (was * now).sum(1, keepdims=True); n = n * c + np.cross(v, n) + v * (v * n).sum(1, keepdims=True) / np.maximum(1 + c, .2); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q = np.round(np.nan_to_num(n) * 511).astype(int) & 1023; d['n'][:] = np.where((np.abs(was - now) > 1e-3).any(1), (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (d['n'] >> 30) << 30).astype('<u4'), d['n'])
AXIS = -.022; STEP = np.radians(np.arange(-180, 180, 5))
def round_(a, x, turns=3):      # a value for every five degrees round the neck, made even, at the angles x
    for _ in range(turns): a = .25 * np.roll(a, 1, 0) + .5 * a + .25 * np.roll(a, -1, 0)
    a = np.concatenate([a, a[:1]]); return np.stack([np.interp(x, np.append(STEP, np.pi), a[:, k]) for k in range(a.shape[1])], 1)
def edge(d, t, axis):      # the upper edge of the collar: 72 places round the neck
    c, _, _, _ = cloud(d['p'].astype(float), t[(d['p'][t][:, :, 2] > 1.38).all(1)], 200000); a = np.arctan2(c[:, 1], c[:, 0] - axis); r = np.hypot(c[:, 1], c[:, 0] - axis); out = []
    for x in STEP: m = (np.cos(a - x) > .9986) & (r < .125); q = c[m]; out.append(q[np.argsort(q[:, 2])[-12:]].mean(0))
    return np.array(out)
def even(P, name, axis):      # nicks and waves in the edge of a collar are taken out: at every angle the whole rib, both layers of it, goes by as much as the edge there is off its own smooth line
    d, t = P[name][0]; fine = np.radians(np.arange(-180, 180, 1.5)); n = len(fine); c, _, _, _ = cloud(d['p'].astype(float), t[(d['p'][t][:, :, 2] > 1.38).all(1)], 600000); a = np.arctan2(c[:, 1], c[:, 0] - axis); r = np.hypot(c[:, 1], c[:, 0] - axis); E = np.zeros((n, 3))
    for k, x in enumerate(fine): q = c[(np.cos(a - x) > .99991) & (r < .125)]; E[k] = q[np.argsort(q[:, 2])[-5:]].mean(0)
    g = np.exp(-(np.minimum(np.arange(n), n - np.arange(n)) * 1.5 / 14) ** 2); far = np.fft.ifft(np.fft.fft(E, axis=0) * np.fft.fft(g / g.sum())[:, None], axis=0).real - E
    for d, t in P[name]:
        p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); x = np.arctan2(p[:, 1], p[:, 0] - axis); f = lambda A: np.stack([np.interp(x, np.append(fine, np.pi), np.append(A[:, k], A[0, k])) for k in range(3)], 1); p += f(far) * step(.034, .014, np.linalg.norm(p - f(E), axis=1))[:, None]; d['p'][:] = p; turn(d, was, facing(p, t, same))
def hug(P, name, skin, axis, near, front, up=1):
    """draws the collar up to the neck: near metres from it at nape and sides, front metres at the throat. All of the rib goes together, the shirt follows as far as 8 cm; -> how far the edge moved"""
    E = edge(*P[name][0], axis); th = STEP; sp, _ = skin; a = np.arctan2(sp[:, 1], sp[:, 0] - axis); r = np.hypot(sp[:, 1], sp[:, 0] - axis); zt = E[:, 2] + up * np.interp(np.abs(np.degrees(th)), [0, 40, 75, 110, 145, 180], [0, .003, .010, .017, .017, .009]); out = []
    for x, z in zip(th, zt): m = (np.cos(a - x) > .9986) & (np.abs(sp[:, 2] - z) < .003); out.append(r[m].max() if m.any() else np.nan)
    rn = np.array(out); rn = np.where(np.isnan(rn), np.interp(th, th[~np.isnan(rn)], rn[~np.isnan(rn)]), rn) + near + (front - near) * step(.2, .9, np.cos(th)); D = np.stack([axis + rn * np.cos(th), rn * np.sin(th), zt], 1) - E; r0 = np.hypot(E[:, 1], E[:, 0] - axis); D *= step(-.004, .004, r0 - rn)[:, None]
    for d, t in P[name]:
        p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); x = np.arctan2(p[:, 1], p[:, 0] - axis); far = np.linalg.norm(p - round_(E, x), axis=1); p += round_(D, x) * (step(.080, .016, far) * (p[:, 2] > 1.36))[:, None]; d['p'][:] = p; turn(d, was, facing(p, t, same))
    return np.linalg.norm(D, axis=1).max()
def unfold(P, name, axis):
    """where the rib had folded over itself: the two nearest corners of a triangle that looks inwards become one place, larger ones go to the middle of their neighbours, until every triangle of the outside looks out; -> how many there were, how many are left"""
    E = edge(*P[name][0], axis); most = left = 0
    for d, t in P[name]:
        p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); N = same.max() + 1; q = np.zeros((N, 3)); q[same] = p; x = np.arctan2(p[:, 1], p[:, 0] - axis); o = np.stack([np.cos(x), np.sin(x), 0 * x + .5], 1); face = np.zeros(N); np.add.at(face, same, (normals(d) * o).sum(1)); face /= np.bincount(same); far = np.linalg.norm(p - round_(E, x), axis=1); near = np.zeros(N, bool); near[same[far < .032]] = True; out = np.zeros((N, 3)); out[same] = o; ring = face > .15; to = np.arange(N); first = True
        for go in range(120):
            T = to[same[t]]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; T = T[ring[T].all(1) & near[T].any(1)]; g = np.cross(q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]); a = np.linalg.norm(g, axis=1); bad = np.nonzero(((g * out[T].mean(1)).sum(1) < .15 * a) & (a > 2e-7))[0]
            if first: most += len(bad); first = False
            if not len(bad): break
            L = np.linalg.norm(q[T[bad]] - q[np.roll(T[bad], -1, 1)], axis=2); k = np.unravel_index(L.argmin(), L.shape)
            if L[k] < (.004 if go < 60 else .012): u, v = T[bad[k[0]]][[k[1], (k[1] + 1) % 3]]; q[u] = q[v] = (q[u] + q[v]) / 2; to[to == v] = u; continue
            e = np.unique(T[bad]); a = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a = np.unique(np.concatenate([a, a[:, ::-1]]), axis=0); m = np.zeros((N, 3)); np.add.at(m, a[:, 0], q[a[:, 1]]); c = np.bincount(a[:, 0], minlength=N)[:, None]; q[e] += .4 * (m[e] / np.maximum(c[e], 1) - q[e])
        left += len(bad); now = to[same]; d['p'][:] = q[now]; turn(d, was, facing(d['p'].astype(float), t, now))
    return most, left
def relight(P, name, axis):      # corners of the outside of the rib whose normal still points into the shirt get the one of the triangles of the outside that they carry; what they carry inside nobody sees
    E = edge(*P[name][0], axis); many = 0
    for d, t in P[name]:
        p = d['p'].astype(float); x = np.arctan2(p[:, 1], p[:, 0] - axis); o = np.stack([np.cos(x), np.sin(x), 0 * x + .5], 1); a = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); big = np.linalg.norm(a, axis=1); a = a * ((a * o[t].mean(1)).sum(1) > .7 * big)[:, None] * (big > 1e-5)[:, None]; n = np.zeros_like(p); [np.add.at(n, t[:, e], a) for e in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-15); m = (np.linalg.norm(p - round_(E, x), axis=1) < .034) & ((n * o).sum(1) > .3) & ((normals(d) * o).sum(1) < .35); q = np.round(n[m] * 511).astype(int) & 1023; d['n'][m] = (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20 | (d['n'][m] >> 30) << 30).astype('<u4'); many += int(m.sum())
    return many
def tuck(P, name, axis):      # the turned-in hem keeps to the inside: where it bulged further out than the edge it came through the rib
    E = edge(*P[name][0], axis); re = np.hypot(E[:, 1], E[:, 0] - axis)[:, None]
    for d, t in P[name]:
        p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); x = np.arctan2(p[:, 1], p[:, 0] - axis); r = np.hypot(p[:, 1], p[:, 0] - axis); e = round_(E, x); far = np.linalg.norm(p - e, axis=1); m = ((was * np.stack([np.cos(x), np.sin(x), 0 * x], 1)).sum(1) < -.3) & (far < .032) & (p[:, 2] < e[:, 2] - .004); k = np.where(m, np.minimum(1, (round_(re, x)[:, 0] - .0025) / r), 1); p[:, 0] = axis + (p[:, 0] - axis) * k; p[:, 1] *= k; d['p'][:] = p; turn(d, was, facing(p, t, same))
def lift(d, t, skin):
    """moves the corners d['p'] in place, both layers of a hem together and neighbours nearly alike, so that nothing tears; -> how high the skin stood over the cloth, before and after (mm, share of the places looked at)"""
    p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); T = t[(p[t][:, :, 2] > 1.34).all(1) & (np.abs(p[t][:, :, 1]) < .24).all(1)]; told = []
    if not len(T): return None
    sp, sn = skin; tree = cKDTree(sp); own = np.unique(T)
    for go in range(9):
        c, cn, k, b = cloud(p, T, 60000); dist, i = tree.query(c, k=5); w = 1 / (dist + 1e-4); w /= w.sum(1, keepdims=True); q = (sp[i] * w[..., None]).sum(1); n = (sn[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); h = ((c - q) * n).sum(1); m = (dist[:, 0] < .016) & (h > -.012) & ((cn * n).sum(1) > .5); u = np.where(m, np.maximum(OVER - h, 0), 0); told.append((float((m & (h < 0)).mean()), float(-1000 * min(0, h[m].min() if m.any() else 0))))
        if go == 8 or not (u > .0003).any() or go == 0 and not (m & (h < 0)).any(): break      # where no skin shows nothing is moved
        wet = np.nonzero(u > 0)[0]; full = cKDTree(c[wet]); f = np.zeros(len(own)); dd, jj = full.query(p[own], k=np.arange(1, 25), distance_upper_bound=.012); ok = np.isfinite(dd); uu = np.append(u[wet], 0)[np.where(ok, jj, len(wet))]; f = (uu * np.where(ok, step(.012, .003, dd), 0)).max(1)      # the highest need round about
        around = cKDTree(p[own]); dd, jj = around.query(p[own], k=16); g = np.exp(-(dd / .009) ** 2); f = np.maximum((f[jj] * g).sum(1) / g.sum(1), .6 * f); _, i = tree.query(p[own], k=60); way = sn[i].mean(1); way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9)
        mv = np.zeros((same.max() + 1, 3)); ct = np.zeros(len(mv)); np.add.at(mv, same[own], way * f[:, None]); np.add.at(ct, same[own], 1); p += (mv / np.maximum(ct, 1)[:, None])[same]
    d['p'][:] = p; turn(d, was, facing(p, t, same)); return told[0], told[-1]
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
def unshade(P, name, axis, path):
    """the shade that the old folds had thrown on the cloth at the collar is painted into its picture (_h, a grey): once they are out it stands there as a dark slit. Within 4 cm of the edge the outside gets no darker than .93; the rest of the picture keeps its values"""
    from PIL import Image, ImageFilter
    im = Image.open(path); h = np.asarray(im).astype(float); H, W = h.shape[:2]; E = edge(*P[name][0], axis); d, t = P[name][0]; p = d['p'].astype(float); uv = d['uv'].astype(float) / 65535 * [W, H]; x = np.arctan2(p[:, 1], p[:, 0] - axis); near = np.clip((.045 - np.linalg.norm(p - round_(E, x), axis=1)) / .008, 0, 1); m = np.zeros((H, W)); o = np.stack([np.cos(x), np.sin(x), 0 * x + .5], 1); out = (normals(d) * o).sum(1) > .15
    for a in t[(near[t] > 0).any(1) & out[t].all(1)]:
        q = uv[a]; x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 1, [W - 1, H - 1]); gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); D = (q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (q[1, 1] - q[0, 1])
        if abs(D) < 1e-9: continue
        b = ((gx - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[2, 0] - q[0, 0]) * (gy - q[0, 1])) / D; c = ((q[1, 0] - q[0, 0]) * (gy - q[0, 1]) - (gx - q[0, 0]) * (q[1, 1] - q[0, 1])) / D; r = .06 + 1.5 / max(np.ptp(q, 0).max(), 1.5); k = (b > -r) & (c > -r) & (b + c < 1 + r); v = (near[a[0]] * (1 - b - c) + near[a[1]] * b + near[a[2]] * c).clip(0, 1); m[y0:y1 + 1, x0:x1 + 1] = np.maximum(m[y0:y1 + 1, x0:x1 + 1], v * k)
    if h.ndim == 3: m = m[..., None]
    new = h + (np.maximum(h, 237) - h) * m; far = np.abs(new - h).max(); share = (np.abs(new - h) > 2).mean()
    if far > 2: Image.fromarray(np.round(new).astype(np.uint8)).save(path + '.t', 'JPEG', qtables=im.quantization, subsampling=0 if h.ndim == 2 else __import__('PIL.JpegImagePlugin', fromlist=['x']).get_sampling(im)); os.replace(path + '.t', path)
    return far, share
def person(name, P):
    d, t = P['hands'][0]; v = d['p'].astype(float); near = (v[t][:, :, 2] > 1.30).all(1); p, n, _, _ = cloud(v, t[near], 250000); skin = p, n; any_ = within(name, P) | mouth(name, P)
    before = P['top_autumn'][0][0]['p'].astype(float).copy() if name == 'player' else None
    for k in TOPS[:2] if name == 'player' else ():      # the walker's own shirt and pullover stood off from the neck
        folds = unfold(P, k, AXIS); even(P, k, AXIS); gone = max(hug(P, k, skin, AXIS, .0018 + .001 * (k != 'top_summer'), .005, u) for u in (1, 0, 0)); tuck(P, k, AXIS); again = unfold(P, k, AXIS); relight(P, k, AXIS); any_ = True; print('player  %-11s collar drawn up to the neck, its edge by %.1f mm at most; triangles of the rib folded over: %d, %d and in the end %d' % (k, 1000 * gone, folds[0], again[0], again[1]))
    if name == 'player' and 'topb_autumn' in P:      # the hood goes along with the pullover it is sewn to
        went = P['top_autumn'][0][0]['p'].astype(float) - before; tree = cKDTree(before)
        for d, t in P['topb_autumn']: p = d['p'].astype(float); same = welded(p); was = facing(p, t, same); dd, j = tree.query(p, k=24); w = np.exp(-(dd / (dd[:, :1] + .010)) ** 2 * 2); p += (went[j] * w[..., None]).sum(1) / w.sum(1, keepdims=True); d['p'][:] = p; turn(d, was, facing(p, t, same))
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
    if not look:
        for k, pic in zip(TOPS[:2], ('04_top_summer_h.jpg', '06_top_autumn_h.jpg')): far, share = unshade(parts_of(a, 4), k, AXIS, ROOT + '/' + pic); print('player  %-11s old shade at the collar taken out of the picture: %d of 255 at most, on %.2f %% of it' % (k, far, 100 * share))
    d = open(ROOT + '/cast.bin', 'rb').read(); size, st = struct.unpack_from('<II', d); raw = bytearray(np.cumsum(np.frombuffer(zlib.decompress(d[8:]), np.uint8).reshape(st, -1).T, axis=0, dtype=np.uint8).tobytes()); people, pics = struct.unpack_from('<HH', raw, 4); o = 8; new = False
    for _ in range(pics): o += 1 + raw[o]
    for k in range(people): l, = struct.unpack_from('<I', raw, o); new |= person(NAMES[k + 1], parts_of(raw, o + 8)); o += 4 + l
    if new and not look: q = np.frombuffer(raw, np.uint8).reshape(-1, st); q = np.diff(q, axis=0, prepend=np.zeros((1, st), np.uint8)); put(ROOT + '/cast.bin', d[:8] + zlib.compress(q.T.tobytes(), 9))
