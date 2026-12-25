"""Short hair as a barber leaves it: a hairline, short sides, longer locks on top that all lie their own way. A thin dark shell over the scalp, and on it cards of strands that grow from their roots, bend under their weight and lie on what is below. No picture or mesh of others is in it.
cut(v, n, J, style, seed) -> {'': lods, 'top': lods, 'cap': lods}: below the rim of a cap, above it, and the lower part pressed flat by one; each lod: v uv n tri shade root (number of the point of v from which the weights come). picture(N) -> N x N grey and cover for all styles"""
import numpy as np
from skeleton import *
#            on top   sides   how steep  forward sideways fringe up
STYLES = {1: (.017, .012, .60, .9, .10, .3), 2: (.046, .017, .50, .50, .85, .75), 3: (.028, .014, .42, 1., .25, -.1), 4: (.040, .020, .42, .15, -1., .55)}      # crew cut, swept aside, combed forward, parted
LINE = np.array([(0, .058), (16, .060), (28, .064), (38, .058), (47, .040), (55, .018), (62, .006), (67, -.012), (71, -.026), (79, -.026), (81, .006), (85, .016), (97, .016), (103, .004), (108, -.022), (116, -.042), (132, -.058), (150, -.064), (180, -.066)])      # hairline: height over the eyes by the angle from the nose round to the neck
SHELL, LOCK = .36, 8      # of the picture: height of the shell's strip; the rest are upright locks side by side, the last two only wisps
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def around(p, J): return np.degrees(np.arctan2(np.abs(p[..., 1]), p[..., 0] - J[ID['eye_l']][0] + .083))
def inside(p, J): return p[..., 2] - J[ID['eye_l']][2] - np.interp(around(p, J), LINE[:, 0], LINE[:, 1])      # metres above the hairline
def rim(p, J): return J[ID['eye_l']][2] + .040 + .26 * np.clip(p[..., 0] - J[ID['head']][0] - .03, -.2, .2) - .012 * np.clip((J[ID['head']][0] + .03 - p[..., 0]) / .09, 0, 1)
def cut(v, n, J, style, seed, faces):
    top, side, steep, ahead, aside, up_ = STYLES[style]; g = np.random.default_rng(seed); e = J[ID['eye_l']]; crown = np.array([e[0] - .125, .010 * np.sign(aside), v[:, 2].max()])
    def ground(x):      # smooth surface of the head under x: a place on it and its normal
        d = ((v - x) ** 2).sum(1); i = np.argpartition(d, 5)[:5]; k = 1 / (d[i] + 4e-6); k /= k.sum(); m = k @ n[i]; m /= np.linalg.norm(m); return x - m * float(k @ ((x - v[i]) * m).sum(1)), m
    fields = lambda p: (inside(p, J), smooth(.030, .075, p[:, 2] - e[2]), smooth(.02, -.05, p[:, 0] - e[0] + .08)); s, high, _ = fields(v)
    a = np.linalg.norm(np.cross(v[faces[:, 1]] - v[faces[:, 0]], v[faces[:, 2]] - v[faces[:, 0]]), axis=1) * (inside(v[faces].mean(1), J) > -.01); f_ = g.choice(len(faces), 14000, p=a / a.sum()); k_ = g.dirichlet([1, 1, 1], len(f_)); RP = np.einsum('ij,ijk->ik', k_, v[faces[f_]]); RN = np.einsum('ij,ijk->ik', k_, n[faces[f_]]); RN /= np.linalg.norm(RN, axis=1, keepdims=True); RI = faces[f_, k_.argmax(1)]; Rs, Rh, Rb = fields(RP); above = (RP[:, 2] > rim(RP, J)) & (Rh > .1)      # places where hair may grow, evenly strewn
    def flow(p, m, hi, bk):      # which way it is combed there
        away = p - crown; away = away / max(np.linalg.norm(away), 1e-6); t = away * (1 - hi) * .5 + np.array([-.30, 0, -1.]) * (1 - hi) + hi * ((1 - bk) * np.array([ahead, aside, 0]) + bk * (away + [0, .25 * aside, -.2])); t = t - m * (t @ m); return t / max(np.linalg.norm(t), 1e-6)
    def grow(space, mask, segs, wide, seed2):
        g = np.random.default_rng(seed2); ids = []
        for i in np.nonzero(mask)[0]:
            if len(ids) and np.min(((RP[ids] - RP[i]) ** 2).sum(1)) < space ** 2: continue
            ids.append(i)
        C = []
        for i in ids:
            hi, bk = Rh[i], Rb[i]; p, m = RP[i], RN[i]; t = flow(p, m, hi, bk); edge = np.clip(Rs[i] / .030, 0, 1); front = (1 - bk) * smooth(.030, .008, Rs[i]) * (hi > .3); L = (side * (.40 + .60 * edge) * (1 - hi) + top * hi) * g.uniform(.75, 1.2); layer = g.uniform(.25, 1.)
            a = (steep * hi + .30 * (1 - hi)) * g.uniform(.7, 1.3); d = t * np.sqrt(max(0, 1 - a * a)) + m * a + np.array([0, 0, 1.]) * front * max(up_, 0) * .8 + np.cross(m, t) * g.normal() * (.16 + .10 * hi); d /= np.linalg.norm(d); swirl = g.normal() * .10; x = p - m * .0012; line, ms = [x], [m]; hmax = .0034 + (.0050 * (1 - hi) * edge + (.34 * top) * hi) * layer
            for j in range(segs):
                x = x + d * L / segs; q, mm = ground(x); h = (x - q) @ mm; want = min(max(h, .0013 + smooth(0, .02, Rs[i]) * (.0016 * (1 - hi) + .06 * top * hi) + .0009 * j), hmax); x = q + mm * want; t2 = flow(x, mm, hi, bk); d = d * .60 + t2 * .45 - mm * .28 * (want >= hmax * .95) + np.array([0, 0, -.10 - .10 * front]) + np.cross(mm, t2) * swirl; d /= np.linalg.norm(d); line.append(x); ms.append(mm)
            wd = wide * (.55 + .45 * hi) * g.uniform(.75, 1.25) / 2; roll = g.normal() * .30; k = int(g.integers(LOCK - 2)) if g.random() > .16 else LOCK - 2 + int(g.integers(2)); C.append((RI[i], np.array(line), np.array(ms), wd, roll, k, layer, hi, g.random() < .5))
        return C
    def cards(C, segs, fat=1., press=False):
        P, U, B, T, S, R = [], [], [], [], [], []
        for i, line, ms, wd, roll, k, layer, hi, flip in C:
            if press: line = np.array([(lambda q, m: q + m * np.clip((x - q) @ m, .0008, .0022))(*ground(x)) for x in line])
            b = len(P); m_ = len(line) - 1; tl = SHELL + .012
            for j, x in enumerate(line):
                t = line[min(j + 1, m_)] - line[max(j - 1, 0)]; t /= max(np.linalg.norm(t), 1e-9); sd = np.cross(ms[j], t); sd = sd / max(np.linalg.norm(sd), 1e-9); sd = sd * np.cos(roll) + np.cross(t, sd) * np.sin(roll); z = wd * fat * (1 - .35 * j / m_)
                for q in (0, 1): P.append(x + sd * z * (2 * q - 1)); w_ = (q if not flip else 1 - q); U.append([(k + .03 + .94 * w_) / LOCK, tl + (.985 - tl) * j / m_]); B.append(ms[j] + sd * (.26 * (2 * q - 1) + .45 * roll) + t * .22 * j / m_); S.append((.62 + .38 * j / m_) * (.80 + .20 * layer)); R.append(i)
            for j in range(m_): c = b + 2 * j; T += [[c, c + 1, c + 3], [c, c + 3, c + 2]]
        B = np.array(B); return dict(v=np.array(P), uv=np.array(U), n=B / np.linalg.norm(B, axis=1, keepdims=True), tri=np.array(T, int), shade=np.array(S), root=np.array(R, int))
    def shell(sel, thin=1.):
        f = np.array([q for q in faces if s[q].max() > -.010 and sel(q)]); ids, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); x, m = v[ids], n[ids]; hgt = (.0010 + smooth(0, .03, s[ids]) * (.0004 * (1 - high[ids]) + .06 * top * high[ids])) * thin; a = around(x, J) / 180
        return dict(v=x + m * hgt[:, None], uv=np.stack([.004 + .992 * a, (SHELL - .006) * (1 - np.clip((s[ids] + .010) / .150, 0, 1)) + .002], 1), n=m, tri=f, shade=np.full(len(x), .74), root=ids)
    def join(*q): return dict(v=np.concatenate([x['v'] for x in q]), uv=np.concatenate([x['uv'] for x in q]), n=np.concatenate([x['n'] for x in q]), shade=np.concatenate([x['shade'] for x in q]), root=np.concatenate([x['root'] for x in q]), tri=np.concatenate([x['tri'] + o for x, o in zip(q, np.cumsum([0] + [len(x['v']) for x in q[:-1]]))]))
    mid = lambda q: v[q].mean(0); over = lambda q: mid(q)[2] > rim(mid(q), J); on = Rs > .001; res = {}
    up3, up1 = grow(.0062, on & above, 3, .0095, seed), grow(.0120, on & above, 2, .0170, seed + 1); lo3, lo1 = grow(.0066, on & ~above, 2, .0085, seed + 2), grow(.0120, on & ~above, 1, .0155, seed + 3); whisk = grow(.010, on & (Rs < .008), 2, .0060, seed + 4)
    under = on & above & (RP[:, 2] < rim(RP, J) + .028); hat3, hat1 = grow(.0072, under, 2, .0095, seed + 5), grow(.0120, under, 1, .0165, seed + 6)      # what comes out from beneath a cap
    res['top'] = [join(shell(over), cards(up3, 3)), join(shell(over), cards(up1, 2)), shell(over)]; res[''] = [join(shell(lambda q: not over(q)), cards(lo3 + whisk, 2)), join(shell(lambda q: not over(q)), cards(lo1, 1)), shell(lambda q: not over(q))]
    res['cap'] = [join(shell(lambda q: not over(q), .8), cards(lo3 + whisk + hat3, 2, press=True)), join(shell(lambda q: not over(q), .8), cards(lo1 + hat1, 1, press=True)), shell(lambda q: not over(q), .8)]; return res
