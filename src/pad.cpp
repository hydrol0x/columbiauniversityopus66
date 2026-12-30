#include "pad.h"
#include <algorithm>
#ifdef __EMSCRIPTEN__
#include <emscripten/html5.h>
bool readPad(Pad& p) {
    if (emscripten_sample_gamepad_data() != EMSCRIPTEN_RESULT_SUCCESS) return false; const int n = emscripten_get_num_gamepads();
    for (int i = 0; i < n; i++) { EmscriptenGamepadEvent g; if (emscripten_get_gamepad_status(i, &g) != EMSCRIPTEN_RESULT_SUCCESS || !g.connected || g.numAxes < 4 || g.numButtons < 11) continue;
        p = {float(g.axis[0]), float(g.axis[1]), float(g.axis[2]), float(g.axis[3]), bool(g.digitalButton[0]), bool(g.digitalButton[1]), bool(g.digitalButton[2]), bool(g.digitalButton[3]), g.digitalButton[5] || g.analogButton[7] > .3, bool(g.digitalButton[10]), bool(g.digitalButton[4]), g.analogButton[6] > .3}; if (g.numButtons > 15) p.up = g.digitalButton[12], p.down = g.digitalButton[13], p.left = g.digitalButton[14], p.right = g.digitalButton[15]; return true; }
    return false;
}
#else
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include "vr.h"
#include <cmath>
// Two halves of a pair of controllers may be two gamepads: whatever any of them says counts, of a stick the larger push
bool padState(GLFWgamepadstate& o) {
    o = {}; o.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = o.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = -1; bool any = false;
    for (int i = GLFW_JOYSTICK_1; i <= GLFW_JOYSTICK_LAST; i++) { GLFWgamepadstate g; if (!glfwJoystickIsGamepad(i) || !glfwGetGamepadState(i, &g)) continue; any = true; for (int k = 0; k < 4; k++) if (std::fabs(g.axes[k]) > std::fabs(o.axes[k])) o.axes[k] = g.axes[k]; for (int k : {GLFW_GAMEPAD_AXIS_LEFT_TRIGGER, GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER}) o.axes[k] = std::max(o.axes[k], g.axes[k]); for (int k = 0; k <= GLFW_GAMEPAD_BUTTON_LAST; k++) o.buttons[k] |= g.buttons[k]; }
    if (vr::on()) vr::touch(o), any = true; return any;
}
bool readPad(Pad& p) {
    GLFWgamepadstate g; if (!padState(g)) return false; auto& x = g.axes; auto& b = g.buttons;
        p = {x[GLFW_GAMEPAD_AXIS_LEFT_X], x[GLFW_GAMEPAD_AXIS_LEFT_Y], x[GLFW_GAMEPAD_AXIS_RIGHT_X], x[GLFW_GAMEPAD_AXIS_RIGHT_Y], b[GLFW_GAMEPAD_BUTTON_A] != 0, b[GLFW_GAMEPAD_BUTTON_B] != 0, b[GLFW_GAMEPAD_BUTTON_X] != 0, b[GLFW_GAMEPAD_BUTTON_Y] != 0, b[GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER] || x[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] > -.4f, b[GLFW_GAMEPAD_BUTTON_LEFT_THUMB] != 0, b[GLFW_GAMEPAD_BUTTON_LEFT_BUMPER] != 0, x[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] > -.4f, b[GLFW_GAMEPAD_BUTTON_DPAD_UP] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_DOWN] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_LEFT] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] != 0}; if (vr::on()) p.rx = p.ry = 0, p.y = false; /* the head looks round; turning and centring are vr.cpp's */ return true;
}
#endif
