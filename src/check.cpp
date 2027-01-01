#include "check.h"
#include "hold.h"
#include "meter.h"
#include "moment.h"
#include "ownhead.h"
#include "people.h"
#include "person.h"
#include "player.h"
#include "quality.h"
#include "render.h"
#include "stb_image_write.h"
#include "warm.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <filesystem>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
#define EMSCRIPTEN_KEEPALIVE
#endif
void trafficStep(World& w, float dt, vec3 eye, bool walker);
namespace check {
// Slow where much is to be seen, quickly from one place to the next. Yaw and pitch in degrees; place: 0 on the way.
struct Key { float t, x, y, yaw, pitch; int place; };
static const Key K[] = {{0, 31, 14, 62, 6, 1}, {6, 32.4f, 28.5f, -12, 6, 1}, {7.5f, 40.3f, 10, -75, -1, 0}, {9.1f, 40, -16, -112, -2, 0}, {10, 30, -27, -128, -2, 0}, {10.9f, 24.6f, -41, -112, -2, 0}, {11.7f, 17, -55, -112, -2, 0}, {12.7f, 13, -74, -160, -1, 0}, {13.7f, 9, -86, -226, 2, 2}, {19.7f, -7, -80, -272, 6, 2},
    {22.4f, -10, -106, -400, 0, 0}, {23.2f, -12, -114, -424, 0, 3}, {29.2f, -15, -134, -440, 2, 3}, {31.9f, -52, -104.8f, -536, -1, 0}, {35, -125, -104.8f, -548, -1, 0}, {36.3f, -140, -99, -556, 0, 4}, {42, -156, -112, -618, 4, 4}};
static const char* const NAME[] = {"the whole way", "Avery Hall", "Low Plaza", "South Lawn", "Broadway"}; static const int NK = int(sizeof K / sizeof *K), PLACES = 4, EACH = 12; static const float LONG = K[NK - 1].t, STEP = .25f, OVER = 2.2f /* the camera over the ground, as it is behind a walker */;
static int placeAt(float t) { int k = 0; while (k + 2 < NK && K[k + 1].t <= t) k++; return K[k].place == K[k + 1].place ? K[k].place : 0; }
static int nearest(float t) { static const float MID[PLACES - 1] = {10, 21, 32.5f}; int k = 0; while (k < PLACES - 1 && t > MID[k]) k++; return k; }      // whose dozen is there: they change while the camera is between two places
// Smooth, and never beyond the keys (Fritsch and Carlson): a camera that swings out stands in a wall
static float along(float t, float Key::* v) {
    int k = 0; while (k + 2 < NK && K[k + 1].t <= t) k++; auto slope = [&](int i) { return (K[i + 1].*v - K[i].*v) / (K[i + 1].t - K[i].t); }; auto tan = [&](int i) { if (!i || i == NK - 1) return 0.f; const float a = slope(i - 1), b = slope(i); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
    const float h = K[k + 1].t - K[k].t, u = clampf((t - K[k].t) / h, 0, 1), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * K[k].*v + (u3 - 2 * u2 + u) * h * tan(k) + (3 * u2 - 2 * u3) * K[k + 1].*v + (u3 - u2) * h * tan(k + 1);
}
struct Walk { vec3 at; float yaw = 0, pace = 1.3f, phase = 0; uint32_t id = 0; Bones was; bool any = false; };
static bool walking = false, fresh = false, quit = false, done = false, away = false /* the walker is on the way, not where the player left it */; static float now = 0; static std::vector<float> high /* the camera over the sea, every STEP seconds of the way */; static Walk folk[PLACES][EACH]; static struct { float x, y, yaw; } back; static double last = -1; static int skip = 0; static double ownSum = 0; static int ownTimes = 0;
// Players' own heads: behind the way, if a file of one is there (heads()), the camera stands before twenty people on Low Plaza, of whom none, eight and all wear it. It counts for itself, not for the whole way
static const int SETS = 3, CROWD = 20, WEAR[SETS] = {0, 8, 20}; static const char* const HEADS[SETS] = {"20 people near by", "8 of them with their own heads", "All with their own heads"}; static const float STAND = 10, SETTLE = 6 /* heads come one after the other; that is not counted */; static std::vector<uint8_t> head_; static int worn = 0;
static bool also() { return !head_.empty() && own::there(); } static float all() { return LONG + (also() ? SETS * STAND : 0); } static int set(float t) { return t < LONG ? -1 : std::min(SETS - 1, int((t - LONG) / STAND)); } static void unwear() { for (int k = 0; k < worn; k++) own::drop(k); worn = 0; }
struct Row { std::vector<float> ms; double lines = 0; int least = 0; }; static Row row[PLACES + 1 + SETS];
static Camera camera(float t, float fov) { Camera c; c.yaw = along(t, &Key::yaw) * PI / 180; c.pitch = along(t, &Key::pitch) * PI / 180; c.fov = fov; const float f = clampf(t / STEP, 0, float(high.size() - 1)); const size_t i = std::min(size_t(f), high.size() - 2); c.p = {along(t, &Key::x), along(t, &Key::y), mixf(high[i], high[i + 1], f - float(i))}; return c; }
static void begin(Player& me) {
    const World& w = *me.w; const bool solid = !me.col.empty(); std::vector<float> g; for (float t = 0; t <= LONG + STEP; t += STEP) g.push_back(w.groundZ(along(t, &Key::x), along(t, &Key::y)));
    high.assign(g.size(), 0); for (int i = 0, n = int(g.size()); i < n; i++) { float a = 0, s = 0; for (int k = -5; k <= 5; k++) { const float q = 6.f - std::abs(float(k)); a += q * g[size_t(std::clamp(i + k, 0, n - 1))]; s += q; } high[size_t(i)] = std::max(a / s, g[size_t(i)] - .9f) + OVER; }      // steps are gone up and down as if they were a slope
    for (int p = 0; p < PLACES; p++) {      // in front of the camera, each on eleven metres of free ground; the same ones every time
        float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == p + 1) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); Rng r(911 + uint64_t(p));
        for (int i = 0; i < EACH; i++) { Walk& f = folk[p][i]; f = {}; f.id = uint32_t(2000 + p * EACH + i);
            for (int tries = 0; tries < 60; tries++) {
                const Camera c = camera(mixf(t0, t1, r.f()), 62); const float d = 4 + 20 * r.f() * r.f(), s = (r.f() - .5f) * (3 + d); const vec3 h{std::cos(c.yaw), std::sin(c.yaw), 0}; f.at = c.p + h * d + vec3{h.y, -h.x, 0} * s; f.yaw = c.yaw + (r.f() < .5f ? 0 : PI) + (r.f() - .5f) * 1.4f; f.pace = r.range(1.1f, 1.5f); f.phase = r.f(); f.at.z = w.groundZ(f.at.x, f.at.y);
                bool free = true; const vec3 to{std::cos(f.yaw), std::sin(f.yaw), 0}; float was = f.at.z; for (int k = -5; k <= 5 && free; k++) { vec3 q = f.at + to * (float(k) * 1.1f); q.z = w.groundZ(q.x, q.y); free = std::fabs(q.z - was) < .35f || k == -5; was = q.z; if (free && solid) free = me.openAt(q) && (k == 5 || (!me.col.occluded(q + vec3{0, 0, .7f}, to, 1.1f) && !me.col.occluded(q + vec3{0, 0, .3f}, to, 1.1f) /* hedges */)); }
                for (int j = 0; j < i && free; j++) free = length(folk[p][j].at - f.at) > 1.6f; if (free) break; } } }
    for (auto& q : row) q = {}; now = 0; last = -1; skip = 3; ownSum = ownTimes = 0; fresh = quit = done = false; walking = true;      // the first pictures after a jump make much anew
}
static void dozen(Player& me, Renderer& r, float dt) {
    const int p = nearest(now); float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == p + 1) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); const Moment m = momentShown(); const float warm = People::warmth(m); r.people.clear();
    for (auto& f : folk[p]) {
        PersonDraw d; const vec3 h{std::cos(f.yaw), std::sin(f.yaw), 0}; auto at = [&](float t) { vec3 q = f.at + h * (f.pace * (t - (t0 + t1) / 2)); q.z = me.w->groundZ(q.x, q.y); return q; }; dress(d, f.id, warm, m.weather == W_RAIN || m.weather == W_POUR || m.weather == W_STORM); PersonIn in; const float step = std::max(.6f, personStep(f.id)); in.speed = f.pace / step; in.time = now; in.build = d.build; const float s = f.phase + f.pace * now / (step * personStride(in.speed)); in.phase = s - std::floor(s); in.laden = d.tote;
        personPose(in, d.now); if (d.tote) personTote(d.now, d.build); d.before = f.any ? f.was : d.now; f.was = d.now; f.any = true; d.at = at(now); d.at0 = at(now - dt); d.yaw = d.yaw0 = f.yaw; r.people.push_back(d);
    }
}
static Camera onPlaza(const World& w, float fov) { Camera c; c.p = {0, -100, w.groundZ(0, -100) + 1.62f}; c.yaw = PI / 2; c.pitch = 0; c.fov = fov; return c; }
static void crowd(Player& me, Renderer& r, float dt, int n) {      // four rows that look at the camera, from 1.6 to 5.5 metres off; a head a picture is handed over
    const Moment m = momentShown(); const float warm = People::warmth(m); r.people.clear(); while (worn < n) { own::give(worn, head_.data(), head_.size()); worn++; if (!r.headsNow) break; }
    for (int i = 0; i < CROWD; i++) { const int line = i < 3 ? 0 : i < 8 ? 1 : i < 14 ? 2 : 3, first[4] = {0, 3, 8, 14}, many[4] = {3, 5, 6, 6}; PersonDraw d; dress(d, uint32_t(2900 + i), warm, false); PersonIn in; in.clip = personClip("idle"); in.phase = in.time = now + float(i) * 1.7f; in.build = d.build; personPose(in, d.now); d.before = d.now;
        const float out = 1.6f + 1.3f * float(line); d.at = {(float(i - first[line]) - float(many[line] - 1) / 2) * (.72f + .10f * float(line)) + (line & 1 ? .15f : -.1f), -100 + out, 0}; d.at.z = me.w->groundZ(d.at.x, d.at.y); d.at0 = d.at; d.yaw = d.yaw0 = -PI / 2 - d.at.x * .12f; if (i < worn) { d.head = i + 1; if (const vec3* t = own::tones(i)) d.skin = own::arms(d.build, t[5]), d.hairC = t[1], d.photo = -1; } r.people.push_back(d); }
}
bool on() { return walking; }
static void stop(Player& me, Renderer& r) { unwear(); walking = away = false; me.teleport(back.x, back.y, back.yaw); r.people.clear(); r.forget(); }
void step(Player& me, Camera& aim, Camera& shown, Renderer& r, float dt) {
    static float fov = 62; if (fresh) { if (!away) back = {me.s.feet.x, me.s.feet.y, me.s.view * 180 / PI}; away = true; fov = me.set.fov; begin(me); r.forget(); dt = 0; }
    now += dt; if (quit || now >= all()) { done = !quit; stop(me, r); return; }
    if (const int k = set(now); k >= 0) { shown = onPlaza(*me.w, fov); aim = shown; me.teleport(shown.p.x, shown.p.y, 90); crowd(me, r, dt, WEAR[k]); return; }
    shown = camera(now, fov); aim = shown; if (static float then = 0; now - then > .5f || now < then) { then = now; int own = 0, all = 0; r.inOwnForm(shown.p, 10, own, all); if (all) ownSum += double(own) / all, ownTimes++; }      // twice a second
    me.teleport(shown.p.x, shown.p.y, shown.yaw * 180 / PI); dozen(me, r, dt);      // the walker comes along, so that cars, birds and sounds go by where the camera is
}
static float numbers[14];
static float share(std::vector<float>& v, float k);
// What holds a device up: at each place what the page itself worked and what the card needed, first on the way, then with nothing left out and every pixel (full), at last at the slowest place with a quarter of the pixels:
// if that is no quicker the pixels are not what is slow, and that can be told without a clock in the card.
struct Work { std::vector<float> ms; double page = 0, card = 0, lines = 0, draws = 0, tris = 0; int n = 0, timed = 0, left = 0, goal = 60; };
static const float READY = 4 /* seconds at most until nothing is made anew any more after the jump */, HOLD = 2, FEW = .5f; static Work onWay[PLACES + 1], atFull[PLACES + 1] /* 0: with few pixels */; static int part = -1 /* the places, then the one with few pixels */, slowest = 1; static float in = 0, from = -1 /* when the two seconds began */; static bool measured = false; static double before = -1;
static void add(Work& k, const Renderer& r, double worked, double d) { const hold::Look h = hold::look(r); const float c = hold::card(); if (d > 0) k.ms.push_back(float(d * 1000)); k.page += worked * 1000; if (c >= 0) k.card += c, k.timed++; k.lines += h.share; k.left = std::max(k.left, h.work); k.goal = k.n ? std::min(k.goal, h.goal) : h.goal; k.draws += numbers[10]; k.tris += numbers[9]; k.n++; }
// Before the way: the camera stands at its first place until what is only made once after a jump has been made (pieces near by, the inside of the house, programs): every picture of the last second about as quick as the others. `most` seconds at the longest
static int cost = -1 /* the place whose passes are being timed, see below */; static float settling = -1, most_ = 0; static std::vector<float> lately; static void settled(double worked) { if (settling < 0 && part < 0 && cost < 0) return; lately.push_back(float(worked * 1000)); if (lately.size() > 40) lately.erase(lately.begin()); }
static void mine(const Renderer& r, double worked) {
    settled(worked); const double t = nowSeconds(), d = before > 0 ? t - before : 0; before = t; if (d <= 0 || d > 2) return;
    if (part >= 0) { if (from >= 0 && in > from) add(atFull[part < PLACES ? part + 1 : 0], r, worked, d); return; } if (!walking || skip > 0 || now >= LONG) return; for (int p : {0, placeAt(now)}) { add(onWay[p], r, worked, 0); if (!placeAt(now)) break; }
}
// What each pass costs, without a clock in the card: at each place the picture is drawn whole, then without one pass after the other, and after each the page waits until the card has finished. The difference is what the pass costs beside the others; page and card do not work at the same time
// here, so these are no pictures a second. In rounds, so that a card that gets warm or quicker in between does it to all alike; the first picture of each does not count.
static const struct { int skip; const char* name; } WITHOUT[] = {{0, "all"}, {SKIP_SHADOWS, "shadows"}, {SKIP_STATIC, "still"}, {SKIP_INST, "things"}, {SKIP_GRASS, "grass"}, {SKIP_AO, "shade"}, {SKIP_SSR, "reflections"}, {0, "again"} /* whole once more, in the middle: how far two equal ones are apart is how far the others can be trusted */, {SKIP_LIGHT, "light"}, {SKIP_MIRROR, "panes"}, {SKIP_GLASS, "glass"}, {SKIP_TAA, "smoothing"}, {SKIP_POST, "camera"}, {-1, "depth"} /* the near depth laid down first, or not: the other way than usual */, {-2, "quarter"} /* a quarter of the pixels */};
static const int WAYS = int(sizeof WITHOUT / sizeof *WITHOUT), ROUNDS = 4; static const float LONGEST = 5 /* seconds at a place */; static std::vector<float> took[PLACES][WAYS]; static int way = 0, picture = 0, round_ = 0, usual = -1 /* not yet known */; static float at = 0; static bool costed = false, fewNow = false;
static void costEnd(Renderer& r) { gMeter.skip = 0; if (usual >= 0) r.early = usual; usual = -1; cost = -1; fewNow = false; }
static void costNote(Renderer& r, double worked) {
    if (cost < 0 || from < 0) return; const double t = nowSeconds();
#ifdef __EMSCRIPTEN__
    webDone();
#else
    glFinish();
#endif
    const double all = worked + nowSeconds() - t; at += float(all); if (picture++) took[cost][way].push_back(float(all * 1000)); if (picture < 3) return; picture = 0; const bool last = round_ + 1 >= ROUNDS || at > LONGEST;
    do way++; while (way < WAYS && WITHOUT[way].skip == -2 && !last); if (way == WAYS) { way = 0; if (last) { cost++; round_ = 0; in = -1; at = 0; if (cost == PLACES) cost = -2; } else round_++; }
    gMeter.skip = cost < 0 ? 0 : std::max(0, WITHOUT[way].skip); r.early = cost >= 0 && WITHOUT[way].skip == -1 ? !usual : usual; const bool few = cost >= 0 && WITHOUT[way].skip == -2; if (few != fewNow) fewNow = few, hold::full(r, few ? FEW : 1); }
