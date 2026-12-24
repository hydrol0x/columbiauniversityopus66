"""The voices and wings of eight birds of New York, computed; nothing here is cut out of a recording. A bird's voice is one or two reeds whose pitch runs along a drawn line and whose windpipe lets the lowest partial
through, so most calls are a single clean tone; crow, jay and the chatter of sparrow and starling are rough, with many partials. What the lines follow, from the literature and from sonagrams of the living birds:
 starling      a song of 10 to 60 s: one or two falling whistles, a low warble full of short motifs of .2 to 1 s, rattles of up to 15 clicks a second, high thin trills at the end; calls: a buzzing "tcheer", chatter
 sparrow       the chirrup, .12 +- .03 s, two notes run into one, 2 to 7 kHz, one or two a second; a churring chatter in quarrels
 pigeon        "coo, roo-c'too-coo", rolled, one tone of 300 to 450 Hz, 2 to 3 s; at take-off wings that clap, 8 to 9 beats a second, and a whistle of 700 +- 50 Hz in the last two thirds of each downstroke
 crow          a caw of .25 to .45 s, partials 550 to 620 Hz apart, loudest between 1.2 and 1.9 kHz, noisy; two to five in a row, half a second to a second apart
 cardinal      whistles, each falling from 6 to 8 kHz and then from 3.5 to under 2 ("cheer", two or three a song, .65 s each), or rising from 2 to 3.3, three a second ("birdie"), one or two kinds a song; a chip, 4 to 8 kHz
 jay           the scream "jay": .3 to .5 s, partials 700 Hz apart, loudest near 3 kHz, falling a little, one to four; a bell-like "tull-ull"; the squeaking pump handle
 mockingbird   phrases, each one syllable sung three to six times over, then the next, four or five in ten seconds, .8 to 7 kHz; of others' songs, alarms and squeaks; a harsh "chack"
 yellowthroat  "witchity-witchity-witchity-witch": three to five times the same three to five notes, 2.5 to 7 kHz, two seconds; a husky "tchep" """
