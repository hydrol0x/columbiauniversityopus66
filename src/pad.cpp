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
#ifdef WITH_SDL
#define SDL_MAIN_HANDLED
#include <SDL3/SDL.h>
#include <SDL3/SDL_main.h>      // SDL_SetMainReady
#include <chrono>
#include <map>
#include <mutex>
#include <thread>
static Held& gSeen = *new Held; /* never taken down, like the thread itself */ static int gSeenNo = 0;      // of the thread that reads them

static bool sdlPads(GLFWgamepadstate& o) {      // buttons go by the letter that is printed on them: Nintendo's A sits where others have B
    static bool there = false, tried = false; static auto& open = *new std::map<SDL_JoystickID, SDL_Gamepad*>; /* never taken down: the thread goes on until the program is gone */ static double last = -9;
    if (!tried) { tried = true; SDL_SetMainReady(); for (const char* h : {SDL_HINT_JOYSTICK_THREAD, SDL_HINT_JOYSTICK_ALLOW_BACKGROUND_EVENTS, SDL_HINT_JOYSTICK_HIDAPI, SDL_HINT_JOYSTICK_HIDAPI_JOY_CONS, SDL_HINT_JOYSTICK_HIDAPI_COMBINE_JOY_CONS, SDL_HINT_JOYSTICK_HIDAPI_VERTICAL_JOY_CONS}) SDL_SetHint(h, "1"); there = SDL_Init(SDL_INIT_GAMEPAD); if (!there) vr::say("Gamepads: %s", SDL_GetError()); }
    if (!there) return false; SDL_UpdateGamepads(); int n = 0; if (SDL_JoystickID* id = SDL_GetGamepads(&n)) { for (int k = 0; k < n; k++) if (!open.count(id[k])) if (SDL_Gamepad* p = SDL_OpenGamepad(id[k])) { open[id[k]] = p; vr::say("Controller: %s", SDL_GetGamepadName(p)); } SDL_free(id); }
    bool any = false; for (auto i = open.begin(); i != open.end();) { SDL_Gamepad* p = i->second; if (!SDL_GamepadConnected(p)) { vr::say("A controller has gone"); SDL_CloseGamepad(p); i = open.erase(i); continue; } any = true; ++i; bool used = false; for (int k = 0; k < SDL_GAMEPAD_AXIS_COUNT; k++) used |= std::abs(SDL_GetGamepadAxis(p, SDL_GamepadAxis(k))) > 14000; for (int k = 0; k < SDL_GAMEPAD_BUTTON_COUNT; k++) used |= SDL_GetGamepadButton(p, SDL_GamepadButton(k));
        if (used || !gSeen.kind) { const char* s = SDL_GetGamepadName(p); gSeenNo++; gSeen.name = s ? s : "Controller"; switch (SDL_GetGamepadType(p)) { case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_PRO: case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_LEFT: case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_RIGHT: case SDL_GAMEPAD_TYPE_NINTENDO_SWITCH_JOYCON_PAIR: gSeen.kind = 1; break; case SDL_GAMEPAD_TYPE_PS3: case SDL_GAMEPAD_TYPE_PS4: case SDL_GAMEPAD_TYPE_PS5: gSeen.kind = 2; break; default: gSeen.kind = 3; } }
        static const SDL_GamepadAxis A[6] = {SDL_GAMEPAD_AXIS_LEFTX, SDL_GAMEPAD_AXIS_LEFTY, SDL_GAMEPAD_AXIS_RIGHTX, SDL_GAMEPAD_AXIS_RIGHTY, SDL_GAMEPAD_AXIS_LEFT_TRIGGER, SDL_GAMEPAD_AXIS_RIGHT_TRIGGER}; for (int k = 0; k < 6; k++) { float v = SDL_GetGamepadAxis(p, A[k]) / 32767.f; if (k > 3) v = v * 2 - 1; if (k > 3 ? v > o.axes[k] : std::fabs(v) > std::fabs(o.axes[k])) o.axes[k] = v; }
        for (auto b : {SDL_GAMEPAD_BUTTON_SOUTH, SDL_GAMEPAD_BUTTON_EAST, SDL_GAMEPAD_BUTTON_WEST, SDL_GAMEPAD_BUTTON_NORTH}) if (SDL_GetGamepadButton(p, b)) switch (SDL_GetGamepadButtonLabel(p, b)) { case SDL_GAMEPAD_BUTTON_LABEL_B: case SDL_GAMEPAD_BUTTON_LABEL_CIRCLE: o.buttons[GLFW_GAMEPAD_BUTTON_B] = 1; break; case SDL_GAMEPAD_BUTTON_LABEL_X: case SDL_GAMEPAD_BUTTON_LABEL_SQUARE: o.buttons[GLFW_GAMEPAD_BUTTON_X] = 1; break; case SDL_GAMEPAD_BUTTON_LABEL_Y: case SDL_GAMEPAD_BUTTON_LABEL_TRIANGLE: o.buttons[GLFW_GAMEPAD_BUTTON_Y] = 1; break; default: o.buttons[GLFW_GAMEPAD_BUTTON_A] = 1; }
        static const std::pair<SDL_GamepadButton, int> B[] = {{SDL_GAMEPAD_BUTTON_LEFT_SHOULDER, GLFW_GAMEPAD_BUTTON_LEFT_BUMPER}, {SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER, GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER}, {SDL_GAMEPAD_BUTTON_BACK, GLFW_GAMEPAD_BUTTON_BACK}, {SDL_GAMEPAD_BUTTON_START, GLFW_GAMEPAD_BUTTON_START}, {SDL_GAMEPAD_BUTTON_LEFT_STICK, GLFW_GAMEPAD_BUTTON_LEFT_THUMB}, {SDL_GAMEPAD_BUTTON_RIGHT_STICK, GLFW_GAMEPAD_BUTTON_RIGHT_THUMB}, {SDL_GAMEPAD_BUTTON_DPAD_UP, GLFW_GAMEPAD_BUTTON_DPAD_UP}, {SDL_GAMEPAD_BUTTON_DPAD_DOWN, GLFW_GAMEPAD_BUTTON_DPAD_DOWN}, {SDL_GAMEPAD_BUTTON_DPAD_LEFT, GLFW_GAMEPAD_BUTTON_DPAD_LEFT}, {SDL_GAMEPAD_BUTTON_DPAD_RIGHT, GLFW_GAMEPAD_BUTTON_DPAD_RIGHT}}; for (auto& q : B) if (SDL_GetGamepadButton(p, q.first)) o.buttons[q.second] = 1; }
    const double now = SDL_GetTicks() * 1e-3; if (any) last = now; return any || now - last < 1.5;      // while two halves are being joined there is none for a moment
}
// Read on a thread of its own: over Bluetooth a controller that is being joined, or has gone to sleep, keeps the one who asks waiting for seconds, and that may not be the one who draws
static bool sdlBeside(GLFWgamepadstate& o) {
    struct Now { std::mutex m; GLFWgamepadstate g; bool any = false; Held held; int no = 0; }; static Now& n = *new Now; static bool made = false; static int had = 0;
    if (!made) { made = true; n.g = o; std::thread([] { for (;;) { GLFWgamepadstate g{}; g.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = g.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = -1; const bool any = sdlPads(g); { std::lock_guard<std::mutex> l(n.m); n.g = g; n.any = any; n.no = gSeenNo; n.held = gSeen; } std::this_thread::sleep_for(std::chrono::milliseconds(any ? 3 : 30)); } }).detach(); }
    std::lock_guard<std::mutex> l(n.m); o = n.g; if (n.no != had) { had = n.no; gHeld = n.held; } return n.any;
}
#endif
Held gHeld;
// Two halves of a pair of controllers may be two gamepads: whatever any of them says counts, of a stick the larger push
bool padState(GLFWgamepadstate& o) {
    o = {}; o.axes[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] = o.axes[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] = -1; bool any = false;
#ifdef WITH_SDL
    any = sdlBeside(o);
#else
    for (int i = GLFW_JOYSTICK_1; i <= GLFW_JOYSTICK_LAST; i++) { GLFWgamepadstate g; if (!glfwJoystickIsGamepad(i) || !glfwGetGamepadState(i, &g)) continue; any = true; for (int k = 0; k < 4; k++) if (std::fabs(g.axes[k]) > std::fabs(o.axes[k])) o.axes[k] = g.axes[k]; for (int k : {GLFW_GAMEPAD_AXIS_LEFT_TRIGGER, GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER}) o.axes[k] = std::max(o.axes[k], g.axes[k]); for (int k = 0; k <= GLFW_GAMEPAD_BUTTON_LAST; k++) o.buttons[k] |= g.buttons[k]; const char* s = glfwGetGamepadName(i); gHeld.kind = 3; gHeld.name = s ? s : "Controller"; }
#endif
    if (vr::on()) vr::touch(o), any = true; return any;
}
bool readPad(Pad& p) {
    GLFWgamepadstate g; if (!padState(g)) return false; auto& x = g.axes; auto& b = g.buttons;
        p = {x[GLFW_GAMEPAD_AXIS_LEFT_X], x[GLFW_GAMEPAD_AXIS_LEFT_Y], x[GLFW_GAMEPAD_AXIS_RIGHT_X], x[GLFW_GAMEPAD_AXIS_RIGHT_Y], b[GLFW_GAMEPAD_BUTTON_A] != 0, b[GLFW_GAMEPAD_BUTTON_B] != 0, b[GLFW_GAMEPAD_BUTTON_X] != 0, b[GLFW_GAMEPAD_BUTTON_Y] != 0, b[GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER] || x[GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER] > -.4f, b[GLFW_GAMEPAD_BUTTON_LEFT_THUMB] != 0, b[GLFW_GAMEPAD_BUTTON_LEFT_BUMPER] != 0, x[GLFW_GAMEPAD_AXIS_LEFT_TRIGGER] > -.4f, b[GLFW_GAMEPAD_BUTTON_DPAD_UP] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_DOWN] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_LEFT] != 0, b[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] != 0}; if (vr::on()) p.rx = p.ry = 0, p.y = false; /* the head looks round; turning and centring are vr.cpp's */ return true;
}
#endif