def picture(N):
    g = np.random.default_rng(7); C, A = np.full((N, N), .42), np.zeros((N, N)); hs = int(N * SHELL)
    # the shell: strands from top to bottom, thinning out at the hairline
    x = np.arange(N); y = np.arange(hs)[:, None] / hs; tone = np.zeros((hs, N)); bend = sum(g.normal() * 5 * np.sin(y * f + g.uniform(0, 6)) for f in (3, 7, 13)); fine = g.normal(size=(3, N)); lanes = [np.interp(np.mod(x[None] + bend * b, N), x, np.convolve(np.tile(f, 3), np.ones(k) / k, 'same')[N:2 * N] * np.sqrt(k)) for f, k, b in zip(fine, (2, 5, 17), (1, .8, 1.5))]
    tone = .38 + .085 * lanes[0] + .05 * lanes[1] + .015 * lanes[2]; C[:hs] = np.clip(tone, .16, .75); far = (1 - y) * .150 - .010; A[:hs] = np.clip((far - .0035 - .0022 * lanes[1] - .0012 * lanes[2]) / .005 + .3 * lanes[0] * (far < .012), 0, 1)
    # the locks
    top, wd = hs + int(N * .006), N // LOCK; H = N - top; y = (np.arange(H) + .5) / H
    for k in range(LOCK):
        n = 150 if k < LOCK - 2 else 16; c_, a_ = np.zeros((H, wd)), np.zeros((H, wd)); xx = np.arange(wd)[None] + .5; m_ = 9 if n > 99 else 5; clump = [((q_ + .5 + g.uniform(-.28, .28)) / m_, g.normal() * .07, g.uniform(.62, 1.), g.uniform(.72, 1.36)) for q_ in range(m_)]; order = np.sort(g.random(n))      # strands hold together in tufts a millimetre wide, that is what is left of them from two metres
        for q in order:
            c0, bow, end, shine = clump[g.integers(m_)]; r0 = np.clip(c0 + g.normal() * .055, .04, .96); r1 = np.clip(.5 + (c0 - .5) * .86 + g.normal() * .013, .04, .96); L = np.clip(end * g.uniform(.74, 1.02), .3, .995); m = (r0 + (r1 - r0) * y ** 1.3 + bow * np.sin(y * np.pi) * .6 + g.normal() * .02 * np.sin(y * g.uniform(4, 9))) * wd; th = N / 1024 * g.uniform(.65, 1.05) * np.clip((L - y) / .30, 0, 1) ** .5; a = np.clip(th[:, None] + .5 - np.abs(xx - m[:, None]), 0, 1); t = (.27 + .33 * q) * g.uniform(.85, 1.15) * shine; c_ = c_ * (1 - a) + t * a; a_ = np.maximum(a_, a)
        sl = slice(k * wd, k * wd + wd); C[top:, sl] = np.where(a_ > .02, c_ / np.maximum(a_, .25), .40); A[top:, sl] = a_
    return np.clip(C, .14, .8), A
