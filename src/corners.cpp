// Do the programs of a cooked world read its packed corners rightly? Writes, without a window or a graphics card, the programs as a browser gets them and some hundred meshes twice: as they go to the card (slabs.h) and with plain
// corners. tools/check_corners.js lets each program run over both in Chromium and compares what it gives on, number by number. Quick, and it needs less than a gigabyte: a mistake here spoils every picture.
#ifndef __EMSCRIPTEN__
#include "cook.h"
#include "cooked.h"
#include "distant.h"
#include "gl.h"
#include "player.h"
#include "quality.h"
#include "render.h"
#include <cstdlib>
#include <filesystem>
void pieceArk(Ark& a, int shelf, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i); int skyCells(const std::string& file, const std::function<void(bool trees, const std::vector<Slabs::Raw>&)>& f);
struct Corners {
    std::string out; FILE* list = nullptr; int nth = 0; Slabs::Mesh m;
    template <class T> void put(const char* what, const std::vector<T>& v) { FILE* f = fopen((out + "/" + std::to_string(nth) + "." + what).c_str(), "wb"); if (!f) return; fwrite(v.data(), sizeof(T), v.size(), f); fclose(f); }
    void done(const char* kind, int k, int car) { m.table.resize((m.table.size() + 2047) / 2048 * 2048); m.sides.resize((m.sides.size() + 511) / 512 * 512); put("packed", m.v); if (!m.table.empty()) put("table", m.table); if (!m.sides.empty()) put("sides", m.sides); fprintf(list, "%s{\"n\":%d,\"kind\":\"%s\",\"k\":%d,\"nv\":%u,\"o\":[%d,%d,%d],\"s\":%u,\"car\":%d}", nth ? ",\n" : "", nth, kind, k, m.nv, m.seat.o[0], m.seat.o[1], m.seat.o[2], m.seat.s, car); nth++; m = {}; }
    static std::vector<Vtx> plain(const std::vector<Slabs::Raw>& r, float xy, float z, float uv) { std::vector<Vtx> v(r.size()); for (size_t j = 0; j < r.size(); j++) { const auto& q = r[j]; auto& o = v[j]; o.p = {float(q.p[0]) / xy, float(q.p[1]) / xy, float(q.p[2]) / z}; o.n = q.n; o.u = float(q.uv[0]) / uv; o.v = float(q.uv[1]) / uv; memcpy(o.c, q.c, 4); memcpy(o.ex, q.e, 4); } return v; }
    int run(const std::string& dir) {
        std::error_code ec; std::filesystem::create_directories(out, ec); setenv("ES", "1", 1); setenv("DUMPSHADERS", out.c_str(), 1); setenv("MORNINGSIDE_CACHE", out.c_str(), 1);
        static GLuint next = 1; static long (*none)() = [] { return 0L; }; static void (*gen)(GLsizei, GLuint*) = [](GLsizei n, GLuint* p) { while (n-- > 0) *p++ = next++; }; static GLuint (*make)() = [] { return next++; }; static void (*ask)(GLuint, GLenum, GLint*) = [](GLuint, GLenum w, GLint* p) { *p = w == GL_COMPILE_STATUS || w == GL_LINK_STATUS; };
        glLoad([](const char* n) -> void* { const std::string s = n; return s == "glCreateProgram" || s == "glCreateShader" ? (void*)make : s == "glGetShaderiv" || s == "glGetProgramiv" ? (void*)ask : s.compare(0, 5, "glGen") == 0 && s != "glGenerateMipmap" ? (void*)gen : (void*)none; }); gCan.multi = true;
        World& w = *new World; Player& me = *new Player; Renderer& r = *new Renderer; { Ark a; a.out = false; if (!readFile(dir + "/world.blk", a.d)) { fprintf(stderr, "%s/world.blk is missing\n", dir.c_str()); return 1; } Cook c{w, me, r}; c.block(a, 0); if (!a.good) { fprintf(stderr, "%s/world.blk is damaged\n", dir.c_str()); return 1; } quality(r, c.tier); }
        if (!gPacked) { fprintf(stderr, "%s has no packed corners: a tier below 3 has them\n", dir.c_str()); return 1; }
        for (int k = 0, n = r.programs(-1); k < n; k++) r.programs(k); r.stillProg(NCLASS - 1, 0); Distant::programs(r); for (const char* f : {"skyline.frag", "skytree.frag"}) r.build("skyline.vert", f, strcmp(f, "skytree.frag") ? "#define SURFACE\n#define PACKED\n" : "#define SURFACE\n#define PACKED\n#define TREES\n");
        list = fopen((out + "/meshes.json").c_str(), "w"); if (!list) return 1; fprintf(list, "["); auto& N = r.nearby; std::vector<Vtx> v; std::vector<uint64_t> e; std::vector<uint32_t> i; auto cut = [&](size_t n) { if (v.size() > n) v.resize(n); if (e.size() > n) e.resize(n); };
        for (size_t k = 3; k < N.square.size(); k += N.square.size() / 14 + 1) { Ark a; a.out = false; v.clear(); e.clear(); i.clear(); if (!readFile(dir + "/" + Near::name(0, k), a.d)) return 1; pieceArk(a, 0, v, e, i); cut(30000); if (!a.good || v.empty()) continue; Slabs::squares(v.data(), e.empty() ? nullptr : e.data(), v.size(), m); put("plain", v); e.resize(v.size(), 0); put("edges", e); done("square", 0, 0); }
        int many[4] = {}; for (size_t p = 0; p < N.pack.size(); p++) { std::vector<uint8_t> f; for (int t = N.pack[p].first; t < N.pack[p].second; t++) { auto& T = N.thing[size_t(t)]; const int kind = r.kindOf(size_t(T.k)); /* kindP has the sort of a kit part above it: past the end of many */ if (t % (kind == 3 ? 7 : 61) || many[kind] > 40) continue; if (f.empty()) readFile(dir + "/" + Near::name(1, p), f); if (size_t(T.at) + T.size > f.size()) return 1; Ark a; a.out = false; a.d.assign(f.begin() + T.at, f.begin() + T.at + T.size); v.clear(); e.clear(); i.clear(); pieceArk(a, 1, v, e, i); cut(20000); if (!a.good || v.empty()) continue; many[kind]++; Slabs::things(v.data(), v.size(), m); put("plain", v); done("thing", kind, w.protos[size_t(T.k)].vehicle); } }
        Distant::some(dir, 10, [&](const std::vector<Slabs::Raw>& q, const std::vector<uint64_t>& s) { const size_t n = std::min<size_t>(q.size(), 30000); Slabs::squares(q.data(), tierNow() > 0 ? s.data() : nullptr, n, true, m); v = plain(q, 256, 512, 256); e = s; cut(n); if (tierNow() < 1) std::fill(e.begin(), e.end(), 0ull); put("plain", v); put("edges", e); done("far", 0, 0); });
        skyCells(dir + "/horizon.blk", [&](bool trees, const std::vector<Slabs::Raw>& q) { struct City { float p[3]; uint32_t n; uint8_t c[4]; uint16_t uv[2]; uint8_t e[4]; }; std::vector<City> o(q.size()); for (size_t j = 0; j < q.size(); j++) { for (int k = 0; k < 3; k++) o[j].p[k] = float(q[j].p[k]) / 64; o[j].n = q[j].n; memcpy(o[j].c, q[j].c, 4); memcpy(o[j].e, q[j].e, 4); for (int k = 0; k < 2; k++) o[j].uv[k] = uint16_t(q[j].uv[k]); } Slabs::squares(q.data(), nullptr, q.size(), false, m); put("plain", o); done(trees ? "skytree" : "sky", 0, 0); });
        fprintf(list, "]\n"); fclose(list); fprintf(stderr, "%d meshes, and the programs of tier %d, in %s\n", nth, tierNow(), out.c_str()); return 0; }
};
int cornersMake(int argc, char** argv) { if (argc < 4) { fprintf(stderr, "--corners COOKED OUT\n"); return 1; } Corners c; c.out = argv[3]; const int bad = c.run(argv[2]); fflush(stderr); std::_Exit(bad); }
#endif
