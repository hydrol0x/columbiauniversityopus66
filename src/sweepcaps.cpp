// The end faces of open mouldings (MeshBuilder::sweep). Each is noted as it is made; when the world is finished they are gone through once:
//   - an end that lies in one plane with a wall (3 mm) and is covered by it is taken out, one that is covered in part goes 6 mm into its moulding: two faces in one plane flicker;
//   - with CAPCHECK=file, every end is held against the sides of its moulding: along the edge they share, two faces that look out of the same body run in opposite directions.
#include "world.h"
#include "core.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstring>
#include <functional>
#include <mutex>
#include <unordered_map>
#include <unordered_set>
void madeFewer(const std::vector<uint32_t>& gone);      // zfight.cpp
const char* madeWhere(size_t index);
extern std::atomic<long long> gSweepNs, gSweeps;      // mesh.cpp
namespace {
struct Cap { std::vector<vec3> t; vec3 out; float up; int pts; bool two; uint8_t mat; };      // its triangles, the way it should look, whether the profile runs upwards, points of the path, second end
std::vector<Cap> gCaps; std::mutex gLock; size_t gAgainst = 0; vec3 gWhere{0, 0, 0}; size_t gOld = 0;
struct K3 { int32_t x, y, z; bool operator==(const K3& o) const { return x == o.x && y == o.y && z == o.z; } };
K3 key(vec3 p) { return {int32_t(std::lround(p.x * 5000)), int32_t(std::lround(p.y * 5000)), int32_t(std::lround(p.z * 5000))}; }
uint64_t mix64(uint64_t h) { h ^= h >> 31; h *= 0x9E3779B97F4A7C15ull; return h ^ h >> 29; }
uint64_t hk(K3 k) { return mix64(mix64(mix64(uint32_t(k.x)) + uint32_t(k.y)) + uint32_t(k.z)); }
uint64_t ek(vec3 a, vec3 b) { return mix64(hk(key(a)) * 3 + hk(key(b))); }
uint64_t tk(vec3 a, vec3 b, vec3 c) { return hk(key(a)) + hk(key(b)) + hk(key(c)); }      // whichever corner comes first
struct Tally { size_t found = 0, tris = 0, good = 0, bad = 0, alone = 0, inside = 0, down = 0, two = 0, gone = 0, goneT = 0, back = 0, pair = 0; void add(const Tally& q) { found += q.found; tris += q.tris; good += q.good; bad += q.bad; alone += q.alone; inside += q.inside; down += q.down; two += q.two; gone += q.gone; goneT += q.goneT; back += q.back; pair += q.pair; } };
using Want = std::unordered_map<uint64_t, uint32_t>;
struct Bits { std::vector<uint64_t> b = std::vector<uint64_t>(1 << 14); void put(uint64_t h) { b[h >> 6 & 0x3fff] |= 1ull << (h & 63); } bool has(uint64_t h) const { return b[h >> 6 & 0x3fff] >> (h & 63) & 1; } };      // a first quick look before a hash table is asked
struct Sought { Want tri; Bits first; bool mat[256] = {}; };
const float CS = 1.5f;      // cells on the plan
uint64_t ck(int64_t x, int64_t y) { return mix64(mix64(uint64_t(x + 100000)) + uint64_t(y)); }
// Everything that runs on several threads only gathers by the number of the triangle or sets flags: the result does not hang on their order
void through(Mesh& b, const std::vector<Cap>& caps, const Sought& want, bool still, const char* name, FILE* f, Tally& T) {
    const size_t nt = b.i.size() / 3; auto P = [&](size_t t, int k) { return b.v[b.i[t * 3 + size_t(k)]].p; }; const int CH = 1 << 15, nc = int((nt + CH - 1) / CH);
    std::vector<std::vector<std::pair<uint32_t, uint32_t>>> part(static_cast<size_t>(nc)); auto each = [&](const std::function<void(int)>& fn) { if (still) parallelFor(nc, fn); else for (int c = 0; c < nc; c++) fn(c); };
    each([&](int c) { for (size_t t = size_t(c) * CH; t < std::min(nt, size_t(c + 1) * CH); t++) { const Vtx& A = b.v[b.i[t * 3]]; if (!want.mat[uint8_t(A.mat)]) continue; const uint64_t h = hk(key(A.p)); if (!want.first.has(h)) continue; const uint64_t h1 = hk(key(P(t, 1))); if (!want.first.has(h1)) continue; auto it = want.tri.find(h + h1 + hk(key(P(t, 2)))); if (it != want.tri.end()) part[size_t(c)].push_back({it->second, uint32_t(t)}); } });
    std::vector<std::vector<uint32_t>> at; std::vector<uint32_t> cs; std::vector<int32_t> slot; for (auto& p : part) for (auto& q : p) { if (slot.empty()) slot.assign(caps.size(), -1); int32_t& s = slot[q.first]; if (s < 0) { s = int32_t(cs.size()); cs.push_back(q.first); at.emplace_back(); } at[size_t(s)].push_back(q.second); }
    if (cs.empty()) return; { std::vector<uint32_t> o(cs.size()); for (size_t k = 0; k < o.size(); k++) o[k] = uint32_t(k); std::sort(o.begin(), o.end(), [&](uint32_t x, uint32_t y) { return cs[x] < cs[y]; }); std::vector<std::vector<uint32_t>> a2; std::vector<uint32_t> c2; for (uint32_t k : o) { a2.push_back(std::move(at[k])); c2.push_back(cs[k]); } at.swap(a2); cs.swap(c2); }
    const size_t n0 = cs.size(); auto N = [&](size_t t) { return normalize(cross(P(t, 1) - P(t, 0), P(t, 2) - P(t, 0))); };
    std::vector<int32_t> own(nt, -1); for (size_t c = 0; c < n0; c++) { T.found++; T.tris += at[c].size(); for (uint32_t t : at[c]) own[t] = int32_t(c); }
    if (f) {      // which way they look
        std::unordered_map<uint64_t, std::pair<int32_t, vec3>> edge; for (size_t c = 0; c < n0; c++) for (uint32_t t : at[c]) for (int k = 0; k < 3; k++) edge[ek(P(t, k), P(t, (k + 1) % 3))] = {int32_t(c), N(t)};
        std::vector<int> same(n0), opp(n0); for (size_t t = 0; t < nt; t++) { vec3 n; bool have = false; for (int k = 0; k < 3; k++) for (int r = 0; r < 2; r++) { const vec3 a = P(t, r ? (k + 1) % 3 : k), e = P(t, r ? k : (k + 1) % 3); auto it = edge.find(ek(a, e)); if (it == edge.end() || own[t] == it->second.first) continue; if (!have) { n = N(t); have = true; } if (std::fabs(dot(n, it->second.second)) > .3f) continue; (r ? opp : same)[size_t(it->second.first)]++; } }
        for (size_t c = 0; c < n0; c++) { const Cap& C = caps[cs[c]]; const vec3 n = N(at[c][0]), p = P(at[c][0], 0); { bool to = false, fro = false; for (uint32_t t : at[c]) (dot(N(t), C.out) > 0 ? to : fro) = true; if (to && fro) { T.pair++; continue; } }      /* two pieces of one moulding touch: the ends lie against each other and nobody sees them */ const bool in = dot(n, C.out) < 0; if (C.up < 0) T.down++; if (C.pts == 2) T.two++; const char* kind = nullptr;
            if (same[c] > opp[c])  /* as many of one as of the other: two mouldings that meet in one corner share the edge */ { T.bad++; kind = "against-its-sides"; } else if (opp[c]) T.good++; else { T.alone++; kind = "no-shared-edge"; } if (in) { T.inside++; kind = kind && *kind == 'a' ? kind : "inside-out-moulding"; }
            if (kind) fprintf(f, "%s %.2f %.2f %.2f points %d profile %s same %d opposite %d %s\n", kind, p.x, p.y, p.z, C.pts, C.up < 0 ? "down" : "up", same[c], opp[c], still ? madeWhere(size_t(at[c][0]) * 3) : name); }
    }
    // Which are covered: points on each end against every upright face within 3 mm that looks the same way. The points lie in cells on the plan; an upright face touches few of them
    struct Pt { vec3 p, n; uint32_t c; float w; }; std::vector<Pt> pt; std::unordered_map<uint64_t, std::vector<uint32_t>> cell; Bits full;
    for (size_t c = 0; c < n0; c++) for (uint32_t t : at[c]) { const vec3 a = P(t, 0), u = P(t, 1) - a, v = P(t, 2) - a, n = N(t); const float A = length(cross(u, v)) / 2; for (int i = 0; i < 4; i++) for (int j = 0; i + j < 4; j++) { const vec3 p = a + u * ((i + .3f) / 4.2f) + v * ((j + .3f) / 4.2f); const uint64_t h = ck(int64_t(std::floor(p.x / CS)), int64_t(std::floor(p.y / CS))); full.put(h); cell[h].push_back(uint32_t(pt.size())); pt.push_back({p, n, uint32_t(c), A / 10}); } }
    if (pt.empty()) return; std::vector<std::atomic<uint8_t>> hit(pt.size()); for (auto& h : hit) h.store(0, std::memory_order_relaxed);
    each([&](int cc) { for (size_t t = size_t(cc) * CH; t < std::min(nt, size_t(cc + 1) * CH); t++) { const vec3 a = P(t, 0), q = P(t, 1), r = P(t, 2), m = cross(q - a, r - a); const float L2 = dot(m, m); if (L2 < 1e-18f || m.z * m.z > .01f * L2) continue; const vec3 n = m * (1 / std::sqrt(L2)); const float lz = std::min({a.z, q.z, r.z}) - .004f, hz = std::max({a.z, q.z, r.z}) + .004f;
        const int64_t x0 = int64_t(std::floor((std::min({a.x, q.x, r.x}) - .004f) / CS)), x1 = int64_t(std::floor((std::max({a.x, q.x, r.x}) + .004f) / CS)), y0 = int64_t(std::floor((std::min({a.y, q.y, r.y}) - .004f) / CS)), y1 = int64_t(std::floor((std::max({a.y, q.y, r.y}) + .004f) / CS)); const float reach = CS * (std::fabs(n.x) + std::fabs(n.y)) * .5f + std::fabs(n.z) * (hz - lz) + .01f;
        for (int64_t y = y0; y <= y1; y++) for (int64_t x = x0; x <= x1; x++) { if ((x1 > x0 || y1 > y0) && std::fabs(((float(x) + .5f) * CS - a.x) * n.x + ((float(y) + .5f) * CS - a.y) * n.y) > reach) continue; const uint64_t h = ck(x, y); if (!full.has(h)) continue; auto it = cell.find(h); if (it == cell.end()) continue;
            for (uint32_t k : it->second) { const Pt& s = pt[k]; if (s.p.z < lz || s.p.z > hz || std::fabs(dot(s.p - a, n)) > .003f || dot(s.n, n) < .99f || own[t] == int32_t(s.c) || (own[t] >= 0 && own[t] > int32_t(s.c))) continue; if (dot(cross(q - a, s.p - a), n) < -1e-6f || dot(cross(r - q, s.p - q), n) < -1e-6f || dot(cross(a - r, s.p - r), n) < -1e-6f) continue; hit[k].store(1, std::memory_order_relaxed); } } } });
    std::vector<float> all(n0), hid(n0); for (size_t k = 0; k < pt.size(); k++) { all[pt[k].c] += pt[k].w; if (hit[k].load(std::memory_order_relaxed)) hid[pt[k].c] += pt[k].w; }
    std::vector<uint32_t> gone; std::unordered_map<uint32_t, bool> moved; for (size_t c = 0; c < n0; c++) { if (hid[c] <= .02f * all[c]) continue; if (hid[c] > .97f * all[c]) { T.gone++; gone.insert(gone.end(), at[c].begin(), at[c].end()); } else { T.back++; const vec3 n = N(at[c][0]); for (uint32_t t : at[c]) for (int k = 0; k < 3; k++) { const uint32_t v = b.i[t * 3 + size_t(k)]; if (!moved[v]) { moved[v] = true; b.v[v].p = b.v[v].p - n * .006f; } } } }
    if (gone.empty()) return; std::sort(gone.begin(), gone.end()); T.goneT += gone.size(); size_t to = gone[0], g = 0; for (size_t t = to; t < nt; t++) { if (g < gone.size() && gone[g] == t) { g++; continue; } if (to != t) memcpy(&b.i[to * 3], &b.i[t * 3], 12); to++; } b.i.resize(to * 3); if (still) madeFewer(gone);
}
}
void capMade(const MeshBuilder& b, size_t i0, vec3 out, float up, int pts, bool two, size_t old) { Cap c{{}, b.xn(out), up, pts, two, uint8_t(b.i.size() > i0 ? b.v[b.i[i0]].mat : 0)}; for (size_t k = i0; k < b.i.size(); k++) c.t.push_back(b.v[b.i[k]].p); vec3 sum{0, 0, 0}; for (size_t k = 0; k + 2 < c.t.size(); k += 3) sum = sum + cross(c.t[k + 1] - c.t[k], c.t[k + 2] - c.t[k]); std::lock_guard<std::mutex> l(gLock); gOld += old; if (!c.t.empty() && dot(sum, c.out) <= 0) { gAgainst++; gWhere = c.t[0]; } if (!c.t.empty()) gCaps.push_back(std::move(c)); }
void sweepCaps(World& w) {
    const double t0 = nowSeconds(); const char* out = getenv("CAPCHECK"); FILE* f = out ? fopen(out, "w") : nullptr; size_t tris = 0; 
    { std::sort(gCaps.begin(), gCaps.end(), [](const Cap& x, const Cap& y) { const size_t n = std::min(x.t.size(), y.t.size()); if (const int d = memcmp(x.t.data(), y.t.data(), n * sizeof(vec3))) return d < 0; return x.t.size() < y.t.size(); }); }      // buildings are put up on several threads: which of two ends comes first must not hang on that
    Sought want; for (size_t c = 0; c < gCaps.size(); c++) { const auto& t = gCaps[c].t; want.mat[gCaps[c].mat] = true; tris += t.size() / 3; for (auto& p : t) want.first.put(hk(key(p))); for (size_t q = 0; q + 2 < t.size(); q += 3) want.tri.emplace(tk(t[q], t[q + 1], t[q + 2]), uint32_t(c)); }
    std::unordered_set<uint64_t> tri, pts; if (f) { Bits first; for (auto& c : gCaps) for (auto& q : c.t) first.put(hk(key(q))); auto take = [&](const Mesh& m) { for (size_t t = 0; t + 2 < m.i.size(); t += 3) { const vec3 a = m.v[m.i[t]].p, q = m.v[m.i[t + 1]].p, r = m.v[m.i[t + 2]].p; const uint64_t h[3] = {hk(key(a)), hk(key(q)), hk(key(r))}; const bool in[3] = {first.has(h[0]), first.has(h[1]), first.has(h[2])}; for (int k = 0; k < 3; k++) if (in[k]) pts.insert(h[k]); if (in[0] && in[1] && in[2]) tri.insert(h[0] + h[1] + h[2]); } }; take(w.st); for (auto& p : w.protos) for (auto& l : p.lod) take(l); }      // for the list only: what is there before anything is changed
    Tally S, M; through(w.st, gCaps, want, true, "", f, S); const double t1 = nowSeconds(); { std::vector<std::pair<Mesh*, const char*>> L; for (auto& p : w.protos) for (auto& l : p.lod) if (!l.i.empty()) L.push_back({&l, p.name.c_str()}); std::vector<Tally> t(L.size()); auto one = [&](int k) { through(*L[size_t(k)].first, gCaps, want, false, L[size_t(k)].second, f, t[size_t(k)]); }; if (f) for (int k = 0; k < int(L.size()); k++) one(k); else parallelFor(int(L.size()), one, 4); for (auto& q : t) M.add(q); }
    fprintf(stderr, "ends of mouldings: %zu made (%zu triangles), %zu in the still world, %zu in models; in one plane with a wall: %zu left out (%zu triangles), %zu set back, %.2f s (models %.2f)\n", gCaps.size(), tris, S.found, M.found, S.gone + M.gone, S.goneT + M.goneT, S.back + M.back, nowSeconds() - t0, nowSeconds() - t1);
    if (f) { for (auto* T : {&S, &M}) fprintf(f, "# %s: %zu ends found, %zu triangles; look the same way as their sides %zu, against them %zu, no edge in common %zu; the whole moulding inside out %zu; profiles that run down %zu, paths of two points %zu; left out %zu (%zu triangles), set back %zu; two ends against each other %zu\n", T == &S ? "still world" : "models", T->found, T->tris, T->good, T->bad, T->alone, T->inside, T->down, T->two, T->gone, T->goneT, T->back, T->pair); fprintf(f, "# made %zu ends, %zu triangles; the ends as they were built until 26 December: %zu triangles\n", gCaps.size(), tris, gOld); 
        // the ends that no triangle was found for: the same end noted before, corners that are there under other triangles, or nothing left of it
       
        size_t cnt[4] = {}; const char* K[4] = {"there", "the-same-end-again", "corners-there-other-triangles", "nothing-there"}; for (size_t c = 0; c < gCaps.size(); c++) { const auto& t = gCaps[c].t; size_t there = 0, first1 = 0, cor = 0; for (size_t q = 0; q + 2 < t.size(); q += 3) { there += tri.count(tk(t[q], t[q + 1], t[q + 2])); auto it = want.tri.find(tk(t[q], t[q + 1], t[q + 2])); first1 += it != want.tri.end() && it->second == uint32_t(c); } for (auto& q : t) cor += pts.count(hk(key(q)));
            const int k = !first1 ? 1 : there ? 0 : cor * 2 > t.size() ? 2 : 3; cnt[k]++; if (k) fprintf(f, "unmatched %s %.2f %.2f %.2f triangles %zu there %zu corners %zu of %zu points %d material %d\n", K[k], t[0].x, t[0].y, t[0].z, t.size() / 3, there, cor, t.size(), gCaps[c].pts, int(gCaps[c].mat)); }
        fprintf(f, "# sweep(): %lld calls, %.3f s added up over all threads\n", (long long)gSweeps, double(gSweepNs) * 1e-9);
        fprintf(f, "# as built: %zu of %zu ends look against the direction of their run%s\n", gAgainst, gCaps.size(), gAgainst ? (" (last at " + std::to_string(gWhere.x) + " " + std::to_string(gWhere.y) + " " + std::to_string(gWhere.z) + ")").c_str() : "");
        for (int k = 0; k < 4; k++) fprintf(f, "# ends, %s: %zu\n", K[k], cnt[k]); fclose(f); }
    std::vector<Cap>().swap(gCaps);
}
