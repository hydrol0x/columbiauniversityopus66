F='src/b_furnald.cpp'; s=open(F).read()
def R(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:100]); s=s.replace(a,b)
R('F3{46.77f, 48.48f}','F3{46.77f, 48.55f}'); R('PVT{216, 213, 208}','PVT{202, 199, 194}')
# cornice: everything .035 to .085 lower
i=s.index('prof(w, GE, {{0, -.02f}'); j=s.index('// and a crown mould on the arched middle',i)
s=s[:i]+'''prof(w, GE, {{0, -.05f}, {.02f, -.05f}, {.02f, -.010f}, {.035f, .005f}, {.035f, .020f}, {.045f, .050f}, {.070f, .090f}, {.105f, .130f}, {.130f, .145f}, {.130f, .170f}, {.165f, .177f}}, ZC0, M_LIMESTONE, {216, 203, 194}); soil(w, GE, {{.165f, .177f}, {.165f, .30f}, {.165f, .44f}, {.165f, .585f}, {.158f, .615f}, {.135f, .630f}}, ZC0, STN, .177f, .615f, .34f, 3.7f); prof(w, GE, {{.135f, .630f}, {.02f, .665f}}, ZC0, M_LIMESTONE, {120, 118, 108});      // the court: a small bed mould under a tall plain corona
      prof(w, GM, {{.165f, .455f}, {.176f, .455f}, {.180f, .480f}, {.205f, .515f}, {.225f, .540f}, {.235f, .560f}, {.235f, .600f}, {.220f, .620f}, {.03f, .655f}}, ZC0, M_LIMESTONE, {206, 194, 186}); }      '''+s[j:]
