"""What MakeHuman's shape targets cannot do to a face, by smooth shifts of the base mesh. Places in metres as in base.npz: x ahead, y to the left, z up."""
import numpy as np
up = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); hump = lambda x, w: np.exp(-(x / w) ** 2)
BALL, IRIS = .012, .00585      # radius of an eye and of its iris (24 and 11.7 mm across)
def depth(r): b = .009; return np.where(r < b, BALL - np.sqrt(np.maximum(BALL ** 2 - np.minimum(r, b) ** 2, 0)), BALL - np.sqrt(BALL ** 2 - b * b) + (r - b) * b / np.sqrt(BALL ** 2 - b * b))      # how far the front of the eye falls back beside its middle: a ball of 24 mm; towards the corners it goes on straight, there the pink skin of the socket lies on it
def opening(v, tri, e, pole, y=0.):
    """heights over the middle of the eye e at which the lids begin, seen from the front along y from it"""
    z = np.arange(-.012, .012, .0002); p = np.stack([np.full(len(z), e[1] + y), e[2] + z], 1); best = np.full(len(z), -9.); a, b, c = (v[tri[:, k]] for k in range(3)); d = (b[:, 1] - a[:, 1]) * (c[:, 2] - a[:, 2]) - (c[:, 1] - a[:, 1]) * (b[:, 2] - a[:, 2]); ok = np.abs(d) > 1e-13
    for i, q in enumerate(p):
        s = ((q[0] - a[:, 1]) * (c[:, 2] - a[:, 2]) - (c[:, 1] - a[:, 1]) * (q[1] - a[:, 2])) / np.where(ok, d, 1); t = ((b[:, 1] - a[:, 1]) * (q[1] - a[:, 2]) - (q[0] - a[:, 1]) * (b[:, 2] - a[:, 2])) / np.where(ok, d, 1); m = ok & (s >= 0) & (t >= 0) & (s + t <= 1)
        if m.any(): best[i] = (a[m, 0] + s[m] * (b[m, 0] - a[m, 0]) + t[m] * (c[m, 0] - a[m, 0])).max()
    free = best < pole - depth(np.hypot(y, z)); mid = np.argmin(np.abs(z)); lo = hi = mid
    while lo > 0 and free[lo - 1]: lo -= 1
    while hi < len(z) - 1 and free[hi + 1]: hi += 1
    return z[lo], z[hi]
