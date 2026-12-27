#!/usr/bin/env python3
"""Cuts the sounds of the walk out of openly licensed recordings and writes assets/sound (one .ogg per family, bank.txt says what lies where, SOURCES.md who recorded it).

    python3 tools/cook_sound.py RAWDIR [family ...]          (VARIED=1 in front: the second set of footsteps, into assets/sound_varied; name its step families)

All recordings are CC0 (public domain dedication) clips of FSD50K, the open research collection on Zenodo (record 4060432, metadata) and Hugging Face (Fhrozen/FSD50k, single clips), fetched once
into RAWDIR. Bells, wind, hum, thunder's long tail and the ring of metal are computed, here or in src/sound_*.cpp. Needs numpy, scipy and ffmpeg.
A family is a list of short sounds (steps, calls: "shots") or of seamless loops ("loop"). Levels: every sound is brought to a loudness (A-weighted) that src/sound_world.cpp counts on, so that it can speak in decibels."""
import csv, json, os, subprocess, sys, time, urllib.request, zipfile
import numpy as np, scipy.io.wavfile as W, scipy.signal as sg
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VARIED = os.environ.get('VARIED') == '1'; OUT = f'{ROOT}/assets/sound' + ('_varied' if VARIED else ''); FS = 44100
RAW = sys.argv[1] if len(sys.argv) > 1 else '.'; ONLY = sys.argv[2:]

# ---- the recordings ---------------------------------------------------------------------------------------------------------------------------
def metadata():
    p = f'{RAW}/FSD50K.metadata.zip'
    if not os.path.exists(p): urllib.request.urlretrieve('https://zenodo.org/api/records/4060432/files/FSD50K.metadata.zip/content', p)
    z = zipfile.ZipFile(p); D = {}
    for s in ('dev', 'eval'):
        for k, v in json.loads(z.read(f'FSD50K.metadata/{s}_clips_info_FSD50K.json')).items(): D[k] = dict(v, set=s)
    return D
