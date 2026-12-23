p='tools/blender/b_butler_carved.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('G = Grid((-SW / 2, -.075, -.02), (SW / 2, .02, .50), h)','G = Grid((-SW / 2, -.075, -.02), (SW / 2, .02, .56), h)')
R('np.abs(P[1]) - .014))\n    G.apply((-.44','np.abs(P[1]) - .019))\n    G.apply((-.44')
R('-.050 + .004 * abs(q), z + L','-.039 + .003 * abs(q), z + L')
i=s.index('        def ribbon(P):'); j=s.index('    G.ell((0, -.040, .325)',i)
s=s[:i]+'''        def strap(P):                                                                               # broad flat strap with a round top about a knob, its foot split in two rounded tails
            x = np.abs(W - s * P[0]); z = P[2]; body = np.maximum(np.maximum(x - .132, .15 - z), z - .42); cap = (np.sqrt((x / .132) ** 2 + ((z - .42) / .112) ** 2) - 1) * .112
            a, c = (.070, .16), (.098, .072); t = np.clip(((x - a[0]) * (c[0] - a[0]) + (z - a[1]) * (c[1] - a[1])) / ((c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2), 0, 1); tail = np.sqrt((x - a[0] - t * (c[0] - a[0])) ** 2 + (z - a[1] - t * (c[1] - a[1])) ** 2) - .053
            return np.maximum(np.minimum(np.minimum(body, cap), tail), -P[1] - .017 - .007 * np.clip(x / .13, 0, 1) ** 3)
        G.apply((s * W - (.24 if s > 0 else 0), -.04, .005), (s * W + (.24 if s < 0 else 0), .02, .555), .004, strap)
        G.tube([(s * (W - .150), -.018, .100), (s * (W - .200), -.022, .128), (s * (W - .262), -.022, .112), (s * (W - .288), -.022, .070), (s * (W - .258), -.022, .040), (s * (W - .232), -.018, .066)], [.012, .014, .014, .013, .011, .007], .004, sp=5)
        G.ell((s * W, -.020, .420), (.056, .016, .056), .003); G.ell((s * W, -.034, .420), (.026, .010, .026), .003)
'''+s[j:]
# rosette calmer
R("ring(12, [(r, 0, .10, 0), (r, .012, .10, .006), (r * .86, .021, .02, .013), (r * .58, .014, 0, .006), (r * .5, .008, 0, 0)]); ring(8, [(r * .60, .004, .10, 0), (r * .60, .024, .12, .010), (r * .48, .032, .02, .016), (r * .26, .022, 0, .004)])","ring(12, [(r, 0, .06, 0), (r, .013, .06, .003), (r * .90, .020, .02, .005), (r * .60, .013, 0, .003), (r * .5, .008, 0, 0)]); ring(8, [(r * .62, .004, .06, 0), (r * .62, .024, .07, .004), (r * .52, .030, .02, .006), (r * .26, .020, 0, .002)])")
# grounds less dark, plain band with inner points so that baked shade stays at its edges
R('(150, 137, 127))','(206, 193, 182))'); R('(168, 153, 142))','(212, 198, 186))'); R('(158, 145, 134))','(205, 192, 180))')
R('(.31, .042), (.565, .042),','(.31, .042), (.330, .042), (.36, .042), (.515, .042), (.545, .042), (.565, .042),')
# scales
R('np.linspace(-1, 1, 7 if l == 0 else 3); f = lambda','np.linspace(-1, 1, 9 if l == 0 else 5); f = lambda'); R('cz + dz * 1.22 * (1 - np.abs(u) ** 1.7) * k + g','cz + dz * 1.10 * (1 - np.abs(u) ** 1.9) ** .8 * k + g'); s=s.replace('dz * 1.22','dz * 1.10')
open(p,'w').write(s)
p='src/b_butler.cpp'; s=open(p).read()
import re
i=s.index('void ringKit(World& w) {'); j=s.index('\n}\n',i)+3; s=s[:i]+s[j:]
s=re.sub(r'\s*ringKit\(w\);','',s)
i=s.index(' for (int k = 0; k < 18; k++) w.put("butler_ring"'); j=s.index(';',s.index('w.put("butler_ring"',i))+1; print(s[i:j]); s=s[:i]+s[j:]
R('0, 46.56f), PI, 0, 0, {236, 220, 206})','0, 46.56f), PI, 0, 0, TL)')
R('k[0].hall = 41; k[0].fc','k[0].hall = 14; k[0].fc'); R('1.27f, .635f, {}, 1, .31f)','1.27f, .635f, {88, 72, 74}, 1, .31f)')
R('/ (.22f + .28f * t); if (d < 1) g','/ (.34f + .34f * t); if (d < 1) g'); R('(1 - .47f * g) * (1 - .30f * r), (1 - .35f * g) * (1 - .34f * r), (1 - .46f * g) * (1 - .36f * r)','(1 - .38f * g) * (1 - .30f * r), (1 - .29f * g) * (1 - .34f * r), (1 - .37f * g) * (1 - .36f * r)')
open(p,'w').write(s)
