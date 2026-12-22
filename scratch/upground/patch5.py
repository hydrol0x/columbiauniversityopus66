import re
f='src/area_uppercampus.cpp'; s=open(f).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('if (s) std::reverse(p.begin(), p.end()); copedWall(w, p, .32f, 46.0f, {46.98f}, M_GRANITE, BL, M_GRANITE, BC, .07f, .03f, true); }',
  '''if (s) std::reverse(p.begin(), p.end());
        for (int q = 0; q < 2; q++) { std::vector<vec2> o; for (size_t k = 0; k < p.size(); k++) { const vec2 a = p[k], b = p[(k + 1) % p.size()]; o.push_back(mix(a, b, .25f)); o.push_back(mix(a, b, .75f)); } p.swap(o); }      // round, as in tools/campus_layout.py
        copedWall(w, p, .32f, 46.0f, {46.98f}, M_BLUESTONE, BL, M_BLUESTONE, BC, .07f, .03f, true);
        // upright joints of the facing slabs and of the coping, every metre and a half (372)
        m.tint = {60, 66, 72}; float run = 0; for (size_t k = 0; k < p.size(); k++) { const vec2 a = p[k], b = p[(k + 1) % p.size()], d = normalize(b - a), n{d.y, -d.x}; const float L = length(b - a); for (; run < L; run += 1.5f) { const vec2 c = a + d * run; m.frame({c.x, c.y, 0}, std::atan2(d.y, d.x)); m.quad({-.004f, -.162f, 46.2f}, {.004f, -.162f, 46.2f}, {.004f, -.162f, 46.91f}, {-.004f, -.162f, 46.91f}, M_CONCRETE); m.quad({.60f, -.192f, 46.91f}, {.606f, -.192f, 46.91f}, {.606f, -.192f, 46.98f}, {.60f, -.192f, 46.98f}, M_CONCRETE); m.quad({.60f, -.19f, 46.982f}, {.606f, -.19f, 46.982f}, {.606f, .19f, 46.982f}, {.60f, .19f, 46.982f}, M_CONCRETE); } run -= L; (void)n; } m.frame({0, 0, 0}); }''')