import numpy as np, scipy.signal as sg
FS = 44100; g = np.random.default_rng(1)
def u(a, b): return float(g.uniform(a, b))
def line(pts, n, smooth=.004):
    """through the points (seconds, value), its corners rounded"""
    t = np.arange(n) / FS; y = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]); m = max(1, int(smooth * FS)) | 1; k = np.hanning(m + 2)[1:-1]; k /= k.sum(); return np.convolve(np.pad(y, m // 2, 'edge'), k, 'valid')
def slow(n, hz, a):      # a quantity that wanders
    m = int(n / FS * hz) + 4; return a * np.interp(np.arange(n) / FS * hz, np.arange(m), g.normal(size=m))
def gate(n, a, b): e = np.ones(n); A, B = max(2, int(a * FS)), max(2, int(b * FS)); A, B = min(A, n // 2), min(B, n // 2); e[:A] = np.sin(np.linspace(0, np.pi / 2, A))**2; e[-B:] *= np.cos(np.linspace(0, np.pi / 2, B))**2; return e
def note(pts, amp=None, a=.006, b=.012, over=.03, over3=.008, jit=.0025, wob=1.2):
    """a clean whistle along pts [(seconds, Hz)]; over: the octave's share; amp: points (seconds, 0..1)"""
    n = int(pts[-1][0] * FS); f = np.exp(line([(t, np.log(h)) for t, h in pts], n)) * (1 + slow(n, 90, jit)); p = 2 * np.pi * np.cumsum(f) / FS; e = gate(n, a, b) * 10**(slow(n, 60, wob) / 20)
    if amp is not None: e *= line(amp, n)
    y = np.sin(p); 
    for k, w in ((2, over), (3, over3)): y += w * np.sin(k * p + 1) * (f * k < 16000)
    return y * e
def reed(pts, amp, form, rough=.25, breath=.15, a=.01, b=.03, jit=.006, top=11000, growl=(0, 0)):
    """a rough voice: all partials of the line pts, through the throat form [(Hz, width, dB)], with noise that follows the pulses; growl: (Hz, depth) of a flutter"""
    n = int(pts[-1][0] * FS); f = line(pts, n) * (1 + slow(n, 220, jit) + slow(n, 40, jit * .7)); p = 2 * np.pi * np.cumsum(f) / FS; y = np.zeros(n)
    G = lambda h: sum(10**(d / 20) / (1 + ((h - c) / w)**2) for c, w, d in form)
    for k in range(1, int(top / f.min()) + 1): y += G(f * k) * np.sin(k * p + u(0, 6)) * (f * k < top) * (1 + slow(n, 130, rough))
    x = g.normal(size=n) * (1 + .8 * np.sin(p)); X = np.fft.rfft(x); q = np.fft.rfftfreq(n, 1 / FS); x = np.fft.irfft(X * G(q) * (q < top), n); y = y / (np.sqrt((y**2).mean()) + 1e-9) + breath * 4 * x / (np.sqrt((x**2).mean()) + 1e-9)
    e = gate(n, a, b) * line(amp, n);
    if growl[0]: e = e * (1 - growl[1] * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(growl[0] * (1 + slow(n, 20, .06))) / FS)))
    return y * e * .5
def click(f=3500, ms=4, q=1.2): n = int(ms * 8e-3 * FS); t = np.arange(n) / FS; x = g.normal(size=n) * np.exp(-t / (ms * 1e-3)); return sg.sosfilt(sg.butter(2, [f / 2**(.5 * q), min(f * 2**(.5 * q), 18000)], 'band', fs=FS, output='sos'), x) * 1.5
def lay(parts, tail=.02):
    """[(seconds, sound, strength)] on one strip"""
    n = max(int(t * FS) + len(y) for t, y, _ in parts) + int(tail * FS); o = np.zeros(n)
    for t, y, w in parts: i = int(t * FS); o[i:i + len(y)] += w * y
    return o
def row(ys, gap):      # one after another
    t = 0; P = []
    for y, w in ys: P.append((t, y, w)); t += len(y) / FS + (gap() if callable(gap) else gap)
    return lay(P)
def air(y, m=1.0):      # a voice in the open has no edge: a few reflections from leaves and ground within 40 ms
    o = np.pad(y, (0, int(.05 * FS))); 
    for _ in range(5): d = int(u(.004, .045) * FS); o[d:d + len(y)] += .10 * m * u(.4, 1) * sg.lfilter([.5], [1, -.5], y) * (1 if g.random() < .5 else -1)
    return o

# ---- cardinal -------------------------------------------------------------------------------------------------------------------------------
def cheer(hi, lo, d):      # two voices in one: the right side of the syrinx begins, the left takes over below 3.5 kHz
    a = d * .32; return lay([(0, note([(0, hi), (a * .25, 4600), (a, 3450)], [(0, .25), (a * .3, .8), (a, .9)], .004, .012, .02), .85), (a * .93, note([(0, 2900), (d * .12, 2350), (d * .35, lo * 1.12), (d * .66, lo)], [(0, .7), (d * .12, 1), (d * .4, .8), (d * .66, .25)], .008, .05, .05), 1)])
def birdie(d, lo, hi): return note([(0, lo), (d * .25, lo * 1.12), (d * .8, hi * .96), (d, hi)], [(0, .5), (d * .5, 1), (d, .7)], .01, .012, .03)
def drop(d, hi, lo): return note([(0, hi), (d * .3, hi * .75), (d, lo)], [(0, .6), (d * .3, 1), (d, .3)], .005, .02, .03)
def cardinal_song(i):
    A = i % 4; s = u(.93, 1.07); v = lambda x: x * u(.985, 1.015); w = [.55, .8, .95]
    if A == 0: hi, lo, d = u(6000, 8200), u(1750, 2050), u(.50, .60); Y = [(cheer(v(hi), v(lo), v(d)), (w + [1] * 5)[k]) for k in range(2 + i % 3)]; return row(Y, .10)
    if A == 1: d = u(.20, .26); lo, hi = u(1850, 2150), u(3000, 3500); n = int(g.integers(5, 10)); return row([(birdie(v(d), v(lo), v(hi)), (w + [1] * 9)[k]) for k in range(n)], u(.08, .12))
    if A == 2: hi, lo, d = u(5600, 7600), u(1800, 2100), u(.42, .52); e = u(.13, .17); return row([(cheer(v(hi), v(lo), v(d)), .7 + .15 * min(k, 2)) for k in range(2)] + [(drop(v(e), v(3300), v(1900)), 1 - .03 * k) for k in range(int(g.integers(5, 9)))], .07)
    d = u(.12, .16); return row([(note([(0, v(2300)), (d * .5, v(3100)), (d, v(2500))], None, .008, .012), .6 + .1 * min(k, 4)) for k in range(4)] + [(birdie(v(.3), v(1700), v(2900) * s), 1) for _ in range(int(g.integers(3, 6)))], .075)
def cardinal_chip(i): d = u(.022, .034); return lay([(0, note([(0, u(7200, 8200)), (d * .35, u(6200, 6800)), (d, u(4300, 5000))], [(0, .5), (d * .3, 1), (d, .15)], .0012, .008, .10, .03, .004), 1), (0, click(6500, 2.5, 1.2), .25)])

# ---- jay ------------------------------------------------------------------------------------------------------------------------------------
JAY = [(2950, 420, 0), (1480, 260, -13), (4400, 500, -8), (5200, 500, -11), (2200, 220, -12)]
def jeer(i):
    d = u(.28, .42); f = u(690, 755); one = lambda s, d: reed([(0, f * .93 * s), (d * .10, f * 1.05 * s), (d * .5, f * s), (d, f * .90 * s)], [(0, .5), (d * .08, 1), (d * .7, .9), (d, .3)], JAY, .35, .13, .008, .04, .007, 7500)
    return one(1, d) if i % 3 else row([(one(1, d * .8), 1), (one(.98, d * .85), .9)], u(.12, .2))
def tull(i): f = u(1750, 2050); d = u(.10, .13); o = lambda s, d: note([(0, f * s * .94), (d * .3, f * s), (d, f * s * .97)], [(0, .6), (d * .2, 1), (d, .35)], .006, .03, .22, .10, .002); return row([(o(1.28, d), .8), (o(1, d * 1.5), 1)] * (1 + i % 2), .035)
def pump(i): f = u(1500, 1800); d = u(.11, .15); return row([(note([(0, f), (d, f * 1.12)], None, .008, .01, .30, .15), .8), (note([(0, f * 1.75), (d * .5, f * 1.95), (d * 1.1, f * 1.7)], None, .006, .02, .20, .08), 1), (note([(0, f * 1.05), (d, f * .95)], None, .008, .02, .3, .15), .7)] * (1 + i % 2), .02)

# ---- crow -----------------------------------------------------------------------------------------------------------------------------------
def caw(i):
    d = [.36, .30, .42, .26, .38, .33, .46, .24, .40, .31][i % 10] * u(.95, 1.05); f = u(535, 620); s = u(.95, 1.06); return reed([(0, f * .86), (d * .22, f * 1.06), (d * .55, f), (d, f * .80)], [(0, .45), (d * .10, 1), (d * .62, .85), (d, .15)], [(1450 * s, 330, 0), (1950 * s, 300, -5), (3500 * s, 700, -15), (5200 * s, 1100, -18), (600, 150, -17)], .46, .20, .014, .07, .013, 8500, (u(55, 85), .27))

# ---- house sparrow --------------------------------------------------------------------------------------------------------------------------
def chirrup(i):
    d = float(np.clip(g.normal(.12, .03), .07, .18)); c = u(3000, 3700); k = i % 4; a = d * u(.40, .55); h = lambda q, w=.10: dict(over=w, over3=.06, jit=.008, wob=2.5)
    if k == 0: P = [(0, note([(0, c * .85), (a * .45, c * 1.45), (a, c * 1.02)], None, .004, .006, **h(0)), 1), (a * .9, note([(0, c * 1.05), ((d - a) * .4, c * 1.32), (d - a, c * .76)], [(0, .6), ((d - a) * .4, 1), (d - a, .3)], .004, .02, **h(0)), .9)]
    elif k == 1: P = [(0, note([(0, c * 1.7), (a * .4, c * 1.2), (a, c * .95)], None, .003, .008, **h(0)), .9), (a * .95, note([(0, c * .9), ((d - a) * .5, c * 1.25), (d - a, c * 1.0)], None, .004, .02, **h(0)), 1)]
    elif k == 2: P = [(0, note([(0, c * 1.1), (d * .25, c * 1.5), (d * .5, c * 1.12), (d * .7, c * 1.28), (d, c * .85)], [(0, .5), (d * .25, 1), (d * .5, .6), (d * .7, .9), (d, .25)], .004, .02, **h(0)), 1)]
    else: P = [(0, note([(0, c * .72), (d * .6, c * 1.02), (d * .8, c * 1.3), (d, c * .95)], [(0, .4), (d * .6, .8), (d * .8, 1), (d, .3)], .006, .015, **h(0)), 1)]
    y = lay(P); n = len(y); return y * (1 + .30 * np.sin(2 * np.pi * u(110, 190) * np.arange(n) / FS)) + .02 * lay([(0, sg.sosfilt(sg.butter(2, [2500, 7500], 'band', fs=FS, output='sos'), g.normal(size=n)) * gate(n, .004, .02), 1)], 0)[:n]
def churr(i): r = u(17, 23); return lay([(k / r * u(.98, 1.02), reed([(0, u(2300, 2700)), (.012, u(2900, 3300)), (.030, 2300)], [(0, .6), (.012, 1), (.030, .2)], [(2900, 900, 0), (5200, 900, -8)], .5, .35, .003, .010, .02, 9000), .7 + .3 * np.sin(np.pi * k / 14)) for k in range(int(g.integers(8, 16)))])

# ---- starling -------------------------------------------------------------------------------------------------------------------------------
def fall(d, hi, lo): return note([(0, hi * .94), (d * .12, hi), (d * .35, hi * .80), (d, lo)], [(0, .4), (d * .2, 1), (d * .8, .7), (d, .1)], .02, .08, .04)
def motif():      # half a second of the warble: a handful of unlike notes, the same each time it comes back
    P = []; t = 0; end = u(.25, .7)
    while t < end:
        k = int(g.integers(5)); d = u(.03, .11); c = u(1300, 5200)
        if k == 0: y = note([(0, c), (d, c * u(.55, 1.7))], None, .004, .01, .08)
        elif k == 1: y = reed([(0, u(520, 900)), (d, u(420, 800))], [(0, 1), (d, .4)], [(u(1500, 2500), 500, 0), (u(3200, 4800), 700, -5)], .4, .25, .005, .015, .01, 8000)
        elif k == 2: y = lay([(q * u(.010, .014), click(u(2500, 6000), 2), 1) for q in range(int(d * 80))])
        elif k == 3: y = note([(0, c), (d * .5, c * u(1.2, 1.6)), (d, c * u(.8, 1.1))], None, .005, .01, .06)
        else: d *= 1.6; y = note([(0, c * .8), (d, c * .85)], None, .008, .02, .10) * (1 + .7 * np.sin(2 * np.pi * u(35, 70) * np.arange(int(d * FS)) / FS))
        P.append((t, y, u(.35, 1))); t += d * u(.9, 1.4)
    return lay(P, 0)
def starling_song(i):
    P = []; t = 0
    for _ in range(1 + i % 2): d = u(.55, .95); y = fall(d, u(3300, 5200), u(1500, 2100)); P.append((t, y, 1)); t += d + u(.25, .6)
    for _ in range(int(g.integers(5, 8))):
        m = motif(); w = u(.35, .6)
        for _ in range(int(g.integers(2, 5))): P.append((t, m, w * u(.85, 1.1))); t += len(m) / FS * u(1.0, 1.06)
    r = u(11, 15); n = int(g.integers(10, 20)); c = u(2800, 4200)
    for k in range(n): P.append((t, click(c, 3.2, .9), .8 * min(1, .4 + k * .08))); P.append((t, note([(0, 1500), (.03, 1250)], None, .003, .015), .18)); t += 1 / r
    t += .08; f = u(6300, 7800)
    for k in range(int(g.integers(9, 18))): d = u(.045, .055); P.append((t, note([(0, f * .86), (d * .5, f * 1.08), (d, f * .9)], None, .006, .012), .55)); t += d * 1.25
    return lay(P, .1)
def tcheer(i): d = u(.35, .55); return reed([(0, u(1000, 1150)), (d * .2, 1080), (d, u(820, 920))], [(0, .4), (d * .15, 1), (d * .7, .8), (d, .1)], [(3100, 700, 0), (4600, 800, -6), (2000, 400, -8)], .5, .5, .02, .08, .015, 9000, (u(60, 90), .5))
def tchick(i): return row([(reed([(0, u(1500, 1700)), (.02, 1900), (.045, 1300)], [(0, .7), (.012, 1), (.045, .1)], [(3300, 900, 0), (5500, 1000, -7)], .5, .5, .002, .02, .02, 10000), u(.7, 1)) for _ in range(1 + i % 4)], lambda: u(.05, .11))

# ---- pigeon ---------------------------------------------------------------------------------------------------------------------------------
def coo(d, f, bend, roll=0, dep=.0):      # beak shut: the crop rings, hardly any partial above the first
    y = note([(0, f * .86), (d * .2, f * bend), (d * .6, f), (d, f * .86)], [(0, .3), (d * .25, 1), (d * .7, .8), (d, .1)], .03, .06, .07, .02, .004, .8)
    if roll: n = len(y); y = y * (1 - dep * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(roll * (1 + slow(n, 12, .05))) / FS)))
    return y + .012 * sg.sosfilt(sg.butter(2, [250, 900], 'band', fs=FS, output='sos'), g.normal(size=len(y))) * gate(len(y), .05, .08)
