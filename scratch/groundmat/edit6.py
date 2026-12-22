def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/b_tourday.cpp',[("id.push_back(m.vert(p, n, p.x, p.z + p.y, M_FABRIC));","id.push_back(m.vert(p, n, p.x, p.z + p.y, M_BURLAP));")])
s=open('src/b_planting.cpp').read()
i=s.index("// a row of low shrubs under one length"); j=s.index("static void build(World& w) {"); s=s[:i]+s[j:]
i=s.index("    // bench to bench along"); j=s.index("    // mulch rings"); s=s[:i]+s[j:].replace("    // mulch rings\n","",1)
i=s.index("// Winter planting"); j=s.index('#include "campus.h"'); s=s[:i]+"// Rings of bark mulch round the trees that stand in grass or ivy, as in the footage at 42, 76 and 420 s.\n"+s[j:]
open('src/b_planting.cpp','w').write(s)
ed('src/trees.cpp',[
 ("std::vector<int> id; for (auto& p : pr) id.push_back(w.proto(p)); double carry = 0;","""std::vector<int> id; for (auto& p : pr) id.push_back(w.proto(p)); double carry = 0;
    // ivy keeps behind the kerbs and does not hang over the edge of its bed: a grid over the triangles tells whether a point near the plant is still bed
    const int GX = 190, GY = 330; std::vector<std::vector<int>> grid; if (bed < 0) { grid.resize(size_t(GX) * GY); for (size_t k = 0; k < it->second.size(); k++) { auto& t = it->second[k]; int i0 = int(std::floor((std::min({t.a.x, t.b.x, t.c.x}) + 190) / 2)), i1 = int(std::floor((std::max({t.a.x, t.b.x, t.c.x}) + 190) / 2)), j0 = int(std::floor((std::min({t.a.y, t.b.y, t.c.y}) + 330) / 2)), j1 = int(std::floor((std::max({t.a.y, t.b.y, t.c.y}) + 330) / 2)); for (int j = std::max(0, j0); j <= std::min(GY - 1, j1); j++) for (int i = std::max(0, i0); i <= std::min(GX - 1, i1); i++) grid[size_t(j) * GX + i].push_back(int(k)); } }
    auto inBed = [&](vec3 p, float r) { for (int q = 0; q < 8; q++) { vec2 c{p.x + r * std::cos(q * PI / 4), p.y + r * std::sin(q * PI / 4)}; int i = int((c.x + 190) / 2), j = int((c.y + 330) / 2); if (i < 0 || j < 0 || i >= GX || j >= GY) return false; bool in = false; for (int k : grid[size_t(j) * GX + i]) { auto& t = it->second[size_t(k)]; vec2 A{t.a.x, t.a.y}, B{t.b.x, t.b.y}, C{t.c.x, t.c.y}; float D = cross(B - A, C - A), u = cross(B - c, C - c) / D, v = cross(C - c, A - c) / D; if (u >= -1e-3f && v >= -1e-3f && u + v <= 1.001f) { in = true; break; } } if (!in) return false; } return true; };"""),
 ("(bed < 0 && inMulch(w, p))) continue;","(bed < 0 && inMulch(w, p))) continue; float sz = 1; if (bed < 0) { bool kerb = std::fabs(p.y + 104.75f) < 10.6f && p.x > -117 && p.x < 114; float m = kerb ? .33f : .10f; if (!inBed(p, m)) continue; if (!inBed(p, m + .24f)) sz = .55f; if (kerb) p.z += .06f; }"),
 ("{b, b, b}, g.range(s0, s1), g.f()); } }","{b, b, b}, g.range(s0, s1) * sz, g.f()); } }"),
 ("card(P.lod[l], vec3{g.gauss() * .13f, g.gauss() * .13f, .004f}, d, s, sz, sz, 7,","card(P.lod[l], vec3{g.range(-.15f, .15f), g.range(-.15f, .15f), .004f}, d, s, sz, sz, 7,"),
 ('scatter(w, "ivy", 11.f, {"ivy_tuft"}','scatter(w, "ivy", 12.f, {"ivy_tuft"}')])
ed('shaders/gbuffer.frag',[("(mat == HEXP ? .13 : .20)","(mat == HEXP ? .08 : .20)")])
ed('tools/cook_ground.py',[
 ("    def turn(s, k, flip=False):","    def upright(s): return Mat(*(q[::-1].copy() for q in (s.c, s.h, s.r)))      # rows turned over, so that the top of the scan is up on a trunk or wall\n    def turn(s, k, flip=False):"),
 ('save(13, "bark_plane", a,','save(13, "bark_plane", a.upright(),'),('save(14, "bark_rough", a,','save(14, "bark_rough", a.upright(),'),('save(15, "bark_smooth", a,','save(15, "bark_smooth", a.upright(),'),
 ("Two(), -.10, sand(33, (.215, .205, .19), mm), base, 10, 2.4, 3.4,","Two(), -.05, sand(33, (.275, .268, .258), mm), base, 10, 2., 2.8,"),(".7, .7, 6.5, rot=.5, slip=1.)",".6, .6, 4., rot=.5, slip=1.)")])
