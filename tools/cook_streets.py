#!/usr/bin/env python3
"""Streets beyond the detailed blocks, for the far city: middle lines with their widths.

  cook_streets.py RAWDIR OUTDIR
RAWDIR/st*.json is the city's street centre line (NYC Open Data inkn-q76z). Writes skyroad.pak: one record of 28 bytes a straight piece (see struct Road in src/skyline.cpp).
"""
import sys, os, json, math, glob, struct, zlib, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frame import ll2loc, FT
RAW, OUT = sys.argv[1:3]; S = []
for f in sorted(glob.glob(f"{RAW}/st*.json")):
    for r in json.load(open(f)):
        t = r.get("rw_type"); w = float(r.get("streetwidth") or 0) * FT
        if t not in ("1", "2", "3", "9") or w < 4 or r.get("status") not in ("2", None): continue
        if t in ("2", "3", "9") and (r.get("from_level_code") != "13" or r.get("to_level_code") != "13"): continue      # what runs on bridges is left out
        for l in r["the_geom"]["coordinates"]:
            p = [tuple(ll2loc(*q[:2])) for q in l]; p = [p[0]] + [b for a, b in zip(p, p[1:]) if math.dist(a, b) > .5]
            if len(p) > 1 and min(math.hypot(*q) for q in p) < 3700: S.append(dict(p=p, w=w, t=t, n=r.get("street_name") or "", d=r.get("trafdir"), lanes=int(float(r.get("number_travel_lanes") or 1))))
key = lambda q: (round(q[0] / 1.5), round(q[1] / 1.5)); N = collections.defaultdict(list)
for i, s in enumerate(S): N[key(s["p"][0])].append((i, s["p"][0], s["p"][1])); N[key(s["p"][-1])].append((i, s["p"][-1], s["p"][-2]))
def ang(a, b): return math.atan2(b[1] - a[1], b[0] - a[0])
def cross(i, at, nxt):      # half the width of the widest street that crosses here
    a = ang(at, nxt); w = [S[j]["w"] / 2 for j, p, q in N[key(at)] if j != i and abs(math.sin(ang(p, q) - a)) > .45]; return max(w, default=0)
# carriageways that run side by side have something green between them
mid = [((s["p"][0][0] + s["p"][-1][0]) / 2, (s["p"][0][1] + s["p"][-1][1]) / 2) for s in S]; by = collections.defaultdict(list)
for i, s in enumerate(S): by[s["n"]].append(i)
def median(i):
    s = S[i]; a = ang(s["p"][0], s["p"][-1]); u = (math.cos(a), math.sin(a)); out = [0, 0]
    if s["d"] not in ("FT", "TF"): return out
    for j in by[s["n"]]:
        q = S[j]
        if j == i or q["d"] not in ("FT", "TF") or abs(math.sin(ang(q["p"][0], q["p"][-1]) - a)) > .15: continue
        d = (mid[j][0] - mid[i][0], mid[j][1] - mid[i][1]); al = d[0] * u[0] + d[1] * u[1]; ac = -d[0] * u[1] + d[1] * u[0]; g = abs(ac) - s["w"] / 2 - q["w"] / 2
        if abs(al) < 60 and 1 < g < 26: k = 0 if ac > 0 else 1; out[k] = max(out[k], g / 2)
    return out
R = []; q4 = lambda x: int(min(255, max(0, round(x * 4))))
for i, s in enumerate(S):
    L = sum(math.dist(a, b) for a, b in zip(s["p"], s["p"][1:])); m = median(i); kind = 2 if s["t"] in ("2", "9") else 1 if s["w"] > 14.5 or any(m) or abs(math.sin(ang(s["p"][0], s["p"][-1]))) > .85 and s["w"] > 11.5 else 0
    n = len(s["p"]) - 1
    for k in range(n):
        a, b = s["p"][k], s["p"][k + 1]; c0 = cross(i, a, b) if k == 0 else 0; c1 = cross(i, b, a) if k == n - 1 else 0; side = .6 if kind == 2 else 6 if kind else 4.2
        R.append(struct.pack("<4f8B4x", a[0], a[1], b[0], b[1], q4(s["w"] / 2), kind | (s["d"] == "TW") << 2 | (m[0] > 0) << 3 | (m[1] > 0) << 4, q4(c0), q4(c1), q4(m[0] or side), q4(m[1] or side), min(255, s["lanes"]), i & 255))
raw = b"".join(R); a = np.frombuffer(raw, np.uint8).reshape(-1, 28).T; z = zlib.compress(np.diff(a, axis=1, prepend=np.uint8(0)).astype(np.uint8).tobytes(), 9)
open(f"{OUT}/skyroad.pak", "wb").write(b"SKR1" + struct.pack("<III", len(raw), 28, len(z)) + z); print(len(S), "streets", len(R), "pieces", len(z), "bytes", collections.Counter(r[17] & 31 for r in R))
