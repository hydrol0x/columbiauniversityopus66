"""python3 tools/birds/cook.py look OUT.jpg species/plumage ...   a sheet of quick looks;   python3 tools/birds/cook.py cook   writes assets/birds"""
import sys, os, numpy as np, cv2
from shape import *; from species import S; from plumage import PLUMS; import build, paint, look
def irid(kind, u=None):      # the same as in shaders/bird.frag, for looks
    def f(col, g, N, V, pos, L): return col
    return f
def pictures(name, plum):
    b, m = build.make(name, 0, "folded"); q = plum(b.q["scale"]); sh = paint.Sheet(); paint.body(sh, b, q); paint.quills(sh, b, q); paint.eye(sh, q); paint.horn(sh, b, q); paint.sheets(sh, b, q, None, None); t = sh.done(); paint.flat(sh, t, b, m); t["under"] = q.under; return b, m, t, q
if __name__ == "__main__":
    if sys.argv[1] == "look":
        rows = []
        for a in sys.argv[3:]:
            n, p = a.split("/"); b, m, t, q = pictures(n, dict(PLUMS[n])[p]); d = np.ptp(m["p"], 0).max(); cv2.imwrite(sys.argv[2][:-4] + "_" + n + p + "_t.jpg", (np.clip(t["c"], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[..., ::-1]); hd = b.mm(b.q["eye"]); _, o = build.make(n, 0, "open")
            r = [look.picture(m, t, (0, 5), wide=d * 1.12, W=900, H=680), look.picture(m, t, (8, 6), at=[hd[0] - d * .02, 0, hd[1] - d * .04], wide=d * .34, W=700, H=680), look.picture(m, t, (55, 25), wide=d * 1.0, W=700, H=680)]; rows.append(np.hstack(r)); r = [look.picture(m, t, (-25, 55), wide=d * 1.1, W=700, H=560), look.picture(m, t, (90, 8), wide=d * .9, W=500, H=560), look.picture(o, t, (10, 70), wide=np.ptp(o["p"], 0).max() * 1.05, W=1100, H=560)]; rows.append(np.hstack(r))
        cv2.imwrite(sys.argv[2], np.vstack(rows)[..., ::-1], [1, 90])
