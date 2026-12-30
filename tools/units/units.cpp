// Which kind of texture each sampler of a program finds on its unit, at every draw: a library that is loaded before the program (LD_PRELOAD) and stands between it and the driver.
//   g++ -O2 -shared -fPIC -Isrc units.cpp -o units.so -ldl;  UNITS=dir LD_PRELOAD=units.so build/morningside ...   then read_units.py dir
// UNITSPLAIN=1: without the next line's help, for what is really bound: the program asks here and there whether it has a sampler, and binds more when it hears yes.
// Samplers that this driver's compiler has dropped get a made-up place, so that what the program wants to set there is written down too: another driver may count them.
#include "GL/glcorearb.h"
#include <dlfcn.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <regex>
#include <set>
#include <string>
#include <vector>
typedef void (*Fn)(); static Fn (*real)(const char*);
#define R(T, N) static T r##N() { static T f = (T)real("gl" #N); return f; }
R(PFNGLSHADERSOURCEPROC, ShaderSource) R(PFNGLATTACHSHADERPROC, AttachShader) R(PFNGLLINKPROGRAMPROC, LinkProgram) R(PFNGLGETUNIFORMLOCATIONPROC, GetUniformLocation) R(PFNGLUNIFORM1IPROC, Uniform1i) R(PFNGLUSEPROGRAMPROC, UseProgram) R(PFNGLACTIVETEXTUREPROC, ActiveTexture) R(PFNGLBINDTEXTUREPROC, BindTexture) R(PFNGLDELETETEXTURESPROC, DeleteTextures) R(PFNGLDELETEPROGRAMPROC, DeleteProgram)
R(PFNGLDRAWARRAYSPROC, DrawArrays) R(PFNGLDRAWELEMENTSPROC, DrawElements) R(PFNGLDRAWARRAYSINSTANCEDPROC, DrawArraysInstanced) R(PFNGLDRAWELEMENTSINSTANCEDPROC, DrawElementsInstanced) R(PFNGLMULTIDRAWELEMENTSPROC, MultiDrawElements) R(PFNGLTEXIMAGE2DPROC, TexImage2D) R(PFNGLTEXIMAGE3DPROC, TexImage3D) R(PFNGLCOMPRESSEDTEXIMAGE3DPROC, CompressedTexImage3D) R(PFNGLTEXPARAMETERIPROC, TexParameteri) R(PFNGLGETUNIFORMIVPROC, GetUniformiv) R(PFNGLGETERRORPROC, GetError) R(PFNGLPROGRAMBINARYPROC, ProgramBinary)
struct Sam { std::string kind, name; int loc = -1, unit = 0; bool set = false, live = false; };
struct Prog { std::vector<GLuint> sh; std::vector<Sam> s; bool known = false; int id = 0; std::set<std::string> seen; };
static std::map<GLuint, std::string> src; static std::map<GLuint, Prog> P; static GLuint cur = 0; static int unitNow = 0, ids = 0; static std::map<GLenum, GLuint> on[96]; struct Tex { bool whole = false, deep = false, cmp = false; }; static std::map<GLuint, Tex> T; static FILE* out = nullptr; static std::string dir; static bool dirty = true;
static const int FAKE = 1 << 20;
static void open() { if (!out) { dir = getenv("UNITS") ? getenv("UNITS") : "."; out = fopen((dir + "/draws.txt").c_str(), "w"); } }
static void APIENTRY hShaderSource(GLuint s, GLsizei n, const GLchar* const* t, const GLint* l) { std::string a; for (int k = 0; k < n; k++) a += l && l[k] >= 0 ? std::string(t[k], size_t(l[k])) : std::string(t[k]); src[s] = a; rShaderSource()(s, n, t, l); }
static void APIENTRY hAttachShader(GLuint p, GLuint s) { P[p].sh.push_back(s); rAttachShader()(p, s); }
static void know(GLuint p) { auto& q = P[p]; if (q.known) return; q.known = true; q.id = ++ids; open(); std::set<std::string> have; static const std::regex re("uniform\\s+(?:(?:highp|mediump|lowp)\\s+)?([ui]?sampler\\w+)\\s+([^;]+);");
    FILE* f = fopen((dir + "/" + std::to_string(q.id) + ".glsl").c_str(), "w"); for (GLuint s : q.sh) { const std::string& t = src[s]; if (f) fprintf(f, "%s\n//==== next stage\n", t.c_str()); for (std::sregex_iterator i(t.begin(), t.end(), re), e; i != e; ++i) { std::string names = (*i)[2]; names = std::regex_replace(names, std::regex("/\\*.*?\\*/"), ""); static const std::regex nm("\\w+(\\[\\w+\\])?"); for (std::sregex_iterator j(names.begin(), names.end(), nm); j != e; ++j) { std::string n = (*j)[0]; if (size_t b = n.find('['); b != std::string::npos) n.resize(b); if (!have.insert(n).second) continue; Sam a; a.kind = (*i)[1]; a.name = n; q.s.push_back(a); } } } if (f) fclose(f); }
