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
        if (q) { const float cover[10] = {0, .27f, .5f, .74f, .95f, 1, .55f, .84f, 1, .62f}; const float zb = std::max(g, h * (1 - cover[q])); const bool sl = q == 6 || q == 7, up = q == 8; const Tint A = q == 5 ? Tint{150, 142, 116} : sl || up ? Tint{206, 212, 210} : Tint{222, 226, 214}, B{156, 164, 164};
            auto sheet = [&](float z0, float z1, float y) { if (z1 - z0 < .02f) return; if (up) { const int n = 22; for (int k = 0; k < n; k++) { const float a = -hw + g + (2 * hw - 2 * g) * k / n, d = (2 * hw - 2 * g) / n; m.tint = A; gl(a, a + d * .72f, z0, z1, y, M_PAINT); m.tint = B; gl(a + d * .72f, a + d, z0, z1, y, M_PAINT); } } else if (sl) { const int n = std::max(1, int((z1 - z0) / .052f)); for (int k = 0; k < n; k++) { const float a = z0 + (z1 - z0) * k / n, d = (z1 - z0) / n; m.tint = A; gl(-hw + g, hw - g, a + d * .3f, a + d, y, M_PAINT); m.tint = B; gl(-hw + g, hw - g, a, a + d * .3f, y, M_PAINT); } } else { m.tint = A; gl(-hw + g, hw - g, z0, z1, y, M_PAINT); } };
            sheet(std::max(zm, zb), h - g, .031f); if (zb < zm) sheet(zb, zm, .081f); if (zb > g + .05f) { m.tint = {190, 192, 184}; const float yb = zb < zm ? .078f : .028f; gl(-hw + g, hw - g, zb - .028f, zb + .012f, yb, M_PAINT); } m.tint = {}; }
        for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? -hw : hw - fr, c = s < 0 ? -hw + fr - .005f : hw - fr - st + .005f; bx(a, 0, a + fr, h, -.05f, .12f, 8 | 16 | 32); bx(c, zm - .03f, c + st, h - fr + .005f, .0f, .05f, 8 | 32); bx(c, fr - .02f, c + st, zm + .03f, .05f, .10f, 8 | 16); }
        const float a = hw - fr + .005f; bx(-hw, h - fr, hw, h, -.05f, .12f); bx(-a, h - fr - st, a, h - fr + .005f, .0f, .05f); bx(-a, zm - .035f, a, zm + .03f, -.008f, .05f); bx(-a, zm - .02f, a, zm + .035f, .05f, .10f); if (bar) bx(-hw + g, h * .737f, hw - g, h * .748f, .008f, .045f); bx(-a, fr - .02f, a, fr + st * 1.4f, .05f, .10f); bx(-hw, 0, hw, fr - .005f, -.06f, .12f); });
}
// room air conditioner .60 by .40 m: white case, dark louvred face in a white rim, slotted sides; origin at the middle of its foot in the plane of the sash
inline void airUnit(World& w) {
    if (w.proto("ck_ac") >= 0) return; h96::proto(w, "ck_ac", [](MeshBuilder& b, int l) { const Tint W{238, 238, 234}; b.tint = W; b.box({-.30f, -.36f, 0}, {.30f, .12f, .40f}, M_PAINT, 8); b.tint = {92, 94, 98}; b.box({-.262f, -.364f, .045f}, {.262f, -.358f, .355f}, M_PAINT, 8); if (l) return; b.tint = {150, 152, 154}; for (int k = 0; k < 9; k++) b.box({-.25f, -.371f, .062f + k * .032f}, {.25f, -.363f, .074f + k * .032f}, M_PAINT, 8);
        b.tint = W; b.box({-.30f, -.378f, 0}, {.30f, -.36f, .045f}, M_PAINT, 8); b.box({-.30f, -.378f, .355f}, {.30f, -.36f, .40f}, M_PAINT, 8); for (float x : {-.30f, .262f}) b.box({x, -.378f, .045f}, {x + .038f, -.36f, .355f}, M_PAINT, 8 | 16 | 32); b.tint = {120, 122, 124}; for (int s = -1; s <= 1; s += 2) for (int k = 0; k < 6; k++) b.box({s > 0 ? .298f : -.303f, -.26f + k * .035f, .08f}, {s > 0 ? .303f : -.298f, -.245f + k * .035f, .33f}, M_PAINT, s > 0 ? 1 : 2); }, 30);
}
// the unit in the head of a hung sash: the upper light let down below it, pale boards on either side. Frame: middle of the sill, y = 0 the front of the sash
inline void airInHead(World& w, vec3 p, float yaw, float hw, float h, float u, float fr, Tint sash) {
    airUnit(w); const float z = h - fr - .41f; MeshBuilder& b = w.st; b.frame(p, yaw); w.put("ck_ac", b.xf({u, 0, z}), yaw); b.tint = {186, 188, 184}; b.box({-hw + fr, -.02f, z}, {u - .30f, .03f, z + .41f}, M_SASH, 8 | 32); b.box({u + .30f, -.02f, z}, {hw - fr, .03f, z + .41f}, M_SASH, 8 | 32); b.tint = sash; b.box({-hw + fr, -.03f, z - .085f}, {hw - fr, .03f, z}, M_SASH, 8); b.tint = {}; b.frame({0, 0, 0});
}
// Glass lantern against a wall: low kerb of dark tiles, broad grey bars, hipped ends, a wide cap along the wall, white boards inside. o: foot of the wall in the middle, yaw as for a facade; hw half length, dep depth, ht half length of the cap, zk top of the kerb
inline void skylight(World& w, vec2 o, float yaw, float hw, float dep, float zg, float zk, float zt, float ht) {
    MeshBuilder& b = w.st; b.frame({o.x, o.y, 0}, yaw); const float yf = -dep; const Tint AL{150, 156, 162}, AL2{128, 134, 140}; b.tint = {150, 122, 124};
    for (int s = -1; s <= 1; s += 2) b.box({s > 0 ? hw - .22f : -hw, yf, zg}, {s > 0 ? hw : -hw + .22f, 0, zk - .13f}, M_STACKBRICK, 16); b.box({-hw, yf, zg}, {hw, yf + .22f, zk - .13f}, M_STACKBRICK, 16); b.tint = {92, 95, 102}; for (int s = -1; s <= 1; s += 2) b.box({s > 0 ? hw - .20f : -hw - .03f, yf - .03f, zk - .14f}, {s > 0 ? hw + .03f : -hw + .20f, 0, zk}, M_SASH); b.box({-hw - .03f, yf - .03f, zk - .14f}, {hw + .03f, yf + .20f, zk}, M_SASH);
    b.tint = {70, 74, 80}; b.quad({-hw, yf, zk - .30f}, {hw, yf, zk - .30f}, {hw, 0, zk - .30f}, {-hw, 0, zk - .30f}, M_PAINT); b.tint = {200, 210, 218}; for (int k = 0; k < 4; k++) for (int j = 0; j < 2; j++) { const float x0 = -hw + .24f + (2 * hw - .48f) * k / 4, x1 = x0 + (2 * hw - .48f) / 4 - .06f, y0 = yf + .26f + (dep - .30f) * j / 2, y1 = y0 + (dep - .30f) / 2 - .06f; b.quad({x0, y0, zk - .06f}, {x1, y0, zk - .06f}, {x1, y1, zk - .06f}, {x0, y1, zk - .06f}, M_PAINT); }      // white boards over the well
    const vec3 A{-hw + .06f, yf + .06f, zk}, B{hw - .06f, yf + .06f, zk}, D{-ht, -.06f, zt}, C{ht, -.06f, zt}, P{-hw + .06f, -.05f, zk}, Q{hw - .06f, -.05f, zk};
    MeshBuilder& g = w.gl; const size_t g0 = g.v.size(); g.frame({o.x, o.y, 0}, yaw); g.tint = {212, 218, 222}; g.quad(A, B, C, D, M_GLASS); g.tri(P, A, D, M_GLASS); g.tri(B, Q, C, M_GLASS); for (size_t i = g0; i < g.v.size(); i++) g.v[i].n = packN(normalize(g.xn({0, -1, .062f}))); g.tint = {}; g.frame({0, 0, 0});      // upright normals: a sloping pane would mirror the whole sky, which the frames do not show
    auto bar = [&](vec3 a, vec3 c, vec3 n, float bw, float up, float dn) { const vec3 t = normalize(c - a), s = normalize(cross(t, n)) * (bw / 2), u = n * up, d = n * -dn; b.quad(a - s + u, a + s + u, c + s + u, c - s + u, M_SASH); b.quad(a + s + d, a - s + d, c - s + d, c + s + d, M_SASH); b.quad(a + s + u, a + s + d, c + s + d, c + s + u, M_SASH); b.quad(a - s + d, a - s + u, c - s + u, c - s + d, M_SASH); };
    const vec3 n = normalize(cross(B - A, D - A)); const float X = hw - .06f; auto S = [&](float x, float t) { return vec3{x, A.y + (D.y - A.y) * t, zk + (zt - zk) * t}; }; b.tint = AL;
    for (int k = 1; k < 7; k++) { const float x = -X + 2 * X * k / 7, t = std::min(1.f, (X - std::fabs(x)) / (X - ht)); bar(S(x, 0), S(x, t), n, .075f, .035f, .05f); } { const float t = .55f, x = X + (ht - X) * t; bar(S(-x, t), S(x, t), n, .06f, .02f, .05f); } bar(A + vec3{0, .03f, .02f}, B + vec3{0, .03f, .02f}, n, .10f, .03f, .06f);
    for (int s = -1; s <= 1; s += 2) { const vec3 F = s < 0 ? A : B, W = s < 0 ? P : Q, T = s < 0 ? D : C, m = normalize(cross(T - F, W - F)) * float(-s), h = normalize(n + m); b.tint = AL; bar(F, T, h, .11f, .04f, .05f); b.tint = AL2; bar(W, T, m, .09f, .03f, .05f); bar(F, W, m, .09f, .03f, .05f); for (int k = 1; k < 3; k++) { const float u = k / 3.f; bar(mix(F, W, u), mix(F, T, u), m, .06f, .02f, .04f); } bar(mix(F, T, .5f), mix(W, T, .5f), m, .06f, .02f, .04f); }
    b.tint = {166, 172, 178}; b.box({-ht - .07f, -.24f, zt - .05f}, {ht + .07f, .02f, zt + .035f}, M_SASH, 8);
    b.tint = {214, 222, 230}; const vec3 o2 = n * -.14f; for (int k = 0; k < 7; k++) { const float x0 = -X + 2 * X * k / 7 + .05f, x1 = -X + 2 * X * (k + 1) / 7 - .05f, t = std::min(.40f - .03f * float(k % 3), (X - std::max(std::fabs(x0), std::fabs(x1))) / (X - ht) + .16f); b.quad(S(x0, .0f) + o2, S(x1, .0f) + o2, S(x1, t) + o2, S(x0, t + .012f * float(k % 2)) + o2, M_PAINT); }
    b.tint = {}; b.frame({0, 0, 0});
}
}  // namespace ck
