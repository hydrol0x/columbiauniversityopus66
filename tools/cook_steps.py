"""The walker's feet: an ordinary person of 70 kg in sneakers, heard from their own ears. One sound is one whole step, from the heel's touch to the ball lying flat (.w walking on the level, .u upstairs, .d downstairs,
.r running), and .s the sole that rubs, for standing and turning (src/sound_steps.h).

A soft sole takes 5 to 15 ms to give its force to the ground, so there is no click and, on stone and brick, no boom: what one hears is a short dull tap between 300 and 1500 Hz that runs, without a gap, into the quiet
rolling of the sole over whatever sand lies there, a little stronger where the ball comes down. The taps are cut out of recordings of sneakers (paving, tile, wood; CC0) and rounded off, the roll is the texture of a
recorded walk in sneakers over dust in the open, both shaped for each ground. Loose grounds, leaves and snow are recorded steps with the thud taken out.
Styles: A soft sneaker, B flat casual shoe (firmer tap, two touches), C whole recorded steps, only filtered."""
import numpy as np, scipy.signal as sg
FS = 44100; g = np.random.default_rng(1); STYLE = 'A'
def cosup(n): return .5 - .5 * np.cos(np.pi * np.arange(n) / max(n, 1))
def hp(x, f, o=3): return sg.sosfilt(sg.butter(o, f, 'high', fs=FS, output='sos'), x)
def lp(x, f, o=1): return sg.sosfilt(sg.butter(o, min(f, 20000), 'low', fs=FS, output='sos'), x)
def shelf(x, db, f=1400): l = lp(x, f); return l + 10**(-db / 20) * (x - l)      # duller above f. On film the campus' own steps stand over what else is to be heard no more at 5 kHz than at 500 Hz
def unit(x): return x / (np.sqrt((x**2).mean()) + 1e-12)
# ground: body strength, corner of the tap (Hz), roll strength, its band, corner below which nothing is left (Hz), ms the tap lasts, partials (Hz, s, strength), joint: chance of a second small touch at an edge
G = {
 'granite':   dict(tap=1800, roll=.30, lo=1700, hi=9000, low=210, ms=26), 'polished': dict(tap=2600, roll=.14, lo=2500, hi=11000, low=220, ms=22), 'brick': dict(tap=1350, roll=.52, lo=1000, hi=7500, low=190, ms=30, joint=.7),
 'concrete':  dict(tap=1150, roll=.48, lo=1500, hi=8500, low=180, ms=32), 'hex': dict(tap=760, roll=.46, lo=700, hi=4200, low=165, ms=36, joint=.25), 'asphalt': dict(tap=700, roll=.80, lo=800, hi=5200, low=165, ms=36),
 'limestone': dict(tap=1050, roll=.32, lo=1000, hi=4800, low=190, ms=28), 'bluestone': dict(tap=1450, roll=.40, lo=1300, hi=6500, low=195, ms=28), 'tile': dict(tap=2100, roll=.18, lo=2000, hi=9000, low=200, ms=24),
 'wood':      dict(tap=900, roll=.20, lo=1000, hi=5000, low=110, ms=40, ring=[(150, .05, .35), (240, .04, .25)], src='wood'), 'deck': dict(tap=700, roll=.26, lo=900, hi=5000, low=95, ms=46, ring=[(98, .10, .55), (150, .08, .5), (236, .06, .3)], src='wood', board=.15),
 'grate':     dict(tap=1900, roll=.18, lo=1500, hi=8000, low=130, ms=26, ring=[(365, .09, .16), (592, .11, .16), (931, .10, .14), (1420, .08, .10), (2080, .06, .07), (2950, .05, .05)], board=.06), 'dust': dict(tap=800, roll=1.7, lo=900, hi=11000, low=190, ms=34)}
