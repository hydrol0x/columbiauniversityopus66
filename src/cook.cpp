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
        if (out) for (size_t k = 0; k < m; k++) { Whole& o = w[k]; const Vtx& s = q[k]; for (int j = 0; j < 3; j++) o.p[j] = int32_t(std::lround((&s.p.x)[j] * steps)); o.uv[0] = int32_t(std::lround(s.u * uvSteps)); o.uv[1] = int32_t(std::lround(s.v * uvSteps)); memcpy(o.c, s.c, 4); memcpy(o.e, s.ex, 4); o.n = s.n; if (how == 2) { const vec3 a = unpackN(s.n); auto b = [](float f) { return uint32_t(uint8_t(int8_t(std::lround(f * 127)))); }; o.n = b(a.x) | b(a.y) << 8 | b(a.z) << 16 | (s.n >> 30) << 24; } }
        row(w.data(), m, sizeof(Whole)); if (out) continue; const float kp = 1 / steps, ku = 1 / uvSteps;
        for (size_t k = 0; k < m; k++) { const Whole& o = w[k]; Vtx& s = q[k]; s.p = {float(o.p[0]) * kp, float(o.p[1]) * kp, float(o.p[2]) * kp}; s.u = float(o.uv[0]) * ku; s.v = float(o.uv[1]) * ku; memcpy(s.c, o.c, 4); memcpy(s.ex, o.e, 4); s.n = o.n; if (how == 2) { auto b = [&](int j) { return float(int8_t(o.n >> (8 * j))); }; vec3 a{b(0), b(1), b(2)}; const float l = length(a); a = l > 0 ? a * (1 / l) : vec3{0, 0, 1}; s.n = (packN(a) & 0x3fffffffu) | (o.n >> 24) << 30; } } }
}
// Copies: all their floats in steps, too
void Ark::copies(std::vector<Inst>& v) {
    uint32_t n = uint32_t(v.size()); raw(&n, 4); if (!out) v.assign(n, {}); static const float K[8] = {2048, 2048, 2048, 4096, 4096, 4096, 2048, 8192}; std::vector<int32_t> w(size_t(std::min(n, 16384u)) * 10); for (uint32_t from = 0; from < n; from += 16384) { const uint32_t m = std::min(16384u, n - from);
        if (out) for (uint32_t k = 0; k < m; k++) { const Inst& s = v[from + k]; int32_t* o = &w[size_t(k) * 10]; for (int j = 0; j < 8; j++) o[j] = int32_t(std::lround(clampf((&s.p.x)[j], -2e5f, 2e5f) * K[j])); memcpy(o + 8, s.c, 8); }
        row(w.data(), m, 40); if (!out) for (uint32_t k = 0; k < m; k++) { Inst& s = v[from + k]; const int32_t* o = &w[size_t(k) * 10]; for (int j = 0; j < 8; j++) (&s.p.x)[j] = float(o[j]) / K[j]; memcpy(s.c, o + 8, 8); } }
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
static void worldArk(Ark& a, World& w) {
    uint32_t n = uint32_t(w.protos.size()); a(n); if (!a.out) { w.protos.resize(n); w.inst.resize(n); } for (uint32_t k = 0; k < n; k++) { protoArk(a, w.protos[k]); if (!a.out) w.protoId[w.protos[k].name] = int(k); }
    // all copies in one row, so that they pack well
    std::vector<uint32_t> many; std::vector<Inst> all; if (a.out) for (auto& v : w.inst) { many.push_back(uint32_t(v.size())); all.insert(all.end(), v.begin(), v.end()); } a(many); a.copies(all); if (!a.out && many.size() == n) { size_t at = 0; for (uint32_t k = 0; k < n && at + many[k] <= all.size(); k++) { w.inst[k].assign(all.begin() + std::ptrdiff_t(at), all.begin() + std::ptrdiff_t(at + many[k])); at += many[k]; } }
    a(w.lights, w.mirrorTree, w.stairR, w.cityRadius, w.gAll); for (auto* g : {&w.terrain.nearG, &w.terrain.farG, &w.terrain.parkG, &w.terrain.parkM}) a(g->x0, g->y0, g->st, g->w, g->h, g->z);
    { std::vector<uint16_t> c; std::vector<int> l; if (a.out) for (auto& q : w.gIdx) { c.push_back(uint16_t(q.size())); l.insert(l.end(), q.begin(), q.end()); } a(c, l); if (!a.out) { w.gIdx.assign(c.size(), {}); size_t at = 0; for (size_t k = 0; k < c.size() && at + c[k] <= l.size(); k++) { if (c[k]) w.gIdx[k].assign(l.begin() + std::ptrdiff_t(at), l.begin() + std::ptrdiff_t(at + c[k])); at += c[k]; } } }
    if (a.out && getenv("COOKLIST")) fprintf(stderr, "    copies, ground index %.2f MB\n", double(a.d.size()) * 1e-6);
    // trees and ground for the leaves that fall (seasons.cpp): only where they lie
    std::vector<vec4> t; std::vector<std::string> s; std::vector<uint16_t> of; if (a.out) { std::map<std::string, uint16_t> id; for (auto& q : w.trees) { auto it = id.find(q.species); if (it == id.end()) { it = id.emplace(q.species, uint16_t(s.size())).first; s.push_back(q.species); } t.push_back({q.p.x, q.p.y, q.p.z, q.dbh}); of.push_back(it->second); } }
    a(t, s, of); if (!a.out) for (size_t k = 0; k < t.size() && k < of.size(); k++) w.trees.push_back({{t[k].x, t[k].y, t[k].z}, t[k].w, of[k] < s.size() ? s[of[k]] : std::string()});
    std::map<std::string, std::vector<SurfTri>> g; if (a.out) for (const char* q : {"lawn", "ivy", "mulch", "leafbed", "litter", "brick", "hex", "courtbrick", "plazabrick", "paver"}) if (auto it = w.ground.find(q); it != w.ground.end()) for (auto& v : it->second) if (std::max({v.a.x, v.b.x, v.c.x}) > -190 && std::min({v.a.x, v.b.x, v.c.x}) < 214 && std::max({v.a.y, v.b.y, v.c.y}) > -330 && std::min({v.a.y, v.b.y, v.c.y}) < 330) g[q].push_back(v);
    a(g); if (!a.out) w.ground.swap(g);
}
// What one bumps into: corners once, triangles in the order of the leaves, and of the tree only its shape; the boxes are worked out again from the foot upwards, for every node stands before its children.
void walkArk(Ark& a, Bvh& b, float steps) {
    std::vector<int32_t> p; std::vector<float> f; std::vector<uint32_t> i, first; std::vector<uint8_t> id, count; a(steps); if (a.out) {
        struct Key { size_t operator()(const std::array<int32_t, 3>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u); } }; std::unordered_map<std::array<int32_t, 3>, uint32_t, Key> at; at.reserve(b.tris.size());
        for (auto& t : b.tris) { for (vec3 q : {t.a, t.a + t.e1, t.a + t.e2}) { std::array<int32_t, 3> k; if (steps > 0) k = {int32_t(std::lround(q.x * steps)), int32_t(std::lround(q.y * steps)), int32_t(std::lround(q.z * steps))}; else memcpy(&k[0], &q, 12); auto r = at.emplace(k, uint32_t(p.size() / 3)); if (r.second) p.insert(p.end(), k.begin(), k.end()); i.push_back(r.first->second); } id.push_back(uint8_t(t.id)); } for (auto& n : b.nodes) first.push_back(n.first), count.push_back(uint8_t(n.count)); }
    uint32_t n = uint32_t(p.size() / 3); a(n); if (!a.out) p.resize(size_t(n) * 3); a.row(p.data(), n, 12); a.triangles(i); a(id, first, count); if (a.out || !a.good || i.size() != id.size() * 3 || first.size() != count.size()) { a.good &= a.out; return; }
    auto at = [&](uint32_t k) { vec3 q; if (steps > 0) q = {float(p[size_t(k) * 3]) / steps, float(p[size_t(k) * 3 + 1]) / steps, float(p[size_t(k) * 3 + 2]) / steps}; else memcpy(&q, &p[size_t(k) * 3], 12); return q; }; std::vector<Bvh::Tri>(id.size()).swap(b.tris); std::vector<Bvh::Node>(first.size()).swap(b.nodes);
    for (size_t k = 0; k < id.size(); k++) { const vec3 q = at(i[k * 3]); b.tris[k] = {q, at(i[k * 3 + 1]) - q, at(i[k * 3 + 2]) - q, id[k]}; }
    for (size_t k = first.size(); k-- > 0;) { auto& o = b.nodes[k]; o.first = first[k]; o.count = count[k]; o.lo = {1e30f, 1e30f, 1e30f}; o.hi = {-1e30f, -1e30f, -1e30f}; if (o.count) for (uint32_t t = o.first; t < o.first + o.count && t < b.tris.size(); t++) { const auto& s = b.tris[t]; for (vec3 q : {s.a, s.a + s.e1, s.a + s.e2}) o.lo = vmin(o.lo, q), o.hi = vmax(o.hi, q); } else for (uint32_t j = o.first; j < o.first + 2 && j < b.nodes.size(); j++) o.lo = vmin(o.lo, b.nodes[j].lo), o.hi = vmax(o.hi, b.nodes[j].hi); }
}
enum { STILL_V, STILL_E, STILL_I, THING_V, THING_I, GLASS_V, GLASS_I, STAIN_V, STAIN_I, KINDS };
static const char* kBig[KINDS] = {"still_v", "still_e", "still_i", "thing_v", "thing_i", "glass_v", "glass_i", "stain_v", "stain_i"}; static bool isIndex(int k) { return k == STILL_I || k == THING_I || k == GLASS_I || k == STAIN_I; }
void vtxLayout(); void copyLayout();      // render.cpp
static Bvh gWalk;      // what one bumps into, made light, while a tier is written
static std::vector<uint8_t> gData[KINDS];      // while writing: the meshes as they are to be written; while reading: the nodes and triangles one walks on
int Cook::blocks() const { return big.empty() ? 1 : OWN + int(slice.size()); }
std::string Cook::name(int k) const { static const char* N[OWN] = {"world", "walk", "life", "maps", "chapel", "people"}; char b[40]; if (k < OWN) return N[k]; const Slice& s = slice[size_t(k - OWN)]; int at = k - OWN; while (at > 0 && slice[size_t(at) - 1].big == s.big) at--; snprintf(b, sizeof b, "%s%03d", kBig[big[size_t(s.big)].what], int(k - OWN - at)); return b; }
void Cook::cut() { slice.clear(); for (size_t k = 0; k < big.size(); k++) { const uint64_t step = (uint64_t(4) << 20) / uint64_t(big[k].size) / 48 * 48; for (uint64_t f = 0; f < big[k].n; f += step) slice.push_back({int(k), f, std::min(step, big[k].n - f)}); } }      // of four megabytes; whole triangles
void Cook::block(Ark& a, int k) {
    Renderer& R = r; a.tier = tier; size_t was = 0; static const bool tell = getenv("COOKLIST") != nullptr; auto say = [&](const char* s) { if (tell && a.out) fprintf(stderr, "    %-14s %8.2f MB\n", s, double(a.d.size() - was) * 1e-6), was = a.d.size(); };      // COOKLIST=1: how much each of them takes
    if (k == 0) {
        uint32_t mark = 0x4B4F4F43, version = 1; a(mark, version, tier, big); if (mark != 0x4B4F4F43 || version != 1) { a.good = false; return; } if (!a.out) cut();
        worldArk(a, w); say("world"); if (!a.out) R.world = &w; indoorsArk(a); say("indoors"); a(coldTrees()); roomsArk(a); say("rooms");
        uint32_t n = uint32_t(R.pg.size()); a(n); if (!a.out) R.pg.resize(n); for (auto& g : R.pg) a(g.first, g.count, g.lo, g.hi, g.r, g.R, g.A); a(R.kindP, R.chunks, R.cells, R.parts, R.nGlass, R.nStain, R.F.grid); say("runs, groups");
        a(R.occ.h, R.occ.land); if (!a.out) R.occ.hz.assign(size_t(720) * Occluder::RINGS, -1e9f); say("occluder");
        return; }
    if (k == 1) { walkArk(a, a.out && tier < 3 ? gWalk : me.col, tier > 2 ? 0 : 1024.f); return; }
    if (k == 2) { trafficArk(a); say("traffic"); birdsArk(a, w, me.col); say("birds"); soundArk(a, w, me.col); say("sound"); stringsArk(a); say("strings"); fountainsArk(a); sprigArk(a); say("sprigs"); a.rounded(R.canopy.crowns, 0); uint32_t n = uint32_t(R.canopy.forms.size()); a(n); if (!a.out) { R.canopy.forms.resize(n); R.canopy.world = &w; } for (auto& f : R.canopy.forms) a.rounded(f, tier > 2 ? 0 : 64); say("canopy"); return; }
    if (k == 3) {
        a.texture(GL_TEXTURE_2D, R.texGz); say("texGz"); a.texture(GL_TEXTURE_2D, R.texEdge); say("texEdge"); a.texture(GL_TEXTURE_2D, R.texSilt); say("texSilt"); a.texture(GL_TEXTURE_2D, R.texMarks); say("texMarks"); a.texture(GL_TEXTURE_2D, R.texHgt); say("texHgt"); a.texture(GL_TEXTURE_2D, R.texWallC); say("texWallC"); a.texture(GL_TEXTURE_2D, R.texRoofC); say("texRoofC"); a.texture(GL_TEXTURE_2D, R.texLights); say("texLights"); a.texture(GL_TEXTURE_2D, R.texLG); say("texLG"); if (tier) { for (int q = 0; q < (tier > 2 ? 3 : 2); q++) a.texture(GL_TEXTURE_2D, R.texEd[q]); if (tier < 3) edgesArk(a, R.texEd[2]); say("edges"); } a.texture(GL_TEXTURE_2D, R.falls.ground); say("ground"); a.texture(GL_TEXTURE_2D, R.falls.thick); say("thick");
        const vec4 br = R.brR; if (a.out && !tier) R.brR.z = 0;      /* telephones do without the dirt along the borders: twenty megabytes, and a search at every pixel */ a(R.gzR, R.edR, R.mirR, R.slR, R.mkR, R.brR); if (a.out) R.brR = br;
        auto& T = R.turf; if (!a.out) { glGenVertexArrays(1, &T.vao); glGenBuffers(1, &T.dyn); glBindVertexArray(T.vao); } a.texture(GL_TEXTURE_2D, T.map); a(T.r, T.first, T.count); { auto patch = T.patch; if (a.out && tier < 3) for (auto& p : patch) p.z = std::round(p.z * 256) / 256; a(patch); if (!a.out) T.patch.swap(patch); } a(T.block, T.on); a.buffer(GL_ARRAY_BUFFER, T.vbo, 12); a.buffer(GL_ELEMENT_ARRAY_BUFFER, T.ibo, 4); if (!a.out) R.grassLayout(); say("turf");
        auto& C = R.cover; if (!a.out) { glGenVertexArrays(1, &C.vao); glGenBuffers(1, &C.dyn); glBindVertexArray(C.vao); } a.texture(GL_TEXTURE_2D_ARRAY, C.tex); a(C.first, C.count, C.patch, C.block); a.buffer(GL_ARRAY_BUFFER, C.vbo, 24); a.buffer(GL_ELEMENT_ARRAY_BUFFER, C.ibo, 4); if (!a.out) R.coverLayout(); say("cover");
        {   auto g = R.print.g; std::vector<Ink> ink;      // letters: a quarter of a millimetre is enough for them, and those that no eye comes near enough to read stay at home
#ifndef __EMSCRIPTEN__
            if (a.out) { ink.resize(bytesOf(R.print.vbo) / sizeof(Ink)); bytesFrom(R.print.vbo, ink.data(), ink.size() * sizeof(Ink)); for (auto& q : ink) { auto to = [](vec3& v, float k) { v = {std::round(v.x * k) / k, std::round(v.y * k) / k, std::round(v.z * k) / k}; }; to(q.o, 4096); to(q.r, 8192); to(q.u, 8192); q.far = std::round(q.far * 8) / 8; } if (tier < 3) readable(ink, g); }
#endif
            a(g); if (!a.out) { R.print.g = g; glBindVertexArray(0); } a.buffer(GL_ARRAY_BUFFER, R.print.vbo, sizeof(Ink), a.out ? ink.data() : nullptr, ink.size()); } say("print");
        skylineArk(a); say("skyline"); glBindVertexArray(0); return; }
    if (k == 4) { chapel::ark(a); return; } if (k == 5) { personArk(a); return; }
    if (size_t(k - OWN) >= slice.size()) { a.good = false; return; } const Slice& s = slice[size_t(k - OWN)]; const Big& b = big[size_t(s.big)]; const size_t z = size_t(b.size), n = size_t(s.n); std::vector<uint8_t> t; uint8_t* q;
    if (a.out && !gData[b.what].empty()) q = &gData[b.what][size_t(s.from) * z];
#ifndef __EMSCRIPTEN__
    else if (a.out) { t.resize(n * z); q = t.data(); glBindBuffer(GL_COPY_READ_BUFFER, b.from); glGetBufferSubData(GL_COPY_READ_BUFFER, GLintptr(s.from * b.size), GLsizeiptr(n * z), q); }
#endif
    else { t.resize(n * z); q = t.data(); }
    if (isIndex(b.what)) a.index((uint32_t*)q, n); else if (b.what == STILL_V || b.what == THING_V || b.what == GLASS_V || b.what == STAIN_V) a.corners((Vtx*)q, n, tier > 2 ? 0 : b.what == THING_V ? 4096 : 2048, tier > 2 ? 0 : 4096, tier == 2); else a.row(q, n, z);
    if (a.out || !a.good) return;
    if (id.size() < big.size()) id.resize(big.size(), 0); glBindVertexArray(0); glBindBuffer(GL_ARRAY_BUFFER, 0); const GLenum to = isIndex(b.what) ? GL_ELEMENT_ARRAY_BUFFER : GL_ARRAY_BUFFER; if (!s.from) { glGenBuffers(1, &id[size_t(s.big)]); glBindBuffer(to, id[size_t(s.big)]); glBufferData(to, GLsizeiptr(b.n * b.size), nullptr, GL_STATIC_DRAW); }
    glBindBuffer(to, id[size_t(s.big)]); glBufferSubData(to, GLintptr(s.from * b.size), GLsizeiptr(n * z), q); if (k + 1 < blocks()) return;
    // all there: the vertex arrays that look into them
    GLuint of[KINDS] = {}; for (size_t j = 0; j < big.size(); j++) of[big[j].what] = id[j]; R.vboS = of[STILL_V]; R.iboS = of[STILL_I]; R.vboP = of[THING_V]; R.iboP = of[THING_I]; glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, 0);
    glGenVertexArrays(1, &R.vaoS); glBindVertexArray(R.vaoS); glBindBuffer(GL_ARRAY_BUFFER, R.vboS); vtxLayout(); if (of[STILL_E]) { glBindBuffer(GL_ARRAY_BUFFER, of[STILL_E]); glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_SHORT, 1, 8, (void*)0); } else glVertexAttrib4f(5, 0, 0, 0, 0); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, R.iboS);
    glGenVertexArrays(1, &R.vaoP); glBindVertexArray(R.vaoP); glBindBuffer(GL_ARRAY_BUFFER, R.vboP); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, R.iboP); glGenBuffers(1, &R.dyn); for (GLuint j = 5; j < 9; j++) { glEnableVertexAttribArray(j); glVertexAttribDivisor(j, 1); }
    if (R.nGlass) { glGenVertexArrays(1, &R.vaoG); glBindVertexArray(R.vaoG); glBindBuffer(GL_ARRAY_BUFFER, of[GLASS_V]); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, of[GLASS_I]); } if (R.nStain) { glGenVertexArrays(1, &R.vaoSt); glBindVertexArray(R.vaoSt); glBindBuffer(GL_ARRAY_BUFFER, of[STAIN_V]); vtxLayout(); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, of[STAIN_I]); } glBindVertexArray(0);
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
    if (step("Preparing the light", "")) { R.turf.p = R.build("grass.vert", "grass.frag"); R.cover.p = R.build("cover.vert", "cover.frag"); } if (step("Setting the signs", "assets/type/*")) R.printPictures();
    if (step("Opening the view", "cooked/seen*")) Sight::load(R, cookedDir() + "seen.blk");      // a star: what a tier does not have is not waited for
    if (step("Opening the view", "cooked/far*")) Distant::load(R, cookedDir() + "far.blk");
    if (step("Opening the view", "cooked/plants*")) Plants::load(R, cookedDir() + "plants.blk");
    if (step("Waking the people", "assets/person/*")) R.loadPeople(); if (step("Waking the birds", "assets/birds/*,assets/dogs/*")) { birdsLoad(R); dogsLoad(R); } if (step("Waking the birds", "")) aloftLoad(R); if (step("Hanging the leaves", "assets/world/sprigs.bin")) R.loadSprigs(); if (step("Laying the paving", "assets/light/open.pak")) { R.loadOpenMap(); std::vector<uint8_t>().swap(R.openData); }
    for (int j = 0, m = R.materials(-1); j < m; j++) if (n++ == k) { if (words) *words = "Weathering brick and stone"; R.materials(j, needs); }
    return n;
}
// ---- on disk -----------------------------------------------------------------------------------------------------------------------------------------
bool cookRead(World& w, Player& me, Renderer& r, const std::string& dir) { cookedDir() = dir + "/";
    Cook c{w, me, r}; r.split = false; for (int k = 0; k < c.blocks(); k++) { Ark a; a.out = false; if (!readFile(dir + "/" + c.name(k) + ".blk", a.d)) { fprintf(stderr, "%s/%s.blk is missing\n", dir.c_str(), c.name(k).c_str()); return false; } c.block(a, k); if (!a.good) { fprintf(stderr, "%s/%s.blk is damaged\n", dir.c_str(), c.name(k).c_str()); return false; } }
    me.start(w); for (int k = 0, n = c.rest(-1); k < n; k++) c.rest(k); return glWell("reading the cooked world");
}
#ifndef __EMSCRIPTEN__
#include <filesystem>
static int writeOne(World& w, Player& me, Renderer& r, const std::string& dir, int tier) {
    std::error_code ec; std::filesystem::create_directories(dir, ec); for (auto& f : std::filesystem::directory_iterator(dir, ec)) if (f.path().extension() == ".blk") std::filesystem::remove(f.path(), ec);
    for (auto& d : gData) d.clear(); Cook c{w, me, r}; c.tier = tier; c.prepare(); c.cut(); double all = 0; std::map<std::string, double> of; for (int k = 0; k < c.blocks(); k++) { Ark a; a.tier = tier; c.block(a, k); if (!a.good) return 1; const std::string n = c.name(k); FILE* f = fopen((dir + "/" + n + ".blk").c_str(), "wb"); if (!f || fwrite(a.d.data(), 1, a.d.size(), f) != a.d.size() || fclose(f)) { fprintf(stderr, "%s could not be written\n", n.c_str()); return 1; } all += double(a.d.size()); of[k < Cook::OWN ? n : n.substr(0, n.size() - 3)] += double(a.d.size()); }
    for (auto& q : of) fprintf(stderr, "cooked: %-8s %7.2f MB\n", q.first.c_str(), q.second * 1e-6); for (auto& b : c.big) fprintf(stderr, "cooked: %-8s %7.2f MB on the card (%llu of %d bytes)\n", kBig[b.what], double(b.n) * b.size * 1e-6, (unsigned long long)b.n, b.size); fprintf(stderr, "cooked for tier %d: %d blocks, %.1f MB before they are packed\n", tier, c.blocks(), all * 1e-6); return 0;
}
// tiers: digits, one folder for each ("DIR0", "DIR1"); 3 is the world as it is, to cook the others from without building it again (--cooked DIR3 --cook DIR 012)
int cookWrite(World& w, Player& me, Renderer& r, const std::string& dir, const std::string& tiers) { return Cook{w, me, r}.several(dir, tiers); }
int Cook::several(const std::string& dir, const std::string& tiers) {
    for (char t : tiers) { if (t < '0' || t > '3') continue; const auto chunks = r.chunks; const auto cells = r.cells; const auto parts = r.parts; const auto pg = r.pg; const auto inst = w.inst; const std::string to = dir + t; if (writeOne(w, me, r, to, t - '0')) return 1; r.chunks = chunks; r.cells = cells; r.parts = parts; r.pg = pg; w.inst = inst; giveBack(); }
    return 0;
}
// ---- made lighter ------------------------------------------------------------------------------------------------------------------------------------
namespace {
struct Seen { GLenum t; void* p; Seen(GLenum t, GLuint b, size_t n) : t(t) { glBindBuffer(t, b); p = n ? glMapBufferRange(t, 0, GLsizeiptr(n), GL_MAP_READ_BIT) : nullptr; } ~Seen() { if (p) { glUnmapBuffer(t); } } };      // a buffer of the card, looked into
GLuint behind(GLuint vao, GLuint attrib) { GLint q = 0; glBindVertexArray(vao); if (attrib == ~0u) glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &q); else glGetVertexAttribiv(attrib, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &q); glBindVertexArray(0); return GLuint(q); }
template <class T> void put(std::vector<uint8_t>& to, const T* p, size_t n) { to.insert(to.end(), (const uint8_t*)p, (const uint8_t*)(p + n)); }
}
namespace {
// How much less a tier gets. move: metres by which a surface may lie elsewhere than it should right before one's eyes; far: how much more for every metre between it and the nearest place where one can stand; crumb: loose pieces
// smaller than so many of these moves go; thing: the same as move for the versions of a thing, most: triangles they may have; range: Renderer::instRange of the tier; few: of the crumbs strewn on the ground this share
struct Lean { float move, far, crumb, fold /* corners closer than so many moves become one */; bool corners, seen; float thing[3]; uint32_t most[3]; float range, few; };
const Lean kLean[3] = {{.028f, .0036f, 2.4f, 1.f, false, true, {.0100f, .030f, .080f}, {5000, 1800, 600}, .6f, .12f}, {.010f, .0013f, 2.2f, .9f, true, true, {.0040f, .014f, .045f}, {16000, 5000, 1600}, .8f, .5f}, {.005f, .0005f, 1.5f, .8f, true, false, {.0020f, .008f, .025f}, {60000, 18000, 5000}, 1.f, 1.f}};
// Where one can stand, every two metres, and from it: how near an eye can come to a place.
struct Stands {
    static constexpr float X0 = -660, Y0 = -780, S = 2; static const int W = 660, H = 910; std::vector<float> z; std::vector<int> from; std::vector<int> all;
    explicit Stands(const World& w, const Bvh& col) : z(size_t(W) * H, -1e9f), from(size_t(W) * H, -1) {
        parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { const float x = X0 + (i + .5f) * S, y = Y0 + (j + .5f) * S, g = std::max(w.groundZ(x, y), w.streetZ(x, y)); if (std::fabs(x) > 640 || y < -760 || y > 1004) continue; Bvh::Hit h; float at = g; if (col.trace({x, y, g + 2.2f}, {0, 0, -1}, 5, h)) at = g + 2.2f - h.t; if (roomAt({x, y, at})) continue; if (col.occluded({x, y, at + .4f}, {0, 0, 1}, 1.1f)) continue; z[size_t(j) * W + i] = at; } });
        std::vector<int> q; for (int k = 0; k < W * H; k++) if (z[size_t(k)] > -1e8f) from[size_t(k)] = k, q.push_back(k); all = q;
        for (size_t s = 0; s < q.size(); s++) { const int k = q[s], x = k % W, y = k / W; for (int d = 0; d < 8; d++) { static const int DX[8] = {1, -1, 0, 0, 1, 1, -1, -1}, DY[8] = {0, 0, 1, -1, 1, -1, 1, -1}; const int a = x + DX[d], b = y + DY[d]; if (a < 0 || b < 0 || a >= W || b >= H) continue; int& f = from[size_t(b) * W + size_t(a)]; if (f < 0) f = from[size_t(k)], q.push_back(b * W + a); } } }
    vec3 eye(int k) const { return {X0 + (float(k % W) + .5f) * S, Y0 + (float(k / W) + .5f) * S, z[size_t(k)] + 1.7f}; }
    float near(vec3 p) const { const int i = std::clamp(int((p.x - X0) / S), 0, W - 1), j = std::clamp(int((p.y - Y0) / S), 0, H - 1), f = from[size_t(j) * W + size_t(i)]; if (f < 0) return 0; const vec3 e = eye(f); const float dx = std::max(0.f, std::fabs(p.x - e.x) - S), dy = std::max(0.f, std::fabs(p.y - e.y) - S), dz = std::max(0.f, std::fabs(p.z - e.z) - 2.2f); return std::sqrt(dx * dx + dy * dy + dz * dz); }      // the camera behind the shoulder may hang two metres higher
    // Is p to be seen from anywhere? Looks back at places all round, near ones and far ones
    bool seen(const Bvh& col, vec3 p, vec3 n, Rng& g, int tries) const {
        for (int t = 0; t < tries; t++) { static const float R[6] = {9, 24, 55, 110, 220, 420}; const float a = g.f() * 6.2832f, r = R[t % 6] * std::sqrt(.02f + .98f * g.f()); const int i = int((p.x + r * std::cos(a) - X0) / S), j = int((p.y + r * std::sin(a) - Y0) / S); if (i < 0 || j < 0 || i >= W || j >= H) continue; const int f = from[size_t(j) * W + size_t(i)]; if (f < 0) continue; vec3 e = eye(f); e.z += g.f() * 1.5f - .3f; vec3 d = e - p; float L = length(d); if (L < .3f) return true; d = d * (1 / L); vec3 o = p + n * (dot(n, d) > 0 ? .03f : -.03f); L -= .05f;
            for (int k = 0; k < 6; k++) { Bvh::Hit h; if (!col.trace(o, d, L, h)) return true; if (h.id != 255 && h.id != M_GLASS && h.id != M_IRON && h.id != M_LEAF) break; o = o + d * (h.t + .01f); L -= h.t + .01f; if (L <= 0) return true; } }      // through what nobody sees, glass and railings
        return false; }
};
// Which triangles of the still world can be seen from the ground at all: what nobody sees, roofs, backs of parapets, walls between walls, need not travel. Asked once for each group of neighbours, all the more often the larger it is.
std::vector<uint8_t> visible(const Stands& S, const Bvh& col, const Vtx* V, const uint32_t* I, size_t nt) {
    const double t0 = nowSeconds(); std::vector<uint8_t> on(nt, 1); std::atomic<size_t> gone{0}; const size_t B = 8; parallelFor(int((nt + B - 1) / B), [&](int b) {
        Rng g(uint64_t(b) * 2654435761u + 7); const size_t a = size_t(b) * B, e = std::min(nt, a + B); for (size_t t = a; t < e; t++) { const vec3 p = V[I[t * 3]].p, q = V[I[t * 3 + 1]].p, r = V[I[t * 3 + 2]].p; const vec3 m = (p + q + r) * (1 / 3.f); if (std::fabs(m.x) > 640 || m.y < -760 || m.y > 1004) continue; const vec3 n0 = cross(q - p, r - p); const float area = length(n0) * .5f; if (area < 1e-9f) { on[t] = 0; continue; } const vec3 n = n0 * (.5f / area); const int spots = std::min(40, 1 + int(area * .5f)); bool ok = false;
            for (int k = 0; k < spots && !ok; k++) { float u = g.f(), v = g.f(); if (u + v > 1) u = 1 - u, v = 1 - v; u = .04f + u * .88f; v = .04f + v * .88f; ok = S.seen(col, k ? p + (q - p) * u + (r - p) * v : m, n, g, spots > 6 ? 12 : 36); } if (!ok) on[t] = 0, gone++; } }, 64);
    fprintf(stderr, "cooked: %zu of %zu triangles of the still world are seen from nowhere on the ground, %.1fs\n", gone.load(), nt, nowSeconds() - t0); return on;
}
std::unique_ptr<Stands> gStands; std::vector<uint8_t> gOn;
// Corners that look the same become one, triangles that say little are left out. at: where the corners stand; w: what a unit of each value besides the place is worth in metres
struct Shape { std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; };
struct Worth { float n = 0, uv = 0, c = 0, ex = 0, e = 0; };
void weld(Shape& s) {
    if (s.i.empty()) return; std::vector<uint32_t> map(s.v.size()); meshopt_Stream st[2] = {{s.v.data(), sizeof(Vtx), sizeof(Vtx)}, {s.e.data(), 8, 8}}; const size_t n = meshopt_generateVertexRemapMulti(map.data(), s.i.data(), s.i.size(), s.v.size(), st, s.e.empty() ? 1 : 2);
    meshopt_remapIndexBuffer(s.i.data(), s.i.data(), s.i.size(), map.data()); std::vector<Vtx> v(n); meshopt_remapVertexBuffer(v.data(), s.v.data(), s.v.size(), sizeof(Vtx), map.data()); s.v.swap(v); if (!s.e.empty()) { std::vector<uint64_t> e(n); meshopt_remapVertexBuffer(e.data(), s.e.data(), map.size(), 8, map.data()); s.e.swap(e); } }
