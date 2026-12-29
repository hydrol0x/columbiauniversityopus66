"""Hairstyles made of locks: each style gives some hundred leading lines (guides), and both what is seen from near by (hair by hair, strands.py) and the cards for farther off (hair.py) are made out of the same ones, so nothing jumps where one takes over from the other.
A style is a function (Head, chance, recipe) -> list of sheaves: dict(G=lines n x 15 x 3 from the root on, dens=where hair stands on the scalp, and how it is made up, see DEFAULT)."""
import numpy as np
from gnm import EYE_E, smooth
from hair import Cards, UP, grow, unit
DEFAULT = dict(count=8000, places=8, wide=.0007, hairs=5, thick=.000072, subs=10, pull=.60, pull2=.78, stray=.03, even=.045, card=.0085, curl=None, share=1., single=8, lay=1)
def tangent(n, d): return unit(d - n * (d * n).sum(1, keepdims=True) + 1e-9)
def lead(H, r, k, l, where, lie, high, jit, wob=.05, stiff=.55, fall=.15, floor=None):
    """lines from the roots k, l long, that go where(places, how far gone 0..1) says, lying on the head (lie 1) or standing off it"""
    from strands import along
    n = len(k); lie = np.clip(np.broadcast_to(lie, (n,)) + r.normal(0, .07, n), .1, .98)[:, None]; over = np.broadcast_to(high, (n,)) * r.random(n) ** .7; own = r.normal(0, jit, (n, 3)); d0 = unit(tangent(H.n[k], where(H.p[k], np.zeros(n)) + own) * lie + H.n[k] * (1 - lie))
    def way(p, d, t, g): h, q = H.off(p); e = tangent(q, where(p, t) + own); return unit(e + q * (1 - lie) * (1 - 1.4 * t[:, None]) - UP * fall * t[:, None])
    q, g = grow(H, r, k, d0, l, l.max() / 26, lambda g: .0005 + over * smooth(0, .014, g), way, stiff, floor, wob); return along(q, 15)
# ---- the styles
def swept(H, r, h):
    """a longer cut of a man: parted at one side, the top pushed over and back, sides and nape some 2 to 3 cm and combed back over the ears"""
    from strands import cut
    side = h.get('swept', -1.); L0 = h.get('length', .085); z = H.p[:, 2]; mid = H.mid[0]; hgt = smooth(EYE_E[2] + .015, EYE_E[2] + .085, z); y = H.p[:, 1] * side; fr = smooth(mid - .03, mid + .07, H.p[:, 0]); inside = smooth(-.001, .008, H.in_); part = -.040      # the parting lies on the side the hair is pushed away from
    rear = smooth(mid + .01, mid - .05, H.p[:, 0]); long_ = (.026 + .016 * rear * smooth(EYE_E[2] - .09, EYE_E[2] - .03, z) + (L0 - .026) * smooth(.15, .95, hgt)) * (.80 + .20 * fr); w0 = np.array([mid - .055, side * part * .4, 0])
    def where(p, t): a = p - w0; a[:, 2] = 0; ry = p[:, 1] * side; over_ = smooth(part - .004, part + .004, ry); up = smooth(EYE_E[2] + .01, EYE_E[2] + .07, p[:, 2]) * (1 - .92 * smooth(mid - .048, mid - .078, p[:, 0])); top = np.stack([-.75 + .35 * smooth(.02, .07, p[:, 0] - mid), side * np.where(over_ > .5, .95, -.75), np.zeros(len(p))], 1); behind = smooth(mid, mid - .05, p[:, 0]); low = np.stack([-.9 * (1 - .8 * behind), -.20 * behind * np.sin(p[:, 1] * 60), -np.full(len(p), .8)], 1); back = smooth(.045, .008, np.linalg.norm(a, axis=1))[:, None]; return unit(top * up[:, None] + low * (1 - up[:, None]) + 1e-6) * (1 - back) + unit(a + .7 * np.cross(UP, a) + 1e-6) * back
    k = H.roots(r, h.get('locks', 430), inside * (.75 + .5 * hgt + .7 * rear)); q = lead(H, r, k, long_[k] * r.uniform(.72, 1.12, len(k)), where, .70 + .14 * (1 - hgt[k]), .003 + .010 * hgt[k], .13, .05, fall=.25); f = r.choice(len(k), 26, replace=False); s = lead(H, r, k[f], long_[k[f]] * r.uniform(.8, 1.2, 26), where, .62, .010, .18, .06, fall=.25)
    return [dict(G=q, dens=inside * (1 + .5 * rear), count=14500, places=8, wide=.0008, hairs=6, pull=.50), dict(G=s, dens=inside * hgt, count=500, places=8, wide=.0004, hairs=2, subs=5, pull=.4, single=0, card=.004, lay=3)]
