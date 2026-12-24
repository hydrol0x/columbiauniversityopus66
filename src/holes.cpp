// Holes in the world: places where the sky shows through the ground, a wall, a stair or a ramp. `morningside --holes OUT.txt [density]` stands on every spot that can be reached on foot from
// the streets, and hangs at three heights over every place under the open sky, looks from there in many directions, and notes every view that
//   sky    goes under the earth and never meets anything: one sees the sky through the ground,
//   under  meets something only after it has passed under the ground: a face is missing and one looks beneath the paving. Rooms that really lie under the ground (areaways, cellar stairs) are found too.
// Views that slip between two triangles by a rounding error are looked at again a few millimetres beside. What lies close together is one hole; for each the best place to see it from is written as a line
// for --shots, the largest first. Trees, vehicles and things that are not always there do not count as cover.
#include "world.h"
#include "core.h"
#include "campus.h"
#include "bvh.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <tuple>
#include <mutex>
#include <unordered_map>
bool overDeck(float x, float y); void giveBack();
namespace {
const float C = .25f, X0 = -470, Y0 = -490; const int W = 3800, H = 4700;      // raster of the height of the ground
struct View { vec3 o, d, at; float sr; uint8_t under; uint32_t id; };
struct Finder {
    World& w; Bvh bv; std::vector<float> gz, lo; std::vector<uint8_t> laid; uint32_t nStatic = 0; std::vector<uint8_t> mat; std::mutex mx; std::vector<View> seen;
    explicit Finder(World& w) : w(w) {}
    float ground(float x, float y, const std::vector<float>& g) const { int i = int((x - X0) / C), j = int((y - Y0) / C); return i < 0 || j < 0 || i >= W || j >= H ? w.terrain.at(x, y) : g[size_t(j) * W + i]; }
    void gather() {
        std::vector<vec3> v; std::vector<uint32_t> id; auto& m = w.st; v.reserve(m.i.size()); auto in = [](vec3 p) { return std::fabs(p.x) < 1100 && std::fabs(p.y) < 1300; };
        auto add = [&](vec3 a, vec3 b, vec3 c, int k) { vec3 q = cross(b - a, c - a); if (!(dot(q, q) > 1e-14f)) return; v.push_back(a); v.push_back(b); v.push_back(c); id.push_back(uint32_t(mat.size())); mat.push_back(uint8_t(k)); };
        for (auto* g : {static_cast<Mesh*>(&w.st), static_cast<Mesh*>(&w.gl)}) for (size_t i = 0; i + 2 < g->i.size(); i += 3) { const Vtx &a = g->v[g->i[i]], &b = g->v[g->i[i + 1]], &c = g->v[g->i[i + 2]]; if (in(a.p)) add(a.p, b.p, c.p, a.mat); }
        nStatic = uint32_t(mat.size());
        for (size_t k = 0; k < w.protos.size(); k++) { auto& P = w.protos[k]; if (P.tree || P.foliage || P.vehicle || P.day || P.eve || P.fair || P.leafy || w.inst[k].empty() || P.name.compare(0, 4, "col_") == 0 || P.radius < .25f) continue;
            int l = 0; while (l < P.nlod - 1 && P.lod[l].i.size() > 1500 && !P.lod[l + 1].i.empty()) l++; const Mesh& g = P.lod[l]; for (auto& q : w.inst[k]) if (in(q.p)) for (size_t i = 0; i + 2 < g.i.size(); i += 3) add(instXf(q, g.v[g.i[i]]), instXf(q, g.v[g.i[i + 1]]), instXf(q, g.v[g.i[i + 2]]), g.v[g.i[i]].mat); }
        auto drop = [](Mesh& m) { std::vector<Vtx>().swap(m.v); std::vector<uint32_t>().swap(m.i); }; drop(w.st); drop(w.gl); for (auto& P : w.protos) for (auto& l : P.lod) drop(l); giveBack();
        double t = nowSeconds(); const size_t n = mat.size(); bv.build(std::move(v), id); fprintf(stderr, "holes: %zu triangles, %u of them still, sorted in %.0f s\n", n, nStatic, nowSeconds() - t);
        gz.resize(size_t(W) * H); lo.resize(gz.size()); laid.resize(gz.size()); w.groundZ(0, 0); parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { const float x = X0 + (i + .5f) * C, y = Y0 + (j + .5f) * C; const size_t q = size_t(j) * W + i; gz[q] = w.groundZ(x, y); laid[q] = gz[q] != w.terrain.at(x, y); } });      // laid: there is a floor; inside the closed houses there is none, and nobody gets there
        parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { float z = 1e9f; for (int b = std::max(0, j - 2); b <= std::min(H - 1, j + 2); b++) for (int a = std::max(0, i - 2); a <= std::min(W - 1, i + 2); a++) z = std::min(z, gz[size_t(b) * W + a]); lo[size_t(j) * W + i] = z; } });
    }
    // where a view first gets under the ground, within `far` metres
    bool sinks(vec3 o, vec3 d, float far, vec3& at) const { float s = 0; for (float t = .3f; t < far; t += t < 30 ? .25f : 1.5f) { vec3 p = o + d * t; if (p.z < ground(p.x, p.y, lo) - .12f) { float a = s, b = t; for (int i = 0; i < 8; i++) { float m = (a + b) / 2; vec3 q = o + d * m; (q.z < ground(q.x, q.y, lo) - .02f ? b : a) = m; } at = o + d * b; return true; } if (p.z > 140) return false; s = t; } return false; }
    int look(vec3 o, vec3 d, vec3& at, uint32_t& id) const {      // 0 all is well, 1 sky under the ground, 2 something under it
        Bvh::Hit h; if (bv.trace(o, d, 900, h)) { id = h.id; vec3 p = o + d * h.t; if (p.x < X0 + 2 || p.y < Y0 + 2 || p.x > X0 + W * C - 2 || p.y > Y0 + H * C - 2 || overDeck(p.x, p.y)) return 0; if (p.z > ground(p.x, p.y, lo) - .30f) return 0; return sinks(o, d, h.t, at) ? 2 : 0; }
        if (d.z > .3f) return 0; vec3 q; if (!sinks(o, d, d.z < -.02f ? 600.f : 60.f, q) || overDeck(q.x, q.y) || q.x < X0 + 2 || q.y < Y0 + 2 || q.x > X0 + W * C - 2 || q.y > Y0 + H * C - 2) return 0; at = q; id = 0;
        vec3 u = normalize(cross(d, std::fabs(d.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), v = cross(u, d); int n = 0; for (int k = 0; k < 4; k++) { float a = .4f + k * 1.5708f; if (!bv.occluded(o + (u * std::cos(a) + v * std::sin(a)) * .004f, d, 900)) n++; } return n >= 2 ? 1 : 0;
    }
    bool clear(vec3 a, vec3 b) const { vec3 d = b - a; float L = length(d); d = d * (1 / L); for (int k = 0; k < 6; k++) { Bvh::Hit h; if (!bv.trace(a, d, L, h)) return true; if (h.id < nStatic) return false; a = a + d * (h.t + .01f); L -= h.t + .01f; if (L <= 0) return true; } return true; }
    static vec3 dir(int i, int n, float turn, float top) { float z = top - (1 + top) * (i + .5f) / n, a = i * 2.3999632f + turn, q = std::sqrt(std::max(0.f, 1 - z * z)); return {q * std::cos(a), q * std::sin(a), z}; }
    void from(const std::vector<vec3>& eye, int n, float top) {
        parallelFor(int(eye.size()), [&](int e) { std::vector<View> got; float turn = std::fmod(e * 1.6180339f, 1.f) * 6.2831853f; for (int i = 0; i < n; i++) { vec3 d = dir(i, n, turn, top), at; uint32_t id = 0; int r = look(eye[size_t(e)], d, at, id); if (r) got.push_back({eye[size_t(e)], d, at, 6.2831853f * (1 + top) / n, uint8_t(r == 2), id}); } if (!got.empty() && got.size() * 9 < size_t(n)) /* else the place itself lies outside the world: in the hollow of a house, under a street */ { std::lock_guard<std::mutex> l(mx); seen.insert(seen.end(), got.begin(), got.end()); } }, 16);
    }
};
void places(Finder& F, std::vector<vec3>& feet, std::vector<vec3>& air) {
    // spots reached on foot, one to a metre
    const int U = int(W * C), V = int(H * C); std::vector<uint8_t> on(size_t(U) * V, 0); std::vector<int> q; auto P = [&](int k) { float x = X0 + k % U + .5f, y = Y0 + k / U + .5f; return vec3{x, y, F.ground(x, y, F.gz)}; }; auto seed = [&](float x, float y) { int k = int(y - Y0) * U + int(x - X0); if (!on[size_t(k)]) { on[size_t(k)] = 1; q.push_back(k); } };
    for (float y = -480; y < 670; y += 5) for (float x : {-131.f, 131.f, -430.f, 440.f}) seed(x, y); for (float x = -115; x < 115; x += 2) seed(x, -95); for (float y : {-40.f, 45.f, 62.f}) seed(0, y); seed(-46, 80); seed(0, -170);
    for (size_t a = 0; a < q.size();) { size_t b = q.size(); std::vector<uint8_t> ok((b - a) * 4, 0); parallelFor(int(b - a), [&](int i) { int k = q[a + size_t(i)], x = k % U, y = k / U; vec3 p = P(k); const int dx[4] = {1, -1, 0, 0}, dy[4] = {0, 0, 1, -1}; for (int s = 0; s < 4; s++) { int X = x + dx[s], Y = y + dy[s]; if (X < 0 || Y < 0 || X >= U || Y >= V || on[size_t(Y) * U + X]) continue; vec3 r = P(Y * U + X); if (std::fabs(r.z - p.z) > .75f || !F.laid[size_t((Y + .5f) / C) * W + size_t((X + .5f) / C)]) continue; ok[size_t(i) * 4 + s] = F.clear(p + vec3{0, 0, 1.f}, r + vec3{0, 0, 1.f}) && F.clear(p + vec3{0, 0, 1.6f}, r + vec3{0, 0, 1.6f}); } }, 64);
        for (size_t i = 0; i < b - a; i++) for (int s = 0; s < 4; s++) if (ok[i * 4 + s]) { int k = q[a + i] + (s == 0 ? 1 : s == 1 ? -1 : s == 2 ? U : -U); if (!on[size_t(k)]) { on[size_t(k)] = 1; q.push_back(k); } } a = b; }
    for (int k : q) { vec3 p = P(k); if (!(p.x > -135 && p.x < 240 && p.y > -275 && p.y < 215) && (k % U + k / U) % 2) continue; /* the campus and its blocks closer than the streets round them */ p.x += std::fmod(k * .618f, 1.f) * .8f - .4f; p.y += std::fmod(k * .755f, 1.f) * .8f - .4f; const float g = F.ground(p.x, p.y, F.gz); if (std::fabs(g - p.z) < .75f) feet.push_back({p.x, p.y, g + 1.66f}); }
    { std::vector<uint8_t> ok(feet.size(), 0); parallelFor(int(feet.size()), [&](int i) { Bvh::Hit h; const vec3 o = feet[size_t(i)]; if (F.bv.trace(o, {.002f, .003f, -1}, 2.6f, h) && h.t < .4f) return; for (int k = 0; k < 40 && !ok[size_t(i)]; k++) { vec3 d = Finder::dir(k, 40, 0, 1); d.z = std::fabs(d.z) * .9f + .06f; if (!F.bv.occluded(o, normalize(d), 900)) ok[size_t(i)] = 1; } }, 64); size_t n = 0; for (size_t i = 0; i < feet.size(); i++) if (ok[i]) feet[n++] = feet[i]; feet.resize(n); }      // whoever sees no sky at all stands in the hollow of a house
    const float st = 6; for (float y = Y0 + 20; y < Y0 + H * C - 20; y += st) for (float x = X0 + 20; x < X0 + W * C - 20; x += st) { float g = F.ground(x, y, F.gz); for (float h : {5.f, 12.f, 25.f}) { vec3 p{x + std::fmod(x * y * .37f + h, 1.f) * 3, y + std::fmod(x * .71f + y * .13f + h, 1.f) * 3, g + h}; if (F.laid[size_t((p.y - Y0) / C) * W + size_t((p.x - X0) / C)] && !F.bv.occluded(p, {.001f, .002f, 1}, 300)) air.push_back(p); } }
}
}
int findHoles(World& w, const std::string& out, float density) {
    Finder F(w); F.gather(); double t = nowSeconds();
    std::vector<vec3> feet, air; places(F, feet, air);
    fprintf(stderr, "holes: %zu places on foot, %zu in the air (%.0f s)\n", feet.size(), air.size(), nowSeconds() - t); t = nowSeconds();
    F.from(feet, int(260 * density), .17f); size_t n1 = F.seen.size(); fprintf(stderr, "holes: %zu views on foot (%.0f s)\n", n1, nowSeconds() - t); t = nowSeconds(); F.from(air, int(900 * density), .0f); fprintf(stderr, "holes: %zu views from the air (%.0f s)\n", F.seen.size() - n1, nowSeconds() - t); t = nowSeconds();
    // together what lies within a metre and a half
    const float G = 1.2f;     auto& S = F.seen; std::sort(S.begin(), S.end(), [](const View& a, const View& b) { return std::tie(a.at.x, a.at.y, a.at.z, a.o.x) < std::tie(b.at.x, b.at.y, b.at.z, b.o.x); }); std::vector<int> up(S.size()); for (size_t i = 0; i < up.size(); i++) up[i] = int(i); std::function<int(int)> top = [&](int i) { while (up[size_t(i)] != i) i = up[size_t(i)] = up[size_t(up[size_t(i)])]; return i; };
    std::unordered_map<uint64_t, int> cell; auto key = [](int x, int y, int z, int u) { return (uint64_t(x + 5000) << 40) | (uint64_t(y + 5000) << 16) | (uint64_t(z + 500) << 1) | uint64_t(u); };
    for (size_t i = 0; i < S.size(); i++) { int x = int(std::floor(S[i].at.x / G)), y = int(std::floor(S[i].at.y / G)), z = int(std::floor(S[i].at.z / G)); auto r = cell.emplace(key(x, y, z, S[i].under), int(i)); if (!r.second) up[size_t(top(int(i)))] = top(r.first->second); }
    for (auto& c : cell) { const View& s = S[size_t(c.second)]; int x = int(std::floor(s.at.x / G)), y = int(std::floor(s.at.y / G)), z = int(std::floor(s.at.z / G)); for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int e = -1; e <= 1; e++) { auto f = cell.find(key(x + a, y + b, z + e, s.under)); if (f != cell.end()) up[size_t(top(c.second))] = top(f->second); } }
    struct Hole { std::vector<int> v; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}, mid; float sr = 0, all = 0; int eye = 0, eyes = 0; float yaw = 0, pitch = 0; bool foot = false; }; std::unordered_map<int, Hole> by; for (size_t i = 0; i < S.size(); i++) { Hole& h = by[top(int(i))]; h.v.push_back(int(i)); h.lo = vmin(h.lo, S[i].at); h.hi = vmax(h.hi, S[i].at); }
    std::vector<Hole> L; for (auto& b : by) L.push_back(std::move(b.second));
    parallelFor(int(L.size()), [&](int k) { Hole& h = L[size_t(k)]; std::unordered_map<uint64_t, std::pair<float, int>> eye; for (int i : h.v) { const View& s = S[size_t(i)]; auto& e = eye[uint64_t(int64_t(s.o.x * 100) * 1000003 + int64_t(s.o.y * 100) * 1009 + int64_t(s.o.z * 100))]; e.first += s.sr; e.second = i; } std::vector<std::pair<float, int>> b; for (auto& e : eye) b.push_back(e.second); for (auto& e : b) h.all += e.first; h.eyes = int(b.size()); std::sort(b.begin(), b.end(), std::greater<std::pair<float, int>>()); if (b.size() > 12) b.resize(12);
        for (auto& e : b) { const View& s = S[size_t(e.second)]; vec3 u = normalize(cross(s.d, std::fabs(s.d.z) < .9f ? vec3{0, 0, 1} : vec3{1, 0, 0})), v = cross(u, s.d); float R = .55f; const int N = 1500; int n = 0; vec3 mean, m2; for (int i = 0; i < N; i++) { float r = R * std::sqrt((i + .5f) / N), a = i * 2.3999632f; vec3 d = normalize(s.d + (u * std::cos(a) + v * std::sin(a)) * std::tan(r)), at; uint32_t id; int l = F.look(s.o, d, at, id); if (l == (s.under ? 2 : 1)) { n++; mean += d; m2 += at; } } float sr = std::max(PI * R * R * n / N, 1e-6f); if (sr > h.sr) { h.sr = sr; h.eye = e.second; vec3 d = n ? normalize(mean) : s.d; h.mid = n ? m2 * (1.f / n) : s.at; h.yaw = std::atan2(d.y, d.x) * 57.29578f; h.pitch = std::asin(clampf(d.z, -1, 1)) * 57.29578f; } }
        for (int i : h.v) if (S[size_t(i)].sr > 0 && size_t(i) < S.size() && std::fabs(S[size_t(i)].o.z - F.ground(S[size_t(i)].o.x, S[size_t(i)].o.y, F.gz) - 1.66f) < .4f) h.foot = true; });
    L.erase(std::remove_if(L.begin(), L.end(), [](const Hole& h) { return h.eyes < 2; }), L.end());      // what a single place sees is a slip
    std::sort(L.begin(), L.end(), [&](const Hole& a, const Hole& b) { bool A = S[size_t(a.eye)].under, B = S[size_t(b.eye)].under; return A != B ? !A : a.all > b.all; });
    FILE* f = fopen(out.c_str(), "w"); if (!f) return 1; int nS = 0, big = 0, nU = 0; float sum = 0; for (auto& h : L) { bool u = S[size_t(h.eye)].under; if (u) nU++; else { nS++; sum += h.sr; big += h.sr > 1e-3f; } }
    fprintf(f, "# %d holes to the sky (%d larger than a hand at arm's length / 30, together %.3f sr), %d places where one sees under the ground\n# kind size_msr seen_from sum_msr foot | x y z of the opening | extent | material behind | line for --shots\n", nS, big, sum, nU); int k = 0;
    for (auto& h : L) { const View& s = S[size_t(h.eye)]; float g = F.ground(s.o.x, s.o.y, F.gz); bool rel = s.o.z - g < 9; char edge[2][80]; const vec3 o = s.o, dv = normalize(s.at - s.o); const vec3 sd = normalize(cross(dv, std::fabs(dv.z) < .99f ? vec3{0, 0, 1} : vec3{1, 0, 0})), uv = cross(sd, dv);      // what bounds the opening above and below
        for (int e = 0; e < 2; e++) { std::snprintf(edge[e], 80, "-"); for (float a = .001f; a < .6f; a *= 1.12f) { Bvh::Hit q; const vec3 dq = normalize(dv + uv * (e ? -a : a)); if (!F.bv.trace(o, dq, 900, q)) continue; const vec3 at = o + dq * q.t; std::snprintf(edge[e], 80, "mat %d%s at %.2f %.2f %.2f, %.3f away", int(F.mat[q.id]), q.id >= F.nStatic ? "p" : "", at.x, at.y, at.z, a * length(s.at - o)); break; } }
        fprintf(f, "%s %8.2f %6d %8.1f %s | %8.2f %8.2f %6.2f | %5.1f %5.1f %5.1f | %3d%s | h%04d overcast %.2f %.2f %.2f %.0f %.0f 60 | above %s; below %s\n", s.under ? "under" : "sky  ", h.sr * 1000, h.eyes, h.all * 1000, h.foot ? "foot" : "air ", h.mid.x, h.mid.y, h.mid.z, h.hi.x - h.lo.x, h.hi.y - h.lo.y, h.hi.z - h.lo.z, s.under ? int(F.mat[s.id]) : -1, s.under && s.id >= F.nStatic ? "p" : " ", k++, s.o.x, s.o.y, rel ? s.o.z - g : s.o.z, h.yaw, h.pitch, edge[0], edge[1]); }
    fclose(f); printf("holes: %d to the sky, %d of them large, together %.3f sr; %d places where one sees under the ground (%.0f s)\n", nS, big, sum, nU, nowSeconds() - t); return 0;
}

