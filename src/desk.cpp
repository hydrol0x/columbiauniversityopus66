#include "desk.h"
#include "core.h"
#include <cmath>
#include <map>
namespace desk {
static std::map<uint32_t, std::vector<gear::Draw>> laid; /* by who has them, for more than one picture may pass until they are drawn */ static std::map<int, uint8_t> chosen;
void give(int id, uint8_t thing) { if (thing) chosen[id] = thing; else chosen.erase(id); } uint8_t has(int id) { const auto it = chosen.find(id); return it == chosen.end() ? uint8_t(NOTHING) : it->second; }
static int spot(vec3 seat) { return int(std::lround(seat.x * 4)) * 31 + int(std::lround(seat.y * 4)) * 17; }
uint8_t lot(int id, vec3 seat) { const float r = hashf(id * 7 + 3, spot(seat)); return r < .42f ? LAPTOP : r < .80f ? NOTES : NOTHING; }
uint8_t food(int id, vec3 seat) { return hashf(id * 11 + 5, spot(seat)) < .62f ? MEAL : BREAD; }
Meal meal(float time, float own) {
    Meal m; const float P = 5.6f + 3.4f * own, T = time + 97 * own, n = std::floor(T / P); const int a = int(own * 9973), b = int(n); const float what = hashf(b, a), f = T - n * P - hashf(b, a + 1) * (P - 4.8f); const auto from = [&](float x, float y) { return smoothstep(x, y, f); };
    m.spot = {(hashf(b, a + 2) - .5f) * .09f, (hashf(b, a + 3) - .5f) * .10f}; if (what > .90f) return m;
    if (what < .17f) { m.grasp = from(0, .6f) * (1 - from(3.7f, 4.3f)); m.cup = from(.7f, 1.7f) * (1 - from(2.7f, 3.6f)); m.sip = from(1.6f, 2.0f) * (1 - from(2.4f, 2.8f)); m.jaw = .14f * m.sip; return m; }
    m.gather = from(0, .4f) * (1 - from(1.1f, 1.4f)); m.up = from(1.1f, 2.1f) * (1 - from(2.5f, 3.4f)); m.full = f > .8f && f < 2.35f; m.jaw = .46f * from(1.65f, 2.05f) * (1 - from(2.25f, 2.5f)) + .10f * from(2.6f, 2.8f) * std::fabs(std::sin(T * 4.1f)) * (1 - smoothstep(P - .5f, P - .1f, T - n * P)); return m;
}
static std::map<uint32_t, float> chews; float jaw(uint32_t who) { const auto it = chews.find(who); return it == chews.end() ? 0.f : it->second; }
void step(Work& w, int id, vec3 seat, double t, float dt, bool hands, uint8_t thing, int build) {
    if (!w.dealt || w.thing != thing) { w = {}; w.dealt = true; w.thing = thing; w.left = thing == NOTES; } const bool chin = !eats(thing) /* the tray lies there */ && (!w.left || (build > 0 && build < 5));
    const double P = 40 + 50 * hashf(id, 78), a = t / P + hashf(id, 79); const long beat = long(std::floor(a)); const double left = (1 - (a - double(beat))) * P; w.out = std::min(1.f, w.out + dt / 1.6f);
    if (w.beat != beat && w.on < .01f) {      // never the same twice, but for those who have only one
        const uint8_t was = w.beat < 0 ? uint8_t(WAYS) : w.way; static const float OFTEN[WAYS] = {.6f, 2.2f, .7f}; float best = -1; for (int k = 0; k < WAYS; k++) { if ((k == WORK && !thing) || (k == CHIN && !chin)) continue; const float f = OFTEN[k] * (k == WORK && eats(thing) ? 2.5f : 1.f) * (.25f + hashf(id * 61 + int(beat % 100000) * 7, 80 + k)) * (k == was ? .02f : 1.f); if (f > best) best = f, w.way = uint8_t(k); } w.beat = beat; }
    const bool on = w.way != REST && hands && w.beat == beat && left > (thing == NOTES ? 1.8 : 1.2) && (w.way != WORK || w.out > .9f); const float takes = w.way == WORK && thing == NOTES ? 1.6f : 1; /* two ways: to the pen and with it */ w.on = clampf(w.on + (on ? dt / 1.2f : -dt) / takes, 0, 1);
}
vec3 tip(float time, float own) {      // along a line, back, the next one; after some of them a pause with the pen lifted
    const float T = time + 40 * own, line = 4.2f + own, n = std::floor(T / line), f = T / line - n, k = std::fmod(n, 9.f), back = smoothstep(.86f, 1.f, f); const bool rests = k == 8; const float x = rests ? 0.f : std::min(1.f, f / .86f) * (1 - back), row = rests ? 8 * (1 - smoothstep(.2f, .8f, f)) : k + back, up = rests ? .012f * smoothstep(0, .12f, f) * (1 - smoothstep(.88f, 1.f, f)) : .006f * std::sin(PI * back);
    const float s = rests ? 0 : smoothstep(0, .04f, f) * (1 - back); return {.055f - .008f * row + s * .0022f * std::sin(T * 21), .070f - .125f * x + s * .0014f * std::sin(T * 13.7f), up + s * .0008f * (1 + std::sin(T * 17))};
}
float taken(float on) { return smoothstep(HELD, 1.f, on); }
Pen penAt(float time, float own, float on) {
    const float u = taken(on); const vec3 q = tip(time, own), by{.02f, -.112f, .0045f}; return {by + (q + vec3{0, 0, .0075f} - by) * u + vec3{0, 0, .035f * std::sin(PI * u)}, normalize(vec3{mixf(1, -.62f, u), mixf(.05f, -.46f, u), u})};
}
namespace {
using gear::Skin;
void laptop(gear::Kit& k) {      // open; part 1 is the lid and turns about its hinge
    const Skin shell{{.42f, .42f, .43f}, .38f, 1}, key{{.022f, .022f, .024f}, .55f, 0}, pad{{.36f, .36f, .37f}, .30f, 1}, glass{{.010f, .011f, .014f}, .12f, 0}, lit{{.30f, .33f, .38f}, .5f, 0, 5}, ink{{.05f, .06f, .08f}, .5f, 0, 5}; k.part = 0; k.skin = shell; k.box({0, 0, .0075f}, {.108f, .154f, .0065f}, .003f); k.skin = pad; k.box({-.066f, 0, .0142f}, {.036f, .054f, .0003f});
    k.skin = key; for (int r = 0; r < 5; r++) for (int c = 0; c < 13; c++) { if (r == 0 && c > 2 && c < 9) { if (c == 3) k.box({-.012f, 0, .0147f}, {.0072f, .055f, .0010f}); continue; } k.box({-.012f + r * .0185f, .1290f - c * .0215f, .0147f}, {.0080f, .0094f, .0010f}); }
    k.part = 1; k.skin = shell; k.box({.108f, 0, .110f}, {.0032f, .154f, .104f}, .002f); k.skin = glass; k.box({.1044f, 0, .112f}, {.0006f, .149f, .098f}); k.skin = lit; k.box({.1036f, 0, .113f}, {.0004f, .142f, .089f}); k.skin = ink; for (int i = 0; i < 11; i++) k.box({.1031f, .030f + (i * 37 % 11 - 5) * .0022f, .184f - i * .0135f}, {.0003f, .072f + (i * 53 % 7 - 3) * .006f, .0020f});
}
void notes(gear::Kit& k) {      // a pad, the upper half written on
    const Skin paper{{.72f, .70f, .62f}, .85f, 0}, card{{.10f, .11f, .14f}, .7f, 0}, ink{{.06f, .08f, .20f}, .8f, 0}, wire{{.35f, .35f, .36f}, .3f, 1}; k.part = 0; k.skin = card; k.box({0, 0, .0010f}, {.128f, .092f, .0010f}); k.skin = paper; k.box({0, 0, .0045f}, {.126f, .090f, .0025f}); k.skin = ink;
    for (int i = 0; i < 7; i++) for (int j = 0, y = 78; y > (i % 4 == 3 ? 10 : -66) && j < 12; j++) { const int n = 6 + (i * 29 + j * 17) % 13; k.box({.108f - i * .0085f, (y - n / 2.f) * .001f, .0071f}, {.0011f, n * .0005f, .0002f}); y -= n + 4; } k.skin = wire; for (int i = 0; i < 17; i++) k.tube({{.120f, .080f - i * .010f, .001f}, {.131f, .080f - i * .010f, -.0002f}, {.133f, .080f - i * .010f, .006f}, {.122f, .080f - i * .010f, .0085f}}, .0006f, 5);
}
void cupOf(gear::Kit& k) { k.part = 0; k.skin = {{.45f, .13f, .035f}, .18f, 0}; k.lathe({0, 0, 0}, {0, 0, 1}, {{0, 0}, {.0295f, 0}, {.0310f, .003f}, {.0365f, .102f}, {.0370f, .104f}, {.0350f, .104f}, {.0338f, .084f}}, 24); k.skin = {{.10f, .022f, .008f}, .05f, 0}; k.lathe({0, 0, 0}, {0, 0, 1}, {{.0338f, .084f}, {0, .084f}}, 24); }
void tray(gear::Kit& k, bool bread) {      // of a dining hall, with plate and paper napkin
    k.part = 0; k.skin = {{.085f, .050f, .032f}, .42f, 0}; k.box({0, 0, .004f}, {.155f, .210f, .0035f}, .002f); for (float s : {-1.f, 1.f}) k.box({s * .152f, 0, .009f}, {.0035f, .210f, .0075f}, .002f), k.box({0, s * .207f, .009f}, {.155f, .0035f, .0075f}, .002f); k.skin = {{.70f, .69f, .66f}, .9f, 0}; k.box({-.03f, -.166f, .0088f}, {.070f, .026f, .0012f});
    const vec3 m{-.01f, -.015f, .0075f}; k.skin = {{.74f, .73f, .70f}, .16f, 0}; k.lathe(m, {0, 0, 1}, {{0, 0}, {.070f, 0}, {.082f, .004f}, {.115f, .015f}, {.117f, .017f}, {.114f, .0175f}, {.080f, .007f}, {.070f, .0045f}, {0, .0045f}}, 40); const auto lump = [&](float x, float y, float r, float h) { k.ball(m + vec3{x, y, .005f}, {r, r * .85f, h}, 10); };
    if (bread) { k.skin = {{.62f, .36f, .10f}, .6f, 0}; for (int i = 0; i < 13; i++) { const float a = i * 2.4f, r = .012f + .0035f * i; k.box(m + vec3{.018f + r * std::cos(a), .035f + r * std::sin(a) * .7f, .008f + .003f * (i % 3)}, {.012f, .010f, .0008f}, .0004f); } return; }
    k.skin = {{.60f, .55f, .42f}, .8f, 0}; lump(.030f, .032f, .036f, .020f); lump(.012f, .050f, .024f, .015f); k.skin = {{.040f, .085f, .020f}, .6f, 0}; for (int i = 0; i < 9; i++) lump(.040f + .022f * std::sin(i * 2.1f), -.030f + .024f * std::cos(i * 1.7f), .011f, .012f + .002f * (i % 3)); k.skin = {{.36f, .15f, .045f}, .45f, 0}; k.ball(m + vec3{-.034f, -.038f, .007f}, {.017f, .013f, .012f}, 7); k.ball(m + vec3{-.020f, -.014f, .006f}, {.012f, .015f, .011f}, 6); k.ball(m + vec3{-.042f, .004f, .008f}, {.015f, .012f, .013f}, 7); k.skin = {{.62f, .46f, .16f}, .6f, 0}; k.ball(m + vec3{-.026f, .026f, .004f}, {.018f, .015f, .009f}, 9); k.skin = {{.26f, .12f, .04f}, .7f, 0}; k.lathe(m + vec3{-.026f, .026f, .0f}, {0, 0, 1}, {{.0145f, 0}, {.0178f, .004f}, {.0172f, .0075f}, {.0155f, .0078f}}, 9); k.skin = {{.33f, .14f, .045f}, .5f, 0}; k.ball(m + vec3{-.046f, .036f, .006f}, {.011f, .014f, .010f}, 6);      // fried potatoes, one cut open
}
void fork(gear::Kit& k) {      // z from the tines to the end of the handle, x is up when it lies; part 1 is what it carries
    k.part = 0; k.skin = {{.55f, .55f, .54f}, .22f, 1}; for (int i = 0; i < 4; i++) { const float y = (i - 1.5f) * .0062f; k.tube({{.0040f, y, .001f}, {.0008f, y, .020f}, {0, y * .95f, .046f}}, .0011f, 5); } k.box({0, 0, .052f}, {.0011f, .0108f, .009f}, .0008f); k.tube({{0, 0, .058f}, {.0035f, 0, .075f}, {.0040f, 0, .100f}, {.0010f, 0, .130f}}, .0026f, 7); k.box({.0008f, 0, .158f}, {.0012f, .0070f, .031f}, .0008f); k.part = 1; k.skin = {{.36f, .15f, .045f}, .45f, 0}; k.ball({.0045f, 0, .018f}, {.008f, .011f, .013f}, 9);
}
void sandwich(gear::Kit& k) {      // z up, x away from the mouth; a bite is gone
    k.part = 0; std::vector<vec2> o; const auto line = [&](vec2 a, vec2 b, int n) { for (int i = 0; i < n; i++) o.push_back(a + (b - a) * (float(i) / n)); }; line({.052f, -.050f}, {.052f, .050f}, 5); line({.052f, .050f}, {-.044f, .050f}, 5); line({-.044f, .050f}, {-.046f, .024f}, 2); for (int i = 0; i <= 8; i++) { const float a = PI * i / 8; o.push_back({-.046f + .020f * std::sin(a) + .0016f * (i % 2), .024f * std::cos(a)}); } line({-.046f, -.026f}, {-.044f, -.050f}, 2); line({-.044f, -.050f}, {.052f, -.050f}, 5);
    const auto slab = [&](vec3 c, float rough, float z0, float z1, float wide) { k.skin = {c, rough, 0}; auto q = o; for (vec2& p : q) p = p * wide; k.plate(q, z0, z1, .0015f); }; slab({.50f, .30f, .12f}, .85f, -.019f, -.007f, 1); slab({.06f, .17f, .025f}, .5f, -.007f, -.003f, 1.05f); slab({.52f, .20f, .15f}, .45f, -.003f, .002f, 1.01f); slab({.62f, .42f, .08f}, .5f, .002f, .005f, 1.03f); slab({.50f, .30f, .12f}, .85f, .005f, .017f, 1);
}
void trayMeal(gear::Kit& k) { tray(k, false); }
void trayBread(gear::Kit& k) { tray(k, true); }
void pen(gear::Kit& k) { k.part = 0; k.skin = {{.016f, .020f, .050f}, .35f, 0}; k.lathe({0, 0, 0}, {0, 0, 1}, {{.0004f, 0}, {.0035f, .012f}, {.0042f, .016f}, {.0042f, .128f}, {.0034f, .136f}, {0, .137f}}, 14); k.skin = {{.4f, .4f, .4f}, .3f, 1}; k.box({.0052f, 0, .112f}, {.0008f, .0018f, .018f}); }
}
void lay(const Work& w, uint32_t who, vec3 edge, float yaw, float time) {
    auto& here = laid[who]; here.clear(); if (!w.thing || w.out <= .02f) return; static const int M[THINGS] = {0, gear::model(notes), gear::model(laptop), gear::model(trayMeal), gear::model(trayBread)}, PEN = gear::model(pen), FORK = gear::model(fork), CUP = gear::model(cupOf), SANDWICH = gear::model(sandwich); const vec3 f{std::cos(yaw), std::sin(yaw), 0}, l{-f.y, f.x, 0}; const float own = hashf(int(who), 77), in = smoothstep(0, .55f, w.out);
    if (eats(w.thing)) {      // what is in the hands goes where they are, else it lies on the tray
        const bool bread = w.thing == BREAD; gear::Draw d; d.model = M[w.thing]; d.now.t = gear::facing(yaw); d.now.p = edge + f * mixf(.02f, .185f, in) + vec3{0, 0, .001f}; d.was = d.now; here.push_back(d); const float on = w.held ? w.on * w.on * (3 - 2 * w.on) : 0; if (w.way == WORK) chews[who] = w.on * meal(time, own).jaw; const float hop = .03f * std::sin(PI * on); const auto on_ = [&](vec3 q) { return d.now.p + d.now.t * q; };
        const auto lies = [&](int model, vec3 at, vec3 up, vec3 top, vec3 to, vec3 toUp, vec3 toTop) { gear::Draw p; p.model = model; p.now.p = at + (to - at) * on + vec3{0, 0, hop}; p.now.t.z = normalize(up + (toUp - up) * on); const vec3 x = top + (toTop - top) * on; p.now.t.x = normalize(x - p.now.t.z * dot(x, p.now.t.z)); p.now.t.y = cross(p.now.t.z, p.now.t.x); p.was = p.now; return p; }; const vec3 Z{0, 0, 1};
        gear::Draw c = lies(CUP, on_({.075f, .155f, .008f}), Z, f, w.cup, w.cupUp, f); c.now.p.z -= hop; const auto before = [&](gear::Draw& q, int i) { q.was = w.moved && length(q.now.p - w.was[i].p) < .25f ? w.was[i] : q.now; w.was[i] = q.now; }; before(c, 0); here.push_back(c); if (bread) { gear::Draw k = lies(SANDWICH, on_({-.03f, -.035f, .032f}), Z, f, w.tool, w.toolUp, w.toolTop); before(k, 1); w.moved = true; here.push_back(k); return; }
        gear::Draw k = lies(FORK, on_({.075f, -.166f, .012f}), f * -1.f, Z, w.tool, w.toolUp, w.toolTop); before(k, 1); w.moved = true; if (!w.held || !meal(time, own).full) k.slid[1] = k.slidWas[1] = {0, 0, -9}; here.push_back(k); return;
    }
    const bool lap = w.thing == LAPTOP; gear::Draw d; d.model = M[w.thing]; d.now.t = gear::facing(yaw + (lap ? 0.f : .20f)); d.now.p = edge + f * (mixf(.02f, lap ? .215f : .185f, in)) + l * (lap ? 0.f : -.035f) + vec3{0, 0, .001f}; if (lap) { d.pivot[1] = {.108f, 0, .014f}; d.part[1] = gear::about({0, 1, 0}, mixf(-1.52f, .33f, smoothstep(.45f, 1.f, w.out))); d.partWas[1] = d.part[1]; } d.was = d.now; here.push_back(d); if (lap) return;
    gear::Draw p; p.model = PEN; const float to = w.way == WORK ? w.on : 0, on = taken(to); const Pen at = penAt(time, own, to); p.now.p = d.now.p + d.now.t * at.tip; const vec3 up = d.now.t * at.up; p.now.t.z = up; p.now.t.x = normalize(cross(vec3{0, 0, 1} * (on < .5f ? 1.f : 0.f) + l * (on < .5f ? 0.f : 1.f), up)); p.now.t.y = cross(up, p.now.t.x); p.was = p.now; here.push_back(p);
}
void carry(const Work& w, uint32_t who, uint8_t thing, vec3 at, float yaw) {
    static const int M[2] = {gear::model(trayMeal), gear::model(trayBread)}, FORK = gear::model(fork), CUP = gear::model(cupOf), SANDWICH = gear::model(sandwich); auto& here = laid[who]; here.clear(); const bool bread = thing == BREAD; gear::Draw d; d.model = M[bread]; d.now = {gear::facing(yaw), at};
    gear::Draw c; c.model = CUP; c.now = {d.now.t, at + d.now.t * vec3{.075f, .155f, .008f}}; gear::Draw k; k.model = bread ? SANDWICH : FORK; if (bread) k.now = {d.now.t, at + d.now.t * vec3{-.03f, -.035f, .032f}}; else { k.now.t = {{0, 0, 1}, d.now.t.y, d.now.t.x * -1.f}; k.now.p = at + d.now.t * vec3{.075f, -.166f, .012f}; k.slid[1] = k.slidWas[1] = {0, 0, -9}; }
    gear::Draw* all[3] = {&c, &k, &d}; for (int i = 0; i < 3; i++) { all[i]->was = w.moved && length(all[i]->now.p - w.was[i].p) < .25f ? w.was[i] : all[i]->now; w.was[i] = all[i]->now; here.push_back(*all[i]); } w.moved = true;
}
void dark(uint32_t who) { if (const auto i = laid.find(who); i != laid.end()) for (auto& d : i->second) d.dark = true; }
void show() { for (auto& q : laid) gear::gGear.insert(gear::gGear.end(), q.second.begin(), q.second.end()); laid.clear(); chews.clear(); }
}
