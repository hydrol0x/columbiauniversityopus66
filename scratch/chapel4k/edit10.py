import re
def sub(p,pairs):
    s=open(p).read()
    for a,b in pairs:
        n=s.count(a); assert n==1,(n,a[:90]); s=s.replace(a,b)
    open(p,'w').write(s)
P='src/b_stpauls_porch.cpp'
sub(P,[
 # hairline between the leaves instead of a fin standing before them
 ("g.box(m - .003f, m + .003f, zf + .03f, 50.1f, .0f, {30, 22, 22}, M_WOOD, yl - .001f, 8 | 16 | 32);","g.box(m - .003f, m + .003f, zf + .03f, 50.1f, .002f - yl, {30, 22, 22}, M_WOOD, yl + .01f, 8 | 16 | 32);"),
 # steps: four treads of 11.5 cm, the lowest ending flush with the pedestals (892, 896)
 ("b.tint = {214, 180, 158}; b.box({a, -.02f, ZG}, {c, 1.05f, zf}, M_JURA, 8 | 16 | 4);","b.tint = {206, 185, 163}; b.box({a, -.02f, ZG}, {c, 1.05f, zf}, M_JURA, 8 | 16 | 4);"),
 ("b.tint = {226, 202, 182}; { const float yy[4] = {-1.2f, -1.6f, -2.0f, -2.4f}; for (int k = 0; k < 4; k++) b.box({a - .92f, yy[k], ZG}, {c + .92f, k ? yy[k - 1] + .02f : 0, zf - k * .13f}, M_JURA, 8 | 16); }",
  "b.tint = {212, 193, 171}; { const float yy[4] = {-1.05f, -1.47f, -1.89f, -2.29f}; for (int k = 0; k < 4; k++) b.box({a - .92f, yy[k], ZG}, {c + .92f, k ? yy[k - 1] + .02f : 0, zf - k * .115f}, M_JURA, 8 | 16); }"),
 # plinths and Attic bases
 ("b.tint = SHAFT; b.box({u0 + x - .66f, y - .66f, zf - .02f}, {u0 + x + .66f, y + .66f, z0}, L, 16); b.lathe({{.61f, z0}, {.638f, z0 + .02f}, {.655f, z0 + .055f}, {.655f, z0 + .085f}, {.638f, z0 + .12f}, {.61f, z0 + .14f}, {.575f, z0 + .145f}, {.555f, z0 + .165f}, {.548f, z0 + .19f}, {.560f, z0 + .215f}, {.585f, z0 + .225f}, {.600f, z0 + .245f}, {.600f, z0 + .265f}, {.585f, z0 + .285f}, {.550f, z0 + .295f}, {.530f, z0 + .315f}, {.512f, z0 + .345f}, {rad(47.02f), 47.02f}}, 32, o, L);",
  "b.tint = {206, 197, 188}; b.box({u0 + x - .645f, y - .645f, zf - .02f}, {u0 + x + .645f, y + .645f, z0}, L, 16); b.tint = SHAFT; { std::vector<vec2> at; auto tor = [&](float r, float h, float z, int n) { for (int k = 0; k <= n; k++) { const float q = PI * k / n; at.push_back({r + h / 2 * std::sin(q), z + h / 2 - h / 2 * std::cos(q)}); } }; tor(.565f, .135f, z0, 9); at.push_back({.566f, z0 + .136f}); at.push_back({.566f, z0 + .150f}); for (int k = 1; k <= 6; k++) { const float q = PI / 2 * k / 6; at.push_back({.566f - .046f * std::sin(q), z0 + .150f + .034f * (1 - std::cos(q))}); } for (int k = 1; k <= 5; k++) { const float q = PI / 2 * k / 5; at.push_back({.520f + .026f * (1 - std::cos(q)), z0 + .184f + .038f * std::sin(q)}); } at.push_back({.546f, z0 + .234f}); tor(.532f, .078f, z0 + .235f, 7); at.push_back({.528f, z0 + .314f}); at.push_back({.528f, z0 + .328f}); at.push_back({.514f, z0 + .338f}); at.push_back({rad(47.02f) + .001f, z0 + .355f}); at.push_back({rad(47.02f), 47.02f}); b.lathe(at, 48, o, L); }"),
 # the cross-shaped slot is only a shallow cut
 ("2.163f + e * .001f, DK, M_DARK);      // cross-shaped slot in the front","2.263f + e * .001f, {104, 96, 88}, L);      // small cross cut into the front"),
 # flower of moulded terracotta in the niche
 ("{ b.tint = {198, 176, 160}; plate(b, xm, zc, .152f, yb, {206, 190, 178}, L, 20);","{ plate(b, xm, zc, .152f, yb, {150, 88, 78}, M_PAINT, 20);"),
 ("yb - .003f - e * .001f, {200, 130, 120});","yb - .003f - e * .001f, {104, 50, 46});"),
 ("b.tint = CREAM; b.sphere({xm + .078f * std::cos(a), yb, zc + .078f * std::sin(a)}, {.036f, .016f, .036f}, 8, L); }","b.tint = {196, 132, 118}; b.sphere({xm + .080f * std::cos(a), yb, zc + .080f * std::sin(a)}, {.046f, .026f, .046f}, 10, M_PAINT); }"),
 ("noticeBoard(b, {68.28f, 3.78f}, zf, -PI / 2);","noticeBoard(b, {68.30f, 3.35f}, zf, -PI / 2); noticeBoard(b, {68.90f, -4.25f}, zf, -PI / 2, true);"),
 ("static void noticeBoard(MeshBuilder& b, vec2 at, float z, float yaw) {","static void noticeBoard(MeshBuilder& b, vec2 at, float z, float yaw, bool green = false) {"),
 ("b.tint = {188, 200, 212}; b.quad({-.245f, -.058f, .50f}","b.tint = green ? Tint{58, 190, 104} : Tint{188, 200, 212}; b.quad({-.245f, -.058f, .50f}"),
 ("b.tint = {150, 160, 176}; b.quad({-.16f, -.0595f, .90f}, {.14f, -.0595f, .90f}, {.14f, -.0595f, 1.00f}, {-.16f, -.0595f, 1.00f}, M_PAINT); for (int k = 0; k < 7; k++) b.quad(","b.tint = {150, 160, 176}; if (green) { b.tint = {190, 232, 200}; for (float q : {.62f, .82f, 1.02f}) b.quad({-.17f, -.0595f, q}, {.17f, -.0595f, q}, {.17f, -.0595f, q + .025f}, {-.17f, -.0595f, q + .025f}, M_PAINT); } else b.quad({-.16f, -.0595f, .90f}, {.14f, -.0595f, .90f}, {.14f, -.0595f, 1.00f}, {-.16f, -.0595f, 1.00f}, M_PAINT); if (!green) for (int k = 0; k < 7; k++) b.quad("),
])
s=open(P).read(); a=s.index("static void lampPedestal"); b=s.index("washed(b, v0); W.put(\"sp_lamp\"",a); i=s.index("for (int e = 0; e < 2; e++) W.box(x - (e ? .02f",a); j=s.index("std::vector<vec2> q{{0, 47.27f}",a); k=s.index("b.tint = ST;",j); 
new='''static void lampPedestal(Wall& W, float x, int s) {      // plain foot, fillet, roll, a block under a thin lip, the saddle on which the lamp stands (896)
    MeshBuilder& b = W.b; const size_t v0 = b.v.size(); const Tint P{176, 173, 158}; W.box(x - .75f, x + .75f, ZG, 46.385f, 2.30f, P);
    auto U = [&](float i, float d) { return std::vector<vec2>{{x - .75f + i, 0}, {x - .75f + i, -d}, {x + .75f - i, -d}, {x + .75f - i, 0}}; }; W.run(U(0, 2.30f), Mould().up(.055f).out(.012f).up(.012f).out(.012f).torus(.052f, .145f, 9).in(.05f), 46.38f, P); W.run(U(.045f, 2.255f), Mould().up(.175f).in(.012f).up(.014f).out(.030f).up(.075f).ovolo(-.008f, .008f, 2).slope(-.05f, .004f).in(.60f), 46.59f, P);
    '''
