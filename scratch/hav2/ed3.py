p='src/copper.h'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n or (n==0 and c>0), (c,a[:100]); s=s.replace(a,b)
i=s.index('// One unit: at each joint'); j=s.index('inline void crestProto(',i)
s=s[:i]+'''// One unit: over each joint a cup .6 wide, open above like a smile, with a knob standing in it; between the cups a flat panel with a rib at each side and a round boss, whose upper edge rolls over.
// Spacing, width of the cups and heights from the owner's photographs from above and from the plaza (1.40 m on Chandler, 1.33 m on Havemeyer), the relief from the films.
struct Crest { const char* name; float len, high, relief = 1, soot = .58f, slope = 0; };                       // length of a unit, height of the panels; the knobs stand .15 higher
static const Crest CR_CHANDLER{"cu_crest", 1.403f, .51f}, CR_HAVEMEYER{"cu_crestH", 1.33f, .50f, .75f, .42f};
inline float crestTop(const Crest& k, float x) { const float L = k.len / 2, c = std::fabs(x), e = L - c; if (e < .10f) return k.high + .15f - .06f * (e / .10f) * (e / .10f); if (e < .30f) return k.high - .09f + .35f * std::max(0.f, e - .16f); return k.high - .03f + .03f * std::sqrt(std::fabs(std::cos(PI * 1.5f * c / (L - .30f)))); }      // height of the edge; x from the middle of the unit
inline float crestOut(const Crest& k, float x, float v, float& dark) {     // relief; v 0..1 from foot to edge
    float h = k.high, z = v * crestTop(k, x), c = std::fabs(x), e = k.len / 2 - c, o = .015f; auto g = [](float d, float s) { return std::exp(-d * d / (s * s)); }; auto dome = [](float d) { return std::sqrt(std::max(0.f, 1 - d * d)); };
    o = std::max(o, .050f * dome((z - .055f) / .06f)); dark = .7f * g(z - .125f, .02f);
    if (e > .30f) { float r = std::sqrt(c * c + (z - .50f * h) * (z - .50f * h)); o += .045f * g(e - .372f, .024f) + .065f * dome(r / .10f); dark = std::max(dark, std::max(.85f * g(e - .318f, .018f), .45f * g(r - .125f, .03f))); o += .085f * smoothstep(.83f, 1.f, v); dark = std::max(dark, .8f * g(v - .79f, .05f)); }
    else { float zc = h * .82f, r = std::sqrt(e * e + (z - zc) * (z - zc)); if (z < zc) { o += .10f * g(r - .225f, .055f) + (r > .27f ? .02f : 0.f); dark = std::max(dark, .95f * g(r - .115f, .05f)); dark = std::max(dark, .35f * smoothstep(.27f, .33f, r)); } if (e < .1005f && z > zc - .04f) o += .035f + .075f * dome((z - h - .03f) / .13f) * dome(e / .105f); else if (z > zc) dark = std::max(dark, .5f); }
    return o * k.relief; }
'''+s[j:]
i=s.index('    const std::vector<float> E[3] = '); j=s.index(' const int nz[3]',i)
s=s[:i]+'''    const std::vector<float> E[3] = {{0, .05f, .09f, .10f, .102f, .14f, .18f, .22f, .26f, .299f, .301f, .325f, .345f, .37f, .395f, .43f, L - .10f, L - .05f, L}, {0, .09f, .10f, .102f, .18f, .25f, .299f, .301f, .345f, .37f, .40f, L - .10f, L}, {0, .10f, .102f, .299f, .301f, L}};'''+s[j:]
# sheets: any polygon
R('inline void sheets(MeshBuilder& b, vec3 a, vec3 c, vec3 d, vec3 e, const Sheets& q) {\n    vec3 n = normalize(cross(c - a, d - a)); if (n.z < 0) { std::swap(a, c); std::swap(d, e); n = n * -1.f; } const vec3 ax = normalize(c - a), up = normalize(cross(n, ax));',
  'inline void sheets(MeshBuilder& b, const std::vector<vec3>& G, vec3 ax, const Sheets& q) {      // G: outline of a flat slope, ax: level direction along it\n    const vec3 a = G[0]; vec3 n{0, 0, 0}; for (size_t i = 1; i + 1 < G.size(); i++) n = n + cross(G[i] - a, G[i + 1] - a); n = normalize(n); if (n.z < 0) n = n * -1.f; ax = normalize(ax - n * dot(ax, n)); vec3 up = normalize(cross(n, ax)); if (up.z < 0) { ax = ax * -1.f; up = up * -1.f; }')
