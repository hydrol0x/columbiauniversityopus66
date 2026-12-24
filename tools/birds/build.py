"""Puts a bird together: its mesh for every distance."""
import zlib, numpy as np
from shape import *
from species import S
def body(b, M, lod):
    nr, nf = [(76, 25), (34, 13), (17, 7), (9, 4)][lod]; n = len(b.K) - 1; t = b.t_of(np.linspace(0, 1, nr) ** .92); f = np.linspace(0, np.pi, nf); T, F = np.meshgrid(t, f, indexing="ij"); P = b.skin(T, F); uv = cell(BODY, np.repeat(b.u_of(t)[:, None], nf, 1), np.repeat(f[None] / np.pi, nr, 0), .5)
    N = normals(P); N[:, 0, 1] = N[:, -1, 1] = 0; N = unit(N); 
    if (N[nr // 2, nf // 2] @ [0, 1, 0]) < 0: N = -N
    bn = [(k, np.repeat(w, nf)) for k, w in b.spine(t)]; put(M, b, P, uv, bn, KIND["body"], flip=False, N=N); e = b.skin(np.array([n]), np.linspace(0, np.pi, 7))      # closed behind
    c = e.mean(0) * [1, 0, 1]
    for S_ in (1, -1): M.add(np.vstack([c, mirrored(e, S_)]), np.tile([-1., 0, 0], (8, 1)), np.tile(cell(BODY, .99, .5), (8, 1)), [("body", 1)], 0, [(0, i + 1, i + 2)[::S_] for i in range(6)])
def bill(b, M, lod):
    q = b.q["bill"]; ns, nf = [(15, 9), (8, 5), (4, 3), (3, 3)][lod]; k = np.linspace(0, 1, len(q["w"])); s = np.linspace(0, 1, ns) ** .8; top, cut, low, w = b.mm(spline(k, q["top"], s)), b.mm(spline(k, q["cut"], s)), b.mm(spline(k, q["low"], s)), np.maximum(spline(k, q["w"], s), .05); f = np.linspace(0, np.pi / 2, nf)
    for A, C, W, v0, v1, bone in ((top, cut, w, 0, .5, "head"), (low, cut, w * .93, 1, .5, "jaw")):
        c = np.cos(f)[None] ** .85; y = W[:, None] * np.sin(f)[None] ** .8; xz = C[:, None] + (A - C)[:, None] * c[..., None]; P = np.stack([xz[..., 0], y, xz[..., 1]], -1); uv = cell("BILL", np.repeat(s[:, None], nf, 1), np.repeat((v0 + (v1 - v0) * np.linspace(0, 1, nf))[None], ns, 0)); N = normals(P); N[:, 0, 1] = 0; N = unit(N); mid = N[ns // 2, nf // 2]; 
        if mid[1] < 0: N = -N
        put(M, b, P, uv, [(bone, 1)], KIND["bare"], flip=(bone == "jaw"), N=N)
def eye(b, M, lod):
    q = b.q; c = b.mm(q["eye"]); r = q["eye_r"]; t, f = np.meshgrid(np.linspace(0, len(b.K) - 1, 400), np.linspace(.05, np.pi - .05, 200), indexing="ij"); P = b.skin(t, f); k = np.argmin((P[..., 0] - c[0]) ** 2 + (P[..., 2] - c[1]) ** 2); y = P[..., 1].flat[k]; i, j = np.unravel_index(k, t.shape); o = np.cross(b.skin(t[i, j] + .05, f[i, j]) - b.skin(t[i, j] - .05, f[i, j]), b.skin(t[i, j], f[i, j] + .02) - b.skin(t[i, j], f[i, j] - .02)); o = unit(o * np.sign(o[1])); b.eye = (np.array([c[0], y, c[1]]), o)
    if lod > 2: return
    nr, na = [(7, 18), (4, 10), (2, 6)][lod]; u = unit(np.cross(o, [0, 0, 1])); v = np.cross(o, u); flat = .62; C = np.array([c[0], y, c[1]]) - o * r * (flat * .62); a = np.arange(na) / na * 2 * np.pi; ph = np.linspace(.02, 1.45, nr); ring = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
    P = C + (np.sin(ph)[:, None, None] * ring * r + np.cos(ph)[:, None, None] * o * r * flat); N = unit(np.sin(ph)[:, None, None] * ring / r + np.cos(ph)[:, None, None] * o / (r * flat)); uv = cell("EYE", .5 + .5 * np.outer(np.sin(ph), np.cos(a)), .5 + .5 * np.outer(np.sin(ph), np.sin(a))); fl = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]) @ o < 0; put(M, b, P, uv, [("head", 1)], KIND["eye"], flip=not fl, N=N, wrap=True)
    if lod: return
    g = np.linspace(0, np.pi, 5); R = r * (.80 + (q["lid"] - .80) * np.linspace(0, 1, 5)); P = C + ring[None] * R[:, None, None] + o * (r * (.30 + .16 * np.sin(g) - .10 * np.linspace(0, 1, 5) * (q["lid"] - .8)))[:, None, None]; uv = cell("LID", np.repeat(np.linspace(0, 1, 5)[:, None], na, 1), np.repeat(a[None] / (2 * np.pi), 5, 0)); N = normals(P, wrap=True); N = np.where((N @ o)[..., None] < 0, -N, N); fl = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]) @ o < 0; put(M, b, P, uv, [("head", 1)], KIND["bare"], flip=not fl, N=N, wrap=True)
