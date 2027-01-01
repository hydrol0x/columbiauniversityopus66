// See stow.h. Packed to the last bit (meshoptimizer's codec for corners; the row of indices as it is, for the order inside a triangle counts, too): what is unpacked is what was packed.
#include "stow.h"
#include "kept.h"
#include "meshoptimizer/meshoptimizer.h"
#include <atomic>
#include <cstring>
void giveBack();      // render.cpp
namespace stow {
bool on = false; static const size_t PIECE = 16384;      // so many corners in a piece
struct Packed { uint32_t nv = 0, ni = 0; uint64_t mats[2] = {0, 0}; std::vector<uint32_t> end /* where each piece of corners ends */; std::vector<uint8_t> d /* the corners piece by piece, then the indices */; bool there() const { return nv || ni; } };
static std::vector<std::array<Packed, 3>> P;
static void pack(Mesh& m, Packed& p) {
    if (m.v.empty() && m.i.empty()) return; static thread_local std::vector<uint8_t> t; p.nv = uint32_t(m.v.size()); p.ni = uint32_t(m.i.size()); t.clear(); size_t at = 0;
    for (size_t a = 0; a < m.v.size(); a += PIECE) { const size_t n = std::min(PIECE, m.v.size() - a); t.resize(at + meshopt_encodeVertexBufferBound(n, sizeof(Vtx))); at += meshopt_encodeVertexBufferLevel(&t[at], t.size() - at, &m.v[a], n, sizeof(Vtx), 2, 1); p.end.push_back(uint32_t(at)); }
    for (auto& v : m.v) p.mats[v.mat >> 6 & 1] |= uint64_t(1) << (v.mat & 63);
    if (!m.i.empty()) { t.resize(at + meshopt_encodeIndexSequenceBound(m.i.size(), m.v.size())); at += meshopt_encodeIndexSequence(&t[at], t.size() - at, m.i.data(), m.i.size()); }
    p.d.assign(t.begin(), t.begin() + long(at)); std::vector<Vtx>().swap(m.v); std::vector<uint32_t>().swap(m.i);
}
static void unpack(const Packed& p, Mesh& m) {
    if (!p.there()) return; m.v.resize(p.nv); m.i.resize(p.ni); size_t from = 0; bool good = true;
    for (size_t k = 0; k < p.end.size(); k++) { const size_t a = k * PIECE; good = good && !meshopt_decodeVertexBuffer(&m.v[a], std::min(PIECE, m.v.size() - a), sizeof(Vtx), &p.d[from], p.end[k] - from); from = p.end[k]; }
    if (p.ni) good = good && !meshopt_decodeIndexSequence(m.i.data(), m.i.size(), 4, &p.d[from], p.d.size() - from); if (!good) { fprintf(stderr, "a packed mesh is damaged\n"); abort(); }
}
void plants(World& w) {
    if (!on) return; const double t = nowSeconds(); P.resize(w.protos.size()); std::atomic<size_t> was{0}, is{0};
    parallelFor(int(w.protos.size()), [&](int k) { auto& Q = w.protos[size_t(k)]; if (!Q.tree && !Q.foliage) return; for (int l = 0; l < 3; l++) { Mesh& m = Q.lod[l]; if (m.v.empty() && m.i.empty()) continue; was += m.v.size() * sizeof(Vtx) + m.i.size() * 4; Packed& p = P[size_t(k)][size_t(l)]; p = {}; pack(m, p); is += p.d.size(); } });
    giveBack(); fprintf(stderr, "plants packed: %.0f MB in %.0f, %.2fs\n", double(was) * 1e-6, double(is) * 1e-6, nowSeconds() - t);
}
bool has(size_t k) { return k < P.size() && (P[k][0].there() || P[k][1].there() || P[k][2].there()); }
size_t corners(const World& w, size_t k, int l) { return has(k) ? P[k][size_t(l)].nv : w.protos[k].lod[l].v.size(); }
size_t indices(const World& w, size_t k, int l) { return has(k) ? P[k][size_t(l)].ni : w.protos[k].lod[l].i.size(); }
std::bitset<128> mats(const World& w, size_t k) {
    std::bitset<128> s; if (has(k)) { for (auto& p : P[k]) for (size_t b = 0; b < 128; b++) if (p.mats[b >> 6] >> (b & 63) & 1) s.set(b); } else for (auto& l : w.protos[k].lod) for (auto& v : l.v) s.set(v.mat & 127); return s;
}
Open::Open(const World& w_, size_t k_) : w(const_cast<World&>(w_)), k(k_), did(has(k_) && w_.protos[k_].lod[0].v.empty() && w_.protos[k_].lod[1].v.empty() && w_.protos[k_].lod[2].v.empty()) { if (did) for (size_t l = 0; l < 3; l++) unpack(P[k][l], w.protos[k].lod[l]); }
Open::~Open() { if (did) for (auto& m : w.protos[k].lod) { std::vector<Vtx>().swap(m.v); std::vector<uint32_t>().swap(m.i); } }
void back(World& w, size_t k) { if (!has(k)) return; for (size_t l = 0; l < 3; l++) { unpack(P[k][l], w.protos[k].lod[l]); P[k][l] = {}; } }
void back(World& w) { parallelFor(int(P.size()), [&](int k) { back(w, size_t(k)); }); drop(); }
void settled(World& w) { bool any = false; for (size_t k = 0; k < P.size() && !any; k++) any = has(k); if (any && !on) back(w); else if (!any && on) plants(w); }
Card card; static const size_t IDS = 3 * PIECE;
void Card::put(uint64_t from, const Vtx* p, size_t n) { nv += n; for (size_t a = 0; a < n; a += PIECE) { const size_t m = std::min(PIECE, n - a); std::vector<uint8_t> t(meshopt_encodeVertexBufferBound(m, sizeof(Vtx))); t.resize(meshopt_encodeVertexBufferLevel(t.data(), t.size(), p + a, m, sizeof(Vtx), 2, 1)); v.push_back({from + a, uint32_t(m), {t.begin(), t.end()}}); } }
void Card::put(uint64_t from, const uint32_t* p, size_t n) { ni += n; for (size_t a = 0; a < n; a += IDS) { const size_t m = std::min(IDS, n - a); std::vector<uint8_t> t(meshopt_encodeIndexSequenceBound(m, size_t(1) << 31)); t.resize(meshopt_encodeIndexSequence(t.data(), t.size(), p + a, m)); i.push_back({from + a, uint32_t(m), {t.begin(), t.end()}}); } }
template <class T, class F> static bool taken(std::vector<Card::Piece>& q, uint64_t from, size_t n, T* p, F decode) {
    auto it = std::upper_bound(q.begin(), q.end(), from, [](uint64_t f, const Card::Piece& o) { return f < o.from + o.n; }); uint64_t at = from; std::vector<T> t;
    for (; it != q.end() && at < from + n; ++it) { if (it->from > at || it->d.empty()) return false; t.resize(it->n); if (decode(t.data(), *it)) return false; const uint64_t to = std::min(from + n, it->from + it->n); std::copy(t.begin() + long(at - it->from), t.begin() + long(to - it->from), p + (at - from)); at = to; if (at == it->from + it->n) std::vector<uint8_t>().swap(it->d); }
    return at == from + n;
}
bool Card::take(uint64_t from, size_t n, Vtx* p) { return taken(v, from, n, p, [](Vtx* t, const Piece& o) { return meshopt_decodeVertexBuffer(t, o.n, sizeof(Vtx), o.d.data(), o.d.size()); }); }
bool Card::take(uint64_t from, size_t n, uint32_t* p) { return taken(i, from, n, p, [](uint32_t* t, const Piece& o) { return meshopt_decodeIndexSequence(t, o.n, 4, o.d.data(), o.d.size()); }); }
void drop() { std::vector<std::array<Packed, 3>>().swap(P); }
}
namespace kept { static void fields(File& f, stow::Packed& p) { f(p.nv, p.ni, p.mats, p.end, p.d); } static void fields(File& f, std::array<stow::Packed, 3>& a) { for (auto& p : a) f(p); } }
void stow::keeps(kept::File& f) { f(P); }
