p='src/area_earlcourt.cpp'; s=open(p).read()
a=s.index("// two steel rails with seven posts each"); e=s.index("void build(World& w)",a)
s=s[:a]+"""// two steel rails with eight posts each, on the second and third step and then on every third (feb21 388, drone2 300); the steps are those of b_earl.cpp
void rails(World& w) {
    MeshBuilder& m = w.st; const float xt = -67.0f, run = .463f, ztop = 49.29f; const float zg = std::min(w.groundZ(-56.9f, .40f), 46.4f); const int n = 22; const float rise = (ztop - zg) / n; m.frame({0, 0, 0});
    for (float y : {-.96f, 1.62f}) { m.tint = {186, 184, 168}; auto at = [&](float j) { return vec3{xt + (j - .5f) * run, y, ztop - j * rise}; }; std::vector<vec3> t; const vec3 a = at(2), e = at(21), d = normalize(e - a); t.push_back(a - d * .42f + vec3{0, 0, .915f}); t.push_back(a + vec3{0, 0, .915f}); t.push_back(e + vec3{.05f, 0, .895f}); t.push_back(e + vec3{.10f, 0, .855f}); m.tube(t, .0215f, 9, M_ALU);
        for (int k : {2, 3, 6, 9, 12, 15, 18, 21}) { const vec3 p = at(float(k)); m.cyl(p, p + vec3{0, 0, .90f}, .0165f, .0165f, 8, M_ALU, false); m.lathe({{.034f, 0}, {.034f, .012f}, {.024f, .026f}, {.0165f, .03f}}, 10, p, M_ALU); }
        const vec3 p = a, q = e; const vec3 u{0, 0, .92f}; for (vec3 v : {p, q, q + u, p, q + u, p + u}) w.colTri.push_back(v); } m.tint = {};
}
"""+s[e:]
open(p,'w').write(s)
