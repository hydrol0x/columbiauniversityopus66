// What stands when all the building is done, written down once by the native program (--cook DIR TIER) and read by the browser (or --cooked DIR) instead of building: see cook.h.
// It comes in blocks of a few megabytes, each read, unpacked, handed to the graphics card and let go of before the next: so little is held at a time. tools/web_bundle.py packs them for the way.
#include "cook.h"
#include "bvh.h"
#include "player.h"
#include "render.h"
#include "birds.h"
#include "dogs.h"
#include "aloft.h"
#include "matclass.h"
#include "cooked.h"
#include "seasons.h"
#include "sight.h"
#include "distant.h"
#include "plants.h"
#include "flora.h"
#include "meshoptimizer/meshoptimizer.h"
#include <algorithm>
#include <array>
#include <atomic>
#include <cstring>
#include <memory>
// ---- packing ---------------------------------------------------------------------------------------------------------------------------------------
void Ark::raw(void* p, size_t n) {
    if (!n) return; if (out) { d.insert(d.end(), (uint8_t*)p, (uint8_t*)p + n); return; } if (at + n > d.size()) { good = false; memset(p, 0, n); return; } memcpy(p, &d[at], n); at += n;
}
// Rows of equal things pack well when each byte of a thing is compared with the same byte of the one before: what meshoptimizer does for vertices serves for all of them. Bytes and pairs of bytes go four at a time.
void Ark::row(void* p, size_t n, size_t size) {
    size_t s = size, c = n, rest = 0; if (size < 4) { s = 4; c = n * size / 4; rest = n * size - c * 4; } if (s % 4 || s > 256 || c < 16) { raw(p, n * size); return; }
    uint32_t len = 0; if (out) { std::vector<uint8_t> e(meshopt_encodeVertexBufferBound(c, s)); len = uint32_t(meshopt_encodeVertexBufferLevel(e.data(), e.size(), p, c, s, 3, 1)); raw(&len, 4); raw(e.data(), len); }
    else { raw(&len, 4); if (at + len > d.size() || meshopt_decodeVertexBuffer(p, c, s, &d[at], len)) { good = false; memset(p, 0, n * size); return; } at += len; }
    if (rest) raw((uint8_t*)p + c * 4, rest);
}
// Corners as whole numbers: places and picture places in steps so small that nobody sees them, slopes in 8 or 10 bits a side. That packs to a third of what floats need. steps: how many to the metre, 0: as they are
struct Whole { int32_t p[3]; uint32_t n; int32_t uv[2]; uint8_t c[4], e[4]; }; static_assert(sizeof(Whole) == 32, "a packed corner");
void Ark::corners(Vtx* v, size_t n, float steps, float uvSteps, bool fine) {
    uint8_t how = 0; if (out && steps > 0) { how = fine ? 1 : 2; for (size_t k = 0; k < n; k++) if (std::max({std::fabs(v[k].p.x), std::fabs(v[k].p.y), std::fabs(v[k].p.z)}) * steps > 1e9f || std::max(std::fabs(v[k].u), std::fabs(v[k].v)) * uvSteps > 1e9f) how = 0; } raw(&how, 1); raw(&steps, 4); raw(&uvSteps, 4); if (!how) { row(v, n, sizeof(Vtx)); return; }
    std::vector<Whole> w(std::min<size_t>(n, 16384)); for (size_t from = 0; from < n; from += w.size()) { const size_t m = std::min(w.size(), n - from); Vtx* q = v + from;
        if (out) for (size_t k = 0; k < m; k++) { Whole& o = w[k]; const Vtx& s = q[k]; for (int j = 0; j < 3; j++) o.p[j] = int32_t(std::lround((&s.p.x)[j] * steps)); o.uv[0] = int32_t(std::lround(s.u * uvSteps)); o.uv[1] = int32_t(std::lround(s.v * uvSteps)); memcpy(o.c, s.c, 4); memcpy(o.e, s.ex, 4); o.n = s.n; if (how == 2) { const vec3 a = unpackN(s.n); auto b = [&](float f) { return uint32_t(uint8_t(int8_t(std::lround(f * 127)))); }; o.n = b(a.x) | b(a.y) << 8 | b(a.z) << 16 | (s.n >> 30) << 24; } }
        row(w.data(), m, sizeof(Whole)); if (out) continue; const float kp = 1 / steps, ku = 1 / uvSteps;
        for (size_t k = 0; k < m; k++) { const Whole& o = w[k]; Vtx& s = q[k]; s.p = {float(o.p[0]) * kp, float(o.p[1]) * kp, float(o.p[2]) * kp}; s.u = float(o.uv[0]) * ku; s.v = float(o.uv[1]) * ku; memcpy(s.c, o.c, 4); memcpy(s.ex, o.e, 4); s.n = o.n; if (how == 2) { auto b = [&](int j) { return float(int8_t(o.n >> (8 * j))); }; vec3 a{b(0), b(1), b(2)}; const float l = length(a); a = l > 0 ? a * (1 / l) : vec3{0, 0, 1}; s.n = (packN(a) & 0x3fffffffu) | (o.n >> 24) << 30; } } }
}
// Copies: all their floats in steps, too
void Ark::copies(std::vector<Inst>& v) {
    uint32_t n = uint32_t(v.size()); raw(&n, 4); if (!out) v.assign(n, {}); static const float K[8] = {2048, 2048, 2048, 4096, 4096, 4096, 2048, 8192}; std::vector<int32_t> w(size_t(std::min(n, 16384u)) * 10); for (uint32_t from = 0; from < n; from += 16384) { const uint32_t m = std::min(16384u, n - from);
        if (out) for (uint32_t k = 0; k < m; k++) { const Inst& s = v[from + k]; int32_t* o = &w[size_t(k) * 10]; for (int j = 0; j < 7; j++) o[j] = int32_t(std::lround(clampf((&s.p.x)[j], -2e5f, 2e5f) * K[j])); memcpy(o + 7, &s.seed, 4); memcpy(o + 8, s.c, 8); }      // the seed to the last bit: from it the shader draws which thin branches of a tree are to be seen
        row(w.data(), m, 40); if (!out) for (uint32_t k = 0; k < m; k++) { Inst& s = v[from + k]; const int32_t* o = &w[size_t(k) * 10]; for (int j = 0; j < 7; j++) (&s.p.x)[j] = float(o[j]) / K[j]; if (rounded8) s.seed = float(o[7]) / K[7]; else memcpy(&s.seed, o + 7, 4); memcpy(s.c, o + 8, 8); } }
}
void Ark::triangles(std::vector<uint32_t>& v) { uint32_t n = uint32_t(v.size()); raw(&n, 4); if (!out) v.assign(n, 0); if (n) index(v.data(), n); }
void Ark::index(uint32_t* p, size_t n) {
    uint32_t len = 0; if (out) { std::vector<uint8_t> e(meshopt_encodeIndexBufferBound(n, size_t(1) << 31)); len = uint32_t(meshopt_encodeIndexBuffer(e.data(), e.size(), p, n)); raw(&len, 4); raw(e.data(), len); return; }
    raw(&len, 4); if (at + len > d.size() || meshopt_decodeIndexBuffer(p, n, 4, &d[at], len)) { good = false; memset(p, 0, n * 4); return; } at += len;
}
void Ark::buffer(GLenum target, GLuint& id, size_t size, const void* data, size_t many) {
    uint64_t n = 0; const size_t PART = 65535; std::vector<uint8_t> t; const auto pack = [&](void* p, size_t c) { if (target == GL_ELEMENT_ARRAY_BUFFER && size == 4 && n % 3 == 0) index((uint32_t*)p, c); else row(p, c, size); };      // whole triangles
#ifndef __EMSCRIPTEN__
    if (out) { if (data) n = many; else if (id) { glBindBuffer(target, id); GLint64 b = 0; glGetBufferParameteri64v(target, GL_BUFFER_SIZE, &b); n = uint64_t(b) / size; } raw(&n, 8); t.resize(PART * size); for (size_t k = 0; k < n; k += PART) { const size_t c = std::min(PART, size_t(n) - k); if (data) memcpy(t.data(), (const uint8_t*)data + k * size, c * size); else glGetBufferSubData(target, GLintptr(k * size), GLsizeiptr(c * size), t.data()); pack(t.data(), c); } return; }
#endif
    (void)data; (void)many; raw(&n, 8); if (!good) return; glGenBuffers(1, &id); glBindBuffer(target, id); glBufferData(target, GLsizeiptr(n * size), nullptr, GL_STATIC_DRAW); t.resize(std::min(size_t(n), PART) * size); for (size_t k = 0; k < n && good; k += PART) { const size_t c = std::min(PART, size_t(n) - k); pack(t.data(), c); glBufferSubData(target, GLintptr(k * size), GLsizeiptr(c * size), t.data()); }
}
#ifndef __EMSCRIPTEN__
size_t bytesOf(GLuint b) { if (!b) return 0; GLint64 n = 0; glBindBuffer(GL_COPY_READ_BUFFER, b); glGetBufferParameteri64v(GL_COPY_READ_BUFFER, GL_BUFFER_SIZE, &n); return size_t(n); }
void bytesFrom(GLuint b, void* to, size_t n) { glBindBuffer(GL_COPY_READ_BUFFER, b); if (n) glGetBufferSubData(GL_COPY_READ_BUFFER, 0, GLsizeiptr(n), to); }
#endif
static const struct { GLenum in, f, t; int b; } kForms[] = {{GL_R8, GL_RED, GL_UNSIGNED_BYTE, 1}, {GL_RG8, GL_RG, GL_UNSIGNED_BYTE, 2}, {GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, 4}, {GL_R16F, GL_RED, GL_HALF_FLOAT, 2}, {GL_RG16F, GL_RG, GL_HALF_FLOAT, 4}, {GL_RGBA16F, GL_RGBA, GL_HALF_FLOAT, 8}, {GL_RGBA32F, GL_RGBA, GL_FLOAT, 16},
    {GL_R32UI, GL_RED_INTEGER, GL_UNSIGNED_INT, 4}, {GL_RG32UI, GL_RG_INTEGER, GL_UNSIGNED_INT, 8}, {GL_RGBA32UI, GL_RGBA_INTEGER, GL_UNSIGNED_INT, 16}, {GL_RGBA16UI, GL_RGBA_INTEGER, GL_UNSIGNED_SHORT, 8}};
