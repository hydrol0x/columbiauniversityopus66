// CARDSTATS=1: after the thirtieth picture, what lies on the graphics card, the largest first. Asks the driver itself (needs one that knows OpenGL 4.5; for tests only)
#include "gl.h"
#include <GLFW/glfw3.h>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
void cardStats() {
#ifndef __EMSCRIPTEN__
    static int n = getenv("CARDSTATS") ? 0 : -1; if (n < 0 || ++n != 30) return;
    typedef void (*Lev)(GLuint, GLint, GLenum, GLint*); typedef void (*Buf)(GLuint, GLenum, GLint64*); typedef void (*Par)(GLuint, GLenum, GLint*); typedef GLboolean (*Is)(GLuint);
    const Lev lev = Lev(glfwGetProcAddress("glGetTextureLevelParameteriv")); const Buf buf = Buf(glfwGetProcAddress("glGetNamedBufferParameteri64v")); const Par par = Par(glfwGetProcAddress("glGetTextureParameteriv")); const Is isTexture = Is(glfwGetProcAddress("glIsTexture")), isBuffer = Is(glfwGetProcAddress("glIsBuffer")); if (!lev || !buf || !par || !isTexture || !isBuffer) return;
    struct Row { double mb; std::string what; }; std::vector<Row> r; double tex = 0, bufs = 0; char s[200];
    for (GLuint k = 1; k < 20000; k++) {
        if (isTexture(k)) {
            GLint target = 0; par(k, 0x1006 /* GL_TEXTURE_TARGET */, &target); const int faces = target == GL_TEXTURE_CUBE_MAP ? 6 : 1; double b = 0; GLint w0 = 0, h0 = 0, d0 = 0, f = 0; int l = 0;
            for (; l < 15; l++) { GLint w = 0, h = 0, d = 0, c = 0, z = 0; lev(k, l, GL_TEXTURE_WIDTH, &w); if (w <= 0) break; lev(k, l, GL_TEXTURE_HEIGHT, &h); lev(k, l, GL_TEXTURE_DEPTH, &d); lev(k, l, GL_TEXTURE_COMPRESSED, &c); if (!l) w0 = w, h0 = h, d0 = d, lev(k, 0, GL_TEXTURE_INTERNAL_FORMAT, &f);
                if (c) { lev(k, l, GL_TEXTURE_COMPRESSED_IMAGE_SIZE, &z); b += double(z) * faces; } else { int bits = 0; for (GLenum e : {GL_TEXTURE_RED_SIZE, GL_TEXTURE_GREEN_SIZE, GL_TEXTURE_BLUE_SIZE, GL_TEXTURE_ALPHA_SIZE, GL_TEXTURE_DEPTH_SIZE}) { GLint q = 0; lev(k, l, e, &q); bits += q; } if (bits == 24) bits = 32; b += double(w) * h * std::max(1, d) * bits / 8 * faces; } }
            tex += b * 1e-6; snprintf(s, sizeof s, "texture %u  %d x %d x %d, %d levels, format %x", k, w0, h0, d0, l, unsigned(f)); r.push_back({b * 1e-6, s}); }
        if (isBuffer(k)) { GLint64 z = 0; buf(k, GL_BUFFER_SIZE, &z); bufs += double(z) * 1e-6; snprintf(s, sizeof s, "buffer %u", k); r.push_back({double(z) * 1e-6, s}); }
    }
    while (glGetError()) {}
    std::sort(r.begin(), r.end(), [](const Row& a, const Row& b) { return a.mb > b.mb; }); fprintf(stderr, "card: textures %.0f MB, buffers %.0f MB\n", tex, bufs); for (size_t k = 0; k < r.size() && k < 70 && r[k].mb > 8; k++) fprintf(stderr, "card %7.0f MB  %s\n", r[k].mb, r[k].what.c_str());
#endif
}