// Floors of plots. The ground is cut out along the outline of every surveyed house; where the house as it is built here is smaller than that, in light wells, yards and beside set back fronts, nothing lies on
// the earth. `--floors` tries every bare half metre: a spot from which one sees the open sky, and that has no floor of its own further down (an areaway, a sunk court), gets paving as high as the
// ground round the plot. The pieces, joined to large ones, stand in assets/world/floors.txt; addFloors() lays them whenever the world is built. Run it again when houses have changed.
bool gNoFloors = false; bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
// How much of the houses stands near the earth, by squares of 16 metres: kept with the floors, so that `--walk` can say when houses have moved since the list was made.
bool gCheckFloors = false; static std::map<std::pair<int, int>, int> gFoot;
static void footCount(const World& w) { gFoot.clear(); for (auto& v : w.st.v) { if (v.p.x < X0 || v.p.x > X0 + W * C || v.p.y < Y0 || v.p.y > Y0 + H * C) continue; const float h = v.p.z - w.terrain.at(v.p.x, v.p.y); if (h > -1.5f && h < 2.5f) gFoot[{int(std::floor(v.p.x / 16)), int(std::floor(v.p.y / 16))}]++; } }
void addFloors(World& w) {
    if (gNoFloors || gCheckFloors) footCount(w);
    std::vector<uint8_t> d; if (gNoFloors || !readFile(assetPath("assets/world/floors.txt"), d)) return; d.push_back(0); auto& m = w.st; m.frame({0, 0, 0}); m.tint = {206, 203, 196}; char* c = reinterpret_cast<char*>(d.data()); const float o = .02f;
    while (true) { float v[8]; int k = 0; for (; k < 8; k++) { char* e; v[k] = std::strtof(c, &e); if (e == c) break; c = e; } if (k < 8) break; const float sx = (v[5] - v[4]) / (v[2] - v[0]) * o, sy = (v[7] - v[4]) / (v[3] - v[1]) * o;      // x0 y0 x1 y1, heights from the lower left corner round; every piece laps two centimetres under its neighbours
        // left out where someone has laid ground further down since the list was made
        int below = 0; for (int e = 0; e < 5; e++) { const float a = e == 4 ? .5f : e & 1 ? .85f : .15f, b = e == 4 ? .5f : e & 2 ? .85f : .15f; float g; if (!groundAt(w, mixf(v[0], v[2], a), mixf(v[1], v[3], b), g) || g > mixf(mixf(v[4], v[5], a), mixf(v[7], v[6], a), b) - .15f) break; below++; } if (below == 5) continue;
        m.quad({v[0] - o, v[1] - o, v[4] - sx - sy}, {v[2] + o, v[1] - o, v[5] + sx - sy}, {v[2] + o, v[3] + o, v[6] + sx + sy}, {v[0] - o, v[3] + o, v[7] - sx + sy}, M_SLAB); } m.tint = {};
    if (gCheckFloors) { int cells = 0, worst = 0; std::pair<int, int> at{0, 0}; while (*c == '#' || *c == '\n' || *c == '\r') { if (*c != '#') { c++; continue; } int x, y, n; if (std::sscanf(c, "# %d %d %d", &x, &y, &n) != 3) break; auto f = gFoot.find({x, y}); const int now = f == gFoot.end() ? 0 : f->second, by = std::abs(now - n); if (by > 40 + n / 10) { cells++; if (by > worst) worst = by, at = {x, y}; } while (*c && *c != '\n') c++; }
        if (cells) fprintf(stderr, "WARNING floors.txt is older than the houses: %d squares of 16 m have changed, most at %d %d; run ./build/morningside --floors\n", cells, at.first * 16 + 8, at.second * 16 + 8); else fprintf(stderr, "floors.txt fits the houses\n"); }
}
int findFloors(World& w, const std::string& out) {
    Finder F(w); F.gather(); double t = nowSeconds(); const float S = .5f; const int A = int(W * C / S), B = int(H * C / S); const size_t N = size_t(A + 1) * (B + 1);
    // heights at the corners of the cells: the ground's own where there is ground, over the plots a sheet stretched between their rims
    std::vector<float> z(N, 0), z2; std::vector<uint8_t> fix(N, 0); parallelFor(B + 1, [&](int j) { for (int i = 0; i <= A; i++) { float m = 1e9f; for (int b = -2; b < 2; b++) for (int a = -2; a < 2; a++) { const int x = i * 2 + a, y = j * 2 + b; if (x < 0 || y < 0 || x >= W || y >= H) continue; const size_t q = size_t(y) * W + x; if (F.laid[q]) m = std::min(m, F.gz[q]); } if (m < 1e8f) { z[size_t(j) * (A + 1) + i] = m - .04f; fix[size_t(j) * (A + 1) + i] = 1; } } });
    { std::vector<uint8_t> has = fix; std::vector<uint32_t> q; for (size_t i = 0; i < N; i++) if (fix[i]) q.push_back(uint32_t(i)); for (size_t h = 0; h < q.size(); h++) { const size_t k = q[h]; const int x = int(k % size_t(A + 1)), y = int(k / size_t(A + 1)); for (int e = 0; e < 4; e++) { const int X = x + (e == 0) - (e == 1), Y = y + (e == 2) - (e == 3); if (X < 0 || Y < 0 || X > A || Y > B) continue; const size_t n = size_t(Y) * (A + 1) + X; if (!has[n]) { has[n] = 1; z[n] = z[k]; q.push_back(uint32_t(n)); } } } }
    z2 = z; for (int it = 0; it < 600; it++) { parallelFor(B - 1, [&](int r) { const int j = r + 1; for (int i = 1; i < A; i++) { const size_t k = size_t(j) * (A + 1) + i; if (!fix[k]) z2[k] = .25f * (z[k - 1] + z[k + 1] + z[k - size_t(A + 1)] + z[k + size_t(A + 1)]); } }, 32); z.swap(z2); }
    // 1 bare, 2 bare and under the open sky, 3 beside such a one
    std::vector<uint8_t> k(size_t(A) * B, 0); auto Z = [&](int i, int j) { return z[size_t(j) * (A + 1) + i]; };
    parallelFor(B - 4, [&](int r) { const int j = r + 2; for (int i = 2; i < A - 2; i++) { bool bare = false; for (int e = 0; e < 4; e++) bare = bare || !F.laid[size_t(j * 2 + (e >> 1)) * W + size_t(i * 2 + (e & 1))]; if (!bare) continue; const float x = X0 + i * S, y = Y0 + j * S, h = (Z(i, j) + Z(i + 1, j) + Z(i, j + 1) + Z(i + 1, j + 1)) / 4; if (overDeck(x, y)) continue;
        int none = 0, low = 0; for (int e = 0; e < 5; e++) { const vec3 o{x + (e == 4 ? .25f : e & 1 ? .46f : .04f), y + (e == 4 ? .25f : e & 2 ? .46f : .04f), h + .30f}; Bvh::Hit g; if (F.laid[size_t((o.y - Y0) / C) * W + size_t((o.x - X0) / C)]) continue; if (!F.bv.trace(o, {.001f, .001f, -1}, 40, g) || std::fabs(g.n.z) < .3f) none++; else low += g.t > .75f; /* else the top of a wall, as high as the ground */ } if (!none && !low) continue; if (low > none) { k[size_t(j) * A + i] = 9; continue; }      // has a floor of its own further down
        k[size_t(j) * A + i] = 1; for (int e = 0; e < 72; e++) { const vec3 d = Finder::dir(e, 72, i * .7f + j * 1.3f, 0), o{x + .25f + .2f * std::cos(e * 1.f), y + .25f + .2f * std::sin(e * 1.f), h + .05f}; if (!F.bv.occluded(o, {d.x, d.y, -d.z + .02f}, 900)) { k[size_t(j) * A + i] = 2; break; } } } }, 8);
    // slits too narrow for this raster, where eyes at the usual places look through
    { std::vector<vec3> feet, air; places(F, feet, air); F.from(feet, 500, .17f); F.from(air, 700, .0f); for (auto& v : F.seen) if (!v.under) { const int i = int((v.at.x - X0) / S), j = int((v.at.y - Y0) / S); if (i < 1 || j < 1 || i >= A - 1 || j >= B - 1 || v.at.z > Z(i, j) + .4f || v.at.z < Z(i, j) - .6f) continue; for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { auto& c = k[size_t(j + b) * A + i + a]; if (c == 9) continue; const float d = std::fabs(v.at.x - (X0 + (i + a + .5f) * S)), e = std::fabs(v.at.y - (Y0 + (j + b + .5f) * S)); if (!c && d < .32f && e < .32f) c = 4; else if (c == 1) c = 3; } } }
    for (int it = 0; it < 2; it++) { auto was = k; for (int j = 1; j < B - 1; j++) for (int i = 1; i < A - 1; i++) if (was[size_t(j) * A + i] == 1) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) if (was[size_t(j + b) * A + i + a]  % 4 >= 2 && was[size_t(j + b) * A + i + a] < 4) k[size_t(j) * A + i] = 3; }
    // large pieces: as wide, then as deep as the sheet stays flat within a centimetre
    size_t n = 0, open = 0, bare = 0; for (auto e : k) { open += e >= 2 && e < 9; bare += e == 1; } FILE* f = fopen(out.c_str(), "w"); if (!f) return 1; std::vector<uint8_t> done(k.size(), 0);
    auto flat = [&](int i0, int j0, int i1, int j1) { const float a = Z(i0, j0), b = Z(i1, j0), c = Z(i1, j1), e = Z(i0, j1); if (std::fabs(a + c - b - e) > .012f) return false; for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) { const float u = float(i - i0) / (i1 - i0), v = float(j - j0) / (j1 - j0); if (std::fabs(mixf(mixf(a, b, u), mixf(e, c, u), v) - Z(i, j)) > .010f) return false; } return true; };
    for (int j = 0; j < B; j++) for (int i = 0; i < A; i++) { auto free = [&](int x, int y) { return x < A && y < B && k[size_t(y) * A + x] >= 2 && k[size_t(y) * A + x] < 9 && !done[size_t(y) * A + x]; }; if (!free(i, j)) continue; int i1 = i + 1, j1 = j + 1; while (i1 - i < 40 && free(i1, j) && flat(i, j, i1 + 1, j1)) i1++; while (j1 - j < 40) { bool ok = true; for (int x = i; x < i1 && ok; x++) ok = free(x, j1); if (!ok || !flat(i, j, i1, j1 + 1)) break; j1++; } for (int y = j; y < j1; y++) for (int x = i; x < i1; x++) done[size_t(y) * A + x] = 1;
        fprintf(f, "%g %g %g %g %.3f %.3f %.3f %.3f\n", X0 + i * S, Y0 + j * S, X0 + i1 * S, Y0 + j1 * S, Z(i, j), Z(i1, j), Z(i1, j1), Z(i, j1)); n++; }
    for (auto& e : gFoot) fprintf(f, "# %d %d %d\n", e.first.first, e.first.second, e.second);
    fclose(f); printf("floors: %zu pieces, %.0f square metres of plots that lie open, %.0f under houses left bare (%.0f s)\n", n, open * .25, bare * .25, nowSeconds() - t); return 0;
}
