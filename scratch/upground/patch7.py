def ed(f,R):
    s=open(f).read()
    for a,b in R:
        assert s.count(a)==1,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(f,'w').write(s)
ed('src/props.cpp',[('else if (s == "flagpole") w.put(s,','else if (s == "flagpole" && has(w, "low_flagpole")) w.put("low_flagpole", {x, y, w.groundZ(x, y)}, x > 0 ? -PI / 2 : PI / 2); else if (s == "flagpole") w.put(s,')])
ed('src/b_winter.cpp',[('for (float s = .4f; s < L; s += .6f, all++)','for (float s = std::min(.4f, L * .5f); s < L; s += .6f, all++)')])
ed('src/area_plates.cpp',[(' on("map_stand", 29.3f, -42.1f, 0);','')])
ed('tools/campus_layout.py',[('hedge([[-13.0, 44.4], [-13.0, 59.6]], 1.1, .75); hedge([[12.5, 44.4], [12.5, 59.6]], 1.1, .75)','hedge([[-13.0, 43.7], [-13.0, 59.6]], 1.15, .85); hedge([[12.5, 43.7], [12.5, 59.6]], 1.15, .85)'),
 ('(65.5, -19.6, 24, "Spreading Elm")','(65.5, -19.6, 24, "Spreading Elm"), (46.4, -41.2, 5, "Dogwood|h3.5"), (48.6, -38.6, 5, "Dogwood|h3.8"), (50.9, -35.2, 4, "Dogwood|h3.3"), (52.6, -31.0, 4, "Dogwood|h3.0"), (65.9, -47.9, 4, "Dogwood|h4.0"), (80.6, -50.0, 4, "Dogwood|h4.2")')])
