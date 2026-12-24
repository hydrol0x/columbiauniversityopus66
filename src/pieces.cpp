#include "pieces.h"
#include "render.h"
#include "lists.h"
#include "switches.h"
#include <algorithm>
// A piece is what hangs together by shared corners: a bracket, a knob, a letter, a leaf. Walls hang together too, so no hole opens in them. What glows stays: a lamp is seen from far away whatever its size.
size_t byPiece(const Mesh& m, std::pair<uint64_t, uint32_t>* tri, size_t n, std::vector<std::pair<uint32_t, uint32_t>>& ties) {
    std::vector<uint32_t> up(n); for (size_t k = 0; k < n; k++) up[k] = uint32_t(k); auto root = [&](uint32_t k) { while (up[k] != k) k = up[k] = up[up[k]]; return k; };
    std::vector<std::pair<uint64_t, uint32_t>> at(n * 3); for (size_t k = 0; k < n; k++) for (size_t j = 0; j < 3; j++) { const vec3 p = m.v[m.i[size_t(tri[k].second) * 3 + j]].p; auto w = [](float x) { return uint64_t(int64_t(std::floor(x * 500 + .5f)) & 0x1FFFFF); }; at[k * 3 + j] = {w(p.x) << 42 | w(p.y) << 21 | w(p.z), uint32_t(k)}; }      // places 2 mm wide; within a cell 21 bits tell them apart
    std::sort(at.begin(), at.end()); for (size_t k = 1; k < at.size(); k++) if (at[k].first == at[k - 1].first) { const uint32_t x = root(at[k].second), y = root(at[k - 1].second); if (x != y) up[std::max(x, y)] = std::min(x, y); }
    std::vector<vec3> lo(n, {1e9f, 1e9f, 1e9f}), hi(n, {-1e9f, -1e9f, -1e9f}); std::vector<uint8_t> glow(n, 0), tier(n); for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); for (size_t j = 0; j < 3; j++) { const Vtx& v = m.v[m.i[size_t(tri[k].second) * 3 + j]]; lo[r] = vmin(lo[r], v.p); hi[r] = vmax(hi[r], v.p); glow[r] |= v.mat == M_GLOBE || v.mat == M_LAMPGLOW || v.mat == M_TAIL || v.mat == M_HEAD || v.mat == M_LITROOM || v.mat == M_SIGN; } }
    // Slates, tiles, the bricks of a panel, slabs side by side: many small pieces that touch make one surface, and that is as large as all of them. Boxes round the small ones that come within 15 mm of each other are taken together.
    { std::vector<std::pair<uint64_t, uint32_t>> box; const float G = .5f, T = .015f; const vec3 o = n ? m.v[m.i[size_t(tri[0].second) * 3]].p : vec3{}; auto c = [&](float x, float y) { return uint64_t(int(std::floor((x - y) / G)) + 100000); };
      for (size_t k = 0; k < n; k++) if (up[k] == k && length(hi[k] - lo[k]) <= kPieceMax[1]) for (uint64_t x = c(lo[k].x - T, o.x); x <= c(hi[k].x + T, o.x); x++) for (uint64_t y = c(lo[k].y - T, o.y); y <= c(hi[k].y + T, o.y); y++) for (uint64_t z = c(lo[k].z - T, o.z); z <= c(hi[k].z + T, o.z); z++) box.push_back({x << 42 | y << 21 | z, uint32_t(k)});
      std::sort(box.begin(), box.end()); const std::vector<vec3> l = lo, h = hi; for (size_t a = 0, e; a < box.size(); a = e) { for (e = a; e < box.size() && box[e].first == box[a].first; e++) {} for (size_t i = a; i < e; i++) for (size_t j = i + 1; j < e; j++) { const uint32_t p = box[i].second, q = box[j].second; if (l[p].x < h[q].x + T && l[q].x < h[p].x + T && l[p].y < h[q].y + T && l[q].y < h[p].y + T && l[p].z < h[q].z + T && l[q].z < h[p].z + T) { const uint32_t x = root(p), y = root(q); if (x != y) { const uint32_t r = std::min(x, y), s = std::max(x, y); up[s] = r; lo[r] = vmin(lo[r], lo[s]); hi[r] = vmax(hi[r], hi[s]); glow[r] |= glow[s]; } } } } }
    for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); const float d = length(hi[r] - lo[r]); int t = 0; while (!glow[r] && t < 3 && d <= kPieceMax[t + 1]) t++; tier[k] = uint8_t(t); }
    size_t kept = 0; std::sort(ties.begin(), ties.end()); for (size_t k = ties.size(); k-- > 0;) if (uint8_t &a = tier[ties[k].second], b = tier[ties[k].first]; a > b) { a = b; kept++; }      // the last ones first: by then the later one of each pair has its final tier
    for (size_t k = 0; k < n; k++) tri[k].first = tri[k].first << 2 | tier[k];
    std::sort(tri, tri + n); return kept;
}
bool Renderer::tiny(const Chunk& c, vec3 eye) const { return c.tier && sw(SW_TINY) && (sw(SW_TINY) > 1 /* a test: none of them at any distance, to see whether holes open */ || boxDist(eye, c.lo, c.hi) * kPieceLeast > kPieceMax[c.tier] * pxRad); }