void fetch(Shape& s) {      // corners in the order in which they are first asked for; those that nobody asks for go
    std::vector<uint32_t> map(s.v.size()); const size_t n = meshopt_optimizeVertexFetchRemap(map.data(), s.i.data(), s.i.size(), s.v.size()); meshopt_remapIndexBuffer(s.i.data(), s.i.data(), s.i.size(), map.data()); std::vector<Vtx> v(n); meshopt_remapVertexBuffer(v.data(), s.v.data(), s.v.size(), sizeof(Vtx), map.data()); s.v.swap(v); if (!s.e.empty()) { std::vector<uint64_t> e(n); meshopt_remapVertexBuffer(e.data(), s.e.data(), map.size(), 8, map.data()); s.e.swap(e); } }
std::vector<float> values(const Shape& s) {      // fifteen for each corner: slope, picture, colour, spare bytes, sides
    std::vector<float> a(s.v.size() * 15, 0); for (size_t k = 0; k < s.v.size(); k++) { const Vtx& q = s.v[k]; float* o = &a[k * 15]; const vec3 n = unpackN(q.n); o[0] = n.x; o[1] = n.y; o[2] = n.z; o[3] = q.u; o[4] = q.v; for (int j = 0; j < 3; j++) o[5 + j] = q.c[j] / 255.f; for (int j = 0; j < 4; j++) o[8 + j] = q.ex[j] / 255.f; if (!s.e.empty()) for (int j = 0; j < 3; j++) { const uint32_t c = uint32_t(s.e[k] >> (16 * j)) & 65535, d = c & 32767; o[12 + j] = d == 0 ? 0.f : std::min(1.f, .001f * std::exp2((float(d) - 2) / 2000.f)); } } return a; }
