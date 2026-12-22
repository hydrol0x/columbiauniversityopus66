"""Dodge Hall and Miller Theatre: name letters. blender -b --python tools/blender/b_dodge.py -- assets/models
Each model is a flat group of letters, front towards -Y, origin in the middle of the group. A line is (text, cap height, x, z, length to fit, font)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mexport as mx, glyphs
SERIF, SANS = "Cinzel-SemiBold.ttf", "Oswald-Medium.ttf"; INK = ("PAINT", (30, 28, 28)); WHITE = ("FABRIC", (255, 255, 255))
# name: (lines, turned a quarter clockwise, depth, material, view distance)
T = {
    "txt_dg_dodge": ([("DODGE HALL", .27, 0, 0, 2.9, SERIF)], False, .02, INK, 90),
    "txt_dg_miller": ([("MILLER THEATRE", .165, 0, 0, 1.80, SERIF)], False, .004, INK, 90),
    "txt_dg_arts": ([("COLUMBIA UNIVERSITY", .20, 0, .16, 2.70, SANS), ("SCHOOL OF THE ARTS   MILLER THEATRE", .115, 0, -.13, 2.84, SANS)], False, .018, INK, 90),
    "txt_dg_banner": ([("MILLER THEATRE", .215, 0, .37, 2.72, SANS), ("COLUMBIA UNIVERSITY", .150, 0, .08, 2.72, SANS), ("SCHOOL OF THE ARTS", .105, 0, -.15, 2.55, SANS)], True, .001, WHITE, 90),
}
for name, (lines, turn, depth, m, dist) in T.items():
    mx.reset(); P = []
    for s, cap, x0, z0, W, font in lines:
        v, t, e = glyphs.text_mesh(s, os.path.join(mx.ROOT, "tools/fonts", font), 1.12 if font == SANS else 1.06, 2); lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [W, cap] / (hi - lo) + [x0, z0]; P.append((np.stack([q[:, 1], -q[:, 0]], 1) if turn else q, t, e))
    o = glyphs.slab(name, P, depth); o.data.materials.append(mx.mat(*m)); mx.export(name, [o], lods=(1,), dist=(dist,), collide=False, shadow=False, ao=0, ground=False)
