// --keep-check: is a start with the kept world (kept.h) the same as one that builds everything? It does not ask the pieces that are kept, but looks at what comes out at the end. The program runs itself
// four times, in a folder of its own: pictures of tests/keepcheck.txt with a world just built and with the kept one, then a walk that is only heard, again with both. Compared are
//  - all that is handed to the graphics card, step by step of the loading and view by view: buffers, textures, numbers, calls to draw (GLSUMS below). Whatever a new piece forgets to hand over is missing there,
//  - the pictures themselves and the sound, byte for byte,
//  - the sums of every member of the world after loading and after every kept part (KEPTHASH, kept.cpp).
// The first thing that differs is named, and the program ends with 1. If only a list of the world differs, look for bytes between the members of a struct that nobody sets: two builds then differ too. What no view of the list shows and no step of it sounds stays unseen: whoever adds something for a season or an hour of its own adds a line there.
#include "core.h"
#include "gl.h"
#include "load.h"
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <iterator>
#include <map>
#include <mutex>
#include <sstream>
#include <tuple>
std::string cacheDir();      // render.cpp
#ifdef __linux__
#include <dirent.h>
#include <sys/statvfs.h>
#include <sys/wait.h>
#include <unistd.h>
// ---- the side that is watched: every call that carries something goes through here first ----------------------------------------
namespace {
struct Row { uint64_t n = 0, bytes = 0, sum = 0; }; std::map<std::pair<std::string, std::string>, Row> rows; std::multimap<std::tuple<std::string, std::string, uint64_t>, uint64_t> pieces; GLuint unpack = 0 /* textures are filled from this buffer: what stands for their address is then a place in it */; std::string place = "start", file; std::mutex door;
uint64_t mix(uint64_t a, uint64_t b) { const unsigned __int128 m = (unsigned __int128)(a ^ 0x9E3779B97F4A7C15ull) * (b ^ 0xE7037ED1A0B428DBull); return uint64_t(m) ^ uint64_t(m >> 64); }
uint64_t sumOf(const void* p, size_t n, uint64_t h) { auto* c = static_cast<const uint8_t*>(p); uint64_t k = 0; h = mix(h, n); for (; k + 8 <= n; k += 8) { uint64_t v; memcpy(&v, c + k, 8); h = mix(h + k, v); } uint64_t v = 0; if (n > k) memcpy(&v, c + k, n - k); return mix(h, v); }
void note(const char* kind, const void* p, size_t bytes, std::initializer_list<int64_t> more, bool piece = true) {
    if (unpack && !strcmp(kind, "textures")) p = nullptr; uint64_t h = 1; for (int64_t m : more) h = mix(h, uint64_t(m)); h = p ? sumOf(p, bytes, h) : mix(h, 7); std::lock_guard<std::mutex> l(door); const char* w = load::words(); const std::string at = *w ? w : place; Row& r = rows[{at, kind}]; r.n++; r.bytes += p ? bytes : 0; r.sum += h; if (piece && p && (*w || bytes > 4096)) pieces.insert({{at, kind, bytes}, h});
}
size_t texel(GLenum f, GLenum t) {
    size_t c = 4; switch (f) { case GL_RED: case GL_RED_INTEGER: case GL_DEPTH_COMPONENT: c = 1; break; case GL_RG: case GL_RG_INTEGER: c = 2; break; case GL_RGB: case GL_RGB_INTEGER: case GL_BGR: c = 3; break; default: break; }
    switch (t) { case GL_UNSIGNED_BYTE: case GL_BYTE: return c; case GL_UNSIGNED_SHORT: case GL_SHORT: case GL_HALF_FLOAT: return c * 2; case GL_FLOAT: case GL_UNSIGNED_INT: case GL_INT: return c * 4; default: return 4; }      // the rest: packed into four bytes
}
#define WAS(N) decltype(gl##N) was##N = nullptr;
WAS(BindBuffer) WAS(BufferData) WAS(BufferSubData) WAS(TexImage2D) WAS(TexImage3D) WAS(TexSubImage2D) WAS(TexSubImage3D) WAS(CompressedTexImage3D) WAS(CompressedTexSubImage3D) WAS(DrawArrays) WAS(DrawElements) WAS(DrawArraysInstanced) WAS(DrawElementsInstanced) WAS(MultiDrawElements)
WAS(Uniform1i) WAS(Uniform1f) WAS(Uniform2f) WAS(Uniform3f) WAS(Uniform4f) WAS(Uniform4fv) WAS(Uniform3fv) WAS(Uniform4uiv) WAS(UniformMatrix4fv)
#undef WAS
void numbers(const float* v, int n) { note("numbers", v, size_t(n) * 4, {}); }
void watch() {
#define HOOK(N, A, B, ...) was##N = gl##N; gl##N = [] A { __VA_ARGS__; was##N B; };
    HOOK(BindBuffer, (GLenum t, GLuint b), (t, b), if (t == GL_PIXEL_UNPACK_BUFFER) unpack = b)
    HOOK(BufferData, (GLenum t, GLsizeiptr n, const void* p, GLenum u), (t, n, p, u), note("buffers", p, size_t(n), {}))
    HOOK(BufferSubData, (GLenum t, GLintptr o, GLsizeiptr n, const void* p), (t, o, n, p), note("buffers", p, size_t(n), {int64_t(o)}))
    HOOK(TexImage2D, (GLenum t, GLint l, GLint in, GLsizei w, GLsizei h, GLint b, GLenum f, GLenum ty, const void* p), (t, l, in, w, h, b, f, ty, p), note("textures", p, size_t(w) * size_t(h) * texel(f, ty), {l, in, w, h}))
    HOOK(TexImage3D, (GLenum t, GLint l, GLint in, GLsizei w, GLsizei h, GLsizei d, GLint b, GLenum f, GLenum ty, const void* p), (t, l, in, w, h, d, b, f, ty, p), note("textures", p, size_t(w) * size_t(h) * size_t(d) * texel(f, ty), {l, in, w, h, d}))
    HOOK(TexSubImage2D, (GLenum t, GLint l, GLint x, GLint y, GLsizei w, GLsizei h, GLenum f, GLenum ty, const void* p), (t, l, x, y, w, h, f, ty, p), note("textures", p, size_t(w) * size_t(h) * texel(f, ty), {l, x, y, w, h}))
    HOOK(TexSubImage3D, (GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum f, GLenum ty, const void* p), (t, l, x, y, z, w, h, d, f, ty, p), note("textures", p, size_t(w) * size_t(h) * size_t(d) * texel(f, ty), {l, x, y, z, w, h, d}))
    HOOK(CompressedTexImage3D, (GLenum t, GLint l, GLenum in, GLsizei w, GLsizei h, GLsizei d, GLint b, GLsizei n, const void* p), (t, l, in, w, h, d, b, n, p), note("textures", p, size_t(n), {l, in, w, h, d}))
    HOOK(CompressedTexSubImage3D, (GLenum t, GLint l, GLint x, GLint y, GLint z, GLsizei w, GLsizei h, GLsizei d, GLenum f, GLsizei n, const void* p), (t, l, x, y, z, w, h, d, f, n, p), note("textures", p, size_t(n), {l, x, y, z, w, h, d}))
    HOOK(DrawArrays, (GLenum m, GLint a, GLsizei n), (m, a, n), note("draws", nullptr, 0, {m, a, n}))
    HOOK(DrawElements, (GLenum m, GLsizei n, GLenum t, const void* p), (m, n, t, p), note("draws", nullptr, 0, {m, n, int64_t(p)}))
    HOOK(DrawArraysInstanced, (GLenum m, GLint a, GLsizei n, GLsizei k), (m, a, n, k), note("draws", nullptr, 0, {m, a, n, k}))
    HOOK(DrawElementsInstanced, (GLenum m, GLsizei n, GLenum t, const void* p, GLsizei k), (m, n, t, p, k), note("draws", nullptr, 0, {m, n, int64_t(p), k}))
    HOOK(MultiDrawElements, (GLenum m, const GLsizei* n, GLenum t, const void* const* p, GLsizei k), (m, n, t, p, k), note("draws", n, size_t(k) * 4, {m, k}, false); note("draws", p, size_t(k) * 8, {m, k}, false))
    HOOK(Uniform1i, (GLint l, GLint a), (l, a), note("numbers", nullptr, 0, {a})) HOOK(Uniform1f, (GLint l, GLfloat a), (l, a), numbers(&a, 1))
    HOOK(Uniform2f, (GLint l, GLfloat a, GLfloat b), (l, a, b), const float v[] = {a, b}; numbers(v, 2)) HOOK(Uniform3f, (GLint l, GLfloat a, GLfloat b, GLfloat c), (l, a, b, c), const float v[] = {a, b, c}; numbers(v, 3))
    HOOK(Uniform4f, (GLint l, GLfloat a, GLfloat b, GLfloat c, GLfloat d), (l, a, b, c, d), const float v[] = {a, b, c, d}; numbers(v, 4)) HOOK(Uniform4fv, (GLint l, GLsizei n, const GLfloat* v), (l, n, v), numbers(v, n * 4))
    HOOK(Uniform3fv, (GLint l, GLsizei n, const GLfloat* v), (l, n, v), numbers(v, n * 3)) HOOK(Uniform4uiv, (GLint l, GLsizei n, const GLuint* v), (l, n, v), note("numbers", v, size_t(n) * 16, {}))
    HOOK(UniformMatrix4fv, (GLint l, GLsizei n, GLboolean t, const GLfloat* v), (l, n, t, v), numbers(v, n * 16))
#undef HOOK
}
}
void sumsBegin() { if (const char* e = getenv("GLSUMS")) { file = e; watch(); } }
void sumsPlace(const std::string& s) { if (!file.empty()) { std::lock_guard<std::mutex> l(door); place = s; } }
void sumsEnd() {
    if (file.empty()) return; FILE* f = fopen(file.c_str(), "w"); if (!f) return; for (auto& r : rows) fprintf(f, "%s\t%s\t%llu\t%llu\t%016llx\n", r.first.first.c_str(), r.first.second.c_str(), (unsigned long long)r.second.n, (unsigned long long)r.second.bytes, (unsigned long long)r.second.sum);
    for (auto& p : pieces) fprintf(f, "piece\t%s\t%s\t%llu\t%016llx\n", std::get<0>(p.first).c_str(), std::get<1>(p.first).c_str(), (unsigned long long)std::get<2>(p.first), (unsigned long long)p.second); fputs("end\n", f); fclose(f);
}
// ---- the side that compares ----------------------------------------------------------------------------------------------------
static std::string inQuotes(const std::string& s) { std::string o = "'"; for (char c : s) if (c == '\'') o += "'\\''"; else o += c; return o + "'"; }
static std::vector<std::string> linesOf(const std::string& p) { std::vector<std::string> v; std::istringstream in(readText(p)); for (std::string l; std::getline(in, l);) v.push_back(l); return v; }
int keepCheck() {
    char self[4096]; const ssize_t n = readlink("/proc/self/exe", self, sizeof self - 1); if (n <= 0) return 2; self[n] = 0;
    std::string base; for (const std::string& p : {std::string("/dev/shm"), cacheDir()}) { struct statvfs v; if (base.empty() && !p.empty() && !access(p.c_str(), W_OK) && !statvfs(p.c_str(), &v) && double(v.f_bavail) * double(v.f_frsize) > 6e9) base = p; } if (base.empty()) { printf("keep-check: no folder with 6 GB free\n"); return 2; }
    std::string dir = base + "/morningside-check-XXXXXX"; if (!mkdtemp(&dir[0])) { printf("keep-check: no folder of its own in %s\n", base.c_str()); return 2; }
    int bad = 0, broken = 0, wavers = 0; size_t same = 0; auto differs = [&](const std::string& what) { if (!bad++) printf("keep-check: THE FIRST DIFFERENCE: %s\n", what.c_str()); else if (bad <= 12) printf("            also: %s\n", what.c_str()); };
    auto run = [&](const char* name, const std::string& options, bool kept) {
        const std::string log = dir + "/" + name + ".log", c = "KEEPWORLD=1 KEPTHASH=1 LOSSLESS=1 KEPTDIR=" + inQuotes(dir) + " GLSUMS=" + inQuotes(dir + "/" + name + ".sums") + " " + inQuotes(self) + " " + options + " > " + inQuotes(log) + " 2>&1"; const double t = nowSeconds(); const int e = system(c.c_str()); const std::string s = readText(log); bool ok = e == 0;
        const bool read = s.find("kept world: found") != std::string::npos && s.find("made anew") == std::string::npos && s.find("kept world: read") != std::string::npos; if (ok && kept && !read) { printf("keep-check: %s was to use the kept world and did not\n", name); ok = false; } if (ok && !kept && s.find("kept world: read") != std::string::npos) { printf("keep-check: %s was to build and read instead\n", name); ok = false; }
        printf("keep-check: %-14s %s, %.0f s\n", name, ok ? "done" : "FAILED", nowSeconds() - t); fflush(stdout); if (!ok) { broken++; const auto L = linesOf(log); for (size_t k = L.size() > 12 ? L.size() - 12 : 0; k < L.size(); k++) printf("    %s\n", L[k].substr(0, 200).c_str()); } };
    const std::string shots = "--shots " + inQuotes(assetPath("tests/keepcheck.txt")) + " ", size = " --size 640 360 --frames 4", heard = "--listen " + inQuotes(assetPath("tests/keepcheck_heard.txt")) + " ";
    run("built", shots + inQuotes(dir + "/a") + size, false); run("kept", shots + inQuotes(dir + "/b") + size, true); run("built, heard", "--fresh " + heard + inQuotes(dir + "/a.wav"), false); run("kept, heard", heard + inQuotes(dir + "/b.wav"), true);
    if (!broken) {
        // the sums of the world: all that a kept start says of itself must stand in the other's too
        for (auto& q : {std::make_pair("built", "kept"), std::make_pair("built, heard", "kept, heard")}) { std::map<std::string, std::vector<std::string>> A; auto each = [&](const char* k, const std::function<void(const std::string&, const std::string&)>& f) { for (auto& l : linesOf(dir + "/" + k + ".log")) if (l.rfind("hash ", 0) == 0 && l.size() > 35) f(l.substr(35), l.substr(5, 29)); };
            each(q.first, [&](const std::string& w, const std::string& h) { A[w].push_back(h); }); size_t m = 0; each(q.second, [&](const std::string& w, const std::string& h) { m++; auto i = A.find(w); if (i == A.end() || std::find(i->second.begin(), i->second.end(), h) == i->second.end()) differs("the world, list '" + w + "' (" + q.second + ")"); else same++; }); if (m < 20) { printf("keep-check: only %zu sums of the world in '%s'\n", m, q.second); broken++; } }
        // what the graphics card got
        struct Got { std::map<std::string, std::string> row; std::vector<std::string> piece; }; auto got = [&](const char* name) { Got g; const auto L = linesOf(dir + "/" + name + ".sums"); if (L.size() < 40 || L.back() != "end") { printf("keep-check: the list of what went to the graphics card is not whole (%s)\n", name); broken++; }
            for (auto& l : L) { if (l.rfind("piece\t", 0) == 0) { g.piece.push_back(l.substr(6)); continue; } const size_t a = l.find('\t'), b = a == std::string::npos ? a : l.find('\t', a + 1); if (b != std::string::npos) g.row[l.substr(0, a) + ", " + l.substr(a + 1, b - a - 1)] = l.substr(b + 1); } std::sort(g.piece.begin(), g.piece.end()); return g; };
        const Got A = got("built"), B = got("kept"); auto at = [](const Got& g, const std::string& k) { auto i = g.row.find(k); return i == g.row.end() ? std::string() : i->second; }; std::vector<std::string> off; std::map<std::string, int> all; for (auto* g : {&A, &B}) for (auto& q : g->row) all[q.first]++; for (auto& q : all) if (at(A, q.first) == at(B, q.first)) same++; else off.push_back(q.first);
        // A view may waver by itself (a value that nobody sets, a thread that is ready sooner or later). So the same kept start runs again: what then differs from itself says nothing about the kept world, and is set aside by name.
        for (int k = 0; k < 5; k++) { const bool fresh = k == 4 /* and at last a built one against the built one */; bool views = false; for (auto& q : off) views |= q.rfind("view ", 0) == 0; if (!views) break; const std::string name = fresh ? "built again" : "kept again " + std::to_string(k + 1); run(name.c_str(), (fresh ? "--fresh " : "") + shots + inQuotes(dir + "/c") + size, !fresh); if (broken) break; const Got C = got(name.c_str()); std::vector<std::string> left; for (auto& q : off) if (q.rfind("view ", 0) == 0 && at(C, q) != at(fresh ? A : B, q)) { printf("keep-check: '%s' wavers from start to start, %s: set aside\n", q.c_str(), fresh ? "without any kept world" : "with the same kept world too"); wavers++; } else left.push_back(q); off.swap(left); }
        for (auto& q : off) { auto say = [](std::string s) { if (s.empty()) return std::string("nothing"); s = s.substr(0, s.rfind('\t')); const size_t t = s.find('\t'); return s.substr(0, t) + " calls, " + s.substr(t + 1) + " bytes"; }; differs("graphics card, '" + q + "': built " + say(at(A, q)) + "; kept " + say(at(B, q))); }
        if (!off.empty()) for (int k = 0; k < 2; k++) { const auto &P = k ? B.piece : A.piece, &Q = k ? A.piece : B.piece; std::vector<std::string> d; std::set_difference(P.begin(), P.end(), Q.begin(), Q.end(), std::back_inserter(d)); for (size_t j = 0; j < d.size() && j < 6; j++) printf("            only %s: %s\n", k ? "kept" : "built", d[j].c_str()); }
        // pictures and sound
        size_t pics = 0; if (DIR* D = opendir((dir + "/a").c_str())) { while (dirent* e = readdir(D)) { const std::string f = e->d_name; if (f.size() < 5 || f.substr(f.size() - 4) != ".png") continue; std::vector<uint8_t> a, b; pics++; if (!readFile(dir + "/a/" + f, a) || !readFile(dir + "/b/" + f, b) || a != b) differs("picture " + f); else same++; } closedir(D); } if (pics < 5) { printf("keep-check: only %zu pictures\n", pics); broken++; }
        std::vector<uint8_t> a, b; if (!readFile(dir + "/a.wav", a) || a.size() < 100000) { printf("keep-check: no sound\n"); broken++; } else if (!readFile(dir + "/b.wav", b) || a != b) differs("the sound"); else same++;
    }
    if (const char* k = getenv("KEEPLOGS")) { (void)!system(("cp " + inQuotes(dir) + "/*.log " + inQuotes(dir) + "/*.sums " + inQuotes(k) + "/").c_str()); }
    for (const std::string& d : {dir + "/a", dir + "/b", dir + "/c", dir}) { if (DIR* D = opendir(d.c_str())) { std::vector<std::string> v; while (dirent* e = readdir(D)) if (e->d_type != DT_DIR) v.push_back(d + "/" + e->d_name); closedir(D); for (auto& f : v) unlink(f.c_str()); } rmdir(d.c_str()); }
    if (broken) { printf("keep-check FAILED: it could not be compared\n"); return 2; } if (bad) { printf("keep-check FAILED: %d of %zu lists differ between a built and a kept start\n", bad, same + size_t(bad)); return 1; } printf("keep-check passed: %zu lists the same, %d set aside\n", same, wavers); return 0;
}
#else
void sumsBegin() {} void sumsPlace(const std::string&) {} void sumsEnd() {} int keepCheck() { printf("--keep-check runs on Linux only\n"); return 2; }
#endif
