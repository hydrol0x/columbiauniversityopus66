// For measuring only, never part of the game: tells a test page of every large piece of the engine's memory, who asked for it and when it was given back (web/test/phone.mjs --heap).
//   em++ -O3 -c web/test/heaptell.cpp -o build-web/heaptell.o
//   LINK="--profiling-funcs build-web/heaptell.o -Wl,--wrap=malloc -Wl,--wrap=calloc -Wl,--wrap=realloc -Wl,--wrap=free -Wl,--wrap=memalign -Wl,--wrap=aligned_alloc -Wl,--wrap=posix_memalign" sh tools/web_build.sh
#include <emscripten.h>
#include <malloc.h>
#include <stdlib.h>
EM_JS(void, bigTaken, (void* p, size_t n), { const b = window.bigs; if (!b) return; const s = new Error().stack; b.set(p, [n, s]); if (window.heapWas !== HEAPU8.length) { window.heapWas = HEAPU8.length; window.heapGrew.push([HEAPU8.length, n, window.round?.at, s]); } });
EM_JS(void, bigGiven, (void* p), { const b = window.bigs; if (b) b.delete(p); });
extern "C" {
void* __real_malloc(size_t); void* __real_calloc(size_t, size_t); void* __real_realloc(void*, size_t); void __real_free(void*); void* __real_memalign(size_t, size_t); void* __real_aligned_alloc(size_t, size_t); int __real_posix_memalign(void**, size_t, size_t);
static const size_t BIG = 16384;
static void* took(void* p) { if (p && malloc_usable_size(p) >= BIG) bigTaken(p, malloc_usable_size(p)); return p; }
static void gives(void* p) { if (p && malloc_usable_size(p) >= BIG) bigGiven(p); }
void* __wrap_malloc(size_t n) { return took(__real_malloc(n)); }
void* __wrap_calloc(size_t a, size_t b) { return took(__real_calloc(a, b)); }
void* __wrap_realloc(void* p, size_t n) { gives(p); void* q = __real_realloc(p, n); return took(q ? q : n ? p : q); }
void __wrap_free(void* p) { gives(p); __real_free(p); }
void* __wrap_memalign(size_t a, size_t n) { return took(__real_memalign(a, n)); }
void* __wrap_aligned_alloc(size_t a, size_t n) { return took(__real_aligned_alloc(a, n)); }
int __wrap_posix_memalign(void** p, size_t a, size_t n) { const int e = __real_posix_memalign(p, a, n); if (!e) took(*p); return e; }
}
