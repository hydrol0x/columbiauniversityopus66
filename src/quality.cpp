#include "quality.h"
#include "aloft.h"
#include "birds.h"
#include "render.h"
#include "switches.h"
#include <algorithm>
#include <cmath>
//                      name        scale least  drawn shown ratio  shadow  near tile  ao    ssr    pics   split  early bloom detail lines grass cover blades sprigs people animals aniso sky
// detail and lines: finer versions of things reach as far on every tier as they were made for in the picture that is drawn. A laptop had .9 and .85: fallen leaves were hexagons before the feet, boards lost their struts, planters their flowers. A telephone had .62 for both and gave them up at a third of that: urns lost their fluting, gates their scrolls, windows their bars, fallen leaves their shape; what a device cannot hold hold.cpp takes back
// The owner on 1 January 2027: on so small a screen that much detail is not needed. So a telephone takes coarser versions sooner, fewer pixels, people and blades and a smaller sky, for memory first
static Quality T[3] = {
    {"telephone",       .62f, .44f, .40f, 1.f,   1.5f,  1024, 2, 2, true, false, false, true,  0, 4, .75f, .65f, 1.8f, 4.f,  .25f, false, 2.2f, 1, 2, 1024, .22f, 60, 6},
    {"standard",        .70f, .45f, 1.15f, 2.4f, 2.f,   1536, 1, 1, true, true,  false, true,  0, 5, 1.f,  1.f , 1.1f, 1.5f, .35f, true,  1.2f, 2, 4, 2048, 1.f, 160, 64},
    {"high",            1.f,  .5f,  2.72f, 8.3f, 2.f,   2048, 1, 1, true, true,  true,  true,  1, 6, 1.f,  1.f,  1.f,  1.f,  1.f, true,  1.f,  2, 8, 4096, 1.f, 220, 80}};
