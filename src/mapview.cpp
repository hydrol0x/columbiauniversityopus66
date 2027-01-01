// See mapview.h. The sheet is drawn into a picture of its own with four samples a pixel, and only anew when it was moved; names, gates and people lie over it as triangles of the HUD. On closing the picture is given back.
#include "mapview.h"
#include "keymap.h"
#include "pad.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <fstream>
#include "gl.h"
#include "ring.h"
#include "things.h"
#include "stb_image.h"
#include "stb_image_write.h"
namespace mapview {
namespace {
enum Kind { WATER, BLOCK, GREEN, PATH, SAND, STEPS, POND, OTHER, OURS, KIN }; enum What { HALL, STREET, LARGE, SMALL, GATE, TRAIN };
constexpr float X0 = -640, X1 = 700, Y0 = -1240, Y1 = 740;      // the sheet
struct Rgb { float r, g, b; }; constexpr Rgb kFill[] = {{.77f, .87f, .93f}, {.940f, .925f, .925f}, {.612f, .816f, .745f}, {.972f, .966f, .945f}, {.980f, .895f, .700f}, {.870f, .865f, .860f}, {.68f, .82f, .90f}, {.892f, .880f, .876f}, {.376f, .737f, .886f}, {.722f, .800f, .925f}}, kEdge[] = {{.68f, .67f, .67f}, {.17f, .42f, .62f}, {.46f, .55f, .74f}}, kInk{.10f, .13f, .17f}, kSoft{.36f, .37f, .42f}, kGate{.969f, .561f, .118f}, kTrain{.86f, .13f, .16f}, kYou{.05f, .25f, .55f};
struct Layer { int kind, first, count, line, lines; }; struct Name { int what; vec2 p; float w, h, turn; std::vector<std::string> rows; std::string flat; }; struct Ring { int kind; std::vector<vec2> p; vec2 lo, hi; float area; int sign /* 1: an outer line, -1: a hole */; };
struct Sheet {
    bool on = false, asked = false, sick = false, moved = true, close = false; float in = 0; vec2 mid{0, -20}, to{0, -20}; float s = 0, sTo = 0; int W = 0, H = 0; float k = 1;      // s: pixels a metre
    std::vector<Layer> layers; std::vector<Name> names; std::vector<Ring> rings; std::vector<Other> others; vec2 me{0, 0}; float yaw = 0;
    GLuint prog = 0, lineP = 0, flatP = 0, vao = 0, vaoL = 0, vb = 0, ib = 0, lb = 0, fMany = 0, rMany = 0, fOne = 0, tOne = 0; int tw = 0, th = 0;
    vec2 mouse{-1, -1}, held0, press; bool down = false, dragged = false, wasClick = true, pin = false; float clock = 0, lastClick = -9, tall = 0, top = 0; vec2 pinAt; std::string pinName; float bx0 = 0, by0 = 0, bx1 = 0, by1 = 0; bool keys[8] = {}; Goal goal; bool go = false;
};
Sheet& S() { static Sheet s; return s; }
GLuint program(const char* vs, const char* fs) {
    GLuint p = glCreateProgram(); for (int k = 0; k < 2; k++) { const char* t[2] = {GLSL_HEADER, k ? fs : vs}; const GLuint q = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); glShaderSource(q, 2, t, nullptr); glCompileShader(q); glAttachShader(p, q); glDeleteShader(q); } glLinkProgram(p); GLint ok = 0; glGetProgramiv(p, GL_LINK_STATUS, &ok); return ok ? p : 0;
}
bool load(Sheet& s) {
    std::vector<uint8_t> d; readFile(assetPath("assets/world/map.bin"), d); size_t p = 4; if (d.size() < 16 || memcmp(d.data(), "MAP1", 4)) return false;
    bool good = true; auto take = [&](void* to, size_t n) { if (p + n > d.size()) { good = false; memset(to, 0, n); return; } memcpy(to, &d[p], n); p += n; }; auto num = [&] { int32_t v; take(&v, 4); return v; }; auto byte = [&] { uint8_t v; take(&v, 1); return int(v); }; auto real = [&] { float v; take(&v, 4); return v; };
    std::vector<int16_t> V, L; std::vector<uint32_t> I; const int n = num();
    for (int q = 0; q < n && good; q++) {
        Layer l; l.kind = byte(); const int nv = num(), nt = num(), np = num(), nl = num(); if (!good || nv < 0 || nt < 0 || np < 0 || nl < 0 || size_t(nv) * 4 + size_t(nt) * 12 > d.size()) return false; const uint32_t base = uint32_t(V.size() / 2);
        const size_t v0 = V.size(), i0 = I.size(); V.resize(v0 + size_t(nv) * 2); if (nv) take(&V[v0], size_t(nv) * 4); I.resize(i0 + size_t(nt) * 3); if (nt) take(&I[i0], size_t(nt) * 12); for (size_t k = i0; k < I.size(); k++) I[k] = base + std::min(I[k], uint32_t(nv - 1)); l.first = int(i0); l.count = nt * 3;
        std::vector<int16_t> P(size_t(np) * 2); if (np) take(P.data(), P.size() * 2); std::vector<uint16_t> E(static_cast<size_t>(nl)); if (nl) take(E.data(), E.size() * 2); l.line = int(L.size() / 4); size_t at = 0;
        for (uint16_t m : E) { if (at + m > size_t(np)) return false; Ring r; r.kind = l.kind; r.lo = {1e9f, 1e9f}; r.hi = {-1e9f, -1e9f}; float a = 0; for (size_t k = at; k < at + m; k++) { const vec2 c{P[k * 2] * .05f, P[k * 2 + 1] * .05f}; if (!r.p.empty()) a += r.p.back().x * c.y - c.x * r.p.back().y; r.p.push_back(c); r.lo = {std::min(r.lo.x, c.x), std::min(r.lo.y, c.y)}; r.hi = {std::max(r.hi.x, c.x), std::max(r.hi.y, c.y)}; if (k + 1 < at + m) L.insert(L.end(), {P[k * 2], P[k * 2 + 1], P[k * 2 + 2], P[k * 2 + 3]}); } r.area = std::fabs(a) / 2; r.sign = a > 0 ? 1 : -1; at += m; if (l.kind >= OTHER) s.rings.push_back(std::move(r)); }
        l.lines = int(L.size() / 4) - l.line; s.layers.push_back(l);
    }
    const int m = num(); for (int q = 0; q < m && good; q++) { Name a; a.what = byte(); a.p.x = real(); a.p.y = real(); a.w = real(); a.h = real(); a.turn = real(); std::string t(size_t(byte()), 0); if (!t.empty()) take(&t[0], t.size()); a.flat = t; std::replace(a.flat.begin(), a.flat.end(), '\n', ' '); for (size_t b = 0;;) { const size_t e = t.find('\n', b); a.rows.push_back(t.substr(b, e == std::string::npos ? e : e - b)); if (e == std::string::npos) break; b = e + 1; } s.names.push_back(std::move(a)); } if (!good) return false;
    const char* head = "layout(location = 0) in vec4 a; uniform vec4 uView; uniform vec2 uHalf;\n";
    s.prog = program((std::string(head) + "void main() { gl_Position = vec4((a.xy * .05 - uView.xy) * uView.zw, 0., 1.); }\n").c_str(), "layout(location = 0) out vec4 o; uniform vec4 uCol; void main() { o = uCol; }\n");
    s.lineP = program((std::string(head) + "void main() { vec2 p = (a.xy * .05 - uView.xy) * uView.zw / uHalf, q = (a.zw * .05 - uView.xy) * uView.zw / uHalf, d = q - p; d /= max(length(d), 1e-4); int k = gl_VertexID; vec2 n = vec2(-d.y, d.x) * (k == 0 || k == 1 || k == 3 ? -1. : 1.), e = k == 1 || k == 3 || k == 4 ? q + d : p - d; gl_Position = vec4((e + n) * uHalf, 0., 1.); }\n").c_str(), "layout(location = 0) out vec4 o; uniform vec4 uCol; void main() { o = uCol; }\n");
    s.flatP = program("out vec2 t; void main() { t = vec2(gl_VertexID == 1 ? 2. : 0., gl_VertexID == 2 ? 2. : 0.); gl_Position = vec4(t * 2. - 1., 0., 1.); }\n", "in vec2 t; layout(location = 0) out vec4 o; uniform sampler2D uPic; uniform float uIn; void main() { o = vec4(texture(uPic, t).rgb, uIn); }\n"); if (!s.prog || !s.lineP || !s.flatP) return false;
    glGenVertexArrays(1, &s.vao); glBindVertexArray(s.vao); glGenBuffers(1, &s.vb); glBindBuffer(GL_ARRAY_BUFFER, s.vb); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(V.size() * 2), V.data(), GL_STATIC_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 2, GL_SHORT, 0, 4, nullptr); glGenBuffers(1, &s.ib); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s.ib); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(I.size() * 4), I.data(), GL_STATIC_DRAW);
    glGenVertexArrays(1, &s.vaoL); glBindVertexArray(s.vaoL); glGenBuffers(1, &s.lb); glBindBuffer(GL_ARRAY_BUFFER, s.lb); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(L.size() * 2), L.data(), GL_STATIC_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 4, GL_SHORT, 0, 8, nullptr); glVertexAttribDivisor(0, 1); glBindVertexArray(0); return true;
}
#ifndef __EMSCRIPTEN__      // the only file that needs these five; the list of gl.h would have to be read again by sixty others
#define MANY(X) X(GENRENDERBUFFERS, GenRenderbuffers) X(BINDRENDERBUFFER, BindRenderbuffer) X(DELETERENDERBUFFERS, DeleteRenderbuffers) X(RENDERBUFFERSTORAGEMULTISAMPLE, RenderbufferStorageMultisample) X(FRAMEBUFFERRENDERBUFFER, FramebufferRenderbuffer)
#define X(U, N) PFNGL##U##PROC gl##N = nullptr;
MANY(X)
#undef X
#define X(U, N) gl##N = reinterpret_cast<PFNGL##U##PROC>(glfwGetProcAddress("gl" #N)); all &= gl##N != nullptr;
bool many() { static bool all = true, asked = false; if (!asked) { asked = true; MANY(X) } return all; }
#undef X
#undef MANY
#else
bool many() { return true; }
#endif
void giveBack(Sheet& s) { if (s.fMany) glDeleteFramebuffers(1, &s.fMany); if (s.fOne) glDeleteFramebuffers(1, &s.fOne); if (s.rMany) glDeleteRenderbuffers(1, &s.rMany); if (s.tOne) glDeleteTextures(1, &s.tOne); s.fMany = s.fOne = s.rMany = s.tOne = 0; s.tw = s.th = 0; }
bool room(Sheet& s, int w, int h) {
    if (s.tw == w && s.th == h) return true;
    if (!many()) return false;
    giveBack(s); glGenRenderbuffers(1, &s.rMany); glBindRenderbuffer(GL_RENDERBUFFER, s.rMany); glRenderbufferStorageMultisample(GL_RENDERBUFFER, 4, GL_RGBA8, w, h); glGenFramebuffers(1, &s.fMany); glBindFramebuffer(GL_FRAMEBUFFER, s.fMany); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, s.rMany); bool ok = glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE;
    glGenTextures(1, &s.tOne); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, s.tOne); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE);
    glGenFramebuffers(1, &s.fOne); glBindFramebuffer(GL_FRAMEBUFFER, s.fOne); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, s.tOne, 0); ok &= glCheckFramebufferStatus(GL_FRAMEBUFFER) == GL_FRAMEBUFFER_COMPLETE; s.tw = w; s.th = h; s.moved = true; return ok;
}
void sheet(Sheet& s, int w, int h) {      // the colours
    glBindFramebuffer(GL_FRAMEBUFFER, s.fMany); glViewport(0, 0, w, h); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glDisable(GL_SCISSOR_TEST); glClearColor(.992f, .992f, .992f, 1); glClear(GL_COLOR_BUFFER_BIT); glClearColor(0, 0, 0, 0); const float vx = 2 * s.s / w, vy = 2 * s.s / h; auto at = [&](GLuint p, const char* n) { return glGetUniformLocation(p, n); };
    for (int turn = 0; turn < 2; turn++) for (auto& l : s.layers) {
        if ((l.kind >= OTHER) != (turn == 1)) continue; const Rgb c = kFill[std::min(l.kind, int(KIN))]; glUseProgram(s.prog); glUniform4f(at(s.prog, "uView"), s.mid.x, s.mid.y, vx, vy); glUniform4f(at(s.prog, "uCol"), c.r, c.g, c.b, 1); glBindVertexArray(s.vao); glDrawElements(GL_TRIANGLES, l.count, GL_UNSIGNED_INT, reinterpret_cast<void*>(size_t(l.first) * 4));
        if (!l.lines) continue; const Rgb e = l.kind < OTHER ? kEdge[0] : kEdge[l.kind - OTHER]; const float half = std::max(.55f * s.k, std::min(1.4f * s.k, .11f * s.s)) * (l.kind == OURS ? 1.15f : 1.f); glUseProgram(s.lineP); glUniform4f(at(s.lineP, "uView"), s.mid.x, s.mid.y, vx, vy); glUniform2f(at(s.lineP, "uHalf"), 2 * half / w, 2 * half / h); glUniform4f(at(s.lineP, "uCol"), e.r, e.g, e.b, 1);
        glBindVertexArray(s.vaoL); glBindBuffer(GL_ARRAY_BUFFER, s.lb); glVertexAttribPointer(0, 4, GL_SHORT, 0, 8, reinterpret_cast<void*>(size_t(l.line) * 8)); glDrawArraysInstanced(GL_TRIANGLES, 0, 6, l.lines);
    }
    glBindFramebuffer(GL_READ_FRAMEBUFFER, s.fMany); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, s.fOne); glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT, GL_NEAREST); s.moved = false;
}
vec2 toScreen(const Sheet& s, vec2 p) { return {s.W * .5f + (p.x - s.mid.x) * s.s, s.H * .5f - (p.y - s.mid.y) * s.s}; } vec2 toWorld(const Sheet& s, vec2 q) { return {s.mid.x + (q.x - s.W * .5f) / s.s, s.mid.y - (q.y - s.H * .5f) / s.s}; }
float least(const Sheet& s) { return std::max(s.W / (X1 - X0), s.H / (Y1 - Y0)); }
void keepIn(Sheet& s) { s.sTo = std::max(least(s), std::min(16 * s.k, s.sTo)); const float hw = s.W * .5f / s.sTo, hh = s.H * .5f / s.sTo; s.to.x = std::max(X0 + hw, std::min(X1 - hw, s.to.x)); s.to.y = std::max(Y0 + hh, std::min(Y1 - hh, s.to.y)); }
void nearer(Sheet& s, vec2 q, float f) { const vec2 p{s.to.x + (q.x - s.W * .5f) / s.sTo, s.to.y - (q.y - s.H * .5f) / s.sTo}; s.sTo *= f; s.sTo = std::max(least(s), std::min(16 * s.k, s.sTo)); s.to = {p.x - (q.x - s.W * .5f) / s.sTo, p.y + (q.y - s.H * .5f) / s.sTo}; keepIn(s); }      // what lies under the mouse stays there
bool inside(const Ring& r, vec2 p) { if (p.x < r.lo.x || p.y < r.lo.y || p.x > r.hi.x || p.y > r.hi.y) return false; bool in = false; for (size_t i = 0, j = r.p.size() - 1; i < r.p.size(); j = i++) if ((r.p[i].y > p.y) != (r.p[j].y > p.y) && p.x < (r.p[j].x - r.p[i].x) * (p.y - r.p[i].y) / (r.p[j].y - r.p[i].y) + r.p[i].x) in = !in; return in; }
float far(vec2 a, vec2 b) { return std::hypot(a.x - b.x, a.y - b.y); }
std::string placeName(const Sheet& s, vec2 p) {
    const Ring* r = nullptr; for (auto& q : s.rings) if (inside(q, p) && (!r || q.area < r->area)) r = &q;
    const Name* b = nullptr; float d = 1e9f; if (r) { for (auto& n : s.names) if (n.what == HALL && inside(*r, n.p) && far(n.p, p) < d) d = far(n.p, p), b = &n; if (b) return b->flat; return r->kind == OURS ? "Columbia building" : r->kind == KIN ? "Affiliated building" : "Building"; }
    for (auto& n : s.names) { const float q = far(n.p, p), most = n.what == SMALL ? 40.f : n.what == TRAIN ? 14.f : n.what == GATE ? 9.f : 0.f; if (q < most && q < d) d = q, b = &n; } if (b) return b->what == GATE ? "Gate" : b->flat;
    for (auto& n : s.names) if (n.what == STREET) { const float t = n.turn * PI / 180, u = std::cos(t), v = std::sin(t), dx = p.x - n.p.x, dy = p.y - n.p.y; if (std::fabs(dy * u - dx * v) < 11 && std::fabs(dx * u + dy * v) < 110 && far(n.p, p) < d) d = far(n.p, p), b = &n; } return b ? b->flat : "This place";
}
struct Ink {      // triangles for the HUD: x y u v r g b a, u -1: plain colour
    std::vector<float>& v; float a; void vert(vec2 p, Rgb c, float q) { v.insert(v.end(), {p.x, p.y, -1, -1, c.r, c.g, c.b, q * a}); }
    void shape(const std::vector<vec2>& P, Rgb c, float q = 1) {      // convex, clockwise or not, with an edge one pixel soft
        vec2 m{0, 0}; for (auto& p : P) m = {m.x + p.x / float(P.size()), m.y + p.y / float(P.size())}; const size_t n = P.size(); std::vector<vec2> I(n), O(n); for (size_t k = 0; k < n; k++) { const vec2 x = P[(k + n - 1) % n], y = P[k], z = P[(k + 1) % n]; auto nor = [&](vec2 e, vec2 f) { const float l = std::max(1e-4f, far(e, f)); vec2 r{(f.y - e.y) / l, (e.x - f.x) / l}; if (r.x * (e.x - m.x) + r.y * (e.y - m.y) < 0) r = {-r.x, -r.y}; return r; }; const vec2 g = nor(x, y), h = nor(y, z); const float t = std::max(.3f, 1 + g.x * h.x + g.y * h.y); const vec2 b{(g.x + h.x) / t * .5f, (g.y + h.y) / t * .5f}; I[k] = {y.x - b.x, y.y - b.y}; O[k] = {y.x + b.x, y.y + b.y}; }
        for (size_t k = 0; k < n; k++) { const size_t j = (k + 1) % n; vert(m, c, q); vert(I[k], c, q); vert(I[j], c, q); vert(I[k], c, q); vert(O[k], c, 0); vert(O[j], c, 0); vert(I[k], c, q); vert(O[j], c, 0); vert(I[j], c, q); }
    }
    void disc(vec2 p, float r, Rgb c, float q = 1) { std::vector<vec2> P; const int n = r < 8 ? 20 : 36; for (int k = 0; k < n; k++) P.push_back({p.x + r * std::cos(2 * PI * k / n), p.y + r * std::sin(2 * PI * k / n)}); shape(P, c, q); }
    void box(float x0, float y0, float x1, float y1, float r, Rgb c, float q = 1) { std::vector<vec2> P; const vec2 m[4] = {{x1 - r, y1 - r}, {x0 + r, y1 - r}, {x0 + r, y0 + r}, {x1 - r, y0 + r}}; for (int k = 0; k < 4; k++) for (int i = 0; i < 6; i++) { const float t = (k + i / 5.f) * PI / 2; P.push_back({m[k].x + r * std::cos(t), m[k].y + r * std::sin(t)}); } shape(P, c, q); }
    void card(float x0, float y0, float x1, float y1, float k) { box(x0 - 2 * k, y0 - 1 * k, x1 + 2 * k, y1 + 3 * k, 9 * k, {0, 0, 0}, .10f); box(x0, y0, x1, y1, 8 * k, {1, 1, 1}); }
    void arrow(vec2 p, float yaw, float r, Rgb c, float q = 1) { const float u = std::cos(yaw), w = -std::sin(yaw); auto at = [&](float f, float g) { return vec2{p.x + (u * f - w * g) * r, p.y + (w * f + u * g) * r}; }; shape({at(1.25f, 0), at(-.85f, .85f), at(-.42f, 0)}, c, q); shape({at(1.25f, 0), at(-.42f, 0), at(-.85f, -.85f)}, c, q); }
};
struct Writer {
    std::vector<float>& v; panel::Text text; float a; static float middle(panel::Text t) { static float m = -1; if (m < 0) { std::vector<float> q; const float c[4] = {0, 0, 0, 0}; t(q, 0, 0, 100, "H", c, false); float lo = 1e9f, hi = -1e9f; for (size_t k = 1; k < q.size(); k += 8) lo = std::min(lo, q[k]), hi = std::max(hi, q[k]); m = (lo + hi) / 200; } return m; }
    float wide(const std::string& s, float px) { static const float c[4] = {0, 0, 0, 0}; return text(v, 0, 0, px, s, c, true); }
    void line(float x, float y, float px, const std::string& s, Rgb c, float q = 1) { const float C[4] = {c.r, c.g, c.b, q * a}; text(v, x, y - middle(text) * px, px, s, C, false); }      // y: the middle of a capital
    void rows(vec2 p, float px, float turn, const std::vector<std::string>& R, Rgb c, float q = 1) { const size_t from = v.size(); const int n = int(R.size()); for (int k = 0; k < n; k++) line(p.x - wide(R[size_t(k)], px) / 2, p.y + (k - (n - 1) / 2.f) * px * 1.12f, px, R[size_t(k)], c, q); if (turn != 0) { const float t = -turn * PI / 180, u = std::cos(t), w = std::sin(t); for (size_t k = from; k < v.size(); k += 8) { const float x = v[k] - p.x, y = v[k + 1] - p.y; v[k] = p.x + x * u - y * w; v[k + 1] = p.y + x * w + y * u; } } }
};
struct Space { float x0, y0, x1, y1; };
void words(Sheet& s, Writer& T, Ink& P) {
    std::vector<Space> full; const float k = s.k, z = s.s / k; auto fits = [&](vec2 p, float w, float h, float turn, float air) { const float t = turn * PI / 180, a = std::fabs(std::cos(t)), b = std::fabs(std::sin(t)); const Space q{p.x - (w * a + h * b) / 2 - air, p.y - (w * b + h * a) / 2 - air, p.x + (w * a + h * b) / 2 + air, p.y + (w * b + h * a) / 2 + air}; for (auto& f : full) if (q.x0 < f.x1 && q.x1 > f.x0 && q.y0 < f.y1 && q.y1 > f.y0) return false; full.push_back(q); return true; }; auto seen = [&](vec2 p) { return p.x > -200 * k && p.y > -100 * k && p.x < s.W + 200 * k && p.y < s.H + 100 * k; };
    full.push_back({0, float(s.H) - 172 * k, 310 * k, float(s.H)}); full.push_back({float(s.W) - 112 * k, 0, float(s.W), (114 + s.top) * k}); if (s.pin) { const vec2 p = toScreen(s, s.pinAt); full.push_back({p.x - 104 * k, p.y - (s.tall > 0 ? 150 : 136) * k, p.x + 104 * k, p.y}); }      // nothing is written under the box of colours, the compass and the open card
    for (auto& n : s.names) if (n.what == GATE || n.what == TRAIN) { const vec2 p = toScreen(s, n.p); const float r = std::min(9.f, 4.5f + z) * k; fits(p, 2 * r, 2 * r, 0, 1 * k); if (!seen(p)) continue; if (n.what == TRAIN) { P.disc(p, r * 1.05f, kTrain); T.rows(p, r * 1.55f, 0, {"1"}, {1, 1, 1}); } else { const float t = n.turn * PI / 180, u = std::cos(t), w = -std::sin(t); P.shape({{p.x + u * r, p.y + w * r}, {p.x - u * r * .7f - w * r, p.y - w * r * .7f + u * r}, {p.x - u * r * .7f + w * r, p.y - w * r * .7f - u * r}}, kGate); } }
    static const int order[] = {LARGE, HALL, STREET, SMALL, TRAIN}; for (int o : order) for (auto& n : s.names) if (n.what == o) {
        float px = 13 * k; Rgb ink = kInk; vec2 p = toScreen(s, n.p); float turn = n.turn, air = 2 * k;
        if (o == LARGE) { if (z < .45f || (n.flat != "Hudson River" && n.flat.find("Park") == std::string::npos && z > 5)) continue; px = std::min(30.f, 15 + 5 * z) * k; if (n.flat == "Hudson River") ink = {.28f, .46f, .62f}; }
        if (o == HALL) { const float most = n.w; float w1 = 0; for (auto& r : n.rows) w1 = std::max(w1, T.wide(r, 1)); px = std::min(26 * k, most * s.s * .92f / w1); const float small = 9.5f * k; if (px < small) { if (px < small * .74f) continue; px = small; } px = std::min(px, (11 + 3 * z) * k); }
        if (o == STREET) { if (z < .75f) continue; px = std::min(17.f, 9.5f + 1.5f * z) * k; ink = kSoft; air = 6 * k; } if (o == SMALL) { if (z < 1.4f) continue; px = std::min(18.f, 8.5f + 1.6f * z) * k; } if (o == TRAIN) { if (z < 1.6f) continue; px = std::min(16.f, 9 + 1.3f * z) * k; p.y += std::min(9.f, 4.5f + z) * k + px * .95f; ink = kTrain; }
        float w = 0; for (auto& r : n.rows) w = std::max(w, T.wide(r, px)); if (!fits(p, w, px * (.75f + 1.12f * (float(n.rows.size()) - 1)), turn, air) || !seen(p)) continue; T.rows(p, px, turn, n.rows, ink);
    }
}
void marks(Sheet& s, Writer& T, Ink& P) {
    const float k = s.k; for (auto& o : s.others) { const vec2 p = toScreen(s, o.at); const bool f = o.kind == FRIEND; P.arrow(p, o.yaw, (f ? 11 : 8) * k, {1, 1, 1}); P.arrow(p, o.yaw, (f ? 7.5f : 5) * k, f ? Rgb{.55f, .20f, .62f} : Rgb{.45f, .47f, .50f}); if (f && !o.name.empty()) { const float w = T.wide(o.name, 13 * k); P.box(p.x - w / 2 - 6 * k, p.y + 13 * k, p.x + w / 2 + 6 * k, p.y + 31 * k, 5 * k, {1, 1, 1}, .9f); T.rows({p.x, p.y + 22 * k}, 13 * k, 0, {o.name}, {.42f, .12f, .50f}); } }
    { vec2 p = toScreen(s, s.me); const float g = std::fmod(s.clock * .55f, 1.f), e = 16 * k; const bool out = p.x < e || p.y < e || p.x > s.W - e || p.y > s.H - e; p = {std::max(e, std::min(s.W - e, p.x)), std::max(e, std::min(s.H - e, p.y))}; if (!out) P.disc(p, (14 + 22 * g) * k, kYou, .28f * (1 - g)); P.disc(p, 15 * k, {0, 0, 0}, .12f); P.disc(p, 14 * k, {1, 1, 1}); P.arrow(p, s.yaw, 8.5f * k, kYou); }
    if (s.pin) {      // the chosen place: a needle, its name and the button
        const vec2 p = toScreen(s, s.pinAt); P.disc({p.x, p.y}, 4 * k, {0, 0, 0}, .25f); P.shape({{p.x - 6.5f * k, p.y - 15 * k}, {p.x + 6.5f * k, p.y - 15 * k}, {p.x, p.y}}, kGate); P.disc({p.x, p.y - 20 * k}, 10 * k, kGate); P.disc({p.x, p.y - 20 * k}, 4 * k, {1, 1, 1});
        const float w = std::max(T.wide(s.pinName, 17 * k), 150 * k), x0 = std::max(8 * k, std::min(s.W - w - 40 * k, p.x - w / 2 - 16 * k)), x1 = x0 + w + 32 * k; const float more = s.tall > 0 ? 14 : 0 /* a finger needs a larger button */; float y0 = p.y - (122 + more) * k; if (y0 < (8 + s.top) * k) y0 = p.y + 14 * k; P.card(x0, y0, x1, y0 + (84 + more) * k, k); T.line(x0 + 16 * k, y0 + 22 * k, 17 * k, s.pinName, kInk);
        s.bx0 = x0 + 12 * k; s.bx1 = x1 - 12 * k; s.by0 = y0 + 42 * k; s.by1 = y0 + (74 + more) * k; const bool over = !more && s.mouse.x > s.bx0 && s.mouse.x < s.bx1 && s.mouse.y > s.by0 && s.mouse.y < s.by1; P.box(s.bx0, s.by0, s.bx1, s.by1, 6 * k, over ? Rgb{.10f, .36f, .72f} : Rgb{.13f, .45f, .80f}); T.rows({(s.bx0 + s.bx1) / 2, (s.by0 + s.by1) / 2}, 15 * k, 0, {"Go there"}, {1, 1, 1});
    }
}
void border(Sheet& s, Writer& T, Ink& P) {      // what the colours mean, the compass, the scale and the keys
    const float k = s.k, x = 20 * k, L = 20 * k; struct { Rgb c; const char* n; int mark; } R[] = {{kFill[OURS], "Columbia", 0}, {kFill[KIN], "Barnard, Teachers College, partners", 0}, {kFill[OTHER], "Other buildings", 0}, {kGate, "Campus gate", 1}, {kTrain, "Subway", 2}, {kYou, "You", 3}}; const int n = 6; const float h = (n * 21 + 20) * k, y = s.H - 20 * k - h, w = 286 * k; P.card(x, y, x + w, y + h, k);
    for (int i = 0; i < n; i++) { const vec2 p{x + 14 * k + L / 2, y + (20.5f + 21 * i) * k}; if (!R[i].mark) { const Rgb e = i == 0 ? kEdge[1] : i == 1 ? kEdge[2] : kEdge[0]; P.box(p.x - L / 2, p.y - 6.5f * k, p.x + L / 2, p.y + 6.5f * k, 2 * k, e); P.box(p.x - L / 2 + 1.2f * k, p.y - 5.3f * k, p.x + L / 2 - 1.2f * k, p.y + 5.3f * k, 1.5f * k, R[i].c); } if (R[i].mark == 1) P.shape({{p.x + 7 * k, p.y}, {p.x - 5 * k, p.y - 7 * k}, {p.x - 5 * k, p.y + 7 * k}}, R[i].c); if (R[i].mark == 2) { P.disc(p, 7.5f * k, R[i].c); T.rows(p, 11 * k, 0, {"1"}, {1, 1, 1}); } if (R[i].mark == 3) P.arrow(p, PI / 2, 7 * k, R[i].c); T.line(x + 44 * k, p.y, 14 * k, R[i].n, kInk); }
    { const vec2 p{s.W - 62 * k, (66 + s.top) * k}; const float t = 29 * PI / 180; P.disc(p, 41 * k, {1, 1, 1}, .96f); for (int i = 0; i < 8; i++) { const float b = -PI / 2 - t + i * PI / 4, r = (i & 1 ? 13 : i == 0 ? 32 : 25) * k; const vec2 q{p.x + std::cos(b) * r, p.y + std::sin(b) * r}, l{p.x + std::cos(b + .8f) * 6 * k, p.y + std::sin(b + .8f) * 6 * k}, m{p.x + std::cos(b - .8f) * 6 * k, p.y + std::sin(b - .8f) * 6 * k}; P.shape({p, l, q}, {.20f, .22f, .26f}); P.shape({p, m, q}, {.52f, .55f, .60f}); } const float r = 48 * k; const vec2 q{p.x + std::cos(-PI / 2 - t) * r, p.y + std::sin(-PI / 2 - t) * r}; P.disc(q, 10 * k, {1, 1, 1}, .96f); T.rows(q, 15 * k, 29, {"N"}, kInk); }      // uptown is 29 degrees east of north
    { static const int M[] = {20, 50, 100, 200, 500, 1000}; /* feet, as on a New York map */ const float ft = .3048f * s.s; int m = 20; for (int q : M) if (q * ft < 170 * k) m = q; const float len = m * ft, x1 = s.W - 24 * k, y0 = s.H - 30 * k - (x1 - len - 12 * k < x + w + 8 * k ? h + 16 * k : 0) /* on a narrow picture above the colours */; const std::string t = std::to_string(m) + " ft"; P.box(x1 - len - 12 * k, y0 - 24 * k, x1 + 12 * k, y0 + 12 * k, 6 * k, {1, 1, 1}); P.box(x1 - len, y0, x1, y0 + 3 * k, 1, kInk); P.box(x1 - len, y0 - 5 * k, x1 - len + 2 * k, y0 + 3 * k, 1, kInk); P.box(x1 - 2 * k, y0 - 5 * k, x1, y0 + 3 * k, 1, kInk); T.rows({x1 - len / 2, y0 - 11 * k}, 13 * k, 0, {t}, kInk); }
    { const bool pad = padUsed(); const std::string t = pad ? std::string("Left stick  Move      ") + padName(PAD_LT) + " " + padName(PAD_RT) + "  Zoom      " + padName(PAD_A) + (s.pin ? "  Go there      " : "  Select      ") + padName(PAD_X) + "  Your location      " + padName(PAD_B) + "  Close" : s.tall > 0 ? std::string("Drag  Move      Pinch  Zoom      Tap  Select a place") : "Drag  Move      Wheel  Zoom      Click  Select a place      Space  Your location      " + keymap::name(GLFW_KEY_M) + "  Close"; if (pad) { const vec2 m{s.W * .5f, s.H * .5f}; for (int q = 0; q < 2; q++) { const float o = (q ? 1.f : 2.2f) * k; const Rgb e = q ? kInk : Rgb{1, 1, 1}; P.box(m.x - 11 * k - o, m.y - o, m.x - 3 * k + o, m.y + o, 0, e); P.box(m.x + 3 * k - o, m.y - o, m.x + 11 * k + o, m.y + o, 0, e); P.box(m.x - o, m.y - 11 * k - o, m.x + o, m.y - 3 * k + o, 0, e); P.box(m.x - o, m.y + 3 * k - o, m.x + o, m.y + 11 * k + o, 0, e); } } const float px = 14 * k, w2 = T.wide(t, px) / 2 + 16 * k, y0 = s.H - 34 * k, c = s.W * .5f; if (c - w2 > x + w + 10 * k) { P.box(c - w2, y0 - 14 * k, c + w2, y0 + 14 * k, 8 * k, {.09f, .12f, .16f}); T.rows({c, y0}, px, 0, {t}, {1, 1, 1}); } }
}
void choose(Sheet& s, vec2 p) { s.pin = true; s.pinAt = p; s.pinName = placeName(s, p); if (s.pinName == "Gate") for (auto& n : s.names) if (n.what == GATE && far(n.p, p) < 9) s.pinAt = n.p; }
void start(Sheet& s) { s.goal = {s.pinAt, s.pinAt, false, s.pinName}; s.go = true; s.pin = false; show(false); }
}
bool open() { return S().on || S().close; } bool shown() { return S().on; } bool covers() { return S().on && S().in > .999f; } void you(vec2 at, float yaw) { S().me = at; S().yaw = yaw; } void others(std::vector<Other> all) { S().others = std::move(all); } bool going(Goal& g) { if (!S().go) return false; S().go = false; g = S().goal; return true; }
void show(bool on) { auto& s = S(); if (on == s.on || (on && s.sick)) return; s.on = on; s.pin = s.down = false; s.wasClick = true; s.others.clear(); if (on) { s.asked = true; s.in = 0; } else s.close = true; }
bool wheel(float c) { auto& s = S(); if (!s.on) return false; if (s.W) nearer(s, s.mouse.x < 0 ? vec2{s.W * .5f, s.H * .5f} : s.mouse, std::exp(c * .16f)); return true; }
void hand(float tall, float top) { auto& s = S(); if (tall == s.tall && top == s.top) return; s.tall = tall; s.top = top; s.W = 0; }      // W = 0: everything is measured again with the next picture
void drag(vec2 at, vec2 by, float f) {
    auto& s = S(); if (!s.on || !s.W) return; const float h = float(s.H); s.to = s.mid; s.sTo = s.s; s.to = {s.to.x - by.x * h / s.s, s.to.y + by.y * h / s.s}; keepIn(s); if (f != 1) nearer(s, {s.W * .5f + at.x * h, h * .5f + at.y * h}, f); s.mid = s.to; s.s = s.sTo; s.moved = true;      // it sticks to the fingers, without the gliding of wheel and keys
}
void tap(vec2 at) {
    auto& s = S(); if (!s.on || !s.W) return; const vec2 q{s.W * .5f + at.x * s.H, s.H * .5f + at.y * s.H}; const float air = 10 * s.k;
    if (s.pin && s.bx1 > s.bx0 && q.x > s.bx0 - 12 * s.k && q.x < s.bx1 + 12 * s.k && q.y > s.by0 - 42 * s.k && q.y < s.by1 + air) { if (q.y > s.by0 - 4 * s.k) start(s); return; }      // the card: its button, and beside it nothing
    if (s.clock - s.lastClick < .35f) { s.lastClick = -9; s.pin = false; nearer(s, q, 2); return; } s.lastClick = s.clock; s.bx1 = s.bx0 = 0; choose(s, toWorld(s, q));      // twice is nearer, as on every map for fingers
}
void home() { auto& s = S(); if (!s.on || !s.W) return; s.to = s.me; s.sTo = std::max(s.sTo, 3 * s.k); keepIn(s); }
bool built(vec2 p) { auto& s = S(); int n = 0; for (auto& r : s.rings) if (inside(r, p)) n += r.sign; return n > 0; }
void poll(GLFWwindow* w, float dt, int fbw, int fbh) {
    auto& s = S(); static bool struck[GLFW_KEY_LAST + 1]; const bool all = s.on; if (all) for (int q = GLFW_KEY_SPACE; q <= GLFW_KEY_LAST; q++) struck[q] = glfwGetKey(w, q) == GLFW_PRESS, struck[q] ? padUsed(false) : void(); /* all of them, as in the menu: what was struck here must do nothing afterwards */ auto key = [&](int q) { return all ? struck[q] : glfwGetKey(w, q) == GLFW_PRESS; }; bool pad = false, padA = false, padB = false, padX = false; float px = 0, py = 0, pz = 0;
#ifndef __EMSCRIPTEN__
    { GLFWgamepadstate g; if (padState(g)) { if (s.on) padHold(true); pad = g.buttons[GLFW_GAMEPAD_BUTTON_BACK]; padA = g.buttons[GLFW_GAMEPAD_BUTTON_A]; padB = g.buttons[GLFW_GAMEPAD_BUTTON_B]; auto ax = [&](int q) { const float v = g.axes[q]; return std::fabs(v) < .16f ? 0.f : v; }; px = ax(GLFW_GAMEPAD_AXIS_LEFT_X); py = ax(GLFW_GAMEPAD_AXIS_LEFT_Y); pz = std::max(0.f, g.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] + 1) - std::max(0.f, g.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] + 1) - ax(GLFW_GAMEPAD_AXIS_RIGHT_Y); padX = g.buttons[GLFW_GAMEPAD_BUTTON_X]; px += float(g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] - g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_LEFT]); py += float(g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_DOWN] - g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_UP]); } }