def face(v, tri, body, balls, k):
    """v: all points of the base mesh (changed in place), tri: triangles of the body, body: its points, balls: points of the two eyes, k: shares, see cast.json"""
    s = np.where(v[:, 1] < 0, -1., 1.); B = v[balls[0]]; e = (B.max(0) + B.min(0)) / 2; pole = B[:, 0].max(); R = (B[:, 1].max() - B[:, 1].min()) / 2; Y = lambda: np.abs(v[:, 1])
    on = np.zeros(len(v), bool); on[body] = True
    # the jaw: narrower at its corners, the throat stays; k['jaw']: share of its width
    z0 = v[on & (Y() < .002) & (v[:, 0] > e[0]) & (v[:, 2] < e[2] - .05) & (v[:, 2] > e[2] - .14)]; q = z0[(z0[:, 2] < e[2] - .085)]; chin = q[q[:, 0] > q[:, 0].max() - .012][:, 2].min(); low = up(chin - .030, chin + .008, v[:, 2]) * up(e[2] - .018, e[2] - .062, v[:, 2]) * up(.018, .045, Y()) * on; v[:, 1] *= 1 - k.get('jaw', 0) * low
    # wings of the nose wider, its ridge round: a flat facet of the coarse mesh is smoothed away
    nose = v[on & (Y() < .002) & (np.abs(v[:, 2] - e[2] + .032) < .016)]; t = nose[np.argmax(nose[:, 0])]; w = hump(v[:, 2] - t[2] + .002, .011) * up(t[0] - .034, t[0] - .022, v[:, 0]) * up(.026, .017, Y()) * on; v[:, 1] *= 1 + k.get('wings', 0) * w; w = hump(v[:, 2] - t[2], .008) * up(t[0] - .014, t[0] - .004, v[:, 0]) * on; v[:, 1] *= 1 + k.get('tip', 0) * w; v[:, 0] -= k.get('tip', 0) * .004 * w * hump(v[:, 1], .005)
    w = (Y() < .011) & (v[:, 2] > t[2] - .003) & (v[:, 2] < e[2] + .012) & (v[:, 0] > t[0] - .030) & on; near = {i: set() for i in np.flatnonzero(w)}
    for q in tri:
        for i in q:
            if i in near: near[i].update(q)
    for _ in range(int(k.get('smooth', 0))): m = {i: v[sorted(n - {i})].mean(0) for i, n in near.items()}; [v.__setitem__(i, v[i] * .55 + p * .45) for i, p in m.items()]
    # the lips closed, their line bowed: down under the notch, up beside it, the corners a little up
    lip = on & (Y() < .030) & (v[:, 0] > e[0] + .008) & (v[:, 2] < t[2] - .015) & (v[:, 2] > t[2] - .055); zs = k.get('seam'); mid = v[lip & (Y() < .001)]; mid = mid[np.argsort(mid[:, 2])]; f_ = mid[mid[:, 0] > mid[:, 0].max() - .022]; seam = f_[np.argmin(np.where((f_[:, 2] > t[2] - .045) & (f_[:, 2] < t[2] - .022), f_[:, 0], 9))][2]; dz = v[:, 2] - seam
    c = Y() / .025; bow = -.0011 * hump(Y(), .0050) + .0010 * hump(Y() - .0095, .0060) - .0004 * hump(Y() - .020, .005) + .0012 * hump(Y() - .027, .006); v[:, 2] += k.get('bow', 0) * bow * hump(dz, .010) * lip; shut = k.get('shut', 0) * up(1.30, 1.05, c) * lip; v[:, 2] += shut * (.0010 * up(.0006, -.0006, dz) * up(-.012, -.004, dz) - .0005 * up(-.0006, .0006, dz) * up(.010, .004, dz))
    # eyes: balls of 24 mm instead of 32, lids laid on them; the upper lid covers a little of the iris, the lower one touches it
    for side, ids in ((1, balls[0]), (-1, balls[1])):
        c = np.array([e[0], side * e[1], e[2]]); d = v - c; r = np.hypot(d[:, 1], d[:, 2]); old = R - np.sqrt(np.maximum(R * R - np.minimum(r, .97 * R) ** 2, 0)); own = np.zeros(len(v), bool); own[ids] = True; front = own & (d[:, 0] > -.2 * R)
        lid = on & (v[:, 0] > c[0] - .012); v[:, 0] -= np.where(lid, (depth(np.minimum(r, .0145)) - R + np.sqrt(np.maximum(R * R - np.minimum(r, .0145) ** 2, 0))) * up(.026, .0145, r), 0)
        g = IRIS / k.get('iris', .0068); f = np.where(front, g + (1 - g) * up(.0065, .0135, r), 1.); v[:, 1:] = np.where(front[:, None], c[1:] + d[:, 1:] * f[:, None], v[:, 1:]); v[:, 0] = np.where(front, pole - .0002 - depth(r * f), v[:, 0])
        for _ in range(3):
            lo, hi = opening(v, tri, c, pole); want = k.get('lids', (-.0057, .0042)); d = v - c; m = lid * up(.022, .010, np.abs(d[:, 1])) * up(-.012, 0, v[:, 0] - c[0]); v[:, 2] += m * ((want[1] - hi) * hump(d[:, 2] - hi, .0055) * (d[:, 2] > 0) + (want[0] - lo) * hump(d[:, 2] - lo, .0055) * (d[:, 2] <= 0))
        print('lids', side, [round(1000 * float(q), 1) for y in (-.008, 0, .008) for q in opening(v, tri, c, pole, y)])
    print('chin %.4f seam %.4f tip' % (chin, seam), t.round(4)); return v
