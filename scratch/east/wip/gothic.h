// Carved stone for the churches and old houses of the east side (Cathedral of St John the Divine and its close, St Luke's, Notre Dame, Broadway Presbyterian):
// faces with openings of any outline, recessed portals lofted from station to station, bar tracery, spires with crockets, figures, and the city's survey shell in real stone.
// Everything is drawn in the frame of a wall: +x right along it seen from outside, +y into the building, +z up. l = level of detail 0..2.
#pragma once
#include "westkit.h"
namespace gth {
using wk::NOB; using wk::Hole; typedef std::vector<vec2> Pts;
inline Tint mul(Tint t, float k) { auto f = [&](float c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }
inline Tint mix(Tint a, Tint b, float k) { auto f = [&](float p, float q) { return uint8_t(mixf(p, q, k)); }; return {f(a.r, b.r), f(a.g, b.g), f(a.b, b.b)}; }
inline Pts rev(Pts p) { std::reverse(p.begin(), p.end()); return p; }
inline Pts at(Pts p, float dx, float dz) { for (auto& q : p) { q.x += dx; q.y += dz; } return p; }
// ---- faces -----------------------------------------------------------------------------------
inline void earcut(Pts p, std::vector<int> id, std::vector<int>& out) {        // counter-clockwise ring, may touch itself along bridges
    auto cr = [](vec2 a, vec2 b, vec2 c) { return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); }; int guard = 0;
    while (p.size() > 3) { int n = int(p.size()), best = -1; float bq = -1; bool strict = guard < 1;
        for (int k = 0; k < n; k++) { vec2 a = p[(k + n - 1) % n], b = p[k], c = p[(k + 1) % n]; float ar = cr(a, b, c); if (ar < 1e-9f) { if (ar > -1e-9f && dot(b - a, c - b) >= 0) { best = k; bq = 9; break; } continue; }
            bool in = false; for (int j = 0; j < n && !in; j++) { vec2 q = p[j]; if (length(q - a) < 1e-5f || length(q - b) < 1e-5f || length(q - c) < 1e-5f) continue; float e = strict ? -1e-7f : 1e-6f; if (cr(a, b, q) > e && cr(b, c, q) > e && cr(c, a, q) > e) in = true; } if (in) continue;
            float q = ar / (dot(b - a, b - a) + dot(c - b, c - b) + dot(a - c, a - c)); if (q > bq) { bq = q; best = k; } }
        if (best < 0) { if (guard++) break; continue; } guard = 0;
        if (bq < 8) { out.push_back(id[(best + n - 1) % n]); out.push_back(id[best]); out.push_back(id[(best + 1) % n]); } p.erase(p.begin() + best); id.erase(id.begin() + best); }
    if (p.size() == 3 && std::fabs(cr(p[0], p[1], p[2])) > 1e-9f) for (int k : {0, 1, 2}) out.push_back(id[k]);
}
// a plane face with holes: outline counter-clockwise from the front, holes in any direction
inline void face(MeshBuilder& b, const Pts& outer, const std::vector<Pts>& holes, float y, Mat m) {
    auto area = [](const Pts& p) { float a = 0; for (size_t k = 0; k < p.size(); k++) a += cross(p[k], p[(k + 1) % p.size()]); return a; }; Pts ring = area(outer) < 0 ? rev(outer) : outer; std::vector<Pts> H; for (auto h : holes) H.push_back(area(h) > 0 ? rev(h) : h);
    std::sort(H.begin(), H.end(), [](const Pts& a, const Pts& c) { auto mx = [](const Pts& p) { float m = -1e9f; for (vec2 q : p) m = std::max(m, q.x); return m; }; return mx(a) > mx(c); });
    auto hits = [](vec2 a, vec2 c, vec2 p, vec2 q) { auto cr = [](vec2 a, vec2 b, vec2 c) { return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); }; if (length(a - p) < 1e-5f || length(a - q) < 1e-5f || length(c - p) < 1e-5f || length(c - q) < 1e-5f) return false; return cr(a, c, p) * cr(a, c, q) < 0 && cr(p, q, a) * cr(p, q, c) < 0; };
    for (size_t h = 0; h < H.size(); h++) { size_t bi = 0, bj = 0; float bd = 1e9f; for (size_t j = 0; j < H[h].size(); j++) for (size_t i = 0; i < ring.size(); i++) { float d = length(ring[i] - H[h][j]); if (d >= bd) continue; bool x = false; for (size_t k = 0; k < ring.size() && !x; k++) x = hits(ring[i], H[h][j], ring[k], ring[(k + 1) % ring.size()]); for (size_t g = h; g < H.size() && !x; g++) for (size_t k = 0; k < H[g].size() && !x; k++) x = hits(ring[i], H[h][j], H[g][k], H[g][(k + 1) % H[g].size()]); if (!x) { bd = d; bi = i; bj = j; } }
        Pts add; for (size_t k = 0; k <= H[h].size(); k++) add.push_back(H[h][(bj + k) % H[h].size()]); add.push_back(ring[bi]); ring.insert(ring.begin() + bi + 1, add.begin(), add.end()); }
    std::vector<int> id(ring.size()), out; for (size_t k = 0; k < id.size(); k++) id[k] = int(k); earcut(ring, id, out); uint32_t v0 = uint32_t(b.v.size()); for (vec2 q : ring) b.vert({q.x, y, q.y}, {0, -1, 0}, q.x, q.y, m); for (int k : out) b.i.push_back(v0 + uint32_t(k));
}
inline Pts rect(float x0, float x1, float z0, float z1) { return {{x0, z0}, {x1, z0}, {x1, z1}, {x0, z1}}; }
// walls standing on a plan (x, y), outside on the right of the direction of travel; courses of height ch
inline void ext(MeshBuilder& b, const Pts& P, float z0, float z1, Mat m, float ch = .45f, float rz = 0, bool closed = false) { size_t v0 = b.v.size(), n = P.size(); for (size_t k = 0; k + 1 < n + (closed ? 1 : 0); k++) { vec2 a = P[k], c = P[(k + 1) % n]; if (length(a - c) < 1e-3f) continue; b.quad({a.x, a.y, z0}, {c.x, c.y, z0}, {c.x, c.y, z1}, {a.x, a.y, z1}, m); } if (ch > 0) wk::tag(b, v0, ch, 0); if (rz > 0) wk::rain(b, v0, rz); }
inline void flat(MeshBuilder& b, const Pts& P, float z, Mat m) { std::vector<vec3> q; for (vec2 a : P) q.push_back({a.x, a.y, z}); b.poly(q, m); }
// surface between rows of points: each row runs up the left side, over and down the right one; rows go from the front inwards
inline void loft(MeshBuilder& b, const std::vector<std::vector<vec3>>& R, Mat m, const std::function<Tint(int)>& tint = nullptr, const std::vector<float>& ao = {}) {
    for (size_t r = 0; r + 1 < R.size(); r++) { auto &A = R[r], &B = R[r + 1]; size_t n = A.size(); if (tint) b.tint = tint(int(r)); uint32_t v0 = uint32_t(b.v.size()); float L = 0;
        for (size_t k = 0; k < n; k++) { vec3 T0 = k ? normalize(A[k] - A[k - 1] + B[k] - B[k - 1]) : vec3{0, 0, 0}, T1 = k + 1 < n ? normalize(A[k + 1] - A[k] + B[k + 1] - B[k]) : vec3{0, 0, 0}; vec3 T = T0 + T1; if (k && k + 1 < n && dot(T0, T1) < .3f) T = T1; vec3 N = normalize(cross(B[k] - A[k], T)); if (k) L += length(A[k] - A[k - 1]);
            for (int e = 0; e < 2; e++) { uint32_t q = b.vert(e ? B[k] : A[k], N, L, float(e), m); if (ao.size() > r + 1) b.v[q].ex[2] = uint8_t(255 * ao[r + size_t(e)]); } }
        for (uint32_t k = 0; k + 1 < n; k++) { uint32_t a = v0 + 2 * k; b.i.insert(b.i.end(), {a, a + 1, a + 3, a, a + 3, a + 2}); } }
}
inline void shade(MeshBuilder& b, size_t v0, float k) { for (; v0 < b.v.size(); v0++) b.v[v0].ex[2] = uint8_t(b.v[v0].ex[2] * k); }
// ---- tracery ---------------------------------------------------------------------------------
inline void bar(MeshBuilder& b, const Pts& P, bool closed, float w, float y, float d, int l, Mat m) {     // a moulded bar of stone along a line in the plane of the window
    float h = w / 2; if (l == 0) wk::run(b, P, closed, {{h, y + d}, {h, y + d * .45f}, {h * .38f, y}, {-h * .38f, y}, {-h, y + d * .45f}, {-h, y + d}}, m); else if (l == 1) wk::run(b, P, closed, {{h, y + d}, {h * .6f, y}, {-h * .6f, y}, {-h, y + d}}, m); else wk::run(b, P, closed, {{h, y + d * .3f}, {-h, y + d * .3f}}, m);
}
inline Pts circle(float x, float z, float r, int S) { return wk::ring(x, z, r, S); }
inline Pts foil(float x, float z, float r, int n, int S, float turn = 0, float deep = .52f) {      // an opening of n lobes in a circle of radius r (counter-clockwise)
    float a = r * deep, q = r - a, th = PI / n, t = a * std::cos(th) + std::sqrt(std::max(0.f, q * q - a * a * std::sin(th) * std::sin(th))), ph = std::atan2(t * std::sin(th), t * std::cos(th) - a); Pts p; for (int k = 0; k < n; k++) { float c = turn + 2 * PI * k / n; for (int s = 0; s < S; s++) { float f = c - ph + 2 * ph * (s + .001f) / S; p.push_back({x + a * std::cos(c) + q * std::cos(f), z + a * std::sin(c) + q * std::sin(f)}); } } return p;
}
inline Pts star(float x, float z, float r0, float r1, int n, float turn = 0) { Pts p; for (int k = 0; k < 2 * n; k++) { float a = turn + PI * k / n, r = k & 1 ? r0 : r1; p.push_back({x + r * std::cos(a), z + r * std::sin(a)}); } return p; }
// a slab with an opening: front, and the sides of the opening
inline void slab(MeshBuilder& b, const Pts& outer, const std::vector<Pts>& H, float y, float d, Mat m, bool edge = true) { face(b, outer, H, y, m); if (!edge) return; for (auto h : H) { float a = 0; for (size_t k = 0; k < h.size(); k++) a += cross(h[k], h[(k + 1) % h.size()]); if (a > 0) h = rev(h); wk::run(b, h, true, {{0, y}, {0, y + d}}, m); } }
inline Hole pointed(float x, float hw, float z0, float zs, float top) { float r = (top - zs) / hw; return {x, hw, z0, zs, 2, std::max(.5f, (r * r + 1) / 4)}; }      // from the height of its crown
// two lights under a circle in a pointed opening: the window of the nave and the west front. Built round x = 0, the sill at z = 0; the arch springs at zs
inline void twoLights(MeshBuilder& b, float hw, float zs, float top, float y, int l, Mat m, Tint stone, Tint glass, int foils = 8, bool cusps = true, float w = .2f) {
    int S = l == 0 ? 18 : l == 1 ? 12 : 8; Hole o = pointed(0, hw, 0, zs, top); float q = hw - w * .2f, r = std::min(hw * .74f, (top - zs) * .40f), cz = top - r * 1.02f - w - (hw - r) * .30f, sub = cz - r - w * .1f, hs = hw / 2;
    b.tint = glass; { Pts g = rev(o.outline(S)); wk::face(b, g, y + .16f, M_GLASS); } b.tint = stone;
    for (int e = -1; e <= 1; e += 2) { Hole s = pointed(e * hs, hs - w * .15f, 0, sub - hs * .95f, sub + hs * .55f); bar(b, s.outline(S), false, w * .8f, y, .16f, l, m); if (l == 0 && cusps) for (int f = -1; f <= 1; f += 2) bar(b, {{e * hs + f * (hs - w * .4f), s.zs}, {e * hs + f * (hs * .42f), s.zs + hs * .42f}, {e * hs + f * hs * .5f, s.zs + hs * .95f}}, false, w * .35f, y + .05f, .1f, 1, m); }
    b.box({-w / 2, y, 0}, {w / 2, y + .16f, sub - hs * .9f}, m, NOB | 16 | 32); bar(b, circle(0, cz, r, S + 6), true, w * .85f, y, .16f, l, m);
    if (l < 2) { Pts f = foil(0, cz, r - w * .3f, foils, l ? 3 : 5, PI / 2); bar(b, rev(f), true, w * .4f, y + .04f, .11f, l ? 2 : 1, m); if (l == 0) bar(b, circle(0, cz, r * .3f, 10), true, w * .3f, y + .05f, .08f, 1, m); }
    bar(b, o.outline(S), false, w, y - .02f, .18f, l, m); (void)q;
}
// ---- crockets, spires, gablets, figures --------------------------------------------------------
inline void knob(MeshBuilder& b, vec3 c, float r, int l, Mat m) { if (l == 0) { b.sphere(c, {r, r, r * .85f}, 6, m); return; } vec3 p[6] = {{c.x + r, c.y, c.z}, {c.x, c.y + r, c.z}, {c.x - r, c.y, c.z}, {c.x, c.y - r, c.z}, {c.x, c.y, c.z + r}, {c.x, c.y, c.z - r}}; for (int k = 0; k < 4; k++) { b.tri(p[k], p[(k + 1) % 4], p[4], m); if (l < 2) b.tri(p[(k + 1) % 4], p[k], p[5], m); } }
inline void crocket(MeshBuilder& b, vec3 p, vec3 out, float s, int l, Mat m) {        // a curled leaf standing out from an edge
    if (l == 2) { knob(b, p + out * (s * .5f), s * .5f, 2, m); return; } vec3 u{0, 0, 1}; vec3 a = p, c = p + out * (s * .75f) + u * (s * .1f), d = p + out * (s * .95f) + u * (s * .62f); if (l == 0) { b.cyl(a, c, s * .26f, s * .2f, 5, m, false); knob(b, c + u * (s * .12f), s * .3f, 1, m); knob(b, d, s * .26f, 1, m); } else { b.cyl(a, d, s * .3f, s * .3f, 4, m, false); }
}
inline void finial(MeshBuilder& b, vec3 p, float s, int l, Mat m) { b.cyl(p, {p.x, p.y, p.z + s * 2.2f}, s * .22f, s * .16f, l ? 4 : 6, m, false); knob(b, {p.x, p.y, p.z + s * 2.3f}, s * .3f, l, m); if (l < 2) for (int k = 0; k < 4; k++) { float a = PI / 2 * k; knob(b, {p.x + std::cos(a) * s * .5f, p.y + std::sin(a) * s * .5f, p.z + s * 1.25f}, s * .32f, l ? 2 : 1, m); } }
inline void spire(MeshBuilder& b, float x, float y, float z0, float z1, float r, int n, int rows, float s, int l, Mat m) {      // n-sided spire with crockets up its edges
    std::vector<vec2> pr{{r, 0}, {r * .06f, z1 - z0 - s * 2}}; std::vector<vec3> A, B; for (int k = 0; k <= n; k++) { float a = 2 * PI * (k + .5f) / n; A.push_back({x + r * std::cos(a), y + r * std::sin(a), z0}); B.push_back({x + r * .07f * std::cos(a), y + r * .07f * std::sin(a), z1 - s * 2}); }
    for (int k = 0; k < n; k++) b.quad(A[k], A[k + 1], B[k + 1], B[k], m); int step = n > 4 && l > 0 ? 2 : 1; if (l == 2) { rows = std::max(3, rows / 2); }
    for (int k = 0; k < n; k += step) { float a = 2 * PI * (k + .5f) / n; vec3 o{std::cos(a), std::sin(a), 0}; for (int q = 0; q < rows; q++) { float t = (q + .55f) / (rows + .4f); vec3 p = A[k] + (B[k] - A[k]) * t; crocket(b, p, o, s * mixf(1.05f, .7f, t), l, m); } } finial(b, {x, y, z1 - s * 2.3f}, s, l, m);
}
// steep little gable with a cusped arch, its face at y (depth d behind it), foot at z
inline void gablet(MeshBuilder& b, float x, float w, float z, float zs, float top, float y, float d, int l, Mat m, Tint face_, Tint edge, bool open = true) {
    float h = w / 2; b.tint = face_; Hole a = pointed(x, h * .66f, z, zs, zs + (top - zs) * .42f); Pts tri{{x - h, z}, {x - h, zs}, {x, top}, {x + h, zs}, {x + h, z}}; Pts ar = a.head(l == 0 ? 10 : 6); Pts poly{{x - h, z}, {x - h * .66f, z}}; for (vec2 q : ar) poly.push_back(q); poly.push_back({x + h * .66f, z}); poly.push_back({x + h, z}); poly.push_back({x + h, zs}); poly.push_back({x, top}); poly.push_back({x - h, zs}); if (open) { face(b, poly, {}, y, m); wk::run(b, a.outline(l == 0 ? 10 : 6), false, {{0, y}, {0, y + d * .7f}}, m); } else { std::reverse(tri.begin(), tri.end()); wk::face(b, tri, y, m); }
    b.tint = edge; float e = w * .09f; for (int s = -1; s <= 1; s += 2) { vec3 p{x + s * (h + e), y - e, zs - e}, q{x, y - e, top + e * 1.6f}, dn{0, 0, -e * 2.4f}, bk{0, d + e, 0}; if (s < 0) { b.quad(p + dn, q + dn, q, p, m); b.quad(p, q, q + bk, p + bk, m); } else { b.quad(q + dn, p + dn, p, q, m); b.quad(q, p, p + bk, q + bk, m); } int n = l == 2 ? 2 : 4; for (int k = 0; k < n; k++) { vec3 c = p + (q - p) * ((k + .6f) / (n + .3f)); c.y += d * .3f; crocket(b, c, normalize(vec3{s * .8f, 0, .5f}), w * .15f, l, m); } }
    finial(b, {x, y + d * .3f, top}, w * .16f, l, m);
}
// a robed figure of height h standing at p and looking along -y
inline void figure(MeshBuilder& b, vec3 p, float h, int l, uint32_t seed, Mat m, float ph = 0) {
    int S = l == 0 ? 20 : l == 1 ? 10 : 6; const float Z[] = {0, .02f, .22f, .48f, .60f, .70f, .785f, .82f, .845f}, X[] = {.155f, .165f, .135f, .125f, .135f, .150f, .165f, .11f, .045f}, Y[] = {.12f, .13f, .105f, .10f, .105f, .11f, .10f, .075f, .045f}, F[] = {.10f, .13f, .12f, .10f, .07f, .05f, .02f, 0, 0}; int nz = l == 2 ? 5 : 9; const int pick[] = {0, 3, 5, 6, 8}; float tw = hashf(int(seed), 5) * 6, lean = (hashf(int(seed), 9) - .5f) * .05f * h; std::vector<std::vector<vec3>> R;
    for (int q = 0; q < nz; q++) { int k = nz == 5 ? pick[q] : q; std::vector<vec3> r; for (int s = 0; s <= S; s++) { float a = -2 * PI * s / S, f = 1 + (l == 2 ? 0 : F[k] * std::sin(a * 7 + tw + Z[k] * 5 * std::sin(a + tw)) ); r.push_back({p.x + h * X[k] * f * std::cos(a) + lean * std::sin(Z[k] * 6), p.y + h * Y[k] * f * std::sin(a), p.z + h * Z[k]}); } R.push_back(r); } loft(b, R, m);
    vec3 hd{p.x, p.y - .015f * h, p.z + h * .915f}; b.sphere(hd, {h * .055f, h * .062f, h * .078f}, l == 0 ? 10 : 6, m); if (l < 2) { b.sphere({hd.x, hd.y - h * .035f, hd.z - h * .06f}, {h * .035f, h * .03f, h * .06f}, 6, m); int v = int(seed % 3); for (int s = -1; s <= 1; s += 2) { vec3 sh{p.x + s * h * .145f, p.y, p.z + h * .765f}, el{p.x + s * h * .175f, p.y - h * .05f, p.z + h * .60f}, hn{p.x + s * h * (v == 1 && s > 0 ? .13f : .045f), p.y - h * .15f, p.z + h * (v == 1 && s > 0 ? .80f : .63f)}; b.cyl(sh, el, h * .042f, h * .038f, l ? 4 : 6, m); b.cyl(el, hn, h * .038f, h * .026f, l ? 4 : 6, m); } if (v == 0) b.box({p.x - h * .05f, p.y - h * .185f, p.z + h * .60f}, {p.x + h * .05f, p.y - h * .15f, p.z + h * .73f}, m); if (v == 2) b.cyl({p.x + h * .14f, p.y - h * .14f, p.z}, {p.x + h * .10f, p.y - h * .15f, p.z + h * 1.05f}, h * .014f, h * .014f, 5, m); }
}
// ---- the city's survey model in stone -----------------------------------------------------------
struct Shell { vec3 n, c; float z0, z1, u0, u1; vec2 t; const Building::Surf* s; };
inline Shell look(const Building::Surf& s) { Shell q; q.s = &s; vec3 n{0, 0, 0}, c{0, 0, 0}; size_t k = s.p.size(); for (size_t i = 0; i < k; i++) { n += cross(s.p[i], s.p[(i + 1) % k]); c += s.p[i]; } q.n = normalize(n); q.c = c * (1.f / k); q.t = normalize(vec2{-q.n.y, q.n.x}); q.z0 = q.u0 = 1e9f; q.z1 = q.u1 = -1e9f; for (auto& p : s.p) { float u = p.x * q.t.x + p.y * q.t.y; q.u0 = std::min(q.u0, u); q.u1 = std::max(q.u1, u); q.z0 = std::min(q.z0, p.z); q.z1 = std::max(q.z1, p.z); } return q; }
inline void surf(World& w, const Building::Surf& s, Mat m, Tint t, float ch = 0, float rz = 0) { MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = t; size_t v0 = b.v.size(); b.poly(s.p, m); if (ch > 0) wk::tag(b, v0, ch, 0); if (rz > 0) wk::rain(b, v0, rz); b.tint = {}; }
}
