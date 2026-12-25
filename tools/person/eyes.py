#!/usr/bin/env python3
"""The eyes of everybody, painted anew into the upper left quarter of assets/person/03_eyes (skin.py puts the brows and lashes into the other half): white, veins, iris and pupil without any light in them, how far lids and brow
let the light in as alpha, and the normals of a cornea, which stands out of the ball. person.frag and web/portrait.js give the iris the colour that a face brings along; they count on its place, its size and IRIS, how light it is on
the average.  usage: eyes.py"""
import numpy as np
from PIL import Image
from bodies import *
N = 1024; H = N // 2; MID = np.array([[.1465, .3535], [.3535, .1484]]); RING = .0495; IRIS = .030; g = np.random.default_rng(3)
J, up, P, pics = everybody()[0]; d, t = P['eyes']['r'][0]; p = d['p'].astype(float); n = normals(d); uv = gaze(0, d) / 65535.
hd, ht = P['head']['r'][0]; hp = hd['p'].astype(float)
def smooth(a, b, x): k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
def blur(a, r):
    k = np.exp(-.5 * (np.arange(-3 * int(r + 1), 3 * int(r + 1) + 1) / r) ** 2); k /= k.sum(); m = len(k) // 2
    for ax in (0, 1): q = np.pad(a, [(m, m) if ax == b else (0, 0) for b in range(a.ndim)], mode='edge'); a = sum(w * np.take(q, np.arange(i, i + a.shape[ax]), ax) for i, w in enumerate(k))
    return a
def value(q, seed):      # noise of values, for fibres and blotches
    i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); h = lambda a, b: np.modf(np.sin((a * 127.1 + b * 311.7 + seed * 74.7)) * 43758.5453)[0] % 1
    return (h(i[..., 0], i[..., 1]) * (1 - f[..., 0]) + h(i[..., 0] + 1, i[..., 1]) * f[..., 0]) * (1 - f[..., 1]) + (h(i[..., 0], i[..., 1] + 1) * (1 - f[..., 0]) + h(i[..., 0] + 1, i[..., 1] + 1) * f[..., 0]) * f[..., 1]
