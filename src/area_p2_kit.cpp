// Fences of the areaways: a kerb of long blocks that rises with the pavement, two flat bars let through by square bars with cast spear heads, every so often a stouter one with a stay behind it. Kerb and flat bars are
// swept along the slope and belong to the still world; the upright bars are copies in groups of four, since nothing on a slope may lean.
#include "kit_p2.h"
#include "railkit.h"
#include "ninekit.h"
namespace {
void groups(World& w) {
    if (w.proto("p2_pick") >= 0) return;
    // four bars with their heads: the middle of the group at x = 0, z = 0 on the kerb, one unit high up to the shoulder of the heads
    for (const int N : {4, 1}) part(w, N == 4 ? "p2_pick" : "p2_one", 3, 14, 40, 170, [N](Kit& k, int l) {
        k.tint = {255, 255, 255}; k.useInst = 1; const float b = l == 2 ? .010f : .0072f;
        for (int q = 0; q < N; q++) { const float a = N == 4 ? -.75f + .5f * q : 0; k.bx({a, -b}, {a, b}, {0, 0}, {1, 0}, -b, b, M_IRON, l ? 15 : 12); if (l == 2) continue;
            const float r[6] = {.0085f, .0135f, .0085f, .0175f, .0120f, .0006f}, z[6] = {-.004f, .004f, .014f, .046f, .072f, .112f}; const int n = l ? 4 : 6;      // collar, waist, leaf, point; the leaf is flatter than broad
            for (int j = l ? 2 : 0; j < 5; j++) for (int e = 0; e < n; e++) { const float s = 2 * PI * e / n, t = 2 * PI * (e + 1) / n, fl = j >= 2 ? .62f : 1.f; const vec2 u{std::cos(s), std::sin(s)}, v{std::cos(t), std::sin(t)}; k.q4({{a, r[j] * u.x}, r[j] * fl * u.y, {1, z[j]}}, {{a, r[j] * v.x}, r[j] * fl * v.y, {1, z[j]}}, {{a, r[j + 1] * v.x}, r[j + 1] * fl * v.y, {1, z[j + 1]}}, {{a, r[j + 1] * u.x}, r[j + 1] * fl * u.y, {1, z[j + 1]}}, {u.x + v.x, u.y + v.y, (r[j] - r[j + 1]) / (z[j + 1] - z[j]) * 2}, M_IRON); } } });
    part(w, "p2_post", 3, 14, 40, 170, [](Kit& k, int l) {      // the stouter bar in its shoe, with a turned urn, and the stay behind it
        k.tint = {255, 255, 255}; k.useInst = 1; const float b = .0145f; k.bx({0, -b}, {0, b}, {0, 0}, {1, .02f}, -b, b, M_IRON, l ? 15 : 12); if (l == 2) return; k.bx({0, -.030f}, {0, .030f}, {0, 0}, {0, .022f}, -.030f, .030f, M_IRON, 8);
        if (!l) k.bx({0, -.021f}, {0, .021f}, {0, .022f}, {0, .040f}, -.021f, .021f, M_IRON, 8);
        const float r[9] = {.022f, .022f, .012f, .013f, .029f, .031f, .018f, .010f, .0006f}, z[9] = {.018f, .030f, .036f, .046f, .068f, .084f, .104f, .122f, .150f}; const int n = l ? 5 : 9; for (int j = 0; j < 8; j++) for (int e = 0; e < n; e++) { const float s = 2 * PI * e / n, t = 2 * PI * (e + 1) / n; const vec2 u{std::cos(s), std::sin(s)}, v{std::cos(t), std::sin(t)}; k.q4({{0, r[j] * u.x}, r[j] * u.y, {1, z[j]}}, {{0, r[j] * v.x}, r[j] * v.y, {1, z[j]}}, {{0, r[j + 1] * v.x}, r[j + 1] * v.y, {1, z[j + 1]}}, {{0, r[j + 1] * u.x}, r[j + 1] * u.y, {1, z[j + 1]}}, {u.x + v.x, u.y + v.y, (r[j] - r[j + 1]) / (z[j + 1] - z[j]) * 2}, M_IRON); }
        if (l) return; const vec2 s[6] = {{.012f, -.16f}, {.045f, -.20f}, {.10f, -.34f}, {.155f, -.52f}, {.19f, -.68f}, {.20f, -1.02f /* into the ground behind the kerb */}}; for (int j = 0; j < 5; j++) for (float e : {-1.f, 1.f}) { const vec2 d = normalize(s[j + 1] - s[j]), nn{-d.y, d.x}; const float t = .006f; k.q4({{0, -.011f}, s[j].x + e * t * nn.x, {1, s[j].y + e * t * nn.y}}, {{0, .011f}, s[j].x + e * t * nn.x, {1, s[j].y + e * t * nn.y}}, {{0, .011f}, s[j + 1].x + e * t * nn.x, {1, s[j + 1].y + e * t * nn.y}}, {{0, -.011f}, s[j + 1].x + e * t * nn.x, {1, s[j + 1].y + e * t * nn.y}}, {0, e * nn.x, e * nn.y}, M_IRON); } });
}
}
namespace p2 {
void fence(World& w, const std::vector<vec3>& L, const Fence& f) {
    groups(w); if (L.size() < 2) return; auto& m = w.st; const vec3 org = m.org; const float yaw0 = m.yaw; const Tint t0 = m.tint; m.frame({0, 0, 0}); float at = 0;
    const float zk = f.kerbH, shoulder = f.h - .112f, low = .115f, high = shoulder - .085f; std::vector<vec3> walk;
    for (size_t s = 0; s + 1 < L.size(); s++) {
        const vec3 A = L[s], B = L[s + 1], D = B - A; const float len = std::sqrt(D.x * D.x + D.y * D.y); if (len < .12f) continue; const vec2 u{D.x / len, D.y / len}; const float yaw = std::atan2(u.y, u.x);
        const bool c0 = s > 0, c1 = s + 2 < L.size(); const float hk = f.kerbW / 2; auto P = [&](float x, float z, float y = 0) { return vec3{A.x + u.x * x - u.y * y, A.y + u.y * x + u.x * y, A.z + D.z * x / len + z}; };
        // kerb: blocks of a pace and a half, their joints a dark line; at a corner the first goes through and the next butts against it
        { const float a = c0 ? hk + .002f : 0, e = c1 ? len + hk : len; const int n = std::max(1, int((e - a) / 1.55f + .5f)); for (int k = 0; k < n; k++) { const float x0 = a + (e - a) * k / n + (k ? .003f : 0), x1 = a + (e - a) * (k + 1) / n - (k + 1 < n ? .003f : 0); const float h = hashf(int(A.x * 9 + x0 * 31), int(A.y * 9)) - .5f, g = 1 + .10f * h; m.tint = {uint8_t(clampf(f.kerb.r * g, 0, 255)), uint8_t(clampf(f.kerb.g * g, 0, 255)), uint8_t(clampf(f.kerb.b * (g - .02f * h), 0, 255))};
              const float H = zk + .22f; rk::sweep(m, {P(x0, zk - H / 2), P(x1, zk - H / 2)}, rk::bar(f.kerbW, H, .012f, 2), f.stone, 3); } }
        const float ga = f.gate - at - f.gateW / 2, gb = ga + f.gateW; const bool gate = f.gate >= 0 && ga > .1f && gb < len - .1f; m.tint = f.iron;
        std::vector<std::pair<float, float>> runs; if (gate) { runs = {{0, ga}, {gb, len}}; } else runs = {{0, len}};
        for (auto [a, e] : runs) {
            if (e - a < .10f) continue; for (float z : {low, high}) rk::sweep(m, {P(a == 0 && !c0 && f.wall0 ? -.05f : a, zk + z), P(e == len && !c1 && f.wall1 ? e + .05f : e, zk + z)}, rk::bar(.030f, .011f, .002f, 1), M_IRON, 3);
            const int np = std::max(1, int((e - a) / f.post + .5f)); for (int k = 0; k < np; k++) { const float x0 = a + (e - a) * k / np, x1 = a + (e - a) * (k + 1) / np; if (!(k == 0 && a == 0 && (c0 || f.wall0))) w.put("p2_post", P(x0, zk), yaw, 1, shoulder, f.iron); else if (c0) w.put("p2_post", P(x0, zk), yaw, 1, shoulder, f.iron);
                if (k + 1 == np && !(e == len && (c1 || f.wall1))) w.put("p2_post", P(x1, zk), yaw, 1, shoulder, f.iron);
                const float r = x1 - x0, room = r - .115f; const int n = std::max(1, int(room / .115f + .5f)); const float p = r / (n + 1); int q = 1; while (q <= n) { const int c = std::min(4, n - q + 1); if (c == 4) { const float mid = x0 + p * (q + 1.5f); w.put("p2_pick", P(mid, zk), yaw, p * 2, shoulder, f.iron); q += 4; } else { for (; q <= n; q++) { const float x = x0 + p * q; w.put("p2_one", P(x, zk), yaw, 1, shoulder, f.iron); } } } }
            if ((a == 0 && !c0 && f.wall0) || (e == len && !c1 && f.wall1)) for (float z : {low, high}) for (int q = 0; q < 2; q++) if (q ? e == len && !c1 && f.wall1 : a == 0 && !c0 && f.wall0) { const vec3 c = P(q ? len - .004f : .004f, zk + z); m.frame(c, yaw); m.box({-.006f, -.032f, -.024f}, {.006f, .032f, .024f}, M_IRON); m.frame({0, 0, 0}); }      // plate on the wall
        }
        if (gate) {      // a leaf of the same bars in a frame, hung on two knuckles, a latch on the other side
            const float hh = shoulder, g0 = ga, g1 = gb; const int two = f.gateW > 1.4f ? 2 : 1; for (int leaf = 0; leaf < two; leaf++) { const float ga = mixf(g0, g1, float(leaf) / two) + (leaf ? .004f : 0), gb = mixf(g0, g1, float(leaf + 1) / two) - (leaf + 1 < two ? .004f : 0); for (float x : {ga + .018f, gb - .018f}) rk::sweep(m, {P(x, zk + .05f), P(x, zk + hh)}, rk::bar(.022f, .022f, .002f, 1), M_IRON, 3); for (float z : {.06f, low + .02f, high}) rk::sweep(m, {P(ga + .018f, zk + z), P(gb - .018f, zk + z)}, rk::bar(.030f, .011f, .002f, 1), M_IRON, 3);
            const int n = 7; const float p = (gb - ga - .036f) / (n + 1); for (int k = 1; k <= n; k++) w.put("p2_one", P(ga + .018f + p * k, zk + .05f), yaw, 1, shoulder - .05f, f.iron); for (float z : {.20f, high - .10f}) { const vec3 c = P(leaf ? gb - .001f : ga + .001f, zk + z); m.cyl(c - vec3{0, 0, .035f}, c + vec3{0, 0, .035f}, .011f, .011f, 8, M_IRON); } if (leaf) continue; m.frame(P(gb - .03f, zk + high - .18f), yaw); m.box({-.045f, -.020f, -.055f}, {.045f, .020f, .055f}, M_IRON); m.cyl({-.01f, -.02f, .01f}, {-.01f, -.05f, .01f}, .006f, .006f, 8, M_BRONZE); m.sphere({-.01f, -.062f, .01f}, {.020f, .014f, .020f}, 10, M_BRONZE); m.frame({0, 0, 0}); } }
        walk.push_back(A); walk.push_back(B); at += len;
    }
    rk::strip(w, walk, f.kerbH + f.h - .1f); m.frame(org, yaw0); m.tint = t0;
}
}
