#include "pace.h"
#include "core.h"
#define GL_BARE      // dry() puts others in their place
#include "gl.h"
#include "meter.h"
#include <algorithm>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>
namespace pace {
bool on = false;
struct Part { const char* name; double cpu, wall; };
struct Picture { int section, number; double cpu = 0, wall = 0; std::vector<Part> parts; };
static std::vector<std::string> names; static std::vector<Picture> all; static Picture now; static double c0 = 0, w0 = 0; static int nth = 0;
void section(const char* n) { for (size_t k = 0; k < names.size(); k++) if (names[k] == n) { now.section = int(k); return; } names.push_back(n); now.section = int(names.size()) - 1; }
void begin() { now.parts.clear(); now.cpu = now.wall = 0; now.number = nth++; c0 = cpuSeconds(); w0 = nowSeconds(); }
void mark(const char* n) { const double c = cpuSeconds(), w = nowSeconds(); if (!n) n = "before the picture"; bool had = false; for (auto& p : now.parts) if (!strcmp(p.name, n)) { p.cpu += c - c0; p.wall += w - w0; had = true; } if (!had) now.parts.push_back({n, c - c0, w - w0}); if (strcmp(n, "swap")) now.cpu += c - c0, now.wall += w - w0; c0 = c; w0 = w; }
void end() { mark("swap"); all.push_back(now); }
static const char* ms(double s) { static char b[8][16]; static int k = 0; char* o = b[k++ & 7]; snprintf(o, 16, "%.1f", s * 1000); return o; }
void table() {
    printf("\nwhat this thread worked for a picture, ms (without the exchange of pictures)\n%-22s %6s %6s %6s %6s %6s  %s\n", "", "count", "half", "95%", "99%", "most", "over 8 / 16 / 33");
    for (size_t s = 0; s < names.size(); s++) {
        std::vector<const Picture*> P; for (auto& p : all) if (p.section == int(s)) P.push_back(&p); if (P.empty()) continue; std::sort(P.begin(), P.end(), [](auto* a, auto* b) { return a->cpu < b->cpu; }); const size_t n = P.size(); const auto at = [&](double q) { return ms(P[std::min(n - 1, size_t(double(n) * q))]->cpu); };
        int o[3] = {0, 0, 0}; for (auto* p : P) for (int k = 0; k < 3; k++) o[k] += p->cpu > (k == 0 ? .008 : k == 1 ? .016 : .033); printf("%-22s %6zu %6s %6s %6s %6s  %d / %d / %d\n", names[s].c_str(), n, at(.5), at(.95), at(.99), ms(P.back()->cpu), o[0], o[1], o[2]);
        std::vector<Part> mean; for (auto* p : P) for (auto& q : p->parts) { bool had = false; for (auto& m : mean) if (!strcmp(m.name, q.name)) m.cpu += q.cpu, m.wall = std::max(m.wall, q.cpu), had = true; if (!had) mean.push_back({q.name, q.cpu, q.cpu}); } std::sort(mean.begin(), mean.end(), [](auto& a, auto& b) { return a.cpu > b.cpu; });
        printf("    usually:"); for (size_t k = 0; k < mean.size() && k < 8; k++) printf(" %s %s", mean[k].name, ms(mean[k].cpu / double(n))); printf("\n");
        for (size_t k = 0; k < 4 && k < n; k++) { const Picture& p = *P[n - 1 - k]; auto q = p.parts; std::sort(q.begin(), q.end(), [](auto& a, auto& b) { return a.cpu > b.cpu; }); printf("    no. %d: %s (by the clock %s):", p.number, ms(p.cpu), ms(p.wall)); for (size_t i = 0; i < q.size() && i < 4; i++) printf(" %s %s", q[i].name, ms(q[i].cpu)); printf("\n"); }
    } fflush(stdout);
}
#ifdef __EMSCRIPTEN__
void dry() {}
#else
static void APIENTRY no1(GLenum, GLint, GLsizei) {} static void APIENTRY no2(GLenum, GLsizei, GLenum, const void*) {} static void APIENTRY no3(GLenum, GLint, GLsizei, GLsizei) {} static void APIENTRY no4(GLenum, GLsizei, GLenum, const void*, GLsizei) {} static void APIENTRY no5(GLenum, const GLsizei*, GLenum, const void* const*, GLsizei) {}
static void APIENTRY no6(GLbitfield) {} static void APIENTRY no7(GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLint, GLbitfield, GLenum) {} static void APIENTRY no8(GLenum) {} static void APIENTRY no9(GLenum, GLint, const GLfloat*) {}
void dry() { glDrawArrays = no1; glDrawElements = no2; glDrawArraysInstanced = no3; glDrawElementsInstanced = no4; glMultiDrawElements = no5; glClear = no6; glBlitFramebuffer = no7; glGenerateMipmap = no8; glClearBufferfv = no9; }
#endif
}
