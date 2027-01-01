// See slabs.h. The other end of the corners is shaders/gbuffer.vert (CLOSE, GROUND).
#include "slabs.h"
#include "meter.h"
#include "quality.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#ifdef __EMSCRIPTEN__
#include <webgl/webgl1_ext.h>
#endif
bool gPacked = false; static size_t gAll = 0; static const uint32_t LAST = 65535; size_t Slabs::all() { return gAll; }
struct Corner24 { uint16_t x, y, z; uint8_t uh, vh; uint32_t n; uint16_t u, v; uint8_t c[4], e[4]; }; static_assert(sizeof(Corner24) == 24, "as laid out in bind()");
struct Corner16 { uint16_t x, y, z, row; uint32_t u, v; /* 24 bits each, above them the row of the second table */ }; static_assert(sizeof(Corner16) == 16, "as laid out in bind()");
// ---- corners -------------------------------------------------------------------------------------------------------------------------------------------
// Places in a picture are steps of 1 / 4096 in 24 bits, or whole numbers in which the leaves of a spray lie coded (season.glsl): the highest bit of the material says so
void Slabs::things(const Vtx* v, size_t n, Mesh& to) { ThingsIn p; while (thingsBit(v, n, to, p, n)) {} }
bool Slabs::thingsBit(const Vtx* v, size_t n, Mesh& to, ThingsIn& p, size_t many) {      // first how large it is, then the corners
    const float K = 4096; auto step = [&](float f) { return int32_t(std::lround(f * K)); }; if (!p.step) { to.nv = uint32_t(n); to.table.clear(); to.v.resize(n * sizeof(Corner24)); for (int j = 0; j < 3; j++) p.lo[j] = INT32_MAX, p.hi[j] = INT32_MIN; if (!n) return false; p.step = 1; }
    auto &lo = p.lo, &hi = p.hi; const size_t end = std::min(n, p.from + many);
    if (p.step == 1) { for (size_t k = p.from; k < end; k++) for (int j = 0; j < 3; j++) { const int32_t q = step(v[k].p[j]); lo[j] = std::min(lo[j], q); hi[j] = std::max(hi[j], q); } p.from = end; if (end < n) return true;
        const int64_t wide = std::max({int64_t(hi[0]) - lo[0], int64_t(hi[1]) - lo[1], int64_t(hi[2]) - lo[2]}); p.s = std::clamp<int64_t>((wide + 65534) / 65535, 1, 16); for (int j = 0; j < 3; j++) to.seat.o[j] = lo[j]; to.seat.s = uint32_t(p.s - 1); p.from = 0; p.step = 2; return true; }
    const int64_t s = p.s, half = s / 2; Corner24* o = reinterpret_cast<Corner24*>(to.v.data()); for (size_t k = p.from; k < end; k++) {
        const Vtx& q = v[k]; Corner24& c = o[k]; uint16_t w[3]; for (int j = 0; j < 3; j++) w[j] = uint16_t(std::min<int64_t>(65535, (int64_t(step(q.p[j])) - lo[j] + half) / s)); c.x = w[0]; c.y = w[1]; c.z = w[2]; c.n = q.n; memcpy(c.c, q.c, 3); c.c[3] = uint8_t(q.mat & 127); memcpy(c.e, q.ex, 4);
        int32_t t[2]; const bool code = std::max(std::fabs(q.u), std::fabs(q.v)) >= 2047.9f; if (code) c.c[3] |= 128; for (int j = 0; j < 2; j++) { const float f = j ? q.v : q.u; t[j] = code ? int32_t(clampf(std::round(f), 0, 16777215.f)) : int32_t(std::lround(f * K)); } c.u = uint16_t(t[0]); c.v = uint16_t(t[1]); c.uh = uint8_t(t[0] >> 16); c.vh = uint8_t(t[1] >> 16); }
    p.from = end; return end < n;
}
// Corners of a square share colour, spare bytes, slope and tile with some five others: each such set stands once in a table. A tile is 65536 steps wide: 32 m near by, 256 m along x and y and 128 m of height in the far squares
template <class T, int N> static uint32_t once(std::vector<T>& table, std::vector<uint32_t>& slot, const T* row) {      // the number of this row, new if it has not been there
    uint32_t w[sizeof(T) * N / 4], h = 2166136261u; memcpy(w, row, sizeof w); for (uint32_t x : w) h = (h ^ x) * 16777619u, h ^= h >> 15; const size_t size = slot.size(); size_t at = h & (size - 1); while (slot[at] != ~0u && memcmp(&table[size_t(slot[at]) * N], row, sizeof(T) * N)) at = (at + 1) & (size - 1);
    if (slot[at] == ~0u) slot[at] = uint32_t(table.size() / N), table.insert(table.end(), row, row + N); return slot[at]; }
