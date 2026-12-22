p='src/b_lerner.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
R("if (t.p.x < -50) continue; t.p.x = -41.2f; }","continue; }")
R("t.species = \"honeylocust\"; w.trees.push_back(t);","t.species = \"honeylocust\"; w.trees.push_back(t);\n    for (auto q : {vec4{-43.3f, -211.9f, .34f, 6}, vec4{-43.75f, -220.2f, .40f, 5}, vec4{-43.6f, -231.f, .36f, 5}, vec4{-43.6f, -241.5f, .36f, 5}}) { Tree b; b.p = {q.x, q.y, w.groundZ(-47.5f, q.y)}; b.dbh = q.z; b.species = q.w == 6 ? \"crab apple\" : \"Callery pear\"; w.trees.push_back(b); }")
R("    // trees and lamps where the walk shows them\n","""    // raised planting bed along Butler's west wall
    { const float bx0 = -45.32f, bx1 = -40.6f, by0 = -248.f, by1 = -208.45f; for (auto& kv : w.ground) { std::vector<SurfTri> o, q; for (auto& t : kv.second) { bool in = std::max({t.a.x, t.b.x, t.c.x}) > bx0 && std::min({t.a.x, t.b.x, t.c.x}) < bx1 && std::max({t.a.y, t.b.y, t.c.y}) > by0 && std::min({t.a.y, t.b.y, t.c.y}) < by1; (in ? q : o).push_back(t); } if (q.empty()) continue; for (float c : {bx0, bx1}) cut(q, {1, 0}, c); for (float c : {by0, by1}) cut(q, {0, 1}, c); for (auto& t : q) { vec3 c = (t.a + t.b + t.c) * (1 / 3.f); if (c.x < bx0 || c.x > bx1 || c.y < by0 || c.y > by1) o.push_back(t); } kv.second.swap(o); }
      auto& v = w.ground["ivy"]; for (int k = 0; k < 26; k++) for (int i = 0; i < 3; i++) { float a = mixf(by0, by1, k / 26.f), b = mixf(by0, by1, (k + 1) / 26.f), x0 = mixf(bx0, bx1, i / 3.f), x1 = mixf(bx0, bx1, (i + 1) / 3.f), za = w.groundZ(-47.5f, a) + .11f, zb = w.groundZ(-47.5f, b) + .11f; vec3 A{x0, a, za}, B{x1, a, za}, C{x1, b, zb}, D{x0, b, zb}; v.push_back({A, B, C}); v.push_back({A, C, D}); } }
    // trees and lamps where the walk shows them
""")
R("    void outside() {\n","""    // broad-leaved evergreens in the bed beside Butler: a mound of leaf cards, one unit high
    void shrubs() {
        { Proto P; P.name = "lerner_shrub"; P.foliage = true; P.nlod = 3; P.dist[0] = 18; P.dist[1] = 55; P.dist[2] = 260; P.radius = 1.1f; for (int l = 0; l < 3; l++) { Rng g(23); const int n = l == 0 ? 620 : l == 1 ? 190 : 60; const float sz = l == 0 ? .17f : l == 1 ? .29f : .50f; for (int k = 0; k < n; k++) { float u = (k + .5f) / n, a = k * 2.39996f + g.gauss() * .3f, el = std::asin(u * .98f), lump = 1 + .13f * std::sin(a * 3 + 1) * std::cos(el * 4) + .08f * std::sin(a * 5 + el * 7), r = (.86f + .16f * g.f()) * lump; vec3 o{std::cos(a) * std::cos(el), std::sin(a) * std::cos(el), std::sin(el)}, b{o.x * .72f * r, o.y * .72f * r, .06f + o.z * .88f * r};
                vec3 N = normalize(o + vec3{0, 0, .35f}), d = normalize(o * .6f + vec3{g.gauss(), g.gauss(), g.gauss() + .5f} * .45f), t = normalize(cross(d, vec3{g.gauss(), g.gauss(), 1})); b = b - d * (sz * .4f); uint32_t base = uint32_t(P.lod[l].v.size()); uint8_t c = uint8_t(150 + g.i(80)); const vec3 q[4] = {b - t * (sz / 2), b + t * (sz / 2), b + t * (sz / 2) + d * sz, b - t * (sz / 2) + d * sz}; const float uv[4][2] = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
                for (int i = 0; i < 4; i++) { Vtx v{}; v.p = q[i]; v.n = packN(normalize(N + (q[i] - b) * .8f)); v.u = uv[i][0]; v.v = uv[i][1]; v.c[0] = c; v.c[1] = c; v.c[2] = c; v.mat = 3; v.ex[0] = 128; v.ex[1] = 10; v.ex[2] = uint8_t(clampf((i < 2 ? 95 : 175) + 80 * b.z, 0, 255)); v.ex[3] = 255; P.lod[l].v.push_back(v); } for (uint32_t i : {0u, 1u, 2u, 0u, 2u, 3u}) P.lod[l].i.push_back(base + i); } } w.addProto(std::move(P)); }
        int id = w.proto("lerner_shrub"); Rng g(31); auto put = [&](float x, float y, float h, Tint t) { vec3 p{x, y, gz(-47.5f, y) + .05f}; w.put(id, p, g.f() * 6.28f, 0, 0, t, h, g.f()); m.frame(p, 0, h); m.tint = {40, 48, 34}; m.lathe({{.50f, 0}, {.58f, .3f}, {.44f, .68f}, {.02f, .84f}}, 10, {0, 0, 0}, M_IVY); m.frame({0, 0, 0}); m.tint = {}; };
        const Tint dk{84, 104, 72}, md{116, 132, 78}, yl{190, 178, 92}, rd{150, 74, 62}; put(-42.2f, -214.2f, 1.75f, dk); put(-41.7f, -211.9f, 1.35f, md); put(-43.6f, -215.3f, 1.55f, dk); put(-44.4f, -213.4f, .80f, yl); put(-42.9f, -210.1f, .75f, yl); put(-44.6f, -210.7f, .50f, md); put(-41.6f, -209.4f, 1.0f, md); put(-44.5f, -216.9f, 1.0f, rd); put(-42.1f, -217.2f, 1.7f, dk); for (float y = -219.6f; y > -246; y -= 2.3f) { put(-42.0f + g.gauss() * .2f, y, g.range(1.1f, 1.7f), g.f() < .6f ? dk : md); if (g.f() < .75f) put(-44.0f + g.gauss() * .15f, y - 1.1f, g.range(.55f, 1.0f), g.f() < .3f ? yl : g.f() < .4f ? rd : md); }
        m.tint = {}; kerb({{-43.05f, -208.45f}, {-45.32f, -208.45f}, {-45.32f, -248.f}, {-40.7f, -248.f}}, false);
    }
    void outside() {
        shrubs();
""")
open(p,'w').write(s)