def pigeon_coo(i):
    f = u(330, 400)
    if i % 3 == 2: return row([(coo(u(.7, .95), f * .98, 1.10), .8 + .1 * k) for k in range(1 + int(g.integers(2)))], .45)      # from the nest: long and plain
    r = u(21, 27); one = lambda: [(coo(.30, f * .92, 1.05), .55), (coo(u(.50, .62), f * 1.02, 1.22, r, .85), 1), (coo(.16, f * 1.12, 1.10), .8), (coo(u(.40, .5), f, 1.12, r * .9, .45), .9)]; return row(sum((one() for _ in range(1 + i % 2)), []), lambda: u(.04, .09))
def swish(d, lo, hi, k=2.0): n = int(d * FS); x = sg.sosfilt(sg.butter(1, [lo, hi], 'band', fs=FS, output='sos'), g.normal(size=n)); return x / (x.std() + 1e-9) * np.sin(np.pi * np.linspace(0, 1, n)**.7)**k * .35
def clap(): return lay([(0, click(u(1300, 1900), u(3, 5), 2.6), 1), (u(.001, .003), click(u(700, 1000), 7, 1.6), .7), (0, click(5000, 1.5, 1.5), .35)])
def pigeon_off(i):
    P = []; t = .02; n = int(g.integers(11, 16)); C = int(g.integers(4, 8)); f = u(660, 740)
    for k in range(n):
        T = 1 / (8.9 - .13 * k) * u(.98, 1.02); w = .97**k * (1 - max(0, k - n + 5) * .17)
        if k < C and g.random() < .93: P.append((t, clap(), u(1.3, 2.1) * (1 - .07 * k)))      # the wings meet above the back
        P.append((t + .008, swish(T * .62, 350, 3800), .55 * w)); P.append((t + T * .20, note([(0, f * .9), (T * .16, f * 1.03), (T * .40, f * .94)], None, .015, .02, .25, .12, .012, 3), .11 * w)); P.append((t + T * .62, swish(T * .4, 900, 6000), .16 * w)); t += T
    return lay(P, .05)