void Slabs::squares(const Raw* v, const uint64_t* sides, size_t n, bool far, Mesh& to) { static thread_local SquaresIn p; p.from = 0; squaresBit(v, sides, n, far, to, p, n); }
bool Slabs::squaresBit(const Raw* v, const uint64_t* sides, size_t n, bool far, Mesh& to, SquaresIn& in, size_t many) {
    auto &slot = in.slot, &slot2 = in.slot2; if (!in.from) { to.nv = uint32_t(n); to.table.clear(); to.sides.clear(); to.v.resize(n * sizeof(Corner16)); size_t size = 64; while (size < n + n / 2) size *= 2; slot.assign(size, ~0u); slot2.assign(sides ? size : 0, ~0u); }
    Corner16* o = reinterpret_cast<Corner16*>(to.v.data()); const int more = far ? 4 : 0;      // the picture's places of the far squares are in 256ths
    const size_t end = std::min(n, in.from + many); for (size_t k = in.from; k < end; k++) {
        const Raw& q = v[k]; Corner16& c = o[k]; uint32_t row[4]; memcpy(&row[0], q.c, 4); memcpy(&row[1], q.e, 4); row[2] = q.n; row[3] = 0; uint16_t p[3]; for (int j = 0; j < 3; j++) { p[j] = uint16_t(q.p[j]); row[3] |= uint32_t(std::clamp((q.p[j] >> 16) + 512, 0, 1023)) << (10 * j); } c.x = p[0]; c.y = p[1]; c.z = p[2];
        int64_t t[2] = {int64_t(q.uv[0]) << more, int64_t(q.uv[1]) << more}; static const int OFF[4] = {0, 4, 5, 8}; const int64_t top = std::max(std::llabs(t[0]), std::llabs(t[1])); const bool plus = t[0] >= 0 && t[1] >= 0; uint32_t wide = 0; while (wide < 3 && (wide == 2 ? !plus || top >> OFF[2] >= (1 << 24) - 1 : top >> OFF[wide] >= (1 << 23) - 1)) wide++; for (int64_t& x : t) x = (x + (1 << OFF[wide] >> 1)) >> OFF[wide]; row[3] |= wide << 30; if (wide != 2) for (int64_t& x : t) x = std::clamp<int64_t>(x, -(1 << 23), (1 << 23) - 1);      // steps of 1 / 4096; farther than 2 km, a code or a wall that is told from others that way, of 1 / 256, 1 / 128 (these without a sign, up to 131 km) or 1 / 16
        c.row = uint16_t(once<uint32_t, 4>(to.table, slot, row)); const uint32_t e = sides ? once<uint64_t, 1>(to.sides, slot2, &sides[k]) : 0; c.u = (uint32_t(int32_t(t[0])) & 0xffffff) | (e & 255) << 24; c.v = (uint32_t(int32_t(t[1])) & 0xffffff) | (e >> 8 & 255) << 24; }
    in.from = end; return end < n;
}
void Slabs::squares(const Vtx* v, const uint64_t* sides, size_t n, Mesh& to) {
    static thread_local std::vector<Raw> r; r.resize(n); for (size_t k = 0; k < n; k++) { const Vtx& q = v[k]; Raw& o = r[k]; for (int j = 0; j < 3; j++) o.p[j] = int32_t(std::lround(q.p[j] * 2048)); o.n = q.n; for (int j = 0; j < 2; j++) o.uv[j] = int32_t(std::lround(clampf(j ? q.v : q.u, -500000, 500000) * 4096)); memcpy(o.c, q.c, 4); memcpy(o.e, q.ex, 4); } squares(r.data(), sides, n, false, to); }