int gHand = 0; bool gStrong = false; float gFolkMore = 0; Quality gQ = T[2]; GlCan gCan; static int tier = 2, eased = 0;
int tierNow() { return tier; } const Quality& tierOf(int k) { return T[std::clamp(k, 0, 2)]; }
static bool metal = false;      // a browser draws through Metal, and it is no telephone (webCan): all depth of the still world is laid down first (Renderer::early), for there the card does not see by itself what is hidden
static bool wide = false;      // a strong computer that has come to show Standard's world at its full size (hold.cpp)
static int chosen = 0, mapsAt = 0; static float drawnAt = 0; float gFloor = .7f;      // what the player has chosen in the menu (grade.cpp): work left out for good, the shadow maps of this start, pixels; and the least share of the lines on a large screen, for resize()
constexpr float FULL = 5;      // million pixels
static void things(Renderer& r) {      // what may change from one frame to the next
    static const float D[4] = {1, 1, .8f, .62f}, G[4] = {1, 1.25f, 1.7f, 2.4f}; const int e = std::max(chosen, eased); const Quality &q = T[tier], &up = T[std::min(tier + 1, 2)]; const float k = float(std::max(0, -eased)) / 3; auto to = [&](float a, float b) { return a + (b - a) * k; }; gQ = q;
    gQ.nearEvery = std::min(3, (k > 0 ? up : q).nearEvery + (e > 0)); gQ.tileEvery = (k > 0 ? up : q).tileEvery << std::min(e, 2); gQ.detail = to(q.detail, std::max(q.detail, up.detail)) * D[e]; gQ.lines = to(q.lines, std::max(q.lines, up.lines)); gQ.grass = to(q.grass, up.grass) * G[e]; gQ.cover = to(q.cover, up.cover) * G[e]; gQ.people = to(q.people, up.people) * (e > 1 ? 1.4f : 1.f);
    gQ.ssr = q.ssr && e < 2; gQ.sprigs = q.sprigs && e < 3; gQ.animals = e > 2 ? 0 : q.animals; { static const float C[4] = {1, 1, .6f, .36f}; gQ.crowd = to(q.crowd, up.crowd) * C[e]; gQ.reach = to(q.reach, up.reach); gQ.folk = std::max(3, int(to(float(q.folk), float(up.folk)) * C[e])); }      /* people_clock.cpp takes them away where nobody looks, and brings them back the same way */
    if (wide && tier == 1) gQ.shown = FULL;
    if (tier < 2) setSwitch("runs", 1);      // a third fewer triangles of the still world, for a tenth of a millisecond of asking
    if (chosen) { gQ.drawn = drawnAt; gQ.ssr = q.ssr && eased < 2 /* a row of the menu switches it */; gQ.pictures = q.pictures && chosen < 2; }
    r.early = metal ? 2 : q.early; aloftShow(gQ.animals > 1);
}
void shadowsOf(Renderer& r) { static const int K[3] = {1024, 2048, 3072}; r.shadowSize = mapsAt ? mapsAt : sw(SW_KEPT) ? K[tier] : gQ.shadow; }      // maps that are kept cost next to nothing for each frame, but on a telephone 16 MB more at 1280
void quality(Renderer& r, int k) {
    k = std::clamp(k, 0, 2); const bool other = k != tier; const int was = r.shadowSize; tier = k; eased = 0; things(r); shadowsOf(r); r.split = gQ.split && r.canSplit() && !gCan.shares; if (other || was != r.shadowSize /* the programs know the size of the maps */) r.remake();
}
void ease(Renderer& r, int step) { step = std::clamp(step, -3, gHand || gStrong ? 1 : 3);      /* a telephone gives up no more than the first step: past it the lawns thin out to specks and the crowd goes, and the owner would sooner have fewer pictures a second than that */ if (step != eased) { eased = step; things(r); } }
void spare(Renderer& r, int less, float drawn, float floor, int maps) { chosen = less; drawnAt = drawn; gFloor = floor; if (maps >= 0) mapsAt = maps; const int early = r.early; things(r); r.early = early; }
void showAll(Renderer& r, bool on) { wide = on; things(r); } bool roomToShow(const Renderer& r) { return gStrong && tier == 1 && r.ask <= 0 && float(r.W) * float(r.H) > .95e6f * T[1].shown; }      // where the screen has no more than is shown already there is nothing to be had
float shownScale(int w, int h, float ratio) { return std::clamp(std::sqrt(gQ.shown * 1e6f / std::max(1.f, float(w) * float(h))), .5f, std::max(.5f, std::min(ratio, gQ.ratio))); }
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/html5.h>
#include <GLES2/gl2ext.h>
#include "sound.h"
static bool gone = false;
// A quick telephone draws the world of an ordinary computer or, where its memory is too small for that, its own, in either case with pixels for a screen that is held near: of 3120 x 1440 about 1900 x 860 are shown, and from seven tenths of them on are drawn, up to all where there is time (hold.cpp)
// A strong computer (3) begins with Standard as it is and grows from there (hold.cpp); at either tier it draws no fewer than eight tenths of the lines that the tier has. 4: a quick telephone as it is now (web/start.js): a screen as large, half a million pixels for it at Light, and the crowd of the tier
static void inHand(int hand) { if (hand == 3) { gStrong = true; T[0].scale = T[1].scale; T[0].least = T[1].least; T[0].drawn = T[1].drawn; T[0].shown = T[1].shown; T[0].ratio = T[1].ratio; /* Light keeps its simple world, but a telephone's 814x471 over a whole screen is a blur */ T[1].least = .8f * T[1].scale; T[2].least = .8f; return; } gHand = hand > 3 ? 1 : hand; for (int k = hand > 1 ? 0 : 1; k < 2 && hand; k++) T[k].scale = .84f, T[k].least = .59f /* seven tenths of its lines at the least, not half */, T[k].drawn = 1.15f, T[k].shown = 1.6f, T[k].ratio = 4; if (hand == 4) T[0].scale = .6f, T[0].least = .42f, T[0].drawn = .58f; /* as a real S25 Ultra can: some 70 ms for a million pixels drawn, 10 for the rest */ if (hand == 2) T[0].crowd = 1, T[0].reach = 160, T[0].folk = 64, T[0].people = 1.5f; }
static EM_BOOL onLost(int, const void*, void*) { gone = true; soundHush(0); return EM_TRUE; }      // all that the card held is gone, and the engine has kept no copy: web/loader.js tells the player, and the page has to load again
static EM_BOOL onHidden(int, const EmscriptenVisibilityChangeEvent* e, void*) { if (e->hidden) soundHush(0); return EM_FALSE; }      // a hidden page gets no turns to draw by itself; only the sound would go on
bool webCan() {
    inHand(EM_ASM_INT({ return Module.hand | 0; }));
    const auto c = emscripten_webgl_get_current_context(); auto on = [&](const char* e) { return !EM_ASM_INT({ return Module.without && Module.without.includes(UTF8ToString($0)) ? 1 : 0; }, e) && emscripten_webgl_enable_extension(c, e); };      // Module.without: names left out, to try what a lesser device would do
    const bool half = on("EXT_color_buffer_half_float"); gCan.float32 = on("EXT_color_buffer_float"); gCan.parallel = on("KHR_parallel_shader_compile"); gCan.multi = emscripten_webgl_enable_WEBGL_multi_draw(c) && on("WEBGL_multi_draw"); gCan.timer = on("EXT_disjoint_timer_query_webgl2"); gCan.clamps = on("EXT_depth_clamp"); gCan.half = !EM_ASM_INT({ return Module.without && Module.without.includes('halfdepth') ? 1 : 0; }); gCan.aniso = 0; if (on("EXT_texture_filter_anisotropic")) glGetFloatv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT, &gCan.aniso);
    gCan.shares = EM_ASM_INT({ if (Module.shares !== undefined) return Module.shares ? 1 : 0; const e = GLctx.getExtension('WEBGL_debug_renderer_info'); const n = String(GLctx.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : GLctx.RENDERER)); return /Direct3D/.test(n) || /Windows/.test(navigator.userAgent) && !/OpenGL|Vulkan/.test(n) ? 1 : 0; }); gCan.once = gCan.shares && !EM_ASM_INT({ return new URLSearchParams(location.search).get('loops') === '0' ? 1 : 0; }); /* ?loops=0: for comparing */      // the second: some browsers hide the name of the card
    gCan.first = !gCan.shares && EM_ASM_INT({ return (Module.first ?? !$0) && !Module.without?.includes('WEBGL_provoking_vertex') && GLctx.getExtension('WEBGL_provoking_vertex') ? 1 : 0; }, gHand);      // ?first=0 and 1: for comparing, and for telephones, where nobody has tried it
    metal = !gHand && EM_ASM_INT({ const e = GLctx.getExtension('WEBGL_debug_renderer_info'); return /Metal|^Apple GPU/.test(GLctx.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : GLctx.RENDERER)) ? 1 : 0; });      // Chrome names it "ANGLE (Apple, ANGLE Metal Renderer: Apple M4 Pro, ...)", Safari "Apple GPU"
    emscripten_set_webglcontextlost_callback("#canvas", nullptr, EM_TRUE, onLost); emscripten_set_visibilitychange_callback(nullptr, EM_TRUE, onHidden); return gCan.float32 || half;
}
bool webReady() { return !gone; }
void webDone() { uint8_t p[4]; glBindFramebuffer(GL_FRAMEBUFFER, 0); glReadPixels(0, 0, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, p); }
void WebMark::set() { if (at) glDeleteSync(GLsync(at)); at = glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0); glFlush(); }
bool WebMark::past() { if (!at) return true; GLint v = 0; GLsizei n = 0; glGetSynciv(GLsync(at), GL_SYNC_STATUS, 1, &n, &v); if (v != GLint(GL_SIGNALED)) return false; glDeleteSync(GLsync(at)); at = nullptr; return true; }
static int gSaid = 0; int webSaid() { return gSaid; }
bool webSize(int& w, int& h) {
    double cw = 0, ch = 0; emscripten_get_element_css_size("#canvas", &cw, &ch); float s[3] = {float(cw), float(ch), 0}; EM_ASM({ const s = Module.canvas.shown; if (s) HEAPF32.set(s, $0 >> 2); }, s);      // while a window is pulled larger, or a telephone turns, every step would make all targets anew: the page waits until it rests. A page without size.js has only the canvas
    gSaid = int(s[2]); if (s[0] < 16 || s[1] < 16) return false; const float k = shownScale(int(s[0]), int(s[1]), float(emscripten_get_device_pixel_ratio())); w = int(s[0] * k + .5f); h = int(s[1] * k + .5f); return true;
}
#endif