def small_off(i):      # sparrow (15 to 20 beats a second), starling (12): a dry purr
    big = i % 2; r = 12.5 if big else u(17, 21); n = int(r * u(.45, .7)); return lay([(k / r * u(.985, 1.015), swish(.7 / r, 500 if big else 900, 6500 if big else 9000), (1 if big else .8) * .94**k) for k in range(n)], .03)
def crow_off(i): return lay([(k / 4.6 * u(.98, 1.02), swish(.13, 180, 2600, 1.6), .9**k) for k in range(5)] + [((k + .55) / 4.6, swish(.09, 700, 4200), .3 * .9**k) for k in range(5)], .05)

# ---- mockingbird ----------------------------------------------------------------------------------------------------------------------------
def mock(i):
    """one phrase: a syllable, three to six times"""
    k = i % 13; n = int(g.integers(3, 7)); c = u(.9, 1.12); gap = u(.03, .08)
    S = [lambda: cheer(5200 * c, 2000 * c, .30), lambda: birdie(.20, 2000 * c, 3300 * c), lambda: row([(note([(0, 2600 * c), (.08, 3900 * c)], None, .006, .01), .8), (note([(0, 3300 * c), (.10, 2100 * c)], None, .006, .015), 1)], .012),
         lambda: reed([(0, 760 * c), (.05, 800 * c), (.22, 690 * c)], [(0, .6), (.03, 1), (.22, .3)], JAY, .3, .10, .006, .03, .006, 7500), lambda: row([(note([(0, 3000 * c), (.06, 3000 * c)], None, .006, .01), .7), (note([(0, 4300 * c), (.13, 3700 * c)], None, .006, .02), 1)], .015),
         lambda: note([(0, 1500 * c), (.05, 2400 * c), (.11, 1700 * c), (.17, 2500 * c)], None, .008, .015, .05), lambda: note([(0, 2300 * c), (.16, 2350 * c)], None, .01, .02, .06) * (1 + .8 * np.sin(2 * np.pi * 38 * np.arange(int(.16 * FS)) / FS)),
         lambda: note([(0, 1200 * c), (.12, 2900 * c), (.20, 3100 * c)], None, .01, .02, .08), lambda: row([(note([(0, 4800 * c), (.035, 3400 * c)], None, .003, .01, .05), 1)] * 3, .018), lambda: chirrup(i),
         lambda: row([(note([(0, 3700 * c), (.07, 2900 * c)], None, .005, .01), 1), (note([(0, 2000 * c), (.07, 2000 * c)], None, .005, .01), .8), (note([(0, 2700 * c), (.09, 3500 * c)], None, .005, .015), .9)], .008),
         lambda: row([(note([(0, 1900 * c), (.13, 1950 * c)], None, .008, .015, .12, .06), 1), (note([(0, 1450 * c), (.15, 1420 * c)], None, .008, .02, .12, .06), .9)], .01), lambda: tull(0)][k]
    st = g.bit_generator.state; ys = []
    for q in range(n): g.bit_generator.state = st; ys.append((S(), .75 + .08 * min(q, 3)))      # the very same syllable each time
    g.bit_generator.state = st; g.random(100 + i); return row(ys, gap)