def tube(M, b, C, R, uv_of, bones, kind, nf, flat=1.):      # round a line of points in the plane y = const of the left side
    C = np.asarray(C, float); d = unit(np.gradient(C, axis=0)); s = np.cross([0, 1., 0], d); bad = np.linalg.norm(s, axis=1) < .2; s[bad] = [1, 0, 0]; s = unit(s); q = np.cross(d, s); a = np.arange(nf) / nf * 2 * np.pi; R = np.asarray(R, float); P = C[:, None] + (np.cos(a)[None, :, None] * s[:, None] + np.sin(a)[None, :, None] * q[:, None] * flat) * R[:, None, None]
    N = normals(P, wrap=True); k = len(C) // 2; ref = P[k, 0] - C[k]; fl = np.cross(P[min(k + 1, len(C) - 1), 0] - P[k, 0], P[k, 1] - P[k, 0]) @ ref < 0; N = N if N[k, 0] @ ref > 0 else -N; s1 = np.linspace(0, 1, len(C)); put(M, b, P, uv_of(np.repeat(s1[:, None], nf, 1), np.repeat(a[None] / (2 * np.pi), len(C), 0)), [(k_, np.repeat(w, nf) if np.ndim(w) else w) for k_, w in bones(s1)], kind, flip=not fl, N=N, wrap=True)