Slabs::Place Slabs::place(int32_t x, int32_t y, int32_t z) { return {uint16_t(x), uint16_t(y), uint16_t(z), uint16_t(std::clamp((x >> 16) + 32, 0, 63) | std::clamp((y >> 16) + 16, 0, 63) << 6 | std::clamp((z >> 16) + 4, 0, 15) << 12)}; }
// ---- room ----------------------------------------------------------------------------------------------------------------------------------------------
void Slabs::Gaps::give(uint32_t at, uint32_t n) { if (!n) return; auto r = free.emplace(at, n).first; if (auto q = std::next(r); q != free.end() && r->first + r->second == q->first) r->second += q->second, free.erase(q); if (r != free.begin()) if (auto p = std::prev(r); p->first + p->second == r->first) p->second += r->second, free.erase(r); }
bool Slabs::Gaps::take(uint32_t n, uint32_t& at) {      // where it fits best
    if (!n) { at = 0; return true; } auto best = free.end(); for (auto f = free.begin(); f != free.end(); ++f) if (f->second >= n && (best == free.end() || f->second < best->second)) best = f; if (best == free.end()) return false; at = best->first; const uint32_t rest = best->second - n; free.erase(best); if (rest) free.emplace(at + n, rest); return true; }
static int perCorner(Slabs::Kind k) { return k == Slabs::THINGS ? 24 : k == Slabs::SQUARES ? 16 : 8; }
static size_t sizeOf(const Slabs::Slab& s, Slabs::Kind k) { return size_t(s.nv) * size_t(perCorner(k)) + size_t(s.ni) * (s.wide ? 4 : 2) + size_t(s.rows) * 16 + (s.side ? size_t(s.rows / Slabs::SIDES) * 8 : 0); }
void Slabs::bind(size_t k) const { const Slab& s = of[k]; glBindVertexArray(s.vao); if (!s.table) return; glActiveTexture(GL_TEXTURE0 + TABLE); glBindTexture(GL_TEXTURE_2D, s.table); if (s.side) { glActiveTexture(GL_TEXTURE0 + TABLE + 1); glBindTexture(GL_TEXTURE_2D, s.side); } glActiveTexture(GL_TEXTURE0); }
static GLuint tableOf(int unit, GLenum in, GLenum f, uint32_t lines) { GLuint t = 0; glGenTextures(1, &t); glActiveTexture(GL_TEXTURE0 + GLenum(unit)); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GLint(in), Slabs::ROW, GLsizei(lines), 0, f, GL_UNSIGNED_INT, nullptr); for (GLenum p : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, p, GL_NEAREST); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, p, GL_CLAMP_TO_EDGE); glActiveTexture(GL_TEXTURE0); return t; }
size_t Slabs::take(uint32_t nv, uint32_t ni, uint32_t nt, bool w, int shelf) {
    size_t k = 0; while (k < of.size() && of[k].vao) k++; if (k == of.size()) of.emplace_back(); if (k >= size_t(1) << (32 - PLACE)) return ~size_t(0); Slab& s = of[k]; s = {}; s.shelf = shelf; s.wide = w; s.nv = nv; s.ni = ni; s.rows = nt; s.v.give(0, w ? nv : std::min(nv, LAST)); /* in a browser the number 65535 is no corner but begins a new strip */ s.i.give(0, ni); s.t.give(0, nt / ROW); s.s.give(0, nt / ROW / SIDES);
    const int c = perCorner(kind); glGenVertexArrays(1, &s.vao); glBindVertexArray(s.vao); glGenBuffers(1, &s.vb); glBindBuffer(GL_ARRAY_BUFFER, s.vb); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(nv) * c, nullptr, GL_STATIC_DRAW); for (GLuint q = 0; q < (kind == THINGS ? 5u : kind == SQUARES ? 2u : 1u); q++) glEnableVertexAttribArray(q);
    // only formats that every card has as they are: Direct3D has no slopes with a sign in ten bits, and a browser on Windows would keep others beside them for all corners
    glVertexAttribIPointer(0, 4, GL_UNSIGNED_SHORT, c, (void*)0); if (kind == THINGS) { glVertexAttribIPointer(1, 1, GL_UNSIGNED_INT, c, (void*)8); glVertexAttribIPointer(2, 2, GL_UNSIGNED_SHORT, c, (void*)12); glVertexAttribPointer(3, 4, GL_UNSIGNED_BYTE, 1, c, (void*)16); glVertexAttribPointer(4, 4, GL_UNSIGNED_BYTE, 1, c, (void*)20); }
    else if (kind == SQUARES) { glVertexAttribIPointer(1, 2, GL_UNSIGNED_INT, c, (void*)8); s.table = tableOf(TABLE, GL_RGBA32UI, GL_RGBA_INTEGER, nt / ROW); if (sides) s.side = tableOf(TABLE + 1, GL_RG32UI, GL_RG_INTEGER, nt / ROW / SIDES); }
    glGenBuffers(1, &s.ib); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s.ib); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(ni) * (w ? 4 : 2), nullptr, GL_STATIC_DRAW); glBindVertexArray(0); const size_t b = sizeOf(s, kind); bytes += b; gAll += b; return k;
}
void Slabs::give(size_t k) {
    Slab& s = of[k]; if (!s.vao) return; const size_t b = sizeOf(s, kind); bytes -= b; gAll -= b; glBindVertexArray(0); glDeleteVertexArrays(1, &s.vao); for (GLuint* q : {&s.vb, &s.ib}) if (*q) glDeleteBuffers(1, q); for (GLuint* q : {&s.table, &s.side}) if (*q) glDeleteTextures(1, q); s = {}; }
