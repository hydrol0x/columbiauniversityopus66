// Minimal OpenGL 4.1 core / WebGL2 function loader.
#pragma once
#include <cstddef>
#define GLSL_ES "#version 300 es\nprecision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp sampler2DShadow;precision highp sampler2DArrayShadow;precision highp usampler2D;\n#define WEB 1\n"
#ifdef __EMSCRIPTEN__
#include <GLES3/gl3.h>
#include <GLES2/gl2ext.h>
#define GLSL_HEADER GLSL_ES "#define LIFTED\n"
constexpr unsigned LIFT = 0xA0080200u;      // the slopes of corners (three numbers of ten bits and one of two) begin at 0 there and not below it: Direct3D has no such numbers with a sign, and a browser on Windows then turns those of all corners into others by itself, a second time in memory and anew with every small change (vtxLayout, gbuffer.vert)
inline bool glLoad(void* (*)(const char*)) { return true; }
inline void stillBuffer(GLenum target, size_t size, const void* data) { glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW); }
inline void stillAway(GLenum target, size_t size, void* data) { glBufferData(target, GLsizeiptr(size), data, GL_STATIC_DRAW); } inline bool slices() { return false; }
inline void stillPart(GLenum target, size_t at, size_t size, const void* data) { glBufferSubData(target, GLintptr(at), GLsizeiptr(size), data); }
#else
#include "GL/glcorearb.h"
#define GLSL_HEADER "#version 410 core\n#define WEB 0\n"
constexpr unsigned LIFT = 0;
#define GL_FUNCS(X) \
 X(GETSTRING,GetString) X(GETINTEGERV,GetIntegerv) X(GETERROR,GetError) X(ENABLE,Enable) X(DISABLE,Disable) X(CLEAR,Clear) X(CLEARCOLOR,ClearColor) X(CLEARDEPTH,ClearDepth) \
 X(CLEARBUFFERFV,ClearBufferfv) X(CLEARBUFFERUIV,ClearBufferuiv) X(PROVOKINGVERTEX,ProvokingVertex) X(VIEWPORT,Viewport) X(SCISSOR,Scissor) X(DEPTHFUNC,DepthFunc) X(DEPTHMASK,DepthMask) X(COLORMASK,ColorMask) X(COLORMASKI,ColorMaski) X(ENABLEI,Enablei) X(CULLFACE,CullFace) X(FRONTFACE,FrontFace) \
 X(BLENDFUNC,BlendFunc) X(BLENDFUNCSEPARATE,BlendFuncSeparate) X(BLENDEQUATION,BlendEquation) X(POLYGONOFFSET,PolygonOffset) X(GENTEXTURES,GenTextures) X(DELETETEXTURES,DeleteTextures) X(BINDTEXTURE,BindTexture) \
 X(ACTIVETEXTURE,ActiveTexture) X(TEXIMAGE2D,TexImage2D) X(TEXIMAGE3D,TexImage3D) X(TEXSUBIMAGE2D,TexSubImage2D) X(TEXSUBIMAGE3D,TexSubImage3D) X(TEXPARAMETERI,TexParameteri) X(TEXPARAMETERF,TexParameterf) X(TEXPARAMETERFV,TexParameterfv) \
 X(COMPRESSEDTEXIMAGE3D,CompressedTexImage3D) X(COMPRESSEDTEXSUBIMAGE3D,CompressedTexSubImage3D) X(GENERATEMIPMAP,GenerateMipmap) X(PIXELSTOREI,PixelStorei) X(READPIXELS,ReadPixels) X(READBUFFER,ReadBuffer) \
 X(GENBUFFERS,GenBuffers) X(DELETEBUFFERS,DeleteBuffers) X(BINDBUFFER,BindBuffer) X(BUFFERDATA,BufferData) X(BUFFERSUBDATA,BufferSubData) X(COPYBUFFERSUBDATA,CopyBufferSubData) X(BINDBUFFERBASE,BindBufferBase) \
 X(GETACTIVEATTRIB,GetActiveAttrib) X(GETATTRIBLOCATION,GetAttribLocation) X(GENVERTEXARRAYS,GenVertexArrays) X(BINDVERTEXARRAY,BindVertexArray) X(ENABLEVERTEXATTRIBARRAY,EnableVertexAttribArray) X(DISABLEVERTEXATTRIBARRAY,DisableVertexAttribArray) X(VERTEXATTRIBPOINTER,VertexAttribPointer) X(VERTEXATTRIBIPOINTER,VertexAttribIPointer) X(VERTEXATTRIBDIVISOR,VertexAttribDivisor) X(VERTEXATTRIB4F,VertexAttrib4f) \
 X(DRAWARRAYS,DrawArrays) X(DRAWELEMENTS,DrawElements) X(DRAWARRAYSINSTANCED,DrawArraysInstanced) X(DRAWELEMENTSINSTANCED,DrawElementsInstanced) X(MULTIDRAWELEMENTS,MultiDrawElements) \
 X(CREATESHADER,CreateShader) X(SHADERSOURCE,ShaderSource) X(COMPILESHADER,CompileShader) X(GETSHADERIV,GetShaderiv) X(GETSHADERINFOLOG,GetShaderInfoLog) X(CREATEPROGRAM,CreateProgram) X(ATTACHSHADER,AttachShader) X(DETACHSHADER,DetachShader) X(GETATTACHEDSHADERS,GetAttachedShaders) X(LINKPROGRAM,LinkProgram) \
 X(GETPROGRAMIV,GetProgramiv) X(GETPROGRAMINFOLOG,GetProgramInfoLog) X(USEPROGRAM,UseProgram) X(DELETESHADER,DeleteShader) X(DELETEPROGRAM,DeleteProgram) X(GETUNIFORMLOCATION,GetUniformLocation) X(GETUNIFORMBLOCKINDEX,GetUniformBlockIndex) X(UNIFORMBLOCKBINDING,UniformBlockBinding) \
 X(UNIFORM1I,Uniform1i) X(UNIFORM4I,Uniform4i) X(UNIFORM1F,Uniform1f) X(UNIFORM2F,Uniform2f) X(UNIFORM3F,Uniform3f) X(UNIFORM4F,Uniform4f) X(UNIFORM4FV,Uniform4fv) X(UNIFORM4UIV,Uniform4uiv) X(UNIFORM3FV,Uniform3fv) X(UNIFORMMATRIX4FV,UniformMatrix4fv) \
 X(GETPROGRAMBINARY,GetProgramBinary) X(PROGRAMBINARY,ProgramBinary) X(PROGRAMPARAMETERI,ProgramParameteri) X(GENFRAMEBUFFERS,GenFramebuffers) X(DELETEFRAMEBUFFERS,DeleteFramebuffers) X(BINDFRAMEBUFFER,BindFramebuffer) X(FRAMEBUFFERTEXTURE2D,FramebufferTexture2D) X(FRAMEBUFFERTEXTURELAYER,FramebufferTextureLayer) X(CHECKFRAMEBUFFERSTATUS,CheckFramebufferStatus) X(DRAWBUFFERS,DrawBuffers) X(BLITFRAMEBUFFER,BlitFramebuffer) X(BLENDCOLOR,BlendColor) X(MAPBUFFERRANGE,MapBufferRange) X(UNMAPBUFFER,UnmapBuffer) X(FINISH,Finish) X(FLUSH,Flush) \
 X(GETBUFFERSUBDATA,GetBufferSubData) X(GETBUFFERPARAMETERI64V,GetBufferParameteri64v) X(GETTEXIMAGE,GetTexImage) X(GETTEXLEVELPARAMETERIV,GetTexLevelParameteriv) X(GETTEXPARAMETERIV,GetTexParameteriv) X(GETVERTEXATTRIBIV,GetVertexAttribiv) X(GETVERTEXATTRIBPOINTERV,GetVertexAttribPointerv) X(GETACTIVEUNIFORM,GetActiveUniform) X(DELETEVERTEXARRAYS,DeleteVertexArrays) X(GENQUERIES,GenQueries) X(BEGINQUERY,BeginQuery) X(ENDQUERY,EndQuery) X(GETQUERYIV,GetQueryiv) X(GETQUERYOBJECTIV,GetQueryObjectiv) X(GETQUERYOBJECTUI64V,GetQueryObjectui64v)
