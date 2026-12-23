p='src/gl.cpp'; s=open(p).read()
a=s.index('// Some drivers keep a second copy'); b=s.index('bool glLoad(')
s=s[:a]+'''// Some drivers keep a second copy of every buffer they were handed in ordinary memory (more than a gigabyte here), but none of one that was filled from another buffer. On a Mac there is only one memory.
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
'''+s[b:]
i=s.index('    if (ok) { GLint n = 0;'); j=s.index('\n',i); s=s[:i]+s[j+1:]
s=s.replace('#include <cstring>\n','')
open(p,'w').write(s)
p='src/gl.h'; s=open(p).read()
s=s.replace(' X(GETSTRING,GetString) X(GETSTRINGI,GetStringi)',' X(GETSTRING,GetString)').replace(' X(BUFFERSUBDATA,BufferSubData)',' X(BUFFERSUBDATA,BufferSubData) X(COPYBUFFERSUBDATA,CopyBufferSubData)',1)
s=s.replace('void stillBuffer(GLenum target, size_t size, const void* data);      // a buffer that is filled once (gl.cpp); parts may be sent later when data is null\n','void stillBuffer(GLenum target, size_t size, const void* data); void stillPart(GLenum target, size_t at, size_t size, const void* data);      // a buffer that is filled once, whole or part by part (gl.cpp)\n')
s=s.replace('data, GL_STATIC_DRAW); }\n','data, GL_STATIC_DRAW); }\ninline void stillPart(GLenum target, size_t at, size_t size, const void* data) { glBufferSubData(target, GLintptr(at), GLsizeiptr(size), data); }\n',1)
open(p,'w').write(s)
import re
for p in ('src/statics.cpp','src/render.cpp'):
    s=open(p).read()
    s=s.replace('glBufferSubData(GL_ARRAY_BUFFER, 0, nv * 32, m.v.data())','stillPart(GL_ARRAY_BUFFER, 0, nv * 32, m.v.data())').replace('glBufferSubData(GL_ARRAY_BUFFER, (nv + ex[b]) * 32,','stillPart(GL_ARRAY_BUFFER, (nv + ex[b]) * 32,').replace('glBufferSubData(GL_ARRAY_BUFFER, npv * 32,','stillPart(GL_ARRAY_BUFFER, npv * 32,'); open(p,'w').write(s)
