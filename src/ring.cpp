#include "ring.h"
#include "keymap.h"
#include "pad.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
namespace ring {
namespace {
struct Wheel { std::string name; int key, button; bool stays = false; std::vector<Row> rows; std::vector<int> kind; int held = -1, last = -1; };
struct State { std::vector<Wheel> all; int on = -1, at = -1, took = -1; Pick pick; vec2 dir{0, 0}; float since = 0, seen = 0; bool fingers = false, shut = false, down = false, byHand = false, still = false, stay = false /* without a key that is held */, again = false /* its key was let go since */, enter = false; int digit = 0, polls = 0 /* pictures since it was opened: where one takes longer than a tap, the key is found up in the first of them */; float grow[12] = {}, big = 1, unit = 1 /* what sizes go by, in heights of the picture */; };
State& S() { static State s; return s; }
constexpr float TAP = .20f, REACH = 90, DEAD = 24;      // seconds; units of the mouse
constexpr vec4 GLASS{.05f, .07f, .10f, .74f}, BLUE{.725f, .851f, .922f, .96f}, WHITE{1, 1, 1, 1}, INK{.04f, .09f, .15f, 1};
vec4 blend(vec4 a, vec4 b, float t) { return {mixf(a.x, b.x, t), mixf(a.y, b.y, t), mixf(a.z, b.z, t), mixf(a.w, b.w, t)}; }
void vert(std::vector<float>& v, vec2 p, vec4 c) { v.insert(v.end(), {p.x, p.y, -1, -1, c.x, c.y, c.z, c.w}); }
void tri(std::vector<float>& v, vec2 a, vec2 b, vec2 c, vec4 p, vec4 q, vec4 r) { vert(v, a, p); vert(v, b, q); vert(v, c, r); }
void quad(std::vector<float>& v, vec2 a, vec2 b, vec2 c, vec2 d, vec4 p, vec4 q) { tri(v, a, b, c, p, p, q); tri(v, a, c, d, p, q, q); }      // p at a and b, q at c and d
vec2 on(vec2 m, float r, float t) { return {m.x + r * std::sin(t), m.y - r * std::cos(t)}; }      // t from the top, clockwise
void field(std::vector<float>& v, vec2 m, float r0, float r1, float t0, float t1, float gap, vec4 c) {      // one field of the ring: the gap is as wide inside as outside, every edge is soft over a pixel
    const int n = std::max(4, int((t1 - t0) * 24)); vec4 z = c; z.w = 0; const auto in = [&](float r, int k, float more) { const float g = (gap / 2 + more) / r; return on(m, r, mixf(t0 + g, t1 - g, float(k) / n)); };
    for (int k = 0; k < n; k++) { quad(v, in(r0 + .5f, k, .5f), in(r0 + .5f, k + 1, .5f), in(r1 - .5f, k + 1, .5f), in(r1 - .5f, k, .5f), c, c); quad(v, in(r1 - .5f, k, .5f), in(r1 - .5f, k + 1, .5f), in(r1 + .5f, k + 1, -.5f), in(r1 + .5f, k, -.5f), c, z); quad(v, in(r0 + .5f, k, .5f), in(r0 + .5f, k + 1, .5f), in(r0 - .5f, k + 1, -.5f), in(r0 - .5f, k, -.5f), c, z); }
    for (int e = 0; e < 2; e++) quad(v, in(r0 + .5f, e ? n : 0, .5f), in(r1 - .5f, e ? n : 0, .5f), in(r1 + .5f, e ? n : 0, -.5f), in(r0 - .5f, e ? n : 0, -.5f), c, z);
}
void open(State& s, int k) { s.on = k; s.at = -1; s.dir = {0, 0}; s.since = 0; s.polls = 0; s.digit = 0; s.byHand = s.stay = s.again = false; s.enter = true; }
void point(State& s) { const Wheel& w = s.all[s.on]; const int n = int(w.rows.size()); if (!n || length(s.dir) < DEAD) { if (!s.byHand) s.at = -1; return; } s.byHand = false; float t = std::atan2(s.dir.x, -s.dir.y); if (t < 0) t += 2 * PI; s.at = int(t / (2 * PI) * n + .5f) % n; }
void close(State& s, bool take) { if (s.on < 0) return; Wheel& w = s.all[s.on]; if (take && s.stay && s.at >= 0 && w.rows[s.at].no && !w.rows[s.at].no().empty()) return; /* it says why not, and stays */ if (take) { if ((s.since < TAP || s.polls < 3 /* a struck key is shown to one picture more */) && s.at < 0 && !w.stays) { s.took = s.on; s.pick = {-1, w.last >= 0 ? w.kind[w.last] : 0}; } else if (s.at >= 0 && (!w.rows[s.at].no || w.rows[s.at].no().empty())) { s.took = s.on; s.pick = {s.at, w.kind[s.at]}; w.last = s.at; } } s.shut = true; s.stay = false; }
}
void Pen::tri(vec2 a, vec2 b, vec2 c) { const auto q = [&](vec2 p) { return vec2{at.x + p.x * size, at.y + p.y * size}; }; ring::tri(v, q(a), q(b), q(c), col, col, col); }
void Pen::disc(vec2 m, float r) { const vec2 c{at.x + m.x * size, at.y + m.y * size}; const float R = r * size; vec4 z = col; z.w = 0; const int n = R < 6 ? 16 : R < 60 ? 32 : 128; for (int k = 0; k < n; k++) { const float a = 2 * PI * k / n, b = 2 * PI * (k + 1) / n; ring::tri(v, c, on(c, R - .5f, a), on(c, R - .5f, b), col, col, col); quad(v, on(c, R - .5f, a), on(c, R - .5f, b), on(c, R + .5f, b), on(c, R + .5f, a), col, z); } }
void Pen::arc(vec2 m, float r, float from, float to, float w) { const vec2 c{at.x + m.x * size, at.y + m.y * size}; const float R = r * size, i = std::max(.2f, w * size / 2 - .5f), o = i + 1; vec4 z = col; z.w = 0; const int n = std::max(4, int(std::fabs(to - from) * 6)); for (int k = 0; k < n; k++) { const float a = mixf(from, to, float(k) / n), b = mixf(from, to, float(k + 1) / n); quad(v, on(c, R - i, a), on(c, R - i, b), on(c, R + i, b), on(c, R + i, a), col, col); quad(v, on(c, R + i, a), on(c, R + i, b), on(c, R + o, b), on(c, R + o, a), col, z); quad(v, on(c, R - i, a), on(c, R - i, b), on(c, R - o, b), on(c, R - o, a), col, z); } }
void Pen::loop(vec2 m, float r, float w) { arc(m, r, 0, 2 * PI, w); }
void Pen::line(vec2 a, vec2 b, float w) {
    const vec2 p{at.x + a.x * size, at.y + a.y * size}, q{at.x + b.x * size, at.y + b.y * size}; vec2 d{q.x - p.x, q.y - p.y}; const float l = std::max(1e-3f, length(d)); const vec2 n{-d.y / l, d.x / l}; const float i = std::max(.2f, w * size / 2 - .5f), o = i + 1; vec4 z = col; z.w = 0; const auto e = [&](vec2 u, float s) { return vec2{u.x + n.x * s, u.y + n.y * s}; };
    quad(v, e(p, -i), e(q, -i), e(q, i), e(p, i), col, col); quad(v, e(p, i), e(q, i), e(q, o), e(p, o), col, z); quad(v, e(p, -i), e(q, -i), e(q, -o), e(p, -o), col, z); disc(a, w / 2); disc(b, w / 2);
}
void Pen::path(std::initializer_list<vec2> p, float w, bool shut) { const vec2* q = p.begin(); const size_t n = p.size(); for (size_t k = 0; k + 1 < n; k++) line(q[k], q[k + 1], w); if (shut && n > 2) line(q[n - 1], q[0], w); }
void Pen::box(vec2 a, vec2 b, float r) { r = std::min(r, std::min(b.x - a.x, b.y - a.y) / 2); if (r <= 0) { tri(a, {b.x, a.y}, b); tri(a, b, {a.x, b.y}); return; } box({a.x + r, a.y}, {b.x - r, b.y}); box({a.x, a.y + r}, {a.x + r, b.y - r}); box({b.x - r, a.y + r}, {b.x, b.y - r}); for (vec2 m : {vec2{a.x + r, a.y + r}, vec2{b.x - r, a.y + r}, vec2{b.x - r, b.y - r}, vec2{a.x + r, b.y - r}}) disc(m, r); }

bool (*keys)(int) = nullptr;
int add(const char* name, int key, int pad) { auto& s = S(); Wheel w; w.name = name; w.key = key; w.button = pad; s.all.push_back(std::move(w)); return int(s.all.size()) - 1; }
void row(int k, Row r) { auto& w = S().all[k]; if (w.rows.size() < 12) { w.rows.push_back(std::move(r)); w.kind.push_back(0); } }
void poll(GLFWwindow* win, float dt, bool free) {
    auto& s = S(); if ((!win && !keys) || s.still) return; const auto K = [&](int k) { return keys ? keys(k) : glfwGetKey(win, k) == GLFW_PRESS; }; GLFWgamepadstate g{}; bool pad = false;
#ifndef __EMSCRIPTEN__
    pad = padState(g);
#endif
    const auto want = [&](const Wheel& w) { return K(keymap::at(w.key)) || (pad && w.button >= 0 && g.buttons[w.button]); };
    if (s.shut) { bool any = K(GLFW_KEY_ESCAPE) || K(GLFW_KEY_ENTER); for (auto& w : s.all) any |= want(w); s.on = -1; if (!any) s.shut = false; return; }
    if (s.on < 0) { if (free) for (int k = 0; k < int(s.all.size()); k++) if (!s.all[k].rows.empty() && want(s.all[k])) { open(s, k); break; } return; }
    if (!free || K(GLFW_KEY_ESCAPE)) { close(s, false); return; } s.since += dt; s.polls++; const int n = int(s.all[s.on].rows.size());
    if (pad) { const float x = g.axes[GLFW_GAMEPAD_AXIS_RIGHT_X], y = g.axes[GLFW_GAMEPAD_AXIS_RIGHT_Y]; if (x * x + y * y > .3f) { s.dir = {x * REACH, y * REACH}; point(s); } }
    if (pad) { padHold(false); static bool was = false; const int turn = g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] - g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_LEFT]; if (turn && !was) wheel(float(-turn)); was = turn; if (g.buttons[GLFW_GAMEPAD_BUTTON_B]) { close(s, false); return; } }
    int d = 0; for (int k = 0; k < 9; k++) if (K(GLFW_KEY_1 + k)) d = k + 1; if (K(GLFW_KEY_LEFT)) d = -1; if (K(GLFW_KEY_RIGHT)) d = -2; if (d != s.digit) { s.digit = d; if (d > 0 && d <= n) { s.at = d - 1; s.byHand = true; s.dir = {0, 0}; if (s.stay) { close(s, true); return; } } if (d < 0) { s.at = s.at < 0 ? 0 : (s.at + (d == -2 ? 1 : n - 1)) % n; s.byHand = true; s.dir = {0, 0}; } }
    const bool enter = K(GLFW_KEY_ENTER), now = enter && !s.enter; s.enter = enter; if (now && s.at >= 0) { close(s, true); return; }
    if (s.stay) { if (!want(s.all[s.on])) s.again = true; else if (s.again) close(s, false); return; }
    if (!want(s.all[s.on])) { if ((s.since < TAP || s.polls < 3 /* a struck key is shown to one picture more */) && s.at < 0 && s.all[s.on].stays) s.stay = s.again = true; else close(s, true); }
}
bool move(float dx, float dy) { auto& s = S(); if (s.on < 0) return false; s.dir = {s.dir.x + dx, s.dir.y + dy}; if (const float l = length(s.dir); l > REACH) s.dir = {s.dir.x * REACH / l, s.dir.y * REACH / l}; point(s); return true; }
bool wheel(float c) { auto& s = S(); if (s.on < 0) return false; auto& w = s.all[s.on]; if (s.at >= 0 && w.rows[s.at].kinds.size() > 1 && c) { const int n = int(w.rows[s.at].kinds.size()); w.kind[s.at] = (w.kind[s.at] + (c < 0 ? 1 : n - 1)) % n; } return true; }
void touch(int k, float dx, float dy, bool up) { auto& s = S(); if (s.on != k) { if (up) return; open(s, k); } s.since = 1; s.dir = {dx * REACH, dy * REACH}; point(s); if (up) close(s, true), s.on = -1, s.shut = false; }
void stays(int k) { S().all[k].stays = true; }
void show(int k) { auto& s = S(); if (s.on >= 0) { close(s, false); return; } if (s.shut) return; open(s, k); s.stay = true; s.since = 1; }
bool click(bool left) { auto& s = S(); if (s.on < 0) return false; if (!left) close(s, false); else if (s.stay) close(s, s.at >= 0); return true; }
void at(float x, float y, bool up) { auto& s = S(); if (s.on < 0 || s.shut) return; x /= s.unit; y /= s.unit; const float r = std::sqrt(x * x + y * y); s.dir = {0, 0}; if (r > .10f && r < .40f) s.dir = {x / r * REACH, y / r * REACH}; s.byHand = false; point(s); if (up) close(s, s.at >= 0); /* in the middle or outside: none */ }
void cancel() { auto& s = S(); s.still = false; close(s, false); }
bool busy() { return S().on >= 0 || S().shut; }
bool open() { return S().on >= 0 && !S().shut; }
float pace() {
#ifdef __EMSCRIPTEN__
    return 1;
#else
    return open() && S().since > TAP ? 1 / 3.f : 1.f;
#endif
}
bool taken(int k, Pick& p) { auto& s = S(); if (s.took != k) return false; p = s.pick; s.took = -1; return true; }
void holds(int k, int r) { S().all[k].held = r; }
void stage(int k, float dx, float dy) { auto& s = S(); open(s, k); s.since = 1; s.still = true; s.seen = 1; s.dir = {dx * REACH, dy * REACH}; point(s); for (int q = 0; q < 12; q++) s.grow[q] = q == s.at; }
void larger(float k, bool fingers) { S().big = k; S().fingers = fingers; }
void draw(std::vector<float>& v, int W, int full, float dt, panel::Text text) {
    auto& s = S(); const int H = int(std::min(full * s.big, W * 1.45f)); s.unit = float(H) / std::max(1, full); static int shown = 0; const bool there = s.on >= 0 && !s.shut && s.since > TAP * .5f; if (there) shown = s.on; s.seen = s.still ? 1 : clampf(s.seen + (there ? dt : -dt) / .11f, 0, 1); if (s.seen <= 0 || shown >= int(s.all.size())) return;
    const Wheel& w = s.all[shown]; const int n = int(w.rows.size()); if (!n) return; const float e = s.seen * s.seen * (3 - 2 * s.seen), R1 = .31f * H * (.94f + .06f * e), R0 = .17f / .31f * R1; const vec2 m{W * .5f, full * .5f}; const float step = 2 * PI / n; const auto fade = [&](vec4 c, float q = 1) { c.w *= e * q; return c; };
    quad(v, {0, 0}, {float(W), 0}, {float(W), float(full)}, {0, float(full)}, {0, 0, 0, .30f * e}, {0, 0, 0, .30f * e});
    { Pen p{v, m, 1, fade(GLASS, .80f)}; p.disc({0, 0}, R0 - .012f * H); }
    const auto put = [&](const std::string& t, float x, float y, float px, vec4 c, float room) { std::vector<float> none; const float C[4] = {c.x, c.y, c.z, c.w}; if (const float tw = text(none, 0, 0, px, t, C, true); tw > room) px *= room / tw; const float tw = text(none, 0, 0, px, t, C, true); text(v, x - tw / 2, y - px * .5f, px, t, C, false); };
    for (int k = 0; k < n; k++) {
        const bool here = k == s.at && s.on == shown; s.grow[k] = s.still ? float(here) : s.grow[k] + (float(here) - s.grow[k]) * (1 - std::exp(-dt * 22)); const float q = s.grow[k], t = k * step; const std::string no = w.rows[k].no ? w.rows[k].no() : ""; const float dim = no.empty() ? 1.f : .38f; vec4 c = blend(GLASS, BLUE, no.empty() ? q : q * .35f);
        field(v, m, R0, R1 * (1 + .04f * q), t - step / 2, t + step / 2, std::max(3.f, .0035f * H), fade(c)); const float r = (R0 + R1) / 2 * (1 + .02f * q), px = std::min(.021f * H, r * step * .20f); vec2 at = on(m, r, t); const vec4 ink = blend(WHITE, INK, no.empty() ? q : 0);
        if (w.rows[k].draw) { Pen p{v, {at.x, at.y - px * .55f}, std::min(.040f * H, r * step * .27f), fade(no.empty() ? ink : vec4{.50f, .55f, .61f, 1})}; /* not by its alpha: parts lie over each other */ w.rows[k].draw(p); } put(w.rows[k].name, at.x, at.y + (w.rows[k].draw ? std::min(.048f * H, r * step * .34f) : 0), px, fade(ink, dim * .95f), std::min(r * step * .86f, (R1 - R0) * 1.25f));
        if (s.stay && !s.fingers && k < 9) put(std::to_string(k + 1), on(m, R1 * (1 + .04f * q) - .020f * H, t + step * .36f).x, on(m, R1 * (1 + .04f * q) - .020f * H, t + step * .36f).y, .0165f * H, fade(ink, .6f * dim), .1f * H);
        if (k == w.held) { Pen p{v, on(m, R1 * (1 + .04f * q) - .011f * H, t), 1, fade(ink)}; p.disc({0, 0}, .0035f * H); }
    }
    if (s.on == shown && length(s.dir) > 4) { const float l = length(s.dir) / REACH; Pen p{v, {m.x + s.dir.x / REACH * (R0 - .035f * H), m.y + s.dir.y / REACH * (R0 - .035f * H)}, 1, fade(BLUE, .35f + .65f * l)}; p.disc({0, 0}, .0045f * H); }
    const float room = R0 * 1.55f; if (s.at >= 0 && s.at < n) {
        const Row& r = w.rows[s.at]; const std::string no = r.no ? r.no() : "", l = no.empty() ? keymap::hint(r.line) : no; put(r.name, m.x, m.y - .030f * H, .034f * H, fade(WHITE), room); std::vector<std::string> L(1); std::vector<float> none; const float C[4] = {1, 1, 1, 1}, px = .0185f * H; size_t a = 0; while (a < l.size()) { size_t b = l.find(' ', a); if (b == std::string::npos) b = l.size(); const std::string wd = l.substr(a, b - a), more = L.back().empty() ? wd : L.back() + " " + wd; if (!L.back().empty() && text(none, 0, 0, px, more, C, true) > room) L.push_back(wd); else L.back() = more; a = b + 1; }
        for (size_t k = 0; k < std::min<size_t>(3, L.size()); k++) { put(L[k], m.x, m.y + (.012f + .024f * k) * H, px, fade(no.empty() ? vec4{.86f, .90f, .94f, 1} : vec4{1, .78f, .52f, 1}), room); } if (r.kinds.size() > 1) { put(r.kinds[size_t(w.kind[s.at]) % r.kinds.size()], m.x, m.y + .088f * H, .019f * H, fade(BLUE), room); put(padUsed() ? "D-pad left or right to change" : "Scroll to change", m.x, m.y + .110f * H, .014f * H, fade(WHITE, .6f), room * .8f); }
    } else { put(w.name, m.x, m.y - .012f * H, .030f * H, fade(WHITE), room); put(s.fingers ? "Tap to choose" : s.stay ? "Click or press a number" : "Point, then release", m.x, m.y + .022f * H, .0175f * H, fade(WHITE, .7f), room); }
}
}