def chack(i): d = u(.10, .15); return reed([(0, 900), (d * .3, 1050), (d, 800)], [(0, .8), (d * .2, 1), (d, .2)], [(2600, 700, 0), (4300, 900, -4)], .6, .8, .003, .03, .02, 9500)

# ---- common yellowthroat --------------------------------------------------------------------------------------------------------------------
def witchity(i):
    c = u(.94, 1.06); A = [[(.055, 3000, 5200), (.065, 6300, 3600), (.050, 3400, 4900), (.060, 5600, 3000)], [(.070, 5900, 3100), (.050, 3300, 5000), (.075, 5300, 2900)], [(.060, 2900, 4700), (.075, 6500, 3700), (.060, 3300, 3600), (.055, 5000, 3300), (.045, 3500, 5600)]][i % 3]; n = int(g.integers(3, 6)) - (len(A) > 4); Y = []
    for r in range(n):
        for k, (d, a, b) in enumerate(A if r < n - 1 or i % 2 else A[:2]): Y.append((note([(0, a * c), (d * .5, (a * b)**.5 * c * (1.06 if a > b else .96)), (d, b * c)], [(0, .6), (d * .5, 1), (d, .55)], .005, .009, .02, .004, .003), (.55 + .15 * min(r, 3)) * (1 if k % 2 == 0 or len(A) == 3 else .85)))
    return row(Y, lambda: u(.018, .026))