def leg(b, M, lod):
    q = b.q; y = q["leg_y"]; v = lambda p, dy=0.: np.array([p[0], y + dy, p[1]]); K, A, F = (v(b.mm(p)) for p in q["leg"]); r0, r1 = q["leg_r"]; tr = q["tarsus"]; nf = [12, 7, 4, 3][lod]; n = [12, 6, 3, 2][lod]
    s = np.linspace(0, 1, n); C = K + (A - K) * s[:, None] + np.array([-.06, 0, 0]) * (np.sin(s * np.pi) * np.linalg.norm(A - K))[:, None]; R = r0 + (r1 - r0) * smooth(0, 1.0, s * 1.02) ** .8; R[-1] *= .72 if lod < 2 else 1; hu = q.get("leg_uv", (.70, .74)); tube(M, b, C, R, lambda a, f: cell(BODY, hu[0] + a * .10, hu[1] - .13 * np.cos(f * 2 * np.pi)), lambda s: [("thighL", smooth(0, .45, s)), ("body", 1 - smooth(0, .45, s))], KIND["body"], nf, .8)
    if lod > 2: tube(M, b, [A, F], [tr, tr], lambda a, f: cell("LEG", a * .45, f), lambda s: [("shankL", 1)], KIND["bare"], 3); return
    m, st = [(10, 9), (5, 6), (2, 3)][lod]; s = np.linspace(-.10, 1, m); R = tr * (1 + .38 * np.exp(-((s - .03) / .09) ** 2) + .32 * smooth(.82, 1, s)); tube(M, b, A + (F - A) * s[:, None], R, lambda a, f: cell("LEG", a * .45, f), lambda s: [("shankL", 1)], KIND["bare"], st, .86)
    mid, side, hind, claw, r = q["toes"]; base = F.copy(); base[2] = max(F[2], tr * 1.05)
    for L, an, ro in ((mid, -3, 1.), (side, 34, .92), (side * .93, -36, .92), (hind, 180, .95)):      # the claws' ends touch the ground
        a = np.radians(an); d = np.array([np.cos(a), np.sin(a), 0]); N_ = [13, 6, 3][lod]; s = np.linspace(0, 1, N_); T = L + claw; x = s * T; k = L / T; z = np.where(s < k, r * (.92 + .5 * np.sin(np.clip(s / k, 0, 1) * np.pi) ** 2 * .55) + (base[2] - r * .92) * (1 - smooth(0, .3, s)), 0); u = np.clip((s - k) / (1 - k), 0, 1); z = np.where(s >= k, r * .92 + claw * (.20 * np.sin(u * np.pi)) - r * .80 * u ** 1.5, z)
        knob = 1 + .16 * np.cos(s / k * 2 * np.pi * 3) * (s < k); R = np.where(s < k, r * ro * (1.12 - .30 * s / k) * knob, r * ro * .58 * (1 - u) ** .7 + .04); C = base * [1, 1, 0] + d * x[:, None] + np.array([0, 0, 1.]) * z[:, None]; tube(M, b, C, R, lambda a_, f: cell("LEG", np.where(a_ < k, .47 + a_ / k * .44, .93 + (a_ - k) / (1 - k) * .06), f), lambda s: [("toesL", smooth(.25, .5, s)), ("footL", 1 - smooth(.25, .5, s))], KIND["bare"], st)
def tail(b, M, lod):
    q = b.q; A, E = b.mm(q["tail"][0]), b.mm(q["tail"][1]); d = unit(E - A); L0 = np.linalg.norm(E - A); up = np.array([-d[1], d[0]]); up = up if up[1] > 0 else -up; w = q["tail_w"]; names = ["R1", "R1", "R3", "R3", "R6", "R6"]; n = q["tail_n"]
    if lod >= 2:      # one leaf
        for S_ in (1, -1):
            hw = w * (1 + .5 * (lod < 3)); P = np.array([[A[0], 0, A[1]], [A[0], S_ * w * .7, A[1]], [E[0], 0, E[1]], [E[0], S_ * hw, E[1] - 1]]); nn = np.array([up[0], 0, up[1]]); M.add(P, np.tile(nn, (4, 1)), cell("R3", np.array([.02, .02, .97, .97]), np.array([.5, .2, .5, .2])), [("tail" + "LR"[S_ < 0], 1)], KIND["feather"], np.array([(0, 1, 2), (1, 3, 2)]) if S_ < 0 else np.array([(0, 2, 1), (1, 2, 3)]))
        return
    for k in range(n)[::1]:
        L = L0 + q["tail_shape"][k]; a = np.radians(q["tail_spread"] * k); y0 = .8 + k * w * .05; nl, nw = [(9, 5), (4, 3)][lod]
        def place(s, k=k, L=L, a=a, y0=y0): x = s * L; y = y0 + x * np.sin(a) + w * .35 * (k + .5) / n; c = A[None] + d * x[:, None] + up * (-(k * .28 + .1) - q["tail_sag"] * (y / w / 1.6) ** 2 + q["tail_sag"] * .4)[:, None]; tilt = -.16 * k / n - .05; N = np.array([up[0], 0, up[1]]) * np.cos(tilt) - np.array([0, 1, 0]) * np.sin(tilt); return np.stack([c[:, 0], y, c[:, 1]], 1), np.tile(N, (len(s), 1))
        wl = .5 + .5 * (k + .5) / n; feather(M, place, lambda s: [("tailL", wl), ("tailR", 1 - wl)], names[k], nl, nw, lambda s: w * .62 * quill("flight")(s), lambda s: 0 * s, .06, ao=(.6, 1.))
    if lod: return
    for sgn, name, L, nk in ((1, "UT", .56, 3), (-1, "UV", .50, 3)):      # coverts above and below its root
        for k in range(nk):
            def place(s, k=k): x = (s * .9 - .35) * L0 * L * (1 - .08 * k); y = w * .28 * k + 1e-3; lift = sgn * (1.2 + .9 * w / 15 + (1 - s) * w * .28 - .3 * k); c = A[None] + d * x[:, None] + up * lift[:, None]; N = sgn * np.array([up[0], sgn * .22 * (k + .4), up[1]]); return np.stack([c[:, 0], np.full(len(s), y), c[:, 1]], 1), np.tile(unit(N), (len(s), 1))
            feather(M, place, lambda s: [("body", 1 - .7 * s), ("tailL", .35 * s), ("tailR", .35 * s)], name, 5, 3, lambda s: w * .42 * quill("covert")(s), lambda s: 0 * s, .15)