#define X(U, N) extern PFNGL##U##PROC gl##N;
GL_FUNCS(X)
#undef X
bool glLoad(void* (*get)(const char*));
void stillAway(GLenum target, size_t size, void* data); bool slices();      // the same, but what has been sent is given back slice by slice, so that a list and its copy never stand side by side whole; nobody may read data afterwards. NOSLICES=1: as it was
void stillBuffer(GLenum target, size_t size, const void* data); void stillPart(GLenum target, size_t at, size_t size, const void* data);      // a buffer that is filled once, whole or part by part (gl.cpp)
#endif
// Every call of WebGL is looked at by the browser, and two thirds of them set what was set already. gl.cpp remembers what the card was told and leaves those out; whoever calls glFoo in a browser calls keptFoo. Calls for the same state that are not in this list would make that memory wrong: put them in.
#if defined(__EMSCRIPTEN__) || defined(GL_KEPT)      // GL_KEPT: a program for this machine that does the same, to compare pictures (WARMERS=0: no second thread with a card of its own)
#ifndef GL_BARE
#define glActiveTexture keptActiveTexture
#define glBindTexture keptBindTexture
#define glDeleteTextures keptDeleteTextures
#define glUseProgram keptUseProgram
#define glLinkProgram keptLinkProgram
#define glDeleteProgram keptDeleteProgram
#define glBindVertexArray keptBindVertexArray
#define glDeleteVertexArrays keptDeleteVertexArrays
#define glBindBuffer keptBindBuffer
#define glDeleteBuffers keptDeleteBuffers
#define glBindFramebuffer keptBindFramebuffer
#define glDeleteFramebuffers keptDeleteFramebuffers
#define glEnable keptEnable
#define glDisable keptDisable
#define glDepthMask keptDepthMask
#define glDepthFunc keptDepthFunc
#define glColorMask keptColorMask
#define glCullFace keptCullFace
#define glBlendFunc keptBlendFunc
#define glBlendFuncSeparate keptBlendFuncSeparate
#define glBlendEquation keptBlendEquation
#define glPolygonOffset keptPolygonOffset
#define glViewport keptViewport
#define glScissor keptScissor
#define glClearColor keptClearColor
#define glTexImage2D keptTexImage2D
#define glTexImage3D keptTexImage3D
#define glTexSubImage2D keptTexSubImage2D
#define glTexSubImage3D keptTexSubImage3D
#define glTexStorage3D keptTexStorage3D
#define glCompressedTexImage3D keptCompressedTexImage3D
#define glCompressedTexSubImage3D keptCompressedTexSubImage3D
#define glTexParameteri keptTexParameteri
#define glTexParameterf keptTexParameterf
#define glGenerateMipmap keptGenerateMipmap
#define glGetIntegerv keptGetIntegerv
#define glUniform1i keptUniform1i
#define glUniform1f keptUniform1f
#define glUniform2f keptUniform2f
#define glUniform3f keptUniform3f
#define glUniform4f keptUniform4f
#define glUniform4i keptUniform4i
#define glUniform3fv keptUniform3fv
#define glUniform4fv keptUniform4fv
#define glUniform4uiv keptUniform4uiv
#define glUniformMatrix4fv keptUniformMatrix4fv
#endif
#if defined(GL_KEPT) && !defined(GL_BARE)      // what only this machine has
#define glEnablei keptEnablei
#define glColorMaski keptColorMaski
#define glGetTexImage keptGetTexImage
#define glGetTexLevelParameteriv keptGetTexLevelParameteriv
#define glGetTexParameteriv keptGetTexParameteriv
#endif
#ifdef GL_KEPT
void keptEnablei(GLenum c, GLuint k); void keptColorMaski(GLuint k, GLboolean r, GLboolean g, GLboolean b, GLboolean a); void keptGetTexImage(GLenum t, GLint l, GLenum f, GLenum y, void* p); void keptGetTexLevelParameteriv(GLenum t, GLint l, GLenum k, GLint* v); void keptGetTexParameteriv(GLenum t, GLenum k, GLint* v);
#endif
extern "C" {
void keptActiveTexture(GLenum u); void keptBindTexture(GLenum t, GLuint id); void keptDeleteTextures(GLsizei n, const GLuint* id); void keptUseProgram(GLuint id); void keptLinkProgram(GLuint id); void keptDeleteProgram(GLuint id); void keptBindVertexArray(GLuint id); void keptDeleteVertexArrays(GLsizei n, const GLuint* id); void keptBindBuffer(GLenum t, GLuint id); void keptDeleteBuffers(GLsizei n, const GLuint* id); void keptBindFramebuffer(GLenum t, GLuint id); void keptDeleteFramebuffers(GLsizei n, const GLuint* id);
void keptEnable(GLenum c); void keptDisable(GLenum c); void keptDepthMask(GLboolean on); void keptDepthFunc(GLenum f); void keptColorMask(GLboolean r, GLboolean g, GLboolean b, GLboolean a); void keptCullFace(GLenum f); void keptBlendFunc(GLenum s, GLenum d); void keptBlendFuncSeparate(GLenum s, GLenum d, GLenum sa, GLenum da); void keptBlendEquation(GLenum e); void keptPolygonOffset(GLfloat f, GLfloat u); void keptViewport(GLint x, GLint y, GLsizei w, GLsizei h); void keptScissor(GLint x, GLint y, GLsizei w, GLsizei h); void keptClearColor(GLfloat r, GLfloat g, GLfloat b, GLfloat a);
void keptTexImage2D(GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLint b, GLenum e, GLenum y, const void* p); void keptTexImage3D(GLenum t, GLint l, GLint f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLenum e, GLenum y, const void* p); void keptTexSubImage2D(GLenum t, GLint l, GLint x, GLint y, GLsizei w, GLsizei h, GLenum e, GLenum k, const void* p); void keptTexSubImage3D(GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum e, GLenum k, const void* p); void keptTexStorage3D(GLenum t, GLsizei n, GLenum f, GLsizei w, GLsizei h, GLsizei d);
void keptCompressedTexImage3D(GLenum t, GLint l, GLenum f, GLsizei w, GLsizei h, GLsizei d, GLint b, GLsizei n, const void* p); void keptCompressedTexSubImage3D(GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum f, GLsizei n, const void* p); void keptTexParameteri(GLenum t, GLenum k, GLint v); void keptTexParameterf(GLenum t, GLenum k, GLfloat v); void keptGenerateMipmap(GLenum t); void keptGetIntegerv(GLenum k, GLint* v);
void keptUniform1i(GLint l, GLint x); void keptUniform1f(GLint l, GLfloat x); void keptUniform2f(GLint l, GLfloat x, GLfloat y); void keptUniform3f(GLint l, GLfloat x, GLfloat y, GLfloat z); void keptUniform4f(GLint l, GLfloat x, GLfloat y, GLfloat z, GLfloat w); void keptUniform4i(GLint l, GLint x, GLint y, GLint z, GLint w); void keptUniform3fv(GLint l, GLsizei n, const GLfloat* v); void keptUniform4fv(GLint l, GLsizei n, const GLfloat* v); void keptUniform4uiv(GLint l, GLsizei n, const GLuint* v); void keptUniformMatrix4fv(GLint l, GLsizei n, GLboolean turn, const GLfloat* v);
}
#endif
#ifndef GL_COMPRESSED_SRGB_S3TC_DXT1_EXT
#define GL_COMPRESSED_SRGB_S3TC_DXT1_EXT 0x8C4C
#endif
#ifndef GL_COMPRESSED_RGBA_S3TC_DXT5_EXT
#define GL_COMPRESSED_RGBA_S3TC_DXT5_EXT 0x83F3
#endif
#ifndef GL_TEXTURE_MAX_ANISOTROPY_EXT
#define GL_TEXTURE_MAX_ANISOTROPY_EXT 0x84FE
#endif
