// Heads of their own for players: one more head of the model that side A's people have (src/face.cpp there; the same corners, places in the picture, bones, expressions), but made of data that comes while the game runs.
// All of them share what never differs (corners' places in the picture, bones, triangles, expressions, pores, eyes, hairs); each has a buffer of places and slopes and two pictures of its own, of any size.
#include <algorithm>
#include <cstring>
#include <map>
#include "gl.h"
#include "load.h"
#include "meter.h"
#include "ownhead.h"
#include "person.h"
#include "quality.h"
#include "render.h"
#include "stb_image.h"
bool packRead(const std::string& path, std::vector<uint8_t>& raw); void loadArray(GLuint& tex, const std::vector<std::string>& files, int size, bool bc, int kind);
struct OwnArt { using Prog = Renderer::Prog; };
namespace {
struct Corner { float p[3]; uint32_t n, t; uint16_t uv[2]; uint8_t b[4], w[4], x[4]; };      // as in the files
struct Own { float p[3]; int16_t n[4], t[4]; uint8_t x[4]; };      // what each head has for itself
struct Reach { uint32_t base = 0, corners = 0, first = 0, count = 0, solid = 0, shapes = 0; GLuint tex = 0; };
struct Slot { bool on = false; int build = 0; vec3 pivot[2], skin, hair, brow, iris[2]; float lid[2] = {1, 1}; GLuint vao = 0, vbo = 0, col = 0, own = 0, hVao = 0, hv = 0, hi = 0; uint32_t hf[4] = {0, 0, 0, 0}; };
struct { bool tried = false, ok = false; std::vector<std::string> name; vec3 pivot[2]; Reach r[3]; std::vector<Corner> v; std::vector<uint32_t> i; std::vector<uint32_t> whole /* corners in one place are one */, from[3] /* the corner of the finest range that each stands on */; std::vector<vec3> n0, c0 /* slopes of the mean head: in the file, and worked out from its places */, t0; uint32_t distinct = 0;
    GLuint fixed = 0, index = 0, nrm = 0, fine = 0; OwnArt::Prog p, sh; std::vector<Slot> slot; } OH;
template <class T> T take(const uint8_t*& p) { T t; memcpy(&t, p, sizeof t); p += sizeof t; return t; }
vec3 un(uint32_t n) { const auto f = [&](int s) { const int v = int(n >> s & 1023); return float(v > 511 ? v - 1024 : v) / 511.f; }; return normalize(vec3{f(0), f(10), f(20)}); }
}
int headShape(const char* n) { for (size_t k = 0; k < OH.name.size(); k++) if (OH.name[k] == n) return int(k); return -1; }
static bool readHeads() {      // the mean head: everything that all of them share
    if (OH.tried) return OH.r[0].corners > 0; OH.tried = true; std::vector<uint8_t> raw; if (!packRead(assetPath("assets/person/face/face.bin"), raw) || raw.size() < 64 || memcmp(raw.data(), "FACE\2\0\0\0", 8)) { fprintf(stderr, "no head\n"); return false; }
    const uint8_t* p = raw.data() + 8; for (auto& q : OH.pivot) q = take<vec3>(p); for (uint32_t k = take<uint32_t>(p); k; k--) { const int l = take<uint8_t>(p); OH.name.emplace_back((const char*)p, size_t(l)); p += l; } p += 60;
    for (auto& r : OH.r) { r.base = uint32_t(OH.v.size()); r.first = uint32_t(OH.i.size()); r.corners = take<uint32_t>(p); r.count = take<uint32_t>(p); r.solid = take<uint32_t>(p); r.shapes = take<uint32_t>(p); OH.v.resize(r.base + r.corners); memcpy(&OH.v[r.base], p, r.corners * sizeof(Corner)); p += r.corners * sizeof(Corner); for (uint32_t k = 0; k < r.count; k++) OH.i.push_back(r.base + take<uint32_t>(p));
        if (r.shapes) { const size_t m = size_t(r.shapes) * r.corners * 2; const int y = int((m + 2047) / 2048); std::vector<int16_t> t(size_t(y) * 2048 * 4); memcpy(t.data(), p, m * 8); p += m * 8; glGenTextures(1, &r.tex); glBindTexture(GL_TEXTURE_2D, r.tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA16I, 2048, y, 0, GL_RGBA_INTEGER, GL_SHORT, t.data()); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); } }
    // which corners stand in one place, and where those of the coarser ranges stand in the finest
    std::map<std::array<int, 4>, uint32_t> at; const auto key = [](const Corner& c, bool kind) { return std::array<int, 4>{int(std::lround(c.p[0] * 1e6)), int(std::lround(c.p[1] * 1e6)), int(std::lround(c.p[2] * 1e6)), kind ? c.x[0] : 0}; };
    const uint32_t n = OH.r[0].corners; OH.whole.resize(n); std::map<std::array<int, 4>, uint32_t> any; for (uint32_t k = 0; k < n; k++) { auto q = at.emplace(key(OH.v[k], true), uint32_t(at.size())); OH.whole[k] = q.first->second; any.emplace(key(OH.v[k], false), k); } OH.distinct = uint32_t(at.size());
    for (int r = 0; r < 3; r++) { OH.from[r].resize(OH.r[r].corners); for (uint32_t k = 0; k < OH.r[r].corners; k++) { const Corner& c = OH.v[OH.r[r].base + k]; if (!r) { OH.from[r][k] = k; continue; } auto f = any.find(key(c, false)); if (f != any.end()) { OH.from[r][k] = f->second; continue; } float best = 1e9f; for (uint32_t q = 0; q < n; q++) if (OH.v[q].x[0] == c.x[0]) { const float x = OH.v[q].p[0] - c.p[0], y = OH.v[q].p[1] - c.p[1], z = OH.v[q].p[2] - c.p[2], d = x * x + y * y + z * z; if (d < best) best = d, OH.from[r][k] = q; } } }      // lashes of the middle range are cards of their own: they go with the nearest of the finest
    OH.n0.resize(OH.v.size()); OH.t0.resize(OH.v.size()); for (size_t k = 0; k < OH.v.size(); k++) OH.n0[k] = un(OH.v[k].n), OH.t0[k] = un(OH.v[k].t);
    return true;
}
static void slopes(const std::vector<vec3>& at, std::vector<vec3>& out) {      // of the finest range, corners in one place together
    std::vector<vec3> s(OH.distinct, vec3{0, 0, 0}); for (uint32_t k = 0; k < OH.r[0].solid; k += 3) { const uint32_t a = OH.i[k], b = OH.i[k + 1], c = OH.i[k + 2]; const vec3 n = cross(at[b] - at[a], at[c] - at[a]); for (uint32_t q : {a, b, c}) s[OH.whole[q]] = s[OH.whole[q]] + n; }
    out.resize(at.size()); for (size_t k = 0; k < at.size(); k++) { const vec3 n = s[OH.whole[k]]; const float l = length(n); out[k] = l > 1e-12f ? n * (1 / l) : vec3{0, 0, 1}; }
}
void Renderer::headsLoad() {      // asked for with the first head
    if (OH.ok || !readHeads()) return;
    { std::vector<vec3> at; for (uint32_t k = 0; k < OH.r[0].corners; k++) at.push_back({OH.v[k].p[0], OH.v[k].p[1], OH.v[k].p[2]}); slopes(at, OH.c0); }
    const std::string at = "assets/person/face/"; const int q = tierNow() < 1 ? 4 : tierNow() < 2 ? 2 : 1; loadArray(OH.nrm, {assetPath(at + "skin_n.jpg")}, 4096 / q, bc, 1); loadArray(OH.fine, {assetPath(at + "fine_0eye_n.jpg"), assetPath(at + "fine_1hair_n.jpg")}, 1024 / std::min(q, 2), bc, 1);
    OH.p = build("face.vert", "face.frag"); OH.sh = build("face.vert", "face.frag", "#define SHADOW\n"); glBindVertexArray(0);
    glGenBuffers(1, &OH.fixed); glBindBuffer(GL_ARRAY_BUFFER, OH.fixed); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(OH.v.size() * sizeof(Corner)), OH.v.data(), GL_STATIC_DRAW); glGenBuffers(1, &OH.index); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, OH.index); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(OH.i.size() * 4), OH.i.data(), GL_STATIC_DRAW); OH.slot.resize(40); OH.ok = true;
}
static std::vector<uint8_t> half(const std::vector<uint8_t>& a, int s, bool light) {
    static std::vector<float> lin; static std::vector<uint8_t> code; if (lin.empty()) { lin.resize(256); for (int k = 0; k < 256; k++) { const float s_ = float(k) / 255; lin[size_t(k)] = s_ < .04045f ? s_ / 12.92f : std::pow((s_ + .055f) / 1.055f, 2.4f); } code.resize(4097); for (int k = 0; k <= 4096; k++) { const float l = float(k) / 4096; code[size_t(k)] = uint8_t((l < .0031308f ? l * 12.92f : 1.055f * std::pow(l, 1 / 2.4f) - .055f) * 255 + .5f); } }
    const size_t h = size_t(s / 2), n = size_t(s) * 4; std::vector<uint8_t> b(h * h * 4); for (size_t y = 0; y < h; y++) for (size_t x = 0; x < h; x++) for (size_t c = 0; c < 4; c++) { const uint8_t* p = &a[y * 2 * n + x * 8 + c]; b[(y * h + x) * 4 + c] = !light || c == 3 ? uint8_t((p[0] + p[4] + p[n] + p[n + 4] + 2) / 4) : code[size_t((lin[p[0]] + lin[p[4]] + lin[p[n]] + lin[p[n + 4]]) * 1024 + .5f)]; } return b;
}
static void picture(GLuint& t, std::vector<uint8_t> a, int s, bool light) {      // an array of one layer: face.frag asks for a layer, and so each head may have pictures of its own size
    if (t) glDeleteTextures(1, &t); glGenTextures(1, &t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, t); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); int l = 0; for (; s >= 1; l++, s /= 2) { glTexImage3D(GL_TEXTURE_2D_ARRAY, l, light ? 0x8C43 : GL_RGBA8, s, s, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, a.data()); if (s > 1) a = half(a, s, light); }
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, l - 1); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameterf(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_ANISOTROPY_EXT, 4); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_CLAMP_TO_EDGE);
}
int Renderer::headAdd(int slot, const HeadData& h) {
    headsLoad(); if (!OH.ok || slot < 0 || slot >= int(OH.slot.size()) || h.move.size() < size_t(OH.r[0].corners) * 3) return -1; Slot& s = OH.slot[size_t(slot)]; const double t0 = nowSeconds(); const uint32_t n = OH.r[0].corners;
    std::vector<vec3> at(n), c1; for (uint32_t k = 0; k < n; k++) at[k] = vec3{OH.v[k].p[0], OH.v[k].p[1], OH.v[k].p[2]} + vec3{float(h.move[k * 3]), float(h.move[k * 3 + 1]), float(h.move[k * 3 + 2])} * 5e-5f; slopes(at, c1);
    // the body it stands on: each bone's place there against the walker's, for whom the neck was made
    vec3 go[PB_BONES]; for (int b = 0; b < PB_BONES; b++) go[b] = personRestOf(h.build, b) - personRestOf(0, b); const vec3 up = go[PB_HEAD];
    std::vector<Own> v(OH.v.size()); const auto put = [](int16_t* o, vec3 a, float w = 0) { const float q[4] = {a.x, a.y, a.z, w}; for (int k = 0; k < 4; k++) o[k] = int16_t(std::lround(clampf(q[k], -1, 1) * 32767)); };
    for (int r = 0; r < 3; r++) for (uint32_t k = 0; k < OH.r[r].corners; k++) {
        const size_t e = OH.r[r].base + k; const Corner& c = OH.v[e]; const uint32_t f = OH.from[r][k]; vec3 p = at[f] + vec3{c.p[0] - OH.v[f].p[0], c.p[1] - OH.v[f].p[1], c.p[2] - OH.v[f].p[2]};
        const vec3 a = OH.c0[f], b = c1[f], x = cross(a, b); const float d = dot(a, b); const auto turn = [&](vec3 q) { return d < -.9f ? q : q * d + cross(x, q) + x * (dot(x, q) / (1 + d)); }; const bool card = c.x[0] == 2 || c.x[0] == 3; put(v[e].n, card ? OH.n0[e] : normalize(turn(OH.n0[e]))); put(v[e].t, card ? OH.t0[e] : normalize(turn(OH.t0[e])));
        vec3 m{0, 0, 0}; float w = 0; for (int q = 0; q < 4; q++) if (c.w[q]) { m = m + (c.b[q] < PB_BONES ? go[c.b[q]] : up) * float(c.w[q]); w += float(c.w[q]); } p = p + (c.x[0] == 1 ? up : m * (1 / std::max(w, 1.f))); v[e].p[0] = p.x; v[e].p[1] = p.y; v[e].p[2] = p.z; memcpy(v[e].x, c.x, 4); if (h.open.size() >= size_t(n) * 2 && !card) memcpy(v[e].x + 1, &h.open[size_t(f) * 2], 2); }
    const double t1 = nowSeconds();
    if (!s.vao) { glGenVertexArrays(1, &s.vao); glGenBuffers(1, &s.vbo); } glBindVertexArray(s.vao); const auto way = [](GLuint k, int n, GLenum t, bool nm, int stride, size_t o) { glEnableVertexAttribArray(k); glVertexAttribPointer(k, n, t, nm, stride, (void*)o); };
    glBindBuffer(GL_ARRAY_BUFFER, OH.fixed); const int F = sizeof(Corner), O = sizeof(Own); way(3, 2, GL_UNSIGNED_SHORT, true, F, 20); way(4, 4, GL_UNSIGNED_BYTE, false, F, 24); way(5, 4, GL_UNSIGNED_BYTE, true, F, 28); glBindBuffer(GL_ARRAY_BUFFER, s.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(Own)), v.data(), GL_STATIC_DRAW); way(0, 3, GL_FLOAT, false, O, 0); way(1, 4, GL_SHORT, true, O, 12); way(2, 4, GL_SHORT, true, O, 20); way(6, 4, GL_UNSIGNED_BYTE, false, O, 28); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, OH.index); glBindVertexArray(0);
    picture(s.col, h.colour, h.size, true); picture(s.own, h.own, h.fine, false); const double t2 = nowSeconds();
    for (int k = 0; k < 2; k++) { s.pivot[k] = h.pivot[k] + up; static const int UP[2] = {490, 3367}, LOW[2] = {503, 3380}; const auto open = [&](auto&& z) { return z(UP[k]) - z(LOW[k]); }; s.lid[k] = clampf(open([&](int q) { return at[size_t(q)].z; }) / std::max(1e-4f, open([&](int q) { return OH.v[size_t(q)].p[2]; })), .3f, 2.f); }
    if (h.hair >= 0 && h.hair < int(gHair.size()) && !gHair[size_t(h.hair)].v[0].empty()) {      // a head of hair that was made for another skull
        const double t3 = nowSeconds(); const HairStock& q = gHair[size_t(h.hair)]; static std::map<int, SkullMap> under; auto it = under.find(h.hair / 2); if (it == under.end()) { SkullMap m; m.make(gHair[size_t(h.hair)].skull.data(), q.skull.size(), q.tri.data(), q.tri.size(), q.eye); it = under.emplace(h.hair / 2, m).first; }
        std::vector<uint32_t> skin; for (uint32_t k = 0; k + 2 < OH.r[0].solid; k += 3) if (OH.v[OH.i[k]].x[0] == 0) skin.insert(skin.end(), {OH.i[k], OH.i[k + 1], OH.i[k + 2]}); SkullMap mine; mine.make(at.data(), n, skin.data(), skin.size(), (h.pivot[0] + h.pivot[1]) * .5f);
        std::vector<HairCorner> hv; std::vector<uint32_t> hi; hairLay(q, it->second, mine, up, h.fit, hv, hi, s.hf); const double t4 = nowSeconds(); if (!s.hVao) glGenVertexArrays(1, &s.hVao), glGenBuffers(1, &s.hv), glGenBuffers(1, &s.hi); glBindVertexArray(s.hVao); glBindBuffer(GL_ARRAY_BUFFER, s.hv); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(hv.size() * sizeof(HairCorner)), hv.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s.hi); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(hi.size() * 4), hi.data(), GL_STATIC_DRAW);
        const int C = sizeof(HairCorner); way(0, 3, GL_FLOAT, false, C, 0); way(1, 4, GL_INT_2_10_10_10_REV, true, C, 12); way(2, 2, GL_UNSIGNED_SHORT, true, C, 16); way(3, 4, GL_UNSIGNED_BYTE, false, C, 20); way(4, 4, GL_UNSIGNED_BYTE, true, C, 24); way(5, 4, GL_UNSIGNED_BYTE, false, C, 28); glDisableVertexAttribArray(6); glBindVertexArray(0);
        fprintf(stderr, "hair %d: laid in %.2f ms, %zu corners, %u + %u + %u triangles, %zu KB\n", h.hair, (t4 - t3) * 1e3, hv.size(), s.hf[1] / 3, (s.hf[2] - s.hf[1]) / 3, (s.hf[3] - s.hf[2]) / 3, (hv.size() * sizeof(HairCorner) + hi.size() * 4) / 1024); }
    else s.hf[3] = 0;
    s.build = h.build; s.skin = h.skin; s.hair = h.strand; s.brow = h.brow; s.iris[0] = h.iris[0]; s.iris[1] = h.iris[1]; s.on = true; bound = false;
    fprintf(stderr, "head %d: corners %.2f ms, card %.2f ms, %zu KB of corners, pictures %d and %d, lids %.2f %.2f\n", slot, (t1 - t0) * 1e3, (t2 - t1) * 1e3, v.size() * sizeof(Own) / 1024, h.size, h.fine, s.lid[0], s.lid[1]); return slot;
}
void Renderer::headDrop(int slot) { if (slot < 0 || slot >= int(OH.slot.size())) return; Slot& s = OH.slot[size_t(slot)]; if (s.vao) glDeleteVertexArrays(1, &s.vao), glDeleteBuffers(1, &s.vbo), glDeleteTextures(1, &s.col), glDeleteTextures(1, &s.own); s = Slot(); }
void Renderer::headsDraw(Prog& p, const std::function<int(const PersonDraw&)>& range, bool shadow) {
    if (!OH.ok) return; bool any = false;
    for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; if (!d.head || d.head > int(OH.slot.size()) || !OH.slot[size_t(d.head - 1)].on || (!shadow && d.noHead)) continue; const int l = range(d); if (l < 0) continue; const Slot& s = OH.slot[size_t(d.head - 1)]; const Reach& r = OH.r[l];
        if (!any) { any = true; glUseProgram(p.id); bind(0, GL_TEXTURE_2D, folk.bones, p, "uBones"); if (!shadow) bind(3, GL_TEXTURE_2D_ARRAY, OH.nrm, p, "uSkinN"), bind(4, GL_TEXTURE_2D_ARRAY, OH.fine, p, "uFine"); glDisable(GL_CULL_FACE); }
        glBindVertexArray(s.vao); vec4 mien[8]; for (auto& q : mien) q = {0, 0, 0, 0}; int n = 0; if (r.shapes) for (int q = 0; q < int(r.shapes) && n < 8; q++) if (d.mien[q] != 0) mien[n++] = {float(q), d.mien[q] * (q < 2 ? s.lid[q] : 1.f), 0, 0};
        bind(1, GL_TEXTURE_2D, r.tex ? r.tex : OH.r[0].tex, p, "uShapes"); glUniform3fv(p.u("uPivot"), 2, &s.pivot[0].x); glUniform1i(p.u("uRow"), k); glUniform1i(p.u("uBase"), int(r.base)); glUniform1i(p.u("uCount"), int(r.corners)); glUniform4fv(p.u("uMien"), 8, &mien[0].x); glUniform2f(p.u("uGaze"), d.gaze.x, d.gaze.y);
        if (!shadow) { bind(2, GL_TEXTURE_2D_ARRAY, s.col, p, "uSkinC"); bind(5, GL_TEXTURE_2D_ARRAY, s.own, p, "uOwn"); glUniform1i(p.u("uTone"), 0); glUniform3fv(p.u("uIris"), 2, &s.iris[0].x); glUniform1f(p.u("uPupil"), 3.f - 1.25f * clampf(this->F.sunDir.z * 6 + 1, 0, 1)); glUniform3f(p.u("uHair"), s.hair.x, s.hair.y, s.hair.z); glUniform3f(p.u("uBrow"), s.brow.x, s.brow.y, s.brow.z); }
        const uint32_t count = shadow ? r.solid : r.count; glDrawElements(GL_TRIANGLES, GLsizei(count), GL_UNSIGNED_INT, (void*)(size_t(r.first) * 4)); gMeter.draws++; gMeter.tris += long(count / 3); stats[1]++; stats[2] += int(count / 3); if (gPeopleCost.on) { gPeopleCost.draws += !shadow; (shadow ? gPeopleCost.casts : gPeopleCost.tris) += int(count / 3); } }
    if (any) {      // the hair, with the program of all people
        Prog& q = shadow ? folk.sh : folk.p; bool on = false; for (int k = 0; k < folk.n; k++) { const PersonDraw& d = people[size_t(k)]; if (!d.head || d.head > int(OH.slot.size()) || d.capOn || (!shadow && d.noHead)) continue; const Slot& s = OH.slot[size_t(d.head - 1)]; const int l = range(d); if (!s.on || !s.hf[3] || l < 0) continue;
            if (!on) { on = true; glUseProgram(q.id); bind(0, GL_TEXTURE_2D_ARRAY, folk.alb, q, "uAlb"); bind(1, GL_TEXTURE_2D_ARRAY, folk.nrm, q, "uNrm"); bind(2, GL_TEXTURE_2D, folk.bones, q, "uBones"); bind(3, GL_TEXTURE_2D_ARRAY, folk.face ? folk.face : folk.alb, q, "uFace"); bind(4, GL_TEXTURE_2D_ARRAY, folk.shape ? folk.shape : folk.nrm, q, "uShape"); }
            glBindVertexArray(s.hVao); glVertexAttrib4f(6, float(k), 0, 0, 1); const uint32_t c = s.hf[l + 1] - s.hf[l]; glDrawElements(GL_TRIANGLES, GLsizei(c), GL_UNSIGNED_INT, (void*)(size_t(s.hf[l]) * 4)); gMeter.draws++; gMeter.tris += long(c / 3); stats[1]++; stats[2] += int(c / 3); }
        glEnable(GL_CULL_FACE); glBindVertexArray(0); }
}
void Renderer::headsSee(const Camera& cam, const vec4 pl[6]) {
    if (!OH.ok) return; const float k = std::tan(cam.fov * PI / 360) / .52f * gQ.people;
    headsDraw(OH.p, [&](const PersonDraw& d) { const vec3 c = d.at + vec3{0, 0, 1.6f * d.height}; for (int q = 0; q < 6; q++) if (pl[q].x * c.x + pl[q].y * c.y + pl[q].z * c.z + pl[q].w < -.4f * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return -1; const float z = length(c - cam.p) * k; return z < 2.4f ? 0 : z < 8 ? 1 : 2; }, false);
}
void Renderer::headsCast(const mat4& m, int map) { if (!OH.ok) return; glUseProgram(folk.sh.id); glUniformMatrix4fv(folk.sh.u("uLVP"), 1, 0, m.m); glUseProgram(OH.sh.id); glUniformMatrix4fv(OH.sh.u("uLVP"), 1, 0, m.m); const float r = std::sqrt(m.m[0] * m.m[0] + m.m[4] * m.m[4] + m.m[8] * m.m[8]) + 1; headsDraw(OH.sh, [&](const PersonDraw& d) { const vec4 q = m * vec4{d.at.x, d.at.y, d.at.z + 1.6f, 1}; return std::fabs(q.x) < r && std::fabs(q.y) < r ? (map ? 2 : 1) : -1; }, true); }
// ---- a file of the trial: "OWNH", u32 version 1, u32 corners, side of the colour picture, side of the second, bytes of either; pivots, five colours; the moves; the two pictures as JPEG or PNG (the colour's alpha: a third one, as wide)
bool headRead(const uint8_t* f, size_t n, HeadData& h) {
    if (n < 40 || memcmp(f, "OWNH", 4) || (f[4] != 1 && f[4] != 2)) return false; const uint8_t* p = f + 8; const uint32_t c = take<uint32_t>(p), b0 = take<uint32_t>(p), b1 = take<uint32_t>(p), b2 = take<uint32_t>(p); for (vec3* q : {&h.pivot[0], &h.pivot[1], &h.skin, &h.strand, &h.brow, &h.iris[0], &h.iris[1]}) *q = take<vec3>(p); const size_t op = f[4] == 2 ? size_t(c) * 2 : 0; if (size_t(p - f) + c * 6 + op + b0 + b1 + b2 > n) return false;
    h.move.resize(size_t(c) * 3); memcpy(h.move.data(), p, c * 6); p += c * 6; h.open.assign(p, p + op); p += op; int w, hh, k; uint8_t* a = stbi_load_from_memory(p, int(b0), &w, &hh, &k, 4); p += b0; int w2, h2; uint8_t* o = stbi_load_from_memory(p, int(b1), &w2, &h2, &k, 4); p += b1; int w3 = 0, h3 = 0; uint8_t* t = b2 ? stbi_load_from_memory(p, int(b2), &w3, &h3, &k, 1) : nullptr; if (!a || !o || w != hh || w2 != h2) return false;
    h.size = w; h.fine = w2; h.colour.assign(a, a + size_t(w) * w * 4); h.own.assign(o, o + size_t(w2) * w2 * 4); for (size_t i = 0; i < size_t(w) * w; i++) h.colour[i * 4 + 3] = t && w3 == w ? t[i] : 255; for (size_t i = 0; i < size_t(w2) * w2; i++) { uint8_t* q = &h.own[i * 4]; const uint8_t nx = q[0], ny = q[1], r = q[2]; q[0] = r; q[1] = ny; q[2] = r; q[3] = nx; } stbi_image_free(a); stbi_image_free(o); stbi_image_free(t); return true;
}
bool headLine(const std::string& l, Renderer& r) {      // in lists of --shots, for the last person named: own FILE [look:LEFT,UP] [eyeBlinkLeft=1 ...]
    static int slot = 0; if (l.rfind("own ", 0) || r.people.empty()) return false; PersonDraw& d = r.people.back(); char w[400]; int n = 0; bool first = true;
    for (const char* c = l.c_str() + 4; sscanf(c, "%399s%n", w, &n) == 1; c += n, first = false) { if (first) { std::vector<uint8_t> f; HeadData h; if (!readFile(w, f) || !headRead(f.data(), f.size(), h)) { fprintf(stderr, "not a head: %s\n", w); return true; } h.build = d.build; if (const char* q = strstr(l.c_str(), "hair:")) { int b = 0, s = 0; if (sscanf(q + 5, "%d,%d,%f,%f", &b, &s, &h.fit.puff, &h.fit.down) >= 2) h.hair = b * 2 + s; } if (r.headAdd(slot, h) >= 0) { d.head = slot + 1; d.hairC = h.strand; const vec3 t = h.skin; static const vec3 ARM[8] = {{.558f, .314f, .209f}, {.178f, .105f, .068f}, {.434f, .266f, .188f}, {.456f, .283f, .205f}, {.138f, .082f, .056f}, {.156f, .084f, .054f}, {.366f, .223f, .159f}, {.423f, .266f, .198f}}; /* arms in each body's own picture */ const vec3 q = ARM[d.build & 7]; d.skin = {t.x / q.x, t.y / q.y, t.z / q.z}; slot = (slot + 1) % 40; } } else if (!strncmp(w, "hair:", 5)) {} else if (sscanf(w, "look:%f,%f", &d.gaze.x, &d.gaze.y) == 2) {} else if (char* e = strchr(w, '=')) { *e = 0; if (const int k = headShape(w); k >= 0) d.mien[k] = float(atof(e + 1)); else fprintf(stderr, "no expression %s\n", w); } }
    return true;
}
// ---- the trial in a browser: files of heads by number, and people who stand about with them
static std::map<int, std::vector<uint8_t>> gCame; static std::vector<PersonDraw> gStand; static Renderer* gWith = nullptr; static bool gStill = false; static std::map<int, int> gWig;
void headsTrial(Renderer& r, std::vector<PersonDraw>& to) {      // before the matrices of everybody are sent
    gWith = &r; if (!gCame.empty()) { auto it = gCame.begin(); HeadData h; if (headRead(it->second.data(), it->second.size(), h)) { h.build = it->first >> 8; if (auto w = gWig.find(it->first & 255); w != gWig.end()) h.hair = w->second; const vec3 strand = h.strand; for (auto& d : gStand) if (d.head == (it->first & 255) + 1) d.hairC = strand; r.headAdd(it->first & 255, h); } gCame.erase(it); }      // one in a frame
    if (gStand.empty() || (!to.empty() && to.back().trial)) return; const double t = gStill ? 3. : nowSeconds(); int k = 0; for (PersonDraw d : gStand) { PersonIn in; in.clip = personClip("wait"); in.build = d.build; in.time = float(t) + 7.f * float(k++); in.phase = in.time / std::max(.1f, personClipTime(in.clip)); in.hang = 1; personPose(in, d.now); d.before = d.now; const double b = std::fmod(t + k * 1.7, 4.2); d.mien[0] = d.mien[1] = b < .16 ? float(1 - std::fabs(b - .08) / .08) : 0.f; d.trial = true; to.push_back(d); }
}
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
extern "C" {
EMSCRIPTEN_KEEPALIVE void trial_head(int slot, int build, const uint8_t* f, int n) { gCame[slot | build << 8].assign(f, f + n); }
EMSCRIPTEN_KEEPALIVE void trial_person(int slot, int build, float x, float y, float z, float yaw, int outfit) { PersonDraw d; d.at = d.at0 = {x, y, z}; d.yaw = d.yaw0 = yaw; d.build = uint8_t(build); d.head = slot + 1; d.outfit = uint8_t(outfit); d.skin = personSkin(build); d.top = {.42f, .40f, .37f}; d.legs = {.06f, .10f, .22f}; d.shoes = {.5f, .49f, .46f}; gStand.push_back(d); }
EMSCRIPTEN_KEEPALIVE void trial_still(int on) { gStill = on; if (on) gQ.least = gQ.scale = 1; }
EMSCRIPTEN_KEEPALIVE void trial_hair(int slot, int kind) { gWig[slot] = kind; }
EMSCRIPTEN_KEEPALIVE void trial_none() { gStand.clear(); }
}
#endif
