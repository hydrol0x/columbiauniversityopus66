"""python3 tools/birds/cook.py look OUT.jpg species/plumage ...   a sheet of quick looks;   python3 tools/birds/cook.py cook   writes assets/birds"""
import sys, os, numpy as np, cv2
from shape import *; from species import S; from plumage import PLUMS; import build, paint, look, squirrel
def irid(kind, u=None):      # the same as in shaders/bird.frag, for looks
    def f(col, g, N, V, pos, L): return col
    return f
def pictures(name, plum):
    b, m = build.make(name, 0, "folded"); q = plum(b.q["scale"]); sh = paint.Sheet(); paint.body(sh, b, q); paint.quills(sh, b, q); paint.eye(sh, q); paint.horn(sh, b, q); paint.sheets(sh, b, q, None, None); t = sh.done(); paint.flat(sh, t, b, m); t["under"] = q.under; return b, m, t, q
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/birds")
def mesh():
    import struct; from shape import Bird, B, KIND; st = lambda s: struct.pack("B", len(s)) + s.encode(); kin = dict(PLUMS, squirrel=squirrel.PLUMS); shapes = list(kin); H = b"BRD1" + struct.pack("<ii", len(shapes), sum(len(p) for p in kin.values())); V, I, nv, ni = [], b"", 0, 0
    for n in shapes:
        sq = n == "squirrel"; b = None if sq else Bird(S[n]); J = (squirrel.J if sq else b.joints()) / 1000; H += st(n) + struct.pack("<f", .30 if sq else b.length()) + J.astype("<f4").tobytes(); tri = []
        for lod in range(4):
            P = squirrel.pieces(lod) if sq else build.pieces(b, lod); c = [len(p["f"]) * 3 for p in P]; H += struct.pack("<4I", ni, *c); tri.append((c[0] + c[1]) // 3); tri.append((c[1] + c[2]) // 3)
            for p in P:
                m = len(p["p"]); assert m < 65535; I += struct.pack("<HI", 0xffff, nv) + p["f"].astype("<u2").tobytes(); ni += p["f"].size; q = np.zeros(m, np.dtype([("p", "<i2", 4), ("n", "<u4"), ("uv", "<u2", 2), ("b", "u1", 4), ("w", "u1", 4)])); q["p"][:, :3] = np.clip(np.round(p["p"] * 50), -32767, 32767); q["p"][:, 3] = p["k"][:, 0].astype(int) * 256 + np.clip(p["k"][:, 1] * 255, 0, 255).astype(int); N = np.clip(np.round(p["n"] * 511), -511, 511).astype(np.int64) & 1023; q["n"] = N[:, 0] | N[:, 1] << 10 | N[:, 2] << 20; q["uv"] = np.clip(np.round(p["uv"] * 65535), 0, 65535); q["b"] = p["b"]; w = np.floor(p["w"] * 255 + .5).astype(int); w[:, 0] += 255 - w.sum(1); q["w"] = w; V.append(q.tobytes()); nv += m
        print(n, "triangles sitting, flying for four distances", tri)
    for k, n in enumerate(shapes):
        for pn, pl in kin[n]: H += struct.pack("<i", k) + st(pn) + struct.pack("<i4f", pl.irid, *pl.under)
    import zlib; D = H[4:] + struct.pack("<II", nv, ni) + b"".join(V) + I; W = open(OUT + "/birds.bin.new", "wb"); W.write(b"BRDZ" + struct.pack("<I", len(D)) + zlib.compress(D, 9)); W.close(); os.replace(OUT + "/birds.bin.new", OUT + "/birds.bin"); print(nv, "corners", ni // 3, "triangles", os.path.getsize(OUT + "/birds.bin"))
SHARE = ("pigeon", "sparrow", "starling", "cardinal", "yellow", "squirrel")
def put(path, im, ql):      # beside the old one, then over its name: work trees may share the file itself (hard links)
    ok, b = cv2.imencode(".jpg", im, [cv2.IMWRITE_JPEG_QUALITY, ql, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); assert ok, path; new = "%s.new%d" % (path, os.getpid())
    with open(new, "wb") as f: f.write(b.tobytes())
    os.replace(new, path)
def save(name, pn, first):
    b, m, t, q = (0, 0, squirrel.pictures(dict(squirrel.PLUMS)[pn]), 0) if name == "squirrel" else pictures(name, dict(PLUMS[name])[pn]); srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); f = OUT + "/" + name; J = lambda path, im, ql: put(path, im, ql); J(f + "_" + pn + "_c.jpg", (np.clip(srgb(np.clip(t["c"], 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], 76)
    if name == "squirrel": t["gloss"] = t["mask"] / 255.
    h = t["mask"].copy(); skin = np.zeros_like(h, bool)
    for r in [BODY] + [CELL[k] for k in ("BILL", "EYE", "LID", "LEG", "OVER", "OVER2", "UNDER")]: skin[r[1]:r[3], r[0]:r[2]] = 1
    h[skin] = (t["gloss"] * 255)[skin].astype(np.uint8); q8 = J(OUT + "/.%s_%s.jpg" % (name, pn), h, 60); src, own, all_ = OUT + "/.%s_%s.jpg" % (name, pn), f + "_" + pn + "_h.jpg", f + "_h.jpg"      # plumages with the same outlines share one mask
    if first: os.replace(src, all_)
    elif name in SHARE and pn != "pied": os.remove(src)
    else: os.replace(src, own)
    if first: J(f + "_n.jpg", np.stack([t["rough"] * 255, t["n"][..., 1] * 127.5 + 127.5, t["n"][..., 0] * 127.5 + 127.5], -1).round().clip(0, 255).astype(np.uint8), 45 if name == "squirrel" else 72)
if __name__ == "__main__":
    if sys.argv[1] == "cook":      # cook [mesh | species ...]
        from concurrent.futures import ProcessPoolExecutor as Pool; os.makedirs(OUT, exist_ok=True); mesh(); want = sys.argv[2:] or list(PLUMS) + ["squirrel"]; jobs = [(n, p[0], k == 0) for n in want if n in PLUMS or n == "squirrel" for k, p in enumerate(dict(PLUMS, squirrel=squirrel.PLUMS)[n])]
        with Pool(int(os.environ.get("JOBS", 3))) as P: [f.result() for f in [P.submit(save, *j) for j in jobs]]
        print(sum(os.path.getsize(OUT + "/" + f) for f in os.listdir(OUT)) / 1e6, "MB"); sys.exit()
    if sys.argv[1] == "beside":      # beside OUT.jpg species/plumage PHOTO H x0 z0 x1 z1 [flip]: the same bird at the same size as in the photograph its outline was read from
        n, p = sys.argv[3].split("/"); b, m, t, q = pictures(n, dict(PLUMS[n])[p]); H = int(sys.argv[5]); x0, z0, x1, z1 = map(int, sys.argv[6:10]); im = cv2.imread(sys.argv[4]); im = cv2.resize(im, None, fx=H / im.shape[0], fy=H / im.shape[0], interpolation=cv2.INTER_CUBIC); im = im[:, ::-1] if "flip" in sys.argv else im; im = im[z0:z1, x0:x1]; c = b.mm([(x0 + x1) / 2, (z0 + z1) / 2]); r = look.picture(m, t, (180, 0), at=[c[0], 0, c[1]], wide=(x1 - x0) / b.q["scale"], W=x1 - x0, H=z1 - z0); cv2.imwrite(sys.argv[2], np.hstack([im, r[..., ::-1]]), [1, 92]); sys.exit()
    if sys.argv[1] == "look":
        rows = []
        for a in sys.argv[3:]:
            n, p = a.split("/"); b, m, t, q = pictures(n, dict(PLUMS[n])[p]); d = np.ptp(m["p"], 0).max(); cv2.imwrite(sys.argv[2][:-4] + "_" + n + p + "_t.jpg", (np.clip(t["c"], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]); hd = b.mm(b.q["eye"]); _, o = build.make(n, 0, "open")
            r = [look.picture(m, t, (0, 5), wide=d * 1.12, W=900, H=680), look.picture(m, t, (8, 6), at=[hd[0] - d * .02, 0, hd[1] - d * .04], wide=d * .34, W=700, H=680), look.picture(m, t, (55, 25), wide=d * 1.0, W=700, H=680)]; rows.append(np.hstack(r)); r = [look.picture(m, t, (-25, 55), wide=d * 1.1, W=700, H=560), look.picture(m, t, (90, 8), wide=d * .9, W=500, H=560), look.picture(o, t, (10, 70), wide=np.ptp(o["p"], 0).max() * 1.05, W=1100, H=560)]; rows.append(np.hstack(r))
        cv2.imwrite(sys.argv[2], np.vstack(rows)[..., ::-1], [1, 90])