i=s.index('    // raised beds in front of Uris: clipped box ball'); j=s.index('\n}',i); s=s[:i]+'    // the planting of the raised beds in front of Uris: area_lowgrounds.cpp'+s[j:]
r('{21.5f, 50.3f, w.groundZ(21.5f, 50.3f)}, 1.1f','{21.5f, 50.3f, w.groundZ(21.5f, 50.3f)}, 1.1f')
r('for (float x = -12.6f; x < 12.7f; x += 1.2f) place(w, "uc_hoop", x, 43.35f);','for (float x = -12.6f; x < 12.7f; x += 1.2f) place(w, "uc_hoop", x, 43.35f); for (int k = 0; k < 9; k++) for (float x : {27.2f + 1.2f * k, -38.4f + 1.2f * k}) place(w, "uc_hoop", x, 43.42f);      // and along the lawns of the two planes (396)')
open(f,'w').write(s)
f='src/area_plates.cpp'; s=open(f).read()
r('on("access_post", 43.4f, 16.5f, -60, .72f); on("access_fayer", 43.4f, 16.5f, -60, .72f);','on("access_post", 43.4f, 17.4f, -60, .72f); on("access_fayer", 43.4f, 17.4f, -60, .72f); on("access_post", -54.3f, 9.9f, 90, .72f); on("map_stand", 29.3f, -42.1f, 0);')
open(f,'w').write(s)
f='src/area_lowgrounds.cpp'; s=open(f).read()
r('// kind, x, y, scale; colours of late December\n','''// blue-grey flags of the two courts before Uris, four by three feet, joints in line (372, 390, 396)
void flags(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); Rng g(43); const float Y0 = 43.2f, Y1 = 59.9f, X[2][2] = {{13.05f, 26.75f}, {-27.4f, -13.65f}};
    for (auto& q : X) {
        const float dx = q[1] - q[0], dy = Y1 - Y0, z[4] = {w.groundZ(q[0] + .1f, Y0 + .5f), w.groundZ(q[1] - .1f, Y0 + .5f), w.groundZ(q[1] - .1f, Y1 - .1f), w.groundZ(q[0] + .1f, Y1 - .1f)}; const int nx = int(dx / 1.22f + .5f), ny = int(dy / .92f + .5f);
        auto P = [&](float u, float v) { return vec3{q[0] + dx * u, Y0 + dy * v, mixf(mixf(z[0], z[1], u), mixf(z[3], z[2], u), v) + .009f}; };
        m.tint = {74, 80, 84}; m.quad(P(0, 0) - vec3{0, 0, .004f}, P(1, 0) - vec3{0, 0, .004f}, P(1, 1) - vec3{0, 0, .004f}, P(0, 1) - vec3{0, 0, .004f}, M_CONCRETE);
        const float ex = .004f / dx, ey = .004f / dy; for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { const int k = g.i(26), b = g.i(12); m.tint = {uint8_t(196 + k), uint8_t(204 + k - b / 3), uint8_t(212 + k - b)}; m.quad(P(float(i) / nx + ex, float(j) / ny + ey), P(float(i + 1) / nx - ex, float(j) / ny + ey), P(float(i + 1) / nx - ex, float(j + 1) / ny - ey), P(float(i) / nx + ex, float(j + 1) / ny - ey), M_BLUESTONE); }
    }
    m.tint = {};
}
// medieval wellhead on the lawn before Earl Hall: eight sides with pointed niches and worn figures under a heavy rim (seen from the air only: drone1 170, 172; the figures are guessed)
void wellhead(World& w, float x, float y) {
    MeshBuilder& m = w.st; const float z = w.groundZ(x, y) - .03f; const Tint ST{214, 206, 190}, SH{150, 143, 130}; m.frame({x, y, z}); m.tint = ST;
    m.lathe({{.66f, 0}, {.66f, .12f}, {.60f, .15f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false); m.lathe({{.60f, .15f}, {.53f, .21f}, {.53f, .84f}, {.58f, .88f}, {.60f, .93f}, {.60f, 1.0f}, {.57f, 1.03f}, {.44f, 1.03f}, {.41f, 1.0f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false);
    m.tint = SH; m.lathe({{.41f, 1.0f}, {.41f, .45f}, {.0f, .45f}}, 8, {0, 0, 0}, M_LIMESTONE, PI / 8, 2 * PI + PI / 8, false);
    const float ap = .53f * std::cos(PI / 8), hw = .53f * std::sin(PI / 8); for (int k = 0; k < 8; k++) {
        m.frame({x, y, z}, k * PI / 4); const float f = -ap, b = hw - .045f; std::vector<vec3> arch; for (int i = 0; i <= 6; i++) { const float t = i / 6.f * 1.047f; arch.push_back({b - 2 * b * (1 - std::cos(t)), f, .50f + 2 * b * .86f * std::sin(t) * .9f}); } std::vector<vec3> rib{{b, f - .008f, .24f}}; for (auto& q : arch) rib.push_back({q.x, f - .008f, q.z}); for (int i = 5; i >= 0; i--) rib.push_back({-arch[size_t(i)].x, f - .008f, arch[size_t(i)].z}); rib.push_back({-b, f - .008f, .24f});
        std::vector<vec3> in; for (auto& q : rib) in.push_back({q.x, f - .003f, q.z}); std::reverse(in.begin(), in.end()); std::vector<vec3> in2(in.rbegin(), in.rend()); m.tint = SH; m.poly(vec3(cross(in2[1] - in2[0], in2[2] - in2[0])).y < 0 ? in2 : in, M_LIMESTONE); m.tint = ST; m.tube(rib, .017f, 6, M_LIMESTONE); m.tube({{-hw, f, .22f}, {hw, f, .22f}}, .02f, 6, M_LIMESTONE);
        m.lathe({{.055f, 0}, {.062f, .10f}, {.045f, .26f}, {.05f, .32f}, {.02f, .37f}}, 8, {0, f - .005f, .24f}, M_LIMESTONE); m.sphere({0, f - .012f, .65f}, {.034f, .034f, .042f}, 8, M_LIMESTONE); }
    m.frame({0, 0, 0}); m.tint = {}; for (int k = 0; k < 8; k++) { const vec3 a{x + .6f * std::cos(k * PI / 4), y + .6f * std::sin(k * PI / 4), z}, b{x + .6f * std::cos((k + 1) * PI / 4), y + .6f * std::sin((k + 1) * PI / 4), z}, u{0, 0, 1}; for (vec3 q : {a, b, b + u, a, b + u, a + u}) w.colTri.push_back(q); }
}
// kind, x, y, scale; colours of late December
''')
r('''    for (auto& b : B) { std::string n = b.n; if''','''    // thicket of bare red-brown twigs between the west walk and the lawn before Earl and Lewisohn (drone1 170, drone2 284)
    for (float y = -42.4f; y < -14.6f; y += 1.12f) for (float x = -52.2f; x < -44.5f; x += 1.2f) { if (y > -17.6f && x > -46.0f) continue; B.push_back({"shrub_twig", x + g.range(-.4f, .4f), y + g.range(-.4f, .4f), g.range(1.0f, 1.3f), {uint8_t(176 + g.i(40)), uint8_t(120 + g.i(24)), uint8_t(108 + g.i(20))}}); }
    // before Buell's west front: tall bare shrubs over dark ground (278, 286, drone1 158)
    for (vec2 q : {vec2{46.6f, -42.0f}, vec2{47.9f, -39.8f}, vec2{49.6f, -41.4f}, vec2{50.2f, -37.4f}, vec2{52.0f, -35.0f}, vec2{50.6f, -32.6f}, vec2{53.0f, -31.6f}, vec2{51.6f, -28.8f}, vec2{53.4f, -36.6f}, vec2{48.6f, -35.4f}}) B.push_back({"shrub_twig", q.x, q.y, g.range(1.45f, 1.8f), {182, 126, 116}});
    // lawns of the two planes north of Low: loose yews at the edge towards the flags (390, 396)
    for (int k = 0; k < 4; k++) { both("shrub_dome", 27.5f + .15f * (k & 1), 44.2f + 1.05f * k, .62f + .08f * (k & 1), {150, 172, 128}); }
    // cover round the Curl
    for (int k = 0; k < 64; k++) { const float a = g.f() * 6.283f, r = std::sqrt(g.f()), x = 4.3f * r * std::cos(a), y = 1.75f * r * std::sin(a) + .30f * x; B.push_back({k % 3 ? "shrub_strap" : "shrub_low", -.6f + x, 52.9f + y, g.range(.34f, .5f), k % 3 ? Tint{150, 176, 150} : GREEN}); }
    // raised beds before Uris (370, 372, 390, 392): box balls at the ends, blue-green straps and low yew in front, tan and red twigs, olive shrubs behind
    { const Tint YEW{128, 146, 104}, OLIVE{190, 188, 120}, STRAP{120, 170, 150}, BURN{214, 40, 74}, PALE{216, 226, 190}, ROSE{190, 128, 120};
      for (auto& q : std::vector<Bush>{{"shrub_dome", 18.7f, 46.5f, .86f, {126, 150, 104}}, {"shrub_dome", 23.4f, 46.6f, .74f, {126, 150, 104}}, {"shrub_dome", 20.5f, 49.2f, .80f, {104, 120, 96}}, {"shrub_dome", 20.2f, 56.7f, .74f, {126, 146, 104}}, {"shrub_dome", 23.0f, 54.8f, .70f, {110, 128, 96}},
             {"shrub_twig", 19.0f, 48.2f, 1.0f, TAN}, {"shrub_twig", 19.7f, 47.6f, .92f, TAN}, {"shrub_twig", 19.2f, 49.6f, 1.05f, TAN}, {"shrub_twig", 20.7f, 47.0f, .70f, BURN}, {"shrub_twig", 20.8f, 46.8f, .66f, BURN}, {"shrub_twig", 22.5f, 52.2f, .72f, BURN}, {"shrub_loose", 22.8f, 48.5f, 1.35f, OLIVE}, {"shrub_loose", 23.4f, 49.9f, 1.25f, OLIVE}, {"shrub_twig", 22.4f, 49.0f, 1.25f, TAN}, {"shrub_twig", 23.2f, 51.4f, 1.15f, TAN}, {"shrub_twig", 19.4f, 52.6f, 1.1f, ROSE}, {"shrub_twig", 20.4f, 54.2f, 1.05f, TAN}, {"shrub_twig", 22.2f, 55.6f, 1.0f, ROSE}, {"shrub_loose", 19.4f, 54.6f, .9f, OLIVE}, {"shrub_low", 23.9f, 47.6f, .55f, PALE}}) B.push_back(q);
      for (auto& q : std::vector<Bush>{{"shrub_dome", -18.9f, 46.7f, .70f, {126, 150, 104}}, {"shrub_dome", -22.0f, 46.2f, .72f, {126, 150, 104}}, {"shrub_dome", -20.6f, 48.8f, .86f, {126, 128, 96}}, {"shrub_loose", -22.6f, 50.2f, 1.75f, {206, 200, 96}}, {"shrub_loose", -21.6f, 51.4f, 1.65f, {200, 190, 100}}, {"shrub_dome", -19.6f, 51.6f, 1.25f, {92, 108, 84}}, {"shrub_dome", -20.4f, 52.8f, 1.15f, {96, 112, 86}}, {"shrub_twig", -19.0f, 49.4f, .75f, BURN}, {"shrub_twig", -23.6f, 48.0f, .8f, BURN}, {"shrub_twig", -20.2f, 54.8f, 1.2f, TAN}, {"shrub_twig", -21.8f, 55.4f, 1.2f, TAN}, {"shrub_twig", -19.2f, 55.8f, 1.05f, RED}, {"shrub_loose", -22.8f, 53.6f, 1.2f, {204, 176, 120}}, {"shrub_twig", -23.4f, 52.0f, 1.15f, RED}, {"shrub_low", -21.0f, 45.7f, .6f, PALE}, {"shrub_twig", -21.8f, 48.0f, .9f, ROSE}, {"shrub_twig", -23.8f, 50.0f, 1.0f, ROSE}}) B.push_back(q);
      const float edge[17][2] = {{18.2f, 47.6f}, {19.4f, 45.9f}, {20.2f, 45.5f}, {21.2f, 45.5f}, {22.2f, 45.6f}, {23.9f, 48.6f}, {24.1f, 50.4f}, {24.1f, 52.4f}, {24.0f, 54.0f}, {23.7f, 55.8f}, {22.4f, 57.0f}, {21.2f, 57.2f}, {18.6f, 56.2f}, {18.3f, 54.6f}, {18.8f, 51.6f}, {18.6f, 50.4f}, {21.6f, 46.3f}};
      for (int s = 0; s < 2; s++) for (int k = 0; k < 17; k++) { const float x = edge[k][0], y = edge[k][1]; const bool st = (k * 5 + s * 3) % 7 < 2; for (int j = 0; j < 2; j++) B.push_back({st ? "shrub_strap" : "shrub_low", (s ? -.6f - x : x) + g.range(-.22f, .22f), y + g.range(-.25f, .25f), st ? g.range(.46f, .6f) : g.range(.55f, .72f), st ? STRAP : YEW}); } }
    // lawn before Philosophy: a dark red bush at its corner (drone2 316, 390)
    B.push_back({"shrub_dome", 88.1f, -47.2f, .95f, {122, 54, 56}});
    for (auto& b : B) { std::string n = b.n; if''')
r('void ironwork(World& w) {\n    slope(w);','void ironwork(World& w) {\n    slope(w); flags(w); wellhead(w, -49.3f, -.2f);')
open(f,'w').write(s)
