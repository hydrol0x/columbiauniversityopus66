"""Carved inscriptions as letter meshes: blender -b --python tools/blender/letters.py -- assets/models"""
import bpy, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mexport as mx
import glyphs
FONT = os.path.join(mx.ROOT, "tools/fonts/Cinzel-SemiBold.ttf")
LOW = ["KING’S COLLEGE FOUNDED IN THE PROVINCE OF NEW YORK", "BY ROYAL CHARTER IN THE REIGN OF GEORGE II", "PERPETUATED AS COLUMBIA COLLEGE BY THE PEOPLE OF THE STATE OF NEW YORK", "WHEN THEY BECAME FREE AND INDEPENDENT – MAINTAINED AND CHERISHED FROM GENERATION TO GENERATION", "FOR THE ADVANCEMENT OF THE PUBLIC GOOD AND THE GLORY OF ALMIGHTY GOD"]
# name: (lines, cap height, max width, line pitch, letter spacing, depth, material)
T = {
    "txt_low_attic": (LOW, .34, 27.6, .56, 1.12, .012, "LIMESTONE"), "txt_low_frieze": (["THE LIBRARY OF COLUMBIA UNIVERSITY"], .72, 19.2, 1, 1.1, .02, "LIMESTONE"), "txt_low_date1": (["MDCCLIV"], .50, 3.2, 1, 1.05, .02, "LIMESTONE"), "txt_low_date2": (["MDCCCXCVII"], .50, 3.4, 1, 1.05, .02, "LIMESTONE"),
    "txt_butler_frieze": (["HOMER     HERODOTUS     SOPHOCLES     PLATO     ARISTOTLE     DEMOSTHENES     CICERO     VERGIL"], .86, 57.0, 1, 1.08, .02, "LIMESTONE"), "txt_butler": (["BUTLER LIBRARY"], .34, 6, 1, 1.12, .015, "LIMESTONE"),
    "txt_kent": (["KENT HALL"], .46, 9, 1, 1.2, .015, "LIMESTONE"), "txt_hamilton": (["HAMILTON HALL"], .62, 12, 1, 1.2, .015, "LIMESTONE"), "txt_journalism": (["JOURNALISM"], .60, 12, 1, 1.25, .015, "LIMESTONE"), "txt_philosophy": (["PHILOSOPHY"], .50, 9, 1, 1.25, .015, "LIMESTONE"), "txt_avery": (["AVERY LIBRARY"], .48, 9, 1, 1.2, .015, "LIMESTONE"),
    "txt_schermerhorn": (["SCHERMERHORN"], .27, 3.1, 1, 1.1, .012, "LIMESTONE"), "txt_natural_science": (["FOR THE ADVANCEMENT", "OF NATURAL SCIENCE", "SPEAK TO THE EARTH AND", "IT SHALL TEACH THEE"], .17, 2.7, .34, 1.08, .01, "LIMESTONE"),
    "txt_lerner": (["ALFRED LERNER HALL"], .32, 7, 1, 1.15, .04, "BRONZE"), "txt_earl": (["ERECTED FOR THE STUDENTS THAT RELIGION AND LEARNING MAY GO HAND IN HAND"], .30, 12.6, 1, 1.05, .012, "LIMESTONE"), "txt_stpauls": (["PRO    ECCLESIA    DEI"], .60, 8.5, 1, 1.12, .014, "LIMESTONE"),
    "txt_barnard": (["BARNARD COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_teachers": (["TEACHERS COLLEGE"], .42, 8, 1, 1.15, .012, "LIMESTONE"), "txt_class1929": (["PRESENTED BY THE", "CLASS OF 1929"], .115, 2.5, .175, 1.35, .005, "PAINT"), "txt_grant": (["LET US HAVE PEACE"], .50, 7.5, 1, 1.15, .015, "LIMESTONE"),
    "txt_pz_founded": (["FOUNDED BY", "JOSEPH PULITZER", "1912"], .088, 1.04, .128, 1.05, .002, "IRON"), "txt_pz_school": (["GRADUATE", "SCHOOL OF", "JOURNALISM"], .115, .90, .150, 1.05, .002, "IRON"), "txt_ps_relax": (["CELEBRATE", "RELAX", "EXPLORE"], .058, .50, .20, 1.0, .001, "PAINT"), "txt_ps_health": (["Public", "Health is", "Everything"], .052, .40, .075, 1.0, .001, "PAINT"), "txt_ps_raised": (["$9.1B"], .13, .62, 1, 1.0, .001, "PAINT"),
    "txt_fu_tablet": (["FURNALD"], .235, 2.24, 1, 1.45, .010, "LIMESTONE"), "txt_fu_stabile": (["The Stabile", "Student Center"], .10, .98, .15, 1.0, .001, "PAINT"),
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
