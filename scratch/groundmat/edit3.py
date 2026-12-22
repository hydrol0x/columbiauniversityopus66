p='shaders/gbuffer.frag'; s=open(p).read()
a="bool ns = (p.x > -186. && p.x < -146.) || (p.x > 119. && p.x < 148.) || p.x < -330.;"; assert s.count(a)==1
s=s.replace(a,"bool ns = (p.x > -162. && p.x < -122.) || (p.x > 119. && p.x < 148.) || (p.x > -246. && p.x < -227.);"); open(p,'w').write(s)
p='src/trees.cpp'; s=open(p).read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
i=s.index("static void hedge(World& w, const std::vector<vec2>& p, float wd, float h) {"); j=s.index("static void smallPlants(World& w) {")
s=s[:i]+'''// Clipped yew: a rounded, slightly uneven body carrying the shoot texture, with small sprays standing out of it so that the outline is never a straight edge.
static void hedge(World& w, const std::vector<vec2>& p, float wd, float h) {
    int side = w.proto("hedge_side"), top = w.proto("hedge_top"); Rng g(uint64_t(std::fabs(p[0].x * 17 + p[0].y * 31)) + 3); auto& m = w.st; m.frame({0, 0, 0}); m.tint = {}; const float hw = wd / 2 - .045f, H = h - .045f; bool ring = length(p.front() - p.back()) < .05f;
    auto lump = [&](vec2 q, float z) { return .022f * std::sin(q.x * 2.3f + q.y * 2.9f + z * 3) + .016f * std::sin(q.x * 5.7f - q.y * 6.3f + z * 7.1f) + .010f * std::sin(q.x * 11.f + q.y * 12.7f - z * 9); };
    const vec2 pr[8] = {{-hw + .03f, -.04f}, {-hw, .30f * H}, {-hw + .01f, .80f * H}, {-hw + .10f, H - .012f}, {hw - .10f, H - .012f}, {hw - .01f, .80f * H}, {hw, .30f * H}, {hw - .03f, -.04f}}; vec2 pn[8]; for (int k = 0; k < 8; k++) { vec2 d = normalize(pr[std::min(7, k + 1)] - pr[std::max(0, k - 1)]); pn[k] = {-d.y, d.x}; } float arc[8] = {}; for (int k = 1; k < 8; k++) arc[k] = arc[k - 1] + length(pr[k] - pr[k - 1]);
    for (size_t k = 0; k + 1 < p.size(); k++) {
        vec2 a = p[k], b = p[k + 1], d = normalize(b - a), s{-d.y, d.x}; if (k || ring) a = a - d * (hw - .04f); if (k + 2 < p.size() || ring) b = b + d * (hw - .04f); float L = length(b - a); int n = std::max(1, int(L / .55f + .5f)); uint32_t base = uint32_t(m.v.size());
        for (int i = 0; i <= n; i++) { vec2 q = a + d * (L * i / n); float z = w.groundZ(q.x, q.y); for (int e = 0; e < 8; e++) { float o = lump(q + s * pr[e].x, pr[e].y) * (e == 0 || e == 7 ? .3f : 1.f); vec2 c = pr[e] + pn[e] * o; m.vert({q.x + s.x * c.x, q.y + s.y * c.x, z + c.y}, {s.x * pn[e].x, s.y * pn[e].x, pn[e].y}, L * i / n + a.x + a.y, e < 4 ? arc[e] : arc[7] - arc[e], M_HEDGE); } }
        for (int i = 0; i < n; i++) for (uint32_t e = 0; e < 7; e++) { uint32_t o = base + uint32_t(i) * 8 + e; m.i.insert(m.i.end(), {o, o + 1, o + 9, o, o + 9, o + 8}); }
        for (int f = 0; f < 2; f++) { vec2 q = f ? b : a, nn = f ? d : d * -1.f; float z = w.groundZ(q.x, q.y); uint32_t c = uint32_t(m.v.size()); for (int e = 0; e < 8; e++) m.vert({q.x + s.x * pr[e].x, q.y + s.y * pr[e].x, z + pr[e].y}, {nn.x, nn.y, 0}, pr[e].x, pr[e].y, M_HEDGE); for (uint32_t e = 1; e < 7; e++) { if (f) m.i.insert(m.i.end(), {c, c + e, c + e + 1}); else m.i.insert(m.i.end(), {c, c + e + 1, c + e}); } }
        int c = int(L * 38); for (int i = 0; i < c; i++) {
            vec2 q = a + d * (L * g.f()); float u = g.f() * (1.8f * h + wd), z; float yaw = std::atan2(d.y, d.x); vec2 o; bool up = false; if (u < .9f * h) { o = s * -hw; z = h * .06f + u; } else if (u < .9f * h + wd) { o = s * (u - .9f * h - wd / 2) * .92f; z = H; up = true; yaw = g.f() * 6.283f; } else { o = s * hw; z = h * .06f + u - .9f * h - wd; yaw += PI; }
            q = q + o; float gz = w.groundZ(q.x, q.y); uint8_t b2 = uint8_t(188 + g.i(52)); w.put(up ? top : side, {q.x, q.y, gz + z}, yaw + g.gauss() * .3f, 0, 0, up ? Tint{b2, uint8_t(b2 * .98f), uint8_t(b2 * .72f)} : Tint{uint8_t(b2 * .86f), uint8_t(b2 * .90f), uint8_t(b2 * .80f)}, g.range(.75f, 1.2f), g.f()); }
    }
}
'''+s[j:]
i=s.index('    { Proto P; P.name = "hedge_card";'); j=s.index('    // grass tufts: bent')
s=s[:i]+'''    // sprays of yew: on the faces they lean out of the hedge pointing up, on top they lie nearly flat because the shears pass there
    for (int tp = 0; tp < 2; tp++) { Proto P; P.name = tp ? "hedge_top" : "hedge_side"; P.foliage = true; P.nlod = 2; P.dist[0] = 26; P.dist[1] = 80; P.radius = .4f; P.shadow = false; Rng g(uint64_t(tp) + 5); for (int l = 0; l < 2; l++) for (int k = 0; k < (l ? 1 : 2); k++) { float sz = l ? .27f : .21f, a = g.gauss() * .5f + k * PI; vec3 d = tp ? normalize(vec3{std::cos(a), std::sin(a), .26f}) : normalize(vec3{g.gauss() * .45f, -.34f, .85f}), s = normalize(cross(d, tp ? vec3{0, 0, 1} : vec3{g.gauss() * .3f, 1, .3f})); card(P.lod[l], (tp ? vec3{0, 0, -.045f} : vec3{g.gauss() * .06f, .055f, -.08f}) - d * (tp ? sz * .35f : 0.f), d, s, sz, sz, 6, {}, tp ? normalize(vec3{g.gauss() * .2f, g.gauss() * .2f, 1}) : normalize(vec3{g.gauss() * .2f, -.85f, .5f}), .82f, .06f); } w.addProto(std::move(P)); }
'''+s[j:]
r1("P.dist[0] = 9; P.dist[1] = 24; P.radius = .5f; P.shadow = false; Rng g(uint64_t(var) + 40);","P.dist[0] = 5; P.dist[1] = 13; P.radius = .5f; P.shadow = false; Rng g(uint64_t(var) + 40);")
r1("h = g.range(.022f, .058f), wd = (l ? .0052f : .0026f), lean = g.range(.3f, 1.5f);","h = g.range(.010f, .034f), wd = (l ? .0036f : .0021f), lean = g.range(.5f, 2.2f);")
r1("Tint{uint8_t(200 + g.i(40)), uint8_t(172 + g.i(30)), 104} : Tint{uint8_t(120 + g.i(40)), uint8_t(142 + g.i(36)), uint8_t(62 + g.i(20))}","Tint{uint8_t(172 + g.i(36)), uint8_t(152 + g.i(28)), 96} : Tint{uint8_t(122 + g.i(32)), uint8_t(138 + g.i(30)), uint8_t(62 + g.i(18))}")
i=s.index('    { Proto P; P.name = "ivy_tuft";'); j=s.index('    { Proto P; P.name = "litter_leaf";')
s=s[:i]+'''    { Proto P; P.name = "ivy_tuft"; P.foliage = true; P.nlod = 2; P.dist[0] = 16; P.dist[1] = 45; P.radius = .5f; P.shadow = false; Rng g(8); for (int l = 0; l < 2; l++) for (int k = 0; k < (l ? 2 : 5); k++) { float a = k * 2.4f + g.gauss() * .4f, sz = l ? .30f : .23f; vec3 o{std::cos(a), std::sin(a), 0}; vec3 d = normalize(o + vec3{0, 0, g.range(.12f, .55f)}), s = normalize(cross(d, vec3{0, 0, 1})); card(P.lod[l], vec3{g.gauss() * .09f, g.gauss() * .09f, .008f} - o * .04f, d, s, sz, sz, 7, {}, normalize(vec3{g.gauss() * .25f, g.gauss() * .25f, 1}), .86f, .06f); } w.addProto(std::move(P)); }
'''+s[j:]
open(p,'w').write(s)