LOOSE = {'gravel': dict(ids=[398778, 249922], L=.40, gap=.24, thr=9, hp=230), 'grass': dict(ids=[429802, 395562], L=.44, gap=.35, thr=6, hp=230), 'soil': dict(ids=[278925], L=.34, gap=.26, thr=9, hp=150), 'leaves': dict(ids=[421791, 62591, 207125], L=.52, gap=.42, thr=7, hp=260), 'snow': dict(ids=[382275, 187381], L=.50, gap=.42, thr=7, hp=150)}
TAP = {'stone': [273115, 273113, 273108, 170505], 'wood': [405114, 389658], 'flat': [138093, 138095, 138071]}; WHOLE = {'stone': [273115, 273113, 273108, 170505], 'wood': [405114, 389658], 'up': [233065]}      # all sneakers or rubber soles, but for 'flat': women's flats and tennis shoes on tile
_c = {}
def cuts(C, key, ids, L, fam, thr=11, gap=.26, clean=1.0):
    """single steps, from the onset, out of recordings"""
    if (key, L) not in _c:
        r = []
        for i in ids:
            x = C.gate(C.filt(C.raw(i, fam), 'high', 60), clean); e = C.db(C.rms(C.filt(x, 'high', 250), 5, 2)); pk, _ = sg.find_peaks(e, distance=int(gap / .002), prominence=thr)
            if len(pk) == 0: pk = np.array([int(e.argmax())])
            top = np.percentile(e[pk], 85); m = 0
            for p in pk:
                if abs(e[p] - top) > 9 or m >= 16: continue
                k = p
                while k > 0 and e[k] > e[p] - 18 and p - k < 20: k -= 1
                a = max(0, int((k * .002 - .001) * FS)); y = x[a:a + int(L * FS)]
                if len(y) > .7 * L * FS: r.append(np.pad(y, (0, int(L * FS) - len(y)))); m += 1
        _c[(key, L)] = r; print(f'  {key}: {len(r)} recorded steps')
    for i in ids: C.USED.setdefault(str(i), set()).add(fam)
    return _c[(key, L)]
