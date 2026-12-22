def edit(p,L):
    s=open(p).read()
    for a,b in L:
        assert s.count(a)==1,(p,a[:80],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('tools/campus_layout.py',[
('(40.34, -122.7, 3.05)','(40.34, -122.7, 3.6)'),
('add("ivy", "fivy", Polygon(','add("mulch", "fivy", Polygon('),
('R(41.6, -120.2, 49.2, -118.95)','R(41.6, -120.26, 49.2, -118.95)'),
('(-75.47, -174.9), (-50.6, -131.9), ','(-75.47, -174.9), (-76.5, -187.5), (-50.6, -131.9), '),
])
edit('src/area_southwest.cpp',[
('b.tint = GRA; b.box({x0, y0, 39.1f}, {x1, yn, zt}, M_CONCRETE, 16);','b.tint = {250, 246, 240}; b.box({x0, y0, 39.1f}, {x1, yn, zt}, M_CONCRETE, 16);'),
('auto& v = w.ground["ivy"]; const float gx[]','auto& v = w.ground["mulch"]; const float gx[]'),
('for (int k = 0; k < 15; k++) w.put("shrub_loose", {r.range(-77.3f, -74.0f), r.range(-188.3f, -185.0f), zt - .08f}, r.f() * 6.28f, 0, 0, {uint8_t(120 + r.i(30)), uint8_t(158 + r.i(30)), uint8_t(150 + r.i(30))}, r.range(.5f, .75f), r.f());','for (int k = 0; k < 14; k++) w.put("shrub_loose", {r.range(-77.3f, -74.0f), r.range(-188.3f, -185.0f), zt - .10f}, r.f() * 6.28f, 0, 0, {uint8_t(110 + r.i(30)), uint8_t(136 + r.i(30)), uint8_t(132 + r.i(30))}, r.range(.24f, .36f), r.f());\n    ivy(w, {{-77.7f, -188.7f}, {-77.7f, -184.7f}, {-73.8f, -184.7f}, {-73.8f, -188.7f}}, 7.f, zt - .02f, 5);'),
('void cornerBed(World& w) {','''void ivy(World& w, const std::vector<vec2>& p, float n, float z, uint64_t seed) {      // winter ivy, greyer than the summer sort: tufts n to the square metre
    if (w.proto("ivy_tuft") < 0) return; Rng r(seed); vec2 lo = p[0], hi = p[0]; for (vec2 q : p) { lo.x = std::min(lo.x, q.x); lo.y = std::min(lo.y, q.y); hi.x = std::max(hi.x, q.x); hi.y = std::max(hi.y, q.y); }
    for (int k = 0; k < int((hi.x - lo.x) * (hi.y - lo.y) * n); k++) { vec2 q{r.range(lo.x, hi.x), r.range(lo.y, hi.y)}; bool in = false; for (size_t i = 0, j = p.size() - 1; i < p.size(); j = i++) if ((p[i].y > q.y) != (p[j].y > q.y) && q.x < (p[j].x - p[i].x) * (q.y - p[i].y) / (p[j].y - p[i].y) + p[i].x) in = !in; if (!in) continue; const uint8_t g = uint8_t(150 + r.i(50)); w.put("ivy_tuft", {q.x, q.y, z > 0 ? z : w.groundZ(q.x, q.y)}, r.f() * 6.28f, 0, 0, {uint8_t(g), uint8_t(g * .93f), uint8_t(g * .95f)}, r.range(.7f, 1.2f), r.f()); }
}
// Earth showing under the edge of a lawn that lies a little higher than the kerb or path beside it.
void lip(World& w, const std::vector<vec2>& p, float in, float deep) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = {92, 86, 74}; for (size_t k = 0; k + 1 < p.size(); k++) { const vec2 d = normalize(p[k + 1] - p[k]), o{d.y * in, -d.x * in}; const int n = std::max(1, int(length(p[k + 1] - p[k]) / 1.2f)); for (int i = 0; i < n; i++) { const vec2 a = mix(p[k], p[k + 1], float(i) / n), c = mix(p[k], p[k + 1], float(i + 1) / n); const float za = w.groundZ(a.x + o.x, a.y + o.y), zc = w.groundZ(c.x + o.x, c.y + o.y); b.quad({c.x, c.y, zc - deep}, {a.x, a.y, za - deep}, {a.x, a.y, za + .004f}, {c.x, c.y, zc + .004f}, M_CONCRETE); b.quad({a.x, a.y, za - deep}, {c.x, c.y, zc - deep}, {c.x, c.y, zc + .004f}, {a.x, a.y, za + .004f}, M_CONCRETE); } } b.tint = {};
}
void cornerBed(World& w) {'''),
('cornerBed(w); }','cornerBed(w);\n    ivy(w, {{-92.0f, -188.4f}, {-92.0f, -185.3f}, {-82.3f, -185.1f}, {-81.2f, -185.7f}, {-80.75f, -186.9f}, {-80.75f, -188.4f}}, 13.f, 0, 11);\n    lip(w, {{-76.62f, -184.3f}, {-76.62f, -146.2f}}, .08f, .3f); lip(w, {{-91.3f, -155.4f}, {-91.3f, -179.6f}, {-89.4f, -181.6f}, {-83.2f, -181.6f}, {-81.6f, -180.0f}, {-81.6f, -155.2f}, {-83.1f, -153.6f}, {-89.6f, -153.6f}, {-91.3f, -155.4f}}, -.08f, .3f); }'),
])
