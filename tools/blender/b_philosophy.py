"""Carved stone of Philosophy Hall, after stills of the December 2021 walk-through (seconds 1004 and 940). Used by src/b_philosophy.cpp.
   blender -b --python tools/blender/b_philosophy.py -- assets/models [names] [--shot DIR]
  phi_key  scrolled keystone under a broad moulded cap with a small leaf crest (1.04 high)
  phi_cap  capital of the pilasters, for a shaft 1.04 wide: corner volutes, hanging leaves, flared abacus (.50 high)
Everything faces -Y; the wall is at y = 0 and pieces start at z = 0."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sculptlib import *
from ornaments import lobe, spiral_relief, strip, bracket
L = lambda: mat("LIMESTONE")

def key(lod):
    b = Build(); b.mat(L()); H = .80
    o = bracket(lod, .40, (-.21, .60), .115, (-.115, .13), .085, .72, .02, .03, "LIMESTONE", 10, True, True, .20)
    b.rect([(-.03, .68), (.0, .70), (.02, .715), (.02, .755), (.05, .775), (.06, .80), (.06, .855), (.02, .87)], .26, .165, (0, -.145, 0), bottom=True)
    if lod < 2:                                                                                     # leaf crest and the ears beside the scroll
        for a, l in ((90, .20), (55, .19), (125, .19), (20, .17), (160, .17)): lobe(b, (.02 * math.cos(math.radians(a)), .87), a, l, .10, .05, 0, (6, 4)[lod], -.16)
        b.box((-.11, -.17, .86), (.11, .0, .95))
        for s in (1, -1): spiral_relief(b, (s * .265, .60), .085, 1.2, .045, .07, (12, 6)[lod], 90, -s, -.03, lod == 0)
    else: b.box((-.14, -.18, .86), (.14, 0, 1.02))
    return [o, b.obj("cap", 34)]

def cap(lod):
    b = Build(); b.mat(L()); hw = .52
    b.rect([(.0, 0), (.02, .012), (.02, .035), (.0, .05)], hw, .012, (0, -.012, 0), bottom=True)          # necking
    b.rect([(0, .05), (.0, .20), (.03, .30), (.075, .37), (.075, .385)], hw, .02, (0, -.02, 0))           # bell
    b.rect([(.06, .375), (.12, .39), (.12, .43), (.145, .455), (.15, .50)], hw, .03, (0, -.03, 0), bottom=True)       # abacus
    if lod < 2:
        n = (18, 8)[lod]
        for s in (1, -1):
            spiral_relief(b, (s * .435, .265), .125, 1.6, .05, .10, n, 90, -s, -.03, lod == 0)
            b.tube([(s * .43, -.09, .375), (s * .25, -.085, .36), (s * .10, -.07, .33)], [.03, .024, .012], 6)
            for a, l, w in ((250, .20, .09), (290, .20, .09)): lobe(b, (s * .43, .16), a, l * .7, w, .045, 0, (5, 3)[lod], -.02)
            lobe(b, (s * .19, .33), 270 - s * 8, .27, .15, .07, 0, (6, 3)[lod], -.03)
        lobe(b, (0, .37), 270, .33, .17, .085, 0, (7, 4)[lod], -.03); lobe(b, (0, .37), 90, .13, .16, .10, 0, (5, 3)[lod], -.07)
    else: b.box((-.56, -.12, .16), (-.33, 0, .38)); b.box((.33, -.12, .16), (.56, 0, .38)); b.box((-.10, -.09, .10), (.10, 0, .40))
    return b.obj("cap", 34)

M = {"phi_key": (lambda: [key(i) for i in range(3)], (20, 60, 1e9)), "phi_cap": (lambda: [cap(i) for i in range(3)], (22, 65, 1e9))}
if __name__ == "__main__":
    want, shot = args()
    for name, (f, dist) in M.items():
        if want and name not in want: continue
        reset(); ls = [l if isinstance(l, list) else [l] for l in f()]; ship(name, ls, dist=dist, ao=.4, ground=False)
        if shot:
            for i in range(3):
                for j, l in enumerate(ls):
                    for o in l: o.hide_render = j != i
                if i == 0 or "lods" in shot: preview(f"{shot}/{name}_{i}.png", ls[i], res=(560, 560), samples=12)
