#include "check.h"
#include "hold.h"
#include "meter.h"
#include "moment.h"
#include "people.h"
#include "person.h"
#include "player.h"
#include "quality.h"
#include "render.h"
#include "stb_image_write.h"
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
    {22.4f, -10, -106, -400, 0, 0}, {23.2f, -12, -114, -424, 0, 3}, {29.2f, -15, -134, -440, 2, 3}, {31.9f, -52, -105, -536, -1, 0}, {33.7f, -100, -104.7f, -541, -1, 0}, {34.6f, -121, -99, -552, -1, 0}, {35.5f, -138, -95.8f, -548, 0, 4}, {41.5f, -156, -112, -618, 4, 4}};
static const char* const NAME[] = {"the whole way", "Avery Hall", "Low Plaza", "South Lawn", "Broadway"}; static const int NK = int(sizeof K / sizeof *K), PLACES = 4, EACH = 12; static const float LONG = K[NK - 1].t, STEP = .25f, OVER = 2.2f /* the camera over the ground, as it is behind a walker */;
static int placeAt(float t) { int k = 0; while (k + 2 < NK && K[k + 1].t <= t) k++; return K[k].place == K[k + 1].place ? K[k].place : 0; }
static int nearest(float t) { static const float MID[PLACES - 1] = {10, 21, 32.5f}; int k = 0; while (k < PLACES - 1 && t > MID[k]) k++; return k; }      // whose dozen is there: they change while the camera is between two places
// Smooth, and never beyond the keys (Fritsch and Carlson): a camera that swings out stands in a wall
static float along(float t, float Key::* v) {
    int k = 0; while (k + 2 < NK && K[k + 1].t <= t) k++; auto slope = [&](int i) { return (K[i + 1].*v - K[i].*v) / (K[i + 1].t - K[i].t); }; auto tan = [&](int i) { if (!i || i == NK - 1) return 0.f; const float a = slope(i - 1), b = slope(i); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
    const float h = K[k + 1].t - K[k].t, u = clampf((t - K[k].t) / h, 0, 1), u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * K[k].*v + (u3 - 2 * u2 + u) * h * tan(k) + (3 * u2 - 2 * u3) * K[k + 1].*v + (u3 - u2) * h * tan(k + 1);
}
struct Walk { vec3 at; float yaw = 0, pace = 1.3f, phase = 0; uint32_t id = 0; Bones was; bool any = false; };
static bool walking = false, fresh = false, quit = false, done = false, away = false /* the walker is on the way, not where the player left it */; static float now = 0; static std::vector<float> high /* the camera over the sea, every STEP seconds of the way */; static Walk folk[PLACES][EACH]; static struct { float x, y, yaw; } back; static double last = -1; static int skip = 0;
struct Row { std::vector<float> ms; double lines = 0; int least = 0; }; static Row row[PLACES + 1];
static Camera camera(float t, float fov) { Camera c; c.yaw = along(t, &Key::yaw) * PI / 180; c.pitch = along(t, &Key::pitch) * PI / 180; c.fov = fov; const float f = clampf(t / STEP, 0, float(high.size() - 1)); const size_t i = std::min(size_t(f), high.size() - 2); c.p = {along(t, &Key::x), along(t, &Key::y), mixf(high[i], high[i + 1], f - float(i))}; return c; }
static void begin(Player& me) {
    const World& w = *me.w; const bool solid = !me.col.tris.empty(); std::vector<float> g; for (float t = 0; t <= LONG + STEP; t += STEP) g.push_back(w.groundZ(along(t, &Key::x), along(t, &Key::y)));
    high.assign(g.size(), 0); for (int i = 0, n = int(g.size()); i < n; i++) { float a = 0, s = 0; for (int k = -5; k <= 5; k++) { const float q = 6.f - std::abs(float(k)); a += q * g[size_t(std::clamp(i + k, 0, n - 1))]; s += q; } high[size_t(i)] = std::max(a / s, g[size_t(i)] - .9f) + OVER; }      // steps are gone up and down as if they were a slope
    for (int p = 0; p < PLACES; p++) {      // in front of the camera, each on eleven metres of free ground; the same ones every time
        float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == p + 1) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); Rng r(911 + uint64_t(p));
        for (int i = 0; i < EACH; i++) { Walk& f = folk[p][i]; f = {}; f.id = uint32_t(2000 + p * EACH + i);
            for (int tries = 0; tries < 60; tries++) {
                const Camera c = camera(mixf(t0, t1, r.f()), 62); const float d = 4 + 20 * r.f() * r.f(), s = (r.f() - .5f) * (3 + d); const vec3 h{std::cos(c.yaw), std::sin(c.yaw), 0}; f.at = c.p + h * d + vec3{h.y, -h.x, 0} * s; f.yaw = c.yaw + (r.f() < .5f ? 0 : PI) + (r.f() - .5f) * 1.4f; f.pace = r.range(1.1f, 1.5f); f.phase = r.f(); f.at.z = w.groundZ(f.at.x, f.at.y);
                bool free = true; const vec3 to{std::cos(f.yaw), std::sin(f.yaw), 0}; float was = f.at.z; for (int k = -5; k <= 5 && free; k++) { vec3 q = f.at + to * (float(k) * 1.1f); q.z = w.groundZ(q.x, q.y); free = std::fabs(q.z - was) < .35f || k == -5; was = q.z; if (free && solid) free = me.openAt(q) && (k == 5 || (!me.col.occluded(q + vec3{0, 0, .7f}, to, 1.1f) && !me.col.occluded(q + vec3{0, 0, .3f}, to, 1.1f) /* hedges */)); }
                for (int j = 0; j < i && free; j++) free = length(folk[p][j].at - f.at) > 1.6f; if (free) break; } } }
    for (auto& q : row) q = {}; now = 0; last = -1; skip = 3; fresh = quit = done = false; walking = true;      // the first pictures after a jump make much anew
}
static void dozen(Player& me, Renderer& r, float dt) {
    const int p = nearest(now); float t0 = 1e9f, t1 = 0; for (auto& k : K) if (k.place == p + 1) t0 = std::min(t0, k.t), t1 = std::max(t1, k.t); const Moment m = momentShown(); const float warm = People::warmth(m); r.people.clear();
    for (auto& f : folk[p]) {
        PersonDraw d; const vec3 h{std::cos(f.yaw), std::sin(f.yaw), 0}; auto at = [&](float t) { vec3 q = f.at + h * (f.pace * (t - (t0 + t1) / 2)); q.z = me.w->groundZ(q.x, q.y); return q; }; dress(d, f.id, warm, m.weather == W_RAIN || m.weather == W_POUR || m.weather == W_STORM); PersonIn in; const float step = std::max(.6f, personStep(f.id)); in.speed = f.pace / step; in.time = now; in.build = d.build; const float s = f.phase + f.pace * now / (step * personStride(in.speed)); in.phase = s - std::floor(s); in.laden = d.tote;
        personPose(in, d.now); if (d.tote) personTote(d.now, d.build); d.before = f.any ? f.was : d.now; f.was = d.now; f.any = true; d.at = at(now); d.at0 = at(now - dt); d.yaw = d.yaw0 = f.yaw; r.people.push_back(d);
    }
}
bool on() { return walking; }
static void stop(Player& me, Renderer& r) { walking = away = false; me.teleport(back.x, back.y, back.yaw); r.people.clear(); r.forget(); }
void step(Player& me, Camera& aim, Camera& shown, Renderer& r, float dt) {
    static float fov = 62; if (fresh) { if (!away) back = {me.s.feet.x, me.s.feet.y, me.s.view * 180 / PI}; away = true; fov = me.set.fov; begin(me); r.forget(); dt = 0; }
    now += dt; if (quit || now >= LONG) { done = !quit; stop(me, r); return; }
    shown = camera(now, fov); aim = shown; me.teleport(shown.p.x, shown.p.y, shown.yaw * 180 / PI); dozen(me, r, dt);      // the walker comes along, so that cars, birds and sounds go by where the camera is
}
static float numbers[12];
void note(const Renderer& r, double worked) {
    const hold::Look h = hold::look(r); { static uint32_t n = 0; float* o = numbers; for (float v : {float(++n & 0xffffff), float(tierNow()), float(r.W), float(r.H), float(r.rw), float(r.rh), h.share, float(h.work), float(h.goal), float(gMeter.tris), float(gMeter.draws), float(worked * 1000)}) *o++ = v; if (!gMeter.on) gMeter.tris = gMeter.draws = 0; }
    if (!walking) return; const double t = nowSeconds(), d = last > 0 ? t - last : 0; last = t; if (skip > 0) { skip--; return; } if (d <= 0 || d > 2) return;      // longer than that: the page was hidden
    const int p = placeAt(now), left = h.work + (h.goal < 60 ? 4 : 0); for (int k : {0, p}) { Row& q = row[k]; q.ms.push_back(float(d * 1000)); q.lines += h.share; q.least = std::max(q.least, left); if (!p) break; }
}
static float share(std::vector<float>& v, float k) { if (v.empty()) return 0; const size_t n = std::min(v.size() - 1, size_t(k * float(v.size()))); std::nth_element(v.begin(), v.begin() + long(n), v.end()); return v[n]; }
int run(Player& me, Renderer& r, World& w, const std::string& dir, float each) {
    struct Sum { double tris = 0, draws = 0, ms = 0; long mostT = 0, mostD = 0; double mostMs = 0; int n = 0; } sum[PLACES + 1]; back = {0, -98, 90}; if (!r.frameNo) r.setPreset(0); begin(me); r.forget(); r.accum = -1; int hits = 0, still = 0; const float dt = 1 / 30.f; FILE* o = fopen((dir + "/check.csv").c_str(), "wb"); if (o) fprintf(o, "seconds,x,y,z,yaw,place,triangles,draws,ms\n");
    for (float t = 0; t < LONG; t += each) {
        const int p = placeAt(t); Camera c; for (int f = 0; f < 5; f++) {      // four in a row, for some shadows are only drawn in every second one; the fifth is timed
            now = std::min(LONG, t + float(f) * dt); c = camera(now, 62); if (f == 0 && t > 0) r.forget(); trafficStep(w, dt, c.p, false); dozen(me, r, dt); gMeter.tris = gMeter.draws = 0; gMeter.cull = 0; gMeter.on = f == 4; r.frame(c, dt, 0); gMeter.on = false; if (!f) continue;
            for (int k : {0, p}) { Sum& s = sum[k]; if (f < 4) { s.tris += double(gMeter.tris); s.draws += double(gMeter.draws); s.mostT = std::max(s.mostT, gMeter.tris); s.mostD = std::max(s.mostD, gMeter.draws); s.n++; } else { s.ms += gMeter.cull * 1000; s.mostMs = std::max(s.mostMs, gMeter.cull * 1000); } if (!p) break; }
            if (o && f == 3) fprintf(o, "%.2f,%.1f,%.1f,%.1f,%.0f,%s,%ld,%ld,", t, c.p.x, c.p.y, c.p.z, std::fmod(c.yaw * 180 / PI, 360.f), p ? NAME[p] : "on the way", gMeter.tris, gMeter.draws); if (o && f == 4) fprintf(o, "%.2f\n", gMeter.cull * 1000); }
        if (!me.col.tris.empty()) { const Camera n = camera(std::min(LONG, t + each), 62); const vec3 d = n.p - c.p; const float L = length(d); if (L > .01f && me.col.occluded(c.p, d * (1 / L), L + .3f)) { fprintf(stderr, "check: something is in the way after %.1f s, at %.1f %.1f\n", t, c.p.x, c.p.y); hits++; } }
        if (t >= float(still) * 3) { std::vector<uint8_t> px; char n[40]; snprintf(n, sizeof n, "/check_%02d.jpg", int(t + .5f)); still++; if (r.capture(px)) stbi_write_jpg((dir + n).c_str(), r.W, r.H, 3, px.data(), 92); }
    }
    if (o) fclose(o); printf("%s\n%-15s %28s %20s %22s\n", tierOf(tierNow()).name, "", "thousand triangles, most", "draws, most", "ms for the lists, most"); for (int k = 0; k <= PLACES; k++) { const Sum& s = sum[k]; const double n = std::max(1, s.n); printf("%-15s %17.0f %10.0f %12.0f %7ld %14.2f %7.2f\n", NAME[k], s.tris / n / 1000, double(s.mostT) / 1000, s.draws / n, s.mostD, s.ms / n * 3, s.mostMs); }
    walking = false; printf(hits ? "the way of the test is blocked at %d places\n" : "the way of the test is free\n", hits); return hits != 0;
}
}
// What the page asks for. The arrays stay where they are and are written anew by every call.
extern "C" {
EMSCRIPTEN_KEEPALIVE void check_start() { using namespace check; walking = fresh = true; done = quit = false; now = 0; }
EMSCRIPTEN_KEEPALIVE void check_stop() { check::quit = true; }
EMSCRIPTEN_KEEPALIVE const char* check_place(int k) { using namespace check; return k < 0 || k > PLACES ? "" : NAME[k]; }
EMSCRIPTEN_KEEPALIVE const float* check_state() {
    using namespace check; static const int WIDE = 8; static float o[6 + WIDE * (PLACES + 1)]; o[0] = walking ? 1.f : done ? 2.f : 0.f; o[1] = std::min(now, LONG); o[2] = LONG; o[3] = walking ? float(placeAt(now)) : 0; o[4] = PLACES; o[5] = WIDE; float* p = o + 6;
    for (auto& q : row) { std::vector<float> v = q.ms; double sum = 0; float most = 0; for (float x : v) sum += x, most = std::max(most, x); const double n = double(std::max<size_t>(1, v.size())); *p++ = float(v.size()); *p++ = float(sum / n); for (float k : {.5f, .95f, .99f}) *p++ = share(v, k); *p++ = most; *p++ = float(q.lines / n); *p++ = float(q.least); } return o;
}
EMSCRIPTEN_KEEPALIVE const float* web_numbers() { return check::numbers; }
EMSCRIPTEN_KEEPALIVE void web_share(float k) { hold::begin(k); }
}
