#include "weld.h"
uint64_t hashOf(const void* p, size_t n, uint64_t h) { auto* b = static_cast<const uint8_t*>(p); for (; n >= 4; n -= 4, b += 4) { uint32_t v; memcpy(&v, b, 4); h = (h ^ v) * 0x9E3779B97F4A7C15ull; h ^= h >> 32; } return h; }
std::vector<uint32_t> alike(size_t n, const std::function<uint64_t(size_t)>& hash, const std::function<bool(size_t, size_t)>& same) {
    std::vector<uint32_t> to(n); if (!n) return to; std::vector<uint64_t> h(n); const size_t BL = 65536; const int nb = int((n + BL - 1) / BL); auto each = [&](int q, const std::function<void(size_t)>& f) { for (size_t i = size_t(q) * BL; i < std::min(n, size_t(q + 1) * BL); i++) f(i); };
    const int P = n > 200000 ? 32 : 1; std::vector<std::vector<uint32_t>> at(size_t(nb) * P); parallelFor(nb, [&](int q) { each(q, [&](size_t i) { h[i] = hash(i); at[size_t(q) * P + size_t(P > 1 ? h[i] >> 59 : 0)].push_back(uint32_t(i)); }); });      // equal ones fall into the same part, and each part is searched by itself
    parallelFor(P, [&](int p) { size_t m = 0; for (int q = 0; q < nb; q++) m += at[size_t(q) * P + p].size(); size_t size = 16; while (size < m * 2) size *= 2; std::vector<uint32_t> tab(size, ~0u);
        for (int q = 0; q < nb; q++) for (uint32_t i : at[size_t(q) * P + p]) { size_t k = size_t(h[i]) & (size - 1); while (tab[k] != ~0u && !(h[tab[k]] == h[i] && same(tab[k], i))) k = (k + 1) & (size - 1); if (tab[k] == ~0u) tab[k] = i; to[i] = tab[k]; } });
    return to;
}
// The same triangles in an order in which neighbours follow each other, so that a corner already worked out can be used again (Sander, Nehab, Barczak: Fast triangle reordering for vertex locality, 2007). K: how many corners the graphics card is taken to remember.
std::vector<uint32_t> neighbours(const std::vector<uint32_t>& I, size_t nv, int K) {
    const size_t nt = I.size() / 3; std::vector<uint32_t> live(nv, 0), first(nv + 1, 0), of(I.size()), seen(nv, 0), dead, out; for (uint32_t i : I) live[i]++; for (size_t i = 0; i < nv; i++) first[i + 1] = first[i] + live[i]; { auto at = first; for (size_t k = 0; k < I.size(); k++) of[at[I[k]]++] = uint32_t(k / 3); }
    std::vector<uint8_t> done(nt, 0); std::vector<uint32_t> next; out.reserve(I.size()); uint32_t now = uint32_t(K) + 1; size_t scan = 0; int64_t f = nt ? int64_t(I[0]) : -1;
    while (f >= 0) { next.clear(); for (uint32_t q = first[size_t(f)]; q < first[size_t(f) + 1]; q++) { const uint32_t t = of[q]; if (done[t]) continue; done[t] = 1; for (int e = 0; e < 3; e++) { const uint32_t v = I[t * 3 + size_t(e)]; out.push_back(v); dead.push_back(v); next.push_back(v); live[v]--; if (now - seen[v] > uint32_t(K)) seen[v] = now++; } }
        int64_t best = -1; int64_t top = -1; for (uint32_t v : next) if (live[v]) { const int64_t age = int64_t(now) - seen[v], p = age + 2 * int64_t(live[v]) <= K ? age : 0; if (p > top) top = p, best = v; }
        if (best < 0) { while (!dead.empty() && best < 0) { const uint32_t v = dead.back(); dead.pop_back(); if (live[v]) best = v; } while (best < 0 && scan < nv) { if (live[scan]) best = int64_t(scan); scan++; } } f = best; }
    return out;
}
// corners worked out for each triangle, with a memory of K that forgets the oldest first
float corners(const std::vector<uint32_t>& I, size_t nv, int K) { std::vector<uint32_t> in(nv, 0); uint32_t now = uint32_t(K) + 1; size_t n = 0; for (uint32_t i : I) if (now - in[i] > uint32_t(K)) { in[i] = now++; n++; } return I.empty() ? 0 : float(n) * 3 / float(I.size()); }
