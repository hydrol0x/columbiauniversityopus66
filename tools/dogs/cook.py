"""python3 tools/dogs/cook.py [breed ...]: assets/dogs/dogs.bin from breeds.py: for every breed joints, four meshes and what every corner needs. No pictures: the coat grows in shaders/dog.frag."""
import sys, os, struct, zlib, subprocess, tempfile, numpy as np
from shape import *; from breeds import BREEDS
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + "/../../assets/dogs"; TRIS = (11000, 4200, 1300, 380)
def ball(o, r, n):
    a, b = np.meshgrid(np.linspace(0, np.pi, n), np.linspace(0, 2 * np.pi, 2 * n), indexing="ij"); N = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1).reshape(-1, 3); i = np.arange(n * 2 * n).reshape(n, 2 * n); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); return o + N * r, N, np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
def meshes(name):
    D = BREEDS[name](); K = D.j["size"]; p, f = skin(D, (-.85 * K, -.30 * K, -.01), (.72 * K, .30 * K, 1.02 * K)); q = np.abs(p - 0); d = np.linalg.norm(np.stack([p[:, 0], np.abs(p[:, 1]), p[:, 2]], 1) - D.j["eye"], axis=1); w = 1 - .8 * (1 - smooth(.04 * K, .16 * K, d)); w = np.where(p[:, 2] < .05 * K, .45, w); w = np.round(w, 1)
    with tempfile.TemporaryDirectory() as t: np.savez(t + "/a.npz", p=p, f=f, w=w); r = subprocess.run(["blender", "-b", "-P", HERE + "/thin.py", "--", t + "/a.npz", t + "/b.npz"] + [str(n) for n in TRIS], capture_output=True, text=True); assert os.path.exists(t + "/b.npz"), r.stdout[-2000:] + r.stderr[-2000:]; Z = dict(np.load(t + "/b.npz"))
    L = []
    for k in range(4):
        p, f = Z["p%d" % k], Z["f%d" % k]; d = D.dist(p); p = p - D.normal(p, D.step * .4) * np.clip(d, -D.step, D.step)[:, None]; c = D.corners(p); u = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); s = (u * c["n"][f].mean(1)).sum(1) < 0; f = np.where(s[:, None], f[:, ::-1], f); kind = np.where(c["kind"] > 0, 1, 0)
        parts = [[c["p"], c["n"], c["flow"], c["fur"], c["mix"], kind, c["b"], c["w"], c["bare"], f, c["ridge"]]]
        if k < 3:
            for g in (1, -1): q, n, e = ball(D.j["eye"] * [1, g, 1], D.j["eyer"], (10, 6, 4)[k]); m = len(q); parts.append([q, n, n, np.zeros(m), np.tile([0, 0, 1.], (m, 1)), np.full(m, 2), np.tile([B["HEAD"], 0, 0, 0], (m, 1)), np.tile([1., 0, 0, 0], (m, 1)), np.zeros(m), e, np.zeros(m)])
        L.append(parts)
    return (D.j, float(D.j["withers"])), L
def corners(parts):
    V, I, n = [], [], 0
    for p, nn, fl, fur, mix, kind, b, w, bare, f, ridge in parts:
        m = len(p); q = np.zeros(m, np.dtype([("p", "<i2", 3), ("fur", "<u2"), ("n", "i1", 3), ("kind", "u1"), ("fl", "i1", 3), ("pad", "u1"), ("mix", "u1", 3), ("x", "u1"), ("b", "u1", 4), ("w", "u1", 4)])); q["p"] = np.round(p * 2e4); q["fur"] = np.round(np.clip(fur, 0, .2) * 1e5 / 2).astype(int); q["n"] = np.round(nn * 127); q["fl"] = np.round(fl * 127); q["kind"] = kind; q["pad"] = np.round(np.clip(ridge, 0, 1) * 127); q["x"] = np.round(np.clip(bare, 0, 1) * 255); q["mix"] = np.round(np.clip(mix, 0, 1) * 255); q["b"] = b; x = np.floor(w * 255 + .5).astype(int); x[:, 0] += 255 - x.sum(1); q["w"] = x; V.append(q.tobytes()); I.append(f + n); n += m
    return b"".join(V), np.vstack(I).astype("<u4"), n
if __name__ == "__main__":
    names = sys.argv[1:] or list(BREEDS); os.makedirs(OUT, exist_ok=True); from concurrent.futures import ProcessPoolExecutor as Pool
    with Pool(2) as P: R = list(P.map(meshes, names))
    H, V, I, nv, ni = b"DOG1" + struct.pack("<ii", len(names), NB), b"", b"", 0, 0
    for name, ((j, withers), L) in zip(names, R):
        J = np.zeros((NB, 3))
        for b in ("PEL", "LOIN", "CHE", "NECK1", "NECK2", "HEAD", "JAW", "T1", "T2", "T3", "T4", "T5"): J[B[b]] = j[b]
        for b in ("EAR", "SCA", "HUM", "RAD", "MC", "PAW", "FEM", "TIB", "MT", "TOE"): J[B[b + "L"]] = j[b + "L"]; J[B[b + "R"]] = j[b + "L"] * [1, -1, 1]
        H += struct.pack("B", len(name)) + name.encode() + J.astype("<f4").tobytes() + np.array([*j["tail_end"], *j["eye"], *j["nose"], *j["mouth"], *j["corner"], *j["hollar"], *j["cold"], j["collr"], j["eyer"], j["size"], withers], "<f4").tobytes()
        for parts in L: v, f, n = corners(parts); H += struct.pack("<2I", ni, f.size); I += (f + nv).astype("<u4").tobytes(); V += v; nv += n; ni += f.size
        print(name, [sum(len(q[-2]) for q in p) for p in L], "triangles")
    D = H[4:] + struct.pack("<II", nv, ni) + V + I; W = open(OUT + "/dogs.bin.new", "wb"); W.write(b"DOGZ" + struct.pack("<I", len(D)) + zlib.compress(D, 9)); W.close(); os.replace(OUT + "/dogs.bin.new", OUT + "/dogs.bin"); print(nv, "corners", os.path.getsize(OUT + "/dogs.bin"), "bytes")
