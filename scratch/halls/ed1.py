import re
p='src/b_hartley.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,(a[:80],s.count(a)); s=s.replace(a,b) if n==0 else s.replace(a,b,n)
R('#include "campus.h"\n','#include "campus.h"\n#include "halls_kit.h"\n')
R('BLTH = 1.30f','BLTH = 1.40f')
R('PAINT{124, 129, 137}','PAINT{176, 176, 182}')
# belt
a=s.index('    // main cornice: bed mould'); b=s.index('\n',s.index('const std::vector<Prof> belt',a))
s=s[:a]+'''    // belt over the second storey: a small cyma, a plain fascia, a set-back course and a roll on top (corner profile in the 4K film at 1504 and 1526 s)
    const std::vector<Prof> belt = {{0, .10f}, {.015f, .13f}, {.015f, .155f}, {.03f, .165f}, {.042f, .20f}, {.072f, .25f}, {.110f, .287f}, {.125f, .30f}, {.125f, .315f}, {.148f, .318f}, {.148f, .345f}, {.136f, .352f}, {.15f, .36f}, {.15f, .832f}, {.138f, .845f}, {-.09f, .90f}, {-.09f, 1.245f}, {-.076f, 1.25f}, {-.076f, 1.272f}, {-.055f, 1.278f}, {-.025f, 1.288f}, {-.004f, 1.312f}, {.0f, 1.34f}, {-.010f, 1.368f}, {-.034f, 1.390f}, {-.07f, BLTH}, {-.57f, BLTH}, {-.57f, .80f}};'''+s[b:]
a=s.index('        b.tint = ST; { size_t v0 = b.v.size(); b.sweep(p, false, belt'); b=s.index('\n',a)
s=s[:a]+'''        b.tint = ST; { size_t v0 = b.v.size(); b.sweep(p, false, belt, BLT, M_LIMESTONE); for (size_t i = v0; i < b.v.size(); i++) { auto& v = b.v[i]; const float q0 = v.p.z - BLT; const bool in = v.p.y < h.yNi - .6f && v.p.y > h.ySi + .6f; float g = q0 > 1.26f ? .84f : q0 > .89f ? .97f : q0 > .84f ? .72f : q0 > .355f ? .90f : q0 > .16f ? .78f : .95f; if (in) g *= .84f; v.c[0] = uint8_t(v.c[0] * g); v.c[1] = uint8_t(v.c[1] * g); v.c[2] = uint8_t(v.c[2] * g * (q0 < .355f ? .93f : .98f)); } }
        for (size_t k = 0; k + 1 < p.size(); k++) { vec2 A = p[k], B = p[k + 1]; float L = length(B - A); if (L < .3f) continue; const float yw = std::atan2(B.y - A.y, B.x - A.x); if (std::fabs(std::sin(yw) - 1) < .01f && A.x > 110) continue; fasciaStones(b, {A.x, A.y, 0}, yw, L, .15f, BLT + .36f, BLT + .832f, h.dy + k, A.y < h.yNi - .5f && A.y > h.ySi + .5f, k + 1 < p.size() && k > 0); fasciaStones(b, {A.x, A.y, 0}, yw, L, -.09f, BLT + .905f, BLT + 1.24f, h.dy + k + 9, A.y < h.yNi - .5f && A.y > h.ySi + .5f, false); }'''+s[b:]
