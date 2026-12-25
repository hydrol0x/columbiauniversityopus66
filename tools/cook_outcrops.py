#!/usr/bin/env python3
"""The outcrops of Manhattan schist in Morningside Park and the loose blocks laid beside its steps, as meshes (assets/models/mp_rock_*.mdl).

  cook_outcrops.py field WORK            signed distance fields of the rock -> fine meshes in WORK/rock_hi.npz (needs WORK/cooked.npz of cook_morningside.py)
  blender -b -P tools/blender/decimate.py -- WORK/rock_hi.npz WORK/rock_lo.npz
  cook_outcrops.py pack WORK             normals, occlusion, texture directions and tones -> assets/models/mp_rock_*.mdl, assets/world/outcrops.json

The lidar gives the shape at half a metre. Below that the rock breaks the way schist does: along the foliation, which dips about 18 degrees to the east here (photograph of the
ledges at 114th Street in LP-2254), into slabs of 20 cm to a metre, and across it along two sets of steep joints. Each block bounded by them stands out or lies back a little.
Where the surface is flat the ice of the last glaciation has rubbed it smooth: there only long shallow grooves and open cracks are left."""
import sys, os, json, math, struct, zlib, numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[2]; X0, Y0, ST = 236., -600., .5; VX = .125; CH = 22.
DIP, AZ = math.radians(18), math.radians(12)              # dips to the east, a little to the north
F = np.array([math.sin(DIP) * math.cos(AZ), math.sin(DIP) * math.sin(AZ), math.cos(DIP)])      # normal of the foliation: leans to where it dips
B = np.array([math.cos(DIP) * math.cos(AZ), math.cos(DIP) * math.sin(AZ), -math.sin(DIP)]); A = np.cross(F, B)      # down the dip, and along the strike
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def h3(i, j, k, s=0):
    h = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 1440662683 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 16777216.
def n3(p, s=0):                                             # smooth noise, -1 to 1
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f); i = i.astype(np.int64); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + h3(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, s) * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
    return o * 2 - 1
def broken(p, steep, amp=1.):
    """how far the surface stands out (+) or lies back at p, by the slabs and joints"""
    q = p + .28 * np.c_[n3(p / 2.6, 1), n3(p / 2.6, 2), n3(p / 2.6, 3)]; s, a, b = q @ F, q @ A, q @ B; o = 0.
    S = s / .62 + .75 * n3(np.c_[s / 1.9, a / 30, b / 30], 4); k = np.floor(S); fs = S - k; la, lb = 1.6 + 2.6 * h3(k, k * 0, k * 0, 5), 1.3 + 2.2 * h3(k, k * 0, k * 0, 6); ua, ub = a / la + h3(k, k * 0, k * 0, 7), (b + .22 * a) / lb + h3(k, k * 0, k * 0, 8); ia, ib = np.floor(ua), np.floor(ub)
    o = o + steep * .62 * (h3(k, ia, ib, 9) - .5) + (.10 + .10 * steep) * (h3(k, ia, ib, 10) - .5)
    g = np.minimum(np.minimum(fs, 1 - fs) * .62, np.minimum(np.minimum(ua - ia, 1 - ua + ia) * la, np.minimum(ub - ib, 1 - ub + ib) * lb * 1.4)); o = o - (.05 + .09 * steep) * np.exp(-(g / .07) ** 2)
    S2 = s / .17 + .5 * n3(np.c_[s / .6, a / 9, b / 9], 11); k2 = np.floor(S2); c2 = np.floor(a / 1.1 + 9 * h3(k2, k, k * 0, 12)); o = o + steep * .20 * (h3(k2, c2, np.floor(b / .9 + 5 * h3(k2, k, k * 0, 13)), 14) - .5)
    return amp * (o + .10 * n3(p / 1.3, 15) + .045 * n3(p / .42, 16) + .02 * n3(p / .2, 17))
