#define STB_IMAGE_IMPLEMENTATION
#define STB_IMAGE_WRITE_IMPLEMENTATION
#define STB_DXT_IMPLEMENTATION
#include "stb_image.h"
#include "stb_image_write.h"
#include "stb_dxt.h"
#ifdef __EMSCRIPTEN__
// The browser has unpacked most pictures already, beside the page's own thread (web/loader-worker.js): then a "file" is "PXLS", width, height and four bytes a pixel. Linked in place of the real one (--wrap).
#include <cstdlib>
#include <cstring>
extern "C" stbi_uc* __real_stbi_load_from_memory(const stbi_uc* d, int n, int* x, int* y, int* c, int want);
extern "C" stbi_uc* __wrap_stbi_load_from_memory(const stbi_uc* d, int n, int* x, int* y, int* c, int want) {
    if (n < 12 || memcmp(d, "PXLS", 4)) return __real_stbi_load_from_memory(d, n, x, y, c, want); int w, h; memcpy(&w, d + 4, 4); memcpy(&h, d + 8, 4); if (w <= 0 || h <= 0 || size_t(n) < 12 + size_t(w) * size_t(h) * 4) return nullptr;
    const int to = want ? want : 4; *x = w; *y = h; *c = 4; const size_t many = size_t(w) * size_t(h); auto* o = (stbi_uc*)malloc(many * size_t(to)); if (!o) return nullptr; d += 12; if (to == 4) memcpy(o, d, many * 4); else for (size_t k = 0; k < many; k++) for (int j = 0; j < to; j++) o[k * size_t(to) + size_t(j)] = d[k * 4 + size_t(j)]; return o;
}
#endif
