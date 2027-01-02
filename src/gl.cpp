#define GL_BARE      // here the names mean WebGL itself
#include "gl.h"
#ifndef __EMSCRIPTEN__
#include <cstdio>
#include <cstdlib>
#if defined(__linux__) || defined(__APPLE__)
#include <sys/mman.h>
#include <unistd.h>
#endif
#define X(U, N) PFNGL##U##PROC gl##N = nullptr;
GL_FUNCS(X)
#undef X
// Some drivers keep a second copy of every buffer they were handed in ordinary memory (more than a gigabyte here), but none of one that was filled from another buffer. On a Mac there is only one memory.
bool slices() { static const bool yes = !getenv("NOSLICES"); return yes; }
// The pages that lie wholly in here go back to the system at once; the list still has its place, but reads as nothing from now on.
static void letGo(const void* p, size_t n) {
#if defined(__linux__) || defined(__APPLE__)
    const size_t page = size_t(sysconf(_SC_PAGESIZE)), a = (size_t(p) + page - 1) / page * page, b = (size_t(p) + n) / page * page; if (b <= a) return;
#ifdef __APPLE__
    madvise((void*)a, b - a, MADV_FREE);
#else
    madvise((void*)a, b - a, MADV_DONTNEED);
#endif
#else
    (void)p; (void)n;
#endif
}
static void part(GLenum target, size_t at, size_t size, const void* data, bool gone) {
#ifdef __APPLE__
    const size_t P = gone ? size_t(8) << 20 : size; for (size_t o = 0; o < size; o += P) { const size_t n = size - o < P ? size - o : P; glBufferSubData(target, GLintptr(at + o), GLsizeiptr(n), (const char*)data + o); if (gone) letGo((const char*)data + o, n); }
#else
    static GLuint b = 0; if (!b) glGenBuffers(1, &b); glBindBuffer(GL_COPY_READ_BUFFER, b); const size_t P = size_t(8) << 20; for (size_t o = 0; o < size; o += P) { const size_t n = size - o < P ? size - o : P; glBufferData(GL_COPY_READ_BUFFER, GLsizeiptr(n), (const char*)data + o, GL_STREAM_DRAW); glCopyBufferSubData(GL_COPY_READ_BUFFER, target, 0, GLintptr(at + o), GLsizeiptr(n)); if (gone) letGo((const char*)data + o, n); }
    glBufferData(GL_COPY_READ_BUFFER, 4, nullptr, GL_STREAM_DRAW); glBindBuffer(GL_COPY_READ_BUFFER, 0);
#endif
}
void stillPart(GLenum target, size_t at, size_t size, const void* data) { part(target, at, size, data, false); }
void stillAway(GLenum target, size_t size, void* data) {
    if (!slices()) { stillBuffer(target, size, data); return; } glBufferData(target, GLsizeiptr(size), nullptr, GL_STATIC_DRAW); if (data && size) part(target, 0, size, data, true);
}
void stillBuffer(GLenum target, size_t size, const void* data) {
#ifdef __APPLE__
    glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW);
#else
    glBufferData(target, GLsizeiptr(size), nullptr, GL_STATIC_DRAW); if (data && size) stillPart(target, 0, size, data);
