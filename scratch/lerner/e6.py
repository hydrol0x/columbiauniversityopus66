p='src/b_lerner.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R("    // pale slabs along the east face, wider by the entrance\n    { std::vector<SurfTri> c; for (float y = -241.6f; y < -197.f; y += 1.5f) { float a = y, b = std::min(y + 1.5f, -197.f); if (a < -211 && b > -211) b = -211, y = b - 1.5f; float x0 = XE - .4f, x1 = b > -210.9f ? -48.7f : -51.2f; auto z = [&](float yy) { return w.groundZ(-47.5f, yy); }; vec3 A{x0, a, z(a)}, B{x1, a, z(a)}, C{x1, b, z(b)}, D{x0, b, z(b)}; c.push_back({A, B, C}); c.push_back({A, C, D}); }",
"    // pale slabs along the east face, wider by the entrance; rows shared with the brick walk beside them\n    auto edge = [](float y) { return mixf(-51.2f, -48.7f, clampf((y + 213.5f) / 4.5f, 0, 1)); }; std::vector<float> rows; for (int k = 0; k < 9; k++) rows.push_back(-256.f + 1.6f * k); const size_t pad0 = rows.size(); for (int k = 0; k < 19; k++) rows.push_back(mixf(-241.6f, -213.5f, k / 19.f)); for (float y : {-213.5f, -212.f, -210.5f, -209.f}) rows.push_back(y); for (int k = 0; k <= 8; k++) rows.push_back(mixf(-208.45f, -197.f, k / 8.f));\n    { std::vector<SurfTri> c; for (size_t k = pad0; k + 1 < rows.size(); k++) { float a = rows[k], b = rows[k + 1], x0 = XE - .4f; auto z = [&](float yy) { return w.groundZ(-47.5f, yy); }; vec3 A{x0, a, z(a)}, B{edge(a), a, z(a)}, C{edge(b), b, z(b)}, D{x0, b, z(b)}; c.push_back({A, B, C}); c.push_back({A, C, D}); }")
a=s.index("      auto& u = w.ground[\"brick\"]; for (int k = 0; k < 31; k++)"); b=s.index("    // trees and lamps where the walk shows them",a)
s=s[:a]+"""      auto& u = w.ground["brick"]; for (size_t k = 0; k + 1 < rows.size() && rows[k + 1] < by1 + .01f; k++) { float a = rows[k], b = rows[k + 1], za = w.groundZ(-47.5f, a), zb = w.groundZ(-47.5f, b); vec3 A{edge(a), a, za}, B{bx0, a, za}, C{bx0, b, zb}, D{edge(b), b, zb}; u.push_back({A, B, C}); u.push_back({A, C, D}); }
      std::vector<vec3> cf; for (size_t k = 0; k + 3 < w.curbFaces.size(); k += 4) { vec3 c = (w.curbFaces[k] + w.curbFaces[k + 2]) * .5f; if (c.x > wx - .3f && c.x < bx1 && c.y > by0 && c.y < by1) continue; cf.insert(cf.end(), w.curbFaces.begin() + long(k), w.curbFaces.begin() + long(k) + 4); } w.curbFaces.swap(cf); }
"""+s[b:]
R("if (path) { if (t.p.x < -50) continue; continue; }","if (path) continue; if (std::fabs(t.p.x + 92) < .1f && std::fabs(t.p.y + 176) < .1f) { t.p.x = -90.9f; t.p.y = -175.6f; }") if "if (path) { if (t.p.x < -50) continue; continue; }" in s else None
# shrubs lighter, soffits of the rear ramps brightly lit, no doors on the upper walls
R("dk{128, 150, 96}, md{168, 180, 104}, yl{250, 226, 120}, rd{214, 96, 76}","dk{208, 224, 160}, md{240, 244, 164}, yl{255, 236, 128}, rd{255, 118, 92}")
R("v.ex[2] = uint8_t(clampf((i < 2 ? 95 : 175) + 80 * b.z, 0, 255))","v.ex[2] = uint8_t(clampf((i < 2 ? 150 : 215) + 60 * b.z, 0, 255))")
R("m.tint = {40, 48, 34}; m.lathe({{.50f, 0}","m.tint = {96, 108, 74}; m.lathe({{.50f, 0}")
a=s.index("if (k && x < -84 && x > -92) ibox("); b=s.index(";",a)+1; s=s[:a]+s[b:]
R("M_SASH, {150, 112, 76}, k, .03f, .16f, 1.f)","M_SASH, k ? Tint{250, 190, 96} : Tint{214, 160, 96}, k, k ? .30f : .10f, .10f, 1.f)")
s=s.replace(s[s.index("    struct TMPC"):s.index("tmpc{")],"@@"); i=s.index("@@"); j=s.index("\n",i)+1; s=s[:i]+s[j:]
open(p,'w').write(s)
p='shaders/glass.frag'; f=open(p).read(); a="(coat ? .11 : .07)"; assert a in f; f=f.replace(a,"(coat ? .095 : .06)"); open(p,'w').write(f)
