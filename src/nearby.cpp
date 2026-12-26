// The world of a cooked campus (cook.cpp) in two versions: a light one of everything, and pieces in full, which come when somebody gets near and make room for others when he has gone. Telephones have not the memory for all of
// it, and nobody wants to wait for the far end of the neighbourhood before he may walk. Both versions of a square leave the corners it shares with others where they are: nothing opens between them.
#include "cook.h"
#include "render.h"
#include <algorithm>
#include <unordered_map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);
// a gap of n in the room between the pieces that are there; ~0: none
static uint32_t gap(std::vector<std::pair<uint32_t, uint32_t>>& used, uint32_t room, uint32_t n) { std::sort(used.begin(), used.end()); uint32_t at = 0; for (auto& u : used) { if (u.first - at >= n) return at; at = std::max(at, u.first + u.second); } return at <= room && room - at >= n ? at : ~0u; }
// The light version of a cell or of a thing, or nothing as long as it has not come
template <class C> static void lightCell(const Near& N, C& cells, size_t c) { const auto& w = N.cell[c]; cells[c].first = int(w.a); cells[c].last = int(w.v <= N.have[0] && w.i <= N.have[1] ? w.b : w.a); }
// a finer version if it is there, else the one that is always there
template <class G> static void showThing(const Near& N, G& pg, size_t k) { for (size_t l = 0; l < 3; l++) { if (N.lod[k * 3 + l].v == Near::NEVER) { pg[k].count[l] = 0; continue; } const Near::Full* f = nullptr; for (size_t j = l; j < 3 && !f; j++) if (N.full[k * 3 + j].count) f = &N.full[k * 3 + j]; const auto& w = N.lod[k * 3 + l]; pg[k].first[l] = f ? f->first : w.a; pg[k].count[l] = f ? f->count : w.v <= N.have[2] && w.i <= N.have[3] ? w.b : 0; } }
void Renderer::arrive(bool shades) {      // shades: the maps of sun and lamps are drawn anew
    if (shades) { shKey = -1; std::fill(shade.stale.begin(), shade.stale.end(), uint8_t(1)); }
    auto& N = nearby; N.fullCell.resize(cells.size(), 0); N.full.resize(pg.size() * 3); if (N.cell.size() == cells.size()) for (size_t c = 0; c < cells.size(); c++) if (!N.fullCell[c]) lightCell(N, cells, c);
    if (N.lod.size() == pg.size() * 3) for (size_t k = 0; k < pg.size(); k++) showThing(N, pg, k);
    if (gCan.shares) settleShares();
}
// Metres from the eye until each piece is needed; below zero: it is
void Renderer::askNearby(vec3 eye) {
    auto& N = nearby; if (N.spot.size() != N.pack.of.size()) { N.spot.assign(N.pack.of.size(), {}); for (size_t p = 0; p < N.spot.size(); p++) { std::unordered_map<int64_t, size_t> at; auto& S = N.spot[p]; for (int t = N.pack.of[p].a; t < N.pack.of[p].b; t++) { const auto& T = N.thing[size_t(t)]; for (auto& i : world->inst[size_t(T.k)]) { const int x = int(std::floor(i.p.x / 4)), y = int(std::floor(i.p.y / 4)); auto r = at.emplace(int64_t(x) * 100000 + y, S.size()); if (r.second) S.push_back({x * 4 + 2.f, y * 4 + 2.f, T.range}); else S[r.first->second].range = std::max(S[r.first->second].range, T.range); } } } }
    N.away[0].resize(N.square.of.size()); for (size_t k = 0; k < N.square.of.size(); k++) { const auto& c = cells[size_t(N.square.of[k].a)]; const float x = std::max(0.f, std::max(c.lo.x - eye.x, eye.x - c.hi.x)), y = std::max(0.f, std::max(c.lo.y - eye.y, eye.y - c.hi.y)); N.away[0][k] = std::sqrt(x * x + y * y) - N.reach; }
    N.away[1].resize(N.pack.of.size()); for (size_t k = 0; k < N.spot.size(); k++) { float d = 1e9f; for (auto& s : N.spot[k]) { const float x = s.x - eye.x, y = s.y - eye.y; d = std::min(d, std::sqrt(x * x + y * y) - 2.9f - s.range); } N.away[1][k] = d; }
}
// Brings at most so many pieces; true: all that is needed at once is there
bool Renderer::stepNearby(vec3 eye, int most) {
    auto& N = nearby; if (N.square.of.empty() && N.pack.of.empty()) return true; if (N.fullCell.size() != cells.size() || N.full.size() != pg.size() * 3) arrive();
    static vec3 was{1e9f, 0, 0}; if (std::hypot(eye.x - was.x, eye.y - was.y) > 3) was = eye, askNearby(eye); bool all = true;
    for (int s = 0; s < 2; s++) {
        auto& S = s ? N.pack : N.square; const auto& D = N.away[s]; static std::vector<std::pair<float, int>> want; want.clear();
        auto light = [&](Near::Piece& q) { q.in = 0; if (!s) { N.fullCell[size_t(q.a)] = 0; lightCell(N, cells, size_t(q.a)); } else for (int t = q.a; t < q.b; t++) { const auto& T = N.thing[size_t(t)]; N.full[size_t(T.k) * 3 + size_t(T.l)] = {}; showThing(N, pg, size_t(T.k)); } };
        for (size_t k = 0; k < S.of.size(); k++) { auto& q = S.of[k]; if (!q.in && D[k] < Near::MORE[s] && q.ni) want.push_back({D[k], int(k)}); else if (q.in && D[k] > 3 * Near::MORE[s]) light(q); } std::sort(want.begin(), want.end());
        for (auto& w1 : want) {
            auto& q = S.of[size_t(w1.second)]; const std::string f = (N.dir.empty() ? std::string("cooked/") : N.dir) + N.name(s, size_t(w1.second)); const bool must = w1.first < -12;
#ifdef __EMSCRIPTEN__
            if (!EM_ASM_INT({ return Module.has(UTF8ToString($0)) ? 1 : 0; }, f.c_str())) { all &= !must; continue; }      // the page brings it
#endif
            if (most-- <= 0) return all && !must; Ark a; a.out = false; a.tier = webTier; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; if (readFile(f, a.d)) pieceArk(a, s, v, e, i); if (!a.good || v.size() != q.nv || i.size() != q.ni) { fprintf(stderr, "%s is missing or damaged\n", f.c_str()); q.ni = 0; continue; } if (gCan.shares) sharePiece(s, q, v, i), turnTriangles(i.data(), i.size());
            std::vector<std::pair<uint32_t, uint32_t>> uv, ui; uint32_t v0 = ~0u, i0 = ~0u; for (;;) {      // room for it, if need be where the farthest one stands
                uv.clear(); ui.clear(); int far = -1; float fd = w1.first; for (size_t k = 0; k < S.of.size(); k++) if (auto& o = S.of[k]; o.in) { uv.push_back({o.v0, o.nv}); ui.push_back({o.i0, o.ni}); if (D[k] > fd) fd = D[k], far = int(k); }
                v0 = gap(uv, S.vRoom, q.nv); i0 = gap(ui, S.iRoom, q.ni); if ((v0 != ~0u && i0 != ~0u) || far < 0) break; light(S.of[size_t(far)]); }
            if (v0 == ~0u || i0 == ~0u) break; for (uint32_t& x : i) x += S.vAt + v0; if (LIFT) for (Vtx& c : v) c.n ^= LIFT;
            glBindVertexArray(0); glBindBuffer(GL_ARRAY_BUFFER, s ? vboP : vboS); glBufferSubData(GL_ARRAY_BUFFER, GLintptr(S.vAt + v0) * 32, GLsizeiptr(v.size() * 32), v.data()); if (!s && vboE && e.size() == v.size()) { glBindBuffer(GL_ARRAY_BUFFER, vboE); glBufferSubData(GL_ARRAY_BUFFER, GLintptr(S.vAt + v0) * 8, GLsizeiptr(e.size() * 8), e.data()); }
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s ? iboP : iboS); glBufferSubData(GL_ELEMENT_ARRAY_BUFFER, GLintptr(S.iAt + i0) * 4, GLsizeiptr(i.size() * 4), i.data()); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0); q.v0 = v0; q.i0 = i0; q.in = 1;
            if (!s) { uint32_t at = S.iAt + i0; for (int k = q.fine0; k < q.fine1; k++) { chunks[size_t(k)].first = at; at += chunks[size_t(k)].count; } N.fullCell[size_t(q.a)] = 1; cells[size_t(q.a)].first = q.fine0; cells[size_t(q.a)].last = q.fine1; }
            else for (int t = q.a; t < q.b; t++) { const auto& T = N.thing[size_t(t)]; N.full[size_t(T.k) * 3 + size_t(T.l)] = {S.iAt + i0 + T.first, T.count}; showThing(N, pg, size_t(T.k)); }
        }
    }
    return all;
}