GLenum Slabs::any() { size_t k = 0; while (k < of.size() && !of[k].vao) k++; if (k == of.size()) k = take(kind == THINGS || !wide ? 65536 : corners, indices, rows, wide, 0); if (k >= of.size()) return GL_UNSIGNED_INT; bind(k); return type(k); }
void Slabs::clear() { for (size_t k = 0; k < of.size(); k++) give(k); of.clear(); held = 0; }
bool firstCorner(bool on);      // shares.cpp
bool Slabs::large = false; bool Slabs::turned() { return gCan.first && !gCan.shares; }
bool Slabs::put(Spot& s, Mesh& m, const uint32_t* i, uint32_t ni, int shelf) {
    const uint32_t nv = m.nv, np = uint32_t(m.table.size() / 4), lines = (np + ROW - 1) / ROW, ns = uint32_t(m.sides.size()), lines2 = (ns + ROW - 1) / ROW; size_t to = ~size_t(0); uint32_t v0 = 0, i0 = 0, t0 = 0, s0 = 0; if (!nv || !ni) return false;
    auto fits = [&](size_t k) { Slab& q = of[k]; if (!q.vao || q.shelf != shelf || !q.v.take(nv, v0)) return false; if (q.i.take(ni, i0)) { if (q.t.take(lines, t0)) { if (q.s.take(lines2, s0)) return true; q.t.give(t0, lines); } q.i.give(i0, ni); } q.v.give(v0, nv); return false; };
    // the fullest slab that has room, so that others can empty
    std::vector<std::pair<uint32_t, size_t>> by; for (size_t k = 0; k < of.size(); k++) if (of[k].vao && of[k].shelf == shelf && int(k) != avoid) by.push_back({of[k].used, k}); std::sort(by.rbegin(), by.rend()); for (auto& b : by) if (fits(b.second)) { to = b.second; break; }
    if (to == ~size_t(0) && avoid >= 0) return false;
    if (to == ~size_t(0)) {      // one that is larger than a slab gets one of its own
        const uint32_t want = std::max(lines, lines2 * SIDES) * ROW; const bool large = nv > (wide ? corners : std::min(corners, LAST)) || ni > room(shelf) || want > rows; if (std::max(np, ns) > 65535) { fprintf(stderr, "a square has too many kinds of corners: %u, %u\n", np, ns); return false; } to = large ? take(nv, ni, kind == SQUARES ? std::max(want, uint32_t(ROW * SIDES)) : 0, wide || nv > LAST, shelf) : take(corners, room(shelf), kind == SQUARES ? rows : 0, wide, shelf); if (to == ~size_t(0) || !fits(to)) return false; }
    Slab& q = of[to]; if (np && (t0 || s0)) { const uint32_t p0 = t0 * ROW, e0 = s0 * ROW; Corner16* c = reinterpret_cast<Corner16*>(m.v.data()); for (uint32_t k = 0; k < nv; k++) { c[k].row = uint16_t(c[k].row + p0); if (ns) { const uint32_t e = (c[k].u >> 24 | c[k].v >> 24 << 8) + e0; c[k].u = (c[k].u & 0xffffff) | (e & 255) << 24; c[k].v = (c[k].v & 0xffffff) | (e >> 8 & 255) << 24; } } }
    const int c = perCorner(kind); glBindVertexArray(0); glBindBuffer(GL_ARRAY_BUFFER, q.vb); glBufferSubData(GL_ARRAY_BUFFER, GLintptr(v0) * c, GLsizeiptr(nv) * c, m.v.data());
    if (np) { m.table.resize(size_t(lines) * ROW * 4); glActiveTexture(GL_TEXTURE0 + TABLE); glBindTexture(GL_TEXTURE_2D, q.table); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, GLint(t0), ROW, GLsizei(lines), GL_RGBA_INTEGER, GL_UNSIGNED_INT, m.table.data()); if (ns && q.side) { m.sides.resize(size_t(lines2) * ROW); glActiveTexture(GL_TEXTURE0 + TABLE + 1); glBindTexture(GL_TEXTURE_2D, q.side); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, GLint(s0), ROW, GLsizei(lines2), GL_RG_INTEGER, GL_UNSIGNED_INT, m.sides.data()); } glActiveTexture(GL_TEXTURE0); }
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, q.ib); const bool turn = turned(); auto from = [&](uint32_t k) { return i[turn ? k - k % 3 + (k + 2) % 3 : k] + v0; }; /* the last corner to the front */ if (q.wide) { static std::vector<uint32_t> t; t.resize(ni); for (uint32_t k = 0; k < ni; k++) t[k] = from(k); glBufferSubData(GL_ELEMENT_ARRAY_BUFFER, GLintptr(i0) * 4, GLsizeiptr(ni) * 4, t.data()); } else { static std::vector<uint16_t> t; t.resize(ni); for (uint32_t k = 0; k < ni; k++) t[k] = uint16_t(from(k)); glBufferSubData(GL_ELEMENT_ARRAY_BUFFER, GLintptr(i0) * 2, GLsizeiptr(ni) * 2, t.data()); } glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0);
    s = {uint32_t(to) << PLACE | i0, ni, v0, nv, t0, lines, s0, lines2}; q.used += nv; held += size_t(nv) * size_t(c) + size_t(ni) * (q.wide ? 4 : 2) + size_t(lines) * ROW * 16 + size_t(lines2) * ROW * 8; return true;
}
bool Slabs::thin(size_t k) const { const Slab& s = of[k]; return s.vao && (s.nv == corners || s.nv == 65536) && float(s.used) < (kind == THINGS ? .72f : .62f) * float(s.nv); }
int Slabs::sparse(const std::function<bool(int)>& leave) const {
    int best = -1; float least = 1; for (size_t k = 0; k < of.size(); k++) { const Slab& s = of[k]; if (!thin(k) || (leave && leave(int(k)))) continue; const float full = float(s.used) / float(s.nv); if (full >= least) continue; uint64_t room = 0; for (size_t j = 0; j < of.size(); j++) if (j != k && of[j].vao && of[j].shelf == s.shelf && of[j].nv == s.nv) room += of[j].nv - of[j].used; if (room > uint64_t(s.used) + s.nv / 4) least = full, best = int(k); } return best; }