def tchep(i): d = u(.035, .05); return reed([(0, 1500), (d * .3, 1750), (d, 1200)], [(0, .9), (d * .25, 1), (d, .1)], [(4000, 900, 0), (5600, 1000, -5), (2600, 500, -8)], .5, .55, .002, .015, .02, 10000)

def together(kind, C, seconds=26):
    """many of one kind at once, near and far, end joined to beginning: sparrows in a hedge, starlings at their roost, pigeons on a ledge"""
    n = int(seconds * FS); o = np.zeros(n); many, wait, away = {'sparrows': (8, lambda: u(.4, 1.3), 14), 'starlings': (11, lambda: u(.1, 1.8), 15), 'coo': (3, lambda: u(1.5, 6), 8)}[kind]; calls = {'sparrows': lambda: real_sparrow(C, kind, 20), 'starlings': lambda: real_starling(C, kind, 18), 'coo': lambda: [pigeon_coo(k) for k in range(12)]}[kind]()
    for b in range(many):
        w = 10**(-u(0, away) / 20); c = 14000 * w**.7; t = u(0, 2); L = [calls[int(g.integers(len(calls)))] for _ in range(6)]
        while t < seconds - .5:
            if g.random() < .06: t += u(2, 5)      # one falls silent for a while
            y = air(L[int(g.integers(len(L)))] * u(.75, 1.1), 1.8); y = sg.lfilter([1 - np.exp(-2 * np.pi * c / FS)], [1, -np.exp(-2 * np.pi * c / FS)], y)[:n]; i = (int(t * FS) + np.arange(len(y))) % n; o[i] += w * y; t += len(y) / FS + wait()
    return o
KINDS = {'starling.song': (starling_song, 5), 'starling.call': (lambda i: tcheer(i) if i % 3 == 0 else tchick(i), 9), 'sparrow.song': (chirrup, 20), 'pigeon.song': (pigeon_coo, 6), 'pigeon.off': (pigeon_off, 6), 'crow.song': (caw, 10), 'crow.off': (crow_off, 3),
         'cardinal.song': (cardinal_song, 12), 'cardinal.call': (cardinal_chip, 6), 'jay.song': (jeer, 9), 'mockingbird.song': (mock, 39), 'mockingbird.call': (chack, 5), 'yellowthroat.song': (witchity, 6), 'yellowthroat.call': (tchep, 5), 'small.off': (small_off, 6)}
# ---- recorded birds ---------------------------------------------------------------------------------------------------------------------------
# Where a free (CC0) recording of the bird itself exists it is taken; a song is put together anew from its syllables, so that it does not always come with the same number of them.
def part(C, fam, i, a, b, hp, rate=1.0, clean=.8, lp=None, fo=.03):
    """a syllable of recording i from a to b seconds, played a little faster or slower"""
    x = C.filt(C.raw(i, fam), 'high', hp, 4); x = C.filt(x, 'low', lp, 4) if lp else x; x = C.gate(x, clean, .02, 25) if clean else x; y = C.fade(x[int(max(0, a) * FS):int(b * FS)], .004, fo); return sg.resample_poly(y, 1000, int(round(1000 * rate))) / np.abs(y).max()
