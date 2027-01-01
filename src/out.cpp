// See out.h. The bytes: docs/ONLINE.md, "What is out"; server/src/out.js reads and writes the same.
#include "out.h"
#include "finite.h"
#include "interact.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
namespace out {
namespace {
constexpr double EVERY = .1, STILL = 2, LOST = 6; constexpr float TAU = 6.2831853f;
struct Heard { double at; Thing t; }; struct Track { std::vector<Heard> h; };
std::map<int, Track> tracks; std::vector<Theirs> now_; Thing own, sent; bool out_ = false, told = false; double now = 0, sentAt = -9, late = .2;
float turned(float a) { return std::remainder(a, TAU); }
void u16(uint8_t* p, int v) { p[0] = uint8_t(v); p[1] = uint8_t(unsigned(v) >> 8); }
int part(float a) { return int(std::lround(turned(a) / TAU * 65536)); }      // of a turn; -32768 and 32768 are the same
void send(const Thing& t) {
    uint8_t b[24] = {5, t.kind, t.state, uint8_t(std::max(0.f, std::min(255.f, t.speed * 10 + .5f)))}; u16(b + 4, part(t.yaw)); u16(b + 6, part(t.pitch)); u16(b + 8, part(t.roll)); const float p[3] = {t.at.x, t.at.y, t.at.z}; memcpy(b + 12, p, 12); if (use::say) return use::say(b, 24);
#ifdef __EMSCRIPTEN__
    EM_ASM({ if (Module.say) Module.say(HEAPU8.slice($0, $0 + 24)); }, b);
#endif
}
bool same(const Thing& a, const Thing& b) { return a.kind == b.kind && a.state == b.state && length(a.at - b.at) < .01f && std::fabs(turned(a.yaw - b.yaw)) + std::fabs(turned(a.pitch - b.pitch)) + std::fabs(turned(a.roll - b.roll)) < .01f && std::fabs(a.speed - b.speed) < .1f; }
Thing between(const Thing& a, const Thing& b, float t) { if (a.kind != b.kind || length(b.at - a.at) > 30) return t < 1 ? a : b; Thing r = t < .5f ? a : b; r.at = a.at + (b.at - a.at) * t; r.yaw = a.yaw + turned(b.yaw - a.yaw) * t; r.pitch = a.pitch + turned(b.pitch - a.pitch) * t; r.roll = a.roll + turned(b.roll - a.roll) * t; r.speed = a.speed + (b.speed - a.speed) * t; return r; }
}
void mine(const Thing& t) { own = t; out_ = t.kind != NOTHING; if (!out_) away(); }
void away() { out_ = false; if (told) told = false, send({}), sentAt = -9; }
void behind(float s) { late += std::max(-.002, std::min(.002, double(s) - late)); }      // slowly: a leap in it would be one of the things
void step(double t, float) {
    now = t; if (out_ && (now - sentAt >= STILL || (now - sentAt >= EVERY - .004 && !same(own, sent)))) send(own), sent = own, sentAt = now, told = true;
    now_.clear(); for (auto it = tracks.begin(); it != tracks.end();) {
        auto& h = it->second.h; if (now - h.back().at > LOST) { it = tracks.erase(it); continue; } const double at = now - late; while (h.size() > 1 && h[1].at <= at) h.erase(h.begin());
        now_.push_back({it->first, h.size() < 2 ? h[0].t : between(h[0].t, h[1].t, float(std::max(0., std::min(1., (at - h[0].at) / std::max(1e-3, h[1].at - h[0].at)))))}); ++it; }
}
const std::vector<Theirs>& others() { return now_; }
void gone(int id) { tracks.erase(id); }
void forget() { tracks.clear(); now_.clear(); told = false; sentAt = -9; }      // the line was cut: it is said again at once
void heard(const uint8_t* d, int n) {
    if (n < 4 || d[0] != 5) return; const auto r16 = [](const uint8_t* p) { return int(p[0] | p[1] << 8); }; const int many = r16(d + 2); if (n < 4 + many * 28) return;
    for (int k = 0; k < many; k++) { const uint8_t* q = d + 4 + k * 28; uint32_t id; memcpy(&id, q, 4); if (!id || id > 0x7fffffff) continue; if (!q[4]) { gone(int(id)); continue; } float p[3]; memcpy(p, q + 16, 12); if (!isNumber(p[0]) || !isNumber(p[1]) || !isNumber(p[2]) || !(std::fabs(p[0]) < 700 && std::fabs(p[1]) < 900 && p[2] > -20 && p[2] < 300)) continue;
        Thing t; t.kind = q[4]; t.state = q[5]; t.speed = q[6] * .1f; const auto turn = [&](int o) { return float(int16_t(r16(q + o))) / 65536 * TAU; }; t.yaw = turn(8); t.pitch = turn(10); t.roll = turn(12); t.at = {p[0], p[1], p[2]};
        auto& h = tracks[int(id)].h; if (h.size() && now - h.back().at > 1) h.back().at = now - EVERY; /* it stood: it goes on from there, not in slow motion */ h.push_back({now, t}); if (h.size() > 8) h.erase(h.begin()); }
}
int test() {
    int bad = 0; const auto ok = [&](bool is, const char* what, double a) { bad += !is; printf("out  %-44s %s %.3f\n", what, is ? "ok  " : "FAIL", a); }; const auto keep = use::say; std::vector<std::vector<uint8_t>> went; use::say = [&](const uint8_t* d, int n) { went.push_back({d, d + n}); }; forget(); late = .2; double t = 100; const float dt = 1 / 60.f;
    // a drone in a curve: what others see, against where it was a fifth of a second ago
    std::vector<Thing> was; float off = 0, turn = 0, leap = 0; vec3 last; const auto pass = [&](size_t from) { for (size_t k = from; k < went.size(); k++) { const auto& s = went[k]; std::vector<uint8_t> b(32); b[0] = 5; b[2] = 1; b[4] = 9; b[8] = s[1]; b[9] = s[2]; b[10] = s[3]; memcpy(&b[12], &s[4], 6); memcpy(&b[20], &s[12], 12); heard(b.data(), 32); } };
    for (int f = 0; f < 600; f++, t += dt) { const float a = f * dt * 1.2f; Thing d; d.kind = DRONE; d.at = {10 * std::cos(a), 10 * std::sin(a), 60 + std::sin(a * 2)}; d.yaw = a + 1.5708f; d.pitch = -.2f; d.roll = .4f * std::sin(a); d.speed = 12; mine(d); was.push_back(d); const size_t k = went.size(); step(t, dt); pass(k); if (f > 60 && others().size() == 1) { const Thing& s = others()[0].t, & w = was[size_t(f - 12)]; off = std::max(off, length(s.at - w.at)); turn = std::max(turn, std::fabs(turned(s.yaw - w.yaw)) + std::fabs(turned(s.roll - w.roll))); if (f > 61) leap = std::max(leap, length(s.at - last) / dt); last = s.at; } }
    ok(others().size() == 1 && others()[0].id == 9, "one drone is seen", double(others().size())); ok(went.size() >= 85 && went.size() <= 101, "ten messages a second at most", double(went.size()) / 10); ok(off < .08f, "metres off its way", off); ok(turn < .03f, "radians off its turn", turn); ok(leap < 14, "metres a second at most, of 12: nothing jumps", leap);
    went.clear(); const Thing still = was.back(); for (int f = 0; f < 600; f++, t += dt) { mine(still); const size_t k = went.size(); step(t, dt); pass(k); } ok(went.size() >= 4 && went.size() <= 6, "standing: messages in ten seconds", double(went.size())); ok(others().size() == 1, "and it still stands there", double(others().size()));
    went.clear(); away(); ok(went.size() == 1 && went[0][1] == 0, "put away is said once", double(went.size())); for (int f = 0; f < 400; f++, t += dt) step(t, dt); ok(others().empty(), "what one hears no more of goes", double(others().size()));
    for (uint32_t k = 0, r = 1; k < 4000; k++) { uint8_t b[96]; for (auto& v : b) r = r * 1664525u + 1013904223u, v = uint8_t(r >> 24); b[0] = 5; b[2] = uint8_t(k % 4); b[3] = 0; heard(b, int(r >> 8) % 97 < 0 ? 0 : int((r >> 8) % 97)); step(t, dt); } bool sane = true; for (auto& o : others()) sane &= isNumber(o.t.at.x + o.t.at.y + o.t.at.z + o.t.yaw); ok(sane, "nonsense does no harm", double(others().size())); forget(); use::say = keep; return bad;
}
}