R('std::vector<vec2> P{flat(a), flat(c), flat(d)}; if (length(e - d) > .01f) P.push_back(flat(e)); float s0','std::vector<vec2> P; float ar = 0; for (auto& g : G) P.push_back(flat(g)); for (size_t i = 0; i < P.size(); i++) { vec2 u = P[i], w = P[(i + 1) % P.size()]; ar += u.x * w.y - u.y * w.x; } if (ar < 0) std::reverse(P.begin(), P.end()); float s0')
s=s.rstrip()+'\ninline void sheets(MeshBuilder& b, vec3 a, vec3 c, vec3 d, vec3 e, const Sheets& q) { std::vector<vec3> G{a, c, d}; if (length(e - d) > .01f) G.push_back(e); sheets(b, G, c - a, q); }      // a, c: eave; d, e: top edge over c and a\n'
R('and flat welts across the columns, staggered. a, c: eave; d, e: top edge over c and a (d = e: a triangle).','and flat welts across the columns, staggered.')
open(p,'w').write(s)

p='src/b_havemeyer.cpp'; s=open(p).read()
i=s.index('// Havemeyer Hall (BIN'); j=s.index('#include "campus.h"')
s=s[:i]+'''// Havemeyer Hall (BIN 1084468, McKim, Mead & White 1896-98). Every bay, storey and moulding of the old hall was measured on two Library of Congress plates of about 1900 and 1903 by camera
// resection on the surveyed corners (they agree to 1-3 cm), then checked and corrected on the 4K films (seconds 418 to 502) and on the owner's photograph from above. The plates make the hall
// 2 % too tall: the cresting stands at 67.85 on the lidar of 2017, so squeeze() brings all heights above the water table down to it.
//   plinth to the water table 47.78 | first storey 47.8-51.5 | second 53.8-57.2 | third 59.3-62.3 | belt 63.0-64.2 | attic 64.3-66.5 | dentils 66.8 | stone cornice 67.45 (all before squeeze) |
//   copper cresting 67.85 | ridge 72.8 | chimneys 75.8. Broadway stands 7 m lower on a stone basement. Roof: b_havemeyer_roof.cpp; Havemeyer Extension: b_havemeyer_wing.cpp; Chandler: b_chandler.cpp.
// South front: pavilion of 3 bays, pair of windows, pedimented centre behind a Tuscan porch, pair, pavilion. Ends: 3 + 1 + 3 bays, the one in stone.
'''+s[j:]
R('float hz(float z) { return z - ZF; }','''float hz(float z) { return z - ZF; }
struct Mark { size_t v; std::vector<size_t> n; }; Mark mark(World& w) { Mark m{w.st.v.size(), {}}; for (auto& q : w.inst) m.n.push_back(q.size()); return m; }
void squeeze(World& w, const Mark& m) {                                    // everything built since the mark: heights over 47.72 times .981
    const float K = .981f, Z = 47.72f; auto f = [&](float z) { return z > Z ? Z + (z - Z) * K : z; }; for (size_t v = m.v; v < w.st.v.size(); v++) w.st.v[v].p.z = f(w.st.v[v].p.z);
    for (size_t k = 0; k < w.inst.size(); k++) { const std::string& nm = w.protos[k].name; bool own = nm.compare(0, 3, "hv_") == 0 && nm != "hv_dent"; for (size_t i = k < m.n.size() ? m.n[k] : 0; i < w.inst[k].size(); i++) { Inst& q = w.inst[k][i]; if (q.p.z <= Z) continue; q.p.z = f(q.p.z); if (q.hh > 0) q.hh *= K; else if (own) q.scale *= K; } }
}''')
R('''v.n = packN(normalize(vec3{q.x * .45f, q.y, q.z * .45f})); } } w.addProto''','''v.n = packN(normalize(vec3{q.x * .45f, q.y, q.z * .45f})); v.ex[2] = uint8_t(&l == &p.lod[0] ? 96 + v.ex[2] * 159 / 255 : 150 + v.ex[2] * 105 / 255); } } w.addProto''')
R('fp(f, x, y, ZF + ATT + .06f), f.yaw, 0, 0, sp.stone); }','fp(f, x, y, ZF + ATT + .06f), f.yaw, 0, 0, sp.stone); MeshBuilder& b = w.st; b.frame(fp(f, x, y, ZF), f.yaw); b.tint = sp.stone; b.box({-.50f, -.012f, ATT}, {.50f, .02f, EAVE - .15f}, L, 8); b.tint = {}; b.frame({0, 0, 0}); }')
R('Rng& r, float zb = 0, int st0 = 0) {      // brick between a and c with its windows','Rng& r, float zb = 0, int st0 = 0, float sa = 0, float sc = 0) {      // brick between a and c with its windows; sa, sc: width of the carved slabs at its ends')
R('std::vector<vec2> ed{{a, a}};','std::vector<vec2> ed{{a + sa, a + sa}};'); R('ed.push_back({c, c}); b.frame','ed.push_back({c - sc, c - sc}); b.frame')
R('field(w, side, f, 0, c0, 0, l, la, r); field(w, side, f, c1, f.len, 0, q, qa, r);','field(w, side, f, 0, c0, 0, l, la, r, 0, 0, 1.03f, 0); field(w, side, f, c1, f.len, 0, q, qa, r, 0, 0, 0, 1.03f);')
R("{m + 4.9f, 'W'}}, at, r); slabs","{m + 4.9f, 'W'}}, at, r, 0, 0, 1.03f, 1.03f); slabs")
R("{{XC + s * 5.10f, 'a'}}, r); for","{{XC + s * 5.10f, 'a'}}, r, 0, 0, s < 0 ? 1.03f : 0, s < 0 ? 0 : 1.03f); for")
R('rd, rd.empty() ? 0 : .2f, BRK); }','''rd, rd.empty() ? 0 : .2f, BRK);
        b.tint = {104, 92, 92}; const float yy = y + .041f, k = .055f, x0 = in.x - in.hw, x1 = in.x + in.hw; for (vec2 e : {vec2{in.z1, in.z1 + k}, vec2{in.z0 - k, in.z0}}) b.quad({x0 - k, yy, e.x}, {x1 + k, yy, e.x}, {x1 + k, yy, e.y}, {x0 - k, yy, e.y}, BRK); for (vec2 e : {vec2{x0 - k, x0}, vec2{x1, x1 + k}}) b.quad({e.x, yy, in.z0}, {e.y, yy, in.z0}, {e.y, yy, in.z1}, {e.x, yy, in.z1}, BRK); b.tint = sp.brick; }      // the sunk border shows as a dark line''')