def slabs(p, depth):
    """rock as a pile of blocks between the foliation and two sets of joints: a block is there when its middle lies in the ground. 1 in rock, -1 in air, blended across the faces; depth(p): how deep a point lies"""
    q = p + .16 * np.c_[n3(p / 2.6, 1), n3(p / 2.6, 2), n3(p / 2.6, 3)] + .025 * np.c_[n3(p / .5, 51), n3(p / .5, 52), n3(p / .5, 53)]; s, a, b = q @ F, q @ A, q @ B; bb = b + .22 * a; T = .52
    S = s / T + .55 * n3(np.c_[s / 1.9, a / 30, b / 30], 4); ds = T; k = np.floor(S); o = 0 * k
    def lat(k): return 1.3 + 2.4 * h3(k, o, o, 5), 1.0 + 1.6 * h3(k, o, o, 6), h3(k, o, o, 7), h3(k, o, o, 8)
    def solid(k, da, db):
        la, lb, pa, pb = lat(k); ia, ib = np.floor(a / la + pa) + da, np.floor(bb / lb + pb) + db; ca, cb = (ia + .5 - pa) * la, (ib + .5 - pb) * lb; c = p + ((k + .5 - S) * ds)[:, None] * F + (ca - a)[:, None] * A + ((cb - .22 * ca) - b)[:, None] * B
        return np.where(depth(c) + .34 * (h3(k, ia, ib, 9) - .5) > 0, 1., -1.)
    la, lb, pa, pb = lat(k); fa, fb, fs = a / la + pa, bb / lb + pb, S - k; fa, fb = fa - np.floor(fa), fb - np.floor(fb); g = np.stack([fs * ds, (1 - fs) * ds, fa * la, (1 - fa) * la, fb * lb, (1 - fb) * lb]); n = np.argmin(g, 0); g = g.min(0)
    me = solid(k, 0, 0); nb = np.choose(n, [solid(k - 1, 0, 0), solid(k + 1, 0, 0), solid(k, -1, 0), solid(k, 1, 0), solid(k, 0, -1), solid(k, 0, 1)]); t = np.clip(.5 + g / (1.6 * VX), .5, 1); return me * t + nb * (1 - t), g * np.where(n < 2, 1, .8), np.where((me > 0) & (nb > 0), 1., 0.)
def nets(d, org, vx):                                        # surface nets: one vertex for each cell the surface passes, one quad for each crossed edge; d > 0 is rock
    s = d > 0; c = np.zeros(tuple(n - 1 for n in d.shape), np.int8); co = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; n = d.shape; at = lambda v, t: v[t[0]:n[0] - 1 + t[0], t[1]:n[1] - 1 + t[1], t[2]:n[2] - 1 + t[2]]
    for t in co: c += at(s, t)
    m = (c > 0) & (c < 8); idx = np.full(m.shape, -1, np.int64); idx[m] = np.arange(m.sum()); I = np.argwhere(m); P = np.zeros((len(I), 3)); Wt = np.zeros(len(I)); val = [at(d, t)[m] for t in co]
    for a in range(8):
        for b in range(a + 1, 8):
            if sum(abs(co[a][q] - co[b][q]) for q in range(3)) != 1: continue
            u, v = val[a], val[b]; x = (u > 0) != (v > 0); t = np.where(x, u / np.where(x, u - v, 1), 0); P += np.where(x[:, None], np.array(co[a]) * (1 - t)[:, None] + np.array(co[b]) * t[:, None], 0); Wt += x
    P = (I + P / Wt[:, None]) * vx + org; Q = []
    for ax in range(3):
        o1, o2 = (ax + 1) % 3, (ax + 2) % 3; e = np.argwhere(np.diff(s, axis=ax)); e = e[(e[:, o1] > 0) & (e[:, o2] > 0) & (e[:, o1] < n[o1] - 1) & (e[:, o2] < n[o2] - 1)]
        if not len(e): continue
        u, v = np.eye(3, dtype=int)[o1], np.eye(3, dtype=int)[o2]; q = np.stack([idx[tuple((e + d_).T)] for d_ in (-u - v, -v, 0 * u, -u)], 1); inside = s[tuple(e.T)]; q[~inside] = q[~inside][:, ::-1]; Q.append(q)
    return P, np.concatenate(Q), m
