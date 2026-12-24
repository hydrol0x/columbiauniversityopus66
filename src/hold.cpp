#include "hold.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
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
#ifdef __EMSCRIPTEN__
void before(Renderer&) {} void after(Renderer&, double) {}
#else
static GLuint q[4]; static int put = 0, got = 0; static bool open = false; static float last = -1; static int bits = -1;
void before(Renderer& r) {
    if (!want) { if (askW < 0) { if (cur > 0 && most > 0 && r.scale == cur && cur < most) r.rescale(most); askW = 0; cur = 0; } return; }
    if (cur <= 0 || r.W != askW || r.H != askH || r.scale != cur) { most = cur = r.scale; askW = r.W; askH = r.H; mind = {}; }      // the player, or the window, has set a new size: that is the most from now on
    if (bits < 0) { bits = 0; glGetQueryiv(GL_TIME_ELAPSED, GL_QUERY_COUNTER_BITS, &bits); while (glGetError()) {} if (bits) glGenQueries(4, q); }
    if (bits && put - got < 4) { glBeginQuery(GL_TIME_ELAPSED, q[put % 4]); open = true; }
}
void after(Renderer& r, double interval) {
    if (open) { glEndQuery(GL_TIME_ELAPSED); put++; open = false; } if (!want) return; bool fresh = !bits;
    while (got < put) { GLint ok = 0; glGetQueryObjectiv(q[got % 4], GL_QUERY_RESULT_AVAILABLE, &ok); if (!ok) break; GLuint64 v = 0; glGetQueryObjectui64v(q[got % 4], GL_QUERY_RESULT, &v); last = float(v * 1e-6); got++; fresh = true; }
    if (!fresh || r.paused) return; const float s = mind.next(cur, most, 1000 / RATE[want], bits ? last : -1.f, float(interval * 1000)); if (s != cur) { r.rescale(s); cur = r.scale; }
}
#endif
std::string status(const Renderer& r) { if (!want) return ""; char b[120]; snprintf(b, sizeof b, "%d x %d pixels drawn, %.0f %% of each side%s", r.rw, r.rh, r.scale * 100, mind.held ? r.scale <= LEAST ? "; this view is too heavy even so" : "; the processor sets the pace here" : ""); return b; }
// A made-up GPU: `fix` ms whatever the size and `pix` ms at full size, with noise; a heavy view comes and goes. Does it settle, hold the rate, and keep still?
int test() {
    struct Case { const char* n; float fix, pix, cpu; int hz; bool timer; } C[] = {{"light view", 4, 8, 5, 60, true}, {"29 ms (split assumed), 60", 9, 20, 5, 60, true}, {"29 ms (split assumed), 40", 9, 20, 5, 40, true}, {"mostly triangles", 13, 9, 5, 60, true}, {"too heavy", 25, 20, 5, 60, true}, {"slow processor", 4, 8, 24, 60, true}, {"no timer", 9, 20, 5, 40, false}}; int bad = 0; uint32_t z = 7;
    for (auto& c : C) for (int beat = 0; beat < 2; beat++) { Mind m; float s = 1, t = 0, lo = 9, hi = 0, settled = 0; int turns = 0, late = 0, n = 0; const float want_ = 1000.f / c.hz; while (t < 40000) { const float load = t > 12000 && t < 20000 ? 1.35f : 1; z = z * 1664525 + 1013904223; const float g = (c.fix + c.pix * s * s) * load * (.96f + .08f * float(z >> 16) / 65535), d = 1000 / 120.f; float w = std::max(g, c.cpu); if (beat) w = std::ceil(w / d) * d;      // beat: the screen shows 120 pictures a second and waits for its turn
            t += w; const float q = m.next(s, 1, want_, c.timer ? g : -1.f, w); const bool calm = (t > 6000 && t < 12000) || t > 30000; if (q != s) { if (calm) turns++; s = q; } if (calm) { n++; late += g > want_; lo = std::min(lo, s); hi = std::max(hi, s); settled = s; } }
        const bool can = (c.fix + c.pix * .25f) < want_ * .88f, ok = turns <= 4 && (!can || late * 20 <= n) && (c.fix + c.pix > want_ * .8f || settled == 1); bad += !ok; printf("%-26s %s  scale %.2f (%.2f to %.2f), changes while calm %d, over the time %d of %d%s%s\n", c.n, beat ? "with the screen's beat" : "free running          ", settled, lo, hi, turns, late, n, can ? "" : "  (cannot be held)", ok ? "" : "  BAD"); }
    printf(bad ? "hold test: %d BAD\n" : "hold test passed\n", bad); return bad != 0;
}
}