def edge(v, n, J, faces, hair, seed, curly=False):
    """short hairs along the line where long hair leaves the face, which there is one hard edge: rooted in the skin just before it, combed back over it, the outermost thin and few. hair: a BVH tree of it. -> like tufts() in skin.py"""
    g = np.random.default_rng(seed); e = J[ID['eye_l']]; mid = np.array([e[0], 0, e[2] - .015]); a = np.linalg.norm(np.cross(v[faces[:, 1]] - v[faces[:, 0]], v[faces[:, 2]] - v[faces[:, 0]]), axis=1); c = v[faces].mean(1); s = inside(c, J); a = a * (np.abs(s) < .045) * (c[:, 0] > J[ID['head']][0] + .010 + .35 * np.clip(e[2] + .02 - c[:, 2], 0, .1)); f_ = g.choice(len(faces), 60000, p=a / a.sum()); k_ = g.dirichlet([1, 1, 1], len(f_)); P0 = np.einsum('ij,ijk->ik', k_, v[faces[f_]]); N0 = np.einsum('ij,ijk->ik', k_, n[faces[f_]]); N0 /= np.linalg.norm(N0, axis=1, keepdims=True); ids, how = [], []
    space, reach = (.0024, .0042) if curly else (.0030, .0065)
    for i in range(len(P0)):
        q, _, _, d = hair.find_nearest(list(P0[i]), .012)
        if q is None or d > .012 or hair.ray_cast(list(P0[i] + N0[i] * .0004), list(N0[i]), .045)[0] is not None: continue
        t = np.array(q) - P0[i]; t = t - N0[i] * (t @ N0[i]); far = np.linalg.norm(t)      # how far before the edge, along the skin
        if far > reach or g.random() > 1.05 - .75 * far / reach or (len(ids) and np.min(((P0[ids] - P0[i]) ** 2).sum(1)) < space ** 2): continue
        ids.append(i); how.append(far)
    P, U, W, T, S, B = [], [], [], [], [], []
    for i, far in zip(ids, how):
        p, m = P0[i], N0[i]; w = p - mid; w = w - m * (w @ m); w /= max(np.linalg.norm(w), 1e-6); w = w + g.normal(size=3) * (.55 if curly else .16); w = w - m * (w @ m); w /= np.linalg.norm(w); L = g.uniform(.009, .016) if curly else g.uniform(.020, .038); wd = g.uniform(.0022, .0038); sd0 = np.cross(m, w); sw = g.normal() * .20; tilt = g.normal() * .25; k = int(g.integers(6)); b = len(P) * 8; c, nl = [], []; last = 0
        for j in range(4):
            r = j / 3; x = p + w * L * r + sd0 * L * sw * r * r; d = ((v - x) ** 2).sum(1); q = int(np.argmin(d)); mm = n[q]; x = x + mm * ((v[q] - x) @ mm); h = hair.ray_cast(list(x + mm * .06), list(-mm), .06); top = .06 - h[3] if h[0] is not None else 0; last = max(last * .6, min(max(top, 0) + .0010, .0006 + .0085 * r + (.010 if curly else 0) * r)) if j else -.0006; x = x + mm * last; sd = np.cross(mm, w); sd /= np.linalg.norm(sd); z = wd * (1 - .35 * r); c += [x - sd * z, x + sd * z]; nl += [mm - sd * (.3 - tilt) + w * .2 * r, mm + sd * (.3 + tilt) + w * .2 * r]
        P.append(c); B.append(nl); U.append([[(k + .04 + .92 * z) / 6, j / 3] for j in range(4) for z in (0, 1)]); T.append(b + np.array([[2 * j + x_, 2 * j + y_, 2 * j + z_] for j in range(3) for x_, y_, z_ in ((0, 1, 3), (0, 3, 2))])); S.append([.75, .75, .85, .85, .95, .95, 1, 1])
    P, U, T, S, B = map(np.array, (P, U, T, S, B)); return P, U, T, S, B / np.linalg.norm(B, axis=2, keepdims=True)