#endif
    const bool now[8] = {key(keymap::at(GLFW_KEY_M)) || pad, key(GLFW_KEY_ESCAPE) || padB, key(GLFW_KEY_ENTER) || padA, key(GLFW_KEY_SPACE) || padX, false, false, false, false}; bool hit[8]; for (int q = 0; q < 8; q++) { hit[q] = now[q] && !s.keys[q]; s.keys[q] = now[q]; }
    if (s.close && !now[0] && !now[1] && !now[2] && glfwGetMouseButton(w, GLFW_MOUSE_BUTTON_LEFT) != GLFW_PRESS) s.close = false; if (!s.on) { if (hit[0] && !s.close) show(true); return; } if (hit[0] || (hit[1] && !s.pin)) { show(false); return; } if (hit[1]) s.pin = false;
    if (hit[2]) { const vec2 mid = toWorld(s, {s.W * .5f, s.H * .5f}); if (s.pin && !(padA && far(mid, s.pinAt) * s.s > 60 * s.k) /* the pad has gone on to another place since */) { start(s); return; } choose(s, mid); } if (!s.W) return; if (hit[3]) { home(); }
    { double x, y; int ww, wh; glfwGetCursorPos(w, &x, &y); glfwGetWindowSize(w, &ww, &wh); s.mouse = {float(x) * fbw / std::max(1, ww), float(y) * fbh / std::max(1, wh)}; }
    { const float gx = float(key(GLFW_KEY_D) || key(GLFW_KEY_RIGHT)) - float(key(GLFW_KEY_A) || key(GLFW_KEY_LEFT)) + px, gy = float(key(GLFW_KEY_W) || key(GLFW_KEY_UP)) - float(key(GLFW_KEY_S) || key(GLFW_KEY_DOWN)) - py, gz = float(key(GLFW_KEY_E) || key(GLFW_KEY_EQUAL)) - float(key(GLFW_KEY_Q) || key(GLFW_KEY_MINUS)) + pz; if (gx != 0 || gy != 0) { const float v = 900 * s.k / s.sTo * dt; s.to = {s.to.x + gx * v, s.to.y + gy * v}; keepIn(s); } if (gz != 0) nearer(s, {s.W * .5f, s.H * .5f}, std::exp(gz * dt * 1.8f)); }
    const bool b = glfwGetMouseButton(w, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS;
    if (b && !s.wasClick) { s.down = true; s.dragged = false; s.press = s.held0 = s.mouse; } if (b && s.down) { if (far(s.mouse, s.press) > 5 * s.k) s.dragged = true; if (s.dragged) { s.to = {s.to.x - (s.mouse.x - s.held0.x) / s.s, s.to.y + (s.mouse.y - s.held0.y) / s.s}; keepIn(s); s.mid = {s.to.x, s.to.y}; s.moved = true; } s.held0 = s.mouse; }
    if (!b && s.down) { s.down = false; if (!s.dragged) { if (s.pin && s.mouse.x > s.bx0 && s.mouse.x < s.bx1 && s.mouse.y > s.by0 && s.mouse.y < s.by1) { s.wasClick = b; start(s); return; } const bool twice = s.clock - s.lastClick < .35f; s.lastClick = s.clock; choose(s, toWorld(s, s.mouse)); if (twice) { s.wasClick = b; start(s); return; } } } s.wasClick = b;
}
void draw(unsigned into, int w, int h, float dt, std::vector<float>& hud, panel::Text text) {
    auto& s = S(); if (!s.on) { if (s.tw) giveBack(s); s.in = 0; return; } if (!s.prog && !s.sick && !load(s)) { s.sick = true; s.on = false; fprintf(stderr, "the map: assets/world/map.bin or its shaders are not as they should be\n"); return; }
    s.clock += dt; if (w != s.W || h != s.H) { s.W = w; s.H = h; s.k = s.tall > 0 ? h / s.tall : std::max(1.f, h / 900.f); s.moved = true; keepIn(s); s.s = std::max(s.s, s.sTo); }
    if (s.asked) { s.asked = false; if (s.sTo <= least(s) * 1.01f) s.sTo = 1.75f * s.k; s.to = s.me; keepIn(s); s.mid = s.to; s.s = s.sTo; s.moved = true; }      // it opens where one stands, as near as it was looked at last
    { const float e = 1 - std::exp(-dt * 14); const float was = s.s; const vec2 m = s.mid; s.s = std::exp(std::log(s.s) + (std::log(s.sTo) - std::log(s.s)) * e); if (std::fabs(s.s / s.sTo - 1) < .0005f) s.s = s.sTo; const float g = std::fabs(1 / was - 1 / s.sTo) > 1e-9f ? (1 / was - 1 / s.s) / (1 / was - 1 / s.sTo) : e; s.mid = {s.mid.x + (s.to.x - s.mid.x) * g, s.mid.y + (s.to.y - s.mid.y) * g}; if (far(s.mid, s.to) * s.s < .05f) s.mid = s.to; if (was != s.s || m.x != s.mid.x || m.y != s.mid.y) s.moved = true; }      // so the point under the mouse stays under it all the way
    if (!room(s, w, h)) { s.sick = true; s.on = false; giveBack(s); glBindFramebuffer(GL_FRAMEBUFFER, into); return; } if (s.moved) sheet(s, w, h); s.in = std::min(1.f, s.in + dt * 7);
    glBindFramebuffer(GL_FRAMEBUFFER, into); glViewport(0, 0, w, h); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glUseProgram(s.flatP); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, s.tOne); glUniform1i(glGetUniformLocation(s.flatP, "uPic"), 0); glUniform1f(glGetUniformLocation(s.flatP, "uIn"), s.in); glBindVertexArray(s.vao); glDrawArrays(GL_TRIANGLES, 0, 3); glDisable(GL_BLEND); glBindVertexArray(0);
    Ink P{hud, s.in}; Writer T{hud, text, s.in}; words(s, T, P); border(s, T, P); marks(s, T, P) /* last: the card with its button lies over the box of colours and the compass */;
}
int test(const std::string& list, const std::string& dir, int w, int h, GLFWwindow*, panel::Text text) {
    auto& s = S(); const GLuint hp = program(readText(assetPath("shaders/hud.vert")).c_str(), readText(assetPath("shaders/hud.frag")).c_str()); if (!hp) { fprintf(stderr, "no letters\n"); return 1; } int fw, fh, fc; GLuint ft, vao, vb, tex, fb; unsigned char* f = stbi_load(assetPath("assets/ui/font.png").c_str(), &fw, &fh, &fc, 1); if (!f) return 1;
    glGenTextures(1, &ft); glBindTexture(GL_TEXTURE_2D, ft); glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, fw, fh, 0, GL_RED, GL_UNSIGNED_BYTE, f); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); stbi_image_free(f); glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0); glGenVertexArrays(1, &vao); glGenBuffers(1, &vb);
    const auto ink = [&](const std::vector<float>& v, const char* n) {
        glUseProgram(hp); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, ft); glUniform1i(glGetUniformLocation(hp, "uFont"), 0); glUniform2f(glGetUniformLocation(hp, "uSize"), float(w), float(h)); glBindVertexArray(vao); glBindBuffer(GL_ARRAY_BUFFER, vb); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * 4), v.data(), GL_STREAM_DRAW); for (GLuint q : {0u, 1u}) { glEnableVertexAttribArray(q); glVertexAttribPointer(q, 4, GL_FLOAT, 0, 32, reinterpret_cast<void*>(size_t(q) * 16)); } glEnable(GL_BLEND); glDrawArrays(GL_TRIANGLES, 0, int(v.size() / 8)); glDisable(GL_BLEND);
        std::vector<uint8_t> p(size_t(w) * h * 3), q(p.size()); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, p.data()); for (int r = 0; r < h; r++) memcpy(&q[size_t(r) * w * 3], &p[size_t(h - 1 - r) * w * 3], size_t(w) * 3); stbi_write_png((dir + "/" + n + ".png").c_str(), w, h, 3, q.data(), w * 3); fprintf(stderr, "%s: %d triangles of letters and marks, %s, error %x\n", n, int(v.size() / 24), s.pin ? s.pinName.c_str() : "", glGetError());
    };
    {      // the wheel with everything that is meant for it, for its picture alone
        using namespace things; static const struct { const char *name, *line; Sign s; std::vector<std::string> kinds; } R[] = {{"Empty hands", "Put everything away", HANDS, {}}, {"Drone", "Fly with a live camera view", DRONE, {}}, {"Skateboard", "Ride, and jump the steps", BOARD, {}}, {"Pogo stick", "Time your landings to hop higher", POGO, {}}, {"Washer", "Clean the soot off the stone", WASHER, {"Fan nozzle", "Pencil jet", "Turbo"}}, {"Snowball", "Hold to aim, release to throw", SNOWBALL, {}}, {"Umbrella", "Stay dry in the rain", UMBRELLA, {}}, {"Coffee", "A hot cup to go", COFFEE, {}}};
        for (auto& q : R) ring::row(things::wheel(), {q.name, q.line, [k = q.s](ring::Pen& p) { draw(p, k); }, q.kinds, q.s == SNOWBALL ? std::function<std::string()>([] { return std::string("Needs snow on the ground"); }) : nullptr}); ring::holds(things::wheel(), 2);
    }
    if (const char* q = getenv("MAPHAND")) { float tall = 0, top = 0; if (sscanf(q, "%f,%f", &tall, &top) > 0) hand(tall, top); }      // as on a telephone: MAPHAND=844,103
    std::ifstream in(list); std::string l; while (std::getline(in, l)) {
        char n[64]; float x, y, z, px = 0, py = 0; const int got = sscanf(l.c_str(), "%63s %f %f %f %f %f", n, &x, &y, &z, &px, &py); if (got == 3 && l[0] != '#') { glBindFramebuffer(GL_FRAMEBUFFER, fb); glViewport(0, 0, w, h); glClearColor(.42f, .47f, .44f, 1); glClear(GL_COLOR_BUFFER_BIT); ring::stage(0, x, y); std::vector<float> v; ring::draw(v, w, h, 1, text); ink(v, n); continue; }      // "name dx dy": the wheel
        if (got < 4 || l[0] == '#') continue; you({-.5f, -84}, PI / 2); show(true); std::vector<float> v; draw(fb, w, h, 1, v, text); s.to = {x, y}; s.sTo = z * s.k; keepIn(s); s.mid = s.to; s.s = s.sTo; s.moved = true; if (got == 6) choose(s, {px, py}); v.clear(); draw(fb, w, h, 1, v, text);
        ink(v, n);
    } return 0;
}
}