# belt, cornice, dentils
R('run(b, O, false, belt, 0, L); run(b, NS, false, belt, 0, L);','''run(b, O, false, belt, 0, L); run(b, NS, false, belt, 0, L);
    { Rng q(hash2(sp.bin, 78)); for (size_t k = 0; k + 1 < O.size(); k++) { vec2 u = O[k], v = O[k + 1], d = v - u; float len = length(d); if (len < 1.5f) continue; b.frame({u.x, u.y, ZF}, std::atan2(d.y, d.x)); for (float x = .15f; x < len - .5f;) { float l = .3f + 1.0f * q.f(), h = .03f + .20f * q.f() * q.f(), e = std::min(x + l, len - .15f); if (q.f() < .55f) { b.tint = mas_dim(sp.stone, .62f + .22f * q.f()); b.poly({{x, -.0225f, hi - .302f}, {x + .05f, -.0225f, hi - .302f - h * .7f}, {(x + e) / 2, -.0225f, hi - .302f - h * (.4f + .6f * q.f())}, {e - .06f, -.0225f, hi - .302f - h}, {e, -.0225f, hi - .302f}}, L); } x = e + .03f; } } b.frame({0, 0, ZF}); b.tint = sp.stone; }      // soot under the upper moulding of the belt''')
R('{ const std::vector<Prof> c0(cor.begin(), cor.begin() + 7), c1(cor.begin() + 6, cor.end()); for (auto& P : {O, NS}) { b.tint = {186, 180, 176}; run(b, P, false, c0, 0, L); b.tint = STAIN; run(b, P, false, c1, 0, L); } b.tint = sp.stone; }',
  '{ auto part = [&](int i, int j, Tint t) { b.tint = t; for (auto& P : {O, NS}) run(b, P, false, std::vector<Prof>(cor.begin() + i, cor.begin() + j + 1), 0, L); }; part(0, 4, {190, 184, 178}); part(4, 5, {92, 86, 82}); part(5, 8, {132, 124, 118}); part(8, 10, {186, 178, 170}); part(10, 14, {124, 122, 114}); b.tint = sp.stone; }      // black between the dentils and where the gutter drips on the corona')
