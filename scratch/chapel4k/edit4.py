def E(p,reps):
    t=open(p).read()
    for a,b in reps:
        assert a in t,(p,a[:90]); t=t.replace(a,b,1)
    open(p,'w').write(t)
E('src/stpauls.h',[("STC{150, 138, 131}","STC{114, 108, 98}"),("CREAM{176, 162, 154}","CREAM{180, 171, 158}"),
 ("? .34f : .18f, q.mat == B ? .38f : .20f, q.mat == B ? .27f : .20f}","? .08f : .14f, q.mat == B ? .12f : .16f, q.mat == B ? .06f : .16f}"),
 ("BKU{188, 176, 167}","BKU{170, 160, 156}"),
 ("int n, float y, const std::function<Tint(int)>& t);","int n, float y, const std::function<Tint(int)>& t, float j = .004f);"),
 ("void littleCross(","void lozengePlain(MeshBuilder& b, float x, float z, float y, float h = .30f);                            // the same without its outer square, a small white tile at each corner (860, 866)\nvoid littleCross(")])
E('src/b_stpauls_porch.cpp',[
 ("int n, float y, const std::function<Tint(int)>& t) {\n    const float j = .004f; for","int n, float y, const std::function<Tint(int)>& t, float j) {\n    for"),
 ("brickRing(b, x, z, q, r, 0, 2 * PI, 26, y - .006f, dark);","brickRing(b, x, z, q, r, 0, 2 * PI, 26, y - .006f, dark, .011f);"),
 ("        for (int k = 0; k < 4; k++) { float a = PI / 4 + k * PI / 2; vec2 d{std::cos(a), std::sin(a)}, n{-d.y, d.x}; vec2 p = vec2{x, z} + d * (s * 1.4142f + .012f), h = vec2{x, z} + d * (q - .012f); brick(b, p - n * .035f, h - n * .035f, h + n * .035f, p + n * .035f, y - .006f, red(k)); }",
  "        for (int k = 0; k < 4; k++) for (int e = -1; e <= 1; e += 2) { const vec2 d{std::cos(k * PI / 2), std::sin(k * PI / 2)}, n{-d.y * e, d.x * e}; const float R = q - .010f, d0 = s + .074f, T = std::sqrt(R * R - d0 * d0); auto V = [&](float u, float v) { return vec3{x + d.x * u + n.x * v, y - .007f, z + d.y * u + n.y * v}; }; b.tint = CREAM; std::vector<vec3> v{V(d0, .014f), V(d0, T)}; for (int i = 1; i <= 4; i++) { float t = mixf(T, .014f, i / 4.f); v.push_back(V(std::sqrt(R * R - t * t), t)); } if (e < 0) std::reverse(v.begin(), v.end()); b.poly(v, L); }      // eight white pieces between the frame and the rim"),
 ("void littleCross(MeshBuilder& b, float x, float z, float y) {","""void lozengePlain(MeshBuilder& b, float x, float z, float y, float h) {
    const float q = std::sqrt(.5f), s = h * q, c = s * .47f, j = .004f; auto P = [&](float p, float r) { return vec2{x + (p - r) * q, z + (p + r) * q}; }; auto V = [&](vec2 v, float d) { return vec3{v.x, y - d, v.y}; };
    b.tint = MORT; b.quad(V(P(-s, -s), .003f), V(P(s, -s), .003f), V(P(s, s), .003f), V(P(-s, s), .003f), M_CONCRETE); b.tint = CREAM; b.quad(V(P(-c + j, -c + j), .009f), V(P(c - j, -c + j), .009f), V(P(c - j, c - j), .009f), V(P(-c + j, c - j), .009f), L);
    auto tone = [](int k) { return mas::vary(k % 3 ? Tint{124, 102, 106} : Tint{100, 84, 88}, uint32_t(k * 41 + 7), .12f); };
    for (int e = -1; e <= 1; e += 2) { for (int k = 0; k < 3; k++) { float r = -c + k * 2 * c / 3, r1 = r + 2 * c / 3, a = e > 0 ? c : -s, d = e > 0 ? s : -c; brick(b, P(a + j, r + j), P(d - j, r + j), P(d - j, r1 - j), P(a + j, r1 - j), y - .006f, tone(k + e + 3)); }
        for (int k = 0; k < 2; k++) for (int i = 0; i < 2; i++) { float r0 = e > 0 ? c + k * (s - c) / 2 : -s + k * (s - c) / 2, r1 = r0 + (s - c) / 2, m = k ? .3f : -.3f, a = i ? s * m : -s, d = i ? s : s * m; brick(b, P(a + j, r0 + j), P(d - j, r0 + j), P(d - j, r1 - j), P(a + j, r1 - j), y - .006f, tone(k + i * 3 + e + 9)); }
        for (int f = -1; f <= 1; f += 2) { const float X = x + e * h * .83f, Z = z + f * h * .83f, w = .034f; b.tint = CREAM; b.quad({X - w, y - .007f, Z}, {X, y - .007f, Z - w}, {X + w, y - .007f, Z}, {X, y - .007f, Z + w}, L); } }
}
void littleCross(MeshBuilder& b, float x, float z, float y) {""")])
E('src/b_stpauls.cpp',[("else lozenge(b, studs[k], z, y);","else lozengePlain(b, studs[k], z, y);"),("for (float x : s) lozenge(A.W.b, x, 55.585f, -.004f);","for (float x : s) lozengePlain(A.W.b, x, 55.585f, -.004f);"),
 ("run(p, FOOT, ZG); };","run(p, FOOT, ZG, {220, 216, 200}); };"),("b.tint = {234, 224, 210}; b.lathe({{r - .02f, gz","b.tint = {226, 209, 191}; b.lathe({{r - .02f, gz")])
p='tools/campus_layout.py'; t=open(p).read(); a='add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5)); '; assert a in t; t=t.replace(a,'add("courtbrick", "avery", R(72.6, 20.05, 100.4, 63.5)); '); open(p,'w').write(t)
