p='tools/blender/b_butler_carved.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
i=s.index('        def strap(P):'); j=s.index('    G.ell((0, -.040, .325)',i); blk=s[i:j]
s=s[:i]+'        strap(G, s * W, s)\n'+s[j:]
f=blk.replace('        def strap(P): ','def strap(G, cx, s):      # broad flat strap with a round top about a knob, its foot split in two rounded tails, a curled ribbon beside it\n    def f(P): ').replace('# broad flat strap with a round top about a knob, its foot split in two rounded tails','')
f=f.replace('x = np.abs(W - s * P[0])','x = np.abs(P[0] - cx)').replace('\n            ','\n        ').replace('\n        G.apply((s * W - (.24 if s > 0 else 0), -.04, .005), (s * W + (.24 if s < 0 else 0), .02, .555), .004, strap)','\n    G.apply((cx - .24, -.04, .005), (cx + .24, .02, .555), .004, f)').replace('\n        G.','\n    G.').replace('(s * (W - ','(cx - s * (').replace('(s * W, ','(cx, ')
import re
f=re.sub(r'\(cx - s \* \((\.\d+)\), ',r'(cx - s * \1, ',f)
R('def swag(tris):',f+'def swagend(tris):      # one whole strap, for the ends of the row\n    G = Grid((-.36, -.075, -.02), (.36, .02, .56), .0052); [strap(G, 0, s) for s in (1, -1)]; return G.mesh("swagend", mat("LIMESTONE"), tris)\ndef swag(tris):')
R('     "butler_seal": lambda','     "butler_swagend": lambda: one("butler_swagend", swagend([1600, 500, 120]), (13, 38, 1e9), ao=0, ground=False, shadow=False),\n     "butler_seal": lambda')
open(p,'w').write(s); print(f)
p='src/b_butler.cpp'; s=open(p).read()
R('0, 46.56f), PI, 0, 0, TL)','0, 46.56f), PI, 0, 0, TL); for (float k : {-.5f, 16.5f}) w.put("butler_swagend", fp(f, xd + s * (6.86f + 1.2115f * k), .001f, 46.56f), PI, 0, 0, TL)')
R('wr = P.name == "butler_wreath"; if (seal || wr)','wr = P.name == "butler_wreath"; if (P.name == "butler_swag" && v.p.y < -.013f && std::fabs(v.p.x) < .5f) { const float q = clampf((-v.p.y - .013f) / .02f, 0, 1) * clampf((.50f - std::fabs(v.p.x)) / .08f, 0, 1); v.c[0] = uint8_t(v.c[0] * (1 - .05f * q)); v.c[1] = uint8_t(v.c[1] * (1 - .10f * q)); v.c[2] = uint8_t(v.c[2] * (1 - .15f * q)); } if (seal || wr)')
open(p,'w').write(s)
