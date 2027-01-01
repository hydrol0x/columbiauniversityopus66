#!/usr/bin/env python3
"""python3 tools/level_joins.py [--even] [--write]      Where the campus' own paving meets the city's pavement at a gate, both lie level.
The heights of the campus come from its survey, those of the pavements from the streets; at the gates they missed each other by 3 to 20 cm, and the engine closed the difference with a
stone riser: every gate stood on a little platform. Here the campus' side is bent towards the pavement within a few metres of the join. Run again, it finds nothing left to do.
Called by tools/lay_walks.sh after the paving has been written. --even: only the corners at the gates and the humps, without bending anything (on ground that is bent already)."""
import os, struct, sys, numpy as np
FILE, FLOORS = "assets/world/ground.bin", "assets/world/floors.txt"
# the join from A to B, a point on the campus' side, how far the paving is bent, the highest difference that counts as a miss
JOINS = [((-125.46, -89), (-116.6, -89), (-121, -95), 6, .16), ((-125.46, -120), (-118.9, -120), (-121, -114), 9, .45), ((-118.9, -121.2), (-118.9, -120), (-117, -120.6), 9, .45),
         ((117.0, -89), (124, -89), (120, -95), 6, .16), ((-118.9, -198.6), (-118.9, -187.4), (-116, -193), 5, .20), ((-118.9, -187.4), (-116.9, -187.4), (-118, -190), 3, .20),
         ((41.4, -262), (55, -262), (47, -260), 2.6, .20)]
WALK = (-118.9, -121.25, -100, -119.9)      # the walk's own paving goes on past the line of the south join, up to the wall of Journalism: it is bent with the rest
SKIP = {"road", "curb", "crosswalk", "paint", "median", "water"}
def load(path):
    b = open(path, "rb").read(); n, = struct.unpack_from("<i", b, 0); o = 4; L = []
    for _ in range(n): k = b[o]; nm = b[o + 1:o + 1 + k].decode(); o += 1 + k; t, = struct.unpack_from("<i", b, o); o += 4; L.append([nm, np.frombuffer(b, "<f4", t * 9, o).reshape(-1, 3, 3).copy()]); o += 36 * t
    return L, b[o:]
def store(path, L, rest):
    with open(path + ".new", "wb") as f:
        f.write(struct.pack("<i", len(L)))
        for nm, a in L: s = nm.encode(); f.write(struct.pack("<B", len(s)) + s + struct.pack("<i", len(a)) + a.astype("<f4").tobytes())
        f.write(rest)
    os.replace(path + ".new", path)
def heights(T, x, y):
    A, B, C = T[:, 0], T[:, 1], T[:, 2]; d = (B[:, 1] - C[:, 1]) * (A[:, 0] - C[:, 0]) + (C[:, 0] - B[:, 0]) * (A[:, 1] - C[:, 1]); ok = abs(d) > 1e-7; d = np.where(ok, d, 1)
    u = ((B[:, 1] - C[:, 1]) * (x - C[:, 0]) + (C[:, 0] - B[:, 0]) * (y - C[:, 1])) / d; v = ((C[:, 1] - A[:, 1]) * (x - C[:, 0]) + (A[:, 0] - C[:, 0]) * (y - C[:, 1])) / d
    m = ok & (u >= -1e-3) & (v >= -1e-3) & (u + v <= 1.001); return u[m] * A[m, 2] + v[m] * B[m, 2] + (1 - u[m] - v[m]) * C[m, 2]
