#include "gl.h"
#ifndef __EMSCRIPTEN__
#include <cstdio>
#define X(U, N) PFNGL##U##PROC gl##N = nullptr;
GL_FUNCS(X)
#undef X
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
bool glLoad(void* (*get)(const char*)) {
    bool ok = true;
#define X(U, N) gl##N = (PFNGL##U##PROC)get("gl" #N); if (!gl##N) { fprintf(stderr, "missing gl" #N "\n"); ok = false; }
    GL_FUNCS(X)
#undef X
    return ok;
}
#endif
