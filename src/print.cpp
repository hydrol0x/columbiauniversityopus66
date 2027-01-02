#include <cstring>
#include <unordered_map>
#include <map>
#include "cook.h"
#include "kept.h"
#include "load.h"
#include "print.h"
#include "inside.h"
#include "lists.h"
#include "meter.h"
#include "render.h"
#include "sight.h"
#include "stb_dxt.h"
#include "blocks4.h"
#include "stb_image.h"
int gInkWear = 60; float gInkGloss = .5f, gInkFar = 560;
// ---- the pictures: where each letter stands (print.bin) and each drawing (art.txt: name, layer, x0 y0 x1 y1 in texels of a sheet of ART, foot first)
namespace {
const int ART = 2048; struct Cell { float b[4]; uint16_t t[4]; }; struct Cells { std::map<int, Cell> c; std::map<std::string, std::array<int, 5>> art; int W = 0, H = 0, layers = 0; float cap = 0, pad = 0; };
const Cells& sheets() {
    static Cells C; static bool done = false; if (done) return C; done = true; Reader r; if (!readFile(assetPath("assets/type/print.bin"), r.d)) { fprintf(stderr, "assets/type/print.bin missing: no print\n"); return C; }
    uint32_t n = r.get<uint32_t>(); C.W = int(r.get<uint32_t>()); C.H = int(r.get<uint32_t>()); C.cap = r.get<float>(); C.pad = r.get<float>(); for (uint32_t k = 0; k < n; k++) { int f = r.get<uint16_t>(), c = r.get<uint16_t>(); r.get<float>(); Cell q; for (float& v : q.b) v = r.get<float>(); for (auto& v : q.t) v = r.get<uint16_t>(); C.c[f << 16 | c] = q; }
    std::vector<uint8_t> t; if (readFile(assetPath("assets/type/art.txt"), t)) { std::string s(t.begin(), t.end()); size_t p = 0; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); char nm[64]; int v[5]; if (sscanf(s.substr(p, e - p).c_str(), "%63s %d %d %d %d %d", nm, v, v + 1, v + 2, v + 3, v + 4) == 6) { C.art[nm] = {v[0], v[1], v[2], v[3], v[4]}; C.layers = std::max(C.layers, v[0] + 1); } p = e + 1; } }
    return C;
}
uint8_t b8(float v) { return uint8_t(clampf(v * 255 + .5f, 0, 255)); }
void tintOf(Ink& i, Tint t, float a = 1) { i.c[0] = t.r; i.c[1] = t.g; i.c[2] = t.b; i.c[3] = b8(a); }
void push(MeshBuilder& b, Ink i) { i.o = b.xf(i.o); i.r = b.xn(i.r) * b.scl; i.u = b.xn(i.u) * b.scl; i.far *= b.scl; b.ink->push_back(i); }
}
bool printed(const MeshBuilder& b, const Type& t) { return b.ink && (t.cut == INK ? t.cap <= .33f : t.cap < .045f); }
void letter(MeshBuilder& b, int f, int code, vec3 o, vec3 r, vec3 u, const Type& t, float gloss) {
    auto& C = sheets().c; auto it = C.find(f << 16 | code); if (it == C.end()) return; const Cell& q = it->second; Ink i; i.o = o + r * q.b[0] + u * q.b[1]; i.r = r * (q.b[2] - q.b[0]); i.u = u * (q.b[3] - q.b[1]);
    if (t.cut == RAISED) i.o = i.o + normalize(cross(r, u)) * std::min(t.depth, .004f); memcpy(i.uv, q.t, 8); tintOf(i, t.ink); i.k[0] = t.cut == RAISED ? K_CAST : t.cut == INCISED ? K_CUT : K_GLYPH; i.k[1] = uint8_t(int(gloss * 127) << 1 | (t.m == M_SIGN && t.glows)); i.k[3] = uint8_t(gInkWear); i.far = length(u) * gInkFar; push(b, i);
}
void coat(MeshBuilder& b, const Spot& s, float w, float h, const Coat& c) {
    if (!b.ink) return; vec3 r = normalize(s.r), u = normalize(s.u); Ink i; i.o = s.o - r * (w / 2) - u * (h / 2); i.r = r * w; i.u = u * h; tintOf(i, c.t, c.a); i.k[0] = c.k; i.k[1] = uint8_t(int(c.gloss * 127) << 1 | c.lit); i.k[2] = uint8_t(c.seed); i.k[3] = uint8_t(c.wear); i.uv[0] = uint16_t(clampf(c.r, 0, 1) * 65535); i.uv[1] = uint16_t(clampf(c.w, 0, 1) * 65535);
    i.far = c.far > 0 ? c.far : c.k == K_FRAME ? std::max(20.f, c.w * 2400) : c.k == K_GRIME || c.k == K_DROPS || c.k == K_GHOST || c.k == K_SHADE ? 26 : std::max(w, h) * 420; if (w * h > 0 && c.far <= 0 && c.k <= K_BRUSHED) i.far = std::min(std::max(i.far, 3.f), 400.f); push(b, i);
}
void coat(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const Coat& c) { coat(b, ahead((x0 + x1) / 2, y, (z0 + z1) / 2), x1 - x0, z1 - z0, c); }
void mark(MeshBuilder& b, const Spot& m, Sign s, float size, Tint t, float turn, float gloss) {
    if (!b.ink) return; vec3 r = normalize(m.r), u = normalize(m.u), R = r * std::cos(turn) + u * std::sin(turn), U = u * std::cos(turn) - r * std::sin(turn); Type y; y.ink = t; y.cap = size; y.m = M_PAINT; letter(b, T_SIGNS, s, m.o - R * (size / 2) - U * (size / 2), R * size, U * size, y, gloss);
}
bool artAt(const char* name, int at[5]) { auto& C = sheets(); auto it = C.art.find(name); if (it == C.art.end()) return false; for (int k = 0; k < 5; k++) at[k] = it->second[size_t(k)]; return true; }
void art(MeshBuilder& b, float x0, float x1, float z0, float z1, float y, const char* name, float gloss, int wear) {
    auto& C = sheets(); auto it = C.art.find(name); if (!b.ink || it == C.art.end()) { if (b.ink) fprintf(stderr, "no drawing %s\n", name); return; } auto& a = it->second; Ink i; i.o = {x0, y, z0}; i.r = {x1 - x0, 0, 0}; i.u = {0, 0, z1 - z0}; tintOf(i, {255, 255, 255}); i.k[0] = K_ART; i.k[1] = uint8_t(int(gloss * 127) << 1); i.k[2] = uint8_t(a[0]); i.k[3] = uint8_t(wear); for (int k = 0; k < 4; k++) i.uv[k] = uint16_t(a[size_t(k) + 1]); i.far = std::max(x1 - x0, z1 - z0) * 420; push(b, i);
}
void poster(MeshBuilder& b, const Spot& s, float w, float h, const char* name) {
    auto& C = sheets(); auto it = C.art.find(name); if (!b.ink || it == C.art.end()) { if (b.ink) fprintf(stderr, "no drawing %s\n", name); return; } auto& a = it->second; const vec3 r = normalize(s.r), u = normalize(s.u); Ink i; i.o = s.o - r * (w / 2) - u * (h / 2); i.r = r * w; i.u = u * h; tintOf(i, {255, 255, 255}); i.k[0] = K_BILL; i.k[1] = uint8_t(int(.62f * 127) << 1); i.k[2] = uint8_t(a[0]); i.k[3] = 20; for (int k = 0; k < 4; k++) i.uv[k] = uint16_t(a[size_t(k) + 1]); i.far = h * 420; push(b, i);
}
// ---- the pass
void Renderer::loadPrint(World& w) {
    auto& P = print; std::vector<Ink> all;
    kept::part("print", [&] { auto close = [&](size_t from) { if (all.size() == from) return; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; float far = 0; for (size_t k = from; k < all.size(); k++) { const Ink& i = all[k]; for (vec3 p : {i.o, i.o + i.r, i.o + i.u, i.o + i.r + i.u}) { lo = vmin(lo, p); hi = vmax(hi, p); } far = std::max(far, i.far); } P.g.push_back({uint32_t(from), uint32_t(all.size() - from), lo, hi, far}); };
    size_t from = 0; for (const Ink& i : w.ink) { if (all.size() > from && (length(i.o - all[from].o) > 4 || all.size() - from > 400)) { close(from); from = all.size(); } all.push_back(i); } close(from);
    for (size_t k = 0; k < w.protos.size(); k++) { auto& I = w.protos[k].ink; if (I.empty()) continue; for (const Inst& q : w.inst[k]) { const float c = std::cos(q.yaw), s = std::sin(q.yaw); const auto& P_ = w.protos[k]; const int e = P_.vehicle || P_.tree || P_.foliage || P_.veil ? 0 : q.ex[3]; const float da = float(e & 15) * .39269908f, dt = float(e >> 4) * .0034907f, lx = dt * std::cos(da), ly = dt * std::sin(da); /* out of plumb with the thing it is on, as gbuffer.vert has it: on every letter box and meter the print stood upright beside the leaning steel */ auto R = [&](vec3 v) { v = v * q.scale; v.x += lx * v.z; v.y += ly * v.z; return vec3{v.x * c - v.y * s, v.x * s + v.y * c, v.z}; }; from = all.size(); for (Ink i : I) { i.o = q.p + R(i.o); i.r = R(i.r); i.u = R(i.u); i.far *= q.scale; if (i.k[0] >= K_BOARD && i.k[0] != K_BILL && i.k[0] != K_PRINT) i.k[2] = uint8_t(i.k[2] + int(std::fabs(q.p.x * 7 + q.p.y * 13))); all.push_back(i); } close(from); } }
    for (Ink& i : all) for (int k = 0; k < 3; k++) { const float c = i.c[k] / 255.f; i.c[k] = b8(c * std::sqrt(.3f * c + .7f)); }      // as gbuffer.frag reads a tint
    }, all, P.g); std::vector<Ink>().swap(w.ink); for (auto& p : w.protos) std::vector<Ink>().swap(p.ink);
    if (all.empty() || !sheets().W) return;
    glGenVertexArrays(1, &P.vao); glBindVertexArray(P.vao); glGenBuffers(1, &P.vbo); glBindBuffer(GL_ARRAY_BUFFER, P.vbo); stillBuffer(GL_ARRAY_BUFFER, all.size() * sizeof(Ink), all.data()); for (int k = 0; k < 7; k++) { glEnableVertexAttribArray(GLuint(k)); glVertexAttribDivisor(GLuint(k), 1); } glBindVertexArray(0);
    printPictures(); fprintf(stderr, "print: %zu pieces in %zu places, %d drawings\n", all.size(), P.g.size(), int(sheets().art.size()));
}
static void lettersLooked() { glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 5); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_MAX_ANISOTROPY_EXT, 8); }
// bits: some lines of the picture at a time, where a helper of the page has unpacked it (web/loader-worker.js); true: there is more
bool Renderer::printLetters(bool bits) {
    static std::vector<uint8_t> px4; static GLuint made = 0; static int row = 0, w = 0, h = 0; if (!px4.empty()) {
        const int m = std::min(160, h - row); std::vector<uint8_t> rg(size_t(w) * size_t(m) * 2); const uint8_t* s = &px4[12 + size_t(row) * size_t(w) * 4]; for (size_t k = 0; k < rg.size() / 2; k++) rg[k * 2] = s[k * 4], rg[k * 2 + 1] = s[k * 4 + 1]; glBindTexture(GL_TEXTURE_2D, made); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, row, w, m, GL_RG, GL_UNSIGNED_BYTE, rg.data()); if ((row += m) < h) return true; lettersLooked(); print.tex = made; std::vector<uint8_t>().swap(px4); return false; }
    auto& P = print; if (!P.vao) { glGenVertexArrays(1, &P.vao); glBindVertexArray(P.vao); for (GLuint k = 0; k < 7; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); } glBindVertexArray(0); }
    if (!P.p.id || !web) P.p = build("print.vert", "print.frag"); std::vector<uint8_t> f; int x, y, n;
    if (!readFile(assetPath("assets/type/print.png"), f)) return false;
    if (bits && f.size() > 12 && !memcmp(f.data(), "PXLS", 4)) { memcpy(&w, &f[4], 4); memcpy(&h, &f[8], 4); if (w > 0 && h > 0 && f.size() == size_t(w) * size_t(h) * 4 + 12 && w % 2 == 0) { px4.swap(f); row = 0; glGenTextures(1, &made); glBindTexture(GL_TEXTURE_2D, made); glTexImage2D(GL_TEXTURE_2D, 0, GL_RG8, w, h, 0, GL_RG, GL_UNSIGNED_BYTE, nullptr); return true; } }
    if (uint8_t* px = stbi_load_from_memory(f.data(), int(f.size()), &x, &y, &n, 3)) {
        std::vector<uint8_t> rg(size_t(x) * y * 2); for (size_t k = 0; k < size_t(x) * y; k++) { rg[k * 2] = px[k * 3]; rg[k * 2 + 1] = px[k * 3 + 1]; } stbi_image_free(px); glGenTextures(1, &P.tex); glBindTexture(GL_TEXTURE_2D, P.tex); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_RG8, x, y, 0, GL_RG, GL_UNSIGNED_BYTE, rg.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); lettersLooked(); } return false;
}
static void artLooked(int LV) { glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, LV - 1); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_CLAMP_TO_EDGE); glTexParameterf(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_ANISOTROPY_EXT, 8); }
// A row of blocks of a sheet s wide, packed; a row of the sheet half as wide
static void sheetRow(const uint8_t* a, int s, int by, uint8_t* d) { for (int bx = 0; bx < s / 4; bx++) { uint8_t k[64]; for (int r = 0; r < 4; r++) memcpy(k + r * 16, &a[(size_t(by * 4 + r) * size_t(s) + size_t(bx) * 4) * 4], 16); packBlock(d + size_t(bx) * 8, k, false, STB_DXT_HIGHQUAL); } }
static void halfRow(const uint8_t* a, int s, int r, uint8_t* h) { for (int c = 0; c < s / 2; c++) for (int q = 0; q < 4; q++) { float t = 0; for (int e = 0; e < 4; e++) { float g = a[(size_t(r * 2 + (e >> 1)) * size_t(s) + size_t(c * 2 + (e & 1))) * 4 + size_t(q)] / 255.f; t += g * g; } h[size_t(c) * 4 + size_t(q)] = b8(std::sqrt(t / 4)); } }
// One drawn sheet with all its levels, packed: into the place of layer l in rows that hold L of them
static bool sheetIn(int l, int L, int LV, bool bc, std::vector<std::vector<uint8_t>>& lev) {
    int x, y, n; std::vector<uint8_t> f; auto size = [&](int s) { return bc ? size_t(s / 4) * size_t(s / 4) * 8 : size_t(s) * size_t(s) * 4; }; if (lev.empty()) for (int v = 0, s = ART; v < LV; v++, s /= 2) lev.push_back(std::vector<uint8_t>(size(s) * size_t(L), 128));
    const int at = L > 1 ? l : 0;
    if (!readFile(assetPath("assets/type/art" + std::to_string(l) + ".png"), f)) return false; uint8_t* px = stbi_load_from_memory(f.data(), int(f.size()), &x, &y, &n, 4); if (!px) return false; if (x != ART || y != ART) { fprintf(stderr, "art%d.png is not %d wide and high\n", l, ART); stbi_image_free(px); return false; }
    std::vector<uint8_t> small; const uint8_t* a = px; for (int v = 0, s = ART; v < LV; v++, s /= 2) {
        uint8_t* d = &lev[size_t(v)][size(s) * size_t(at)]; if (!bc) memcpy(d, a, size(s)); else parallelFor(s / 4, [&](int by) { sheetRow(a, s, by, d + size_t(by) * size_t(s / 4) * 8); });
        if (s > 1) { std::vector<uint8_t> h(size_t(s / 2) * size_t(s / 2) * 4); parallelFor(s / 2, [&](int r) { halfRow(a, s, r, &h[size_t(r) * size_t(s / 2) * 4]); }); if (px) stbi_image_free(px), px = nullptr; small = std::move(h); a = small.data(); } }
    if (px) stbi_image_free(px); return true;
}
#ifdef __EMSCRIPTEN__
// Blocks of 8 bytes go by way of a buffer, never from the page's own memory: there the simulated iPhone's Safari takes 16 bytes for each (ETC2 without alpha), and draws rubbish or dies reading past the end. Steps from v on, all from the front of d
static void sheetSent(const std::vector<uint8_t>& d, int steps, int v, int layer, GLenum fmt) {
    GLuint b; glGenBuffers(1, &b); glBindBuffer(GL_PIXEL_UNPACK_BUFFER, b); glBufferData(GL_PIXEL_UNPACK_BUFFER, GLsizeiptr(d.size()), d.data(), GL_STREAM_DRAW);
    for (const int end = v + steps; v < end; v++) { const int s = ART >> v; glCompressedTexSubImage3D(GL_TEXTURE_2D_ARRAY, v, 0, 0, layer, s, s, 1, fmt, s / 4 * (s / 4) * 8, nullptr); }
    glBindBuffer(GL_PIXEL_UNPACK_BUFFER, 0); glDeleteBuffers(1, &b);
}
// In a browser they come while somebody walks: some rows of a sheet at a time, and the picture is the same as with all at once
bool Renderer::printBit() {
    static int at = -1; const int L = std::max(1, sheets().layers), LV = 9; if (at > L) return false; const GLenum fmt = bc ? packedForm(true, false) : 0x8C43; auto& P = print; if (at < 0) { if (!printLetters(true)) at = 0; return true; }
    static struct { int v = -1, row = 0; bool halve = false; size_t skip = 0; std::vector<uint8_t> a, h, d; } W; const double until = nowSeconds() + .004; glBindTexture(GL_TEXTURE_2D_ARRAY, P.art);
    if (!P.art) { glGenTextures(1, &P.art); glBindTexture(GL_TEXTURE_2D_ARRAY, P.art); if (bc) { glTexStorage3D(GL_TEXTURE_2D_ARRAY, LV, fmt, ART, ART, L); const std::vector<uint8_t> none(size_t(ART / 4) * size_t(ART / 4) * 8, 128); for (int l = 0; l < L; l++) sheetSent(none, LV, 0, l, fmt); } else for (int v = 0, s = ART; v < LV; v++, s /= 2) glTexImage3D(GL_TEXTURE_2D_ARRAY, v, GLint(fmt), s, s, L, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); return true; }
    auto next = [&] { W.v = -1; if (++at < L) return true; glBindTexture(GL_TEXTURE_2D_ARRAY, P.art); artLooked(LV); at = L + 1; W = {}; return false; };
    if (W.v < 0) { int x, y, n; std::vector<uint8_t> f; const std::string art = assetPath("assets/type/art" + std::to_string(at) + ".png"); if (readFile(art, f) && f.size() == size_t(ART) * ART * 4 + 12 && !memcmp(f.data(), "PXLS", 4) && (memcpy(&x, &f[4], 4), memcpy(&y, &f[8], 4), x == ART && y == ART)) { W.a.swap(f); W.skip = 12; W.v = W.row = 0; W.halve = false; return true; }      // unpacked by a helper of the page: 17 MB that need not be copied twice more
        uint8_t* px = !f.empty() ? stbi_load_from_memory(f.data(), int(f.size()), &x, &y, &n, 4) : nullptr; if (!px || x != ART || y != ART) { fprintf(stderr, "art%d.png is missing or not %d wide and high\n", at, ART); if (px) stbi_image_free(px); if (!bc) for (int v = 0, s = ART; v < LV; v++, s /= 2) { const std::vector<uint8_t> none(size_t(s) * size_t(s) * 4, 128); glTexSubImage3D(GL_TEXTURE_2D_ARRAY, v, 0, 0, at, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, none.data()); } return next(); } W.a.assign(px, px + size_t(ART) * ART * 4); W.skip = 0; stbi_image_free(px); W.v = W.row = 0; W.halve = false; return true; }
    const int s = ART >> W.v; if (!W.halve) {
        if (bc) { W.d.resize(size_t(s / 4) * size_t(s / 4) * 8); while (W.row < s / 4) { if (nowSeconds() > until) return true; sheetRow(W.a.data() + W.skip, s, W.row, &W.d[size_t(W.row) * size_t(s / 4) * 8]); W.row++; } sheetSent(W.d, 1, W.v, at, fmt); } else glTexSubImage3D(GL_TEXTURE_2D_ARRAY, W.v, 0, 0, at, s, s, 1, GL_RGBA, GL_UNSIGNED_BYTE, W.a.data() + W.skip);
        W.row = 0; W.halve = true; if (W.v + 1 == LV) return next(); return true; }
    W.h.resize(size_t(s / 2) * size_t(s / 2) * 4); while (W.row < s / 2) { if (nowSeconds() > until) return true; halfRow(W.a.data() + W.skip, s, W.row, &W.h[size_t(W.row) * size_t(s / 2) * 4]); W.row++; } W.a.swap(W.h); W.skip = 0; W.v++; W.row = 0; W.halve = false; return true;
}
void Renderer::printPictures() { while (printBit()) {} }
#else
bool Renderer::printBit() { return false; }
void Renderer::printPictures() {
    printLetters(); auto& P = print;
    const int L = std::max(1, sheets().layers), LV = 9; const GLenum fmt = bc ? packedForm(true, false) : 0x8C43; std::vector<std::vector<uint8_t>> lev; kept::part(bc ? "drawings" : "drawings plain", [&] { for (int l = 0; l < L; l++) sheetIn(l, L, LV, bc, lev); /* one after the other, for each is 17 MB while it lies unpacked */ }, lev); glGenTextures(1, &P.art); glBindTexture(GL_TEXTURE_2D_ARRAY, P.art);
    for (int v = 0, s = ART; v < LV; v++, s /= 2) { auto& o = lev[size_t(v)];
        if (bc) glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, v, fmt, s, s, L, 0, GLsizei(o.size()), o.data()); else glTexImage3D(GL_TEXTURE_2D_ARRAY, v, GLint(fmt), s, s, L, 0, GL_RGBA, GL_UNSIGNED_BYTE, o.data());
        load::pump(); }
    artLooked(LV);
}
#endif
void Renderer::printArk(Ark& a, std::vector<Ink>& ink, std::vector<PrintGroup>& g, std::vector<PrintPart>& part, std::vector<uint8_t>& file) {
    if (a.out) {      // groups that hang close together go into one part, some three thousand letters in each
        std::vector<uint32_t> turn(g.size()); for (size_t k = 0; k < turn.size(); k++) turn[k] = uint32_t(k); auto cell = [&](uint32_t k) { const vec3 m = (g[k].lo + g[k].hi) * .5f; return std::pair<int, int>{int(std::floor(m.y / 32)), int(std::floor(m.x / 32))}; }; std::stable_sort(turn.begin(), turn.end(), [&](uint32_t x, uint32_t y) { return cell(x) < cell(y); });
        std::vector<PrintGroup> o; std::vector<Ink> all; part.clear(); file.clear(); size_t from = 0; auto close = [&] { if (all.empty()) return; Ark b; b.row(all.data(), all.size(), sizeof(Ink)); PrintPart p{uint32_t(all.size()), uint32_t(from), uint32_t(o.size()), uint32_t(file.size()), uint32_t(b.d.size()), {1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, 0, -1}; for (size_t k = from; k < o.size(); k++) p.lo = vmin(p.lo, o[k].lo), p.hi = vmax(p.hi, o[k].hi), p.far = std::max(p.far, o[k].far); part.push_back(p); file.insert(file.end(), b.d.begin(), b.d.end()); all.clear(); from = o.size(); };
        for (size_t k = 0; k < turn.size(); k++) { PrintGroup q = g[turn[k]]; if (!all.empty() && (all.size() + q.count > 3000 || cell(turn[k]) != cell(turn[k - 1]))) close(); const uint32_t at = uint32_t(all.size()); all.insert(all.end(), ink.begin() + std::ptrdiff_t(q.first), ink.begin() + std::ptrdiff_t(q.first + q.count)); q.first = at; o.push_back(q); } close(); g.swap(o); }
    uint32_t n = uint32_t(file.size()); a(g, part, n); if (!a.out) { if (a.at + n > a.d.size()) { a.good = false; return; } file.resize(n); } a.raw(file.data(), n); }
// Unpacks the parts whose letters can be read from here or soon; all of them go into one buffer, and those that were left behind fall out of it on that occasion
// Only what is new is read, and goes into a gap in the buffer; what is there stays where it lies. All of it was read and sent anew for each new part before, 8 to 13 ms at a stretch in a browser. What can be read already comes at once, the rest some 2 ms in a picture
void Renderer::nearPrint(vec3 eye) {
    auto& P = print; static vec3 was{1e9f, 0, 0}; static bool rest = false; if (P.part.empty() || (!rest && length(eye - was) < 2)) return; was = eye; rest = false; const double begun = nowSeconds();
    static const void* whose = nullptr; static uint32_t room = 0; static std::map<uint32_t, uint32_t> gap; /* first, how many: letters */ if (whose != P.part.data() || !P.vbo) { whose = P.part.data(); room = 0; gap.clear(); for (auto& p : P.part) p.base = -1; }
    const auto give = [&](uint32_t at, uint32_t n) { auto g = gap.emplace(at, n).first; if (auto next = std::next(g); next != gap.end() && g->first + g->second == next->first) g->second += next->second, gap.erase(next); if (g != gap.begin()) if (auto prev = std::prev(g); prev->first + prev->second == g->first) prev->second += g->second, gap.erase(g); };
    const auto take = [&](uint32_t n) { auto best = gap.end(); for (auto g = gap.begin(); g != gap.end(); ++g) if (g->second >= n && (best == gap.end() || g->second < best->second)) best = g; if (best == gap.end()) return -1; const uint32_t at = best->first, left = best->second - n; gap.erase(best); if (left) gap.emplace(at + n, left); return int32_t(at); };
    static std::vector<std::pair<float, uint32_t>> want; want.clear(); for (size_t k = 0; k < P.part.size(); k++) { auto& p = P.part[k]; const float d = boxDist(eye, p.lo, p.hi) - p.far; if (p.base >= 0 && d > 22) give(uint32_t(p.base), p.n), p.base = -1; else if (p.base < 0 && d < 6 && p.n && size_t(p.at) + p.size <= P.file.size()) want.push_back({d, uint32_t(k)}); }
    if (want.empty()) return; std::sort(want.begin(), want.end()); static std::vector<Ink> one; bool some = false;
    for (auto& w : want) {
        auto& p = P.part[w.second]; if (some && w.first > 0 && nowSeconds() - begun > .002) { rest = true; break; } some = true; Ark a; a.out = false; a.d.assign(P.file.begin() + std::ptrdiff_t(p.at), P.file.begin() + std::ptrdiff_t(p.at + p.size)); one.resize(p.n); a.row(one.data(), p.n, sizeof(Ink)); if (!a.good) { p.size = 0, p.n = 0; continue; }
        int32_t at = take(p.n); if (at < 0) {      // larger by half, with room for all that is wanted now; what is there is copied by the card
            uint32_t need = 0; for (auto& q : want) if (P.part[q.second].base < 0) need += P.part[q.second].n; const uint32_t old = room; room = std::max(old + old / 2, old + need + need / 4 + 1024); GLuint t = 0; if (!P.vbo) glGenBuffers(1, &P.vbo); if (old) { glGenBuffers(1, &t); glBindBuffer(GL_COPY_READ_BUFFER, P.vbo); glBindBuffer(GL_COPY_WRITE_BUFFER, t); glBufferData(GL_COPY_WRITE_BUFFER, GLsizeiptr(old * sizeof(Ink)), nullptr, GL_STREAM_COPY); glCopyBufferSubData(GL_COPY_READ_BUFFER, GL_COPY_WRITE_BUFFER, 0, 0, GLsizeiptr(old * sizeof(Ink))); }
            glBindBuffer(GL_ARRAY_BUFFER, P.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(room * sizeof(Ink)), nullptr, GL_STATIC_DRAW); if (old) { glBindBuffer(GL_COPY_READ_BUFFER, t); glBindBuffer(GL_COPY_WRITE_BUFFER, P.vbo); glCopyBufferSubData(GL_COPY_READ_BUFFER, GL_COPY_WRITE_BUFFER, 0, 0, GLsizeiptr(old * sizeof(Ink))); glBindBuffer(GL_COPY_READ_BUFFER, 0); glBindBuffer(GL_COPY_WRITE_BUFFER, 0); glDeleteBuffers(1, &t); }
            give(old, room - old); at = take(p.n); if (at < 0) return; }
        p.base = at; glBindBuffer(GL_ARRAY_BUFFER, P.vbo); glBufferSubData(GL_ARRAY_BUFFER, GLsizeiptr(size_t(at) * sizeof(Ink)), GLsizeiptr(p.n * sizeof(Ink)), one.data()); }
}
// Letters blend, so they cannot go into one target as all else does on Direct3D (single in render.cpp), and ANGLE makes a program that writes three a second time when it is first drawn with: two seconds in which everything stands still. So one letter
// without any size is drawn as soon as the program is there. That is behind the gate, where it is asked for too (cookRead).
void Renderer::lettersFirst() {
    if (!web || !gCan.shares || print.drawn) return; print.drawn = true; GLuint a = 0, b = 0; const std::vector<uint8_t> none(64, 0); glGenVertexArrays(1, &a); glBindVertexArray(a); glGenBuffers(1, &b); glBindBuffer(GL_ARRAY_BUFFER, b); glBufferData(GL_ARRAY_BUFFER, 64, none.data(), GL_STATIC_DRAW);
    for (GLuint k = 0; k < 7; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); const bool bytes = k == 4 || k == 5; glVertexAttribPointer(k, k == 6 ? 1 : k > 2 ? 4 : 3, bytes ? GL_UNSIGNED_BYTE : k == 3 ? GL_UNSIGNED_SHORT : GL_FLOAT, k == 4, 0, nullptr); }
    glUseProgram(print.p.id); bind(0, GL_TEXTURE_2D, 0, print.p, "uGlyph"); bind(1, GL_TEXTURE_2D_ARRAY, 0, print.p, "uArt"); /* none: what lies there from before is of whole numbers, and with that nothing is drawn */ glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, 1); glBindVertexArray(0); glDeleteBuffers(1, &b); glDeleteVertexArrays(1, &a); fprintf(stderr, "letters: their program has been drawn with\n");
}
void Renderer::drawPrint(const vec4 pl[6], const Camera& cam) {
    auto& P = print; if (idPass || !P.p.id || !madeYet(P.p)) return; lettersFirst(); if (!P.vao) return; static const bool off = getenv("NOPRINT"); if (off) return; nearPrint(cam.p); static std::vector<std::pair<float, uint32_t>> on; on.clear(); static std::vector<uint32_t> first; if (!P.part.empty()) { first.clear(); for (auto& p : P.part) if (p.base >= 0 && boxDist(cam.p, p.lo, p.hi) < p.far) for (uint32_t k = p.g0; k < p.g1 && k < P.g.size(); k++) { auto& g = P.g[k]; const float d = boxDist(cam.p, g.lo, g.hi); if (d < g.far && (d < 2 /* on the leaf of a door it may be elsewhere by now */ || seen(pl, g.lo, g.hi)) && !(occOn && d > 20 && occ.hidden(g.lo, g.hi)) && Sight::box(g.lo, g.hi)) on.push_back({d, k}), first.push_back(uint32_t(p.base) + g.first); } }
    else for (size_t k = 0; k < P.g.size(); k++) { auto& g = P.g[k]; const float d = boxDist(cam.p, g.lo, g.hi); if (d < g.far && (d < 2 /* on the leaf of a door it may be elsewhere by now */ || seen(pl, g.lo, g.hi)) && !(occOn && d > 20 && occ.hidden(g.lo, g.hi)) && Sight::box(g.lo, g.hi)) on.push_back({d, uint32_t(k)}); } if (on.empty()) return; auto firstOf = [&](size_t k) { return P.part.empty() ? P.g[on[k].second].first : first[k]; };
    static std::vector<inside::Leaf> leaf; if (leaf.size() != P.g.size()) leaf.assign(P.g.size(), {}); auto turns = [&](uint32_t g) { return P.g[g].far > 0 && inside::swung(P.g[g].lo, P.g[g].hi, leaf[g]); };
    glUseProgram(P.p.id); bind(0, GL_TEXTURE_2D, P.tex, P.p, "uGlyph"); bind(1, GL_TEXTURE_2D_ARRAY, P.art, P.p, "uArt"); glUniform4f(P.p.u("uGl"), float(sheets().W), float(sheets().H), sheets().pad, sheets().cap);
    // A draw cannot begin with the nth copy, so each letter that a run begins with has a vertex array of its own, for good: what lies in the buffer may change, its places do not
    static std::unordered_map<uint32_t, GLuint> begins; static GLuint of = 0; if (of != P.vbo || begins.size() > 1000) { for (auto& b : begins) glDeleteVertexArrays(1, &b.second); begins.clear(); of = P.vbo; }
    glDepthMask(GL_FALSE); glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glDisable(GL_CULL_FACE);
    for (size_t k = 0; k < on.size();) {
        const uint32_t g0 = on[k].second; const bool turn = turns(g0); uint32_t f = firstOf(k), n = 0; do n += P.g[on[k].second].count, k++; while (!turn && k < on.size() && firstOf(k) == f + n && !turns(on[k].second)); if (turn) glUniform4fv(P.p.u("uTurn"), 1, leaf[g0].turn); else glUniform4f(P.p.u("uTurn"), 0, 0, 1, 0);
        GLuint& v = begins[f]; if (v) glBindVertexArray(v); else {
        glGenVertexArrays(1, &v); glBindVertexArray(v); glBindBuffer(GL_ARRAY_BUFFER, P.vbo); for (GLuint a = 0; a < 7; a++) glEnableVertexAttribArray(a), glVertexAttribDivisor(a, 1);
        const size_t s = sizeof(Ink), o = f * s; auto at = [&](GLuint a, int m, GLenum t, GLboolean q, size_t e) { glVertexAttribPointer(a, m, t, q, GLsizei(s), (void*)(o + e)); }; at(0, 3, GL_FLOAT, 0, offsetof(Ink, o)); at(1, 3, GL_FLOAT, 0, offsetof(Ink, r)); at(2, 3, GL_FLOAT, 0, offsetof(Ink, u)); at(4, 4, GL_UNSIGNED_BYTE, 1, offsetof(Ink, c)); at(5, 4, GL_UNSIGNED_BYTE, 0, offsetof(Ink, k)); at(6, 1, GL_FLOAT, 0, offsetof(Ink, far)); at(3, 4, GL_UNSIGNED_SHORT, 0, offsetof(Ink, uv)); }
        glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, GLsizei(n)); gMeter.draws++; gMeter.tris += n * 2;
    }
    glDisable(GL_BLEND); glDepthMask(GL_TRUE); glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
