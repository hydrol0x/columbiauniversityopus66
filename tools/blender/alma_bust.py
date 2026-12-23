"""The breast of Alma Mater in the metres of B() in alma.py (x east, y back, z up): bare neck line, the thin gown gathered under a fold that curls over at the
throat, and the two smooth bands of the mantle that run from the neck over the breasts to the book, each with its pleats on the outer side. A height sheet over (x, z)
seen from the front; its outline was read from the solved cameras of February 2021 (second 248), kid 206 and tour 240 and 256."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from alma_head import line
XC, Y0 = -.022, 1.60; LO, HI = V(-.60, 1.34, 1.50), V(.56, 1.88, 2.44); ST = .0015
ROWS = {2.42: ((0, -.06), (.1, -.08), (.2, -.11), (.3, -.13), (.45, -.15)), 2.30: ((0, .002), (.1, -.010), (.2, -.040), (.3, -.075), (.45, -.11)), 2.22: ((0, .062), (.1, .058), (.2, .030), (.3, -.020), (.45, -.09)),
        2.14: ((0, .088), (.06, .094), (.13, .108), (.2, .080), (.3, .012), (.45, -.07)), 2.075: ((0, .092), (.06, .110), (.135, .150), (.2, .112), (.29, .035), (.45, -.06)), 2.01: ((0, .084), (.06, .102), (.135, .140), (.2, .104), (.29, .030), (.45, -.06)),
        1.93: ((0, .070), (.06, .076), (.135, .088), (.2, .070), (.29, .015), (.45, -.06)), 1.80: ((0, .066), (.1, .066), (.2, .046), (.3, .004), (.45, -.06)), 1.62: ((0, .085), (.1, .082), (.2, .058), (.3, .012), (.45, -.05)), 1.48: ((0, .10), (.1, .095), (.2, .07), (.3, .02), (.45, -.04))}
IN = ((2.40, .108), (2.36, .124), (2.30, .148), (2.22, .176), (2.13, .194), (2.03, .200), (1.93, .200), (1.80, .212), (1.62, .230), (1.48, .235))          # inner and outer edge of the band, from the middle
OUT = ((2.40, .205), (2.36, .222), (2.30, .243), (2.22, .264), (2.13, .280), (2.03, .290), (1.93, .296), (1.80, .305), (1.62, .318), (1.48, .322))
# the sleeve's upper cloth lies over the shoulder like a cape: outline of its hem and the crest of the shoulder, (from the middle, height), her right and her left
CAPE = {-1: ((.215, 2.300), (.262, 2.262), (.299, 2.226), (.309, 2.186), (.309, 2.136), (.313, 2.105), (.332, 2.090), (.351, 2.097), (.396, 2.134), (.456, 2.186), (.52, 2.225), (.62, 2.27), (.62, 2.6), (.20, 2.6)),
        1: ((.232, 2.310), (.293, 2.274), (.305, 2.238), (.304, 2.188), (.315, 2.138), (.348, 2.106), (.382, 2.114), (.421, 2.149), (.456, 2.189), (.502, 2.232), (.62, 2.28), (.62, 2.6), (.22, 2.6))}
CREST = {-1: ((0, 2.40), (.10, 2.385), (.17, 2.362), (.239, 2.336), (.262, 2.352), (.288, 2.378), (.345, 2.372), (.397, 2.357), (.476, 2.324), (.56, 2.28)), 1: ((0, 2.40), (.10, 2.385), (.17, 2.366), (.225, 2.344), (.248, 2.360), (.314, 2.365), (.388, 2.349), (.471, 2.332), (.56, 2.29))}
def inside(poly, X, Z):
    """distance to a smooth closed line, positive inside"""
    a = A(poly); n = len(a); q = [];
    for i in range(n):
        p0, p1, p2, p3 = a[i - 1], a[i], a[(i + 1) % n], a[(i + 2) % n]
        for t in np.arange(0, 1, .2): q.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    q = A(q); d = np.full(X.shape, 9.); c = np.zeros(X.shape, bool)
    for u, v in zip(q, np.roll(q, -1, 0)):
        e = v - u; t = np.clip(((X - u[0]) * e[0] + (Z - u[1]) * e[1]) / max(e @ e, 1e-12), 0, 1); d = np.minimum(d, np.hypot(X - u[0] - t * e[0], Z - u[1] - t * e[1])); c ^= ((u[1] > Z) != (v[1] > Z)) & (X < u[0] + (Z - u[1]) * e[0] / (e[1] if abs(e[1]) > 1e-9 else 1e-9))
    return np.where(c, d, -d)
def fbm1(x, seed, oct=3):
    rs = np.random.RandomState(seed); o = 0
    for i in range(oct): o = o + np.sin(x * 2.1 ** i + rs.uniform(0, 6)) * np.sin(x * 1.37 * 2.1 ** i + rs.uniform(0, 6)) / 1.6 ** i
    return o
def sheet():
    x = np.arange(LO[0] - .01, HI[0] + .01, ST); z = np.arange(LO[2] - .01, HI[2] + .01, ST); xx = np.arange(0, .62, .002); R = []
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
    hid = np.clip(-p / .10, 0, 1); D = D - .011 * np.exp(-((p + .055) / .055) ** 2); face = smooth(p / .035); b = .017 + .0055 * np.exp(-((p - .05) / .035) ** 2) + .004 * np.sin(p * 3.2 + Z * 9) * smooth(p * 4) + .0016 * fbm1(Z * 7 + 9 * p, 9, 2) + .0006 * fbm1(a * 45 + Z * 6, 8, 2)
    r = np.clip((p - .80) / .62, 0, 1.6); v = (r + hem / w * .5) * 2.9 + .22 * np.sin(Z * 7 + 2 * s) + .16 * np.sin(Z * 11 + r * 4); pl = (.5 - .5 * np.cos((2 * PI) * (v + .10 * np.sin((2 * PI) * v)))) ** .8; b = np.where(p > .80, b - smooth((p - .80) / .1) * (.024 * (1 - pl) + .012 * r), b); D = np.where(p > 0, D + face * b, D)
    D = D - .16 * smooth((p - 1.55) / .5)
    # the lip of the gown that curls over at the throat: a sharp edge below, rolling back into the cloth above, with a shadow under it and two folds that fall from it
    e = 2.262 + .014 * np.exp(-((X - .004) / .036) ** 2) - .030 * np.clip((X - .035) / .042, 0, 1.3) ** 2 - .10 * np.clip(-.02 - X, 0, .06); t = Z - e; m = smooth((X + .062) / .055) * smooth((.082 - X) / .022)
    D = D + m * np.where(t > 0, .023 * smooth(t / .004 + .35) * np.exp(-(t / .024) ** 2), 0) - m * .010 * np.exp(-((t + .007) / .008) ** 2) * (t < .002)
    for ln, r0, hh in ((((-.006, 2.262), (-.018, 2.235), (-.010, 2.19), (.002, 2.12), (-.006, 2.04)), .010, .013), (((.060, 2.248), (.040, 2.215), (.022, 2.17), (.018, 2.10)), .009, .010), (((-.050, 2.262), (-.055, 2.23), (-.046, 2.19)), .006, .005), (((.095, 2.25), (.082, 2.22), (.062, 2.18)), .006, .005)):
        q = A(ln)[::-1]; c0 = line(q[:, 0 + 1], q[:, 0], np.clip(z, q[0, 1], q[-1, 1]))[None]; f = np.clip((Z - q[0, 1]) / (q[-1, 1] - q[0, 1]), 0, 1); D = D + hh * np.exp(-np.abs((X - c0) / (r0 * (.6 + .5 * f))) ** 1.6) * smooth(f * 2.2) * (Z < q[-1, 1] + .002)
    for s_ in (-1, 1):                                                 # the cape of the sleeve, three folds that run in under it at the collar
        d = inside(CAPE[s_], X * s_, Z); u = X * s_; base = .060 + .035 * smooth((u - .30) / .12) - .20 * np.clip((Z - 2.10) / .30, 0, 1.3) ** 2.2
        # folds that fan out from the collar over the shoulder and down into the sleeve: broad rolls with creased valleys, smaller ones between them, the cloth itself crumpled
        cu, cz = u - .20, 2.50 - Z; th = np.arctan2(cu, cz); rr = np.hypot(cu, cz); q = th * 8.2 + .55 * np.sin(rr * 13 + s_) + .30 * np.sin(rr * 29 + 2.3 * s_ + th * 4); roll = np.abs(np.sin(q)); fine = np.abs(np.sin(q * 2.37 + 1.1 + .7 * np.sin(rr * 21)))
        fold = (.027 * (roll ** .75 - .62) + .011 * (fine ** .8 - .6) * (.4 + .6 * roll)) * smooth((rr - .10) / .10) * (.75 + .45 * fbm1(th * 5 + rr * 9, 51 + s_, 2)) + .0045 * fbm1((u + .6 * Z) * 11, 31 + s_, 2) + .0007 * fbm1(u * 30 + 13 * Z, 7, 2)
        soft = .35 + .65 * smooth((.34 - u) / .06)                      # the hem stands off only near the band of the mantle; outwards the cloth runs on into the sleeve
        C = base + fold + .0060 * soft * np.exp(-((d - .007) / .007) ** 2); w = smooth((d + .004) / (.008 + .030 * (1 - soft))); D = np.where(d > -.004 - .02 * (1 - soft), D * (1 - w) + np.maximum(C, D + .008 * soft) * w, D - .013 * soft * np.exp(-((d + .012) / .012) ** 2) * (d < 0))
    return x, z, D.astype(np.float32)
def aside(q):
    """the breast of the older drawing goes back inside this one; the sleeves beside it stay and the shoulders rise to the height measured"""
    q = np.array(q, float); u = np.abs(q[:, 0] - XC); f = (q[:, 1] < 1.75) * smooth((q[:, 1] - 1.04) / .06); h = smooth((q[:, 2] - 1.46) / .14)
    q[:, 1] += .13 * smooth((.70 - u) / .22) * smooth((q[:, 2] - 1.74) / .16) * f; w = smooth((.40 - u) / .07) * h * f; q[:, 1] += (np.maximum(q[:, 1], 1.72) - q[:, 1]) * w
    q[:, 2] += .04 * smooth((q[:, 2] - 2.02) / .20) * smooth((u - .40) / .08) * smooth((.80 - u) / .15) * (q[:, 1] < 1.90); q[:, 2] -= np.maximum(q[:, 2] - 2.29, 0) * w; return q
def grid(h=.0032): return Grid(LO, HI, h)
def sculpt(G):
    x, z, D = sheet(); gx, gz = np.gradient(D, ST)
    def fn(P):
        i = np.clip((P[0] - x[0]) / ST, 0, len(x) - 1.001); k = np.clip((P[2] - z[0]) / ST, 0, len(z) - 1.001); a, c = i.astype(int), k.astype(int); s, t = (i - a).astype(np.float32), (k - c).astype(np.float32)
        q = lambda M: (M[a, c] * (1 - s) + M[a + 1, c] * s) * (1 - t) + (M[a, c + 1] * (1 - s) + M[a + 1, c + 1] * s) * t; d = (Y0 - q(D) - P[1]) / np.sqrt(1 + q(gx) ** 2 + q(gz) ** 2); u = P[0] - XC; top = np.where(u < 0, np.interp(-u, *zip(*CREST[-1])), np.interp(u, *zip(*CREST[1]))) + .010 + .022 * smooth((np.abs(u) - .235) / .03)
        return np.maximum(-smin(-d, -(P[2] - top) * .97, .05), (P[1] - 1.83))
    G.apply(G.lo, G.lo + G.h * (G.n - 1), 0, fn)
