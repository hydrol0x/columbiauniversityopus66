"""Carved inscriptions as letter meshes: blender -b --python tools/blender/letters.py -- assets/models
The engine takes only place and size from them: src/area_lettering.cpp sets the words again from the outlines of tools/cook_type.py."""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mexport as mx
import glyphs
FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
# name: (lines, cap height, max width, line pitch, letter spacing, depth, material)
T = {
    "txt_journalism": (["JOURNALISM"], .60, 12, 1, 1.25, .015, "LIMESTONE"), "txt_philosophy": (["PHILOSOPHY"], .50, 9, 1, 1.25, .015, "LIMESTONE"), "txt_avery": (["AVERY LIBRARY"], .48, 9, 1, 1.2, .015, "LIMESTONE"),
    "txt_lerner": (["ALFRED LERNER HALL"], .32, 7, 1, 1.15, .04, "BRONZE"), "txt_stpauls": (["PRO    ECCLESIA    DEI"], .60, 8.5, 1, 1.12, .014, "LIMESTONE"),
    "txt_class1929": (["PRESENTED BY THE", "CLASS OF 1929"], .115, 2.5, .175, 1.35, .005, "PAINT"), "txt_grant": (["LET US HAVE PEACE"], .50, 7.5, 1, 1.15, .015, "LIMESTONE"),
    "txt_casa_south": (["“CHE LVME FIA TRA IL VERO E L’INTELLETTO” · DANTE"], .165, 9.55, 1, 1.22, .003, "LIMESTONE"),
    
    "txt_fu_tablet": (["FURNALD"], .300, 2.00, 1, 1.18, .010, "LIMESTONE"), "txt_fu_stabile": (["The Stabile", "Student Center"], .10, .98, .15, 1.0, .001, "PAINT"),
    "txt_pz_corner": (["PULITZER"], .11, .62, 1, 1.05, .002, "IRON"),
}
def make(name, spec):
    lines, cap, maxw, pitch, sp, depth, m = spec; mx.reset(); em = cap / .70; P = []
    for s in lines:                                                      # outlines are triangulated in glyphs.py: Blender's own fill smears Cinzel's H, E, A, K, N
        v, t, e = glyphs.text_mesh(s, FONT, sp, 3 if len(s) < 14 else 2 if len(s) < 40 else 1); v = v * em; P.append((v - (v.min(0) + v.max(0)) / 2, t, e))
    k = min(1, maxw / max(float(np.ptp(v[:, 0])) for v, _, _ in P)); n = len(P)
    o = glyphs.slab(name, [([(x * k, y * k + ((n - 1) / 2 - i) * pitch * (k if n == 1 else 1)) for x, y in v.tolist()], t, e) for i, (v, t, e) in enumerate(P)], 2 * depth); o.data.materials.append(mx.mat(m))
    mx.export(name, [o], lods=(1,), dist=(900 if cap > .4 else 220,), collide=False, shadow=False, ao=.05, ground=False)
only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else None
for n, s in T.items():
    if not only or n in only: make(n, s)