# stained(): stones
a=s.index('void stained(World& w'); b=s.index('\n}',a)+2
s=s[:a]+'''const std::vector<float> BEDS = {40.71f, 41.32f, 41.82f, 42.32f, 42.82f, 43.32f, 43.82f, 44.32f, 44.82f, 45.32f, 45.585f};      // courses run with the heads and sills of the windows (film at 1504 s)
// the flat sheet that facade() or wall() has just built turns into mortar: dark, no drawn joints. i0: its first index
void toMortar(MeshBuilder& b, const Face& f, size_t i0, float k = .60f) { vec3 out{std::sin(f.yaw), -std::cos(f.yaw), 0}; std::vector<uint32_t> I(b.i.begin() + long(i0), b.i.end()); std::sort(I.begin(), I.end()); I.erase(std::unique(I.begin(), I.end()), I.end()); for (uint32_t q : I) { auto& v = b.v[q]; if (v.mat != M_LIMESTONE) continue; v.ex[1] = v.ex[3] = 0; if (dot(unpackN(v.n), out) > .9f && std::fabs((v.p.x - f.o.x) * out.x + (v.p.y - f.o.y) * out.y) < .01f) for (int c = 0; c < 3; c++) v.c[c] = uint8_t(v.c[c] * k); } }
Tint toned(Tint t, float h, float amt) { float g = 1 + amt * (2 * h - 1), y = halls::h1(h * 47.f) - .5f; return {uint8_t(clampf(t.r * g, 0, 255)), uint8_t(clampf(t.g * g * (1 - .012f * y), 0, 255)), uint8_t(clampf(t.b * g * (1 - .06f * y), 0, 255))}; }
void stained(World& w, const Face& f, size_t i0, float z0, Tint t, const std::vector<float>& ctr, float ww, float wh, float x0 = 0, float x1 = -1) {     // two windows in every column
    if (f.o.x > 110 && std::fabs(std::sin(f.yaw)) > .5f) return;                             // the avenue front stays plain
    MeshBuilder& b = w.st; toMortar(b, f, i0); std::vector<Hole> H; std::vector<halls::Gap> G; for (float c : ctr) for (float z : {40.82f, 43.82f}) { H.push_back({c, ww / 2, z, z + wh, false}); G.push_back({c, ww / 2, z, z + wh}); } const float seed = 5.7f - f.o.y * .13f;
    b.frame({f.o.x, f.o.y, 0}, f.yaw); halls::Ashlar a; a.seed = seed; a.top = BLT + .4f; halls::ashlar(b, x0, x1 < 0 ? f.len : x1, BEDS, G, a, [&](float x, float z, float h) { return toned(wallStain(t, x, z, H, seed), h, .055f); });
    std::vector<float> Z; for (float z = 40.66f; z > z0 + .2f; z -= .52f) Z.push_back(z); std::reverse(Z.begin(), Z.end()); a.y = -.05f; a.seed += 3; a.len = 1.4f; if (f.o.x < 100) halls::ashlar(b, x0 + (x1 < 0 ? .0f : .0f), x1 < 0 ? f.len : x1, Z, {}, a, [&](float x, float z, float h) { return toned(wallStain(STD, x, z, H, seed), h, .06f); }); b.frame({0, 0, 0});
}'''+s[b:]
# fascia stones helper before 'void build'
R('void build(World& w) {','''// the stones of a course of the belt, 1.2 to 1.6 m long with pale pointed joints; o, yaw, L: the wall under it, out: how far the course stands forward
void fasciaStones(MeshBuilder& b, vec3 o, float yaw, float L, float out, float z0, float z1, float seed, bool sooty, bool) {
    b.frame(o, yaw); halls::Ashlar a; a.y = -out; a.proud = .004f; a.joint = .006f; a.len = 1.42f; a.spread = .12f; a.seed = seed * 1.7f + 2; a.top = BLT + BLTH; a.cell = .42f; const float e = out > 0 ? -.0f : .0f;
    halls::ashlar(b, e, L - e, {z0, z1}, {}, a, [&](float x, float z, float h) { float wash = vnoise(x * .9f + seed, z * .5f), run = vnoise(x * 3.1f + seed, z * .4f), t = clampf((z1 - z) / (z1 - z0), 0, 1), g = (out > 0 ? .93f : 1.02f) - .22f * ss(.40f, .85f, wash) * (.55f + .45f * (1 - t)) - .10f * ss(.5f, .9f, run); if (sooty) g *= .86f; float y = .4f * ss(.5f, .9f, vnoise(x * .6f - seed, 3.f)); return toned(soil(ST, clampf(g, .5f, 1.06f), y), h, .05f); }); b.frame({0, 0, 0});
}
void build(World& w) {''')
# third storey stone, court sides
R('S.rows = levels(z0, lv); facade(w, f, S);\n','''S.rows = levels(z0, lv); const size_t i0 = w.st.i.size(); halls::Panes gl(w, "win_dh"); facade(w, f, S); gl.set(.42f, .22f, .06f, float(bin % 97));
    if (!(f.o.x > 110 && std::fabs(std::sin(f.yaw)) > .5f)) { MeshBuilder& b = w.st; std::vector<halls::Gap> G; for (float c : S.centers) G.push_back({c, .56f, 46.89f, 48.49f}); halls::Ashlar a; a.seed = bin % 53; a.top = STO + .5f; a.len = 1.3f; const float seed = bin % 31; std::vector<uint32_t> I(b.i.begin() + long(i0), b.i.end()); std::sort(I.begin(), I.end()); I.erase(std::unique(I.begin(), I.end()), I.end()); vec3 out{std::sin(f.yaw), -std::cos(f.yaw), 0}; for (uint32_t q : I) { auto& v = b.v[q]; if (v.mat != M_LIMESTONE || v.p.z > STO + .01f) continue; v.ex[1] = v.ex[3] = 0; if (dot(unpackN(v.n), out) > .9f) for (int c = 0; c < 3; c++) v.c[c] = uint8_t(v.c[c] * .6f); }
        b.frame({f.o.x, f.o.y, 0}, f.yaw); halls::ashlar(b, 0, f.len, {46.80f, 47.42f, 47.95f, 48.63f}, G, a, [&](float x, float z, float h) { return toned(soil(ST, 1.f - .10f * ss(48.1f, 48.6f, z) * vnoise(x * .8f + seed, 2.f) - .06f * ss(.5f, .9f, vnoise(x * 1.6f + seed, z * .4f)), .3f * ss(.5f, .9f, vnoise(x * .5f, z * .7f + seed))), h, .055f); }); b.frame({0, 0, 0}); }
''')
R('const size_t i0 = w.st.i.size(); facade(w, f, S); stained(w, f, i0, z0, ST, ctr, 1.10f, 1.48f);','const size_t i0 = w.st.i.size(); halls::Panes gl(w, "win_dh"); facade(w, f, S); gl.set(.50f, .18f, .05f, float(bin % 89)); stained(w, f, i0, z0, ST, ctr, 1.10f, 1.48f);')
# archivolt
a=s.index('const std::vector<vec2> ARC ='); b=s.index('\n',a)
s=s[:a]+'''// arch of the lounge from the frame outwards: plain splay, a round moulding, a hollow, the arris, a flat ring of voussoirs and a bead round it; it runs down the jambs to the sill (1526 s)
const std::vector<vec2> ARC = {{-.02f, -.56f}, {-.02f, -.47f}, {.0f, -.45f}, {.075f, -.215f}, {.082f, -.205f}, {.088f, -.180f}, {.104f, -.160f}, {.126f, -.155f}, {.146f, -.165f}, {.158f, -.182f}, {.170f, -.178f}, {.182f, -.150f}, {.196f, -.100f}, {.216f, -.050f}, {.242f, -.012f}, {.255f, .006f}, {.262f, .010f}, {.468f, .010f}, {.472f, .026f}, {.486f, .042f}, {.504f, .048f}, {.522f, .042f}, {.534f, .026f}, {.538f, -.004f}};
const float ARW = .262f, ARO = .538f;'''+s[b:]
# lounge front wall: opening wider than the moulding, stones instead of the net
a=s.index('    { size_t v0 = b.v.size(); std::vector<Opening> op; for (int k = 0; k < 3; k++) op.push_back({cx[k], k == 1 ? dz : AZ0'); b=s.index('\n',a)
s=s[:a]+'''    { size_t v0 = b.v.size(); const float hw = AW + .02f + .30f; std::vector<Opening> op; std::vector<halls::Gap> G; for (int k = 0; k < 3; k++) { op.push_back({cx[k], k == 1 ? dz : AZ0, AZS + hw, hw, true}); G.push_back({cx[k], AW + .02f + ARW - .004f, k == 1 ? dz : AZ0, AZS, false}); G.push_back({cx[k], AW + .02f + ARO - .03f, AZS, AZS + AW + .02f + ARO - .03f, true}); } size_t i0 = b.i.size(); b.wall(0, 2 * half, zb, top, op, .45f + DP, L); (void)v0; toMortar(b, f, i0);
      halls::Ashlar a; a.seed = 3.1f - h.dy * .37f; a.top = top; a.len = 1.15f; a.uneven = .002f; b.frame({f.o.x, f.o.y, 0}, f.yaw); halls::ashlar(b, 0, 2 * half, {40.80f, 41.32f, 41.82f, 42.32f, 42.82f, 43.32f, AZS, 44.32f, 44.82f, 45.32f, 45.585f}, G, a, [&](float x, float z, float hh) { return toned(loungeStain(x - half, z, 3.1f - h.dy * .37f), hh, .07f); }); }'''+s[b:]
