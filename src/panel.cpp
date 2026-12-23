// The settings panel: a quiet dark sheet at the right of the picture, worked with the mouse or with the arrow keys. All of it is triangles and letters handed to Renderer::drawHud.
#include "panel.h"
#include "moment.h"
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <cmath>
#include <cstring>
namespace panel {
namespace {
enum Kind { TOGGLE, SLIDER, CHOICE, BUTTON, NOTE };
struct Row { Kind kind = NOTE; std::string name, key; std::function<float()> get; std::function<void(float)> set; float lo = 0, hi = 1, step = .05f; Show show; std::vector<std::string> opt; int cols = 2; std::function<std::string()> say; Look look = PLAIN; };
struct Tab { std::string name; std::vector<Row> rows; };
struct Box { float x0, y0, x1, y1; int row, opt; };      // what can be clicked; opt: -1 the track of a slider, -2 a tab (row is its number), -3 the sheet, -4 the cross
struct State { std::vector<Tab> tabs{{"Weather", {}}, {"Picture", {}}, {"Sound", {}}, {"Walking", {}}}; std::vector<std::pair<std::string, Look>> looks; std::function<std::string()> big, small; bool on = false; float in = 0; int tab = 0, row = 0; std::vector<Box> box; float mx = -1, my = -1; bool held = false, usedKeys = false; int drag = -1; float hold = 0; int last = 0, lastM = 0; };
State& S() { static State s; return s; }
void add(const char* tab, Row r) { for (auto& l : S().looks) if (l.first == r.name) r.look = l.second; auto& T = S().tabs; Tab* t = nullptr; for (auto& q : T) if (q.name == tab) t = &q; if (!t) { T.push_back({tab, {}}); t = &T.back(); } for (auto& q : t->rows) if (q.kind == r.kind && !r.name.empty() && q.name == r.name) { q = std::move(r); return; } t->rows.push_back(std::move(r)); }
Row make(Kind k, const char* name, const char* key, std::function<float()> get, std::function<void(float)> set) { Row r; r.kind = k; r.name = name; r.key = key; r.get = std::move(get); r.set = std::move(set); return r; }
// a step to one side with the arrow keys
void nudge(Row& r, int d, float speed) {
    if (r.kind == TOGGLE) r.set(r.get() > .5f ? 0.f : 1.f); else if (r.kind == BUTTON) { if (d > 0) r.set(1); } else if (r.kind == CHOICE) { const int n = int(r.opt.size()); r.set(float((int(std::lround(r.get())) + d + n * 8) % n)); }
    else if (r.kind == SLIDER) { float v = r.get() + d * r.step * speed; if (r.look == HOURS || r.look == MONTHS) { const float w = r.hi - r.lo; if (v > r.hi) v -= w; if (v < r.lo) v += w; } r.set(std::max(r.lo, std::min(r.hi, v))); }
}
}
std::string percent(float v) { char b[16]; snprintf(b, sizeof b, "%.0f %%", v * 100); return b; }
std::string number(float v) { char b[16]; snprintf(b, sizeof b, std::fabs(v - std::round(v)) < .005f ? "%.0f" : "%.2f", v); return b; }
void toggle(const char* tab, const char* name, std::function<bool()> get, std::function<void(bool)> set, const char* key) { add(tab, make(TOGGLE, name, key, [get] { return get() ? 1.f : 0.f; }, [set](float v) { set(v > .5f); })); }
void slider(const char* tab, const char* name, std::function<float()> get, std::function<void(float)> set, float lo, float hi, float step, Show show, const char* key) { Row r = make(SLIDER, name, key, std::move(get), std::move(set)); r.lo = lo; r.hi = hi; r.step = step; r.show = std::move(show); add(tab, std::move(r)); }
void choice(const char* tab, const char* name, std::vector<std::string> options, std::function<int()> get, std::function<void(int)> set, const char* key, int columns) { Row r = make(CHOICE, name, key, [get] { return float(get()); }, [set](float v) { set(int(v + .5f)); }); r.opt = std::move(options); r.cols = std::max(1, columns); add(tab, std::move(r)); }
void button(const char* tab, const char* name, std::function<void()> press, const char* key) { add(tab, make(BUTTON, name, key, [] { return 0.f; }, [press](float) { press(); })); }
void note(const char* tab, std::function<std::string()> text) { Row r = make(NOTE, "", "", [] { return 0.f; }, [](float) {}); r.say = std::move(text); add(tab, std::move(r)); }
void style(const char* name, Look look) { S().looks.push_back({name, look}); for (auto& t : S().tabs) for (auto& r : t.rows) if (r.name == name) r.look = look; }
void title(std::function<std::string()> big, std::function<std::string()> small) { S().big = std::move(big); S().small = std::move(small); }
bool open() { return S().on; } void settle() { S().in = S().on ? 1.f : 0.f; }
void show(bool on, const char* tab) { auto& s = S(); s.on = on; s.drag = -1; s.usedKeys = false; if (tab) for (size_t k = 0; k < s.tabs.size(); k++) if (s.tabs[k].name == tab) s.tab = int(k); }
bool takes(int k) { return S().on && (k == GLFW_KEY_UP || k == GLFW_KEY_DOWN || k == GLFW_KEY_LEFT || k == GLFW_KEY_RIGHT || k == GLFW_KEY_ENTER || k == GLFW_KEY_TAB || k == GLFW_KEY_ESCAPE); }
static const Box* hit(float x, float y) { auto& s = S(); const Box* b = nullptr; for (auto& q : s.box) if (x >= q.x0 && x < q.x1 && y >= q.y0 && y < q.y1) b = &q; return b; }      // the last one drawn lies on top
bool over() { auto& s = S(); return s.on && (s.drag >= 0 || hit(s.mx, s.my)); }
static void slide(Row& r, const Box& b, float x) { const float u = std::max(0.f, std::min(1.f, (x - b.x0) / (b.x1 - b.x0))), v = r.lo + (r.hi - r.lo) * u; r.set(r.look == PLAIN ? std::min(r.hi, r.lo + std::round((v - r.lo) / r.step) * r.step) : v); }
void poll(GLFWwindow* w, float dt, int fbw, int fbh, bool free) {
    auto& s = S(); auto key = [&](int k) { return glfwGetKey(w, k) == GLFW_PRESS; }; const int m = key(GLFW_KEY_M); if (m && !s.lastM) show(!s.on); s.lastM = m; s.in += ((s.on ? 1.f : 0.f) - s.in) * (1 - std::exp(-dt * 16)); if (!s.on) return;
    if (free) { double x, y; int ww, wh; glfwGetCursorPos(w, &x, &y); glfwGetWindowSize(w, &ww, &wh); const float nx = float(x) * fbw / std::max(1, ww), ny = float(y) * fbh / std::max(1, wh); if (std::fabs(nx - s.mx) + std::fabs(ny - s.my) > 1) s.usedKeys = false; s.mx = nx; s.my = ny; } else s.mx = s.my = -1;
    const bool b = free && glfwGetMouseButton(w, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS, down = b && !s.held;
    if (down) if (const Box* p = hit(s.mx, s.my)) { const Box q = *p; auto& rows = s.tabs[s.tab].rows;
        if (q.opt == -4) show(false); else if (q.opt == -2) { s.tab = q.row; s.row = 0; } else if (q.opt != -3 && q.row < int(rows.size())) { Row& r = rows[q.row]; s.row = q.row; if (r.kind == SLIDER) { s.drag = q.row; slide(r, q, s.mx); } else if (r.kind == CHOICE) r.set(float(q.opt)); else nudge(r, 1, 1); } }
    auto& rows = s.tabs[s.tab].rows; if (b && s.held && s.drag >= 0) for (auto& q : s.box) if (q.row == s.drag && q.opt == -1) { slide(rows[s.drag], q, s.mx); break; }
    if (!b) s.drag = -1; s.held = b;
    int now = 0; for (int k : {GLFW_KEY_UP, GLFW_KEY_DOWN, GLFW_KEY_LEFT, GLFW_KEY_RIGHT, GLFW_KEY_ENTER, GLFW_KEY_TAB, GLFW_KEY_ESCAPE}) if (key(k)) now = k;
    s.hold = now && now == s.last ? s.hold + dt : 0; const bool first = now && now != s.last; s.last = now; if (!now) return;
    if (now == GLFW_KEY_ESCAPE) { if (first) show(false); return; } s.usedKeys = true; if (now == GLFW_KEY_TAB) { if (first) { do s.tab = (s.tab + 1) % int(s.tabs.size()); while (s.tabs[s.tab].rows.empty()); s.row = 0; } return; }
    static float beat = 0; beat = first ? 0 : beat + dt; const bool again = s.hold > .35f && beat > .12f; if (again) beat = 0; const int n = int(rows.size()); if (!n) return; s.row = std::min(s.row, n - 1);
    if ((now == GLFW_KEY_UP || now == GLFW_KEY_DOWN) && (first || again)) for (int k = 0; k < n; k++) { s.row = (s.row + (now == GLFW_KEY_DOWN ? 1 : n - 1)) % n; if (rows[s.row].kind != NOTE) break; }
    Row& r = rows[s.row]; const int d = now == GLFW_KEY_LEFT ? -1 : now == GLFW_KEY_RIGHT || now == GLFW_KEY_ENTER ? 1 : 0; if (d && (first || (r.kind == SLIDER && s.hold > .3f) || (r.kind == CHOICE && again))) nudge(r, d, first || r.kind != SLIDER ? 1 : dt * 14 * std::min(4.f, 1 + s.hold));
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
    auto& s = S(); s.box.clear(); if (s.in < .02f) return; if (s.tabs[s.tab].rows.empty()) s.tab = 0; const float k = std::max(1.f, std::min(h / 860.f, w / 1100.f)), W = 392 * k, P = 22 * k; Pen pen{v, std::min(1.f, s.in * 1.05f)}; auto& rows = s.tabs[s.tab].rows;
    const vec4 ink{.95f, .96f, .97f, 1}, dim{.95f, .96f, .97f, .62f}, faint{1, 1, 1, .10f}, hi{.62f, .80f, .96f, 1};
    auto T = [&](float x, float y, float px, const std::string& t, vec4 c) { const float q[4] = {c.x, c.y, c.z, c.w * pen.a}; return text(v, x, y, px * k, t, q, false); }; auto wide = [&](float px, const std::string& t) { const float q[4] = {0, 0, 0, 0}; return text(v, 0, 0, px * k, t, q, true); };
    const float TOP = 100 * k; auto tall = [&](const Row& r) { switch (r.kind) { case TOGGLE: case BUTTON: return 38 * k; case SLIDER: return (r.look == PLAIN ? 50 : 62) * k; case CHOICE: return (33 + ((int(r.opt.size()) + r.cols - 1) / r.cols) * (r.look == SKIES ? 34 : 32)) * k; default: return 24 * k; } };
    float H = TOP + 62 * k; for (auto& r : rows) H += tall(r); const float X1 = w - 20 * k + (1 - pen.a) * 30 * k, X0 = X1 - W, Y0 = std::max(8 * k, std::min(20 * k, (h - H) / 2)), A = X0 + P, B = X1 - P;
    pen.round(X0 - 1, Y0 - 1, X1 + 1, Y0 + H + 1, 15 * k, {1, 1, 1, .10f}); pen.round(X0, Y0, X1, Y0 + H, 14 * k, {.045f, .055f, .068f, .84f}); if (s.on) s.box.push_back({X0, Y0, X1, Y0 + H, 0, -3});
    if (s.big) { float px = 26; const std::string t = s.big(); while (px > 16 && wide(px, t) > W - 2 * P - 30 * k) px -= 1; T(A, Y0 + 14 * k, px, t, ink); } if (s.small) T(A, Y0 + 52 * k, 15, s.small(), dim);
    { const float cx = X1 - 26 * k, cy = Y0 + 28 * k, r = 5.5f * k; const bool on = std::fabs(s.mx - cx) < 14 * k && std::fabs(s.my - cy) < 14 * k; pen.line({cx - r, cy - r}, {cx + r, cy + r}, 1.8f * k, on ? ink : dim); pen.line({cx - r, cy + r}, {cx + r, cy - r}, 1.8f * k, on ? ink : dim); if (s.on) s.box.push_back({cx - 14 * k, cy - 14 * k, cx + 14 * k, cy + 14 * k, 0, -4}); }
    float y = Y0 + TOP - 14 * k; { float x = A; for (size_t t = 0; t < s.tabs.size(); t++) { if (s.tabs[t].rows.empty()) continue; const float tw = wide(16, s.tabs[t].name); const bool on = int(t) == s.tab, m = s.mx > x - 8 * k && s.mx < x + tw + 8 * k && s.my > y - 4 * k && s.my < y + 28 * k; T(x, y - 2 * k, 16, s.tabs[t].name, on || m ? ink : dim); if (on) pen.round(x, y + 26 * k, x + tw, y + 28.5f * k, k, hi); s.box.push_back({x - 8 * k, y - 4 * k, x + tw + 8 * k, y + 30 * k, int(t), -2}); x += tw + 24 * k; } pen.round(A, y + 28 * k, B, y + 29 * k, .5f * k, faint); } y += 44 * k;
    for (size_t n = 0; n < rows.size(); n++) {
        Row& r = rows[n]; const float hr = tall(r); const bool here = s.usedKeys && int(n) == s.row, mouse = s.mx > X0 && s.mx < X1 && s.my >= y && s.my < y + hr && s.drag < 0; if (here) pen.round(A - 10 * k, y - 3 * k, B + 10 * k, y + hr - 5 * k, 8 * k, {1, 1, 1, .07f});
        auto label = [&](float yy) { const float tw = T(A, yy, 16, r.name, here || mouse ? ink : vec4{.95f, .96f, .97f, .86f}); if (!r.key.empty()) T(A + tw + 9 * k, yy + 3.5f * k, 12.5f, r.key, {1, 1, 1, .38f}); };
        if (r.kind == NOTE) T(A, y, 13, r.say(), dim);
        else if (r.kind == TOGGLE) { label(y + 2 * k); const bool on = r.get() > .5f; const float sw = 36 * k, sh = 20 * k, sy = y + 5 * k; pen.round(B - sw, sy, B, sy + sh, sh / 2, on ? vec4{.36f, .60f, .82f, 1} : vec4{1, 1, 1, .17f}); pen.disc(on ? B - sh / 2 : B - sw + sh / 2, sy + sh / 2, sh / 2 - 2.6f * k, {1, 1, 1, on ? 1 : .82f}); s.box.push_back({A - 10 * k, y, B + 10 * k, y + hr - 4 * k, int(n), 0}); }
        else if (r.kind == BUTTON) { pen.round(A, y, B, y + 30 * k, 7 * k, {1, 1, 1, mouse ? .18f : .10f}); T((A + B - wide(15, r.name)) / 2, y + 3 * k, 15, r.name, ink); s.box.push_back({A, y, B, y + 30 * k, int(n), 0}); }
        else if (r.kind == SLIDER) {
            label(y); const float val = r.get(), u = std::max(0.f, std::min(1.f, (val - r.lo) / (r.hi - r.lo))); const std::string t = r.show ? r.show(val) : number(val); T(B - wide(16, t), y, 16, t, ink); const float ty = y + 31 * k, x = A + (B - A) * u;
            if (r.look == HOURS) { Moment m = momentShown(); for (int i = 0; i < 96; i++) { m.hour = (i + .5f) / 4; const float e = std::asin(sunAt(m).z) * 180 / PI, d = smoothstep(-8, 8, e), g = std::exp(-e * e / 20); const vec4 c{mixf(.13f, .50f, d) + .45f * g, mixf(.17f, .72f, d), mixf(.30f, .94f, d) - .35f * g, 1}; const float p = A + (B - A) * i / 96.f, q = A + (B - A) * (i + 1) / 96.f; pen.tri({p, ty}, {q, ty}, {q, ty + 7 * k}, c, c, c); pen.tri({p, ty}, {q, ty + 7 * k}, {p, ty + 7 * k}, c, c, c); }
                for (int i = 0; i <= 4; i++) { static const char* L[] = {"12", "6 am", "noon", "6 pm", "12"}; const float tw = wide(11.5f, L[i]), p = A + (B - A) * i / 4.f; T(i == 0 ? p : i == 4 ? p - tw : p - tw / 2, ty + 9 * k, 11.5f, L[i], {1, 1, 1, .42f}); } }
            else if (r.look == MONTHS) { static const float D[13] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365}; for (int i = 0; i < 12; i++) { const float p = A + (B - A) * D[i] / 365, q = A + (B - A) * D[i + 1] / 365; const vec4 z = yearAt((D[i] + D[i + 1]) / 2); vec3 c = mix(vec3{.50f, .55f, .62f}, vec3{.36f, .62f, .36f}, z.y); c = mix(c, vec3{.80f, .52f, .26f}, smoothstep(.3f, 1, z.z) * (1 - smoothstep(1.2f, 1.9f, z.z))); pen.round(p + .8f * k, ty, q - .8f * k, ty + 7 * k, 1.5f * k, {c.x, c.y, c.z, .9f}); const std::string l(1, "JFMAMJJASOND"[i]); T((p + q - wide(11.5f, l)) / 2, ty + 9 * k, 11.5f, l, {1, 1, 1, .42f}); } }
            else { pen.round(A, ty + 1 * k, B, ty + 6 * k, 2.5f * k, {1, 1, 1, .16f}); if (x > A + 2 * k) pen.round(A, ty + 1 * k, x, ty + 6 * k, 2.5f * k, {.50f, .72f, .92f, 1}); }
            pen.disc(x, ty + 3.5f * k, 9.5f * k, {0, 0, 0, .30f}); pen.disc(x, ty + 3.5f * k, 7.5f * k, {1, 1, 1, 1}); s.box.push_back({A, y + 20 * k, B, y + hr, int(n), -1}); }
        else {
            label(y); const int cur = int(std::lround(r.get())); const float gap = 6 * k, cw = (B - A - gap * (r.cols - 1)) / r.cols, ch = (r.look == SKIES ? 28 : 26) * k, step = ch + 6 * k;
            for (int i = 0; i < int(r.opt.size()); i++) { const float x = A + (i % r.cols) * (cw + gap), yy = y + 26 * k + (i / r.cols) * step; const bool on = i == cur, m = s.mx >= x && s.mx < x + cw && s.my >= yy && s.my < yy + ch; pen.round(x, yy, x + cw, yy + ch, 7 * k, on ? vec4{.30f, .50f, .70f, .95f} : vec4{1, 1, 1, m ? .17f : .085f}); float px = 13.5f; const float ic = r.look == SKIES ? 25 * k : 0; while (px > 9 && wide(px, r.opt[i]) > cw - 12 * k - ic) px -= .5f;
                const vec4 c = on ? ink : vec4{.95f, .96f, .97f, .88f}; if (ic > 0) pen.sky(i, x + 16 * k, yy + ch / 2, 10.5f * k); T(ic > 0 ? x + 6 * k + ic : x + (cw - wide(px, r.opt[i])) / 2, yy + (ch - px * k * 1.45f) / 2, px, r.opt[i], c); s.box.push_back({x, yy, x + cw, yy + ch, int(n), i}); } }
        y += hr;
    }
    T(A, Y0 + H - 26 * k, 12, "M closes. Mouse, or arrow keys and Tab", {1, 1, 1, .38f});
}
}