static void APIENTRY hLinkProgram(GLuint p) { P[p].known = false; P[p].s.clear(); P[p].seen.clear(); rLinkProgram()(p); }
static void APIENTRY hProgramBinary(GLuint p, GLenum, const void* d, GLsizei) { rProgramBinary()(p, 0, d, 0); while (rGetError()()) {} }      // nothing out of the cache of programs: their text would not be seen
static void APIENTRY hDeleteProgram(GLuint p) { P.erase(p); rDeleteProgram()(p); }
static GLint APIENTRY hGetUniformLocation(GLuint p, const GLchar* n) { const GLint l = rGetUniformLocation()(p, n); know(p); auto& q = P[p]; for (size_t k = 0; k < q.s.size(); k++) if (q.s[k].name == n) { q.s[k].loc = l; q.s[k].live = l >= 0; static const bool plain = getenv("UNITSPLAIN"); return l >= 0 || plain ? l : GLint(FAKE + k); } return l; }
static void APIENTRY hUniform1i(GLint l, GLint v) { auto i = P.find(cur); if (i != P.end()) { if (l >= FAKE) { auto& a = i->second.s[size_t(l - FAKE)]; a.unit = v; a.set = true; dirty = true; return; } if (l >= 0) for (auto& a : i->second.s) if (a.loc == l) a.unit = v, a.set = true, dirty = true; } if (l >= FAKE) return; rUniform1i()(l, v); }
static void APIENTRY hUseProgram(GLuint p) { cur = p; dirty = true; rUseProgram()(p); }
static void APIENTRY hActiveTexture(GLenum u) { unitNow = int(u - GL_TEXTURE0); rActiveTexture()(u); }
static void APIENTRY hBindTexture(GLenum t, GLuint x) { if (unitNow < 96) { if (x) on[unitNow][t] = x; else on[unitNow].erase(t); } dirty = true; rBindTexture()(t, x); }
static void APIENTRY hDeleteTextures(GLsizei n, const GLuint* x) { for (int u = 0; u < 96; u++) for (auto i = on[u].begin(); i != on[u].end();) { bool gone = false; for (int k = 0; k < n; k++) gone |= x[k] == i->second; if (gone) i = on[u].erase(i); else ++i; } for (int k = 0; k < n; k++) T.erase(x[k]); dirty = true; rDeleteTextures()(n, x); }
static void made(GLenum t, GLenum f) { if (unitNow < 96) if (auto i = on[unitNow].find(t); i != on[unitNow].end()) { auto& x = T[i->second]; x.whole = f == GL_RED_INTEGER || f == GL_RG_INTEGER || f == GL_RGB_INTEGER || f == GL_RGBA_INTEGER; x.deep = f == GL_DEPTH_COMPONENT || f == GL_DEPTH_STENCIL; } }
static void APIENTRY hTexImage2D(GLenum t, GLint l, GLint i, GLsizei w, GLsizei h, GLint b, GLenum f, GLenum y, const void* d) { made(t, f); rTexImage2D()(t, l, i, w, h, b, f, y, d); }
static void APIENTRY hTexImage3D(GLenum t, GLint l, GLint i, GLsizei w, GLsizei h, GLsizei e, GLint b, GLenum f, GLenum y, const void* d) { made(t, f); rTexImage3D()(t, l, i, w, h, e, b, f, y, d); }
static void APIENTRY hCompressedTexImage3D(GLenum t, GLint l, GLenum i, GLsizei w, GLsizei h, GLsizei e, GLint b, GLsizei n, const void* d) { made(t, GL_RGBA); rCompressedTexImage3D()(t, l, i, w, h, e, b, n, d); }
static void APIENTRY hTexParameteri(GLenum t, GLenum n, GLint v) { if (n == GL_TEXTURE_COMPARE_MODE && unitNow < 96) if (auto i = on[unitNow].find(t); i != on[unitNow].end()) T[i->second].cmp = v != GL_NONE; rTexParameteri()(t, n, v); }
static std::string odd(const Sam& a) { const std::string& k = a.kind; if (a.unit > 95) return ""; const auto& u = on[a.unit]; const auto i = u.find(k.find("2DArray") != std::string::npos ? GL_TEXTURE_2D_ARRAY : k.find("3D") != std::string::npos ? GL_TEXTURE_3D : k.find("Cube") != std::string::npos ? GL_TEXTURE_CUBE_MAP : GL_TEXTURE_2D); if (i == u.end()) return ""; const Tex& x = T[i->second]; std::string s; if (x.whole != (k[0] == 'u' || k[0] == 'i')) s += "I"; if ((k.find("Shadow") != std::string::npos) != x.cmp && x.deep) s += "S"; return s; }
static void look() { if (!dirty || !cur) return; dirty = false; auto& q = P[cur]; know(cur); std::string s; bool asked = true; for (auto& a : q.s) { if (a.loc < 0 && !a.live) { a.loc = rGetUniformLocation()(cur, a.name.c_str()); if (a.loc >= 0) a.live = true; else a.loc = -2; } (void)asked;
        const auto& u = on[a.unit < 96 ? a.unit : 95]; s += ' ' + a.name + ':' + a.kind + ':' + std::to_string(a.unit) + ':' + (a.live ? "L" : "d") + (a.set ? "s" : "-") + (u.count(GL_TEXTURE_2D) ? "2" : "") + (u.count(GL_TEXTURE_2D_ARRAY) ? "A" : "") + (u.count(GL_TEXTURE_3D) ? "3" : "") + (u.count(GL_TEXTURE_CUBE_MAP) ? "C" : "") + (a.live ? odd(a) : ""); }
    if (q.seen.insert(s).second) fprintf(out, "%d%s\n", q.id, s.c_str()), fflush(out); }
