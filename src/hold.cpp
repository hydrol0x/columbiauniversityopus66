#include "hold.h"
#include "quality.h"
#include "render.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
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
// Below half of the lines the edges of thin things crumble, whatever taa.frag makes of them: what does not hold with that shows an even 30, then less detail. A telephone's pixels are finer than an eye resolves
float least() {
#ifdef __EMSCRIPTEN__
    return tierNow() ? .5f : .4f;
#else
    return .4f;
#endif
}
static float asked_ = -1;
float top(const Renderer& r) { return want && cur > 0 ? most : r.scale; }
static float mean(const float* v, int n) { float a = 0; for (int k = 0; k < n; k++) a += v[k]; return a / float(n); }
// How many of the k steps that the pixels are down fit back in, by the card's own clock; a step is an eighth more pixels, and some of the time does not hang on them, so this is on the safe side
static int fits(float g, float room, int k) { int n = 0; while (n < k && g * std::exp(.134f * float(n + 1)) < room) n++; return n; }
static float shortest = 0; static int turns_ = 0;      // the screen's beat, ms, as far as it is known
// A screen gives a turn at every beat, or, while something holds the page or the card up, after several: `now` is the time of the turn as the browser tells it (seconds; web/loader.js), not when the page got round to it, or a page that works 20 ms would look like a screen of 50. So the beat is the shortest time between
// two turns that comes again and again: the fifth part of the last hundred is not longer. Found quicker: believed at once. Slower (another screen, or a computer that saves power): only out of turns before which the page had time to spare, after ten seconds; after thirty where it is just so many of the old beats, for that
// is what a card that is behind looks like too. Some browsers tell whole milliseconds only
void beat(double now, float worked) {
    static double was = -1; static float d[100]; static bool easy[100]; int& n = turns_; static float slower = 0; const float ms = float((now - was) * 1000); if (ms == 0) return; was = now; if (ms < 3 || ms > 200) return; d[n % 100] = ms; easy[n % 100] = worked < .6f * (shortest > 0 ? shortest : ms); n++; if (n % 25 || n < 100) return;
    float a[100]; std::copy(d, d + 100, a); std::sort(a, a + 100); float b = 0; int c = 0, free_ = 0; const float most = std::max(a[20] * 1.12f, a[20] + 1.3f); for (int k = 20; k < 100 && a[k] < most; k++) b += a[k], c++; if (c < 12) return; for (bool e : easy) free_ += e;
    { double s = 0; int m = 0; for (int k = 0; k < 100; k++) if (a[k] < most && a[k] > a[20] - 1.3f) s += a[k], m++; b = float(s / m); }      // whole milliseconds: 8 and 9 by turns are 8.33 in the mean
    if (a[5] < a[20] * .8f && a[5] < a[20] - 1.3f) return;      // no clear beat
    float to = b; for (float hz : {30.f, 48.f, 50.f, 60.f, 72.f, 75.f, 85.f, 90.f, 100.f, 120.f, 144.f, 165.f, 180.f, 200.f, 240.f}) if (std::fabs(b * hz * .001f - 1) < std::min(.05f, std::fabs(b / to - 1) + (to == b ? 1 : 0))) to = 1000 / hz;
    b = to; if (shortest > 0 && b > shortest * 1.05f) { const float q = b / shortest; const bool whole = std::fabs(q - std::round(q)) < .06f; slower += c > 70 && free_ > 80 ? b * .025f : 0; if (slower < (whole ? 30 : 10)) return; } else if (shortest > 0 && b > shortest * .95f) { slower = 0; return; } slower = 0; shortest = b; }