ed('src/area_lowgrounds.cpp',[
 ('GREEN{176, 188, 150}, LIME{206, 224, 140}','GREEN{238, 248, 184}, LIME{230, 244, 150}'),
 ('for (float x : {16.9f, 17.7f, 18.5f, 22.6f, 23.2f}) both("shrub_twig", x, x > 22 ? -41.6f : -41.5f + .3f * std::sin(x * 5), 1.0f, RED);','for (float x : {22.6f, 23.2f}) both("shrub_twig", x, -41.6f, 1.0f, RED); for (int k = 0; k < 14; k++) both("shrub_twig", 15.5f + .5f * (k % 7) + g.range(-.12f, .12f), k < 7 ? -41.7f : -40.8f, g.range(.95f, 1.15f), {220, 146, 116});'),
 ('g.range(1.45f, 1.8f), {182, 126, 116}','g.range(1.2f, 1.45f), {182, 126, 116}'),
 ('"shrub_dome", 20.5f, 49.2f, .80f','"shrub_dome", 20.9f, 49.6f, .60f'),
 ('st ? g.range(.46f, .6f) : g.range(.55f, .72f)','st ? g.range(.42f, .55f) : g.range(.30f, .40f)'),
 ('const bool st = (k * 5 + s * 3) % 7 < 2; for (int j = 0; j < 2; j++)','const bool st = (k * 5 + s * 3) % 7 < 3; for (int j = 0; j < 3; j++)'),
 ('g.range(-.22f, .22f), y + g.range(-.25f, .25f), st','g.range(-.4f, .4f), y + g.range(-.35f, .35f), st'),
 ('    // lawn before Philosophy: a dark red','    // dense tan and rust stems among them\n    for (int s = 0; s < 2; s++) for (int k = 0; k < 22; k++) { const float y = g.range(47.6f, 56.2f), x = g.range(19.4f, 23.3f); B.push_back({"shrub_twig", s ? -.6f - x : x, y, g.range(.8f, 1.1f), k % 3 ? Tint{236, 196, 150} : Tint{196, 124, 108}}); }\n    // lawn before Philosophy: a dark red'),
 ('// kind, x, y, scale; colours of late December\n','''// limp flags on the two poles: the pale blue one of the university to the east (224, 236, 1240), the national one to the west (drone1 172)
void flags2(World& w) {
    MeshBuilder& m = w.st; for (int s = 0; s < 2; s++) {
        const float x = s ? -41.2f : 41.2f, y = s ? -46.5f : -46.3f, zt = w.groundZ(x, y) + 24.1f; m.frame({x, y, 0}, s ? 2.3f : -2.2f); const int R = 14, C = 9; vec3 p[R + 1][C + 1];
        for (int r = 0; r <= R; r++) for (int c = 0; c <= C; c++) { const float v = float(r) / R, u = float(c) / C, wd = .10f + .44f * std::sin(std::min(1.f, v * 1.25f) * PI / 2) * (v > .8f ? 1 - .75f * (v - .8f) / .2f : 1), a = .035f + .085f * v; p[r][c] = {.11f + wd * u, a * std::sin(u * 13 + v * 2.2f) * (1 - .3f * u), zt - 3.6f * v - .55f * u * v}; }
        for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) { const bool canton = r < 6 && c > 1; m.tint = !s ? Tint{uint8_t(112 + 6 * (c & 1)), 176, 222} : canton ? Tint{42, 52, 98} : c % 2 ? Tint{178, 38, 50} : Tint{232, 230, 226}; m.quad(p[r + 1][c], p[r + 1][c + 1], p[r][c + 1], p[r][c], M_FABRIC); }
    }
    m.frame({0, 0, 0}); m.tint = {};
}
// campus map in a black frame among the leaves of the south-east bed (278, 286), and the small "no dogs" sign at the end of the hedge before the chapel (326, 328)
void stands(World& w) {
    MeshBuilder& m = w.st; auto pl = [&](float x0, float x1, float z0, float z1, float y, Tint t) { m.tint = t; m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_SIGN); }; const Tint BK{26, 26, 29};
    { const float x = 29.3f, y = -42.1f; m.frame({x, y, w.groundZ(x, y)}, .17f); m.tint = BK; for (float s : {-.44f, .44f}) m.box({s - .035f, -.05f, -.05f}, {s + .035f, .05f, 2.32f}, M_PAINT, 16); for (float z : {.45f, .88f, 2.26f}) m.box({-.41f, -.035f, z - .03f}, {.41f, .035f, z + .03f}, M_PAINT); m.box({-.41f, -.02f, .9f}, {.41f, .02f, 2.24f}, M_PAINT);
      for (float s : {-1.f, 1.f}) m.tube({{s * .40f, 0, .06f}, {-s * .40f, 0, .86f}}, .012f, 4, M_PAINT); Rng g(286);
      for (int e = 0; e < 2; e++) { m.frame({x, y, w.groundZ(x, y)}, .17f + e * PI); pl(-.385f, .385f, 1.45f, 2.21f, -.0215f, {178, 204, 170}); pl(-.385f, .385f, .93f, 1.44f, -.0215f, {110, 126, 140});
          for (float q : {-.31f, -.10f, .12f, .30f}) pl(q - .012f, q + .012f, 1.45f, 2.21f, -.0222f, {232, 234, 226}); for (float q : {1.52f, 1.70f, 1.86f, 2.0f, 2.13f}) pl(-.385f, .385f, q - .010f, q + .010f, -.0224f, {232, 234, 226});
          for (int k = 0; k < 34; k++) { const float a = -.36f + .72f * g.f(), b = 1.47f + .70f * g.f(), c = g.range(.02f, .07f), d = g.range(.018f, .05f); pl(a, std::min(.38f, a + c), b, std::min(2.2f, b + d), -.0228f, k % 3 ? Tint{96, 112, 126} : Tint{150, 116, 104}); }
          for (int c = 0; c < 4; c++) for (int k = 0; k < 13; k++) pl(-.35f + .18f * c, -.35f + .18f * c + g.range(.06f, .14f), 1.38f - .033f * k, 1.394f - .033f * k, -.0222f, {212, 218, 224}); } }
    { const float x = 44.1f, y = 3.85f; m.frame({x, y, w.groundZ(x, y)}, -1.05f); m.tint = BK; m.box({-.018f, -.012f, -.05f}, {.018f, .012f, .62f}, M_PAINT, 16); m.box({-.16f, -.018f, .36f}, {.16f, -.010f, .78f}, M_PAINT); pl(-.155f, .155f, .365f, .775f, -.0185f, {40, 44, 66}); pl(-.13f, .13f, .70f, .735f, -.019f, {214, 218, 226});
      m.tint = {226, 228, 232}; std::vector<vec3> ring; for (int k = 0; k <= 20; k++) ring.push_back({.105f * std::cos(k * PI / 10), -.020f, .53f + .105f * std::sin(k * PI / 10)}); m.tube(ring, .009f, 4, M_PAINT); m.tube({{-.075f, -.020f, .605f}, {.075f, -.020f, .455f}}, .009f, 4, M_PAINT); pl(-.055f, .045f, .505f, .555f, -.0195f, {226, 228, 232}); pl(.03f, .07f, .54f, .585f, -.0195f, {226, 228, 232}); pl(-.05f, -.03f, .465f, .505f, -.0195f, {226, 228, 232}); pl(.02f, .04f, .465f, .505f, -.0195f, {226, 228, 232}); }
    m.frame({0, 0, 0}); m.tint = {};
}
// kind, x, y, scale; colours of late December
'''),
 ('void flags(World& w); void wellhead(World& w, float x, float y);','void flags(World& w); void flags2(World& w); void stands(World& w); void wellhead(World& w, float x, float y);'),
 ('flags(w); wellhead(w, -49.3f, -.2f);','flags(w); wellhead(w, -49.3f, -.2f); flags2(w); stands(w);')])