def tied(H, r, h, tail):
    """combed back to one point: a bun or a tail"""
    from strands import along
    mid = H.mid[0]; inside = (smooth(.003, .013, H.in_) if h.get('soft') else smooth(-.001, .006, H.in_)) * np.maximum(smooth(.010, .022, H.lobes.query(H.p)[0]), smooth(mid - .02, mid - .04, H.p[:, 0])); at = np.array([mid - .30, 0, EYE_E[2] + (h.get('high', .045))]); at = np.array([mid - .13, 0, EYE_E[2] + .30]) if h.get('top') else at; d, i = H.skin.query(at); d = np.linalg.norm((H.p - at) * [.6, 1, 1.6], axis=1); at = H.p[d.argmin()].copy(); at[1] = 0; out = H.n[d.argmin()].copy(); out[1] = 0; out = unit(out); knot = at + out * .012
    k = H.roots(r, h.get('locks', 260), inside * (1 + .8 * smooth(.012, .003, H.in_))); n = len(k); p = H.p[k]; m = 34; t = np.linspace(0, 1, m); tie = knot + (p - at) * .045 + r.normal(0, .0016, (n, 3)); P = p[:, None] * (1 - t[None, :, None]) + tie[:, None] * t[None, :, None]; sag = (.0018 + .0016 * r.random(n))[:, None] * h.get('loose', 1.)
    for _ in range(26):      # a taut thread over the head
        P[:, 1:-1] = P[:, 1:-1] * .4 + (P[:, :-2] + P[:, 2:]) * .3; hh, nn = H.off(P.reshape(-1, 3)); need = np.broadcast_to(sag * np.sin(np.pi * np.clip(t * 1.05, 0, 1))[None] ** .5 + .0005, (n, m)).ravel(); push = np.maximum(need - hh, 0).reshape(n, m); push[:, 0] = push[:, -1] = 0; P = P + nn.reshape(n, m, 3) * push[..., None]
    ear = smooth(.030, .010, H.lobes.query(P.reshape(-1, 3))[0]).reshape(n, m); P[:, 1:-1] += UP * (ear * .006)[:, 1:-1, None]
    sheaves = [dict(G=along(P, 15), dens=inside, count=7600, places=9, wide=.0008, hairs=6, subs=8, pull=.35, pull2=.45, even=.03, single=4, card=.0100)]; new = r.choice(np.nonzero((H.in_ > -.004) & (H.in_ < .006) & (np.abs(H.p[:, 1]) > .02) & (H.lobes.query(H.p)[0] > .022))[0], 9, replace=False)      # short new hairs along the forehead and at the temples
    G = lead(H, r, new, r.uniform(.010, .024, 9), lambda p, t: tie.mean(0) - p + UP * .02, .90, .002, .10, .08, fall=.1); sheaves.append(dict(own=G, places=5, wide=.0003, hairs=1, thick=.000045))
    if h.get('wisps'):      # and longer ones that have come loose before the ears
        new = r.choice(np.nonzero((H.in_ > -.001) & (H.in_ < .010) & (np.abs(H.p[:, 1]) > .050) & (H.p[:, 0] > mid + .015) & (H.p[:, 2] > EYE_E[2] - .005))[0], h['wisps']); G = lead(H, r, new, r.uniform(.030, .080, len(new)), lambda p, t: np.stack([.25 * (1 - 2 * t), 0 * t, -np.ones(len(t))], 1), .86, .004, .12, .10, fall=.4); sheaves.append(dict(own=G, places=9, wide=.0004, hairs=2, thick=.000060, cards=len(new)))
    if not tail:      # the bun: hair wound round and round, over and under
        R = h.get('bun', .027); c = knot + out * (R * .72); a = unit(np.cross(out, UP)); b = np.cross(a, out); n = 150; u = np.linspace(0, 1, 15)[None]; f0 = r.uniform(0, 6.283, n)[:, None]; turn = r.uniform(2.2, 4.2, n)[:, None]; tilt = r.uniform(0, 6.283, n)[:, None]; lay_ = np.sqrt(r.uniform(.30, 1, n))[:, None]; lat = r.uniform(-1., 1.25, n)[:, None]; f = f0 + turn * u; la = np.clip(lat + .28 * np.sin(2 * f + tilt), -1.2, 1.35); rr = R * lay_ * (1 + .07 * np.sin(f * 3 + tilt)); G = c + rr[..., None] * 1.12 * (np.cos(la)[..., None] * (np.cos(f)[..., None] * a + np.sin(f)[..., None] * b) + .82 * np.sin(la)[..., None] * out)
        sheaves.append(dict(G=G, free=.0042, dens=None, count=3000, places=12, wide=.0008, hairs=6, subs=8, pull=.25, pull2=.4, stray=.05, even=.02, single=0, card=.0105)); f = r.choice(150, 8); w = G[f] + r.normal(0, .0010, (8, 1, 3)) + unit(G[f] - c) * (np.linspace(0, 1, 15) ** 2)[None, :, None] * r.uniform(.002, .005, 8)[:, None, None]; sheaves.append(dict(own=w, places=10, wide=.0003, hairs=1, thick=.000065))
    else:
        n = 90; L = h.get('tail', .24) * r.uniform(.72, 1.05, n); a = unit(np.cross(out, UP)); s0 = unit(r.normal(0, 1, (n, 3))) * (.0065 * r.random(n) ** .5)[:, None]; u = np.linspace(0, 1, 30); aside = h.get('aside', 0.) * np.array([0, 1., 0]); dir0 = unit(out * (1 - .5 * abs(h.get('aside', 0.))) + .25 * UP + aside); d = np.repeat(dir0[None], n, 0); p = knot + s0; Q = [p]; room = lambda z: h.get('clear', .0) * smooth(1.530, 1.475, z) * (1 - .55 * smooth(1.450, 1.380, z))      # clear: so much higher over the shoulder than the thin shirt of the test: room for a pullover and the collar of a coat
        for j in range(1, 30): step = (L / 29)[:, None]; g = u[j]; d = unit(d * .74 + aside * .10 * (g < .45) + np.array([.12, 0, 0]) * abs(h.get('aside', 0.)) - UP * (.34 + .1 * g) + s0 * 1.6 + .02 * np.sin(g * 9 + s0[:, 1:2] * 900) * a); q = p + d * step; hh, nn = H.off(q); clear = room(q[:, 2]); q = q + nn * np.maximum(.008 + clear + .010 * r.random(n) * g - hh, 0)[:, None]; p = q; Q.append(p)
        G = np.stack(Q, 1)
        for _ in range(14 if h.get('clear') else 1):      # over a collar in one bow, not in a kink
            G[:, 2:-1] = G[:, 2:-1] * .5 + (G[:, 1:-2] + G[:, 3:]) * .25
            if h.get('clear'): q = G[:, 2:].reshape(-1, 3); hh, nn = H.off(q); G[:, 2:] = (q + nn * np.maximum(.006 + room(q[:, 2]) - hh, 0)[:, None]).reshape(n, -1, 3)
        sheaves.append(dict(G=along(G, 15), free=.0040, dens=None, count=3600, places=11, wide=.0008, hairs=6, subs=8, pull=.45, pull2=.55, even=.05, single=0, card=.0100))
    n = 26; f = np.linspace(0, 6.283, 15)[None] * .55 + r.uniform(0, 6.283, n)[:, None]; a = unit(np.cross(out, UP)); b = np.cross(a, out); G = knot + out * r.uniform(-.002, .006, n)[:, None, None] + .0098 * (np.cos(f)[..., None] * a + np.sin(f)[..., None] * b); sheaves.append(dict(G=G, free=.0016, dens=None, count=420, places=9, wide=.0007, subs=4, single=0, card=.0040)); return sheaves      # a strand of it hides the band