def wisps(h, w, curly=False):
    """the picture for edge(): six bundles of single hairs that begin and end at different heights"""
    g = np.random.default_rng(11); C, A = np.zeros((h, w)), np.zeros((h, w)); y = (np.arange(h) + .5) / h; wd = w // 6; xx = np.arange(wd)[None] + .5
    for k in range(6):
        for _ in range((13, 10, 7, 12, 9, 5)[k] - 2 * curly):
            a0, a1 = g.uniform(0, .22), g.uniform(.62, 1.02); r0, r1 = g.uniform(.12, .88), g.uniform(.2, .8); r1 = r0 * .6 + r1 * .4; x = (r0 + (r1 - r0) * y + g.normal() * .10 * np.sin(y * np.pi) + (.13 * np.sin(y * g.uniform(14, 26) + g.uniform(0, 6)) if curly else 0)) * wd; th = g.uniform(.7, 1.15) * (.6 if curly else 1) * h / 150 * np.sqrt(np.clip((y - a0) / .10, 0, 1) * np.clip((a1 - y) / .35, 0, 1)); a = np.clip(th[:, None] + .5 - np.abs(xx - x[:, None]), 0, 1) * (th > 0)[:, None]; sl = slice(k * wd, k * wd + wd); t = g.uniform(.30, .58); C[:, sl] = C[:, sl] * (1 - a) + t * a; A[:, sl] = np.maximum(A[:, sl], a)
    return np.where(A > .02, np.clip(C / np.maximum(A, .3), .2, .7), .42), A
