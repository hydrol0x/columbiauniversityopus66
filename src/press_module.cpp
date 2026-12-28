// What the page's helpers do for the engine (web/loader-worker.js): layers of pictures (press.h) and the sheets of fine grain (detail.h), as a module of its own of some thirty kilobytes, the same for computers (DXT) and telephones (ETC2). tools/web_build.sh links it with
// press.cpp, blocks4.cpp and detail.cpp as they are, compiled as for the engine. Every other program finds nothing in this file.
#ifdef PRESS_MODULE
#define STB_DXT_IMPLEMENTATION
#include "stb_dxt.h"
#include <cstring>
#include <emscripten.h>
#include "blocks4.h"
#include "detail.h"
#include "press.h"
void parallelFor(int n, const std::function<void(int)>& f, int) { for (int k = 0; k < n; k++) f(k); }
static std::vector<uint8_t> gIn[2], gOut[2];      // pixels, heights; one layer, or the two of a sheet
static void finish(std::vector<uint8_t>& im, int w, const Press& p, std::vector<uint8_t>& o) { std::vector<uint8_t> l; pressLayer(im, w, p, l); std::vector<uint8_t>().swap(im); PressHead h; h.size = uint16_t(p.size); h.bc = p.bc; h.etc = p.bc && gEtc; h.kind = uint8_t(p.kind); h.gloss = p.gloss; o.resize(sizeof h + l.size()); memcpy(o.data(), &h, sizeof h); memcpy(o.data() + sizeof h, l.data(), l.size()); }
extern "C" {
EMSCRIPTEN_KEEPALIVE uint8_t* press_room(int k, int bytes) { gIn[k].resize(size_t(bytes)); return gIn[k].data(); }      // where the page puts pixels (0) and the picture of heights (1), four bytes each
EMSCRIPTEN_KEEPALIVE void press_layer(int w, int high, int size, int bc, int etc, int kind, int gloss) { gEtc = etc; if (!kind) pressHeight(gIn[0], high ? gIn[1].data() : nullptr, 4); std::vector<uint8_t>().swap(gIn[1]); finish(gIn[0], w, {size, bc != 0, kind, gloss != 0}, gOut[0]); }
EMSCRIPTEN_KEEPALIVE void press_grain(int which, int size, int bc, int etc) { gEtc = etc; std::vector<uint8_t> c, n; detailSheet(which, size, c, n); finish(c, size, {size, bc != 0, 0, false}, gOut[0]); finish(n, size, {size, bc != 0, 1, false}, gOut[1]); }
EMSCRIPTEN_KEEPALIVE uint8_t* press_out(int k) { return gOut[k].data(); }
EMSCRIPTEN_KEEPALIVE int press_bytes(int k) { return int(gOut[k].size()); }
EMSCRIPTEN_KEEPALIVE void press_done() { for (auto* v : {&gIn[0], &gIn[1], &gOut[0], &gOut[1]}) std::vector<uint8_t>().swap(*v); }
}
#endif