def folded(b, M, lod):
    w = Folded(b); b.fold = w
    if lod >= 2:      # the leaf with everything painted on it
        na, nv = [(7, 4), (4, 3)][lod - 2]; a, v = np.linspace(0, 1, na), np.linspace(-1, 1, nv); A, V = np.meshgrid(a, v, indexing="ij"); P = w.at(A, V) + w.normal(A, V) * (.05 * b.q["wing"][3][3]); N = w.normal(A, V); fl = np.cross(P[1, 0] - P[0, 0], P[0, 1] - P[0, 0]) @ N[0, 0] < 0; put(M, b, P, cell("OVER", np.repeat(a[:, None], na and nv, 1), np.repeat((.5 + .5 * v)[None], na, 0)), [("foldL", 1)], KIND["body"], flip=not fl, N=N); return
    for names, n, b0, t0, b1, t1, hw, lay, bow in b.q["rows"]:
        names = names.split()
        for k in range(n):
            t = k / max(1, n - 1); j = min(len(names) - 1, int(t * len(names))) if names[0][0] in "PSTG" else k % len(names); nm = names[len(names) - 1 - j] if names[0][0] == "P" else names[j]; bw = bow * 4 * t * (1 - t); B0 = np.array(b0) * (1 - t) + np.array(b1) * t + [bw, 0]; T1 = np.array(t0) * (1 - t) + np.array(t1) * t + [bw, 0]; big = nm[0] in "PST"; nl, nw = ((9, 4) if big else (5, 4)) if lod == 0 else ((4, 3) if big else (3, 3)); ls = b.q["wing"][3][3] / 45.; step = .16 * ls * (n - k) / n * 6 / n ** .5
            wob = lambda x: np.sin(12.9898 * (k + 1) + 78.2 * (zlib.crc32(" ".join(names).encode()) % 97) + x) * .5; dt = np.array([.006, .02]) * [wob(0), wob(2)]
            def place(s): p = B0 + (T1 + dt - B0) * s[:, None]; return w.at(p[:, 0], p[:, 1]), w.normal(p[:, 0], p[:, 1])
            L = lambda s: lay * ls * (1 if ls > .6 else 2.0) * .62 + step + .30 * ls * s + .25 * ls * wob(1) * s
            feather(M, place, lambda s: [("foldL", 1)], nm, nl, nw, lambda s: hw * quill("flight" if big else "covert")(s), L, .10 if big else .13, ao=(.45, 1.))
