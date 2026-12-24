"""The walker's feet: every ground gets three small families, put together step by step while one walks (src/sound_steps.cpp): h the heel coming down, t the ball of the foot and toes, s the sole that rubs and pushes off.

A hard ground answers a rubber sole with very little: a dull blow of the shoe itself, a few short partials of the slab, brick or stone, the patter of the tread, and the sand that lies between. These parts are laid
together here: blows cut out of real walking on hard floors (CC0) where there are good ones, partials, grains and rubbing computed. The mean spectrum of each family is then led to the one measured from real steps
on that ground (TARGET: octaves 250 Hz to 14 kHz, from the recordings named beside it and, above 1 kHz, from the sound of a walk over the campus). Loose grounds are recordings, cut into heel and roll."""
import numpy as np, scipy.signal as sg
FS = 44100; BANDS = [(120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 14000)]
g = np.random.default_rng(2024)
def env(n, a, d):      # rises in a, falls to a tenth in d (seconds)
    t = np.arange(n) / FS; return np.minimum(1, t / max(a, 1e-5)) * np.exp(-2.3 * np.maximum(0, t - a) / d)
def band(x, lo, hi, o=2): return sg.sosfilt(sg.butter(o, [lo, min(hi, 20000)], 'band', fs=FS, output='sos'), x)
def partials(n, L, jit=.06):      # (Hz, seconds to a tenth, strength): every stone has its own
    y = np.zeros(n); t = np.arange(n) / FS
    for f, d, a in L: q = f * np.exp(g.normal(0, jit)); y += a * np.exp(g.normal(0, .35)) * np.sin(2 * np.pi * q * t + g.uniform(0, 6.28)) * np.exp(-2.3 * t / (d * g.uniform(.8, 1.25)))
    m = int(.0012 * FS); y[:m] *= np.linspace(0, 1, m); return y
def grains(n, rate, e, lo, hi, ms=.7, spread=1.0):      # sand: rate grains a second where e is 1, each a tick of its own pitch and force
    y = np.zeros(n + 400); k = np.flatnonzero(g.random(n) < np.clip(rate * e[:n] / FS, 0, .5))
    for i in k: m = int(FS * .004); t = np.arange(m) / FS; f = np.exp(g.uniform(np.log(lo), np.log(hi))); y[i:i + m] += np.exp(g.normal(0, spread)) * np.sin(2 * np.pi * f * t) * np.exp(-t / (ms * 1e-3 * g.uniform(.5, 1.8)))[:len(y[i:i + m])]
    return y[:n] * np.sqrt(e[:n].clip(0, 1))
def rub(n, e, lo, hi, rough=60):      # sole over stone: hiss that catches and lets go
    m = np.interp(np.arange(n), np.arange(0, n + 900, FS / rough / 2), np.exp(g.normal(0, .55, int(np.ceil((n + 900) / (FS / rough / 2)))))) ; return band(g.normal(size=n), lo, hi) * e[:n] * m
def unit(x): return x / (np.sqrt((x**2).max()) + 1e-12)
def swell(n, a, b, k=1.5): t = np.linspace(0, 1, n); return np.where(t < a, (t / a)**k, np.where(t > b, ((1 - t) / (1 - b)).clip(0, 1)**k, 1))