static void err(const char* w) { static int n = 0; if (const GLenum e = rGetError()()) { open(); if (n++ < 200) fprintf(out, "ERROR %d %s %x\n", P[cur].id, w, e), fflush(out); } }
static const bool ask = getenv("UNITSERR");
#define D(N, A, B) static void APIENTRY h##N A { look(); if (ask) err("before"); r##N() B; if (ask) err(#N); }
D(DrawArrays, (GLenum m, GLint a, GLsizei n), (m, a, n)) D(DrawElements, (GLenum m, GLsizei n, GLenum t, const void* i), (m, n, t, i)) D(DrawArraysInstanced, (GLenum m, GLint a, GLsizei n, GLsizei k), (m, a, n, k)) D(DrawElementsInstanced, (GLenum m, GLsizei n, GLenum t, const void* i, GLsizei k), (m, n, t, i, k)) D(MultiDrawElements, (GLenum m, const GLsizei* n, GLenum t, const void* const* i, GLsizei k), (m, n, t, i, k))
extern "C" Fn glfwGetProcAddress(const char* n) { if (!real) real = (Fn(*)(const char*))dlsym(RTLD_NEXT, "glfwGetProcAddress"); Fn f = real(n);
#define H(N) if (f && !strcmp(n, "gl" #N)) return (Fn)h##N;
    H(ShaderSource) H(AttachShader) H(LinkProgram) H(ProgramBinary) H(DeleteProgram) H(GetUniformLocation) H(Uniform1i) H(UseProgram) H(ActiveTexture) H(BindTexture) H(DeleteTextures) H(TexImage2D) H(TexImage3D) H(CompressedTexImage3D) H(TexParameteri) H(DrawArrays) H(DrawElements) H(DrawArraysInstanced) H(DrawElementsInstanced) H(MultiDrawElements) return f; }
