// What the start works out is kept on disk: the finished world, its collision and what the renderer makes of it, in files that the next start reads instead (kept.cpp).
// The files go by a name made from the program itself and everything it reads, so that a changed program or a changed asset never meets an old world. Whatever is damaged is made anew.
// A new member of World or Proto must be added in kept.cpp (it will not build before that); a variable outside of World that the building sets and the walk reads is handed over by a function
// like keepsTraffic. `python3 tools/check_kept.py` finds the ones that were forgotten. A step of Renderer::init that takes long is wrapped in kept::part; what is not wrapped is simply worked out at every start.
#pragma once
#include <cstdint>
#include <cstring>
#include <functional>
#include <map>
#include <string>
#include <type_traits>
#include <unordered_map>
#include <utility>
#include <vector>
struct World;
namespace kept {
// Bytes between the members that belong to none are set to nought before anything is written or added up: they hold whatever stood there, and two equal worlds would look different (compilers without this leave them as they are, which does no harm).
template <class T> void tidyGaps(T* p, size_t n) {
#ifdef __has_builtin
#if __has_builtin(__builtin_clear_padding)
    T t; std::memset(static_cast<void*>(&t), 255, sizeof t); __builtin_clear_padding(&t); const auto* q = reinterpret_cast<const unsigned char*>(&t); bool gaps = false; for (size_t k = 0; k < sizeof t; k++) gaps |= q[k] != 255;
    if (gaps) for (size_t k = 0; k < n; k++) __builtin_clear_padding(p + k);
#endif
#endif
    (void)p; (void)n;
}
struct File {      // reads or writes, by the same calls in the same order
    bool writing = false, bad = false; std::vector<uint8_t> small; size_t at = 0;      // what is small stands in one row; bad: everything read comes out empty
    struct Job { void* data; size_t bytes, stride; void* (*size)(void*, size_t); size_t n, block; }; std::vector<Job> jobs; size_t waiting = 0, block = 0; struct Section* sec = nullptr; uint64_t* sum = nullptr /* only add up */;
    void raw(void* p, size_t n);
    void big(void* data, size_t bytes, size_t stride);                              // writing: put on the list that finish() works off, the data has to stay as it is until then
    void big(void* vec, void* (*size)(void* vec, size_t n), size_t n, size_t one);   // reading: likewise
    template <class T> void operator()(T& x) {
        static_assert(!std::is_pointer<T>::value, "a pointer means nothing in the next start");
        if constexpr (std::is_trivially_copyable<T>::value) { if constexpr (std::is_class<T>::value) if (writing) tidyGaps(&x, 1); raw(&x, sizeof x); } else fields(*this, x);
    }
    template <class A, class B, class... R> void operator()(A& a, B& b, R&... r) { (*this)(a); (*this)(b, r...); }
    size_t count(size_t n) { uint64_t c = n; raw(&c, 8); if (!writing && c > (uint64_t(1) << 33)) { bad = true; c = 0; } return size_t(c); }
};
template <class A, class B> void fields(File& f, std::pair<A, B>& p) { f(p.first); f(p.second); }
inline void fields(File& f, std::string& s) { const size_t n = f.count(s.size()); if (!f.writing) s.resize(n); if (n) f.raw(&s[0], n); }
template <class T> void fields(File& f, std::vector<T>& v) {
    const size_t n = f.count(v.size());
    if constexpr (std::is_trivially_copyable<T>::value) {
        if constexpr (std::is_class<T>::value) if (f.writing && n) tidyGaps(v.data(), n);
        if (n * sizeof(T) >= 4096) { if (f.writing) f.big(v.data(), n * sizeof(T), sizeof(T)); else f.big(&v, [](void* q, size_t k) -> void* { auto& u = *static_cast<std::vector<T>*>(q); u.clear(); u.shrink_to_fit(); u.resize(k); return u.data(); }, n, sizeof(T)); return; }
        if (!f.writing) { v.clear(); v.resize(n); } if (n) f.raw(v.data(), n * sizeof(T));
    } else { if (!f.writing) { v.clear(); v.resize(n); } for (auto& x : v) f(x); }
}
template <class K, class V> void fields(File& f, std::map<K, V>& m) { size_t n = f.count(m.size()); if (f.writing) { for (auto& q : m) { K k = q.first; f(k); f(q.second); } return; } m.clear(); while (n-- && !f.bad) { K k{}; f(k); f(m[k]); } }

bool begin(const std::string& options, bool wanted);      // options: what the world depends on beside program, assets and environment. True: there is a kept one. From here to end() it is read, and what is missing is written
bool early();                                             // hands over what is wanted before the world stands (Renderer::stuffs)
bool world(World& w);                                     // true: the world stands as it stood when it was built, and nothing need be built
void keepWorld(World& w);                                 // after it was built
bool read(const char* name, const std::function<void(File&)>& f); void write(const char* name, const std::function<void(File&)>& f);
void away(const std::function<void()>& f);      // load::away
template <class T> void clear(T& x) { if constexpr (std::is_array<T>::value) { for (auto& e : x) clear(e); } else x = T{}; }
// kept::part("paving", [&] { work }, a, b, c): a, b and c as the work leaves them, from their file if there is one. The work must set nothing else, and what it depends on beside the world (the size of the textures, say) belongs into the name.
void after(const char* name);      // with KEPTHASH=1: the sum of the whole world after this part. A start that read the part must show the same one as a start that made it, or the work set something in the world that is not handed over
template <class W, class... T> void part(const char* name, W&& work, T&... x) { if (!read(name, [&](File& f) { (f(x), ...); })) { (clear(x), ...); away(work); write(name, [&](File& f) { (f(x), ...); }); } after(name); }
void end();                                               // says what was read and written
void hash(const char* what, const void* p, size_t n);     // KEPTHASH=1: prints a number for everything that goes to the card, to compare two starts
}
struct Changed { std::string name, file; const uint8_t* at; size_t size; uint64_t place /* in the program file */; }; void staticsBefore(); std::vector<Changed> staticsAfter();      // statics.cpp, for tools/check_kept.py: the variables that changed in between