#endif
}
bool glLoad(void* (*get)(const char*)) {
    bool ok = true;
#define X(U, N) gl##N = (PFNGL##U##PROC)get("gl" #N); if (!gl##N) { fprintf(stderr, "missing gl" #N "\n"); ok = false; }
    GL_FUNCS(X)
#undef X
    return ok;
}
#endif
#if defined(__EMSCRIPTEN__) || defined(GL_KEPT)
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <vector>
// What the card was told last; ~0u, or nothing: not known, and then the next call goes through. Only what goes through here changes it: a page has one context and one thread, and when that context is lost the page has to load again (quality.cpp: onLost).
namespace {
enum { UNITS = 32, KINDS = 4, NONE = -1 }; constexpr uint32_t ANY = ~0u;
struct Told { uint32_t v[4] = {ANY, ANY, ANY, ANY}; bool known = false; bool same(uint32_t a, uint32_t b = 0, uint32_t c = 0, uint32_t d = 0) { const uint32_t n[4] = {a, b, c, d}; if (known && !memcmp(v, n, sizeof n)) return true; memcpy(v, n, sizeof n); known = true; return false; } };
uint32_t bitsOf(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }
uint32_t want = 0, unit = 0 /* the unit asked for, and the card's: it hears of another one only when something is done there */, tex[UNITS][KINDS], prog = ANY, vao = ANY, array = ANY, drawTo = ANY, readFrom = ANY; Told caps[8], depthMask, depthFunc, colorMask, cull, blend, equation, offset, view, scissor, clearTo;
struct Values { std::vector<std::vector<uint32_t>> at; /* of each place the numbers it has */ }; std::vector<Values> values;      // of each program
const bool begun = [] { memset(tex, 255, sizeof tex); return true; }();
#ifdef GL_CHECK      // for tests: whatever is left out is compared with what the card says it has (em++ -DGL_CHECK gl.cpp)
long left = 0, wrong = 0; void tell(bool ok, const char* what, int a = 0, int b = 0) { left++; if (!ok && wrong++ < 50) printf("GL_CHECK wrong: %s %d %d\n", what, a, b); if (left == 100000 || left % 1000000 == 0) printf("GL_CHECK %ld left out, %ld wrong\n", left, wrong); }
void isInt(GLenum k, GLint v, const char* what) { GLint g = -7; glGetIntegerv(k, &g); tell(g == v, what, g, v); }
#define CHECK(...) __VA_ARGS__
#else
#define CHECK(...)
#endif
int kindOf(GLenum t) { return t == GL_TEXTURE_2D ? 0 : t == GL_TEXTURE_2D_ARRAY ? 1 : t == GL_TEXTURE_3D ? 2 : t == GL_TEXTURE_CUBE_MAP ? 3 : NONE; }
int capOf(GLenum c) { switch (c) { case GL_BLEND: return 0; case GL_CULL_FACE: return 1; case GL_DEPTH_TEST: return 2; case GL_SCISSOR_TEST: return 3; case GL_POLYGON_OFFSET_FILL: return 4; default: return NONE; } }
void there() { if (unit != want) glActiveTexture(GL_TEXTURE0 + (unit = want)); }
void cap(GLenum c, bool on) { const int k = capOf(c); if (k != NONE && caps[k].same(on)) { CHECK(tell(glIsEnabled(c) == on, "switch", int(c), on);) return; } on ? glEnable(c) : glDisable(c); }
// The same numbers for the same place as before? An array is known by its first place, as the engine names it: whoever set one by "name[3]" too would have to forget it here
bool kept(GLint l, const void* v, size_t words, size_t each) {
    if (l < 0) return true; if (prog == ANY || !prog) return false; if (prog >= values.size()) values.resize(prog + 1); auto& at = values[prog].at; if (size_t(l) >= at.size()) at.resize(size_t(l) + 1); auto& o = at[size_t(l)]; if (o.size() != words || memcmp(o.data(), v, words * 4)) { const auto* w = static_cast<const uint32_t*>(v); o.assign(w, w + words); return false; }
    CHECK(GLfloat g[16] = {}; isInt(GL_CURRENT_PROGRAM, GLint(prog), "program of a number"); glGetUniformfv(prog, l, g); bool ok = true; for (size_t k = 0; k < each; k++) { float f; memcpy(&f, &o[k], 4); ok &= g[k] == f || g[k] == float(int32_t(o[k])) || g[k] == float(o[k]); } tell(ok, "number", int(prog), l);) (void)each;
    return true;
}
void forget(GLuint id) { if (id < values.size()) values[id].at.clear(); if (prog == id) prog = ANY; }
}
extern "C" {
void keptActiveTexture(GLenum u) { want = u - GL_TEXTURE0; }
void keptBindTexture(GLenum t, GLuint id) { const int k = kindOf(t); if (k != NONE && want < UNITS) { if (tex[want][k] == id) { CHECK(there(); static const GLenum ask[] = {GL_TEXTURE_BINDING_2D, GL_TEXTURE_BINDING_2D_ARRAY, GL_TEXTURE_BINDING_3D, GL_TEXTURE_BINDING_CUBE_MAP}; isInt(ask[k], GLint(id), "texture");) return; } tex[want][k] = id; } there(); glBindTexture(t, id); }
void keptDeleteTextures(GLsizei n, const GLuint* id) { for (GLsizei j = 0; j < n; j++) if (id[j]) for (auto& u : tex) for (auto& t : u) if (t == id[j]) t = 0; glDeleteTextures(n, id); }
void keptUseProgram(GLuint id) { if (prog == id) { CHECK(isInt(GL_CURRENT_PROGRAM, GLint(id), "program");) return; } prog = id; glUseProgram(id); }
void keptLinkProgram(GLuint id) { forget(id); glLinkProgram(id); }
void keptDeleteProgram(GLuint id) { forget(id); glDeleteProgram(id); }
void keptBindVertexArray(GLuint id) { if (vao == id) { CHECK(isInt(GL_VERTEX_ARRAY_BINDING, GLint(id), "vertex array");) return; } vao = id; glBindVertexArray(id); }
void keptDeleteVertexArrays(GLsizei n, const GLuint* id) { for (GLsizei j = 0; j < n; j++) if (id[j] && vao == id[j]) vao = 0; glDeleteVertexArrays(n, id); }
void keptBindBuffer(GLenum t, GLuint id) { if (t == GL_ARRAY_BUFFER) { if (array == id) { CHECK(isInt(GL_ARRAY_BUFFER_BINDING, GLint(id), "buffer");) return; } array = id; } glBindBuffer(t, id); }      // that of the triangles belongs to the vertex array
void keptDeleteBuffers(GLsizei n, const GLuint* id) { for (GLsizei j = 0; j < n; j++) if (id[j] && array == id[j]) array = 0; glDeleteBuffers(n, id); }
void keptBindFramebuffer(GLenum t, GLuint id) { const bool d = t != GL_READ_FRAMEBUFFER, r = t != GL_DRAW_FRAMEBUFFER; if ((!d || drawTo == id) && (!r || readFrom == id)) { CHECK(if (d) isInt(GL_DRAW_FRAMEBUFFER_BINDING, GLint(id), "target"); if (r) isInt(GL_READ_FRAMEBUFFER_BINDING, GLint(id), "source");) return; } if (d) drawTo = id; if (r) readFrom = id; glBindFramebuffer(t, id); }
void keptDeleteFramebuffers(GLsizei n, const GLuint* id) { for (GLsizei j = 0; j < n; j++) if (id[j]) { if (drawTo == id[j]) drawTo = 0; if (readFrom == id[j]) readFrom = 0; } glDeleteFramebuffers(n, id); }
void keptEnable(GLenum c) { cap(c, true); }
void keptDisable(GLenum c) { cap(c, false); }
void keptDepthMask(GLboolean on) { if (!depthMask.same(on)) glDepthMask(on); CHECK(else { GLboolean g; glGetBooleanv(GL_DEPTH_WRITEMASK, &g); tell(g == on, "depth mask"); }) }
void keptDepthFunc(GLenum f) { if (!depthFunc.same(f)) glDepthFunc(f); CHECK(else isInt(GL_DEPTH_FUNC, GLint(f), "depth test");) }
void keptColorMask(GLboolean r, GLboolean g, GLboolean b, GLboolean a) { if (!colorMask.same(r, g, b, a)) glColorMask(r, g, b, a); CHECK(else { GLboolean q[4]; glGetBooleanv(GL_COLOR_WRITEMASK, q); tell(q[0] == r && q[1] == g && q[2] == b && q[3] == a, "colour mask"); }) }
void keptCullFace(GLenum f) { if (!cull.same(f)) glCullFace(f); CHECK(else isInt(GL_CULL_FACE_MODE, GLint(f), "side");) }
void keptBlendFunc(GLenum s, GLenum d) { keptBlendFuncSeparate(s, d, s, d); }
void keptBlendFuncSeparate(GLenum s, GLenum d, GLenum sa, GLenum da) { if (!blend.same(s, d, sa, da)) glBlendFuncSeparate(s, d, sa, da); CHECK(else { isInt(GL_BLEND_SRC_RGB, GLint(s), "blend"); isInt(GL_BLEND_DST_RGB, GLint(d), "blend"); isInt(GL_BLEND_SRC_ALPHA, GLint(sa), "blend"); isInt(GL_BLEND_DST_ALPHA, GLint(da), "blend"); }) }
void keptBlendEquation(GLenum e) { if (!equation.same(e)) glBlendEquation(e); CHECK(else isInt(GL_BLEND_EQUATION_RGB, GLint(e), "blend equation");) }
void keptPolygonOffset(GLfloat f, GLfloat u) { if (!offset.same(bitsOf(f), bitsOf(u))) glPolygonOffset(f, u); CHECK(else { GLfloat g[2]; glGetFloatv(GL_POLYGON_OFFSET_FACTOR, g); glGetFloatv(GL_POLYGON_OFFSET_UNITS, g + 1); tell(g[0] == f && g[1] == u, "offset"); }) }
void keptViewport(GLint x, GLint y, GLsizei w, GLsizei h) { if (!view.same(uint32_t(x), uint32_t(y), uint32_t(w), uint32_t(h))) glViewport(x, y, w, h); CHECK(else { GLint g[4]; glGetIntegerv(GL_VIEWPORT, g); tell(g[0] == x && g[1] == y && g[2] == w && g[3] == h, "viewport"); }) }
void keptScissor(GLint x, GLint y, GLsizei w, GLsizei h) { if (!scissor.same(uint32_t(x), uint32_t(y), uint32_t(w), uint32_t(h))) glScissor(x, y, w, h); CHECK(else { GLint g[4]; glGetIntegerv(GL_SCISSOR_BOX, g); tell(g[0] == x && g[1] == y && g[2] == w && g[3] == h, "scissor"); }) }
void keptClearColor(GLfloat r, GLfloat g, GLfloat b, GLfloat a) { if (!clearTo.same(bitsOf(r), bitsOf(g), bitsOf(b), bitsOf(a))) glClearColor(r, g, b, a); CHECK(else { GLfloat q[4]; glGetFloatv(GL_COLOR_CLEAR_VALUE, q); tell(q[0] == r && q[1] == g && q[2] == b && q[3] == a, "clear colour"); }) }
void keptTexImage2D(GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLint b, GLenum e, GLenum y, const void* p) { there(); glTexImage2D(t, l, f, w, h, b, e, y, p); }
void keptTexImage3D(GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLenum e, GLenum y, const void* p) { there(); glTexImage3D(t, l, f, w, h, d, b, e, y, p); }
void keptTexSubImage2D(GLenum t, GLint l, GLint x, GLint y, GLsizei w, GLsizei h, GLenum e, GLenum k, const void* p) { there(); glTexSubImage2D(t, l, x, y, w, h, e, k, p); }
void keptTexSubImage3D(GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum e, GLenum k, const void* p) { there(); glTexSubImage3D(t, l, x, y, z, w, h, d, e, k, p); }
#ifdef __EMSCRIPTEN__
void keptTexStorage3D(GLenum t, GLsizei n, GLenum f, GLsizei w, GLsizei h, GLsizei d) { there(); glTexStorage3D(t, n, f, w, h, d); }
#endif
void keptCompressedTexImage3D(GLenum t, GLint l, GLenum f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLsizei n, const void* p) { there(); glCompressedTexImage3D(t, l, f, w, h, d, b, n, p); }
void keptCompressedTexSubImage3D(GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum f, GLsizei n, const void* p) { there(); glCompressedTexSubImage3D(t, l, x, y, z, w, h, d, f, n, p); }
void keptTexParameteri(GLenum t, GLenum k, GLint v) { there(); glTexParameteri(t, k, v); }
void keptTexParameterf(GLenum t, GLenum k, GLfloat v) { there(); glTexParameterf(t, k, v); }
void keptGenerateMipmap(GLenum t) { there(); glGenerateMipmap(t); }
void keptGetIntegerv(GLenum k, GLint* v) { there(); glGetIntegerv(k, v); }
void keptUniform1i(GLint l, GLint x) { if (!kept(l, &x, 1, 1)) glUniform1i(l, x); }
void keptUniform1f(GLint l, GLfloat x) { if (!kept(l, &x, 1, 1)) glUniform1f(l, x); }
void keptUniform2f(GLint l, GLfloat x, GLfloat y) { const GLfloat v[2] = {x, y}; if (!kept(l, v, 2, 2)) glUniform2f(l, x, y); }
void keptUniform3f(GLint l, GLfloat x, GLfloat y, GLfloat z) { const GLfloat v[3] = {x, y, z}; if (!kept(l, v, 3, 3)) glUniform3f(l, x, y, z); }
void keptUniform4f(GLint l, GLfloat x, GLfloat y, GLfloat z, GLfloat w) { const GLfloat v[4] = {x, y, z, w}; if (!kept(l, v, 4, 4)) glUniform4f(l, x, y, z, w); }
void keptUniform4i(GLint l, GLint x, GLint y, GLint z, GLint w) { const GLint v[4] = {x, y, z, w}; if (!kept(l, v, 4, 4)) glUniform4i(l, x, y, z, w); }
void keptUniform3fv(GLint l, GLsizei n, const GLfloat* v) { if (!kept(l, v, size_t(n) * 3, 3)) glUniform3fv(l, n, v); }
void keptUniform4fv(GLint l, GLsizei n, const GLfloat* v) { if (!kept(l, v, size_t(n) * 4, 4)) glUniform4fv(l, n, v); }
void keptUniform4uiv(GLint l, GLsizei n, const GLuint* v) { if (!kept(l, v, size_t(n) * 4, 4)) glUniform4uiv(l, n, v); }
void keptUniformMatrix4fv(GLint l, GLsizei n, GLboolean turn, const GLfloat* v) { const uint32_t other = ANY; if (turn ? kept(l, &other, 1, 0), true : !kept(l, v, size_t(n) * 16, 16)) glUniformMatrix4fv(l, n, turn, v); }
}
#ifdef GL_KEPT
void keptEnablei(GLenum c, GLuint k) { if (const int q = capOf(c); q != NONE) caps[q].known = false; glEnablei(c, k); }
void keptColorMaski(GLuint k, GLboolean r, GLboolean g, GLboolean b, GLboolean a) { colorMask.known = false; glColorMaski(k, r, g, b, a); }
void keptGetTexImage(GLenum t, GLint l, GLenum f, GLenum y, void* p) { there(); glGetTexImage(t, l, f, y, p); }
void keptGetTexLevelParameteriv(GLenum t, GLint l, GLenum k, GLint* v) { there(); glGetTexLevelParameteriv(t, l, k, v); }
void keptGetTexParameteriv(GLenum t, GLenum k, GLint* v) { there(); glGetTexParameteriv(t, k, v); }
#endif
#endif
