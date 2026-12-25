"""What people of the crowd carry: telephone, paper cup, umbrella, headphones. Each is modelled round the hand as the clip that holds it leaves it (hold() in crowd_clips.py) and turned back into the hand at rest, bound to that one bone.
things(d) -> [(name, kind, lods)] for a body of pose.bound; picture(stem) paints the one sheet they share."""
import numpy as np
from PIL import Image
import pack; from skeleton import *
SW = dict(cloth=0, metal=1, black=2, glass=3, white=4, sleeve=5, steel=6, foam=7)      # squares of the sheet, 4 x 2
def uv(m, n): return np.tile([(SW[m] % 4 + .5) / 4, (SW[m] // 4 + .5) / 2], (n, 1))
def basis(f, p): f = np.array(f, float) / np.linalg.norm(f); p = np.array(p, float); p = p - f * (p @ f); p /= np.linalg.norm(p); return np.stack([f, p, np.cross(f, p)], 1)
class Mesh:
    def __init__(s): s.v, s.u, s.t, s.n = [], [], [], 0
    def add(s, v, t, m): v = np.asarray(v, float); s.v.append(v); s.u.append(uv(m, len(v))); s.t.append(np.asarray(t) + s.n); s.n += len(v); return s
    def lathe(s, c, ax, prof, m, n, squash=1):      # rings (radius, height) round the axis
        ax = np.array(ax, float) / np.linalg.norm(ax); e = np.cross(ax, [1, 0, 0] if abs(ax[0]) < .8 else [0, 1, 0]); e /= np.linalg.norm(e); g = np.cross(ax, e); a = np.arange(n) * 2 * np.pi / n
        v = np.concatenate([np.array(c) + ax * h + r * (np.cos(a)[:, None] * e + np.sin(a)[:, None] * g * squash) for r, h in prof]); t = [q for k in range(len(prof) - 1) for i in range(n) for q in ((k * n + i, k * n + (i + 1) % n, k * n + n + (i + 1) % n), (k * n + i, k * n + n + (i + 1) % n, k * n + n + i))]; return s.add(v, t, m)
    def slab(s, c, X, Y, Z, size, m, r=.0, n=3):      # a plate with round corners, Z through it
        a, b, h = np.array(size) / 2; q = [(np.sign(x) * (a - r) + r * np.cos(t), np.sign(y) * (b - r) + r * np.sin(t)) for x, y, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (t0 + np.linspace(0, 1, n)) * np.pi / 2]; k = len(q); P = lambda z, f=1: [np.array(c) + X * x * f + Y * y * f + Z * z for x, y in q]
        fan = lambda o, d: [(o, o + i, o + i + 1)[::d] for i in range(1, k - 1)]; s.add(P(h), fan(0, 1), m[0]); s.add(P(-h), fan(0, -1), m[1]); return s.add(P(h) + P(-h), [w for i in range(k) for w in ((i, k + i, k + (i + 1) % k), (i, k + (i + 1) % k, (i + 1) % k))], m[2])
    def out(s): return np.concatenate(s.v), np.concatenate(s.u), np.concatenate(s.t)
def tube(m, a, b, ra, rb, c, n):      # from a to b
    a, b = np.array(a, float), np.array(b, float); return m.lathe(a, b - a, [(ra, 0), (rb, np.linalg.norm(b - a))], c, n)
def ring(m, c, R, r, sq, n, k, wide=1.):      # a hoop round the axis y
    t = np.arange(n) * 2 * np.pi / n; q = np.arange(k) * 2 * np.pi / k; v = [[c[0] + (R + r * np.cos(b)) * np.sin(a), c[1] + r * wide * np.sin(b), c[2] + (R + r * np.cos(b)) * np.cos(a)] for a in t for b in q]
    return m.add(v, [w for i in range(n) for j in range(k) for w in ((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k), (i * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))], sq)
BIKE = dict(y=-.50, front=(.60, .335), rear=(-.42, .335))      # pushed along at the right, its left grip where arm_bike in crowd_clips.py has the hand; the axles also stand in personBike() of src/person.cpp
def bicycle(give):
    y = BIKE['y']; A, B = [np.array([BIKE[k][0], y, BIKE[k][1]]) for k in ('front', 'rear')]; P = lambda x, z, o=0.: np.array([x, y + o, z]); C, S_, H1, H2 = P(.04, .275), P(-.106, .753), P(.475, .62), P(.435, .775); frame, rest, wheels = [], [], ([], [])
    for n, nw, ns, r_ in ((10, 40, 20, 5), (5, 20, 9, 3), (3, 15, 0, 3)):
        f = Mesh(); L = lambda a, b, ra, rb=None: tube(f, a, b, ra, rb or ra, 'cloth', n); L(C, H1, .017); L(S_, H2, .014); L(C, S_, .015); L(P(.47, .60), P(.43, .79), .019)
        for o in (.05, -.05): L(C + [-.02, o * .7, 0], B + [0, o, 0], .010, .008); L(S_ + [0, o * .3, -.02], B + [0, o, 0], .008, .007); L(H1 + [.002, o * .75, -.01], A + [0, o, 0], .013, .008)
        frame.append(f); m = Mesh(); tube(m, S_, P(-.150, .905), .0125, .0125, 'metal', n); m.lathe(P(-.165, .905), (0, 0, 1), [(0, -.02), (.06, -.012), (.075, .010), (.055, .026), (0, .030)], 'foam', max(n, 5), 1); v = m.v[-1]; v[:, 0] = -.165 + (v[:, 0] + .165) * 1.75; v[:, 1] = y + (v[:, 1] - y) * np.where(v[:, 0] > -.15, np.clip(1 - (v[:, 0] + .15) / .16, .28, 1), 1)      # saddle, narrow ahead
        tube(m, P(.43, .79), P(.418, .93), .014, .014, 'black', n); tube(m, P(.418, .93), P(.440, .965), .014, .016, 'black', n)
        for o in (1, -1): tube(m, P(.440, .965), P(.425, .967, o * .17), .0125, .0115, 'metal', n); tube(m, P(.425, .967, o * .17), P(.390, .967, o * .30), .016, .016, 'black', n)
        for o, k in ((.075, 1), (-.075, -1)):
            tube(m, C + [0, o, 0], C + [.12 * k, o * 1.15, -.12 * k], .010, .008, 'metal', n); q = C + [.12 * k, o * 1.15 + np.sign(o) * .055, -.12 * k]; m.slab(q, np.array([1., 0, 0]), np.array([0, 1., 0]), np.array([0, 0, 1.]), (.085, .085, .020), ('black', 'black', 'black'), .008, 2)
        if n > 3: ring(m, C + [0, -.052, 0], .085, .008, 'metal', nw // 2, 3, .4); [tube(m, C + [0, -.052, z], B + [0, -.052, z * .45], .005, .005, 'metal', 3) for z in (.082, -.082)]; [ring(m, B + [0, -.045, 0], .036, .006, 'metal', 9, 3, 1.6)]
        rest.append(m)
        for w, c in zip(wheels, (A, B)):
            m = Mesh(); ring(m, c, .317, .018, 'black', nw, r_); ring(m, c, .294, .009, 'steel', nw, 3, 1.3); tube(m, c + [0, -.045, 0], c + [0, .045, 0], .016, .016, 'metal', max(n // 2, 3))
            for i in range(ns): a = i * 2 * np.pi / ns; e = np.array([np.sin(a), 0, np.cos(a)]); g = np.array([np.cos(a), 0, -np.sin(a)]) * .0011; o = np.array([0, .032 * (-1) ** i, 0]); m.add([c + o + e * .015 - g, c + o + e * .015 + g, c + e * .292 + g, c + e * .292 - g], [(0, 1, 2), (0, 2, 3)], 'steel')
            w.append(m)
    same = lambda v: v; give('bikeframe', frame, same, 'bag'); give('bikerest', rest, same, 'bag'); give('bikefront', wheels[0], same, 'coat_f'); give('bikerear', wheels[1], same, 'coat_b')
def suitcase(give):      # drawn along behind at the right, on two wheels; its handle where arm_case in crowd_clips.py has the hand
    G = np.array([-.17, -.30, .800]); F = np.array([-.56, -.30, .045]); up = (G - F) / np.linalg.norm(G - F); back = np.array([-up[2], 0, up[0]]); side = np.array([0, 1., 0]); L = np.linalg.norm(G - F); shell, rest = [], []      # up: along the handle; back: away from the one who pulls
    for n in (4, 3, 2):
        m = Mesh(); c = F + up * .30 + back * -.02; m.slab(c, side, up, np.cross(side, up), (.37, .50, .235), ('cloth', 'cloth', 'cloth'), .05, n)
        if n > 2: [m.slab(c + side * o + np.cross(side, up) * k * .118, side, up, np.cross(side, up), (.022, .43, .010), ('cloth', 'cloth', 'cloth'), .008, 2) for o in (-.12, -.04, .04, .12) for k in (1, -1)]
        shell.append(m); r = Mesh(); q = 6 if n > 3 else 4 if n > 2 else 3
        for o in (.085, -.085): tube(r, F + up * .52 + side * o, G + side * o * .75, .008, .008, 'metal', q); [r.lathe(F + side * (o * 1.9 + k * .014) , side, [(0, -.011), (.040, -.011), (.040, .011), (0, .011)], 'black', q * 3, 1) for k in (0,)]
        tube(r, G + side * .072, G - side * .072, .014, .014, 'black', q); rest.append(r)
    same = lambda v: v; give('caseshell', shell, same, 'bag'); give('caserest', rest, same, 'bag')
def towel(give):      # under somebody who sits or lies on the grass, the origin beneath their hips
    ls = []
    for a, b in ((22, 10), (8, 4), (2, 1)):
        x, y = np.meshgrid(np.linspace(-.98, .98, a + 1), np.linspace(-.44, .44, b + 1), indexing='ij'); e = np.minimum(1 - np.abs(x) / .98, (1 - np.abs(y) / .44) * .45); z = .012 + .030 * np.clip(e / .05, 0, 1) + (.006 * np.sin(x * 9 + y * 5) + .005 * np.sin(y * 17 - x * 4)) * np.clip(e / .1, 0, 1); x = x + .02 * np.sin(y * 6); y = y + .025 * np.sin(x * 4 + 1)
        m = Mesh(); i = np.arange((a + 1) * (b + 1)).reshape(a + 1, b + 1); m.add(np.stack([x, y, z], -1).reshape(-1, 3), np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]), 'cloth'); ls.append(m)
    give('towel', ls, lambda v: v, 'bag')
def things(d):
    J = d['joints']; h = ID['hand_r']; f0 = J[ID['finger_01_r']] - J[h]; r = []; B0 = basis(f0, [0, 1, 0])
    def give(name, ms, back, bone):
        ls = []
        for m in ms: v, u, t = m.out(); w = np.zeros((len(v), len(BONES)), np.float32); w[:, ID[bone]] = 1; ls.append(pack.Lod(back(v), u, t, w))
        r.append((name, 'shell', ls))
    def held(f, palm, wrist): R = basis(f, palm) @ B0.T; return lambda v: J[h] + (v - np.array(wrist)) @ R
    f, p, W = np.array([.62, .50, .52]), np.array([-.62, .05, .78]), np.array([.27, -.07, 1.17]); B = basis(f, p); a = np.radians(24); X = B[:, 0] * np.cos(a) + B[:, 2] * np.sin(a); Z = B[:, 1]; Y = np.cross(Z, X)
    give('phone', [Mesh().slab(W + B[:, 0] * .108 + Z * .030, X, Y, Z, (.148, .072, .008), ('glass', 'black', 'metal'), .010, n) for n in (4, 2, 2)], held(f, p, W), 'hand_r')
    f, p, W = np.array([.92, .30, .16]), np.array([-.2, 1, 0]), np.array([.25, -.19, 1.10]); B = basis(f, p); C = W + B[:, 0] * .085 + B[:, 1] * .052 + np.array([0, 0, -.045])
    give('cup', [Mesh().lathe(C, (0, 0, 1), [(0, 0), (.029, 0), (.0320, .030)], 'white', n).lathe(C, (0, 0, 1), [(.0330, .030), (.0372, .080)], 'sleeve', n).lathe(C, (0, 0, 1), [(.0362, .080), (.0395, .110)], 'white', n).lathe(C, (0, 0, 1), [(.0415, .109), (.0415, .114), (.0385, .124), (.033, .1235), (0, .121)], 'white', n) for n in (18, 10, 6)], held(f, p, W), 'hand_r')
    f, p, W = np.array([.80, .55, .10]), np.array([-.45, .85, 0]), np.array([.20, -.15, 1.16]); B = basis(f, p); C = W + B[:, 0] * .082 + B[:, 1] * .034; ax = np.array([-.10, .04, 1.]); ax /= np.linalg.norm(ax); ms = []
    for n, k in ((8, 6), (8, 3), (8, 2)):      # eight ribs; the cloth hangs in a little between them, and at the rim
        m = Mesh().lathe(C, ax, [(0, -.075), (.013, -.070), (.0145, -.02), (.013, .055), (.006, .062)], 'black', 10 if k > 3 else 6).lathe(C, ax, [(.0055, .06), (.0050, .80), (.0030, .86), (0, .862)], 'steel', 6 if k > 3 else 3); e = np.cross(ax, [0, 1, 0]); e /= np.linalg.norm(e); g = np.cross(ax, e); s_ = 4 if k > 3 else 2; v = [C + ax * .815]; na = n * s_
        for i in range(1, k + 1):
            t = i / k
            for j in range(na): u = (j % s_) / s_; dip = 4 * u * (1 - u); R_ = .52 * t * (np.cos(np.pi / n) / np.cos((u - .5) * 2 * np.pi / n) if s_ > 2 else 1) * (1 - .035 * dip * t); A_ = j * 2 * np.pi / na; v.append(C + ax * (.815 - .20 * t ** 1.9 - .012 * dip * t) + R_ * (np.cos(A_) * e + np.sin(A_) * g))
        t = [(0, 1 + j, 1 + (j + 1) % na) for j in range(na)] + [w for i in range(k - 1) for j in range(na) for w in ((1 + i * na + j, 1 + i * na + na + j, 1 + i * na + na + (j + 1) % na), (1 + i * na + j, 1 + i * na + na + (j + 1) % na, 1 + i * na + (j + 1) % na))]; m.add(v, t, 'cloth')
        if k > 3:
            for j in range(n): A_ = j * 2 * np.pi / n; q = np.cos(A_) * e + np.sin(A_) * g; a0, b0 = C + ax * .52, C + ax * .725 + q * .27; m.lathe(a0, b0 - a0, [(.0018, 0), (.0018, np.linalg.norm(b0 - a0))], 'steel', 3)
        ms.append(m)
    give('umbrella', ms, held(f, p, W), 'hand_r')
    V = d['vp']; hw = d['W'][:, ID['head']] > .5; ez = d['eye'][:, 2].mean() if np.ndim(d['eye']) == 2 else J[ID['eye_l']][2]; q = V[hw & (np.abs(V[:, 2] - ez + .015) < .02)]; side = q[q[:, 1] > np.quantile(q[:, 1], .97)]; ear = np.array([side[:, 0].mean(), side[:, 1].max(), ez - .018]); top = V[hw][:, 2].max() + .010 - ear[2]; ms = []
    for n, k in ((14, 16), (8, 8), (6, 5)):
        m = Mesh(); a = np.linspace(-.02, np.pi + .02, k); y0 = ear[1] + .004; P = np.stack([np.full(k, ear[0]), y0 * np.cos(a), ear[2] + top * np.clip(np.sin(a), 0, 1) ** .8], 1); w = np.array([.0125, 0, 0]); T = np.gradient(P, axis=0); O = np.cross(T, w); O /= np.linalg.norm(O, axis=1)[:, None]; O *= np.sign((O * (P - [ear[0], 0, ear[2]])).sum(1) + 1e-9)[:, None]
        v = np.concatenate([P + w + O * .003, P + w * .9 - O * .004, P - w * .9 - O * .004, P - w + O * .003]); m.add(v, [z for r_ in range(4) for i in range(k - 1) for z in ((r_ * k + i, r_ * k + i + 1, (r_ + 1) % 4 * k + i + 1), (r_ * k + i, (r_ + 1) % 4 * k + i + 1, (r_ + 1) % 4 * k + i))], 'black')
        for s_ in (1, -1): c = np.array([ear[0], s_ * (ear[1] - .026), ear[2]]); m.lathe(c, (0, s_, 0), [(.034, 0), (.038, .008), (.036, .017)], 'foam', n, 1).lathe(c, (0, s_, 0), [(.036, .017), (.036, .026), (.030, .034), (0, .036)], 'black', n, 1)
        ms.append(m)
    give('muffs', ms, lambda v: v, 'head'); bicycle(give); suitcase(give); towel(give); return r
def glasses(d):
    """a plain frame of thin acetate: two rounded rims before the eyes, a bridge, temples to the ears. Nothing in it: what glass mirrors is less than a frame hides"""
    J = d['joints']; e, h = J[ID['eye_l']], J[ID['head']]; V = d['vp']; m = (np.abs(V[:, 1]) < .012) & (np.abs(V[:, 2] - e[2] + .004) < .008) & (d['W'][:, ID['head']] > .5); nose = V[m, 0].max(); x0 = max(e[0] + .0235, nose + .0015) if nose < e[0] + .03 else e[0] + .026; out = []
    for n, k in ((20, 5), (12, 4), (8, 3)):
        g = Mesh()
        for s in (1, -1):
            c = np.array([x0, s * abs(e[1]) * 1.03, e[2] - .003]); a = np.arange(n) * 2 * np.pi / n; q = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75 * .0245; z = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75 * .0195; line = np.stack([-np.abs(s * q + c[1]) ** 2 * 1.4 + .0013, q, z], 1) + c; b = np.arange(k) * 2 * np.pi / k; o = np.stack([0 * a, np.cos(a), np.sin(a)], 1); v = line[:, None] + (.0014 * np.cos(b))[None, :, None] * o[:, None] + (.0018 * np.sin(b))[None, :, None] * np.array([1., 0, 0]); g.add(v.reshape(-1, 3), [w for i in range(n) for j in range(k) for w in ((i * k + j, (i + 1) % n * k + j, (i + 1) % n * k + (j + 1) % k), (i * k + j, (i + 1) % n * k + (j + 1) % k, i * k + (j + 1) % k))], 'black')
            side = np.array([x0 - .0085, s * (abs(e[1]) * 1.03 + .0245), e[2] + .006]); w = V[(np.abs(V[:, 0] - (e[0] - .06)) < .02) & (np.abs(V[:, 2] - e[2] - .004) < .012) & (V[:, 1] * s > .03) & (d['W'][:, ID['head']] > .5)][:, 1]; ear = np.array([e[0] - .078, s * (np.abs(w).max() + .001), e[2] + .004]); tube(g, side, ear, .0017, .0014, 'black', k); tube(g, ear, ear + [-.018, -s * .002, -.020], .0014, .0012, 'black', k)
        y = abs(e[1]) * 1.03 - .0245; tube(g, (x0 + .001, y, e[2] + .002), (x0 + .001, -y, e[2] + .002), .0016, .0016, 'black', k); v, u, t = g.out(); w = np.zeros((len(v), len(BONES)), np.float32); w[:, ID['head']] = 1; out.append(pack.Lod(v, u, t, w))
    return out
def picture(stem):
    C = dict(cloth=(.80, .80, .80, .75), metal=(.32, .32, .34, .35), black=(.030, .030, .033, .55), glass=(.012, .013, .016, .10), white=(.78, .77, .74, .55), sleeve=(.36, .24, .14, .80), steel=(.42, .42, .43, .30), foam=(.022, .021, .021, .85)); c = np.zeros((128, 256, 3)); n = np.full((128, 256, 3), .5)
    for m, k in SW.items(): s = np.s_[k // 4 * 64:k // 4 * 64 + 64, k % 4 * 64:k % 4 * 64 + 64]; c[s] = np.array(C[m][:3]) ** (1 / 2.2); n[s][..., 2] = C[m][3]
    im = lambda a: Image.fromarray(np.uint8(a * 255 + .5)).resize((512, 256), 0); q = np.dstack([np.array(im(c)), np.full((256, 512), 255, np.uint8)]); sq = lambda i: i.resize((1024, 1024), 0); a = sq(Image.fromarray(q)); a.convert('RGB').save(stem + '_c.jpg', quality=95, subsampling=0); a.split()[3].save(stem + '_h.jpg'); sq(im(n)).save(stem + '_n.jpg', quality=95, subsampling=0)