bool busy() { return part >= 0 || settling >= 0 || cost >= 0; }
static bool quiet(const Renderer& r, float t, float most) { static size_t held = 0; static float since = 0; const size_t b = r.piecesHeld(); if (b != held) held = b, since = t; since = std::min(since, t); if (t > most) return true; if (t < .8f || t - since < .5f || warmLeft() || lately.size() < 40) return false; std::vector<float> v = lately; const float mid = share(v, .5f), top = *std::max_element(v.begin(), v.end()); return top < mid * 1.6f + 4; }
static void end(Player& me, Renderer& r) { part = -1; away = false; hold::full(r, 0); me.teleport(back.x, back.y, back.yaw); r.people.clear(); r.forget(); }
bool full(Player& me, Camera& aim, Camera& shown, Renderer& r, float dt) {
    if (settling >= 0 && !walking) { if (cost != -1) costEnd(r), hold::full(r, 0); /* somebody hid the page in the third round: nothing of it may stay in the walk that begins anew */ if (!settling) { if (!away) back = {me.s.feet.x, me.s.feet.y, me.s.view * 180 / PI}; away = true; part = -1; hold::anew(true); begin(me); walking = false; r.forget(); lately.clear(); dt = 0; } settling += std::max(dt, 1e-4f); now = 0; shown = camera(0, me.set.fov); aim = shown; me.teleport(shown.p.x, shown.p.y, shown.yaw * 180 / PI); dozen(me, r, dt); if (quiet(r, settling, most_)) settling = -1, hold::anew(true); return true; }
    if (cost != -1 && !walking) {
        if (cost < 0) { costed = cost == -2; costEnd(r); end(me, r); return false; } if (in < 0) { if (!cost) usual = r.early; in = 0; from = -1; lately.clear(); r.forget(); hold::full(r, 1); } else in += dt; if (from < 0 && quiet(r, in, READY)) from = in, picture = 0;
        float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == cost + 1) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); now = (t0 + t1) / 2 + .3f * (float(round_) - 1.5f) + .02f * float(picture);      // the same views for every way of a round, else the difference would be that of the views
        shown = camera(now, me.set.fov); aim = shown; me.teleport(shown.p.x, shown.p.y, shown.yaw * 180 / PI); dozen(me, r, dt); return true; }
    if (part < 0 || walking) return false; if (in < 0) { in = 0; from = -1; lately.clear(); r.forget(); hold::full(r, part < PLACES ? 1 : FEW); } else in += dt; if (from < 0 && quiet(r, in, READY)) from = in; if (from >= 0 && in > from + HOLD) {
        if (++part == PLACES) { float most = 0; for (int k = 1; k <= PLACES; k++) { double s = 0; for (float x : atFull[k].ms) s += x; if (const float a = float(s / double(std::max<size_t>(1, atFull[k].ms.size()))); a > most) most = a, slowest = k; } }
        if (part > PLACES) { end(me, r); measured = true; return false; } in = 0; from = -1; lately.clear(); r.forget(); hold::full(r, part < PLACES ? 1 : FEW); }
    const int p = part < PLACES ? part + 1 : slowest; float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == p) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); now = (t0 + t1) / 2 + clampf(from < 0 ? 0 : in - from, 0, HOLD) - HOLD / 2;      // two seconds from the middle of the place, as on the way
    shown = camera(now, me.set.fov); aim = shown; me.teleport(shown.p.x, shown.p.y, shown.yaw * 180 / PI); dozen(me, r, dt); return true;
}
void note(Renderer& r, double worked) {
    const hold::Look h = hold::look(r); { static uint32_t n = 0; float* o = numbers; for (float v : {float(++n & 0xffffff), float(tierNow()), float(r.W), float(r.H), float(r.rw), float(r.rh), h.share, float(h.work), float(h.goal), float(gMeter.tris), float(gMeter.draws), float(worked * 1000), h.slower ? 1.f : 0.f, h.hz}) *o++ = v; if (!gMeter.on) gMeter.tris = gMeter.draws = 0; }
    mine(r, worked); costNote(r, worked);
    if (!walking) return; const double t = nowSeconds(), d = last > 0 ? t - last : 0; last = t; if (skip > 0) { skip--; return; } if (d <= 0 || d > 2) return;      // longer than that: the page was hidden
    const int left = h.work + (h.slower ? 4 : 0), s = set(now); if (s >= 0) { if (now - LONG - float(s) * STAND < SETTLE) return; Row& q = row[PLACES + 1 + s]; q.ms.push_back(float(d * 1000)); q.lines += h.share; q.least = std::max(q.least, left); return; }
    const int p = placeAt(now); for (int k : {0, p}) { Row& q = row[k]; q.ms.push_back(float(d * 1000)); q.lines += h.share; q.least = std::max(q.least, left); if (!p) break; }
}
static float share(std::vector<float>& v, float k) { if (v.empty()) return 0; const size_t n = std::min(v.size() - 1, size_t(k * float(v.size()))); std::nth_element(v.begin(), v.begin() + long(n), v.end()); return v[n]; }
void heads(const uint8_t* f, size_t n) { if (!walking) head_.assign(f, f + n), own::there(); /* what they need is fetched now */ }
int run(Player& me, Renderer& r, World& w, const std::string& dir, float each) {
    struct Sum { double tris = 0, draws = 0, ms = 0; long mostT = 0, mostD = 0; double mostMs = 0; int n = 0; } sum[PLACES + 1]; back = {0, -98, 90}; if (!r.frameNo) r.setPreset(0); begin(me); r.forget(); r.accum = -1; int hits = 0, still = 0; const float dt = 1 / 30.f; FILE* o = fopen((dir + "/check.csv").c_str(), "wb"); if (o) fprintf(o, "seconds,x,y,z,yaw,place,triangles,draws,ms\n");
    for (float t = 0; t < LONG; t += each) {
        const int p = placeAt(t); Camera c; /* PICTURES=16: so many more before these, for a look at what comes together from picture to picture */ static const int EXTRA = getenv("PICTURES") ? atoi(getenv("PICTURES")) : 0; for (int f = -EXTRA; f < 5; f++) {      // four in a row, for some shadows are only drawn in every second one; the fifth is timed
            now = clampf(t + float(f) * dt, 0, LONG); c = camera(now, 62); if (f == -EXTRA && t > 0) r.forget(); for (int k = 0; k < 50 && !r.stepNearby(c, 1000); k++) {}      /* all that stands near by, before the picture: here so few are drawn that one piece in each would never bring the trees */ trafficStep(w, dt, c.p, false); dozen(me, r, dt); gMeter.tris = gMeter.draws = 0; gMeter.cull = 0; gMeter.on = f == 4; r.frame(c, dt, 0); gMeter.on = false; if (f <= 0) continue;
            for (int k : {0, p}) { Sum& s = sum[k]; if (f < 4) { s.tris += double(gMeter.tris); s.draws += double(gMeter.draws); s.mostT = std::max(s.mostT, gMeter.tris); s.mostD = std::max(s.mostD, gMeter.draws); s.n++; } else { s.ms += gMeter.cull * 1000; s.mostMs = std::max(s.mostMs, gMeter.cull * 1000); } if (!p) break; }
            if (o && f == 3) fprintf(o, "%.2f,%.1f,%.1f,%.1f,%.0f,%s,%ld,%ld,", t, c.p.x, c.p.y, c.p.z, std::fmod(c.yaw * 180 / PI, 360.f), p ? NAME[p] : "on the way", gMeter.tris, gMeter.draws); if (o && f == 4) fprintf(o, "%.2f\n", gMeter.cull * 1000); }
        if (!me.col.empty()) { const Camera n = camera(std::min(LONG, t + each), 62); const vec3 d = n.p - c.p; const float L = length(d); if (L > .01f && me.col.occluded(c.p, d * (1 / L), L + .3f)) { fprintf(stderr, "check: something is in the way after %.1f s, at %.1f %.1f\n", t, c.p.x, c.p.y); hits++; } }
        if (t >= float(still) * 3) { std::vector<uint8_t> px; char n[40]; snprintf(n, sizeof n, "/check_%02d.jpg", int(t + .5f)); still++; if (r.capture(px)) stbi_write_jpg((dir + n).c_str(), r.W, r.H, 3, px.data(), 92); }
    }
    if (also()) { r.headsNow = true; const Camera c = onPlaza(w, 62); printf("own heads, %zu KB each\n%-32s %18s %8s %14s %12s\n", head_.size() / 1024, "", "thousand triangles", "draws", "ms a picture", "MB on card"); for (int k = 0; k < SETS; k++) { r.forget(); std::vector<float> ms; const double end = nowSeconds() + 240; size_t held = 1; for (int f = 0, still_ = 0; still_ < 9 && nowSeconds() < end; f++) { now = LONG + float(f) * dt; crowd(me, r, dt, WEAR[k]); bool there = worn >= WEAR[k]; for (int q = 0; q < worn; q++) there = there && own::ready(q); const size_t bytes = r.headsBytes(); there = there && bytes == held; held = bytes; still_ = there && f > 12 ? still_ + 1 : 0; gMeter.tris = gMeter.draws = 0; glFinish(); const double t0 = nowSeconds(); r.frame(c, dt, 0); glFinish(); if (still_ > 1) ms.push_back(float((nowSeconds() - t0) * 1000)); }
            printf("%-32s %18.0f %8ld %14.1f %12.1f\n", HEADS[k], double(gMeter.tris) / 1000, gMeter.draws, share(ms, .5f), double(r.headsBytes()) / 1048576); std::vector<uint8_t> px; char n[40]; snprintf(n, sizeof n, "/heads_%02d.jpg", WEAR[k]); if (r.capture(px)) stbi_write_jpg((dir + n).c_str(), r.W, r.H, 3, px.data(), 92); } unwear(); r.headsNow = false; }
    if (o) fclose(o); printf("%s\n%-15s %28s %20s %22s\n", tierOf(tierNow()).name, "", "thousand triangles, most", "draws, most", "ms for the lists, most"); for (int k = 0; k <= PLACES; k++) { const Sum& s = sum[k]; const double n = std::max(1, s.n); printf("%-15s %17.0f %10.0f %12.0f %7ld %14.2f %7.2f\n", NAME[k], s.tris / n / 1000, double(s.mostT) / 1000, s.draws / n, s.mostD, s.ms / n * 3, s.mostMs); }
    walking = false; printf(hits ? "the way of the test is blocked at %d places\n" : "the way of the test is free\n", hits); return hits != 0;
}
}
// What the page asks for. The arrays stay where they are and are written anew by every call.
extern "C" {
EMSCRIPTEN_KEEPALIVE void check_start() { using namespace check; walking = fresh = true; done = quit = false; now = 0; }
EMSCRIPTEN_KEEPALIVE void check_clear() { using namespace check; for (auto& k : onWay) k = {}; for (auto& k : atFull) k = {}; part = -1; settling = -1; measured = costed = false; if (cost != -1) cost = -3; for (auto& p : took) for (auto& w : p) w.clear(); hold::anew(true); }      // before check_start
EMSCRIPTEN_KEEPALIVE int check_ahead(float most) { using namespace check; if (most > 0) quit = walking, settling = 0, most_ = most; return settling >= 0; }      // most > 0: goes to the first place and waits there until nothing new comes; then asked with 0: is it still at that?
EMSCRIPTEN_KEEPALIVE void check_full() { using namespace check; if (walking || high.empty()) return; away = true;      /* `back` holds where the player had left the walker */ for (auto& k : atFull) k = {}; part = 0; in = -1; measured = false; }
EMSCRIPTEN_KEEPALIVE const float* check_more() {
    using namespace check; static const int WIDE = 8; static float o[6 + 2 * WIDE * (PLACES + 1)]; const float each = 1 + HOLD; o[0] = part >= 0 ? 1.f : measured ? 2.f : 0.f; o[1] = part < 0 ? 0 : float(part) * each + std::min(each, std::max(0.f, in)); o[2] = float(PLACES + 1) * each; o[3] = part < 0 ? 0 : float(part < PLACES ? part + 1 : slowest); o[4] = PLACES; o[5] = WIDE; float* p = o + 6;
    for (auto& k : onWay) { const float n = float(std::max(1, k.n)); for (float v : {float(k.n), float(k.page) / n, k.timed ? float(k.card) / float(k.timed) : -1.f, float(k.lines) / n, float(k.left), float(k.goal), float(k.draws) / n, float(k.tris) / n}) *p++ = v; }
    for (auto& k : atFull) { std::vector<float> v = k.ms; double s = 0; for (float x : v) s += x; const float n = float(std::max(1, k.n)); for (float q : {float(k.n), float(s) / n, share(v, .95f), float(k.page) / n, k.timed ? float(k.card) / float(k.timed) : -1.f, float(k.draws) / n, float(k.tris) / n, &k == atFull ? float(slowest) : float(&k - atFull)}) *p++ = q; } return o;
}
EMSCRIPTEN_KEEPALIVE void check_cost() { using namespace check; if (walking || part >= 0 || high.empty()) return; away = true; for (auto& p : took) for (auto& w : p) w.clear(); costed = false; cost = way = picture = round_ = 0; at = 0; in = -1; gMeter.skip = 0; }      // the third round, when the second is done; the walker is put back at its end
EMSCRIPTEN_KEEPALIVE const float* check_costs() {
    using namespace check; static float o[5 + PLACES * WAYS]; o[0] = costed ? 2.f : cost != -1 ? 1.f : 0.f; o[1] = cost >= 0 ? float(cost) + std::min(.95f, std::max(0.f, at) / (LONGEST + 1)) : costed ? float(PLACES) : 0; o[2] = float(PLACES); o[3] = float(WAYS); o[4] = float(usual); float* p = o + 5; for (auto& q : took) for (auto& w : q) { std::vector<float> v = w; std::sort(v.begin(), v.end()); const size_t n = v.size(); *p++ = n ? (v[(n - 1) / 2] + v[n / 2]) / 2 : -1; } return o;
}
EMSCRIPTEN_KEEPALIVE const char* check_way(int k) { using namespace check; return k < 0 || k >= WAYS ? "" : WITHOUT[k].name; }
EMSCRIPTEN_KEEPALIVE float check_near() { return check::ownTimes ? float(check::ownSum / check::ownTimes) : -1; }      // of the things within 10 m, the share that stood in their own version, in the mean of the way
EMSCRIPTEN_KEEPALIVE float check_even(float ms) { const auto& v = check::row[0].ms; size_t n = 0; for (float x : v) n += x <= ms; return v.empty() ? 0 : float(n) / float(v.size()); }      // the share of the pictures of the way that came within so many ms
EMSCRIPTEN_KEEPALIVE void check_stop() { check::quit = true; }
EMSCRIPTEN_KEEPALIVE const char* check_place(int k) { using namespace check; return k < 0 || k > PLACES + SETS ? "" : k > PLACES ? HEADS[k - PLACES - 1] : NAME[k]; }
EMSCRIPTEN_KEEPALIVE void check_head(const uint8_t* f, int n) { check::heads(f, size_t(std::max(0, n))); }      // a file of an own head (docs/OWNHEADS.md), before check_start: the test goes on with people who wear it
EMSCRIPTEN_KEEPALIVE const float* check_state() {
    using namespace check; static const int WIDE = 8; static float o[6 + WIDE * (PLACES + 1 + SETS)]; o[0] = walking ? 1.f : done ? 2.f : 0.f; o[1] = std::min(now, all()); o[2] = all(); o[3] = !walking ? 0 : set(now) >= 0 ? float(PLACES + 1 + set(now)) : float(placeAt(now)); o[4] = float(PLACES + (also() ? SETS : 0)); o[5] = WIDE; float* p = o + 6;
    for (auto& q : row) { std::vector<float> v = q.ms; double sum = 0; float most = 0; for (float x : v) sum += x, most = std::max(most, x); const double n = double(std::max<size_t>(1, v.size())); *p++ = float(v.size()); *p++ = float(sum / n); for (float k : {.5f, .95f, .99f}) *p++ = share(v, k); *p++ = most; *p++ = float(q.lines / n); *p++ = float(q.least); } return o;
}
EMSCRIPTEN_KEEPALIVE const float* web_numbers() { return check::numbers; }
EMSCRIPTEN_KEEPALIVE void web_share(float k) { hold::begin(k); }
}
