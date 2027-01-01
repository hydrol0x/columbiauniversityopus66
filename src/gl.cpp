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
