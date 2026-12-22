#include "gl.h"
#ifndef __EMSCRIPTEN__
#include <cstdio>
#define X(U, N) PFNGL##U##PROC gl##N = nullptr;
GL_FUNCS(X)
#undef X
bool glLoad(void* (*get)(const char*)) {
    bool ok = true;
#define X(U, N) gl##N = (PFNGL##U##PROC)get("gl" #N); if (!gl##N) { fprintf(stderr, "missing gl" #N "\n"); ok = false; }
    GL_FUNCS(X)
#undef X
    return ok;
}
#endif
