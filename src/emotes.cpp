// See emotes.h.
#include "emotes.h"
#include "gesture.h"
#include "interact.h"
#include "ring.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <cstdio>
namespace emotes {
namespace {
using ring::Pen; int id = -1; constexpr float W = .19f;      // how thick a limb is
const uint8_t POSE[9] = {gesture::WAVE, gesture::THUMB, gesture::CLAP, gesture::CHEER, gesture::BOW, gesture::SHRUG, gesture::COME, gesture::POINT, gesture::OFFER};
void head(Pen& p, vec2 at = {0, -.60f}) { p.disc(at, .235f); }
void chest(Pen& p, float up = 0) { p.box({-.34f, -.27f - up}, {.34f, .86f}, .20f); }
void wave(Pen& p) { head(p, {-.12f, -.52f}); p.box({-.46f, -.20f}, {.20f, .86f}, .20f); p.path({{.14f, -.04f}, {.52f, .02f}, {.60f, -.48f}}, W); p.disc({.61f, -.60f}, .135f); p.arc({.61f, -.55f}, .36f, -.25f, .75f, .075f); p.arc({.61f, -.55f}, .36f, -1.55f, -.62f, .075f); }
void thumb(Pen& p) {      // a fist from the side, the thumb up
    p.box({-.92f, -.02f}, {-.56f, .74f}, .07f); p.path({{-.28f, .02f}, {.02f, -.36f}, {.10f, -.74f}}, .27f); p.box({-.44f, -.06f}, {.30f, .74f}, .14f); for (int k = 0; k < 4; k++) p.line({.12f, .03f + .205f * k}, {.60f - .05f * float(k > 1) * float(k - 1), .03f + .205f * k}, .175f);
}
void clap(Pen& p) {      // two hands with their cuffs, and the sound of it
    for (float s : {-1.f, 1.f}) { p.line({s * .84f, .82f}, {s * .78f, .72f}, .34f); p.line({s * .54f, .36f}, {s * .16f, -.26f}, .31f); p.line({s * .50f, .16f}, {s * .56f, -.20f}, .15f); } p.line({0, -.64f}, {0, -.92f}, .085f); p.line({-.32f, -.56f}, {-.46f, -.80f}, .085f); p.line({.32f, -.56f}, {.46f, -.80f}, .085f);
}
void cheer(Pen& p) { head(p, {0, -.40f}); p.box({-.30f, -.08f}, {.30f, .88f}, .18f); for (float s : {-1.f, 1.f}) { p.path({{s * .24f, .06f}, {s * .60f, -.22f}, {s * .56f, -.70f}}, W); p.disc({s * .56f, -.78f}, .13f); } }
void bow(Pen& p) { p.path({{-.34f, .90f}, {-.34f, .24f}}, .30f); p.path({{-.32f, .14f}, {.14f, -.30f}}, .42f); p.disc({.50f, -.58f}, .225f); }
void shrug(Pen& p) { head(p, {0, -.52f}); p.box({-.30f, -.22f}, {.30f, .88f}, .16f); for (float s : {-1.f, 1.f}) { p.path({{s * .24f, -.10f}, {s * .44f, .34f}, {s * .74f, .12f}}, W); p.path({{s * .74f, .10f}, {s * .90f, -.06f}}, .13f); p.path({{s * .72f, .08f}, {s * .70f, -.10f}}, .09f); } }
void come(Pen& p) { head(p, {-.46f, -.56f}); p.box({-.80f, -.24f}, {-.14f, .86f}, .20f); p.path({{-.22f, .04f}, {.14f, .34f}, {.52f, .06f}}, W); p.disc({.56f, .02f}, .125f); p.path({{.90f, -.26f}, {.78f, -.54f}, {.20f, -.56f}}, .11f); p.path({{.38f, -.74f}, {.18f, -.56f}, {.38f, -.38f}}, .11f); }
void point(Pen& p) {      // the hand alone, as the thumb: a whole figure with its arm out looks as if it held a weapon
    p.box({-.94f, -.24f}, {-.62f, .56f}, .07f); p.box({-.50f, -.24f}, {.10f, .56f}, .15f); p.line({-.10f, -.13f}, {.84f, -.13f}, .21f); p.path({{-.34f, -.18f}, {-.10f, -.42f}, {.14f, -.44f}}, .17f); for (int k = 0; k < 3; k++) p.line({0, .10f + .18f * k}, {.27f - .05f * k, .10f + .18f * k}, .16f);
}
void five(Pen& p) {      // two who meet
    for (float s : {-1.f, 1.f}) { p.disc({s * .60f, -.34f}, .20f); p.box({s < 0 ? -.86f : .36f, -.06f}, {s < 0 ? -.36f : .86f, .86f}, .16f); p.path({{s * .44f, .06f}, {s * .22f, -.10f}, {s * .09f, -.52f}}, .165f); } p.line({0, -.76f}, {0, -.94f}, .08f); p.line({-.24f, -.70f}, {-.36f, -.86f}, .08f); p.line({.24f, -.70f}, {.36f, -.86f}, .08f);
}
}
void begin() {
    if (id >= 0) return; id = ring::add("Gestures", GLFW_KEY_G); ring::stays(id);
    ring::row(id, {"Wave", "To someone, or to everyone", wave, {}, nullptr}); ring::row(id, {"Thumbs up", "Good, agreed, well done", thumb, {}, nullptr}); ring::row(id, {"Clap", "Everyone nearby hears it", clap, {}, nullptr}); ring::row(id, {"Cheer", "Both arms up", cheer, {}, nullptr});
    ring::row(id, {"Bow", "A small one, from the waist", bow, {}, nullptr}); ring::row(id, {"Shrug", "No idea", shrug, {}, nullptr}); ring::row(id, {"Come here", "Calls someone over", come, {}, nullptr}); ring::row(id, {"Point", "Where you are looking", point, {}, nullptr});
    ring::row(id, {"High five", "With the person facing you", five, {}, [] { return std::string(use::faces() ? "" : "Stand face to face with someone"); }});
}
int wheel() { return id; }
uint8_t taken() { ring::Pick p; return id >= 0 && ring::taken(id, p) && p.row >= 0 && p.row < 9 ? POSE[p.row] : uint8_t(0); }
bool line(const std::string& l) { if (l.rfind("wheel ", 0)) return false; int k = -1; if (sscanf(l.c_str(), "wheel %d", &k) != 1) { ring::cancel(); return true; } begin(); const float t = 2 * PI * float(k) / 9; ring::stage(id, k < 0 ? 0 : std::sin(t) * .9f, k < 0 ? 0 : -std::cos(t) * .9f); return true; }
static int down_ = 0;
int test() {
    begin(); int bad = 0; ring::keys = [](int k) { return down_ && k == down_; }; const auto ok = [&](bool is, const char* what, int a) { bad += !is; printf("wheel  %-42s %s %d\n", what, is ? "ok  " : "FAIL", a); }; const auto go = [&](int key, float s, bool free = true) { down_ = key; for (int f = 0; f < std::max(1, int(s * 60)); f++) ring::poll(nullptr, 1 / 60.f, free); }; const auto rest = [&] { go(0, .1f); return int(taken()); };
    const int G = GLFW_KEY_G; int t;
    for (int k = 0; k < 8; k++) { go(G, .3f); const float a = 2 * PI * k / 9; for (int q = 0; q < 10; q++) ring::move(6 * std::sin(a), -6 * std::cos(a)); go(G, .1f); go(0, .02f); t = taken(); if (t != POSE[k]) ok(false, "held, pointed and let go: that field", k); rest(); } ok(true, "held, pointed and let go: each of the eight", 8); go(G, .3f); ring::move(-39, -46); t = rest(); ok(!t && !ring::busy(), "high five with nobody there: nothing", t); go(G, .1f); go(0, .1f); go(GLFW_KEY_9, .1f); t = rest(); ok(!t && ring::open(), "nor by its number; it stays and says why", t); ring::click(false); rest();
    go(G, .5f); ok(ring::open() && !(t = rest()) && !ring::open(), "let go in the middle: nothing", t); go(G, .3f); ring::move(0, -80); ring::move(0, 70); t = rest(); ok(!t, "and back in the middle: nothing", t);
    go(G, .1f); go(0, .5f); ok(ring::open() && !taken(), "a short tap leaves it open", 0); ring::move(60, 0); ring::click(true); t = rest(); ok(t == POSE[2] && !ring::busy(), "a click takes the field", t);
    go(G, .1f); go(0, .1f); go(GLFW_KEY_4, .1f); t = taken(); ok(t == POSE[3] && !ring::open(), "a number takes it at once", t); rest(); go(G, .1f); go(0, .1f); go(GLFW_KEY_RIGHT, .05f); go(0, .05f); go(GLFW_KEY_RIGHT, .05f); go(0, .05f); go(GLFW_KEY_ENTER, .05f); t = rest(); ok(t == POSE[1], "arrows and Enter", t);
    go(G, .1f); go(0, .1f); go(G, .1f); t = rest(); ok(!ring::busy() && !t, "a second tap closes it", t); go(G, .1f); go(0, .1f); ring::move(60, 0); go(GLFW_KEY_ESCAPE, .3f); ok(!ring::open() && ring::busy() && !taken(), "Esc closes it, and is for nothing else meanwhile", 0); t = rest(); ok(!ring::busy() && !t, "until it is let go", t);
    go(G, .3f); ring::move(60, 0); ring::click(false); go(G, .5f); ok(!ring::open(), "the right button closes it, also while G is held", 0); t = rest(); ok(!t, "and nothing is done", t); go(G, .3f); ring::move(60, 0); go(G, .1f, false); t = rest(); ok(!t && !ring::busy(), "a menu or a note that comes closes it", t); go(G, .3f, false); ok(!ring::busy(), "and with one open it does not come", 0); rest();
    ring::show(id); go(0, .3f); ok(ring::open(), "the button of the page opens it", 0); ring::at(.05f, 0, true); t = rest(); ok(!t && !ring::busy(), "a tap in the middle closes it", t); ring::show(id); go(0, .1f); ring::at(.08f, .235f, false); ring::at(.08f, .235f, true); t = rest(); ok(t == POSE[4] && !ring::busy(), "a tap on a field takes it", t); ring::show(id); go(0, .1f); ring::at(.45f, .1f, true); t = rest(); ok(!t && !ring::busy(), "a tap beside it closes it", t); ring::show(id); go(0, .1f); ring::show(id); t = rest(); ok(!t && !ring::busy(), "the button once more, too", t);
    down_ = G; ring::poll(nullptr, .5f, true); down_ = 0; ring::poll(nullptr, .5f, true); ok(ring::open(), "a tap is a tap where a picture takes half a second, too", 0); ring::cancel(); rest();
    ring::keys = nullptr; return bad;
}
}