void Ark::texture(GLenum target, GLuint& id) {
    static const GLenum PAR[] = {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER, GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}; int32_t h[9] = {};      // internal format, width, height, layers (0: no texture), the four of PAR, levels made by the card itself
    const bool flat = target == GL_TEXTURE_2D; glPixelStorei(GL_PACK_ALIGNMENT, 1); glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
#ifndef __EMSCRIPTEN__
    if (out) { if (id) { glBindTexture(target, id); glGetTexLevelParameteriv(target, 0, GL_TEXTURE_INTERNAL_FORMAT, &h[0]); glGetTexLevelParameteriv(target, 0, GL_TEXTURE_WIDTH, &h[1]); glGetTexLevelParameteriv(target, 0, GL_TEXTURE_HEIGHT, &h[2]); glGetTexLevelParameteriv(target, 0, GL_TEXTURE_DEPTH, &h[3]); for (int k = 0; k < 4; k++) glGetTexParameteriv(target, PAR[k], &h[4 + k]); GLint w1 = 0; glGetTexLevelParameteriv(target, 1, GL_TEXTURE_WIDTH, &w1); h[8] = w1 > 0 && h[4] != GL_LINEAR && h[4] != GL_NEAREST; } }
#endif
    raw(h, sizeof h); if (!h[3]) return; int form = -1; for (int k = 0; k < int(sizeof kForms / sizeof *kForms); k++) if (int(kForms[k].in) == h[0]) form = k; if (form < 0) { fprintf(stderr, "cook: no way to write a texture of format %x\n", h[0]); good = false; return; } const auto& F = kForms[form];
    const size_t line = size_t(h[1]) * size_t(F.b), all = line * size_t(h[2]) * size_t(h[3]); std::vector<uint8_t> t;
#ifndef __EMSCRIPTEN__
    if (out) { t.resize(all); glGetTexImage(target, 0, F.f, F.t, t.data()); }
#endif
    if (!out) { glGenTextures(1, &id); glBindTexture(target, id); if (flat) glTexImage2D(target, 0, GLint(F.in), h[1], h[2], 0, F.f, F.t, nullptr); else glTexImage3D(target, 0, GLint(F.in), h[1], h[2], h[3], 0, F.f, F.t, nullptr); }
    const size_t rows = std::max<size_t>(1, std::min<size_t>(size_t(h[2]), (size_t(1) << 20) / line)); std::vector<uint8_t> b(rows * line);      // a megabyte at a time
    for (int l = 0; l < h[3]; l++) for (size_t y = 0; y < size_t(h[2]) && good; y += rows) {
        const size_t c = std::min(rows, size_t(h[2]) - y), n = c * line; uint8_t* q = out ? &t[(size_t(l) * size_t(h[2]) + y) * line] : b.data();
        if (F.b >= 4 || !out) { if (F.b >= 4) row(q, n / size_t(F.b), size_t(F.b)); else { row(q, n, 1); for (size_t i = line; i < n; i++) q[i] = uint8_t(q[i] + q[i - line]); } }      // maps of one or two bytes: what differs from the line above
        else { std::vector<uint8_t> e(q, q + n); for (size_t i = n; i-- > line;) e[i] = uint8_t(e[i] - e[i - line]); row(e.data(), n, 1); }
        if (!out) { if (flat) glTexSubImage2D(target, 0, 0, GLint(y), h[1], GLsizei(c), F.f, F.t, q); else glTexSubImage3D(target, 0, 0, GLint(y), l, h[1], GLsizei(c), 1, F.f, F.t, q); } }
    if (!out) { for (int k = 0; k < 4; k++) glTexParameteri(target, PAR[k], h[4 + k]); if (h[8]) glGenerateMipmap(target); } glPixelStorei(GL_UNPACK_ALIGNMENT, 4); glPixelStorei(GL_PACK_ALIGNMENT, 4);
}
// The lines where materials meet (borders.cpp): two texels each, the first five numbers of them floats, to a millimetre
static void edgesArk(Ark& a, GLuint& id) {
    int32_t w = 0, h = 0; std::vector<uint32_t> v;
#ifndef __EMSCRIPTEN__
    if (a.out) { glBindTexture(GL_TEXTURE_2D, id); glGetTexLevelParameteriv(GL_TEXTURE_2D, 0, GL_TEXTURE_WIDTH, &w); glGetTexLevelParameteriv(GL_TEXTURE_2D, 0, GL_TEXTURE_HEIGHT, &h); v.resize(size_t(w) * size_t(h) * 4); glGetTexImage(GL_TEXTURE_2D, 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, v.data()); }
#endif
    a(w, h); const size_t n = size_t(w) * size_t(h) / 2; if (a.out) for (size_t k = 0; k < n; k++) for (size_t j = 0; j < 5; j++) { float f; memcpy(&f, &v[k * 8 + j], 4); const int32_t q = int32_t(std::lround(f * 1024)); memcpy(&v[k * 8 + j], &q, 4); }
    const size_t ROWS = 32; if (!a.out) { glGenTextures(1, &id); glBindTexture(GL_TEXTURE_2D, id); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32UI, w, h, 0, GL_RGBA_INTEGER, GL_UNSIGNED_INT, nullptr); v.resize(size_t(w) * ROWS * 4); }
    for (size_t y = 0; y < size_t(h) && a.good; y += ROWS) { const size_t c = std::min(ROWS, size_t(h) - y); uint32_t* q = a.out ? &v[y * size_t(w) * 4] : v.data(); a.row(q, c * size_t(w) / 2, 32); if (a.out) continue; for (size_t k = 0; k < c * size_t(w) / 2; k++) for (size_t j = 0; j < 5; j++) { int32_t i; memcpy(&i, &q[k * 8 + j], 4); const float f = float(i) / 1024; memcpy(&q[k * 8 + j], &f, 4); } glTexSubImage2D(GL_TEXTURE_2D, 0, 0, GLint(y), w, GLsizei(c), GL_RGBA_INTEGER, GL_UNSIGNED_INT, q); }
    if (!a.out) for (auto p : {std::pair<GLenum, GLint>{GL_TEXTURE_MIN_FILTER, GL_NEAREST}, {GL_TEXTURE_MAG_FILTER, GL_NEAREST}, {GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE}, {GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE}}) glTexParameteri(GL_TEXTURE_2D, p.first, p.second);
}
// ---- what is written ---------------------------------------------------------------------------------------------------------------------------------
static void protoArk(Ark& a, Proto& p) { a(p.name, p.dist, p.radius, p.body, p.tree, p.foliage, p.shadow, p.collide, p.day, p.eve, p.fair, p.veil, p.leafy, p.nlod, p.vehicle, p.farAs, p.shadeAs, p.shadowLod, p.wideLod); }
// the laid ground as corners, to a millimetre, and triangles; its squares are found again on the device
void indexGround(World& w);
static void groundArk(Ark& a, World& w) {
    std::vector<std::array<int32_t, 3>> p; std::vector<uint32_t> i; if (a.out) { struct Key { size_t operator()(const std::array<int32_t, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> at; for (auto& t : w.gAll) for (vec3 q : {t.a, t.b, t.c}) { auto r = at.emplace(std::array<int32_t, 3>{int32_t(std::lround(q.x * 1024)), int32_t(std::lround(q.y * 1024)), int32_t(std::lround(q.z * 1024))}, uint32_t(p.size())); if (r.second) p.push_back(r.first->first); i.push_back(r.first->second); } }
    uint32_t n = uint32_t(p.size()); a(n); if (!a.out) p.resize(n); a.row(p.data(), n, 12); a.triangles(i); if (a.out || !a.good) return; w.gAll.clear(); w.gAll.reserve(i.size() / 3); auto v = [&](uint32_t k) { return vec3{float(p[k][0]) / 1024, float(p[k][1]) / 1024, float(p[k][2]) / 1024}; }; for (size_t k = 0; k + 2 < i.size(); k += 3) w.gAll.push_back({v(i[k]), v(i[k + 1]), v(i[k + 2])}); indexGround(w);
}
static void worldArk(Ark& a, World& w) {
    uint32_t n = uint32_t(w.protos.size()); a(n); if (!a.out) { w.protos.resize(n); w.inst.resize(n); } for (uint32_t k = 0; k < n; k++) { protoArk(a, w.protos[k]); if (!a.out) w.protoId[w.protos[k].name] = int(k); }
    // all copies in one row, so that they pack well
    std::vector<uint32_t> many; std::vector<Inst> all; if (a.out) for (auto& v : w.inst) { many.push_back(uint32_t(v.size())); all.insert(all.end(), v.begin(), v.end()); } a(many); a.copies(all); if (!a.out && many.size() == n) { size_t at = 0; for (uint32_t k = 0; k < n && at + many[k] <= all.size(); k++) { w.inst[k].assign(all.begin() + std::ptrdiff_t(at), all.begin() + std::ptrdiff_t(at + many[k])); at += many[k]; } }
    a(w.lights, w.mirrorTree, w.stairR, w.cityRadius); groundArk(a, w); for (auto* g : {&w.terrain.nearG, &w.terrain.farG, &w.terrain.parkG, &w.terrain.parkM}) a(g->x0, g->y0, g->st, g->w, g->h, g->z);
    if (a.out && getenv("COOKLIST")) fprintf(stderr, "    copies, ground index %.2f MB\n", double(a.d.size()) * 1e-6);
    // trees and ground for the leaves that fall (seasons.cpp): only where they lie
    std::vector<vec4> t; std::vector<std::string> s; std::vector<uint16_t> of; if (a.out) { std::map<std::string, uint16_t> id; for (auto& q : w.trees) { auto it = id.find(q.species); if (it == id.end()) { it = id.emplace(q.species, uint16_t(s.size())).first; s.push_back(q.species); } t.push_back({q.p.x, q.p.y, q.p.z, q.dbh}); of.push_back(it->second); } }
    a(t, s, of); if (!a.out) for (size_t k = 0; k < t.size() && k < of.size(); k++) w.trees.push_back({{t[k].x, t[k].y, t[k].z}, t[k].w, of[k] < s.size() ? s[of[k]] : std::string()});
    std::map<std::string, std::vector<SurfTri>> g; if (a.out) for (const char* q : {"lawn", "ivy", "mulch", "leafbed", "litter", "brick", "hex", "courtbrick", "plazabrick", "paver"}) if (auto it = w.ground.find(q); it != w.ground.end()) for (auto& v : it->second) if (std::max({v.a.x, v.b.x, v.c.x}) > -190 && std::min({v.a.x, v.b.x, v.c.x}) < 214 && std::max({v.a.y, v.b.y, v.c.y}) > -330 && std::min({v.a.y, v.b.y, v.c.y}) < 330) g[q].push_back(v);
    a(g); if (!a.out) w.ground.swap(g);
}
// What one bumps into: corners once, triangles in the order of the leaves, and of the tree only its shape; the boxes are worked out again from the foot upwards, for every node stands before its children.
void walkArk(Ark& a, Bvh& b, float steps) {      // read into a tree that holds something already it hangs beside what is there
    std::vector<int32_t> p; std::vector<float> f; std::vector<uint32_t> i, first; std::vector<uint8_t> id, count; a(steps); if (a.out) {
        struct Key { size_t operator()(const std::array<int32_t, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> at; at.reserve(b.tris.size());
        for (auto& t : b.tris) { for (vec3 q : {t.a, t.a + t.e1, t.a + t.e2}) { std::array<int32_t, 3> k; if (steps > 0) k = {int32_t(std::lround(q.x * steps)), int32_t(std::lround(q.y * steps)), int32_t(std::lround(q.z * steps))}; else memcpy(&k[0], &q, 12); auto r = at.emplace(k, uint32_t(p.size() / 3)); if (r.second) p.insert(p.end(), k.begin(), k.end()); i.push_back(r.first->second); } id.push_back(uint8_t(t.id)); } for (auto& n : b.nodes) first.push_back(n.first), count.push_back(uint8_t(n.count)); }
    uint32_t n = uint32_t(p.size() / 3); a(n); if (!a.out) p.resize(size_t(n) * 3); a.row(p.data(), n, 12); a.triangles(i); a(id, first, count); if (a.out || !a.good || i.size() != id.size() * 3 || first.size() != count.size()) { a.good &= a.out; return; }
    auto at = [&](uint32_t k) { vec3 q; if (steps > 0) q = {float(p[size_t(k) * 3]) / steps, float(p[size_t(k) * 3 + 1]) / steps, float(p[size_t(k) * 3 + 2]) / steps}; else memcpy(&q, &p[size_t(k) * 3], 12); return q; };
    if (first.empty()) return; if (steps > 0) { Bvh::Light l; if (l.make(p, steps, i, id, first, count)) { b.light.push_back(std::move(l)); return; }} 
    const size_t t0 = b.tris.size(), n0 = b.nodes.size(), N = first.size(); b.tris.resize(t0 + id.size()); b.nodes.resize(n0 ? n0 + N + 1 : N); auto& O = b.nodes;
    if (n0) { for (size_t k = n0; k-- > 1;) { O[k + 2] = O[k]; if (!O[k + 2].count) O[k + 2].first += 2; } O[1] = O[0]; if (!O[1].count) O[1].first += 2; }      // a new root, below it the two old ones side by side, then what was under the first and what is under the second
    for (size_t k = 0; k < id.size(); k++) { const vec3 q = at(i[k * 3]); b.tris[t0 + k] = {q, at(i[k * 3 + 1]) - q, at(i[k * 3 + 2]) - q, id[k]}; }
    auto place = [&](size_t k) { return !n0 ? k : k ? k + n0 + 1 : 2; }; for (size_t k = N; k-- > 0;) { auto& o = O[place(k)]; o.count = count[k]; o.first = o.count ? first[k] + uint32_t(t0) : uint32_t(place(first[k])); o.lo = {1e30f, 1e30f, 1e30f}; o.hi = {-1e30f, -1e30f, -1e30f}; if (o.count) for (uint32_t t = o.first; t < o.first + o.count && t < b.tris.size(); t++) { const auto& s = b.tris[t]; for (vec3 q : {s.a, s.a + s.e1, s.a + s.e2}) o.lo = vmin(o.lo, q), o.hi = vmax(o.hi, q); } else for (uint32_t j = o.first; j < o.first + 2 && j < O.size(); j++) o.lo = vmin(o.lo, O[j].lo), o.hi = vmax(o.hi, O[j].hi); }
    if (n0) O[0] = {vmin(O[1].lo, O[2].lo), 1, vmax(O[1].hi, O[2].hi), 0};
}
enum { STILL_V, STILL_E, STILL_I, THING_V, THING_I, GLASS_V, GLASS_I, STAIN_V, STAIN_I, KINDS };
static const char* kBig[KINDS] = {"still_v", "still_e", "still_i", "thing_v", "thing_i", "glass_v", "glass_i", "stain_v", "stain_i"}; static bool isIndex(int k) { return k == STILL_I || k == THING_I || k == GLASS_I || k == STAIN_I; }
void vtxLayout(); void copyLayout();      // render.cpp
struct Shape { std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; }; static std::string gDir; static double gPieces = 0;      // while writing: where to, and how much has gone into files of pieces; below zero: one could not be written
static Bvh gWalk[2];      // what one bumps into, made light, while a tier is written
static uint64_t gNeed[KINDS];      // so many elements of each are wanted at the gate
static std::vector<std::vector<Inst>> gFar;      // copies far from the gate
static std::vector<uint8_t> gData[KINDS];      // while writing: the meshes as they are to be written; while reading: the nodes and triangles one walks on
// A piece that comes when somebody gets near (nearby.cpp): corners, what lies at their sides (squares of the still world, not for telephones), triangles that count from 0
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i) {
    uint32_t nv = uint32_t(v.size()), ne = uint32_t(e.size()); a(nv, ne); if (!a.out) v.assign(nv, {}), e.assign(ne, 0); a.corners(v.data(), nv, shelf ? 4096 : 2048, 4096, a.tier == 2); if (ne) a.row(e.data(), ne, 8); a.triangles(i);
}
void Cook::near(const std::string& dir) { r.nearby.dir = dir; }
bool Cook::thing(int k) const { if (k < OWN) return false; const int q = big[size_t(slice[size_t(k - OWN)].big)].what; return q == THING_V || q == THING_I; }
bool Cook::late(int k) const { if (k < OWN) return k == CHAPEL || k >= WALKFAR; const Slice& s = slice[size_t(k - OWN)]; return s.from && s.from >= big[size_t(s.big)].need; }      // the first slice of a mesh makes the buffer, for the pieces that come near by too: it is there from the start even if nobody needs what it holds
std::vector<int> Cook::lates() const { std::vector<std::pair<double, int>> q; for (int k = 0; k < blocks(); k++) if (late(k)) q.push_back({k < OWN ? k == WALKFAR ? -3 : k == GRASS ? -2 : k >= COPIES ? -1.5 : k == HORIZON ? -1 : k == LETTERS ? .1 : k == BIRDS ? .2 : .3 : double(slice[size_t(k - OWN)].from) / double(big[size_t(slice[size_t(k - OWN)].big)].n), k}); std::stable_sort(q.begin(), q.end(), [](auto& a, auto& b) { return a.first < b.first; }); std::vector<int> o; for (auto& x : q) o.push_back(x.second); return o; }
int Cook::blocks() const { return big.empty() ? 1 : OWN + int(slice.size()); }
std::string Cook::name(int k) const { static const char* N[OWN] = {"world", "walk", "life", "maps", "chapel", "people", "walkfar", "grass", "letters", "horizon", "birds", "copies0", "copies1", "copies2", "copies3"}; char b[40]; if (k < OWN) return N[k]; const Slice& s = slice[size_t(k - OWN)]; int at = k - OWN; while (at > 0 && slice[size_t(at) - 1].big == s.big) at--; snprintf(b, sizeof b, "%s%03d", kBig[big[size_t(s.big)].what], int(k - OWN - at)); return b; }
void Cook::cut() { slice.clear(); for (size_t k = 0; k < big.size(); k++) { const uint64_t step = (uint64_t(tier ? 4 : 1) << 20) / uint64_t(big[k].size) / 48 * 48; for (uint64_t f = 0; f < big[k].n; f += step) slice.push_back({int(k), f, std::min(step, big[k].n - f)}); } }      // of four megabytes, for telephones of one; whole triangles
void Cook::block(Ark& a, int k) {
    Renderer& R = r; a.tier = tier; a.rounded8 = !a.out && format < 5; size_t was = 0; static const bool tell = getenv("COOKLIST") != nullptr; auto say = [&](const char* s) { if (tell && a.out) fprintf(stderr, "    %-14s %8.2f MB\n", s, double(a.d.size() - was) * 1e-6), was = a.d.size(); };      // COOKLIST=1: how much each of them takes
    if (k == 0) {
        uint32_t mark = 0x4B4F4F43, version = 6; a(mark, version, tier, big); if (!a.out) format = version; a.rounded8 = format < 5; if (mark != 0x4B4F4F43 || version < 4 || version > 6 || (version < 6 && tier < 3)) { if (mark == 0x4B4F4F43) fprintf(stderr, "this world was cooked by another version of the program\n"); a.good = false; return; } if (!a.out) cut();
        worldArk(a, w); say("world"); if (!a.out) R.world = &w; indoorsArk(a); say("indoors"); a(coldTrees()); roomsArk(a); say("rooms");
        uint32_t n = uint32_t(R.pg.size()); a(n); if (!a.out) R.pg.resize(n); for (auto& g : R.pg) a(g.first, g.count, g.lo, g.hi, g.r, g.R, g.A); a(R.kindP, R.chunks, R.cells, R.parts, R.nGlass, R.nStain, R.F.grid); if (format < 6 && !a.out) { std::vector<uint32_t> none; uint32_t n4[4]; float reach; for (int s = 0; s < 2; s++) a(none, n4); a(none, reach, none, none); } else a(R.nearby); say("runs, groups");
        a(R.occ.h, R.occ.land); if (!a.out) R.occ.hz.assign(size_t(720) * Occluder::RINGS, -1e9f); say("occluder");
        if (!a.out && slice.empty()) arrays();
        return; }
    if (k == WALK || k == WALKFAR) { walkArk(a, a.out && tier < 3 ? gWalk[k == WALKFAR] : a.out && k == WALKFAR ? gWalk[1] : me.col, tier > 2 ? 0 : 1024.f); return; }
    if (k == LIFE) { trafficArk(a); say("traffic"); soundArk(a, w, me.col); say("sound"); stringsArk(a); say("strings"); fountainsArk(a); if (tier > 2) sprigArk(a); a.rounded(R.canopy.crowns, 0); uint32_t n = uint32_t(R.canopy.forms.size()); a(n); if (!a.out) { R.canopy.forms.resize(n); R.canopy.world = &w; } for (auto& f : R.canopy.forms) a.rounded(f, tier > 2 ? 0 : 64); say("canopy"); return; }
    if (k == MAPS) {
        a.texture(GL_TEXTURE_2D, R.texGz); say("texGz"); a.texture(GL_TEXTURE_2D, R.texEdge); say("texEdge"); a.texture(GL_TEXTURE_2D, R.texHgt); say("texHgt"); a.texture(GL_TEXTURE_2D, R.texWallC); say("texWallC"); a.texture(GL_TEXTURE_2D, R.texLights); say("texLights"); a.texture(GL_TEXTURE_2D, R.texLG); say("texLG"); if (tier > 2) for (GLuint& t : R.texEd) a.texture(GL_TEXTURE_2D, t); a.texture(GL_TEXTURE_2D, R.falls.ground); say("ground");
        const vec4 br = R.brR; if (a.out && tier < 3) R.brR.z = 0; a(R.gzR, R.edR, R.mirR, R.slR, R.mkR, R.brR); if (a.out) R.brR = br; auto& T = R.turf; a.texture(GL_TEXTURE_2D, T.map); a(T.r); say("lawns"); return; }
    if (k == GRASS) { for (GLuint* t : {&R.texSilt, &R.texMarks, &R.texRoofC, &R.falls.thick}) a.texture(GL_TEXTURE_2D, *t); say("dirt");
        if (tier == 1 || tier == 2) { a.texture(GL_TEXTURE_2D, R.texEd[0]); a.texture(GL_TEXTURE_2D, R.texEd[1]); edgesArk(a, R.texEd[2]); a(R.brR); say("edges"); }      // telephones do without the dirt along the borders: twenty megabytes, and a search at every pixel
        auto& T = R.turf; if (!a.out) { glGenVertexArrays(1, &T.vao); glGenBuffers(1, &T.dyn); glBindVertexArray(T.vao); } a(T.first, T.count); { auto patch = T.patch; if (a.out && tier < 3) for (auto& p : patch) p.z = std::round(p.z * 256) / 256; a(patch); if (!a.out) T.patch.swap(patch); } a(T.block, T.on); a.buffer(GL_ARRAY_BUFFER, T.vbo, 12); a.buffer(GL_ELEMENT_ARRAY_BUFFER, T.ibo, 4); if (!a.out) R.grassLayout(); say("turf");
        auto& C = R.cover; if (!a.out) { glGenVertexArrays(1, &C.vao); glGenBuffers(1, &C.dyn); glBindVertexArray(C.vao); } a.texture(GL_TEXTURE_2D_ARRAY, C.tex); a(C.first, C.count, C.patch, C.block); a.buffer(GL_ARRAY_BUFFER, C.vbo, 24); a.buffer(GL_ELEMENT_ARRAY_BUFFER, C.ibo, 4); if (!a.out) R.coverLayout(); glBindVertexArray(0); say("cover"); return; }
    if (k == LETTERS) { if (!a.out && R.web) R.printPictures(); auto g = R.print.g; std::vector<Ink> ink;      // letters: a quarter of a millimetre is enough for them, and those that no eye comes near enough to read stay at home
#ifndef __EMSCRIPTEN__
            if (a.out) { ink.resize(bytesOf(R.print.vbo) / sizeof(Ink)); bytesFrom(R.print.vbo, ink.data(), ink.size() * sizeof(Ink)); for (auto& q : ink) { auto to = [](vec3& v, float k) { v = {std::round(v.x * k) / k, std::round(v.y * k) / k, std::round(v.z * k) / k}; }; to(q.o, 4096); to(q.r, 8192); to(q.u, 8192); q.far = std::round(q.far * 8) / 8; } if (tier < 3) readable(ink, g); }
#endif
            a(g); if (!a.out) { R.print.g = g; glBindVertexArray(0); } a.buffer(GL_ARRAY_BUFFER, R.print.vbo, sizeof(Ink), a.out ? ink.data() : nullptr, ink.size()); say("print"); return; }
    if (k == HORIZON) { skylineArk(a); say("skyline"); glBindVertexArray(0); return; }
    if (k >= COPIES && k < COPIES + 4) { std::vector<uint32_t> many; std::vector<Inst> all; const size_t n = w.protos.size(), first = size_t(k - COPIES); if (a.out) for (size_t q = first; q < n; q += 4) { const size_t c = q < gFar.size() ? gFar[q].size() : 0; many.push_back(uint32_t(c)); if (c) all.insert(all.end(), gFar[q].begin(), gFar[q].end()); } a(many); a.copies(all); if (a.out) return;
        size_t at = 0; for (size_t j = 0; j < many.size() && first + j * 4 < n && at + many[j] <= all.size(); at += many[j++]) if (many[j]) { auto& I = w.inst[first + j * 4]; I.insert(I.end(), all.begin() + std::ptrdiff_t(at), all.begin() + std::ptrdiff_t(at + many[j])); R.group(first + j * 4); }
        if (all.empty()) return; if (R.dayShown >= 0) { const float d = R.dayShown; R.dayShown = -2; R.setDay(d); } return; }      // what the season asks of them
    if (k == BIRDS) { if (tier < 3) sprigArk(a); say("sprigs"); birdsArk(a, w, me.col); say("birds"); if (!a.out && R.web) birdsLoad(R), dogsLoad(R), aloftLoad(R); return; }
    if (k == CHAPEL) { chapel::ark(a); return; } if (k == PEOPLE) { personArk(a); return; }
    if (size_t(k - OWN) >= slice.size()) { a.good = false; return; } const Slice& s = slice[size_t(k - OWN)]; const Big& b = big[size_t(s.big)]; const size_t z = size_t(b.size), n = size_t(s.n); std::vector<uint8_t> t; uint8_t* q;
    if (a.out && !gData[b.what].empty()) q = &gData[b.what][size_t(s.from) * z];
#ifndef __EMSCRIPTEN__
    else if (a.out) { t.resize(n * z); q = t.data(); glBindBuffer(GL_COPY_READ_BUFFER, b.from); glGetBufferSubData(GL_COPY_READ_BUFFER, GLintptr(s.from * b.size), GLsizeiptr(n * z), q); }
#endif
    else { t.resize(n * z); q = t.data(); }
    if (isIndex(b.what)) a.index((uint32_t*)q, n); else if (b.what == STILL_V || b.what == THING_V || b.what == GLASS_V || b.what == STAIN_V) a.corners((Vtx*)q, n, tier > 2 ? 0 : b.what == THING_V ? 4096 : 2048, tier > 2 ? 0 : 4096, tier == 2); else a.row(q, n, z);
    if (a.out || !a.good) return;
    if (id.size() < big.size()) id.resize(big.size(), 0); glBindVertexArray(0); glBindBuffer(GL_ARRAY_BUFFER, 0); const GLenum to = isIndex(b.what) ? GL_ELEMENT_ARRAY_BUFFER : GL_ARRAY_BUFFER; if (!s.from) { glGenBuffers(1, &id[size_t(s.big)]); glBindBuffer(to, id[size_t(s.big)]); glBufferData(to, GLsizeiptr(b.n * uint64_t(b.size)), nullptr, GL_STATIC_DRAW); }
    glBindBuffer(to, id[size_t(s.big)]); glBufferSubData(to, GLintptr(s.from * b.size), GLsizeiptr(n * z), q);
    int must = 0; for (int j = OWN; j < blocks(); j++) must += !late(j); if (late(k)) { if (brought == must) R.arrive(k % 8 == 0); return; } if (++brought == must) arrays();
}
void Cook::arrays() {
    Renderer& R = r; id.resize(big.size(), 0);    // all there that one needs at the gate: the vertex arrays that look into them
    GLuint of[KINDS] = {}; for (size_t j = 0; j < big.size(); j++) of[big[j].what] = id[j]; R.vboS = of[STILL_V]; R.iboS = of[STILL_I]; R.vboE = of[STILL_E]; R.vboP = of[THING_V]; R.iboP = of[THING_I]; glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0);
    if (tier < 3) {      // the world lies in files of its own, square by square and pack by pack (nearby.cpp)
        R.squares = std::make_unique<Slabs>(Slabs::SQUARES, tier ? 524288 : 262144, tier ? 1179648 : 589824, tier ? 122880 : 61440, true); R.squares->sides = tier > 0; R.stock = std::make_unique<Slabs>(Slabs::THINGS, 65536, 196608, 0); R.meshes = R.stock.get(); glGenBuffers(1, &R.dyn); }
    else {
    glGenVertexArrays(1, &R.vaoS); glBindVertexArray(R.vaoS); glBindBuffer(GL_ARRAY_BUFFER, R.vboS); vtxLayout(); if (of[STILL_E]) { glBindBuffer(GL_ARRAY_BUFFER, of[STILL_E]); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); } else glVertexAttrib4f(5, 0, 0, 0, 0); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, R.iboS);
    glGenVertexArrays(1, &R.vaoP); glBindVertexArray(R.vaoP); glBindBuffer(GL_ARRAY_BUFFER, R.vboP); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, R.iboP); glGenBuffers(1, &R.dyn); for (GLuint j = 5; j < 9; j++) { glEnableVertexAttribArray(j); glVertexAttribDivisor(j, 1); }
    }
    if (R.nGlass) { glGenVertexArrays(1, &R.vaoG); glBindVertexArray(R.vaoG); glBindBuffer(GL_ARRAY_BUFFER, of[GLASS_V]); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, of[GLASS_I]); } if (R.nStain) { glGenVertexArrays(1, &R.vaoSt); glBindVertexArray(R.vaoSt); glBindBuffer(GL_ARRAY_BUFFER, of[STAIN_V]); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, of[STAIN_I]); } glBindVertexArray(0); R.arrive();
}
// ---- on this device ----------------------------------------------------------------------------------------------------------------------------------
// What the blocks do not hold: programs, pictures, people and animals. Step by step, so that a browser gets a breath between two; k = -1: how many steps there are. With `needs` nothing is done but to say which files
// the step reads ("a,b,folder/*") and in what words the player is told of it.
std::string& cookedDir() { static std::string d = "cooked/"; return d; }
int Cook::rest(int k, std::string* needs, const char** words) {
    Renderer& R = r; int n = 0; auto step = [&](const char* w1, const char* files) { if (n++ != k) return false; if (!needs) return true; *needs = files; if (words) *words = w1; return false; };
    if (step("Preparing the light", "assets/ui/*,shaders/*")) { glGenBuffers(1, &R.ubo); glGenVertexArrays(1, &R.vaoE); R.late = R.web && R.split; /* the programs for classes of materials come later (warm.cpp) */ R.mapsAndLetters(); }
    for (int j = 0, m = R.programs(-1); j < m; j++) if (step("Preparing the light", "")) R.programs(j);
    for (int j = 0; j < NBAND && (!R.split || R.web); j++) if (step("Preparing the light", "")) R.stillProg(NCLASS - 1, j);
    if (step("Preparing the light", "")) { R.turf.p = R.build("grass.vert", "grass.frag"); R.cover.p = R.build("cover.vert", "cover.frag"); } if (!R.web && step("Setting the signs", "assets/type/*")) R.printPictures();      /* in a browser with the letters, later */
    if (step("Opening the view", "cooked/seen*")) Sight::load(R, cookedDir() + "seen.blk");      // a star: what a tier does not have is not waited for
    if (step("Opening the view", "")) { Distant::load(R, cookedDir() + "far.blk"); Plants::load(R, cookedDir() + "plants.blk"); }      // in a browser each asks for its file while one is walking already
    if (step("Waking the people", "assets/person/*")) R.loadPeople(); if (!R.web && step("Waking the birds", "assets/birds/*,assets/dogs/*")) birdsLoad(R), dogsLoad(R), aloftLoad(R); if (step("Hanging the leaves", "assets/world/sprigs.bin")) R.loadSprigs(); if (step("Laying the paving", "assets/light/open.pak")) { R.loadOpenMap(); std::vector<uint8_t>().swap(R.openData); }
    for (int j = 0, m = R.materials(-1); j < m; j++) if (n++ == k) { if (words) *words = "Weathering brick and stone"; R.materials(j, needs); }
    return n;
}
// ---- on disk -----------------------------------------------------------------------------------------------------------------------------------------
bool cookRead(World& w, Player& me, Renderer& r, const std::string& dir, bool toCook) { cookedDir() = dir + "/";
    Cook c{w, me, r}; if (toCook) r.split = false; c.near(dir + "/"); const bool gate = getenv("COOKGATE") != nullptr; /* to try: only what a browser has when one enters, in half the memory */ for (int k = 0; k < c.blocks(); k++) { if ((gate && k > 0 && c.late(k)) || (toCook && c.thing(k))) continue; Ark a; a.out = false; if (!readFile(dir + "/" + c.name(k) + ".blk", a.d)) { fprintf(stderr, "%s/%s.blk is missing\n", dir.c_str(), c.name(k).c_str()); return false; } c.block(a, k); if (!a.good) { fprintf(stderr, "%s/%s.blk is damaged\n", dir.c_str(), c.name(k).c_str()); return false; } }
    me.start(w); if (toCook) { c.arrays(); return glWell("reading the cooked world"); }      // only to cook from: nothing will be drawn, and the meshes of the things stay in their files until each is wanted
    for (int k = 0, n = c.rest(-1); k < n; k++) c.rest(k); return glWell("reading the cooked world");
}
#ifndef __EMSCRIPTEN__
#include <filesystem>
// A piece goes to its file at once: all of them together are more than most computers have room for
static void writePiece(const Near& N, int tier, int shelf, size_t k, Shape& s) {
    Ark a; a.tier = tier; pieceArk(a, shelf, s.v, s.e, s.i); s = {}; FILE* f = fopen((gDir + "/" + N.name(shelf, k)).c_str(), "wb"); if (!f || fwrite(a.d.data(), 1, a.d.size(), f) != a.d.size() || fclose(f)) gPieces = -1e18; gPieces += double(a.d.size());
}
static int writeOne(World& w, Player& me, Renderer& r, const std::string& dir, int tier, bool last) {
    std::error_code ec; std::filesystem::create_directories(dir, ec); for (auto& f : std::filesystem::directory_iterator(dir, ec)) if (f.path().extension() == ".blk" || f.path().filename() == "late.txt") std::filesystem::remove(f.path(), ec);      /* late.txt comes last: without it nobody takes the folder for whole */
    for (auto& d : gData) d.clear(); gDir = dir; gPieces = 0; Cook c{w, me, r}; c.tier = tier; c.last = last; c.prepare(); c.cut(); double all = 0; std::map<std::string, double> of; for (int k = 0; k < c.blocks(); k++) { Ark a; a.tier = tier; c.block(a, k); if (!a.good) return 1; const std::string n = c.name(k); FILE* f = fopen((dir + "/" + n + ".blk").c_str(), "wb"); if (!f || fwrite(a.d.data(), 1, a.d.size(), f) != a.d.size() || fclose(f)) { fprintf(stderr, "%s could not be written\n", n.c_str()); return 1; } all += double(a.d.size()); of[k < Cook::OWN ? n : n.substr(0, n.size() - 3)] += double(a.d.size()); }
    if (gPieces < 0) { fprintf(stderr, "%s cannot be written to\n", dir.c_str()); return 1; } if (gPieces > 0) fprintf(stderr, "cooked: pieces   %7.2f MB, brought when somebody comes near\n", gPieces * 1e-6);
    { size_t n = 0; for (auto& f : std::filesystem::directory_iterator(cookedDir(), ec)) if (const std::string b = f.path().filename().string(); tier < 3 && (b == "far.blk" || b == "plants.blk" || b == (tier ? "shade1.blk" : "shade0.blk") || b.rfind("squarefar", 0) == 0 || b.rfind("squarefine", 0) == 0)) { const std::string b1 = b.rfind("shade", 0) ? b : "shade.blk"; n++; std::filesystem::create_hard_link(f.path(), dir + "/" + b1, ec); if (ec) std::filesystem::copy_file(f.path(), dir + "/" + b1, std::filesystem::copy_options::overwrite_existing, ec); if (ec) { fprintf(stderr, "%s could not be copied\n", b.c_str()); return 1; } } if (n) fprintf(stderr, "cooked: %zu files of what stands farther off go along\n", n); }      // docs/FAR.md: the same for all tiers
    if (FILE* f = fopen((dir + "/late.txt").c_str(), "wb")) { for (int k : c.lates()) fprintf(f, "%s\n", c.name(k).c_str()); if (std::error_code e2; std::filesystem::exists(dir + "/shade.blk", e2)) fprintf(f, "shade\n"); fclose(f); } else return 1;      // web_bundle.py: what nobody has to wait for
    for (auto& q : of) fprintf(stderr, "cooked: %-8s %7.2f MB\n", q.first.c_str(), q.second * 1e-6); for (auto& b : c.big) fprintf(stderr, "cooked: %-8s %7.2f MB on the card (%llu of %d bytes)\n", kBig[b.what], double(b.n) * b.size * 1e-6, (unsigned long long)b.n, b.size); fprintf(stderr, "cooked for tier %d: %d blocks, %.1f MB before they are packed\n", tier, c.blocks(), all * 1e-6); return 0;
}
// tiers: digits, one folder for each ("DIR0", "DIR1"); 3 is the world as it is, to cook the others from without building it again (--cooked DIR3 --cook DIR 012)
int cookWrite(World& w, Player& me, Renderer& r, const std::string& dir, const std::string& tiers) { return Cook{w, me, r}.several(dir, tiers); }
int Cook::several(const std::string& dir, const std::string& tiers) {
    if (!r.vboP && tiers.find('3') != std::string::npos) { fprintf(stderr, "tier 3 is written from the world itself, not from another cook\n"); return 1; }
    for (char t : tiers) { if (t < '0' || t > '3') continue; const auto chunks = r.chunks; const auto cells = r.cells; const auto parts = r.parts; const auto pg = r.pg; const auto inst = w.inst; const std::string to = dir + t; if (writeOne(w, me, r, to, t - '0', t == tiers.back())) return 1; if (t == tiers.back()) break; r.chunks = chunks; r.cells = cells; r.parts = parts; r.pg = pg; w.inst = inst; giveBack(); }
    return 0;
}
// ---- made lighter ------------------------------------------------------------------------------------------------------------------------------------
namespace {
struct Seen { GLenum t; void* p; Seen(GLenum t, GLuint b, size_t n) : t(t) { glBindBuffer(t, b); p = n ? glMapBufferRange(t, 0, GLsizeiptr(n), GL_MAP_READ_BIT) : nullptr; } ~Seen() { if (p) { glUnmapBuffer(t); } } };      // a buffer of the card, looked into
GLuint behind(GLuint vao, GLuint attrib) { GLint q = 0; glBindVertexArray(vao); if (attrib == ~0u) glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &q); else glGetVertexAttribiv(attrib, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &q); glBindVertexArray(0); return GLuint(q); }
template <class T> void put(std::vector<uint8_t>& to, const T* p, size_t n) { to.insert(to.end(), (const uint8_t*)p, (const uint8_t*)(p + n)); }
}
namespace {
// Where one can stand, every two metres and on every level, decks and stairs too, and from it: how near an eye can come to a place.
struct Stands {
    static constexpr float X0 = -660, Y0 = -780, S = 2; static const int W = 660, H = 910, NEAR = 8; std::vector<std::vector<float>> z; std::vector<int> from /* for each cell the nearest one in which one can stand */; std::vector<vec3> eyes;
    explicit Stands(const World& w, const Bvh& col) : z(size_t(W) * H), from(size_t(W) * H, -1) {
        // every floor with room for a head above it; then those that can be walked to from the streets and lawns, up and down by no more than a stair climbs in two metres
        std::vector<std::vector<float>> all(z.size()); parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { const float x = X0 + (i + .5f) * S, y = Y0 + (j + .5f) * S; if (std::fabs(x) > 640 || y < -760 || y > 1004) continue; float top = 130; for (int k = 0; k < 40; k++) { Bvh::Hit h; if (!col.trace({x, y, top}, {0, 0, -1}, 200, h)) break; const float f = top - h.t; top = f - .02f; if (std::fabs(h.n.z) < .5f || roomAt({x, y, f}) || col.occluded({x, y, f + .3f}, {0, 0, 1}, 1.2f)) continue; all[size_t(j) * W + size_t(i)].push_back(f); } } });
        std::vector<std::vector<char>> on(all.size()); std::vector<std::pair<int, int>> q; for (size_t k = 0; k < all.size(); k++) { on[k].assign(all[k].size(), 0); const float x = X0 + (float(k % W) + .5f) * S, y = Y0 + (float(k / W) + .5f) * S, g = w.groundZ(x, y), s = w.streetZ(x, y); for (size_t l = 0; l < all[k].size(); l++) if (std::fabs(all[k][l] - g) < .4f || std::fabs(all[k][l] - s) < .4f) on[k][l] = 1, q.push_back({int(k), int(l)}); }
        static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1}; for (size_t s = 0; s < q.size(); s++) { const auto [k, l] = q[s]; const float f = all[size_t(k)][size_t(l)]; for (int d = 0; d < 8; d++) { const int a = k % W + DX[d], b = k / W + DY[d]; if (a < 0 || b < 0 || a >= W || b >= H) continue; const size_t o = size_t(b) * W + size_t(a); for (size_t m = 0; m < all[o].size(); m++) if (!on[o][m] && std::fabs(all[o][m] - f) < 1.5f) on[o][m] = 1, q.push_back({int(o), int(m)}); } }
        std::vector<int> far; for (size_t k = 0; k < z.size(); k++) { for (size_t l = 0; l < all[k].size(); l++) if (on[k][l]) z[k].push_back(all[k][l]), eyes.push_back({X0 + (float(k % W) + .5f) * S, Y0 + (float(k / W) + .5f) * S, all[k][l] + 1.7f}); if (!z[k].empty()) from[k] = int(k), far.push_back(int(k)); }
        for (size_t s = 0; s < far.size(); s++) { const int k = far[s]; for (int d = 0; d < 8; d++) { const int a = k % W + DX[d], b = k / W + DY[d]; if (a < 0 || b < 0 || a >= W || b >= H) continue; int& f = from[size_t(b) * W + size_t(a)]; if (f < 0) f = from[size_t(k)], far.push_back(b * W + a); } } fprintf(stderr, "cooked: %zu places to stand\n", eyes.size()); }
    // the camera behind the shoulder may hang two metres higher; within a cell one may stand anywhere
    float away(vec3 p, int k) const { const float dx = std::max(0.f, std::fabs(p.x - X0 - (float(k % W) + .5f) * S) - S), dy = std::max(0.f, std::fabs(p.y - Y0 - (float(k / W) + .5f) * S) - S); float d = 1e9f; for (float f : z[size_t(k)]) { const float dz = std::max(0.f, std::max(f + .5f - p.z, p.z - f - 3.9f)); d = std::min(d, dx * dx + dy * dy + dz * dz); } return d; }
    float near(vec3 p) const { const int i = std::clamp(int((p.x - X0) / S), 0, W - 1), j = std::clamp(int((p.y - Y0) / S), 0, H - 1), f = from[size_t(j) * W + size_t(i)]; if (f < 0) return 0; float d = away(p, f); for (int r = 0; r <= NEAR; r++) { const float side = std::max(0, r - 2) * S; if (side * side >= d) break; for (int b = std::max(0, j - r); b <= std::min(H - 1, j + r); b++) for (int a = std::max(0, i - r); a <= std::min(W - 1, i + r); a += std::abs(b - j) == r ? 1 : std::max(1, 2 * r)) if (const int k = b * W + a; !z[size_t(k)].empty()) d = std::min(d, away(p, k)); } return std::max(0.f, std::sqrt(d) - (d > 256 ? 3.f : 0.f)); }
};
std::unique_ptr<Stands> gStands;
// The meshes of the things while a tier is made: in the buffers of the card, or in the files of the uncut world (tier 3), from which each is read when its turn comes
struct Things {
    std::unique_ptr<Seen> v, i; std::string dir; uint64_t n[2] = {};
    Things(GLuint vb, GLuint ib, const std::string& dir) : dir(dir) { if (vb && ib) { v = std::make_unique<Seen>(GL_ARRAY_BUFFER, vb, bytesOf(vb)); i = std::make_unique<Seen>(GL_COPY_WRITE_BUFFER, ib, bytesOf(ib)); } else if (Ark a; readFile(dir + "world.blk", a.d)) { a.out = false; uint32_t mark = 0, version = 0; int tier = 0; std::vector<Cook::Big> big; a(mark, version, tier, big); for (auto& b : big) if (b.what == THING_V || b.what == THING_I) n[b.what == THING_I] = b.n; } }
    bool good() const { return v ? v->p && i->p : n[0] && n[1]; }
    template <class T> std::vector<T> part(int which, uint64_t from, uint64_t many) const {      // slices of four megabytes: Cook::cut()
        std::vector<T> o(many); const uint64_t step = (uint64_t(4) << 20) / sizeof(T) / 48 * 48; for (uint64_t k = from / step; k * step < from + many; k++) { char b[32]; snprintf(b, sizeof b, "%s%03d.blk", kBig[which ? THING_I : THING_V], int(k)); Ark a; a.out = false; if (!readFile(dir + b, a.d)) { fprintf(stderr, "%s%s is missing\n", dir.c_str(), b); return {}; }
            std::vector<T> t(std::min(step, n[which] - k * step)); if constexpr (sizeof(T) == 4) a.index((uint32_t*)t.data(), t.size()); else a.corners((Vtx*)t.data(), t.size(), 0, 0, false); if (!a.good) return {}; for (uint64_t j = std::max(from, k * step); j < std::min(from + many, k * step + t.size()); j++) o[j - from] = t[j - k * step]; }
        return o; }
    Shape get(uint32_t first, uint32_t count) const { Shape s; if (v) s.i.assign((const uint32_t*)i->p + first, (const uint32_t*)i->p + first + count); else s.i = part<uint32_t>(1, first, count); if (s.i.empty()) return s; const auto [lo, hi] = std::minmax_element(s.i.begin(), s.i.end()); const uint32_t a = *lo, b = *hi; if (v) s.v.assign((const Vtx*)v->p + a, (const Vtx*)v->p + b + 1); else s.v = part<Vtx>(0, a, uint64_t(b) - a + 1); if (s.v.empty()) return {}; for (uint32_t& x : s.i) x -= a; return s; }
};
// a mesh as it will be written: a third of the room while others are worked on
struct Packed { std::vector<uint8_t> d; uint32_t nv = 0, ni = 0; Packed() = default; Packed(Shape& s, int tier) { nv = uint32_t(s.v.size()); ni = uint32_t(s.i.size()); Ark a; a.tier = tier; pieceArk(a, 1, s.v, s.e, s.i); d.swap(a.d); s = {}; } Shape open(int tier) { Shape s; if (d.empty()) return s; Ark a; a.out = false; a.tier = tier; a.d.swap(d); pieceArk(a, 1, s.v, s.e, s.i); *this = {}; return s; } };
// Corners that look the same become one, triangles that say little are left out. at: where the corners stand; w: what a unit of each value besides the place is worth in metres
struct Worth { float n = 0, uv = 0, c = 0, ex = 0, e = 0; };
const Worth kWorth{.6f, .8f, 1.2f, 1.2f, .5f};      // a slope, a colour that is wrong by so much over a patch as wide as d counts like a surface that lies d times that elsewhere: over a pixel much may pass, over a stone hardly anything
void weld(Shape& s) {
    if (s.i.empty()) return; std::vector<uint32_t> map(s.v.size()); meshopt_Stream st[2] = {{s.v.data(), sizeof(Vtx), sizeof(Vtx)}, {s.e.data(), 8, 8}}; const size_t n = meshopt_generateVertexRemapMulti(map.data(), s.i.data(), s.i.size(), s.v.size(), st, s.e.empty() ? 1 : 2);
    meshopt_remapIndexBuffer(s.i.data(), s.i.data(), s.i.size(), map.data()); std::vector<Vtx> v(n); meshopt_remapVertexBuffer(v.data(), s.v.data(), s.v.size(), sizeof(Vtx), map.data()); s.v.swap(v); if (!s.e.empty()) { std::vector<uint64_t> e(n); meshopt_remapVertexBuffer(e.data(), s.e.data(), map.size(), 8, map.data()); s.e.swap(e); } }
