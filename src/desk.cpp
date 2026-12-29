#include "desk.h"
#include "core.h"
#include <cmath>
#include <map>
namespace desk {
static std::map<uint32_t, std::vector<gear::Draw>> laid; /* by who has them, for more than one picture may pass until they are drawn */ static std::map<int, uint8_t> chosen;
void give(int id, uint8_t thing) { if (thing) chosen[id] = thing; else chosen.erase(id); } uint8_t has(int id) { const auto it = chosen.find(id); return it == chosen.end() ? uint8_t(NOTHING) : it->second; }
static int spot(vec3 seat) { return int(std::lround(seat.x * 4)) * 31 + int(std::lround(seat.y * 4)) * 17; }
uint8_t lot(int id, vec3 seat) { const float r = hashf(id * 7 + 3, spot(seat)); return r < .42f ? LAPTOP : r < .80f ? NOTES : NOTHING; }
void step(Work& w, int id, vec3 seat, double t, float dt, bool hands, uint8_t thing, int build) {
    if (!w.dealt || w.thing != thing) { w = {}; w.dealt = true; w.thing = thing; w.left = thing == NOTES; } const bool chin = !w.left || (build > 0 && build < 5);
    const double P = 40 + 50 * hashf(id, 78), a = t / P + hashf(id, 79); const long beat = long(std::floor(a)); const double left = (1 - (a - double(beat))) * P; w.out = std::min(1.f, w.out + dt / 1.6f);
    if (w.beat != beat && w.on < .01f) {      // never the same twice, but for those who have only one
        const uint8_t was = w.beat < 0 ? uint8_t(WAYS) : w.way; static const float OFTEN[WAYS] = {.6f, 2.2f, .7f}; float best = -1; for (int k = 0; k < WAYS; k++) { if ((k == WORK && !thing) || (k == CHIN && !chin)) continue; const float f = OFTEN[k] * (.25f + hashf(id * 61 + int(beat % 100000) * 7, 80 + k)) * (k == was ? .02f : 1.f); if (f > best) best = f, w.way = uint8_t(k); } w.beat = beat; }
    const bool on = w.way != REST && hands && w.beat == beat && left > 1.2 && (w.way != WORK || w.out > .9f); w.on = clampf(w.on + (on ? dt / 1.2f : -dt / 1.f), 0, 1);
}
vec3 tip(float time, float own) {      // along a line, back, the next one; after some of them a pause with the pen lifted
    const float T = time + 40 * own, line = 4.2f + own, n = std::floor(T / line), f = T / line - n, k = std::fmod(n, 9.f), back = smoothstep(.86f, 1.f, f); const bool rests = k == 8; const float x = rests ? 0.f : std::min(1.f, f / .86f) * (1 - back), row = rests ? 8 * (1 - smoothstep(.2f, .8f, f)) : k + back, up = rests ? .012f * smoothstep(0, .12f, f) * (1 - smoothstep(.88f, 1.f, f)) : .006f * std::sin(PI * back);
    const float s = rests ? 0 : smoothstep(0, .04f, f) * (1 - back); return {.055f - .008f * row + s * .0022f * std::sin(T * 21), .070f - .125f * x + s * .0014f * std::sin(T * 13.7f), up + s * .0008f * (1 + std::sin(T * 17))};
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
void pen(gear::Kit& k) { k.part = 0; k.skin = {{.016f, .020f, .050f}, .35f, 0}; k.lathe({0, 0, 0}, {0, 0, 1}, {{.0004f, 0}, {.0035f, .012f}, {.0042f, .016f}, {.0042f, .128f}, {.0034f, .136f}, {0, .137f}}, 14); k.skin = {{.4f, .4f, .4f}, .3f, 1}; k.box({.0052f, 0, .112f}, {.0008f, .0018f, .018f}); }
}
void lay(const Work& w, uint32_t who, vec3 edge, float yaw, float time) {
    auto& here = laid[who]; here.clear(); if (!w.thing || w.out <= .02f) return; static const int M[3] = {0, gear::model(notes), gear::model(laptop)}, PEN = gear::model(pen); const vec3 f{std::cos(yaw), std::sin(yaw), 0}, l{-f.y, f.x, 0}; const float own = hashf(int(who), 77), in = smoothstep(0, .55f, w.out);
    const bool lap = w.thing == LAPTOP; gear::Draw d; d.model = M[w.thing]; d.now.t = gear::facing(yaw + (lap ? 0.f : .20f)); d.now.p = edge + f * (mixf(.02f, lap ? .215f : .185f, in)) + l * (lap ? 0.f : -.035f) + vec3{0, 0, .001f}; if (lap) { d.pivot[1] = {.108f, 0, .014f}; d.part[1] = gear::about({0, 1, 0}, mixf(-1.52f, .33f, smoothstep(.45f, 1.f, w.out))); d.partWas[1] = d.part[1]; } d.was = d.now; here.push_back(d); if (lap) return;
    gear::Draw p; p.model = PEN; const float on = w.way == WORK ? w.on * w.on * (3 - 2 * w.on) : 0; const vec3 q = tip(time, own), paper = d.now.p + d.now.t * vec3{q.x, q.y, .0075f + q.z}, by = d.now.p + d.now.t * vec3{.02f, -.112f, .0045f}; p.now.p = by + (paper - by) * on + vec3{0, 0, .05f * std::sin(PI * on)}; const vec3 up = normalize(d.now.t.x * mixf(1, -.62f, on) + d.now.t.y * mixf(.05f, -.46f, on) + vec3{0, 0, on}); p.now.t.z = up; p.now.t.x = normalize(cross(vec3{0, 0, 1} * (on < .5f ? 1.f : 0.f) + l * (on < .5f ? 0.f : 1.f), up)); p.now.t.y = cross(up, p.now.t.x); p.was = p.now; here.push_back(p);
}
void show() { for (auto& q : laid) gear::gGear.insert(gear::gGear.end(), q.second.begin(), q.second.end()); laid.clear(); }
}
