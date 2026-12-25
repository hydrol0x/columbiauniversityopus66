#include "quality.h"
#include "aloft.h"
#include "birds.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
//                      name        scale least  drawn shown ratio  shadow  near tile  ao    ssr    pics   split  early bloom detail lines grass cover sprigs people animals aniso sky
static const Quality T[3] = {
    {"telephone",       .62f, .42f, .52f, 1.25f, 1.75f, 1024, 2, 2, true, false, false, false, 0, 4, .75f, .72f, 3.f,  2.6f, false, 1.6f, 1, 2, 2048},
    {"standard",        .70f, .45f, 1.15f, 2.4f, 2.f,   1536, 1, 1, true, true,  false, false, 0, 5, .9f,  .85f, 1.6f, 1.5f, true,  1.2f, 2, 4, 2048},
    {"high",            1.f,  .5f,  2.72f, 8.3f, 2.f,   2048, 1, 1, true, true,  true,  true,  1, 6, 1.f,  1.f,  1.f,  1.f,  true,  1.f,  2, 8, 4096}};
Quality gQ = T[2]; GlCan gCan; static int tier = 2, eased = 0;
int tierNow() { return tier; } const Quality& tierOf(int k) { return T[std::clamp(k, 0, 2)]; }
static void things(Renderer& r) {      // what may change from one frame to the next
    static const float D[4] = {1, 1, .8f, .62f}, G[4] = {1, 1.25f, 1.7f, 2.4f}; const Quality& q = T[tier]; gQ = q; gQ.nearEvery = std::min(3, q.nearEvery + (eased > 0)); gQ.tileEvery = q.tileEvery << std::min(eased, 2); gQ.detail = q.detail * D[eased]; gQ.grass = q.grass * G[eased]; gQ.cover = q.cover * G[eased]; gQ.ssr = q.ssr && eased < 2; gQ.sprigs = q.sprigs && eased < 3; gQ.people = q.people * (eased > 1 ? 1.4f : 1.f); gQ.animals = eased > 2 ? 0 : q.animals;
    if (const char* e = getenv("QTRY"); e && tier < 2) sscanf(e, "%f,%f", &gQ.detail, &gQ.lines); /*TRY*/
    r.early = q.early; aloftShow(gQ.animals > 1);
}
void quality(Renderer& r, int k) {
    k = std::clamp(k, 0, 2); const bool other = k != tier; tier = k; eased = 0; things(r); r.shadowSize = gQ.shadow; r.split = gQ.split && r.canSplit(); if (other) r.remake();
}
void ease(Renderer& r, int step) { step = std::clamp(step, 0, 3); if (step != eased) { eased = step; things(r); } }
float shownScale(int w, int h, float ratio) { return std::clamp(std::sqrt(gQ.shown * 1e6f / std::max(1.f, float(w) * float(h))), .5f, std::max(.5f, std::min(ratio, gQ.ratio))); }
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/html5.h>
#include <GLES2/gl2ext.h>
#include "sound.h"
static bool gone = false;
static EM_BOOL onLost(int, const void*, void*) { gone = true; soundHush(0); EM_ASM({ if (Module.lost) Module.lost(); }); return EM_TRUE; }      // all that the card held is gone, and the engine has kept no copy: the page has to load again
static EM_BOOL onHidden(int, const EmscriptenVisibilityChangeEvent* e, void*) { if (e->hidden) soundHush(0); return EM_FALSE; }      // a hidden page gets no turns to draw by itself; only the sound would go on
bool webCan() {
    const auto c = emscripten_webgl_get_current_context(); auto on = [&](const char* e) { return !EM_ASM_INT({ return Module.without && Module.without.includes(UTF8ToString($0)) ? 1 : 0; }, e) && emscripten_webgl_enable_extension(c, e); };      // Module.without: names left out, to try what a lesser device would do
    const bool half = on("EXT_color_buffer_half_float"); gCan.float32 = on("EXT_color_buffer_float"); gCan.parallel = on("KHR_parallel_shader_compile"); gCan.multi = emscripten_webgl_enable_WEBGL_multi_draw(c) && on("WEBGL_multi_draw"); gCan.timer = on("EXT_disjoint_timer_query_webgl2"); gCan.aniso = 0; if (on("EXT_texture_filter_anisotropic")) glGetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT, &gCan.aniso);
    emscripten_set_webglcontextlost_callback("#canvas", nullptr, EM_TRUE, onLost); emscripten_set_visibilitychange_callback(nullptr, EM_TRUE, onHidden); return gCan.float32 || half;
}
bool webReady(Renderer& r) {
    if (gone) return false; static bool all = false; if (all) return true; const float k = r.compiled(); EM_ASM({ if (Module.shaders) Module.shaders($0); }, k); return all = k >= 1;
}
bool webSize(double now, int& w, int& h) {
    double cw = 0, ch = 0; emscripten_get_element_css_size("#canvas", &cw, &ch); if (cw < 16 || ch < 16) return false; const float k = shownScale(int(cw), int(ch), float(emscripten_get_device_pixel_ratio())); w = int(cw * k + .5); h = int(ch * k + .5);
    static int lw = 0, lh = 0; static double at = -1; if (w != lw || h != lh) { at = lw ? now : -1; lw = w; lh = h; } return at < 0 || now - at > .25;      // while a window is pulled larger, or a telephone turns, every step would make all targets anew
}
#endif
