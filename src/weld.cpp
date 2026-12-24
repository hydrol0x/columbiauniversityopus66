#include "weld.h"
uint64_t hashOf(const void* p, size_t n, uint64_t h) { auto* b = static_cast<const uint8_t*>(p); for (; n >= 4; n -= 4, b += 4) { uint32_t v; memcpy(&v, b, 4); h = (h ^ v) * 0x9E3779B97F4A7C15ull; h ^= h >> 32; } return h; }
std::vector<uint32_t> alike(size_t n, const std::function<uint64_t(size_t)>& hash, const std::function<bool(size_t, size_t)>& same) {
    std::vector<uint32_t> to(n); if (!n) return to; std::vector<uint64_t> h(n); const size_t BL = 65536; const int nb = int((n + BL - 1) / BL); auto each = [&](int q, const std::function<void(size_t)>& f) { for (size_t i = size_t(q) * BL; i < std::min(n, size_t(q + 1) * BL); i++) f(i); };
    const int P = n > 200000 ? 32 : 1; std::vector<std::vector<uint32_t>> at(size_t(nb) * P); parallelFor(nb, [&](int q) { each(q, [&](size_t i) { h[i] = hash(i); at[size_t(q) * P + size_t(P > 1 ? h[i] >> 59 : 0)].push_back(uint32_t(i)); }); });      // equal ones fall into the same part, and each part is searched by itself
    parallelFor(P, [&](int p) { size_t m = 0; for (int q = 0; q < nb; q++) m += at[size_t(q) * P + p].size(); size_t size = 16; while (size < m * 2) size *= 2; std::vector<uint32_t> tab(size, ~0u);
        for (int q = 0; q < nb; q++) for (uint32_t i : at[size_t(q) * P + p]) { size_t k = size_t(h[i]) & (size - 1); while (tab[k] != ~0u && !(h[tab[k]] == h[i] && same(tab[k], i))) k = (k + 1) & (size - 1); if (tab[k] == ~0u) tab[k] = i; to[i] = tab[k]; } });
    return to;
}
