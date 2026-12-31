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
extern PFNGLMULTIDRAWELEMENTSINDIRECTPROC glMultiDrawElementsIndirect; extern const char* glManyHead /* what a shader begins with that asks for the number of the draw, as NTHDRAW */; bool glManyAtOnce(bool (*has)(const char*));      // OpenGL 4.3, for headsets (gl.cpp); a Mac has none
bool glLoad(void* (*get)(const char*)); void cardHeld(double& buffers, double& textures); void cardList();      /* CARD=1 (gl.cpp) */
struct DrawOrder { GLuint count, copies, first; GLint corner; GLuint copy; };      // one draw among many, as the card reads it
void stillBuffer(GLenum target, size_t size, const void* data); void stillPart(GLenum target, size_t at, size_t size, const void* data);      // a buffer that is filled once, whole or part by part (gl.cpp)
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
