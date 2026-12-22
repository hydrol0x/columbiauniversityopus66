"""Street-name blades, one model per street, plus the bare pole: blender -b --python tools/blender/streetsigns.py -- assets/models"""
import os, sys, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx
from street_nyc import *
ABBR = [("Avenue", "Av"), ("Street", "St"), ("Drive", "Dr"), ("Place", "Pl"), ("West ", "W "), ("Saint ", "St ")]
f = json.load(open(os.path.join(mx.ROOT, "assets/world/features.json"))); T = {}
def pole():
    b = B(42); b.cyl(.0365, 0, 3.02, 12, GAL); b.lathe([(.0365, 0), (.06, 0), (.06, .02), (.045, .06), (.0365, .07)], 12, GAL); b.box((-.05, -.05, 3.0), (.05, .05, 3.05), GAL, .008); b.box((-.03, -.03, 3.28), (.03, .03, 3.32), GAL, .006); return b
T["street_pole"] = dict(fn=pole, dist=(30, 80, 260))
for r in f["roads"]:
    n = r[0]
    if not n or not any(abs(p[0]) < 700 and abs(p[1]) < 850 for p in r[4]): continue
    s = n
    for a, b_ in ABBR: s = s.replace(a, b_)
    s = re.sub(r"(\d+)(st|nd|rd|th)\b", r"\1", s); T["blade_" + re.sub(r"[^a-z0-9]+", "_", n.lower())] = dict(fn=(lambda s=s: (lambda b: (blade(b, s, max(.62, .085 * len(s) + .16), .23), b)[1])(B(42))), dist=(30, 90, 260), collide=False)
if __name__ == "__main__": run(T)
