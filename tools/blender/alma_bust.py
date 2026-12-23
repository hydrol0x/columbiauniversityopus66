"""The breast of Alma Mater in the metres of B() in alma.py (x east, y back, z up): bare neck line, the thin gown gathered under a fold that curls over at the
throat, and the two smooth bands of the mantle that run from the neck over the breasts to the book, each with its pleats on the outer side. A height sheet over (x, z)
seen from the front; its outline was read from the solved cameras of February 2021 (second 248), kid 206 and tour 240 and 256."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from alma_head import line
XC, Y0 = -.022, 1.60; LO, HI = V(-.47, 1.28, 1.50), V(.43, 1.86, 2.44); ST = .0015
ROWS = {2.42: ((0, -.06), (.1, -.08), (.2, -.11), (.3, -.13), (.45, -.15)), 2.30: ((0, .002), (.1, -.010), (.2, -.040), (.3, -.075), (.45, -.11)), 2.22: ((0, .062), (.1, .058), (.2, .030), (.3, -.020), (.45, -.09)),
        2.14: ((0, .088), (.06, .094), (.13, .108), (.2, .080), (.3, .012), (.45, -.07)), 2.075: ((0, .092), (.06, .110), (.135, .150), (.2, .112), (.29, .035), (.45, -.06)), 2.01: ((0, .084), (.06, .102), (.135, .140), (.2, .104), (.29, .030), (.45, -.06)),
        1.93: ((0, .070), (.06, .076), (.135, .088), (.2, .070), (.29, .015), (.45, -.06)), 1.80: ((0, .066), (.1, .066), (.2, .046), (.3, .004), (.45, -.06)), 1.62: ((0, .085), (.1, .082), (.2, .058), (.3, .012), (.45, -.05)), 1.48: ((0, .10), (.1, .095), (.2, .07), (.3, .02), (.45, -.04))}
IN = ((2.40, .108), (2.36, .124), (2.30, .148), (2.22, .176), (2.13, .194), (2.03, .200), (1.93, .200), (1.80, .212), (1.62, .230), (1.48, .235))          # inner and outer edge of the band, from the middle
OUT = ((2.40, .205), (2.36, .222), (2.30, .243), (2.22, .264), (2.13, .280), (2.03, .290), (1.93, .296), (1.80, .305), (1.62, .318), (1.48, .322))
def fbm1(x, seed, oct=3):
    rs = np.random.RandomState(seed); o = 0
    for i in range(oct): o = o + np.sin(x * 2.1 ** i + rs.uniform(0, 6)) * np.sin(x * 1.37 * 2.1 ** i + rs.uniform(0, 6)) / 1.6 ** i
    return o
def sheet():
    x = np.arange(LO[0] - .01, HI[0] + .01, ST); z = np.arange(LO[2] - .01, HI[2] + .01, ST); xx = np.arange(0, .47, .002); R = []
    for q in sorted(ROWS): a = A(ROWS[q]); R.append(line(a[:, 0], a[:, 1], xx, True))
    R = A(R); T = np.stack([line(sorted(ROWS), R[:, j], z) for j in range(len(xx))], 0); u = np.abs(x - XC); i = np.clip(u / .002, 0, len(xx) - 1.001); k = i.astype(int); D = T[k] * (1 - (i - k))[:, None] + T[k + 1] * (i - k)[:, None]       # D[x, z]
    X, Z = np.meshgrid(x - XC, z, indexing="ij"); s = np.sign(X); a = np.abs(X); e = lambda t: np.interp(z, *zip(*t[::-1]))[None]; hem = .0035 * fbm1(Z * 8 + s, 3, 2); p = (a - e(IN) - hem) / (e(OUT) - e(IN)); w = e(OUT) - e(IN)
    top = 2.262 + .026 * np.exp(-((X + .012) / .055) ** 2) + .05 * np.clip(a - .06, 0, 1) + .004 * fbm1(X * 40, 5); gown = smooth((top - Z) / .012)                                                          # the line of the gown at the throat
    # the gown: fine upright crinkles, gathered under the curl and under the breasts, stretched smooth over them
    wx = X + .007 * np.sin(Z * 10 + 3 * s) + .0035 * np.sin(Z * 23 + X * 25); fan = np.arctan2(X - .004, 2.40 - Z) * .30; q = np.where(Z > 2.0, lerp(wx, fan, .75 * smooth((Z - 2.0) / .15)), wx); loud = np.clip(.55 + .30 * fbm1(q * 31 + .8 * np.sin(Z * 7), 21) + .25 * np.sin(Z * 12 + 40 * q), .08, 1.3)
    c = (np.abs(np.sin(q * 105 + 1.5 * fbm1(q * 22, 1))) ** .8 - .62) * 1.0 + .40 * (np.abs(np.sin(q * 235 + 1.1 * fbm1(q * 35, 2) + .8 * np.sin(Z * 13))) ** .9 - .6); c = c * loud; tight = np.exp(-(((a - .135) / .062) ** 2 + ((Z - 2.095) / .070) ** 2)); belly = np.exp(-((X / .075) ** 2 + ((Z - 1.86) / .07) ** 2))
    g = .0080 * c * (1 - .88 * tight) * (1 - .55 * belly) * (1 - .55 * smooth((Z - 2.20) / .05)) + .0035
    for t in ((-.118, 2.03, 1.90, .010, .012), (-.090, 2.02, 1.94, .008, .010), (.116, 2.03, 1.86, .010, .013), (.150, 2.02, 1.88, .008, .011), (.080, 2.05, 1.95, .008, .008), (.165, 1.99, 1.70, .010, .014), (-.165, 2.0, 1.72, .009, .012), (.045, 1.93, 1.72, .008, .008), (-.050, 1.94, 1.74, .008, .007)):              # pulls that hang from the breasts
        f = np.clip((t[1] - Z) / (t[1] - t[2]), 0, 1); d = (X - t[0] - .010 * np.sin(f * 5 + t[0] * 60)) / (t[3] * (.6 + .9 * f)); g += t[4] * np.maximum(1 - d * d, 0) ** 1.2 * np.sin(PI * np.clip(f, 0, 1) ** .7) * (Z < t[1])
    D = D + gown * g
    # the bands: a smooth cloth one finger thick with a rolled hem on the inside
    hid = np.clip(-p / .10, 0, 1); D = D - .011 * np.exp(-((p + .055) / .055) ** 2); face = smooth(p / .035); b = .017 + .0055 * np.exp(-((p - .05) / .035) ** 2) + .004 * np.sin(p * 3.2 + Z * 9) * smooth(p * 4) + .0010 * fbm1(Z * 30 + 3 * p, 9) + .0007 * fbm1(a * 60 + Z * 14, 8)
    r = np.clip((p - .80) / .62, 0, 1.6); v = (r + hem / w * 1.4) * 3.2 + .16 * np.sin(Z * 8 + 2 * s) + .05 * np.sin(Z * 21 + r * 3); pl = np.abs(np.sin(PI * v)) ** .75; b = np.where(p > .80, b - smooth((p - .80) / .1) * (.024 * (1 - pl) + .012 * r), b); D = np.where(p > 0, D + face * b, D)
    D = D - .16 * smooth((p - 1.55) / .5)
    return x, z, D.astype(np.float32)
def aside(q):
    """the breast of the older drawing goes back inside this one; the sleeves beside it stay and the shoulders rise to the height measured"""
    q = np.array(q, float); u = np.abs(q[:, 0] - XC); w = smooth((.385 - u) / .09) * smooth((q[:, 2] - 1.46) / .14) * (q[:, 1] < 1.75) * smooth((q[:, 1] - 1.04) / .06); q[:, 1] += (np.maximum(q[:, 1], 1.70) - q[:, 1]) * w
    q[:, 2] += .065 * smooth((q[:, 2] - 2.02) / .20) * smooth((u - .20) / .08) * smooth((.75 - u) / .15) * (q[:, 1] < 1.90); q[:, 2] -= np.maximum(q[:, 2] - 2.31, 0) * w; return q
def grid(h=.0032): return Grid(LO, HI, h)
def sculpt(G):
    x, z, D = sheet(); gx, gz = np.gradient(D, ST)
    def fn(P):
        i = np.clip((P[0] - x[0]) / ST, 0, len(x) - 1.001); k = np.clip((P[2] - z[0]) / ST, 0, len(z) - 1.001); a, c = i.astype(int), k.astype(int); s, t = (i - a).astype(np.float32), (k - c).astype(np.float32)
        q = lambda M: (M[a, c] * (1 - s) + M[a + 1, c] * s) * (1 - t) + (M[a, c + 1] * (1 - s) + M[a + 1, c + 1] * s) * t; d = (Y0 - q(D) - P[1]) / np.sqrt(1 + q(gx) ** 2 + q(gz) ** 2); u = np.abs(P[0] - XC); top = 2.392 - .10 * u + .018 * np.exp(-((u - .15) / .05) ** 2)
        return np.maximum(-smin(-d, -(P[2] - top) * .97, .05), (P[1] - 1.83))
    G.apply(G.lo, G.lo + G.h * (G.n - 1), 0, fn)
    c = lambda a, f, h: V(XC + a, Y0 - f, h)                             # the edge of the gown curls over at the throat
    G.tube([c(-.090, .046, 2.262), c(-.045, .062, 2.274), c(-.008, .072, 2.288), c(.030, .074, 2.286), c(.058, .064, 2.268), c(.070, .052, 2.245)], [.002, .0095, .0150, .0160, .0115, .003], .022, flat=((0, .5, -.86), 1.6), sp=5)
    G.ell(c(.030, .080, 2.258), (.034, .032, .0105), .010, R=rot((0, 1, 0), 14), cut=True)
    G.tube([c(-.012, .070, 2.268), c(-.024, .068, 2.232), c(-.016, .074, 2.18), c(-.004, .080, 2.10), c(-.012, .078, 2.04)], [.010, .011, .009, .007, .002], .026, sp=5); G.tube([c(.056, .060, 2.250), c(.042, .066, 2.215), c(.020, .076, 2.17), c(.016, .078, 2.12)], [.004, .009, .008, .002], .026, sp=5)