def bun(H, r, h): return tied(H, r, h, False)
def tail(H, r, h): return tied(H, r, h, True)
def twists(H, r, h):
    """two strands turned round each other, some two hundred of them, standing off at the root and hanging over at the end"""
    L0 = h.get('length', .058); z = H.p[:, 2]; mid = H.mid; inside = smooth(.001, .006, H.in_); hgt = smooth(EYE_E[2] - .03, EYE_E[2] + .08, z); k = H.roots(r, h.get('locks', 330), inside); n = len(k); out = lambda p: unit((p - mid) * [1, 1, .5]); l = L0 * (.45 + .55 * hgt[k]) * r.uniform(.72, 1.1, n); Q = lead(H, r, k, l, lambda p, t: out(p) * .8 - UP * (.25 + 1.0 * t[:, None]) + .5 * smooth(mid[0] + .03, mid[0] + .08, p[:, 0])[:, None] * np.array([1., 0, 0]), .42, .010, .35, .16, .62, .45)
    G = Q; T = unit(np.gradient(G, axis=1)); a = unit(np.cross(T, UP + .01)); b = np.cross(T, a); s = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); return [dict(G=G, free=.0042, twist=(s, a, b, .0036, .026), dens=None, count=9600, places=14, wide=.0006, hairs=5, subs=0, single=0, card=.0075), dict(fuzz=(k, .006), dens=inside, count=500)]
