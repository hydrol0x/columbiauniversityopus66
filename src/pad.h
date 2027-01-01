// The gamepad, in the browser too: whatever is plugged in counts, of a stick the larger push. Which button does what stands in keymap.cpp (page "Gamepad" of the menu).
#pragma once
#include <string>
struct GLFWgamepadstate;
struct Pad { float lx = 0, ly = 0, rx = 0, ry = 0; bool a = false, b = false, x = false, y = false, fast = false /* right trigger */, stick = false, hand = false /* left bumper */, pull = false /* left trigger */, up = false, down = false, left = false, right = false /* the cross */, wheel = false /* right bumper */, stick2 = false /* the right stick, pressed */; bool any() const { return a || b || x || y || fast || stick || hand || pull || up || down || left || right || wheel || stick2 || lx * lx + ly * ly > .06f || rx * rx + ry * ry > .06f; } };      // sticks -1..1, right and down positive
bool readPad(Pad& p);              // for walking: without what still belongs to a menu, see padHold
bool padState(GLFWgamepadstate& g);      // natively: everything as it is, for menu, map and wheel
void padHold(bool all);            // a menu or the map has the pad now (all), or the wheel has the right stick, the cross and B: what is pressed then does nothing in the world until it has been let go
bool padKey(int key);              // is this key of the keyboard pressed by a button? The cross, the left trigger and the right stick stand for keys, so one place decides what a key does
bool padUsed(); void padUsed(bool on);      // is the pad what was touched last?
enum PadButton { PAD_A, PAD_B, PAD_X, PAD_Y, PAD_LB, PAD_RB, PAD_LT, PAD_RT, PAD_BACK, PAD_START, PAD_LS, PAD_RS };
int padMake(const std::string& name);      // 0 none, 1 Nintendo, 2 PlayStation, 3 Xbox and all others
const char* padName(PadButton b, int make = 0);      // as it is written on the pad in use, or on one of that make
std::string padSays();             // its name, or that there is none
