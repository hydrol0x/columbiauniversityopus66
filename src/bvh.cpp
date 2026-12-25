#include "bvh.h"
#include <numeric>
void Bvh::build(std::vector<vec3> v, const std::vector<uint32_t>& ids, uint32_t leaf) {
    size_t n = v.size() / 3; struct P { vec3 lo, hi; vec3 c() const { return (lo + hi) * .5f; } }; std::vector<P> pr(n); std::vector<uint32_t> ix(n); std::iota(ix.begin(), ix.end(), 0u);
    for (size_t i = 0; i < n; i++) { P& p = pr[i]; p.lo = vmin(v[i * 3], vmin(v[i * 3 + 1], v[i * 3 + 2])); p.hi = vmax(v[i * 3], vmax(v[i * 3 + 1], v[i * 3 + 2])); }
    nodes.clear(); nodes.reserve(n * 3 / leaf + 64); nodes.push_back({}); if (!n) { nodes.clear(); return; }
    struct Job { uint32_t node, a, b; }; std::vector<Job> st{{0, 0, uint32_t(n)}}; auto ax = [](vec3 p, int k) { return k == 0 ? p.x : k == 1 ? p.y : p.z; };
    while (!st.empty()) {
        Job j = st.back(); st.pop_back(); vec3 lo{1e30f, 1e30f, 1e30f}, hi = -lo, cl = lo, ch = hi; for (uint32_t i = j.a; i < j.b; i++) { P& p = pr[ix[i]]; lo = vmin(lo, p.lo); hi = vmax(hi, p.hi); const vec3 c = p.c(); cl = vmin(cl, c); ch = vmax(ch, c); }
        Node& nd = nodes[j.node]; nd.lo = lo; nd.hi = hi; uint32_t m = j.b - j.a; if (m <= leaf) { nd.first = j.a; nd.count = m; continue; }
        int bk = -1, bs = 0; float best = 1e30f; const int B = 12; auto area = [](vec3 l, vec3 h) { vec3 d = h - l; return d.x < 0 ? 0.f : d.x * d.y + d.y * d.z + d.z * d.x; };
        for (int k = 0; k < 3; k++) {
            float c0 = ax(cl, k), c1 = ax(ch, k); if (c1 - c0 < 1e-5f) continue; vec3 bl[B], bh[B]; int bn[B] = {0}; for (int q = 0; q < B; q++) { bl[q] = {1e30f, 1e30f, 1e30f}; bh[q] = -bl[q]; } float sc = B / (c1 - c0) * .9999f; uint32_t step = m > 200000 ? 7 : 1;
            for (uint32_t i = j.a; i < j.b; i += step) { P& p = pr[ix[i]]; int q = std::max(0, std::min(B - 1, int((ax(p.c(), k) - c0) * sc))) /* where the middles lie one rounding step apart, far from zero, the product runs past the end */; bn[q]++; bl[q] = vmin(bl[q], p.lo); bh[q] = vmax(bh[q], p.hi); }
            float ra[B]; int rn[B]; vec3 l{1e30f, 1e30f, 1e30f}, h = -l; int c = 0; for (int q = B - 1; q > 0; q--) { l = vmin(l, bl[q]); h = vmax(h, bh[q]); c += bn[q]; ra[q] = area(l, h); rn[q] = c; } l = {1e30f, 1e30f, 1e30f}; h = -l; c = 0;
            for (int q = 1; q < B; q++) { l = vmin(l, bl[q - 1]); h = vmax(h, bh[q - 1]); c += bn[q - 1]; if (!c || !rn[q]) continue; float cost = area(l, h) * c + ra[q] * rn[q]; if (cost < best) { best = cost; bk = k; bs = q; } }
        }
        uint32_t mid; if (bk < 0) mid = (j.a + j.b) / 2; else { float c0 = ax(cl, bk), sc = B / (ax(ch, bk) - c0) * .9999f; mid = uint32_t(std::partition(ix.begin() + j.a, ix.begin() + j.b, [&](uint32_t i) { return int((ax(pr[i].c(), bk) - c0) * sc) < bs; }) - ix.begin()); if (mid == j.a || mid == j.b) mid = (j.a + j.b) / 2; }
        uint32_t f = uint32_t(nodes.size()); nodes[j.node].first = f; nodes[j.node].count = 0; nodes.push_back({}); nodes.push_back({}); st.push_back({f, j.a, mid}); st.push_back({f + 1, mid, j.b});
    }
    std::vector<P>().swap(pr); nodes.shrink_to_fit(); tris.resize(n); for (size_t i = 0; i < n; i++) { uint32_t q = ix[i]; tris[i] = {v[q * 3], v[q * 3 + 1] - v[q * 3], v[q * 3 + 2] - v[q * 3], ids.empty() ? q : ids[q]}; }
}
static inline float slab(const Bvh::Node& n, vec3 o, vec3 inv, float tm) { float a = (n.lo.x - o.x) * inv.x, b = (n.hi.x - o.x) * inv.x, c = (n.lo.y - o.y) * inv.y, d = (n.hi.y - o.y) * inv.y, e = (n.lo.z - o.z) * inv.z, f = (n.hi.z - o.z) * inv.z; float t0 = std::max(std::max(std::min(a, b), std::min(c, d)), std::max(std::min(e, f), 0.f)), t1 = std::min(std::min(std::max(a, b), std::max(c, d)), std::min(std::max(e, f), tm)); return t0 <= t1 ? t0 : 1e30f; }
static inline bool hitTri(const Bvh::Tri& t, vec3 o, vec3 d, float tm, float& out, float& det) { vec3 p = cross(d, t.e2); det = dot(t.e1, p); if (std::fabs(det) < 1e-12f) return false; float iv = 1 / det; vec3 s = o - t.a; float u = dot(s, p) * iv; if (u < 0 || u > 1) return false; vec3 q = cross(s, t.e1); float v = dot(d, q) * iv; if (v < 0 || u + v > 1) return false; out = dot(t.e2, q) * iv; return out > 1e-4f && out < tm; }
bool Bvh::trace(vec3 o, vec3 d, float tm, Hit& h) const {
    if (also) { Hit g, q; const bool there = also->trace(o, d, tm, g), here = alone(o, d, there ? g.t : tm, q); h = here ? q : g; return here || there; } return alone(o, d, tm, h);
}
bool Bvh::alone(vec3 o, vec3 d, float tm, Hit& h) const {
    if (nodes.empty()) return false; h.t = tm; bool any = false; vec3 inv{1 / (std::fabs(d.x) < 1e-9f ? 1e-9f : d.x), 1 / (std::fabs(d.y) < 1e-9f ? 1e-9f : d.y), 1 / (std::fabs(d.z) < 1e-9f ? 1e-9f : d.z)}; uint32_t st[64]; int s = 0; uint32_t c = 0; if (slab(nodes[0], o, inv, tm) > 1e29f) return false;
    while (true) { const Node& n = nodes[c]; if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) { float t, det; if (hitTri(tris[i], o, d, h.t, t, det)) { h.t = t; h.id = tris[i].id; h.back = det < 0; h.n = cross(tris[i].e1, tris[i].e2); any = true; } } } else { float a = slab(nodes[n.first], o, inv, h.t), b = slab(nodes[n.first + 1], o, inv, h.t); uint32_t x = n.first, y = n.first + 1; if (b < a) { std::swap(a, b); std::swap(x, y); } if (a < 1e29f) { if (b < 1e29f && s < 63) st[s++] = y; c = x; continue; } } if (!s) break; c = st[--s]; }
    if (any) h.n = normalize(h.n); return any;
}
bool Bvh::occluded(vec3 o, vec3 d, float tm) const {
    if (also && also->occluded(o, d, tm)) return true; if (nodes.empty()) return false; vec3 inv{1 / (std::fabs(d.x) < 1e-9f ? 1e-9f : d.x), 1 / (std::fabs(d.y) < 1e-9f ? 1e-9f : d.y), 1 / (std::fabs(d.z) < 1e-9f ? 1e-9f : d.z)}; uint32_t st[64]; int s = 0; st[s++] = 0;
    while (s) { const Node& n = nodes[st[--s]]; if (slab(n, o, inv, tm) > 1e29f) continue; if (n.count) { for (uint32_t i = n.first; i < n.first + n.count; i++) { float t, det; if (hitTri(tris[i], o, d, tm, t, det)) return true; } } else if (s < 62) { st[s++] = n.first; st[s++] = n.first + 1; } } return false;
}
