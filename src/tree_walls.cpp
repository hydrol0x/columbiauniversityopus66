// No tree grows into a house. The trees are copies of a few models, so no limb can be cut for one wall alone: instead each copy that would reach into a building gets one or two upright planes before the walls,
// and gbuffer.vert (bent()) lets everything that would pass them come to rest softly in front of them: limb, twig and leaf together, so that nothing is cut off or left hanging, as crowns flatten before a house.
// The planes travel in Inst::hh, which trees do not use: -(2 + code), code = angle (64 steps) and distance (.2 m steps) of the first plane, then of the second x 4096; distance 0: none.
#include "world.h"
#include "load.h"
#include "tree_walls.h"
#include "treelamps.h"
#include <algorithm>
#include <unordered_map>
namespace {
const float KEEP = .30f;      // what stays free before the wall
struct Plane { int a = 0, d = 0; vec2 n() const { const float t = float(a) * PI / 32; return {std::cos(t), std::sin(t)}; } float at() const { return float(d) * .2f; } };
float decode(int code) { return -(2.f + float(code)); }
}
vec2 bentBy(const Inst& i, vec2 q) {      // the same words as in gbuffer.vert. q: from the foot of the tree, in the world's directions
    if (i.hh > -1.5f) return q; const int code = int(-i.hh - 1.5f); for (int c : {code & 4095, code >> 12}) { const float d = float(c >> 6) * .2f; if (d <= 0) continue; const float t = float(c & 63) * PI / 32, soft = std::min(2.8f, d * .62f), a = d - soft; const vec2 n{std::cos(t), std::sin(t)}; const float x = dot(q, n); if (x > a) q = q + n * (a + soft * (1 - std::exp(-(x - a) / soft)) - x); }
    return q;
}
void keepOffWalls(World& w) {
    const double t0 = nowSeconds(); auto is = [](const std::string& s, const char* p) { return s.rfind(p, 0) == 0; }; static const char* PARTS[] = {"trefar_", "tree_", "bole_", "shoot_", "twig_", "twigfar_", "leaf_", "leaffar_", "dry_", "wire_"};
    struct One { int proto, i; }; std::vector<One> T; std::unordered_map<std::string, std::vector<vec3>> shape; auto key = [](vec3 p) { return int64_t(std::lround(p.x * 20)) * 4000000 + int64_t(std::lround(p.y * 20)); }; std::unordered_map<int64_t, float> code;
    for (size_t k = 0; k < w.protos.size(); k++) if (is(w.protos[k].name, "tree_") && !w.inst[k].empty()) { const std::string n = w.protos[k].name.substr(5); auto& S = shape[n]; for (const char* q : {"tree_", "twig_", "leaf_"}) { const int id = w.proto(q + n); if (id < 0) continue; const auto& v = w.protos[size_t(id)].lod[0].v; const size_t step = std::max<size_t>(1, v.size() / 500); for (size_t j = 0; j < v.size(); j += step) if (v[j].p.z > 1) S.push_back(v[j].p); } for (size_t i = 0; i < w.inst[k].size(); i++) T.push_back({int(k), int(i)}); }
    struct Res { float hh = 0; int in0 = 0, in1 = 0, all = 0; bool odd = false, lost = false; }; std::vector<Res> R(T.size());
    // cell: where houses stand, from the foot of the tree. Up to two planes before them
    auto planes = [](std::vector<vec2> cell, float least) { int made = 0;
        for (int turn = 0; turn < 2 && !cell.empty(); turn++) {      // the nearest point of a house shows straight at its nearest wall
            vec2 m = cell[0]; for (auto& v : cell) if (dot(v, v) < dot(m, m)) m = v; if (length(m) < least) return turn ? made : 0; Plane best; float most = -1; const int a0 = int(std::lround(std::atan2(m.y, m.x) * 32 / PI));
            for (int a = a0 - 10; a <= a0 + 10; a++) { Plane p; p.a = (a + 128) & 63; const vec2 n = p.n(); float near = 1e9f; for (auto& v : cell) if (dot(v, n) > .35f * length(v) && dot(v, n) < near) near = dot(v, n); near -= KEEP; if (near > most) { most = near; best = p; } }      // the wall itself, not its corner: the direction in which it begins farthest off
            best.d = std::clamp(int(most / .2f), 1, 63); const vec2 n = best.n(); made |= (best.d << 6 | best.a) << (12 * turn); const float at = best.at(); cell.erase(std::remove_if(cell.begin(), cell.end(), [&](vec2 v) { return dot(v, n) > at; }), cell.end()); }
        return made; };
    parallelFor(int(T.size()), [&](int q) {
        const Inst& i = w.inst[size_t(T[size_t(q)].proto)][size_t(T[size_t(q)].i)]; const auto& S = shape[w.protos[size_t(T[size_t(q)].proto)].name.substr(5)]; Res& r = R[size_t(q)]; const float c = std::cos(i.yaw), s = std::sin(i.yaw), kx = i.scale * (1 + (i.hw > 1.5f ? 0 : i.hw)); std::vector<vec3> P; P.reserve(S.size()); float reach = 0, lo = 1e9f; std::vector<float> zs;
        for (auto& v : S) { const vec3 p{(v.x * c - v.y * s) * kx, (v.x * s + v.y * c) * kx, v.z * i.scale}; P.push_back(p); reach = std::max(reach, length(vec2{p.x, p.y})); zs.push_back(p.z); } if (zs.empty()) return; std::nth_element(zs.begin(), zs.begin() + long(zs.size() / 4), zs.end()); lo = zs[zs.size() / 4]; const vec2 o{i.p.x, i.p.y};
        auto inside = [&](const Inst& e) { int n = 0; for (auto& p : P) { const vec2 b = bentBy(e, {p.x, p.y}); n += roofAt(o + b, -1) > i.p.z + p.z; } return n; }; Inst plain = i; plain.hh = 0; r.all = int(P.size()); r.in0 = r.in1 = inside(plain); if (!r.in0) return; if (r.in0 == r.all && roofAt(o, -1) > i.p.z + 2) { r.lost = true; r.in1 = 0; return; }      /* the register has put it into the house: nobody can see it */
        std::vector<vec2> cell; const int N = int(reach / .3f) + 1; for (int y = -N; y <= N; y++) for (int x = -N; x <= N; x++) { const vec2 v{x * .3f, y * .3f}; if (length(v) < reach + .3f && roofAt(o + v, -1) > i.p.z + lo) cell.push_back(v); }
        const int made = planes(cell, .9f); r.odd = !made;
        if (!made) return; Inst e = i; e.hh = decode(made); r.in1 = inside(e); if (r.in1 < r.in0) r.hh = e.hh; else r.in1 = r.in0; });
    // A few seem to stand inside a house: its outline in the survey is larger than what is built, or it begins right at the trunk. For them the walls that are drawn count, and a point is behind one if it lies farther out in the same direction
    std::vector<size_t> odd; for (size_t q = 0; q < T.size(); q++) if (R[q].lost) continue; else if (R[q].odd || R[q].in1 * 100 > R[q].all) odd.push_back(q); auto& V = w.st.v; auto& I = w.st.i;
    parallelFor(int(odd.size()), [&](int o) {
        const size_t q = odd[size_t(o)]; const Inst& i = w.inst[size_t(T[q].proto)][size_t(T[q].i)]; Res& r = R[q]; const float c = std::cos(i.yaw), s = std::sin(i.yaw), kx = i.scale * (1 + (i.hw > 1.5f ? 0 : i.hw)); std::vector<vec3> P; float reach = 0; for (auto& v : shape[w.protos[size_t(T[q].proto)].name.substr(5)]) { P.push_back({(v.x * c - v.y * s) * kx, (v.x * s + v.y * c) * kx, v.z * i.scale}); reach = std::max(reach, length(vec2{P.back().x, P.back().y})); }
        std::vector<vec2> cell; std::vector<vec3> wall; for (size_t k = 0; k + 2 < I.size(); k += 3) { const vec3 a = V[I[k]].p - i.p, b = V[I[k + 1]].p - i.p, d = V[I[k + 2]].p - i.p, lo = vmin(a, vmin(b, d)), hi = vmax(a, vmax(b, d)); if (lo.x > reach || lo.y > reach || hi.x < -reach || hi.y < -reach || hi.z < 2.5f || lo.z > 9) continue; const vec3 n = cross(b - a, d - a); if (std::fabs(n.z) > .5f * length(n) || length(n) < .1f || hi.z - lo.z < .6f) continue;
            const int N = std::clamp(int(std::max({length(b - a), length(d - a), length(d - b)}) / .25f) + 1, 1, 160); for (int x = 0; x <= N; x++) for (int y = 0; x + y <= N; y++) { const vec3 e = a + (b - a) * (float(x) / N) + (d - a) * (float(y) / N); if (e.z > 2 && e.z < 12 && std::fabs(e.x) < reach && std::fabs(e.y) < reach) wall.push_back(e); } }
        float first[128]; std::fill(first, first + 128, 1e9f); for (auto& e : wall) { const float d = length(vec2{e.x, e.y}); auto& f = first[int((std::atan2(e.y, e.x) / PI + 1) * 64) & 127]; f = std::min(f, d); cell.push_back({e.x, e.y}); }
        auto behind = [&](const Inst& e) { int n = 0; for (auto& p : P) { const vec2 b = bentBy(e, {p.x, p.y}); n += p.z < 12 && length(b) > first[int((std::atan2(b.y, b.x) / PI + 1) * 64) & 127] + .05f; } return n; };
        Inst e = i; e.hh = 0; r.in0 = r.in1 = behind(e); r.hh = 0; if (!r.in0) return; const int made = planes(cell, .12f); if (!made) return; e.hh = decode(made); const int left = behind(e); if (left < r.in0) { r.in1 = left; r.hh = e.hh; } });
    int n0 = 0, n1 = 0, b0 = 0, b1 = 0, gone = 0; for (size_t q = 0; q < T.size(); q++) { const Res& r = R[q]; const Inst& i = w.inst[size_t(T[q].proto)][size_t(T[q].i)]; n0 += r.in0 > 0; n1 += r.in1 > 0; b0 += r.in0 * 50 > r.all; b1 += r.in1 * 50 > r.all; if (r.lost) code[key(i.p)] = 0, gone++; else if (r.hh != 0) code[key(i.p)] = r.hh; if (getenv("TREEWALLS") && r.in0) fprintf(stderr, "wall %s %.1f %.1f: %d -> %d of %d\n", w.protos[size_t(T[q].proto)].name.c_str(), i.p.x, i.p.y, r.in0, r.in1, r.all); }
    if (!getenv("NOTREEWALLS")) for (size_t k = 0; k < w.protos.size(); k++) for (const char* p : PARTS) if (is(w.protos[k].name, p)) { auto& L = w.inst[k]; size_t to = 0; for (size_t j = 0; j < L.size(); j++) { Inst i = L[j]; if (auto it = code.find(key(i.p)); it != code.end() && i.hh == 0) { if (it->second == 0) continue; i.hh = it->second; } L[to++] = i; } L.resize(to); break; }
    if (!getenv("NOTREEWALLS")) bendStrings([&](vec3 p) { auto it = code.find(key(p)); return it == code.end() ? 0.f : it->second; });
    fprintf(stderr, "trees and walls: of %zu trees %d reached into a house (%d with more than a fiftieth), now %d (%d); %zu bent, %d that stood inside one are left out, %.2fs\n", T.size(), n0, b0, n1, b1, code.size() - size_t(gone), gone, nowSeconds() - t0);
}
