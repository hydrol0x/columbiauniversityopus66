f='tools/blender/statues.py'; s=open(f).read()
i=s.index("def statue_on_block(who):"); j=s.index("# ---- The Thinker ---")
s=s[:i]+'''PIER = [(.165, -.3), (.165, .185), (.155, .200), (.085, .222), (.045, .262), (.020, .305), (.012, .318), (.0, .330), (.0, 1.178), (.016, 1.184), (.018, 1.196), (.002, 1.206), (.006, 1.285), (.020, 1.305), (.125, 1.318), (.140, 1.326), (.140, 1.378), (.120, 1.388), (.060, 1.410), (.020, 1.445), (-.005, 1.485), (-.010, 1.500)]      # half die .44: margin, height
def pier(S, g, name):
    """the twin pedestals of Hamilton and Jefferson (4K film, seconds 1374, 1904, 1914): a straight die 1.50 m to the bronze, broad foot, frieze under a spreading cap, the same frame on every side, a lozenge in those left and right"""
    S.poly(block(PIER, .44, .44, g, ("\\u00b7%s\\u00b7" % name, .755, .70, .088, -.438)))
    def panel(l):
        b = Build(); b.mat(g)
        if l > 1: b.box((-.1, -.1, .5), (.1, .1, .6)); return b.obj("pedpanel", 35)
        def bar(R, p, q, w, h):                                                 # moulding on the face: p, q = (across, height)
            p, q = V(p[0], 0, p[1]), V(q[0], 0, q[1]); u = unit(q - p); n = np.cross(V(0, -1, 0), u); o = V(0, -.44, 0); P_ = lambda a, s_, d: R @ (a + n * s_ + o + V(0, -d, 0)); pr = [(-w / 2, 0), (-w / 2 + .004, h), (w / 2 - .004, h), (w / 2, 0)]
            b.grid(A([[P_(a, *c) for c in pr] for a in (p, q)]), flip=True)
        for k in range(4):
            R = rot((0, 0, 1), 90 * k)
            for x0, x1, z0, z1, w, h in ((-.405, .405, .372, 1.142, .020, .006), (-.335, .335, .452, 1.052, .016, .007)):
                for p, q in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))): bar(R, p, q, w, h)
            if k % 2:
                for m, w, h in ((1., .012, .007), (.90, .008, .004)):
                    D = [(0, .752 - .292 * m), (.327 * m, .752), (0, .752 + .292 * m), (-.327 * m, .752)]
                    for a in range(4): bar(R, D[a], D[(a + 1) % 4], w, h)
        return b.obj("pedpanel", 35)
    S.poly(panel)
def statue_on_block(who):
    S = gentleman(who); jeff = who == "jefferson"; br = mat("BRONZE", BLACKENED if jeff else DARK); g = mat("LIMESTONE", (246, 240, 230))
    if not jeff: [d.transform(mathutils.Matrix.Scale(.89, 4)) for d in {o.data.name: o.data for l in S.l for o in l}.values()]             # 2.05 m tall in the film
    S.poly(block([(.02, 0), (.02, .035), (.005, .04), (.005, .07), (-.01, .075), (-.01, .105), (-.025, .11), (-.025, .13)] if jeff else [(.0, 0), (.0, .105), (-.012, .118), (-.02, .12)], .40, .425 if jeff else .40, br)); S.up(0); move([o for l in S.l for o in l if not o.name.startswith("ped")], (0, 0, .108 if jeff else .100)); S.up(1.50); pier(S, g, who.upper()); return S

'''+s[j:]; open(f,'w').write(s)
f='tools/blender/b_statues.py'; s=open(f).read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
r('''    MARK[st.BLACKENED if who == "jefferson" else st.DARK] = colour;''','''    MARK[(246, 240, 230)] = lambda P, N, A: stained(P, N, A)
    MARK[st.BLACKENED if who == "jefferson" else st.DARK] = colour;''')
r("def gentleman_(who, colour):",'''def stained(P, N, A):
    """buff limestone, greyer where the rain runs, pale green under the bronze: on the slope of the cap and in a few runs below it"""
    n = fbm(P, 2.6, 4, 2); v = fbm(P, (9, 9, .8), 3, 5); up = N[:, 2]; c = mix(rgb(238, 224, 204), rgb(214, 208, 196), (n - .36) * 3); cap = np.clip((P[:, 2] - 1.38) / .03, 0, 1); c = mix(c, rgb(196, 212, 200), cap * np.clip(.25 + (v - .4) * 3, 0, .8)); c = mix(c, rgb(190, 206, 192), (1 - cap) * np.clip((v - .60) * 5, 0, .5) * (P[:, 2] < 1.3)); c = mix(c, rgb(206, 178, 150), np.clip((fbm(P, 3.7, 3, 8) - .55) * 4, 0, .5) * (P[:, 2] > 1.19) * (P[:, 2] < 1.33)); return mix(c, rgb(150, 138, 122), np.clip((.22 - P[:, 2]) * 3 + (n - .5), 0, .4))
def gentleman_(who, colour):''')
open(f,'w').write(s)
f='src/b_hamilton.cpp'; s=open(f).read()
r('if (v.mat == M_BRONZE) { v.p = {v.p.x * .89f, v.p.y * .89f, 1.606f + (v.p.z - 2.20f) * .89f}; v.mat = M_VERDIGRIS; } else { v.p = v.p * .73f; if (v.mat == M_GRANITE) { v.mat = M_LIMESTONE; v.c[0] = 226; v.c[1] = 222; v.c[2] = 212; } } w.addProto(std::move(q)); w.put("ham_statue", {85.95f, -145.52f, ZH - .12f}); }      // the block measures 1.6 m in the film, the figure 2.05 m, nearly black','if (v.mat == M_BRONZE) v.mat = M_VERDIGRIS; w.addProto(std::move(q)); w.put("ham_statue", {85.95f, -145.52f, ZH}); }      // the twin of Jefferson\'s pedestal, the figure 2.05 m tall')
open(f,'w').write(s)
