"""Lettering of Jerome Greene Hall (Law School):  blender -b --python tools/blender/b_law.py -- assets/models
Two signs on the corner block of Amsterdam Avenue and 116th Street, the name over the street entrance and the library sign beside the plaza doors.
Widths are counted in the stone panels and fins next to them in the reference films."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mexport as mx, glyphs
F = os.path.join(mx.ROOT, "tools/fonts")
def name(key, rows, font, sp, width, cap, pitch, depth, m, dist):
    P = []; T = [glyphs.text_mesh(t, os.path.join(F, font), sp, 2) for t in rows]; k = width / max(float(v[:, 0].max() - v[:, 0].min()) for v, _, _ in T)
    for i, (v, t, e) in enumerate(T):
        lo, hi = v.min(0), v.max(0); q = (v - (lo + hi) / 2) * [k, cap / (hi[1] - lo[1])]; q[:, 1] += ((len(rows) - 1) / 2 - i) * pitch; P.append((q.tolist(), t, e))
    mx.reset(); o = glyphs.slab(key, P, depth); o.data.materials.append(mx.mat(*m)); mx.export(key, [o], lods=(1,), dist=(dist,), collide=False, shadow=False, ao=0, ground=False)
name("txt_law_school", ["COLUMBIA", "LAW SCHOOL"], "Cinzel-SemiBold.ttf", 1.08, 1.36, .15, .27, .018, ("SASH", (232, 228, 214)), 90)
name("txt_law_greene", ["JEROME L.", "GREENE HALL"], "Oswald-Medium.ttf", 1.16, 1.36, .15, .27, .018, ("SASH", (232, 228, 214)), 90)
name("txt_law_door", ["JEROME GREENE HALL"], "Oswald-Medium.ttf", 1.2, 3.3, .20, .3, .03, ("SASH", (88, 128, 116)), 90)
name("txt_law_library", ["ARTHUR W. DIAMOND LAW LIBRARY"], "Oswald-Medium.ttf", 1.1, 2.15, .10, .2, .008, ("SASH", (34, 36, 44)), 60)