def field():
    from shapely.geometry import Polygon, box
    import shapely
    z = np.load(f"{W}/cooked.npz"); H = z["H0"].astype(float); J = json.load(open(f"{ROOT}/assets/world/morningpark.json")); zone = shapely.union_all([Polygon(r[0], r[1:]).buffer(0) for r in J["rock"]]); out = {}; k = 0; gyy, gxx = np.gradient(gaussian_filter(H, 1.2), ST); SL = np.hypot(gxx, gyy)
    def grid(a, x, y): return map_coordinates(a, [(y - Y0) / ST, (x - X0) / ST], order=1, mode="nearest")
    xa, ya, xb, yb = zone.bounds; total = 0
    for cx in np.arange(math.floor(xa / CH) * CH, xb, CH):
        for cy in np.arange(math.floor(ya / CH) * CH, yb, CH):
            cell = box(cx, cy, cx + CH, cy + CH).buffer(VX * .6, join_style=2); g = zone.intersection(cell)
            if g.area < 1.5: continue
            x0, y0, x1, y1 = g.buffer(.5).bounds; nx, ny = int((x1 - x0) / VX) + 3, int((y1 - y0) / VX) + 3; xs, ys = x0 + np.arange(nx) * VX, y0 + np.arange(ny) * VX; GX, GY = np.meshgrid(xs, ys, indexing="ij"); hz = grid(H, GX, GY); sl = grid(SL, GX, GY)
            shapely.prepare(zone); inn = np.zeros(GX.shape); near = shapely.contains_xy(zone, GX, GY); inn[near] = shapely.distance(zone.boundary, shapely.points(GX[near], GY[near])); own = shapely.contains_xy(cell, GX, GY)
            if not near.any(): continue
            lo, hi = hz[near].min() - 1.6, hz[near].max() + 1.2; nz = int((hi - lo) / VX) + 2; zs = lo + np.arange(nz) * VX; d = np.where(zs[None, None] < hz[..., None], 1., -1.).astype(np.float32); cs = 1 / np.sqrt(1 + sl ** 2)
            G = (hz[..., None] - zs[None, None]) * cs[..., None]; act = np.abs(G) < 1.9; act &= (near | (distance_transform_edt(~near) < 5))[..., None]; i = np.argwhere(act); p = np.c_[xs[i[:, 0]], ys[i[:, 1]], zs[i[:, 2]]]; steep = ss(.45, 1.35, sl[i[:, 0], i[:, 1]]); w = ss(0, 1.5, inn[i[:, 0], i[:, 1]] + .5 * n3(p / 1.7, 30))
            d = np.where(G > 0, 1.2, -1.2).astype(np.float32); v, gap, both = slabs(p, lambda c: (grid(H, c[:, 0], c[:, 1]) - c[:, 2]) / np.sqrt(1 + grid(SL, c[:, 0], c[:, 1]) ** 2)); st = ss(.30, .85, sl[i[:, 0], i[:, 1]] + .15 * n3(p / 5., 31)); g_ = G[act]
            d[act] = (g_ + broken(p, 0 * steep, 1.) * w) * (1 - st) + st * (.30 * g_ + .55 * v + .07 * n3(p / .55, 16) + .05 * n3(p / .23, 17) - .16 * both * np.exp(-(gap / .05) ** 2) * w) - .80 * (1 - w); d = gaussian_filter(d, .5); d[~(near & own)] = np.minimum(d[~(near & own)], -.01)
            P, Q, m = nets(d, np.array([x0, y0, lo]), VX); c = P[Q].mean(1); keep = shapely.contains_xy(zone.buffer(.05), c[:, 0], c[:, 1]) & shapely.contains_xy(cell, c[:, 0], c[:, 1]); Q = Q[keep]
            if len(Q) < 60: continue
            u, inv = np.unique(Q, return_inverse=True); P = P[u]; Q = inv.reshape(-1, 4); q = ((P - [x0, y0, lo]) / VX).T; gr = np.stack([map_coordinates(np.gradient(d, axis=a), q, order=1) for a in range(3)], 1); N = -gr / np.maximum(1e-6, np.linalg.norm(gr, axis=1))[:, None]
            occ = gaussian_filter((d > 0).astype(np.float32), 3.2); o2 = gaussian_filter((d > 0).astype(np.float32), 1.3); r = map_coordinates(occ, q + N.T * 2.6, order=1, mode="nearest"); r2 = map_coordinates(o2, q + N.T * 1.2, order=1, mode="nearest"); AO = np.clip(1 - (r - .20) * 1.5, .30, 1) * np.clip(1 - (r2 - .22) * 1.1, .55, 1)
            o = np.array([cx + CH / 2, cy + CH / 2, float(np.median(P[:, 2]))]); out[f"mp_rock_cliff{k:02d}"] = (P - o, Q, N, AO, o); total += len(Q) * 2; k += 1
    rng = np.random.default_rng(116)
    for v in range(9):                                       # loose blocks: slabs of the same rock, corners off; the last three are the rounded humps that stand out of the slope
        hump = v > 5; vx = .05 if not hump else .09; he = np.array([rng.uniform(.6, .95), rng.uniform(.38, .6), rng.uniform(.28, .46)]) if not hump else np.array([rng.uniform(1.9, 2.6), rng.uniform(1.3, 1.8), rng.uniform(.8, 1.15)]); e = he + .4; g = [np.arange(-a, a, vx) for a in e]; X = np.stack(np.meshgrid(*g, indexing="ij"), -1); p = X.reshape(-1, 3); pw = 4.5 if not hump else 2.3
        off = rng.uniform(-50, 50, 3); t = rng.uniform(-.25, .25, 2); q = p.copy(); q[:, 2] = p[:, 2] + t[0] * p[:, 0] + t[1] * p[:, 1]; r = (np.abs(q / he) ** pw).sum(1) ** (1 / pw); d = (1 - r) * he.min()
        for _ in range(5): n = rng.normal(size=3); n /= np.linalg.norm(n); d = np.minimum(d, (he * np.abs(n)).sum() * rng.uniform(.62, .8) - p @ n)      # knocked off corners
        d = d + broken(p + off, np.full(len(p), .45 if not hump else .12), .8 if not hump else 1.); d = gaussian_filter(d.reshape(X.shape[:3]).astype(np.float32), .6); org = np.array([a[0] for a in g]); P, Q, m = nets(d, org, vx); q = ((P - org) / vx).T; gr = np.stack([map_coordinates(np.gradient(d, axis=a), q, order=1) for a in range(3)], 1); N = -gr / np.maximum(1e-6, np.linalg.norm(gr, axis=1))[:, None]
        occ = gaussian_filter((d > 0).astype(np.float32), 3.); r = map_coordinates(occ, q + N.T * 2.4, order=1, mode="nearest"); out[f"mp_rock_block{v}"] = (P, Q, N, np.clip(1 - (r - .16) * 1.3, .4, 1), np.zeros(3)); total += len(Q) * 2
    np.savez(f"{W}/rock_hi.npz", names=np.array(list(out)), **{f"{n}_{c}": a.astype(np.float32) if c != "q" else a.astype(np.int32) for n, v in out.items() for c, a in zip("pqnao", v)}); print(len(out), "pieces", total, "triangles")
