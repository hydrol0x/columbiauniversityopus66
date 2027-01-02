// The pause menu and the settings: quiet dark sheets over the picture, worked with the mouse, the arrow keys or a gamepad. All of it is triangles and letters handed to Renderer::drawHud.
#include "panel.h"
#include "finite.h"
#include "moment.h"
#include "keymap.h"
#include "pad.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <cmath>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
namespace panel {
namespace {
enum Kind { TOGGLE, SLIDER, CHOICE, BUTTON, NOTE, HINT };
struct Row { Kind kind = NOTE; std::string name, key; std::function<float()> get; std::function<void(float)> set; float lo = 0, hi = 1, step = .05f; Show show; std::vector<std::string> opt; int cols = 2; std::function<std::string()> say; Look look = PLAIN; bool keep = false, known = false; float was = 0; /* was: before the player touched it */ };
struct Tab { std::string name; std::vector<Row> rows; };
struct Box { float x0, y0, x1, y1; int row, opt; };      // what can be clicked; opt: -1 the track of a slider, -2 an entry of the menu (row is its number), -3 a sheet, -4 the cross
struct State {
    std::vector<Tab> tabs{{"Weather", {}}, {"Graphics", {}}, {"Sound", {}}, {"Game", {}}, {"Controls", {}}, {"Keys", {}}, {"Gamepad", {}}, {"Drone", {}}}; std::vector<std::pair<std::string, Look>> looks; std::vector<std::string> loose; std::function<std::string()> big, small; std::function<void()> quit;
    bool on = false, halt = false /* the menu, not only the sheet */; float in = 0, dim = 0; int tab = 0, row = 0, entry = 0; bool inPage = false; std::vector<Box> box; float mx = -1, my = -1; bool held = false, usedKeys = false; int drag = -1; float hold = 0, beat = 0; int last = 0, lastM = 0, lastE = 0, lastB = 0, lastPage = 0, asks = 0 /* the key that is being changed */; bool struck[GLFW_KEY_LAST + 1] = {}; std::map<std::string, float> kept; bool loaded = false;
};
State& S() { static State s; return s; }
const char* const WORKS = "Developer";
// Rows that had another name or stood on another page: what was kept under the old one still counts, and tests may still ask for it
const char* const WAS[][2] = {{"Graphics/Render scale", "Graphics/Resolution"}, {"Controls/Mouse", "Controls/Mouse sensitivity"}, {"Controls/Mouse up looks down", "Controls/Invert mouse"}, {"Controls/Camera feel", "Controls/Camera movement"}, {"Controls/Head moves while walking", "Controls/Head bob"}, {"Controls/Third person", "Controls/Third-person view"}, {"Controls/Clothes", "Game/Clothes"}, {"Controls/Backpack", "Game/Backpack"}, {"Controls/Umbrella in the rain", "Game/Umbrella in the rain"}, {"Controls/Doors open by themselves", "Game/Automatic doors"}, {"Controls/Say what E does", "Game/Interaction hints"},
    {"Controls/Drone", "Drone/Flight mode"}, {"Controls/Drone picture", "Drone/Camera look"}, {"Controls/Drone camera tilt", "Drone/Camera tilt"}, {"Controls/Drone lens", "Drone/Lens angle"}, {"Graphics/Hold frame rate", "Graphics/Target frame rate"}, {"Graphics/Vertical sync", "Graphics/V-Sync"}, {"Graphics/Lightning flashes", "Game/Lightning flashes"}, {"Graphics/Help at the left", "Game/Show controls"}, {"Sound/Volume", "Sound/Master volume"}, {"Sound/Birds and insects", "Sound/Nature"}, {"Sound/Weather", "Sound/Rain and wind"}, {"Sound/Things", "Sound/Objects"}};
std::string today(const std::string& k) { for (auto& w : WAS) if (k == w[0]) return w[1]; return k; }
std::string keyOf(const std::string& tab, const Row& r) { return tab + "/" + r.name; }
void restore(const std::string& tab, Row& r) { auto& s = S(); r.keep = tab != "Weather" && (tab != WORKS || dev()) && (r.kind == TOGGLE || r.kind == SLIDER || r.kind == CHOICE); for (auto& n : s.loose) if (n == r.name) r.keep = false; if (!r.keep || !s.loaded || r.known) return; r.known = true; r.was = r.get(); auto it = s.kept.find(keyOf(tab, r)); if (it != s.kept.end()) r.set(r.kind == SLIDER ? std::max(r.lo, std::min(r.hi, it->second)) : r.kind == CHOICE ? std::max(0.f, std::min(float(r.opt.size()) - 1, it->second)) : it->second); }
void add(const char* tab, Row r) { for (auto& l : S().looks) if (l.first == r.name) r.look = l.second; auto& T = S().tabs; Tab* t = nullptr; for (auto& q : T) if (q.name == tab) t = &q; if (!t) { T.push_back({tab, {}}); t = &T.back(); } for (auto& q : t->rows) if (q.kind == r.kind && !r.name.empty() && q.name == r.name && r.kind != HINT) { q = std::move(r); restore(tab, q); return; }
    auto at = t->rows.end(); if (r.kind != HINT && r.kind != NOTE) while (at != t->rows.begin() && (at - 1)->kind == HINT) --at; at = t->rows.insert(at, std::move(r)); restore(tab, *at); }      // the list of keys stays at the foot
Row make(Kind k, const char* name, const char* key, std::function<float()> get, std::function<void(float)> set) { Row r; r.kind = k; r.name = name; r.key = key; r.get = std::move(get); r.set = std::move(set); return r; }
// a step to one side with the arrow keys
void nudge(Row& r, int d, float speed) {
    if (r.kind == TOGGLE) r.set(r.get() > .5f ? 0.f : 1.f); else if (r.kind == BUTTON) { if (d > 0) r.set(1); } else if (r.kind == CHOICE) { const int n = int(r.opt.size()); r.set(float((int(std::lround(r.get())) + d + n * 8) % n)); }
    else if (r.kind == SLIDER) { float v = r.get() + d * r.step * speed; if (r.look == HOURS || r.look == MONTHS) { const float w = r.hi - r.lo; if (v > r.hi) v -= w; if (v < r.lo) v += w; } r.set(std::max(r.lo, std::min(r.hi, v))); }
}
}
bool& dev() { static bool on = false; return on; }
std::string percent(float v) { char b[16]; snprintf(b, sizeof b, "%.0f%%", v * 100); return b; }
std::string number(float v) { char b[16]; snprintf(b, sizeof b, std::fabs(v - std::round(v)) < .005f ? "%.0f" : "%.2f", v); return b; }
void toggle(const char* tab, const char* name, std::function<bool()> get, std::function<void(bool)> set, const char* key) { add(tab, make(TOGGLE, name, key, [get] { return get() ? 1.f : 0.f; }, [set](float v) { set(v > .5f); })); }
void slider(const char* tab, const char* name, std::function<float()> get, std::function<void(float)> set, float lo, float hi, float step, Show show, const char* key) { Row r = make(SLIDER, name, key, std::move(get), std::move(set)); r.lo = lo; r.hi = hi; r.step = step; r.show = std::move(show); add(tab, std::move(r)); }
void choice(const char* tab, const char* name, std::vector<std::string> options, std::function<int()> get, std::function<void(int)> set, const char* key, int columns) { Row r = make(CHOICE, name, key, [get] { return float(get()); }, [set](float v) { set(int(v + .5f)); }); r.opt = std::move(options); r.cols = std::max(1, columns); add(tab, std::move(r)); }
void button(const char* tab, const char* name, std::function<void()> press, const char* key) { add(tab, make(BUTTON, name, key, [] { return 0.f; }, [press](float) { press(); })); }
void note(const char* tab, std::function<std::string()> text) { Row r = make(NOTE, "", "", [] { return 0.f; }, [](float) {}); r.say = std::move(text); add(tab, std::move(r)); }
void hint(const char* tab, const char* key, const char* what) { Row r = make(HINT, what, key, [] { return 0.f; }, [](float) {}); add(tab, std::move(r)); }
void hint(const char* tab, std::function<std::string()> key, const char* what) { Row r = make(HINT, what, "", [] { return 0.f; }, [](float) {}); r.say = std::move(key); add(tab, std::move(r)); }
void beside(const char* name, std::function<std::string()> text) { for (auto& t : S().tabs) for (auto& r : t.rows) if (r.name == name && r.kind == CHOICE) r.say = text; }
void settled(const char* name) { for (auto& t : S().tabs) for (auto& r : t.rows) if (r.name == name && r.known) r.was = r.get(); }
void dontKeep(const char* name) { S().loose.push_back(name); for (auto& t : S().tabs) for (auto& r : t.rows) if (r.name == name) r.keep = false; }
void onQuit(std::function<void()> f) { S().quit = std::move(f); }
// ---- kept between starts: lines "page/row=number"
static std::string keepFile() {
#if defined(__APPLE__)
    const char* h = getenv("HOME"); return h ? std::string(h) + "/Library/Application Support/Morningside/settings.txt" : "";
#elif defined(_WIN32)
    const char* h = getenv("APPDATA"); return h ? std::string(h) + "/Morningside/settings.txt" : "";
#else
    if (const char* x = getenv("XDG_CONFIG_HOME")) if (*x) return std::string(x) + "/morningside/settings.txt"; const char* h = getenv("HOME"); return h ? std::string(h) + "/.config/morningside/settings.txt" : "";
#endif
}
static void read() {
    auto& s = S(); std::string all, l;
#ifdef __EMSCRIPTEN__
    char* q = (char*)EM_ASM_PTR({ let t = ''; try { t = localStorage.getItem('morningside') || ''; const u = t.split('\n').filter(l => !l.startsWith('Graphics/Render scale=')).join('\n'); if (u !== t) localStorage.setItem('morningside', t = u); } catch (e) {} return stringToNewUTF8(t); }); if (q) { all = q; free(q); }
#else
    if (std::ifstream f(keepFile()); f) all.assign(std::istreambuf_iterator<char>(f), {});
#endif
    for (size_t p = 0; p < all.size();) { size_t e = all.find('\n', p); if (e == std::string::npos) e = all.size(); l = all.substr(p, e - p); p = e + 1; const size_t c = l.rfind('='); if (c == std::string::npos) continue; char* end = nullptr; const float v = std::strtof(l.c_str() + c + 1, &end); if (end != l.c_str() + c + 1 && isNumber(v)) s.kept[today(l.substr(0, c))] = v; }
}
void load() { auto& s = S(); read(); s.loaded = true; for (auto& t : s.tabs) for (auto& r : t.rows) restore(t.name, r); keymap::load(); }
float kept(const char* what, float none) { auto& s = S(); if (!s.loaded) read(); const auto it = s.kept.find(what); return it == s.kept.end() ? none : it->second; }
static void store();
float recall(const char* n) { const auto it = S().kept.find(std::string("memory/") + n); return it == S().kept.end() ? 0 : it->second; }
void remember(const char* n, float v) { S().kept[std::string("memory/") + n] = v; if (S().loaded) store(); }
void save() {
    auto& s = S(); if (!s.loaded) return; const auto before = s.kept; for (auto& t : s.tabs) for (auto& r : t.rows) if (r.keep && r.known) { const float v = r.get(); const std::string k = keyOf(t.name, r); if (std::fabs(v - r.was) < 1e-4f) s.kept.erase(k); else s.kept[k] = v; } if (s.kept == before) return;      // only what differs from the way the program starts
    store();
}
static void store() {
    auto& s = S(); std::string o; for (auto& q : s.kept) { char b[32]; snprintf(b, sizeof b, "=%g\n", q.second); o += q.first + b; }
#ifdef __EMSCRIPTEN__
    EM_ASM({ try { localStorage.setItem('morningside', UTF8ToString($0)); } catch (e) {} }, o.c_str());
#else
    const std::string p = keepFile(); if (p.empty()) return; std::error_code ec; std::filesystem::create_directories(std::filesystem::path(p).parent_path(), ec); if (std::ofstream f(p); f) f << o;
#endif
}
void style(const char* name, Look look) { S().looks.push_back({name, look}); for (auto& t : S().tabs) for (auto& r : t.rows) if (r.name == name) r.look = look; }
void title(std::function<std::string()> big, std::function<std::string()> small) { S().big = std::move(big); S().small = std::move(small); }
static int tabOf(const char* page) { auto& T = S().tabs; for (size_t k = 0; k < T.size(); k++) if (T[k].name == page) return int(k); return 0; }
bool showing(const char* page) { return S().halt && S().tab >= 0 && S().tabs[size_t(S().tab)].name == page; }
bool open() { return S().on || S().halt; } bool paused() { return S().halt; } void settle() { auto& s = S(); s.in = s.on || s.halt ? 1.f : 0.f; s.dim = s.halt ? 1.f : 0.f; }
void show(bool on) { auto& s = S(); if (s.on && !on) save(); s.on = on; s.drag = -1; s.usedKeys = false; if (on) s.tab = 0, s.row = 0; }
void pause(bool on, const char* page) { auto& s = S(); if (s.halt && !on) save(); s.halt = on; s.on = false; s.drag = -1; s.asks = 0; s.usedKeys = s.inPage = false; s.entry = s.row = 0; s.tab = on ? page ? tabOf(page) : -1 : 0; if (page) s.entry = 1 + s.tab; }
static const char* pageName(const std::string& n) { return n == "Weather" ? "Time & weather" : n == "Game" ? "Gameplay" : n == "Controls" ? "Mouse & camera" : n == "Keys" ? "Keyboard" : n.c_str(); }
static bool seen(const Tab& t) { return !t.rows.empty() && (t.name != WORKS || dev()); }
bool takes(int k) { return S().halt || (S().on && (k == GLFW_KEY_UP || k == GLFW_KEY_DOWN || k == GLFW_KEY_LEFT || k == GLFW_KEY_RIGHT || k == GLFW_KEY_ENTER)); }
static const Box* hit(float x, float y) { auto& s = S(); const Box* b = nullptr; for (auto& q : s.box) if (x >= q.x0 && x < q.x1 && y >= q.y0 && y < q.y1) b = &q; return b; }      // the last one drawn lies on top
bool over() { auto& s = S(); return s.halt || (s.on && (s.drag >= 0 || hit(s.mx, s.my))); }
static void slide(Row& r, const Box& b, float x) { const float u = std::max(0.f, std::min(1.f, (x - b.x0) / (b.x1 - b.x0))), v = r.lo + (r.hi - r.lo) * u; r.set(r.look == PLAIN ? std::min(r.hi, r.lo + std::round((v - r.lo) / r.step) * r.step) : v); }
static bool changes(const Row& r) { return r.kind == HINT && !r.say && S().quit /* not in a browser: the page has keys of its own */ && keymap::first(r.key); }      // a click changes this key
// the entries of the menu: Resume, the pages, Quit
static std::vector<int> entries() { std::vector<int> e{-1}; auto& s = S(); for (size_t k = 0; k < s.tabs.size(); k++) if (seen(s.tabs[k])) e.push_back(int(k)); if (s.quit) e.push_back(-2); return e; }
static void enter(int what, bool keys) { auto& s = S(); if (what == -1) pause(false); else if (what == -2) { save(); s.quit(); } else { if (s.tab != what) s.row = 0; s.tab = what; s.inPage = keys; auto& rows = s.tabs[what].rows; while (s.row + 1 < int(rows.size()) && (rows[s.row].kind == NOTE || (rows[s.row].kind == HINT && !changes(rows[s.row])))) s.row++; } }
void poll(GLFWwindow* w, float dt, int fbw, int fbh, bool free) {
    auto& s = S(); int now = 0; bool start = false, back = false; if (s.halt) for (int k = GLFW_KEY_SPACE; k <= GLFW_KEY_LAST; k++) s.struck[k] = glfwGetKey(w, k) == GLFW_PRESS; /* all of them: the window remembers a struck key until it is asked for it, and what was pressed here must not change the world when the menu goes */ const bool all = s.halt; auto key = [&](int k) { return all ? s.struck[k] : glfwGetKey(w, k) == GLFW_PRESS; }; for (int k : {GLFW_KEY_UP, GLFW_KEY_DOWN, GLFW_KEY_LEFT, GLFW_KEY_RIGHT, GLFW_KEY_ENTER}) if (key(k)) now = k; if (s.halt && key(GLFW_KEY_SPACE)) now = GLFW_KEY_ENTER; if (s.halt && key(GLFW_KEY_BACKSPACE)) back = true;
    int page = 0; bool leave = false; if (now || back) padUsed(false);
#ifndef __EMSCRIPTEN__
    { GLFWgamepadstate g; if (padState(g)) { start = g.buttons[GLFW_GAMEPAD_BUTTON_START]; if (s.halt || s.on) { const float ax = g.axes[GLFW_GAMEPAD_AXIS_LEFT_X], ay = g.axes[GLFW_GAMEPAD_AXIS_LEFT_Y]; if (g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_UP] || ay < -.6f) now = GLFW_KEY_UP; if (g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_DOWN] || ay > .6f) now = GLFW_KEY_DOWN; if (g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_LEFT] || ax < -.6f) now = GLFW_KEY_LEFT; if (g.buttons[GLFW_GAMEPAD_BUTTON_DPAD_RIGHT] || ax > .6f) now = GLFW_KEY_RIGHT; if (g.buttons[GLFW_GAMEPAD_BUTTON_A]) now = GLFW_KEY_ENTER; if (g.buttons[GLFW_GAMEPAD_BUTTON_B]) back = true; } } if (s.halt || s.on) { page = g.buttons[GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER] - g.buttons[GLFW_GAMEPAD_BUTTON_LEFT_BUMPER]; leave = g.buttons[GLFW_GAMEPAD_BUTTON_B]; padHold(true); } }