def curly(H, r, h):
    """tight coils grown out all round, longer on top (the cards of them: coils in hair.py): every hair winds, some ten together"""
    L0 = h.get('length', .050); z = H.p[:, 2]; hgt = smooth(EYE_E[2] - .045, EYE_E[2] + .085, z); inside = smooth(-.001, .006, H.in_); tall = (h.get('side', .42) + (1 - h.get('side', .42)) * hgt) * smooth(-.004, .022, H.in_) ** .6; k = H.roots(r, h.get('locks', 620), inside); l = np.maximum(L0 * tall[k] * r.uniform(.90, 1.06, len(k)), .008); G = lead(H, r, k, l, lambda p, t: unit((p - H.mid) * [1, 1, .7]) - UP * .35 * t[:, None], .30, .004, .40, .20, .55, .25); return [dict(G=G, curl=(.0026, .0090), dens=inside, count=4300, places=24, wide=.0015, hairs=15, thick=.000090, subs=8, pull=.10, pull2=.74, single=0), dict(fuzz=(k, .006), dens=smooth(-.006, .002, H.in_) * smooth(.014, .004, H.in_), count=350)]
def beard(H, r, b):
    """on cheeks, chin and lip, whatever grows on the head: a control of its own in the recipe ("facial_hair": {"beard": length in m})"""
    p, m = H.p, H.mid[0]; a = np.abs(p[:, 1]); x, z = p[:, 0], p[:, 2] - EYE_E[2]; top = -.046 + .055 * smooth(m + .046, m + .029, x) - .010 * np.exp(-((x - m - .060) / .014) ** 2); low = -.100 - .030 * smooth(m + .036, m + .056, x); on = smooth(top + .004, top - .006, z) * smooth(low - .006, low + .005, z) * smooth(m + .017, m + .025, x); mouth = np.exp(-((a / .031) ** 2 + ((z + .072) / .0125) ** 2) ** 3); nose = np.clip(smooth(-.047, -.052, z) + smooth(.022, .027, a), 0, 1); bare = 1 - .7 * np.exp(-((a - .013) / .006) ** 2 - ((z + .088) / .006) ** 2); dens = on * (1 - mouth) * nose * bare * smooth(.004, .010, H.lobes.query(p)[0]); l = b['beard']
    k = np.concatenate([H.roots(r, 5200, dens, False)[:5200]]); full = smooth(.0, .6, dens[k]); return dict(own=lead(H, r, k, l * (.45 + .55 * full) * r.uniform(.6, 1.15, len(k)) * (1 - .35 * smooth(-.062, -.052, z[k]) * (a[k] < .03)), lambda q, t: np.stack([-.10 + 0 * q[:, 0], 3. * q[:, 1], -np.ones(len(q))], 1), .76, .002, .16, .10, .55, .25), places=5, wide=.0004, hairs=2, thick=.000095, cards=620)
def buzz(H, r, h):
    """clipped to a few millimetres; most of it is in the picture of the skin"""
    l = h.get('mm', 5) * .001; inside = smooth(-.003, .006, H.in_) ** 1.3; mid = np.array([H.mid[0] - .05, -.008, 0]); k = H.roots(r, 13000, inside, False)[:13000]; return [dict(own=lead(H, r, k, l * r.uniform(.75, 1.1, len(k)), lambda p, t: unit((p - mid) * [1, 1, 0] + 1e-6) - UP * .4, .62, .0015, .22, .0, .6), places=3, wide=.0004, hairs=2, thick=.000062, cards=900)]
