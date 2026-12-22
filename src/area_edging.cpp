// Edges between ground surfaces, all made the same way: flush strips of pale granite with true joints, granite kerbs with a rounded
// edge, the brick border (stretcher, soldier, stretcher) that Columbia lays along every one of them, bands of brick across the walks,
// covers, grates and slot drains, and turf that creeps over its stone where there is no kerb.
// The lines come from features.json ("edging", written by tools/campus_layout.py) and from the low walls of the plan ("walls" up to 12 cm high are kerbs).
// Nothing is laid on top of anything: edgingGround() cuts every footprint out of the ground first and keeps the pieces as the surface "edging", for heights only.
#include "campus.h"
#include <unordered_map>
namespace {
using Poly = std::vector<vec2>;
struct Rect { vec2 o, d; float L, w; vec2 s() const { return {-d.y, d.x}; } vec2 at(float u, float v) const { return o + d * u + s() * v; } };      // o: start, running along d, w metres to the left
const float BW = .0625f, BL = .2125f, BORDER = 2 * BW + BL;                    // module of the paving brick, on edge
const float SHEET = .70710678f;
float cross2(vec2 a, vec2 b) { return a.x * b.y - a.y * b.x; }
float area(const Poly& p) { float a = 0; for (size_t i = 0; i < p.size(); i++) a += cross2(p[i], p[(i + 1) % p.size()]); return a * .5f; }
// what is left of a convex polygon outside a rectangle grown by g; in: what lies inside
std::vector<Poly> minus(const Poly& p, const Rect& r, float g, Poly* in = nullptr) {
    const vec2 s = r.s(), n[4] = {r.d * -1.f, r.d, s * -1.f, s}; const float c[4] = {-dot(r.o, r.d) + g, dot(r.o, r.d) + r.L + g, -dot(r.o, s) + g, dot(r.o, s) + r.w + g};
    for (int k = 0; k < 4; k++) { bool all = true; for (auto& q : p) all = all && dot(q, n[k]) >= c[k] - 1e-5f; if (all) { if (in) in->clear(); return {p}; } }
    std::vector<Poly> out; Poly t = p;
    for (int k = 0; k < 4 && t.size() > 2; k++) { Poly a, b; for (size_t i = 0; i < t.size(); i++) { vec2 u = t[i], v = t[(i + 1) % t.size()]; float e = dot(u, n[k]) - c[k], f = dot(v, n[k]) - c[k]; (e >= 0 ? a : b).push_back(u); if ((e >= 0) != (f >= 0)) { vec2 m = u + (v - u) * (e / (e - f)); a.push_back(m); b.push_back(m); } } if (a.size() > 2 && area(a) > 1e-7f) out.push_back(a); t = b; }
    if (in) *in = t.size() > 2 ? t : Poly{}; return out;
}
struct Laid { Rect r; bool stone; };
struct Work {
    World& w; MeshBuilder& b; Rng g{1290}; std::vector<Laid> laid; std::unordered_map<int, std::vector<int>> cell; size_t bricks = 0, stones = 0, kerbs = 0; float mStrip = 0, mBorder = 0, mKerb = 0, mTurf = 0;
    std::vector<std::string> names; struct CT { SurfTri t; int c; }; std::vector<CT> tri; std::unordered_map<int, std::vector<int>> tcell;
    static int key(float x, float y, float s) { return int(std::floor(x / s)) * 4096 + int(std::floor(y / s)); }
    explicit Work(World& w) : w(w), b(w.st) {
        for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk" || kv.first == "median" || kv.first.compare(0, 3, "rp_") == 0) continue; int c = int(names.size()); names.push_back(kv.first); for (auto& t : kv.second) { if (t.a.x < -330 || t.a.x > 240 || t.a.y < -340 || t.a.y > 420) continue; int id = int(tri.size()); tri.push_back({t, c}); float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); for (int i = int(std::floor(x0 / 3)); i <= int(std::floor(x1 / 3)); i++) for (int j = int(std::floor(y0 / 3)); j <= int(std::floor(y1 / 3)); j++) tcell[i * 4096 + j].push_back(id); } }
    }
    const std::string& cls(vec2 p, float* z = nullptr) const {      // the surface on top at a point
        static const std::string none; auto it = tcell.find(key(p.x, p.y, 3)); if (it == tcell.end()) return none; int best = -1; float bz = -1e9f;
        for (int id : it->second) { auto& t = tri[size_t(id)].t; vec2 a{t.a.x, t.a.y}, q{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float A = cross2(q - a, c - a); if (std::fabs(A) < 1e-9f) continue; float u = cross2(q - p, c - p) / A, v = cross2(c - p, a - p) / A, s = 1 - u - v; if (u < -1e-4f || v < -1e-4f || s < -1e-4f) continue; float h = u * t.a.z + v * t.b.z + s * t.c.z; if (h > bz) { bz = h; best = id; } }
        if (best < 0) return none; if (z) *z = bz; return names[size_t(tri[size_t(best)].c)];
    }
    float gz(vec2 p) const { return w.groundZ(p.x, p.y); }
    void remember(const Rect& r, bool stone) { int id = int(laid.size()); laid.push_back({r, stone}); std::vector<int> k; for (float u = 0; u <= r.L + 1.5f; u += 1.5f) for (float v = 0; v <= r.w + 1.5f; v += 1.5f) { vec2 q = r.at(std::min(u, r.L), std::min(v, r.w)); for (float dx : {-.5f, .5f}) for (float dy : {-.5f, .5f}) k.push_back(key(q.x + dx, q.y + dy, 3)); } std::sort(k.begin(), k.end()); k.erase(std::unique(k.begin(), k.end()), k.end()); for (int i : k) cell[i].push_back(id); }
    std::vector<Poly> clear(const Poly& p, float g) const {      // a new paver, cut along everything that already lies there
        std::vector<Poly> v{p}; std::vector<int> ids; for (auto& q : p) { auto it = cell.find(key(q.x, q.y, 3)); if (it != cell.end()) ids.insert(ids.end(), it->second.begin(), it->second.end()); } std::sort(ids.begin(), ids.end()); ids.erase(std::unique(ids.begin(), ids.end()), ids.end());
        for (int id : ids) { std::vector<Poly> o; for (auto& q : v) for (auto& r : minus(q, laid[size_t(id)].r, g)) o.push_back(r); v.swap(o); } return v;
    }
    // a slab of granite set flush: plane through the ground below it, arrises 4 mm, sides down to the bed of the joint
    void slab(const Poly& p, vec2 d, Tint t, float lift, vec2 off) {
        if (p.size() < 3 || area(p) < 1.5e-3f) return; vec2 c{0, 0}; for (auto& q : p) c = c + q * (1.f / p.size()); std::vector<float> z(p.size()); float zc = gz(c); for (size_t i = 0; i < p.size(); i++) { vec2 e = c - p[i]; float l = length(e); z[i] = gz(p[i] + e * (.012f / std::max(l, .012f))); if (std::fabs(z[i] - zc) > .10f + .1f * l) z[i] = zc; }
        const float ch = .004f; Poly in(p.size()); size_t n = p.size(); bool ok = true; for (size_t i = 0; i < n; i++) { vec2 a = p[(i + n - 1) % n], q = p[i], e = p[(i + 1) % n], u = normalize(q - a), v = normalize(e - q), m = vec2{-u.y, u.x} + vec2{-v.y, v.x}; float k = dot(m, m); if (k < .5f || length(q - a) < .012f || length(e - q) < .012f) ok = false; in[i] = q + m * (2 * ch / std::max(k, .5f)); }
        if (!ok) in = p; b.tint = t; auto V = [&](vec2 q, float h, vec3 nn) { uint32_t i = b.vert({q.x, q.y, h}, nn, dot(q, d) + off.x, cross2(d, q) + off.y, M_KERB); return i; }; const float up = lift; std::vector<uint32_t> top(n);
        vec3 N{0, 0, 1}; if (n >= 3) { vec3 A{p[0].x, p[0].y, z[0]}, B{p[1].x, p[1].y, z[1]}, C{p[n - 1].x, p[n - 1].y, z[n - 1]}; vec3 q = cross(B - A, C - A); if (length(q) > 1e-6f) N = normalize(q.z < 0 ? -q : q); }
        for (size_t i = 0; i < n; i++) top[i] = V(in[i], z[i] + up, N); for (size_t i = 1; i + 1 < n; i++) b.i.insert(b.i.end(), {top[0], top[i], top[i + 1]});
        for (size_t i = 0; i < n; i++) { size_t j = (i + 1) % n; vec2 e = normalize(p[j] - p[i]); vec3 o{e.y, -e.x, 0}, m = normalize(o + vec3{0, 0, 1}); uint32_t a, q; if (ok) { a = V(p[i], z[i] + up - ch * .7f, m); q = V(p[j], z[j] + up - ch * .7f, m); uint32_t a1 = V(in[i], z[i] + up, m), q1 = V(in[j], z[j] + up, m); b.i.insert(b.i.end(), {a, q, q1, a, q1, a1}); } float h = ok ? ch * .7f : 0; a = V(p[i], z[i] - .012f, o); q = V(p[j], z[j] - .012f, o); uint32_t a1 = V(p[i], z[i] + up - h, o), q1 = V(p[j], z[j] + up - h, o); b.i.insert(b.i.end(), {a, q, q1, a, q1, a1}); }
        stones++;
    }
    Tint shade(Tint t, float amp = .055f) { float k = 1 + amp * g.gauss() * .6f, m = g.f() < .22f ? 1.f : 0.f; auto q = [](float v) { return uint8_t(clampf(v, 0, 255)); }; return {q(t.r * k * (1 + .02f * m)), q(t.g * k), q(t.b * k * (1 - .045f * m))}; }
    void strip(const Rect& r, float len, Tint t, int rows) {
        const float j = .0028f; for (int q = 0; q < rows; q++) { const float v0 = r.w * q / rows, v1 = r.w * (q + 1) / rows; int n = std::max(1, int(r.L / len + .5f)); std::vector<float> c(size_t(n) + 1); for (int i = 0; i <= n; i++) c[size_t(i)] = r.L * i / n + (i && i < n ? (rows > 1 ? 0 : g.range(-.13f, .13f) * r.L / n) : 0);
            for (int i = 0; i < n; i++) { Poly p{r.at(c[size_t(i)] + j, v0 + j), r.at(c[size_t(i) + 1] - j, v0 + j), r.at(c[size_t(i) + 1] - j, v1 - j), r.at(c[size_t(i)] + j, v1 - j)}; Tint q2 = shade(t); float lift = .0012f + .0009f * g.gauss(); vec2 off{g.f() * 7, g.f() * 7}; for (auto& s : clear(p, j)) slab(s, r.d, q2, clampf(lift, 0, .003f), off); } }
        remember(r, true); mStrip += r.L;
    }
    // one brick of the border: its face is one whole brick of the herringbone sheet, half a joint round it
    void brick(const Rect& r, bool along) {      // along: the brick's length runs along r.d
        Poly p{r.at(0, 0), r.at(r.L, 0), r.at(r.L, r.w), r.at(0, r.w)}; const int i = g.i(17), j = g.i(5); const bool f = g.f() < .5f, h = g.f() < .5f; b.tint = {};
        auto uv = [&](vec2 q) { float u = dot(q - r.o, r.d) / r.L, v = dot(q - r.o, r.s()) / r.w, s = along ? u : v, t = along ? v : 1 - u; if (f) s = 1 - s; if (h) t = 1 - t; float A = i * BW + j * BL + clampf(s, .001f, .999f) * BL, B = -i * BW + j * BL + clampf(t, .004f, .996f) * BW; return vec2{(A - B) * SHEET, (A + B) * SHEET}; };
        for (auto& c : clear(p, .0015f)) { if (area(c) < 1.2e-4f) continue; std::vector<uint32_t> id; vec2 m{0, 0}; for (auto& q : c) m = m + q * (1.f / c.size()); float zm = gz(m); for (auto& q : c) { float z = gz(q + (m - q) * .12f); if (std::fabs(z - zm) > .03f) z = zm; vec2 t = uv(q); uint32_t k = b.vert({q.x, q.y, z}, {0, 0, 1}, t.x, t.y, M_HERRINGBONE); b.v[k].ex[1] = 1; id.push_back(k); } for (size_t k = 1; k + 1 < id.size(); k++) b.i.insert(b.i.end(), {id[0], id[k], id[k + 1]}); }
        bricks++;
    }
    void courses(vec2 a, vec2 e, const char* c, int side) {      // courses laid outward from the line a-e, on its left (1) or right (-1): s stretchers, S soldiers
        float L = length(e - a); if (L < .12f) return; vec2 d = (e - a) * (1 / L); if (side < 0) { a = e; d = d * -1.f; } float v = 0; for (const char* q = c; *q; q++) { bool so = *q == 'S'; float m = so ? BW : BL, h = so ? BL : BW; int n = std::max(1, int(L / m + .5f)); float s = so ? 0 : g.f() * .8f; m = L / n; for (int i = so ? 0 : -1; i < n; i++) { float u0 = std::max(0.f, (i + s) * m), u1 = std::min(L, (i + 1 + s) * m); if (u1 - u0 < .02f) continue; Rect r{a + d * u0 + vec2{-d.y, d.x} * v, d, u1 - u0, h}; brick(r, !so); } v += h; }
        remember({a, d, L, v}, false); mBorder += L;
    }
    bool isBrick(vec2 p) const { return cls(p) == "brick"; }
    void border(vec2 a, vec2 e, int side, const char* c = "sSs") {      // along a line, wherever herringbone lies beside it
        float L = length(e - a); if (L < .2f) return; vec2 d = (e - a) * (1 / L), s = vec2{-d.y, d.x} * float(side); int n = std::max(2, int(L / .15f)); float from = -1; auto ok = [&](float u) { return isBrick(a + d * u + s * .04f) && isBrick(a + d * u + s * .30f); };
        for (int i = 0; i <= n + 1; i++) { float u = std::min(L, L * (i + .5f) / (n + 1)); bool in = i <= n && ok(u); if (in && from < 0) from = i ? u - L * .5f / (n + 1) : 0; if (!in && from >= 0) { float to = i > n ? L : u - L * .5f / (n + 1); if (to - from > .3f) courses(a + d * from, a + d * to, c, side); from = -1; } }
    }
    // a band of pavers laid flat, 100 x 200 mm: a course along either edge with an open joint beside the concrete, running bond across between them
    void bond(const Rect& b0) {
        int n = std::max(2, int(b0.L / .25f)); float from = -1; auto ok = [&](float u) { for (float v : {.06f, .5f, .94f}) if (!isBrick(b0.at(u, b0.w * v))) return false; return true; }; auto run = [&](float a, float e) {
            Rect r{b0.at(a, 0), b0.d, e - a, b0.w}; const float gap = .008f, wi = r.w - .2f - 2 * gap; int nl = std::max(1, int(r.L / .2f + .5f)), nc = std::max(1, int(r.L / .1f + .5f)), nb = std::max(1, int(wi / .2f + .5f)); float ml = r.L / nl, mc = r.L / nc, mb = wi / nb;
            for (float v : {gap, r.w - gap - .1f}) for (int i = 0; i < nl; i++) brick({r.at(i * ml, v), r.d, ml, .1f}, true);
            for (int i = 0; i < nc; i++) for (int j = 0; j < nb + (i & 1); j++) { float v0 = std::max(0.f, (j - .5f * (i & 1)) * mb), v1 = std::min(wi, (j + 1 - .5f * (i & 1)) * mb); brick({r.at(i * mc, .1f + gap + v0), r.d, mc, v1 - v0}, false); }
            remember(r, false); mBorder += r.L; };
        for (int i = 0; i <= n; i++) { float u = b0.L * (i + .5f) / n; bool in = i < n && ok(u); if (in && from < 0) from = b0.L * i / n; if (!in && from >= 0) { run(from, b0.L * std::min(i, n) / n); from = -1; } }
    }
    void bar(vec2 a, vec2 e, float w, float up, Mat m) {      // a flat of iron from a to e, its top level with the ground
        vec2 d = normalize(e - a), s{-d.y * w / 2, d.x * w / 2}; float za = gz(a) + up, ze = gz(e) + up; const float dn = .013f; auto quad = [&](vec3 p, vec3 q, vec3 r, vec3 t, vec3 n) { uint32_t k = b.vert(p, n, dot(vec2{p.x, p.y}, d), 0, m); b.vert(q, n, dot(vec2{q.x, q.y}, d), 0, m); b.vert(r, n, dot(vec2{r.x, r.y}, d), w, m); b.vert(t, n, dot(vec2{t.x, t.y}, d), w, m); b.i.insert(b.i.end(), {k, k + 1, k + 2, k, k + 2, k + 3}); }; vec3 A{a.x - s.x, a.y - s.y, za}, B{e.x - s.x, e.y - s.y, ze}, C{e.x + s.x, e.y + s.y, ze}, D{a.x + s.x, a.y + s.y, za}, dz{0, 0, dn}, n = normalize(vec3{s.x, s.y, 0});
        quad(A, B, C, D, {0, 0, 1}); quad(A - dz, B - dz, B, A, -n); quad(C - dz, D - dz, D, C, n);
    }
    void iron(const Rect& r, const std::string& k) {      // cast grates with slots across, slot drains with a row of short bars, covers: a plate in a steel frame. A course of stretchers runs round them
        const float f = k == "drain" ? .010f : .022f; b.tint = k == "grate" ? Tint{70, 70, 72} : Tint{120, 124, 122}; const Mat m = M_CONCRETE; const float u = f / 2; bar(r.at(0, u), r.at(r.L, u), f, .001f, m); bar(r.at(r.L, r.w - u), r.at(0, r.w - u), f, .001f, m); bar(r.at(u, r.w - f), r.at(u, f), f, .001f, m); bar(r.at(r.L - u, f), r.at(r.L - u, r.w - f), f, .001f, m);
        if (k == "cover") { const float g0 = f + .004f; Poly p{r.at(g0, g0), r.at(r.L - g0, g0), r.at(r.L - g0, r.w - g0), r.at(g0, r.w - g0)}; size_t v0 = b.v.size(); slab(p, r.d, Tint{186, 194, 194}, .001f, {g.f() * 5, g.f() * 5}); for (; v0 < b.v.size(); v0++) b.v[v0].mat = M_CONCRETE; }
        else { const float pitch = k == "drain" ? .024f : .036f, wd = k == "drain" ? .009f : .020f; int n = int((r.L - 2 * f) / pitch); for (int i = 1; i <= n; i++) { float x = f + (r.L - 2 * f) * i / (n + 1); bar(r.at(x, f), r.at(x, r.w - f), wd, -.0005f, m); } if (r.w > .2f) bar(r.at(f, r.w / 2), r.at(r.L - f, r.w / 2), .02f, 0, m); }
        remember(r, true); b.tint = {};
    }
    // ---- kerbs ----
    struct Node { vec2 p, in, c, V, m; float R; int turn; float s; };      // outer face, inward normal; on a rounded corner centre, radius and the point where the inner faces meet
    static vec2 off(const Node& n, float o) { if (!n.turn) return n.p + n.in * o; if (n.turn < 0) return n.c + n.in * (n.R + o); return n.R - o > .006f ? n.c - n.in * (n.R - o) : n.V + n.m * o; }
    void kerb(std::vector<vec2> P, bool closed, float W, float h, float h1, float R, Tint t, bool borders, float taper = 0) {      // taper: both ends come down to the ground over this length      // h, h1: height at the first and the last point      // P: outer face, the bed on its left
        if (closed && length(P.front() - P.back()) < .01f) P.pop_back(); size_t n = P.size(); if (n < 2) return; std::vector<Node> N; float s = 0; auto push = [&](Node q) { if (!N.empty()) s += length(q.p - N.back().p); q.s = s; N.push_back(q); }; std::vector<std::pair<float, float>> corner; std::vector<std::pair<vec2, vec2>> sides;
        vec2 last{}; for (size_t k = 0; k < n + (closed ? 1 : 0); k++) {
            size_t i = k % n; bool end = !closed && (i == 0 || i == n - 1); vec2 q = P[i], a = P[(i + n - 1) % n], e = P[(i + 1) % n]; if (end) { vec2 d = i ? normalize(q - a) : normalize(e - q); if (i) sides.push_back({last, q}); push({q, {-d.y, d.x}, {}, {}, {}, 0, 0, 0}); last = q; continue; }
            vec2 u = normalize(q - a), v = normalize(e - q); float cr = cross2(u, v), dt = dot(u, v), th = std::atan2(cr, dt); if (std::fabs(th) < .33f) { vec2 in = normalize(vec2{-u.y - v.y, u.x + v.x}); if (k) sides.push_back({last, q}); push({q, in, {}, {}, {}, 0, 0, 0}); last = q; continue; }
            float tn = std::tan(std::fabs(th) / 2), r = std::min(R, .45f * std::min(length(q - a), length(e - q)) / tn), tl = r * tn; vec2 T0 = q - u * tl, T1 = q + v * tl, iu{-u.y, u.x}, iv{-v.y, v.x}; int turn = th > 0 ? 1 : -1; vec2 c = turn > 0 ? T0 + iu * r : T0 - iu * r; vec2 m = (iu + iv) * (1 / (1 + dot(iu, iv)));
            if (k) sides.push_back({last, T0}); else if (closed) sides.push_back({T0, T0}); float s0 = N.empty() ? 0 : s + length(T0 - N.back().p); int sg = std::max(3, int(std::fabs(th) / .26f)); if (k < n) for (int j = 0; j <= sg; j++) { float f = th * j / sg, cs = std::cos(f), sn = std::sin(f); vec2 in{iu.x * cs - iu.y * sn, iu.x * sn + iu.y * cs}; vec2 p = turn > 0 ? c - in * r : c + in * r; push({p, in, c, q, m, r, turn, 0}); } else { push({T0, iu, c, q, m, r, turn, 0}); } if (k < n) corner.push_back({s0, s}); last = T1;
        }
        const float S = s; std::vector<float> J; if (!closed) { J.push_back(0); J.push_back(S); } const float ext = .46f;      // the stone at a corner reaches half a metre round it; straight ones about 1.15 m
        { std::vector<std::pair<float, float>> run; float at = closed && !corner.empty() ? corner[0].second : 0; size_t c0 = closed ? 1 : 0; for (size_t i = c0; i <= corner.size(); i++) { float to = i < corner.size() ? corner[i].first : closed && !corner.empty() ? S : S; run.push_back({at, to}); if (i < corner.size()) at = corner[i].second; } if (closed && corner.empty()) run = {{0, S}};
          for (auto& r : run) { float a = r.first, e = r.second, L = e - a; bool ca = closed || a > .01f, ce = closed || e < S - .01f; if (L < .5f) { if (L > .25f && ca && ce) J.push_back((a + e) / 2); continue; } if (L < 1.3f) { J.push_back((a + e) / 2 + g.range(-.1f, .1f)); continue; } float A = ca ? a + ext + g.range(-.1f, .12f) : a, E = ce ? e - ext + g.range(-.12f, .1f) : e; if (ca) J.push_back(A); if (ce) J.push_back(E); int m = std::max(1, int((E - A) / 1.15f + .5f)); for (int i = 1; i < m; i++) J.push_back(A + (E - A) * i / m + g.range(-.06f, .06f)); } }
        std::sort(J.begin(), J.end()); auto node = [&](float q) { size_t i = 1; while (i + 1 < N.size() && N[i].s < q) i++; const Node &A = N[i - 1], &B = N[i]; float f = clampf((q - A.s) / std::max(1e-5f, B.s - A.s), 0, 1); if (f < 1e-3f) return A; if (f > .999f) return B; Node r = f < .5f ? A : B; if (A.turn && B.turn && A.turn == B.turn && length(A.V - B.V) < .01f) { r = A; r.in = normalize(A.in * (1 - f) + B.in * f); r.p = r.turn > 0 ? r.c - r.in * r.R : r.c + r.in * r.R; } else { r.p = A.p + (B.p - A.p) * f; r.in = {-(B.p - A.p).y, (B.p - A.p).x}; r.in = normalize(r.in); r.turn = 0; } r.s = q; return r; };
        const float re = .020f; struct PP { float o, z; vec2 n; }; const float q1 = re * .29289f, q2 = re * .70711f;      // profile: offset inward, height, normal (inward, up)
        const PP F[] = {{0, -.16f, {-1, 0}}, {0, h - re, {-1, 0}}, {q1, h - re + q2, {-.7071f, .7071f}}, {re, h, {0, 1}}, {W - .006f, h, {0, 1}}, {W, h - .006f, {.7071f, .7071f}}, {W, -.10f, {1, 0}}}; const int NP = 7; auto zs = [&](const Node& q) { return gz(q.p - q.in * .05f); }; auto grow = [&](const Node& q) { return (h1 - h) * clampf(q.s / std::max(S, .01f), 0, 1) - (taper > 0 ? (h - .04f) * (1 - std::min(1.f, std::min(q.s, S - q.s) / taper)) : 0); };
        auto piece = [&](float a, float e, float shrink, Mat m, Tint tt, vec2 of, bool caps) {
            std::vector<Node> st{node(a)}; for (auto& q : N) if (q.s > a + .003f && q.s < e - .003f) st.push_back(q); st.push_back(node(e)); if (taper > 0) for (float q : {taper, S - taper}) if (q > a + .01f && q < e - .01f) { size_t i = 1; while (i < st.size() && st[i].s < q) i++; st.insert(st.begin() + long(i), node(q)); } { std::vector<Node> t2; for (size_t i = 0; i < st.size(); i++) { t2.push_back(st[i]); if (i + 1 < st.size() && st[i + 1].s - st[i].s > .9f) t2.push_back(node((st[i].s + st[i + 1].s) / 2)); } st = t2; } std::vector<float> z; for (auto& q : st) z.push_back(zs(q)); b.tint = tt;
            auto pt = [&](size_t i, int k) { float o = F[k].o, zz = F[k].z; if (k > 0 && k < 6) zz += grow(st[i]); if (shrink > 0) { o = clampf(o, shrink, W - shrink); if (k > 0 && k < 6) zz -= shrink; } vec2 q = off(st[i], o); return vec3{q.x, q.y, z[i] + zz}; };
            auto V = [&](size_t i, int k, vec2 nn, float cu) { const Node& q = st[i]; vec3 N3 = normalize(vec3{q.in.x * nn.x, q.in.y * nn.x, nn.y}); uint32_t id = b.vert(pt(i, k), N3, q.s + of.x, cu + of.y, m); b.v[id].ex[1] = 255; return id; };
            float cu = 0; for (int k = 0; k + 1 < NP; k++) { float dl = std::hypot(F[k + 1].o - F[k].o, F[k + 1].z - F[k].z); vec2 n0 = F[k].n, n1 = F[k + 1].n; if (k == 0) n1 = n0; if (k == 3) n0 = n1 = {0, 1}; if (k == 5) n0 = n1 = {1, 0}; if (k == 4) n0 = n1; uint32_t p0 = 0, p1 = 0; for (size_t i = 0; i < st.size(); i++) { uint32_t c0 = V(i, k, n0, cu), c1 = V(i, k + 1, n1, cu + dl); if (i) b.i.insert(b.i.end(), {p0, c0, c1, p0, c1, p1}); p0 = c0; p1 = c1; } cu += dl; }
            if (caps) for (int e2 = 0; e2 < 2; e2++) { size_t i = e2 ? st.size() - 1 : 0; vec2 d{st[i].in.y, -st[i].in.x}; vec3 nn{e2 ? d.x : -d.x, e2 ? d.y : -d.y, 0}; uint32_t id[7]; for (int k = 0; k < NP; k++) { vec3 q = pt(i, k); id[k] = b.vert(q, nn, F[k].o + of.x, F[k].z + of.y, m); b.v[id[k]].ex[1] = 255; } for (int k = 1; k + 1 < NP; k++) { if (e2) b.i.insert(b.i.end(), {id[0], id[k], id[k + 1]}); else b.i.insert(b.i.end(), {id[0], id[k + 1], id[k]}); } } };
        auto stone = [&](float a, float e) { piece(a + .0028f, e - .0028f, 0, M_KERB, shade(t, .05f), {g.f() * 7, g.f() * 7}, true); kerbs++; };
        if (J.empty()) J.push_back(S / 2); for (size_t i = 0; i + 1 < J.size(); i++) if (J[i + 1] - J[i] > .03f) stone(J[i], J[i + 1]);
        if (closed) {      // the stone across the start of the ring: its corner begins at s = 0
            float a = J.back(), e = J.front(); std::vector<Node> keep = N; for (auto& q : keep) if (q.s < e - .003f && q.s > .0005f) { q.s += S; N.push_back(q); } Node E = node(e); E.s = S + e; N.push_back(E); stone(a, S + e); N = keep; }
        Tint mo{150, 144, 134}; for (float j : J) if (j > .01f && j < S - .01f) piece(j - .0045f, j + .0045f, .004f, M_CONCRETE, mo, {j, 0}, false);
        for (auto& q : sides) { float L = length(q.second - q.first); if (L < .05f) continue; vec2 d = (q.second - q.first) * (1 / L); remember({q.first, d, L, W}, true); }
        // round the corners the ground outside the arc belongs to the paving, not to the bed; and the border runs on past them
        for (size_t i = 0; i < n; i++) { if (!closed && (i == 0 || i == n - 1)) continue; vec2 q = P[i], u = normalize(q - P[(i + n - 1) % n]), v = normalize(P[(i + 1) % n] - q); if (cross2(u, v) < .9f) continue; swaps.push_back({Rect{q - u * R, u, R, R}, cls(q - vec2{-u.y, u.x} * .06f + u * .06f)}); remember({q - u * R, u, R, R}, true); }
        if (borders) { size_t m = closed ? n : n - 1; for (size_t i = 0; i < m; i++) { vec2 a = P[i], e = P[(i + 1) % n], d = normalize(e - a); bool x0 = closed || i > 0, x1 = closed || i + 2 < n; auto conv = [&](size_t k) { vec2 q = P[k % n], u = normalize(q - P[(k + n - 1) % n]), v = normalize(P[(k + 1) % n] - q); return cross2(u, v) > .5f; }; if (x0 && conv(i)) a = a - d * BORDER; if (x1 && conv(i + 1)) e = e + d * 0.f; jobs.push_back({a, e}); } }
        mKerb += S;
    }
    std::vector<std::pair<Rect, std::string>> swaps; std::vector<std::pair<vec2, vec2>> jobs;
    // ---- the cut ----
    void cut() {
        std::vector<SurfTri> keep; std::vector<char> done; std::map<std::string, std::vector<SurfTri>> moved; b.tint = {104, 98, 90};
        for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk" || kv.first == "median" || kv.first == "edging" || kv.first.compare(0, 3, "rp_") == 0) continue; std::vector<SurfTri> out; out.reserve(kv.second.size()); bool any = false; const bool soft = kv.first == "lawn" || kv.first == "ivy" || kv.first == "mulch" || kv.first == "leafbed" || kv.first == "litter";
            for (auto& t : kv.second) {
                float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y}); if (x1 - x0 > 60 || y1 - y0 > 60) { out.push_back(t); continue; } std::vector<int> ids; for (int i = int(std::floor(x0 / 3)); i <= int(std::floor(x1 / 3)); i++) for (int j = int(std::floor(y0 / 3)); j <= int(std::floor(y1 / 3)); j++) { auto it = cell.find(i * 4096 + j); if (it != cell.end()) ids.insert(ids.end(), it->second.begin(), it->second.end()); } if (ids.empty()) { out.push_back(t); continue; } std::sort(ids.begin(), ids.end()); ids.erase(std::unique(ids.begin(), ids.end()), ids.end());
                vec2 a{t.a.x, t.a.y}, c{t.b.x, t.b.y}, e{t.c.x, t.c.y}; float A = cross2(c - a, e - a); if (std::fabs(A) < 1e-7f) { out.push_back(t); continue; } auto lift = [&](vec2 p) { float u = cross2(c - p, e - p) / A, v = cross2(e - p, a - p) / A; return vec3{p.x, p.y, u * t.a.z + v * t.b.z + (1 - u - v) * t.c.z}; };
                std::vector<Poly> v{A > 0 ? Poly{a, c, e} : Poly{a, e, c}}; bool hit = false; auto emit = [&](const Poly& p, std::vector<SurfTri>& to) { for (size_t i = 1; i + 1 < p.size(); i++) if (std::fabs(cross2(p[i] - p[0], p[i + 1] - p[0])) > 2e-7f) { SurfTri q; q.a = lift(p[0]); q.b = lift(p[i]); q.c = lift(p[i + 1]); to.push_back(q); } };
                for (int id : ids) { const Rect& r = laid[size_t(id)].r; int sw = flushOf(id); if (sw == 2) continue; std::vector<Poly> o; for (auto& p : v) { Poly in; auto rest = minus(p, r, 0, &in); if (in.size() > 2 && area(in) > 1e-6f) { hit = true; if (sw == 1) { if (soft) emit(in, moved[swapTo(id)]); else o.push_back(in); } else { std::vector<SurfTri> q; emit(in, q); for (auto& s : q) { keep.push_back(s); } } } for (auto& q : rest) o.push_back(q); } v.swap(o); }
                if (!hit) { out.push_back(t); continue; } any = true; for (auto& p : v) emit(p, out);
            }
            if (any) kv.second.swap(out); }
        // the bed: a dark floor under every joint, reaching a little way beneath the neighbours so that nothing shines through where two edges do not quite meet
        for (size_t id = 0; id < laid.size(); id++) { if (flushOf(int(id))) continue; const Rect& r = laid[id].r; const float e = .025f, dn = laid[id].stone ? .0115f : .006f; int n = std::max(1, int(r.L / .7f + .5f)), m = r.w > .6f ? 2 : 1; std::vector<uint32_t> p; for (int i = 0; i <= n; i++) for (int j = 0; j <= m; j++) { float u = r.L * i / n, v = r.w * j / m; vec2 in = r.at(clampf(u, .02f, r.L - .02f), clampf(v, .02f, r.w - .02f)), q = r.at(i ? i == n ? r.L + e : u : -e, j ? j == m ? r.w + e : v : -e); float z = gz(in), z2 = gz(q), zc = gz(r.at(clampf(u, .02f, r.L - .02f), r.w / 2)); if (std::fabs(z - zc) > .03f + .05f * r.w) z = zc; if (std::fabs(z2 - z) < .02f) z = std::min(z, z2); p.push_back(b.vert({q.x, q.y, z - dn}, {0, 0, 1}, q.x, q.y, M_CONCRETE)); }
            for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) { uint32_t k = p[size_t(i * (m + 1) + j)], k1 = p[size_t((i + 1) * (m + 1) + j)], k2 = p[size_t((i + 1) * (m + 1) + j + 1)], k3 = p[size_t(i * (m + 1) + j + 1)]; b.i.insert(b.i.end(), {k, k1, k2, k, k2, k3}); } }
        for (auto& m : moved) if (!m.first.empty()) { auto& to = w.ground[m.first]; to.insert(to.end(), m.second.begin(), m.second.end()); }
        w.ground["edging"].swap(keep); b.tint = {};
    }
    std::unordered_map<int, int> flush; int flushOf(int id) const { auto it = flush.find(id); return it == flush.end() ? 0 : it->second; } std::unordered_map<int, std::string> swapName; std::string swapTo(int id) const { auto it = swapName.find(id); return it == swapName.end() ? std::string() : it->second; }
};
const Tint PALE{232, 230, 222}, KERBT{226, 222, 212}, BEDT{206, 208, 200}, WALKW{176, 160, 150};      // strips; kerbs of the walks; WALKW: browner on the Broadway half of College Walk (tour 34); the weathered low kerbs of beds and lawns
}
void edgingGround(World& w) {
    double t0 = nowSeconds(); size_t i0 = w.st.i.size(); w.st.frame({0, 0, 0}); Work W(w); auto pt = [](const Json& q) { return vec2{q[0].f(), q[1].f()}; };
    // kerbs: they stand on the ground, so nothing is cut under them, but everything flush stops at them
    auto kerbs = [&](std::vector<vec2> P, bool closed, float t, float h, float R, Tint c, float h1 = -1, float taper = 0) { size_t a = W.laid.size(); W.kerb(std::move(P), closed, t, h, h1 < 0 ? h : h1, R, c, true, taper); for (size_t k = a; k < W.laid.size(); k++) W.flush[int(k)] = 2; };
    static const float R[8][4] = {{-113, -101.5f, -49, -94.5f}, {47.4f, -101.5f, 113, -94.5f}, {-113, -115, -49, -108}, {47.4f, -115, 113, -108}, {-42.3f, -101.5f, -5.3f, -94.5f}, {4.3f, -101.5f, 41.2f, -94.5f}, {-42.3f, -115, -5.3f, -108}, {4.3f, -115, 41.2f, -108}};      // College Walk
    for (auto& r : R) kerbs({{r[0], r[1]}, {r[2], r[1]}, {r[2], r[3]}, {r[0], r[3]}}, true, .26f, .13f, .17f, r[0] < -49.5f ? WALKW : KERBT);
    auto& F = w.feat["walls"]; auto soft = [](const std::string& s) { return s == "lawn" || s == "ivy" || s == "mulch" || s == "gravel" || s == "leafbed" || s == "litter"; };
    for (size_t k = 0; k < F.size(); k++) { auto& q = F[k]; float h = q["h"].f(), t = q["t"].f(); if (h > .125f || t > .41f) continue; std::vector<vec2> p; for (size_t i = 0; i < q["p"].size(); i++) p.push_back(pt(q["p"][i])); bool ring = p.size() > 3 && length(p.front() - p.back()) < .02f, thin = t < .31f && q["mat"].s == "limestone"; if (ring) p.pop_back(); size_t n = p.size(); if (n < 2) continue;
        float A = 0; if (ring) for (size_t i = 0; i < n; i++) A += cross2(p[i], p[(i + 1) % n]); else { vec2 a = p[n / 2 - 1], e = p[n / 2], d = normalize(e - a), m = (a + e) * .5f, s{-d.y, d.x}; bool l = soft(W.cls(m + s * .5f)), r = soft(W.cls(m - s * .5f)); A = l || !r ? 1.f : -1.f; } if (A < 0) std::reverse(p.begin(), p.end());
        const float T = thin ? .16f : t, H = thin ? .12f : h, o = T / 2; std::vector<vec2> P(n); for (size_t i = 0; i < n; i++) { bool e0 = !ring && i == 0, e1 = !ring && i == n - 1; vec2 u = e0 ? normalize(p[1] - p[0]) : normalize(p[i] - p[(i + n - 1) % n]), v = e1 ? u : normalize(p[(i + 1) % n] - p[i]); if (e0) u = v; vec2 a{u.y, -u.x}, c{v.y, -v.x}; P[i] = p[i] + (a + c) * (o / (1 + dot(a, c))); }
        kerbs(P, ring, T, H, thin ? .36f : .03f, thin ? BEDT : KERBT); }
    auto& E = w.feat["edging"]; for (size_t k = 0; k < E.size(); k++) { auto& q = E[k]; if (q["k"].s != "kerb") continue; std::vector<vec2> p; for (size_t i = 0; i < q["p"].size(); i++) p.push_back(pt(q["p"][i])); const Json& h = q["h"]; bool ramp = h.size() == 2; float t = q["w"].f(); kerbs(p, q["closed"].f() > 0, t, ramp ? h[0].f() : h.f(), q["r"].f(), q["t"].size() == 3 ? Tint{uint8_t(q["t"][0].f()), uint8_t(q["t"][1].f()), uint8_t(q["t"][2].f())} : t < .18f ? BEDT : KERBT, ramp ? h[1].f() : -1, q["taper"].f()); }
    for (auto& s : W.swaps) for (size_t k = 0; k < W.laid.size(); k++) { auto& r = W.laid[k].r; if (length(r.o - s.first.o) < 1e-4f && std::fabs(r.L - s.first.L) < 1e-4f && std::fabs(r.w - s.first.w) < 1e-4f) { W.flush[int(k)] = 1; W.swapName[int(k)] = s.second; } }
    for (size_t k = 0; k < E.size(); k++) { auto& q = E[k]; const std::string& c = q["k"].s; if (c != "grate" && c != "drain" && c != "cover") continue; vec2 a{q["p"][0].f(), q["p"][1].f()}, e{q["p"][2].f(), q["p"][3].f()}, d = normalize(e - a); float t = q["w"].f(); Rect r{a - vec2{-d.y, d.x} * (t / 2), d, length(e - a), t}; if (W.cls(r.at(r.L / 2, t / 2)).empty()) continue; W.iron(r, c); if (c != "drain") { W.border(r.at(-BW, 0), r.at(r.L + BW, 0), -1, "s"); W.border(r.at(-BW, t), r.at(r.L + BW, t), 1, "s"); W.border(r.at(0, 0), r.at(0, t), 1, "s"); W.border(r.at(r.L, 0), r.at(r.L, t), -1, "s"); } }
    // strips, then the borders of kerbs and strips, then bands of brick
    std::vector<std::pair<Rect, std::string>> strips; auto rectOf = [&](const Json& q) { vec2 a{q["p"][0].f(), q["p"][1].f()}, e{q["p"][2].f(), q["p"][3].f()}, d = normalize(e - a); float t = q["w"].f(); return Rect{a - vec2{-d.y, d.x} * (t / 2), d, length(e - a), t}; };
    for (size_t k = 0; k < E.size(); k++) { auto& q = E[k]; if (q["k"].s != "strip") continue; Rect r = rectOf(q); Tint t = PALE; if (q.has("t")) t = {uint8_t(q["t"][0].f()), uint8_t(q["t"][1].f()), uint8_t(q["t"][2].f())}; W.strip(r, q["l"].f(1.25f), t, int(q["rows"].f(1))); if (!q.has("nb")) strips.push_back({r, q.has("b") ? q["b"].s : std::string("sSs")}); }
    for (size_t k = 0; k < E.size(); k++) { auto& q = E[k]; if (q["k"].s != "band") continue; vec2 a{q["p"][0].f(), q["p"][1].f()}, e{q["p"][2].f(), q["p"][3].f()}, d = normalize(e - a); std::string c = q["c"].s; float t = 0; for (char x : c) t += x == 'S' ? BL : BW; float side = q["at"].f(0); vec2 s{-d.y, d.x}; a = a - s * (side ? 0 : t / 2); e = e - s * (side ? 0 : t / 2); W.border(a, e, side < 0 ? -1 : 1, c.c_str()); }
    for (auto& j : W.jobs) W.border(j.first, j.second, -1); for (auto& q : strips) { const Rect& r = q.first; W.border(r.at(0, 0), r.at(r.L, 0), -1, q.second.c_str()); W.border(r.at(0, r.w), r.at(r.L, r.w), 1, q.second.c_str()); }
    for (size_t k = 0; k < E.size(); k++) if (E[k]["k"].s == "border") { auto& p = E[k]["p"]; W.border({p[0].f(), p[1].f()}, {p[2].f(), p[3].f()}, 1, E[k].has("c") ? E[k]["c"].s.c_str() : "sSs"); }      // against slabs and concrete; the brick lies on the left
    for (size_t k = 0; k < E.size(); k++) if (E[k]["k"].s == "bond") W.bond(rectOf(E[k]));
    W.cut(); w.buildGroundIndex(); w.st.tint = {}; fprintf(stderr, "edging: %.0f m of kerb (%zu stones), %.0f m of strip (%zu slabs), %.0f m of border (%zu bricks), %zu triangles, %.2fs\n", W.mKerb, W.kerbs, W.mStrip, W.stones, W.mBorder, W.bricks, (w.st.i.size() - i0) / 3, nowSeconds() - t0);
}