def comb(hair, J, seed, y0=.010, z0=.03):
    """locks laid over the crown of long hair, combed from a parting down to both sides: the crown itself is a few smooth sheets that cross. hair: a BVH tree of it. -> as edge()"""
    g = np.random.default_rng(seed); e = J[ID['eye_l']]; mid = np.array([J[ID['head']][0] + .005, y0, e[2] + .015]); P, U, T, S, B, R = [], [], [], [], [], []
    def on(x):      # the point of the hair straight out from the middle of the head, seen from outside
        d = x - mid; d /= np.linalg.norm(d); h = hair.ray_cast(list(mid + d * .30), list(-d), .30)
        return (None, None) if h[0] is None else (np.array(h[0]), d)
    rows = [(x, s, 0.) for x in np.arange(-.075, .109, .0052) for s in (-1, 1)] + [(x, s, a) for a in (.35, .62, .90, 1.2) for x in np.arange(-.085, .10, .0085) for s in (-1, 1)]
    for x0, s, a in rows:
        a += g.uniform(-.10, .10) if a else .012; x0 += g.uniform(-.002, .002); back = np.clip(x0 / .11, -.8, .95); up = np.sqrt(1 - back * back); q = mid + .1 * np.array([back, s * np.sin(a) * up, np.cos(a) * up]); p, d = on(q)
        if p is None or p[2] < e[2] + z0: continue
        L, k, wd, b, c, nl, lift = g.uniform(.060, .085), int(g.integers(6)), g.uniform(.0050, .0074), len(P) * 14, [], [], g.uniform(.0008, .0024); sw = g.normal() * .10; ok = True; R.append(p)
        for j in range(7):
            m = d; w = np.array([-.10 - .25 * max(back, 0) + sw * (j - 2) * .3, s * 1., -.35 - .9 * min(a + j * .10, 1.5)]); w = w - m * (w @ m); w /= np.linalg.norm(w); sd = np.cross(m, w); sd /= np.linalg.norm(sd); r = j / 6; z = wd * (.55 + .45 * min(1, r * 4)) * (1 - .30 * r); x = p + m * (lift * np.sin(np.pi * min(1, .15 + r * .95)) + .0006); c += [x - sd * z, x + sd * z]; nl += [m - sd * .22 + w * .1, m + sd * .22 + w * .1]; n_, dn = on(p + w * L / 6)
            if n_ is None and j < 2: ok = False; break
            if n_ is None: q = p + w * L / 6; dn = (q - mid) / np.linalg.norm(q - mid); n_ = mid + dn * np.linalg.norm(p - mid)      # past the edge, over the forehead
            if np.linalg.norm(n_ - p) > L / 6 * 2.2: n_ = p + w * L / 6      # over a gap between two sheets
            p, d = n_, dn
        if not ok: R.pop(); continue
        P.append(c); B.append(nl); U.append([[(k + .05 + .90 * z) / 6, j / 6] for j in range(7) for z in (0, 1)]); T.append(b + np.array([[2 * j + x_, 2 * j + y_, 2 * j + z_] for j in range(6) for x_, y_, z_ in ((0, 1, 3), (0, 3, 2))])); S.append([.50 if not a > .1 else .85] * 2 + [.80 if not a > .1 else .95] * 2 + [1] * 10)
    P, U, T, S, B = map(np.array, (P, U, T, S, B)); return P, U, T, S, B / np.linalg.norm(B, axis=2, keepdims=True)