def conform(L, a, t, ln, R):
    """Along an edge that two pieces share each has corners of its own; bent, they would part there. So every triangle round the join gets a corner wherever a neighbour has one."""
    r = R + 6; c0 = a + t * ln / 2; P = np.concatenate([q[:, :, :2].reshape(-1, 2) for nm, q in L if nm not in SKIP and len(q)]); P = np.unique(P[(abs(P - c0) < ln / 2 + r).all(1)].round(3), axis=0).astype(float)
    for e in L:
        nm, q = e
        if nm in SKIP or not len(q): continue
        near = np.where((q[:, :, :2].min(1) < c0 + ln / 2 + R).all(1) & (q[:, :, :2].max(1) > c0 - ln / 2 - R).all(1))[0]; new, gone = [], []
        for i in near:
            ring, more = [], False
            for k in range(3):
                A, B = q[i][k].astype(float), q[i][(k + 1) % 3].astype(float); d = B[:2] - A[:2]; l = np.hypot(*d); ring.append(A)
                if l < .05: continue
                w = P - A[:2]; al = w @ d / l; on = (abs(w @ np.array([-d[1], d[0]]) / l) < .006) & (al > .02) & (al < l - .02)
                for s in np.unique((al[on] / l).round(4)): ring.append(np.array([*P[on][np.argmin(abs(al[on] / l - s))], A[2] + (B[2] - A[2]) * s])); more = True
            if not more: continue
            m = q[i].mean(0); gone.append(i); new += [np.array([u, v, m]) for u, v in zip(ring, ring[1:] + ring[:1])]
        if gone: e[1] = np.concatenate([np.delete(q, gone, 0), np.array(new, np.float32)])
HARD = {"brick", "sidewalk", "concrete", "plaza", "aggregate", "hex", "greywalk", "panel", "bluestone", "flagstone", "deckbrick", "pupinpav"}
CORNERS = [(-120.6, -125, -112, -117.4), (-120.6, -189.4, -115.2, -185.2)]      # where three pavings meet beside a gate, each with a height of its own at the same corner (up to 14 cm apart: slits and a pit)
def even(L):
    """Lumps that the bending left: at one corner every paving has one height, and a corner with paving all round it lies in the plane of its neighbours (there were humps of 3 to 11 cm on half a metre of brick)."""
    import collections
    at = collections.defaultdict(list); hard = [q for nm, q in L if nm in HARD and len(q)]
    for h, q in enumerate(hard):
        for i in np.where((q[:, :, 0].min(1) > -160) & (q[:, :, 0].max(1) < 160) & (q[:, :, 1].min(1) > -300) & (q[:, :, 1].max(1) < 230))[0]:
            for k in range(3): at[(round(float(q[i, k, 0]), 2), round(float(q[i, k, 1]), 2))].append((h, i, k))
    z = lambda c: float(hard[c[0]][c[1], c[2], 2]); welded = ironed = 0; most = 0; mine = lambda p: any(b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3] for b in CORNERS)
    for p, C in at.items():
        if not mine(p): continue
        Z = np.array([z(c) for c in C]); u = np.sort(Z); cut = np.where(np.diff(u) > .6)[0]; low = float(np.median(u[:cut[0] + 1] if len(cut) else u)); near = abs(Z - low) < .6      # floors of houses lie a storey higher
        if near.sum() < 2 or np.ptp(Z[near]) < .0015: continue
        good = Z[near & (abs(Z - low) < .16)]; v = (good.min() + good.max()) / 2
        for c, ok in zip(C, near):
            if ok: hard[c[0]][c[1], c[2], 2] = v
        welded += 1
    for turn in range(4):
        for p, C in at.items():
            ring, whole, Z = [], 0, [z(c) for c in C]
            if len(C) < 3 or max(Z) - min(Z) > .004: continue
            for h, i, k in C:
                t = hard[h][i].astype(float); a, b = t[(k + 1) % 3], t[(k + 2) % 3]; u, w = a[:2] - t[k][:2], b[:2] - t[k][:2]; whole += abs(np.arctan2(u[0] * w[1] - u[1] * w[0], u @ w)); ring += [a, b]
            if abs(whole - 2 * np.pi) > .03: continue
            R = np.array(ring); d = np.hypot(R[:, 0] - p[0], R[:, 1] - p[1])
            if d.max() > 2.4 or d.min() > 1.2 or d.min() < .01: continue
            M = np.c_[R[:, :2] - p, np.ones(len(R))]; f = np.linalg.lstsq(M / d[:, None], R[:, 2] / d, rcond=None)[0]; e = f[2] - Z[0]      # the near ones count for more
            if abs(e) < .012 or abs(M @ f - R[:, 2]).max() > abs(e) * .55: continue      # the crest of a ramp is no hump: its neighbours lie in no plane
            most = max(most, abs(e)); ironed += 1
            for h, i, k in C: hard[h][i, k, 2] += e
    print("corners brought together: %d; humps and pits laid level: %d (up to %.3f m)" % (welded, ironed, most))