def at(P):
    """(second, sound, share) laid into one"""
    n = max(int(t * FS) + len(y) for t, y, _ in P); o = np.zeros(n)
    for t, y, w in P: k = int(t * FS); o[k:k + len(y)] += w * y
    return o
WHISTLE = [(.985, 1.62), (1.630, 2.25), (7.810, 8.42), (8.435, 9.05)]; CHEW = [(14.330, 14.66), (14.665, 15.00), (15.005, 15.31), (15.320, 15.63), (15.640, 15.95), (24.155, 24.46), (24.475, 24.78), (24.785, 25.09), (25.100, 25.40)]      # of 344678
CAW = {182090: [(.523, .894), (1.253, 1.453), (1.616, 1.816), (2.039, 2.399), (2.486, 2.674), (2.778, 3.101), (3.340, 3.656), (3.871, 4.063), (4.322, 4.566), (4.845, 5.045), (5.388, 5.583)], 389609: [(.347, .619), (.830, 1.189), (1.381, 1.700), (1.904, 2.239), (2.570, 2.861), (3.293, 3.552), (4.091, 4.362)]}
JEER = [(57906, .212, .519), (57906, 4.973, 5.268), (57906, 8.014, 8.305), (57906, 10.756, 11.067), (57906, 12.683, 12.990), (57907, 1.105, 1.309), (57907, 1.644, 1.932), (57907, 2.861, 3.089), (57907, 3.269, 3.492)]
def real_cardinal(C, fam, n):
    out = []
    for i in range(n):
        r = u(.96, 1.04); P = []; t = 0.; kind = i % 4; w = WHISTLE[:2] if i % 2 else WHISTLE[2:]; c = CHEW[:5] if i % 3 else CHEW[5:]
        if kind != 2:
            for k in range(int(g.integers(2, 5 if kind == 0 else 4))): P.append((t, part(C, fam, 344678, *w[min(k, 1)], 1300, r), .7 + .15 * min(k, 2))); t += u(.60, .64) / r
        if kind != 0:
            for k in range(int(g.integers(5, 10))): P.append((t, part(C, fam, 344678, *c[min(k, len(c) - 1)], 1300, r), .55 + .09 * min(k, 5))); t += u(.315, .330) / r
        if kind == 2 and i % 8 == 2: P.append((t + .02, part(C, fam, 344678, 25.75, 26.35, 1300, r), .6))
        out.append(at(P))
    return out