def pack():
    src = open(f"{ROOT}/src/world.h").read(); import re
    e = re.sub(r"//[^\n]*", "", src[src.index("enum Mat"):]); e = e[e.index("{") + 1:e.index("}")]; ids = {}; n = 0
    for t in [t.strip() for t in e.split(",") if t.strip()]:
        a = t.split("=")[0].strip(); n = ids["M_LAYERS"] if "=" in t else n; ids[a] = n; n += 1
    hi, lo = np.load(f"{W}/rock_hi.npz"), np.load(f"{W}/rock_lo.npz"); pos = {}; tot = [0, 0, 0]; kb = 0
    for nm in hi["names"]:
        P, N, AO, O = hi[f"{nm}_p"], hi[f"{nm}_n"], hi[f"{nm}_a"], hi[f"{nm}_o"]; kd = cKDTree(P); body = b""; rad = 0; cliff = "cliff" in nm
        for l in range(3):
            p, t = lo[f"{nm}_p{l}"].astype(float), lo[f"{nm}_t{l}"]; fn = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]); ar = np.linalg.norm(fn, axis=1); t, fn = t[ar > 1e-7], fn[ar > 1e-7]; fn /= np.linalg.norm(fn, axis=1)[:, None]
            _, i = kd.query(p, k=5); vn = np.zeros_like(p); [np.add.at(vn, t[:, q], fn) for q in range(3)]; vn /= np.maximum(1e-9, np.linalg.norm(vn, axis=1))[:, None]; hn = N[i].mean(1); hn = hn * [.75, .5, .2][l] + vn * [.45, .7, 1][l]; hn /= np.maximum(1e-9, np.linalg.norm(hn, axis=1))[:, None]; ao = AO[i].mean(1)
            fs = np.zeros_like(p); [np.add.at(fs, t[:, q], fn) for q in range(3)]; nf = fs[t].mean(1); nf = np.where(np.linalg.norm(nf, axis=1)[:, None] > 1e-6, nf, fn); nf /= np.linalg.norm(nf, axis=1)[:, None]; c = np.argmax(np.abs(np.c_[nf @ A, nf @ B, nf @ F * .95]), 1)      # which way the sheet lies on each face
            nt = len(t); cv, cf = t.reshape(-1), np.repeat(np.arange(nt), 3); M = csr_matrix((np.ones(nt * 3), (cv, cf)), (len(p), nt)); R = M[cv].tocoo(); w2 = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1); same = (fn[cf[R.row]] * fn[R.col]).sum(1) > [.80, .72, .5][l]; cn = np.zeros((nt * 3, 3)); np.add.at(cn, R.row[same], (fn * w2[:, None])[R.col[same]]); cn /= np.maximum(1e-9, np.linalg.norm(cn, axis=1))[:, None]      # smooth within a face of the rock, sharp at its edges
            hc = hn[cv]; nearly = (hc * cn).sum(1) > .9; cn = np.where(nearly[:, None], cn * .5 + hc * .5, cn); cn /= np.linalg.norm(cn, axis=1)[:, None]; qn = np.round(cn * 24).astype(np.int64) + 32; key = ((cv * 3 + np.repeat(c, 3)) << 18) | (qn[:, 0] << 12) | (qn[:, 1] << 6) | qn[:, 2]; u, first, inv = np.unique(key, return_index=True, return_inverse=True); vi, cl = cv[first], np.repeat(c, 3)[first]; Nn = cn[first]; w = p[vi] + O; a, b, s = w @ A, w @ B, w @ F; warp = .12 * n3(w / 1.7, 40); uu = np.where(cl == 0, b, a); vv = np.where(cl == 2, b * .8, s + warp)
            k = np.floor(s / .55); T = .86 + .26 * h3(k.astype(int), np.floor(a / 2.7).astype(int), np.floor(b / 2.3).astype(int), 41) + .14 * n3(w / 3.1, 42); up = Nn[:, 2]; damp = ss(.05, .55, n3(w / 4.3, 43) + .35 * n3(w / .8, 44) + .25 * up - .1); run = ss(.1, .7, n3(w * [.9, .9, .12], 45)) * ss(.75, .35, up)
            col = 176 * T[:, None] * (1 - .34 * run[:, None]) * (1 - damp[:, None] * np.array([.20, .17, .26])) * (1 + .05 * n3(w / 1.1, 46))[:, None] * [1.02, 1, .975]
            rec = np.zeros(len(u), np.dtype([("p", "<f4", 3), ("n", "<u4"), ("uv", "<f4", 2), ("c", "u1", 3), ("m", "u1"), ("e", "u1", 4)])); q = np.clip(np.round(Nn * 511), -511, 511).astype(np.int32) & 1023; rec["p"] = p[vi]; rec["n"] = (q[:, 0] | q[:, 1] << 10 | q[:, 2] << 20).astype(np.uint32); rec["uv"] = np.c_[uu, vv]; rec["c"] = np.clip(col, 0, 255); rec["m"] = ids["M_ROCK"]; rec["e"] = np.c_[np.full(len(u), 255), np.full(len(u), 128), np.clip(ao[vi] * 255, 4, 255), np.full(len(u), 255)]
            ix = inv.reshape(-1).astype(np.uint32); body += struct.pack("<ii", len(rec), len(ix)) + rec.tobytes() + ix.tobytes(); rad = max(rad, float(np.linalg.norm(p, axis=1).max())); tot[l] += len(t) * (1 if cliff else 0)
        d = (24, 75, 1e9) if cliff else (10, 32, 260) if "6" > str(nm)[-1] else (22, 70, 500); raw = struct.pack("<iffffii", 3, rad, *d, int(cliff or str(nm)[-1] > "5"), 1) + struct.pack("<i", 0) + body; raw += b"\0" * (-len(raw) % 32); a = np.frombuffer(raw, np.uint8).reshape(-1, 32); dl = np.diff(a.astype(np.int16), axis=0, prepend=np.zeros((1, 32), np.int16)).astype(np.uint8)
        f = f"{ROOT}/assets/models/{nm}.mdl"; open(f, "wb").write(struct.pack("<II", len(raw), 32) + zlib.compress(dl.T.tobytes(), 9)); kb += os.path.getsize(f) / 1024
        if cliff: pos[str(nm)] = [round(float(q), 3) for q in O]
    json.dump(pos, open(f"{ROOT}/assets/world/outcrops.json", "w")); print("cliff triangles near, middle, far", tot, "KB", round(kb))
{"field": field, "pack": pack}[sys.argv[1]]()