idx, bar, _ = draw(uv * N, np.zeros(len(uv)), t, (H, H)); on = idx >= 0; tri = t[np.maximum(idx, 0)]; at = (p[tri] * bar[..., None]).sum(2); nm = (n[tri] * bar[..., None]).sum(2); nm /= np.maximum(np.linalg.norm(nm, axis=-1, keepdims=True), 1e-9)
yy, xx = (np.mgrid[0:H, 0:H] + .5) / N; col = np.zeros((H, H, 3)); col[:] = [.40, .355, .31]; alpha = np.ones((H, H)); nrm = np.zeros((H, H, 2))
for e, m in enumerate(MID):
    s = 1 if m[0] < .25 else -1; x, y = xx - m[0], yy - m[1]; r = np.hypot(x, y); a = np.arctan2(y, x); own = (np.abs(x - y - 0) + 1 > 0) & (np.hypot(x, y) < np.hypot(xx - MID[1 - e][0], yy - MID[1 - e][1]))
    # the white: yellowish, bluish towards the iris, red towards both corners, with a few veins that come from there
    side = np.abs(x) / .13; vein = np.zeros_like(r)
    for k in range(26):
        q = np.array([np.sign(g.random() - .5) * g.uniform(.095, .135), g.uniform(-.05, .05)]); w = np.arctan2(-q[1], -q[0]) + g.normal() * .35; wide = g.uniform(.0007, .0013); force = g.uniform(.25, .75)
        for step in range(int(g.uniform(18, 52))):
            vein = np.maximum(vein, force * (1 - step / 60) * np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2) / wide ** 2)); w += g.normal() * .32; q = q + np.array([np.cos(w), np.sin(w)]) * .0013
            if np.hypot(*q) < RING + .009: break
    white = np.array([.36, .325, .285]) * (1 - .06 * value(np.stack([xx, yy], -1) * 46, 2 + e))[..., None]; red = smooth(.45, 1.05, side)[..., None]; white = white * (1 - red) + white * np.array([1.02, .74, .68]) * red; white *= 1 - vein[..., None] * np.array([.14, .52, .50]); white *= 1 - .10 * np.exp(-((r - RING - .001) / .009) ** 2)[..., None] * np.array([1.2, 1., .7])
    # the iris: fibres from the pupil outwards, a frilled ring round it, lighter there, darker at the rim
    f = r / RING; fib = value(np.stack([a * 34, f * 3.2 + 7], -1), 5 + e) * .55 + value(np.stack([a * 78, f * 5 + 3], -1), 8 + e) * .45; frill = .40 + .035 * np.sin(a * 11 + e) + .03 * value(np.stack([a * 9, f * 0 + 1], -1), 11); l = .55 + .95 * fib ** 1.4; l *= 1 + .45 * np.exp(-((f - frill) / .10) ** 2); l *= 1 - .78 * smooth(.70, .98, f); l *= .72 + .28 * smooth(.30, .40, f)
    iris = np.stack([l * .104, l * .0450 * (1 + .12 * (fib - .5)), l * .0135], -1); iris = iris * (1 - .25 * np.exp(-((f - frill) / .13) ** 2))[..., None] + np.array([.115, .058, .022]) * (.25 * np.exp(-((f - frill) / .13) ** 2) * l)[..., None]
    pupil = 1 - smooth(.285, .335, f); iris = iris * (1 - pupil[..., None]) + .0035 * pupil[..., None]; rim = smooth(RING - .0055, RING + .0045, r + .0022 * (value(np.stack([a * 6, a * 0], -1), 17) - .5)); ring = (r > .0175) & (r < .047); iris[..., :] *= IRIS / (iris[ring] @ np.array([.3, .59, .11])).mean(); c = iris * (1 - rim[..., None]) + white * rim[..., None]; col[own] = c[own]
    # the ball and the cornea on it
    mine = on & own; v = p[p[:, 1] > 0 if s > 0 else p[:, 1] < 0]; ball = (v.max(0) + v.min(0)) / 2; q = mine & (r < RING + .001); a0 = np.median(at[mine & (np.abs(r - .058) < .003)], 0); ax = (a0 - ball) / np.linalg.norm(a0 - ball); w = at - ball; out = w - (w @ ax)[..., None] * ax; far = np.linalg.norm(out, axis=-1); dome = smooth(.0072, .0056, far); want = ax * np.sqrt(np.maximum(1 - (far / .0086) ** 2, .1))[..., None] + out / .0086; plain = w / np.maximum(np.linalg.norm(w, axis=-1, keepdims=True), 1e-9); want = plain * (1 - dome[..., None]) + want * dome[..., None]; want /= np.maximum(np.linalg.norm(want, axis=-1, keepdims=True), 1e-9)
    T = np.array([0, 1., 0]) - nm * nm[..., 1:2]; T /= np.maximum(np.linalg.norm(T, axis=-1, keepdims=True), 1e-9); B = np.cross(nm, T); B *= np.sign(B[..., 2:3]); nrm[mine] = np.stack([(want * T).sum(-1), (want * B).sum(-1)], -1)[mine]; print(NAMES[0], 'eye', e, 'middle of the ball', ball.round(4), 'looks', ax.round(3), 'iris', round(float(np.linalg.norm(out, axis=-1)[mine & (np.abs(r - RING) < .001)].mean()) * 1e3, 2), 'mm')
    # how much of the light in front of each place gets past lids, brow and nose: a hundred and more rays against the head
    near = np.linalg.norm(hp[ht].mean(1) - ball, axis=1) < .055; A, E1, E2 = hp[ht[near, 0]], hp[ht[near, 1]] - hp[ht[near, 0]], hp[ht[near, 2]] - hp[ht[near, 0]]; R = 160; k = np.arange(R) + .5; zz = np.sqrt(1 - k / R); fi = k * 2.399963; ray = np.stack([np.cos(fi) * np.sqrt(k / R), np.sin(fi) * np.sqrt(k / R), zz], 1)
    S = 6; ys, xs = np.nonzero(mine[S // 2::S, S // 2::S] & (far[S // 2::S, S // 2::S] < .0135) & ((w @ ax)[S // 2::S, S // 2::S] > 0)); see = np.zeros((len(range(S // 2, H, S)),) * 2); got = np.zeros_like(see)
    for j, i in zip(ys, xs):
        w_ = want[S // 2 + j * S, S // 2 + i * S]; u_ = np.cross(w_, [0, 0, 1.]); u_ /= np.linalg.norm(u_); D = ray @ np.stack([u_, np.cross(w_, u_), w_]); O = at[S // 2 + j * S, S // 2 + i * S] + w_ * .0004; h = np.cross(D[:, None], E2[None]); det = (h * E1[None]).sum(-1); inv = 1 / np.where(np.abs(det) < 1e-14, 1e-14, det); s_ = O - A; u = (s_[None] * h).sum(-1) * inv; q_ = np.cross(s_, E1); v_ = (D[:, None] * q_[None]).sum(-1) * inv; l_ = (E2 * q_).sum(-1)[None] * inv; hit = ((u >= 0) & (v_ >= 0) & (u + v_ <= 1) & (l_ > 1e-5)).any(1); see[j, i] = 1 - hit.mean(); got[j, i] = see[j, i] > .34
    for _ in range(40):      # carried on under the lids, a little darker all the way, for bodies with wider eyes and so that smaller copies of the picture do not mix darkness in
        q2 = np.pad(see * got, 1); q3 = np.pad(got, 1); s2 = sum(np.roll(q2, o, (0, 1)) for o in ((0, 1), (0, -1), (1, 0), (-1, 0)))[1:-1, 1:-1]; s3 = sum(np.roll(q3, o, (0, 1)) for o in ((0, 1), (0, -1), (1, 0), (-1, 0)))[1:-1, 1:-1]; new = (got == 0) & (s3 > 0); see[new] = (s2 / np.maximum(s3, 1))[new] * (.9 if _ < 4 else 1); got[new] = 1
    big = blur(np.asarray(Image.fromarray(see.astype(np.float32)).resize((H, H), Image.BICUBIC)), 3); print('   open: middle', big[int(m[1] * N), int(m[0] * N)].round(2), 'above', big[int((m[1] - .045) * N), int(m[0] * N)].round(2), 'below', big[int((m[1] + .045) * N), int(m[0] * N)].round(2)); alpha[own] = big[own]
nrm = blur(nrm, 1.5)
C, A_, R_ = (np.asarray(Image.open('%s/03_eyes_%s.jpg' % (ROOT, k)).convert(m)).copy() for k, m in (('c', 'RGB'), ('h', 'L'), ('n', 'RGB')))
Image.fromarray(np.vstack([np.uint8(srgb(col) * 255 + .5), np.uint8(np.repeat(alpha[..., None] * 255, 3, 2)), np.uint8(np.dstack([nrm * .5 + .5, np.zeros((H, H))]) * 255)])).save('/tmp/claude-0/s/108352178195/scratchpad/people/eyes_try.png')
C[:H, :H] = np.uint8(srgb(col) * 255 + .5); A_[:H, :H] = np.uint8(np.clip(alpha, 0, 1) * 255 + .5); R_[:H, :H, :2] = np.uint8(np.clip(nrm * .5 + .5, 0, 1) * 255 + .5); R_[:H, :H, 2] = int(.10 * 255)
Image.fromarray(C).save(ROOT + '/03_eyes_c.jpg', quality=93, subsampling=0); Image.fromarray(A_).save(ROOT + '/03_eyes_h.jpg', quality=92); Image.fromarray(R_).save(ROOT + '/03_eyes_n.jpg', quality=93, subsampling=0)