def real_crow(C, fam, n): return [part(C, fam, i, a - .015, b + (.16 if i == 389609 else .05), 350, u(.97, 1.03), fo=.06) for i in CAW for a, b in CAW[i]][:n]
def real_jay(C, fam, n): return [part(C, fam, i, a - .015, b + .06, 1200, u(.96, 1.04), .8 if i == 57906 else 1.3, fo=.05) for i, a, b in JEER][:n]
def real_sparrow(C, fam, n):
    L = [(369546, .080, .420, 2200), (369546, .990, 1.400, 2200), (369546, 2.105, 2.270, 2200), (369546, 2.380, 2.640, 2200), (341899, 6.290, 6.390, 3200), (341899, 8.360, 8.460, 3200), (341899, 8.740, 8.960, 3200)]
    return [part(C, fam, *(L[k % len(L)][:3]), L[k % len(L)][3], [1, .93, 1.07][k // len(L)] * u(.985, 1.015), 1.1, 9000) for k in range(n)]
STAR = [(342161, 0, .5), (342163, .03, .28), (342160, .06, .66), (342164, .27, .48), (342164, .81, .96), (342164, 2.03, 2.26), (342164, 2.38, 2.65), (342164, 2.90, 3.08), (342163, .10, .21)]
def real_starling(C, fam, n): return [part(C, fam, *STAR[k % 9], 700, u(.96, 1.05)) for k in range(n)]
def real_starling_song(C, fam, n):      # each motif two or three times, as it sings
    out = []
    for _ in range(n):
        P = []; t = 0.
        for k in g.permutation([1, 3, 4, 5, 6, 7, 8])[:5]:
            y = part(C, fam, *STAR[k], 700, u(.92, 1.10)); w = u(.4, 1)
            for _ in range(int(g.integers(1, 4))): P.append((t, y, w * u(.8, 1))); t += len(y) / FS + u(.05, .14)
            t += u(.05, .35)
        out.append(at(P))
    return out
# The mockingbird has no free recording, but what it does is to say what others say, each phrase three to six times over: so it is given syllables of the others recorded here
OTHERS = [(344678, 1.630, 2.10, 1300), (344678, 8.435, 8.88, 1300), (344678, 15.320, 15.63, 1300), (271150, .285, .50, 1300), (427893, 1.545, 2.12, 1500), (427893, 1.180, 1.52, 1500), (342163, .03, .28, 1000), (342164, 2.90, 3.08, 1000), (342164, .27, .48, 1000), (57906, .205, .54, 1200), (434024, 19.02, 19.36, 1400), (434024, 18.35, 18.70, 1400), (434024, 10.62, 10.98, 1400), (213341, 1.33, 1.73, 1700), (369546, 2.38, 2.63, 2200)]
def real_mock(C, fam, n):
    out = []
    for k in range(n):
        i, a, b, hp = OTHERS[k % 15]; r = [1.0, 1.13, .91][k // 15 % 3] * u(.98, 1.02); P = []; t = 0.; gap = u(.02, .07); m = int(g.integers(3, 5 if b - a > .4 else 7))
        for q in range(m): y = part(C, fam, i, a, b, hp, r * u(.997, 1.003)); P.append((t, y, .75 + .08 * min(q, 3))); t += len(y) / FS + gap * u(.8, 1.2)
        out.append(at(P))
    return out
# Nor has the yellowthroat: a wren from Massachusetts whose song is built alike, three notes said over and over, a third faster and so as high as the little warbler
def real_witchity(C, fam, n):
    out = []
    for k in range(n):
        r = u(1.36, 1.52); P = []; t = 0.; L = [(427893, 1.545, 2.135), (427893, 7.395, 7.985), (427893, 12.600, 13.190)][k % 3]
        for q in range(int(g.integers(3, 6))): y = part(C, fam, *L, 1500, r, fo=.02); P.append((t, y, .6 + .13 * min(q, 3))); t += len(y) / FS * u(.985, 1.0)
        out.append(at(P))
    return out
def real_wings(C, fam, n): return [C.cut(207387, fam, .3, 2.0, hp=150, clean=.8, fo=.5), C.cut(153277, fam, .03, 1.1, hp=180, clean=.6, fo=.3), C.cut(414671, fam, .05, 1.3, hp=150, clean=.8, fo=.3), C.cut(129355, fam, .02, 1.7, hp=180, clean=.6, fo=.5), C.cut(231270, fam, 4.6, 7.0, hp=250, clean=.6, fi=.05, fo=1.2)]
REAL = {'cardinal.song': (real_cardinal, 12), 'crow.song': (real_crow, 18), 'jay.song': (real_jay, 9), 'sparrow.song': (real_sparrow, 20), 'starling.call': (real_starling, 18), 'starling.song': (real_starling_song, 6), 'mockingbird.song': (real_mock, 39), 'yellowthroat.song': (real_witchity, 6), 'pigeon.off': (real_wings, 5)}
def make(C, name, recorded=True):
    global g; h = 11
    for c in name: h = (h * 31 + ord(c)) & 0x7fffffff
    g = np.random.default_rng(h)
    if name in ('sparrows', 'starlings', 'coo'): y = sg.resample_poly(np.tile(together(name, C), 3), 32000, FS); m = len(y) // 3; y = y[m:2 * m]; return [y * 10**(-C.level(y, 32000) / 20)]
    if name in REAL and recorded: f, n = REAL[name]; return [y * 10**(-C.loud(y) / 20) for y in f(C, 'bird_' + name, n)]
    f, n = KINDS[name]; out = []
    for i in range(n): y = air(f(i)) if not name.endswith('.off') else f(i); y = sg.sosfilt(sg.butter(2, 150, 'high', fs=FS, output='sos'), y); out.append(y / np.abs(y).max())
    return [y * 10**(-C.loud(y) / 20) for y in out]
if __name__ == '__main__':      # to look at: python3 tools/cook_birds.py DIR writes one wav a kind
    import sys, os, wave
    for name, (f, n) in KINDS.items():
        g = np.random.default_rng(5); y = np.concatenate([np.pad(air(f(i)) / 1.0, (0, int(.25 * FS))) for i in range(n)]); y /= np.abs(y).max() * 1.1; w = wave.open(os.path.join(sys.argv[1], name + '.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(FS); w.writeframes((y * 32767).astype(np.int16).tobytes()); w.close(); print(name, n, round(len(y) / FS, 1), 's')
