P='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a56a5d1cf919fb7a4/'
def load(f): return open(P+f).read()
s=load('src/b_butler.cpp')
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('BED{214, 200, 186}, BEDD{62, 56, 51}','BED{146, 134, 122}, BEDD{66, 60, 55}')
r('{at[k], YF + .036f, 61.15f}, PI);','{at[k], YF + .036f, 61.15f}, PI, {104, 97, 90});')
r('{XE + .036f, ey[k], z}, PI / 2);','{XE + .036f, ey[k], z}, PI / 2, {138, 132, 128});'); r('{XW - .036f, wy[k], z}, -PI / 2);','{XW - .036f, wy[k], z}, -PI / 2, {138, 132, 128});')
r('for (float x : {28.1f, -29.0f}) w.put("butler_wreath", {x, YF + .02f, 60.63f}','for (float x : {28.1f, -28.93f}) w.put("butler_wreath", {x, YF + .02f, 60.62f}')
r('k = 1 - (seal ? .58f : .52f) * q;','k = (1 - (seal ? .58f : .46f) * q) * (wr ? 1 - .42f * clampf((v.p.z - .36f) / .34f, 0, 1) : 1.f);')
r('m.tint = {126, 104, 104}; auto dot','m.tint = {172, 146, 146}; auto dot'); r('if (l) m.tint = {150, 118, 116};','if (l) m.tint = {192, 164, 162};')
# grime of the middle bays only on the wall, not across the window
a=s.index('        grime(w, f, m - 1.185f, m + 1.185f, 54.4f, 56.50f'); b=s.index('\n',a)
s=s[:a]+'''        for (auto e : {std::array<float, 4>{m - 1.185f, m - .93f, 54.4f, 56.50f}, {m + .93f, m + 1.185f, 54.4f, 56.50f}, {m - .93f, m + .93f, 56.17f, 56.50f}}) grime(w, f, e[0], e[1], e[2], e[3], -.0035f, std::max(2, int((e[1] - e[0]) / .12f)), 7, T, [&](float u, float z) { const float t = clampf((z - 54.4f) / 2.1f, 0, 1), n = nz2(u * 5 + g * 9.f, z * 1.1f, 51), q = clampf(.10f + .55f * t * t + .35f * (n - .5f) * t, 0, .6f); return vec3{1 - .70f * q, 1 - .74f * q, 1 - .80f * q}; });'''+s[b:]
# shade under the caps of the end pilasters
r('vec3{59.24f, 59.30f, .05f}, vec3{59.40f, 59.52f, .09f}, vec3{59.52f, ZC, .13f}}) {','vec3{59.24f, 59.30f, .05f}, vec3{59.40f, 59.52f, .09f}, vec3{59.52f, ZC, .13f}}) { q.m.tint = z.x == 59.40f ? Tint{166, 154, 140} : z.x == 59.24f ? Tint{204, 193, 178} : T;')
r('q.m.quad(s ? vec3{LN - e, 1.45f, ZB} : vec3{e, .1f, ZB}','q.m.tint = T; q.m.quad(s ? vec3{LN - e, 1.45f, ZB} : vec3{e, .1f, ZB}')
open(P+'src/b_butler.cpp','w').write(s)
s=load('tools/blender/b_butler_carved.py')
r('K = 1.30; c = V(0, -.01, .485)','K = 1.50; c = V(0, -.01, .485)')
r('G.tube([at(a, .37) for a in an], list(np.linspace(.070, .045, 22))','G.tube([at(a, .385) for a in an], list(np.linspace(.088, .060, 22))')
r('r = .37 + .052 * q; o = at(a, r) + V(0, -.050 + .016 * abs(q), 0)','r = .385 + .060 * q; o = at(a, r) + V(0, -.060 + .016 * abs(q), 0)')
r('G.tube([o, o + e * .075 + V(0, -.022, 0), o + e * .150], [.014, .036, .005]','G.tube([o, o + e * .080 + V(0, -.024, 0), o + e * .165], [.018, .042, .006]')
r('    G.ell((0, -.07, .10), (.055, .045, .050), .01); return G.mesh("wreath", m, tris)','''    G.ell((0, -.07, .10), (.055, .045, .050), .01)
    G.tube([(0, -.03, .24), (0, -.045, .50), (0, -.05, .74)], [.030, .048, .078], .008, sp=4, flat=((0, 1, 0), .6)); G.ell((0, -.05, .80), (.10, .045, .055), .01)      # a torch stands between the branches, its foot in ribbons and leaves that fill the lower third (drone1 at 14 s)
    for s in (1, -1):
        for x, z, a in ((.10, .20, 40), (.22, .19, 25), (.34, .22, 55), (.15, .31, 65), (.27, .32, 20), (.08, .36, 75)): e = V(math.cos(math.radians(a)), 0, math.sin(math.radians(a))); p = V(x, -.045, z); q = p + e * .14; G.tube([(s * p[0], p[1], p[2]), (s * (p[0] + q[0]) / 2, p[1] - .025, (p[2] + q[2]) / 2), (s * q[0], q[1] + .02, q[2])], [.014, .034, .006], .005, sp=3, flat=((0, 1, 0), .5))
    return G.mesh("wreath", m, tris)''')
open(P+'tools/blender/b_butler_carved.py','w').write(s)
