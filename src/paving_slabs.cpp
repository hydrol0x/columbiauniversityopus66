// The poured slabs of the walks, terraces and sidewalks. tools/paving.py lays them (assets/world/paving.bin: every slab as a polygon whose sides are marked where they are joints);
// here they become cells of half a metre that hold up to two joints as straight lines and the tones of the slabs between them (slabHere() in shaders/paving.glsl). The cells stand in
// tiles below the map of the brick walks, in the same texture, with a table of the tiles before them.
#include "world.h"
#include "core.h"
#include "lowkerbs.h"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <functional>
#include <unordered_map>
namespace {
struct Slab { std::vector<vec2> p; std::vector<uint8_t> joint; vec2 lo, hi; uint8_t tone; };
struct Line { float th, o, len, pos, neg; vec2 d, n; bool cross, open; };
// the lines and stops of each cell are worked out below; kind says how they meet: 0 none, 1 one line, 2 two crossing, 3 the second only on the + side of the first, 4 only on the - side, 5 and 6 one line bent where the two meet (the greater or the lesser of the two distances), 7 nothing laid here, or, with a number in the second word, a cell in sixteen parts
const float TX0 = -760, TY0 = -1320, CS = .5f; const int TW = 195, TH = 315, TC = 16;      // as in shaders/paving.glsl
bool inside(const Slab& s, vec2 q) { bool in = false; for (size_t i = 0, j = s.p.size() - 1; i < s.p.size(); j = i++) if ((s.p[i].y > q.y) != (s.p[j].y > q.y) && q.x < (s.p[j].x - s.p[i].x) * (q.y - s.p[i].y) / (s.p[j].y - s.p[i].y) + s.p[i].x) in = !in; return in; }
bool clip(vec2& a, vec2& b, vec2 c, float h) {      // to the square of half side h round c
    float t0 = 0, t1 = 1; vec2 d = b - a; const float p[4] = {-d.x, d.x, -d.y, d.y}, q[4] = {a.x - c.x + h, c.x + h - a.x, a.y - c.y + h, c.y + h - a.y};
    for (int k = 0; k < 4; k++) { if (std::fabs(p[k]) < 1e-9f) { if (q[k] < 0) return false; continue; } float r = q[k] / p[k]; if (p[k] < 0) t0 = std::max(t0, r); else t1 = std::min(t1, r); } if (t0 >= t1) return false; vec2 a0 = a; a = a0 + d * t0; b = a0 + d * t1; return true;
}
// a curve crosses a cell in several short chords: they become two that share the bend between them, or one where another joint needs the second place
void refit(std::vector<Line>& ln, vec2 c) {
    if (ln.size() < 3) return; auto E = [&](const Line& l, int e) { return c - l.n * l.o + l.d * (e ? l.pos : l.neg); };
    for (size_t k = 0; k < ln.size(); k++) {
        std::vector<vec2> p{E(ln[k], 0), E(ln[k], 1)}; std::vector<uint8_t> in(ln.size(), 0); in[k] = 1; bool cross = ln[k].cross, open = ln[k].open; int m = 1;
        for (bool more = true; more;) { more = false; for (size_t q = 0; q < ln.size(); q++) { if (in[q]) continue; for (int s = 0; s < 4 && !in[q]; s++) { const vec2 at = s < 2 ? p.back() : p.front(), from = s < 2 ? p[p.size() - 2] : p[1], a = E(ln[q], s & 1), b = E(ln[q], !(s & 1)); if (length(a - at) > .004f || dot(normalize(b - a), normalize(at - from)) < .94f) continue; if (s < 2) p.push_back(b); else p.insert(p.begin(), b); in[q] = 1; m++; cross |= ln[q].cross; open |= ln[q].open; more = true; } } }
        if (m < 2) continue; std::vector<Line> out; for (size_t q = 0; q < ln.size(); q++) if (!in[q]) out.push_back(ln[q]); if (out.empty() && m < 3) return;
        std::vector<float> at{0}; for (size_t i = 1; i < p.size(); i++) at.push_back(at.back() + length(p[i] - p[i - 1])); auto on = [&](float s) { size_t i = 1; while (i + 1 < p.size() && at[i] < s) i++; return p[i - 1] + (p[i] - p[i - 1]) * clampf((s - at[i - 1]) / std::max(at[i] - at[i - 1], 1e-6f), 0, 1); };
        const int parts = out.empty() ? 2 : 1; for (int h = 0; h < parts; h++) { const float s0 = at.back() * h / parts, s1 = at.back() * (h + 1) / parts; vec2 a = on(s0), b = on(s1), d = normalize(b - a); float th = std::atan2(d.y, d.x); if (th < 0) th += PI; if (th >= PI - 1e-4f) th = 0; d = {std::cos(th), std::sin(th)}; const vec2 n{-d.y, d.x}; if (parts == 1) { const vec2 mid = on((s0 + s1) / 2); const vec2 sh = n * (dot(mid - a, n) * .5f); a = a + sh; b = b + sh; }
            out.push_back({th, dot(c - a, n), length(b - a), std::max(dot(a - c, d), dot(b - c, d)), std::min(dot(a - c, d), dot(b - c, d)), d, n, cross, open}); }
        ln.swap(out); if (ln.size() < 3) return; k = size_t(-1);
    }
}
// A ramp in the kerb is a pour of its own with a joint to either flare (area_lowkerbs.cpp); the flags round it end at it
void rampSlabs(std::vector<Slab>& S) {
    const auto& R = lowKerbsLaid(); if (R.empty()) return; std::unordered_map<int, std::vector<int>> at; auto key = [](float x, float y) { return (int(std::floor(x / 6)) + 4000) * 8192 + int(std::floor(y / 6)) + 4000; };
    for (size_t k = 0; k < R.size(); k++) for (float x : {-6.f, 0.f, 6.f}) for (float y : {-6.f, 0.f, 6.f}) at[key(R[k].o.x + x, R[k].o.y + y)].push_back(int(k));
    auto box = [](Slab& s) { s.lo = {1e9f, 1e9f}; s.hi = {-1e9f, -1e9f}; for (vec2 p : s.p) { s.lo = {std::min(s.lo.x, p.x), std::min(s.lo.y, p.y)}; s.hi = {std::max(s.hi.x, p.x), std::max(s.hi.y, p.y)}; } };
    auto wide = [](const Slab& s) { float A = 0; for (size_t i = 0; i < s.p.size(); i++) A += cross(s.p[i], s.p[(i + 1) % s.p.size()]); return std::fabs(A) > .006f; };
    std::vector<Slab> out; out.reserve(S.size() + R.size() * 16); std::vector<Slab> todo, next; for (auto& s0 : S) {
        const vec2 c = (s0.lo + s0.hi) * .5f; auto it = at.find(key(c.x, c.y)); if (it == at.end()) { out.push_back(std::move(s0)); continue; } todo.assign(1, s0); for (int k : it->second) { const LowKerb& q = R[size_t(k)]; const float B = q.half + q.flare; const vec2 in = q.in, u{in.y, -in.x}; next.clear();
            for (auto& s : todo) { float a0 = 1e9f, a1 = -1e9f, b0 = 1e9f, b1 = -1e9f; for (vec2 p : s.p) { const float a = dot(p - q.o, in), b = dot(p - q.o, u); a0 = std::min(a0, a); a1 = std::max(a1, a); b0 = std::min(b0, b); b1 = std::max(b1, b); } if (a0 > q.deep - .004f || a1 < -.1f || b0 > B - .004f || b1 < -B + .004f) { next.push_back(s); continue; }
                // cut along the four sides of the ramp: what lies outside stays, with a joint where it touches the ramp
                Slab rest = s; struct Side { vec2 n; float d; }; for (const Side& e : {Side{in, q.deep}, Side{in * -1.f, .1f}, Side{u, B}, Side{u * -1.f, B}}) { Slab off, on; off.tone = on.tone = s.tone; auto h = [&](vec2 p) { return dot(p - q.o, e.n) - e.d; }; const size_t m = rest.p.size(); for (size_t i = 0; i < m; i++) { const vec2 a = rest.p[i], b = rest.p[(i + 1) % m]; const float x = h(a), y = h(b); const uint8_t j = rest.joint[i]; auto give = [&](Slab& t, vec2 p, uint8_t f) { t.p.push_back(p); t.joint.push_back(f); };
                        if (x >= 0) give(off, a, y >= 0 || x > 0 ? j : 0); if (x <= 0) give(on, a, y <= 0 || x < 0 ? j : 0); if (x * y < 0) { const vec2 c2 = a + (b - a) * (x / (x - y)); give(off, c2, x > 0 ? 0 : j); give(on, c2, x < 0 ? 0 : j); } }
                    if (off.p.size() > 2 && wide(off)) { Slab f; f.tone = s.tone; for (size_t i = 0; i < off.p.size(); i++) { const vec2 a = off.p[i], b = off.p[(i + 1) % off.p.size()]; if (std::fabs(h(a)) > .002f || std::fabs(h(b)) > .002f || length(b - a) < .004f) { f.p.push_back(a); f.joint.push_back(off.joint[i]); continue; }      // on the line of this side: a joint only as far as the ramp reaches
                            const vec2 t = std::fabs(dot(e.n, in)) > .5f ? u : in; const float lo = std::fabs(dot(e.n, in)) > .5f ? -B : -.1f, hi = std::fabs(dot(e.n, in)) > .5f ? B : q.deep, ta = dot(a - q.o, t), tb = dot(b - q.o, t); std::vector<float> x{0}; for (float v : ta < tb ? std::array<float, 2>{lo, hi} : std::array<float, 2>{hi, lo}) { const float g = (v - ta) / (tb - ta); if (g > .01f && g < .99f) x.push_back(g); } x.push_back(1); for (size_t w = 0; w + 1 < x.size(); w++) { const float mid = mixf(ta, tb, (x[w] + x[w + 1]) / 2); f.p.push_back(a + (b - a) * x[w]); f.joint.push_back(mid > lo && mid < hi ? uint8_t(1) : off.joint[i]); } }
                        next.push_back(std::move(f)); } rest = std::move(on); if (rest.p.size() < 3) break; } }
            todo.swap(next); }
        for (auto& s : todo) { box(s); out.push_back(std::move(s)); } }
    for (auto& q : R) { const float a = q.half, B = a + q.flare; const vec2 u{q.in.y, -q.in.x}; for (int k = 0; k < 3; k++) { const float t0 = k == 0 ? -a : k == 1 ? a : -B, t1 = k == 0 ? a : k == 1 ? B : -a; Slab s; for (vec2 v : {vec2{-.1f, t0}, vec2{-.1f, t1}, vec2{q.deep, t1}, vec2{q.deep, t0}}) s.p.push_back(q.o + q.in * v.x + u * v.y); s.joint = {0, 1, 1, 1}; const uint32_t h = (uint32_t(int(q.o.x * 100)) * 73856093u ^ uint32_t(int(q.o.y * 100) + k * 977) * 19349663u) * 2654435761u; s.tone = uint8_t(h >> 27); box(s); out.push_back(std::move(s)); } }
    S.swap(out);
}
// Joints that ended in the middle of a slab, where the grids of two streets meet: each is cut on to the far side of its slab, as a mason does with the saw. The list is what tools/slab_check.cpp finds with ENDS=1: end and direction
const float ENDS[][4] = {
#include "slab_ends.inc"
};
void cutOn(std::vector<Slab>& S) {
    std::vector<Slab> more; const int n = int(sizeof ENDS / sizeof *ENDS); for (auto& s : S) for (int k = 0; k < n; k++) { const vec2 p{ENDS[k][0], ENDS[k][1]}, d = normalize(vec2{ENDS[k][2], ENDS[k][3]}), h{-d.y, d.x}, in = p + d * .02f; if (in.x < s.lo.x || in.x > s.hi.x || in.y < s.lo.y || in.y > s.hi.y || !inside(s, in)) continue;
        // the slab in two along the line; only where it is cut once each way
        const size_t m = s.p.size(); std::vector<std::pair<size_t, vec2>> x; for (size_t i = 0; i < m; i++) { const vec2 a = s.p[i], b = s.p[(i + 1) % m]; const float u = dot(a - p, h), v = dot(b - p, h); if ((u > 0) != (v > 0)) x.push_back({i, a + (b - a) * (u / (u - v))}); } if (x.size() != 2) break;
        Slab t[2]; for (int e : {0, 1}) { Slab& q = t[e]; q.tone = s.tone; const size_t i0 = x[size_t(e)].first, i1 = x[size_t(1 - e)].first; auto give = [&](vec2 c, uint8_t j) { if (!q.p.empty() && length(q.p.back() - c) < .002f) { q.joint.back() = j; return; } q.p.push_back(c); q.joint.push_back(j); }; give(x[size_t(e)].second, s.joint[i0]); for (size_t i = (i0 + 1) % m;; i = (i + 1) % m) { give(s.p[i], s.joint[i]); if (i == i1) break; } give(x[size_t(1 - e)].second, 1); q.lo = {1e9f, 1e9f}; q.hi = {-1e9f, -1e9f}; for (vec2 c : q.p) { q.lo = {std::min(q.lo.x, c.x), std::min(q.lo.y, c.y)}; q.hi = {std::max(q.hi.x, c.x), std::max(q.hi.y, c.y)}; } }
        if (t[0].p.size() < 3 || t[1].p.size() < 3) break; s = std::move(t[0]); more.push_back(std::move(t[1])); break; }
    for (auto& s : more) S.push_back(std::move(s));
}
// The drives of the cathedral close (area_closemouth.cpp): flags across their mouths in line with those on both sides, and the walk beside the northern one in two rows. What the table still has there goes.
void closeSlabs(std::vector<Slab>& S) {
    auto lay = [&](const std::vector<std::array<vec2, 2>>& C, int rows, bool ends) {      // from line to line, each cut into rows
        std::vector<vec2> o; for (auto& c : C) o.push_back(c[0]); for (size_t k = C.size(); k--;) o.push_back(C[k][1]); Slab all; all.p = o; S.erase(std::remove_if(S.begin(), S.end(), [&](const Slab& s) { vec2 c{0, 0}; for (vec2 q : s.p) c = c + q * (1.f / float(s.p.size())); return c.x > 141 && c.x < 238 && c.y < -469 && c.y > -565 && inside(all, c); }), S.end());
        for (size_t i = 0; i + 1 < C.size(); i++) for (int j = 0; j < rows; j++) { auto at = [&](size_t a, int b) { return C[a][0] + (C[a][1] - C[a][0]) * (float(b) / float(rows)); }; Slab s; s.p = {at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)}; s.joint = {uint8_t(ends || j > 0), uint8_t(i + 2 < C.size()), uint8_t(ends || j + 1 < rows), uint8_t(i > 0)}; s.lo = s.hi = s.p[0]; for (vec2 q : s.p) { s.lo = {std::min(s.lo.x, q.x), std::min(s.lo.y, q.y)}; s.hi = {std::max(s.hi.x, q.x), std::max(s.hi.y, q.y)}; }
            uint32_t h = uint32_t(i * 73856093) ^ uint32_t(j * 19349663) ^ uint32_t(int(C[0][0].y)); h = (h ^ h >> 15) * 2654435761u; s.tone = uint8_t(h >> 27); S.push_back(std::move(s)); } };
    { std::vector<std::array<vec2, 2>> C; for (float x : {141.28f, 142.72f, 144.16f, 145.74f, 146.3f}) C.push_back({vec2{x, -470.14f - .0585f * (x - 141.3f)}, vec2{x, -479.f - .042f * (x - 141.28f)}}); lay(C, 6, true); }
    lay({{vec2{141.22f, -557.73f}, vec2{141.22f, -563.62f}}, {vec2{142.58f, -557.78f}, vec2{142.69f, -563.64f}}, {vec2{144.02f, -557.84f}, vec2{144.18f, -563.64f}}, {vec2{145.45f, -557.89f}, vec2{145.66f, -563.65f}}, {vec2{146.3f, -557.79f}, vec2{146.3f, -563.66f}}}, 4, true);
    { static const vec3 L[] = {{146.3f, -480.5f, -483.9f}, {150.5f, -480.7f, -484.2f}, {160.f, -481.2f, -484.7f}, {170.f, -482.0f, -485.6f}, {180.f, -483.0f, -486.3f}, {200.f, -485.1f, -488.0f}, {222.f, -486.3f, -489.5f}, {237.7f, -487.f, -490.3f}}; auto y = [&](float x, bool s) { size_t k = 1; while (k + 1 < std::size(L) && L[k].x < x) k++; const float t = (x - L[k - 1].x) / (L[k].x - L[k - 1].x); return s ? mixf(L[k - 1].z, L[k].z, t) : mixf(L[k - 1].y, L[k].y, t); };
      std::vector<std::array<vec2, 2>> C; const int n = 52; for (int k = 0; k <= n; k++) { const float x = mixf(146.3f, 237.7f, float(k) / n), u = std::max(146.3f, x - (k < n ? .28f : 0)); C.push_back({vec2{x, y(x, false)}, vec2{u, y(u, true)}}); } lay(C, 2, false); }
}
bool readSlabs(std::vector<Slab>& S) {
    std::vector<uint8_t> d; if (!readFile(assetPath("assets/world/paving.bin"), d) || d.size() < 8 || memcmp(&d[0], "SLB2", 4)) return false; size_t q = 12; int n, ng; memcpy(&n, &d[4], 4); memcpy(&ng, &d[8], 4); S.reserve(size_t(n) + 70000);
    for (int k = 0; k < n && q + 9 <= d.size(); k++) { int o[2]; memcpy(o, &d[q], 8); int m = d[q + 8]; q += 9; if (q + size_t(m) * 5 > d.size()) return false; Slab s; s.lo = {1e9f, 1e9f}; s.hi = {-1e9f, -1e9f};
        for (int i = 0; i < m; i++, q += 5) { int16_t e[2]; memcpy(e, &d[q], 4); vec2 p{(o[0] + e[0]) * .001f, (o[1] + e[1]) * .001f}; s.p.push_back(p); s.joint.push_back(d[q + 4]); s.lo = {std::min(s.lo.x, p.x), std::min(s.lo.y, p.y)}; s.hi = {std::max(s.hi.x, p.x), std::max(s.hi.y, p.y)}; }
        uint32_t h = uint32_t(o[0] * 73856093) ^ uint32_t(o[1] * 19349663); h = (h ^ h >> 15) * 2654435761u; s.tone = uint8_t(h >> 27); if (m > 2) S.push_back(std::move(s)); }
    // the passage under the Northwest Corner Building is no part of the ground: the bays of the walk before it go on there
    for (int j = 0; j < 3; j++) for (int i = 0; i < (j < 2 ? 5 : 3); i++) { Slab s; const float a = -98.4f + 1.56f * i, b = 184.f + 2.2f * j; s.lo = {a, b}; s.hi = {a + 1.56f, j < 2 ? b + 2.2f : 191.6f}; s.p = {s.lo, {s.hi.x, b}, s.hi, {a, s.hi.y}}; s.joint = {1, uint8_t(i < 4), uint8_t(j < 2), uint8_t(i > 0)}; s.tone = uint8_t((i * 11 + j * 7) & 31); S.push_back(std::move(s)); }
    // whole flags of the sidewalks: runs along the rows of a block's grid. Two by three flags are poured together and share the upper bits of the tone; every fourth joint is an open one
    for (int k = 0; k < ng && q + 24 <= d.size(); k++) { float g[5]; int nr; memcpy(g, &d[q], 20); memcpy(&nr, &d[q + 20], 4); q += 24; const vec2 u = vec2{std::cos(g[2]), std::sin(g[2])} * g[3], v = vec2{-std::sin(g[2]), std::cos(g[2])} * g[4], o{g[0], g[1]};
        for (int i = 0; i < nr && q + 6 <= d.size(); i++, q += 6) { int16_t e[3]; memcpy(e, &d[q], 6); for (int x = 0; x < e[2]; x++) { const int a = e[0] + x, b = e[1]; auto at = [&](int i, int j) { return o + u * float(i) + v * float(j); }; auto open = [](int i) { return uint8_t((i & 3) == 0 ? 2 : 1); }; Slab s; s.p = {at(a, b), at(a + 1, b), at(a + 1, b + 1), at(a, b + 1)}; s.joint = {open(b), open(a + 1), open(b + 1), open(a)};
            s.lo = s.hi = s.p[0]; for (auto& c : s.p) { s.lo = {std::min(s.lo.x, c.x), std::min(s.lo.y, c.y)}; s.hi = {std::max(s.hi.x, c.x), std::max(s.hi.y, c.y)}; }
            auto hash = [&](int i, int j) { uint32_t h = uint32_t(i * 73856093) ^ uint32_t(j * 19349663) ^ uint32_t(k * 83492791); h = (h ^ h >> 15) * 2654435761u; return h ^ h >> 13; }; const int row = b >= 0 ? b / 3 : (b - 2) / 3; s.tone = uint8_t((hash((a + (row & 1)) >> 1, row + 9000) >> 29) << 2 | hash(a, b) >> 30); S.push_back(std::move(s)); } } }
    closeSlabs(S); rampSlabs(S); cutOn(S); return true;
}
}
// Sidewalk laid while the world is built (the strip before Lerner Hall along 114th Street, 2.8 m deep) is not in tools/paving.py's table: the tones there followed another grid, and where the two met a tone
// changed without a joint. From every open side of a slab the pavement is followed outward: up to .8 m more belong to the slab itself, up to 3.2 m are filled with rows of their own, beyond that a joint is drawn.
static void onward(std::vector<Slab>& S, const World& w) {
    auto it = w.ground.find("sidewalk"); if (it == w.ground.end() || S.empty()) return; const float G = 2; const int GW = int(TW * TC * CS / G) + 1, GH = int(TH * TC * CS / G) + 1; auto cx = [&](float x) { return std::clamp(int((x - TX0) / G), 0, GW - 1); }; auto cy = [&](float y) { return std::clamp(int((y - TY0) / G), 0, GH - 1); };
    std::vector<std::vector<int>> gt(size_t(GW) * GH), gs(size_t(GW) * GH); auto put = [&](std::vector<std::vector<int>>& g, vec2 lo, vec2 hi, int k) { for (int j = cy(lo.y); j <= cy(hi.y); j++) for (int i = cx(lo.x); i <= cx(hi.x); i++) g[size_t(j) * GW + i].push_back(k); };
    for (size_t k = 0; k < S.size(); k++) put(gs, S[k].lo, S[k].hi, int(k));
    const auto& T = it->second; for (size_t k = 0; k < T.size(); k++) { auto& t = T[k]; const vec2 lo{std::min({t.a.x, t.b.x, t.c.x}), std::min({t.a.y, t.b.y, t.c.y})}, hi{std::max({t.a.x, t.b.x, t.c.x}), std::max({t.a.y, t.b.y, t.c.y})}; if (hi.x > TX0 && hi.y > TY0 && lo.x < TX0 + GW * G && lo.y < TY0 + GH * G) put(gt, lo, hi, int(k)); }
    auto open = [&](vec2 q) { const size_t c = size_t(cy(q.y)) * GW + cx(q.x); bool on = false; for (int k : gt[c]) { auto& t = T[size_t(k)]; const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, d{t.c.x, t.c.y}; const float u = cross(b - a, q - a), v = cross(d - b, q - b), z = cross(a - d, q - d); if ((u >= 0 && v >= 0 && z >= 0) || (u <= 0 && v <= 0 && z <= 0)) { on = true; break; } } if (!on) return false; for (int k : gs[c]) if (inside(S[size_t(k)], q)) return false; return true; };
    auto far = [&](vec2 q, vec2 n) { if (!open(q + n * .05f)) return 0.f; float s = .05f; while (s < 3.3f && open(q + n * (s + .1f))) s += .1f; float lo = s, hi = s + .1f; for (int k = 0; k < 5; k++) { const float m = (lo + hi) / 2; (open(q + n * m) ? lo : hi) = m; } return lo; };
    int grown = 0, rows = 0, shut = 0; const size_t n0 = S.size();
    for (size_t k = 0; k < n0; k++) for (size_t i = 0; i < S[k].joint.size(); i++) {
        if (S[k].joint[i]) continue; const size_t j = (i + 1) % S[k].p.size(); const vec2 a = S[k].p[i], b = S[k].p[j]; const float l = length(b - a); if (l < .3f) continue; float A = 0; for (size_t q = 0; q < S[k].p.size(); q++) A += cross(S[k].p[q], S[k].p[(q + 1) % S[k].p.size()]); const vec2 d = (b - a) * (1 / l), n = A > 0 ? vec2{d.y, -d.x} : vec2{-d.y, d.x};
        float D = 9; for (float t : {.12f, .5f, .88f}) D = std::min(D, far(a + (b - a) * t, n)); if (D < .06f) continue;
        if (D < .8f) { Slab& s = S[k]; s.p[i] = a + n * D; s.p[j] = b + n * D; for (vec2 p : {s.p[i], s.p[j]}) { s.lo = {std::min(s.lo.x, p.x), std::min(s.lo.y, p.y)}; s.hi = {std::max(s.hi.x, p.x), std::max(s.hi.y, p.y)}; } put(gs, s.lo, s.hi, int(k)); grown++; continue; }
        S[k].joint[i] = 1; shut++; if (D > 3.2f || l > 3.2f) continue; const int N = std::max(1, int(std::lround(D / 1.524f)));
        for (int r = 0; r < N; r++) { const float h0 = D * r / N, h1 = D * (r + 1) / N; Slab s; s.p = {a + n * h0, b + n * h0, b + n * h1, a + n * h1}; s.joint = {1, 1, uint8_t(r + 1 < N), 1}; s.lo = {1e9f, 1e9f}; s.hi = {-1e9f, -1e9f}; for (vec2 p : s.p) { s.lo = {std::min(s.lo.x, p.x), std::min(s.lo.y, p.y)}; s.hi = {std::max(s.hi.x, p.x), std::max(s.hi.y, p.y)}; }
            uint32_t h = uint32_t(int(s.p[0].x * 100) * 73856093) ^ uint32_t(int(s.p[0].y * 100) * 19349663); h = (h ^ h >> 15) * 2654435761u; s.tone = uint8_t(h >> 27); put(gs, s.lo, s.hi, int(S.size())); S.push_back(std::move(s)); rows++; } }
    fprintf(stderr, "slabs: pavement beyond the table: %d slabs widened, %d added, %d sides closed with a joint\n", grown, rows, shut);
}
void eachFlag(const std::function<void(const std::vector<vec2>&)>& f) { std::vector<Slab> S; if (readSlabs(S)) for (auto& s : S) f(s.p); }      // for what lies on single flags (walkmarks.cpp)
static const World* gOnward = nullptr; void slabGround(const World* w) { gOnward = w; }
void slabCells(PaveMap& m) {
    const int W = m.W, H0 = m.H, IR = (TW * TH / 4 + W) / W, PER = W / TC; std::vector<Slab> S; if (!readSlabs(S)) S.clear(); if (gOnward) onward(S, *gOnward); std::vector<std::vector<int>> tile(size_t(TW) * TH);
    for (size_t k = 0; k < S.size(); k++) { auto& s = S[k]; const float M = .14f, T = CS * TC; for (int j = std::max(0, int((s.lo.y - M - TY0) / T)); j <= std::min(TH - 1, int((s.hi.y + M - TY0) / T)); j++) for (int i = std::max(0, int((s.lo.x - M - TX0) / T)); i <= std::min(TW - 1, int((s.hi.x + M - TX0) / T)); i++) tile[size_t(j) * TW + i].push_back(int(k)); }
    std::vector<int> used; for (size_t t = 0; t < tile.size(); t++) if (!tile[t].empty()) used.push_back(int(t)); { auto far = [](int t) { const vec2 d = vec2{TX0 + (t % TW + .5f) * TC * CS, TY0 + (t / TW + .5f) * TC * CS} - PAVE_FROM; return dot(d, d); }; std::stable_sort(used.begin(), used.end(), [&](int a, int b) { return far(a) < far(b); }); } /* the nearest to the place where one enters first: a browser gets those before the others (cook.cpp) */ const int rows = int(used.size() + PER - 1) / PER; m.H = H0 + IR + rows * TC; m.t.resize(size_t(W) * m.H * 4, 0); uint16_t* T0 = &m.t[size_t(W) * H0 * 4];
    for (size_t n = 0; n < used.size(); n++) T0[used[n]] = uint16_t(n + 1);
    std::vector<int> crowd(used.size(), 0); struct Fine { size_t at; std::array<uint16_t, 64> c; }; std::vector<std::vector<Fine>> fine(used.size());
    parallelFor(int(used.size()), [&](int n) {
        const int t = used[size_t(n)], ti = t % TW, tj = t / TW; const auto& L = tile[size_t(t)]; std::vector<Line> ln, laid; std::vector<int> here;
        auto encode = [&](const vec2 c, const float hs, const float M, const bool sub, uint16_t* o) {      // one cell; returns the metres of joint in it that are drawn and not laid, or the other way round
            ln.clear(); here.clear();
            for (int k : L) { auto& s = S[size_t(k)]; if (s.lo.x > c.x + hs + M || s.hi.x < c.x - hs - M || s.lo.y > c.y + hs + M || s.hi.y < c.y - hs - M) continue; here.push_back(k);
                for (size_t i = 0; i < s.p.size(); i++) { if (!s.joint[i]) continue; vec2 a = s.p[i], b = s.p[(i + 1) % s.p.size()]; const vec2 d0 = normalize(b - a); if (!clip(a, b, c, hs + M)) continue; const float l = length(b - a); if (l < .012f) continue; float th = std::atan2(d0.y, d0.x); if (th < 0) th += PI; if (th >= PI - 1e-4f) th = 0; const vec2 d{std::cos(th), std::sin(th)}, nn{-d.y, d.x}; const float o = dot(c - a, nn); vec2 a1 = a, b1 = b; const bool cross = clip(a1, b1, c, hs + .012f);
                    bool same = false; for (auto& q : ln) { float dt = std::fabs(std::remainder(q.th - th, PI)); if (dt < .05f && std::fabs(dot(c + q.n * -q.o - a, q.n)) < .012f && std::fabs(dot(c + q.n * -q.o - b, q.n)) < .012f) { if (l > q.len) { q.th = th; q.o = o; q.d = d; q.n = nn; } q.len = std::max(q.len, l); q.cross |= cross; q.open |= s.joint[i] == 2; q.pos = std::max({q.pos, dot(a - c, q.d), dot(b - c, q.d)}); q.neg = std::min({q.neg, dot(a - c, q.d), dot(b - c, q.d)}); same = true; break; } }
                    if (!same) ln.push_back({th, o, l, std::max(dot(a - c, d), dot(b - c, d)), std::min(dot(a - c, d), dot(b - c, d)), d, nn, cross, s.joint[i] == 2}); } }
            laid = ln; refit(ln, c); std::sort(ln.begin(), ln.end(), [](const Line& a, const Line& b) { return a.cross != b.cross ? a.cross : a.len > b.len; }); int nc = 0; for (auto& q : ln) nc += q.cross; if (ln.size() > 1 && ln[1].open && !ln[0].open && ln[1].cross) std::swap(ln[0], ln[1]); if (nc > 2 && sub) crowd[size_t(n)]++;
            // which of the two stops at the other
            int kind = std::min<int>(2, int(ln.size())); if (kind == 2) { auto sides = [&](const Line& a, const Line& b) { float lo = 0, hi = 0; for (int e = 0; e < 2; e++) { const vec2 p = c - a.n * a.o + a.d * (e ? a.neg : a.pos); /* foot of c on a is c - n*o */ const float s = dot(p - c, b.n) + b.o; lo = std::min(lo, s); hi = std::max(hi, s); } return vec2{lo, hi}; };
                vec2 a = sides(ln[0], ln[1]), b = sides(ln[1], ln[0]); const float e = .02f; bool fa = a.x < -e && a.y > e, fb = b.x < -e && b.y > e; if (!fb && fa) kind = b.y > -b.x ? 3 : 4; else if (fb && !fa) { std::swap(ln[0], ln[1]); kind = a.y > -a.x ? 3 : 4; }
                else if (!fa && std::fabs(dot(ln[0].d, ln[1].d)) > .5f) { float near = 9; for (int k = 0; k < 4; k++) near = std::min(near, length((ln[0].d * (k & 1 ? ln[0].pos : ln[0].neg) - ln[0].n * ln[0].o) - (ln[1].d * (k & 2 ? ln[1].pos : ln[1].neg) - ln[1].n * ln[1].o))); if (near < .02f) kind = 5; } }
            uint32_t q[2] = {0, 512}, q2[2] = {0, 512}; float f[2][3] = {}; auto code = [&](const Line& l, uint32_t* u, float* g) { u[0] = uint32_t(std::lround(l.th / PI * 1024)) & 1023; u[1] = uint32_t(std::clamp<int>(int(std::lround(l.o * 1000)) + 512, 0, 1023)); const float th = u[0] * PI / 1024; g[0] = -std::sin(th); g[1] = std::cos(th); if (g[0] * l.n.x + g[1] * l.n.y < 0) u[1] = std::min(1023u, 1024 - u[1]); g[2] = (int(u[1]) - 512) * .001f; };
            if (kind > 0) code(ln[0], q, f[0]); if (kind > 1) code(ln[1], q2, f[1]); if ((kind == 3 || kind == 4) && f[0][0] * ln[0].n.x + f[0][1] * ln[0].n.y < 0) kind = 7 - kind;
            if (kind > 4) { const float g = f[0][0] * f[1][0] + f[0][1] * f[1][1] < 0 ? -1.f : 1.f; float v = 0; for (int k = 0; k < 2; k++) { const vec2 e = ln[size_t(k)].d * ((ln[size_t(k)].pos + ln[size_t(k)].neg) / 2) - ln[size_t(k)].n * ln[size_t(k)].o; v += k ? e.x * f[0][0] + e.y * f[0][1] + f[0][2] : g * (e.x * f[1][0] + e.y * f[1][1] + f[1][2]); } kind = v < 0 ? 5 : 6; }
            // what lies between the lines
            int cnt[4][8] = {}, who[8]; const int nh = std::min<int>(8, int(here.size())); for (int k = 0; k < nh; k++) who[k] = here[size_t(k)]; for (int y = 0; y < 6; y++) for (int x = 0; x < 6; x++) { const vec2 e{(x + .5f) / 6 * 2 * hs - hs, (y + .5f) / 6 * 2 * hs - hs}; const float o1 = e.x * f[0][0] + e.y * f[0][1] + f[0][2], o2 = e.x * f[1][0] + e.y * f[1][1] + f[1][2]; const float o3 = f[0][0] * f[1][0] + f[0][1] * f[1][1] < 0 ? -o2 : o2; int r = kind > 0 && (kind == 5 ? std::max(o1, o3) : kind == 6 ? std::min(o1, o3) : o1) > 0; if (kind == 2 || (kind == 3 && o1 > 0) || (kind == 4 && o1 <= 0)) r |= o2 > 0 ? 2 : 0; for (int k = 0; k < nh; k++) if (inside(S[size_t(who[k])], c + e)) { cnt[r][k]++; break; } }
            uint32_t tone[4]; int any = nh ? who[0] : 0; int bn = 0; for (int r = 0; r < 4; r++) for (int k = 0; k < nh; k++) if (cnt[r][k] > bn) { bn = cnt[r][k]; any = who[k]; } for (int r = 0; r < 4; r++) { int b = -1, bc = 0; for (int k = 0; k < nh; k++) if (cnt[r][k] > bc) { bc = cnt[r][k]; b = who[k]; } tone[r] = here.empty() ? 0 : S[size_t(b < 0 ? any : b)].tone; }
            o[0] = uint16_t(q[0] | uint32_t(here.empty() ? 7 : kind) << 10 | (tone[0] & 7) << 13); o[1] = here.empty() ? uint16_t(0) /* the shader tells such a cell from one in sixteen parts by this; with the 512 of q[1] it read a block that lies anywhere in the map, and every half metre stood the same few dashes */ : uint16_t(q[1] | tone[1] << 10 | (tone[0] >> 3 & 1) << 15); o[2] = uint16_t(q2[0] | tone[2] << 10 | (tone[0] >> 4) << 15); o[3] = uint16_t(q2[1] | tone[3] << 10 | uint32_t(kind > 0 && ln[0].open) << 15);
            if (laid.size() < 2 && (laid.empty() || (laid[0].pos > hs && laid[0].neg < -hs))) return 0.f;
            float bad = 0; const float st = hs / 12; auto shown = [&](vec2 e) { const float o1 = e.x * f[0][0] + e.y * f[0][1] + f[0][2], o2 = e.x * f[1][0] + e.y * f[1][1] + f[1][2]; if (kind > 4) { const float o3 = f[0][0] * f[1][0] + f[0][1] * f[1][1] < 0 ? -o2 : o2; return std::fabs(kind == 5 ? std::max(o1, o3) : std::min(o1, o3)); } return std::min(kind ? std::fabs(o1) : 9.f, kind == 2 || (kind == 3 && o1 > 0) || (kind == 4 && o1 <= 0) ? std::fabs(o2) : 9.f); };
            auto off = [&](vec2 e) { float b = 9; for (auto& l : laid) { const vec2 q = e + l.n * l.o; const float u = clampf(dot(q, l.d), l.neg, l.pos); b = std::min(b, length(q - l.d * u)); } return b; };
            for (int k = 0; k < std::min(kind, 2) + (kind > 2); k++) if (k < 2) { const vec2 nn{f[k][0], f[k][1]}, d{nn.y, -nn.x}, p = nn * -f[k][2]; for (float u = -1.42f * hs; u < 1.42f * hs; u += st) { const vec2 e = p + d * u; if (std::fabs(e.x) > hs || std::fabs(e.y) > hs || shown(e) > .004f || off(e) < .025f) continue; for (int h : here) if (inside(S[size_t(h)], c + e)) { bad += st; break; } } }
            for (auto& l : laid) for (float u = l.neg; u < l.pos; u += st) { const vec2 e = l.d * u - l.n * l.o; if (std::fabs(e.x) < hs && std::fabs(e.y) < hs && shown(e) > .025f) bad += st; }
            return bad;
        };
        for (int cj = 0; cj < TC; cj++) for (int ci = 0; ci < TC; ci++) {
            const vec2 c{TX0 + (ti * TC + ci + .5f) * CS, TY0 + (tj * TC + cj + .5f) * CS}; const size_t at = (size_t(H0 + IR + n / PER * TC + cj) * W + size_t(n % PER * TC + ci)) * 4; if (encode(c, CS / 2, .12f, false, &m.t[at]) < .05f) continue;
            // more joints meet here than one cell can hold, or they end at each other's ends: sixteen smaller ones in its place
            Fine F; F.at = at; for (int y = 0; y < 4; y++) for (int x = 0; x < 4; x++) encode(c + vec2{(x - 1.5f) * CS / 4, (y - 1.5f) * CS / 4}, CS / 8, .03f, true, &F.c[size_t(y * 4 + x) * 4]); fine[size_t(n)].push_back(F);
        }
    });
    size_t nf = 0; for (auto& v : fine) nf += v.size(); const int FB = W / 4, H1 = m.H; m.H += int((nf + size_t(FB)) / size_t(FB)) * 4; m.t.resize(size_t(W) * m.H * 4, 0); nf = 0;
    for (auto& v : fine) for (auto& F : v) { for (int y = 0; y < 4; y++) memcpy(&m.t[((size_t(H1) + nf / size_t(FB) * 4 + size_t(y)) * W + nf % size_t(FB) * 4) * 4], &F.c[size_t(y) * 16], 32); uint16_t* o = &m.t[F.at]; o[0] = 7 << 10; o[1] = uint16_t(1 + nf / size_t(FB)); o[2] = uint16_t(nf % size_t(FB)); o[3] = uint16_t(H1); nf++; }      // which row of blocks (from 1), which block in it, where they begin
    int cr = 0; for (int k : crowd) cr += k; fprintf(stderr, "slabs: %zu, %zu tiles, %zu cells in sixteen parts, %d of these with more than two joints, map %d x %d\n", S.size(), used.size(), nf, cr, m.W, m.H);
}
