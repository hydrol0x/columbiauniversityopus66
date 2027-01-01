// The finished world as data. The native program builds it once and writes down what is left when all the building is done (--cook DIR TIER); a browser reads that instead of building (cook.cpp, web/loader.js).
// One description serves both ways: every part of the engine that keeps something of the finished world has a function that names it to an Ark, which writes it down or puts it back.
#pragma once
#include "gl.h"
#include "bvh.h"
#include "world.h"
#include <cmath>
#include <cstring>
#include <map>
#include <string>
#include <type_traits>
#include <unordered_map>
#include <vector>
template <class T> inline constexpr bool plainCook = std::is_trivially_copyable_v<T>; template <class A, class B> inline constexpr bool plainCook<std::pair<A, B>> = false;      // libraries disagree on pairs (Emscripten 4 calls them plain, GCC does not), and rows of plain things are packed in another way: both must read what the other wrote
// Between the members of a thing lie bytes that belong to none of them and hold whatever was there before: two cooks of the same world differed in thirteen of them, and everybody fetched the world again
#if defined(__has_builtin) && !defined(__clang__)
#if __has_builtin(__builtin_clear_padding)
#define CLEARS_PADDING
#endif
#endif
template <class T> inline void clean([[maybe_unused]] T& x) {
#ifdef CLEARS_PADDING
    if constexpr (!std::is_arithmetic_v<T> && !std::is_enum_v<T>) __builtin_clear_padding(&x);
#endif
}
struct Ark {
    bool out = true, good = true; int tier = 2; bool rounded8 = false; /* a cook of format 4, whose seeds were rounded to an 8192nd */ std::vector<uint8_t> d; size_t at = 0; bool stretch = false; /* long rows in stretches (row()): the blocks of the world, not the pieces, which keep their names while they stay the same */ bool slices = false, more = false; /* texture() may stop after some milliseconds: then `more` is true, and the same call goes on */ struct { uint32_t id = 0; int32_t h[9] = {}; int l = 0; size_t y = 0; } part; /* where it stopped. Each block has its own: the map of the rain and the ground go in side by side, and with one for all of them each went on in the other's picture */      // out: writes; d: the block that is being written or read
    void raw(void* p, size_t n);                                                   // so many bytes as they are
    void row(void* p, size_t n, size_t size);                                      // n values of `size` bytes in a row, packed (meshoptimizer's codec)
    template <class T> void one(T& x) { if constexpr (std::is_trivially_copyable_v<T>) { if (out) clean(x); raw(&x, sizeof x); } else x.ark(*this); }      // what is no plain value says itself what of it is kept
    void one(std::string& s) { uint32_t n = uint32_t(s.size()); raw(&n, 4); if (!out) s.assign(have(n) ? n : 0, 0); if (!s.empty()) raw(&s[0], s.size()); }
    template <class A, class B> void one(std::pair<A, B>& p) { one(p.first); one(p.second); }
    template <class T> void one(std::vector<T>& v) {
        uint32_t n = uint32_t(v.size()); raw(&n, 4); if constexpr (plainCook<T>) { if (!out && double(n) * sizeof(T) > 2e9) good = false, n = 0; /* no such thing is in any file: it is damaged, or another version's */ if (!out) std::vector<T>(n).swap(v); if (out) for (auto& x : v) clean(x); if (n) row(v.data(), n, sizeof(T)); } else { if (!out) { v.clear(); v.resize(have(n) ? n : 0); } for (auto& x : v) one(x); } }
    template <class K, class V> void one(std::map<K, V>& m) { table(m); } template <class K, class V> void one(std::unordered_map<K, V>& m) { table(m); }
    template <class T, class... R> void operator()(T& a, R&... r) { one(a); (one(r), ...); }
    // the same, but the numbers that start each thing (so many floats of it) only as fine as `steps` to one: what nobody sees need not travel. steps 0: as they are
    template <class T> void rounded(std::vector<T>& v, float steps, size_t floats = sizeof(T) / 4) { std::vector<T> w; if (out && steps > 0) { w = v; for (auto& x : w) for (size_t k = 0; k < floats; k++) { float f; memcpy(&f, (char*)&x + k * 4, 4); f = std::round(f * steps) / steps; memcpy((char*)&x + k * 4, &f, 4); } one(w); } else one(v); }
    void triangles(std::vector<uint32_t>& i);                                      // three numbers of corners for each
    void index(uint32_t* p, size_t n);
    void corners(Vtx* v, size_t n, float steps, float uvSteps, bool fine); void copies(std::vector<Inst>& v);
    void buffer(GLenum target, GLuint& id, size_t size, const void* data = nullptr, size_t many = 0);                           // a buffer that is filled once, of elements of `size` bytes; target: GL_ARRAY_BUFFER or GL_ELEMENT_ARRAY_BUFFER, bound to it afterwards
    void texture(GLenum target, GLuint& id);                                       // a texture that is made once from the world, with all its levels and how it is looked up
    struct Some { size_t from = 0; uint8_t how = 0; float steps = 0, uvSteps = 0; }; void corners(Vtx* v, size_t n, Some& s);      // reading only: the next 16384 of them, until s.from is n
private:
    bool have(size_t n) { if (at + n > d.size()) good = false; return good; }      // at least a byte for each is still to come
    template <class M> void table(M& m) { uint32_t n = uint32_t(m.size()); raw(&n, 4); if (out) for (auto& q : m) { auto k = q.first; one(k); one(q.second); } else { m.clear(); for (uint32_t i = 0; i < n && good; i++) { typename M::key_type k{}; one(k); one(m[k]); } } }
};
// A square of the near world on its way in, bit by bit of a few milliseconds (nearby.cpp); true: there is more of it
struct PieceIn { int step = 0; uint32_t nv = 0, ne = 0; Ark::Some some; }; bool pieceBit(Ark& a, PieceIn& p, std::vector<Vtx>& v, std::vector<uint64_t>& e, std::vector<uint32_t>& i);
bool cameHere(const std::string& file);      // in a browser: it has been brought and can be read; asks for it if it is one of those that come when they are wanted. Else true
size_t bytesOf(GLuint buffer); void bytesFrom(GLuint buffer, void* to, size_t n);      // what lies in a buffer of the card (cook.cpp, native only)
struct Player; struct Renderer;
// what each part keeps
bool birdsBit(Renderer& R); void trafficArk(Ark& a); void soundArk(Ark& a, World& w, const Bvh& walls); void birdsArk(Ark& a, const World& w, const Bvh& col); void aloftArk(Ark& a, const World& w, const Bvh& col); void soarArk(Ark& a, const World& w, const Bvh& col); void squirrelsArk(Ark& a, const World& w, const Bvh& col);
void stringsArk(Ark& a); void fountainsArk(Ark& a); void sprigArk(Ark& a); void roomsArk(Ark& a); void indoorsArk(Ark& a); void skylineArk(Ark& a); void personArk(Ark& a); void walkNear(Bvh& b, vec3 p, float now) /* brings the parts round p, those nearer than `now` at once, of the others one a call, and lets the far ones go */; void walkArk(Ark& a, Bvh& b, float steps);
namespace chapel { void ark(Ark& a); }