def openwing(b, M, lod):
    o = b.q["open"]; sh = np.array([*b.mm(o["shoulder"])]); S0 = np.array([sh[0], o["y"], sh[1]]); el, wr, tp = (S0 + [*o[k], 0] for k in ("elbow", "wrist", "tip")); np_, ns = len(o["prim"]), len(o["sec"]); Z = lambda y: o["hump"] * np.sin(np.clip((y - S0[1]) / (tp[1] - S0[1]), 0, 1.3) * np.pi * .7)      # a shallow arch
    dirv = lambda g: np.array([-np.sin(np.radians(g)), np.cos(np.radians(g)), 0]); F = []
    for k in range(np_): t = k / (np_ - 1); F.append((wr + (tp - wr) * t, o["prim"][k], o["ang"][0] + (o["ang"][1] - o["ang"][0]) * t ** 1.05, ["P1", "P4", "P6", "P8", "P10"][min(4, int(t * 5))], [("handL", t ** .8), ("foreL", 1 - t ** .8)] if 0 else [("handL", .25 + .75 * t), ("foreL", .75 - .75 * t)], o["hw"][0], t))
    for k in range(ns): t = (k + .6) / ns; F.append((wr + (el - wr) * t * .97, o["sec"][k], o["secang"][1] + (o["secang"][0] - o["secang"][1]) * t, ["S1", "S4", "S7"][min(2, int(t * 3))], [("foreL", 1)], o["hw"][1], -t))
    for k in range(3): F.append((el + (S0 - el) * (.12 + .26 * k), o["sec"][-1] * (.95 - .13 * k), o["secang"][0] + 2 + 3 * k, ["T1", "T2", "T3"][k], [("foreL", .5 - .2 * k), ("armL", .5 + .2 * k)], o["hw"][1] * 1.15, -1.2))
    nl, nw = [(8, 5), (4, 3), (2, 2), (2, 2)][lod]; order = sorted(range(len(F)), key=lambda i: -F[i][6]); pick = order if lod < 2 else order[::[1, 1, 2, 4][lod]]; wide = [1, 1, 1.9, 3.6][lod]
    for r, i in enumerate(pick):      # the inner lies on the outer
        c, L, g, nm, bn, hw, _ = F[i]; d = dirv(g); lz = (r / len(pick)) * hw * .35
        def place(s, c=c, L=L, d=d, lz=lz): x = c + d * (s * L)[:, None]; x[:, 2] += Z(x[:, 1]) + lz - .05 * L * s ** 2; return x, np.tile([0, 0, 1.], (len(s), 1))
        feather(M, place, lambda s, bn=bn: bn, nm, nl, nw, lambda s: hw * wide * quill("flight")(s) * (1 if nm[0] != "P" else 1 - .06 * s), lambda s: 0 * s, .10 if lod < 2 else 0, ao=(.55, 1.))
        if lod == 0 and nm[0] in "PS":      # a covert over each
            a = o["cov"] * (.62 if nm[0] == "P" else .82); cn = "PC" if nm[0] == "P" else ["GC1", "GC2", "GC3"][min(2, int(-F[i][6] * 3))]
            def place2(s, c=c, L=L, d=d, lz=lz): x = c + d * ((s * a + .02) * o["sec"][0])[:, None]; x[:, 2] += Z(x[:, 1]) + lz + hw * (.16 - .04 * s); return x, np.tile([0, 0, 1.], (len(s), 1))
            feather(M, place2, lambda s, bn=bn: bn, cn, 4, 3, lambda s: hw * .98 * quill("covert")(s), lambda s: 0 * s, .12, ao=(.6, 1.))
    # skin and small coverts: a sheet over and one under, round in front
    nu, nv = [(16, 9), (9, 5), (5, 3), (3, 2)][lod]; s = np.linspace(0, 1, nu); body0 = S0 * [1, .55, 1]; line = np.stack([spline([0, .22, .5, .74, 1], np.stack([body0 + [6 * o["y"] / 24, 0, 0], S0 + [9 * o["y"] / 24, 4 * o["y"] / 24, 0], (el + wr) / 2 + [7 * o["y"] / 24, 0, 0], wr + [3 * o["y"] / 24, 1, 0], tp + (tp - wr) * .5]), s)], 0)[0]; y1 = tp[1] + .5 * (tp[1] - wr[1])
    ch = o["sec"][0] * o["cov"] * spline([0, .3, .72, .88, 1], [.92, .95, .86, .52, .10], s); th = o["y"] * .20 * spline([0, .3, .7, 1], [1.5, 1.2, .8, .3], s)
    def wt(p): y = p[:, 1]; h = smooth(wr[1] - (wr[1] - el[1]) * .12, wr[1] + (tp[1] - wr[1]) * .15, y); f = smooth(el[1] - (el[1] - S0[1]) * .4, el[1] + (wr[1] - el[1]) * .12, y) - h; bd = 1 - smooth(body0[1], S0[1] + 2, y); f = np.maximum(f, 0); a = np.maximum(1 - h - f, 0); return [("handL", h), ("foreL", f), ("armL", a * (1 - bd)), ("body", a * bd)]
    for up, name in ((1, "OVER2"), (-1, "UNDER")):
        v = np.linspace(0, 1, nv) ** 1.4; P = line[:, None] + np.array([-1., 0, 0]) * (ch[:, None] * v[None] * (1 if up > 0 else .92))[..., None]; prof = np.sqrt(np.clip(v * 4, 0, 1)) * (1 - .8 * v); P[..., 2] += Z(P[..., 1]) + up * th[:, None] * prof[None] + (o["hw"][0] * .30 if up > 0 else -.2) * smooth(0, .4, v)[None]; N = normals(P); N = np.where((N[..., 2:] * up) < 0, -N, N); fl = np.cross(P[1, 1] - P[0, 1], P[0, 2 if nv > 2 else 1] - P[0, 1 if nv > 2 else 0]) @ [0, 0, up] < 0
        put(M, b, P, cell(name, np.repeat(s[:, None], nv, 1), np.repeat(v[None], nu, 0)), wt(P.reshape(-1, 3)), KIND["body"], flip=not fl, N=N)
