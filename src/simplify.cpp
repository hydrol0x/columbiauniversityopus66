// Coarser versions of a mesh. Corners are welded by place, every place remembers the planes of the faces round it, and an edge may be collapsed onto one of its ends
// as long as that end lies within the allowed distance of all of them. Edges between two colours or materials in one plane, and open edges, count as planes too, so that
// borders stay where they are. A corner keeps the normal and colour of its own face; its place in the texture is worked out anew from that face.
#include "simplify.h"
#include <algorithm>
#include <unordered_map>
static vec3 areaV(vec3 a, vec3 b, vec3 c) { return cross(b - a, c - a); }
bool Simplifier::alike(const Vtx& a, const Vtx& b) const { if (a.mat != b.mat) return false; for (int k = 0; k < 3; k++) if (std::abs(int(a.c[k]) - b.c[k]) > 6) return false; for (int k = 0; k < 4; k++) if (std::abs(int(a.ex[k]) - b.ex[k]) > 12) return false; return true; }
Simplifier::Simplifier(const Vtx* v, const uint32_t* tris, size_t n, Mode m, const std::function<bool(uint32_t)>& lock) : V(v), mode(m) {
    const size_t N = n / 3 * 3; pid.reserve(N); vid.reserve(N); vec3 lo{1e9f, 1e9f, 1e9f}, hi = lo * -1; for (size_t k = 0; k < N; k++) { lo = vmin(lo, v[tris[k]].p); hi = vmax(hi, v[tris[k]].p); } org = m == DEPTH || m == SURFACE ? (lo + hi) * .5f : vec3{0, 0, 0};
    // weld by place (a quarter of a millimetre); parts that are stretched, by what they are fastened to as well
    size_t cap = 16; while (cap < N * 2) cap *= 2; std::vector<uint32_t> slot(cap, ~0u); std::vector<std::array<int32_t, 4>> key; std::vector<uint32_t> of; { uint32_t mx = 0; for (size_t k = 0; k < N; k++) mx = std::max(mx, tris[k]); if (size_t(mx) < N * 8) of.assign(size_t(mx) + 1, ~0u); }
    auto weld = [&](uint32_t i) { const Vtx& x = v[i]; vec3 p = x.p - org; std::array<int32_t, 4> k{int32_t(std::lround(p.x * 4000)), int32_t(std::lround(p.y * 4000)), int32_t(std::lround(p.z * 4000)), 0};
        if (m == KIT) { float u[2] = {x.u, x.v}; uint32_t b[2]; memcpy(b, u, 8); k[3] = int32_t((b[0] * 31 ^ b[1]) * 0x9E3779B1u ^ x.ex[0]); p.x += x.u * .6f; p.z += x.v * 1.1f + (x.ex[0] - 128) / 127.f * .6f; }
        uint64_t h = (uint64_t(uint32_t(k[0])) * 0x9E3779B97F4A7C15ull) ^ (uint64_t(uint32_t(k[1])) * 0xC2B2AE3D27D4EB4Full) ^ (uint64_t(uint32_t(k[2])) * 0x165667B19E3779F9ull) ^ uint64_t(uint32_t(k[3])) * 0x27D4EB2F165667C5ull; h ^= h >> 31;
        for (size_t s = h & (cap - 1);; s = (s + 1) & (cap - 1)) { if (slot[s] == ~0u) { slot[s] = uint32_t(key.size()); key.push_back(k); place.push_back(p); anchor.push_back(uint32_t(k[3])); fix.push_back(0); return slot[s]; } if (key[slot[s]] == k) return slot[s]; } };
    for (size_t k = 0; k + 2 < N + 0; k += 3) { uint32_t p[3]; for (int j = 0; j < 3; j++) { uint32_t i = tris[k + j]; if (!of.empty() && of[i] != ~0u) p[j] = of[i]; else { p[j] = weld(i); if (!of.empty()) of[i] = p[j]; if (lock && lock(i)) fix[p[j]] = 1; } } if (p[0] == p[1] || p[1] == p[2] || p[0] == p[2]) continue; for (int j = 0; j < 3; j++) { pid.push_back(p[j]); vid.push_back(tris[k + j]); } }
    live = pid.size() / 3; quadrics();
}
void Simplifier::quadrics() {
    const size_t T = pid.size() / 3, P = place.size(); dead.assign(T, 0); next.assign(T * 3, -1); head.assign(P, -1); tail.assign(P, -1); open.assign(P, 0); q.assign(P, Q());
    for (size_t c = 0; c < T * 3; c++) { uint32_t p = pid[c]; if (tail[p] < 0) head[p] = int(c); else next[size_t(tail[p])] = int(c); tail[p] = int(c); }
    std::vector<vec3> N(T); std::vector<uint8_t> thin(T); for (size_t t = 0; t < T; t++) { vec3 a = place[pid[t * 3]], b = place[pid[t * 3 + 1]], c = place[pid[t * 3 + 2]], n = areaV(a, b, c); float l = length(n), e = std::max({length(b - a), length(c - b), length(a - c)}); N[t] = l > 0 ? n * (1 / l) : vec3{0, 0, 0}; thin[t] = l < e * 2e-4f; }
    // edges, to find those that must stay
    std::vector<std::pair<uint64_t, uint32_t>> E(T * 3); for (size_t t = 0; t < T; t++) for (int j = 0; j < 3; j++) { uint32_t a = pid[t * 3 + j], b = pid[t * 3 + (j + 1) % 3]; E[t * 3 + j] = {uint64_t(std::min(a, b)) << 32 | std::max(a, b), uint32_t(t * 3 + j)}; } std::sort(E.begin(), E.end());
    std::vector<uint8_t> rim(T * 3, 0); for (size_t i = 0; i < E.size();) { size_t j = i + 1; while (j < E.size() && E[j].first == E[i].first) j++; bool need = true; if (j - i > 1) { need = false; bool flat = true; const uint32_t c0 = E[i].second, t0 = c0 / 3; for (size_t k = i + 1; k < j; k++) flat &= std::fabs(dot(N[E[k].second / 3], N[t0])) > .97f; if (flat && mode != DEPTH) for (size_t k = i + 1; k < j && !need; k++) { const uint32_t c1 = E[k].second, t1 = c1 / 3; auto at = [&](uint32_t t, uint32_t p) -> const Vtx& { for (int s = 0; s < 2; s++) if (pid[t * 3 + s] == p) return vx(vid[t * 3 + s]); return vx(vid[t * 3 + 2]); }; for (uint32_t p : {uint32_t(E[i].first >> 32), uint32_t(E[i].first)}) need |= !alike(at(t0, p), at(t1, p)); } }
        if (need) for (size_t k = i; k < j; k++) { rim[E[k].second] = 1; if (j - i == 1) open[E[i].first >> 32] = open[E[i].first & 0xffffffffu] = 1; } i = j; }
    std::vector<vec4> seen; for (size_t p = 0; p < P; p++) { seen.clear(); auto add = [&](vec3 n) { const float d = -dot(n, place[p]); for (auto& s : seen) if (std::fabs(s.x * n.x + s.y * n.y + s.z * n.z) > .9998f) return; if (seen.size() < 40) seen.push_back({n.x, n.y, n.z, d}); q[p].plane(n, d); };
        for (int c = head[p]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (!thin[t]) add(N[t]); }
        for (int c = head[p]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; const int j = c % 3; for (int s : {j, (j + 2) % 3}) if (rim[t * 3 + s] && !thin[t]) { vec3 a = place[pid[t * 3 + s]], b = place[pid[t * 3 + (s + 1) % 3]]; add(normalize(cross(N[t], b - a))); } } }
}
bool Simplifier::collapse(uint32_t u, uint32_t v) {
    const vec3 pv = place[v]; const float turn = mode == DEPTH ? .1f : .5f;
    for (int c = head[u]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; const uint32_t* p = &pid[t * 3]; if (p[0] == v || p[1] == v || p[2] == v) continue; const int j = c % 3; const vec3 a = place[p[(j + 1) % 3]], b = place[p[(j + 2) % 3]], n0 = areaV(place[u], a, b), n1 = areaV(pv, a, b); const float l0 = length(n0), l1 = length(n1); if (dot(n0, n1) < turn * l0 * l1 || l1 < l0 * 1e-4f) return false; }
    std::array<std::pair<uint32_t, uint32_t>, 16> map; size_t nm = 0; std::array<std::pair<uint32_t, uint32_t>, 8> gone; size_t ng = 0;
    if (mode != DEPTH) for (int c = head[u]; c >= 0 && ng < gone.size(); c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; for (int j = 0; j < 3; j++) if (pid[t * 3 + j] == v) { gone[ng++] = {vid[size_t(c)], vid[t * 3 + j]}; break; } }
    for (int c = head[u]; c >= 0; c = next[size_t(c)]) { const size_t t = size_t(c) / 3; if (dead[t]) continue; uint32_t* p = &pid[t * 3]; if (p[0] == v || p[1] == v || p[2] == v) { dead[t] = 1; live--; continue; }
        if (mode != DEPTH) { const uint32_t w = vid[size_t(c)]; uint32_t to = ~0u; for (size_t k = 0; k < nm; k++) if (map[k].first == w) { to = map[k].second; break; }
            if (to == ~0u) { const Vtx& W = vx(w); const vec3 nw = unpackN(W.n); for (size_t k = 0; k < ng && to == ~0u; k++) if (gone[k].first == w) to = gone[k].second; for (size_t k = 0; k < ng && to == ~0u; k++) { const Vtx& G = vx(gone[k].first); if (alike(G, W) && dot(unpackN(G.n), nw) > .98f && (mode == KIT || std::fabs(G.u - W.u) + std::fabs(G.v - W.v) < .02f)) to = gone[k].second; }
                if (to == ~0u) {      // no neighbour to take it from: the same corner, moved
                    Vtx n = W; n.p = pv + org; if (mode == KIT) { n.p = pv - vec3{W.u * .6f, 0, W.v * 1.1f + (W.ex[0] - 128) / 127.f * .6f}; } else { const int j = c % 3; const uint32_t ia = vid[t * 3 + (j + 1) % 3], ib = vid[t * 3 + (j + 2) % 3]; const Vtx &A = vx(ia), &B = vx(ib); const vec3 a = place[p[(j + 1) % 3]], b = place[p[(j + 2) % 3]], e0 = a - place[u], e1 = b - place[u], d = pv - place[u]; const double d00 = dot(e0, e0), d01 = dot(e0, e1), d11 = dot(e1, e1), d20 = dot(d, e0), d21 = dot(d, e1), D = d00 * d11 - d01 * d01; if (D > 1e-12 && D > 1e-6 * d00 * d11) { const float s = float((d11 * d20 - d01 * d21) / D), r = float((d00 * d21 - d01 * d20) / D); n.u += (A.u - W.u) * s + (B.u - W.u) * r; n.v += (A.v - W.v) * s + (B.v - W.v) * r; } }
                    for (int o = head[v]; o >= 0 && to == ~0u; o = next[size_t(o)]) { if (dead[size_t(o) / 3]) continue; const Vtx& O = vx(vid[size_t(o)]); if (alike(O, n) && dot(unpackN(O.n), nw) > .98f && (mode == KIT || std::fabs(O.u - n.u) + std::fabs(O.v - n.v) < .02f)) to = vid[size_t(o)]; }
                    if (to == ~0u) { to = uint32_t(made.size()) | 0x80000000u; made.push_back(n); } }
                if (nm < map.size()) map[nm++] = {w, to}; }
            vid[size_t(c)] = to; }
        pid[size_t(c)] = v; }
    if (head[u] >= 0) { if (tail[v] < 0) head[v] = head[u]; else next[size_t(tail[v])] = head[u]; tail[v] = tail[u]; } head[u] = tail[u] = -1; for (int k = 0; k < 10; k++) q[v].a[k] += q[u].a[k]; if (open[u]) open[v] = 1; return true;
}
int Simplifier::pass(double lim) {
    struct C { float key; uint32_t u, v; }; std::vector<C> L; const size_t T = pid.size() / 3; const double lk = lim * 1e-3;
    for (size_t t = 0; t < T; t++) { if (dead[t]) continue; for (int j = 0; j < 3; j++) { const uint32_t a = pid[t * 3 + j], b = pid[t * 3 + (j + 1) % 3]; if (a > b && !(open[a] && open[b])) continue; if ((fix[a] && fix[b]) || anchor[a] != anchor[b]) continue; const double ab = fix[a] ? 1e9 : q[a].at(place[b]), ba = fix[b] ? 1e9 : q[b].at(place[a]), m = std::min(ab, ba); if (m > lim) continue; const vec3 d = place[a] - place[b]; const float key = float(m + lk * std::min(1., double(dot(d, d)))); if (ab <= ba) L.push_back({key, a, b}); else L.push_back({key, b, a}); } }
    std::sort(L.begin(), L.end(), [](const C& a, const C& b) { return a.key != b.key ? a.key < b.key : a.u != b.u ? a.u < b.u : a.v < b.v; });
    std::vector<uint8_t> grown(place.size(), 0); int n = 0; for (auto& c : L) { if (head[c.u] < 0 || head[c.v] < 0 || grown[c.u]) continue; if (collapse(c.u, c.v)) { grown[c.v] = 1; n++; } } return n;
}
void Simplifier::squeeze() {      // leave out what is gone and hang the rest up anew, keeping what every place remembers
    const size_t T = pid.size() / 3; size_t k = 0; for (size_t t = 0; t < T; t++) if (!dead[t]) { if (k != t) for (int j = 0; j < 3; j++) { pid[k * 3 + j] = pid[t * 3 + j]; vid[k * 3 + j] = vid[t * 3 + j]; } k++; }
    pid.resize(k * 3); vid.resize(k * 3); dead.assign(k, 0); next.assign(k * 3, -1); std::fill(head.begin(), head.end(), -1); std::fill(tail.begin(), tail.end(), -1); for (size_t c = 0; c < k * 3; c++) { uint32_t p = pid[c]; if (tail[p] < 0) head[p] = int(c); else next[size_t(tail[p])] = int(c); tail[p] = int(c); } live = k;
}
void Simplifier::prune(float d) {      // pieces that are smaller than d in every direction
    std::vector<uint32_t> up(place.size()); for (size_t k = 0; k < up.size(); k++) up[k] = uint32_t(k); auto root = [&](uint32_t a) { while (up[a] != a) a = up[a] = up[up[a]]; return a; };
    const size_t T = pid.size() / 3; for (size_t t = 0; t < T; t++) if (!dead[t]) for (int j = 1; j < 3; j++) { uint32_t a = root(pid[t * 3]), b = root(pid[t * 3 + j]); if (a != b) up[std::max(a, b)] = std::min(a, b); }
    std::vector<vec3> lo(place.size(), {1e9f, 1e9f, 1e9f}), hi(place.size(), {-1e9f, -1e9f, -1e9f}); for (size_t t = 0; t < T; t++) if (!dead[t]) { uint32_t r = root(pid[t * 3]); for (int j = 0; j < 3; j++) { lo[r] = vmin(lo[r], place[pid[t * 3 + j]]); hi[r] = vmax(hi[r], place[pid[t * 3 + j]]); } }
    for (size_t t = 0; t < T; t++) if (!dead[t]) { uint32_t r = root(pid[t * 3]); if (length(hi[r] - lo[r]) < d) { dead[t] = 1; live--; } }
}
size_t Simplifier::level(float err) {
    for (int k = 0; k < 16; k++) { const size_t before = live; const int n = pass(double(err) * err); squeeze(); if (n * 50 < int(before) / 2 || n < 4) break; } if (mode != TREE) { prune(err * 1.5f); squeeze(); } return live;
}
void Simplifier::write(std::vector<uint32_t>& idx, std::vector<Vtx>& extra, uint32_t base) {
    const size_t T = pid.size() / 3; if (mode == DEPTH) { for (size_t t = 0; t < T; t++) if (!dead[t]) idx.insert(idx.end(), {pid[t * 3], pid[t * 3 + 1], pid[t * 3 + 2]}); return; }
    sent.resize(made.size(), ~0u); for (size_t t = 0; t < T; t++) if (!dead[t]) for (int j = 0; j < 3; j++) { uint32_t i = vid[t * 3 + j]; if (i & 0x80000000u) { uint32_t& n = sent[i & 0x7fffffffu]; if (n == ~0u) { n = base + uint32_t(extra.size()); extra.push_back(made[i & 0x7fffffffu]); } i = n; } idx.push_back(i); }
}
// after Sander, Nehab and Barczak, "Fast triangle reordering for vertex locality and reduced overdraw", 2007
void cacheOrder(uint32_t* idx, size_t n) {
    const size_t T = n / 3; if (T < 3) return; const int K = 24; std::unordered_map<uint32_t, uint32_t> num; std::vector<uint32_t> id, loc(n); num.reserve(n); for (size_t k = 0; k < n; k++) { auto it = num.emplace(idx[k], uint32_t(id.size())); if (it.second) id.push_back(idx[k]); loc[k] = it.first->second; }
    const size_t V = id.size(); std::vector<uint32_t> off(V + 1, 0), adj(n), left(V, 0); for (uint32_t v : loc) off[v + 1]++, left[v]++; for (size_t v = 0; v < V; v++) off[v + 1] += off[v]; { auto o = off; for (size_t k = 0; k < n; k++) adj[o[loc[k]]++] = uint32_t(k / 3); }
    std::vector<int> stamp(V, 0); std::vector<uint8_t> used(T, 0); std::vector<uint32_t> stack, near, out; out.reserve(n); int s = K + 1; size_t cur = 0; int f = 0;
    while (f >= 0) { near.clear(); for (uint32_t k = off[f]; k < off[f + 1]; k++) { const uint32_t t = adj[k]; if (used[t]) continue; used[t] = 1; for (int j = 0; j < 3; j++) { const uint32_t v = loc[t * 3 + j]; out.push_back(v); stack.push_back(v); near.push_back(v); left[v]--; if (s - stamp[v] > K) stamp[v] = s++; } }
        int best = -1, bp = -1; for (uint32_t v : near) if (left[v]) { int p = 0; if (s - stamp[v] + 2 * int(left[v]) <= K) p = s - stamp[v]; if (p > bp) { bp = p; best = int(v); } }
        while (best < 0 && !stack.empty()) { const uint32_t v = stack.back(); stack.pop_back(); if (left[v]) best = int(v); } while (best < 0 && cur < V) { if (left[cur]) best = int(cur); cur++; } f = best; }
    for (size_t k = 0; k < n; k++) idx[k] = id[out[k]];
}