size_t lighter(const Shape& s, const std::vector<vec3>& at, const std::vector<float>& val, const Worth& w, const uint32_t* from, size_t n, uint32_t* to, float move, float crumb, const uint8_t* lock, bool across) {      // across: also over seams where slope, picture or colour jump
    if (n < 12 || move <= 0) { memcpy(to, from, n * 4); return n; } const float W[15] = {w.n, w.n, w.n, w.uv, w.uv, w.c, w.c, w.c, w.ex, w.ex, w.ex, w.ex, w.e, w.e, w.e}; size_t m = meshopt_simplifyWithAttributes(to, from, n, &at[0].x, at.size(), 12, val.data(), 60, W, s.e.empty() ? 12 : 15, lock, 0, move, (across ? meshopt_SimplifyPermissive : 0) | meshopt_SimplifySparse | meshopt_SimplifyErrorAbsolute, nullptr);
    if (crumb > 0 && m) { std::vector<uint32_t> t(to, to + m); m = meshopt_simplifyPrune(to, t.data(), m, &at[0].x, at.size(), 12, crumb / meshopt_simplifyScale(&at[0].x, at.size(), 12)); } return m; }
}
namespace {
// Corners that lie closer together than `near` become one, the one that counts most (it bears the longest side) keeps its place: a moulding of eight steps, each lower than a pixel, folds into one face, and nothing opens, because
// all that met before still meets. Slope and colour of each face stay as they were. Loose bars thinner than that would vanish and are left alone. p: places, moved here; same: only corners of the same number may join; hold: corners
// that stay. Triangles that have lost their area go.
void fold(std::vector<vec3>& p, std::vector<uint32_t>& i, size_t from, size_t to, float near, const std::vector<uint8_t>* hold, const std::vector<uint32_t>* same = nullptr) {
    if (near <= 0 || to - from < 12) return; struct Key { size_t operator()(const std::array<int32_t, 4>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u ^ uint32_t(q[3]) * 2654435761u); } };
    std::unordered_map<std::array<int32_t, 4>, uint32_t, Key> id; std::vector<uint32_t> who(p.size(), ~0u), spot; std::vector<float> worth; std::vector<uint8_t> held; id.reserve((to - from) / 2);
    for (size_t k = from; k < to; k++) { const uint32_t v = i[k]; if (who[v] != ~0u) continue; auto r = id.emplace(std::array<int32_t, 4>{int32_t(std::lround(p[v].x * 2048)), int32_t(std::lround(p[v].y * 2048)), int32_t(std::lround(p[v].z * 2048)), same ? int32_t((*same)[v]) : 0}, uint32_t(spot.size())); if (r.second) spot.push_back(v), worth.push_back(0), held.push_back(0); who[v] = r.first->second; if (hold && (*hold)[v] & meshopt_SimplifyVertex_Lock) held[who[v]] = 1; }
    const size_t n = spot.size(); std::vector<uint32_t> up(n); for (size_t k = 0; k < n; k++) up[k] = uint32_t(k); auto root = [&](uint32_t x) { while (up[x] != x) x = up[x] = up[up[x]]; return x; };
    for (size_t k = from; k < to; k += 3) for (int e = 0; e < 3; e++) { const uint32_t a = who[i[k + size_t(e)]], b = who[i[k + size_t((e + 1) % 3)]]; const float l = length(p[spot[a]] - p[spot[b]]); worth[a] = std::max(worth[a], l); worth[b] = std::max(worth[b], l); const uint32_t x = root(a), y = root(b); if (x != y) up[y] = x; }
    { std::vector<vec3> lo(n, vec3{1e9f, 1e9f, 1e9f}), hi(n, vec3{-1e9f, -1e9f, -1e9f}); for (size_t k = 0; k < n; k++) { const uint32_t r = root(uint32_t(k)); lo[r] = vmin(lo[r], p[spot[k]]); hi[r] = vmax(hi[r], p[spot[k]]); } for (size_t k = 0; k < n; k++) { const vec3 e = hi[root(uint32_t(k))] - lo[root(uint32_t(k))]; float s[3] = {e.x, e.y, e.z}; std::sort(s, s + 3); if (s[2] > 6 * near && s[1] < 1.6f * near) held[k] = 2; } }
    std::vector<uint32_t> o(n); for (size_t k = 0; k < n; k++) o[k] = uint32_t(k); std::sort(o.begin(), o.end(), [&](uint32_t a, uint32_t b) { return held[a] != held[b] ? held[a] > held[b] : worth[a] != worth[b] ? worth[a] > worth[b] : a < b; });
    std::unordered_map<std::array<int32_t, 4>, std::vector<uint32_t>, Key> box; auto cell = [&](vec3 q, int32_t s, int x, int y, int z) { return std::array<int32_t, 4>{int32_t(std::floor(q.x / near)) + x, int32_t(std::floor(q.y / near)) + y, int32_t(std::floor(q.z / near)) + z, s}; }; std::vector<uint32_t> rep(n);      // those that stay, by boxes as wide as `near`
    for (uint32_t a : o) { const vec3 q = p[spot[a]]; const int32_t s = same ? int32_t((*same)[spot[a]]) : 0; rep[a] = a; if (!held[a]) { float best = near * near; for (int z = -1; z < 2; z++) for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { auto f = box.find(cell(q, s, x, y, z)); if (f == box.end()) continue; for (uint32_t b : f->second) { const vec3 d = p[spot[b]] - q; const float l = dot(d, d); if (l < best && held[b] != 2) best = l, rep[a] = b; } } } if (rep[a] == a) box[cell(q, s, 0, 0, 0)].push_back(a); }
    std::vector<vec3> at(n); for (size_t k = 0; k < n; k++) at[k] = p[spot[rep[k]]]; for (size_t v = 0; v < who.size(); v++) if (who[v] != ~0u) p[v] = at[who[v]];
    for (size_t k = from; k < to; k += 3) { const uint32_t a = rep[who[i[k]]], b = rep[who[i[k + 1]]], c = rep[who[i[k + 2]]]; if (a == b || b == c || a == c) i[k] = i[k + 1] = i[k + 2] = ~0u; }      // the caller takes them out
}
}
// What one bumps into, as light as it can be without anybody noticing: floors and steps to a centimetre or two, walls and furniture a little coarser, cars, hedges and cloth to a hand's breadth; higher than a man reaches,
// where only the camera, birds and sounds ask for it, coarse. What stands where nobody can look at it, inside walls and under floors, nobody can touch either.
static void lightWalk(const World& w, const Bvh& b, int tier) {
    static std::vector<uint8_t> on; if (on.empty()) { const double t0 = nowSeconds(); on.assign(b.tris.size(), 1); std::atomic<size_t> gone{0}; parallelFor(int((b.tris.size() + 1023) / 1024), [&](int q) { Rng g(uint64_t(q) * 40503u + 11); for (size_t k = size_t(q) * 1024; k < std::min(b.tris.size(), size_t(q + 1) * 1024); k++) { const auto& t = b.tris[k]; if (t.id == 255) continue; const vec3 n0 = cross(t.e1, t.e2), m = t.a + (t.e1 + t.e2) * (1 / 3.f); const float l = length(n0); if (l < 1e-7f) { on[k] = 0; continue; } const vec3 n = n0 * (1 / l); if (std::fabs(n.z) > .6f && l > .02f && std::fabs(m.z - w.groundZ(m.x, m.y)) < 6) continue; const int spots = std::min(12, 1 + int(l)); bool ok = false; for (int s = 0; s < spots && !ok; s++) { float u = g.f(), v = g.f(); if (u + v > 1) u = 1 - u, v = 1 - v; ok = gStands->seen(b, s ? t.a + t.e1 * (.04f + u * .88f) + t.e2 * (.04f + v * .88f) : m, n, g, 24); } if (!ok) on[k] = 0, gone++; } });
        fprintf(stderr, "cooked: %zu of %zu triangles to bump into are out of reach, %.1fs\n", gone.load(), on.size(), nowSeconds() - t0); }
    enum { FLOOR, WALL, SOFT, HIGH, SETS }; static const float MOVE[3][SETS] = {{.020f, .035f, .09f, .35f}, {.012f, .020f, .06f, .20f}, {.008f, .014f, .04f, .14f}}, CRUMB[3][SETS] = {{.10f, .12f, .20f, 1.f}, {.06f, .08f, .14f, .7f}, {.04f, .05f, .10f, .5f}};
    const double t0 = nowSeconds(); const float S = 32; std::unordered_map<int, std::vector<uint32_t>> cell; for (size_t k = 0; k < b.tris.size(); k++) if (on[k]) { const auto& t = b.tris[k]; const vec3 m = t.a + (t.e1 + t.e2) * (1 / 3.f); cell[int(std::floor(m.y / S) + 500) * 1000 + int(std::floor(m.x / S)) + 500].push_back(uint32_t(k)); }
    std::vector<std::vector<uint32_t>> C; for (auto& q : cell) C.push_back(std::move(q.second)); struct Out { std::vector<vec3> v; std::vector<uint32_t> id; }; std::vector<Out> out(C.size());
    parallelFor(int(C.size()), [&](int j) { std::vector<uint8_t> set(C[size_t(j)].size()); for (size_t q = 0; q < set.size(); q++) { const auto& t = b.tris[C[size_t(j)][q]]; const vec3 m = t.a + (t.e1 + t.e2) * (1 / 3.f), n = cross(t.e1, t.e2); const float z = std::min(t.a.z, std::min(t.a.z + t.e1.z, t.a.z + t.e2.z)), g = w.groundZ(m.x, m.y); const int k = int(t.id);
            set[q] = uint8_t(k != 255 && z > g + (roomAt({m.x, m.y, g}) ? 6.5f : 3.4f) ? HIGH : k == M_CARPAINT || k == M_CARGLASS || k == M_RUBBER || k == M_CHROME || k == M_LEAF || k == M_HEDGE || k == M_FABRIC || k == M_IVY || k == M_ROCK || k == M_SCHIST ? SOFT : std::fabs(n.z) > .7f * length(n) ? FLOOR : WALL); }
        for (int f = 0; f < SETS; f++) { std::vector<vec3> p; std::vector<uint32_t> i; std::vector<uint8_t> mat; struct Key { size_t operator()(const std::array<int, 4>& q) const { return size_t(uint32_t(q[0]) * 73856093u ^ uint32_t(q[1]) * 19349663u ^ uint32_t(q[2]) * 83492791u ^ uint32_t(q[3]) * 2654435761u); } }; std::unordered_map<std::array<int, 4>, uint32_t, Key> at;
            for (size_t q = 0; q < set.size(); q++) { if (set[q] != f) continue; const auto& t = b.tris[C[size_t(j)][q]]; const int id1 = f == FLOOR || t.id == 255 ? int(t.id) : 0; for (vec3 r : {t.a, t.a + t.e1, t.a + t.e2}) { const std::array<int, 4> key{int(std::lround(r.x * 1024)), int(std::lround(r.y * 1024)), int(std::lround(r.z * 1024)), id1}; auto o = at.emplace(key, uint32_t(p.size())); if (o.second) { p.push_back({float(key[0]) / 1024, float(key[1]) / 1024, float(key[2]) / 1024}); mat.push_back(uint8_t(t.id)); } i.push_back(o.first->second); } const size_t e = i.size(); if (i[e - 1] == i[e - 2] || i[e - 2] == i[e - 3] || i[e - 1] == i[e - 3]) i.resize(e - 3); }
            if (f != FLOOR) { fold(p, i, 0, i.size(), MOVE[tier][f], nullptr); i.erase(std::remove(i.begin(), i.end(), ~0u), i.end()); }
            if (i.empty()) continue; std::vector<uint32_t> o(i.size()); size_t n = meshopt_simplify(o.data(), i.data(), i.size(), &p[0].x, p.size(), 12, 0, MOVE[tier][f], meshopt_SimplifyErrorAbsolute, nullptr); i.assign(o.begin(), o.begin() + std::ptrdiff_t(n)); if (n) n = meshopt_simplifyPrune(o.data(), i.data(), n, &p[0].x, p.size(), 12, CRUMB[tier][f] / meshopt_simplifyScale(&p[0].x, p.size(), 12));
            auto& O = out[size_t(j)]; for (size_t k = 0; k < n; k++) { O.v.push_back(p[o[k]]); if (k % 3 == 2) O.id.push_back(mat[o[k]]); } } }, 1);
    std::vector<vec3> v; std::vector<uint32_t> id; for (auto& o : out) { v.insert(v.end(), o.v.begin(), o.v.end()); id.insert(id.end(), o.id.begin(), o.id.end()); o = {}; } gWalk = Bvh(); gWalk.build(std::move(v), id, 6); fprintf(stderr, "cooked: what one bumps into: %zu triangles of %zu, %.1fs\n", gWalk.tris.size(), b.tris.size(), nowSeconds() - t0);
}
namespace {
// Crowns of cards, four corners and two triangles each, that come in an order in which any beginning is spread evenly over the crown (trees.cpp): the first so many, larger by what the others covered
void thin(Shape& s, uint32_t cards) {
    const size_t all = s.i.size() / 6; if (all <= cards || !cards) return; for (size_t k = 0; k + 5 < s.i.size(); k += 6) { std::array<uint32_t, 6> q; memcpy(&q[0], &s.i[k], 24); std::sort(q.begin(), q.end()); if (std::unique(q.begin(), q.end()) - q.begin() != 4) return; }      // something else is among them: all stays
    const float big = std::min(1.7f, std::sqrt(float(all) / float(cards))); std::vector<uint8_t> done(s.v.size(), 0); s.i.resize(size_t(cards) * 6);
    for (size_t k = 0; k < s.i.size(); k += 6) { vec3 m{0, 0, 0}; for (size_t j = 0; j < 6; j++) m += s.v[s.i[k + j]].p * (1 / 6.f); for (size_t j = 0; j < 6; j++) { const uint32_t v = s.i[k + j]; if (done[v]) continue; done[v] = 1; s.v[v].p = m + (s.v[v].p - m) * big; } }
}}
void Cook::readable(std::vector<Ink>& ink, std::vector<Renderer::PrintGroup>& g) {
    std::vector<Ink> o; std::vector<Renderer::PrintGroup> p; const float range = tier ? 1.f : .7f; for (auto q : g) { const uint32_t f = uint32_t(o.size()); float far = 0; for (uint32_t k = q.first; k < q.first + q.count && k < ink.size(); k++) if (gStands->near(ink[k].o) < ink[k].far * range) o.push_back(ink[k]), far = std::max(far, ink[k].far); if (o.size() == f) continue; q.first = f; q.count = uint32_t(o.size()) - f; q.far = far; p.push_back(q); } fprintf(stderr, "cooked: %zu letters of %zu\n", o.size(), ink.size()); ink.swap(o); g.swap(p);
}
void Cook::prepare() {
    Renderer& R = r; size_t ni = 0; for (auto& c : R.chunks) ni += c.count; R.parts.assign(1, {0, uint32_t(ni), uint8_t(NCLASS - 1)}); for (auto& c : R.chunks) c.part = c.parts = 0; auto own = [&](int what, int size) { if (!gData[what].empty()) big.push_back({what, size, gData[what].size() / size_t(size)}); };
    auto whole = [&](int what, GLuint b, int size, size_t most = ~size_t(0)) { const size_t n = std::min(most, bytesOf(b)); if (n) big.push_back({what, size, n / size_t(size), b}); };
    if (R.nGlass) { whole(GLASS_V, behind(R.vaoG, 0), 32); whole(GLASS_I, behind(R.vaoG, ~0u), 4); } if (R.nStain) { whole(STAIN_V, behind(R.vaoSt, 0), 32); whole(STAIN_I, behind(R.vaoSt, ~0u), 4); }
    if (tier > 2) { whole(STILL_V, R.vboS, 32); whole(STILL_E, behind(R.vaoS, 5), 8); whole(STILL_I, R.iboS, 4, ni * 4); whole(THING_V, R.vboP, 32); whole(THING_I, R.iboP, 4); return; }      // everything as it is: to cook the tiers from, without building again
    const Lean& L = kLean[tier]; const double t0 = nowSeconds(); if (!gStands) gStands = std::make_unique<Stands>(w, me.col);
    {   // the still world, square by square; within a square each run for itself, so that runs keep their place and nothing opens between them
        const Seen v(GL_ARRAY_BUFFER, R.vboS, bytesOf(R.vboS)), e(GL_COPY_READ_BUFFER, behind(R.vaoS, 5), bytesOf(behind(R.vaoS, 5))), i(GL_COPY_WRITE_BUFFER, R.iboS, bytesOf(R.iboS)); const Vtx* V = (const Vtx*)v.p; const uint64_t* E = (const uint64_t*)e.p; const uint32_t* I = (const uint32_t*)i.p; if (!V || !I) { fprintf(stderr, "cook: the buffers cannot be read\n"); return; }
        if (gOn.empty()) { const char* f = getenv("COOKSEEN"); if (!f || !readFile(f, gOn) || gOn.size() != ni / 3) { gOn = visible(*gStands, me.col, V, I, ni / 3); if (FILE* o = f ? fopen(f, "wb") : nullptr) { fwrite(gOn.data(), 1, gOn.size(), o); fclose(o); } } }      // COOKSEEN=FILE keeps the answer, for trying out other numbers
        // corners that two squares share stay where they are, or a crack would open: two tables of places, 2^26 of them, in which every square leaves its number
        auto place = [](const vec3& p, uint32_t h = 2166136261u) { for (float f : {p.x, p.y, p.z}) { const int32_t q = int32_t(std::lround(f * 512)); h = (h ^ uint32_t(q)) * 16777619u; h ^= h >> 15; } return h & ((1u << 26) - 1); }; std::vector<uint8_t> whose[2]; for (int j = 0; j < 2; j++) { whose[j].assign(size_t(1) << 26, 0); for (size_t c = 0; c < R.cells.size(); c++) for (int q = R.cells[c].first; q < R.cells[c].last; q++) for (uint32_t k = R.chunks[size_t(q)].first; k < R.chunks[size_t(q)].first + R.chunks[size_t(q)].count; k++) { auto& o = whose[j][place(V[I[k]].p, j ? 84696351u : 2166136261u)]; const uint8_t me1 = uint8_t(1 + c % 253); if (!o) o = me1; else if (o != me1) o = 255; } }
        auto shared = [&](vec3 p) { return whose[0][place(p)] == 255 && whose[1][place(p, 84696351u)] == 255; };
        std::vector<Shape> out(R.cells.size()); std::vector<std::vector<uint32_t>> runs(R.cells.size()); static const float BAND[7] = {0, 7, 15, 30, 60, 120, 250};
        parallelFor(int(R.cells.size()), [&](int c) {
            auto& C = R.cells[size_t(c)]; Shape s, o; std::unordered_map<uint32_t, uint32_t> id; std::vector<uint32_t> band[7]; for (int q = C.first; q < C.last; q++) { auto& h = R.chunks[size_t(q)]; for (uint32_t k = h.first; k < h.first + h.count; k += 3) { if (L.seen && !gOn[k / 3]) continue; const float d = gStands->near((V[I[k]].p + V[I[k + 1]].p + V[I[k + 2]].p) * (1 / 3.f)); int b = 0; while (b < 6 && d > BAND[b + 1]) b++; for (int e = 0; e < 3; e++) { auto f = id.emplace(I[k + uint32_t(e)], uint32_t(s.v.size())); if (f.second) { Vtx x = V[I[k + uint32_t(e)]]; for (float* z : {&x.p.x, &x.p.y, &x.p.z}) *z = std::round(*z * 2048) / 2048; for (float* z : {&x.u, &x.v}) if (std::fabs(*z) < 4000) *z = std::round(*z * 4096) / 4096; s.v.push_back(x); if (E && L.corners) s.e.push_back(E[I[k + uint32_t(e)]]); } band[b].push_back(f.first->second); } } }
            std::vector<size_t> at{0}; for (auto& b : band) { s.i.insert(s.i.end(), b.begin(), b.end()); at.push_back(s.i.size()); } if (s.i.empty()) return; weld(s); std::vector<vec3> P(s.v.size()); for (size_t k = 0; k < P.size(); k++) P[k] = s.v[k].p; const std::vector<float> val = values(s);
            // what two bands or two squares share is held; where two materials meet nothing may run over the seam
            std::vector<uint8_t> lock(P.size(), 0); { std::unordered_map<uint32_t, std::array<uint8_t, 3>> seenAt; for (int b = 0; b < 7; b++) for (size_t k = at[size_t(b)]; k < at[size_t(b) + 1]; k++) { const uint32_t v1 = s.i[k]; auto& m = seenAt[place(P[v1])]; m[0] |= uint8_t(1 << b); if (!m[2]) m[1] = s.v[v1].mat, m[2] = 1; else if (m[1] != s.v[v1].mat) m[2] = 2; }
                for (size_t k = 0; k < P.size(); k++) { const uint32_t h = place(P[k]); const auto& m = seenAt[h]; if (shared(P[k]) || (m[0] & (m[0] - 1))) lock[k] |= meshopt_SimplifyVertex_Lock; if (m[2] == 2) lock[k] |= meshopt_SimplifyVertex_Protect; } }
            for (int b = 0; b < 7; b++) fold(P, s.i, at[size_t(b)], at[size_t(b) + 1], (L.move + BAND[b] * L.far) * L.fold, &lock); { size_t n = 0; std::vector<size_t> a2{0}; for (int b = 0; b < 7; b++) { for (size_t k = at[size_t(b)]; k < at[size_t(b) + 1]; k++) if (s.i[k] != ~0u) s.i[n++] = s.i[k]; a2.push_back(n); } s.i.resize(n); at.swap(a2); for (size_t k = 0; k < P.size(); k++) s.v[k].p = P[k]; }
            o.v = s.v; o.e = s.e; std::vector<uint32_t> t; for (int b = 0; b < 7; b++) { const size_t a = at[size_t(b)], n = at[size_t(b) + 1] - a; if (!n) continue; const float move = L.move + BAND[b] * L.far; const Worth w{.4f * move, .8f * move, 2 * move, 1.5f * move, tier ? 1.2f * move : 0}; t.resize(n); const size_t m = lighter(s, P, val, w, &s.i[a], n, t.data(), move, move * L.crumb, lock.data(), false); o.i.insert(o.i.end(), t.begin(), t.begin() + std::ptrdiff_t(m)); }
            if (o.i.empty()) { o = {}; return; } weld(o); fetch(o);
            // cut into runs again, as uploadWorld() does it
            const float room = std::fabs((C.lo.x + C.hi.x) / 2) < 632 && std::fabs((C.lo.y + C.hi.y) / 2) < 832 && C.hi.x - C.lo.x < 130 ? 10.f : 60.f; vec3 lo, hi; size_t from = 0; float first = 0; auto longest = [](vec3 a, vec3 b) { const vec3 e = b - a; return std::max(e.x, std::max(e.y, e.z)); };
            for (size_t t1 = 0; t1 < o.i.size() / 3; t1++) { const vec3 a = o.v[o.i[t1 * 3]].p, b = o.v[o.i[t1 * 3 + 1]].p, d = o.v[o.i[t1 * 3 + 2]].p, l = vmin(a, vmin(b, d)), h = vmax(a, vmax(b, d)); const size_t n = t1 - from; if (!t1 || n >= 2048 || (n >= 96 && longest(vmin(lo, l), vmax(hi, h)) > std::max(room, first * 1.3f))) { runs[size_t(c)].push_back(uint32_t(t1)); from = t1; lo = l; hi = h; first = longest(l, h); } else { lo = vmin(lo, l); hi = vmax(hi, h); if (n < 96) first = longest(lo, hi); } }
            out[size_t(c)] = std::move(o); }, 1);
        std::vector<Renderer::Chunk> kept; uint32_t base = 0; size_t to = 0; auto &DV = gData[STILL_V], &DE = gData[STILL_E], &DI = gData[STILL_I]; std::vector<Renderer::Cell> cells;
        for (size_t c = 0; c < R.cells.size(); c++) { auto C = R.cells[c]; auto& o = out[c]; if (o.i.empty()) continue; C.first = int(kept.size()); C.lo = {1e9f, 1e9f, 1e9f}; C.hi = {-1e9f, -1e9f, -1e9f}; auto& cut1 = runs[c]; cut1.push_back(uint32_t(o.i.size() / 3)); for (size_t q = 0; q + 1 < cut1.size(); q++) { Renderer::Chunk h{uint32_t(to) + cut1[q] * 3, (cut1[q + 1] - cut1[q]) * 3, {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, int(cells.size())}; for (size_t k = size_t(cut1[q]) * 3; k < size_t(cut1[q + 1]) * 3; k++) { h.lo = vmin(h.lo, o.v[o.i[k]].p); h.hi = vmax(h.hi, o.v[o.i[k]].p); } C.lo = vmin(C.lo, h.lo); C.hi = vmax(C.hi, h.hi); kept.push_back(h); }
            to += o.i.size(); C.last = int(kept.size()); cells.push_back(C); for (auto& x : o.i) x += base; put(DI, o.i.data(), o.i.size()); put(DV, o.v.data(), o.v.size()); if (!o.e.empty()) put(DE, o.e.data(), o.e.size()); base += uint32_t(o.v.size()); o = {}; }
        fprintf(stderr, "cooked: still world %zu triangles of %zu, %zu corners of %zu, %zu runs, %.1fs\n", to / 3, ni / 3, size_t(base), bytesOf(R.vboS) / 32, kept.size(), nowSeconds() - t0); R.chunks.swap(kept); R.cells.swap(cells); R.parts[0].count = uint32_t(to); own(STILL_V, 32); own(STILL_E, 8); own(STILL_I, 4);
    }
    lightWalk(w, me.col, tier);
    // copies that never come near enough to be drawn go, and most of what is strewn on the ground
    { size_t was = 0, now = 0; for (size_t k = 0; k < w.protos.size(); k++) { auto& I = w.inst[k]; const Proto& P = w.protos[k]; if (I.empty()) continue; was += I.size(); const bool strewn = P.name.rfind("wind_", 0) == 0 || P.name.rfind("litter_", 0) == 0 || (P.name.rfind("grass", 0) == 0 && tier == 0); const float far = P.dist[P.nlod - 1] * L.range; if (P.vehicle || P.name.rfind("sig_", 0) == 0 || P.name == "nyc_signal") { now += I.size(); continue; } size_t n = 0; for (auto& q : I) if ((far > 1e6f || gStands->near(q.p) - R.reach(k, q) < far + 4) && (!strewn || hashf(int(q.p.x * 64), int(q.p.y * 64)) < (P.name[0] == 'w' ? L.few : std::min(1.f, L.few * 2)))) I[n++] = q; I.resize(n); now += n; R.group(k); } fprintf(stderr, "cooked: %zu copies of %zu\n", now, was); }
    {   // the things, each version for itself
        const double t1 = nowSeconds(); const Seen v(GL_ARRAY_BUFFER, R.vboP, bytesOf(R.vboP)), i(GL_COPY_WRITE_BUFFER, R.iboP, bytesOf(R.iboP)); const Vtx* V = (const Vtx*)v.p; const uint32_t* I = (const uint32_t*)i.p; if (!V || !I) return; std::vector<Shape> out(R.pg.size() * 3); std::vector<size_t> was(out.size(), 0);
        parallelFor(int(R.pg.size() * 3), [&](int j) {
            const size_t k = size_t(j) / 3; const int l = j % 3; auto& G = R.pg[k]; const Proto& P = w.protos[k]; const auto& In = w.inst[k]; if (!G.count[l]) return; was[size_t(j)] = G.count[l] / 3; if (In.empty() && P.name.compare(0, 11, "fall_leaves")) return; const uint32_t* x = I + G.first[l]; uint32_t lo = ~0u, hi = 0; for (uint32_t q = 0; q < G.count[l]; q++) lo = std::min(lo, x[q]), hi = std::max(hi, x[q]);
            Shape s; s.v.assign(V + lo, V + hi + 1); for (uint32_t q = 0; q < G.count[l]; q++) s.i.push_back(x[q] - lo); for (auto& q : s.v) { for (float* z : {&q.p.x, &q.p.y, &q.p.z}) *z = std::round(*z * 4096) / 4096; for (float* z : {&q.u, &q.v}) *z = std::round(*z * 4096) / 4096; } weld(s); double hw = 0, hh = 0, sc = 0; for (auto& a : In) hw += std::fabs(a.hw), hh += std::fabs(a.hh), sc = std::max(sc, double(a.scale)); if (!In.empty()) hw /= double(In.size()), hh /= double(In.size()); if (sc <= 0) sc = 1;
            const int kind = R.kindP[k]; bool campus = false; for (auto& a : In) campus |= std::fabs(a.p.x) < 270 && std::fabs(a.p.y) < 340; const bool wood = P.name.rfind("tree_", 0) == 0 || P.name.rfind("bole_", 0) == 0 || P.name.rfind("shoot_", 0) == 0 || P.name.rfind("twig", 0) == 0; const uint32_t most = uint32_t(float(L.most[l]) * (wood ? 2.f : campus ? 1.3f : .5f));      // trees are what one sees most of; the neighbourhood gets less than the campus
            if (tier == 0 && P.name.rfind("wire_", 0) == 0) return; if (kind != 2 && P.name.rfind("wire_", 0) != 0 && s.i.size() > 72) {      // cards of leaves say all with four corners each
                std::vector<vec3> at(s.v.size()); for (size_t q = 0; q < at.size(); q++) { const Vtx& a = s.v[q]; at[q] = a.p; if (kind == 0) at[q] += vec3{float(a.u * hw), 0, float(a.v * hh + (a.ex[0] - 128) / 127. * hw)}; } const float start = l ? P.dist[l - 1] : 0, size = std::max(.01f, length(vec3{G.R, float(hw), float(hh)})), move = std::min((L.thing[l] + start * L.far * .2f) / float(sc), size * (.012f + .012f * float(l)));      /* a fallen leaf must not vanish because it is small */
                if (kind != 1) { std::vector<uint32_t> anchor(s.v.size(), 0); if (kind == 0) for (size_t q = 0; q < anchor.size(); q++) { const Vtx& a = s.v[q]; anchor[q] = uint32_t(std::lround(a.u * 512)) * 31u + uint32_t(std::lround(a.v * 512)) * 1009u + a.ex[0] * 65537u; } fold(at, s.i, 0, s.i.size(), move * L.fold, nullptr, &anchor); s.i.erase(std::remove(s.i.begin(), s.i.end(), ~0u), s.i.end());
                    for (size_t q = 0; q < at.size(); q++) { Vtx& a = s.v[q]; a.p = at[q]; if (kind == 0) a.p = a.p - vec3{float(a.u * hw), 0, float(a.v * hh + (a.ex[0] - 128) / 127. * hw)}; for (float* z : {&a.p.x, &a.p.y, &a.p.z}) *z = std::round(*z * 4096) / 4096; } if (s.i.empty()) return; }
                const std::vector<float> val = values(s); std::vector<uint32_t> t(s.i.size());       const Worth w{kind == 1 ? .004f : .008f, kind == 0 ? 1.f : .01f, .02f, .25f, 0};
                t.resize(lighter(s, at, val, w, s.i.data(), s.i.size(), t.data(), move, kind == 1 ? 0 : move * 1.5f, nullptr, false)); s.i.swap(t);
                for (float more = 2; !wood && s.i.size() / 3 > most && more < 9; more *= 2) { t.resize(s.i.size()); t.resize(meshopt_simplify(t.data(), s.i.data(), s.i.size(), &at[0].x, at.size(), 12, size_t(most) * 3, move * more, meshopt_SimplifyErrorAbsolute, nullptr)); s.i.swap(t); } }
            else if (kind == 2 && s.i.size() / 3 > most * 3 / 2) thin(s, most * 3 / 4);
            if (!s.i.empty()) { meshopt_optimizeVertexCache(s.i.data(), s.i.data(), s.i.size(), s.v.size()); fetch(s); } else s.v.clear(); out[size_t(j)] = std::move(s); }, 1);
        // a version that is still too heavy, or that no eye comes near enough to see, leaves its place to the next one
        std::vector<std::array<int, 3>> use(R.pg.size()); for (size_t k = 0; k < R.pg.size(); k++) { const Proto& P = w.protos[k]; float d = 1e9f; for (auto& q : w.inst[k]) d = std::min(d, gStands->near(q.p) - (P.body > 0 ? P.body * q.scale : R.reach(k, q))); if (P.vehicle || w.inst[k].empty()) d = 0; use[k] = {0, 1, 2}; auto kind = [&](size_t q) { const std::string& n1 = w.protos[q].name; return n1.rfind("tree_", 0) == 0 || n1.rfind("bole_", 0) == 0 || n1.rfind("shoot_", 0) == 0 || n1.rfind("twig", 0) == 0; }; for (int l = P.nlod - 2; l >= 0; l--) { const size_t n = out[k * 3 + size_t(l)].i.size() / 3, m = out[k * 3 + size_t(use[k][size_t(l) + 1])].i.size() / 3; if (m && m < n && (d > P.dist[l] * L.range + 1 || n > size_t(L.most[l]) * (kind(k) ? 5 : 2))) use[k][size_t(l)] = use[k][size_t(l) + 1], out[k * 3 + size_t(l)] = {}; } }
        uint32_t base = 0, to = 0; size_t old = 0; auto &DV = gData[THING_V], &DI = gData[THING_I]; struct Row { size_t now, was, n; std::string name; size_t l[3]; }; std::vector<Row> rows; for (size_t k = 0; k < R.pg.size(); k++) { Row q{0, 0, w.inst[k].size(), w.protos[k].name, {0, 0, 0}}; for (int l = 0; l < 3; l++) { auto& o = out[k * 3 + size_t(l)]; auto& G = R.pg[k]; G.first[l] = to; G.count[l] = uint32_t(o.i.size()); for (auto& x : o.i) x += base; put(DI, o.i.data(), o.i.size()); put(DV, o.v.data(), o.v.size()); to += uint32_t(o.i.size()); base += uint32_t(o.v.size()); q.now += o.i.size() / 3; q.l[l] = o.i.size() / 3; q.was += was[k * 3 + size_t(l)]; o = {}; } for (int l = 0; l < 3; l++) if (const int u = use[k][size_t(l)]; u != l) R.pg[k].first[l] = R.pg[k].first[u], R.pg[k].count[l] = R.pg[k].count[u]; old += q.was; rows.push_back(q); }
        std::sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) { return a.now > b.now; }); fprintf(stderr, "cooked: things %u triangles of %zu, %u corners, %.1fs\n", to / 3, old, base, nowSeconds() - t1); if (getenv("COOKLIST")) for (auto& q : rows) if (q.was) fprintf(stderr, "  %-28s %8zu of %8zu (%zu %zu %zu), %zu copies\n", q.name.c_str(), q.now, q.was, q.l[0], q.l[1], q.l[2], q.n); own(THING_V, 32); own(THING_I, 4);
    }
}
#endif