void Auto::screen(float ms, float least) {
    beat = clampf(ms, 4, 34); std::vector<int> v; for (int k = 1; k < 12; k++) { const float d = beat * float(k); if (k > 1 && d > 34.5f && beat * float(v.back()) > 24) break; /* a screen of 50 needs its 25 */ if (k > 1 && !v.empty() && d < 9.9f) { v.back() = k; continue; } v.push_back(k); }      // a screen of 240: from 120 down
    if (v.size() > 5) { std::vector<int> w; for (int k : v) if (w.empty() || float(k) >= 1.2f * float(w.back())) w.push_back(k); v = w; } while (v.size() > 1 && beat * float(v[0]) < least) v.erase(v.begin());      // steps of less than a fifth are not worth a change
    beats = v; first = 0; while (first + 1 < int(v.size()) && beat * float(v[size_t(first)]) < 9.9f) first++; top = 0; rung = first; n = took = tried = 0; since = 0;
}
bool Auto::next(float c, float g, float w) {
    if (w > 400) { n = 0; return false; }      // the page was hidden, or something else held everything up
    if (moving) calm = 0, rested = false; else if (!calm) calm = 1e-3f, n = 0; else calm += w * .001f; cool = std::max(0.f, cool - w * .001f);      // the camera has come to rest: from here on two views can be compared
    const float of = prior; prior = c; cpu[n % FRAMES] = c; own[n % FRAMES] = of; gpu[n % FRAMES] = g; wall[n % FRAMES] = w; n++; since += w * .001; gave += w * .001f; still = std::max(0.f, still - w * .001f); sure = std::max(0.f, sure - w * .001f); blocked = std::max(0.f, blocked - w * .001f); liar = std::max(0.f, liar - w * .001f); if (n < FRAMES) return false;
    const float want = due(), W = mean(wall, FRAMES), C = mean(cpu, FRAMES), told = gpu[0] < 0 || g < 0 ? -1.f : mean(gpu, FRAMES);
    // Some browsers have a clock that tells of waiting, or of nothing real. No card needs longer for a picture than there is from one to the next, and three steps fewer pixels are seen in what it needs: a clock that says otherwise for two seconds is not believed for four minutes (its answers come some pictures late, so one hitch proves nothing)
    const bool more = told > W * 1.15f; lies = more ? lies + w * .001f : 0; if (lies > 2 || (told >= 0 && took >= 3 && clocked > 0 && told > clocked * .95f)) liar = 240; const float G = liar > 0 || more ? -1.f : told; int late = 0, his = 0; for (int k = 0; k < FRAMES; k++) if (wall[k] > std::min(want * 1.3f, want + .6f * beat)) late++, his += own[k] > .86f * want;      // his: late, and the page's own work on that very picture was enough to make it so (the time from picture to picture is told one picture later than the work)
    jam = late * 4 > FRAMES ? jam + w * .001f : 0;
    auto turn = [&](int t) { tried = t; since = 0; n = 0; before = W; stood = 0; return true; }; if (from > 0) { if (work > 0) gain[work] = clampf(from / C, 1, 1.35f); from = 0; }
    // Without a clock in the card the page's ms can deceive: in some browsers it stands and waits inside its calls while the card is behind. So before the full rate is given up three steps with the pixels are tried, once in four minutes: if the page then works as long as before, it was the page
    if (asks > 0) { if (C < .87f * asks) blocked = 240; else { pix -= asked; sure = 240; } asks = 0; if (sure <= 0) took = asked; else if (late * 4 <= FRAMES) return turn(0); }
    // The page is what is slow: its own work fills the time, or the card is done well before. Then fewer pixels buy nothing: those that were taken come back at once, and none are taken.
    const bool page = (blocked <= 0 && (C > .86f * want || (late * 4 > FRAMES && his * 2 > late))) || (G >= 0 && G < want * .85f); int back = 0; if (pix > 0 && page) back = G >= 0 ? fits(G, want * .8f, pix) : gave < shy ? 0 : pix;
    auto giveBack = [&] { if (back) { pix -= back; took = 0; gave = 0; } };
    auto dearer = [&] { if (++work > 0) gain[work] = clampf(std::max(gain[work], .94f * want / less), 1, 1.6f); };      // the detail that was tried again needs more than it seemed: not before the page has become quicker
    // Without a clock in the card nobody knows, while one flies or runs, whether a picture took long because of the pixels or because of what came into view. As soon as the camera stands all pixels are tried at once: they stay if the pictures then take no longer than before
    if (calm > .4f && !rested && from <= 0) { rested = true; if (cool <= 0 && G < 0) { wait = std::min(wait, 2.f); if (pix > 0) { lent = pix; pix = 0; took = 0; turn(1); stood = W; return true; } } }
    if (late * 4 > FRAMES) {      // more than one in four came late
        if (free()) { tried = 0; from = 0; wait = std::min(wait * 2, 240.f); hurry = std::min(hurry * 2, 240.f); rung++; return turn(0); }      // quicker than need be: given up at once
        const bool mild = !last() && (beat * float(beats[size_t(rung) + 1]) < 26 || want > 20);      // an even 40 or more is next, or this is one already: slower before detail is left out
        if (tried == 1 && stood > 0) { if (since < 4 && W < stood * 1.06f) tried = 0, still = 3; else shun = std::min(240.f, shun * 2 + 20), cool = shun, wait = std::max(wait, shun * .5f); stood = 0; }
        if (tried && since < 4) { if (tried == 1) pix += lent, leap = false; else if (tried == 2) dearer(); else { rung++; giveBack(); } wait = std::min(wait * 2, 240.f); return turn(0); }
        const bool idle = G < 0 && took >= 3 && W > before * .97f, vain = idle && pix >= most;      // three steps with the pixels have changed nothing: perhaps only not enough to reach the next beat of the screen, so it is certain only when all have been tried
        if (page || vain || still > 0 || (idle && work < 3)) {
            if (vain && !page) pix = std::min(pix, 0), took = 0, still = 20; else if (idle && !page) pix = std::max(0, pix - took), took = 0; giveBack(); if (work < 3 && !mild) { work++; from = C; return turn(0); }
            if (!last() && page && G < 0 && sure <= 0 && pix < most) { asks = C; asked = std::min(3, most - pix); pix += asked; return turn(0); }
            if (!last()) { rung++; wait = 2; took = 0; still = 0; for (float c = C; page && work > 0 && (c *= gain[work]) < .84f * due();) work--; return turn(0); }      // twice the time now: as much detail as fits into it, as was seen on the way down, comes back with the same step
            return back || vain ? turn(0) : false;
        }
        if (G < 0 && moving && jam < 2 && pix < most) return false;      // a short jam on the way: a new part of the world comes in
        if (pix < most) { if (gave < 6) shy = std::min(240.f, shy * 2 + 20); /* the pixels that came back were too many after all */ const float over = G >= 0 ? G / (.9f * want) : W / want; const int k = std::clamp(int(std::ceil(std::log(std::max(1.01f, over)) / .13f)), 1, std::min(3, most - pix)); if (!took) before = W, clocked = told; const float was = before; pix += k; took += k; turn(0); before = took > k ? was : W; return true; }
        if (work < 3 && !mild) { work++; took = 0; from = C; return turn(0); }
        if (!last()) { rung++; wait = 2; took = 0; work = std::min(work, 1); if (pix < 2) return turn(0); lent = (pix + 1) / 2; pix -= lent; return turn(1); } return false;      // more time: half of the pixels are tried again with it
    }
    if (back) { giveBack(); return turn(0); }
    if (late > 1 && page && C > .87f * want && work < 3) { if (tried == 2) dearer(); else work++, from = C; return turn(0); }      // the page just fits, and every tenth picture does not
    if (late * 20 > FRAMES) return false; if (tried && since > 8) tried = 0, wait = 5; if (since < 1.5) return false; took = 0;
    const bool room = G >= 0 && G < want * .74f && C < want * .7f; if (since < (room ? 1.5f : wait)) return false;
    const bool heavy = work > 0 && C * gain[work] > .88f * want /* the page would be late again */; if (work > 0 && !heavy && (pix * 2 <= work * most || !pix)) { work--; less = C; return turn(2); } if (pix > 0) { lent = leap ? (pix + 1) / 2 : 1; pix -= lent; return turn(1); }      // half of what is missing at first; once that was too much, step by step
    if (heavy) return false; if (rung > first) { const float up = beat * float(beats[size_t(rung) - 1]); if (since > std::max(C < .6f * up ? 6.f : 25.f, wait) /* a page with much time to spare need not wait long: what held it up, files that came in for one, is over */ && C < 1.25f * up /* a page that works longer than this does not get there with all detail left out either */) { rung--; return turn(3); } return false; }
    if (free()) return false; const bool all = pix <= -morePix && work <= -moreWork; if (rung > top && (all || wait > 30)) { const float up = beat * float(beats[size_t(rung) - 1]); if (since > (G >= 0 ? hurry * .5f : hurry) && C < .7f * up && (G < 0 || G < .75f * up)) { rung--; return turn(3); } if (all) return false; }      // quicker than some 100 a second only after every pixel is there
    if (C > .6f * want || (G >= 0 ? !room || since < 3 : since < std::max(8.f, wait))) return false;      // more than the tier has: only with time to spare, as far as that can be known, and at leisure
    if (pix > -morePix) { pix--; lent = 1; return turn(1); } if (work > -moreWork) { work--; return turn(2); } return false;
}
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
static Auto pilot; static GLuint q[4]; static int put = 0, got = 0; static bool open = false, begun = false; static float last = -1, lock = 0 /* share of the lines while full() is in force */; static bool again = false; static double drawn = 0; static const GLenum ELAPSED = 0x88BF;
bool rest(double now) { if (!want || pilot.beats[size_t(pilot.rung)] < 2 || lock > 0) return false; if (now - drawn < (pilot.due() - .5f * pilot.beat) * .001) return true; drawn = now; return false; }
static float low = .5f;
static void lower(Renderer& r) { const float s = pilot.pix ? clampf(std::round(most * std::exp(-.067f * float(pilot.pix)) * 100) / 100, low, std::max(1.f, most)) : most; if (std::fabs(s - cur) > .004f) { r.rescale(s); cur = r.scale; } }
void before(Renderer& r) {
    if (!begun) { begun = true; want = gPhone ? 1 : 3; if (gCan.timer) glGenQueries(4, q); }
    if (!(lock > 0) && !again && r.scale < least() - .004f) r.rescale(least());      // whoever asked for less; after the few lines of the test (full) the size from before comes back below
    if (!want) { again = false; if (askW < 0) { if (cur > 0 && r.scale == cur && cur < most) r.rescale(most); ease(r, 0); askW = 0; cur = 0; } return; }
    { static int asked = -1; static float at = 0; const float b = shortest > 0 ? shortest : 1000 / 60.f; if (asked != want || at != b) { asked = want; at = b; pilot.screen(b, want == 1 ? 30.f : want == 2 ? 24.f : 0.f); } }
    if (cur <= 0 || r.W != askW || r.H != askH || std::fabs(r.scale - cur) > .001f || r.asked() != asked_) {      // a new size (perhaps just the one that is drawn at the moment), by the player or because the telephone was turned: what was learnt about this device still holds
        most = cur = r.scale; askW = r.W; askH = r.H; asked_ = r.asked(); low = std::min(most, std::max(gQ.least * most / std::max(.01f, gQ.scale), least()));      /* most itself may be .7 of the lines that are shown on a large screen: the floor counts from those */ pilot.most = std::max(0, int(std::ceil(std::log(most / low) / .067f - .1f))); const bool own = std::fabs(most - gQ.scale) < .01f; /* not where the player has set another size */ pilot.morePix = own && most < 1 ? int(std::ceil(-std::log(most) / .067f)) : 0; pilot.moreWork = tierNow() < 2 && !gPhone ? 3 : 0; pilot.pix = std::clamp(pilot.pix, -pilot.morePix, pilot.most); pilot.n = pilot.took = pilot.tried = 0; pilot.since = 0; ease(r, pilot.work); lower(r); }
    if (again) { again = false; ease(r, pilot.work); lower(r); }
    if (lock > 0) { const float s = clampf(std::round(most * lock * 100) / 100, .2f, std::max(1.f, most)); ease(r, 0); if (std::fabs(s - cur) > .004f) { r.rescale(s); cur = r.scale; } }
    if (gCan.timer && put - got < 4) { glBeginQuery(ELAPSED, q[put % 4]); open = true; }
}
void after(Renderer& r, double interval, double worked) {
    if (open) { glEndQuery(ELAPSED); put++; open = false; } if (!want) return;
    while (got < put) { GLuint ok = 0; glGetQueryObjectuiv(q[got % 4], GL_QUERY_RESULT_AVAILABLE, &ok); if (!ok) break; GLuint v = 0; glGetQueryObjectuiv(q[got % 4], GL_QUERY_RESULT, &v); got++; if (EM_ASM_INT({ return GLctx.getParameter(0x8FBB) ? 1 : 0; })) last = -1; else last = v ? float(v * 1e-6) : -1.f; }
    { static vec3 eye{0, 0, 0}, dir{1, 0, 0}; static float quiet = 9; const float s = std::max(1e-3f, float(interval)); quiet = length(r.lastEye - eye) > .3f * s || length(r.lastDir - dir) > .08f * s ? 0 : quiet + s; eye = r.lastEye; dir = r.lastDir; pilot.moving = quiet < .3f; }
    // what the page has left of three quarters of the time for a picture may go into pieces near by that are missing, up to 12 ms. A page that has none brings one a picture, as ever
    { static float busy = 30; const float own = std::max(0.f, float(worked * 1000) - r.tookPieces); busy = own > busy ? own : busy + (own - busy) * .1f; r.spare = lock > 0 ? 0 : clampf(.75f * pilot.due() - busy, 0, 12); }
    // more people than the tier has: only after two minutes in which half of the time for a picture was left over, on the page and, as far as that is known, on the card, and nothing had to be left out; then within a minute and a half. They are the first to go when it gets tight, before any detail does
    { static float busy = 30, idle = 0; const float s = clampf(float(interval), 0, .1f), own = float(worked * 1000), all = pilot.due(); busy += (own - busy) * std::min(1.f, s * 1.5f); const bool tight = pilot.work > 0 || pilot.pix > 0 || pilot.rung > pilot.first || busy > .72f * all || last > .72f * all, spare = !tight && busy < .55f * all && last < .55f * all;
        if (r.paused || lock > 0 || tierNow() == 0 || want < 3) idle = 0, gFolkMore = lock > 0 || r.paused ? gFolkMore : 0; else if (tight) idle = 0, gFolkMore = std::max(0.f, gFolkMore - s / 5); else if (spare) { idle += s; if (idle > 120) gFolkMore = std::min(1.f, gFolkMore + s / 90); } else idle = std::min(idle, 120.f); }
    if (r.paused || lock > 0) { pilot.n = 0; return; } if (!pilot.next(float(worked * 1000), last, float(interval * 1000))) return; ease(r, pilot.work);
    lower(r);
}
#else
static GLuint q[4]; static int put = 0, got = 0; static bool open = false; static float last = -1; static int bits = -1;
void before(Renderer& r) {
    if (!want) { if (askW < 0) { if (cur > 0 && most > 0 && r.scale == cur && cur < most) r.rescale(most); askW = 0; cur = 0; } return; }
    if (cur <= 0 || r.W != askW || r.H != askH || r.scale != cur || r.asked() != asked_) { most = cur = r.scale; askW = r.W; askH = r.H; asked_ = r.asked(); mind = {}; }      // the player, or the window, has set a new size: that is the most from now on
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
static int start = 0;      // steps down with the pixels that the page asked for (begin)
void anew(bool all) { if (all) { lock = 0; const Auto was = pilot; pilot = Auto(); pilot.most = was.most; pilot.morePix = was.morePix; pilot.moreWork = was.moreWork; pilot.beats = was.beats; pilot.beat = was.beat; pilot.first = pilot.rung = was.first; pilot.pix = std::min(start, pilot.most); again = true; return; } pilot.n = 0; pilot.took = 0; if (pilot.rung > pilot.first) pilot.rung = pilot.first, pilot.tried = 3, pilot.since = 0, pilot.wait = std::max(pilot.wait, 5.f); }
void full(Renderer& r, float share) { if (lock > 0 && !(share > 0) && want && cur > 0) { ease(r, pilot.work); lower(r); } lock = share; }
float card() { return last; }
void begin(float share) { start = pilot.pix = int(std::lround(-std::log(clampf(share, .3f, 1)) / .067f)); }      // before() takes it from there with the first picture
Look look(const Renderer& r) { return {want && most > 0 ? std::min(1.f, r.scale / most) : 1, lock > 0 ? 0 : std::max(0, pilot.work), want && !(lock > 0) ? pilot.goal() : 60, want && !(lock > 0) && pilot.rung > pilot.first, 1000 / pilot.beat}; }
#else
void begin(float) {}
void anew(bool) {}
void full(Renderer&, float) {}
float card() { return last; }
Look look(const Renderer& r) { return {want && most > 0 ? r.scale / most : 1, 0, want ? int(RATE[want]) : 60}; }
#endif
std::string status(const Renderer& r) { if (!want) return ""; char b[200];
#ifdef __EMSCRIPTEN__
    snprintf(b, sizeof b, "%d x %d pixels drawn, %.0f %% of each side%s%s", r.rw, r.rh, r.scale * 100, pilot.rung > pilot.first ? ("; an even " + std::to_string(pilot.goal()) + " pictures a second").c_str() : "", pilot.work > 0 ? "; some detail left out to keep up" : pilot.work < 0 ? "; more detail than usual, because there is time" : ""); return b;
#endif
     snprintf(b, sizeof b, "%d x %d pixels drawn, %.0f %% of each side%s", r.rw, r.rh, r.scale * 100, mind.held ? r.scale <= LEAST ? "; this view is too heavy even so" : "; the processor sets the pace here" : ""); return b; }
// A made-up GPU: `fix` ms whatever the size and `pix` ms at full size, with noise; a heavy view comes and goes. Does it settle, hold the rate, and keep still?
int test() {
    struct Case { const char* n; float fix, pix, cpu; int hz; bool timer; } C[] = {{"light view", 4, 8, 5, 60, true}, {"29 ms (split assumed), 60", 9, 20, 5, 60, true}, {"29 ms (split assumed), 40", 9, 20, 5, 40, true}, {"mostly triangles", 13, 9, 5, 60, true}, {"too heavy", 25, 20, 5, 60, true}, {"slow processor", 4, 8, 24, 60, true}, {"no timer", 9, 20, 5, 40, false}}; int bad = 0; uint32_t z = getenv("HOLDSEED") ? uint32_t(atoi(getenv("HOLDSEED"))) : 7;
    for (auto& c : C) for (int beat = 0; beat < 2; beat++) { Mind m; float s = 1, t = 0, lo = 9, hi = 0, settled = 0; int turns = 0, late = 0, n = 0; const float want_ = 1000.f / c.hz; while (t < 40000) { const float load = t > 12000 && t < 20000 ? 1.35f : 1; z = z * 1664525 + 1013904223; const float g = (c.fix + c.pix * s * s) * load * (.96f + .08f * float(z >> 16) / 65535), d = 1000 / 120.f; float w = std::max(g, c.cpu); if (beat) w = std::ceil(w / d) * d;      // beat: the screen shows 120 pictures a second and waits for its turn
            t += w; const float q = m.next(s, 1, want_, c.timer ? g : -1.f, w); const bool calm = (t > 6000 && t < 12000) || t > 30000; if (q != s) { if (calm) turns++; s = q; } if (calm) { n++; late += g > want_; lo = std::min(lo, s); hi = std::max(hi, s); settled = s; } }
        const bool can = (c.fix + c.pix * .25f) < want_ * .88f, ok = turns <= 4 && (!can || late * 20 <= n) && (c.fix + c.pix > want_ * .8f || settled == 1); bad += !ok; printf("%-26s %s  scale %.2f (%.2f to %.2f), changes while calm %d, over the time %d of %d%s%s\n", c.n, beat ? "with the screen's beat" : "free running          ", settled, lo, hi, turns, late, n, can ? "" : "  (cannot be held)", ok ? "" : "  BAD"); }
    // the browser's way: a screen of 60 beats a second, a page that works `cpu` ms and a card that takes fix + pix * share of the pixels; a step of ease takes a tenth of either. Is the goal kept, are the pixels given back, does it keep still?
    struct Dev { const char* n; float fix, pix, cpu; int goal; float least, most; bool timer; int more = 0; int start = 0; float shake = .05f, stall = 0; bool waits = false; /* the page stands in its calls until the card is done */ float lie = 0; /* ms that the clock says instead; below nought: the time of the picture */ } D[] = {{"strong", 3, 6, 4, 60, 0, 1, false}, {"card a little slow", 6, 14, 5, 60, 0, 5, false}, {"card slow", 9, 26, 6, 60, 0, 6, false}, {"card slower", 14, 40, 6, 30, 0, 6, false}, {"page slow", 3, 6, 19, 60, 0, 1, false}, {"page slower", 3, 6, 27, 30, 0, 1, false}, {"page a little slow", 3, 6, 17.5f, 60, 0, 3, false}, {"card a little slow, clock", 6, 14, 5, 60, 0, 5, true}, {"hopeless", 60, 60, 20, 30, 0, 6, false},
        {"room above", 2, 3, 4, 60, -7, -7, false, 3}, {"room above, clock", 2, 3, 4, 60, -7, -7, true, 3}, {"room for some", 5, 9, 5, 60, -7, 0, false, 3}, {"room for some, clock", 5, 6, 5, 60, -7, 0, true, 3}, {"no room, page busy", 2, 3, 13, 60, 0, 1, false, 3},
        // a strong card behind a page that works too long: every pixel stays, or comes back within five seconds, and the pace is an even 30. The second lot shakes
        {"page 27, card 9, .68", 3, 6, 27, 30, 0, 0, false, 0, 6}, {"page 27, card 9, .68, clock", 3, 6, 27, 30, 0, 0, true, 0, 6}, {"page 33, card light", 3, 9, 33, 30, 0, 0, false, 0, 0, .15f}, {"page 33, card light, clock", 3, 9, 33, 30, 0, 0, true, 0, 0, .15f}, {"page 33, light, .55", 3, 9, 33, 30, 0, 0, false, 0, 9, .15f},
        {"browser's other half slow", 28, 1, 6, 30, 0, 1, false, 0, 6}, {"page and card slow", 8, 24, 15, 60, 0, 6, false}, {"page and card slow, clock", 8, 24, 15, 60, 0, 6, true}, {"card slow, clock", 9, 26, 6, 60, 0, 6, true}, {"card slower, clock", 14, 40, 6, 30, 0, 6, true}, {"calls that wait", 9, 26, 6, 60, 0, 6, false, 0, 0, .05f, 0, true}, {"calls that wait, 30", 14, 40, 6, 30, 0, 6, false, 0, 0, .05f, 0, true}, {"page 60", 5, 10, 60, 30, 0, 0, false, 0, 6},
        // clocks that lie: 90 ms whatever is drawn, or the whole time from picture to picture
        {"clock says 90, page 27", 3, 6, 27, 30, 0, 0, true, 0, 6, .05f, 0, false, 90}, {"clock says 90, light", 3, 6, 9, 60, 0, 0, true, 0, 6, .05f, 0, false, 90}, {"clock counts waiting", 3, 6, 27, 30, 0, 0, true, 0, 0, .05f, 0, false, -1}, {"clock says 90, card slow", 9, 26, 6, 60, 0, 6, true, 0, 0, .05f, 0, false, 90},
        // the world is still being put together for three seconds: ten seconds later nothing of that is left
        {"first seconds held up", 3, 6, 8, 60, 0, 0, false, 0, 0, .05f, 3000}, {"first seconds, clock", 3, 6, 8, 60, 0, 0, true, 0, 0, .05f, 3000}, {"first seconds, card slow", 6, 14, 5, 60, 0, 5, false, 0, 0, .05f, 3000}};
    for (auto& d : D) { Auto a; a.pix = d.start; a.most = std::max(6, d.start); if (d.more) a.morePix = 7, a.moreWork = d.more; const bool full = !d.most && (d.cpu > 20 || d.stall > 0); float soon = -1; const float by = d.stall > 0 ? d.stall + 10000 : d.cpu > 40 ? 9000 : 5000; int all = 0, of = 0; float t = 0, late = 0, n = 0, pix = 0; int turns = 0; while (t < 240000) { z = z * 1664525 + 1013904223; const float ease = 1 - .1f * float(a.work), noise = 1 - d.shake + 2 * d.shake * float(z >> 16) / 65535, share = std::exp(-.134f * float(a.pix)), g = (d.fix + d.pix * share) * ease * noise, c = d.cpu * ease * noise, beat = 1000 / 60.f; float w = std::ceil(std::max(t < d.stall ? 70 * noise : g, c) / beat) * beat; if (a.rung) w = std::max(w, 2 * beat); t += w;
            const bool turn = a.next(d.waits ? std::max(c, g) : c, d.timer ? d.lie > 0 ? d.lie : d.lie < 0 ? w : g : -1.f, w); if (a.goal() != d.goal || a.pix > 0) soon = -1; else if (soon < 0) soon = t; if (t > by) of++, all += a.pix > 0; if (t > 120000) { turns += turn; n++; late += w > 1300.f / float(d.goal); pix += float(a.pix); } }
        const bool can = strcmp(d.n, "hopeless") && strcmp(d.n, "page 60"), ok = (!full || (!all && soon >= 0 && soon < by)) && turns <= 6 && (!can || (a.goal() == d.goal && late < n * .03f)) && pix / n <= d.most + .5f && pix / n >= d.least - .5f; bad += !ok; printf("%-26s browser: goal %d, pixels %d steps down, work %d; in the last two minutes %d changes, %.1f %% late; pixels down for %.0f %% of the time after %.0f s%s\n", d.n, a.goal(), a.pix, a.work, turns, 100 * late / n, 100.f * float(all) / float(of), by * .001f, ok ? "" : "  BAD"); }
    // a minute of flight and ten seconds of rest, five times over, without a clock in the card. rest: what the browser's other half needs for a picture that stands, fly and wob: on the way; the way has jams of a second or less. Whatever can be shown at rest has all its pixels before the ten seconds are over
    struct Way { const char* n; float rest, fly, wob, fix, pix; bool full; float go = 60, stay = 10; } way[] = {{"other half 22 to 46", 22, 34, 12, 3, 6, true}, {"other half 12 to 44", 12, 30, 14, 3, 6, true}, {"only jams", 10, 12, 3, 3, 6, true}, {"card 5 + 8", 6, 10, 3, 5, 8, true}, {"card 14 + 40", 8, 14, 4, 14, 40, false}, {"card 9 + 26, short stops", 6, 8, 2, 9, 26, false, 5, 1.1f}, {"card 14 + 40, short stops", 6, 8, 2, 14, 40, false, 5, 1.8f}};
    for (auto& d : way) { Auto a; a.most = 5; float t = 0, jam = 0, next = 3000; int ups = 0, short_ = 0; const float round = (d.go + d.stay) * 1000; while (t < 350000) { auto rnd = [&] { z = z * 1664525 + 1013904223; return float(z >> 16) / 65535; }; const float at = std::fmod(t, round); a.moving = at < d.go * 1000 + 300; float o = at < d.go * 1000 ? d.fly + d.wob * std::sin(t / 3100) : d.rest; if (at < d.go * 1000 && t > next) jam = t + 200 + 800 * rnd(), next = jam + 3000 + 9000 * rnd(); if (t < jam) o += 40; o *= (.92f + .16f * rnd()) * (1 - .07f * float(std::max(0, a.work))); const float g = (d.fix + d.pix * std::exp(-.134f * float(a.pix))) * (.95f + .1f * rnd()); float w = std::ceil(std::max(o, g) / 8.333f) * 8.333f; if (a.rung) w = std::max(w, 33.33f); t += w; const int was = a.pix; a.next(5 + 2 * rnd(), -1, w); ups += a.pix < was; short_ += at + w >= round && a.pix > 0; }
        const bool ok = d.full ? !short_ : ups <= 12; bad += !ok; printf("%-26s flight: %d of %d rests ended with fewer pixels, %d times pixels came back%s\n", d.n, short_, int(350000 / round), ups, ok ? "" : "  BAD"); }
    // the same kinds of device before screens of other beats: whole beats between the pictures, never so many as to fall below 30, as quick as they can with every pixel, and no detail left out where an even 40 or more would do
    struct Pair { const char* n; float fix, pix, cpu; bool timer; int more; }; for (float hz : {50.f, 60.f, 75.f, 90.f, 100.f, 120.f, 144.f, 165.f, 240.f}) for (const Pair& d : {Pair{"strong", 1, 2, 2.5f, false, 0}, {"strong, clock", 1, 2, 2.5f, true, 0}, {"strong, more to give", 1, 1.5f, 2.5f, false, 3}, {"middle", 5, 7, 6, false, 0}, {"page 18", 3, 6, 18, false, 0}, {"page 18, clock", 3, 6, 18, true, 0}, {"other half 22", 21.5f, .5f, 5, false, 0}, {"card slow", 14, 40, 6, false, 0}, {"page 26", 3, 6, 26, false, 0}}) {
        Auto a; a.most = 6; a.screen(1000 / hz, 0); if (d.more) a.morePix = 7, a.moreWork = d.more; float t = 0, sum = 0; int turns = 0, n = 0, late = 0; long pix = 0, work = 0; while (t < 240000) { z = z * 1664525 + 1013904223; const float ease = 1 - .1f * float(a.work), noise = .95f + .1f * float(z >> 16) / 65535, g = (d.fix + d.pix * std::exp(-.134f * float(a.pix))) * ease * noise, c = d.cpu * ease * noise; const float due = a.due(), w = std::max(due, std::ceil(std::max(g, c) / a.beat) * a.beat); t += w; const bool turn = a.next(c, d.timer ? g : -1.f, w); if (t > 120000) turns += turn, n++, sum += w, late += w > due + .6f * a.beat, pix += a.pix, work += a.work; }
        const float fps = 1000 * float(n) / sum, least = hz < 60 ? hz / 2 : 30; const bool ok = turns <= (hz > 200 ? 16 : 8) && late < n * .07f && fps > least - 1.5f && !(d.n[0] == 's' && (pix > 0 || work > 0)); bad += !ok; printf("%3.0f a second, %-22s %5.1f pictures a second, pixels %.1f steps down, work %.1f, %d changes in two minutes, %.1f %% late%s\n", hz, d.n, fps, float(pix) / float(n), float(work) / float(n), turns, 100.f * float(late) / float(n), ok ? "" : "  BAD"); }
    // the beat, out of the turns that a screen gives: quiet, with every third or most turns missed, and from one screen to another
    for (float hz : {50.f, 60.f, 75.f, 100.f, 120.f, 144.f, 165.f, 240.f}) for (int kind = 0; kind < 3; kind++) { shortest = 0; turns_ = 0; double t = 1000 + hz; for (int k = 0; k < 3000; k++) { z = z * 1664525 + 1013904223; const float u = float(z >> 16) / 65535; const int by = kind == 0 ? 1 : kind == 1 ? 1 + (u > .66f) : 1 + (u > .4f) + (u > .7f); t += by / hz; z = z * 1664525 + 1013904223; beat(t + (float(z >> 16) / 65535 - .5f) * .0004, 3); } const bool ok = std::fabs(shortest * hz * .001f - 1) < .02f; bad += !ok; if (!ok) printf("a screen of %.0f, kind %d, seems to have %.1f  BAD\n", hz, kind, 1000 / shortest); }
    { shortest = 0; turns_ = 0; double t = 5000; for (int k = 0; k < 600; k++) beat(t += 1 / 120., 3); const float a = shortest; for (int k = 0; k < 2400; k++) beat(t += 1 / 60., 3); const float b = shortest; for (int k = 0; k < 200; k++) beat(t += 1 / 120., 3); const bool ok = a < 8.5f && b > 16 && shortest < 8.5f; bad += !ok; printf("another screen: %.1f, %.1f, %.1f ms%s\n", a, b, shortest, ok ? "" : "  BAD"); }
    // a page that works longer than a beat for a minute, before screens of 60 and 120, and clocks that tell whole milliseconds: the beat stays what it was; then from one screen to a slower one with such a clock
    for (int whole = 0; whole < 2; whole++) for (float hz : {60.f, 120.f}) for (float page : {10.f, 20.f, 31.f, 38.f}) { shortest = 0; turns_ = 0; double t = 7000; const auto tell = [&](double x) { return whole ? std::floor(x * 1000) * .001 : x; }; for (int k = 0; k < 300; k++) beat(tell(t += 1 / hz), 3); for (double end = t + 60; t < end;) beat(tell(t += std::ceil(page * .001 * hz) / hz), page); const bool ok = std::fabs(shortest * hz * .001f - 1) < .02f; bad += !ok; if (!ok) printf("a page of %.0f ms at %.0f a second%s: %.1f ms  BAD\n", page, hz, whole ? ", whole ms" : "", shortest); }
    for (float from : {144.f, 165.f, 240.f, 120.f}) for (float to : {120.f, 100.f, 75.f, 60.f}) if (to < from) { shortest = 0; turns_ = 0; double t = 9000; for (int k = 0; k < 600; k++) beat(std::floor((t += 1 / from) * 1000) * .001, 2); for (double end = t + 45; t < end;) beat(std::floor((t += 1 / to) * 1000) * .001, 2); const bool ok = std::fabs(shortest * to * .001f - 1) < .02f; bad += !ok; if (!ok) printf("from %.0f to %.0f: %.1f ms  BAD\n", from, to, shortest); }
    shortest = 0; turns_ = 0;
    { Auto a; for (int k = 0; k < 900; k++) a.next(6, k >= 302 && k < 304 ? 150.f : 12.f, k >= 300 && k < 302 ? 150.f : 16.7f); const bool ok = a.liar <= 0; bad += !ok; printf("one hitch, told late: the clock is still believed%s\n", ok ? "" : "  BAD"); }
    printf(bad ? "hold test: %d BAD\n" : "hold test passed\n", bad); return bad != 0;
}
}