# thump: Hz of the shoe on this ground and its strength; ring: partials; skin: the tread's patter (lo, hi, seconds, strength); sand: (grains a second, lo, hi, strength); brush: (lo, hi, strength); pool: recorded blows and their share
G = {
 'brick':     dict(thump=(190, .8), ring=[(340, .030, .9), (560, .026, 1.0), (1130, .014, .8), (1720, .010, .5), (2600, .007, .3)], skin=(900, 5200, .010, .55), sand=(900, 2200, 9000, .30), brush=(1200, 7500, .25), pool=('conc', .55), click=2),      # brick on edge in sand: short, a little hollow, joints under the sole
 'hex':       dict(thump=(150, 1.0), ring=[(260, .030, .8), (410, .022, .5)], skin=(400, 2600, .016, .45), sand=(1300, 1200, 5200, .28), brush=(700, 4200, .32), pool=('dull', .5), dry=.7),      # asphalt blocks: soft, sandy
 'granite':   dict(thump=(230, .35), ring=[(880, .009, .6), (1480, .008, .9), (2350, .007, .9), (3600, .005, .6), (5400, .004, .35)], skin=(1600, 9000, .005, .9), sand=(420, 3500, 11000, .22), brush=(2200, 9000, .14), pool=('stone', .8)),      # dressed granite: hard, dense, gone at once
 'polished':  dict(thump=(240, .45), ring=[(1150, .009, .5), (1900, .008, .6), (3050, .006, .6), (4700, .005, .45), (7200, .004, .3)], skin=(2200, 12000, .004, 1.0), sand=(120, 4000, 12000, .10), brush=(3000, 11000, .07), pool=('tile', .5)),      # polished granite, marble
 'limestone': dict(thump=(200, .7), ring=[(620, .010, .8), (930, .009, 1.0), (1420, .006, .5)], skin=(700, 2600, .007, .6), sand=(1500, 1500, 5200, .17), brush=(900, 4800, .22), pool=('conc', .5)),      # softer stone, a trace of chalk
 'bluestone': dict(thump=(210, .55), ring=[(520, .018, .8), (840, .017, 1.0), (1390, .012, .6)], skin=(1000, 5600, .007, .7), sand=(700, 2500, 8000, .22), brush=(1500, 6500, .24), pool=('stone', .4)),
 'concrete':  dict(thump=(165, 1.0), ring=[(310, .018, .8), (560, .014, .7)], skin=(500, 3800, .011, .6), sand=(1100, 1800, 7500, .26), brush=(900, 6000, .30), pool=('conc', .9)),      # slabs on earth: flat slap, sandy scrape
 'asphalt':   dict(thump=(135, 1.0), ring=[(220, .026, .6)], skin=(300, 1900, .018, .5), sand=(3000, 900, 3600, .34), brush=(500, 3000, .50), pool=('dull', .4), dry=1),      # coarse and open: swallows the blow, rasps
 'tile':      dict(thump=(205, .6), ring=[(760, .020, .5), (1240, .022, .6), (2010, .016, .45), (3180, .010, .3)], skin=(1300, 7500, .006, .8), sand=(260, 3000, 9000, .14), brush=(1800, 8000, .12), pool=('tile', .5)),      # fired clay: rings
 'wood':      dict(thump=(125, 1.0), ring=[(180, .085, 1.0), (290, .065, .8), (470, .045, .5), (810, .028, .3)], skin=(400, 2600, .012, .30), sand=(150, 2000, 7000, .10), brush=(800, 4000, .16), pool=('wood', .6)),
 'deck':      dict(thump=(88, 1.0), ring=[(104, .16, 1.2), (158, .13, 1.0), (246, .10, .7), (395, .06, .45), (690, .035, .25)], skin=(300, 2200, .016, .30), sand=(500, 1500, 6500, .13), brush=(700, 4000, .22), pool=('dock', .45), board=.16),      # boards over air: every board its own drum
 'grate':     dict(thump=(150, .5), ring=[(150, .05, .9), (210, .08, .8), (365, .11, .7), (371, .11, .6), (590, .13, .6), (603, .12, .5), (930, .12, .6), (1410, .10, .5), (1432, .10, .4), (2080, .08, .4), (2950, .06, .3), (4100, .05, .25), (5600, .03, .2)], skin=(1000, 7000, .007, 1.0), sand=(120, 3000, 9000, .10), brush=(1500, 7000, .10), pool=('tile', .7), board=.07),
 'dust':      dict(thump=(150, .55), ring=[(300, .020, .3)], skin=(500, 5000, .020, .45), sand=(5200, 1500, 11000, .9), brush=(900, 11000, .75), pool=('dust', .6), long=1, dry=1),      # stone dust of Van Am: crisp, 170 ms long in the film
}
# what real steps measure, dB per octave from 120 Hz (first two numbers: heel's time to a hundredth of its energy flow in ms, and who says so)
TARGET = {
 'brick':     [-3, 0, 0, -3, -7, -13, -20], 'hex': [0, 0, -4, -8, -14, -21, -28], 'granite': [-9, -5, -2, -1, 0, -9, -20], 'polished': [-9, -7, -4, 0, 0, -5, -13], 'limestone': [-6, -2, 0, -4, -13, -22, -32], 'bluestone': [-6, -3, 0, -1, -7, -16, -26],
 'concrete':  [-1, 0, -4, -7, -11, -16, -22], 'asphalt': [0, -1, -7, -11, -16, -23, -31], 'tile': [-7, -4, 0, 0, -5, -11, -20], 'wood': [1, 0, -7, -14, -21, -26, -32], 'deck': [3, 0, -9, -15, -18, -23, -27], 'grate': [-7, -4, -1, 0, -3, -8, -16], 'dust': [-7, -5, -3, 0, 0, -4, -12]}
