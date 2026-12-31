#include "gl.h"
#ifndef __EMSCRIPTEN__
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <vector>
#include <algorithm>
#define X(U, N) PFNGL##U##PROC gl##N = nullptr;
GL_FUNCS(X)
#undef X
PFNGLMULTIDRAWELEMENTSINDIRECTPROC glMultiDrawElementsIndirect = nullptr;
// Some drivers keep a second copy of every buffer they were handed in ordinary memory (more than a gigabyte here), but none of one that was filled from another buffer. On a Mac there is only one memory.
void stillPart(GLenum target, size_t at, size_t size, const void* data) {
#ifdef __APPLE__
    glBufferSubData(target, GLintptr(at), GLsizeiptr(size), data);
#else
    static GLuint b = 0; if (!b) glGenBuffers(1, &b); glBindBuffer(GL_COPY_READ_BUFFER, b); const size_t P = size_t(8) << 20; for (size_t o = 0; o < size; o += P) { const size_t n = size - o < P ? size - o : P; glBufferData(GL_COPY_READ_BUFFER, GLsizeiptr(n), (const char*)data + o, GL_STREAM_DRAW); glCopyBufferSubData(GL_COPY_READ_BUFFER, target, 0, GLintptr(at + o), GLsizeiptr(n)); }
    glBufferData(GL_COPY_READ_BUFFER, 4, nullptr, GL_STREAM_DRAW); glBindBuffer(GL_COPY_READ_BUFFER, 0);
#endif
}
void stillBuffer(GLenum target, size_t size, const void* data) {
#ifdef __APPLE__
    glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW);
#else
    glBufferData(target, GLsizeiptr(size), nullptr, GL_STATIC_DRAW); if (data && size) stillPart(target, 0, size, data);