void fetch(Shape& s) {      // corners in the order in which they are first asked for; those that nobody asks for go
    std::vector<uint32_t> map(s.v.size()); const size_t n = meshopt_optimizeVertexFetchRemap(map.data(), s.i.data(), s.i.size(), s.v.size()); meshopt_remapIndexBuffer(s.i.data(), s.i.data(), s.i.size(), map.data()); std::vector<Vtx> v(n); meshopt_remapVertexBuffer(v.data(), s.v.data(), s.v.size(), sizeof(Vtx), map.data()); s.v.swap(v); if (!s.e.empty()) { std::vector<uint64_t> e(n); meshopt_remapVertexBuffer(e.data(), s.e.data(), map.size(), 8, map.data()); s.e.swap(e); } }
std::vector<float> values(const Shape& s) {      // fifteen for each corner: slope, picture, colour, spare bytes, sides
    std::vector<float> a(s.v.size() * 15, 0); for (size_t k = 0; k < s.v.size(); k++) { const Vtx& q = s.v[k]; float* o = &a[k * 15]; const vec3 n = unpackN(q.n); o[0] = n.x; o[1] = n.y; o[2] = n.z; o[3] = q.u; o[4] = q.v; for (int j = 0; j < 3; j++) o[5 + j] = q.c[j] / 255.f; for (int j = 0; j < 4; j++) o[8 + j] = q.ex[j] / 255.f; if (!s.e.empty()) for (int j = 0; j < 3; j++) { const uint32_t c = uint32_t(s.e[k] >> (16 * j)) & 65535, d = c & 32767; o[12 + j] = d == 0 ? 0.f : std::min(1.f, .001f * std::exp2((float(d) - 2) / 2000.f)); } } return a; }