s=s[:a]+new+s[i:j]+s[j:k].replace("-1.99f, 46.86f","-2.09f, 46.86f").replace("-1.25f - .72f * u","-1.25f - .82f * u")+"b.tint = P;"+s[k+len("b.tint = ST;"):]
open(P,'w').write(s)
sub('src/stpauls.h',[("BK{170, 160, 162}","BK{159, 157, 158}"),("BKI{186, 172, 177}","BKI{174, 164, 161}")])
sub('src/borders.cpp',[("if (!groundMat(a.mat) || std::fabs(a.p.x) > R","if (!groundMat(a.mat) || (a.mat == M_LIMESTONE && a.ex[3] == 3) /* washed ledges of the chapel are no floor */ || std::fabs(a.p.x) > R")])
sub('tools/campus_layout.py',[("    t = min(1, max(0, (y - 56) / 8))          # north of the walk behind Low","    if x > 56 and -11.5 < y < 11: base += min(1, (x - 56) / 6.6) * min(1, (y + 11.5) / 3) * min(1, (11 - y) / 2.6) * (46.05 - base)      # falls to the foot of the chapel's four steps (892, 896)\n    t = min(1, max(0, (y - 56) / 8))          # north of the walk behind Low")])
sub('tools/cook_walls.py',[('(.33, .205, .172), 3.4, 6, 57','(.295, .182, .146), 3.4, 6, 57')])
sub('tools/blender/b_stpauls.py',[("b.xf = None; b.ball((0, 0, 2.59), .135, *sg); return b.obj(\"lamp\", 42)",
"""b.xf = None; b.ball((0, 0, 2.59), .135, *sg); o = b.obj("lamp", 42)
    for v in o.data.vertices:      # slimmer than first drawn, the shaft most of all (measured at second 896)
        z = v.co.z; k = float(np.interp(z, (0, .30, .56, .72, 1.25, 2.20, 2.32), (.82, .82, .74, .66, .66, .64, .93))); v.co.x *= k; v.co.y *= k; v.co.z = z * .935 if z < 2.33 else z - 2.33 * .065
    return o""")])
