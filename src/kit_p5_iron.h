// Wrought ironwork in panes and fanlights, for the doors east of Amsterdam Avenue: flat bars bent into scrolls, held by collars, before the glass. Everything lies in the plane of a wall
// seen from outside: x to the right, z up, y the depth of the middle of the bars. l is the level of detail: 0 round bars, 1 three-sided ones with fewer bends, 2 nothing (the pane alone).
#pragma once
#include "campus.h"
#include "masonry.h"
namespace p5 {
// a C-scroll: from the volute round a to the volute round b along a bow of height h to the left of a->b; turns: how far each end curls in
inline std::vector<vec2> scroll(vec2 a, vec2 b, float h, float r, float turns, int n, bool s = false /* the second volute curls the other way: an S */) {
    const vec2 d = b - a; const float L = length(d); const vec2 u = d * (1 / L), v{-u.y, u.x}; std::vector<vec2> p; const int m = std::max(4, int(n * turns));
    auto end = [&](vec2 c, float a0, float dir, bool out) { std::vector<vec2> q; for (int k = 0; k <= m; k++) { const float t = float(k) / m, g = a0 + dir * 2 * PI * turns * t, R = r * (1 - .80f * t); q.push_back(c + u * (R * std::cos(g)) + v * (R * std::sin(g))); } if (!out) std::reverse(q.begin(), q.end()); return q; };
    const auto e0 = end(a, PI / 2, 1, false), e1 = end(b, s ? -PI / 2 : PI / 2, s ? 1.f : -1.f, true); p = e0; const vec2 A = e0.back(), B = e1.front();
    for (int k = 1; k < n; k++) { const float t = float(k) / n; p.push_back(A + (B - A) * t + v * (h * std::sin(PI * t) * (s ? std::cos(PI * t) * 1.4f : 1.f))); }
    p.insert(p.end(), e1.begin(), e1.end()); return p;
}
inline void rod(MeshBuilder& b, const std::vector<vec2>& p, float y, float r, int l) { std::vector<vec3> q; for (size_t k = 0; k < p.size(); k += l ? 2 : 1) q.push_back({p[k].x, y, p[k].y}); if (l && (p.size() - 1) % 2) q.push_back({p.back().x, y, p.back().y}); b.tube(q, l ? r * 1.15f : r, l ? 3 : 6, M_IRON); }
inline void collar(MeshBuilder& b, float x, float z, float y, float w, float h) { b.box({x - w, y - .011f, z - h}, {x + w, y + .009f, z + h}, M_IRON, 8); }
// a square light behind scrolls: a border with cut corners, an upright oval with a rosette in the middle, a pair of scrolls over it and one below, two at its sides (60 Morningside Drive, 2008)
inline void light(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, int l) {
    if (l > 1) return; b.tint = {30, 31, 33}; const float cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, W = (x1 - x0) / 2, H = (z1 - z0) / 2, i = .022f, c = .050f, r = .0060f;
    rod(b, {{cx - W + i + c, cz - H + i}, {cx + W - i - c, cz - H + i}, {cx + W - i, cz - H + i + c}, {cx + W - i, cz + H - i - c}, {cx + W - i - c, cz + H - i}, {cx - W + i + c, cz + H - i}, {cx - W + i, cz + H - i - c}, {cx - W + i, cz - H + i + c}, {cx - W + i + c, cz - H + i}}, y, r, 0);
    for (float s : {-1.f, 1.f}) { b.box({cx - .006f, y - .006f, s > 0 ? cz + H - i : cz - H}, {cx + .006f, y + .006f, s > 0 ? cz + H : cz - H + i}, M_IRON); b.box({s > 0 ? cx + W - i : cx - W, y - .006f, cz - .006f}, {s > 0 ? cx + W : cx - W + i, y + .006f, cz + .006f}, M_IRON); }
    std::vector<vec2> o; const int n = 16; for (int k = 0; k <= n; k++) { const float a = 2 * PI * k / n; o.push_back({cx + W * .30f * std::sin(a), cz + H * .42f * std::cos(a)}); } rod(b, o, y, r, l);
    if (!l) { b.lathe({{0, 0}, {.012f, .004f}, {.030f, .006f}, {.032f, .014f}, {.018f, .020f}, {0, .022f}}, 10, {cx, y, cz - .011f}, M_IRON); for (int k = 0; k < 8; k++) { const float a = PI * k / 4; b.box({cx + .022f * std::cos(a) - .010f, y - .012f, cz + .026f * std::sin(a) - .010f}, {cx + .022f * std::cos(a) + .010f, y + .004f, cz + .026f * std::sin(a) + .010f}, M_IRON, 8); } }
    for (float sx : {-1.f, 1.f}) for (float sz : {-1.f, 1.f}) { auto M = [&](std::vector<vec2> p) { for (auto& q : p) q = {cx + sx * q.x, cz + sz * q.y}; return p; }; rod(b, M(scroll({W * .22f, H * .68f}, {W * .66f, H * .22f}, W * .16f, W * .125f, 1.1f, 7)), y, r, l); if (!l) rod(b, M(scroll({W * .60f, H * .70f}, {W * .36f, H * .52f}, W * .02f, W * .06f, .8f, 4)), y, r * .8f, 0); }
    if (!l) { collar(b, cx, cz + H * .42f + .010f, y, .014f, .012f); collar(b, cx, cz - H * .42f - .010f, y, .014f, .012f); for (float s : {-1.f, 1.f}) collar(b, cx + s * (W * .30f + .008f), cz, y, .010f, .015f); }
}
// a fanlight: rays from a half round boss, between them pairs of scrolls in two rings and a row of rounds under the arch
inline void fan(MeshBuilder& b, float cx, float z0, float R, float y, int l, int rays = 9) {
    if (l > 1) return; b.tint = {32, 35, 40}; auto P = [&](float r, float a) { return vec2{cx + r * std::cos(a), z0 + r * std::sin(a)}; }; auto arc = [&](float r, int n) { std::vector<vec2> p; for (int k = 0; k <= n; k++) p.push_back(P(r, PI * k / n)); return p; };
    rod(b, arc(R - .016f, 28), y, .009f, l); rod(b, arc(R * .20f, 10), y, .010f, l); rod(b, arc(R * .84f, 26), y, .006f, l); b.box({cx - R, y - .010f, z0}, {cx + R, y + .010f, z0 + .022f}, M_IRON);
    for (int k = 0; k <= rays; k++) { const float a = PI * k / rays; if (k && k < rays) rod(b, {P(R * .20f, a), P(R * .84f, a)}, y, .0065f, 0); }
    for (int k = 0; k < rays; k++) { const float a = PI * (k + .5f) / rays, d = PI / rays; for (float s : {-1.f, 1.f}) { rod(b, scroll(P(R * .37f, a + s * d * .17f), P(R * .70f, a + s * d * .22f), -s * R * .035f, R * .040f, 1.15f, 7, false), y, .0055f, l); if (!l) rod(b, scroll(P(R * .50f, a + s * d * .08f), P(R * .60f, a + s * d * .30f), s * R * .01f, R * .020f, .8f, 4), y, .0045f, 0); } if (!l) b.sphere({P(R * .76f, a).x, y, P(R * .76f, a).y}, {.014f, .008f, .014f}, 7, M_IRON); }
    const int n = rays * 2; for (int k = 0; k < n; k++) { const float a = PI * (k + .5f) / n, q = R * .92f; std::vector<vec2> c; const vec2 o = P(q, a); for (int e = 0; e <= 8; e++) c.push_back(o + vec2{std::cos(e * PI / 4), std::sin(e * PI / 4)} * (R * .058f)); rod(b, c, y, .0048f, l); }
}
// One kerb round a bed: P is its outer face, the pavement on the right of the way, the bed on the left. Its height is taken from the pavement every .4 m and smoothed over a metre, so that stones and corners share one line; corners are
// mitred, joints 4 mm wide lie some 1.5 m apart. The soil has to stay below it: soilAt() of b_wiencourt.cpp lays it 8 cm under this top
const float KERB_H = .125f, KERB_T = .13f;
inline void bedKerb(World& w, const std::vector<vec2>& P, Tint t, float h = KERB_H, float th = KERB_T) {
    struct S { vec2 p, m; float z, s; int seg; }; std::vector<S> q; float run = 0; auto left = [&](size_t k) { const vec2 d = normalize(P[k + 1] - P[k]); return vec2{-d.y, d.x}; };
    for (size_t k = 0; k + 1 < P.size(); k++) { const float L = length(P[k + 1] - P[k]); const int n = std::max(1, int(L / .4f + .5f)); for (int i = 0; i <= n; i++) { if (k && !i) { q.back().seg = int(k); continue; } vec2 m = left(k); if (i == n && k + 2 < P.size()) { const vec2 o = left(k + 1), c = normalize(m + o); m = c * (1 / std::max(.35f, dot(c, m))); } const vec2 p = P[k] + (P[k + 1] - P[k]) * (float(i) / n), o = p - m * .24f; q.push_back({p, m, w.groundZ(o.x, o.y), run + L * i / n, int(k)}); } run += L; }
    { const size_t c = q.size() / 2; auto keep = [](float& a, float b) { if (std::fabs(a - b) > .15f) a = b; }; for (size_t i = c; i-- > 0;) keep(q[i].z, q[i + 1].z); for (size_t i = c + 1; i < q.size(); i++) keep(q[i].z, q[i - 1].z); }      // an end that runs in beside a house does not take the height of its floor
    std::vector<float> z(q.size()); for (size_t i = 0; i < q.size(); i++) { float a = 0, c = 0; for (auto& o : q) { const float u = 1 - std::fabs(o.s - q[i].s) / 1.1f; if (u > 0) { a += o.z * u; c += u; } } z[i] = a / c; }
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const size_t own = b.v.size(); const float e = .012f; float from = 0; int stone = 0; bool open = true; auto sharp = [&](int k) { return dot(left(size_t(k)), left(size_t(k) + 1)) < .6f; };
    for (size_t i = 0; i + 1 < q.size(); i++) { const vec2 A = q[i].p, B = q[i + 1].p, d = normalize(B - A); const bool c1 = i + 2 == q.size() || (q[i + 1].seg != q[i].seg && sharp(q[i].seg)), j1 = c1 || (q[i + 1].s - from > 1.35f && run - q[i + 1].s > .7f); const float g0 = open && i ? .002f : 0, g1 = j1 && i + 2 < q.size() ? .002f : 0;
        b.tint = mas::vary(t, hash2(int(P[0].x * 13) + stone * 7, int(P[0].y * 17) + stone), .06f); auto V = [&](int r, float in, float up) { const S& s = r ? q[i + 1] : q[i]; const vec2 p = s.p + s.m * in + d * (r ? -g1 : g0); return vec3{p.x, p.y, z[i + size_t(r)] + up}; }; const float f = -.22f;
        b.quad(V(0, 0, f), V(1, 0, f), V(1, 0, h - e), V(0, 0, h - e), M_GRANITE); b.quad(V(0, 0, h - e), V(1, 0, h - e), V(1, e, h), V(0, e, h), M_GRANITE); b.quad(V(0, e, h), V(1, e, h), V(1, th - e, h), V(0, th - e, h), M_GRANITE); b.quad(V(0, th - e, h), V(1, th - e, h), V(1, th, h - e), V(0, th, h - e), M_GRANITE); b.quad(V(1, th, f), V(0, th, f), V(0, th, h - e), V(1, th, h - e), M_GRANITE);
        for (int r = 0; r < 2; r++) if (r ? j1 : open) { std::vector<vec3> c{V(r, 0, f), V(r, th, f), V(r, th, h - e), V(r, th - e, h), V(r, e, h), V(r, 0, h - e)}; if (!r) std::reverse(c.begin(), c.end()); b.poly(c, M_GRANITE); }
        open = j1; if (j1) { from = q[i + 1].s; stone++; } }
    for (size_t v = own; v < b.v.size(); v++) b.v[v].ex[1] = 255; b.tint = {};      // the joints are modelled: longStones() adds none
}
}  // namespace p5