size_t lighter(const Shape& s, const std::vector<vec3>& at, const std::vector<float>& val, const Worth& w, const uint32_t* from, size_t n, uint32_t* to, float move, float crumb, const uint8_t* lock) {
    if (n < 12 || move <= 0) { memcpy(to, from, n * 4); return n; } const float W[15] = {w.n, w.n, w.n, w.uv, w.uv, w.c, w.c, w.c, w.ex, w.ex, w.ex, w.ex, w.e, w.e, w.e}; size_t m = meshopt_simplifyWithAttributes(to, from, n, &at[0].x, at.size(), 12, val.data(), 60, W, s.e.empty() ? 12 : 15, lock, 0, move, meshopt_SimplifySparse | meshopt_SimplifyErrorAbsolute, nullptr);
    if (crumb > 0 && m) { std::vector<uint32_t> t(to, to + m); m = meshopt_simplifyPrune(to, t.data(), m, &at[0].x, at.size(), 12, crumb / meshopt_simplifyScale(&at[0].x, at.size(), 12)); } return m; }

// The same for a whole shape. may: how far each triangle may move. Something thin, a bar, a wire, a twig, moves by no more than a quarter of its own thickness, or it would be gone. P: where its corners stand; lock: what else must stay
void lighten(Shape& s, const std::vector<vec3>& P, const std::vector<float>& may, std::vector<uint8_t> lock, float crumb) {
    const size_t nt = s.i.size() / 3; if (!nt) return; std::vector<uint32_t> spot(P.size(), ~0u); std::vector<uint8_t> cls(nt), first, many; std::vector<uint32_t> up; auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; };
    { struct Key { size_t operator()(const std::array<int32_t, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> at; at.reserve(s.i.size() / 3); for (uint32_t v : s.i) if (spot[v] == ~0u) { auto r = at.emplace(std::array<int32_t, 3>{int32_t(std::lround(P[v].x * 4096)), int32_t(std::lround(P[v].y * 4096)), int32_t(std::lround(P[v].z * 4096))}, uint32_t(up.size())); if (r.second) up.push_back(uint32_t(up.size())); spot[v] = r.first->second; } }
    for (size_t t = 0; t < nt; t++) for (size_t k = 1; k < 3; k++) { const uint32_t a = root(spot[s.i[t * 3]]), b = root(spot[s.i[t * 3 + k]]); if (a != b) up[a] = b; }
    // how thick each loose piece is: from some of its faces straight inwards to the face behind; the fifth part of the answers is thinner
    std::vector<std::pair<uint32_t, uint32_t>> of(nt); for (size_t t = 0; t < nt; t++) of[t] = {root(spot[s.i[t * 3]]), uint32_t(t)}; std::sort(of.begin(), of.end()); std::vector<float> thick(up.size(), 1e9f);
    for (size_t a = 0, b; a < nt; a = b) { for (b = a; b < nt && of[b].first == of[a].first; b++) {} if (b - a < 4) continue; std::vector<float> d; const size_t ways = std::min<size_t>(b - a, 20); for (size_t w = 0; w < ways; w++) { const uint32_t t = of[a + (b - a) * w / ways].second; const vec3 p = P[s.i[t * 3]], q = P[s.i[t * 3 + 1]], r = P[s.i[t * 3 + 2]], n0 = cross(q - p, r - p); const float l = length(n0); if (l < 1e-10f) continue; const vec3 dir = n0 * (-1 / l), o = (p + q + r) * (1 / 3.f) + dir * 2e-5f; float best = 1e9f;
            for (size_t k = a; k < b; k++) { const uint32_t u = of[k].second; if (u == t) continue; const vec3 A = P[s.i[u * 3]], e1 = P[s.i[u * 3 + 1]] - A, e2 = P[s.i[u * 3 + 2]] - A, h = cross(dir, e2); const float g = dot(e1, h); if (std::fabs(g) < 1e-14f) continue; const vec3 m = o - A; const float x = dot(m, h) / g; if (x < 0 || x > 1) continue; const vec3 z = cross(m, e1); const float y = dot(dir, z) / g; if (y < 0 || x + y > 1) continue; const float f = dot(e2, z) / g; if (f > 0 && f < best) best = f; } d.push_back(best); }
        if (!d.empty()) { std::sort(d.begin(), d.end()); thick[of[a].first] = d[d.size() / 5]; } }
    size_t n[33] = {}; for (size_t t = 0; t < nt; t++) { const float m = std::min(may[t], thick[root(spot[s.i[t * 3]])] * .25f); cls[t] = uint8_t(m < 2e-4f ? 0 : std::min(31, 1 + int(std::log2(m / 2e-4f)))); n[cls[t] + 1]++; } for (int k = 0; k < 32; k++) n[k + 1] += n[k];
    first.assign(up.size(), 255); many.assign(up.size(), 0); for (size_t t = 0; t < nt; t++) for (size_t k = 0; k < 3; k++) { const uint32_t v = spot[s.i[t * 3 + k]]; if (first[v] == 255) first[v] = cls[t]; else if (first[v] != cls[t]) many[v] = 1; } lock.resize(P.size(), 0); for (size_t v = 0; v < P.size(); v++) if (spot[v] != ~0u && many[spot[v]]) lock[v] |= meshopt_SimplifyVertex_Lock;
    std::vector<uint32_t> by(s.i.size()), o, w; std::vector<float> most(33, 0); { size_t at[33]; std::copy(n, n + 33, at); for (size_t t = 0; t < nt; t++) { memcpy(&by[at[cls[t]]++ * 3], &s.i[t * 3], 12); float& m = most[cls[t]]; const float q = std::min(may[t], thick[root(spot[s.i[t * 3]])] * .25f); m = m > 0 ? std::min(m, q) : q; } } const std::vector<float> val = values(s);
    for (int k = 0; k < 32; k++) { const size_t m = (n[k + 1] - n[k]) * 3; if (!m) continue; const float move = k ? most[size_t(k)] : 0; w.resize(m); w.resize(lighter(s, P, val, kWorth, &by[n[k] * 3], m, w.data(), move, move * crumb, lock.data())); o.insert(o.end(), w.begin(), w.end()); } s.i.swap(o);
}
}
namespace {
// For what one bumps into only: corners that lie closer together than `near` become one, the one that bears the longest side keeps its place; a moulding of eight steps folds into one face, and nothing opens, because all that met
// before still meets. Loose bars thinner than that are left alone.
void fold(std::vector<vec3>& p, std::vector<uint32_t>& i, float near) {
    if (near <= 0 || i.size() < 12) return; using Place = std::array<int32_t, 3>; struct Key { size_t operator()(const Place& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; const size_t n = p.size();
    std::vector<uint32_t> up(n), o(n), rep(n); std::vector<float> worth(n, 0); std::vector<uint8_t> bar(n, 0); for (size_t k = 0; k < n; k++) up[k] = o[k] = rep[k] = uint32_t(k); auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; };
    for (size_t k = 0; k < i.size(); k += 3) for (size_t e = 0; e < 3; e++) { const uint32_t a = i[k + e], b = i[k + (e + 1) % 3]; const float l = length(p[a] - p[b]); worth[a] = std::max(worth[a], l); worth[b] = std::max(worth[b], l); const uint32_t x = root(a), y = root(b); if (x != y) up[y] = x; }
    { std::vector<vec3> lo(n, vec3{1e9f, 1e9f, 1e9f}), hi(n, vec3{-1e9f, -1e9f, -1e9f}); for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); lo[r] = vmin(lo[r], p[k]); hi[r] = vmax(hi[r], p[k]); } for (size_t k = 0; k < n; k++) { const vec3 e = hi[root(uint32_t(k))] - lo[root(uint32_t(k))]; float s[3] = {e.x, e.y, e.z}; std::sort(s, s + 3); bar[k] = s[2] > 6 * near && s[1] < 1.6f * near; } }
    std::sort(o.begin(), o.end(), [&](uint32_t a, uint32_t b) { return worth[a] != worth[b] ? worth[a] > worth[b] : a < b; }); std::unordered_map<Place, std::vector<uint32_t>, Key> box; auto cell = [&](vec3 q, int x, int y, int z) { return Place{int32_t(std::floor(q.x / near)) + x, int32_t(std::floor(q.y / near)) + y, int32_t(std::floor(q.z / near)) + z}; };      // those that stay, by boxes as wide as `near`
    for (uint32_t a : o) { if (bar[a]) continue; const vec3 q = p[a]; float best = near * near; for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) if (auto f = box.find(cell(q, x, y, z)); f != box.end()) for (uint32_t b : f->second) { const vec3 d = p[b] - q; const float l = dot(d, d); if (l < best) best = l, rep[a] = b; } if (rep[a] == a) box[cell(q, 0, 0, 0)].push_back(a); }
    size_t m = 0; for (size_t k = 0; k < i.size(); k += 3) { const uint32_t a = rep[i[k]], b = rep[i[k + 1]], c = rep[i[k + 2]]; if (a != b && b != c && a != c) i[m++] = a, i[m++] = b, i[m++] = c; } i.resize(m);
}
}
namespace {
// What a tier is spared is what nobody can see there. half: half a pixel of its picture for every metre between the eye and the surface, by so much may a surface, an edge of a colour or a picture on it lie elsewhere than it
// should, seen from the nearest place where one can stand; range: Renderer::instRange of the tier; few: of the crumbs the wind has strewn on the ground this share;
// reach: metres round the eye in which the still world is there in full, farther off one that is right from there (nearby.cpp); gate: what stands within so many metres of the gate is there when one comes in, the rest follows
// fine: the finer versions of a thing are asked for within this share of their range, for a small picture needs them later (Renderer::choose, lodPx); begin: and so the coarser ones begin sooner
struct Lean { float half; bool corners; float range, few, reach, gate, fine, begin; };
const Lean kLean[3] = {{.00067f, false, .9f, .7f, 64, 90, .85f, .8f}, {.00050f, true, 1, .7f, 110, 90, .85f, 1}, {.00036f, true, 1, 1, 180, 120, 1, 1}};
}
// Bars and boards, most of what windows, railings and furniture are made of: a loose piece thinner than `thin` one way becomes two triangles, if it fills its outline or is thin the other way as well. What lies flat keeps its upper side.
static void boards(const Bvh& b, const std::vector<uint32_t>& C, std::vector<uint8_t>& set, float thin, float crumb, std::vector<vec3>& V, std::vector<uint32_t>& ID, uint8_t soft, uint8_t done) {
    struct Key { size_t operator()(const std::array<int, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; std::unordered_map<std::array<int, 3>, uint32_t, Key> at; std::vector<uint32_t> up; auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; };
    std::vector<uint32_t> of(C.size(), ~0u); for (size_t q = 0; q < C.size(); q++) { const auto& t = b.tris[C[q]]; if (set[q] == soft || set[q] == done || t.id == 255) continue; uint32_t id[3]; const vec3 p[3] = {t.a, t.a + t.e1, t.a + t.e2}; for (int k = 0; k < 3; k++) { auto r = at.emplace(std::array<int, 3>{int(std::lround(p[k].x * 512)), int(std::lround(p[k].y * 512)), int(std::lround(p[k].z * 512))}, uint32_t(up.size())); if (r.second) up.push_back(uint32_t(up.size())); id[k] = r.first->second; } up[root(id[1])] = root(id[0]); up[root(id[2])] = root(id[0]); of[q] = id[0]; }
    std::unordered_map<uint32_t, std::vector<uint32_t>> piece; for (size_t q = 0; q < C.size(); q++) if (of[q] != ~0u) piece[root(of[q])].push_back(uint32_t(q));
    for (auto& [r, T] : piece) { if (T.size() < 3 || T.size() > 600) continue; vec3 d{0, 0, 0}, u{0, 0, 0}; float l = 0; auto legs = [&](uint32_t q) { const auto& t = b.tris[C[q]]; std::array<vec3, 3> e{t.e1, t.e2, t.e2 - t.e1}; std::sort(e.begin(), e.end(), [](vec3 x, vec3 y) { return dot(x, x) < dot(y, y); }); return e; };      /* the longest side of a triangle is the diagonal of a face */ for (uint32_t q : T) { const auto e = legs(q); for (int k = 0; k < 2; k++) if (const float n = dot(e[size_t(k)], e[size_t(k)]); n > l) l = n, d = e[size_t(k)]; } if (l < 1e-8f) continue; d = d * (1 / std::sqrt(l)); l = 0; for (uint32_t q : T) { const auto e3 = legs(q); for (int k = 0; k < 2; k++) { vec3 e = e3[size_t(k)]; e = e - d * dot(d, e); if (const float n = dot(e, e); n > l) l = n, u = e; } } if (l < 1e-8f) continue; u = u * (1 / std::sqrt(l)); vec3 w = cross(d, u);
        vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; const vec3 o = b.tris[C[T[0]]].a; for (uint32_t q : T) { const auto& t = b.tris[C[q]]; for (vec3 p : {t.a, t.a + t.e1, t.a + t.e2}) { p = p - o; const vec3 k{dot(p, d), dot(p, u), dot(p, w)}; lo = vmin(lo, k); hi = vmax(hi, k); } }
        if (hi.y - lo.y < hi.z - lo.z) { std::swap(u, w); std::swap(lo.y, lo.z); std::swap(hi.y, hi.z); } const vec3 s = hi - lo; if (s.z > thin) continue; if (s.y > thin) { float a = 0; for (uint32_t q : T) { const auto& t = b.tris[C[q]]; const vec3 n = cross(t.e1, t.e2); a += std::fabs(dot(n, w)) * .5f; } if (a < (s.z < .004f ? 1.f : 2.f) * (s.x * s.y > 1.5f ? .985f : .85f) * s.x * s.y) continue; }      /* nothing may be closed that somebody could walk or fall through */
        for (uint32_t q : T) set[q] = done; if (s.x < crumb) continue; const float z = std::fabs(w.z) > .5f ? w.z > 0 ? hi.z : lo.z : (lo.z + hi.z) / 2, y0 = s.y <= thin && std::fabs(u.z) > .5f ? u.z > 0 ? hi.y : lo.y : lo.y, y1 = s.y <= thin && std::fabs(u.z) > .5f ? y0 : hi.y; vec3 c[4]; const bool rail = y0 == y1; for (int k = 0; k < 4; k++) { const bool b0 = k == 1 || k == 2, b1 = k > 1; c[k] = o + d * (b0 ? hi.x : lo.x) + (rail ? u * y0 + w * (b1 ? hi.z : lo.z) : u * (b1 ? y1 : y0) + w * z); }
        uint32_t id = b.tris[C[T[0]]].id; float top = -1e9f; for (uint32_t q : T) { const auto& t = b.tris[C[q]]; const float h = t.a.z + (t.e1.z + t.e2.z) / 3; if (h > top) top = h, id = t.id; } for (int k : {0, 1, 2, 0, 2, 3}) V.push_back(c[k]); ID.push_back(id); ID.push_back(id); }
}
// What one bumps into, as light as it can be without anybody noticing: floors and steps to a centimetre or two, walls and furniture a little coarser, cars, hedges and cloth to a hand's breadth; higher than a man reaches,
// where only the camera, birds and sounds ask for it, coarse.
static void lightWalk(const World& w, const Bvh& b, int tier) {
    enum { FLOOR, WALL, SOFT, HIGH, SETS, DONE }; static const float MOVE[3][SETS] = {{.030f, .080f, .22f, .60f}, {.014f, .035f, .12f, .30f}, {.010f, .020f, .06f, .20f}}, CRUMB[3][SETS] = {{.12f, .20f, .40f, 1.5f}, {.07f, .10f, .20f, .8f}, {.05f, .06f, .12f, .6f}}, THIN[3] = {.17f, .10f, .05f};
    const double t0 = nowSeconds(); const float S = 32; std::unordered_map<int, std::vector<uint32_t>> cell; for (size_t k = 0; k < b.tris.size(); k++) { const auto& t = b.tris[k]; const vec3 m = t.a + (t.e1 + t.e2) * (1 / 3.f); cell[int(std::floor(m.y / S) + 500) * 1000 + int(std::floor(m.x / S)) + 500].push_back(uint32_t(k)); }
    std::vector<std::vector<uint32_t>> C; for (auto& q : cell) C.push_back(std::move(q.second)); struct Out { std::vector<vec3> v; std::vector<uint32_t> id; }; std::vector<Out> out(C.size());
    std::vector<uint8_t> gate; for (auto& q : C) { const vec3 m = b.tris[q[0]].a; gate.push_back(std::hypot(m.x - Near::GATE[0], m.y - Near::GATE[1]) < std::max(220.f, kLean[tier].gate)); }
    parallelFor(int(C.size()), [&](int j) { std::vector<uint8_t> set(C[size_t(j)].size()); for (size_t q = 0; q < set.size(); q++) { const auto& t = b.tris[C[size_t(j)][q]]; const vec3 m = t.a + (t.e1 + t.e2) * (1 / 3.f), n = cross(t.e1, t.e2); const float z = std::min(t.a.z, std::min(t.a.z + t.e1.z, t.a.z + t.e2.z)), g = w.groundZ(m.x, m.y); const int k = int(t.id);
            set[q] = uint8_t(k != 255 && z > g + (roomAt({m.x, m.y, g}) ? 6.5f : 3.4f) ? HIGH : k == M_CARPAINT || k == M_CARGLASS || k == M_RUBBER || k == M_CHROME || k == M_LEAF || k == M_HEDGE || k == M_FABRIC || k == M_IVY || k == M_ROCK || k == M_SCHIST ? SOFT : std::fabs(n.z) > .7f * length(n) ? FLOOR : WALL); if (tier < 2 && (k == M_RUBBER || k == M_TAIL || k == M_CHROME) && std::fabs(n.z) < .7f * length(n)) set[q] = DONE; /* wheels and lamps lie within the body of the car */ }
        boards(b, C[size_t(j)], set, THIN[tier], CRUMB[tier][WALL], out[size_t(j)].v, out[size_t(j)].id, SOFT, DONE);
        for (int f = 0; f < SETS; f++) { std::vector<vec3> p; std::vector<uint32_t> i; std::vector<uint8_t> mat; struct Key { size_t operator()(const std::array<int, 4>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u ^ uint32_t(q[3]) * 2654435761u); } }; std::unordered_map<std::array<int, 4>, uint32_t, Key> at;
            for (size_t q = 0; q < set.size(); q++) { if (set[q] != f) continue; const auto& t = b.tris[C[size_t(j)][q]]; const int id1 = f == FLOOR || t.id == 255 ? int(t.id) : 0; for (vec3 r : {t.a, t.a + t.e1, t.a + t.e2}) { const std::array<int, 4> key{int(std::lround(r.x * 1024)), int(std::lround(r.y * 1024)), int(std::lround(r.z * 1024)), id1}; auto o = at.emplace(key, uint32_t(p.size())); if (o.second) { p.push_back({float(key[0]) / 1024, float(key[1]) / 1024, float(key[2]) / 1024}); mat.push_back(uint8_t(t.id)); } i.push_back(o.first->second); } const size_t e = i.size(); if (i[e - 1] == i[e - 2] || i[e - 2] == i[e - 3] || i[e - 1] == i[e - 3]) i.resize(e - 3); }
            if (f != FLOOR) fold(p, i, MOVE[tier][f]);
            if (i.empty()) continue; std::vector<uint32_t> o(i.size()); size_t n = meshopt_simplify(o.data(), i.data(), i.size(), &p[0].x, p.size(), 12, 0, MOVE[tier][f], meshopt_SimplifyErrorAbsolute, nullptr); i.assign(o.begin(), o.begin() + std::ptrdiff_t(n)); if (n) n = meshopt_simplifyPrune(o.data(), i.data(), n, &p[0].x, p.size(), 12, CRUMB[tier][f] / meshopt_simplifyScale(&p[0].x, p.size(), 12));
            auto& O = out[size_t(j)]; for (size_t k = 0; k < n; k++) { O.v.push_back(p[o[k]]); if (k % 3 == 2) O.id.push_back(mat[o[k]]); } } }, 1);
    size_t all = 0; for (int f = 0; f < 2; f++) { std::vector<vec3> v; std::vector<uint32_t> id; for (size_t j = 0; j < out.size(); j++) if (gate[j] == !f) { auto& o = out[j]; v.insert(v.end(), o.v.begin(), o.v.end()); id.insert(id.end(), o.id.begin(), o.id.end()); o = {}; } gWalk[f] = Bvh(); gWalk[f].build(std::move(v), id, 6); all += gWalk[f].tris.size(); }      // round the gate, and the rest, which follows when one is in
    fprintf(stderr, "cooked: what one bumps into: %zu triangles of %zu, %zu round the gate, %.1fs\n", all, b.tris.size(), gWalk[0].tris.size(), nowSeconds() - t0);
}
void Cook::readable(std::vector<Ink>& ink, std::vector<Renderer::PrintGroup>& g) {
    std::vector<Ink> o; std::vector<Renderer::PrintGroup> p; for (auto q : g) { const uint32_t f = uint32_t(o.size()); float far = 0; for (uint32_t k = q.first; k < q.first + q.count && k < ink.size(); k++) if (gStands->near(ink[k].o) < ink[k].far) o.push_back(ink[k]), far = std::max(far, ink[k].far); if (o.size() == f) continue; q.first = f; q.count = uint32_t(o.size()) - f; q.far = far; p.push_back(q); } fprintf(stderr, "cooked: %zu letters of %zu\n", o.size(), ink.size()); ink.swap(o); g.swap(p);
}
void Cook::prepare() {
    Renderer& R = r; const std::string from = R.nearby.dir; R.nearby = {}; R.nearby.dir = from; size_t ni = 0; for (auto& c : R.chunks) ni += c.count; R.parts.assign(1, {0, uint32_t(ni), uint8_t(NCLASS - 1)}); for (auto& c : R.chunks) c.part = c.parts = 0; auto own = [&](int what, int size) { if (!gData[what].empty()) big.push_back({what, size, gData[what].size() / size_t(size), 0, gNeed[what]}); }; std::fill(gNeed, gNeed + KINDS, ~0ull);
    auto whole = [&](int what, GLuint b, int size, size_t most = ~size_t(0)) { const size_t n = std::min(most, bytesOf(b)); if (n) big.push_back({what, size, n / size_t(size), b}); };
    if (R.nGlass) { whole(GLASS_V, behind(R.vaoG, 0), 32); whole(GLASS_I, behind(R.vaoG, ~0u), 4); } if (R.nStain) { whole(STAIN_V, behind(R.vaoSt, 0), 32); whole(STAIN_I, behind(R.vaoSt, ~0u), 4); }
    if (tier > 2) { whole(STILL_V, R.vboS, 32); whole(STILL_E, behind(R.vaoS, 5), 8); whole(STILL_I, R.iboS, 4, ni * 4); whole(THING_V, R.vboP, 32); whole(THING_I, R.iboP, 4); return; }      // everything as it is: to cook the tiers from, without building again
    const Lean& L = kLean[tier]; const double t0 = nowSeconds(); if (!gStands) gStands = std::make_unique<Stands>(w, me.col);
    {   // the still world, square by square
        const Seen v(GL_ARRAY_BUFFER, R.vboS, bytesOf(R.vboS)), e(GL_COPY_READ_BUFFER, behind(R.vaoS, 5), bytesOf(behind(R.vaoS, 5))), i(GL_COPY_WRITE_BUFFER, R.iboS, bytesOf(R.iboS)); const Vtx* V = (const Vtx*)v.p; const uint64_t* E = (const uint64_t*)e.p; const uint32_t* I = (const uint32_t*)i.p; if (!V || !I) { fprintf(stderr, "cook: the buffers cannot be read\n"); return; }
        // corners that two squares share stay where they are, or a crack would open: two tables of places, 2^26 of them, in which every square leaves its number
        auto place = [](const vec3& p, uint32_t h = 2166136261u) { for (float f : {p.x, p.y, p.z}) { const int32_t q = int32_t(std::lround(f * 512)); h = (h ^ uint32_t(q)) * 16777619u; h ^= h >> 15; } return h & ((1u << 26) - 1); }; std::vector<uint8_t> whose[2]; for (int j = 0; j < 2; j++) { whose[j].assign(size_t(1) << 26, 0); for (size_t c = 0; c < R.cells.size(); c++) for (int q = R.cells[c].first; q < R.cells[c].last; q++) for (uint32_t k = R.chunks[size_t(q)].first; k < R.chunks[size_t(q)].first + R.chunks[size_t(q)].count; k++) { auto& o = whose[j][place(V[I[k]].p, j ? 84696351u : 2166136261u)]; const uint8_t me1 = uint8_t(1 + c % 253); if (!o) o = me1; else if (o != me1) o = 255; } }
        const float grid = 2048, gridUV = 4096; auto shared = [&](vec3 p) { return whose[0][place(p)] == 255 && whose[1][place(p, 84696351u)] == 255; };
        auto coarse = [](vec3 n) { for (float* f : {&n.x, &n.y, &n.z}) *f = std::round(*f * 24) / 24; const float l = length(n); return l > 0 ? n * (1 / l) : n; };      // seen from afar two corners whose slopes differ by a degree are the same
        // One square, as it is to be seen from `least` metres and more; o: its mesh, cuts: where its runs begin
        auto make = [&](int c, float least, Shape& o, std::vector<uint32_t>& cuts) {
            o = {}; cuts.clear();
            auto& C = R.cells[size_t(c)]; std::unordered_map<uint32_t, uint32_t> id; std::vector<float> may; for (int q = C.first; q < C.last; q++) { auto& h = R.chunks[size_t(q)]; for (uint32_t k = h.first; k < h.first + h.count; k += 3) { may.push_back((least > 0 ? 2 : 1) * L.half * std::max(1.f, std::max(least, gStands->near((V[I[k]].p + V[I[k + 1]].p + V[I[k + 2]].p) * (1 / 3.f)))));
                for (uint32_t e = 0; e < 3; e++) { auto f = id.emplace(I[k + e], uint32_t(o.v.size())); if (f.second) { Vtx x = V[I[k + e]]; for (float* z : {&x.p.x, &x.p.y, &x.p.z}) *z = std::round(*z * grid) / grid; for (float* z : {&x.u, &x.v}) if (std::fabs(*z) < 4000) *z = std::round(*z * (least > 0 ? 256.f : gridUV)) / (least > 0 ? 256.f : gridUV); if (least > 0) { x.n = packN(coarse(unpackN(x.n))); for (int j = 0; j < 3; j++) x.c[j] = uint8_t(std::min(255, (x.c[j] + 2) / 4 * 4)); } o.v.push_back(x); if (E && L.corners) o.e.push_back(E[I[k + e]]); } o.i.push_back(f.first->second); } } }
            if (o.i.empty()) return; weld(o); std::vector<vec3> P(o.v.size()); for (size_t k = 0; k < P.size(); k++) P[k] = o.v[k].p;
            // what two squares share is held; where two materials meet nothing may run over the seam
            std::vector<uint8_t> lock(P.size(), 0); { std::unordered_map<uint32_t, uint16_t> mat; for (size_t k = 0; k < P.size(); k++) { auto r = mat.emplace(place(P[k]), o.v[k].mat); if (!r.second && r.first->second != o.v[k].mat) r.first->second = 999; } for (size_t k = 0; k < P.size(); k++) { if (shared(P[k])) lock[k] |= meshopt_SimplifyVertex_Lock; if (mat[place(P[k])] == 999) lock[k] |= meshopt_SimplifyVertex_Protect; } }
            lighten(o, P, may, std::move(lock), 2); if (o.i.empty()) { o = {}; return; } weld(o); fetch(o);
            // cut into runs again, as uploadWorld() does it
            const float room = std::fabs((C.lo.x + C.hi.x) / 2) < 632 && std::fabs((C.lo.y + C.hi.y) / 2) < 832 && C.hi.x - C.lo.x < 130 ? 10.f : 60.f; vec3 lo, hi; size_t from = 0; float first = 0; auto longest = [](vec3 a, vec3 b) { const vec3 e = b - a; return std::max(e.x, std::max(e.y, e.z)); };
            for (size_t t1 = 0; t1 < o.i.size() / 3; t1++) { const vec3 a = o.v[o.i[t1 * 3]].p, b = o.v[o.i[t1 * 3 + 1]].p, d = o.v[o.i[t1 * 3 + 2]].p, l = vmin(a, vmin(b, d)), h = vmax(a, vmax(b, d)); const size_t n = t1 - from; if (!t1 || n >= 2048 || (n >= 96 && longest(vmin(lo, l), vmax(hi, h)) > std::max(room, first * 1.3f))) { cuts.push_back(uint32_t(t1)); from = t1; lo = l; hi = h; first = longest(l, h); } else { lo = vmin(lo, l); hi = vmax(hi, h); if (n < 96) first = longest(lo, hi); } }
            };
        std::vector<Shape> out(R.cells.size()), fine(R.cells.size()); std::vector<std::vector<uint32_t>> runs(R.cells.size()), fineRuns(R.cells.size());
        const bool far = Distant::load(R, cookedDir() + "far.blk");      // far squares (distant.h) stand for the light versions: finer than those, in half the memory. A square that nobody comes near needs no other
        std::vector<uint8_t> by(R.cells.size(), 0); parallelFor(int(R.cells.size()), [&](int c) {
            const auto& C = R.cells[size_t(c)]; const float nearest = std::max(L.reach, gStands->near((C.lo + C.hi) * .5f) - length(C.hi - C.lo) * .5f); const bool covered = by[size_t(c)] = far && Distant::covers(c, nearest, tier); if (covered && nearest > L.reach + Near::MORE[0] + 8) return;
            if (!covered) make(c, L.reach, out[size_t(c)], runs[size_t(c)]);
            make(c, 0, fine[size_t(c)], fineRuns[size_t(c)]); if (covered && fine[size_t(c)].i.size() >= 3000) return; if (fine[size_t(c)].i.size() < 3000 || out[size_t(c)].i.size() * 10 > fine[size_t(c)].i.size() * 8) { out[size_t(c)] = std::move(fine[size_t(c)]); runs[size_t(c)].swap(fineRuns[size_t(c)]); fine[size_t(c)] = {}; } }, 1);      // where the coarse one saves little, or the square is far from everybody, there is only one
        if (far) { size_t n = 0; for (uint8_t b : by) n += b; fprintf(stderr, "cooked: %zu of %zu squares have no light version, far ones stand for them\n", n, by.size()); }
        std::vector<Renderer::Chunk> kept; std::vector<Renderer::Cell> cells; auto& N = R.nearby; N.reach = L.reach; std::vector<std::pair<float, size_t>> order; R.occ.look({Near::GATE[0], Near::GATE[1], w.groundZ(Near::GATE[0], Near::GATE[1]) + 2.5f}); int shown = 0;
        // what shows over the roofs from the gate is there when one comes in: the first picture is whole. Run by run, for of a square with a tower in it only the tower may show; what is a few pixels large can follow
        auto shows = [&](size_t c) { auto& o = out[c]; for (size_t q = 0; q < runs[c].size(); q++) { const size_t t1 = q + 1 < runs[c].size() ? runs[c][q + 1] : o.i.size() / 3; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; for (size_t k = size_t(runs[c][q]) * 3; k < t1 * 3; k++) { lo = vmin(lo, o.v[o.i[k]].p); hi = vmax(hi, o.v[o.i[k]].p); } if (lo.x <= hi.x && length(hi - lo) > .016f * length((lo + hi) * .5f - R.occ.eye) && !R.occ.hidden(lo, hi)) return true; } return false; };
        for (size_t c = 0; c < R.cells.size(); c++) { const auto& C = R.cells[c]; float d = std::hypot(std::max(0.f, std::max(C.lo.x - Near::GATE[0], Near::GATE[0] - C.hi.x)), std::max(0.f, std::max(C.lo.y - Near::GATE[1], Near::GATE[1] - C.hi.y))); if (d >= L.gate && shows(c)) d = L.gate - .01f, shown++; order.push_back({d, c}); } std::stable_sort(order.begin(), order.end()); fprintf(stderr, "cooked: %d squares farther off show from the gate\n", shown);
        // each version of a square is a file of its own, and its runs stand in the list one behind the other, counted from its own first triangle. What far squares stand for, and what has only one version, is there for whoever is near; else that one stays
        size_t nv = 0, nt[2] = {0, 0}; for (auto& [gate, c] : order) {
            auto C = R.cells[c]; const bool covered = by[c]; if (out[c].i.empty() && fine[c].i.empty() && !covered) continue; C.first = C.last = 0; if (!covered) C.lo = {1e9f, 1e9f, 1e9f}, C.hi = {-1e9f, -1e9f, -1e9f};
            for (int f = 0; f < 2; f++) { auto& o = f ? fine[c] : out[c]; auto& cut1 = f ? fineRuns[c] : runs[c]; if (o.i.empty()) continue; cut1.push_back(uint32_t(o.i.size() / 3)); Near::Square q; q.cell = int(cells.size()); q.from = int(kept.size()); q.light = !f && !covered; q.gate = q.light && gate < L.gate; q.nv = uint32_t(o.v.size()); q.ni = uint32_t(o.i.size());
                for (size_t j = 0; j + 1 < cut1.size(); j++) { Renderer::Chunk h{cut1[j] * 3, (cut1[j + 1] - cut1[j]) * 3, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, q.cell}; for (size_t k = size_t(h.first); k < size_t(h.first + h.count); k++) { h.lo = vmin(h.lo, o.v[o.i[k]].p); h.hi = vmax(h.hi, o.v[o.i[k]].p); } C.lo = vmin(C.lo, h.lo); C.hi = vmax(C.hi, h.hi); kept.push_back(h); }
                q.to = int(kept.size()); nv += q.nv; nt[!q.light] += q.ni / 3; N.square.push_back(q); writePiece(N, tier, 0, N.square.size() - 1, o); }
            cells.push_back(C); }
        fprintf(stderr, "cooked: %zu squares, %zu triangles in full and %zu of the light ones, of %zu; %zu corners, %zu runs, %.1fs\n", N.square.size(), nt[1], nt[0], ni / 3, nv, kept.size(), nowSeconds() - t0); R.chunks.swap(kept); R.cells.swap(cells); R.parts[0].count = 0;
    }
    if (last) for (GLuint b : {R.vboS, R.iboS, behind(R.vaoS, 5)}) glDeleteBuffers(1, &b);      // nobody needs the uncut world any more, and the rest needs the room
    lightWalk(w, me.col, tier); if (last) me.col = Bvh(), giveBack();
    std::vector<std::vector<uint8_t>> gateSees; const float keep = std::min(1.f, L.range * 1.35f);      // a device that has time to spare is given more reach than its tier begins with (hold.cpp)
    // copies that never come near enough to be drawn go, and most of what is strewn on the ground
    { size_t was = 0, now = 0; for (size_t k = 0; k < w.protos.size(); k++) { auto& I = w.inst[k]; const Proto& P = w.protos[k]; if (I.empty()) continue; was += I.size(); const bool strewn = P.name.rfind("wind_", 0) == 0; const float far = P.dist[P.nlod - 1] * keep; if (P.vehicle || P.name.rfind("sig_", 0) == 0 || P.name == "nyc_signal") { now += I.size(); continue; } size_t n = 0; for (auto& q : I) if ((far > 1e6f || gStands->near(q.p) - R.reach(k, q) < far + 4) && (!strewn || hashf(int(q.p.x * 64), int(q.p.y * 64)) < L.few)) I[n++] = q; I.resize(n); now += n;
        if (tier < 2) { const bool small = R.pg[k].R < .5f; const float a = small && !tier ? 256 : 1024, b = small && !tier ? 64 : 2048; for (auto& q : I) { for (float* z : {&q.p.x, &q.p.y, &q.p.z}) *z = std::round(*z * a) / a; for (float* z : {&q.yaw, &q.hw, &q.hh, &q.scale}) *z = std::round(*z * b) / b; if (small) q.seed = std::round(q.seed * 1024) / 1024; } }      // how a fallen leaf is turned nobody knows to the degree; the edge of a crown would move by a hand's breadth
        R.group(k); } fprintf(stderr, "cooked: %zu copies of %zu\n", now, was); }
    {   // the things, each version for itself
        const double t1 = nowSeconds(); const Things source(R.vboP, R.iboP, from); if (!source.good()) { fprintf(stderr, "cook: the things cannot be read\n"); gPieces = -1e18; return; } std::vector<Packed> out(R.pg.size() * 3); std::vector<size_t> was(out.size(), 0); std::vector<std::bitset<128>> made(out.size());
        parallelFor(int(R.pg.size() * 3), [&](int j) {
            const size_t k = size_t(j) / 3; const int l = j % 3; auto& G = R.pg[k]; const Proto& P = w.protos[k]; const auto& In = w.inst[k]; if (!G.count[l]) return; was[size_t(j)] = G.count[l] / 3; if (In.empty() && P.name.compare(0, 11, "fall_leaves")) return; Shape s = source.get(G.first[l], G.count[l]); if (s.i.empty()) { gPieces = -1e18; return; } for (size_t t = 2; t < s.i.size(); t += 3) made[size_t(j)].set(s.v[s.i[t]].mat & 127); const float grid = 4096; for (auto& q : s.v) for (float* z : {&q.p.x, &q.p.y, &q.p.z, &q.u, &q.v}) *z = std::round(*z * grid) / grid; weld(s); double hw = 0, hh = 0, sc = 0; for (auto& a : In) hw += std::fabs(a.hw), hh += std::fabs(a.hh), sc = std::max(sc, double(a.scale)); if (!In.empty()) hw /= double(In.size()), hh /= double(In.size()); if (sc <= 0) sc = 1;
            const int kind = R.kindOf(k); if (kind != 2 && P.name.rfind("wire_", 0) != 0 && s.i.size() > 72) {      // cards of leaves say all with four corners each
                std::vector<vec3> at(s.v.size()); for (size_t q = 0; q < at.size(); q++) { const Vtx& a = s.v[q]; at[q] = a.p; if (kind == 0) at[q] += vec3{float(a.u * hw), 0, float(a.v * hh + (a.ex[0] - 128) / 127. * hw)}; }
                const float start = l ? P.dist[l - 1] * L.range * L.begin : 0, size = std::max(.01f, length(vec3{G.R, float(hw), float(hh)})), wide = kind == 1 ? 0 : std::hypot(std::max(std::fabs(G.lo.x), std::fabs(G.hi.x)), std::max(std::fabs(G.lo.y), std::fabs(G.hi.y))) + float(hw);
                // how near an eye gets to each layer of it, a metre and a half thick, over some of the copies: nobody has his head in the crown of a tree
                float z0 = 1e9f, z1 = -1e9f; for (auto& q : at) z0 = std::min(z0, q.z), z1 = std::max(z1, q.z); std::vector<float> d(size_t((z1 - z0) / 1.5f) + 1, 1e9f); for (size_t q = 0; q < In.size(); q += 1 + In.size() / 200) for (size_t z = 0; z < d.size(); z++) d[z] = std::min(d[z], std::min(gStands->near(In[q].p + vec3{0, 0, (z0 + float(z) * 1.5f) * In[q].scale}), gStands->near(In[q].p + vec3{0, 0, (z0 + float(z + 1) * 1.5f) * In[q].scale})) - wide * In[q].scale);
                std::vector<float> may(s.i.size() / 3); for (size_t q = 0; q < may.size(); q++) { const float z = (at[s.i[q * 3]].z + at[s.i[q * 3 + 1]].z + at[s.i[q * 3 + 2]].z) / 3; may[q] = std::min(L.half * std::max(1.f, std::max(start, In.empty() ? 0.f : d[std::min(d.size() - 1, size_t(std::max(0.f, (z - z0) / 1.5f)))])) / float(sc), size * .012f); }      // a fallen leaf must not vanish because it is small
                lighten(s, at, may, {}, kind == 1 ? 0 : 1.5f); }
            if (!s.i.empty()) { meshopt_optimizeVertexCache(s.i.data(), s.i.data(), s.i.size(), s.v.size()); fetch(s); out[size_t(j)] = Packed(s, tier); } }, 1);
        for (size_t k = 0; k < R.pg.size(); k++) if (!R.kindOf(k)) { const auto m = made[k * 3] | made[k * 3 + 1] | made[k * 3 + 2]; R.kindP[k] = uint8_t(m.any() ? stuffOf(m) << 2 : 0); }      // kit parts of one sort have programs of their own, as in Renderer::sendModels; a world that was written down by an older program does not know them
        // a version that no eye comes near enough to see leaves its place to the next one
        std::vector<std::array<int, 3>> use(R.pg.size()); for (size_t k = 0; k < R.pg.size(); k++) { const Proto& P = w.protos[k]; float d = 1e9f; for (auto& q : w.inst[k]) d = std::min(d, gStands->near(q.p) - (P.body > 0 ? P.body * q.scale : R.reach(k, q))); if (P.vehicle || w.inst[k].empty()) d = 0; use[k] = {0, 1, 2}; for (int l = P.nlod - 2; l >= 0; l--) { const size_t n = out[k * 3 + size_t(l)].ni / 3, m = out[k * 3 + size_t(use[k][size_t(l) + 1])].ni / 3; if (m && m < n && d > P.dist[l] * keep + 1) use[k][size_t(l)] = use[k][size_t(l) + 1], out[k * 3 + size_t(l)] = {}; } }
        // What shows from the gate comes before one enters, however far it stands: the first picture is whole. By its size in the picture, a few pixels and more, and the horizon of roofs
        const vec3 gate{Near::GATE[0], Near::GATE[1], w.groundZ(Near::GATE[0], Near::GATE[1]) + 2.5f}; R.occ.look(gate); auto shows = [&](size_t k, const Inst& q) { const float r = R.reach(k, q); return r > .004f * length(q.p - gate) && !R.occ.hidden(q.p - vec3{r, r, r}, q.p + vec3{r, r, r}); };
        gateSees.assign(w.inst.size(), {}); parallelFor(int(w.inst.size()), [&](int k) { auto& I = w.inst[size_t(k)]; gateSees[size_t(k)].resize(I.size()); for (size_t j = 0; j < I.size(); j++) gateSees[size_t(k)][j] = shows(size_t(k), I[j]); }, 8);
        auto& N = R.nearby; std::vector<std::pair<float, size_t>> order; std::vector<vec3> first(R.pg.size(), {1e6f, 1e6f, 0}); for (size_t k = 0; k < R.pg.size(); k++) { float d = w.protos[k].vehicle ? 0 : 1e9f; for (auto& q : w.inst[k]) { const float e = std::hypot(q.p.x - Near::GATE[0], q.p.y - Near::GATE[1]) - R.reach(k, q); if (e < d) d = e, first[k] = q.p; } for (uint8_t s : gateSees[k]) if (s) { d = std::min(d, 0.f); break; } order.push_back({d, k}); } std::stable_sort(order.begin(), order.end());
        // Every version of every thing goes into a pack: what is light, what drives and what others are drawn as comes first and stays, the rest with what stands close to it, some thirty thousand corners in each
        const uint32_t LIGHT = 400; std::vector<uint8_t> lent(R.pg.size(), 0); for (auto& P : w.protos) for (int q : {P.farAs, P.shadeAs}) if (q >= 0) lent[size_t(q)] = 1; std::vector<float> gate1(R.pg.size(), 1e9f); for (auto& q : order) gate1[q.second] = q.first;
        struct Row { uint32_t shelf; float d; uint32_t z; size_t k; int l; bool stays; }; std::vector<Row> rows; for (size_t k = 0; k < R.pg.size(); k++) for (int l = 0; l < 3; l++) { const Packed& o = out[k * 3 + size_t(l)]; if (!o.ni) continue; const bool stays = o.ni / 3 <= LIGHT || w.protos[k].vehicle || lent[k]; uint32_t z = 0; for (int b = 0; b < 8; b++) z |= uint32_t(int(first[k].x + 4096) >> 5 >> b & 1) << (2 * b) | uint32_t(int(first[k].y + 4096) >> 5 >> b & 1) << (2 * b + 1); rows.push_back({stays ? 0u : 1u + uint32_t(l), stays ? std::max(0.f, gate1[k]) : 0, z, k, l, stays}); }
        std::stable_sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) { return a.shelf != b.shelf ? a.shelf < b.shelf : a.d != b.d ? a.d < b.d : a.z < b.z; }); N.serves.assign(R.pg.size() * 3, -1); Ark all; uint32_t corners = 0; vec3 at{0, 0, 0}; double tris[2] = {0, 0}; int from = 0; const Row* was1 = nullptr;
        auto close = [&] { if (all.d.empty()) return; const std::string f = gDir + "/" + Near::name(1, N.pack.size()); FILE* h = fopen(f.c_str(), "wb"); if (!h || fwrite(all.d.data(), 1, all.d.size(), h) != all.d.size() || fclose(h)) gPieces = -1e18; gPieces += double(all.d.size()); N.pack.push_back({from, int(N.thing.size())}); from = int(N.thing.size()); all.d.clear(); corners = 0; };
        for (auto& q : rows) { const Packed& o = out[q.k * 3 + size_t(q.l)]; const vec3 p = first[q.k]; if (was1 && (corners + o.nv > 30000 || was1->shelf != q.shelf || (!q.stays && std::hypot(p.x - at.x, p.y - at.y) > 70))) close(); if (all.d.empty()) at = p; was1 = &q;
            Near::Thing t; t.k = int(q.k); t.l = q.l; t.pack = int(N.pack.size()); t.always = q.stays; t.gate = q.stays && gate1[q.k] < L.gate; t.at = uint32_t(all.d.size()); t.size = uint32_t(o.d.size()); t.nv = o.nv; t.ni = o.ni; N.serves[q.k * 3 + size_t(q.l)] = int(N.thing.size()); N.thing.push_back(t); all.d.insert(all.d.end(), o.d.begin(), o.d.end()); corners += o.nv; tris[!q.stays] += o.ni / 3; }
        close(); for (size_t k = 0; k < R.pg.size(); k++) { const int32_t* s = &N.serves[k * 3]; int32_t as[3]; for (size_t l = 0; l < 3; l++) as[l] = was[k * 3 + l] ? s[size_t(use[k][l])] : -1; memcpy(&N.serves[k * 3], as, 12); auto& G = R.pg[k]; for (int l = 0; l < 3; l++) G.first[l] = G.count[l] = 0; }
        size_t old = 0; for (size_t x : was) old += x; fprintf(stderr, "cooked: things %.2f M triangles of %.2f, %zu versions in %zu packs, %.2f M of them stay, %.1fs\n", (tris[0] + tris[1]) * 1e-6, double(old) * 1e-6, N.thing.size(), N.pack.size(), tris[0] * 1e-6, nowSeconds() - t1);
        if (getenv("COOKLIST")) for (auto& T : N.thing) fprintf(stderr, "  %-28s %d %8u of %8zu%s\n", w.protos[size_t(T.k)].name.c_str(), T.l, T.ni / 3, was[size_t(T.k) * 3 + size_t(T.l)], T.always ? " stays" : "");
    }
    // most copies stand far from the gate, unseen from there, and follow when one is in; what drives, signals and seats, which others look for at the start, are there at once
    { gFar.assign(w.inst.size(), {}); size_t all = 0; for (size_t k = 0; k < w.inst.size(); k++) { const Proto& P = w.protos[k]; if (P.vehicle || P.name.rfind("sig_", 0) == 0 || P.name == "nyc_signal" || P.name.find("bench") != std::string::npos || P.name.find("chair") != std::string::npos) continue; auto& I = w.inst[k]; size_t n = 0; for (size_t j = 0; j < I.size(); j++) { if (std::hypot(I[j].p.x - Near::GATE[0], I[j].p.y - Near::GATE[1]) < L.gate + 60 || (j < gateSees[k].size() && gateSees[k][j])) I[n++] = I[j]; else gFar[k].push_back(I[j]); } I.resize(n); all += gFar[k].size(); R.group(k); } fprintf(stderr, "cooked: %zu copies follow later\n", all); }
}
#endif