#endif
}
// CARD=1: adds up what lies on the graphics card, for a machine whose driver does not tell (cardHeld in megabytes: buffers, textures). It asks the driver what is bound at every new buffer or picture, so not while one plays.
static std::map<GLuint, double> gBuf, gTex; static double gBufs = 0, gTexs = 0; static bool gCounts = false;
static PFNGLBUFFERDATAPROC data0; static PFNGLDELETEBUFFERSPROC noBuf0; static PFNGLDELETETEXTURESPROC noTex0; static PFNGLTEXIMAGE2DPROC two0; static PFNGLTEXIMAGE3DPROC three0; static PFNGLCOMPRESSEDTEXIMAGE3DPROC packed0; static PFNGLGENERATEMIPMAPPROC mips0;
static void hold(std::map<GLuint, double>& m, double& sum, GLuint id, double b, bool add) { double& x = m[id]; if (!add) sum -= x, x = 0; x += b; sum += b; }
static GLuint bound(GLenum t) { GLint i = 0; glGetIntegerv(t == GL_ARRAY_BUFFER ? GL_ARRAY_BUFFER_BINDING : t == GL_ELEMENT_ARRAY_BUFFER ? GL_ELEMENT_ARRAY_BUFFER_BINDING : t == GL_COPY_READ_BUFFER ? 0x8F36 : t == GL_COPY_WRITE_BUFFER ? 0x8F37 : t == GL_UNIFORM_BUFFER ? GL_UNIFORM_BUFFER_BINDING : t == GL_PIXEL_PACK_BUFFER ? GL_PIXEL_PACK_BUFFER_BINDING : GL_PIXEL_UNPACK_BUFFER_BINDING, &i); return GLuint(i); }
static GLuint pic(GLenum t) { GLint i = 0; glGetIntegerv(t == GL_TEXTURE_2D ? GL_TEXTURE_BINDING_2D : t == GL_TEXTURE_2D_ARRAY ? GL_TEXTURE_BINDING_2D_ARRAY : t == GL_TEXTURE_3D ? GL_TEXTURE_BINDING_3D : GL_TEXTURE_BINDING_CUBE_MAP, &i); return GLuint(i); }
static std::map<GLuint, std::string> gForm; static void form(GLenum t, GLint l, GLint f, int w, int h, int d) { if (l == 0) { char b[80]; snprintf(b, sizeof b, "%d x %d x %d of kind %x", w, h, d, f); gForm[pic(t)] = b; } }
static double texel(GLint f) { switch (f) { case GL_R8: return 1; case GL_RG8: case GL_R16F: case GL_R16: case GL_R8_SNORM: case GL_DEPTH_COMPONENT16: return 2; case GL_RGBA16F: case GL_RG32F: case GL_RGBA16: case GL_RGBA16UI: return 8; case GL_RGBA32F: case GL_RGBA32UI: return 16; default: return 4; } }
static void taken(GLenum t, GLint l, double b) { hold(gTex, gTexs, pic(t), b, l > 0 || (t != GL_TEXTURE_2D && t != GL_TEXTURE_2D_ARRAY && t != GL_TEXTURE_3D)); }
void cardHeld(double& buffers, double& textures) { buffers = gBufs / 1048576; textures = gTexs / 1048576; }
// CARD=2: what the largest of it are
void cardList() { std::vector<std::pair<double, std::string>> a; for (auto& q : gTex) if (q.second > 3e6) a.push_back({q.second, "picture " + gForm[q.first]}); int n = 0; double small = 0; for (auto& q : gBuf) if (q.second > 3e6) a.push_back({q.second, "corners"}); else small += q.second, n++; std::sort(a.rbegin(), a.rend()); for (auto& q : a) fprintf(stderr, "  %7.1f MB  %s\n", q.first / 1048576, q.second.c_str()); fprintf(stderr, "  %7.1f MB  in %d small ones of corners\n", small / 1048576, n); }
static void counts() {
    gCounts = true; data0 = glBufferData; noBuf0 = glDeleteBuffers; noTex0 = glDeleteTextures; two0 = glTexImage2D; three0 = glTexImage3D; packed0 = glCompressedTexImage3D; mips0 = glGenerateMipmap;
    glBufferData = [](GLenum t, GLsizeiptr n, const void* p, GLenum u) { data0(t, n, p, u); hold(gBuf, gBufs, bound(t), double(n), false); };
    glDeleteBuffers = [](GLsizei n, const GLuint* b) { for (GLsizei k = 0; k < n; k++) hold(gBuf, gBufs, b[k], 0, false); noBuf0(n, b); }; glDeleteTextures = [](GLsizei n, const GLuint* b) { for (GLsizei k = 0; k < n; k++) hold(gTex, gTexs, b[k], 0, false); noTex0(n, b); };
    glTexImage2D = [](GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLint b, GLenum F, GLenum T, const void* p) { two0(t, l, f, w, h, b, F, T, p); form(t, l, f, w, h, 1); taken(t, l, double(w) * h * texel(f)); };
    glTexImage3D = [](GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLenum F, GLenum T, const void* p) { three0(t, l, f, w, h, d, b, F, T, p); form(t, l, f, w, h, d); taken(t, l, double(w) * h * d * texel(f)); };
    glCompressedTexImage3D = [](GLenum t, GLint l, GLenum f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLsizei n, const void* p) { packed0(t, l, f, w, h, d, b, n, p); form(t, l, GLint(f), w, h, d); taken(t, l, double(n)); };
    glGenerateMipmap = [](GLenum t) { mips0(t); const GLuint i = pic(t); hold(gTex, gTexs, i, gTex[i] / 3, true); };
}
#ifdef _WIN32
#define GLCALL __stdcall
#else
#define GLCALL
#endif
void (*gDriverBeside)(unsigned) = nullptr; /* KHR_ or ARB_parallel_shader_compile (render.cpp) */ static void (GLCALL *gThreads)(GLuint) = nullptr;
static void driverBeside(void* (*get)(const char*)) {
    auto name = (const GLubyte* (GLCALL *)(GLenum, GLuint))get("glGetStringi"); GLint n = 0; if (!name || !glGetIntegerv) return; glGetIntegerv(GL_NUM_EXTENSIONS, &n); for (GLint k = 0; k < n && k < 4000; k++) if (const char* e = (const char*)name(GL_EXTENSIONS, GLuint(k))) for (const char* w : {"KHR", "ARB"}) if (std::string("GL_") + w + "_parallel_shader_compile" == e) if (void* f = get((std::string("glMaxShaderCompilerThreads") + w).c_str())) { gThreads = (void (GLCALL *)(GLuint))f; gDriverBeside = [](unsigned t) { gThreads(t); }; return; }
}
bool glLoad(void* (*get)(const char*)) {
    bool ok = true;
#define X(U, N) gl##N = (PFNGL##U##PROC)get("gl" #N); if (!gl##N) { fprintf(stderr, "missing gl" #N "\n"); ok = false; }
    GL_FUNCS(X)
#undef X
    glMultiDrawElementsIndirect = (PFNGLMULTIDRAWELEMENTSINDIRECTPROC)get("glMultiDrawElementsIndirect");      // may be missing
    if (ok) driverBeside(get); if (ok && getenv("CARD") && !gCounts) counts();
    return ok;
}
// Many draws in one call, each with the number it has among them (gl_DrawIDARB). Believed only when a small trial is right: four draws of one square each into a picture of four dots, one of them with no copy
const char* glManyHead = "";
static bool manyTrial(const char* head);
bool glManyAtOnce(bool (*has)(const char*)) {
    if (!glMultiDrawElementsIndirect) return false; GLint big = 0, small = 0; glGetIntegerv(GL_MAJOR_VERSION, &big); glGetIntegerv(GL_MINOR_VERSION, &small); const int v = big * 10 + small;
    if ((v >= 43 || has("GL_ARB_multi_draw_indirect")) && has("GL_ARB_shader_draw_parameters") && manyTrial("#version 410 core\n#extension GL_ARB_shader_draw_parameters : require\n#define NTHDRAW gl_DrawIDARB\n")) return true;
    return v >= 46 && manyTrial("#version 460 core\n#define NTHDRAW gl_DrawID\n");      // a driver that knows it only as part of the newest language
}
static bool manyTrial(const char* head) {
    while (glGetError()) {}
    static const char* const V = "flat out int nth;\nvoid main() { nth = NTHDRAW + gl_InstanceID * 8; gl_Position = vec4((float(NTHDRAW) + float(gl_VertexID & 1)) * .5 - 1., float(gl_VertexID >> 1) * 2. - 1., 0., 1.); }\n";
    static const char* const P = "#version 410 core\nflat in int nth; layout(location = 0) out vec4 o;\nvoid main() { o = vec4(float(nth * 40 + 40) / 255.); }\n";
    const GLuint p = glCreateProgram(); for (int k = 0; k < 2; k++) { const GLuint s = glCreateShader(k ? GL_FRAGMENT_SHADER : GL_VERTEX_SHADER); const char* const text[2] = {k ? P : head, V}; glShaderSource(s, k ? 1 : 2, text, nullptr); glCompileShader(s); glAttachShader(p, s); glDeleteShader(s); } glLinkProgram(p); GLint ok = 0; glGetProgramiv(p, GL_LINK_STATUS, &ok); bool good = false;
    if (ok) {
        GLint view[4], into = 0; glGetIntegerv(GL_VIEWPORT, view); glGetIntegerv(GL_FRAMEBUFFER_BINDING, &into); GLuint va, b[2], t, f; glGenVertexArrays(1, &va); glGenBuffers(2, b); glGenTextures(1, &t); glGenFramebuffers(1, &f);
        glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 4, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER, f); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0);
        const uint16_t i[8] = {9, 9, 0, 1, 2, 2, 1, 3}; const DrawOrder d[4] = {{6, 1, 2, 0, 0}, {6, 1, 2, 0, 0}, {6, 0, 2, 0, 0}, {6, 1, 2, 0, 0}}; glBindVertexArray(va); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[0]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, sizeof i, i, GL_STREAM_DRAW); glBindBuffer(GL_DRAW_INDIRECT_BUFFER, b[1]); glBufferData(GL_DRAW_INDIRECT_BUFFER, sizeof d, d, GL_STREAM_DRAW);
        const float none[4] = {0, 0, 0, 0}; glViewport(0, 0, 4, 1); glClearBufferfv(GL_COLOR, 0, none); glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND); glUseProgram(p); glMultiDrawElementsIndirect(GL_TRIANGLES, GL_UNSIGNED_SHORT, nullptr, 4, 0);
        uint8_t q[16] = {}; glReadPixels(0, 0, 4, 1, GL_RGBA, GL_UNSIGNED_BYTE, q); good = !glGetError() && q[0] == 40 && q[4] == 80 && q[8] == 0 && q[12] == 160;
        glUseProgram(0); glBindVertexArray(0); glBindBuffer(GL_DRAW_INDIRECT_BUFFER, 0); glBindTexture(GL_TEXTURE_2D, 0); glBindFramebuffer(GL_FRAMEBUFFER, GLuint(into)); glViewport(view[0], view[1], view[2], view[3]); glDeleteFramebuffers(1, &f); glDeleteTextures(1, &t); glDeleteBuffers(2, b); glDeleteVertexArrays(1, &va); }
    glDeleteProgram(p); while (glGetError()) {} if (good) glManyHead = head; return good;
}
#endif
