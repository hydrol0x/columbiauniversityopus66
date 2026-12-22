#pragma once
// Parts shared by the three halls round the Avery court (b_fayerweather, b_schermerhorn, b_avery) and by the skylight in area_chapelcourt_grounds:
// thickly painted hung sashes with their blinds, a room air conditioner, the two glass lanterns over the library extension. Drawn after 4K film frames.
#include "campus.h"
#include "hall1896.h"
#include <functional>
#include <string>
namespace ck {
// drawn at full size round the middle of the sill, stored like win_dh, so that the glass shader finds the room behind it and hw, hh stretch it. Blinds (M_PAINT) keep their own colour
inline void stretch(World& w, const std::string& nm, float hw, float h, const std::function<void(MeshBuilder&)>& f) {
    if (w.proto(nm) >= 0) return; Proto p; p.name = nm; p.nlod = 1; p.shadow = false; p.radius = 1; p.dist[0] = 1200; MeshBuilder b; f(b);
    for (auto& v : b.v) { v.u = v.p.x / hw; v.v = (v.p.z - h / 2) / (h / 2); v.p.x = v.p.z = 0; v.ex[0] = 128; v.ex[1] = v.mat == M_GLASS || v.mat == M_PAINT ? 0 : 255; v.ex[2] = 255; v.ex[3] = 0; } p.lod[0].v = b.v; p.lod[0].i = b.i; w.addProto(std::move(p));
}
// Hung sash in ten states, stem0 to stem9. Blinds: 1 to 4 a white one a quarter, half, three quarters or all but a hand's breadth down, 5 a drab one all the way, 6 and 7 slats half way and nearly down, 8 upright slats, 9 white, five eighths.
// fr: width of the outer frame, st: of the stiles, bar: a glazing bar across the upper light. y = 0 is the front of the upper sash
inline void hung(World& w, const std::string& stem, float hw, float h, float fr, float st, bool bar) {
    for (int q = 0; q < 10; q++) stretch(w, stem + char('0' + q), hw, h, [=](MeshBuilder& m) {
        const float zm = h * .51f, g = fr + st - .02f; auto bx = [&](float x0, float z0, float x1, float z1, float y0, float y1, int sk = 8) { m.box({x0, y0, z0}, {x1, y1, z1}, M_SASH, sk); }; auto gl = [&](float x0, float x1, float z0, float z1, float y, Mat t) { m.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, t); };
        gl(-hw + g, hw - g, zm, h - g, .035f, M_GLASS); gl(-hw + g, hw - g, g, zm, .085f, M_GLASS);
        if (q) { const float cover[10] = {0, .27f, .5f, .74f, .95f, 1, .55f, .84f, 1, .62f}; const float zb = std::max(g, h * (1 - cover[q])); const bool sl = q == 6 || q == 7, up = q == 8; const Tint A = q == 5 ? Tint{128, 121, 98} : sl || up ? Tint{158, 166, 168} : Tint{166, 172, 170}, B{114, 122, 126};
            auto sheet = [&](float z0, float z1, float y) { if (z1 - z0 < .02f) return; if (up) { const int n = 22; for (int k = 0; k < n; k++) { const float a = -hw + g + (2 * hw - 2 * g) * k / n, d = (2 * hw - 2 * g) / n; m.tint = A; gl(a, a + d * .72f, z0, z1, y, M_PAINT); m.tint = B; gl(a + d * .72f, a + d, z0, z1, y, M_PAINT); } } else if (sl) { const int n = std::max(1, int((z1 - z0) / .052f)); for (int k = 0; k < n; k++) { const float a = z0 + (z1 - z0) * k / n, d = (z1 - z0) / n; m.tint = A; gl(-hw + g, hw - g, a + d * .3f, a + d, y, M_PAINT); m.tint = B; gl(-hw + g, hw - g, a, a + d * .3f, y, M_PAINT); } } else { m.tint = A; gl(-hw + g, hw - g, z0, z1, y, M_PAINT); } };
            sheet(std::max(zm, zb), h - g, .031f); if (zb < zm) sheet(zb, zm, .081f); if (zb > g + .05f) { m.tint = {144, 148, 146}; const float yb = zb < zm ? .078f : .028f; gl(-hw + g, hw - g, zb - .028f, zb + .012f, yb, M_PAINT); } m.tint = {}; }
        for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? -hw : hw - fr, c = s < 0 ? -hw + fr - .005f : hw - fr - st + .005f; bx(a, 0, a + fr, h, -.05f, .12f, 8 | 16 | 32); bx(c, zm - .03f, c + st, h - fr + .005f, .0f, .05f, 8 | 32); bx(c, fr - .02f, c + st, zm + .03f, .05f, .10f, 8 | 16); }
        const float a = hw - fr + .005f; bx(-hw, h - fr, hw, h, -.05f, .12f); bx(-a, h - fr - st, a, h - fr + .005f, .0f, .05f); bx(-a, zm - .035f, a, zm + .03f, -.008f, .05f); bx(-a, zm - .02f, a, zm + .035f, .05f, .10f); if (bar) bx(-hw + g, h * .737f, hw - g, h * .748f, .008f, .045f); bx(-a, fr - .02f, a, fr + st * 1.4f, .05f, .10f); bx(-hw, 0, hw, fr - .005f, -.06f, .12f); });
}
// room air conditioner .66 by .43 m: pale case, a dark face behind a narrow white rim, slotted sides; origin at the middle of its foot in the plane of the sash
inline void airUnit(World& w) {
    if (w.proto("ck_ac") >= 0) return; h96::proto(w, "ck_ac", [](MeshBuilder& b, int l) { const Tint W{226, 227, 224}; const float f = -.43f; b.tint = W; b.box({-.33f, f, 0}, {.33f, .12f, .43f}, M_PAINT, 8); b.tint = {66, 67, 72}; b.box({-.296f, f - .003f, .040f}, {.296f, f + .01f, .392f}, M_PAINT, 8); if (l) return; b.tint = {92, 93, 98}; for (int k = 0; k < 9; k++) b.box({-.285f, f - .008f, .055f + k * .036f}, {.285f, f - .002f, .065f + k * .036f}, M_PAINT, 8); b.tint = {176, 178, 180}; b.box({-.10f, f - .010f, .20f}, {.02f, f - .002f, .215f}, M_PAINT, 8);
        b.tint = W; b.box({-.33f, f - .018f, 0}, {.33f, f, .038f}, M_PAINT, 8); b.box({-.33f, f - .018f, .394f}, {.33f, f, .43f}, M_PAINT, 8); for (float x : {-.33f, .298f}) b.box({x, f - .018f, .038f}, {x + .032f, f, .394f}, M_PAINT, 8 | 16 | 32); b.tint = {150, 152, 154}; for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 4; k++) b.box({s > 0 ? .328f : -.332f, -.30f, .10f + k * .05f}, {s > 0 ? .332f : -.328f, -.12f, .112f + k * .05f}, M_PAINT, s > 0 ? 1 : 2); }, 45);
}
// the unit in the head of a hung sash: the upper light let down below it, pale boards on either side. Frame: middle of the sill, y = 0 the front of the sash
inline void airInHead(World& w, vec3 p, float yaw, float hw, float h, float u, float fr, Tint sash) {
    airUnit(w); const float z = h - fr - .44f; MeshBuilder& b = w.st; b.frame(p, yaw); w.put("ck_ac", b.xf({u, 0, z}), yaw); b.tint = {150, 152, 152}; b.box({-hw + fr, -.02f, z}, {u - .33f, .03f, z + .44f}, M_SASH, 8 | 32); b.box({u + .33f, -.02f, z}, {hw - fr, .03f, z + .44f}, M_SASH, 8 | 32); b.tint = sash; b.box({-hw + fr, -.03f, z - .085f}, {hw - fr, .03f, z}, M_SASH, 8); b.tint = {}; b.frame({0, 0, 0});
}
// carved limestone model in the pale trim stone, coloured by its tint: the soot and the shade baked into it are lifted (exponent g, never darker than lo); dy < 1 flattens the relief
inline std::string stone(World& w, const std::string& a, float g = .6f, float lo = .5f, float dy = 1, Mat m = M_PALESTONE, Mat from = M_LIMESTONE) {
    const std::string n = "ck_" + a; const int k = w.proto(a); if (k < 0 || w.proto(n) >= 0) return k < 0 ? a : n; Proto p = w.protos[size_t(k)]; p.name = n;
    for (auto& l : p.lod) for (auto& v : l.v) { v.p.y *= dy; if (v.mat == from) { v.mat = m; v.ex[2] = uint8_t(255 * (lo + (1 - lo) * v.ex[2] / 255.f)); v.ex[1] = 255; for (int c = 0; c < 3; c++) v.c[c] = uint8_t(255 * (lo + (1 - lo) * std::pow(v.c[c] / 255.f, g))); } } w.addProto(std::move(p)); return n;
}
// the same sash painted white: brighter than M_SASH can be
inline std::string white(World& w, const std::string& a) { const std::string n = "wh_" + a; const int k = w.proto(a); if (k < 0 || w.proto(n) >= 0) return k < 0 ? a : n; Proto p = w.protos[size_t(k)]; p.name = n; for (auto& l : p.lod) for (auto& v : l.v) if (v.mat == M_SASH) { v.mat = M_PAINT; v.ex[1] = 255; } w.addProto(std::move(p)); return n; }
// stains: every corner drawn since v0 takes the tint f gives for its place and its normal
template <class F> void dye(MeshBuilder& b, size_t v0, F f) { for (; v0 < b.v.size(); v0++) { auto& v = b.v[v0]; const Tint t = f(v.p); v.c[0] = uint8_t(v.c[0] * t.r / 255); v.c[1] = uint8_t(v.c[1] * t.g / 255); v.c[2] = uint8_t(v.c[2] * t.b / 255); } }
inline Tint blend(Tint a, Tint c, float k) { k = clampf(k, 0, 1); auto m = [&](int x, int y) { return uint8_t(x + (y - x) * k); }; return {m(a.r, c.r), m(a.g, c.g), m(a.b, c.b)}; }
// Glass lantern against a wall: low kerb of red tiles, broad grey-brown bars, hipped ends, a wide cap along the wall; a pale sheet hangs under the lower half of the panes, its upper edge in waves. o: foot of the wall in the middle, yaw as for a facade; hw half length, dep depth, ht half length of the cap, zk top of the kerb
inline void skylight(World& w, vec2 o, float yaw, float hw, float dep, float zg, float zk, float zt, float ht) {
    MeshBuilder& b = w.st; b.frame({o.x, o.y, 0}, yaw); const float yf = -dep; const Tint AL{138, 133, 130}, AL2{122, 117, 114}; b.tint = {255, 206, 200};
    for (int s = -1; s <= 1; s += 2) b.box({s > 0 ? hw - .22f : -hw, yf, zg}, {s > 0 ? hw : -hw + .22f, 0, zk - .13f}, M_STACKBRICK, 16); b.box({-hw, yf, zg}, {hw, yf + .22f, zk - .13f}, M_STACKBRICK, 16); b.tint = {92, 86, 84}; for (int s = -1; s <= 1; s += 2) b.box({s > 0 ? hw - .20f : -hw - .03f, yf - .03f, zk - .14f}, {s > 0 ? hw + .03f : -hw + .20f, 0, zk}, M_SASH); b.box({-hw - .03f, yf - .03f, zk - .14f}, {hw + .03f, yf + .20f, zk}, M_SASH);
    b.tint = {70, 74, 80}; b.quad({-hw, yf, zk - .30f}, {hw, yf, zk - .30f}, {hw, 0, zk - .30f}, {-hw, 0, zk - .30f}, M_PAINT); b.tint = {186, 198, 204}; b.quad({-hw + .24f, yf + .24f, zk - .06f}, {hw - .24f, yf + .24f, zk - .06f}, {hw - .24f, yf + .62f, zk - .06f}, {-hw + .24f, yf + .62f, zk - .06f}, M_PAINT);      // white board round the well
    const vec3 A{-hw + .06f, yf + .06f, zk}, B{hw - .06f, yf + .06f, zk}, D{-ht, -.06f, zt}, C{ht, -.06f, zt}, P{-hw + .06f, -.05f, zk}, Q{hw - .06f, -.05f, zk};
    MeshBuilder& g = w.gl; const size_t g0 = g.v.size(); g.frame({o.x, o.y, 0}, yaw); g.tint = {212, 218, 222}; g.quad(A, B, C, D, M_GLASS); g.tri(P, A, D, M_GLASS); g.tri(B, Q, C, M_GLASS); for (size_t i = g0; i < g.v.size(); i++) g.v[i].n = packN(normalize(g.xn({0, -1, .062f}))); g.tint = {}; g.frame({0, 0, 0});      // upright normals: a sloping pane would mirror the whole sky, which the frames do not show
    auto bar = [&](vec3 a, vec3 c, vec3 n, float bw, float up, float dn) { const vec3 t = normalize(c - a), s = normalize(cross(t, n)) * (bw / 2), u = n * up, d = n * -dn; b.quad(a - s + u, a + s + u, c + s + u, c - s + u, M_SASH); b.quad(a + s + d, a - s + d, c - s + d, c + s + d, M_SASH); b.quad(a + s + u, a + s + d, c + s + d, c + s + u, M_SASH); b.quad(a - s + d, a - s + u, c - s + u, c - s + d, M_SASH); };
    const vec3 n = normalize(cross(B - A, D - A)); const float X = hw - .06f; auto S = [&](float x, float t) { return vec3{x, A.y + (D.y - A.y) * t, zk + (zt - zk) * t}; }; b.tint = AL;
    for (int k = 1; k < 7; k++) { const float x = -X + 2 * X * k / 7, t = std::min(1.f, (X - std::fabs(x)) / (X - ht)); bar(S(x, 0), S(x, t), n, .075f, .035f, .05f); } { const float t = .505f, x = X + (ht - X) * t; bar(S(-x, t), S(x, t), n, .06f, .02f, .05f); } bar(A + vec3{0, .03f, .02f}, B + vec3{0, .03f, .02f}, n, .10f, .03f, .06f);
    for (int s = -1; s <= 1; s += 2) { const vec3 F = s < 0 ? A : B, W = s < 0 ? P : Q, T = s < 0 ? D : C, m = normalize(cross(T - F, W - F)) * float(-s), h = normalize(n + m); b.tint = AL; bar(F, T, h, .11f, .04f, .05f); b.tint = AL2; bar(W, T, m, .09f, .03f, .05f); bar(F, W, m, .09f, .03f, .05f); for (int k = 1; k < 3; k++) { const float u = k / 3.f; bar(mix(F, W, u), mix(F, T, u), m, .06f, .02f, .04f); } bar(mix(F, T, .5f), mix(W, T, .5f), m, .06f, .02f, .04f); }
    b.tint = {150, 146, 142}; b.box({-ht - .07f, -.24f, zt - .05f}, {ht + .07f, .02f, zt + .035f}, M_SASH, 8);
    const vec3 o2 = n * -.11f; { const int m = 56; auto up = [&](float q) { return .55f + .019f * std::fabs(std::sin(q * 31.f)) + .010f * std::sin(q * 71.f + 1.f); }; auto at = [&](float q, float t) { const float x = X + (ht - X) * t - .04f; return S(-x + 2 * x * q, t) + o2; };
        for (int k = 0; k < m; k++) { const float q0 = float(k) / m, q1 = float(k + 1) / m; b.tint = {160, 176, 188}; const uint32_t v = uint32_t(b.v.size()); b.quad(at(q0, .02f), at(q1, .02f), at(q1, up(q1)), at(q0, up(q0)), M_PAINT); for (uint32_t i = v; i < b.v.size(); i++) if (b.v[i].p.z < zk + .3f) { b.v[i].c[0] = 178; b.v[i].c[1] = 192; b.v[i].c[2] = 200; } } }
    for (int s = -1; s <= 1; s += 2) { const vec3 F = s < 0 ? A : B, W = s < 0 ? P : Q, T = s < 0 ? D : C, o3{-.10f * s, .04f, -.03f}; const vec3 a = F + o3, c = mix(F, T, .545f) + o3, d = mix(W, T, .545f) + o3, e = W + o3; b.tint = {150, 166, 178}; if (s < 0) b.quad(e, a, c, d, M_PAINT); else b.quad(a, e, d, c, M_PAINT); }
    b.tint = {}; b.frame({0, 0, 0});
}
}  // namespace ck