R('std::atan2(d.y, d.x), 0, 0, {176, 168, 162}); } } };','std::atan2(d.y, d.x), 0, 0, mas_dim({188, 180, 172}, .62f + .45f * hashf(int(hash2(int(k), q)), 4))); } } };')
R('void bands(World& w) {','Tint mas_dim(Tint t, float k) { return {uint8_t(std::min(255.f, t.r * k)), uint8_t(std::min(255.f, t.g * k)), uint8_t(std::min(255.f, t.b * k))}; }\nvoid bands(World& w) {')
# plinth
i=s.index('const std::vector<Prof> wt{{.38f, -1.20f}'); j=s.index('    auto O = outlineH(true); std::vector<vec2> a(O.begin()',i)
s=s[:i]+'''const std::vector<Prof> wt{{.20f, -.915f}, {.185f, -.90f}, {.185f, -.72f}, {.16f, -.70f}, {.13f, -.67f}, {.115f, -.65f}, {.115f, -.225f}, {.10f, -.215f}, {.145f, -.20f}, {.145f, -.03f}, {.125f, -.008f}, {0, .012f}},
        gr{{.38f, -1.20f}, {.40f, -1.185f}, {.40f, -1.145f}, {.375f, -1.13f}, {.39f, -1.11f}, {.42f, -1.08f}, {.43f, -1.04f}, {.42f, -1.0f}, {.39f, -.965f}, {.34f, -.945f}, {.20f, -.915f}}; const Tint GR{206, 186, 172};      // limestone above, a course of pinkish granite below (second 480)
'''+s[j:]
R('{.38f, -1.20f}}, 0, L);\n    { Rng q','{.38f, -1.20f}}, 0, M_GRANITE); for (auto& P : {a2, c}) run(b, P, false, gr, 0, M_GRANITE); b.tint = sp.stone; run(b, {a[0], a[1]}, false, gr, 0, L);\n    { Rng q')
R('size_t v0 = b.v.size(); for (auto& P : {a2, c}) run(b, P, false, {{.385f','size_t v0 = b.v.size(); b.tint = GR; for (auto& P : {a2, c}) run(b, P, false, {{.385f')
# build
R('    parts(w); southFront(w);','    parts(w); const Mark m0 = mark(w); southFront(w);'); R('bands(w); pediment(w); plinth(w);','bands(w); pediment(w); squeeze(w, m0); plinth(w);')
R("Rng r(hash2(sp.bin, 46)); field(w, N,","Rng r(hash2(sp.bin, 46)); const Mark m0 = mark(w); field(w, N,"); R("{LEN - XC + 9.0f, 'a'}}, r, -8.f, 1);","{LEN - XC + 9.0f, 'a'}}, r, -8.f, 1); squeeze(w, m0);")
i=s.index("    // the wing's windows: flat stone frame"); j=s.index('\n}\n// ---- masonry',i); s=s[:i].rstrip()+s[j:]
open(p,'w').write(s)