def combed(h, w):
    """the picture for comb(): six full locks that thin out at both ends"""
    g = np.random.default_rng(12); C, A = np.zeros((h, w)), np.zeros((h, w)); y = (np.arange(h) + .5) / h; wd = w // 6; xx = np.arange(wd)[None] + .5
    for k in range(6):
        for _ in range(34):
            a0, a1 = g.uniform(-.1, .10), g.uniform(.62, 1.02); r0, r1 = g.uniform(.10, .90), g.uniform(.08, .92); r1 = r0 * .7 + r1 * .3; x = (r0 + (r1 - r0) * y + g.normal() * .05 * np.sin(y * np.pi)) * wd; th = g.uniform(.7, 1.5) * wd / 48 * np.sqrt(np.clip((y - a0) / .08, 0, 1) * np.clip((a1 - y) / .30, 0, 1)); a = np.clip(th[:, None] + .5 - np.abs(xx - x[:, None]), 0, 1) * (th > 0)[:, None]; sl = slice(k * wd, k * wd + wd); t = g.uniform(.30, .62); C[:, sl] = C[:, sl] * (1 - a) + t * a; A[:, sl] = np.maximum(A[:, sl], a)
    return np.where(A > .02, np.clip(C / np.maximum(A, .3), .2, .7), .42), A