void Slabs::drop(Spot& s) {
    if (!s.in()) return; const size_t k = slabOf(s.at); Slab& q = of[k]; held -= size_t(s.nv) * size_t(perCorner(kind)) + size_t(s.ni) * (q.wide ? 4 : 2) + size_t(s.np) * ROW * 16 + size_t(s.ns) * ROW * 8; q.v.give(s.v0, s.nv); q.i.give(placeOf(s.at), s.ni); q.t.give(s.p0, s.np); q.s.give(s.s0, s.ns); q.used -= s.nv; s = {}; if (!q.used) give(k); }
void Slabs::draw(const std::vector<uint32_t>& first, const std::vector<GLsizei>& n) {
    static std::vector<uint32_t> from; static std::vector<GLsizei> cnt; static std::vector<const void*> at; from.assign(of.size() + 1, 0); for (uint32_t f : first) if (slabOf(f) < of.size()) from[slabOf(f) + 1]++; for (size_t k = 1; k < from.size(); k++) from[k] += from[k - 1]; cnt.resize(first.size()); at.resize(first.size());
    { static std::vector<uint32_t> to; to.assign(from.begin(), from.end()); for (size_t k = 0; k < first.size(); k++) if (const size_t s = slabOf(first[k]); s < of.size()) { const uint32_t q = to[s]++; cnt[q] = n[k]; at[q] = (const void*)(size_t(placeOf(first[k])) * size(s)); } }
    if (turned()) firstCorner(true);
    for (size_t s = 0; s < of.size(); s++) { const uint32_t a = from[s], b = from[s + 1]; if (a == b || !of[s].vao) continue; bind(s);
#ifdef __EMSCRIPTEN__
        if (gCan.multi && b - a > 1) glMultiDrawElementsWEBGL(GL_TRIANGLES, &cnt[a], type(s), &at[a], GLsizei(b - a)); else for (uint32_t k = a; k < b; k++) glDrawElements(GL_TRIANGLES, cnt[k], type(s), at[k]);
#else
        glMultiDrawElements(GL_TRIANGLES, &cnt[a], type(s), &at[a], GLsizei(b - a));
#endif
    }
    if (turned()) firstCorner(false);
}