def tuft(M, b, base, tip, N, half, uv, weights, ao):      # loose ends of feathers: narrow leaves of two triangles each that take their colour from the skin where they grow; they break the outline
    n = len(base); d = unit(tip - base); s = unit(np.cross(N, d)); mid = base + (tip - base) * .42 + N * (np.linalg.norm(tip - base, axis=1) * .05)[:, None]; P = np.stack([base, mid + s * half[:, None], mid - s * half[:, None], tip], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 4; F = np.concatenate([k + [0, 1, 2], k + [1, 3, 2]], 1).reshape(-1, 3); r = lambda a: np.repeat(a, 4, 0)
    for S_ in (1, -1): M.add(mirrored(P, S_), mirrored(r(unit(N)), S_), np.clip(r(uv), 0, 1), [(k_, r(np.broadcast_to(w, n))) for k_, w in weights], KIND["body"], F[:, ::S_], r(np.broadcast_to(ao, n)))
def fluff(b, M, lod):
    if lod > 1: return
    q = b.q; g = np.random.default_rng(7); n = [640, 110][lod]; T = np.linspace(.25, len(b.K) - 2.2, 220); F = np.linspace(.02, np.pi - .02, 90); A = np.linalg.norm(np.cross(np.gradient(b.skin(*np.meshgrid(T, F, indexing="ij")), axis=0), np.gradient(b.skin(*np.meshgrid(T, F, indexing="ij")), axis=1)), axis=-1); p = (A * (1 + 1.6 * (T < 7))[:, None]).ravel(); i = g.choice(len(p), n, p=p / p.sum()); t, f = T[i // 90] + g.uniform(-.05, .05, n), np.clip(F[i % 90] + g.uniform(-.02, .02, n), .01, np.pi - .01); size = b.W.max()
    P = b.skin(t, f); e = .04; d = unit(b.skin(t + e, f) - b.skin(t - e, f)); a = b.skin(t, np.clip(f + e, 0, np.pi)) - b.skin(t, np.clip(f - e, 0, np.pi)); N = unit(np.cross(d, a)); mid = b.skin(t, np.full(n, np.pi / 2)) * [1, 0, 1]; N = np.where(((P - mid) * N).sum(1, keepdims=True) < 0, -N, N); a = unit(a)
    back = smooth(6, 9, t) * smooth(1.5, 1.1, f); belly = smooth(10, 14, t) * smooth(1.5, 2.4, f); L = size * (.11 + .17 * smooth(4, 10, t) + .10 * belly) * q.get('loose', 1) * g.uniform(.7, 1.35, n) * [1, 1.9][lod]; lift = np.radians(4 + 5 * smooth(5, 9, t) - 6 * back + 5 * belly) * g.uniform(.5, 1.5, n); d = unit(d + a * (g.normal(0, .16, n))[:, None]); L = L * (.4 + .6 * smooth(.6, 2.5, t))
    tip = P + (d * np.cos(lift)[:, None] + N * np.sin(lift)[:, None]) * L[:, None]; P = P - N * (.02 * size); half = L * np.where(t < 7, .085, .13) * [1, 1.6][lod]; uv = cell(BODY, b.u_of(np.clip(t + .12, 0, 18)), f / np.pi, .5); tuft(M, b, P, tip, N, half, uv, b.spine(t), .85)
    if lod: return
    B_ = q["bill"]; k = np.linspace(0, 1, len(B_["w"])); ns = q.get('nasal', .10); n = 110; f = g.uniform(.0, 1.1 + ns, n); e = .17 + ns * g.uniform(.2, 1.1, n) * (1 - .5 * f); at = lambda key: b.mm(spline(k, B_[key], e)); top, cut, low = at("top"), at("cut"), at("low"); c = np.cos(f)[:, None]; xz = np.where(c > 0, cut + (top - cut) * np.abs(c) ** .85, cut + (low - cut) * np.abs(c) ** .85); t = g.uniform(.5, 1.4, n); P = b.skin(t, np.minimum(f * 1.1, 2.3)); up = np.stack([0 * f, .3 + np.sin(f), np.cos(f)], 1)
    tip = np.stack([xz[:, 0], spline(k, B_["w"], e) * np.sin(f) ** .8, xz[:, 1]], 1) + unit(up) * .02 * size; tuft(M, b, P, tip, unit(up), np.linalg.norm(tip - P, axis=1) * .085, cell(BODY, b.u_of(t), np.minimum(f * 1.1, 2.3) / np.pi, .5), [("head", 1)], .9)      # bristles lie over the root of the bill
    if "crest" in q:
        (x, z), (x2, z2), (x3, z3), n, wide, lo, hi = q["crest"]; E, V, W = (b.mm(p) for p in ((x, z), (x2, z2), (x3, z3))); t = g.uniform(lo, hi, n); f = np.abs(g.normal(0, .45, n)).clip(.01, 1.2); P = b.skin(t, f); r = g.beta(1., 2.4, n) * np.clip((t - lo) / (hi - lo) + .25, 0, 1); e = V + (W - V) * r[:, None]; T2 = np.stack([e[:, 0], np.sin(f) * wide * g.uniform(.1, 1, n), e[:, 1]], 1); d = T2 - P; T2 = P + d * g.uniform(.80, 1.04, n)[:, None]; up = unit(np.stack([.3 + 0 * t, .15 + 1.4 * np.sin(f), .5 + 0 * t], 1)); keep = (d[:, 0] < 0) & (np.linalg.norm(d, axis=1) > 1.5)
        P, T2, up, t, f = (a[keep] for a in (P, T2, up, t, f)); tuft(M, b, P - up * .25, T2, up, np.linalg.norm(T2 - P, axis=1) * .06, cell(BODY, b.u_of(t), f * .6 / np.pi, .5), [("head", 1)], .9)
def cover(b, M, lod):      # feathers of the breast and flank that lie over the bend and the lower edge of the folded wing, of the mantle over its upper edge
    if lod > 1: return
    w = b.fold; g = np.random.default_rng(9); size = b.W.max(); n = [330, 60][lod]; k = g.random(n); s = g.random(n); front, low = k < .52, (k >= .52) & (k < .74); top = k >= .74; a0 = np.where(front, g.uniform(-.0, .03, n), np.where(low, s * .42, s * .50)); v0 = np.where(front, s * 2.1 - 1.05, np.where(low, 1.08, -1.05)); a1 = a0 + np.where(front, g.uniform(.03, .115, n), g.uniform(.07, .16, n)); v1 = np.where(front, v0 * .96, np.where(low, g.uniform(.62, .95, n), g.uniform(-.92, -.70, n)))
    H = b.q["wing"][3][3] / 45. * 5.0 * (.62 if b.q["wing"][3][3] > 27 else 1.05) + .02 * size; A, B2 = w.at(a0, v0), w.at(a1, v1) + w.normal(a1, v1) * (H * g.uniform(.75, 1.25, n))[:, None]; N = unit(w.normal(a0, v0) + w.normal(a1, v1) + np.where(low[:, None], [0, 0, -1.1], [0, 0, 0.])); fd = unit(B2 - A); A = A - N * (.06 * size) + np.where(front[:, None], -fd * size * .10, 0) 
    T, F = np.meshgrid(np.linspace(4, 16, 90), np.linspace(.1, np.pi - .2, 50), indexing="ij"); G = b.skin(T, F).reshape(-1, 3); j = np.argmin(((G[None] - A[:, None]) ** 2).sum(-1), 1); t, f = np.maximum(T.ravel()[j] + .8, 8.), F.ravel()[j]; f = np.where(top, np.minimum(f, 1.0), np.where(front, .75 + .85 * s + g.normal(0, .06, n), np.maximum(f, 1.75))); L = np.linalg.norm(B2 - A, axis=1); tuft(M, b, A, B2, N, L * [.13, .24][lod], cell(BODY, b.u_of(t), f / np.pi, .5), [("body", 1)], .85)
def outward(m):      # corners of every triangle counted so that its front is where its normals point
    f = m["f"].reshape(-1, 3); p = m["p"]; g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); bad = (g * m["n"][f].mean(1)).sum(1) < 0; f = f.copy(); f[bad] = f[bad][:, ::-1]; m["f"] = f; return m
def pieces(b, lod):      # folded wings, all the rest, spread wings
    F, M, O = Mesh(), Mesh(), Mesh(); folded(b, F, lod); cover(b, F, lod); body(b, M, lod); fluff(b, M, lod); bill(b, M, lod); eye(b, M, lod); leg(b, M, lod); tail(b, M, lod); openwing(b, O, lod); return tuple(outward(m.done()) for m in (F, M, O))
def make(name, lod=0, wings="folded"):
    b = Bird(S[name]) if isinstance(name, str) else name; M = Mesh(); body(b, M, lod); fluff(b, M, lod); bill(b, M, lod); eye(b, M, lod); leg(b, M, lod); tail(b, M, lod); (folded if wings == "folded" else openwing)(b, M, lod); wings == "folded" and cover(b, M, lod); m = M.done(); m["j"] = b.joints(); return b, m
if __name__ == "__main__":
    import sys, look, cv2
    for name in sys.argv[2:]:
        r = []
        for w in ("folded", "open"):
            b, m = make(name, 0, w); print(name, w, len(m["f"]), len(m["p"])); d = np.ptp(m["p"], 0).max()
            r += [look.picture(m, None, v, wide=d * 1.25, W=640, H=560) for v in (((0, 3), (90, 5), (30, 75)) if w == "folded" else ((20, 12), (90, 5), (0, 88)))]
        cv2.imwrite(sys.argv[1] + "/" + name + ".jpg", np.vstack([np.hstack(r[:3]), np.hstack(r[3:])])[..., ::-1])
