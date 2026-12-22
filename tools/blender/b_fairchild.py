"""Fairchild Center: the lettering on the ground-floor glass (crown, name, school), COMPUTER SCIENCE, and the metal letters beside the south door.
   blender -b --python tools/blender/b_fairchild.py -- assets/models
Measured in the walk at 702 s: capitals 0.30 m, small capitals 0.24 m, second line 0.13 m; origin on the centre mullion at the baseline of the first line."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math
import mexport as mx, glyphs
CAPS, TEXT = "Cinzel-SemiBold.ttf", "LiberationSerif-Regular.ttf"; WHITE = ("PAINT", (255, 255, 255))
def line(s, font, x0, x1, h, z, sp=1.0, steps=2):      # text set between x0 and x1, h = height of its first capital
    v, t, e = glyphs.text_mesh(s, os.path.join(mx.ROOT, "tools/fonts", font), sp, steps); c, _, _ = glyphs.text_mesh(s[0], os.path.join(mx.ROOT, "tools/fonts", font), sp, 2); lo, hi = v[:, 0].min(), v[:, 0].max(); k = h / float(np.ptp(c[:, 1]))
    return np.stack([(v[:, 0] - lo) * (x1 - x0) / (hi - lo) + x0, v[:, 1] * k + z], 1), t, e
def poly(P):                                            # convex outline, counter-clockwise from the front
    n = len(P); return np.array(P, float), np.array([(0, i, i + 1) for i in range(1, n - 1)]), [(i, (i + 1) % n) for i in range(n)]
def stroke(P, w):                                       # a band w wide along a line of points
    out = []
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2; a = a - d * w * .3; b = b + d * w * .3; out.append(poly([a - n, b - n, b + n, a + n]))
    return out
def crown(cx, cz):                                      # traced from pixels of the picture, 4.1 mm each; the crossed hammers stand behind the crown
    q = lambda u, v: (cx + (u - 975) * .0041, cz + (1187 - v) * .0041); R = []
    for s in (-1, 1):
        m = lambda P: [q(975 + s * (u - 975), v) for u, v in P]; o = lambda P: poly(m(P)[::1 if s > 0 else -1])
        R += [o([(993, 1130), (997, 1117), (1007, 1116), (1029, 1130), (1026, 1144), (1020, 1145)][::-1]), o([(1001, 1144), (1007, 1147), (1002, 1155), (995, 1152)][::-1]), o([(985, 1231), (996, 1231), (1007, 1253), (998, 1256)][::-1]), o([(990, 1195), (1000, 1190), (1010, 1195), (1008, 1200), (992, 1200)][::-1])]
        R += stroke(m([(980, 1166), (995, 1161), (1008, 1156), (1020, 1156), (1028, 1163), (1030, 1175), (1026, 1188), (1019, 1202), (1015, 1210)]), .015)
    R += [poly([q(934, 1213), q(1016, 1213), q(1018, 1206), q(932, 1206)]), poly([q(932, 1228), q(1018, 1228), q(1018, 1221), q(932, 1221)]), poly([q(971, 1206), q(979, 1206), q(983, 1168), q(980, 1145), q(970, 1145), q(967, 1168)]), poly([q(975, 1141), q(983, 1133), q(975, 1125), q(967, 1133)])]
    return R
G = {
    "fc_eng": (crown(-2.337, -.03 + .14), .001), "fc_eng2": ([line("Columbia", CAPS, -2.05, -.115, .30, 0), line("Engineering", CAPS, .175, 2.66, .30, 0), line("The Fu Foundation School", TEXT, -2.03, -.035, .130, -.245), line("of Engineering and Applied Science", TEXT, .035, 2.70, .130, -.245)], .001),
    "fc_cs": ([line("Computer", CAPS, -2.07, -.09, .30, 0), line("Science", CAPS, .12, 1.55, .30, 0)], .001),
    "fc_name": ([line("THE SHERMAN FAIRCHILD CENTER", CAPS, 0, 3.05, .135, 0, 1.05)], .022),
}
for name, (P, d) in G.items():
    mx.reset(); o = glyphs.slab(name, [(np.asarray(v).tolist(), np.asarray(t), e) for v, t, e in P], d); o.data.materials.append(mx.mat(*WHITE)); mx.export(name, [o], lods=(1,), dist=(110,), collide=False, shadow=False, ao=0, ground=False)
