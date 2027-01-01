#include "bvh.h"
#include <array>
#include <cstring>
#include <numeric>
void Bvh::pressTris(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, const std::vector<uint32_t>& ix) {
    const size_t n = ix.size(), nb = (n + BLOCK - 1) / BLOCK; of.resize(n * 3); made.resize(n); base.assign(nb, 0); std::vector<std::vector<vec3>> own(nb); std::vector<Tri>().swap(tris);
    parallelFor(int(nb), [&](int b) { static thread_local std::vector<uint32_t> tab; tab.assign(1 << 17, ~0u); auto& P = own[size_t(b)]; for (size_t k = size_t(b) * BLOCK; k < std::min(n, size_t(b + 1) * BLOCK); k++) { made[k] = uint8_t(ids[ix[k]]); for (size_t e = 0; e < 3; e++) { const vec3 p = v[size_t(ix[k]) * 3 + e]; uint32_t w[3]; memcpy(w, &p, 12); size_t h = ((w[0] * 0x9E3779B97F4A7C15ull ^ w[1]) * 0x9E3779B97F4A7C15ull ^ w[2]) * 0x9E3779B97F4A7C15ull >> 47; while (tab[h] != ~0u && memcmp(&P[tab[h]], &p, 12)) h = (h + 1) & (tab.size() - 1); if (tab[h] == ~0u) { tab[h] = uint32_t(P.size()); P.push_back(p); } of[k * 3 + e] = uint16_t(tab[h]); } } });
    size_t sum = 0; for (size_t b = 0; b < nb; b++) { base[b] = uint32_t(sum); sum += own[b].size(); } at.resize(sum); parallelFor(int(nb), [&](int b) { std::copy(own[size_t(b)].begin(), own[size_t(b)].end(), at.begin() + long(base[size_t(b)])); std::vector<vec3>().swap(own[size_t(b)]); });
}
void Bvh::fill(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, const std::vector<uint32_t>& ix) {
    const size_t n = ix.size(); const uint32_t P0 = 65536; if (slim) pressTris(v, ids, ix); else tris.resize(n), parallelFor(int((n + P0 - 1) / P0), [&](int c) { for (size_t i = size_t(c) * P0; i < std::min(n, size_t(c + 1) * P0); i++) { const size_t q = ix[i]; tris[i] = {v[q * 3], v[q * 3 + 1] - v[q * 3], v[q * 3 + 2] - v[q * 3], ids.empty() ? ix[i] : ids[q]}; } });
    const size_t N = nodes.size(); parallelFor(int((N + P0 - 1) / P0), [&](int c) { for (size_t k = size_t(c) * P0; k < std::min(N, size_t(c + 1) * P0); k++) { Node& d = nodes[k]; if (!d.count) continue; vec3 lo{1e30f, 1e30f, 1e30f}, hi = -lo; for (uint32_t i = d.first; i < d.first + d.count; i++) for (int e = 0; e < 3; e++) { const vec3 p = v[size_t(ix[i]) * 3 + size_t(e)]; lo = vmin(lo, p); hi = vmax(hi, p); } d.lo = lo; d.hi = hi; } });
    for (size_t k = N; k--;) { Node& d = nodes[k]; if (d.count) continue; const Node &a = nodes[d.first], &b = nodes[d.first + 1]; d.lo = vmin(a.lo, b.lo); d.hi = vmax(a.hi, b.hi); }      // what hangs on a node stands behind it
}
void Bvh::build(const std::vector<vec3>& v, const std::vector<uint32_t>& ids, uint32_t leaf, std::vector<uint32_t>* order) {
    size_t n = v.size() / 3; struct P { vec3 lo, hi; vec3 c() const { return (lo + hi) * .5f; } }; std::vector<P> pr(n); std::vector<uint32_t> ix(n); std::iota(ix.begin(), ix.end(), 0u);
    const uint32_t P0 = 65536; auto all = [n](const std::function<void(size_t)>& f) { parallelFor(int((n + P0 - 1) / P0), [&](int q) { for (size_t i = size_t(q) * P0; i < std::min(n, size_t(q + 1) * P0); i++) f(i); }); };
    all([&](size_t i) { P& p = pr[i]; p.lo = vmin(v[i * 3], vmin(v[i * 3 + 1], v[i * 3 + 2])); p.hi = vmax(v[i * 3], vmax(v[i * 3 + 1], v[i * 3 + 2])); });
    nodes.clear(); if (!n) return;
    struct Job { uint32_t node, a, b; }; auto ax = [](vec3 p, int k) { return k == 0 ? p.x : k == 1 ? p.y : p.z; };
    // fills the node of a range of triangles; the place where the range is cut in two, 0 for a leaf
    auto cut = [&](const Job& j, Node& nd) -> uint32_t {
        vec3 lo{1e30f, 1e30f, 1e30f}, hi = -lo, cl = lo, ch = hi; for (uint32_t i = j.a; i < j.b; i++) { P& p = pr[ix[i]]; lo = vmin(lo, p.lo); hi = vmax(hi, p.hi); const vec3 c = p.c(); cl = vmin(cl, c); ch = vmax(ch, c); }
        nd.lo = lo; nd.hi = hi; uint32_t m = j.b - j.a; if (m <= leaf) { nd.first = j.a; nd.count = m; return 0; }
        int bk = -1, bs = 0; float best = 1e30f; const int B = 12; auto area = [](vec3 l, vec3 h) { vec3 d = h - l; return d.x < 0 ? 0.f : d.x * d.y + d.y * d.z + d.z * d.x; };
        for (int k = 0; k < 3; k++) {
            float c0 = ax(cl, k), c1 = ax(ch, k); if (c1 - c0 < 1e-5f) continue; vec3 bl[B], bh[B]; int bn[B] = {0}; for (int q = 0; q < B; q++) { bl[q] = {1e30f, 1e30f, 1e30f}; bh[q] = -bl[q]; } float sc = B / (c1 - c0) * .9999f; uint32_t step = m > 200000 ? 7 : 1;
            for (uint32_t i = j.a; i < j.b; i += step) { P& p = pr[ix[i]]; int q = std::max(0, std::min(B - 1, int((ax(p.c(), k) - c0) * sc))) /* where the middles lie one rounding step apart, far from zero, the product runs past the end */; bn[q]++; bl[q] = vmin(bl[q], p.lo); bh[q] = vmax(bh[q], p.hi); }
            float ra[B]; int rn[B]; vec3 l{1e30f, 1e30f, 1e30f}, h = -l; int c = 0; for (int q = B - 1; q > 0; q--) { l = vmin(l, bl[q]); h = vmax(h, bh[q]); c += bn[q]; ra[q] = area(l, h); rn[q] = c; } l = {1e30f, 1e30f, 1e30f}; h = -l; c = 0;
            for (int q = 1; q < B; q++) { l = vmin(l, bl[q - 1]); h = vmax(h, bh[q - 1]); c += bn[q - 1]; if (!c || !rn[q]) continue; float cost = area(l, h) * c + ra[q] * rn[q]; if (cost < best) { best = cost; bk = k; bs = q; } }
        }
        uint32_t mid; if (bk < 0) mid = (j.a + j.b) / 2; else { float c0 = ax(cl, bk), sc = B / (ax(ch, bk) - c0) * .9999f; mid = uint32_t(std::partition(ix.begin() + j.a, ix.begin() + j.b, [&](uint32_t i) { return int((ax(pr[i].c(), bk) - c0) * sc) < bs; }) - ix.begin()); if (mid == j.a || mid == j.b) mid = (j.a + j.b) / 2; } nd.count = 0; return mid;
    };
    // Every part with all that hangs on it lies in one piece behind its forerunners, so the large ranges are cut first, all of one size at a time, then the small ones side by side, each by itself, and the pieces are put together in the order one thread would have made them.
    struct Top { Job j; Node nd; int kid = -1; std::vector<Node> own; }; std::vector<Top> top(1); top[0].j = {0, 0, uint32_t(n)}; const uint32_t small = std::max(20000u, uint32_t(n / 200)); std::vector<int> now{0}, subs;
    while (!now.empty()) { std::vector<int> big, next; for (int t : now) (top[size_t(t)].j.b - top[size_t(t)].j.a <= small ? subs : big).push_back(t); std::vector<uint32_t> mid(big.size()); parallelFor(int(big.size()), [&](int q) { Top& t = top[size_t(big[size_t(q)])]; mid[size_t(q)] = cut(t.j, t.nd); });
        for (size_t q = 0; q < big.size(); q++) { const Job j = top[size_t(big[q])].j; if (!mid[q]) continue; const int k = int(top.size()); top[size_t(big[q])].kid = k; top.resize(size_t(k) + 2); top[size_t(k)].j = {0, j.a, mid[q]}; top[size_t(k) + 1].j = {0, mid[q], j.b}; next.push_back(k); next.push_back(k + 1); } now.swap(next); }
    parallelFor(int(subs.size()), [&](int q) { Top& t = top[size_t(subs[size_t(q)])]; auto& N = t.own; N.push_back({}); std::vector<Job> st{{0, t.j.a, t.j.b}};
        while (!st.empty()) { const Job j = st.back(); st.pop_back(); Node nd{}; const uint32_t mid = cut(j, nd); if (mid) { nd.first = uint32_t(N.size()); N.push_back({}); N.push_back({}); st.push_back({nd.first, j.a, mid}); st.push_back({nd.first + 1, mid, j.b}); } N[j.node] = nd; } }); std::vector<P>().swap(pr);      // half a gigabyte for the walker, not needed for putting the pieces together
    size_t sum = 1; for (auto& t : top) sum += t.kid >= 0 ? 2 : t.own.empty() ? 0 : t.own.size() - 1; nodes.reserve(sum); nodes.push_back({}); std::vector<std::pair<int, uint32_t>> st{{0, 0}};
    while (!st.empty()) { const auto [k, at] = st.back(); st.pop_back(); Top& t = top[size_t(k)]; const uint32_t f = uint32_t(nodes.size()); if (t.kid >= 0) { t.nd.first = f; nodes[at] = t.nd; nodes.push_back({}); nodes.push_back({}); st.push_back({t.kid, f}); st.push_back({t.kid + 1, f + 1}); continue; }
        if (t.own.empty()) { nodes[at] = t.nd; continue; } for (auto& x : t.own) if (!x.count) x.first += f - 1; nodes[at] = t.own[0]; nodes.insert(nodes.end(), t.own.begin() + 1, t.own.end()); std::vector<Node>().swap(t.own); }
    fill(v, ids, ix); if (order) order->swap(ix);
}
static inline float slab(const Bvh::Node& n, vec3 o, vec3 inv, float tm) { float a = (n.lo.x - o.x) * inv.x, b = (n.hi.x - o.x) * inv.x, c = (n.lo.y - o.y) * inv.y, d = (n.hi.y - o.y) * inv.y, e = (n.lo.z - o.z) * inv.z, f = (n.hi.z - o.z) * inv.z; float t0 = std::max(std::max(std::min(a, b), std::min(c, d)), std::max(std::min(e, f), 0.f)), t1 = std::min(std::min(std::max(a, b), std::max(c, d)), std::min(std::max(e, f), tm)); return t0 <= t1 ? t0 : 1e30f; }
static inline bool hitTri(const Bvh::Tri& t, vec3 o, vec3 d, float tm, float& out, float& det) { vec3 p = cross(d, t.e2); det = dot(t.e1, p); if (std::fabs(det) < 1e-12f) return false; float iv = 1 / det; vec3 s = o - t.a; float u = dot(s, p) * iv; if (u < 0 || u > 1) return false; vec3 q = cross(s, t.e1); float v = dot(d, q) * iv; if (v < 0 || u + v > 1) return false; out = dot(t.e2, q) * iv; return out > 1e-4f && out < tm; }
static vec3 inverse(vec3 d) { return {1 / (std::fabs(d.x) < 1e-9f ? 1e-9f : d.x), 1 / (std::fabs(d.y) < 1e-9f ? 1e-9f : d.y), 1 / (std::fabs(d.z) < 1e-9f ? 1e-9f : d.z)}; }
template <class N, class T> static bool nearest(size_t many, N node, T tri, vec3 o, vec3 d, vec3 inv, Bvh::Hit& h) {
    if (!many || slab(node(0), o, inv, h.t) > 1e29f) return false; bool any = false; uint32_t st[64]; int s = 0; uint32_t c = 0;
    while (true) { const Bvh::Node& n = node(c); if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) { float t, det; const Bvh::Tri& q = tri(i); if (hitTri(q, o, d, h.t, t, det)) { h.t = t; h.id = q.id; h.back = det < 0; h.n = cross(q.e1, q.e2); h.top = q.a.z + std::max(0.f, std::max(q.e1.z, q.e2.z)); any = true; } } } else { float a = slab(node(n.first), o, inv, h.t), b = slab(node(n.first + 1), o, inv, h.t); uint32_t x = n.first, y = n.first + 1; if (b < a) { std::swap(a, b); std::swap(x, y); } if (a < 1e29f) { if (b < 1e29f && s < 63) st[s++] = y; c = x; continue; } } if (!s) break; c = st[--s]; }
    return any;
}
template <class N, class T> static bool hidden(size_t many, N node, T tri, vec3 o, vec3 d, vec3 inv, float tm) {
    if (!many) return false; uint32_t st[64]; int s = 0; st[s++] = 0;
    while (s) { const Bvh::Node& n = node(st[--s]); if (slab(n, o, inv, tm) > 1e29f) continue; if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) { float t, det; if (hitTri(tri(i), o, d, tm, t, det)) return true; } } else if (s < 62) { st[s++] = n.first; st[s++] = n.first + 1; } } return false;
}
bool Bvh::trace(vec3 o, vec3 d, float tm, Hit& h) const {
    if (also) { Hit g, q; const bool there = also->trace(o, d, tm, g), here = alone(o, d, there ? g.t : tm, q); h = here ? q : g; return here || there; } return alone(o, d, tm, h);
}
bool Bvh::alone(vec3 o, vec3 d, float tm, Hit& h) const {
    if (empty()) return false; h.t = tm; const vec3 inv = inverse(d); const auto node = [&](uint32_t k) -> const Node& { return nodes[k]; }; Tri one; bool any = nearest(nodes.size(), node, [&](uint32_t k) -> const Tri& { if (!slim) return tris[k]; one = slimTri(k); return one; } /* one piece of code for both, so that both round alike */, o, d, inv, h);
    for (auto& l : light) any |= nearest(l.knots.size(), [&](uint32_t k) { return l.node(k); }, [&](uint32_t k) { return l.tri(k); }, o, d, inv, h); if (any) h.n = normalize(h.n); return any;
}
bool Bvh::occluded(vec3 o, vec3 d, float tm) const {
    if (also && also->occluded(o, d, tm)) return true; const vec3 inv = inverse(d); const auto node = [&](uint32_t k) -> const Node& { return nodes[k]; }; Tri one; if (hidden(nodes.size(), node, [&](uint32_t k) -> const Tri& { if (!slim) return tris[k]; one = slimTri(k); return one; }, o, d, inv, tm)) return true;
    for (auto& l : light) if (hidden(l.knots.size(), [&](uint32_t k) { return l.node(k); }, [&](uint32_t k) { return l.tri(k); }, o, d, inv, tm)) return true; return false;
}
size_t Bvh::bytes() const { size_t n = nodes.size() * sizeof(Node) + tris.size() * sizeof(Tri) + at.size() * sizeof(vec3) + of.size() * 2 + made.size(); for (auto& l : light) n += l.knots.size() * sizeof(Light::Knot) + l.places.size() * 8 + l.of.size() * 4; return n; }
size_t Bvh::many() const { size_t n = tris.size() + made.size(); for (auto& l : light) n += l.of.size() / 3; return n; }
bool Bvh::Light::make(const std::vector<int32_t>& p, float steps, std::vector<uint32_t>& i, const std::vector<uint8_t>& id, const std::vector<uint32_t>& first, const std::vector<uint8_t>& count) { Making m; while (bit(m, p, steps, i, id, first, count, 1e300)) {} return m.good; }
bool Bvh::Light::bit(Making& m, const std::vector<int32_t>& p, float steps, std::vector<uint32_t>& i, const std::vector<uint8_t>& id, const std::vector<uint32_t>& first, const std::vector<uint8_t>& count, double until) {
    const size_t np = p.size() / 3, nn = first.size(), nt = id.size(); auto& k = m.k; auto& box = m.box; m.good = false; auto late = [&] { return !(k & 1023) && nowSeconds() > until; }; auto more = [&] { return m.good = true; };
    if (m.step == 0) { if (!nn || np >= 1u << 24 || nn >= 1u << 28 || nt >= 1u << 28 || i.size() != nt * 3) return false; unit = 1 / steps; places.resize(np); k = 0; m.step = 1; }
    if (m.step == 1) { for (; k < np; k++) { if (!put(p, k)) return false; if (late()) { k++; return more(); } } of.swap(i); box.resize(nn); k = nn; m.step = 2; return more(); } auto no = [&] { i.swap(of); return false; };
    // the boxes again, from the foot upwards, for every knot stands before its children: first in steps, then as shares of the whole
    if (m.step == 2) { while (k > 0) { k--; auto& b = box[k]; b = {INT32_MAX, INT32_MAX, INT32_MAX, INT32_MIN, INT32_MIN, INT32_MIN}; if (count[k] > 15) return no(); if (count[k]) { for (size_t t = first[k]; t < size_t(first[k]) + count[k] && t < nt; t++) for (int c = 0; c < 3; c++) { const uint32_t q = of[t * 3 + size_t(c)]; if (q >= np) return no(); for (int j = 0; j < 3; j++) b[size_t(j)] = std::min(b[size_t(j)], p[size_t(q) * 3 + size_t(j)]), b[size_t(j) + 3] = std::max(b[size_t(j) + 3], p[size_t(q) * 3 + size_t(j)]); } }
            else for (size_t c = first[k]; c < size_t(first[k]) + 2; c++) { if (c >= nn || c <= k) return no(); for (size_t j = 0; j < 3; j++) b[j] = std::min(b[j], box[c][j]), b[j + 3] = std::max(b[j + 3], box[c][j + 3]); } if (k && late()) return more(); }
        vec3 &o = base, &s = step; for (int j = 0; j < 3; j++) { const float wide = float(std::max<int64_t>(1, int64_t(box[0][size_t(j) + 3]) - box[0][size_t(j)])) * unit; s[j] = wide * 1.0002f / 65533; o[j] = float(box[0][size_t(j)]) * unit - s[j] * 1.5f; } knots.resize(nn); m.step = 3; return more(); }
    const vec3 &o = base, &s = step; for (; k < nn; k++) { auto& q = knots[k]; for (int j = 0; j < 3; j++) { q.lo[j] = uint16_t(clampf(std::floor((float(box[k][size_t(j)]) * unit - o[j]) / s[j] - .02f), 0, 65535)); q.hi[j] = uint16_t(clampf(std::ceil((float(box[k][size_t(j) + 3]) * unit - o[j]) / s[j] + .02f), 0, 65535)); } q.first = first[k] << 4 | count[k]; if (late()) { k++; return more(); } } for (size_t t = 0; t < nt; t++) of[t * 3] |= uint32_t(id[t]) << 24; m.good = true; return false;
}
bool Bvh::Light::put(const std::vector<int32_t>& p, size_t k) { const int64_t x = int64_t(p[k * 3]) + (1 << 21), y = int64_t(p[k * 3 + 1]) + (1 << 21), z = int64_t(p[k * 3 + 2]) + (1 << 19); if (x < 0 || y < 0 || z < 0 || x >= 1 << 22 || y >= 1 << 22 || z >= 1 << 20) return false; places[k] = uint64_t(x) | uint64_t(y) << 22 | uint64_t(z) << 44; return true; }
