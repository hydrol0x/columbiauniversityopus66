#include "rim.h"
#include "gl.h"
#include "render.h"
#include <GLFW/glfw3.h>
#include <cmath>
#include <vector>
namespace rim {
namespace {
enum : unsigned { IMAGE = 0x9563, ONE = 0x9565, TALL = 0x9566 /* 1 x 2 pixels */, WIDE = 0x9567 /* 2 x 1 */, FOUR = 0x9568 /* 2 x 2 */, CELLW = 0x955C, CELLH = 0x955D, ROWS = 0x955E };
using GLubyte = unsigned char; typedef void (APIENTRY *Bind)(GLuint); typedef void (APIENTRY *Palette)(GLuint, GLuint, GLsizei, const GLenum*); typedef void (APIENTRY *Barrier)(GLboolean); typedef void (APIENTRY *Storage)(GLenum, GLsizei, GLenum, GLsizei, GLsizei);
Bind bindIt = nullptr; Palette palette = nullptr; Barrier barrier = nullptr; Storage storage = nullptr; int how = 0, state = -1 /* not asked yet */, cw = 16, ch = 16; bool lit = false; std::string word = "not asked";
struct Map { GLuint t = 0; int w = 0, h = 0, how = 0; float l = 0, r = 0, u = 0, d = 0; } maps[2];
bool fault(const char* what) { const GLenum e = glGetError(); if (!e) return false; char b[96]; snprintf(b, sizeof b, "no: %s gave error %x", what, unsigned(e)); word = b; state = 0; glDisable(IMAGE); while (glGetError()) {} return true; }
void ask() {
    state = 0; if (getenv("NOCOARSE")) { word = "switched off"; return; } if (!glfwExtensionSupported("GL_NV_shading_rate_image")) { word = "no, this card has no such thing"; return; }
    bindIt = reinterpret_cast<Bind>(glfwGetProcAddress("glBindShadingRateImageNV")); palette = reinterpret_cast<Palette>(glfwGetProcAddress("glShadingRateImagePaletteNV")); barrier = reinterpret_cast<Barrier>(glfwGetProcAddress("glShadingRateImageBarrierNV")); storage = reinterpret_cast<Storage>(glfwGetProcAddress("glTexStorage2D"));
    if (!bindIt || !palette || !storage) { word = "no, the driver lacks a call"; return; }
    while (glGetError()) {}
    GLint a = 0, b = 0, n = 0; glGetIntegerv(CELLW, &a); glGetIntegerv(CELLH, &b); glGetIntegerv(ROWS, &n); if (fault("asking") || a < 1 || b < 1 || n < 4) { if (word == "not asked") word = "no, its answers make no sense"; return; } cw = a; ch = b;
    const GLenum rows[4] = {ONE, WIDE, TALL, FOUR}; palette(0, 0, 4, rows); if (fault("its table")) return; state = 1; char t[80]; snprintf(t, sizeof t, "yes, in cells of %d x %d", cw, ch); word = t;
}
}
bool can() { if (state < 0) ask(); return state == 1; } void set(int h) { how = h; } int now() { return how; } std::string about() { can(); return word; }
void on(const EyeView& e, int eye, int w, int h) {
    if (!how || !can()) return; Map& m = maps[eye & 1]; const int nx = (w + cw - 1) / cw, ny = (h + ch - 1) / ch;
    if (!m.t || m.w != nx || m.h != ny || m.how != how || std::fabs(m.l - e.l) + std::fabs(m.r - e.r) + std::fabs(m.u - e.u) + std::fabs(m.d - e.d) > .002f) {
        // how far from straight ahead, as a tangent: whoever looks ahead sees sharply to some fifteen degrees, and turning the eyes to twenty is much
        const float A = how > 1 ? .34f : .45f, B = how > 1 ? .52f : .72f; std::vector<GLubyte> q(size_t(nx) * size_t(ny)); for (int y = 0; y < ny; y++) for (int x = 0; x < nx; x++) { const float tx = e.l + (e.r - e.l) * std::min(1.f, (x + .5f) * float(cw) / float(w)), ty = e.d + (e.u - e.d) * std::min(1.f, (y + .5f) * float(ch) / float(h)), t = std::sqrt(tx * tx + ty * ty); q[size_t(y * nx + x)] = GLubyte(t < A ? 0 : t > B ? 3 : std::fabs(tx) > std::fabs(ty) ? 1 : 2); }
        while (glGetError()) {}
        if (m.t) glDeleteTextures(1, &m.t); glGenTextures(1, &m.t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, m.t); storage(GL_TEXTURE_2D, 1, GL_R8UI, nx, ny); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, nx, ny, GL_RED_INTEGER, GL_UNSIGNED_BYTE, q.data()); glPixelStorei(GL_UNPACK_ALIGNMENT, 4); if (barrier) barrier(GL_TRUE); if (fault("its map")) return; m.w = nx; m.h = ny; m.how = how; m.l = e.l; m.r = e.r; m.u = e.u; m.d = e.d; }
    bindIt(m.t); glEnable(IMAGE); static bool first = true; if (first) { first = false; if (fault("switching it on")) return; } lit = true;
}
void off() { if (lit) glDisable(IMAGE); lit = false; }
}
