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
#include "flora.h"
#include "meshoptimizer/meshoptimizer.h"
#include <algorithm>
#include <atomic>
#include <cstring>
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
// ---- what is written ---------------------------------------------------------------------------------------------------------------------------------
static void protoArk(Ark& a, Proto& p) { a(p.name, p.dist, p.radius, p.body, p.tree, p.foliage, p.shadow, p.collide, p.day, p.eve, p.fair, p.veil, p.leafy, p.nlod, p.vehicle, p.farAs, p.shadeAs, p.shadowLod, p.wideLod); }
static void worldArk(Ark& a, World& w) {
    uint32_t n = uint32_t(w.protos.size()); a(n); if (!a.out) { w.protos.resize(n); w.inst.resize(n); } for (uint32_t k = 0; k < n; k++) { protoArk(a, w.protos[k]); if (!a.out) w.protoId[w.protos[k].name] = int(k); }
    // all copies in one row, so that they pack well
    std::vector<uint32_t> many; std::vector<Inst> all; if (a.out) for (auto& v : w.inst) { many.push_back(uint32_t(v.size())); all.insert(all.end(), v.begin(), v.end()); } a(many, all); if (!a.out && many.size() == n) { size_t at = 0; for (uint32_t k = 0; k < n && at + many[k] <= all.size(); k++) { w.inst[k].assign(all.begin() + std::ptrdiff_t(at), all.begin() + std::ptrdiff_t(at + many[k])); at += many[k]; } }
    a(w.lights, w.mirrorTree, w.stairR, w.cityRadius, w.gAll); for (auto* g : {&w.terrain.nearG, &w.terrain.farG, &w.terrain.parkG, &w.terrain.parkM}) a(g->x0, g->y0, g->st, g->w, g->h, g->z);
    { std::vector<uint16_t> c; std::vector<int> l; if (a.out) for (auto& q : w.gIdx) { c.push_back(uint16_t(q.size())); l.insert(l.end(), q.begin(), q.end()); } a(c, l); if (!a.out) { w.gIdx.assign(c.size(), {}); size_t at = 0; for (size_t k = 0; k < c.size() && at + c[k] <= l.size(); k++) { if (c[k]) w.gIdx[k].assign(l.begin() + std::ptrdiff_t(at), l.begin() + std::ptrdiff_t(at + c[k])); at += c[k]; } } }
    // trees and ground for the leaves that fall (seasons.cpp): only where they lie
    std::vector<vec4> t; std::vector<std::string> s; std::vector<uint16_t> of; if (a.out) { std::map<std::string, uint16_t> id; for (auto& q : w.trees) { auto it = id.find(q.species); if (it == id.end()) { it = id.emplace(q.species, uint16_t(s.size())).first; s.push_back(q.species); } t.push_back({q.p.x, q.p.y, q.p.z, q.dbh}); of.push_back(it->second); } }
    a(t, s, of); if (!a.out) for (size_t k = 0; k < t.size() && k < of.size(); k++) w.trees.push_back({{t[k].x, t[k].y, t[k].z}, t[k].w, of[k] < s.size() ? s[of[k]] : std::string()});
    std::map<std::string, std::vector<SurfTri>> g; if (a.out) for (const char* q : {"lawn", "ivy", "mulch", "leafbed", "litter", "brick", "hex", "courtbrick", "plazabrick", "paver"}) if (auto it = w.ground.find(q); it != w.ground.end()) for (auto& v : it->second) if (std::max({v.a.x, v.b.x, v.c.x}) > -190 && std::min({v.a.x, v.b.x, v.c.x}) < 214 && std::max({v.a.y, v.b.y, v.c.y}) > -330 && std::min({v.a.y, v.b.y, v.c.y}) < 330) g[q].push_back(v);
    a(g); if (!a.out) w.ground.swap(g);
}
enum { STILL_V, STILL_E, STILL_I, THING_V, THING_I, GLASS_V, GLASS_I, STAIN_V, STAIN_I, WALK_NODE, WALK_TRI, KINDS };
static const char* kBig[KINDS] = {"still_v", "still_e", "still_i", "thing_v", "thing_i", "glass_v", "glass_i", "stain_v", "stain_i", "walk_n", "walk_t"}; static bool isIndex(int k) { return k == STILL_I || k == THING_I || k == GLASS_I || k == STAIN_I; }
void vtxLayout(); void copyLayout();      // render.cpp
static std::vector<uint8_t> gData[KINDS];      // while writing: the meshes as they are to be written; while reading: the nodes and triangles one walks on
int Cook::blocks() const { return big.empty() ? 1 : OWN + int(slice.size()); }
std::string Cook::name(int k) const { static const char* N[OWN] = {"world", "life", "maps", "chapel", "people"}; char b[40]; if (k < OWN) return N[k]; const Slice& s = slice[size_t(k - OWN)]; snprintf(b, sizeof b, "%s%03d", kBig[big[size_t(s.big)].what], int(s.from * uint64_t(big[size_t(s.big)].size) >> 22)); return b; }
void Cook::cut() { slice.clear(); for (size_t k = 0; k < big.size(); k++) { const uint64_t step = (uint64_t(4) << 20) / uint64_t(big[k].size) / 48 * 48; for (uint64_t f = 0; f < big[k].n; f += step) slice.push_back({int(k), f, std::min(step, big[k].n - f)}); } }      // of four megabytes; whole triangles
void Cook::block(Ark& a, int k) {
    Renderer& R = r; if (k == 0) {
        uint32_t mark = 0x4B4F4F43, version = 1; a(mark, version, tier, big); if (mark != 0x4B4F4F43 || version != 1) { a.good = false; return; } if (!a.out) cut();
        worldArk(a, w); if (!a.out) R.world = &w; indoorsArk(a); a(coldTrees()); roomsArk(a);
        uint32_t n = uint32_t(R.pg.size()); a(n); if (!a.out) R.pg.resize(n); for (auto& g : R.pg) a(g.first, g.count, g.lo, g.hi, g.r, g.R, g.A); a(R.kindP, R.chunks, R.cells, R.parts, R.nGlass, R.nStain, R.F.grid);
        a(R.occ.h, R.occ.land); if (!a.out) R.occ.hz.assign(size_t(720) * Occluder::RINGS, -1e9f);
        return; }
    if (k == 1) { trafficArk(a); birdsArk(a, w, me.col); soundArk(a, w, me.col); stringsArk(a); fountainsArk(a); sprigArk(a); a(R.canopy.crowns); uint32_t n = uint32_t(R.canopy.forms.size()); a(n); if (!a.out) { R.canopy.forms.resize(n); R.canopy.world = &w; } for (auto& f : R.canopy.forms) a(f); return; }
    if (k == 2) {
        a.texture(GL_TEXTURE_2D, R.texGz); a.texture(GL_TEXTURE_2D, R.texEdge); a.texture(GL_TEXTURE_2D, R.texSilt); a.texture(GL_TEXTURE_2D, R.texMarks); a.texture(GL_TEXTURE_2D, R.texHgt); a.texture(GL_TEXTURE_2D, R.texWallC); a.texture(GL_TEXTURE_2D, R.texRoofC); a.texture(GL_TEXTURE_2D, R.texLights); a.texture(GL_TEXTURE_2D, R.texLG); for (GLuint& t : R.texEd) a.texture(GL_TEXTURE_2D, t); a.texture(GL_TEXTURE_2D, R.falls.ground); a.texture(GL_TEXTURE_2D, R.falls.thick);
        a(R.gzR, R.edR, R.mirR, R.slR, R.mkR, R.brR);
        auto& T = R.turf; if (!a.out) { glGenVertexArrays(1, &T.vao); glGenBuffers(1, &T.dyn); glBindVertexArray(T.vao); } a.texture(GL_TEXTURE_2D, T.map); a(T.r, T.first, T.count, T.patch, T.block, T.on); a.buffer(GL_ARRAY_BUFFER, T.vbo, 12); a.buffer(GL_ELEMENT_ARRAY_BUFFER, T.ibo, 4); if (!a.out) R.grassLayout();
        auto& C = R.cover; if (!a.out) { glGenVertexArrays(1, &C.vao); glGenBuffers(1, &C.dyn); glBindVertexArray(C.vao); } a.texture(GL_TEXTURE_2D_ARRAY, C.tex); a(C.first, C.count, C.patch, C.block); a.buffer(GL_ARRAY_BUFFER, C.vbo, 24); a.buffer(GL_ELEMENT_ARRAY_BUFFER, C.ibo, 4); if (!a.out) R.coverLayout();
        a(R.print.g); if (!a.out) glBindVertexArray(0); 
#ifndef __EMSCRIPTEN__
        std::vector<Ink> ink; if (a.out) { ink.resize(bytesOf(R.print.vbo) / sizeof(Ink)); bytesFrom(R.print.vbo, ink.data(), ink.size() * sizeof(Ink)); for (auto& q : ink) { auto to = [](vec3& v, float k) { v = {std::round(v.x * k) / k, std::round(v.y * k) / k, std::round(v.z * k) / k}; }; to(q.o, 4096); to(q.r, 8192); to(q.u, 8192); q.far = std::round(q.far * 8) / 8; } } a.buffer(GL_ARRAY_BUFFER, R.print.vbo, sizeof(Ink), a.out ? ink.data() : nullptr, ink.size());      // a quarter of a millimetre is enough for a letter
#else
        a.buffer(GL_ARRAY_BUFFER, R.print.vbo, sizeof(Ink));
#endif
        skylineArk(a); glBindVertexArray(0); return; }
    if (k == 3) { chapel::ark(a); return; } if (k == 4) { personArk(a); return; }
    if (size_t(k - OWN) >= slice.size()) { a.good = false; return; } const Slice& s = slice[size_t(k - OWN)]; const Big& b = big[size_t(s.big)]; const size_t z = size_t(b.size), n = size_t(s.n); std::vector<uint8_t> t; uint8_t* q; const bool walk = b.what == WALK_NODE || b.what == WALK_TRI;
    if (a.out) q = &gData[b.what][size_t(s.from) * z]; else if (walk) { if (!s.from) { if (b.what == WALK_NODE) me.col.nodes.resize(size_t(b.n)); else me.col.tris.resize(size_t(b.n)); } q = b.what == WALK_NODE ? (uint8_t*)&me.col.nodes[size_t(s.from)] : (uint8_t*)&me.col.tris[size_t(s.from)]; } else { t.resize(n * z); q = t.data(); }
    if (isIndex(b.what)) a.index((uint32_t*)q, n); else a.row(q, n, z);
    if (a.out || walk || !a.good) return;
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
int Cook::rest(int k, std::string* needs, const char** words) {
    Renderer& R = r; int n = 0; auto step = [&](const char* w1, const char* files) { if (n++ != k) return false; if (!needs) return true; *needs = files; if (words) *words = w1; return false; };
    if (step("Preparing the light", "assets/ui/*,shaders/*")) { glGenBuffers(1, &R.ubo); glGenVertexArrays(1, &R.vaoE); R.late = R.web && R.split; /* the programs for classes of materials come later (warm.cpp) */ R.mapsAndLetters(); }
    for (int j = 0, m = R.programs(-1); j < m; j++) if (step("Preparing the light", "")) R.programs(j);
    for (int j = 0; j < NBAND && (!R.split || R.web); j++) if (step("Preparing the light", "")) R.stillProg(NCLASS - 1, j);
    if (step("Preparing the light", "")) { R.turf.p = R.build("grass.vert", "grass.frag"); R.cover.p = R.build("cover.vert", "cover.frag"); } if (step("Setting the signs", "assets/type/*")) R.printPictures();
    if (step("Waking the people", "assets/person/*")) R.loadPeople(); if (step("Waking the birds", "assets/birds/*,assets/dogs/*")) { birdsLoad(R); dogsLoad(R); } if (step("Waking the birds", "")) aloftLoad(R); if (step("Hanging the leaves", "assets/world/sprigs.bin")) R.loadSprigs(); if (step("Laying the paving", "assets/light/open.pak")) { R.loadOpenMap(); std::vector<uint8_t>().swap(R.openData); }
    for (int j = 0, m = R.materials(-1); j < m; j++) if (n++ == k) { if (words) *words = "Weathering brick and stone"; R.materials(j, needs); }
    return n;
}
// ---- on disk -----------------------------------------------------------------------------------------------------------------------------------------
bool cookRead(World& w, Player& me, Renderer& r, const std::string& dir) {
    Cook c{w, me, r}; r.split = false; for (int k = 0; k < c.blocks(); k++) { Ark a; a.out = false; if (!readFile(dir + "/" + c.name(k) + ".blk", a.d)) { fprintf(stderr, "%s/%s.blk is missing\n", dir.c_str(), c.name(k).c_str()); return false; } c.block(a, k); if (!a.good) { fprintf(stderr, "%s/%s.blk is damaged\n", dir.c_str(), c.name(k).c_str()); return false; } }
    me.start(w); for (int k = 0, n = c.rest(-1); k < n; k++) c.rest(k); return glWell("reading the cooked world");
}
#ifndef __EMSCRIPTEN__
#include <filesystem>
int cookWrite(World& w, Player& me, Renderer& r, const std::string& dir, int tier) {
    std::error_code ec; std::filesystem::create_directories(dir, ec); for (auto& f : std::filesystem::directory_iterator(dir, ec)) if (f.path().extension() == ".blk") std::filesystem::remove(f.path(), ec);
    Cook c{w, me, r}; c.tier = tier; c.prepare(); c.cut(); double all = 0; std::map<std::string, double> of; for (int k = 0; k < c.blocks(); k++) { Ark a; a.tier = tier; c.block(a, k); if (!a.good) return 1; const std::string n = c.name(k); FILE* f = fopen((dir + "/" + n + ".blk").c_str(), "wb"); if (!f || fwrite(a.d.data(), 1, a.d.size(), f) != a.d.size() || fclose(f)) { fprintf(stderr, "%s could not be written\n", n.c_str()); return 1; } all += double(a.d.size()); of[k < Cook::OWN ? n : n.substr(0, n.size() - 3)] += double(a.d.size()); }
    for (auto& q : of) fprintf(stderr, "cooked: %-8s %7.2f MB\n", q.first.c_str(), q.second * 1e-6); for (auto& b : c.big) fprintf(stderr, "cooked: %-8s %7.2f MB on the card or in memory (%llu of %d bytes)\n", kBig[b.what], double(b.n) * b.size * 1e-6, (unsigned long long)b.n, b.size); fprintf(stderr, "cooked for tier %d: %d blocks, %.1f MB\n", tier, c.blocks(), all * 1e-6); return 0;
}
// ---- made lighter ------------------------------------------------------------------------------------------------------------------------------------
namespace {
struct Seen { GLenum t; void* p; Seen(GLenum t, GLuint b, size_t n) : t(t) { glBindBuffer(t, b); p = n ? glMapBufferRange(t, 0, GLsizeiptr(n), GL_MAP_READ_BIT) : nullptr; } ~Seen() { if (p) { glUnmapBuffer(t); } } };      // a buffer of the card, looked into
GLuint behind(GLuint vao, GLuint attrib) { GLint q = 0; glBindVertexArray(vao); if (attrib == ~0u) glGetIntegerv(GL_ELEMENT_ARRAY_BUFFER_BINDING, &q); else glGetVertexAttribiv(attrib, GL_VERTEX_ATTRIB_ARRAY_BUFFER_BINDING, &q); glBindVertexArray(0); return GLuint(q); }
template <class T> void put(std::vector<uint8_t>& to, const T* p, size_t n) { to.insert(to.end(), (const uint8_t*)p, (const uint8_t*)(p + n)); }
}
namespace {
// how much less a tier gets: metres that a surface may move near by, and per metre of distance beyond that; how small a loose piece may be to be left out
struct Lean { float move, far, crumb, crumbFar; bool corners; float thing[3], reach; };
const Lean kLean[3] = {{.020f, .0022f, .030f, .0060f, false, {.0100f, .030f, .080f}, 1.f}, {.010f, .0014f, .012f, .0035f, true, {.0045f, .016f, .050f}, 1.f}, {.006f, .0009f, .006f, .0020f, true, {.0025f, .009f, .030f}, 1.f}};
float asideOf(vec3 lo, vec3 hi) {      // metres from where people walk to a box
    const vec2 a{std::max(0.f, std::max(-560 - hi.x, lo.x - 470)), std::max(0.f, std::max(-640 - hi.y, lo.y - 760))}; return length(a); }
float campusOf(vec3 lo, vec3 hi) { const vec2 a{std::max(0.f, std::max(-260 - hi.x, lo.x - 260)), std::max(0.f, std::max(-330 - hi.y, lo.y - 330))}; return length(a); }      // and from the campus and Barnard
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
size_t lighter(const Shape& s, const std::vector<vec3>& at, const std::vector<float>& val, const Worth& w, const uint32_t* from, size_t n, uint32_t* to, float move, float crumb, bool locked, float least = 0) {
    if (n < 12 || move <= 0) { memcpy(to, from, n * 4); return n; } const float W[15] = {w.n, w.n, w.n, w.uv, w.uv, w.c, w.c, w.c, w.ex, w.ex, w.ex, w.ex, w.e, w.e, w.e}; size_t m = meshopt_simplifyWithAttributes(to, from, n, &at[0].x, at.size(), 12, val.data(), 60, W, s.e.empty() ? 12 : 15, nullptr, size_t(float(n) * least) / 3 * 3, move, (locked ? meshopt_SimplifyLockBorder : 0) | meshopt_SimplifySparse | meshopt_SimplifyErrorAbsolute, nullptr);
    if (crumb > 0 && m) { std::vector<uint32_t> t(to, to + m); const float sc = meshopt_simplifyScale(&at[0].x, at.size(), 12); m = meshopt_simplifyPrune(to, t.data(), m, &at[0].x, at.size(), 12, crumb / sc); } return m; }
}
void Cook::prepare() {
    Renderer& R = r; size_t ni = 0; for (auto& c : R.chunks) ni += c.count; R.parts.assign(1, {0, uint32_t(ni), uint8_t(NCLASS - 1)}); for (auto& c : R.chunks) c.part = c.parts = 0; auto own = [&](int what, int size) { if (!gData[what].empty()) big.push_back({what, size, gData[what].size() / size_t(size)}); };
    auto whole = [&](int what, GLuint b, int size, size_t most = ~size_t(0)) { const size_t n = std::min(most, bytesOf(b)); auto& D = gData[what]; D.resize(n); glBindBuffer(GL_COPY_READ_BUFFER, b); if (n) glGetBufferSubData(GL_COPY_READ_BUFFER, 0, GLsizeiptr(n), D.data()); own(what, size); };
    if (R.nGlass) { whole(GLASS_V, behind(R.vaoG, 0), 32); whole(GLASS_I, behind(R.vaoG, ~0u), 4); } if (R.nStain) { whole(STAIN_V, behind(R.vaoSt, 0), 32); whole(STAIN_I, behind(R.vaoSt, ~0u), 4); }
    put(gData[WALK_NODE], me.col.nodes.data(), me.col.nodes.size()); own(WALK_NODE, sizeof(Bvh::Node)); put(gData[WALK_TRI], me.col.tris.data(), me.col.tris.size()); own(WALK_TRI, sizeof(Bvh::Tri));
    if (tier > 2) { whole(STILL_V, R.vboS, 32); whole(STILL_E, behind(R.vaoS, 5), 8); whole(STILL_I, R.iboS, 4, ni * 4); whole(THING_V, R.vboP, 32); whole(THING_I, R.iboP, 4); return; }      // everything as it is: to cook the tiers from, without building again
    const Lean& L = kLean[tier]; const double t0 = nowSeconds();
    {   // the still world, square by square; within a square each run for itself, so that runs keep their place and nothing opens between them
        const Seen v(GL_ARRAY_BUFFER, R.vboS, bytesOf(R.vboS)), e(GL_COPY_READ_BUFFER, behind(R.vaoS, 5), bytesOf(behind(R.vaoS, 5))), i(GL_COPY_WRITE_BUFFER, R.iboS, bytesOf(R.iboS)); const Vtx* V = (const Vtx*)v.p; const uint64_t* E = (const uint64_t*)e.p; const uint32_t* I = (const uint32_t*)i.p; if (!V || !I) { fprintf(stderr, "cook: the buffers cannot be read\n"); return; }
        std::vector<Shape> out(R.cells.size()); std::vector<uint32_t> many(R.chunks.size(), 0); std::atomic<size_t> loose{0};
        parallelFor(int(R.cells.size()), [&](int c) {
            auto& C = R.cells[size_t(c)]; Shape s, o; std::unordered_map<uint32_t, uint32_t> id; std::vector<size_t> at{0}; for (int q = C.first; q < C.last; q++) { auto& h = R.chunks[size_t(q)]; for (uint32_t k = h.first; k < h.first + h.count; k++) { auto f = id.emplace(I[k], uint32_t(s.v.size())); if (f.second) { s.v.push_back(V[I[k]]); if (E && L.corners) s.e.push_back(E[I[k]]); } s.i.push_back(f.first->second); } at.push_back(s.i.size()); }
            weld(s); loose += s.v.size(); std::vector<vec3> P(s.v.size()); for (size_t k = 0; k < P.size(); k++) P[k] = s.v[k].p; const std::vector<float> val = values(s); const float far = asideOf(C.lo, C.hi), off = campusOf(C.lo, C.hi), move = L.move * (off > 0 ? 1.6f : 1.f) + far * L.far, crumb = L.crumb * (off > 0 ? 1.8f : 1.f) + far * L.crumbFar; std::vector<uint32_t> t; const Worth w{.03f, .06f, .10f, .08f, .05f};
            o.v = s.v; o.e = s.e; for (int q = C.first; q < C.last; q++) { const size_t a = at[size_t(q - C.first)], n = at[size_t(q - C.first) + 1] - a; t.resize(n); const size_t m = lighter(s, P, val, w, &s.i[a], n, t.data(), move, crumb, far <= 0); many[size_t(q)] = uint32_t(m); o.i.insert(o.i.end(), t.begin(), t.begin() + std::ptrdiff_t(m)); }
            if (!o.i.empty()) fetch(o); else o.v.clear(), o.e.clear(); out[size_t(c)] = std::move(o); }, 1);
        std::vector<Renderer::Chunk> kept; uint32_t base = 0; size_t to = 0; auto &DV = gData[STILL_V], &DE = gData[STILL_E], &DI = gData[STILL_I]; std::vector<Renderer::Cell> cells;
        for (size_t c = 0; c < R.cells.size(); c++) { auto C = R.cells[c]; auto& o = out[c]; const int first = int(kept.size()); size_t k0 = 0; C.lo = {1e9f, 1e9f, 1e9f}; C.hi = {-1e9f, -1e9f, -1e9f}; for (int q = C.first; q < C.last; q++) { const uint32_t m = many[size_t(q)]; if (!m) continue; auto h = R.chunks[size_t(q)]; h.first = uint32_t(to); h.count = m; h.cell = int(cells.size()); h.lo = {1e9f, 1e9f, 1e9f}; h.hi = {-1e9f, -1e9f, -1e9f}; for (size_t k = k0; k < k0 + m; k++) { h.lo = vmin(h.lo, o.v[o.i[k]].p); h.hi = vmax(h.hi, o.v[o.i[k]].p); } C.lo = vmin(C.lo, h.lo); C.hi = vmax(C.hi, h.hi); kept.push_back(h); k0 += m; to += m; }
            if (int(kept.size()) == first) continue; C.first = first; C.last = int(kept.size()); cells.push_back(C); for (auto& x : o.i) x += base; put(DI, o.i.data(), o.i.size()); put(DV, o.v.data(), o.v.size()); if (!o.e.empty()) put(DE, o.e.data(), o.e.size()); base += uint32_t(o.v.size()); o = {}; }
        fprintf(stderr, "cooked: still world %zu triangles of %zu, %zu corners of %zu (%zu differ), %.1fs\n", to / 3, ni / 3, size_t(base), bytesOf(R.vboS) / 32, loose.load(), nowSeconds() - t0); R.chunks.swap(kept); R.cells.swap(cells); R.parts[0].count = uint32_t(to); own(STILL_V, 32); own(STILL_E, 8); own(STILL_I, 4);
    }
    {   // the things, each version for itself
        const double t1 = nowSeconds(); const Seen v(GL_ARRAY_BUFFER, R.vboP, bytesOf(R.vboP)), i(GL_COPY_WRITE_BUFFER, R.iboP, bytesOf(R.iboP)); const Vtx* V = (const Vtx*)v.p; const uint32_t* I = (const uint32_t*)i.p; if (!V || !I) return; std::vector<Shape> out(R.pg.size() * 3); std::vector<size_t> was(out.size(), 0);
        parallelFor(int(R.pg.size() * 3), [&](int j) {
            const size_t k = size_t(j) / 3; const int l = j % 3; auto& G = R.pg[k]; const Proto& P = w.protos[k]; const auto& In = w.inst[k]; if (!G.count[l]) return; was[size_t(j)] = G.count[l] / 3; if (In.empty() && P.name.compare(0, 11, "fall_leaves")) return; const uint32_t* x = I + G.first[l]; uint32_t lo = ~0u, hi = 0; for (uint32_t q = 0; q < G.count[l]; q++) lo = std::min(lo, x[q]), hi = std::max(hi, x[q]);
            Shape s; s.v.assign(V + lo, V + hi + 1); for (uint32_t q = 0; q < G.count[l]; q++) s.i.push_back(x[q] - lo); weld(s); double hw = 0, hh = 0, sc = 0; for (auto& a : In) hw += std::fabs(a.hw), hh += std::fabs(a.hh), sc = std::max(sc, double(a.scale)); if (!In.empty()) hw /= double(In.size()), hh /= double(In.size()); if (sc <= 0) sc = 1;
            const int kind = R.kindP[k]; if (kind != 2 && P.name.rfind("wire_", 0) != 0) {      // cards of leaves say all with four corners each
                std::vector<vec3> at(s.v.size()); for (size_t q = 0; q < at.size(); q++) { const Vtx& a = s.v[q]; at[q] = a.p; if (kind == 0) at[q] += vec3{float(a.u * hw), 0, float(a.v * hh + (a.ex[0] - 128) / 127. * hw)}; } const std::vector<float> val = values(s); std::vector<uint32_t> t(s.i.size()); const float start = l ? P.dist[l - 1] : 0, move = (L.thing[l] + start * .0004f) / float(sc); const Worth w{kind == 1 ? .004f : .008f, kind == 0 ? 1.f : .01f, .02f, .25f, 0};
                t.resize(lighter(s, at, val, w, s.i.data(), s.i.size(), t.data(), move, kind == 1 ? 0 : move, false)); s.i.swap(t); }
            if (!s.i.empty()) { meshopt_optimizeVertexCache(s.i.data(), s.i.data(), s.i.size(), s.v.size()); fetch(s); } else s.v.clear(); out[size_t(j)] = std::move(s); }, 1);
        uint32_t base = 0, to = 0; size_t old = 0; auto &DV = gData[THING_V], &DI = gData[THING_I]; struct Row { size_t now, was, n; std::string name; size_t l[3]; }; std::vector<Row> rows; for (size_t k = 0; k < R.pg.size(); k++) { Row q{0, 0, w.inst[k].size(), w.protos[k].name, {0, 0, 0}}; for (int l = 0; l < 3; l++) { auto& o = out[k * 3 + size_t(l)]; auto& G = R.pg[k]; G.first[l] = to; G.count[l] = uint32_t(o.i.size()); for (auto& x : o.i) x += base; put(DI, o.i.data(), o.i.size()); put(DV, o.v.data(), o.v.size()); to += uint32_t(o.i.size()); base += uint32_t(o.v.size()); q.now += o.i.size() / 3; q.l[l] = o.i.size() / 3; q.was += was[k * 3 + size_t(l)]; o = {}; } old += q.was; rows.push_back(q); }
        std::sort(rows.begin(), rows.end(), [](const Row& a, const Row& b) { return a.now > b.now; }); fprintf(stderr, "cooked: things %u triangles of %zu, %u corners, %.1fs\n", to / 3, old, base, nowSeconds() - t1); if (getenv("COOKLIST")) for (auto& q : rows) if (q.was) fprintf(stderr, "  %-28s %8zu of %8zu (%zu %zu %zu), %zu copies\n", q.name.c_str(), q.now, q.was, q.l[0], q.l[1], q.l[2], q.n); own(THING_V, 32); own(THING_I, 4);
    }
}
#endif
