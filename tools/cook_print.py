#!/usr/bin/env python3
"""The letters of signs as pictures: every glyph of tools/cook_type.py once more, small, as a field of distances (red) and as the share of each texel that is covered (green).
  python3 tools/cook_print.py            writes assets/type/print.png and assets/type/print.bin
shaders/print.frag draws edges from the first when one stands close and takes the second, with its smaller levels, from afar. After the typefaces of FACES comes one of signs of our
own (arrows, a wheelchair, a bicycle ...), whose capital height is the height of the sign. Needs fontTools, shapely, scipy, opencv."""
import os, struct, sys, zlib
import numpy as np, cv2
from scipy.ndimage import distance_transform_edt as edt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity as af
import cook_type as T
CAP, PAD, SS, W = 52, 6, 8, 2048      # texels to a capital, texels round each glyph (as far as the distances reach), finer grid the outlines are drawn on, width of the picture
def raster(g, k):
    """covered share on a grid of k texels to the unit, with PAD texels round it; returns red, green and the box in units"""
    x0, y0, x1, y1 = g.bounds; X0, Y0 = np.floor(x0 * k) - PAD, np.floor(y0 * k) - PAD; w, h = int(np.ceil(x1 * k) + PAD - X0), int(np.ceil(y1 * k) + PAD - Y0); m = np.zeros((h * SS, w * SS), np.uint8)
    for p in T.polys(g):
        for i, r in enumerate(T.rings(p)): cv2.fillPoly(m, [np.round((r * k - [X0, Y0]) * SS * 16 - 8).astype(np.int32)], 0 if i else 1, cv2.LINE_8, 4)
    d = np.where(m > 0, edt(m) - .5, .5 - edt(1 - m)) / SS; mean = lambda a: a.reshape(h, SS, w, SS).mean((1, 3)); return np.clip(mean(d) / PAD * .5 + .5, 0, 1), mean(m.astype(float)), (X0 / k, Y0 / k, (X0 + w) / k, (Y0 + h) / k)
def bar(a, b, w, cap=1): return LineString([a, b]).buffer(w / 2, cap_style=cap)
def way(p, w, cap=1, join=1): return LineString(p).buffer(w / 2, cap_style=cap, join_style=join)
def arc(c, r, a0, a1, n=48): t = np.radians(np.linspace(a0, a1, n)); return [(c[0] + r * np.cos(q), c[1] + r * np.sin(q)) for q in t]
def disc(x, y, r): return Point(x, y).buffer(r, 48)
def signs():
    """each in a box one unit high, its middle at x = .5, y = .5"""
    S = {}
    thin = unary_union([bar((.5, .04), (.5, .93), .085, 2), way([(.20, .60), (.5, .92), (.80, .60)], .085, 2, 2)])                             # A: arrow of the direction boards, up
    S["A"] = thin.intersection(box(0, 0, 1, .975))
    S["B"] = unary_union([box(.41, 0, .59, .62), Polygon([(.5, 1), (.12, .52), (.88, .52)])])                                                 # B: road arrow, up
    S["C"] = unary_union([box(.24, .455, .76, .545), Polygon([(0, .5), (.26, .37), (.26, .63)]), Polygon([(1, .5), (.74, .37), (.74, .63)])])  # C: both ways
    tt = np.linspace(0, 2 * np.pi, 80, endpoint=False); S["H"] = Polygon([(.5 + 16 * np.sin(t) ** 3 / 33.5, .56 + (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)) / 33.5) for t in tt])      # H: heart
    S["Z"] = Polygon([(.62, 1), (.18, .46), (.46, .46), (.30, 0), (.84, .60), (.54, .60)])                                                      # Z: flash
    S["T"] = Polygon([(0, 0), (.78, .5), (0, 1)])                                                                                            # T: head of the broad arrow on ONE WAY
    S["D"] = unary_union([box(0, .455, .74, .545), Polygon([(1, .5), (.72, .36), (.72, .64)])])                                               # D: one way, to the right
    # W: a person in a wheelchair, from the rules for the sign (head, back, seat, leg, wheel)
    S["W"] = unary_union([disc(.40, .915, .075), way([(.405, .76), (.43, .42), (.70, .42), (.80, .14), (.91, .18)], .085, 2, 1), way([(.415, .62), (.67, .62)], .07, 2), way(arc((.47, .30), .255, 112, 338), .075, 1)])
    # b: bicycle, k: camera, p: telephone, d: dog on a lead crossed out is made of d and the ring O with the bar X
    S["b"] = unary_union([disc(.02, .32, .27).difference(disc(.02, .32, .215)), disc(.98, .32, .27).difference(disc(.98, .32, .215)), way([(.02, .32), (.30, .70), (.76, .70), (.42, .32), (.02, .32)], .05), way([(.42, .32), (.26, .82)], .05), bar((.16, .83), (.37, .83), .055), way([(.98, .32), (.72, .86), (.88, .88)], .05)])
    S["k"] = unary_union([af.rotate(box(.05, .48, .80, .78), -12, origin=(.5, .6)), af.rotate(Polygon([(.80, .53), (.95, .47), (.95, .79), (.80, .73)]), -12, origin=(.5, .6)), way([(.36, .52), (.30, .20), (.04, .20)], .07, 2), box(.0, .06, .06, .34)])
    S["p"] = unary_union([way(arc((.98, .98), .72, 188, 262), .15, 2), af.translate(af.rotate(box(-.15, -.11, .15, .11), 8, origin=(0, 0)), .21, .82), af.translate(af.rotate(box(-.11, -.15, .11, .15), -8, origin=(0, 0)), .82, .21)])
    S["d"] = unary_union([Polygon([(.20, .52), (.72, .54), (.80, .76), (.80, .86), (.90, .80), (1.0, .74), (1.03, .66), (.90, .62), (.86, .46), (.84, .10), (.76, .10), (.74, .36), (.40, .34), (.34, .10), (.26, .10), (.27, .30), (.20, .10), (.12, .10), (.16, .40), (.10, .52), (.02, .66), (.06, .68)]).buffer(.012)])
    S["O"] = disc(.5, .5, .5).difference(disc(.5, .5, .42)); S["X"] = bar((.17, .83), (.83, .17), .08, 2); S["o"] = disc(.5, .5, .5)
    S["c"] = unary_union([box(.05, .42, .70, .56), box(.75, .42, .80, .56), box(.86, .42, .92, .56), way([(.83, .60), (.80, .70), (.88, .76), (.84, .86)], .035), way([(.90, .60), (.93, .72), (.86, .80)], .025)])      # c: cigarette
    # M: person walking (men at work of the crossing sign), s: stairs, e: person of the lift, h: hand of a push plate
    S["M"] = unary_union([disc(.56, .90, .085), way([(.52, .74), (.48, .44)], .17, 1), way([(.47, .42), (.62, .24), (.58, .03)], .095, 1), way([(.47, .42), (.38, .22), (.18, .06)], .095, 1), way([(.52, .74), (.72, .60), (.82, .46)], .065, 1), way([(.50, .74), (.30, .62), (.26, .42)], .065, 1)])
    S["f"] = unary_union([Polygon([(.5, 1), (.34, .74), (.22, .52), (.20, .32), (.30, .12), (.5, .02), (.70, .12), (.80, .32), (.76, .56), (.64, .70), (.60, .56), (.54, .74)]).buffer(.02)]).difference(Polygon([(.5, .46), (.40, .28), (.5, .12), (.60, .28)]).buffer(.03))      # f: flame
    S["*"] = Polygon([(.5 + (.5 if i % 2 == 0 else .20) * np.sin(np.pi * i / 5), .5 + (.5 if i % 2 == 0 else .20) * np.cos(np.pi * i / 5)) for i in range(10)]); S["N"] = unary_union([Polygon([(.5, 1), (.30, .30), (.5, .42)]), Polygon([(.5, 1), (.70, .30), (.5, .42)]).boundary.buffer(.018)])      # N: north
    S["V"] = Polygon([(.5, 0), (.30, .52), (.24, .72), (.33, .92), (.5, 1), (.67, .92), (.76, .72), (.70, .52)]).buffer(.0).difference(disc(.5, .73, .11))                                                                                                                   # V: you are here
    return S