def spectrum(ys):
    S = np.zeros(len(BANDS))
    for y in ys: Y = np.abs(np.fft.rfft(y))**2; f = np.fft.rfftfreq(len(y), 1 / FS); S += np.array([Y[(f >= a) & (f < b)].sum() for a, b in BANDS]) / (Y.sum() + 1e-12)
    return 10 * np.log10(S / S.max() + 1e-9)
def lead(ys, want, times=4, most=16):
    """brings the mean spectrum of a family to the measured one with one smooth filter for all its sounds, so that their differences stay"""
    want = np.array(want, float); mid = np.array([np.sqrt(a * b) for a, b in BANDS]); G2 = np.zeros(len(BANDS))
    def go(y, G2): n = len(y) + 1024; f = np.fft.rfftfreq(n, 1 / FS); q = np.interp(np.log(np.maximum(f, 20)), np.log(mid), G2); lg = q * np.log(10) / 20; full = np.concatenate([lg, lg[-2:0:-1]]) if n % 2 == 0 else np.concatenate([lg, lg[:0:-1]]); c = np.fft.ifft(full).real; h = np.zeros(n); h[0] = c[0]; h[1:(n + 1) // 2] = 2 * c[1:(n + 1) // 2]; H = np.exp(np.fft.fft(h))[:len(f)]; return np.fft.irfft(np.fft.rfft(y, n) * H, n)[:len(y)]      # minimum phase: no sound before its cause
    for _ in range(times): d = want - spectrum([go(y, G2) for y in ys]); G2 = np.clip(G2 + d - d.mean(), -most, most)
    return [go(y, G2) for y in ys]
def blows(C, i, fam, gap=.26, thr=10, L=.09, clean=1.0):
    """single blows, heel or toe, out of somebody's walking"""
    x = C.gate(C.filt(C.raw(i, fam), 'high', 90), clean); e = C.db(C.rms(C.filt(x, 'high', 200), 5, 2)); pk, _ = sg.find_peaks(e, distance=30, prominence=thr); r = []
    if not len(pk): return r
    top = np.percentile(e[pk], 90)
    for p in pk:
        if e[p] < top - 16: continue
        k = p
        while k > 0 and e[k] > e[p] - 20 and p - k < 15: k -= 1
        a = int(max(0, k * .002 - .0015) * FS); y = x[a:a + int(L * FS)].copy()
        if len(y) > .02 * FS: r.append(unit(C.fade(np.pad(y, (0, max(0, int(L * FS) - len(y)))), .0008, .05)))
    return r
POOL = {'conc': [272380, 272381, 431902, 219673], 'stone': [422756, 422762, 425672], 'tile': [138071, 371015, 425683], 'dull': [422854, 278925, 219673], 'wood': [273406], 'dock': [275252], 'dust': [431893, 353799]}
_pool = {}
def pool(C, k, fam):
    if k not in _pool: _pool[k] = [b for i in POOL[k] for b in blows(C, i, fam)[:14]]; print(f'  {k}: {len(_pool[k])} real blows')
    for i in POOL[k]: C.USED.setdefault(str(i), set()).add(fam)
    return _pool[k]
def hard(C, k, part, n):
    q = G[k]; out = []; P = pool(C, q['pool'][0], 'step_' + k); long = q.get('long', 0)
    for v in range(n):
        N = int((.60 if part != 's' else .34) * FS) if k in ('grate', 'deck') else int((.30 if part != 's' or long else .26) * FS); board = np.exp(g.normal(0, q.get('board', .0))); ring = [(f * board, d, a) for f, d, a in q['ring']]; y = np.zeros(N); f0, th = q['thump']; lo, hi, sd, sk = q['skin']
        if part in 'ht':
            heel = part == 'h'; w = 1.0 if heel else .75
            y += th * (1.0 if heel else .55) * partials(N, [(f0 * (1 if heel else 1.35), .024, 1.0), (f0 * 1.9, .014, .4)], .07) * 1.2
            hit = partials(N, ring) / np.sqrt(sum(a * a for _, _, a in ring)); y += hit * (1 if heel else .8)
            for c in range(q.get('click', 1) if heel else 1 + (g.random() < .5)):      # over a joint the sole meets two edges
                o = 0 if c == 0 else int(g.uniform(.006, .022) * FS); e = np.zeros(N); e[o:] = env(N - o, .0006 if heel else .0016, sd * (1 if heel else 1.5)); y += sk * (1 if c == 0 else .45) * 1.6 * band(g.normal(size=N), lo, hi) * e
            b = P[int(g.integers(len(P)))]; b = sg.resample_poly(b, int(1000 * g.uniform(.90, 1.12)), 1000); m = min(N, len(b)); y[:m] += q['pool'][1] * 1.5 * b[:m]
            dry = q.get('dry', .45); L = (.17 if long else .11 if k == 'asphalt' else .045 if heel else .06) * g.uniform(.8, 1.25); e = env(N, .003 if heel else .006, L); y += dry * q['sand'][3] * grains(N, q['sand'][0] * (1.6 if long else 1), e, q['sand'][1], q['sand'][2]) + dry * (.55 if not long else .8) * q['brush'][2] * unit(rub(N, e, q['brush'][0], q['brush'][1])) * w
        else:      # the sole turns and leaves the ground: sand and rubber, no blow
            m = int(g.uniform(.10, .19) * FS); e = np.zeros(N); e[:m] = swell(m, g.uniform(.25, .6), g.uniform(.65, .85)); y += q['brush'][2] * 1.3 * unit(rub(N, e, q['brush'][0], q['brush'][1], 45)) + q['sand'][3] * 1.3 * grains(N, q['sand'][0] * 1.3, e, q['sand'][1], q['sand'][2]); y += .05 * partials(N, ring) * e
        out.append(C.fade(y, .0006, .06))
    want = np.array(TARGET[k], float); want = want + (np.array([-2, -1, 0, 0, 1, 2, 2]) if part == 't' else np.array([-14, -11, -6, -1, 0, 2, 2]) if part == 's' else 0); return level(C, lead(out, want))
def level(C, ys, keep=.5):
    l = [C.loud(y) for y in ys]; m = np.median(l); return [y * 10**((-(a - m) * (1 - keep) - m) / 20) for y, a in zip(ys, l)]
def loose(C, k, ids, part, n, L, split, **kw):
    """recorded ground that gives way: the heel's part and the roll's part of real walking steps"""
    w = [C.steps([i], 'step_' + k, n, L=L, quiet_print=True, **kw) for i in ids]; ys = [y for q in w for y in q][:max(n, 12)]; out = []
    for y in ys:
        c = int(split * FS)
        if part == 'h': z = C.fade(y[:c + int(.05 * FS)], .0015, .07)
        elif part == 't': z = C.fade(y[max(0, c - int(.02 * FS)):], .02, .08)
        else: z = C.fade(y[max(0, len(y) // 2 - int(.03 * FS)):len(y) // 2 + int(.13 * FS)], .05, .07)
        if len(z) > .05 * FS: out.append(z)
    while len(out) < n: a, b = g.choice(len(out), 2, replace=False); z = np.zeros(max(len(out[a]), len(out[b]))); z[:len(out[a])] += out[a]; o = int(g.uniform(.004, .02) * FS); z[o:len(out[b])] += .6 * out[b][:max(0, len(z[o:len(out[b])]))]; out.append(sg.resample_poly(z, int(1000 * g.uniform(.88, 1.14)), 1000))
    return level(C, out[:n])
LOOSE = {'gravel': dict(ids=[398778, 249922], L=.36, split=.13, gap=.24, thr=9, hp=170), 'grass': dict(ids=[429802, 395562], L=.42, split=.16, gap=.35, thr=6, hp=70), 'soil': dict(ids=[278925, 422854], L=.32, split=.11, gap=.26, thr=9), 'leaves': dict(ids=[421791, 62591, 207125, 379175], L=.5, split=.20, gap=.42, thr=7, hp=120), 'snow': dict(ids=[382275, 187381], L=.5, split=.20, gap=.42, thr=7, hp=60)}
def make(C, ground, part, n):
    global g; g = np.random.default_rng(abs(hash_(ground + part)) % (1 << 31))
    if ground == 'squeak': return squeak(C, n)
    if ground in LOOSE: return loose(C, ground, part=part, n=n, **LOOSE[ground])
    return hard(C, ground, part, n)
def hash_(s): h = 7; [h := (h * 31 + ord(c)) & 0x7fffffff for c in s]; return h
def squeak(C, n):
    """wet rubber on polished stone: it sticks and slips a thousand times a second"""
    out = []
    for _ in range(n): m = int(g.uniform(.05, .14) * FS); t = np.arange(m) / FS; f = g.uniform(900, 2100) * (1 + g.uniform(-.25, .35) * t / t[-1] + .02 * np.interp(t, np.linspace(0, t[-1], 9), g.normal(size=9))); p = np.cumsum(f) / FS * 2 * np.pi; y = sum(np.sin(k * p + g.uniform(0, 6)) / k**1.2 for k in range(1, 6)) * swell(m, .15, .6) * (1 + .3 * g.normal(size=m).cumsum() / np.sqrt(m)); out.append(C.fade(band(y, 700, 9000), .004, .03))
    return level(C, out)
