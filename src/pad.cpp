#include "pad.h"
#include <algorithm>
#include <cctype>
#include <cmath>
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
static std::string gName; static int gMake = 0; static bool gUsed = false, gThere = false;
static void called(const char* s) { gThere = true; if (!s) s = "Gamepad"; if (gName != s) gName = s, gMake = padMake(gName); }
#ifdef __EMSCRIPTEN__
#include <emscripten/html5.h>
bool padState(GLFWgamepadstate&) { return false; }
static bool rawPad(Pad& p) {
    gThere = false; if (emscripten_sample_gamepad_data() != EMSCRIPTEN_RESULT_SUCCESS) return false; const int n = emscripten_get_num_gamepads();
    for (int i = 0; i < n; i++) { EmscriptenGamepadEvent g; if (emscripten_get_gamepad_status(i, &g) != EMSCRIPTEN_RESULT_SUCCESS || !g.connected || g.numAxes < 4 || g.numButtons < 11) continue; called(g.id);
        p = {float(g.axis[0]), float(g.axis[1]), float(g.axis[2]), float(g.axis[3]), bool(g.digitalButton[0]), bool(g.digitalButton[1]), bool(g.digitalButton[2]), bool(g.digitalButton[3]), g.analogButton[7] > .3, bool(g.digitalButton[10]), bool(g.digitalButton[4]), g.analogButton[6] > .3}; if (g.numButtons > 15) p.up = g.digitalButton[12], p.down = g.digitalButton[13], p.left = g.digitalButton[14], p.right = g.digitalButton[15]; p.wheel = g.digitalButton[5]; p.stick2 = g.numButtons > 11 && g.digitalButton[11]; return true; }
    return false;
}
#else
bool padState(GLFWgamepadstate& o) {
    o = {}; o.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = o.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = -1; bool any = false;
    for (int i = GLFW_JOYSTICK_1; i <= GLFW_JOYSTICK_LAST; i++) { GLFWgamepadstate g; if (!glfwJoystickIsGamepad(i) || !glfwGetGamepadState(i, &g)) continue; bool on = !any; for (int k = 0; k < 4; k++) { on |= std::fabs(g.axes[k]) > .5f; if (std::fabs(g.axes[k]) > std::fabs(o.axes[k])) o.axes[k] = g.axes[k]; } for (int k : {GLFW_GAMEPAD_AXIS_LEFT_TRIGGER, GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER}) o.axes[k] = std::max(o.axes[k], g.axes[k]); for (int k = 0; k <= GLFW_GAMEPAD_BUTTON_LAST; k++) { on |= g.buttons[k] != 0; o.buttons[k] |= g.buttons[k]; } any = true; if (on) called(glfwGetGamepadName(i)); }
    gThere = any; if (any) { bool now = false; for (int k = 0; k <= GLFW_GAMEPAD_BUTTON_LAST; k++) now |= o.buttons[k] != 0; for (int k = 0; k < 4; k++) now |= std::fabs(o.axes[k]) > .3f; if (now) gUsed = true; } return any;
}
static bool rawPad(Pad& p) {
    GLFWgamepadstate g; if (!padState(g)) return false; auto& x = g.axes; const auto b = [&](int k) { return g.buttons[k] != 0; };
    p = {x[GLFW_GAMEPAD_AXIS_LEFT_X], x[GLFW_GAMEPAD_AXIS_LEFT_Y], x[GLFW_GAMEPAD_AXIS_RIGHT_X], x[GLFW_GAMEPAD_AXIS_RIGHT_Y], b(GLFW_GAMEPAD_BUTTON_A), b(GLFW_GAMEPAD_BUTTON_B), b(GLFW_GAMEPAD_BUTTON_X), b(GLFW_GAMEPAD_BUTTON_Y), x[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] > -.4f, b(GLFW_GAMEPAD_BUTTON_LEFT_THUMB), b(GLFW_GAMEPAD_BUTTON_LEFT_BUMPER), x[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] > -.4f, b(GLFW_GAMEPAD_BUTTON_DPAD_UP), b(GLFW_GAMEPAD_BUTTON_DPAD_DOWN), b(GLFW_GAMEPAD_BUTTON_DPAD_LEFT), b(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT), b(GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER), b(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)}; return true;
}
#endif
// Buttons that were pressed in a menu wait until they are let go: B, which shuts it, would else make one crouch, and A at "Resume" would make one jump
static bool Pad::* const BUTTON[] = {&Pad::b, &Pad::up, &Pad::down, &Pad::left, &Pad::right, /* the wheel's own end here */ &Pad::a, &Pad::x, &Pad::y, &Pad::fast, &Pad::stick, &Pad::hand, &Pad::pull, &Pad::wheel, &Pad::stick2}; static constexpr int ALL = 14, WHEEL = 5;
static bool gWait[ALL] = {}, gStick[2] = {};
void padHold(bool all) { for (int k = 0; k < (all ? ALL : WHEEL); k++) gWait[k] = true; gStick[1] = true; if (all) gStick[0] = true; }
void padSift(Pad& p) {
    for (int k = 0; k < ALL; k++) if (gWait[k]) { if (p.*BUTTON[k]) p.*BUTTON[k] = false; else gWait[k] = false; }
    for (int s = 0; s < 2; s++) if (gStick[s]) { float &x = s ? p.rx : p.lx, &y = s ? p.ry : p.ly; if (x * x + y * y > .0625f) x = y = 0; else gStick[s] = false; }
}
bool readPad(Pad& p) { if (!rawPad(p)) return false; if (p.any()) gUsed = true; padSift(p); return true; }
bool padKeyOf(const Pad& p, int key) {
    static bool other = false; const bool cross = p.up || p.down || p.left || p.right; if (p.hand) other = true; else if (!cross) other = false;      // with the left bumper the cross is for the hands, and stays so until it is let go
    switch (key) { case GLFW_KEY_BACKSPACE: return p.hand && p.down; case GLFW_KEY_V: return !other && p.up; case GLFW_KEY_LEFT_BRACKET: return !other && p.left; case GLFW_KEY_RIGHT_BRACKET: return !other && p.right; case GLFW_KEY_U: return p.pull; case GLFW_KEY_F: return p.stick2;
#ifdef __EMSCRIPTEN__
    case GLFW_KEY_Y: return !other && p.down;
#else
    case GLFW_KEY_TAB: return !other && p.down;
#endif
    } return false;
}
bool padKey(int key) {
    switch (key) { case GLFW_KEY_BACKSPACE: case GLFW_KEY_V: case GLFW_KEY_LEFT_BRACKET: case GLFW_KEY_RIGHT_BRACKET: case GLFW_KEY_U: case GLFW_KEY_F: case GLFW_KEY_Y: case GLFW_KEY_TAB: break; default: return false; }
    Pad p; return readPad(p) && padKeyOf(p, key);
}
bool padUsed() { return gUsed; } void padUsed(bool on) { gUsed = on; }
int padMake(const std::string& name) {
    std::string s; for (unsigned char c : name) s += char(std::tolower(c)); const auto has = [&](const char* w) { return s.find(w) != std::string::npos; }; if (s.empty()) return 0;
    if (has("nintendo") || has("switch") || has("joy-con") || has("joycon") || has("057e")) return 1; if (has("playstation") || has("dualshock") || has("dualsense") || has("sony") || has("ps3") || has("ps4") || has("ps5") || has("054c") || s == "wireless controller") return 2; return 3;
}
const char* padName(PadButton b, int make) {
    static const char* N[3][12] = {{"A", "B", "X", "Y", "L", "R", "ZL", "ZR", "-", "+", "left stick", "right stick"}, {"Cross", "Circle", "Square", "Triangle", "L1", "R1", "L2", "R2", "Create", "Options", "L3", "R3"}, {"A", "B", "X", "Y", "LB", "RB", "LT", "RT", "View", "Menu", "left stick", "right stick"}};
    if (!make) make = gMake; return N[make == 1 ? 0 : make == 2 ? 1 : 2][b];
}
std::string padSays() { if (!gThere) return "No gamepad found. Plug one in, it works at once"; std::string s; for (char c : gName) s += c >= 32 && c < 127 ? c : ' '; return s.size() > 44 ? s.substr(0, 44) : s; }
