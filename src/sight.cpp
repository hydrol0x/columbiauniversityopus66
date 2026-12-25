// What can be seen from where one stands (sight.h). The file tells for every square of 16 m in which places, cubes of 8 m, an eye there sees anything. When another square comes near, all pieces and groups are asked once whether they
// reach into such a place; the lists of the frames that follow walk only over those that do. The horizon (occlude.cpp) and the angle of view go on as before: this only takes out what they cannot know.
// --see DIR works it out from a cooked world (ALSO=DIR3: and looks for the things of a fuller one too): eyes every 8 m and at three heights, and then more of them wherever chance eyes still find something new. At the foot of this file.
#include "sight.h"
#include "chapel_inside.h"
#include "cook.h"
#include "lists.h"
#include "quality.h"
#include "render.h"
#include "switches.h"
#include <algorithm>
#if __has_include("inside.h")
#include "inside.h"
static bool indoors(vec3 p) { return chapel::within(p) || inside::within(p); }
#else
static bool indoors(vec3 p) { return chapel::within(p); }
#endif
bool roomAt(vec3 feet);
namespace {
// places
constexpr float S = 8, X0 = -1104, Y0 = -1104, Z0 = -24; constexpr int NX = 276, NY = 304, NZ = 32, WX = (NX + 63) / 64, WORDS = WX * NY * NZ;
// squares of ground, and blocks of four by four of them, which share most of what they see
constexpr float C = 16, CX0 = -704, CY0 = -832; constexpr int CX = 88, CY = 120, BX = CX / 4, BY = CY / 4;
struct Block { int32_t x = 0, y = 0; float lo[16], hi[16] /* between which heights an eye was tried; hi below lo: the square is not known */; std::vector<uint32_t> at; std::vector<uint16_t> who; Block() { for (int k = 0; k < 16; k++) lo[k] = 1, hi[k] = 0; } };
// How far a model really reaches from its foot, as modelled: sideways, down and up, and how much of a copy's stretching goes along with it. The renderer knows but one number, which makes of a street lamp a cube of twenty metres and of a tree
// one of forty. r below zero: cloth, vehicles and whatever else moves in a way of its own keep the old box.
struct Body { uint32_t name = 0; float r = -1, lo = 0, hi = 0, u = 0, v = 0, c = 0; };
uint32_t nameOf(const std::string& s) { uint32_t h = 2166136261u; for (char c : s) h = (h ^ uint8_t(c)) * 16777619u; return h; }
void bodyBox(const Body& b, int kind, const Inst& i, vec3& lo, vec3& hi) {      // of a copy, as gbuffer.vert stretches, leans and sways it
    float r = b.r * i.scale, z0 = b.lo * i.scale, z1 = b.hi * i.scale; if (kind == 0) { const float w = std::fabs(i.hw), h = std::fabs(i.hh) * b.v + w * b.c; r += w * b.u; z0 -= h; z1 += h; r += .2f; z0 -= .2f; z1 += .2f; }
    else { const bool leans = i.hw > 1.5f; const float h = std::fabs(i.hh); z0 = std::min(z0, 0.f) * (1 + h) - (kind == 1 ? 1.5f : .5f); z1 = z1 * (1 + h) + .5f; r = leans ? r + std::fabs(i.hw - 2) * z1 : r * (1 + std::fabs(i.hw)); r += kind == 2 ? 1.f : .4f; }
    lo = {i.p.x - r, i.p.y - r, i.p.z + z0}; hi = {i.p.x + r, i.p.y + r, i.p.z + z1}; }
inline int placeOf(int i, int j, int k) { return (k * NY + j) * NX + i; }
bool touches(const uint64_t* b, vec3 lo, vec3 hi) {      // does the box reach into a place that is marked? What lies outside of all places counts as marked
    const float e = .02f; const int a0 = int(std::floor((lo.x - e - X0) * (1 / S))), a1 = int(std::floor((hi.x + e - X0) * (1 / S))), b0 = int(std::floor((lo.y - e - Y0) * (1 / S))), b1 = int(std::floor((hi.y + e - Y0) * (1 / S))), c0 = int(std::floor((lo.z - e - Z0) * (1 / S))), c1 = int(std::floor((hi.z + e - Z0) * (1 / S)));
    if (a0 < 0 || b0 < 0 || c0 < 0 || a1 >= NX || b1 >= NY || c1 >= NZ) return true;
    for (int c = c0; c <= c1; c++) for (int r = b0; r <= b1; r++) { const uint64_t* q = b + (c * NY + r) * WX; for (int w = a0 >> 6; w <= a1 >> 6; w++) { uint64_t m = ~0ull; if (w == a0 >> 6) m &= ~0ull << (a0 & 63); if (w == a1 >> 6) m &= ~0ull >> (63 - (a1 & 63)); if (q[w] & m) return true; } } return false;
}
void mark(uint64_t* b, uint32_t p) { const uint32_t i = p % NX, r = p / NX; b[r * WX + (i >> 6)] |= 1ull << (i & 63); }
void blockArk(Ark& a, std::vector<Block>& B, std::vector<Body>& M) {
    uint32_t sign = 0x4E454553, version = 1, n = uint32_t(B.size()); float c = C, s = S, x = X0, y = Y0, z = Z0; int32_t nx = NX, ny = NY, nz = NZ; a(sign, version, c, s, x, y, z, nx, ny, nz, n); if (sign != 0x4E454553 || version != 1 || c != C || s != S || x != X0 || y != Y0 || z != Z0 || nx != NX || ny != NY || nz != NZ || n > BX * BY) { a.good = false; return; }
    a(M); if (!a.out) B.assign(n, {}); for (auto& b : B) { a(b.x, b.y, b.lo, b.hi); std::vector<uint32_t> d = b.at; if (a.out) for (size_t k = d.size(); k-- > 1;) d[k] -= d[k - 1]; a(d, b.who); if (a.out) continue; for (size_t k = 1; k < d.size(); k++) d[k] += d[k - 1]; if (d.size() != b.who.size() || (!d.empty() && d.back() >= uint32_t(NX * NY * NZ)) || b.x < 0 || b.y < 0 || b.x >= BX || b.y >= BY) { a.good = false; return; } b.at.swap(d); }
}
struct Set { int n = 0, c[4]; bool has(int x) const { for (int k = 0; k < n; k++) if (c[k] == x) return true; return false; } bool holds(const Set& o) const { for (int k = 0; k < o.n; k++) if (!has(o.c[k])) return false; return true; } };
struct Box { vec3 lo, hi; };
struct Answer { Set of; std::vector<uint64_t> place; std::vector<uint8_t> piece, group; std::vector<uint32_t> list, first; };      // for all these squares together. list: the groups of each model that are seen, first: where those of a model begin
struct {
    Renderer* r = nullptr; std::vector<Block> block; std::vector<int> at; Answer a[2]; int now = 0; bool ok = false; uint32_t turn = 0;
    std::vector<Body> body /* of each model */; std::vector<std::vector<Box>> box /* of each group of a model */, row /* of sixteen that follow each other */; std::vector<uint32_t> base /* first number of the groups of a model */, sent /* how many there were */; std::vector<uint8_t> loose /* they are laid anew with the day, or drive */; bool moved = false /* groups have come since */;
    int stage = -1; size_t next = 0;      // how far the other answer is
} T;
const Block* blockAt(int c) { const int k = T.at[size_t(c / CX / 4) * BX + size_t(c % CX / 4)]; return k < 0 ? nullptr : &T.block[size_t(k)]; }
int inBlock(int c) { return (c / CX & 3) * 4 + (c % CX & 3); }
bool known(int c) { const Block* b = blockAt(c); return b && b->hi[inBlock(c)] > b->lo[inBlock(c)]; }
int squareOf(float x, float y) { const int i = int(std::floor((x - CX0) / C)), j = int(std::floor((y - CY0) / C)); return i < 0 || j < 0 || i >= CX || j >= CY ? -1 : j * CX + i; }
}
// The copies of a model have been sorted into groups anew: at the start, and when more of them have come (cook.cpp)
void Sight::grouped(uint32_t k) {
    if (!T.r || k >= T.loose.size() || T.loose[k]) return; const auto& G = T.r->pg[k].r; auto &B = T.box[k], &Q = T.row[k]; B.resize(G.size()); Q.clear(); T.sent[k] = uint32_t(G.size()); T.moved = true;
    for (size_t j = 0; j < G.size(); j++) { const auto& g = G[j]; auto& o = B[j]; o = {g.lo, g.hi}; if (T.body[k].r >= 0) { vec3 a{1e9f, 1e9f, 1e9f}, b{-1e9f, -1e9f, -1e9f}, lo, hi; for (uint32_t i = g.first; i < g.first + g.count; i++) bodyBox(T.body[k], T.r->kindP[k], T.r->world->inst[k][i], lo, hi), a = vmin(a, lo), b = vmax(b, hi); o = {vmax(a, g.lo), vmin(b, g.hi)}; } if (j % 16 == 0) Q.push_back(o); else Q.back() = {vmin(Q.back().lo, o.lo), vmax(Q.back().hi, o.hi)}; }
}
bool Sight::load(Renderer& r, const std::string& file) {
    T.block.clear(); T.ok = false; T.a[0] = T.a[1] = {}; T.stage = -1; Ark a; a.out = false; if (!readFile(file, a.d) && !readFile(assetPath("assets/world/seen.blk"), a.d)) return false; std::vector<Block> B; std::vector<Body> M; blockArk(a, B, M); if (!a.good) { fprintf(stderr, "%s is damaged\n", file.c_str()); return false; }
    T.block.swap(B); T.at.assign(size_t(BX * BY), -1); size_t n = 0, p = 0; for (size_t k = 0; k < T.block.size(); k++) { auto& b = T.block[k]; T.at[size_t(b.y * BX + b.x)] = int(k); for (int q = 0; q < 16; q++) n += b.hi[q] > b.lo[q]; p += b.at.size(); }
    const size_t np1 = r.pg.size(); T.r = &r; T.loose.assign(np1, 0); T.body.assign(np1, {}); T.sent.assign(np1, 0); T.box.assign(np1, {}); T.row.assign(np1, {}); T.moved = true;
    for (size_t k = 0; k < np1; k++) { const Proto& P = r.world->protos[k]; T.loose[k] = P.vehicle || !P.name.compare(0, 11, "fall_leaves"); const uint32_t h = nameOf(P.name); const auto it = std::lower_bound(M.begin(), M.end(), h, [](const Body& b1, uint32_t x) { return b1.name < x; }); if (it != M.end() && it->name == h) T.body[k] = *it; } parallelFor(int(np1), [](int k) { grouped(uint32_t(k)); }, 16);
    fprintf(stderr, "sight: %zu squares of %.0f m are known, %zu places, %.1f MB\n", n, C, p, double(a.d.size()) * 1e-6); return true;
}
// One portion of the work on the answer for other squares; true: it is finished
template <class Answer> bool Sight::work(Answer& A, size_t portion) {
    auto& R = *T.r; const size_t np = R.chunks.size();
    if (T.stage == 0) {
        A.place.assign(WORDS, 0); for (int q = 0; q < A.of.n; q++) { const Block& b = *blockAt(A.of.c[q]); const uint16_t m = uint16_t(1 << inBlock(A.of.c[q])); for (size_t k = 0; k < b.at.size(); k++) if (b.who[k] & m) mark(A.place.data(), b.at[k]); }
        A.piece.resize(np); A.group.assign(T.base.back(), 1); A.list.clear(); A.first.assign(T.base.size(), 0); T.stage = 1; T.next = 0; return false; }
    if (T.stage == 1) { const size_t e = std::min(np, T.next + portion); for (; T.next < e; T.next++) A.piece[T.next] = touches(A.place.data(), R.chunks[T.next].lo, R.chunks[T.next].hi); if (T.next == np) T.stage = 2, T.next = 0; return false; }
    for (size_t left = portion; T.next < T.sent.size(); T.next++) { const size_t k = T.next; if (left == 0) return false; A.first[k] = uint32_t(A.list.size()); if (T.loose[k]) continue; const auto& G = R.pg[k].r; uint8_t* o = &A.group[T.base[k]]; const auto &B = T.box[k], &W = T.row[k]; for (size_t q = 0; q < G.size(); q += 16) { const size_t e = std::min(q + 16, G.size()); if (const Box& m = W[q / 16]; e > q + 1 && !touches(A.place.data(), m.lo, m.hi)) { std::fill(o + q, o + e, uint8_t(0)); continue; } for (size_t j = q; j < e; j++) if ((o[j] = touches(A.place.data(), B[j].lo, B[j].hi))) A.list.push_back(uint32_t(j)); } left -= std::min(left, G.size() + 1); }
    A.first.back() = uint32_t(A.list.size()); T.stage = -1; return true;
}
void Sight::look(vec3 eye) {
    T.ok = false; if (T.block.empty() || !sw(SW_SEEN)) return; const int c = squareOf(eye.x, eye.y); if (c < 0 || !::known(c) || indoors(eye)) return; { const Block& b = *blockAt(c); const int q = inBlock(c); if (eye.z < b.lo[q] || eye.z > b.hi[q]) return; }
    if (T.moved) { T.moved = false; T.a[0].of = T.a[1].of = {}; T.stage = -1; T.base.assign(1, 0); for (uint32_t n : T.sent) T.base.push_back(T.base.back() + n); }
    auto near = [&](float d) { Set w; w.c[w.n++] = c; for (float x : {-d, d}) for (float y : {-d, d}) { const int o = squareOf(eye.x + x, eye.y + y); if (o >= 0 && !w.has(o) && ::known(o)) w.c[w.n++] = o; } return w; };      // those next to it a few steps before they are entered, so that there is time
    const Set w = near(5); Answer& A = T.a[T.now]; if (A.of.holds(w) && near(7.5f).holds(A.of)) { T.ok = true; T.stage = -1; return; } Answer& B = T.a[1 - T.now]; if (T.stage < 0 || !B.of.holds(w) || !w.holds(B.of)) B.of = w, T.stage = 0;
    const bool all = !A.of.has(c); bool done = work(B, 16000); while (all && !done) done = work(B, ~size_t(0) >> 1); if (done) T.now = 1 - T.now, T.turn++; T.ok = true;
}
bool Sight::known() { return T.ok; }
bool Sight::still(uint32_t k) { const auto& v = T.a[T.now].piece; return !T.ok || k >= v.size() || v[k]; }
bool Sight::group(uint32_t p, uint32_t q) { return !T.ok || p >= T.sent.size() || T.loose[p] || q >= T.sent[p] || T.a[T.now].group[T.base[p] + q]; }
const uint32_t* Sight::groups(uint32_t p, size_t& n) { if (!T.ok || p >= T.sent.size() || T.loose[p]) return nullptr; const auto& A = T.a[T.now]; n = A.first[p + 1] - A.first[p]; static const uint32_t none = 0; return n ? &A.list[A.first[p]] : &none; }
bool Sight::box(vec3 lo, vec3 hi) { return !T.ok || touches(T.a[T.now].place.data(), lo, hi); }
void Sight::tight(uint32_t p, const Inst& i, vec3& lo, vec3& hi) { if (T.ok && T.body[p].r >= 0) { vec3 a, b; bodyBox(T.body[p], T.r->kindP[p], i, a, b); lo = vmax(lo, a); hi = vmin(hi, b); } }
void Sight::tight(uint32_t p, uint32_t q, vec3& lo, vec3& hi) { if (T.ok && !T.loose[p]) lo = T.box[p][q].lo, hi = T.box[p][q].hi; }
static bool gPlain = false;      // tests: the same versions with and without
float Sight::reach() { static const float FAR[3] = {1, 1, 1.5f}; return T.block.empty() || !sw(SW_SEEN) || gPlain ? 1.f : FAR[tierNow()]; }      // tier 2 draws as many triangles with it as it did before, but none of them behind a wall; what telephones and laptops save goes into pixels first (quality.cpp)
uint32_t Sight::turn() { return T.turn; }
#ifndef __EMSCRIPTEN__
// ---- worked out beforehand ---------------------------------------------------------------------------------------------------------------------------
#include "bvh.h"
#include "cooked.h"
#include "player.h"
#include "meter.h"
#include <array>
#include <ctime>
#include <mutex>
#include <set>
#include <sstream>
#include <thread>
#include <unordered_set>
#if __has_include("nearby.h")
#include "nearby.h"
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);      // cook.cpp
#endif
struct Sighter {      // sees what the renderer keeps to itself
    World& w; Player& me; Renderer& R;
    static constexpr int N = 768, T8 = N / 8, FACES = 6; static constexpr float NEAR = .1f;
    // what hides: the still world and firm parts, corners only
    std::vector<vec3> sv; std::vector<uint32_t> si; struct Corner { vec3 p; float u, v, c; }; std::vector<Corner> tv; std::vector<uint32_t> ti; struct Form { uint32_t i0 = 0, n = 0, v0 = 0, nv = 0; }; std::vector<Form> form /* three for each model */, piece;
    std::vector<uint8_t> firm, held /* whose mesh is kept: firm ones, and large ones, which are asked place by place */; struct Copy { vec3 lo, hi; }; std::vector<Body> body; std::map<std::pair<uint32_t, uint32_t>, std::vector<Copy>> split /* large copies, place by place */; std::vector<std::vector<Copy>> copy /* of each model, in the order of the renderer's */; struct Thing { vec3 lo, hi; float far; uint32_t k /* model, or none */, first, n; }; std::vector<Thing> thing;
    struct Eye { vec3 p; };
    // Six pictures of 90 degrees round an eye. z: how near the nearest wall is, 1 / distance along the view; far: of each eight by eight pixels the farthest; old: far is to be worked out again
    struct Round {
        std::vector<float> z, far; std::vector<uint8_t> old; vec3 e; std::vector<uint64_t> bits = std::vector<uint64_t>(WORDS, 0); std::vector<uint32_t> hit; std::vector<float> x, y, d, X, Y, V; std::vector<std::pair<float, uint32_t>> order; std::vector<uint32_t> id /* the test: which item each pixel shows */; uint32_t now = 0; long tris = 0;
        Round() : z(size_t(FACES) * N * N), far(size_t(FACES) * T8 * T8), old(far.size()) {}
        void begin(vec3 eye) { e = eye; std::fill(id.begin(), id.end(), ~0u); std::fill(z.begin(), z.end(), 0.f); std::fill(far.begin(), far.end(), 0.f); std::fill(old.begin(), old.end(), uint8_t(0)); for (uint32_t p : hit) bits[p / NX * WX + (p % NX >> 6)] = 0; hit.clear(); }
        static vec3 turn(int f, vec3 p) { switch (f) { case 0: return {-p.y, p.z, p.x}; case 1: return {p.x, p.z, p.y}; case 2: return {p.y, p.z, -p.x}; case 3: return {-p.x, p.z, -p.y}; case 4: return {p.x, p.y, p.z}; default: return {p.x, -p.y, -p.z}; } }      // to the right, up, away
        static vec3 back(int f, float a, float b) { switch (f) { case 0: return {1, -a, b}; case 1: return {a, 1, b}; case 2: return {-1, a, b}; case 3: return {-a, -1, b}; case 4: return {a, b, 1}; default: return {a, -b, -1}; } }
        // the box as the side sees it: right, up, away
        static void turned(int f, vec3 lo, vec3 hi, vec3& a, vec3& b) { const vec3 p = turn(f, lo), q = turn(f, hi); a = vmin(p, q); b = vmax(p, q); }
        static bool in(vec3 a, vec3 b) { return b.z > NEAR && a.x < b.z && -b.x < b.z && a.y < b.z && -b.y < b.z; }
        bool behind(int f, vec3 a, vec3 b) {      // everything it can cover on this side is covered already by what is nearer than its nearest point
            if (a.z < NEAR) return false; const float n = 1 / a.z, m = 1 / b.z, x0 = std::min(a.x * n, a.x * m), x1 = std::max(b.x * n, b.x * m), y0 = std::min(a.y * n, a.y * m), y1 = std::max(b.y * n, b.y * m); auto at = [](float v) { return int(std::floor(((v * .5f + .5f) * N) / 8)); }; const float px = 2.f / N;
            const int i0 = std::max(0, at(x0 - px)), i1 = std::min(T8 - 1, at(x1 + px)), j0 = std::max(0, at(y0 - px)), j1 = std::min(T8 - 1, at(y1 + px)); for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) if (farthest(f, i, j) < n) return false; return true;
        }
        float farthest(int f, int i, int j) { const size_t q = (size_t(f) * T8 + size_t(j)) * T8 + size_t(i); if (old[q]) { old[q] = 0; float m = 1e9f; const float* s = &z[(size_t(f) * N + size_t(j) * 8) * N + size_t(i) * 8]; for (int y1 = 0; y1 < 8; y1++, s += N) for (int x1 = 0; x1 < 8; x1++) m = std::min(m, s[x1]); far[q] = m; } return far[q]; }
        bool hidden(vec3 lo, vec3 hi) { for (int f = 0; f < FACES; f++) { vec3 a, b; turned(f, lo - e, hi - e, a, b); if (in(a, b) && !behind(f, a, b)) return false; } return true; }
        void face(int f, const float* px, const float* py, const float* v, float* zf) {      // one triangle, in pixels
            const float lo = std::min({py[0], py[1], py[2]}), hi = std::max({py[0], py[1], py[2]}), xl = std::min({px[0], px[1], px[2]}), xh = std::max({px[0], px[1], px[2]}); if (hi < 0 || lo >= N || xh < 0 || xl >= N) return;
            const int j0 = std::max(0, int(std::ceil(lo - .5f))), j1 = std::min(N - 1, int(std::floor(hi - .5f))), c0 = std::max(0, int(std::ceil(xl - .5f))), c1 = std::min(N - 1, int(std::floor(xh - .5f))); if (j0 > j1 || c0 > c1) return;
            const float ax = px[1] - px[0], ay = py[1] - py[0], bx = px[2] - px[0], by = py[2] - py[0], det = ax * by - bx * ay; if (std::fabs(det) < 1e-6f) return; const float va = v[1] - v[0], vb = v[2] - v[0], gx = (va * by - vb * ay) / det, gy = (vb * ax - va * bx) / det, low = std::min({v[0], v[1], v[2]}), top = std::max({v[0], v[1], v[2]});
            float s[3]; for (int k = 0; k < 3; k++) { const int m = (k + 1) % 3; s[k] = py[m] != py[k] ? (px[m] - px[k]) / (py[m] - py[k]) : 0; }
            for (int j = j0; j <= j1; j++) { const float yy = float(j) + .5f; float l = 1e9f, r = -1e9f; for (int k = 0; k < 3; k++) { const int m = (k + 1) % 3; if ((py[k] > yy) == (py[m] > yy)) continue; const float q = px[k] + s[k] * (yy - py[k]); l = std::min(l, q); r = std::max(r, q); } const int i0 = std::max(c0, int(std::ceil(l - .5f))), i1 = std::min(c1, int(std::floor(r - .5f))); if (i0 > i1) continue;
                float* q = zf + size_t(j) * N; if (!id.empty()) { uint32_t* w = &id[(size_t(f) * N + size_t(j)) * N]; const float c2 = v[0] + gy * (yy - py[0]) + gx * (.5f - px[0]); for (int i = i0; i <= i1; i++) if (std::min(top, std::max(low, c2 + gx * float(i))) > q[i]) w[i] = now; } const float cc = v[0] + gy * (yy - py[0]) + gx * (.5f - px[0]); for (int i = i0; i <= i1; i++) { float t = cc + gx * float(i); t = t < low ? low : t > top ? top : t; q[i] = q[i] < t ? t : q[i]; } uint8_t* o = &old[(size_t(f) * T8 + size_t(j >> 3)) * T8]; for (int i = i0 >> 3; i <= i1 >> 3; i++) o[i] = 1; }
        }
        // corners (x, y, d) lie relative to the eye already
        void draw(const uint32_t* I, size_t n, uint32_t v0, size_t nv, vec3 lo, vec3 hi) {
            for (int f = 0; f < FACES; f++) { vec3 a, b; turned(f, lo, hi, a, b); if (!in(a, b) || behind(f, a, b)) continue; X.resize(nv); Y.resize(nv); V.resize(nv); const float* A = f == 0 || f == 2 ? y.data() : x.data(); const float* B = f < 4 ? d.data() : y.data(); const float* D = f == 0 || f == 2 ? x.data() : f == 1 || f == 3 ? y.data() : d.data(); const float sa = f == 0 || f == 3 ? -1.f : 1.f, sb = f == 5 ? -1.f : 1.f, sd = f == 2 || f == 3 || f == 5 ? -1.f : 1.f;
                for (size_t k = 0; k < nv; k++) { const float dd = D[k] * sd, m = 1 / (dd > NEAR ? dd : NEAR); V[k] = dd > NEAR ? m : -1.f; X[k] = (A[k] * sa * m * .5f + .5f) * N; Y[k] = (B[k] * sb * m * .5f + .5f) * N; }
                float* zf = &z[size_t(f) * N * N]; for (size_t t = 0; t + 2 < n; t += 3) { const uint32_t i[3] = {I[t] - v0, I[t + 1] - v0, I[t + 2] - v0}; const float v[3] = {V[i[0]], V[i[1]], V[i[2]]}; const int out = (v[0] < 0) + (v[1] < 0) + (v[2] < 0); if (out == 3) continue;
                    if (!out) { const float px[3] = {X[i[0]], X[i[1]], X[i[2]]}, py[3] = {Y[i[0]], Y[i[1]], Y[i[2]]}; face(f, px, py, v, zf); continue; }
                    vec3 p[4]; int m = 0; for (int k = 0; k < 3; k++) { const vec3 q = turn(f, {x[i[k]], y[i[k]], d[i[k]]}), o = turn(f, {x[i[(k + 1) % 3]], y[i[(k + 1) % 3]], d[i[(k + 1) % 3]]}); const bool iq = q.z > NEAR, io = o.z > NEAR; if (iq) p[m++] = q; if (iq != io) { const float s = (NEAR - q.z) / (o.z - q.z); p[m++] = {q.x + (o.x - q.x) * s, q.y + (o.y - q.y) * s, NEAR}; } }
                    for (int k = 2; k < m; k++) { float px[3], py[3], w[3]; const vec3 q[3] = {p[0], p[k - 1], p[k]}; for (int g = 0; g < 3; g++) w[g] = 1 / q[g].z, px[g] = (q[g].x * w[g] * .5f + .5f) * N, py[g] = (q[g].y * w[g] * .5f + .5f) * N; face(f, px, py, w, zf); } } tris += long(n / 3); }
        }
        void put(int i, int j, int k) { if (i < 0 || j < 0 || k < 0 || i >= NX || j >= NY || k >= NZ) return; uint64_t& q = bits[(size_t(k) * NY + size_t(j)) * WX + size_t(i >> 6)]; const uint64_t m = 1ull << (i & 63); if (!(q & m)) q |= m, hit.push_back(uint32_t(placeOf(i, j, k))); }
        void mark(vec3 lo, vec3 hi) { const float s = 1 / S; const int a1 = int(std::floor((hi.x - X0) * s)), b1 = int(std::floor((hi.y - Y0) * s)), c1 = int(std::floor((hi.z - Z0) * s)); for (int k = int(std::floor((lo.z - Z0) * s)); k <= c1; k++) for (int j = int(std::floor((lo.y - Y0) * s)); j <= b1; j++) for (int i = int(std::floor((lo.x - X0) * s)); i <= a1; i++) put(i, j, k); }
        bool all(vec3 lo, vec3 hi) const {      // are all places of the box marked?
            const float s = 1 / S; const int a0 = std::max(0, int(std::floor((lo.x - X0) * s))), a1 = std::min(NX - 1, int(std::floor((hi.x - X0) * s))), b0 = std::max(0, int(std::floor((lo.y - Y0) * s))), b1 = std::min(NY - 1, int(std::floor((hi.y - Y0) * s))), c0 = std::max(0, int(std::floor((lo.z - Z0) * s))), c1 = std::min(NZ - 1, int(std::floor((hi.z - Z0) * s))); for (int c = c0; c <= c1; c++) for (int j = b0; j <= b1; j++) for (int i = a0; i <= a1; i++) if (!(bits[(size_t(c) * NY + size_t(j)) * WX + size_t(i >> 6)] >> (i & 63) & 1)) return false; return true; }
        size_t fresh(const uint64_t* know) const {      // pixels of places that are not known yet
            size_t n = 0; for (int f = 0; f < FACES; f++) { const float* q = &z[size_t(f) * N * N]; for (int j = 0; j < N; j += 2) for (int i = 0; i < N; i += 2) { const float v = q[size_t(j) * N + size_t(i)]; if (v <= 0) continue; const vec3 p = e + back(f, (float(i) + .5f) * (2.f / N) - 1, (float(j) + .5f) * (2.f / N) - 1) * (1 / v); n += 4 * !touches(know, p, p); } } return n; }
        void unhidden(vec3 lo, vec3 hi) {      // of a box that shows: those of its places that may do so themselves
            const float s = 1 / S; const int a0 = int(std::floor((lo.x - X0) * s)), b0 = int(std::floor((lo.y - Y0) * s)), c0 = int(std::floor((lo.z - Z0) * s)), a1 = int(std::floor((hi.x - X0) * s)), b1 = int(std::floor((hi.y - Y0) * s)), c1 = int(std::floor((hi.z - Z0) * s)); if (a0 == a1 && b0 == b1 && c0 == c1) { put(a0, b0, c0); return; }
            for (int k = c0; k <= c1; k++) for (int j = b0; j <= b1; j++) for (int i = a0; i <= a1; i++) { const vec3 p{X0 + float(i) * S, Y0 + float(j) * S, Z0 + float(k) * S}; if (!all(p + vec3{1, 1, 1}, p + vec3{2, 2, 2}) && !hidden(vmax(lo, p), vmin(hi, p + vec3{S, S, S}))) put(i, j, k); } }
        void surfaces() {      // the places of all pixels, each as wide as it is there and a hand more
            for (int f = 0; f < FACES; f++) { vec3 was{1e9f, 0, 0}, to{-1e9f, 0, 0}; const float* q = &z[size_t(f) * N * N]; for (int j = 0; j < N; j++) for (int i = 0; i < N; i++, q++) { if (*q <= 0) continue; const float d1 = 1 / *q, m = .1f + d1 * (2.f / N); const vec3 p = e + back(f, (float(i) + .5f) * (2.f / N) - 1, (float(j) + .5f) * (2.f / N) - 1) * d1;
                if (p.x - m >= was.x && p.y - m >= was.y && p.z - m >= was.z && p.x + m < to.x && p.y + m < to.y && p.z + m < to.z) continue; mark(p - vec3{m, m, m}, p + vec3{m, m, m}); was = {X0 + std::floor((p.x - X0) / S) * S, Y0 + std::floor((p.y - Y0) / S) * S, Z0 + std::floor((p.z - Z0) / S) * S}; to = was + vec3{S, S, S}; } }
        }
    };
    bool read(const std::string& dir); bool also(const std::string& dir); bool reaches(const std::string& dir, Cook& c, std::vector<Body>& o); bool firmly(uint32_t k) const; void gather(); void see(Round& o, vec3 eye) const; int bake(const std::string& dir, int threads, vec2 lo, vec2 hi, double minutes); int test(const std::string& dir, int n);
    // floors on which one can stand, every two metres: the upper one, and the street under the deck
    static constexpr float FX = -704, FY = -832; static constexpr int FW = int(CX * C / 2), FH = int(CY * C / 2); std::vector<std::array<float, 2>> floors; void stand(); bool standAt(float x, float y, float* z) const { const int i = int((x - FX) / 2), j = int((y - FY) / 2); if (i < 0 || j < 0 || i >= FW || j >= FH) return false; const auto& f = floors[size_t(j) * FW + size_t(i)]; z[0] = f[0]; z[1] = f[1]; return f[0] > -1e8f || f[1] > -1e8f; }
    bool free(vec3 e) const { if (roomAt({e.x, e.y, e.z - 1.6f}) || indoors(e)) return false; Bvh::Hit h; return !me.col.trace(e, {.01f, .02f, 1}, 60, h) || !h.back; }      // not within a wall
};
static bool begins(const std::string& n, const char* s) { return n.rfind(s, 0) == 0; }
// Parts that stand all year, day and night, and leave no pixel out: only behind them something is hidden for sure
bool Sighter::firmly(uint32_t k) const {
    const Proto& P = w.protos[k]; const std::string& n = P.name; if (R.kindP[k] != 0 || P.day || P.eve || P.fair || P.veil || P.leafy || P.vehicle || P.tree || P.foliage) return false;
    for (const char* q : {"in_" /* doors that open, what closes a shell until its rooms are here */, "wire_", "yule_", "spring_", "twig", "turf_leaf", "fu_redleaf", "fu_tanleaf", "wind_", "hedge_", "shrub_", "flora_", "litter_", "leaf", "dry_", "fall_", "pale_hydr"}) if (begins(n, q)) return false;
    return !(n.size() > 5 && (n.compare(n.size() - 5, 5, "_warm") == 0 || n.compare(n.size() - 5, 5, "_cold") == 0));
}
// How far each model reaches, from the meshes of all its versions, slice by slice
bool Sighter::reaches(const std::string& dir, Cook& c, std::vector<Body>& o) {
    const Renderer& r = c.r; const World& w1 = c.w; const size_t np = w1.protos.size(); struct Span { uint32_t from, to, k, lo, hi; }; std::vector<Span> span; o.assign(np, {}); for (size_t k = 0; k < np; k++) { o[k].name = nameOf(w1.protos[k].name); if (w1.inst[k].empty() || r.kindP[k] == 3) continue; for (int l = 0; l < w1.protos[k].nlod; l++) if (r.pg[k].count[l]) span.push_back({r.pg[k].first[l], r.pg[k].first[l] + r.pg[k].count[l], uint32_t(k), ~0u, 0}), o[k].r = 0, o[k].lo = 1e9f, o[k].hi = -1e9f; }
    for (int what : {4, 3}) for (int j = Cook::OWN; j < c.blocks(); j++) {      // the triangles of the things first: which corners belong to whom; then the corners
        const auto& s = c.slice[size_t(j - Cook::OWN)]; if (c.big[size_t(s.big)].what != what) continue; Ark a; a.out = false; if (!readFile(dir + "/" + c.name(j) + ".blk", a.d)) return false; const size_t n = size_t(s.n), f = size_t(s.from); std::vector<uint32_t> i; std::vector<Vtx> v; if (what == 4) i.resize(n), a.index(i.data(), n); else v.resize(n), a.corners(v.data(), n, 0, 0, false); if (!a.good) return false;
        for (auto& q : span) { if (what == 4) { for (size_t e = std::max(f, size_t(q.from)); e < std::min(f + n, size_t(q.to)); e++) q.lo = std::min(q.lo, i[e - f]), q.hi = std::max(q.hi, i[e - f]); continue; }
            Body& b = o[q.k]; const bool kit = r.kindP[q.k] == 0; for (size_t e = std::max(f, size_t(q.lo)); e < std::min(f + n, size_t(q.hi) + 1) && b.r >= 0; e++) { const Vtx& x = v[e - f]; if (kit && x.mat == M_FABRIC) { b.r = -1; break; } b.r = std::max(b.r, std::sqrt(x.p.x * x.p.x + x.p.y * x.p.y)); b.lo = std::min(b.lo, x.p.z); b.hi = std::max(b.hi, x.p.z); if (kit) b.u = std::max(b.u, std::fabs(x.u)), b.v = std::max(b.v, std::fabs(x.v)), b.c = std::max(b.c, std::fabs(float(x.ex[0]) - 128) / 127.f); } } }
    for (auto& b : o) if (b.r >= 0 && b.hi < b.lo) b.r = -1; return true;
}
bool Sighter::read(const std::string& dir) {
    glLoad([](const char*) -> void* { return (void*)+[]() -> long { return 0; }; }); Cook c{w, me, R}; for (int b = 0; b < Cook::OWN; b++) { const std::string n = c.name(b); if (n != "world" && n.compare(0, 4, "walk") && n != "maps" && n != "grass" && n != "letters" && n.compare(0, 6, "copies")) continue; Ark a; a.out = false; const std::string f = dir + "/" + n + ".blk"; if (!readFile(f, a.d)) { fprintf(stderr, "%s is missing\n", f.c_str()); return false; } c.block(a, b); if (!a.good) { fprintf(stderr, "%s is damaged\n", f.c_str()); return false; } }
    // of the meshes only what is needed: corners and triangles of the still world, and of the firm parts
    enum { STILL_V = 0, STILL_I = 2, THING_V = 3, THING_I = 4 }; const size_t np = w.protos.size(); firm.resize(np); held.resize(np); for (size_t k = 0; k < np; k++) firm[k] = firmly(uint32_t(k)) && !w.inst[k].empty(), held[k] = firm[k] || (R.kindP[k] == 0 && R.pg[k].R > 14 && !w.inst[k].empty()); std::vector<uint32_t> old; std::vector<uint8_t> need; std::vector<uint32_t> at;
    for (int what : {STILL_I, STILL_V, THING_I, THING_V}) {
        if (what == THING_V) {      // only the corners that the firm parts ask for, one behind the other
            form.assign(np * 3, {}); uint32_t top = 0; for (uint32_t x : old) top = std::max(top, x + 1); need.assign(top, 0); for (size_t k = 0; k < np; k++) if (held[k]) for (int l = 0; l < w.protos[k].nlod; l++) for (uint32_t q = R.pg[k].first[l]; q < R.pg[k].first[l] + R.pg[k].count[l]; q++) need[old[q]] = 1;
            at.assign(size_t(top) + 1, 0); for (uint32_t q = 0; q < top; q++) at[q + 1] = at[q] + need[q]; tv.resize(at[top]);
            for (size_t k = 0; k < np; k++) if (held[k]) for (int l = 0; l < w.protos[k].nlod; l++) { Form& f = form[k * 3 + size_t(l)]; f.i0 = uint32_t(ti.size()); f.n = R.pg[k].count[l]; uint32_t lo = ~0u, hi = 0; for (uint32_t q = 0; q < f.n; q++) { const uint32_t x = at[old[R.pg[k].first[l] + q]]; ti.push_back(x); lo = std::min(lo, x); hi = std::max(hi, x); } if (f.n) f.v0 = lo, f.nv = hi - lo + 1; }
            std::vector<uint32_t>().swap(old); }
        for (int j = Cook::OWN; j < c.blocks(); j++) { const auto& s = c.slice[size_t(j - Cook::OWN)]; const auto& b = c.big[size_t(s.big)]; if (b.what != what) continue; const std::string f = dir + "/" + c.name(j) + ".blk"; Ark a; a.out = false; if (!readFile(f, a.d)) { fprintf(stderr, "%s is missing\n", f.c_str()); return false; } const size_t n = size_t(s.n);
            if (what == STILL_I || what == THING_I) { auto& I = what == STILL_I ? si : old; I.resize(size_t(b.n)); a.index(&I[s.from], n); } else { std::vector<Vtx> t(n); a.corners(t.data(), n, 0, 0, false); if (what == STILL_V) { sv.resize(size_t(b.n)); for (size_t k = 0; k < n; k++) sv[s.from + k] = t[k].p; } else
                for (size_t k = 0; k < n; k++) if (s.from + k < need.size() && need[s.from + k]) tv[at[s.from + k]] = {t[k].p, t[k].u, t[k].v, (float(t[k].ex[0]) - 128) / 127.f}; } if (!a.good) { fprintf(stderr, "%s is damaged\n", f.c_str()); return false; } }
#if __has_include("nearby.h")
        if (what == STILL_V) for (size_t q = 0; q < R.nearby.square.of.size(); q++) {      // squares in full lie in files of their own: they stand for the light ones
            auto& z = R.nearby.square.of[q]; if (!z.ni) continue; Ark a; a.out = false; a.tier = c.tier; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; if (!readFile(dir + "/" + R.nearby.name(0, q), a.d)) { fprintf(stderr, "a square is missing in %s\n", dir.c_str()); return false; } pieceArk(a, 0, v, e, i); if (!a.good) return false;
            const uint32_t v0 = uint32_t(sv.size()); uint32_t at1 = uint32_t(si.size()); for (auto& x : v) sv.push_back(x.p); for (uint32_t x : i) si.push_back(x + v0); for (int k = z.fine0; k < z.fine1; k++) R.chunks[size_t(k)].first = at1, at1 += R.chunks[size_t(k)].count; for (int k = R.cells[size_t(z.a)].first; k < R.cells[size_t(z.a)].last; k++) R.chunks[size_t(k)].count = 0; }
#endif
        if (what == STILL_I) { size_t top = 0; for (auto& h : R.chunks) top = std::max(top, size_t(h.first) + h.count); si.resize(std::min(si.size(), top)); si.shrink_to_fit(); } }
    piece.resize(R.chunks.size()); for (size_t k = 0; k < piece.size(); k++) { auto& h = R.chunks[k]; uint32_t lo = ~0u, hi = 0; for (uint32_t q = h.first; q < h.first + h.count; q++) lo = std::min(lo, si[q]), hi = std::max(hi, si[q]); piece[k] = {h.first, h.count, lo, h.count ? hi - lo + 1 : 0}; }
    if (!reaches(dir, c, body)) return false; gather(); stand(); size_t nc = 0; for (auto& q : copy) nc += q.size(); size_t nf = 0; for (uint8_t f : firm) nf += f; fprintf(stderr, "sight: %zu pieces of %zu triangles, %zu firm parts of %zu models, %zu groups with %zu copies\n", piece.size(), si.size() / 3, nf, np, thing.size(), nc); return true;
}
void Sighter::gather() {
    copy.resize(w.protos.size()); for (size_t k = 0; k < w.protos.size(); k++) { const Proto& P = w.protos[k]; auto& O = copy[k]; const bool moves = !P.name.compare(0, 11, "fall_leaves"); if (moves || !P.nlod || !R.pg[k].count[P.nlod - 1]) continue; for (auto& i : w.inst[k]) { const float q = R.reach(k, i); Copy c{i.p - vec3{q, q, q}, i.p + vec3{q, q, q}}; if (body[k].r >= 0) { vec3 a, b; bodyBox(body[k], R.kindP[k], i, a, b); c = {vmax(a, c.lo), vmin(b, c.hi)}; } O.push_back(c); } for (auto& r : R.pg[k].r) if (!(P.vehicle && w.inst[k][r.first].ex[0] & 16)) thing.push_back({r.lo, r.hi, std::min(1e9f, P.dist[P.nlod - 1] * 2 + P.body * 2), uint32_t(k), r.first, r.count}); }
    for (auto& t : thing) if (held[t.k]) for (uint32_t j = t.first; j < t.first + t.n; j++) { const Copy& c = copy[t.k][j]; const vec3 e = c.hi - c.lo; const Form& f = form[t.k * 3]; if (e.x * e.z < 400 || !f.n) continue; std::map<uint32_t, Copy> m; Vtx v{}; for (uint32_t q = f.i0; q + 2 < f.i0 + f.n; q += 3) { vec3 a{1e9f, 1e9f, 1e9f}, b{-1e9f, -1e9f, -1e9f}; for (uint32_t s = 0; s < 3; s++) { const Corner& o = tv[ti[q + s]]; v.p = o.p; v.u = o.u; v.v = o.v; v.ex[0] = uint8_t(o.c * 127 + 128.5f); const vec3 p = instXf(w.inst[t.k][j], v); a = vmin(a, p); b = vmax(b, p); }
            a = a - vec3{.1f, .1f, .1f}; b = b + vec3{.1f, .1f, .1f}; auto at = [](float x, float x0) { return int(std::floor((x - x0) / S)); }; for (int z = std::max(0, at(a.z, Z0)); z <= std::min(NZ - 1, at(b.z, Z0)); z++) for (int y = std::max(0, at(a.y, Y0)); y <= std::min(NY - 1, at(b.y, Y0)); y++) for (int x = std::max(0, at(a.x, X0)); x <= std::min(NX - 1, at(b.x, X0)); x++) { const vec3 g{X0 + float(x) * S, Y0 + float(y) * S, Z0 + float(z) * S}; const vec3 l = vmax(a, g), h = vmin(b, g + vec3{S, S, S}); auto r = m.emplace(uint32_t(placeOf(x, y, z)), Copy{l, h}); if (!r.second) r.first->second = {vmin(r.first->second.lo, l), vmax(r.first->second.hi, h)}; } }
        auto& o = split[{t.k, j}]; for (auto& q : m) o.push_back(q.second); }
    auto box = [&](vec3 lo, vec3 hi, float far) { thing.push_back({lo, hi, far, ~0u, 0, 0}); }; for (auto& b : R.turf.block) box(b.lo, b.hi, 120); for (auto& b : R.cover.block) box(b.lo, b.hi, 1e9f); for (auto& g : R.print.g) box(g.lo, g.hi, g.far * 2);
}
// Copies that a lighter world leaves out and a fuller one has: they are looked for as well, so that one file serves both
bool Sighter::also(const std::string& dir) {
    World& o = *new World; Player& nobody = *new Player; Renderer& q = *new Renderer; Cook c{o, nobody, q}; for (int b = 0; b < Cook::OWN; b++) { const std::string n = c.name(b); if (n != "world" && n.compare(0, 6, "copies")) continue; Ark a; a.out = false; if (!readFile(dir + "/" + n + ".blk", a.d)) return false; c.block(a, b); if (!a.good) return false; }
    std::vector<Body> more; if (!reaches(dir, c, more)) return false; for (auto& b : more) { const auto it = std::find_if(body.begin(), body.end(), [&](const Body& x) { return x.name == b.name; }); if (it == body.end()) continue; if (b.r < 0) it->r = -1; else if (it->r < 0) { if (R.kindP[size_t(it - body.begin())] != 3) *it = b; } else *it = {b.name, std::max(it->r, b.r), std::min(it->lo, b.lo), std::max(it->hi, b.hi), std::max(it->u, b.u), std::max(it->v, b.v), std::max(it->c, b.c)}; }      // the finest version may reach a little farther
    copy.clear(); thing.clear(); split.clear(); gather();
    auto key = [](uint32_t n, vec3 p) { return (uint64_t(uint32_t(std::lround(p.x * 4))) * 73856093u ^ uint64_t(uint32_t(std::lround(p.y * 4))) * 19349663u ^ uint64_t(uint32_t(std::lround(p.z * 4))) * 83492791u) * 31 + n; }; std::unordered_set<uint64_t> own; for (size_t k = 0; k < w.protos.size(); k++) for (auto& i : w.inst[k]) own.insert(key(nameOf(w.protos[k].name), i.p));
    const uint32_t np = uint32_t(w.protos.size()); copy.resize(np + 1); firm.resize(np + 1); held.resize(np + 1); auto& O = copy[np]; for (size_t k = 0; k < o.protos.size(); k++) { const Proto& P = o.protos[k]; if (P.vehicle || !P.nlod || !q.pg[k].count[P.nlod - 1] || !P.name.compare(0, 11, "fall_leaves")) continue; const uint32_t n = nameOf(P.name); const auto it = w.protoId.find(P.name);
        for (auto& r : q.pg[k].r) { Thing t{{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, std::min(1e9f, P.dist[P.nlod - 1] * 2 + P.body * 2), np, uint32_t(O.size()), 0}; for (uint32_t j = r.first; j < r.first + r.count; j++) { const Inst& i = o.inst[k][j]; const float R1 = q.reach(k, i); if (R1 < .5f || own.count(key(n, i.p))) continue; Copy e{i.p - vec3{R1, R1, R1}, i.p + vec3{R1, R1, R1}}; if (it != w.protoId.end() && body[size_t(it->second)].r >= 0) { vec3 a, b; bodyBox(body[size_t(it->second)], q.kindP[k], i, a, b); e = {vmax(a, e.lo), vmin(b, e.hi)}; } O.push_back(e); t.n++; t.lo = vmin(t.lo, e.lo); t.hi = vmax(t.hi, e.hi); } if (t.n) thing.push_back(t); } }
    fprintf(stderr, "sight: %zu copies more in %s\n", O.size(), dir.c_str()); return true;
}
void Sighter::stand() {
    floors.assign(size_t(FW) * FH, {-1e9f, -1e9f}); parallelFor(FH, [&](int j) { for (int i = 0; i < FW; i++) { const float x = FX + (float(i) + .5f) * 2, y = FY + (float(j) + .5f) * 2; if (std::fabs(x) > 640 || y < -760 || y > 1004) continue; const float g = w.groundZ(x, y), s = w.streetZ(x, y); auto& f = floors[size_t(j) * FW + size_t(i)]; int n = 0;
        for (float a : {std::max(g, s), s < g - 3 ? s : -1e9f}) { const int k = n++; if (a < -1e8f) continue; Bvh::Hit h; float at = a; if (me.col.trace({x, y, a + 2.2f}, {0, 0, -1}, 5, h)) at = a + 2.2f - h.t; if (roomAt({x, y, at}) || me.col.occluded({x, y, at + .4f}, {0, 0, 1}, 1.1f)) continue; f[size_t(k)] = at; } } });
}
void Sighter::see(Round& o, vec3 eye) const {
    o.begin(eye); o.order.clear(); for (size_t k = 0; k < piece.size(); k++) if (piece[k].n) o.order.push_back({boxDist(eye, R.chunks[k].lo, R.chunks[k].hi), uint32_t(k)});
    for (size_t k = 0; k < thing.size(); k++) { auto& t = thing[k]; if (t.k == ~0u || !firm[t.k]) continue; const Proto& P = w.protos[t.k]; const float d = boxDist(eye, t.lo, t.hi); if (d < P.dist[P.nlod - 1] * .3f) o.order.push_back({d, uint32_t(piece.size() + k)}); } std::sort(o.order.begin(), o.order.end());      // .3: so far a telephone draws it at least
    auto put = [&](size_t n) { o.x.resize(n); o.y.resize(n); o.d.resize(n); };
    for (auto& q : o.order) {
        o.now = q.second; if (q.second < piece.size()) { const auto& h = R.chunks[q.second]; if (o.hidden(h.lo, h.hi)) continue; const Form& f = piece[q.second]; put(f.nv); const vec3* v = &sv[f.v0]; for (uint32_t k = 0; k < f.nv; k++) o.x[k] = v[k].x - eye.x, o.y[k] = v[k].y - eye.y, o.d[k] = v[k].z - eye.z; o.draw(&si[f.i0], f.n, f.v0, f.nv, h.lo - eye, h.hi - eye); continue; }
        const Thing& t = thing[q.second - piece.size()]; if (o.hidden(t.lo, t.hi)) continue; const Proto& P = w.protos[t.k]; for (uint32_t j = t.first; j < t.first + t.n; j++) { const Copy& c = copy[t.k][j]; const float d = boxDist(eye, c.lo, c.hi); if (d > P.dist[P.nlod - 1] * .3f || o.hidden(c.lo, c.hi)) continue; int l = 0; while (l < P.nlod - 1 && d > P.dist[l] * .6f) l++; const Form& f = form[t.k * 3 + size_t(l)]; if (!f.n) continue;
            const Inst& i = w.inst[t.k][j]; const float cs = std::cos(i.yaw), sn = std::sin(i.yaw); const vec3 g = i.p - eye; put(f.nv); const Corner* v = &tv[f.v0]; for (uint32_t k = 0; k < f.nv; k++) { const float a = v[k].p.x * i.scale + v[k].u * i.hw, b = v[k].p.y * i.scale; o.x[k] = g.x + a * cs - b * sn; o.y[k] = g.y + a * sn + b * cs; o.d[k] = g.z + v[k].p.z * i.scale + v[k].v * i.hh + v[k].c * i.hw; } o.draw(&ti[f.i0], f.n, f.v0, f.nv, c.lo - eye, c.hi - eye); } }
    o.surfaces();
    for (auto& t : thing) { if (boxDist(eye, t.lo, t.hi) > t.far || o.all(t.lo, t.hi) || o.hidden(t.lo, t.hi)) continue; if (t.k == ~0u) { o.unhidden(t.lo, t.hi); continue; } for (uint32_t j = t.first; j < t.first + t.n; j++) { const Copy& c = copy[t.k][j]; if (o.all(c.lo, c.hi) || boxDist(eye, c.lo, c.hi) > t.far || o.hidden(c.lo, c.hi)) continue; if (held[t.k]) if (const auto it = split.find({t.k, j}); it != split.end()) { for (auto& p : it->second) if (!o.all(p.lo, p.hi) && !o.hidden(p.lo, p.hi)) o.unhidden(p.lo, p.hi); continue; } o.unhidden(c.lo, c.hi); } }
         // whatever its box is not covered whole counts as seen: wind, seasons and coarser versions change it
}
// The squares where one can stand within the rectangle, those of the campus first; each batch of them is written down before the next, so that the work can be broken off and go on later.
int Sighter::bake(const std::string& dir, int threads, vec2 lo, vec2 hi, double minutes) {
    struct Job { int c; float lo = 1e9f, hi = -1e9f; std::vector<uint64_t> bits; std::mutex m; Job(int c) : c(c) {} Job(Job&& o) : c(o.c), lo(o.lo), hi(o.hi) {} }; std::vector<Block> B; std::vector<Body> M; const std::string file = dir + "/seen.blk"; { Ark a; a.out = false; if (readFile(file, a.d)) blockArk(a, B, M); if (!a.good) B.clear(); } std::map<int, Block> all; for (auto& b : B) all[b.y * BX + b.x] = std::move(b);
    std::vector<Body> body1 = body; std::sort(body1.begin(), body1.end(), [](const Body& a, const Body& b) { return a.name < b.name; }); const double t0 = nowSeconds(), c0 = double(std::clock()) / CLOCKS_PER_SEC; std::vector<std::pair<int, int>> todo; size_t had = 0; for (int c = 0; c < CX * CY; c++) { const float x = CX0 + float(c % CX) * C, y = CY0 + float(c / CX) * C; if (x + C <= lo.x || x >= hi.x || y + C <= lo.y || y >= hi.y) continue; bool any = false; for (float dx = 1; dx < C; dx += 2) for (float dy = 1; dy < C; dy += 2) { float z[2]; any |= standAt(x + dx, y + dy, z); } if (!any) continue; const auto it = all.find(c / CX / 4 * BX + c % CX / 4); if (it != all.end() && it->second.hi[inBlock(c)] > it->second.lo[inBlock(c)]) { had++; continue; } const bool campus = x > -200 && x < 215 && y > -340 && y < 340; todo.push_back({(campus ? 0 : 1 << 24) + c / CX / 4 * BX + c % CX / 4, c}); }
    std::sort(todo.begin(), todo.end()); fprintf(stderr, "sight: %zu squares to look from, %zu are known already\n", todo.size(), had); std::vector<std::unique_ptr<Round>> eyes; for (int k = 0; k < threads; k++) eyes.push_back(std::make_unique<Round>());
    auto shared = [&](int n, const std::function<void(int, Round&)>& fn) { std::atomic<int> next{0}; std::vector<std::thread> t; for (int k = 0; k < threads; k++) t.emplace_back([&, k] { for (int i; (i = next++) < n;) fn(i, *eyes[size_t(k)]); }); for (auto& q : t) q.join(); }; size_t looked = 0, done = 0;
    for (size_t from = 0; from < todo.size() && nowSeconds() - t0 < minutes * 60;) {
        std::vector<Job> job; while (from < todo.size() && (job.size() < 48 || todo[from].first == todo[from - 1].first)) job.emplace_back(todo[from++].second);
        std::map<std::pair<int, int>, std::vector<int>> post;      // the places at the corners, each for up to four squares
        for (size_t k = 0; k < job.size(); k++) { auto& J = job[k]; J.bits.assign(WORDS, 0); const float x = CX0 + float(J.c % CX) * C, y = CY0 + float(J.c / CX) * C; for (float dx = -7; dx < C + 8; dx += 2) for (float dy = -7; dy < C + 8; dy += 2) { float z[2]; if (!standAt(x + dx, y + dy, z)) continue; const bool own = dx > 0 && dx < C && dy > 0 && dy < C; for (float q : z) if (q > -1e8f) { if (own) J.lo = std::min(J.lo, q); J.hi = std::max(J.hi, q); } }
            J.lo -= 1; J.hi += 8.2f; Round& r = *eyes[0]; r.begin({0, 0, 0}); r.mark({x - 8, y - 8, J.lo - 2}, {x + C + 8, y + C + 8, J.hi + 4}); for (uint32_t p : r.hit) ::mark(J.bits.data(), p); for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) post[{J.c % CX * 2 + i, J.c / CX * 2 + j}].push_back(int(k)); }
        struct At { vec3 p; const std::vector<int>* of; }; std::vector<At> at; for (auto& q : post) { const float x = CX0 + float(q.first.first) * 8, y = CY0 + float(q.first.second) * 8; float top = -1e9f; for (int k : q.second) top = std::max(top, job[size_t(k)].hi); float f[2] = {-1e9f, -1e9f}; for (float dx : {-1.f, 1.f}) for (float dy : {-1.f, 1.f}) { float z[2]; if (standAt(x + dx, y + dy, z)) for (int k = 0; k < 2; k++) f[k] = std::max(f[k], z[k]); }
            if (f[0] < -1e8f && f[1] < -1e8f) { float z[2]; for (int d = 0; d < 48; d++) { const float a = float(d) * .7854f, r = 2 + float(d / 8) * 1.f; if (standAt(x + r * std::cos(a), y + r * std::sin(a), z)) { at.push_back({{x + r * std::cos(a), y + r * std::sin(a), std::max(z[0], z[1]) + 1.6f}, &q.second}); break; } } continue; }      // in a wall or a bed: beside it
            for (int k = 0; k < 2; k++) if (f[k] > -1e8f) for (float h = 1.6f; f[k] + h < top + .1f; h += h < 2 ? 2.6f : 4.f) at.push_back({{x, y, f[k] + h}, &q.second}); }
        shared(int(at.size()), [&](int i, Round& r) { if (!free(at[size_t(i)].p)) return; see(r, at[size_t(i)].p); for (int k : *at[size_t(i)].of) { auto& J = job[size_t(k)]; if (r.e.z > J.hi + .2f) continue; std::lock_guard<std::mutex> g(J.m); for (uint32_t p : r.hit) ::mark(J.bits.data(), p); } }); looked += at.size(); std::atomic<size_t> more{0}, holes{0};
        shared(int(job.size()), [&](int i, Round& r) { auto& J = job[size_t(i)]; const float x = CX0 + float(J.c % CX) * C, y = CY0 + float(J.c / CX) * C; Rng g(uint64_t(J.c) * 2654435761u + 5); for (int quiet = 0, n = 0, t = 0; quiet < 4 && n < 40 && t < 400; t++) {      // chance eyes until four in a row find nothing worth speaking of: two of three as high as a head, the third as a camera behind it
                const float ex = x + g.f() * C, ey = y + g.f() * C; float z[2]; if (!standAt(ex, ey, z)) continue; const float f = z[1] > -1e8f && (z[0] < -1e8f || g.f() < .5f) ? z[1] : z[0]; const vec3 e{ex, ey, f + (n % 3 < 2 ? g.range(1.1f, 2.f) : g.range(2.f, 8.2f))}; if (!free(e)) continue; n++; see(r, e); const size_t px = r.fresh(J.bits.data()); for (uint32_t p : r.hit) ::mark(J.bits.data(), p); more++; if (px > 24) quiet = 0, holes++; else quiet++; } });
        for (auto& J : job) { auto& b = all[J.c / CX / 4 * BX + J.c % CX / 4]; b.x = J.c % CX / 4; b.y = J.c / CX / 4; const int q = inBlock(J.c); b.lo[q] = J.lo; b.hi[q] = J.hi; std::map<uint32_t, uint16_t> m; for (size_t k = 0; k < b.at.size(); k++) m[b.at[k]] = b.who[k]; for (uint32_t p = 0; p < uint32_t(NX * NY * NZ); p++) { const uint32_t i = p % NX; if (J.bits[p / NX * WX + (i >> 6)] >> (i & 63) & 1) m[p] |= uint16_t(1 << q); } b.at.clear(); b.who.clear(); for (auto& e : m) b.at.push_back(e.first), b.who.push_back(e.second); }
        looked += more; done += job.size(); std::vector<Block> O; for (auto& q : all) O.push_back(q.second); Ark a; blockArk(a, O, body1); FILE* f = fopen((file + ".new").c_str(), "wb"); if (!f || fwrite(a.d.data(), 1, a.d.size(), f) != a.d.size() || fclose(f) || rename((file + ".new").c_str(), file.c_str())) { fprintf(stderr, "%s could not be written\n", file.c_str()); return 1; }
        size_t n = 0; for (auto& J : job) for (uint64_t q : J.bits) n += size_t(__builtin_popcountll(q)); fprintf(stderr, "sight: %zu of %zu squares, %zu eyes, %.2f s of a processor for one, %zu of %zu chance eyes found something, %zu places a square, %.2f MB, %.1f minutes\n", done, todo.size(), looked, (double(std::clock()) / CLOCKS_PER_SEC - c0) / double(looked), holes.load(), more.load(), n / job.size(), double(a.d.size()) * 1e-6, (nowSeconds() - t0) / 60); }
    return 0;
}
// Looks from n chance places of the known squares and compares what each pixel shows with what the file says of it
int Sighter::test(const std::string& dir, int n) {
    if (!Sight::load(R, dir + "/seen.blk")) return 1; std::vector<int> S1; for (int c = 0; c < CX * CY; c++) if (::known(c)) S1.push_back(c); if (S1.empty()) return 1; Round r; r.id.assign(r.z.size(), ~0u); Rng g(77); size_t all = 0, miss = 0, worst = 0, bad = 0; double t[2] = {}, looks = 0; std::map<std::pair<uint32_t, uint32_t>, std::pair<size_t, int>> lost;
    for (int k = 0, tries = 0; k < n && tries < n * 50; tries++) { const int c = S1[size_t(g.f() * float(S1.size())) % S1.size()]; const float x = CX0 + (float(c % CX) + g.f()) * C, y = CY0 + (float(c / CX) + g.f()) * C; float z[2]; if (!standAt(x, y, z)) continue; const vec3 e{x, y, std::max(z[0], z[1]) + (k % 3 < 2 ? 1.65f : g.range(2.f, 7.f))}; if (!free(e)) continue; const double t1 = cpuSeconds(); Sight::look(e); looks += cpuSeconds() - t1; if (!Sight::known()) continue; k++; see(r, e); size_t m = 0, px = 0;
        for (uint32_t i : r.id) if (i != ~0u) { px++; const bool on = i < piece.size() ? Sight::still(i) : Sight::group(thing[i - piece.size()].k, uint32_t(std::upper_bound(R.pg[thing[i - piece.size()].k].r.begin(), R.pg[thing[i - piece.size()].k].r.end(), thing[i - piece.size()].first, [](uint32_t a, const Renderer::Range& b) { return a < b.first; }) - R.pg[thing[i - piece.size()].k].r.begin()) - 1); if (!on) { m++; auto& q = lost[{uint32_t(c), i}]; q.first++; q.second = k; } }
        all += px; miss += m; worst = std::max(worst, m); bad += m > 0; if (m > 20) printf("  eye %.1f %.1f %.1f: %zu pixels of %zu\n", e.x, e.y, e.z, m, px);
        for (size_t q = 0; q < piece.size(); q++) t[0] += piece[q].n / 3, t[1] += Sight::still(uint32_t(q)) ? piece[q].n / 3 : 0; }
    printf("%d eyes: %.6f %% of the pixels belong to something that is left out, worst %.6f %%, %zu eyes with any; still world left in %.1f %%; %.2f ms to enter a square\n", n, 100. * double(miss) / double(all), 600. * double(worst) / double(r.id.size()), bad, 100 * t[1] / t[0], looks / n * 1000);
    std::vector<std::pair<size_t, std::pair<uint32_t, uint32_t>>> v; for (auto& q : lost) v.push_back({q.second.first, q.first}); std::sort(v.rbegin(), v.rend()); for (size_t k = 0; k < v.size() && k < 30; k++) { const uint32_t i = v[k].second.second; vec3 lo, hi; std::string s = "still"; if (i < piece.size()) lo = R.chunks[i].lo, hi = R.chunks[i].hi; else { auto& q = thing[i - piece.size()]; lo = q.lo; hi = q.hi; s = w.protos[q.k].name; } printf("  %6zu px from square %.0f %.0f: %s  %.1f..%.1f  %.1f..%.1f  %.1f..%.1f\n", v[k].first, CX0 + float(v[k].second.first % CX) * C, CY0 + float(v[k].second.first / CX) * C, s.c_str(), lo.x, hi.x, lo.y, hi.y, lo.z, hi.z); }
    return 0;
}
// Goes a way over the campus as a player does and draws every eye point three times: with nothing left out but what lies outside of the picture, as it was with the horizon alone, and as it is. Every group of pixels that differs is
// told, with its place and what is missing there. MISSING=OUT with --shots (main.cpp); WAY=N: so many eye points.
int seeWalk(Renderer& r, Player& me, const std::string& out) {
    World& w = *r.world; static const float AT[][2] = {{-.5f, -97}, {-6, -80}, {-.5f, -46}, {-.5f, -20}, {30, 10}, {47, -8}, {33, 27}, {30, 60}, {6, 34}, {-38, 30}, {-60, -30}, {-30, -80}, {-100, -104.7f}, {-146, -98}, {-158, -140}, {-148, -20}, {-146, 60}, {-126, -104.7f}, {-60, -104.7f}, {-14, -128}, {-1, -190}, {50, -150}, {60, -104.7f}, {120, -104.7f}, {129.4f, -60}, {104, -68.7f}, {110, -14.7f}, {128, -20}, {60, -60}, {-.5f, -97}};
    const std::string file = out + "/ground.txt"; if (readText(file).empty()) reachMap(me, -.5f, -98, {-170, -300}, {200, 300}, file.c_str());      // some minutes: kept for the next time
    struct Spot { float x, y, z; }; std::vector<Spot> P; std::unordered_map<int64_t, std::vector<int>> near; { std::istringstream f(readText(file)); for (Spot q; f >> q.x >> q.y >> q.z;) { near[int64_t(std::lround(q.x / .6f)) * 100000 + std::lround(q.y / .6f)].push_back(int(P.size())); P.push_back(q); } }
    auto nearest = [&](float x, float y) { int b = -1; float d = 1e9f; for (size_t k = 0; k < P.size(); k++) if (const float e = std::hypot(P[k].x - x, P[k].y - y); e < d) d = e, b = int(k); return b; }; std::vector<Spot> way;      // from each to the next by the shortest way there is
    for (size_t k = 0; k + 1 < sizeof AT / sizeof *AT; k++) { const int a = nearest(AT[k][0], AT[k][1]), b = nearest(AT[k + 1][0], AT[k + 1][1]); if (a < 0 || b < 0) return 1; std::vector<int> from(P.size(), -1), q{b}; from[size_t(b)] = b; for (size_t h = 0; h < q.size() && from[size_t(a)] < 0; h++) { const Spot& c = P[size_t(q[h])]; for (int d = 0; d < 8; d++) { static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1}; const auto it = near.find(int64_t(std::lround(c.x / .6f) + DX[d]) * 100000 + std::lround(c.y / .6f) + DY[d]); if (it == near.end()) continue; for (int n : it->second) if (from[size_t(n)] < 0 && std::fabs(P[size_t(n)].z - c.z) < .6f) from[size_t(n)] = q[h], q.push_back(n); } } if (from[size_t(a)] < 0) { printf("no way from %.0f %.0f to %.0f %.0f\n", AT[k][0], AT[k][1], AT[k + 1][0], AT[k + 1][1]); continue; } for (int c = a; c != b; c = from[size_t(c)]) way.push_back(P[size_t(c)]); }
    const int n = getenv("WAY") ? atoi(getenv("WAY")) : 240; if (way.size() < 2) return 1; printf("%zu steps of 60 cm, %d eyes\n", way.size(), n); r.setPreset(0); gPlain = true; r.occOn = true; r.accum = 0; r.still = true; const int early = r.early; r.early = 0; long tris[3] = {}, draws[3] = {}; size_t bad[3] = {}, any[3] = {}, all = 0, worst[3] = {}, told = 0; Rng g(9);
    for (int k = 0; k < n; k++) {
        const size_t i = size_t(k) * (way.size() - 2) / size_t(n); const Spot a = way[i], b = way[std::min(way.size() - 1, i + 6)]; const float ahead = std::atan2(b.y - a.y, b.x - a.x), yaw = ahead + (k % 4 == 0 ? 0.f : k % 4 == 1 ? 1.4f : k % 4 == 2 ? -1.4f : 3.f) + g.range(-.4f, .4f); const int how = k % 3;      // in the head, close behind, far behind and above
        me.set.third = how > 0; me.set.far = how == 1 ? 3.2f : 7.f; me.teleport(a.x, a.y, yaw * 180 / PI, a.z); Camera c; c.yaw = yaw; c.pitch = how == 2 ? -.45f : how == 1 ? -.05f : g.range(-.1f, .25f); c.fov = how ? 62 : 72; for (int q = 0; q < 40; q++) { Intent in; in.yaw = yaw; in.pitch = c.pitch; me.update(in, 1 / 30.f); me.look(c, 1 / 30.f); }
        std::vector<uint8_t> col[3]; std::vector<uint32_t> nrm[3]; std::vector<float> z[3]; const int no = r.frameNo, sk = gMeter.skip; gMeter.skip |= SKIP_SHADOWS | SKIP_AO | SKIP_SSR | SKIP_LIGHT | SKIP_MIRROR | SKIP_GLASS | SKIP_TAA | SKIP_POST;
        for (int m = 0; m < 3; m++) { setSwitch("seen", m == 2); r.occOn = m > 0; r.frameNo = no; r.haveLast = false; gMeter.tris = gMeter.draws = 0; r.frame(c, 0, 0); tris[m] += gMeter.tris; draws[m] += gMeter.draws; const size_t s = size_t(r.rw) * size_t(r.rh); col[m].resize(s * 4); nrm[m].resize(s); z[m].resize(s); glBindFramebuffer(GL_FRAMEBUFFER, r.fG); glReadBuffer(GL_COLOR_ATTACHMENT0); glReadPixels(0, 0, r.rw, r.rh, GL_RGBA, GL_UNSIGNED_BYTE, col[m].data()); glReadBuffer(GL_COLOR_ATTACHMENT0 + 1); glReadPixels(0, 0, r.rw, r.rh, GL_RGBA, GL_UNSIGNED_INT_2_10_10_10_REV, nrm[m].data()); glReadBuffer(GL_COLOR_ATTACHMENT0); glReadPixels(0, 0, r.rw, r.rh, GL_DEPTH_COMPONENT, GL_FLOAT, z[m].data()); glBindFramebuffer(GL_FRAMEBUFFER, 0); if (m == 2 && !Sight::known()) told++; }
        gMeter.skip = sk; r.frameNo = no + 1; all += col[0].size() / 4; const int W = r.rw, H = r.rh; const mat4 inv = inverse(r.F.vp);
        for (int m = 1; m < 3; m++) {      // the groups of pixels that differ from the picture with everything in it
            std::vector<uint8_t> d(size_t(W) * size_t(H), 0); size_t s = 0; for (size_t q = 0; q < d.size(); q++) d[q] = memcmp(&col[0][q * 4], &col[m][q * 4], 4) || nrm[0][q] != nrm[m][q] || z[0][q] != z[m][q], s += d[q]; bad[m] += s; any[m] += s > 0; worst[m] = std::max(worst[m], s); if (!s) continue;
            for (size_t q = 0; q < d.size(); q++) if (d[q]) { std::vector<size_t> t{q}; d[q] = 0; size_t mid = q, deep = 0; int far1 = 0; const float P22 = r.F.proj.at(2, 2), P23 = r.F.proj.at(2, 3); for (size_t h = 0; h < t.size(); h++) { const int x = int(t[h] % size_t(W)), y = int(t[h] / size_t(W)); if (z[0][t[h]] < z[0][mid]) mid = t[h]; deep += std::fabs(z[0][t[h]] - z[m][t[h]]) > 1e-6f; for (int f = 0; f < 3; f++) far1 = std::max(far1, std::abs(int(col[0][t[h] * 4 + size_t(f)]) - int(col[m][t[h] * 4 + size_t(f)]))); for (int f = 0; f < 9; f++) { const int u = x + f % 3 - 1, v = y + f / 3 - 1; if (u < 0 || v < 0 || u >= W || v >= H) continue; const size_t e = size_t(v) * size_t(W) + size_t(u); if (d[e]) d[e] = 0, t.push_back(e); } }
                const vec4 h = inv * vec4{(float(mid % size_t(W)) + .5f) / float(W) * 2 - 1, (float(mid / size_t(W)) + .5f) / float(H) * 2 - 1, z[0][mid] * 2 - 1, 1}; const vec3 p{h.x / h.w, h.y / h.w, h.z / h.w}; std::string what; if (m == 2) { r.occOn = true; for (size_t c1 = 0; c1 < r.chunks.size(); c1++) if (!Sight::still(uint32_t(c1)) && boxDist(p, r.chunks[c1].lo, r.chunks[c1].hi) < .05f) { what += " still"; break; } for (size_t c1 = 0; c1 < r.pg.size() && what.size() < 80; c1++) for (size_t c2 = 0; c2 < r.pg[c1].r.size(); c2++) if (!Sight::group(uint32_t(c1), uint32_t(c2)) && boxDist(p, r.pg[c1].r[c2].lo, r.pg[c1].r[c2].hi) < .05f) { what += " " + w.protos[c1].name; break; } }
                printf("  %s eye %d (%s) %.1f %.1f %.1f yaw %.0f: %zu pixels at %zu,%zu, %.0f m off, %.1f %.1f %.1f; %zu show something behind it, %.0f m off, colours differ by %d%s\n", m == 1 ? "horizon" : "now", k, how == 0 ? "first" : how == 1 ? "third" : "third, far", c.p.x, c.p.y, c.p.z, c.yaw * 180 / PI, t.size(), mid % size_t(W), mid / size_t(W), length(p - c.p), p.x, p.y, p.z, deep, P23 / (z[m][mid] * 2 - 1 + P22), far1, what.c_str()); } }
        if (k % 20 == 19) printf("%d eyes: horizon alone %zu pixels in %zu pictures, now %zu in %zu; %.2f, %.2f, %.2f M triangles, %.0f, %.0f, %.0f draws a picture\n", k + 1, bad[1], any[1], bad[2], any[2], tris[0] * 1e-6 / (k + 1), tris[1] * 1e-6 / (k + 1), tris[2] * 1e-6 / (k + 1), double(draws[0]) / (k + 1), double(draws[1]) / (k + 1), double(draws[2]) / (k + 1)); }
    r.early = early; r.accum = -1; r.still = false; setSwitch("seen", 1); r.occOn = true; gPlain = false;
    printf("%d eyes, %zu of them where nothing is known; %d x %d. Horizon alone: %.6f %% of the pixels differ, worst picture %zu, %zu pictures. Now: %.6f %%, worst %zu, %zu pictures\n", n, told, r.rw, r.rh, 100. * double(bad[1]) / double(all), worst[1], any[1], 100. * double(bad[2]) / double(all), worst[2], any[2]); return 0;
}
int seeBake(int argc, char** argv) {
    const std::string dir = argv[2]; World& w = *new World; Player& me = *new Player; Renderer& r = *new Renderer; Sighter s{w, me, r}; if (!s.read(dir)) return 1; if (argc > 4 && !strcmp(argv[3], "test")) return s.test(dir, atoi(argv[4]));
    if (const char* f = getenv("ALSO")) if (!s.also(f)) { fprintf(stderr, "nothing to be read in %s\n", f); return 1; }
    vec2 lo{-330, -420}, hi{330, 420}; if (argc > 4) sscanf(argv[4], "%f,%f,%f,%f", &lo.x, &lo.y, &hi.x, &hi.y); return s.bake(dir, argc > 3 ? std::max(1, atoi(argv[3])) : 2, lo, hi, argc > 5 ? atof(argv[5]) : 1e9);
}
#endif