R('prof(w, K, {{-.02f, .70f}, {.03f, .70f}, {.03f, 1.00f}}, ZC0, M_LIMESTONE, STN);','soil(w, K, {{-.02f, .62f}, {.03f, .63f}, {.03f, .75f}, {.03f, .88f}, {.03f, 1.00f}}, ZC0, STN, .63f, 1.00f, .26f, 9.1f);')
i=s.index('    for (auto& q : std::vector<std::pair<Face, float>>{{{{f.o.x, f.o.y + s0, 0}'); j=s.index('\n',i); s=s[:i]+s[j+1:]
i=s.index('void streaks(World& w'); j=s.index('\nvoid deck(',i)
s=s[:i]+'''void soil(World& w, const Path& p, const std::vector<Prof>& q, float z, Tint t, float z0, float z1, float dark, float seed) {      // a straight run of stone under the open sky: dirt creeps down from its upper edge, washed off in places
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const size_t n = p.p.size(), e = p.closed ? n : n - 1; auto off = [&](size_t k, float o) { vec2 c = p.p[k]; auto nr = [&](size_t a) { vec2 d = normalize(p.p[(a + 1) % n] - p.p[a]); return vec2{d.y, -d.x}; }; const bool A = p.closed || k > 0, B = p.closed || k + 1 < n; vec2 u = A ? nr((k + n - 1) % n) : nr(k), v = B ? nr(k) : u; float den = std::max(.3f, 1 + u.x * v.x + u.y * v.y); return vec2{c.x + (u.x + v.x) * o / den, c.y + (u.y + v.y) * o / den}; };
    auto tone = [&](vec2 c, float h) { float s = c.x * .83f + c.y + seed * 17, k = ramp(z0 - .10f * (z1 - z0), z1, h), a = vn(s * .55f, seed), m = vn(s * 1.9f + 7, h * 1.1f + seed), r = vn(s * 6.1f, seed + 3); return 1 - dark * (.18f + .82f * k) * clampf(1.9f * (a * .5f + m * .35f + r * .15f) - .42f, 0, 1.15f); };
    for (size_t k = 0; k < e; k++) for (size_t g = 0; g + 1 < q.size(); g++) { const vec2 A0 = off(k, q[g].o), B0 = off((k + 1) % n, q[g].o), A1 = off(k, q[g + 1].o), B1 = off((k + 1) % n, q[g + 1].o); const float L = length(B0 - A0); if (L < .01f) continue; const int m = std::max(1, int(L / .22f + .5f)); for (int c = 0; c < m; c++) { const float u = float(c) / m, v = float(c + 1) / m; const vec2 P[4] = {mix(A0, B0, u), mix(A0, B0, v), mix(A1, B1, v), mix(A1, B1, u)}; const float h[4] = {q[g].z, q[g].z, q[g + 1].z, q[g + 1].z}; b.tint = t; b.quad({P[0].x, P[0].y, z + h[0]}, {P[1].x, P[1].y, z + h[1]}, {P[2].x, P[2].y, z + h[2]}, {P[3].x, P[3].y, z + h[3]}, M_LIMESTONE);
        for (int i = 0; i < 4; i++) { float f = tone(P[i], h[i]); Vtx& x = b.v[b.v.size() - 4 + size_t(i)]; x.c[0] = uint8_t(t.r * f); x.c[1] = uint8_t(t.g * (f * .985f + .015f)); x.c[2] = uint8_t(t.b * (f * .97f + .03f)); } } }
    b.tint = {};
}'''+s[j:]
# belt over the third storey
R('prof(w, U, {{0, 0}, {.045f, 0}, {.06f, .05f}, {.06f, .19f}, {.10f, .22f}, {.14f, .30f}, {.17f, .34f}, {.17f, .41f}, {.13f, .43f}, {0, .49f}}, ZB0, M_LIMESTONE, STN);','prof(w, U, {{0, -.01f}, {.035f, -.01f}, {.040f, .095f}, {.055f, .110f}, {.055f, .135f}, {.080f, .185f}, {.110f, .210f}, {.110f, .225f}, {.235f, .235f}}, ZB0, M_LIMESTONE, {226, 220, 212}); soil(w, U, {{.235f, .235f}, {.235f, .33f}, {.235f, .43f}, {.225f, .470f}, {.195f, .490f}}, ZB0, STN, .235f, .47f, .40f, 5.3f); prof(w, U, {{.195f, .490f}, {0, .530f}}, ZB0, M_LIMESTONE, {150, 152, 120});')
# pavilion
R('zc = 45.04f, zs = zc - hw','zc = 44.97f, zs = zc - hw'); R('y1 = rv + .02f, zb = ZP + .06f, zt = 43.55f;','y1 = rv + .02f, zb = ZP + .06f, zt = 43.46f;'); R('zd = 42.38f, zt = 43.68f;','zd = 42.40f, zt = 43.60f;')
R('Tint{uint8_t(126 + 40 * g), uint8_t(78 + 22 * g), 44} : Tint{84, 90, 100}','Tint{uint8_t(76 + 26 * g), uint8_t(54 + 14 * g), 38} : Tint{66, 72, 80}')
R('b.tint = {176, 104, 44}; for (vec3 q','b.tint = {116, 66, 30}; for (vec3 q'); R('b.tint = {120, 26, 30}; b.quad','b.tint = {72, 18, 22}; b.quad'); R('b.tint = {118, 120, 52}; b.quad','b.tint = {84, 86, 36}; b.quad'); R('b.tint = {150, 160, 172}; b.quad','b.tint = {104, 112, 120}; b.quad')
R('b.tint = {10, 72, 150}; b.quad({x - .62f','b.tint = {10, 60, 128}; b.quad({x - .62f')
R('{x, -.155f, z}, M_IRON); b.tint = {255, 214, 130};','{x, -.125f, z}, M_IRON); b.tint = {255, 214, 130};'); R('{x, -.155f, z}, M_LAMPGLOW); b.tint = {}; light(w, fp(f, x, -.17f, z - .16f), {1.f, .66f, .20f}, 300, 1.9f); light(w, fp(f, x, -.50f, z - .75f), {1.f, .68f, .24f}, 210, 3.4f);','{x, -.125f, z}, M_LAMPGLOW); b.tint = {}; light(w, fp(f, x, -.17f, z - .20f), {1.f, .62f, .15f}, 330, 1.9f); light(w, fp(f, x, -.50f, z - .80f), {1.f, .66f, .20f}, 270, 3.4f);')
R('{{.118f, 0}, {.126f, .012f}, {.124f, .10f}, {.108f, .175f}, {.070f, .225f}, {.025f, .245f}, {0, .247f}}','{{.104f, 0}, {.112f, .012f}, {.110f, .10f}, {.097f, .175f}, {.064f, .225f}, {.022f, .245f}, {0, .247f}}')
# tablet a little smaller and darker
R('A = 1.60f, T = .63f, P = T + .115f; const Tint ST{222, 216, 206}','A = 1.54f, T = .565f, P = T + .115f; const Tint ST{198, 193, 186}'); R('const float X[7] = {-A, -1.42f, -1.02f, -.80f, .80f, 1.02f, A}','const float X[7] = {-A, -1.40f, -1.02f, -.80f, .80f, 1.02f, A}'); R('STAIN{146, 150, 156}','STAIN{128, 132, 138}'); R('{{196, 194, 190}, STAIN, STAIN, ST, ST, STAIN, {178, 178, 178}}','{{176, 174, 170}, STAIN, STAIN, ST, ST, STAIN, {158, 158, 158}}')
R('{{A, .50f}, {1.635f, .43f}, {1.655f, .34f}, {1.70f, .26f}, {1.77f, .195f}, {1.86f, .145f}, {1.97f, .110f}, {2.10f, .090f}, {2.30f, .085f}}','{{A, .46f}, {1.570f, .40f}, {1.590f, .32f}, {1.63f, .245f}, {1.69f, .185f}, {1.77f, .140f}, {1.87f, .108f}, {1.99f, .090f}, {2.18f, .085f}}'); R('{vec3{1.685f, .475f, .080f}, vec3{2.275f, .155f, .095f}}','{vec3{1.620f, .435f, .080f}, vec3{2.155f, .155f, .095f}}')
s=s.replace('c + e * 1.27f','c + e * 1.24f').replace('z + .33f + .125f * std::sin(t)','z + .295f + .125f * std::sin(t)').replace('z + .275f}','z + .24f}').replace('z + .385f}','z + .35f}').replace('y0 - .003f, z + .33f}','y0 - .003f, z + .295f}')
R('z + .335f), f.yaw, {136, 130, 124}','z + .295f), f.yaw, {116, 111, 106}'); R('{186, 184, 180}, DK); \n' if False else 'y1 - .06f, {186, 184, 180}, DK);','y1 - .06f, {168, 165, 160}, DK);')
# floodlight larger, link: pinboard before the door leaf, banner behind reflecting glass
R('const float a','const float a',s.count('const float a'))
R('V(a0, -.20f * k, h0 * k), V(a0, .20f * k, h0 * k), V(a0, .20f * k, h1 * k), V(a0, -.20f * k, h1 * k), V(a1, -.23f, h0), V(a1, .23f, h0), V(a1, .23f, h1), V(a1, -.23f, h1)','V(a0, -.24f * k, h0 * k), V(a0, .24f * k, h0 * k), V(a0, .24f * k, h1 * k), V(a0, -.24f * k, h1 * k), V(a1, -.27f, h0), V(a1, .27f, h0), V(a1, .27f, h1), V(a1, -.27f, h1)')
R('hex(-.16f, .10f, -.15f, .15f, .72f);','hex(-.16f, .10f, -.18f, .20f, .72f);'); R('b.quad(V(.103f, -.205f, -.125f), V(.103f, .205f, -.125f), V(.103f, .205f, .125f), V(.103f, -.205f, .125f)','b.quad(V(.103f, -.245f, -.155f), V(.103f, .245f, -.155f), V(.103f, .245f, .175f), V(.103f, -.245f, .175f)')
R('const float xb = xl - 1.60f;','const float xb = xl - 1.54f;')
R('card(xe + .004f, -143.72f, 45.42f, .60f, 1.22f, {24, 24, 44});','w.put("fu_shade", {xe + .004f, -143.72f, 45.42f}, PI / 2, .60f, 1.22f, {34, 34, 56}, 1, .3f);')
R('b.box({x0, ya - (k ? e : 0), zg}, {x1 + e, yb + e, ZL - k * r}, M_LIMESTONE, 16 | 1); }','b.tint = stoneTint(k & 1 ? vec3{.47f, .395f, .335f} : vec3{.50f, .425f, .36f}); b.box({x0, ya - (k ? e : 0), zg}, {x1 + e, yb + e, ZL - k * r}, M_GRANITE_PALE, 16 | 1); }')
i=s.index('    b.tint = RG; auto zr ='); j=s.index('b.tint = BLK; b.cyl({-98.55f',i); t=s[i:j].replace('M_IRON','M_SASH'); s=s[:i]+t+s[j:]; s=s.replace('RG{120, 140, 134}','RG{102, 116, 112}')
open(F,'w').write(s)
F='shaders/facade.glsl'; s=open(F).read(); R('coat == 20 ? vec3(.105, .200, .245)','coat == 20 ? vec3(.100, .210, .230)'); open(F,'w').write(s)
F='src/b_pulitzer.cpp'; s=open(F).read()
R('w.put("cafe_set", {-97.7f, -142.15f, ZL}, .6f); if (w.proto("fu_chair") >= 0) w.put("fu_chair", {-97.6f, -138.75f, ZL}, 1.2f);','if (w.proto("fu_chair") >= 0) { w.put("fu_table", {-97.8f, -142.55f, ZL}, .3f); w.put("fu_chair", {-97.75f, -141.95f, ZL}, .25f); w.put("fu_chair", {-98.0f, -143.2f, ZL}, 2.9f); w.put("fu_chair", {-97.6f, -138.75f, ZL}, 1.2f); }')
R('MUL{190, 190, 187}','MUL{194, 189, 192}')
open(F,'w').write(s)