def fillers(L):
    """assets/world/floors.txt closes bare spots of earth with floors as high as the ground beside them was; where that ground has been lowered they would stand up as blocks."""
    T = np.concatenate([q for nm, q in L if nm not in SKIP and len(q)]); keep, gone = [], 0
    for ln in open(FLOORS):
        w = ln.split(); face = w[:1] == ["w"]
        try: v = [float(k) for k in w[1 if face else 0:]]
        except ValueError: v = []
        if len(v) >= 8:
            x, y = (v[0] + v[2]) / 2, (v[1] + v[3]) / 2
            for a, b, inside, R, most in JOINS:
                if min(a[0], b[0]) - R < x < max(a[0], b[0]) + R and min(a[1], b[1]) - R < y < max(a[1], b[1]) + R:
                    P = [(v[0] + (v[2] - v[0]) * i, v[1] + (v[3] - v[1]) * j) for i in (.1, .5, .9) for j in (.1, .5, .9)]; P = [(px + v[4] * o, py + v[5] * o) for px, py in P[::3 if v[4] == 0 else 1] for o in (-.06, .06)] if face else P; near = T[(abs(T.mean(1)[:, 0] - x) < 15) & (abs(T.mean(1)[:, 1] - y) < 15)]
                    z = min(v[6:8] if face else v[4:8]); over = [z - h.max() for h in (heights(near, *p) for p in P) if len(h)]
                    if len(over) >= (3 if face else 5) and max(over) > .02 and (min if face else max)(over) < 1: gone += 1; break
            else: keep.append(ln)
        else: keep.append(ln)
    print("fillers that stood up:", gone); return keep
def main():
    L, rest = load(FILE)
    for turn in range(0 if "--even" in sys.argv else 3): print("turn", turn + 1); bend(L, not turn)      # --even: only the lumps
    even(L); F = fillers(L)
    if "--write" in sys.argv:
        store(FILE, L, rest)
        with open(FLOORS + ".new", "w") as f: f.writelines(F)
        os.replace(FLOORS + ".new", FLOORS)
def bend(L, first):
    moved = 0
    for a, b, inside, R, most in JOINS:
        a, b = np.array(a, float), np.array(b, float); ln = np.hypot(*(b - a)); t = (b - a) / ln; n = np.array([-t[1], t[0]]); n *= np.sign(np.dot(np.array(inside) - a, n)); far = R + 14; conform(L, a, t, ln, R) if first else None
        near = np.concatenate([q[(abs(q[:, :, 0].mean(1) - a[0]) < far + ln) & (abs(q[:, :, 1].mean(1) - a[1]) < far + ln)] for nm, q in L if nm not in SKIP]); s = np.linspace(.06, ln - .06, max(4, int(ln / .4))); S, D = [], []
        for k in s:
            p = a + t * k; o, i = heights(near, *(p - n * .03)), heights(near, *(p + n * .03))
            if len(o) and len(i):
                d = float(np.median(o) - np.median(i))
                if abs(d) < most: S.append(k); D.append(d)
        if not D: print("no paving on both sides", a, b); continue
        print("(%.1f, %.1f) to (%.1f, %.1f): off by %.3f .. %.3f m" % (*a, *b, min(D), max(D))); S, D = np.array(S), np.array(D)
        if max(abs(D)) < .004: continue
        for nm, q in L:
            if nm in SKIP: continue
            g = q[:, :, :2].mean(1); c = g - a; own = (g[:, 0] > WALK[0]) & (g[:, 0] < WALK[2]) & (g[:, 1] > WALK[1]) & (g[:, 1] < WALK[3]); m = ((c @ n > 0) | own) & (c @ n < far) & (c @ t > -far) & (c @ t < ln + far)
            if not m.any(): continue
            p = q[m][:, :, :2] - a; al, of = p @ t, p @ n; of = np.where(own[m][:, None], abs(of), of); w = np.hypot(np.maximum(of, 0), np.maximum(np.maximum(-al, al - ln), 0)) / R; f = np.clip(1 - w, 0, 1); f = f * f * (3 - 2 * f)
            f = np.where(of < -.25, 0, f); dz = f * np.interp(al, S, D); q[np.where(m)[0], :, 2] += dz.astype(np.float32); moved += int((abs(dz) > 5e-4).sum())
    print("corners moved:", moved)
if __name__ == "__main__": main()
