#include "keymap.h"
#include "core.h"
#include "pad.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <cctype>
#include <cmath>
#include <map>
namespace keymap {
namespace {
// Not W A S D (arrows do the same), Shift, Space, Ctrl, Alt, Esc and the digits: they belong together, or to a menu
const char* const SET = "BCEFGHIJKLMNOPQRTUVXYZ"; std::map<int, int> to;      // only what differs
bool spare(int k) { return (k >= GLFW_KEY_F1 && k <= GLFW_KEY_F11) || k == GLFW_KEY_INSERT || k == GLFW_KEY_DELETE || k == GLFW_KEY_HOME || k == GLFW_KEY_END || k == GLFW_KEY_PAGE_UP || k == GLFW_KEY_PAGE_DOWN || k == GLFW_KEY_SEMICOLON || k == GLFW_KEY_APOSTROPHE || k == GLFW_KEY_BACKSLASH || k == GLFW_KEY_GRAVE_ACCENT; }      // keys without work, to which something can go
std::string printed(int k) {
    if (k == GLFW_KEY_TAB) return "Tab"; if (k == GLFW_KEY_BACKSPACE) return "Backspace"; if (k >= GLFW_KEY_F1 && k <= GLFW_KEY_F25) return "F" + std::to_string(k - GLFW_KEY_F1 + 1); switch (k) { case GLFW_KEY_INSERT: return "Insert"; case GLFW_KEY_DELETE: return "Delete"; case GLFW_KEY_HOME: return "Home"; case GLFW_KEY_END: return "End"; case GLFW_KEY_PAGE_UP: return "Page up"; case GLFW_KEY_PAGE_DOWN: return "Page down"; }
#ifndef __EMSCRIPTEN__
    if (glfwGetPrimaryMonitor()) if (const char* n = glfwGetKeyName(k, 0); n && n[0] > 32 && n[0] < 127 && !n[1]) return std::string(1, char(std::toupper(n[0])));      // a German keyboard has Y where others have Z
#endif
    return k > 32 && k < 127 ? std::string(1, char(k)) : "?";
}
}
bool can(int k) { if (k == GLFW_KEY_TAB || k == GLFW_KEY_BACKSPACE) return true; for (const char* c = SET; *c; c++) if (*c == k) return true; return false; }
int at(int k) { if (to.empty()) return k; const auto i = to.find(k); return i == to.end() ? k : i->second; }
int single(const std::string& w) { const int k = w == "Tab" ? GLFW_KEY_TAB : w == "Backspace" ? GLFW_KEY_BACKSPACE : w.size() == 1 ? int(w[0]) : 0; return k && can(k) ? k : 0; }
int first(const std::string& w) { return single(w.substr(0, w.find(','))); }
std::string name(int k) { return printed(at(k)); }
std::string shown(const std::string& w) { if (const int k = single(w)) return name(k); if (w == "Shift P") return "Shift " + name(GLFW_KEY_P); return line(w); }
std::string line(const std::string& t) {
    std::string o; for (size_t a = 0; a < t.size();) { size_t b = a; while (b < t.size() && std::isalnum(static_cast<unsigned char>(t[b]))) b++; if (b == a) { o += t[a++]; continue; } const std::string w = t.substr(a, b - a); const int k = single(w); o += k && !(w == "I" && b < t.size() && t[b] == ' ' && a) ? name(k) : w; a = b; } return o;
}
bool give(int k, int want) {
    if (!can(k) || !(can(want) || spare(want))) return false; const int old = at(k); if (old == want) return true; int other = want; for (auto& q : to) if (q.second == want) other = q.first;      // who has it now: by itself, if nobody was given it
    to[k] = want; to[other] = old; for (auto i = to.begin(); i != to.end();) i = i->first == i->second ? to.erase(i) : std::next(i); return true;
}
void reset() { to.clear(); } bool changed() { for (auto& q : to) if (can(q.first)) return true; return false; }
static std::string kept(int k) { return "key " + std::to_string(k); }
void load() { to.clear(); for (int k = 0; k <= GLFW_KEY_LAST; k++) if (can(k)) if (const int v = int(panel::recall(kept(k).c_str())); v && (can(v) || spare(v))) { bool taken = false; for (auto& q : to) taken |= q.second == v && q.first < k && can(q.first) /* else only holding the place of a key that comes later */; if (!taken) give(k, v); } }
void save() { for (int k = 0; k <= GLFW_KEY_LAST; k++) if (can(k)) { const int v = at(k); if (const float was = panel::recall(kept(k).c_str()); was != 0 ? int(was) != v : v != k) panel::remember(kept(k).c_str(), float(v)); } }
void page(bool alone) {
    static const char* MORE[][2] = {{"left Ctrl", "crouch while held"}, {"L", "hold the frame rate"}, {"O", "change clothes"}, {"B", "own body"}, {"K", "backpack"}, {"Backspace", "take back the last change of day, weather, place"}}; for (auto& q : MORE) if (alone || q[0][0] != 'l') panel::hint("Keys", q[0], q[1]);
    if (alone) { panel::note("Keys", [] { return std::string("To change a key: click its line, then press the new one"); }); panel::button("Keys", "All keys as at the start", [] { reset(); save(); }); }
    panel::note("Gamepad", [] { return padSays(); }); const auto P = [](PadButton b, const char* what, const char* with = "") { panel::hint("Gamepad", [b, with] { return padName(b) + std::string(with); }, what); };
    panel::hint("Gamepad", "left stick", "walk, as fast as it is pushed"); P(PAD_LS, "sprint", " pressed"); panel::hint("Gamepad", "right stick", "look round"); if (alone) P(PAD_RS, "fly and land", " pressed");
    P(PAD_A, "jump, climb; up while flying"); P(PAD_B, "crouch; down while flying"); P(PAD_X, "use what is before you"); P(PAD_Y, "camera nearer and out again"); P(PAD_RT, "jog"); P(PAD_LT, "zoom while held"); P(PAD_LB, "tapped or held: wave"); P(PAD_LB, "point, clap, come here", " + D-pad"); if (alone) P(PAD_RB, "held: wheel of things to take");
    panel::hint("Gamepad", "D-pad up", "next weather"); panel::hint("Gamepad", "D-pad left, right", "clock back and forward"); panel::hint("Gamepad", "D-pad down", "next place"); P(PAD_LB, "take back the last change", " + down"); if (alone) { P(PAD_BACK, "map"); P(PAD_START, "this menu"); }
    if (alone) panel::note("Gamepad", [] { return std::string("Menu: D-pad moves, ") + padName(PAD_A) + " takes, " + padName(PAD_B) + " goes back, " + padName(PAD_LB) + " " + padName(PAD_RB) + " turn pages"; });
}
}
namespace notice {
static std::string now, back; static float left = 0;
void say(const std::string& w, const std::string& b) { now = w; if (!now.empty()) now[0] = char(std::toupper(static_cast<unsigned char>(now[0]))); back = b; left = b.empty() ? 2.6f : 4.f; }
const std::string& last() { static std::string s; s = now + (back.empty() ? "" : " | " + back); return s; }
void draw(std::vector<float>& v, int w, int h, float dt, panel::Text text) {
    if (left <= 0) return; left -= dt; const float a = std::min(1.f, std::max(0.f, left) * 2.5f); if (panel::open()) return; const float k = std::max(1.f, h / 900.f), gap = back.empty() ? 0 : 16 * k; float px = 17 * k; const float none[4] = {0, 0, 0, 0}; std::vector<float> n; float A = text(n, 0, 0, px, now, none, true), B = back.empty() ? 0 : text(n, 0, 0, px, back, none, true); if (const float room = w - 60 * k; A + B + gap > room) { const float q = room / (A + B + gap); px *= q; A *= q; B *= q; }
    const float W = A + B + gap + 32 * k, H = 38 * k, x0 = (w - W) / 2, y0 = h * .075f, R = 9 * k; const auto put = [&](float x, float y) { v.insert(v.end(), {x, y, -1, -1, .045f, .055f, .068f, .72f * a}); }; std::vector<vec2> e; for (int q = 0; q < 4; q++) for (int s = 0; s <= 6; s++) { const float t = (q + s / 6.f) * PI / 2; e.push_back({(q == 1 || q == 2 ? x0 + R : x0 + W - R) + R * std::cos(t), (q > 1 ? y0 + R : y0 + H - R) + R * std::sin(t)}); }
    for (size_t s = 0; s < e.size(); s++) { put(w / 2.f, y0 + H / 2); put(e[s].x, e[s].y); const vec2 f = e[(s + 1) % e.size()]; put(f.x, f.y); }
    const float ink[4] = {.95f, .96f, .97f, a}, blue[4] = {.62f, .80f, .96f, a}; const float y = y0 + (H - px * 1.45f) / 2; text(v, x0 + 16 * k, y, px, now, ink, false); if (!back.empty()) text(v, x0 + 16 * k + A + gap, y, px, back, blue, false);
}
}