def texture(C, n, fam):
    """what a sneaker's sole does to sand, without its rise and fall: pieces of a recorded walk over dust, laid over one another"""
    if 'tex' not in _c:
        q = []
        for y in cuts(C, 'roll', [431893], .24, fam, thr=8, gap=.4, clean=1.0):
            y = hp(y, 600); e = np.sqrt(np.convolve(y**2, np.ones(700) / 700, 'same')) + 1e-9; a, b = np.flatnonzero(e > .25 * e.max())[[0, -1]]; z = (y / e)[a:b]
            if len(z) > 3000: q.append(z)
        _c['tex'] = q
    C.USED.setdefault('431893', set()).add(fam); w = 2600; y = np.zeros(n + 2 * w); win = np.sin(np.pi * (np.arange(w) + .5) / w)
    for p in range(0, n + w, w // 2): z = _c['tex'][g.integers(len(_c['tex']))]; k = g.integers(0, max(1, len(z) - w)); s = z[k:k + w]; y[p:p + len(s)] += (s * win[:len(s)] * (1 if g.random() < .5 else -1))[:len(y[p:p + len(s)])]
    return unit(y[w // 2:w // 2 + n])
def tap(C, q, fam, rise, corner, ms, src=None):
    """one touch of a soft sole: a recorded blow without its click"""
    k = src or q.get('src', 'stone'); P = cuts(C, 'tap ' + k, TAP[k], .10, fam); y = P[g.integers(len(P))]; y = sg.resample_poly(y, int(1000 * g.uniform(.88, 1.14)), 1000); n = len(y); t = np.arange(n) / FS; y = lp(lp(y, corner * g.uniform(.85, 1.2)), corner * 2.2)
    a = max(8, int(rise * FS)); r = np.ones(n); r[:a] = cosup(a); return unit((y * r * np.exp(-2.3 * np.maximum(0, t - rise) / (ms * 1e-3 * g.uniform(.8, 1.3))))[:int(.09 * FS)]) * (.30 if STYLE == 'B' else .19)
def hump(n, a, top, b, k=1.6):      # rises from a to top, falls to b (seconds), round
    t = np.arange(n) / FS; return np.where(t < a, 0, np.where(t < top, ((t - a) / (top - a)).clip(0, 1)**k, np.exp(-2.3 * (t - top) / max(b - top, .01))))
def put(y, z, at, a=1.0): i = int(at * FS); m = min(len(z), len(y) - i); y[i:i + m] += a * z[:m]
def step(C, k, gait, fam):
    q = G[k]; N = int((.42 if 'ring' in q else .34) * FS); y = np.zeros(N); B = STYLE == 'B'; roll = q['roll'] * (.8 if B else 1.0) * .22; T = texture(C, N, fam); v = lambda a, b: g.uniform(a, b)
    src = 'flat' if B and 'src' not in q else None; rise = v(.0035, .006) if B else v(.011, .018); cor = q['tap'] * (1.7 if B else 1.0); ms = q['ms'] * (.8 if B else 1.0); ball = v(.100, .135)
    if gait == 'w':
        put(y, tap(C, q, fam, rise, cor, ms, src), 0); put(y, tap(C, q, fam, .012 if B else .022, cor * .75, ms * 1.3, src), ball - .02, (.42 if B else .12) * v(.5, 1.4))
        e = .55 * hump(N, .001, .018, .10) + .50 * hump(N, .01, .06, .30) + 1.0 * hump(N, .035, ball, ball + v(.07, .11)); 
        if g.random() < q.get('joint', 0): put(y, tap(C, q, fam, .004, cor * 1.5, 12, src), v(.014, .05), .30)
    elif gait == 'u':      # the ball only, softly, then the weight goes over it
        put(y, tap(C, q, fam, rise * 1.4, cor * .9, ms * 1.2, src), 0, .72); e = .8 * hump(N, 0, .03, .12) + 1.25 * hump(N, .06, v(.14, .20), v(.26, .31), 2)
    elif gait == 'd':      # toes, then the heel follows and carries
        h = v(.065, .11); put(y, tap(C, q, fam, rise * 1.2, cor, ms, src), 0, .62); put(y, tap(C, q, fam, rise, cor * .95, ms * 1.15, src), h, 1.1); e = .8 * hump(N, 0, .02, .09) + 1.0 * hump(N, .01, h + .012, h + v(.06, .10)); 
    else:      # running: one touch of the middle of the foot, and off again
        put(y, tap(C, q, fam, rise * .6, cor * 1.25, ms * 1.15, src), 0, 1.25); e = 1.3 * hump(N, 0, .014, .075) + .55 * hump(N, .07, v(.13, .17), .24)
    r = sg.sosfilt(sg.butter(1, [q['lo'], q['hi']], 'band', fs=FS, output='sos'), T); y += roll * unit(r) * e * (1 + .35 * np.interp(np.arange(N), np.arange(0, N + 900, 900), g.normal(size=len(range(0, N + 900, 900)))))
    if 'ring' in q:
        t = np.arange(N) / FS; b = np.exp(g.normal(0, q.get('board', .05))); f = np.zeros(N); m = int(.006 * FS); f[:m] = np.hanning(m); f /= f.sum(); h = sum(a * np.exp(g.normal(0, .3)) * np.sin(2 * np.pi * fr * b * t) * np.exp(-2.3 * t / d) for fr, d, a in q['ring']); d = sg.fftconvolve(h, f)[:N] * (.22 if B else .15); y += d
        if gait in 'wd': put(y, d, ball if gait == 'w' else .08, .5 if gait == 'w' else .9)
    if not B: y = shelf(y, 6 if gait == 'r' else 11, 1100)
    y = hp(y, q['low']); m = int(.06 * FS); y[-m:] *= cosup(m)[::-1]; return y
def rubbed(C, k, fam):      # the sole turns on the ground: only sand and rubber
    q = G[k]; N = int(g.uniform(.12, .2) * FS); T = sg.sosfilt(sg.butter(1, [q['lo'], q['hi']], 'band', fs=FS, output='sos'), texture(C, N, fam)); return hp(unit(T) * np.sin(np.pi * np.linspace(0, 1, N))**1.4, q['low'])
def whole(C, k, gait, fam):      # style C
    q = G[k]; src = q.get('src', 'stone'); L = .32; P = cuts(C, 'whole ' + ('up' if gait == 'u' and src == 'stone' else src), WHOLE['up' if gait == 'u' and src == 'stone' else src], L, fam); y = P[g.integers(len(P))].copy(); y = sg.resample_poly(y, int(1000 * g.uniform(.93, 1.08)), 1000)
    a = int((.004 if gait == 'r' else .006) * FS); y[:a] *= cosup(a); y = lp(y, q['tap'] * 2.2); N = max(len(y), int(.34 * FS)); z = np.zeros(N); z[:len(y)] = unit(y) * .08; D = cuts(C, 'dust', [431893], .24, fam, thr=8, gap=.4)
    if gait == 'd': w = P[g.integers(len(P))]; put(z, lp(unit(w) * .08, q['tap'] * 2), g.uniform(.065, .1), 1.0); 
    d = D[g.integers(len(D))]; d = sg.sosfilt(sg.butter(1, [q['lo'], q['hi']], 'band', fs=FS, output='sos'), d); put(z, unit(d) * .085 * min(1.3, q['roll'] * 1.3), 0 if gait != 'u' else .03); z = hp(z, q['low'] * .9); m = int(.08 * FS); z[-m:] *= cosup(m)[::-1]; return z
def loose(C, k, gait, n, fam):
    q = dict(LOOSE[k]); ids = q.pop('ids'); w = [C.steps([i], fam, max(6, n // len(ids) + 2), quiet_print=True, **q) for i in ids]; ys = [y for r in zip(*[a + [None] * (n - len(a)) for a in w]) for y in r if y is not None][:n]; out = []
    for i in range(n):
        y = ys[i % len(ys)]; y = sg.resample_poly(y, int(1000 * (g.uniform(.86, 1.16) if i >= len(ys) else g.uniform(.97, 1.03))), 1000); a = int((.006 if gait == 'r' or STYLE == 'C' else .016) * FS); y = y.copy(); y[:a] *= cosup(a)
        if gait == 'r': m = int(.26 * FS); y = y[:m].copy(); w2 = int(.10 * FS); y[-w2:] *= cosup(w2)[::-1]
        if gait == 's': m = int(.12 * FS); y = y[int(.05 * FS):][:m] * np.sin(np.pi * np.linspace(0, 1, len(y[int(.05 * FS):][:m])))
        if STYLE == 'A': y = shelf(lp(y, 5500), 4, 1800)      # soft soles press more than they scratch
        if STYLE == 'B' and gait != 's': z = y.copy(); put(z, hp(tap(C, G['hex'], fam, .005, 700, 34, 'flat'), 190), .008, .3 * np.sqrt((y**2).mean()) / .08); y = z
        out.append(y)
    return out
def level(C, ys, spread=1.6):
    """to one loudness, but for what differs from step to step in life"""
    return [y * 10**((-C.loud(y) + float(np.clip(g.normal(0, spread), -3, 2.2))) / 20) for y in ys]
def make(C, ground, gait, n):
    global g; h = 7
    for c in ground + gait: h = (h * 31 + ord(c)) & 0x7fffffff
    g = np.random.default_rng(h); fam = f'step_{ground}.{gait}'
    if ground == 'squeak': return squeak(C, n)
    if ground in LOOSE: return level(C, loose(C, ground, gait, n, fam))
    if gait == 's': return level(C, [rubbed(C, ground, fam) for _ in range(n)])
    return level(C, [(whole if STYLE == 'C' else step)(C, ground, gait, fam) for _ in range(n)])
def squeak(C, n):
    """wet rubber on polished stone: it sticks and slips a thousand times a second"""
    out = []
    for _ in range(n): m = int(g.uniform(.04, .10) * FS); t = np.arange(m) / FS; f = g.uniform(900, 1900) * (1 + g.uniform(-.25, .35) * t / t[-1] + .02 * np.interp(t, np.linspace(0, t[-1], 9), g.normal(size=9))); p = np.cumsum(f) / FS * 2 * np.pi; y = sum(np.sin(j * p + g.uniform(0, 6)) / j**1.4 for j in range(1, 5)) * np.sin(np.pi * np.linspace(0, 1, m))**2 * (1 + .3 * g.normal(size=m).cumsum() / np.sqrt(m)); out.append(C.fade(sg.sosfilt(sg.butter(2, [700, 9000], 'band', fs=FS, output='sos'), y), .004, .03))
    return level(C, out)