# imposts instead of pilasters
a=s.index('for (int e = -1; e <= 1; e += 2) { float x0 = cx[k] + e * (AW + .02f), x1 = cx[k] + e * (AW + .53f)'); b=s.index('\n',a)
s=s[:a]+'''for (int e = -1; e <= 1; e += 2) impost(b, cx[k] + e * (AW + .02f + .150f), cx[k] + e * (AW + .02f + .66f), AZS, .16f); for (int e = -1; e <= 1; e += 2) { const float a = cx[k] + e * (AW + .02f + ARW - .01f), c = cx[k] + e * (AW + .02f + .66f); b.box({std::min(a, c), -.11f, zb}, {std::max(a, c), .02f, PL + .05f}, L, 8); } voussoirs(b, cx[k], AZS, AW + .02f, k + (h.dy < 0 ? 5 : 1)); }
    for (int k = 0; k < 3; k++) { const float zp = k == 1 ? DZ0 : AZ0;'''+s[b:]
R('void roundel(MeshBuilder& b, float x','''// impost block at the springing: a plain neck with a bead under it and a small moulded cap. xa: its end in the hollow of the reveal, xb: the end on the wall, dp: how far it reaches back at xa
void impost(MeshBuilder& b, float xa, float xb, float zs, float dp) {
    const Tint t = b.tint; const bool r = xb > xa; auto ring = [&](const std::vector<vec2>& pr) { for (size_t q = 0; q + 1 < pr.size(); q++) { vec2 A = pr[q], B = pr[q + 1]; auto P = [&](int c, vec2 p) { return c == 0 ? vec3{xa + (r ? -p.x : p.x), dp, p.y} : c == 1 ? vec3{xa + (r ? -p.x : p.x), -p.x, p.y} : c == 2 ? vec3{xb + (r ? p.x : -p.x), -p.x, p.y} : vec3{xb + (r ? p.x : -p.x), .02f, p.y}; }; for (int c = 0; c < 3; c++) if (r) b.quad(P(c, A), P(c + 1, A), P(c + 1, B), P(c, B), M_LIMESTONE); else b.quad(P(c + 1, A), P(c, A), P(c, B), P(c + 1, B), M_LIMESTONE); } };
    ring({{.0f, zs - .245f}, {.020f, zs - .240f}, {.028f, zs - .225f}, {.022f, zs - .208f}, {.012f, zs - .204f}, {.012f, zs - .092f}, {.020f, zs - .085f}, {.024f, zs - .070f}, {.044f, zs - .050f}, {.056f, zs - .030f}, {.056f, zs - .008f}, {.040f, zs + .002f}, {.0f, zs + .012f}}); b.tint = t;
}
// joints of the arch stones: every second stone of the ring is a shade darker (thin wedges laid on the flat ring)
void voussoirs(MeshBuilder& b, float xc, float zs, float r, int seed) {
    const Tint t = b.tint; const int N = 11; for (int k = 0; k < N; k++) { float h = halls::h1(k * 3.3f + seed * 1.9f), g = 1 + .09f * (h - .5f) * 2; Tint c{uint8_t(clampf(t.r * g, 0, 255)), uint8_t(clampf(t.g * g, 0, 255)), uint8_t(clampf(t.b * g * (.97f + .04f * h), 0, 255))}; const float a0 = PI * k / N + .004f, a1 = PI * (k + 1) / N - .004f; const int S = 4; for (int s = 0; s < S; s++) { float u = mixf(a0, a1, float(s) / S), v = mixf(a0, a1, float(s + 1) / S); const float R0 = r + .266f, R1 = r + .464f, y = -.0135f; auto P = [&](float R, float a) { return vec3{xc + R * std::cos(a), y, zs + R * std::sin(a)}; }; b.tint = c; b.quad(P(R1, u), P(R1, v), P(R0, v), P(R0, u), M_LIMESTONE); } } b.tint = t;
}
void roundel(MeshBuilder& b, float x''')
# lanterns
R('vec3 q = fp(f, x, 0, 42.59f); w.put("ha_lantern", q, f.yaw); light(w, fp(f, x, -.50f, 43.29f), {1.f, .50f, .22f}, 560, 6); }','halls::lantern(w, f, x, 42.64f); } b.frame({f.o.x, f.o.y, 0}, f.yaw);')
# parapet panel
a=s.index('    b.tint = LG; { const float zt = BLT + BLTH - .01f, H = .80f;'); b=s.index('\n',a)
s=s[:a]+'''    b.tint = LG; namePanel(w, f, half, BLT + BLTH - .02f, h.name); b.frame({f.o.x, f.o.y, 0}, f.yaw);'''+s[b:]
R('void lounge(World& w, const Hall& h) {','''// raised middle of the parapet: the name cut into a panel between two roundels, a volute lying at either end, a small carved crest on top (1402, 1526 s)
void namePanel(World& w, const Face& f, float xc, float zt, const char* name) {
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); const Mat L = M_LIMESTONE; const float H = .74f, y0 = .05f, y1 = .36f, W = 1.56f; const Tint t0 = LG, t1 = soil(LG, .84f, .2f); b.tint = t1;
    b.box({xc - W, y0, zt}, {xc + W, y1, zt + H - .10f}, L, 16); b.box({xc - W - .02f, y0 - .025f, zt + H - .10f}, {xc + W + .02f, y1 + .02f, zt + H - .075f}, L); b.box({xc - W - .055f, y0 - .06f, zt + H - .075f}, {xc + W + .055f, y1 + .05f, zt + H}, L); b.box({xc - W, y0 - .02f, zt}, {xc + W, y0 + .01f, zt + .07f}, L, 8 | 16);
    for (float x : {-1.13f, 1.13f}) b.box({xc + x - .012f, y0 - .010f, zt + .07f}, {xc + x + .012f, y0 + .01f, zt + H - .10f}, L, 8 | 16 | 32);
    for (int e = -1; e <= 1; e += 2) { const float x = xc + e * 1.345f, z = zt + .355f; std::vector<Prof> pr = {{.165f, 0}, {.165f, .018f}, {.150f, .028f}, {.132f, .018f}, {.128f, .004f}}; const int S = 20; for (size_t q = 0; q + 1 < pr.size(); q++) for (int s = 0; s < S; s++) { float a = 2 * PI * s / S, c = 2 * PI * (s + 1) / S; auto V = [&](float t, Prof p) { return vec3{x + p.o * std::cos(t), y0 - p.z, z + p.o * std::sin(t)}; }; b.quad(V(a, pr[q]), V(c, pr[q]), V(c, pr[q + 1]), V(a, pr[q + 1]), L); }
        for (int k = 0; k < 6; k++) { float a = k * PI / 3 + PI / 6; vec3 c{x + .066f * std::cos(a), y0 - .004f, z + .066f * std::sin(a)}; b.sphere(c, {.034f, .020f, .034f}, 6, L); } b.sphere({x, y0 - .006f, z}, {.028f, .024f, .028f}, 6, L);
        // volute lying on the roll: a long hollow back that rises into the panel, rolled up at its foot and under the panel's cap
        std::vector<vec2> o{{W - .02f, 0}, {2.10f, 0}, {2.17f, .04f}, {2.19f, .11f}, {2.15f, .18f}, {2.07f, .20f}, {1.99f, .17f}, {1.95f, .115f}, {1.88f, .105f}, {1.80f, .13f}, {1.73f, .20f}, {1.695f, .30f}, {1.69f, .40f}, {1.72f, .46f}, {1.71f, .53f}, {1.65f, .57f}, {W - .02f, .57f}}; std::vector<vec3> F; for (auto& q : o) F.push_back({xc + e * q.x, y0 + .03f, zt + q.y}); if (e < 0) std::reverse(F.begin(), F.end()); b.poly(F, L); std::vector<vec3> K(F.rbegin(), F.rend()); for (auto& v : K) v.y = y1 - .03f; b.poly(K, L); for (size_t k = 0; k + 1 < F.size(); k++) b.quad(F[k + 1], F[k], {F[k].x, y1 - .03f, F[k].z}, {F[k + 1].x, y1 - .03f, F[k + 1].z}, L);
        for (auto v : {vec3{2.085f, .10f, .098f}, vec3{1.635f, .485f, .078f}}) { std::vector<vec3> P; for (int k = 0; k <= 14; k++) { float t = k / 14.f, a = t * 2 * PI * 1.4f, r = v.z * (1 - .82f * t); P.push_back({xc + e * (v.x + r * std::cos(a)), y0 + .022f, zt + v.y + r * std::sin(a)}); } b.tube(P, .013f, 5, L); } }
    // crest: a shield between leaves on a small foot
    { const float z = zt + H; b.box({xc - .20f, .12f, z}, {xc + .20f, .32f, z + .055f}, L, 16); b.sphere({xc, .20f, z + .27f}, {.125f, .075f, .175f}, 12, L); b.sphere({xc, .20f, z + .47f}, {.055f, .05f, .065f}, 8, L); for (int e = -1; e <= 1; e += 2) { std::vector<vec3> P; for (int k = 0; k <= 9; k++) { float t = k / 9.f, a = -PI / 2 + t * 4.4f, r = .105f * (1 - .5f * t); P.push_back({xc + e * (.155f + r * std::cos(a)), .20f, z + .150f + r * std::sin(a)}); } b.tube(P, .028f, 5, L); P.clear(); for (int k = 0; k <= 6; k++) { float t = k / 6.f; P.push_back({xc + e * (.12f + .10f * std::sin(t * 2.4f)), .20f, z + .26f + .19f * t}); } b.tube(P, .022f, 5, L); } }
    b.tint = {}; text3d(w, name, fp(f, xc, y0 - .001f, zt + .355f), f.yaw, {70, 68, 64}, 1.95f); (void)t0;
}
void lounge(World& w, const Hall& h) {''')
# small letters on the wall under the lantern
R('fp(f, half - 1.94f, -.004f, 41.89f), f.yaw, {64, 60, 56});','fp(f, half - 1.94f, -.010f, 41.89f), f.yaw, {52, 50, 48});')
# windows of the lounge sides
R('const size_t i0 = w.st.i.size(); facade(w, f, S); if (W) stained(w, f, i0, zb, LG, ctr, ww, 1.46f); };','const size_t i0 = w.st.i.size(); halls::Panes gl(w, "win_dh"); facade(w, f, S); gl.set(.5f, .2f, .05f, 7); if (f.len > .5f) stained(w, f, i0, zb, LG, ctr, ww, 1.46f); };')
# dentil bar and mullion fillets of the lounge windows, two columns of panes in the doors
R("    for (float x : {-.62f, .62f}) b.box({x - .045f, -.05f, -h2 + .12f}","    if (!l) { b.box({-r + .02f, -.122f, t1 - .012f}, {r - .02f, .0f, t1 + .012f}, F); for (float x = -r + .05f; x < r - .03f; x += .052f) b.box({x - .016f, -.106f, t1 - .092f}, {x + .016f, -.06f, t1 - .042f}, F, 8); for (float x : {-.52f, 0.f, .52f}) { float top = sp + std::sqrt(std::max(0.f, r * r - x * x)) - .06f; b.box({x - .011f, -.058f, t1}, {x + .011f, -.035f, top}, F, 8 | 16 | 32); } }\n    for (float x : {-.62f, .62f}) b.box({x - .045f, -.05f, -h2 + .12f}")
R('for (int q = 1; q < 3; q++) { float x = mixf(a0, a1, q / 3.f); b.box({x - .014f, -.04f, c0}, {x + .014f, .015f, c1}, F, 16 | 32); }','{ float x = (a0 + a1) / 2; b.box({x - .017f, -.04f, c0}, {x + .017f, .015f, c1}, F, 16 | 32); }')
open(p,'w').write(s)
k='src/halls_kit.h'; s=open(k).read()
R('b.lathe({{0, -.045f}, {.030f, -.03f}, {.040f, 0}, {.030f, .03f}, {0, .045f}}, 8, {0, AY, 0}, M_SASH), (void)0;','b.lathe({{0, -.045f}, {.030f, -.03f}, {.040f, 0}, {.030f, .03f}, {0, .045f}}, 8, {e * .045f, AY, e * .045f}, M_SASH);')
open(k,'w').write(s)
