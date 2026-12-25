// Gothic stonework for the Cathedral of St John the Divine: faces with openings of any outline, portals lofted from station to station, mouldings run round
// arches, bar tracery, buttresses built up in stages, spires of stone scales, and carved parts from tools/blender/b_cathedral.py stamped into a larger mesh.
// Everything is drawn in the frame of a wall: +x right along it seen from outside, +y into the building, +z up. l = level of detail 0..2.
#pragma once
#include "westkit.h"
namespace gth {
using wk::NOB; using wk::Hole; typedef std::vector<vec2> Pts; typedef std::vector<vec3> Row3;
const Mat CS = M_CATHSTONE;
enum Cut { CARVED = 0, ASHLAR = 1, BLOCKS = 2, VOUSS = 3, SCALES = 4, GRANITE5 = 5, SMOOTH = 6, LEADED = 7, GRANVOUSS = 8, RUBBLE };      // see shaders/cathedral.glsl
inline Tint mul(Tint t, float k) { auto f = [&](float c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }
inline Pts rev(Pts p) { std::reverse(p.begin(), p.end()); return p; }
inline float area(const Pts& p) { float a = 0; for (size_t k = 0; k < p.size(); k++) a += cross(p[k], p[(k + 1) % p.size()]); return a / 2; }
inline Pts cat(Pts a, const Pts& b) { a.insert(a.end(), b.begin(), b.end()); return a; }
// what the shader wants to know of the stone drawn since vertex v0 (stone that knows already is left alone): how it is cut, how sooty, and the height of the ledge above it that sheds the water (0: none)
inline void st(MeshBuilder& b, size_t v0, int cut, float soot, float zt = 0) { for (size_t i = v0; i < b.v.size(); i++) { Vtx& v = b.v[i]; if (v.mat != CS || v.ex[1]) continue; v.ex[3] = uint8_t(cut); v.ex[1] = uint8_t(std::max(1.f, clampf(soot, 0, 1) * 255)); v.ex[0] = zt == 0 ? 128 : uint8_t(clampf((zt - v.p.z) / 8 * 127, 0, 127)); } }
inline bool cutRuns = false;      // cut tall faces 8 m under their ledge, so that the depth below it is not drawn out over the whole height (Riverside Church)
inline void cutAt(MeshBuilder& b, size_t i0, float z) { const size_t n = b.i.size(); auto mid = [&](uint32_t p, uint32_t q) { Vtx v = b.v[p]; const Vtx& o = b.v[q]; const float t = (z - v.p.z) / (o.p.z - v.p.z); v.p = v.p + (o.p - v.p) * t; v.u += (o.u - v.u) * t; v.v += (o.v - v.v) * t; b.v.push_back(v); return uint32_t(b.v.size() - 1); };
    for (size_t k = i0; k + 2 < n; k += 3) { uint32_t t[3] = {b.i[k], b.i[k + 1], b.i[k + 2]}; bool own = true; int up = 0; for (uint32_t a : t) { own = own && b.v[a].mat == CS && !b.v[a].ex[1]; up += b.v[a].p.z > z + .01f; } if (!own || up == 0 || up == 3) continue; const bool one = up == 1; int r = 0; while ((b.v[t[r]].p.z > z + .01f) != one) r++; const uint32_t A = t[r], B = t[(r + 1) % 3], C = t[(r + 2) % 3]; if (std::fabs(b.v[B].p.z - z) < .02f || std::fabs(b.v[C].p.z - z) < .02f || std::fabs(b.v[A].p.z - z) < .02f) continue; const uint32_t P = mid(A, B), Q = mid(A, C); b.i[k + 1] = P; b.i[k] = A; b.i[k + 2] = Q; for (uint32_t a : {P, B, C, P, C, Q}) b.i.push_back(a); } }
struct S { MeshBuilder& b; size_t v0, i0; int cut; float soot, zt; S(MeshBuilder& B, int c, float s, float z = 0) : b(B), v0(B.v.size()), i0(B.i.size()), cut(c), soot(s), zt(z) {} ~S() { if (cutRuns && zt > 0) cutAt(b, i0, zt - 8); st(b, v0, cut, soot, zt); } };      // the same for everything drawn in a scope
inline void shade(MeshBuilder& b, size_t v0, const std::function<float(vec3)>& f) { for (; v0 < b.v.size(); v0++) b.v[v0].ex[2] = uint8_t(std::max(2.f, b.v[v0].ex[2] * clampf(f(b.v[v0].p), 0, 1))); }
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
inline void face(MeshBuilder& b, const Pts& outer, const std::vector<Pts>& holes, float y, Mat m) {      // a plane face with holes, looking at -y; outlines in any direction
    Pts ring = area(outer) < 0 ? rev(outer) : outer; std::vector<Pts> H; for (auto h : holes) H.push_back(area(h) > 0 ? rev(h) : h);
    std::sort(H.begin(), H.end(), [](const Pts& a, const Pts& c) { auto mx = [](const Pts& p) { float m = -1e9f; for (vec2 q : p) m = std::max(m, q.x); return m; }; return mx(a) > mx(c); });
    auto hits = [](vec2 a, vec2 c, vec2 p, vec2 q) { auto cr = [](vec2 a, vec2 b, vec2 c) { return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x); }; if (length(a - p) < 1e-5f || length(a - q) < 1e-5f || length(c - p) < 1e-5f || length(c - q) < 1e-5f) return false; return cr(a, c, p) * cr(a, c, q) < 0 && cr(p, q, a) * cr(p, q, c) < 0; };
    for (size_t h = 0; h < H.size(); h++) { size_t bi = 0, bj = 0; float bd = 1e9f; for (size_t j = 0; j < H[h].size(); j++) for (size_t i = 0; i < ring.size(); i++) { float d = length(ring[i] - H[h][j]); if (d >= bd) continue; bool x = false; for (size_t k = 0; k < ring.size() && !x; k++) x = hits(ring[i], H[h][j], ring[k], ring[(k + 1) % ring.size()]); for (size_t g = h; g < H.size() && !x; g++) for (size_t k = 0; k < H[g].size() && !x; k++) x = hits(ring[i], H[h][j], H[g][k], H[g][(k + 1) % H[g].size()]); if (!x) { bd = d; bi = i; bj = j; } }
        Pts add; for (size_t k = 0; k <= H[h].size(); k++) add.push_back(H[h][(bj + k) % H[h].size()]); add.push_back(ring[bi]); ring.insert(ring.begin() + long(bi) + 1, add.begin(), add.end()); }
    std::vector<int> id(ring.size()), out; for (size_t k = 0; k < id.size(); k++) id[k] = int(k); earcut(ring, id, out); uint32_t v0 = uint32_t(b.v.size()); for (vec2 q : ring) b.vert({q.x, y, q.y}, {0, -1, 0}, q.x, q.y, m); for (int k : out) b.i.push_back(v0 + uint32_t(k));
}
inline Pts rect(float x0, float x1, float z0, float z1) { return {{x0, z0}, {x1, z0}, {x1, z1}, {x0, z1}}; }
inline Hole pointed(float x, float hw, float z0, float zs, float top) { float r = (top - zs) / hw; return {x, hw, z0, zs, 2, std::max(.5f, (r * r + 1) / 4)}; }      // a pointed opening from the height of its crown
inline Pts ringOf(const Hole& h, int n) { return h.outline(n); }                                          // closed by its sill
inline void reveal(MeshBuilder& b, Pts h, float y0, float y1, Mat m = CS) { if (area(h) > 0) h = rev(h); wk::run(b, h, true, {{0, y0}, {0, y1}}, m); }      // the sides of an opening, all the way round
// leaded glass as it looks from outside by day, in the plane y. hw: half the width of the light (its border follows it), x and z0: its middle and its foot; style 1 straight saddle bars, 2 an armature of circles and lozenges, 3 a net of small pieces only
inline void leaded(MeshBuilder& b, const Pts& p, float y, float x, float z0, float hw, int style) { size_t v0 = b.v.size(); face(b, p, {}, y, CS); for (; v0 < b.v.size(); v0++) { Vtx& v = b.v[v0]; v.ex[3] = LEADED; v.ex[1] = uint8_t(style); v.ex[0] = uint8_t(clampf(hw * 100, 1, 255)); v.u -= x; v.v -= z0; } }
inline void slab(MeshBuilder& b, const Pts& outer, const std::vector<Pts>& H, float y, float d, bool rim = false, bool back = false) {      // a pierced slab: front, the sides of its openings, its own rim and its back
    face(b, outer, H, y, CS); for (auto& h : H) reveal(b, h, y, y + d); if (rim) { Pts o = area(outer) < 0 ? rev(outer) : outer; for (size_t k = 0; k < o.size(); k++) { vec2 a = o[k], c = o[(k + 1) % o.size()]; b.quad({c.x, y, c.y}, {a.x, y, a.y}, {a.x, y + d, a.y}, {c.x, y + d, c.y}, CS); } }
    if (back) { MeshBuilder k; k.tint = b.tint; auto mir = [](Pts p) { for (vec2& q : p) q.x = -q.x; return p; }; std::vector<Pts> R; for (auto& h : H) R.push_back(mir(h)); face(k, mir(outer), R, 0, CS); uint32_t v0 = uint32_t(b.v.size()); for (auto& v : k.v) b.vert({-v.p.x, y + d, v.p.z}, {0, 1, 0}, v.u, v.v, CS); for (uint32_t q : k.i) b.i.push_back(q + v0); }
}
// surface between rows of points: each row runs up the left side, over and down the right one; rows go from the front inwards. uv = metres along, row
inline void loft(MeshBuilder& b, const std::vector<Row3>& R, const std::function<void(int, size_t)>& done = nullptr) {
    for (size_t r = 0; r + 1 < R.size(); r++) { auto &A = R[r], &B = R[r + 1]; size_t n = A.size(), s0 = b.v.size(); uint32_t v0 = uint32_t(s0); float L = 0;
        for (size_t k = 0; k < n; k++) { vec3 T0 = k ? normalize(A[k] - A[k - 1] + B[k] - B[k - 1]) : vec3{0, 0, 0}, T1 = k + 1 < n ? normalize(A[k + 1] - A[k] + B[k + 1] - B[k]) : vec3{0, 0, 0}; vec3 T = T0 + T1; if (k && k + 1 < n && dot(T0, T1) < .3f) T = T1; vec3 N = normalize(cross(B[k] - A[k], T)); if (k) L += length(A[k] - A[k - 1]);
            for (int e = 0; e < 2; e++) b.vert(e ? B[k] : A[k], N, L, float(e), CS); }
        for (uint32_t k = 0; k + 1 < n; k++) { uint32_t a = v0 + 2 * k; b.i.insert(b.i.end(), {a, a + 1, a + 3, a, a + 3, a + 2}); } if (done) done(int(r), s0); }
}
// ---- mouldings and tracery -------------------------------------------------------------------
inline void strip(MeshBuilder& b, const Pts& P, bool closed, float o0, float o1, float y) {      // a flat band along a line in the plane y, from o0 to o1 to its left; u runs along it (wk::run would close its ends as far as y = 0)
    const int n = int(P.size()), segs = closed ? n : n - 1; if (n < 2) return; auto nl = [&](int a, int c) { vec2 d = normalize(P[size_t(c)] - P[size_t(a)]); return vec2{-d.y, d.x}; }; auto mit = [&](int k) { vec2 a = closed || k ? nl((k + n - 1) % n, k) : nl(k, k + 1), c = closed || k + 1 < n ? nl(k, (k + 1) % n) : a, h = normalize(a + c); return h * (1 / std::max(.35f, dot(h, a))); };
    float u = 0; for (int k = 0; k < segs; k++) { int j = (k + 1) % n; vec2 a = P[size_t(k)], c = P[size_t(j)], ma = mit(k), mc = mit(j); float L = length(c - a); auto at = [&](vec2 q, vec2 m, float o) { return vec3{q.x + m.x * o, y, q.y + m.y * o}; }; size_t v0 = b.v.size(); b.quad(at(a, ma, std::min(o0, o1)), at(c, mc, std::min(o0, o1)), at(c, mc, std::max(o0, o1)), at(a, ma, std::max(o0, o1)), CS); if (b.v.size() == v0 + 4) { b.v[v0].u = b.v[v0 + 3].u = u; b.v[v0 + 1].u = b.v[v0 + 2].u = u + L; b.v[v0].v = b.v[v0 + 1].v = 0; b.v[v0 + 2].v = b.v[v0 + 3].v = std::fabs(o1 - o0); } u += L; }
}
inline void bar(MeshBuilder& b, const Pts& P, bool closed, float w, float y, float d, int l) {     // a moulded bar of stone along a line in the plane of the window: rolls and hollows down to the glass
    float h = w / 2; if (l == 0) wk::run(b, P, closed, {{h, y + d}, {h, y + d * .55f}, {h * .72f, y + d * .40f}, {h * .60f, y + d * .16f}, {h * .30f, y}, {-h * .30f, y}, {-h * .60f, y + d * .16f}, {-h * .72f, y + d * .40f}, {-h, y + d * .55f}, {-h, y + d}}, CS);
    else if (l == 1) wk::run(b, P, closed, {{h, y + d}, {h * .5f, y}, {-h * .5f, y}, {-h, y + d}}, CS); else strip(b, P, closed, -h, h, y + d * .3f);
}
inline Pts circle(float x, float z, float r, int n) { return wk::ring(x, z, r, n); }
inline Pts foil(float x, float z, float r, int n, int s, float turn = 0, float deep = .52f) {      // an opening of n lobes in a circle of radius r (counter-clockwise)
    float a = r * deep, q = r - a, th = PI / n, t = a * std::cos(th) + std::sqrt(std::max(0.f, q * q - a * a * std::sin(th) * std::sin(th))), ph = std::atan2(t * std::sin(th), t * std::cos(th) - a); Pts p; for (int k = 0; k < n; k++) { float c = turn + 2 * PI * k / n; for (int i = 0; i < s; i++) { float f = c - ph + 2 * ph * (i + .001f) / s; p.push_back({x + a * std::cos(c) + q * std::cos(f), z + a * std::sin(c) + q * std::sin(f)}); } } return p;
}
inline Pts poly(float x, float z, float r, int n, float turn = 0) { Pts p; for (int k = 0; k < n; k++) p.push_back({x + r * std::cos(turn + 2 * PI * k / n), z + r * std::sin(turn + 2 * PI * k / n)}); return p; }
inline Pts arc(vec2 a, vec2 c, float bow, int n) { vec2 d = c - a, m = (a + c) * .5f; float L = length(d); vec2 o = vec2{-d.y, d.x} * (bow / std::max(L, 1e-4f)); Pts p; for (int k = 0; k <= n; k++) { float t = float(k) / n, u = 4 * t * (1 - t); p.push_back(a + d * t + o * u); } (void)m; return p; }      // from a to c, bulging to the left by bow metres
// voussoirs: blocks of a moulding or an arch, step metres long each, counted along u since vertex v0
inline void vous(MeshBuilder& b, size_t v0, float step) { for (; v0 < b.v.size(); v0++) b.v[v0].u /= step; }
// a length of moulding round a plan (outside on the right of the direction of travel)
inline void mould(MeshBuilder& b, const Pts& plan, const std::vector<Prof>& pr, float z, bool closed = false) { b.sweep(plan, closed, pr, z, CS); }
// walls standing on a plan (x, y), outside on the right of the direction of travel
inline void ext(MeshBuilder& b, const Pts& P, float z0, float z1, bool closed = false, float in = 0) { size_t n = P.size(); Pts Q = P; if (in > 0) for (size_t k = 0; k < n; k++) { vec2 a = P[(k + n - 1) % n], c = P[k], d = P[(k + 1) % n], u = normalize(c - a), v = normalize(d - c); if (!closed && k == 0) u = v; if (!closed && k + 1 == n) v = u; vec2 nu{-u.y, u.x}, nv{-v.y, v.x}, h = normalize(nu + nv); Q[k] = c + h * (in / std::max(.3f, dot(h, nu))); }
    for (size_t k = 0; k + 1 < n + (closed ? 1 : 0); k++) { size_t j = (k + 1) % n; if (length(P[k] - P[j]) < 1e-3f) continue; b.quad({P[k].x, P[k].y, z0}, {P[j].x, P[j].y, z0}, {Q[j].x, Q[j].y, z1}, {Q[k].x, Q[k].y, z1}, CS); } }
inline void flat(MeshBuilder& b, const Pts& P, float z, Mat m = CS) { Row3 q; for (vec2 a : (area(P) < 0 ? rev(P) : P)) q.push_back({a.x, a.y, z}); b.poly(q, m); }
// ---- carved parts stamped into a mesh ---------------------------------------------------------
struct Basis { vec3 o, x, y, z; vec3 p(vec3 q) const { return o + x * q.x + y * q.y + z * q.z; } };
inline void stamp(MeshBuilder& b, const Mesh& m, const Basis& B, float soot, float ao = 1, const Tint* t = nullptr) {      // x, y, z: the model's axes with their scale
    vec3 cx = cross(B.y, B.z), cy = cross(B.z, B.x), cz = cross(B.x, B.y); bool flip = dot(B.x, cx) < 0; uint32_t v0 = uint32_t(b.v.size());
    for (auto& v : m.v) { vec3 n = unpackN(v.n); n = normalize((cx * n.x + cy * n.y + cz * n.z) * (flip ? -1.f : 1.f)); Vtx q = v; q.p = b.xf(B.p(v.p)); q.n = packN(b.xn(n)); if (t) { q.c[0] = uint8_t(q.c[0] * t->r / 255); q.c[1] = uint8_t(q.c[1] * t->g / 255); q.c[2] = uint8_t(q.c[2] * t->b / 255); } q.ex[2] = uint8_t(std::max(2.f, q.ex[2] * ao)); if (q.mat == CS) { q.ex[0] = 128; q.ex[1] = uint8_t(std::max(1.f, soot * 255)); q.ex[3] = 0; } b.v.push_back(q); }
    for (size_t k = 0; k + 2 < m.i.size(); k += 3) { uint32_t a = m.i[k] + v0, c = m.i[k + 1] + v0, d = m.i[k + 2] + v0; if (flip) std::swap(c, d); b.i.insert(b.i.end(), {a, c, d}); }
}
struct Carver {                              // finds the models of tools/blender/b_cathedral.py by name and level
    World& w; const Mesh* get(const std::string& n, int l) const { int k = w.proto(n); if (k < 0) return nullptr; auto& P = w.protos[size_t(k)]; for (int q = std::min(l, 2); q >= 0; q--) if (!P.lod[q].v.empty()) return &P.lod[q]; return nullptr; }
    bool put(MeshBuilder& b, const std::string& n, int l, const Basis& B, float soot, float ao = 1) const { const Mesh* m = get(n, l); if (m) stamp(b, *m, B, soot, ao); return m != nullptr; }
    // a carved strip repeated along a line in the plane y; the model is one step long (x -.5 .. .5), stands on z = 0 and looks along -y. out: height of the strip, side +1: its top to the left of the travel
    void along(MeshBuilder& b, const std::string& n, int l, const Pts& P, float y, float step, float high, float deep, float soot, float ao = 1, float side = 1, vec3 tip = {0, 0, 0}) const {
        const Mesh* m = get(n, l); if (!m) return; float L = 0; for (size_t k = 0; k + 1 < P.size(); k++) L += length(P[k + 1] - P[k]); int N = std::max(1, int(L / step + .5f)); float s = L / N, acc = 0; size_t j = 0;
        for (int k = 0; k < N; k++) { float t = (k + .5f) * s; while (j + 2 < P.size() && acc + length(P[j + 1] - P[j]) < t) { acc += length(P[j + 1] - P[j]); j++; } float e = length(P[j + 1] - P[j]); vec2 d = (P[j + 1] - P[j]) * (1 / std::max(e, 1e-5f)), c = P[j] + d * (t - acc), u = vec2{-d.y, d.x} * side; if (side < 0) d = d * -1.f; stamp(b, *m, {{c.x + tip.x, y + tip.y, c.y + tip.z}, {d.x * s, 0, d.y * s}, {0, deep, 0}, {u.x * high, 0, u.y * high}}, soot, ao); } }
};
inline void knob(MeshBuilder& b, vec3 c, float r, int l) { if (l == 0) { b.sphere(c, {r, r, r * .85f}, 6, CS); return; } vec3 p[6] = {{c.x + r, c.y, c.z}, {c.x, c.y + r, c.z}, {c.x - r, c.y, c.z}, {c.x, c.y - r, c.z}, {c.x, c.y, c.z + r}, {c.x, c.y, c.z - r}}; for (int k = 0; k < 4; k++) { b.tri(p[k], p[(k + 1) % 4], p[4], CS); if (l < 2) b.tri(p[(k + 1) % 4], p[k], p[5], CS); } }
// a leaf curling out from an edge at p: out = away from the edge, up = along it, both unit
inline void crocket(const Carver& C, MeshBuilder& b, vec3 p, vec3 out, vec3 up, float s, int l, float soot) { vec3 side = cross(out, up); if (l > 1 || !C.put(b, "cath_crocket", l + 1, {p, side * s, out * -s, up * s}, soot)) knob(b, p + out * (s * .5f), s * .42f, 2); }
inline void finial(const Carver& C, MeshBuilder& b, vec3 p, float s, int l, float soot) { if (l > 1 || !C.put(b, "cath_finial", l, {p, {s, 0, 0}, {0, s, 0}, {0, 0, s}}, soot)) { b.cyl(p, p + vec3{0, 0, s * .8f}, s * .1f, s * .08f, 4, CS, false); knob(b, p + vec3{0, 0, s * .7f}, s * .3f, 2); } }
// an n-sided spire: stone scales and crockets up its edges
inline void spire(const Carver& C, MeshBuilder& b, vec3 o, float z1, float r, int n, int rows, float s, int l, float soot, float scale = .24f) {
    Row3 A, B; float fin = s * 2.2f, h = z1 - fin - o.z, a0 = n == 4 ? PI / 4 : PI / n; for (int k = 0; k <= n; k++) { float a = 2 * PI * k / n + a0; A.push_back({o.x + r * std::cos(a), o.y + r * std::sin(a), o.z}); B.push_back({o.x + r * .09f * std::cos(a), o.y + r * .09f * std::sin(a), z1 - fin}); } size_t v0 = b.v.size();
    for (int k = 0; k < n; k++) { size_t q = b.v.size(); b.quad(A[size_t(k)], A[size_t(k) + 1], B[size_t(k) + 1], B[size_t(k)], CS); const float sc = scale > 0 ? scale : 1.f; float w = length(A[size_t(k) + 1] - A[size_t(k)]) / sc; b.v[q].u = -w / 2; b.v[q + 1].u = w / 2; b.v[q + 2].u = w * .045f; b.v[q + 3].u = -w * .045f; b.v[q].v = b.v[q + 1].v = 0; b.v[q + 2].v = b.v[q + 3].v = h / sc; } st(b, v0, scale > 0 ? SCALES : CARVED, soot);
    size_t v1 = b.v.size(); if (l == 2) rows = std::max(3, rows / 2); for (int k = 0; k < n; k++) { if (l == 2 && n > 4 && (k & 1)) continue; vec3 e = normalize(B[size_t(k)] - A[size_t(k)]), o2 = normalize(vec3{A[size_t(k)].x - o.x, A[size_t(k)].y - o.y, 0}); for (int q = 0; q < rows; q++) { float t = (q + .5f) / (rows + .3f); crocket(C, b, A[size_t(k)] + (B[size_t(k)] - A[size_t(k)]) * t, o2, e, s * mixf(1.05f, .62f, t), l + 1, soot); } } st(b, v1, CARVED, soot); size_t v2 = b.v.size(); finial(C, b, {o.x, o.y, z1 - fin * 1.05f}, fin * 1.05f, std::min(2, l + 1), soot); st(b, v2, CARVED, soot);
}
// steep little gable over a cusped arch, its face at y, d thick, from z to top
inline void gablet(const Carver& C, MeshBuilder& b, float x, float w, float z, float zs, float top, float y, float d, int l, float soot, bool arch = true) {
    float h = w / 2; size_t v0 = b.v.size(); Pts tri{{x - h, z}, {x + h, z}, {x + h, zs}, {x, top}, {x - h, zs}}; if (arch) { Hole a = pointed(x, h * .68f, z - .01f, zs - (top - zs) * .10f, zs + (top - zs) * .34f); Pts q{{x - h, z}, {x - a.hw, z}}; for (vec2 p : a.head(l ? 6 : 12)) q.push_back(p); q.push_back({x + a.hw, z}); q.push_back({x + h, z}); q.push_back({x + h, zs}); q.push_back({x, top}); q.push_back({x - h, zs}); face(b, q, {}, y, CS); wk::run(b, a.outline(l ? 6 : 12), false, {{.10f * h, y}, {.10f * h, y - .06f * w}, {0, y - .05f * w}, {0, y + d * .8f}}, CS);
        if (l == 0) for (int s = -1; s <= 1; s += 2) { vec2 t{x, zs + (top - zs) * .16f}; bar(b, arc({x + s * a.hw, a.zs + a.rise() * .25f}, {x + s * a.hw * .30f, a.zs + a.rise() * .42f}, s * a.hw * .30f, 5), false, w * .06f, y + .03f, .08f, 1); (void)t; } } else face(b, tri, {}, y, CS); st(b, v0, CARVED, soot * .8f);
    size_t v1 = b.v.size(); float e = w * .085f; for (int s = -1; s <= 1; s += 2) { vec3 p{x + s * (h + e), y - e, zs - e}, q{x, y - e, top + e * 1.8f}, dn{0, 0, -e * 2.2f}, bk{0, d + e, 0}; if (s < 0) { b.quad(p + dn, q + dn, q, p, CS); b.quad(p, q, q + bk, p + bk, CS); } else { b.quad(q + dn, p + dn, p, q, CS); b.quad(q, p, p + bk, q + bk, CS); } vec3 up = normalize(q - p), out = normalize(vec3{s * up.z, 0, std::fabs(up.x)}); int n = l == 2 ? 2 : std::max(3, int((top - zs) / (w * .20f))); for (int k = 0; k < n; k++) { vec3 c = p + (q - p) * ((k + .6f) / (n + .3f)); c.y += d * .25f; crocket(C, b, c, out, up, w * .19f, l, soot); } }
    finial(C, b, {x, y + d * .2f, top}, w * .42f, l, soot); st(b, v1, CARVED, soot);
}
}
