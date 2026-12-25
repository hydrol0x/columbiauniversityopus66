#include "hold.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
// Only what one frame draws into is made anew. What is handed on from frame to frame (the picture put together so far, exposure, glare) stays, so that the step cannot be seen as a jump.
void Renderer::rescale(float sc) {
    if (sc > 1 || hw != W || hh != H || std::max(16, int(W * sc)) > hw) { const float a = ask; resize(W, H, sc); ask = a; return; }
    std::vector<GLuint> t{lumT.id}, f{fLum}; for (int k = 0; k < 2; k++) { for (GLuint q : {hist[k].id, lumA[k].id, eye[k].id}) t.push_back(q); for (GLuint q : {fHist[k], fLumA[k], fEye[k]}) f.push_back(q); } for (int k = 0; k < 6; k++) { t.push_back(bloom[k].id); f.push_back(fBloom[k]); }
    auto drop = [](std::vector<GLuint>& all, const std::vector<GLuint>& stay, bool tex) { for (GLuint q : all) if (std::find(stay.begin(), stay.end(), q) == stay.end()) { if (tex) glDeleteTextures(1, &q); else glDeleteFramebuffers(1, &q); } all = stay; }; glBindFramebuffer(GL_FRAMEBUFFER, 0); drop(owned, t, true); drop(ownedF, f, false);
    falls.a.id = 0; T.on = false; scale = sc; rw = std::max(16, int(W * sc)); rh = std::max(16, int(H * sc)); up = hh > rh; frameTargets();
}
namespace hold {
static const float RATE[4] = {0, 30, 40, 60}, LEAST = .5f; static int want = 0; static Mind mind; static float cur = 0, most = 0; static int askW = 0, askH = 0;
static float middle(const float* v) { float a[8]; std::copy(v, v + 8, a); std::sort(a, a + 8); return (a[3] + a[4]) / 2; }
// The middle of the last eight frames decides: one slow frame changes nothing. Down as soon as the GPU needs more than 95 % of the time; up only when it would still fit into 88 % after the step, and not within two seconds of the last change, so that it does not swing.
float Mind::next(float now, float top, float want_, float g, float w) {
    gpu[n % 8] = g; wall[n % 8] = w; n++; since += w * .001; held = false; if (n < 8) return now; const bool blind = g < 0; const float G = blind ? middle(wall) : middle(gpu), I = middle(wall); if (now > top) return n = 0, since = 0, top;
    auto step = [&](float s) { s = std::round(clampf(s, LEAST, top) * 50) / 50; if (top - s < .02f) s = top; n = 0; since = 0; return s; };
    // about seven tenths of a frame's work goes with the number of pixels, the rest (shadows, triangles) does not
    auto sized = [&](float room) { const float k = 1 + (room * want_ / G - 1) / .7f; return now * std::sqrt(std::max(.4f, k)); };
    if (G > want_ * (blind ? 1.08f : .95f)) { if (now <= LEAST) { held = true; return now; } if (since < .25) return now; const float s = step(std::min(now - .02f, sized(.88f))); return s; }
    if (!blind && I > want_ * 1.1f) held = true;      // the processor, or the screen's own beat, is what it waits for: fewer pixels would not help
    if (now < top && since > 2) { if (blind) { if (G < want_ * 1.03f && since > 8) return step(now + .04f); return now; } const float s = std::min(now + .10f, sized(.86f)); if (s >= std::min(top, now + .04f)) return step(s); }
    return now;
}
void choose(int k) { want = k; mind = {}; if (!k) askW = -1; }
int chosen() { return want; }
float top(const Renderer& r) { return want && cur > 0 ? most : r.scale; }
static float mean(const float* v, int n) { float a = 0; for (int k = 0; k < n; k++) a += v[k]; return a / float(n); }
bool Auto::next(float c, float g, float w) {
    if (w > 400) { n = 0; return false; }      // the page was hidden, or something else held everything up
    cpu[n % FRAMES] = c; gpu[n % FRAMES] = g; wall[n % FRAMES] = w; n++; since += w * .001; if (n < FRAMES) return false; const float want = 1000.f / float(goal), W = mean(wall, FRAMES), C = mean(cpu, FRAMES), G = gpu[0] < 0 || g < 0 ? -1.f : mean(gpu, FRAMES); int late = 0; for (float x : wall) late += x > want * 1.3f;
    auto turn = [&](int t) { tried = t; since = 0; n = 0; before = W; return true; };
    if (late * 4 > FRAMES) {      // more than one in four came late
        if (tried && since < 4) { if (tried == 1) pix++; else if (tried == 2) work++; else goal = 30; wait = std::min(wait * 2, 240.f); return turn(0); }
        const bool page = C > .86f * want || (G >= 0 && G < want * .85f), idle = took >= 3 && W > before * .97f;      // the page is what is slow; three steps with the pixels have changed nothing
        if ((page || idle) && work < 3) { if (idle && !page) pix = std::max(0, pix - took); work++; took = 0; return turn(0); }
        if (pix < most) { const float over = std::max(W, G) / want; const int k = std::clamp(int(std::ceil(std::log(over) / .13f)), 1, std::min(3, most - pix)); if (!took) before = W; const float was = before; pix += k; took += k; turn(0); before = took > k ? was : W; return true; }
        if (work < 3) { work++; took = 0; return turn(0); }
        if (goal > 30) { goal = 30; wait = 2; took = 0; return turn(0); } return false;
    }
    if (late * 20 > FRAMES) return false; if (tried && since > 8) tried = 0, wait = 5; if (since < 1.5) return false; took = 0;
    const bool room = G >= 0 && G < want * .74f && C < want * .7f; if (since < (room ? 1.5f : wait)) return false;
    if (work > 0 && (pix * 2 <= work * most || !pix)) { work--; return turn(2); } if (pix > 0) { pix--; return turn(1); }
    if (goal < top) { if (since > std::max(25.f, wait)) { goal = top; return turn(3); } return false; }
    if (C > .6f * want || (G >= 0 ? !room || since < 3 : since < std::max(8.f, wait))) return false;      // more than the tier has: only with time to spare, as far as that can be known, and at leisure
    if (pix > -morePix) { pix--; return turn(1); } if (work > -moreWork) { work--; return turn(2); } return false;
}
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include "quality.h"
static Auto pilot; static GLuint q[4]; static int put = 0, got = 0; static bool open = false, begun = false; static float last = -1; static double drawn = 0; static const GLenum ELAPSED = 0x88BF;
bool rest(double now) { if (!want || pilot.goal > 30) return false; if (now - drawn < .0305) return true; drawn = now; return false; }
static void lower(Renderer& r) { const float s = pilot.pix ? clampf(std::round(most * std::exp(-.067f * float(pilot.pix)) * 100) / 100, .2f, std::max(1.f, most)) : most; if (std::fabs(s - cur) > .004f) { r.rescale(s); cur = r.scale; } }
void before(Renderer& r) {
    if (!begun) { begun = true; want = 3; if (gCan.timer) glGenQueries(4, q); }
    if (!want) { if (askW < 0) { if (cur > 0 && r.scale == cur && cur < most) r.rescale(most); ease(r, 0); askW = 0; cur = 0; } return; }
    if (pilot.top != (want < 3 ? 30 : 60)) pilot.top = pilot.goal = want < 3 ? 30 : 60;
    if (cur <= 0 || r.W != askW || r.H != askH || std::fabs(r.scale - cur) > .001f) {      // a new size, by the player or because the telephone was turned: what was learnt about this device still holds
        most = cur = r.scale; askW = r.W; askH = r.H; const float least = std::min(most, gQ.least * most / std::max(.01f, gQ.scale)); pilot.most = std::max(0, int(std::ceil(std::log(most / least) / .067f))); const bool own = std::fabs(most - gQ.scale) < .01f; /* not where the player has set another size */ pilot.morePix = own && most < 1 ? int(std::ceil(-std::log(most) / .067f)) : 0; pilot.moreWork = tierNow() < 2 ? 3 : 0; pilot.pix = std::clamp(pilot.pix, -pilot.morePix, pilot.most); pilot.n = pilot.took = pilot.tried = 0; pilot.since = 0; ease(r, pilot.work); lower(r); }
    if (gCan.timer && put - got < 4) { glBeginQuery(ELAPSED, q[put % 4]); open = true; }
}
void after(Renderer& r, double interval, double worked) {
    if (open) { glEndQuery(ELAPSED); put++; open = false; } if (!want) return;
    while (got < put) { GLuint ok = 0; glGetQueryObjectuiv(q[got % 4], GL_QUERY_RESULT_AVAILABLE, &ok); if (!ok) break; GLuint v = 0; glGetQueryObjectuiv(q[got % 4], GL_QUERY_RESULT, &v); got++; if (EM_ASM_INT({ return GLctx.getParameter(0x8FBB) ? 1 : 0; })) last = -1; else last = v ? float(v * 1e-6) : -1.f; }
    if (r.paused) { pilot.n = 0; return; } if (!pilot.next(float(worked * 1000), last, float(interval * 1000))) return; ease(r, pilot.work);
    lower(r);
}
#else
static GLuint q[4]; static int put = 0, got = 0; static bool open = false; static float last = -1; static int bits = -1;
void before(Renderer& r) {
    if (!want) { if (askW < 0) { if (cur > 0 && most > 0 && r.scale == cur && cur < most) r.rescale(most); askW = 0; cur = 0; } return; }
    if (cur <= 0 || r.W != askW || r.H != askH || r.scale != cur) { most = cur = r.scale; askW = r.W; askH = r.H; mind = {}; }      // the player, or the window, has set a new size: that is the most from now on
    if (bits < 0) { bits = 0; glGetQueryiv(GL_TIME_ELAPSED, GL_QUERY_COUNTER_BITS, &bits); while (glGetError()) {} if (bits) glGenQueries(4, q); }
    if (bits && put - got < 4) { glBeginQuery(GL_TIME_ELAPSED, q[put % 4]); open = true; }
}
bool rest(double) { return false; }
void after(Renderer& r, double interval, double) {
    if (open) { glEndQuery(GL_TIME_ELAPSED); put++; open = false; } if (!want) return; bool fresh = !bits;
    while (got < put) { GLint ok = 0; glGetQueryObjectiv(q[got % 4], GL_QUERY_RESULT_AVAILABLE, &ok); if (!ok) break; GLuint64 v = 0; glGetQueryObjectui64v(q[got % 4], GL_QUERY_RESULT, &v); last = float(v * 1e-6); got++; fresh = true; }
    if (!fresh || r.paused) return; const float s = mind.next(cur, most, 1000 / RATE[want], bits ? last : -1.f, float(interval * 1000)); if (s != cur) { r.rescale(s); cur = r.scale; }
}
#endif
#ifdef __EMSCRIPTEN__
void begin(float share) { pilot.pix = int(std::lround(-std::log(clampf(share, .3f, 1)) / .067f)); }      // before() takes it from there with the first picture
Look look(const Renderer& r) { return {want && most > 0 ? std::min(1.f, r.scale / most) : 1, std::max(0, pilot.work), want ? pilot.goal : 60}; }
#else
void begin(float) {}
Look look(const Renderer& r) { return {want && most > 0 ? r.scale / most : 1, 0, want ? int(RATE[want]) : 60}; }
#endif
std::string status(const Renderer& r) { if (!want) return ""; char b[160];
#ifdef __EMSCRIPTEN__
    snprintf(b, sizeof b, "%d x %d pixels drawn, %.0f %% of each side%s%s", r.rw, r.rh, r.scale * 100, pilot.goal < 60 ? "; an even 30 pictures a second" : "", pilot.work > 0 ? "; some detail left out to keep up" : pilot.work < 0 ? "; more detail than usual, because there is time" : ""); return b;
#endif
     snprintf(b, sizeof b, "%d x %d pixels drawn, %.0f %% of each side%s", r.rw, r.rh, r.scale * 100, mind.held ? r.scale <= LEAST ? "; this view is too heavy even so" : "; the processor sets the pace here" : ""); return b; }
// A made-up GPU: `fix` ms whatever the size and `pix` ms at full size, with noise; a heavy view comes and goes. Does it settle, hold the rate, and keep still?
int test() {
    struct Case { const char* n; float fix, pix, cpu; int hz; bool timer; } C[] = {{"light view", 4, 8, 5, 60, true}, {"29 ms (split assumed), 60", 9, 20, 5, 60, true}, {"29 ms (split assumed), 40", 9, 20, 5, 40, true}, {"mostly triangles", 13, 9, 5, 60, true}, {"too heavy", 25, 20, 5, 60, true}, {"slow processor", 4, 8, 24, 60, true}, {"no timer", 9, 20, 5, 40, false}}; int bad = 0; uint32_t z = 7;
    for (auto& c : C) for (int beat = 0; beat < 2; beat++) { Mind m; float s = 1, t = 0, lo = 9, hi = 0, settled = 0; int turns = 0, late = 0, n = 0; const float want_ = 1000.f / c.hz; while (t < 40000) { const float load = t > 12000 && t < 20000 ? 1.35f : 1; z = z * 1664525 + 1013904223; const float g = (c.fix + c.pix * s * s) * load * (.96f + .08f * float(z >> 16) / 65535), d = 1000 / 120.f; float w = std::max(g, c.cpu); if (beat) w = std::ceil(w / d) * d;      // beat: the screen shows 120 pictures a second and waits for its turn
            t += w; const float q = m.next(s, 1, want_, c.timer ? g : -1.f, w); const bool calm = (t > 6000 && t < 12000) || t > 30000; if (q != s) { if (calm) turns++; s = q; } if (calm) { n++; late += g > want_; lo = std::min(lo, s); hi = std::max(hi, s); settled = s; } }
        const bool can = (c.fix + c.pix * .25f) < want_ * .88f, ok = turns <= 4 && (!can || late * 20 <= n) && (c.fix + c.pix > want_ * .8f || settled == 1); bad += !ok; printf("%-26s %s  scale %.2f (%.2f to %.2f), changes while calm %d, over the time %d of %d%s%s\n", c.n, beat ? "with the screen's beat" : "free running          ", settled, lo, hi, turns, late, n, can ? "" : "  (cannot be held)", ok ? "" : "  BAD"); }
    // the browser's way: a screen of 60 beats a second, a page that works `cpu` ms and a card that takes fix + pix * share of the pixels; a step of ease takes a tenth of either. Is the goal kept, are the pixels given back, does it keep still?
    struct Dev { const char* n; float fix, pix, cpu; int goal; float least, most; bool timer; int more = 0; } D[] = {{"strong", 3, 6, 4, 60, 0, 1, false}, {"card a little slow", 6, 14, 5, 60, 0, 5, false}, {"card slow", 9, 26, 6, 60, 0, 6, false}, {"card slower", 14, 40, 6, 30, 0, 6, false}, {"page slow", 3, 6, 19, 60, 0, 1, false}, {"page slower", 3, 6, 27, 30, 0, 1, false}, {"page a little slow", 3, 6, 17.5f, 60, 0, 3, false}, {"card a little slow, clock", 6, 14, 5, 60, 0, 5, true}, {"hopeless", 60, 60, 20, 30, 0, 6, false},
        {"room above", 2, 3, 4, 60, -7, -7, false, 3}, {"room above, clock", 2, 3, 4, 60, -7, -7, true, 3}, {"room for some", 5, 9, 5, 60, -7, 0, false, 3}, {"room for some, clock", 5, 6, 5, 60, -7, 0, true, 3}, {"no room, page busy", 2, 3, 13, 60, 0, 1, false, 3}};
    for (auto& d : D) { Auto a; if (d.more) a.morePix = 7, a.moreWork = d.more; float t = 0, late = 0, n = 0, pix = 0; int turns = 0; while (t < 240000) { z = z * 1664525 + 1013904223; const float ease = 1 - .1f * float(a.work), noise = .95f + .10f * float(z >> 16) / 65535, share = std::exp(-.134f * float(a.pix)), g = (d.fix + d.pix * share) * ease * noise, c = d.cpu * ease * noise, beat = 1000 / 60.f; float w = std::ceil(std::max(g, c) / beat) * beat; if (a.goal < 60) w = std::max(w, 2 * beat); t += w;
            const bool turn = a.next(c, d.timer ? g : -1.f, w); if (t > 120000) { turns += turn; n++; late += w > 1300.f / float(d.goal); pix += float(a.pix); } }
        const bool can = strcmp(d.n, "hopeless"), ok = turns <= 6 && (!can || (a.goal == d.goal && late < n * .03f)) && pix / n <= d.most + .5f && pix / n >= d.least - .5f; bad += !ok; printf("%-26s browser: goal %d, pixels %d steps down, work %d; in the last two minutes %d changes, %.1f %% late%s\n", d.n, a.goal, a.pix, a.work, turns, 100 * late / n, ok ? "" : "  BAD"); }
    printf(bad ? "hold test: %d BAD\n" : "hold test passed\n", bad); return bad != 0;
}
}