#endif
    if (s.asks) {      // the next key that is struck gets the work of the row that was clicked
        const bool off = key(GLFW_KEY_ESCAPE) || leave; int got = 0; if (!s.lastB) for (int k = GLFW_KEY_SPACE; k <= GLFW_KEY_LAST; k++) if (s.struck[k] && keymap::give(s.asks, k)) { got = k; break; } if (got) keymap::save(); if (got || off) s.asks = 0; s.lastE = key(GLFW_KEY_ESCAPE); s.lastB = 1; s.lastPage = page; s.last = now; if (!got && !off) { bool any = false; for (int k = GLFW_KEY_SPACE; k <= GLFW_KEY_LAST; k++) any |= s.struck[k]; s.lastB = any; const bool b = free && glfwGetMouseButton(w, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS; if (b && !s.held) s.asks = 0; if (!b) s.held = false; } return; }
    if (leave && !s.lastB) { if (s.on) show(false); else if (!s.inPage) pause(false); } s.lastB = leave;
    if (page && page != s.lastPage && s.halt) { const auto E = entries(); std::vector<int> P; for (int e : E) if (e >= 0) P.push_back(e); int at = page > 0 ? -1 : 0; for (size_t k = 0; k < P.size(); k++) if (P[k] == s.tab) at = int(k); if (!P.empty()) { const int n = int(P.size()); s.usedKeys = true; const int to = P[size_t((at + page + n) % n)]; enter(to, true); s.entry = to + 1; } } s.lastPage = page;
    const int m = key(keymap::at(GLFW_KEY_T)), e = key(GLFW_KEY_ESCAPE) || start; if (m && !s.lastM && !s.halt) show(!s.on); if (e && !s.lastE) { if (s.on) show(false); else pause(!s.halt); } s.lastM = m; s.lastE = e;
    s.in += ((open() ? 1.f : 0.f) - s.in) * (1 - std::exp(-dt * 16)); s.dim += ((s.halt ? 1.f : 0.f) - s.dim) * (1 - std::exp(-dt * 12)); if (!open()) { s.held = true; return; }      // held: the click that catches the mouse again is none of ours
    if (free) { double x, y; int ww, wh; glfwGetCursorPos(w, &x, &y); glfwGetWindowSize(w, &ww, &wh); const float nx = float(x) * fbw / std::max(1, ww), ny = float(y) * fbh / std::max(1, wh); if (std::fabs(nx - s.mx) + std::fabs(ny - s.my) > 1) s.usedKeys = false; s.mx = nx; s.my = ny; } else s.mx = s.my = -1;
    const bool b = free && glfwGetMouseButton(w, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS;
    if (b && !s.held) if (const Box* p = hit(s.mx, s.my)) { const Box q = *p; s.held = true;
        if (q.opt == -4) { s.halt ? pause(false) : show(false); return; } if (q.opt == -2) { enter(q.row, false); return; } if (q.opt != -3 && s.tab >= 0 && q.row < int(s.tabs[s.tab].rows.size())) { Row& r = s.tabs[s.tab].rows[q.row]; s.row = q.row; if (r.kind == SLIDER) { s.drag = q.row; slide(r, q, s.mx); } else if (r.kind == CHOICE) r.set(float(q.opt)); else if (r.kind == HINT) { s.asks = keymap::first(r.key); s.lastB = 1; } else nudge(r, 1, 1); } }
    if (b && s.held && s.drag >= 0 && s.tab >= 0) for (auto& q : s.box) if (q.row == s.drag && q.opt == -1) { slide(s.tabs[s.tab].rows[s.drag], q, s.mx); break; }
    if (!b) s.drag = -1; s.held = b;
    if (back) { s.inPage = false; s.usedKeys = true; } s.hold = now && now == s.last ? s.hold + dt : 0; const bool first = now && now != s.last; s.last = now; if (!now) return; s.usedKeys = true; s.beat = first ? 0 : s.beat + dt; const bool again = s.hold > .35f && s.beat > .12f; if (again) s.beat = 0;
    if (s.halt && !s.inPage) {
        const auto E = entries(); const int n = int(E.size()); int at = 0; for (int k = 0; k < n; k++) if (E[k] == s.entry - 1 || (E[k] == -2 && s.entry == -1)) at = k; if ((now == GLFW_KEY_UP || now == GLFW_KEY_DOWN) && (first || again)) { at = (at + (now == GLFW_KEY_DOWN ? 1 : n - 1)) % n; s.entry = E[at] == -2 ? -1 : E[at] + 1; if (E[at] >= 0) { s.tab = E[at]; s.row = 0; } else s.tab = -1; }
        else if (first && (now == GLFW_KEY_ENTER || (now == GLFW_KEY_RIGHT && E[at] >= 0))) enter(E[at], true); return; }
    auto& rows = s.tabs[std::max(0, s.tab)].rows; const int n = int(rows.size()); if (!n) return; s.row = std::min(s.row, n - 1);
    if ((now == GLFW_KEY_UP || now == GLFW_KEY_DOWN) && (first || again)) for (int k = 0; k < n; k++) { s.row = (s.row + (now == GLFW_KEY_DOWN ? 1 : n - 1)) % n; if (rows[s.row].kind != NOTE && (rows[s.row].kind != HINT || changes(rows[s.row]))) break; }
    Row& r = rows[s.row]; const int d = now == GLFW_KEY_LEFT ? -1 : now == GLFW_KEY_RIGHT || now == GLFW_KEY_ENTER ? 1 : 0; if (r.kind == HINT) { if (first && now == GLFW_KEY_ENTER && changes(r)) s.asks = keymap::first(r.key), s.lastB = 1; } else if (d && (first || (r.kind == SLIDER && s.hold > .3f) || (r.kind == CHOICE && again))) nudge(r, d, first || r.kind != SLIDER ? 1 : dt * 14 * std::min(4.f, 1 + s.hold));
}
// ---- for a page with controls of its own
std::string rows() {
    const auto quoted = [](const std::string& t) { std::string o = "\""; for (unsigned char c : t) { if (c == '"' || c == '\\') o += '\\'; o += c < 32 ? ' ' : char(c); } return o + '"'; };
    const auto num = [](float v) { char b[32]; snprintf(b, sizeof b, "%.6g", isNumber(v) ? v : 0.f); return std::string(b); }; static const char* KIND[] = {"toggle", "slider", "choice", "button", "note", "hint"};
    auto& s = S(); std::string o = "{\"big\":" + quoted(s.big ? s.big() : "") + ",\"small\":" + quoted(s.small ? s.small() : "") + ",\"pages\":["; bool page = false;
    for (auto& t : s.tabs) { if (!seen(t)) continue; std::string r; for (auto& q : t.rows) { if (q.kind == HINT) continue; const float v = q.get(); r += (r.empty() ? "{" : ",{") + ("\"kind\":" + quoted(KIND[q.kind])) + ",\"name\":" + quoted(q.name) + ",\"at\":" + num(v) + ",\"look\":" + num(q.look);
            if (q.kind == SLIDER) r += ",\"lo\":" + num(q.lo) + ",\"hi\":" + num(q.hi) + ",\"step\":" + num(q.step) + ",\"say\":" + quoted(q.show ? q.show(v) : number(v)); if (q.kind == NOTE) r += ",\"say\":" + quoted(q.say ? q.say() : "");
            if (q.kind == CHOICE) { r += ",\"options\":["; for (size_t k = 0; k < q.opt.size(); k++) r += (k ? "," : "") + quoted(q.opt[k]); r += "]"; } r += "}"; }
        if (r.empty()) continue; o += (page ? ",{" : "{") + ("\"name\":" + quoted(t.name)) + ",\"title\":" + quoted(pageName(t.name)) + ",\"rows\":[" + r + "]}"; page = true; }
    return o + "]}";
}
bool press(const std::string& page, const std::string& name, float v) {
    if (!isNumber(v)) return false; const std::string k = today(page + "/" + name); for (int all = 0; all < 2; all++) for (auto& t : S().tabs) if (all ? t.name == WORKS : k.compare(0, t.name.size() + 1, t.name + "/") == 0) for (auto& r : t.rows) if (r.name == (all ? name : k.substr(t.name.size() + 1)) && r.kind != NOTE && r.kind != HINT) { r.set(r.kind == SLIDER ? std::max(r.lo, std::min(r.hi, v)) : r.kind == CHOICE ? std::max(0.f, std::min(float(r.opt.size()) - 1, v)) : v); return true; } return false;
}
// ---- drawing --------------------------------------------------------------------------
namespace {
struct Pen {
    std::vector<float>& v; float a = 1;
    void vert(vec2 p, vec4 c) { v.insert(v.end(), {p.x, p.y, -1, -1, c.x, c.y, c.z, c.w * a}); }
    void tri(vec2 p, vec2 q, vec2 r, vec4 c, vec4 d, vec4 e) { vert(p, c); vert(q, d); vert(r, e); }
    void fan(const std::vector<vec2>& in, const std::vector<vec2>& out, vec2 m, vec4 c) {      // a convex shape with a soft edge one pixel wide
        const size_t n = in.size(); vec4 z = c; z.w = 0; for (size_t k = 0; k < n; k++) { const size_t j = (k + 1) % n; tri(m, in[k], in[j], c, c, c); tri(in[k], out[k], out[j], c, z, z); tri(in[k], out[j], in[j], c, z, c); }
    }
    void round(float x0, float y0, float x1, float y1, float r, vec4 c) {
        r = std::min(r, std::min(x1 - x0, y1 - y0) * .5f); const int N = r < 4 ? 4 : 9; std::vector<vec2> in, out; const vec2 m[4] = {{x1 - r, y0 + r}, {x1 - r, y1 - r}, {x0 + r, y1 - r}, {x0 + r, y0 + r}};
        for (int q = 0; q < 4; q++) for (int k = 0; k < N; k++) { const float t = (q - 1 + float(k) / (N - 1)) * PI / 2, u = std::cos(t), w = std::sin(t); in.push_back({m[q].x + u * std::max(0.f, r - .5f), m[q].y + w * std::max(0.f, r - .5f)}); out.push_back({m[q].x + u * (r + .5f), m[q].y + w * (r + .5f)}); } fan(in, out, {(x0 + x1) / 2, (y0 + y1) / 2}, c);
    }
    void disc(float x, float y, float r, vec4 c) { round(x - r, y - r, x + r, y + r, r, c); }
    void line(vec2 p, vec2 q, float w, vec4 c) { vec2 d{q.x - p.x, q.y - p.y}; const float l = std::max(1e-3f, std::sqrt(d.x * d.x + d.y * d.y)); d = {d.x / l, d.y / l}; const vec2 n{-d.y, d.x}; const float i = std::max(0.f, w / 2 - .5f), o = w / 2 + .5f; vec4 z = c; z.w = 0; auto at = [&](vec2 e, float s) { return vec2{e.x + n.x * s, e.y + n.y * s}; }; tri(at(p, -i), at(q, -i), at(q, i), c, c, c); tri(at(p, -i), at(q, i), at(p, i), c, c, c); for (float s : {-1.f, 1.f}) { tri(at(p, i * s), at(q, i * s), at(q, o * s), c, c, z); tri(at(p, i * s), at(q, o * s), at(p, o * s), c, z, z); } }
    void cloud(float x, float y, float s, vec4 c) { disc(x - .42f * s, y + .10f * s, .30f * s, c); disc(x - .02f * s, y - .10f * s, .42f * s, c); disc(x + .42f * s, y + .08f * s, .32f * s, c); round(x - .70f * s, y + .02f * s, x + .72f * s, y + .40f * s, .19f * s, c); }
    void sun(float x, float y, float s, vec4 c) { disc(x, y, .36f * s, c); for (int k = 0; k < 8; k++) { const float t = k * PI / 4; line({x + std::cos(t) * .54f * s, y + std::sin(t) * .54f * s}, {x + std::cos(t) * .76f * s, y + std::sin(t) * .76f * s}, .11f * s, c); } }
    void drops(float x, float y, float s, int n, vec4 c) { for (int k = 0; k < n; k++) { const float q = x + (k - (n - 1) / 2.f) * .34f * s; line({q + .07f * s, y}, {q - .09f * s, y + .40f * s}, .10f * s, c); } }
    void flakes(float x, float y, float s, int n, vec4 c) { for (int k = 0; k < n; k++) disc(x + (k - (n - 1) / 2.f) * .36f * s, y + (k & 1 ? .32f : .10f) * s, .085f * s, c); }
    void sky(int w, float x, float y, float s) {      // small pictures of the weathers of moment.h
        const vec4 g{1, .80f, .38f, 1}, c{.80f, .85f, .90f, 1}, d{.56f, .62f, .69f, 1}, b{.50f, .74f, 1, 1}, i{.93f, .97f, 1, 1};
        switch (w) {
        case W_CLEAR: sun(x, y, s, g); break; case W_VEIL: sun(x, y, s, g); for (int k = 0; k < 3; k++) line({x - .8f * s, y + (.12f + .22f * k) * s}, {x + (.8f - .2f * k) * s, y + (.02f + .22f * k) * s}, .09f * s, c); break;
        case W_FAIR: sun(x - .25f * s, y - .22f * s, .85f * s, g); cloud(x + .20f * s, y + .22f * s, .72f * s, c); break; case W_BROKEN: cloud(x + .28f * s, y - .25f * s, .72f * s, d); cloud(x - .12f * s, y + .12f * s, .92f * s, c); break; case W_OVERCAST: cloud(x + .25f * s, y - .16f * s, .9f * s, d); cloud(x - .08f * s, y + .08f * s, 1.05f * s, d); break;
        case W_WET: sun(x + .3f * s, y - .30f * s, .62f * s, g); cloud(x - .08f * s, y + .02f * s, .85f * s, c); line({x - .55f * s, y + .66f * s}, {x + .55f * s, y + .66f * s}, .10f * s, b); break;
        case W_MIST: cloud(x, y - .22f * s, .95f * s, c); for (int k = 0; k < 4; k++) disc(x + (k - 1.5f) * .32f * s, y + (k & 1 ? .56f : .40f) * s, .06f * s, b); break;
        case W_RAIN: cloud(x, y - .22f * s, .95f * s, c); drops(x, y + .30f * s, s, 2, b); break; case W_POUR: cloud(x, y - .22f * s, .95f * s, d); drops(x, y + .26f * s, 1.15f * s, 4, b); break;
        case W_STORM: cloud(x, y - .24f * s, .98f * s, d); line({x + .08f * s, y + .12f * s}, {x - .14f * s, y + .44f * s}, .12f * s, g); line({x - .14f * s, y + .44f * s}, {x + .12f * s, y + .42f * s}, .10f * s, g); line({x + .12f * s, y + .42f * s}, {x - .08f * s, y + .78f * s}, .12f * s, g); break;
        case W_FOG: for (int k = 0; k < 5; k++) line({x - (k & 1 ? .55f : .75f) * s, y + (k - 2) * .27f * s}, {x + (k & 1 ? .75f : .55f) * s, y + (k - 2) * .27f * s}, .10f * s, k & 1 ? d : c); break;
        case W_FLURRY: cloud(x, y - .22f * s, .95f * s, c); flakes(x, y + .28f * s, s, 3, i); break; case W_SNOW: cloud(x, y - .24f * s, .95f * s, d); flakes(x, y + .22f * s, s, 4, i); flakes(x + .16f * s, y + .48f * s, s, 3, i); break;
        case W_WHITE: sun(x, y - .22f * s, .72f * s, g); round(x - .8f * s, y + .36f * s, x + .8f * s, y + .70f * s, .17f * s, i); break; }
    }
};
}
void draw(std::vector<float>& v, int w, int h, Text text) {
    auto& s = S(); s.box.clear(); if (s.in < .02f) return; const float k0 = std::max(1.f, std::min(h / 860.f, w / 1100.f)); float k = k0; Pen pen{v, std::min(1.f, s.in * 1.05f)};
    const vec4 ink{.95f, .96f, .97f, 1}, dim{.95f, .96f, .97f, .62f}, hi{.62f, .80f, .96f, 1};
    auto T = [&](float x, float y, float px, const std::string& t, vec4 c) { const float q[4] = {c.x, c.y, c.z, c.w * pen.a}; return text(v, x, y, px * k, t, q, false); }; auto wide = [&](float px, const std::string& t) { const float q[4] = {0, 0, 0, 0}; return text(v, 0, 0, px * k, t, q, true); };
    if (s.dim > .02f) {      // the menu: the picture goes a little dark, more so at the left where the entries stand
        const float a = s.dim; pen.a = 1; const vec4 c0{.015f, .022f, .032f, .80f * a}, c1{.015f, .022f, .032f, .34f * a}; const float mid = std::min(float(w), 560 * k); pen.tri({0, 0}, {mid, 0}, {mid, float(h)}, c0, c1, c1); pen.tri({0, 0}, {mid, float(h)}, {0, float(h)}, c0, c1, c0); pen.tri({mid, 0}, {float(w), 0}, {float(w), float(h)}, c1, c1, c1); pen.tri({mid, 0}, {float(w), float(h)}, {mid, float(h)}, c1, c1, c1); pen.a = a; }
    if (s.halt) {
        const auto E = entries(); const float X = std::max(28 * k, w * .055f); float y = std::max(24 * k, h * .5f - (110 + 46 * E.size()) * .5f * k); T(X, y, 40, "Columbia University", ink); if (s.big) T(X, y + 58 * k, 16, s.big(), dim); y += 110 * k;
        for (int e : E) { const std::string n = e == -1 ? "Resume" : e == -2 ? "Quit" : pageName(s.tabs[e].name); const float tw = wide(23, n); const bool sel = (e >= 0 && e == s.tab) || (s.usedKeys && !s.inPage && s.entry == (e == -2 ? -1 : e + 1)), m = s.mx >= X - 16 * k && s.mx < X + 210 * k && s.my >= y - 4 * k && s.my < y + 40 * k; if (sel) pen.round(X - 14 * k, y + 5 * k, X - 10.5f * k, y + 31 * k, 1.6f * k, hi); T(X, y, 23, n, sel || m ? ink : vec4{.95f, .96f, .97f, .70f}); (void)tw; s.box.push_back({X - 16 * k, y - 4 * k, X + 210 * k, y + 42 * k, e, -2}); y += 46 * k; }
        if (s.tab < 0) return; }
    else if (!s.on && s.dim > .02f) return;      // the menu goes out
    if (s.tab < 0 || s.tabs[s.tab].rows.empty()) { if (s.halt) return; s.tab = 0; } auto& rows = s.tabs[s.tab].rows; const bool day = s.tab == 0 && s.big;
    int hints = 0; for (auto& r : rows) hints += r.kind == HINT; const bool wideEnough = std::max(28 * k0, w * .055f) + (240 + 2 * 392 + 12) * k0 <= w; bool two = false; size_t fold = 0; const int sides = hints > 20 && wideEnough ? 2 : 1, each = (hints + sides - 1) / sides; int hint = 0; float hintY = 0;      // many keys stand in two columns
    float TOP = 0; auto tall = [&](const Row& r) { switch (r.kind) { case TOGGLE: case BUTTON: return 38 * k; case SLIDER: return (r.look == PLAIN ? 50 : 62) * k; case CHOICE: return (33 + ((int(r.opt.size()) + r.cols - 1) / r.cols) * (r.look == SKIES ? 34 : 32)) * k; case HINT: return 23 * k; default: return r.say && r.say().empty() ? 0.f : 24 * k; } };
    float H = 0; for (int it = 0; it < 2; it++) { TOP = (day ? 92 : 62) * k; H = TOP + (s.halt ? 14 : 34) * k; float sum = 0; for (auto& r : rows) if (r.kind != HINT) sum += tall(r);
        fold = 0; if (it == 0 && !hints) two = s.halt && wideEnough && H + sum > (h - 16) * 1.1f;      // too much for one column in letters of the usual size
        if (two) { float q = 0; for (size_t n = 0; n < rows.size() && !fold; n++) { if (q >= sum * .5f && rows[n].kind != NOTE) fold = n; else q += tall(rows[n]); } H += std::max(q, sum - q); } else H += sum + float((hints + sides - 1) / sides) * 23 * k; if (it == 0 && H > h - 16) k *= (h - 16) / H; }      // a small window gets smaller letters rather than a cut page
    const float W = 392 * k * (two ? 2 : sides), P = 22 * k, X0 = s.halt ? std::min(std::max(28 * k0, w * .055f) + 240 * k0, w - W - 12 * k0) : w - 20 * k - W + (1 - pen.a) * 30 * k, X1 = X0 + W, Y0 = s.halt ? std::max(8.f, (h - H) * .5f) : std::max(8.f, std::min(20 * k, (h - H) * .5f)), COL = 392 * k - P * .5f; float A = X0 + P, B = two ? A + COL - P : X1 - P;
    pen.round(X0 - 1, Y0 - 1, X1 + 1, Y0 + H + 1, 15 * k, {1, 1, 1, .10f}); pen.round(X0, Y0, X1, Y0 + H, 14 * k, {.045f, .055f, .068f, .84f}); if (open()) s.box.push_back({X0, Y0, X1, Y0 + H, 0, -3});
    if (day) { float px = 26; const std::string t = s.big(); while (px > 16 && wide(px, t) > W - 2 * P - 30 * k) px -= 1; T(A, Y0 + 14 * k, px, t, ink); if (s.small) T(A, Y0 + 52 * k, 15, s.small(), dim); } else T(A, Y0 + 14 * k, 23, pageName(s.tabs[s.tab].name), ink);
    if (!s.halt) { const float cx = X1 - 26 * k, cy = Y0 + 28 * k, r = 5.5f * k; const bool on = std::fabs(s.mx - cx) < 14 * k && std::fabs(s.my - cy) < 14 * k; pen.line({cx - r, cy - r}, {cx + r, cy + r}, 1.8f * k, on ? ink : dim); pen.line({cx - r, cy + r}, {cx + r, cy - r}, 1.8f * k, on ? ink : dim); if (s.on) s.box.push_back({cx - 14 * k, cy - 14 * k, cx + 14 * k, cy + 14 * k, 0, -4}); }
    float y = Y0 + TOP;
    for (size_t n = 0; n < rows.size(); n++) {
        if (two && n == fold) y = Y0 + TOP, A += COL, B += COL;
        Row& r = rows[n]; const float hr = tall(r); if (hr <= 0) continue;
        if (r.kind == HINT) {
            if (!hint) hintY = y; const float x = A + float(hint / each) * (392 * k - P * .5f), end = sides > 1 ? x + 392 * k - P * 1.5f : B, yy = hintY + float(hint % each) * 23 * k; if (++hint % each == 0 || hint == hints) y = hintY + float(each) * 23 * k; const bool mine = changes(r) && s.halt, wait = mine && s.asks == keymap::first(r.key), on = s.usedKeys && s.inPage && int(n) == s.row, m = mine && s.mx >= x - 8 * k && s.mx < end && s.my >= yy - 2 * k && s.my < yy + 21 * k;
            const auto fit = [&](float px, const std::string& t, float room) { while (px > 9 && wide(px, t) > room) px -= .5f; return px; }; if (on || m || wait) pen.round(x - 8 * k, yy - 2 * k, end, yy + 21 * k, 6 * k, wait ? vec4{.30f, .50f, .70f, .95f} : vec4{1, 1, 1, .09f}); const std::string key = r.say ? r.say() : keymap::shown(r.key); T(x, yy, fit(14, key, 112 * k), key, wait ? ink : vec4{.62f, .80f, .96f, .95f}); const std::string t = wait ? "Press a key, or Esc to cancel" : r.name; std::string u = t; const float room = end - x - 122 * k; while (u.size() > 8 && wide(11, u) > room) { u.resize(u.find_last_of(' ', u.size() - 5)); u += " ..."; } T(x + 118 * k, yy, fit(14, u, room), u, {.95f, .96f, .97f, wait ? 1.f : .80f}); if (mine) s.box.push_back({x - 8 * k, yy - 2 * k, end, yy + 21 * k, int(n), 0}); continue; }
        const bool here = s.usedKeys && (!s.halt || s.inPage) && int(n) == s.row, mouse = s.mx > A - 12 * k && s.mx < B + 12 * k && s.my >= y && s.my < y + hr && s.drag < 0; if (here) pen.round(A - 10 * k, y - 3 * k, B + 10 * k, y + hr - 5 * k, 8 * k, {1, 1, 1, .07f});
        auto label = [&](float yy) { const float tw = T(A, yy, 16, r.name, here || mouse ? ink : vec4{.95f, .96f, .97f, .86f}); if (!r.key.empty()) T(A + tw + 9 * k, yy + 3.5f * k, 12.5f, keymap::shown(r.key), dim); if (r.kind == CHOICE && r.say) { const std::string t = r.say(); T(B - wide(14, t), yy + 2 * k, 14, t, hi); } };
        if (r.kind == NOTE) { const std::string t = r.say(); float px = 13; while (px > 9 && wide(px, t) > B - A) px -= .5f; T(A, y, px, t, dim); }
        else if (r.kind == TOGGLE) { label(y + 2 * k); const bool on = r.get() > .5f; const float sw = 36 * k, sh = 20 * k, sy = y + 5 * k; pen.round(B - sw, sy, B, sy + sh, sh / 2, on ? vec4{.36f, .60f, .82f, 1} : vec4{1, 1, 1, .17f}); pen.disc(on ? B - sh / 2 : B - sw + sh / 2, sy + sh / 2, sh / 2 - 2.6f * k, {1, 1, 1, on ? 1 : .82f}); s.box.push_back({A - 10 * k, y, B + 10 * k, y + hr - 4 * k, int(n), 0}); }
        else if (r.kind == BUTTON) { pen.round(A, y, B, y + 30 * k, 7 * k, {1, 1, 1, mouse ? .18f : .10f}); T((A + B - wide(15, r.name)) / 2, y + 3 * k, 15, r.name, ink); s.box.push_back({A, y, B, y + 30 * k, int(n), 0}); }
        else if (r.kind == SLIDER) {
            label(y); const float val = r.get(), u = std::max(0.f, std::min(1.f, (val - r.lo) / (r.hi - r.lo))); const std::string t = r.show ? r.show(val) : number(val); T(B - wide(16, t), y, 16, t, ink); const float ty = y + 31 * k, x = A + (B - A) * u;
            if (r.look == HOURS) { Moment m = momentShown(); for (int i = 0; i < 96; i++) { m.hour = (i + .5f) / 4; const float e = std::asin(sunAt(m).z) * 180 / PI, d = smoothstep(-8, 8, e), g = std::exp(-e * e / 20); const vec4 c{mixf(.13f, .50f, d) + .45f * g, mixf(.17f, .72f, d), mixf(.30f, .94f, d) - .35f * g, 1}; const float p = A + (B - A) * i / 96.f, q = A + (B - A) * (i + 1) / 96.f; pen.tri({p, ty}, {q, ty}, {q, ty + 7 * k}, c, c, c); pen.tri({p, ty}, {q, ty + 7 * k}, {p, ty + 7 * k}, c, c, c); }
                for (int i = 0; i <= 4; i++) { static const char* L[] = {"12", "6 am", "noon", "6 pm", "12"}; const float tw = wide(11.5f, L[i]), p = A + (B - A) * i / 4.f; T(i == 0 ? p : i == 4 ? p - tw : p - tw / 2, ty + 9 * k, 11.5f, L[i], dim); } }
            else if (r.look == MONTHS) { static const float D[13] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365}; for (int i = 0; i < 12; i++) { const float p = A + (B - A) * D[i] / 365, q = A + (B - A) * D[i + 1] / 365; const vec4 z = yearAt((D[i] + D[i + 1]) / 2); vec3 c = mix(vec3{.50f, .55f, .62f}, vec3{.36f, .62f, .36f}, z.y); c = mix(c, vec3{.80f, .52f, .26f}, smoothstep(.3f, 1, z.z) * (1 - smoothstep(1.2f, 1.9f, z.z))); pen.round(p + .8f * k, ty, q - .8f * k, ty + 7 * k, 1.5f * k, {c.x, c.y, c.z, .9f}); const std::string l(1, "JFMAMJJASOND"[i]); T((p + q - wide(11.5f, l)) / 2, ty + 9 * k, 11.5f, l, dim); } }
            else { pen.round(A, ty + 1 * k, B, ty + 6 * k, 2.5f * k, {1, 1, 1, .16f}); if (x > A + 2 * k) pen.round(A, ty + 1 * k, x, ty + 6 * k, 2.5f * k, {.50f, .72f, .92f, 1}); }
            pen.disc(x, ty + 3.5f * k, 9.5f * k, {0, 0, 0, .30f}); pen.disc(x, ty + 3.5f * k, 7.5f * k, {1, 1, 1, 1}); s.box.push_back({A, y + 20 * k, B, y + hr, int(n), -1}); }
        else {
            label(y); const int cur = int(std::lround(r.get())); const float gap = 6 * k, cw = (B - A - gap * (r.cols - 1)) / r.cols, ch = (r.look == SKIES ? 28 : 26) * k, step = ch + 6 * k;
            for (int i = 0; i < int(r.opt.size()); i++) { const float x = A + (i % r.cols) * (cw + gap), yy = y + 26 * k + (i / r.cols) * step; const bool on = i == cur, m = s.mx >= x && s.mx < x + cw && s.my >= yy && s.my < yy + ch; pen.round(x, yy, x + cw, yy + ch, 7 * k, on ? vec4{.30f, .50f, .70f, .95f} : vec4{1, 1, 1, m ? .17f : .085f}); float px = 13.5f; const float ic = r.look == SKIES ? 25 * k : 0; while (px > 9 && wide(px, r.opt[i]) > cw - 12 * k - ic) px -= .5f;
                const vec4 c = on ? ink : vec4{.95f, .96f, .97f, .88f}; if (ic > 0) pen.sky(i, x + 16 * k, yy + ch / 2, 10.5f * k); T(ic > 0 ? x + 6 * k + ic : x + (cw - wide(px, r.opt[i])) / 2, yy + (ch - px * k * 1.45f) / 2, px, r.opt[i], c); s.box.push_back({x, yy, x + cw, yy + ch, int(n), i}); } }
        y += hr;
    }
    if (!s.halt) T(A, Y0 + H - 26 * k, 12, keymap::name(GLFW_KEY_T) + "  Close      Esc  All settings", dim);
}
}