META = metadata(); USED = {}
def raw(i, fam):
    i = str(i); m = META[i]; assert 'publicdomain/zero' in m['license'], f'{i} is not CC0'
    USED.setdefault(i, set()).add(fam); p = f'{RAW}/{i}.wav'
    if not os.path.exists(p):
        q = urllib.request.Request(f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{m['set']}/{i}.wav", headers={'User-Agent': 'dataset-fetch/1.0'}); open(p, 'wb').write(urllib.request.urlopen(q, timeout=60).read()); time.sleep(.3)
    f, x = W.read(p); x = x.astype(np.float64) / (32768. if x.dtype == np.int16 else 2147483648. if x.dtype == np.int32 else 1.)
    if x.ndim > 1: x = x.mean(1)
    return x if f == FS else sg.resample_poly(x, FS, f)

# ---- tools ------------------------------------------------------------------------------------------------------------------------------------
db = lambda x: 20 * np.log10(np.maximum(x, 1e-9))
def filt(x, kind, f, order=2, fs=FS): return sg.sosfiltfilt(sg.butter(order, f, kind, fs=fs, output='sos'), x)
def aweight(x, fs=FS):
    n = len(x); X = np.fft.rfft(x, max(n, 1024)); f = np.fft.rfftfreq(max(n, 1024), 1 / fs); g = 12194**2 * f**4 / ((f**2 + 20.6**2) * np.sqrt((f**2 + 107.7**2) * (f**2 + 737.9**2)) * (f**2 + 12194**2) + 1e-9) * 1.2589
    return np.fft.irfft(X * g, max(n, 1024))[:n]
def rms(x, ms=5, hop=2.5, fs=FS):
    n = max(1, int(fs * ms / 1000)); h = max(1, int(fs * hop / 1000)); c = np.cumsum(np.concatenate([[0], x**2])); a = np.arange(0, max(1, len(x) - n), h); return np.sqrt(np.maximum(0, c[np.minimum(a + n, len(x))] - c[a]) / n)
def loud(x, ms=60, fs=FS): return db(rms(aweight(x, fs), ms, ms / 4, fs).max())            # the loudest 60 ms, A-weighted
def level(x, fs=FS): return db(np.sqrt((aweight(x, fs)**2).mean()))
def gate(x, amount=1.0, floor=.06, quiet=12):
    """takes the steady noise of the place out of a close recording: per band what the quietest parts hold"""
    if amount <= 0: return x
    n, h = 1024, 256; f, t, S = sg.stft(x, FS, nperseg=n, noverlap=n - h); P = np.abs(S)**2; P = sg.convolve2d(P, np.ones((3, 3)) / 9, 'same', 'symm'); N = np.percentile(P, quiet, axis=1, keepdims=True) * 2.2
    G = np.maximum(floor, 1 - amount * np.sqrt(N / np.maximum(P, 1e-20))); G = sg.convolve2d(G, np.ones((3, 1)) / 3, 'same', 'symm'); _, y = sg.istft(S * G, FS, nperseg=n, noverlap=n - h); y = y[:len(x)]; return np.pad(y, (0, len(x) - len(y)))
def fade(x, a=.002, b=.04, fs=FS):
    x = x.copy(); n = min(len(x), int(a * fs)); m = min(len(x), int(b * fs))
    if n: x[:n] *= .5 - .5 * np.cos(np.pi * np.arange(n) / n)
    if m: x[-m:] *= .5 + .5 * np.cos(np.pi * np.arange(m) / m)
    return x
def opener(sec=2.6):
    """an electric arm over a door: a small motor behind gears runs up, works, runs down"""
    g = np.random.default_rng(11); n = int(sec * FS); t = np.arange(n) / FS; run = np.clip(t / .35, 0, 1) * np.clip((sec - t) / .55, 0, 1); run = run * run * (3 - 2 * run); f = 46 * (.35 + .65 * run) * (1 + .012 * np.sin(2 * np.pi * 2.1 * t) + .006 * np.cumsum(g.normal(0, 1, n)) / np.sqrt(n)); ph = 2 * np.pi * np.cumsum(f) / FS
    x = sum(a * np.sin(k * ph + g.uniform(0, 6.28)) for k, a in ((1, .5), (2, .8), (3, .25), (4, .35), (9, .22), (18, .30), (27, .10), (36, .12))) * (1 + .18 * np.sin(ph / 4)); hiss = filt(g.normal(0, 1, n), 'band', (700, 3800)) * (.5 + .5 * np.sin(9 * ph) ** 2); x = filt(x * .5 + hiss * .28, 'low', 4200) * run; return fade(x, .02, .2)
def onsets(x, gap=.22, thr=14):
    e = db(rms(filt(x, 'high', 80), 8, 2.5)); h = FS * 2.5 / 1000; pk, _ = sg.find_peaks(e, distance=int(gap / .0025), prominence=thr); out = []
    for p in pk:      # back to where the attack begins
        k = p
        while k > 0 and e[k] > e[p] - 24 and p - k < 24: k -= 1
        out.append((k * h / FS, e[p]))
    return out
def steps(ids, fam, n=16, L=.32, gap=.24, clean=1.0, hp=45, lp=None, thr=14, pre=.003, spread=4, t0=0, t1=1e9, quiet_print=False):
    """single footfalls out of recordings of somebody walking: the ones that stand clear of their neighbours and are alike in strength"""
    c = []
    for i in ids:
        x = filt(raw(i, fam), 'high', hp); x = gate(x, clean); x = filt(x, 'low', lp) if lp else x; o = onsets(x, gap, thr)
        for k, (t, e) in enumerate(o):
            if t < max(.02, t0) or t > t1 or t + L * .6 > len(x) / FS: continue
            end = min(t + L, o[k + 1][0] - .02 if k + 1 < len(o) else 1e9, len(x) / FS)
            if end - t < L * .55: continue
            y = x[int((t - pre) * FS):int(end * FS)]; before = x[int(max(0, t - .06) * FS):int((t - .004) * FS)]; c.append((loud(y), db(np.sqrt((before**2).mean()) + 1e-9), fade(y, .0015, min(.12, (end - t) * .4)), i))
    if not c: raise SystemExit(f'{fam}: no steps')
    m = np.median([q[0] for q in c]); c = [q for q in c if abs(q[0] - m) < spread * 1.6]; c.sort(key=lambda q: abs(q[0] - m) * 1.2 + max(0, q[1] - q[0] + 30) * .5); c = c[:n]
    quiet_print or print(f'  {fam}: {len(c)} steps, spread {np.std([q[0] for q in c]):.1f} dB, silence before {np.median([q[1]-q[0] for q in c]):.0f} dB')
    return [q[2] * 10**((-(q[0] - m) * .55 - m) / 20) for q in c]      # natural differences halved
def more(c, n):
    """further variants of a small family: two of them a few hundredths apart, a little higher or lower"""
    g = np.random.default_rng(3); r = list(c)
    while len(r) < n: a, b = g.choice(len(c), 2, replace=False); k = int(g.uniform(.02, .06) * FS); q = int(1000 * g.uniform(.86, 1.16)); y = np.zeros(max(len(c[a]), len(c[b]) + k)); y[:len(c[a])] += c[a]; y[k:k + len(c[b])] += .6 * c[b]; y = sg.resample_poly(y, q, 1000); r.append(y * 10**(-loud(y) / 20))
    return r
def cut(i, fam, a, b, hp=60, lp=None, clean=0, fi=.01, fo=.08, quiet=12):
    x = raw(i, fam); x = filt(x, 'high', hp); x = filt(x, 'low', lp) if lp else x; x = gate(x, clean, quiet=quiet) if clean else x; y = fade(x[int(a * FS):int(min(b * FS, len(x)))], fi, fo); return y * 10**(-loud(y) / 20)
def calls(i, fam, hp, lp=None, clean=1.2, gap=.5, thr=12, pad=.05, lo=.05, hi=4, n=99, quiet=25):
    """the phrases of one bird: parts louder than the rest, split where it pauses for longer than gap seconds"""
    x = filt(raw(i, fam), 'high', hp, 4); x = filt(x, 'low', lp, 4) if lp else x; x = gate(x, clean, .02, quiet); e = db(rms(x, 20, 5)); on = e > max(np.percentile(e, 98) - 22, np.percentile(e, 20) + thr); T = np.flatnonzero(on) * .005; out = []
    if not len(T): return []
    s = T[0]; p = s
    for t in list(T[1:]) + [1e9]:
        if t - p > gap:
            if p - s > lo: out.append((s, min(p + .02, s + hi)))
            s = t
        p = t
    r = []
    for a, b in out[:n]: y = fade(x[int(max(0, a - pad) * FS):int((b + pad) * FS)], .01, .04); r.append(y * 10**(-loud(y) / 20))
    return r
def even(x, sec=2.5, amount=.8):
    """takes slow swells out of a bed, so that the engine's own gusts and hours are the only ones"""
    e = rms(aweight(x), sec * 1000, 50); e = np.interp(np.arange(len(x)), np.arange(len(e)) * FS * .05 + sec * FS / 2, e); g = (np.median(e) / np.maximum(e, 1e-9))**amount; return x * np.clip(g, .25, 4)
def loop(parts, fam, xf=1.5, fs=32000, hp=35, lp=None, clean=0, amount=.8):
    """one seamless bed: the parts are laid over each other's ends with equal power, and the last over the beginning of the first. Parts: (clip, from, to)"""
    seg = []
    for i, a, b in parts:
        x = raw(i, fam); x = filt(x, 'high', hp); x = filt(x, 'low', lp) if lp else x; x = gate(x, clean, .1) if clean else x; x = even(x[int(a * FS):int(min(b * FS, len(x)))], amount=amount); seg.append(x * 10**(-level(x) / 20))
    n = int(xf * FS); r = np.sin(np.linspace(0, np.pi / 2, n)); y = seg[0]
    for s in seg[1:]: y = np.concatenate([y[:-n], y[-n:] * r[::-1] + s[:n] * r, s[n:]])
    y = np.concatenate([y[-n:] * r[::-1] + y[:n] * r, y[n:-n]]); y = sg.resample_poly(np.concatenate([y[-FS:], y, y[:FS]]), fs, FS)[fs:]; y = y[:int(round((len(seg) and sum(len(s) for s in seg) - n * len(seg)) * fs / FS))]
    pk = np.abs(y).max(); lim = 10**(13 / 20) * np.sqrt((y**2).mean()); y = np.where(np.abs(y) > lim, np.sign(y) * (lim + (np.abs(y) - lim) * .25), y) if pk > lim else y; return [y * 10**(-level(y, fs) / 20)]
def bell(f0, T, seed, strike=1.0, length=None, warm=1.0):
    """a church bell: hum, prime, tierce, quint, nominal and the partials above it (ratios to the nominal's octave), every one a pair that beats slowly, plus the clapper's short blow. f0: the strike note"""
    g = np.random.default_rng(seed); length = length or T * 1.1; t = np.arange(int(length * FS)) / FS; y = np.zeros(len(t))
    P = [(.5, .55, 1.0), (1.0, .62, .62), (1.183, .85, .55), (1.506, .30, .32), (2.0, 1.0, .30), (2.514, .42, .20), (2.662, .32, .19), (3.011, .46, .16), (3.36, .14, .12), (4.166, .34, .10), (5.433, .22, .075), (6.796, .15, .055), (8.215, .09, .042), (9.66, .06, .034)]
    for r, a, d in P:
        f = f0 * r * (1 + g.uniform(-.004, .004)); s = g.uniform(.0004, .0011); q = g.uniform(.25, .6); tau = T * d / 2.3
        if f * (1 + s) > 16000: continue
        for k, w in ((-1, 1 - q), (1, q)): y += a * w * np.sin(2 * np.pi * f * (1 + k * s) * t + g.uniform(0, 6.28)) * np.exp(-t / tau) * (1 - np.exp(-t / (.0008 + .0009 * r)))
    n = int(.09 * FS); c = g.normal(size=n) * np.exp(-np.arange(n) / (.012 * FS)); c = sg.sosfilt(sg.butter(2, [f0 * 2.2, min(9000, f0 * 14)], 'band', fs=FS, output='sos'), c); y[:n] += strike * .5 * c / np.abs(c).max(); y = fade(y, .0005, length * .35); return [y * 10**(-loud(y) / 20)]

# ---- the families -----------------------------------------------------------------------------------------------------------------------------
F = {
  # the walker's feet: one whole step a sound, for walking, running, stairs up and down, and the sole that rubs (cook_steps.py), then what lies on top of it
  'step_wet':    lambda n: steps([173596], n, 18, L=.28, gap=.26, hp=900),          # the film of water under the sole, laid over the dry step
  'step_splash': lambda n: more(steps([249930], n, 9, L=.40, gap=.22, thr=7, hp=250), 12),
  'cloth':       lambda n: steps([97167, 13849, 14186], n, 16, L=.40, gap=.35, thr=5, hp=350, spread=6),
  # the city
  'bed_hum':     lambda n: loop([(212146, .3, 27), (154858, .5, 22)], n, 2.5),
  'bed_street':  lambda n: loop([(212187, .5, 25), (212186, .5, 28), (212197, .5, 19.5)], n, 2.5, amount=.45),
  'bed_fast':    lambda n: loop([(235541, .5, 28.5), (184609, .5, 20.5)], n, 2.5),
  'bed_wet':     lambda n: loop([(396489, .3, 14.5), (396488, .3, 11.5)], n, 1.5),
  'tyre':        lambda n: loop([(160684, .8, 9.8)], n, 1.2),
  'engine':      lambda n: loop([(393763, .4, 5.4)], n, .9, lp=6000, amount=1),
  'bus':         lambda n: [cut(338212, n, 1, 27.2, fi=2, fo=2), cut(353178, n, 9, 29, fi=3, fo=4), cut(264309, n, .2, 11.4, fi=2, fo=1.5), cut(153538, n, .3, 16.5, fi=2, fo=3)],
  'air':         lambda n: [cut(393663, n, .28, 3.2, hp=200, fo=1.4), cut(263116, n, 2.05, 3.4, hp=300, fo=.7), cut(379368, n, 0, .42, hp=400, fo=.12)],
  'horn':        lambda n: [cut(182474, n, 1.2, 3.1, hp=200, clean=1, fo=.3), cut(175846, n, .22, 2.35, hp=250, clean=1, fo=.3), cut(83465, n, 1.05, 1.75, hp=250, clean=.6, fo=.2), cut(175844, n, .35, 1.9, hp=250, clean=1, fo=.4), cut(179860, n, .22, 1.7, hp=250, clean=1, fo=.4)],
  'siren':       lambda n: [cut(159750, n, .6, 22.6, hp=200, clean=.8, fi=.8, fo=5), cut(159755, n, 2.2, 13.6, hp=200, clean=.8, fi=2.5, fo=.6), cut(393667, n, .2, 15.5, hp=300, clean=.8, fi=.5, fo=1.5)],
  'train':       lambda n: [cut(380685, n, .3, 15.5, fi=1.5, fo=3), cut(380686, n, .3, 19, fi=2, fo=4), cut(380680, n, .3, 14, fi=1.5, fo=4), cut(232164, n, .3, 22, fi=3, fo=4)],
  'plane':       lambda n: [cut(251962, n, 0, 24.3, fi=5, fo=8), cut(251966, n, 0, 27.6, fi=6, fo=7), cut(251958, n, 0, 17.8, fi=5, fo=6)],
  'heli':        lambda n: [cut(249568, n, .2, 19.3, fi=6, fo=7)],
  'plant':       lambda n: loop([(241701, .5, 14.5)], n, 1.5) + loop([(372548, .5, 14.5)], n, 1.5),
  'murmur':      lambda n: loop([(360702, .3, 11.1), (199340, .4, 25.2)], n, 2, hp=140, lp=2600),
  'clap':        lambda n: [cut(399666, n, t - .012, t + .19, hp=120, clean=.6, fo=.10) for t in (.87, 1.12, 1.38, 1.62, 1.85, 2.08, 2.30, 2.54, 2.79, 3.04, 3.28, 3.51)],      # two hands: applause of one, taken apart
  'five':        lambda n: [cut(412157, n, .385, .62, hp=90, clean=.5, fo=.14)],
  'plate':       lambda n: [cut(414763, n, .135, .30, hp=90, lp=7000, clean=.3, fo=.06)],      # the button beside a door gives and clicks
  'opener':      lambda n: [opener()],                                                                 # the motor over that door, computed
  'door':        lambda n: [cut(131991, n, .12, .74, hp=45, clean=.5, fo=.25), cut(421487, n, .28, 1.15, hp=45, clean=.5, fo=.3), cut(324504, n, 1.52, 2.35, hp=60, clean=.5, fo=.3), cut(406197, n, .30, 1.7, hp=60, lp=5000, clean=.5, fo=.7), cut(335737, n, 3.55, 5.0, hp=50, clean=.8, fo=.5)],
  'dog':         lambda n: [cut(398885, n, 1.65, 2.75, hp=200, clean=.8), cut(398885, n, 5.4, 5.7, hp=200, clean=.8), cut(398885, n, 8.4, 9.15, hp=200, clean=.8)],
  'ship':        lambda n: [cut(261846, n, 1.1, 5.2, hp=90, clean=.7, fi=.5, fo=1.0)],
  # beasts of this place: no European songbird that never sang on Morningside Heights
  'robin':       lambda n: calls(434024, n, 1400, gap=.42, hi=3.2),
  'wren':        lambda n: calls(427893, n, 1800, gap=.6) + calls(213341, n, 1700, gap=.5, n=4),
  'titmouse':    lambda n: [cut(271150, n, .02, 1.3, hp=1300, clean=.6)],
  'finch':       lambda n: calls(182529, n, 1800, gap=.5, n=3) + calls(184870, n, 1800, gap=.5, n=4),
  'cicada':      lambda n: loop([(197916, .3, 12.2)], n, 1.5, hp=1500),
  'katydid':     lambda n: loop([(268955, .4, 22), (268956, .4, 22)], n, 2, hp=1200),
  'cricket':     lambda n: loop([(134772, .4, 22.2)], n, .4, hp=2200, clean=1.2, amount=0) + loop([(263865, .2, 7.1)], n, .4, hp=2200, clean=1.0, amount=0),
  'crickets':    lambda n: loop([(129678, .3, 15.3), (220281, .5, 24)], n, 2, hp=1400),
  # weather and water
  'leaves':      lambda n: loop([(371719, .4, 13.8)], n, 2, hp=250),
  'scrape':      lambda n: steps([422963, 362253], n, 12, L=1.1, gap=.6, thr=5, hp=500, spread=7),
  'fountain':    lambda n: loop([(352961, .8, 19), (387955, 1, 28)], n, 2),
  'trickle':     lambda n: loop([(193784, .3, 13.7)], n, 1.2, hp=150),
  'rain_light':  lambda n: loop([(50057, .2, 10.9), (50059, .2, 14.6)], n, 1.5, hp=120),
  'rain_heavy':  lambda n: loop([(50058, 5.5, 13.3), (380153, 1, 26.5)], n, 1.5, hp=90),
  'rain_leaves': lambda n: loop([(328995, .5, 28)], n, 2, hp=180),
  'rain_puddle': lambda n: loop([(202898, .4, 18.4)], n, 1.5, hp=220),
  'rain_stone':  lambda n: loop([(398738, .6, 12.6)], n, 1.5, hp=180),                  # one ground each: concrete, grass, cloth stretched over one's head (a car's roof, without its boom), and what runs down the pipes
  'rain_grass':  lambda n: loop([(398739, .8, 15.6)], n, 1.5, hp=260),
  'rain_cloth':  lambda n: loop([(420469, 12.5, 24.8)], n, 1.5, hp=170, lp=5200),
  'gutter':      lambda n: loop([(394792, .5, 26)], n, 2, hp=160) + loop([(427602, .4, 22)], n, 1.5, hp=220, amount=.15),
  'drop':        lambda n: steps([420221], n, 7, L=.17, gap=.12, thr=9, hp=350, lp=5200, spread=8) + steps([395415], n, 7, L=.13, gap=.12, thr=8, hp=500, lp=3600, spread=8),
  'thunder':     lambda n: [cut(253953, n, .9, 19.6, hp=25, fi=.002, fo=6), cut(191992, n, .9, 21.4, hp=25, fi=.01, fo=6), cut(37299, n, .15, 22.4, hp=25, fi=.002, fo=6), cut(336314, n, 1.6, 13.9, hp=25, fi=.02, fo=4)],
  'thunder_far': lambda n: [cut(242016, n, .3, 18.4, hp=25, fi=.3, fo=5), cut(414064, n, .2, 16.5, hp=25, fi=.2, fo=3), cut(242015, n, .1, 17.7, hp=25, fi=.2, fo=5), cut(236996, n, .3, 15.9, hp=25, fi=.6, fo=3), cut(360297, n, .5, 13.2, hp=25, fi=.2, fo=4)],
  'halyard':     lambda n: steps([181936], n, 9, L=.30, gap=.3, thr=9, hp=700),
  'flag':        lambda n: [cut(244976, n, 0, .7, hp=40), cut(244978, n, 0, .43, hp=40)],
  # computed: Riverside's hour bell of twenty tons sounds the C two octaves below middle C; a middling bell stands for all the smaller ones (the engine plays it higher or lower)
  'bourdon':     lambda n: bell(130.8, 26, 7, .5, 20),
  'bell':        lambda n: bell(523.3, 7.5, 3, .8, 7),
}
import cook_steps as T
for k in list(T.G) + list(T.LOOSE):
    for gait, n in (('w', 24 if VARIED else 16), ('r', 16 if VARIED else 14), ('s', 8)) + ((('u', 16 if VARIED else 14), ('d', 16 if VARIED else 14)) if k in T.G and k != 'dust' else ()): F[f'step_{k}.{gait}'] = lambda n_, k=k, gait=gait, n=n: T.make(sys.modules[__name__], k, gait, n)
import cook_birds as V      # eight birds of New York, computed
for k in V.KINDS: F['bird_' + k] = lambda n_, k=k: V.make(sys.modules[__name__], k)
for k in ('sparrows', 'starlings', 'coo'): F[k] = lambda n_, k=k: V.make(sys.modules[__name__], k)
F['squeak'] = lambda n_: T.make(sys.modules[__name__], 'squeak', '', 8)
SHOTREF, LOOPREF = -20., -26.      # A-weighted level of the loudest 60 ms of a shot, of the whole of a loop, in dB below full scale
LOW = {'bus', 'siren', 'train', 'plane', 'heli', 'thunder', 'thunder_far', 'bourdon', 'ship'}      # far or deep: nothing over 14 kHz in them
def main():
    B = {}; bp = f'{OUT}/bank.txt'
    if ONLY and os.path.exists(bp):
        for l in open(bp):
            if l[0] != '#': k = l.split()[0]; B.setdefault(k, []).append(l.rstrip('\n'))
    old = json.load(open(f'{RAW}/used.json')) if ONLY and os.path.exists(f'{RAW}/used.json') else {}
    for fam, make in F.items():
        if ONLY and fam not in ONLY and fam.split('.')[0] not in ONLY: continue
        c = make(fam); looped = fam in LOOPS; fs = 32000 if looped or fam in LOW else FS; c = [sg.resample_poly(q, fs, FS) for q in c] if fam in LOW else c; ref = LOOPREF if looped else SHOTREF; pk = max(np.abs(y).max() for y in c); g = min(10**(ref / 20), .92 / pk); lines = []; at = 0; y = []
        for q in c: pad = np.zeros(0 if looped else int(.05 * fs)); lines.append((fam, at, len(q))); y += [q * g, pad]; at += len(q) + len(pad)
        y = np.concatenate(y); lost = 20 * np.log10(g) - ref      # peaks that would not fit lower the whole family: bank.txt tells the engine by how much
        W.write(f'{RAW}/tmp.wav', fs, (y * 32767).astype(np.int16)) if not looped else None
        if looped:      # every loop is a file of its own, so that nothing but itself stands before and behind it when it is coded
            lines = []
            for k, q in enumerate(c):
                W.write(f'{RAW}/tmp.wav', fs, (q * g * 32767).astype(np.int16)); enc(f'{fam}{k if len(c) > 1 else ""}', 3); lines.append((fam, 0, len(q), f'{fam}{k if len(c) > 1 else ""}'))
        else: enc(fam, 4)
        B[fam] = [f'{l[0]} {l[3] if looped else fam} {l[1]} {l[2]} {1 if looped else 0} {-lost + 0:.1f}' for l in lines]; print(f'{fam}: {len(c)}, {sum(len(q) for q in c) / fs:.1f} s, peak {20 * np.log10(pk * g):.1f} dB, below level {-lost:.1f} dB')
    os.path.exists(f'{RAW}/tmp.wav') and os.remove(f'{RAW}/tmp.wav')
    with open(bp, 'w') as o:
        o.write('# family file first-sample samples loop db-to-add; written by tools/cook_sound.py\n'); [o.write('\n'.join(B[k]) + '\n') for k in F if k in B]
    for k, v in old.items(): USED.setdefault(k, set()).update(f for f in v if f not in ONLY and f.split('.')[0] in {q.split('.')[0] for q in F})
    json.dump({k: sorted(v) for k, v in USED.items() if v}, open(f'{RAW}/used.json', 'w')); VARIED or sources()
def enc(name, q): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{RAW}/tmp.wav', '-c:a', 'libvorbis', '-q:a', str(q), '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:a', '+bitexact', f'{OUT}/{name}.ogg'], check=True)
LOOPS = {'bed_hum', 'bed_street', 'bed_fast', 'bed_wet', 'tyre', 'engine', 'plant', 'murmur', 'sparrows', 'starlings', 'coo', 'cicada', 'katydid', 'cricket', 'crickets', 'leaves', 'fountain', 'trickle', 'rain_light', 'rain_heavy', 'rain_leaves', 'rain_puddle', 'rain_stone', 'rain_grass', 'rain_cloth', 'gutter'}
def sources():
    r = [(sorted(v)[0], k, sorted(v)) for k, v in USED.items() if v]; r.sort(key=lambda q: ([f.split('.')[0] for f in F].index(q[0].split('.')[0]), int(q[1])))
    with open(f'{OUT}/SOURCES.md', 'w') as o:
        o.write('# Where the sounds come from\n\nEvery recording below was given to the public domain by the person who made it (Creative Commons CC0 1.0, https://creativecommons.org/publicdomain/zero/1.0/). They were taken from\nFSD50K (E. Fonseca, X. Favory, J. Pons, F. Font, X. Serra, https://zenodo.org/records/4060432), an open research collection of clips from freesound.org whose list states the licence of each clip;\nonly clips listed there as CC0 were used. The number is the clip\'s number in that collection and on freesound.org. `tools/cook_sound.py` cuts, cleans, levels and joins them.\nThe church bells (`bourdon.ogg`, `bell.ogg`) are computed by the same script and contain no recording, and so are the cooing of the pigeon, the short call notes of cardinal,\nmockingbird and yellowthroat and the wings of small birds and crows (`tools/cook_birds.py`). Starling, sparrow, crow, jay and cardinal are recordings of these birds, their songs put together anew from single syllables.\nOf mockingbird and yellowthroat there was no free recording: the mockingbird repeats syllables of the other birds listed here, as it does in life, and the song of the yellowthroat is that of a wren, played faster. Wind, metal, hum and echoes are computed by the engine while it runs.\n\n| clip | recorded by | title | used in |\n|---|---|---|---|\n')
        for f, k, v in r: m = META[k]; t = m['title'].replace('|', '/'); o.write(f"| {k} | {m['uploader'].split('@')[0]} | {t} | {', '.join(v)} |\n")
if __name__ == '__main__': main()