STYLES = dict(swept=swept, bun=bun, tail=tail, twists=twists, buzz=buzz)      # curly gives strands only: strands.py
# ---- what they are made up of
def lines(H, r, s):
    """a sheaf -> its hairs, n x places x 3"""
    from strands import along, clear, cut, gather, pick
    s = {**DEFAULT, **s}
    if 'own' in s: return along(s['own'], s['places']), s
    if 'fuzz' in s: k = pick(H, r, s['count'], s['dens']); s.update(places=5, wide=.0003, hairs=2, thick=.000050); return along(lead(H, r, k, r.uniform(.4, 1.2, len(k)) * s['fuzz'][1], lambda p, t: H.n[k] + UP * .1, .3, .004, .9, .5), 5), s
    G = s['G']; n = s['count']; t = np.linspace(0, 1, 15)[None, :, None]
    if 'twist' in s:
        q, a, b, rad, pitch = s['twist']; own = r.integers(0, len(G), n); two = r.integers(0, 2, n) * np.pi; c = s['free'] * .62 * np.sqrt(r.random(n)); e = r.uniform(0, 6.283, n); u = np.linspace(0, 1, s['places']); w = u * 14; i = np.minimum(w.astype(int), 13); f = (w - i)[None, :, None]; at = lambda x: x[own][:, i] * (1 - f) + x[own][:, i + 1] * f; Q, a, b = at(G), unit(at(a)), unit(at(b)); s_ = at(q[..., None])[..., 0]; th = 6.283 * s_ / pitch + two[:, None]; thin = 1 - .55 * smooth(.55, 1., u)[None]; x = rad * .72 * np.cos(th) * thin + c[:, None] * np.cos(e[:, None] + th) * thin; y = rad * .72 * np.sin(th) * thin + c[:, None] * np.sin(e[:, None] + th) * thin; return clear(H, Q + a * x[..., None] + b * y[..., None]), s
    if s['dens'] is None:      # no roots on the skin: spread round each leading line
        own = r.integers(0, len(G), n); o = unit(r.normal(0, 1, (n, 3))) * (s['free'] * r.random(n) ** .5)[:, None]; P = G[own] + o[:, None] * (1 - s['pull'] * smooth(.3, 1, t)); sub = o + 0; P = P + r.normal(0, .0002, (n, 1, 3)) * t
    else:
        at = G[:, 0]; a = pick(H, r, s['subs'] * len(G), s['dens']); S1, _ = gather(r, H.p[a], G, at, r.lognormal(0, .30, len(at)), s['pull'], .25, s['stray']); S1 = cut(S1, np.clip(1 - r.gamma(1.4, s['even'], len(a)), .6, 1)) + r.normal(0, .0005, (len(a), 1, 3)) * t; k = pick(H, r, n, s['dens']); P, _ = gather(r, H.p[k], S1, H.p[a], np.ones(len(a)), s['pull2'], .3, s['stray'] * 1.6)
    P = cut(P, np.clip(1 - r.gamma(1.3, s['even'] * .6, len(P)), .5, 1))
    if s['curl']:      # wound round its own way, in step with its neighbours, now and then the other way round
        rad, pitch = s['curl']; P = along(P + r.normal(0, .0002, (len(P), 1, 3)) * t, s['places']); T = unit(np.gradient(P, axis=1)); a = unit(np.cross(T, np.array([.3, .5, .8]))); b = np.cross(T, a); q = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); o = _.astype(int); f = np.random.default_rng(5).uniform(0, 6.283, (o.max() + 1, 3)); turn = np.where(f[o, 1] > 3.1, 1., -1.)[:, None]; th = f[o, 0][:, None] + turn * 6.283 * q / (pitch * (.75 + .08 * f[o, 2]))[:, None] + r.normal(0, .14, (len(P), 1)); w = rad * (.7 + .1 * f[o, 2])[:, None] * r.uniform(.88, 1.1, (len(P), 1)) * smooth(0, .006, q); return clear(H, P + (a * np.cos(th)[..., None] + b * np.sin(th)[..., None]) * w[..., None]), s
    return clear(H, along(P + r.normal(0, .00015, (len(P), 1, 3)) * t, s['places'])), s
def strands(H, r, h, O, style):
    H.sheaves = {**STYLES, 'coils': curly}[style](H, H.c['rng']('locks'), h); b = H.c.get('facial_hair') or {}; H.sheaves += [beard(H, H.c['rng']('beard'), b)] if b.get('beard') else []
    for s in H.sheaves:
        P, s = lines(H, r, s); n = len(P); O.add(P, s['wide'] * r.uniform(.6, 1.2, n), s['hairs'], s['thick'], .55, soft=.80, lit=.40 if 'G' in s and s['dens'] is None and 'twist' not in s else 0.)      # wound hair counted all its own turns and came out black
        if s['single'] and 'G' in s:      # what will not lie down
            f = r.choice(len(s['G']), s['single']); q = s['G'][f]; from strands import along, clear; e = unit(r.normal(0, 1, (len(f), 3)) + H.n[H.skin.query(q[:, 7])[1]] * .8); O.add(clear(H, along(q + e[:, None] * (np.linspace(0, 1, 15) ** 1.6)[None, :, None] * r.uniform(.002, .006, len(f))[:, None, None], 8)), .0003, 1, .000062, .5)
