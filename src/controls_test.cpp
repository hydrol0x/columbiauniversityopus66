// CONTROLSTEST=1: what menu, keys and gamepad decide, without a window and without the world (keymap.h, pad.h, grade.h)
#include "grade.h"
#include "keymap.h"
#include "pad.h"
#define GLFW_INCLUDE_NONE
#include <cmath>
#include <GLFW/glfw3.h>
#include <cstdio>
#include <set>
void padSift(Pad& p); bool padKeyOf(const Pad& p, int key);
int controlsTest() {
    int bad = 0, n = 0; const auto is = [&](bool ok, const char* what) { n++; if (!ok) bad++, printf("WRONG: %s\n", what); };
    {      // every key keeps a place of its own, whatever is given to whom
        using namespace keymap; reset(); is(at(GLFW_KEY_V) == GLFW_KEY_V && !changed(), "as at the start"); is(give(GLFW_KEY_V, GLFW_KEY_J) && at(GLFW_KEY_V) == GLFW_KEY_J && at(GLFW_KEY_J) == GLFW_KEY_V, "V and J change places"); is(name(GLFW_KEY_V) == "J" && line("M for the map, V for the weather") == "M for the map, J for the weather", "help says the new key");
        is(!give(GLFW_KEY_V, GLFW_KEY_W) && !give(GLFW_KEY_V, GLFW_KEY_SPACE) && !give(GLFW_KEY_V, GLFW_KEY_1) && !give(GLFW_KEY_W, GLFW_KEY_M), "walking keys and digits stay"); is(give(GLFW_KEY_V, GLFW_KEY_F5) && give(GLFW_KEY_B, GLFW_KEY_V) && at(GLFW_KEY_B) == GLFW_KEY_V, "a free key, and back into the hole");
        unsigned r = 7; bool all = true; for (int k = 0; k < 4000; k++) { r = r * 1103515245u + 12345u; give(int(r >> 16) % 350, int(r >> 3) % 350); std::set<int> used; int c = 0; for (int q = 0; q <= GLFW_KEY_LAST; q++) if (can(q)) used.insert(at(q)), c++; all &= int(used.size()) == c; } is(all, "two things never share a key"); reset(); is(!changed() && at(GLFW_KEY_B) == GLFW_KEY_B, "all as at the start again");
        is(line("W A S D to walk, mouse to look") == "W A S D to walk, mouse to look" && single("7, 8, 9") == 0 && single("Tab") == GLFW_KEY_TAB, "what is no single key");
    }
    {      // a button that shut the menu does nothing in the world until it was let go
        Pad p; p.a = true; padHold(true); Pad q = p; padSift(q); is(!q.a, "A at Resume does not jump"); q = Pad(); padSift(q); q = p; padSift(q); is(q.a, "the next A does"); padHold(true); q = Pad(); q.lx = 1; padSift(q); is(q.lx == 0, "nor does the stick walk"); q = Pad(); padSift(q); q.lx = 1; padSift(q); is(q.lx == 1, "until it was in the middle");
        q = Pad(); padSift(q); padHold(false); q = Pad(); q.lx = 1; q.rx = 1; q.fast = true; padSift(q); is(q.lx == 1 && q.fast && q.rx == 0, "with the wheel open one walks on"); q = Pad(); padSift(q);
        Pad c; c.up = true; is(padKeyOf(c, GLFW_KEY_V) && !padKeyOf(c, GLFW_KEY_TAB), "up: weather"); c.hand = true; is(!padKeyOf(c, GLFW_KEY_V), "with the left bumper up is for the hands"); c.hand = false; is(!padKeyOf(c, GLFW_KEY_V), "also when the bumper is let go first"); c.up = false; padKeyOf(c, GLFW_KEY_V); c.left = true; is(padKeyOf(c, GLFW_KEY_LEFT_BRACKET), "left: clock back"); c = Pad(); c.hand = c.down = true; is(padKeyOf(c, GLFW_KEY_BACKSPACE) && !padKeyOf(c, GLFW_KEY_TAB), "bumper and down: take back");
        padKeyOf(Pad(), 0); is(padMake("Sony DualSense Wireless Controller") == 2 && padMake("Nintendo Switch Pro Controller") == 1 && padMake("Xbox 360 Controller") == 3 && padMake("045e-02fd-Vendor: 045e") == 3 && padMake("054c-0ce6-Wireless Controller") == 2, "makes"); is(std::string(padName(PAD_X, 2)) == "Square", "names");
    }
    {      // the first choice of the quality; what is strong, or unknown, stays as it always was
        using namespace grade; static const struct { const char* card; int video, memory; bool apple; int want; } M[] = {{"NVIDIA GeForce RTX 4070/PCIe/SSE2", 12282, 32000, false, HIGH}, {"NVIDIA GeForce RTX 3050 Laptop GPU/PCIe/SSE2", 4096, 16000, false, MEDIUM}, {"NVIDIA GeForce GTX 1050/PCIe/SSE2", 2048, 16000, false, LOW}, {"NVIDIA GeForce MX150/PCIe/SSE2", 4096, 16000, false, LOW}, {"AMD Radeon RX 7800 XT", 15900, 32000, false, HIGH}, {"AMD Radeon(TM) Graphics", 480, 16000, false, LOW}, {"AMD Radeon 780M Graphics", 2000, 32000, false, MEDIUM},
            {"Intel(R) UHD Graphics 620", 0, 8000, false, LOWEST}, {"Intel(R) Iris(R) Xe Graphics", 0, 16000, false, LOW}, {"Intel(R) Arc(TM) A770 Graphics", 0, 32000, false, HIGH}, {"Apple M1", 0, 8192, true, MEDIUM}, {"Apple M3", 0, 16384, true, MEDIUM}, {"Apple M3 Pro", 0, 18432, true, HIGH}, {"Apple M4", 0, 16384, true, HIGH}, {"Apple M5", 0, 16384, true, HIGH}, {"Apple M4", 0, 8192, true, MEDIUM}, {"Apple M2 Max", 0, 65536, true, HIGH}, {"llvmpipe (LLVM 17.0.6, 256 bits)", 0, 16000, false, LOWEST}, {"Some new card", 0, 16000, false, HIGH}, {"NVIDIA GeForce RTX 4070", 12282, 6000, false, LOW}};
        for (auto& m : M) { const int g = guess({m.card, m.video, m.memory, m.apple}); is(g == m.want, m.card); }
        const auto after = [](double ms, bool plain, double menuEvery) { Slow s; double t = 0, open = 0; for (; t < 120; t += ms / 1000) { open += ms / 1000; const bool menu = menuEvery > 0 && std::fmod(open, menuEvery) < .5; if (s.next(ms / 1000, plain && !menu)) return t; } return -1.; };      // seconds until one level less is taken
        is(after(33, true, 0) < 0 && after(45, true, 0) < 0, "22 pictures a second and more: nothing changes"); { const double t = after(60, true, 0); is(t > 17 && t < 20, "16 a second: one level less after eight seconds and ten"); } is(after(60, false, 0) < 0 && after(60, true, 9) < 0, "not while something else is the brake, nor when the menu was open in between");
        { Slow s; bool down = false; for (int k = 0; k < 4000; k++) down |= s.next(k % 300 == 7 ? .1 : .02, true); is(!down, "single stalls are no reason"); }
    }
    notice::say("weather: fog", "Backspace takes it back"); is(notice::last() == "Weather: fog | Backspace takes it back", "notice"); printf("menu, keys, gamepad: %d of %d as they should be\n", n - bad, n); return bad ? 1 : 0;
}
