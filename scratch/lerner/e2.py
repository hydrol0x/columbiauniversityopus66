p='src/b_lerner.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:90]); assert n==0 or s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# glass block: smooth glow behind, fine pale joints at 15 cm
a=s.index("            const float a = panels[k].x, b = panels[k].y; m.tint = {188, 200, 204};"); b=s.index("            g.frame(m.org, m.yaw); g.tint = {238, 246, 246}")
s=s[:a]+"""            const float a = panels[k].x, b = panels[k].y; const int cx = int((x1 - x0) / .152f + .5f), cz = int((b - a) / .152f + .5f); auto glow = [&](float u, float q) { return std::exp(-sqr((u - .5f - .16f * std::sin(k * 1.7f)) / .36f) - sqr((q - .40f) / .38f)); };
            auto lit = [&](size_t v0, float kl, float kd) { for (size_t i = v0; i < m.v.size(); i++) { auto& v = m.v[i]; float u = m.yaw == 0 ? .5f : clampf((std::fabs(v.p.x - m.org.x) - x0) / (x1 - x0), 0, 1), q = clampf((v.p.z - a) / (b - a), 0, 1), e = glow(u, q); Tint t = mix3(Tint{132, 164, 176}, Tint{250, 222, 150}, clampf(.1f + e, 0, 1)); v.c[0] = t.r; v.c[1] = t.g; v.c[2] = t.b; v.ex[0] = uint8_t(255 * std::sqrt(clampf((.01f + .13f * e) * kl, 0, 1))); v.ex[1] = uint8_t(255 * std::sqrt(clampf(kd, 0, 1))); v.ex[2] = 0; v.ex[3] = 0; } };
            size_t v0 = m.v.size(); m.tint = {}; for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) { auto P = [&](int i2, int j2) { return vec3{mixf(x0, x1, i2 / 8.f), yw, mixf(a, b, j2 / 8.f)}; }; m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), M_SASH); } lit(v0, 1.f, .22f);
            v0 = m.v.size(); for (int i = 0; i <= cx; i++) { float x = mixf(x0 + .018f, x1 - .018f, float(i) / cx); for (int j = 0; j < 4; j++) m.quad({x - .017f, yw - .005f, mixf(a, b, j / 4.f)}, {x + .017f, yw - .005f, mixf(a, b, j / 4.f)}, {x + .017f, yw - .005f, mixf(a, b, (j + 1) / 4.f)}, {x - .017f, yw - .005f, mixf(a, b, (j + 1) / 4.f)}, M_SASH); } lit(v0, 1.5f, .46f);
            v0 = m.v.size(); for (int j = 1; j < cz; j++) { float z = mixf(a, b, float(j) / cz); for (int i = 0; i < 4; i++) m.quad({mixf(x0, x1, i / 4.f), yw - .004f, z - .009f}, {mixf(x0, x1, (i + 1) / 4.f), yw - .004f, z - .009f}, {mixf(x0, x1, (i + 1) / 4.f), yw - .004f, z + .009f}, {mixf(x0, x1, i / 4.f), yw - .004f, z + .009f}, M_SASH); } lit(v0, 1.3f, .32f); m.tint = {};
"""+s[b:]
# second joint in each glass storey
R("{XB, YG + .008f, za + .011f}, M_RUBBER); }","{XB, YG + .008f, za + .011f}, M_RUBBER); m.quad({XB, YG + .008f, za - .957f}, {XG, YG + .008f, zb - .957f}, {XG, YG + .008f, zb - .943f}, {XB, YG + .008f, za - .943f}, M_RUBBER); }")
# greener glazed roof strip
R("g.quad({x0, YG, ztop(x0)}, {x1, YG, ztop(x1)}, {x1, -199.1f, 55.45f}, {x0, -199.1f, 55.45f}, M_GLASS); }","g.tint = {150, 222, 200}; g.quad({x0, YG, ztop(x0)}, {x1, YG, ztop(x1)}, {x1, -199.1f, 55.45f}, {x0, -199.1f, 55.45f}, M_GLASS); g.tint = {204, 230, 225}; }")
# ground floor: cream wall, menu boards, round column, square teal columns
R("Tint{232, 176, 100}, k, .022f, .10f, .75f)","Tint{240, 206, 140}, k, .05f, .12f, .75f)")
R("ibox({x - .27f, -199.9f, 37.95f}, {x + .27f, -199.4f,","ibox({x - .21f, -199.85f, 37.95f}, {x + .21f, -199.43f,")
R("m.box({x - .68f, yR1 + .02f, 39.35f}, {x + .68f, yR1 + .10f, 40.45f}, M_SASH, 8);","m.box({x - .70f, yR1 + .02f, 39.25f}, {x + .70f, yR1 + .10f, 40.52f}, M_SASH, 8);")
R("        ibox({-98.9f, yR1 + .02f, 37.95f}, {-97.9f,","        { size_t v0 = m.v.size(); m.tint = {238, 214, 160}; m.cyl({-97.9f, -205.2f, 37.95f}, {-97.9f, -205.2f, ru(0, -97.9f)}, .23f, .23f, 20, M_SASH, false); m.tint = {}; lightFrom(v0, 0, .05f, .2f); } ibox({-98.3f, yR1 + .25f, 37.95f}, {-88.4f, yR1 + 1.0f, 39.0f}, M_SASH, {214, 176, 108}, 0, 16 | 8, .05f, .12f);\n        ibox({-98.9f, yR1 + .02f, 37.95f}, {-97.9f,")
# low wall on the bed side reaches further west and leans with the walk
R("stone({-86.9f, -189.35f, 39.2f}, {-77.2f, -188.93f, 40.42f}, {226, 226, 222}, .9f, 16);","{ const vec2 a{-89.6f, -189.92f}, b{-77.2f, -189.0f}; m.frame({a.x, a.y, 0}, std::atan2(b.y - a.y, b.x - a.x)); size_t v0 = m.v.size(); m.tint = {226, 226, 222}; const float L = length(b - a); for (int q = 0; q < 4; q++) m.box({L * q / 4 + .004f, 0, 39.0f}, {L * (q + 1) / 4 - .004f, .44f, mixf(40.05f, 40.42f, (q + .5f) / 4)}, M_LIMESTONE, 16); ashlar(v0, .9f); m.tint = {}; world(); }")
R("kerb({{-92.7f, -191.2f}, {-87.3f, -189.25f}, {-76.6f, -188.95f}","kerb({{-92.7f, -191.2f}, {-89.5f, -189.85f}, {-76.6f, -188.95f}")
R("vec2 b[5] = {{-92.6f, -191.1f}, {-87.3f, -189.15f}","vec2 b[5] = {{-92.6f, -191.1f}, {-89.5f, -189.75f}")
# trees that stand opposite the glass are handed to it for the reflection
R("static void lerner(World& w) {","static void lerner(World& w) {\n    for (auto& t : w.trees) if (t.p.x > -112 && t.p.x < -20 && t.p.y > -194 && t.p.y < -140) w.mirrorTree.push_back({t.p.x, t.p.y, t.p.z, clampf(t.dbh * 26, 6.f, 13.f)});\n    std::sort(w.mirrorTree.begin(), w.mirrorTree.end(), [](vec4 a, vec4 b) { return a.y < b.y; }); if (w.mirrorTree.size() > 8) w.mirrorTree.resize(8);")
open(p,'w').write(s)