def cards(H, r, h, style):
    """the same locks as strips: a broad dark one in each, narrower ones over it"""
    from strands import cut, gather, pick
    C = Cards(); C.bare = None
    b = H.c.get('facial_hair') or {}
    for s in STYLES[style](H, H.c['rng']('locks'), h) + ([beard(H, H.c['rng']('beard'), b)] if b.get('beard') else []):
        s = {**DEFAULT, **s}
        if 'own' in s:
            n = s.get('cards', 0); q = s['own']
            if n: q = q[r.choice(len(q), n, replace=False)]; l = np.linalg.norm(np.diff(q, axis=1), axis=2).sum(1); C.add(H, r, q, l, 1 if l.mean() < .008 else 2 if l.mean() < .03 else 6, .0034, 3, .25, (1, .7), layer=0, lit=.6)
            # single hairs have no card: a strip as wide as twenty of them looked like straw
            continue
        if 'fuzz' in s: continue
        G = s['G']; l = np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1); seg = 4 if l.mean() < .06 else 7 if l.mean() < .16 else 9; w = s['card']
        if 'twist' in s: [C.add(H, r, G, l, 6, w * h.get('round', 1.), 6, a, (1, .7), layer=e, lit=h.get('lit', 1.)) for a, e in ((.3, 1), (1.6, 2)) + (((.95, 1), (2.2, 2)) if h.get('round') else ())]; continue
        C.add(H, r, G, l, seg, w * 1.35, 0 if s['lay'] < 3 else 3, .10, (1, .75), layer=0 if s['lay'] < 3 else 3)
        if s['lay'] > 2: continue
        for e, (part, wide, col) in enumerate(((1.4, .72, (0, 1)), (1.1, .52, (1, 2, 3)))):
            n = int(len(G) * part)
            if s['dens'] is None: f = r.integers(0, len(G), n); q = G[f] + unit(r.normal(0, 1, (n, 3)))[:, None] * s['free'] * .8
            else: a = pick(H, r, n, s['dens']); q, _ = gather(r, H.p[a], G, G[:, 0], np.ones(len(G)), s['pull'], .3, .2); q = cut(q, np.clip(1 - r.gamma(1.4, s['even'], n), .5, 1)); q = q + H.n[a][:, None] * (np.sin(np.linspace(0, 2.6, 15)) * .0012 * (e + 1))[None, :, None]
            C.add(H, r, q, np.linalg.norm(np.diff(q, axis=1), axis=2).sum(1), seg, w * wide, col, .28, (1, .6), layer=1 + e)
        if s['dens'] is not None: edge = smooth(-.003, .003, H.in_) * smooth(.012, .005, H.in_); edge = edge * smooth(.014, .024, H.lobes.query(H.p)[0]) if h.get('soft') else edge; a = pick(H, r, 260, edge); q, _ = gather(r, H.p[a], G, G[:, 0], np.ones(len(G)), .3, .3, .2); q = cut(q, np.clip(r.uniform(.012, .035, 260) / l.mean(), .05, 1)); C.add(H, r, q, np.full(260, .02), 3, .0026, 3, .3, (1, .6), layer=2, sub=.25)
        if s['dens'] is not None and h.get('soft'):      # short fine hairs of uneven length over the edge: without them the broad cards end in steps there
            for k, wide, sub in ((700, .0020, .16), (400, .0030, .30)):
                a = pick(H, r, k, smooth(-.0065, .003, H.in_) ** 1.5 * smooth(.020, .010, H.in_) * smooth(.014, .024, H.lobes.query(H.p)[0])); k = len(a); q, _ = gather(r, H.p[a], G, G[:, 0], np.ones(len(G)), .15, .3, .2); q = cut(q, np.clip(r.uniform(.007, .045, k) * smooth(-.008, .008, H.in_[a]) / l.mean(), .03, 1)); C.add(H, r, q, np.full(k, .02), 3, wide, 3, .3, (.8, .5), layer=2, sub=sub)
    return C
