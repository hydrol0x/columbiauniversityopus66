#include "world.h"
#include "railkit.h"
uint32_t packN(vec3 n) { auto q = [](float f) { return uint32_t(int(std::lround(clampf(f, -1, 1) * 511)) & 1023); }; return q(n.x) | q(n.y) << 10 | q(n.z) << 20; }
vec3 unpackN(uint32_t n) { auto q = [](uint32_t u) { int i = int(u & 1023); if (i > 511) i -= 1024; return i / 511.f; }; return normalize({q(n), q(n >> 10), q(n >> 20)}); }
uint32_t MeshBuilder::vert(vec3 p, vec3 n, float u, float vv, Mat m) {
    Vtx t; t.p = xf(p); t.n = packN(xn(n)); t.u = u; t.v = vv; t.c[0] = tint.r; t.c[1] = tint.g; t.c[2] = tint.b; t.mat = m; t.ex[0] = 128; t.ex[1] = 0; t.ex[2] = 255; t.ex[3] = 0;
    v.push_back(t); return uint32_t(v.size() - 1);
}
static void autoUV(const MeshBuilder& b, vec3 p, vec3 n, float& u, float& v) {
    vec3 P = b.xf(p), N = b.xn(n);
    if (std::fabs(N.z) > .72f) { u = P.x; v = P.y; return; }
    vec2 t = normalize(vec2{-N.y, N.x}); u = P.x * t.x + P.y * t.y; v = P.z;
}
void MeshBuilder::tri(vec3 a, vec3 b, vec3 c, Mat m) {
    vec3 n = normalize(cross(b - a, c - a)); uint32_t k[3]; vec3 q[3] = {a, b, c};
    for (int j = 0; j < 3; j++) { float u, w; autoUV(*this, q[j], n, u, w); k[j] = vert(q[j], n, u, w, m); }
    i.insert(i.end(), {k[0], k[1], k[2]});
}
void MeshBuilder::quad(vec3 a, vec3 b, vec3 c, vec3 d, Mat m) {
    vec3 n = normalize(cross(c - a, d - b)); uint32_t k[4]; vec3 q[4] = {a, b, c, d};
    if (m == M_WOOD) {                                              // each board is sawn from its own place, its grain runs the long way
        vec3 e = b - a, f = d - a; const float le = length(e), lf = length(f); const bool lying = le > lf * (std::abs(n.z) > .7f ? 1.f : 1.25f); if (lying) std::swap(e, f); e = normalize(e); f = normalize(f); const float o = a.x * 7.31f + a.y * 3.77f + a.z * 5.19f + n.x + n.y * 2, h = o - std::floor(o), g = o * 3.7f - std::floor(o * 3.7f);
        for (int j = 0; j < 4; j++) k[j] = vert(q[j], n, dot(q[j] - a, e) + h * 1.6f, dot(q[j] - a, f) + g * 1.6f, m); if (lying) for (int j = 0; j < 4; j++) v[k[j]].ex[3] = 5;      // read by the shader for instanced parts, whose uv are taken
    } else
    for (int j = 0; j < 4; j++) { float u, w; autoUV(*this, q[j], n, u, w); k[j] = vert(q[j], n, u, w, m); }
    i.insert(i.end(), {k[0], k[1], k[2], k[0], k[2], k[3]});
}
void MeshBuilder::box(vec3 l, vec3 h, Mat m, int s) {
    if (!(s & 4)) quad({l.x, l.y, l.z}, {h.x, l.y, l.z}, {h.x, l.y, h.z}, {l.x, l.y, h.z}, m);
    if (!(s & 8)) quad({h.x, h.y, l.z}, {l.x, h.y, l.z}, {l.x, h.y, h.z}, {h.x, h.y, h.z}, m);
    if (!(s & 1)) quad({l.x, h.y, l.z}, {l.x, l.y, l.z}, {l.x, l.y, h.z}, {l.x, h.y, h.z}, m);
    if (!(s & 2)) quad({h.x, l.y, l.z}, {h.x, h.y, l.z}, {h.x, h.y, h.z}, {h.x, l.y, h.z}, m);
    if (!(s & 32)) quad({l.x, l.y, h.z}, {h.x, l.y, h.z}, {h.x, h.y, h.z}, {l.x, h.y, h.z}, m);
    if (!(s & 16)) quad({l.x, h.y, l.z}, {h.x, h.y, l.z}, {h.x, l.y, l.z}, {l.x, l.y, l.z}, m);
}
void MeshBuilder::bars(vec3 a, vec3 b, vec3 c, vec3 d, float period, float share, bool slats) {
    const size_t v0 = v.size(); quad(a, b, c, d, M_SASH); const float w = length(d - a); const float at[4] = {0, 0, w, w}; for (size_t k = 0; k < 4; k++) { Vtx& t = v[v0 + k]; t.v = at[k]; t.ex[1] = slats ? 100 : 80; t.ex[2] = uint8_t(clampf(share * 255 + .5f, 2, 254)); t.ex[3] = uint8_t(clampf(period * 500 + .5f, 1, 255)); }
}
void MeshBuilder::lathe(const std::vector<vec2>& pr, int seg, vec3 at, Mat m, float a0, float a1, bool smooth) {
    int n = int(pr.size()); std::vector<vec2> sn(n);
    for (int k = 0; k < n; k++) { vec2 d = normalize(pr[std::min(n - 1, k + 1)] - pr[std::max(0, k - 1)]); sn[k] = {d.y, -d.x}; }
    float len = 0;
    for (int k = 0; k + 1 < n; k++) {
        float L = length(pr[k + 1] - pr[k]); if (L < 1e-6f) continue;
        vec2 d = normalize(pr[k + 1] - pr[k]), fn = {d.y, -d.x}; vec2 n0 = smooth && dot(sn[k], fn) > .75f ? sn[k] : fn, n1 = smooth && dot(sn[k + 1], fn) > .75f ? sn[k + 1] : fn;
        uint32_t base = uint32_t(v.size()); float rr = std::max(pr[k].x, pr[k + 1].x);
        for (int s = 0; s <= seg; s++) {
            float a = a0 + (a1 - a0) * s / seg, c = std::cos(a), q = std::sin(a);
            vert({at.x + pr[k].x * c, at.y + pr[k].x * q, at.z + pr[k].y}, {n0.x * c, n0.x * q, n0.y}, a * rr * scl, len * scl, m);
            vert({at.x + pr[k + 1].x * c, at.y + pr[k + 1].x * q, at.z + pr[k + 1].y}, {n1.x * c, n1.x * q, n1.y}, a * rr * scl, (len + L) * scl, m);
        }
        for (int s = 0; s < seg; s++) { uint32_t o = base + s * 2; i.insert(i.end(), {o, o + 2, o + 3, o, o + 3, o + 1}); }
        len += L;
    }
    // Part of a turn has two ends. Without them round steps and half drums were bent sheets, seen from inside where they ran past the wall beside them.
    if (std::fabs(a1 - a0) < 2 * PI - .01f && n > 2) {
        std::vector<vec2> c = pr; const vec2 f = pr.front(), l = pr.back(); if (f.x > l.x + 1e-4f) c.push_back({l.x, f.y}); else if (l.x > f.x + 1e-4f) c.push_back({f.x, l.y}); float ar = 0; for (size_t k = 0; k < c.size(); k++) ar += cross(c[k], c[(k + 1) % c.size()]); if (std::fabs(ar) < 2e-4f) return; const bool turn = (ar > 0) == (a1 > a0);
        for (int e = 0; e < 2; e++) { const float a = e ? a1 : a0; std::vector<vec3> q; for (auto& t : c) q.push_back({at.x + t.x * std::cos(a), at.y + t.x * std::sin(a), at.z + t.y}); if ((e == 1) == turn) std::reverse(q.begin(), q.end()); poly(q, m); }
    }
}
void MeshBuilder::cyl(vec3 a, vec3 b, float r0, float r1, int seg, Mat m, bool caps) {
    vec3 d = b - a; float L = length(d); if (L < 1e-6f) return; d = d * (1 / L); vec3 u = normalize(std::fabs(d.z) < .9f ? cross(d, {0, 0, 1}) : cross(d, {1, 0, 0})), w = cross(d, u);
    uint32_t base = uint32_t(v.size()); float sl = (r0 - r1) / L;
    for (int s = 0; s <= seg; s++) {
        float t = 2 * PI * s / seg; vec3 r = u * std::cos(t) + w * std::sin(t); vec3 n = normalize(r + d * sl);
        vert(a + r * r0, n, t * r0 * scl, 0, m); vert(b + r * r1, n, t * r0 * scl, L * scl, m);
    }
    for (int s = 0; s < seg; s++) { uint32_t o = base + s * 2; i.insert(i.end(), {o, o + 2, o + 3, o, o + 3, o + 1}); }
    if (caps) for (int e = 0; e < 2; e++) {
        vec3 c = e ? b : a, n = e ? d : -d; float r = e ? r1 : r0; if (r < 1e-4f) continue; uint32_t c0 = vert(c, n, 0, 0, m);
        for (int s = 0; s <= seg; s++) { float t = 2 * PI * s / seg; vec3 q = u * std::cos(t) + w * std::sin(t); vert(c + q * r, n, std::cos(t) * r, std::sin(t) * r, m); }
        for (int s = 0; s < seg; s++) { if (e) i.insert(i.end(), {c0, c0 + 1 + s, c0 + 2 + s}); else i.insert(i.end(), {c0, c0 + 2 + s, c0 + 1 + s}); }
    }
}
void MeshBuilder::tube(const std::vector<vec3>& p, float r, int seg, Mat m) {
    int n = int(p.size()); if (n < 2) return; uint32_t base = uint32_t(v.size()); float len = 0; vec3 pu{0, 0, 0};
    for (int k = 0; k < n; k++) {
        vec3 d = normalize(p[std::min(n - 1, k + 1)] - p[std::max(0, k - 1)]); vec3 u = k ? normalize(pu - d * dot(pu, d)) : normalize(std::fabs(d.z) < .9f ? cross(d, {0, 0, 1}) : cross(d, {1, 0, 0})); pu = u; vec3 w = cross(d, u);
        if (k) len += length(p[k] - p[k - 1]);
        for (int s = 0; s <= seg; s++) { float t = 2 * PI * s / seg; vec3 q = u * std::cos(t) + w * std::sin(t); vert(p[k] + q * r, q, t * r, len, m); }
    }
    for (int k = 0; k + 1 < n; k++) for (int s = 0; s < seg; s++) { uint32_t a = base + k * (seg + 1) + s, b = a + seg + 1; i.insert(i.end(), {a, a + 1, b + 1, a, b + 1, b}); }
}
void MeshBuilder::sphere(vec3 c, vec3 r, int seg, Mat m, float zmin) {
    int R = seg / 2; uint32_t base = uint32_t(v.size()); float p0 = std::asin(clampf(zmin, -1, 1));
    for (int j = 0; j <= R; j++) for (int s = 0; s <= seg; s++) {
        float ph = p0 + (PI / 2 - p0) * j / R, th = 2 * PI * s / seg; vec3 n{std::cos(ph) * std::cos(th), std::cos(ph) * std::sin(th), std::sin(ph)};
        vert({c.x + n.x * r.x, c.y + n.y * r.y, c.z + n.z * r.z}, normalize({n.x / r.x, n.y / r.y, n.z / r.z}), th * r.x, ph * r.z, m);
    }
    for (int j = 0; j < R; j++) for (int s = 0; s < seg; s++) { uint32_t a = base + j * (seg + 1) + s, b = a + seg + 1; i.insert(i.end(), {a, a + 1, b + 1, a, b + 1, b}); }
}
void capMade(const MeshBuilder& b, size_t i0, vec3 out, float up, int pts, bool two, size_t old);      // sweepcaps.cpp
std::atomic<long long> gSweepNs{0}, gSweeps{0};      // counted only while the list of ends is written (CAPCHECK, sweepcaps.cpp)
void MeshBuilder::sweep(const std::vector<vec2>& P, bool closed, const std::vector<Prof>& pr0, float z, Mat m) { static const bool timed = getenv("CAPCHECK") != nullptr; struct Clock { double t; ~Clock() { if (t > 0) { gSweepNs += (long long)((nowSeconds() - t) * 1e9); gSweeps++; } } } clock{timed ? nowSeconds() : 0};
    int n = int(P.size()); if (n < 2) return; std::vector<vec2> mit(n); std::vector<float> along(n + 1, 0);
    auto nrm = [&](int a, int b) { vec2 d = normalize(P[b] - P[a]); return vec2{d.y, -d.x}; };
    for (int k = 0; k < n; k++) {
        vec2 a = closed || k ? nrm((k + n - 1) % n, k) : nrm(k, k + 1), b = closed || k + 1 < n ? nrm(k, (k + 1) % n) : a; vec2 h = normalize(a + b); float c = std::max(.3f, dot(h, a)); mit[k] = h * (1 / c);
    }
    // A profile that reaches further in than the ring is deep would come out turned over on the other side (the underside of a coping laid on a narrow wall): it stops where its two sides meet. SWEEPCHECK lists such rings
    float deep = 1e9f; if (closed) for (int k = 0; k < n; k++) { const int j = (k + 1) % n; const vec2 e = P[j] - P[k]; const float L = length(e); if (L < 1e-4f) continue; const float s = dot(mit[j] - mit[k], e) / L; if (s > 1e-3f) deep = std::min(deep, L / s); }
    std::vector<Prof> held; for (auto& q : pr0) { held.push_back(q); if (-q.o > deep + 1e-4f) { held.back().o = -deep; if (getenv("SWEEPCHECK")) { const vec3 c = xf({P[0].x, P[0].y, z + q.z}); fprintf(stderr, "sweep: ring at %.2f %.2f %.2f reaches in %.3f, only %.3f deep\n", c.x, c.y, c.z, -q.o, deep); } } }
    const std::vector<Prof>& pr = held;
    // Rolls and hollows are round: where two pieces of the profile meet at less than 35 degrees the light goes over from one to the other. A piece three times as long as its neighbour stays flat and the short one turns
    // towards it, so that a fascia keeps an even tone up to its edge. Edges cut at 45 degrees and more stay sharp.
    std::vector<vec2> sn, n0, n1; std::vector<float> sl; for (size_t q = 0; q + 1 < pr.size(); q++) { vec2 d{pr[q + 1].o - pr[q].o, pr[q + 1].z - pr[q].z}; sl.push_back(length(d)); sn.push_back(sl.back() < 1e-5f ? vec2{0, 0} : vec2{d.y / sl.back(), -d.x / sl.back()}); } n0 = n1 = sn;
    for (size_t q = 0; q + 1 < sn.size(); q++) if (dot(sn[q], sn[q + 1]) > .82f && dot(sn[q], sn[q + 1]) < .9999f) { const float a = sl[q], b = sl[q + 1]; const vec2 m = a > 3 * b ? sn[q] : b > 3 * a ? sn[q + 1] : normalize(sn[q] + sn[q + 1]); n1[q] = n0[q + 1] = m; }
    int segs = closed ? n : n - 1;
    for (int k = 0; k < segs; k++) {
        int k1 = (k + 1) % n; float L = length(P[k1] - P[k]); if (L < 1e-4f) continue; vec2 fn = nrm(k, k1); float pl = 0;
        for (size_t q = 0; q + 1 < pr.size(); q++) {
            vec2 d{pr[q + 1].o - pr[q].o, pr[q + 1].z - pr[q].z}; float dl = length(d); if (dl < 1e-5f) continue; const vec3 N{fn.x * n0[q].x, fn.y * n0[q].x, n0[q].y}, M{fn.x * n1[q].x, fn.y * n1[q].x, n1[q].y};
            auto at = [&](int kk, const Prof& f) { return vec3{P[kk].x + mit[kk].x * f.o, P[kk].y + mit[kk].y * f.o, z + f.z}; };
            vec3 a = at(k, pr[q]), b = at(k1, pr[q]), c = at(k1, pr[q + 1]), e = at(k, pr[q + 1]); vec2 t = normalize(P[k1] - P[k]);
            auto U = [&](vec3 p) { vec3 w = xf(p); vec3 tt = xn({t.x, t.y, 0}); return w.x * tt.x + w.y * tt.y; };
            float v0 = org.z + (z + pr[q].z) * scl, v1 = std::fabs(d.y) > .3f * dl ? org.z + (z + pr[q + 1].z) * scl : v0 + dl;
            uint32_t i0 = vert(a, N, U(a), v0, m), i1 = vert(b, N, U(b), v0, m), i2 = vert(c, M, U(c), v1, m), i3 = vert(e, M, U(e), v1, m);
            // a plain fascia sheltered by a moulding (string courses, plinth caps): tell the shader how far down it is, so that dark drips run from the moulding
            if ((m == M_LIMESTONE || m == M_TERRACOTTA || m == M_PALESTONE) && std::fabs(d.x) < .1f * dl && d.y > .18f && d.y < .5f) { float out = 0; for (size_t j = q + 2; j < pr.size() && pr[j].z < pr[q + 1].z + .14f; j++) out = std::max(out, pr[j].o - pr[q + 1].o); if (out > .045f) { v[i0].ex[0] = v[i1].ex[0] = uint8_t(clampf(d.y * scl * 127 / 8, 1, 126)); v[i2].ex[0] = v[i3].ex[0] = 0; } }
            i.insert(i.end(), {i0, i1, i2, i0, i2, i3}); pl += dl;
        }
    }
    if (!closed) {       // the two ends. They were turned inwards until 26 December, so that every ledge, coping and string course that stops in the open was a hollow shell, seen into from its end
        float lo = 1e9f, hi = -1e9f, in = 0; for (auto& f : pr) { in = std::min(in, f.o); if (f.o < -.02f) { lo = std::min(lo, f.z); hi = std::max(hi, f.z); } } const bool round = hi - lo > .03f;      // a coping that goes round its wall has the whole outline; of a ledge that only runs back into the wall just what stands before the wall
        std::vector<vec2> c; for (auto& f : pr) c.push_back({f.o, f.z}); const float back = round ? in : 0; const bool whole = round && pr.back().o > in + .005f && std::fabs(pr.back().z - pr.front().z) < .3f * (hi - lo);      // comes back under itself: nothing to add
        if (!whole) { if (round || in == 0) c.push_back({back, pr.back().z}); c.push_back({back, pr.front().z}); }
        if (!round && in < 0) { std::vector<vec2> o; for (size_t q = 0; q < c.size(); q++) { const vec2 a = c[q], b = c[(q + 1) % c.size()]; if (a.x >= 0) o.push_back(a); if ((a.x > 0 && b.x < 0) || (a.x < 0 && b.x > 0)) o.push_back(a + (b - a) * (a.x / (a.x - b.x))); } c.swap(o); }
        float area = 0; for (size_t q = 0; q < c.size(); q++) { const vec2 a = c[q], b = c[(q + 1) % c.size()]; area += a.x * b.y - a.y * b.x; } if (area <= 0) c.clear();      // a sheet or the hollow half of something, no body of its own: its end would look inwards
        for (int e = 0; e < 2 && c.size() > 2; e++) { const int k = e ? n - 1 : 0; std::vector<vec3> q; for (auto& f : c) q.push_back({P[k].x + mit[k].x * f.x, P[k].y + mit[k].y * f.x, z + f.y}); if (e) std::reverse(q.begin(), q.end()); const size_t i0 = i.size(), n0v = v.size(); poly(q, m);
            { const vec2 t = e ? P[k] - P[k - 1] : P[0] - P[1]; vec3 s{0, 0, 0}; for (size_t j = i0; j + 2 < i.size(); j += 3) s = s + cross(v[i[j + 1]].p - v[i[j]].p, v[i[j + 2]].p - v[i[j]].p); if (dot(s, xn({t.x, t.y, 0})) < 0) { for (size_t j = i0; j + 2 < i.size(); j += 3) std::swap(i[j + 1], i[j + 2]); for (size_t j = n0v; j < v.size(); j++) v[j].n = packN(-unpackN(v[j].n)); } }      // whatever the profile: an end looks the way the run goes out
            size_t old = 0; if (static const bool count = getenv("CAPCHECK"); count) { MeshBuilder o; std::vector<vec3> r; for (auto& f : pr) r.push_back({P[k].x + mit[k].x * f.o, P[k].y + mit[k].y * f.o, z + f.z}); r.push_back({P[k].x, P[k].y, z + pr.back().z}); r.push_back({P[k].x, P[k].y, z + pr.front().z}); o.poly(r, m); old = o.i.size() / 3; }
            const vec2 d = e ? normalize(P[k] - P[k - 1]) : normalize(P[0] - P[1]); capMade(*this, i0, {d.x, d.y, 0}, pr.back().z - pr.front().z, n, e > 0, old); } }
}
void MeshBuilder::poly(const std::vector<vec3>& p0, Mat m) {
    std::vector<vec3> p; for (auto& q : p0) if (p.empty() || length(q - p.back()) > 1e-4f) p.push_back(q);
    while (p.size() > 2 && length(p.front() - p.back()) < 1e-4f) p.pop_back();
    if (p.size() < 3) return; vec3 n{0, 0, 0}; for (size_t k = 0; k < p.size(); k++) { vec3 a = p[k], b = p[(k + 1) % p.size()]; n += cross(a, b); } if (length(n) < 1e-6f) return; n = normalize(n);
    vec3 u = normalize(std::fabs(n.z) < .9f ? cross({0, 0, 1}, n) : cross({0, 1, 0}, n)), w = cross(n, u); std::vector<vec2> q; std::vector<uint32_t> id, vi;
    for (auto& a : p) { q.push_back({dot(a, u), dot(a, w)}); float uu, vv; autoUV(*this, a, n, uu, vv); vi.push_back(vert(a, n, uu, vv, m)); id.push_back(uint32_t(id.size())); }
    int guard = 0;
    while (id.size() > 3 && guard++ < 4000) {
        bool cut = false; size_t N = id.size();
        for (size_t k = 0; k < N; k++) {
            uint32_t a = id[(k + N - 1) % N], b = id[k], c = id[(k + 1) % N]; float ar = cross(q[b] - q[a], q[c] - q[b]); if (ar <= 1e-9f) { if (std::fabs(ar) <= 1e-9f) { id.erase(id.begin() + k); cut = true; break; } continue; }
            bool in = false; for (uint32_t t : id) { if (t == a || t == b || t == c) continue; if (cross(q[b] - q[a], q[t] - q[a]) > -1e-7f && cross(q[c] - q[b], q[t] - q[b]) > -1e-7f && cross(q[a] - q[c], q[t] - q[c]) > -1e-7f && length(q[t] - q[a]) > 1e-4f && length(q[t] - q[b]) > 1e-4f && length(q[t] - q[c]) > 1e-4f) { in = true; break; } }
            if (in) continue; i.insert(i.end(), {vi[a], vi[b], vi[c]}); id.erase(id.begin() + k); cut = true; break;
        }
        if (!cut) break;
    }
    if (id.size() == 3) i.insert(i.end(), {vi[id[0]], vi[id[1]], vi[id[2]]});
}
void MeshBuilder::wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float rv, Mat m, float y) {
    float cx = x0; auto Q = [&](float a, float b, float c, float d) { if (b - a > 1e-3f && d - c > 1e-3f) quad({a, y, c}, {b, y, c}, {b, y, d}, {a, y, d}, m); };
    for (auto& o : op) {
        float l = o.x - o.hw, r = o.x + o.hw; Q(cx, l, z0, z1); Q(l, r, z0, o.z0); cx = r; float sp = o.arch ? o.z1 - o.hw : o.z1;
        if (!o.arch) Q(l, r, o.z1, z1);
        else {
            const int S = 14; vec3 pv{l, y, sp};
            for (int s = 1; s <= S; s++) { float a = PI - PI * s / S; vec3 c{o.x + o.hw * std::cos(a), y, sp + o.hw * std::sin(a)}; quad(pv, c, {c.x, y, z1}, {pv.x, y, z1}, m);
                if (rv > 0) quad({pv.x, y + rv, pv.z}, {c.x, y + rv, c.z}, c, pv, m); pv = c; }
        }
        if (rv > 0) { quad({l, y, o.z0}, {l, y + rv, o.z0}, {l, y + rv, sp}, {l, y, sp}, m); quad({r, y + rv, o.z0}, {r, y, o.z0}, {r, y, sp}, {r, y + rv, sp}, m); quad({l, y, o.z0}, {r, y, o.z0}, {r, y + rv, o.z0}, {l, y + rv, o.z0}, m); if (!o.arch) quad({l, y + rv, sp}, {r, y + rv, sp}, {r, y, sp}, {l, y, sp}, m); }
    }
    Q(cx, x1, z0, z1);
}
void MeshBuilder::column(vec3 b, float h, float r, int order, Mat m, bool fl, int seg) {
    float bh = r * 1.0f, ch = order == 0 ? r * .9f : order == 1 ? r * .95f : r * 2.2f, rt = r * .85f; int F = 24, S = seg ? seg : fl ? F * 4 : 28;
    box({b.x - r * 1.38f, b.y - r * 1.38f, b.z}, {b.x + r * 1.38f, b.y + r * 1.38f, b.z + bh * .34f}, m, 16);
    lathe({{r * 1.36f, bh * .34f}, {r * 1.40f, bh * .44f}, {r * 1.36f, bh * .55f}, {r * 1.2f, bh * .58f}, {r * 1.14f, bh * .68f}, {r * 1.2f, bh * .76f}, {r * 1.24f, bh * .84f}, {r * 1.18f, bh * .92f}, {r * 1.05f, bh * .95f}, {r, bh}}, 28, b, m);
    float z0 = b.z + bh, z1 = b.z + h - ch; const int V = 8; uint32_t base = uint32_t(v.size());
    for (int k = 0; k <= V; k++) {
        float t = float(k) / V, rr = mixf(r, rt, t < .33f ? 0 : (t - .33f) / .67f * (t - .33f) / .67f * .4f + (t - .33f) / .67f * .6f), z = mixf(z0, z1, t);
        for (int s = 0; s <= S; s++) {
            float a = 2 * PI * s / S, d = 0, sl = 0;
            if (fl) { float f = std::fmod(a * F / (2 * PI), 1.f); float q = (f - .5f) / .42f; if (std::fabs(q) < 1) { d = .075f * std::sqrt(1 - q * q); sl = -q * .9f; } if (k == 0 || k == V) d = sl = 0; }
            float R = rr * (1 - d); vec3 n = normalize({std::cos(a) - sl * -std::sin(a) * .8f, std::sin(a) - sl * std::cos(a) * .8f, 0}); vert({b.x + R * std::cos(a), b.y + R * std::sin(a), z}, n, a * r, z, m);
        }
    }
    for (int k = 0; k < V; k++) for (int s = 0; s < S; s++) { uint32_t a = base + k * (S + 1) + s, c = a + S + 1; i.insert(i.end(), {a, a + 1, c + 1, a, c + 1, c}); }
    float zc = z1, aw = r * 1.15f;
    if (order == 0) { lathe({{rt, 0}, {rt * 1.06f, ch * .1f}, {rt, ch * .18f}, {rt, ch * .4f}, {rt * 1.25f, ch * .62f}, {rt * 1.3f, ch * .68f}}, 28, {b.x, b.y, zc}, m); box({b.x - aw, b.y - aw, zc + ch * .68f}, {b.x + aw, b.y + aw, zc + ch}, m); }
    else if (order == 1) {
        lathe({{rt, 0}, {rt * 1.07f, ch * .06f}, {rt, ch * .12f}, {rt * 1.02f, ch * .3f}, {rt * 1.28f, ch * .55f}, {rt * 1.2f, ch * .62f}}, 28, {b.x, b.y, zc}, m);
        for (int f = -1; f <= 1; f += 2) for (int s = -1; s <= 1; s += 2) {      // volutes, front and back
            vec3 c{b.x + s * rt * 1.05f, b.y + f * rt * .98f, zc + ch * .38f}; std::vector<vec3> sp; for (int k = 0; k <= 40; k++) { float a = k / 40.f * 2 * PI * 2.4f, R = rt * .5f * std::exp(-a * .13f); sp.push_back({c.x - s * R * std::sin(a), c.y + f * (.02f + .03f * k / 40), c.z + R * std::cos(a)}); }
            tube(sp, rt * .055f, 5, m); cyl({c.x, c.y - f * rt * 1.9f * .5f, c.z}, {c.x, c.y + f * .015f, c.z}, rt * .44f, rt * .46f, 20, m); cyl({c.x, c.y, c.z}, {c.x, c.y + f * .07f, c.z}, rt * .1f, rt * .08f, 10, m);
        }
        box({b.x - aw, b.y - rt * 1.02f, zc + ch * .6f}, {b.x + aw, b.y + rt * 1.02f, zc + ch * .8f}, m); box({b.x - aw * 1.05f, b.y - aw * 1.05f, zc + ch * .8f}, {b.x + aw * 1.05f, b.y + aw * 1.05f, zc + ch}, m);
    } else {
        lathe({{rt, 0}, {rt * 1.08f, ch * .03f}, {rt, ch * .06f}, {rt * .98f, ch * .5f}, {rt * 1.12f, ch * .8f}, {rt * 1.3f, ch * .88f}}, 28, {b.x, b.y, zc}, m);
        for (int t = 0; t < 2; t++) for (int k = 0; k < 8; k++) {                   // acanthus tiers
            float a = (k + t * .5f) * PI / 4, h0 = ch * (t ? .06f : .04f), h1 = ch * (t ? .66f : .38f), hw = rt * .33f; vec3 d{std::cos(a), std::sin(a), 0}, s{-d.y, d.x, 0}; vec3 pv[2]; const int L = 6;
            for (int q = 0; q <= L; q++) { float u = float(q) / L, o = rt * (1.02f + .06f * u + .34f * u * u * u * u), z = mixf(h0, h1, u) - (u > .85f ? ch * .05f : 0), W = hw * (1 - .55f * u * u); vec3 c = vec3{b.x, b.y, zc + z} + d * o; vec3 l = c - s * W, rgt = c + s * W; if (q) { quad(pv[0], pv[1], rgt, l, m); quad(pv[1], pv[0], l, rgt, m); } pv[0] = l; pv[1] = rgt; }
        }
        for (int k = 0; k < 4; k++) { float a = PI / 4 + k * PI / 2; vec3 c{b.x + rt * 1.42f * std::cos(a), b.y + rt * 1.42f * std::sin(a), zc + ch * .76f}; sphere(c, {rt * .2f, rt * .2f, rt * .2f}, 8, m); }
        box({b.x - aw * 1.1f, b.y - aw * 1.1f, zc + ch * .88f}, {b.x + aw * 1.1f, b.y + aw * 1.1f, zc + ch}, m);
    }
}
void MeshBuilder::balustrade(vec3 a, vec3 b, float h, Mat m, float pier) {
    vec3 d = b - a; float L = length(vec3{d.x, d.y, 0}); if (L < .2f) return; vec3 t = d * (1 / L), s = normalize(cross({0, 0, 1}, vec3{d.x, d.y, 0})); float w = h * .17f;
    auto rail = [&](float z0, float z1, float hw) { vec3 A = a - s * hw + vec3{0, 0, z0}, B = b - s * hw + vec3{0, 0, z0}, C = b + s * hw + vec3{0, 0, z0}, D = a + s * hw + vec3{0, 0, z0}; vec3 u{0, 0, z1 - z0}; quad(A, B, B + u, A + u, m); quad(C, D, D + u, C + u, m); quad(A + u, B + u, C + u, D + u, m); quad(D, C, B, A, m); quad(D, A, A + u, D + u, m); quad(B, C, C + u, B + u, m); };
    rail(0, h * .14f, w); rail(h * .84f, h, w * 1.1f); int n = std::max(1, int(L / (h * .26f))); float r = h * .085f, bz = h * .14f, bh = h * .7f;
    for (int k = 0; k < n; k++) { vec3 c = a + t * ((k + .5f) * L / n) + vec3{0, 0, bz}; lathe({{r * .9f, 0}, {r * .9f, bh * .08f}, {r * .55f, bh * .14f}, {r * 1.05f, bh * .34f}, {r * .95f, bh * .46f}, {r * .5f, bh * .8f}, {r * .85f, bh * .9f}, {r * .85f, bh}}, 8, c, m); }
}
void MeshBuilder::railing(const std::vector<vec3>& p, float h, Mat m, float post, int bars) {      // tube rail with rounded bends on tube posts in flanges (railkit.h has the finer kinds)
    using namespace rk; if (p.size() < 2) return; auto up = [&](float z) { std::vector<vec3> q; for (auto& a : p) q.push_back(a + vec3{0, 0, z}); return fillet(q, .07f, 4); };
    rk::sweep(*this, up(h), rk::tube(.021f, 10), m); rk::sweep(*this, up(bars ? h * .12f : h * .5f), rk::tube(.0135f, 7), m);
    for (size_t k = 0; k + 1 < p.size(); k++) { vec3 a = p[k], b = p[k + 1]; float L = length(b - a); int n = std::max(1, int(L / post + .5f));
        for (int q = k ? 1 : 0; q <= n; q++) { vec3 c = mix(a, b, float(q) / n); rk::sweep(*this, {c - vec3{0, 0, .02f}, c + vec3{0, 0, h - .008f}}, rk::tube(.019f, 9), m, 0); foot(*this, c, .042f, m, 1); }
        if (bars) { int B = int(L / .13f); for (int q = 1; q < B; q++) { vec3 c = mix(a, b, float(q) / B); rk::sweep(*this, {c + vec3{0, 0, h * .12f}, c + vec3{0, 0, h - .01f}}, bar(.014f, .014f, .002f, 0), m, 0); } } }
}
void ribbon(MeshBuilder& b, const std::vector<vec3>& p, float w, Mat m) { for (size_t k = 0; k + 1 < p.size(); k++) { vec3 s = normalize(cross(p[k + 1] - p[k], {0, 0, 1})) * (w / 2); b.quad(p[k] - s, p[k] + s, p[k + 1] + s, p[k + 1] - s, m); } }
vec3 instXf(const Inst& i, const Vtx& v) {
    const bool lies = i.hw > 50; /* on a slope, see gbuffer.vert */ const float hw = lies ? 0 : i.hw, hh = lies ? 0 : i.hh; float ax = v.u, ay = v.v, cy = (v.ex[0] - 128) / 127.f; vec3 p{v.p.x * i.scale + ax * hw, v.p.y * i.scale, v.p.z * i.scale + ay * hh + cy * hw}; if (lies) p.z += p.x * (i.hw - 100) + p.y * i.hh; float c = std::cos(i.yaw), s = std::sin(i.yaw); return {i.p.x + p.x * c - p.y * s, i.p.y + p.x * s + p.y * c, i.p.z + p.z};
}
vec3 instN(const Inst& i, const Vtx& v) { vec3 n = unpackN(v.n); float c = std::cos(i.yaw), s = std::sin(i.yaw); return {n.x * c - n.y * s, n.x * s + n.y * c, n.z}; }
void World::put(int id, vec3 p, float yaw, float hw, float hh, Tint t, float scale, float seed, int e0, int e1) {
    if (id < 0 || size_t(id) >= inst.size()) { static bool said = false; if (!said) fprintf(stderr, "put: no such model (%d) near %.0f %.0f\n", id, p.x, p.y); said = true; return; }      // a missing model must not end the program
    Inst n; n.p = p; n.yaw = yaw; n.hw = hw; n.hh = hh; n.scale = scale; n.seed = seed < 0 ? rng.f() : seed; n.c[0] = t.r; n.c[1] = t.g; n.c[2] = t.b; n.c[3] = 255; n.ex[0] = uint8_t(e0); n.ex[1] = uint8_t(e1); n.ex[2] = n.ex[3] = 0; inst[id].push_back(n);
}
