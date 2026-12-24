#include "pieces.h"
#include <algorithm>
// A piece is what hangs together by shared corners: a bracket, a knob, a letter, a leaf. The walls hang together too, so no hole opens in them. What glows stays: a lamp is seen from far away whatever its size.
void byPiece(const Mesh& m, std::vector<std::pair<uint64_t, uint32_t>>& key) {
    std::vector<size_t> cell; for (size_t t = 0; t < key.size(); t++) if (!t || key[t].first != key[t - 1].first) cell.push_back(t); cell.push_back(key.size());
    parallelFor(int(cell.size()) - 1, [&](int q) {
        const size_t a = cell[size_t(q)], n = cell[size_t(q) + 1] - a; std::vector<uint32_t> up(n); for (size_t k = 0; k < n; k++) up[k] = uint32_t(k); auto root = [&](uint32_t k) { while (up[k] != k) k = up[k] = up[up[k]]; return k; };
        std::vector<std::pair<uint64_t, uint32_t>> at(n * 3); for (size_t k = 0; k < n; k++) for (size_t j = 0; j < 3; j++) { const vec3 p = m.v[m.i[size_t(key[a + k].second) * 3 + j]].p; auto w = [](float x) { return uint64_t(int64_t(std::floor(x * 500 + .5f)) & 0x1FFFFF); }; at[k * 3 + j] = {w(p.x) << 42 | w(p.y) << 21 | w(p.z), uint32_t(k)}; }      // places 2 mm wide; within a cell 21 bits tell them apart
        std::sort(at.begin(), at.end()); for (size_t k = 1; k < at.size(); k++) if (at[k].first == at[k - 1].first) { const uint32_t x = root(at[k].second), y = root(at[k - 1].second); if (x != y) up[std::max(x, y)] = std::min(x, y); }
        std::vector<vec3> lo(n, {1e9f, 1e9f, 1e9f}), hi(n, {-1e9f, -1e9f, -1e9f}); std::vector<uint8_t> glow(n, 0); for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); for (size_t j = 0; j < 3; j++) { const Vtx& v = m.v[m.i[size_t(key[a + k].second) * 3 + j]]; lo[r] = vmin(lo[r], v.p); hi[r] = vmax(hi[r], v.p); glow[r] |= v.mat == M_GLOBE || v.mat == M_LAMPGLOW || v.mat == M_TAIL || v.mat == M_HEAD || v.mat == M_LITROOM || v.mat == M_SIGN; } }
        for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); const float d = length(hi[r] - lo[r]); auto& f = key[a + k].first; f = f << 2 | uint64_t(glow[r] || d > .9f ? 0 : d > .45f ? 1 : d > .24f ? 2 : 3); }
        std::sort(key.begin() + std::ptrdiff_t(a), key.begin() + std::ptrdiff_t(a + n)); });
}
