#include "lookalike.h"
#ifndef __EMSCRIPTEN__
#include "meshoptimizer/meshoptimizer.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <unordered_map>
namespace {
struct Key { size_t operator()(const std::array<int32_t, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } };
std::array<int32_t, 3> spot(vec3 p) { return {int32_t(std::lround(p.x * 1024)), int32_t(std::lround(p.y * 1024)), int32_t(std::lround(p.z * 1024))}; }
// the numbers of the places at which the corners stand
std::vector<uint32_t> places(const std::vector<Vtx>& v, size_t& n) { std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> at; at.reserve(v.size()); std::vector<uint32_t> o(v.size()); for (size_t k = 0; k < v.size(); k++) o[k] = at.emplace(spot(v[k].p), uint32_t(at.size())).first->second; n = at.size(); return o; }
// A picture without perspective: which triangle each pixel shows. Of faces within 3 mm the one drawn last wins, as it does far off
struct Side {
    vec3 r, u, d; vec2 o; float k = 1; int W = 0, H = 0; std::vector<float> z; std::vector<int32_t> id;
    void look(const std::vector<Vtx>& v, const std::vector<uint32_t>& i, vec3 dir, float px, vec2 jit) {
        d = normalize(dir); r = normalize(cross(d, std::fabs(d.z) > .95f ? vec3{0, 1, 0} : vec3{0, 0, 1})); u = cross(r, d); k = 1 / px; vec2 lo{1e9f, 1e9f}, hi{-1e9f, -1e9f}; for (uint32_t q : i) { const vec2 s{dot(v[q].p, r), dot(v[q].p, u)}; lo = {std::min(lo.x, s.x), std::min(lo.y, s.y)}; hi = {std::max(hi.x, s.x), std::max(hi.y, s.y)}; }
        o = {lo.x - (2 + jit.x) * px, lo.y - (2 + jit.y) * px}; W = int((hi.x - o.x) * k) + 4; H = int((hi.y - o.y) * k) + 4; }
    void draw(const std::vector<Vtx>& v, const std::vector<uint32_t>& i) {
        z.assign(size_t(W) * size_t(H), 1e9f); id.assign(z.size(), -1); for (size_t t = 0; t + 2 < i.size(); t += 3) {
            vec3 s[3]; for (int e = 0; e < 3; e++) { const vec3 p = v[i[t + size_t(e)]].p; s[e] = {(dot(p, r) - o.x) * k, (dot(p, u) - o.y) * k, dot(p, d)}; }
            const float det = (s[1].x - s[0].x) * (s[2].y - s[0].y) - (s[2].x - s[0].x) * (s[1].y - s[0].y); if (std::fabs(det) < 1e-6f) continue; const float inv = 1 / det; const int y0 = std::max(0, int(std::ceil(std::min({s[0].y, s[1].y, s[2].y}) - .5f))), y1 = std::min(H - 1, int(std::floor(std::max({s[0].y, s[1].y, s[2].y}) - .5f)));
            for (int y = y0; y <= y1; y++) {      // the span of each row, cut out by the three sides
                const float Y = float(y) + .5f; float a = 1e9f, b = -1e9f; for (int e = 0; e < 3; e++) { const vec3 &p = s[e], &q = s[(e + 1) % 3]; if ((p.y <= Y) == (q.y <= Y)) continue; const float x = p.x + (q.x - p.x) * (Y - p.y) / (q.y - p.y); a = std::min(a, x); b = std::max(b, x); }
                const int x0 = std::max(0, int(std::ceil(a - .5f))), x1 = std::min(W - 1, int(std::ceil(b - .5f)) - 1); if (x0 > x1) continue; const float py = Y - s[0].y, du = (s[2].y - s[0].y) * inv, dv = -(s[1].y - s[0].y) * inv, dz = (s[1].z - s[0].z) * du + (s[2].z - s[0].z) * dv; float px0 = float(x0) + .5f - s[0].x; float zz = s[0].z + (s[1].z - s[0].z) * (px0 * du - (s[2].x - s[0].x) * py * inv) + (s[2].z - s[0].z) * (px0 * dv + (s[1].x - s[0].x) * py * inv);
                size_t q = size_t(y) * size_t(W) + size_t(x0); for (int x = x0; x <= x1; x++, q++, zz += dz) if (zz < z[q] + .003f) z[q] = zz, id[q] = int32_t(t / 3); } } }
};
vec3 sideOf(int k, int n) {      // the way one looks: round the thing by the golden angle, mostly from the ground, sometimes from above
    static const float UP[6] = {.02f, .35f, -.25f, .12f, .62f, -.8f}; const float a = float(k) * 2.39996f + .4f + float(n) * .37f, e = UP[k % 6], c = std::sqrt(1 - e * e); return {std::cos(a) * c, std::sin(a) * c, e}; }
// Colour and slope of a face as light makes them: two suns and the paint, as the eye takes brightness
struct Look { float a, b, c; };
Look lookOf(const Vtx& v, vec3 n) {
    const MatDef& m = kMat[v.mat]; const float R = m.r * v.c[0], G = m.g * v.c[1], B = m.b * v.c[2], l = (R * .35f + G * .5f + B * .15f) / 255; auto lit = [&](vec3 s) { return std::pow(std::max(0.f, l * (.30f + .70f * std::max(0.f, dot(n, s)))), .45f); }; return {lit({.48f, .60f, .64f}), lit({-.55f, -.62f, .56f}), .45f * std::pow(std::max(R / 255, 0.f), .45f) - .45f * std::pow(std::max(B / 255, 0.f), .45f)}; }
}
void Lookalike::weld() {
    if (i.empty()) return; std::vector<uint32_t> map(v.size()); meshopt_Stream st[3] = {{v.data(), sizeof(Vtx), sizeof(Vtx)}, {hold.data(), 1, 1}, {e.data(), 8, 8}}; const size_t n = meshopt_generateVertexRemapMulti(map.data(), i.data(), i.size(), v.size(), st, e.empty() ? 2 : 3); std::vector<Vtx> v2(n); std::vector<uint8_t> h2(n); std::vector<uint64_t> e2(e.empty() ? 0 : n);
    for (size_t k = 0; k < v.size(); k++) if (map[k] != ~0u) { v2[map[k]] = v[k]; h2[map[k]] = hold[k]; if (!e.empty()) e2[map[k]] = e[k]; } for (auto& q : i) q = map[q]; v.swap(v2); hold.swap(h2); e.swap(e2);
}
size_t Lookalike::seen(float px, int sides) {
    std::vector<uint8_t> on(i.size() / 3, 0); Side s; for (int k = 0; k < sides; k++) { s.look(v, i, sideOf(k, 0), px, {std::fmod(float(k) * .618f, 1.f), std::fmod(float(k) * .414f, 1.f)}); s.draw(v, i); for (int32_t t : s.id) if (t >= 0) on[size_t(t)] = 1; }
    size_t n = 0; for (size_t t = 0; t < on.size(); t++) if (on[t]) { for (size_t e1 = 0; e1 < 3; e1++) i[n + e1] = i[t * 3 + e1]; n += 3; } const size_t gone = i.size() / 3 - n / 3; i.resize(n); return gone;
}
// Corners at the two ends of a side shorter than `most` become one: the one that stands out farthest stays, so that nothing sinks into what lies behind it. All that met before still meets. Slope, colour and picture stay with their face.
static void fold(std::vector<Vtx>& v, std::vector<uint32_t>& i, const std::vector<uint32_t>& at, size_t n, const std::vector<uint8_t>& held, float most) {
    std::vector<vec3> p(n), out(n, vec3{0, 0, 0}); std::vector<float> worth(n, 0); std::vector<std::pair<uint32_t, uint32_t>> side; for (size_t t = 0; t < i.size(); t += 3) { const vec3 a = v[i[t]].p, b = v[i[t + 1]].p, c = v[i[t + 2]].p; const float area = length(cross(b - a, c - a)); for (size_t e = 0; e < 3; e++) { const uint32_t x = at[i[t + e]], y = at[i[t + (e + 1) % 3]]; const vec3 q = v[i[t + e]].p; p[x] = q; out[x] += unpackN(v[i[t + e]].n) * std::sqrt(area); const float l = length(v[i[t + (e + 1) % 3]].p - q); worth[x] = std::max(worth[x], l); worth[y] = std::max(worth[y], l); if (l < most && x != y) side.push_back({x, y}), side.push_back({y, x}); } }
    if (side.empty()) return; std::sort(side.begin(), side.end()); side.erase(std::unique(side.begin(), side.end()), side.end()); std::vector<uint32_t> first(n + 1, 0); for (auto& s : side) first[s.first + 1]++; for (size_t k = 0; k < n; k++) first[k + 1] += first[k];
    std::vector<float> stands(n, 0); for (size_t k = 0; k < n; k++) out[k] = normalize(out[k]); for (auto& s : side) stands[s.first] += dot(out[s.first], p[s.first] - p[s.second]); std::vector<uint32_t> o; for (size_t k = 0; k < n; k++) if (first[k + 1] > first[k]) o.push_back(uint32_t(k)); std::sort(o.begin(), o.end(), [&](uint32_t a, uint32_t b) { return held[a] != held[b] ? held[a] > held[b] : std::fabs(stands[a] - stands[b]) > .002f ? stands[a] > stands[b] : worth[a] != worth[b] ? worth[a] > worth[b] : a < b; });
    std::vector<uint32_t> rep(n); for (size_t k = 0; k < n; k++) rep[k] = uint32_t(k); std::vector<uint8_t> done(n, 0), bears(n, 0);
    for (uint32_t a : o) { done[a] = 1; if (held[a]) { bears[a] = 1; continue; } float best = most; uint32_t to = a; for (uint32_t k = first[a]; k < first[a + 1]; k++) { const uint32_t b = side[k].second; if (!done[b]) continue; const uint32_t q = rep[b]; if (held[q] > 1) continue; const float l = length(p[q] - p[a]); if (l < best) best = l, to = q; } rep[a] = to; bears[to] = 1; }
    for (uint32_t& q : i) { const uint32_t a = at[q], b = rep[a]; if (a != b) v[q].p = p[b]; }
    size_t m = 0; for (size_t t = 0; t < i.size(); t += 3) { const uint32_t a = rep[at[i[t]]], b = rep[at[i[t + 1]]], c = rep[at[i[t + 2]]]; if (a == b || b == c || a == c) continue; for (size_t e = 0; e < 3; e++) i[m + e] = i[t + e]; m += 3; } i.resize(m);
}
Lookalike Lookalike::make(float px, int rounds, const Lookalike* from) const {
    if (!from) from = this; if (from->i.size() < 36) return *from; const float half = px * .5f; size_t n = 0; const std::vector<uint32_t> at = places(v, n); std::vector<uint8_t> held(n, 0); for (size_t k = 0; k < v.size(); k++) if (hold[k]) held[at[k]] = 1;
    {   // loose bars thinner than a pixel would vanish as one: they stay
        std::vector<uint32_t> up(n); for (size_t k = 0; k < n; k++) up[k] = uint32_t(k); auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; }; for (size_t t = 0; t < i.size(); t += 3) { up[root(at[i[t]])] = root(at[i[t + 1]]); up[root(at[i[t]])] = root(at[i[t + 2]]); }
        std::vector<vec3> lo(n, vec3{1e9f, 1e9f, 1e9f}), hi(n, vec3{-1e9f, -1e9f, -1e9f}); for (uint32_t q : i) { const uint32_t r = root(at[q]); lo[r] = vmin(lo[r], v[q].p); hi[r] = vmax(hi[r], v[q].p); } for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); const vec3 e1 = hi[r] - lo[r]; float s[3] = {e1.x, e1.y, e1.z}; std::sort(s, s + 3); if (s[2] > 4 * half && s[1] < 1.6f * half) held[k] = 2; } }
    std::vector<vec3> slope(v.size()); for (size_t k = 0; k < v.size(); k++) slope[k] = unpackN(v[k].n);
    Lookalike o; Side A, B; std::vector<Look> la, lb; struct Paint { Look a, b; vec3 n; }; auto prepare = [](const Lookalike& m, std::vector<Paint>& f) { f.resize(m.i.size() / 3); for (size_t t = 0; t < f.size(); t++) { const Vtx& c = m.v[m.i[t * 3 + 2]]; vec3 n{0, 0, 0}; for (size_t e1 = 0; e1 < 3; e1++) n += unpackN(m.v[m.i[t * 3 + e1]].n); n = normalize(n); Look L[2] = {{0, 0, 0}, {0, 0, 0}}; for (size_t e1 = 0; e1 < 3; e1++) { Vtx q = m.v[m.i[t * 3 + e1]]; if (e1 && !memcmp(q.c, m.v[m.i[t * 3]].c, 3)) { q = m.v[m.i[t * 3]]; } q.mat = c.mat; for (int j = 0; j < 2; j++) { const Look x = lookOf(q, j ? n * -1.f : n); L[j].a += x.a / 3; L[j].b += x.b / 3; L[j].c += x.c / 3; } } f[t] = {L[0], L[1], n}; } };
    auto paint = [](const Side& s, const std::vector<Paint>& f, std::vector<Look>& face) { face.resize(f.size() + 1); face[0] = {0, 1, 0}; /* nothing there */ for (size_t t = 0; t < f.size(); t++) face[t + 1] = dot(f[t].n, s.d) > 0 ? f[t].b : f[t].a; }; std::vector<Paint> fa, fb; prepare(*this, fa);
    std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> of; for (size_t k = 0; k < v.size(); k++) of.emplace(spot(v[k].p), at[k]); static const bool tell = getenv("FARTELL") != nullptr; std::vector<uint32_t> oat(from->v.size()); for (size_t k = 0; k < oat.size(); k++) { auto f = of.find(spot(from->v[k].p)); if (f == of.end()) return *from; oat[k] = f->second; }
    for (int round = 0; round < rounds; round++) {
        o = *from; fold(o.v, o.i, oat, n, held, half); if (o.i.empty()) return *from; for (size_t k = 0; k < o.v.size(); k++) o.hold[k] = held[oat[k]] ? 1 : 0; o.weld();
        { std::vector<float> val(o.v.size() * 8); for (size_t k = 0; k < o.v.size(); k++) { const Vtx& q = o.v[k]; const vec3 s = unpackN(q.n); const float f[8] = {s.x, s.y, s.z, q.u, q.v, q.c[0] / 255.f, q.c[1] / 255.f, q.c[2] / 255.f}; memcpy(&val[k * 8], f, 32); } const float W[8] = {half, half, half, .3f, .3f, 3 * half, 3 * half, 3 * half}; std::vector<uint32_t> t(o.i.size()); t.resize(meshopt_simplifyWithAttributes(t.data(), o.i.data(), o.i.size(), &o.v[0].p.x, o.v.size(), sizeof(Vtx), val.data(), 32, W, 8, o.hold.data(), 0, half * .7f, meshopt_SimplifyErrorAbsolute, nullptr)); o.i.swap(t); }
        std::vector<uint8_t> there(n, 0), next(n, 0); for (uint32_t q : o.i) if (auto f = of.find(spot(o.v[q].p)); f != of.end()) there[f->second] = 1;
        // beside the full one, two samples to a pixel each way; a pixel may show what the full one shows within half a pixel of it, and the other way round
        prepare(o, fb); size_t all = 0, bad = 0; const int SIDES = 10; for (int k = 0; k < SIDES; k++) {
            A.look(v, i, sideOf(k + round * SIDES, round), half, {std::fmod(float(k) * .618f, 1.f), std::fmod(float(k) * .414f, 1.f)}); A.draw(v, i); B.r = A.r; B.u = A.u; B.d = A.d; B.o = A.o; B.k = A.k; B.W = A.W; B.H = A.H; B.draw(o.v, o.i); paint(A, fa, la); paint(B, fb, lb); const int W = A.W, H = A.H; const size_t w = size_t(W);
            static const float TOL = getenv("TOL") ? float(atof(getenv("TOL"))) : .09f; auto near = [&](const Look& a, const Look& b) { return std::fabs(a.a - b.a) < TOL && std::fabs(a.b - b.b) < TOL && std::fabs(a.c - b.c) < TOL; };
            auto box = [](const std::vector<Look>& L, const std::vector<int32_t>& id, size_t q, size_t w) { const Look &a = L[size_t(id[q] + 1)], &b = L[size_t(id[q + 1] + 1)], &c = L[size_t(id[q + w] + 1)], &d = L[size_t(id[q + w + 1] + 1)]; return Look{(a.a + b.a + c.a + d.a) * .25f, (a.b + b.b + c.b + d.b) * .25f, (a.c + b.c + c.c + d.c) * .25f}; };
            auto within = [&](const std::vector<Look>& L, const std::vector<int32_t>& id, size_t q, const Look& x) { Look lo{9, 9, 9}, hi{-9, -9, -9}; for (int y1 = -1; y1 < 2; y1++) for (int x1 = -1; x1 < 2; x1++) { const Look s = box(L, id, size_t(std::ptrdiff_t(q) + y1 * W + x1), w); lo = {std::min(lo.a, s.a), std::min(lo.b, s.b), std::min(lo.c, s.c)}; hi = {std::max(hi.a, s.a), std::max(hi.b, s.b), std::max(hi.c, s.c)}; } return x.a > lo.a - TOL && x.a < hi.a + TOL && x.b > lo.b - TOL && x.b < hi.b + TOL && x.c > lo.c - TOL && x.c < hi.c + TOL; };
            auto hold1 = [&](size_t q) {      // of the corners that have moved the one nearest to the fault stays where it was
                bad++; const int x = int(q % w), y = int(q / w); const vec2 P{A.o.x + (float(x) + 1) * half, A.o.y + (float(y) + 1) * half}; float best = 1e9f; uint32_t to = ~0u; for (int y1 = -1; y1 < 3; y1++) for (int x1 = -1; x1 < 3; x1++) { const size_t j = size_t(std::ptrdiff_t(q) + y1 * W + x1); if (A.id[j] >= 0) for (size_t e1 = 0; e1 < 3; e1++) { const uint32_t c = i[size_t(A.id[j]) * 3 + e1]; if (there[at[c]] || held[at[c]]) continue; const float l = length(vec2{dot(v[c].p, A.r), dot(v[c].p, A.u)} - P); if (l < best) best = l, to = at[c]; } } if (to != ~0u) next[to] = 1; };
            for (int y = 2; y < H - 4; y++) {      // where two samples lie on faces that look alike nothing more is asked; else the pixels round them are
                int32_t pa = -2, pb = -2; bool good = true; size_t q = size_t(y) * w + 2; for (int x = 2; x < W - 4; x++, q++) {
                    const int32_t a = A.id[q], b = B.id[q]; if (a != pa || b != pb) pa = a, pb = b, good = near(la[size_t(a + 1)], lb[size_t(b + 1)]); if (a < 0 && b < 0) continue; all++;
                    if (!good) { for (size_t j : {q, q - 1, q - w, q - w - 1}) { const Look s = box(la, A.id, j, w), t = box(lb, B.id, j, w); if (!near(s, t) && !(within(la, A.id, j, t) && within(lb, B.id, j, s))) { hold1(j); break; } } continue; }
                    if ((x | y) & 3 || a < 0 || b < 0) continue;      // the picture on the face must lie where it lay, to a pixel and a half
                    const uint32_t *f = &i[size_t(a) * 3], *g = &o.i[size_t(b) * 3]; if (v[f[2]].mat != o.v[g[2]].mat || dot(slope[f[2]], unpackN(o.v[g[2]].n)) < .95f) continue; const vec2 P{A.o.x + (float(x) + .5f) * half, A.o.y + (float(y) + .5f) * half};
                    auto uv = [&](const Vtx& a1, const Vtx& b1, const Vtx& c1) { const vec2 s0 = vec2{dot(a1.p, A.r), dot(a1.p, A.u)} - P, s1 = vec2{dot(b1.p, A.r), dot(b1.p, A.u)} - P, s2 = vec2{dot(c1.p, A.r), dot(c1.p, A.u)} - P; const float D = cross(s1 - s0, s2 - s0); if (std::fabs(D) < half * half * .5f) return vec2{1e9f, 0}; const float t1 = cross(vec2{0, 0} - s0, s2 - s0) / D, t2 = cross(s1 - s0, vec2{0, 0} - s0) / D; return vec2{a1.u + (b1.u - a1.u) * t1 + (c1.u - a1.u) * t2, a1.v + (b1.v - a1.v) * t1 + (c1.v - a1.v) * t2}; };
                    const vec2 s = uv(v[f[0]], v[f[1]], v[f[2]]), t = uv(o.v[g[0]], o.v[g[1]], o.v[g[2]]); if (s.x < 1e8f && t.x < 1e8f && length(s - t) > 3 * px && length(s - t) < 40 * px) hold1(q); } } }
        o.off = all ? float(double(bad) / double(all)) : 0; if (!bad) break;
        size_t more = 0; for (size_t k = 0; k < n; k++) if (next[k] && !held[k]) held[k] = 1, more++; if (tell) fprintf(stderr, "    round %d: %zu triangles, %zu of %zu pixels off, %zu corners more held\n", round, o.i.size() / 3, bad, all, more); if (!more) break;
    }
    std::fill(o.hold.begin(), o.hold.end(), uint8_t(0)); return o;
}
#endif