if __name__ == "__main__":
    F = []
    for fn in T.FACES:
        f = T.TTFont(os.path.join(T.SRC, fn)); gs = f.getGlyphSet(); cm = f.getBestCmap(); bp = __import__("fontTools.pens.boundsPen", fromlist=["BoundsPen"]).BoundsPen(gs); gs[cm[ord("H")]].draw(bp); k = 1 / bp.bounds[3]
        F.append([(ord(c), gs[cm[ord(c)]].width * k, T.shape(gs, cm[ord(c)], k, .0015)) for c in T.CHARS if ord(c) in cm])
    F.append([(ord(c), 1., g) for c, g in signs().items()]); C = []
    for i, L in enumerate(F):
        for c, adv, g in L:
            if g is not None and T.polys(g): C.append((i, c, adv, *raster(g, CAP)))
    C.sort(key=lambda q: -q[3].shape[0]); x = y = row = 0; at = []
    for q in C:
        h, w = q[3].shape
        if x + w > W: x = 0; y += row; row = 0
        at.append((x, y)); x += w; row = max(row, h)
    H = (y + row + 63) // 64 * 64; im = np.zeros((H, W, 3), np.uint8); body = struct.pack("<IIIff", len(C), W, H, float(CAP), float(PAD))
    for (i, c, adv, sd, cov, b), (x, y) in zip(C, at):
        h, w = sd.shape; im[y:y + h, x:x + w, 2] = np.round(sd * 255); im[y:y + h, x:x + w, 1] = np.round(cov * 255); body += struct.pack("<HHf4f4H", i, c, adv, *b, x, y, x + w, y + h)      # the first row of the picture is the foot of the glyph
    cv2.imwrite(os.path.join(T.ROOT, "assets/type/print.png"), im, [cv2.IMWRITE_PNG_COMPRESSION, 9]); open(os.path.join(T.ROOT, "assets/type/print.bin"), "wb").write(body); print(len(C), "glyphs", W, "x", H, os.path.getsize(os.path.join(T.ROOT, "assets/type/print.png")) // 1024, "KB")
