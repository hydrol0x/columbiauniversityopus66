import re
p='src/gl.h'; s=open(p).read()
s=s.replace('bool glLoad(void* (*get)(const char*));\n','bool glLoad(void* (*get)(const char*));\nvoid stillBuffer(GLenum target, size_t size, const void* data);      // a buffer that is filled once (gl.cpp); parts may be sent later when data is null\n',1)
s=s.replace('inline bool glLoad(void* (*)(const char*)) { return true; }\n','inline bool glLoad(void* (*)(const char*)) { return true; }\ninline void stillBuffer(GLenum target, size_t size, const void* data) { glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW); }\n',1)
if 'GETSTRINGI' not in s: s=s.replace(' X(GETSTRING,GetString)',' X(GETSTRING,GetString) X(GETSTRINGI,GetStringi)',1)
open(p,'w').write(s)
p='src/gl.cpp'; s=open(p).read()
s=s.replace('bool glLoad(','''// Some drivers keep a second copy of every buffer in ordinary memory in case it is written again. Where a buffer can be declared finished, that copy (more than a gigabyte here) is saved.
static PFNGLBUFFERSTORAGEPROC storage = nullptr;
void stillBuffer(GLenum target, size_t size, const void* data) { if (storage && size) storage(target, GLsizeiptr(size), data, data ? 0 : GL_DYNAMIC_STORAGE_BIT); else glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW); }
bool glLoad(''',1)
s=s.replace('    return ok;','    if (ok) { GLint n = 0; glGetIntegerv(GL_NUM_EXTENSIONS, &n); for (GLint k = 0; k < n && !storage; k++) if (auto* e = (const char*)glGetStringi(GL_EXTENSIONS, GLuint(k))) if (!strcmp(e, "GL_ARB_buffer_storage")) storage = (PFNGLBUFFERSTORAGEPROC)get("glBufferStorage"); }\n    return ok;',1)
s=s.replace('#include <cstdio>','#include <cstdio>\n#include <cstring>',1)
open(p,'w').write(s)
for p in ('src/render.cpp','src/statics.cpp','src/grass.cpp','src/cover.cpp'):
    s=open(p).read(); s,n=re.subn(r'glBufferData\((GL_ARRAY_BUFFER|GL_ELEMENT_ARRAY_BUFFER), ((?:[^(),]|\((?:[^()]|\([^()]*\))*\))+), ((?:[^(),]|\((?:[^()]|\([^()]*\))*\))+), GL_STATIC_DRAW\)',r'stillBuffer(\1, \2, \3)',s); print(p,n); open(p,'w').write(s)
