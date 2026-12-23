#include <filesystem>
#include <iostream>
#include <sstream>
// Entry point: window, input, walking, HUD, and the headless --shots / --bake tools.
#include "bake.h"
#include "bench.h"
#include "bvh.h"
#include "fall.h"
#include "lettering.h"
#include "panel.h"
#include "render.h"
#include "meter.h"
#include "robot.h"
#include "stb_image_write.h"
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#include <emscripten/html5.h>
#endif
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
const int kReady = W_WET + 1;      // weathers that can be chosen
struct App {
    World w; Renderer r; Camera cam; Bvh col; GLFWwindow* win = nullptr; double last = 0, mx = 0, my = 0; bool grabbed = false, fly = false, hud = true, help = true; float vz = 0, bob = 0, feet = 0; bool ground = true; vec3 vel; float fps = 60; int keyPrev[512] = {0}; float place = 0; std::string placeName; int lookNo = 0; bool night = false; float clock = 0 /* seconds for which the clock bar is still shown */, held = 0; int want = 0; Moment wantAt;      // the light a web page is still downloading: a preset, or with -1 a moment
    float eye = 1.70f;
};
static App* A;
static bool gHeadless = false; static int gFake[512] = {0};      // scripted keys for --walk
static bool down(App& a, int k) { return gHeadless ? gFake[k] != 0 : !panel::takes(k) && glfwGetKey(a.win, k) == GLFW_PRESS; }
static std::string gStage;
static void stage(World& w) { float x = 0; size_t p = 0; while (p < gStage.size()) { size_t e = gStage.find(',', p); if (e == std::string::npos) e = gStage.size(); std::string n = gStage.substr(p, e - p); p = e + 1; int k = w.proto(n); if (k < 0) { fprintf(stderr, "no model %s\n", n.c_str()); continue; } float r = w.protos[k].radius * .8f; x += r; w.put(k, {x, -900, 200}); x += r + .5f; } w.st.frame({0, 0, 0}); w.st.tint = {150, 150, 150}; w.st.box({-20, -940, 199}, {x + 20, -860, 200}, M_CONCRETE); w.st.tint = {}; }
void longStones(Mesh& m);      // world.cpp
void jointStyle(Mesh& m);      // which walls of pale stone have open joints (world.cpp)
static bool gNoCaps = false;
static void buildAll(World& w, float cityRadius) { double t = nowSeconds(); w.cityRadius = cityRadius; if (!loadWorld(w)) exit(1); buildKit(w); shrubNames(w); loadModels(w); signModels(w); buildGround(w); footprints(w); buildCampus(w); buildStreets(w); buildCity(w); buildHorizon(w); buildProps(w); buildTrees(w); upperCampusPlants(w); runOwn(w, 2); resolveShrubs(w); markHomes(w); if (!gNoCaps) addCaps(w); buildBorders(w); jointStyle(w.st); longStones(w.st); if (!gStage.empty()) stage(w); giveBack(); fprintf(stderr, "world built in %.1fs\n", nowSeconds() - t); }
// what a walker bumps into: the finest shape of a thing that is still cheap (a parked car is a plain body), nothing for what stands on roofs
static int bodyLod(const Proto& P) { int l = P.nlod > 1 ? 1 : 0; if (P.tree) return l; while (l + 1 < P.nlod && P.lod[l].i.size() > 1500 && !P.lod[l + 1].i.empty()) l++; return l; }
static void buildCollision(App& a) {
    findRooms();
    // small pieces high up on the walls stop nobody: the highest ground within some metres, and what is tiny and well above it is left out
    const int HX = 336, HY = 396; std::vector<float> top(size_t(HX) * HY, -1e9f), high(top.size()); parallelFor(HY, [&](int j) { for (int i = 0; i < HX; i++) for (float u : {.5f, 2.f, 3.5f}) for (float v : {.5f, 2.f, 3.5f}) top[size_t(j) * HX + i] = std::max(top[size_t(j) * HX + i], a.w.groundZ(-672 + i * 4 + u, -792 + j * 4 + v)); });
    for (int j = 0; j < HY; j++) for (int i = 0; i < HX; i++) { float z = -1e9f; for (int y = std::max(0, j - 1); y <= std::min(HY - 1, j + 1); y++) for (int x = std::max(0, i - 1); x <= std::min(HX - 1, i + 1); x++) z = std::max(z, top[size_t(y) * HX + x]); high[size_t(j) * HX + i] = z + 10; }
    auto far = [&](vec3 p, vec3 q, vec3 r) { const float z = std::min({p.z, q.z, r.z}); const int i = int((p.x + 672) / 4), j = int((p.y + 792) / 4); return i >= 0 && j >= 0 && i < HX && j < HY && z > high[size_t(j) * HX + i] && dot(q - p, q - p) < 1 && dot(r - p, r - p) < 1; };
    auto aloft = [&](const Inst& in) { return in.p.z > a.w.groundZ(in.p.x, in.p.y) + 6; };
    std::vector<vec3> v; auto keep = [](vec3 p) { return std::fabs(p.x) < 640 && std::fabs(p.y) < 760; }; auto& m = a.w.st;
    for (size_t i = 0; i + 2 < m.i.size(); i += 3) { const Vtx &p = m.v[m.i[i]], &q = m.v[m.i[i + 1]], &r = m.v[m.i[i + 2]]; if (p.mat == M_ROADPAINT || (p.ex[1] == 77 && (p.mat == M_IRON || p.mat == M_BRONZE || p.mat == M_VERDIGRIS || p.mat == M_ALU || p.mat == M_CHROME || p.mat == M_PAINT || p.mat == M_SASH)) /* railings: railkit.cpp gives them a plain strip instead */ || !keep(p.p) || p.p.z > 120 || far(p.p, q.p, r.p)) continue; v.push_back(p.p); v.push_back(q.p); v.push_back(r.p); }
    for (size_t k = 0; k < a.w.protos.size(); k++) if (a.w.protos[k].collide) { auto& P = a.w.protos[k]; const Mesh& g = P.lod[bodyLod(P)]; for (auto& in : a.w.inst[k]) if (keep(in.p) && !aloft(in) && !(P.vehicle && (in.ex[0] & 12))) for (size_t n = 0; n < g.i.size(); n++) { uint32_t i = g.i[n]; if (P.tree) { if (n % 3 == 0) { vec3 lo = g.v[g.i[n]].p, hi = lo; for (int e = 1; e < 3; e++) { vec3 q = g.v[g.i[n + e]].p; lo = {std::min(lo.x, q.x), std::min(lo.y, q.y), std::min(lo.z, q.z)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y), std::max(hi.z, q.z)}; } vec3 m = (lo + hi) * (.5f * in.scale); if (lo.z * in.scale > 2.2f || m.x * m.x + m.y * m.y > 1.4f) { n += 2; continue; } } /* only the trunk stops a walker: one ducks under a limb and brushes twigs aside */ const Vtx& t = g.v[i]; vec3 q = t.p * in.scale; float c = std::cos(in.yaw), s = std::sin(in.yaw); v.push_back({in.p.x + q.x * c - q.y * s, in.p.y + q.x * s + q.y * c, in.p.z + q.z}); } else v.push_back(instXf(in, g.v[i])); } }
    if (getenv("PASSTIME")) { std::vector<std::pair<size_t, std::string>> top; for (size_t k = 0; k < a.w.protos.size(); k++) if (a.w.protos[k].collide) { auto& P = a.w.protos[k]; const Mesh& g = P.lod[bodyLod(P)]; size_t c = 0; for (auto& in : a.w.inst[k]) c += keep(in.p) && !aloft(in); top.push_back({c * g.i.size() / 3, P.name + (P.tree ? " (tree)" : "")}); } std::sort(top.rbegin(), top.rend()); fprintf(stderr, "collision: %zu triangles, %zu of them static\n", v.size() / 3, m.i.size() / 3); for (size_t i = 0; i < 25 && i < top.size(); i++) if (top[i].first) fprintf(stderr, "  %9zu %s\n", top[i].first, top[i].second.c_str()); }
    v.insert(v.end(), a.w.colTri.begin(), a.w.colTri.end()); a.col.build(std::move(v), {}, 6);
}
// ---- walking ------------------------------------------------------------------------
static float floorAt(App& a, vec3 p, float up, float down) { Bvh::Hit h; float best = -1e9f; for (int k = 0; k < 5; k++) { vec3 o{p.x + (k == 1 ? .16f : k == 2 ? -.16f : 0), p.y + (k == 3 ? .16f : k == 4 ? -.16f : 0), p.z + up}; if (a.col.trace(o, {0, 0, -1}, up + down, h) && std::fabs(h.n.z) > .5f) best = std::max(best, o.z - h.t); } return best; }
static float ceilingOver(App& a, vec3 p) { Bvh::Hit h; return a.col.trace({p.x, p.y, p.z + 1.7f}, {0, 0, 1}, 200, h) ? h.t + 1.7f : 200; }
// The inside of a building behind a door or a pane, empty up to the roof. Porches, arcades and lobbies have a ceiling: the highest, Low's, is 11 m up; no ceiling at all is a yard.
static bool shellAt(App& a, vec3 p) { if (!roomAt(p) || (p.x > 233 && p.x < 248 && p.y > -23 && p.y < -15) /* East Campus: an open stair in a tall shaft */) return false; const float c = ceilingOver(a, p); return c > 12.5f && c < 190; }
static vec3 slide(App& a, vec3 p, vec3 d) {            // push a vertical capsule out of walls
    const float R = .30f; vec3 q = p + d; for (int it = 0; it < 4; it++) { bool hit = false; for (float hz : {.73f, 1.1f, 1.55f}) { vec3 c{q.x, q.y, q.z + hz}; vec3 push{0, 0, 0}; float deep = 0; a.col.query(c - vec3{R, R, R}, c + vec3{R, R, R}, [&](const Bvh::Tri& t) {
        vec3 ab = t.e1, ac = t.e2, ap = c - t.a; float d1 = dot(ab, ap), d2 = dot(ac, ap); vec3 cp; vec3 b = t.a + ab, e = t.a + ac; vec3 bp = c - b, ep = c - e; float d3 = dot(ab, bp), d4 = dot(ac, bp), d5 = dot(ab, ep), d6 = dot(ac, ep), vc = d1 * d4 - d3 * d2, vb = d5 * d2 - d1 * d6, va = d3 * d6 - d5 * d4;
        if (d1 <= 0 && d2 <= 0) cp = t.a; else if (d3 >= 0 && d4 <= d3) cp = b; else if (vc <= 0 && d1 >= 0 && d3 <= 0) cp = t.a + ab * (d1 / (d1 - d3)); else if (d6 >= 0 && d5 <= d6) cp = e; else if (vb <= 0 && d2 >= 0 && d6 <= 0) cp = t.a + ac * (d2 / (d2 - d6)); else if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) cp = b + (e - b) * ((d4 - d3) / ((d4 - d3) + (d5 - d6))); else { float dn = 1 / (va + vb + vc); cp = t.a + ab * (vb * dn) + ac * (vc * dn); }
        vec3 dv = c - cp; dv.z = 0; vec3 fv = c - cp; float L = length(fv), Lh = length(dv); if (L < R && Lh > 1e-4f) { float dp = R - L; if (dp > deep) { deep = dp; push = dv * (dp / Lh); } } }); if (deep > 0) { q += push; hit = true; } } if (!hit) break; } return q;
}
static float gDay = -1;      // --day MMDD: the day of the year that the plants show, whatever the light
static void teleport(App& a, float x, float y, float yawDeg) { float z = a.w.groundZ(x, y); a.cam.p = {x, y, z + a.eye}; a.feet = z; a.cam.yaw = yawDeg * PI / 180; a.cam.pitch = 0; a.vel = {0, 0, 0}; a.vz = 0; }
static const struct { const char* n; float x, y, yaw; } kSpots[] = {{"College Walk, Broadway gate", -114, -104.7f, 0}, {"Low Plaza", -.5f, -84, 90}, {"Alma Mater", 7, -58, 118}, {"South Lawn and Butler Library", -.5f, -122, 270}, {"St Paul's Chapel", 47, 2, -4}, {"Uris Hall and the Curl", 9, 40, 110}, {"Avery Hall", 30, 26, 18}, {"Van Am Quad", 78, -168, -120}, {"Revson Plaza", 150, -22, -140}, {"Broadway at 116th Street", -148, -96, -28}, {"Barnard College", -158, -6, 160}, {"Amsterdam Avenue at 116th", 128, -92, 100}, {"Riverside Church", -338, 262, 48}, {"Grant's Tomb", -380, 400, 80}, {"Riverside Park and the Hudson", -352, 120, 172}};
static bool pressed(App& a, int k) { int s = down(a, k); bool e = s && !a.keyPrev[k]; a.keyPrev[k] = s; return e; }
static void choosePreset(App& a, int k) {
#ifdef __EMSCRIPTEN__
    a.want = k; if (EM_ASM_INT({ return Module.needLight($0) ? 1 : 0; }, kPresets[k].moment ? 1 : 0)) return;      // the page downloads the light of the overcast looks (0) or of the free clock (1) and calls web_light when it is here
#endif
    a.r.dayForced = gDay; a.r.setPreset(k); a.lookNo = k;
}
static bool freeAt(App& a, vec3 p) {                    // can one walk off in at least three of eight directions?
    int n = 0; for (int k = 0; k < 8; k++) { vec3 d{std::cos(k * PI / 4) * .1f, std::sin(k * PI / 4) * .1f, 0}, q = p; for (int i = 0; i < 4; i++) { vec3 r = slide(a, q, d); float g = floorAt(a, r, .55f, 60); if (g > q.z + .42f) break; r.z = g; q = r; } n += length(vec3{q.x - p.x, q.y - p.y, 0}) > .3f; } return n >= 3;
}
// The clock, the calendar and the weather by hand: [ ] move the hour, with Shift the date, V the weather. The first touch starts from the hour that the present look shows.
static Moment startMoment(App& a) { return a.r.day.on ? a.r.day.m : Moment{361, a.r.look.base ? 16.7f : 15.25f, W_OVERCAST}; }
Moment momentShown() { return A ? startMoment(*A) : Moment{}; }
static void setMoment(App& a, const Moment& m) {
#ifdef __EMSCRIPTEN__
    if (EM_ASM_INT({ return Module.needLight($0) ? 1 : 0; }, 1)) { a.want = -1; a.wantAt = m; return; }
#endif
    a.r.setMoment(m); a.lookNo = -1; a.clock = panel::open() ? 0 : 3.5f;
}
static void clockKeys(App& a, float dt) {
    const bool sh = down(a, GLFW_KEY_LEFT_SHIFT) || down(a, GLFW_KEY_RIGHT_SHIFT); const float d = float(down(a, GLFW_KEY_RIGHT_BRACKET)) - float(down(a, GLFW_KEY_LEFT_BRACKET)); a.clock = std::max(0.f, a.clock - dt); a.held = d != 0 ? std::min(1.f, a.held + dt * 1.6f) : 0;      // starts slowly, so that a tap moves a few minutes
    if (d != 0) { Moment m = startMoment(a); if (sh) m.day += d * dt * mixf(2, 24, a.held); else { m.hour += d * dt * mixf(.12f, 1.1f, a.held); if (m.hour >= 24) { m.hour -= 24; m.day += 1; } if (m.hour < 0) { m.hour += 24; m.day -= 1; } } setMoment(a, m); }
    if (pressed(a, GLFW_KEY_V)) { Moment m = startMoment(a); if (a.r.day.on) do m.weather = (m.weather + 1) % kReady; while (m.day > 105 && m.day < 310 && (m.weather == W_FLURRY || m.weather == W_SNOW || m.weather == W_WHITE)); setMoment(a, m); }
}
// The rows of the settings panel (panel.h) that belong to nobody else.
static void settings(App& a) {
    panel::title([&a] { const std::string n = momentName(startMoment(a)); return n.substr(0, n.rfind(',')); }, [&a] { std::string n = weatherName(startMoment(a).weather); n[0] = char(toupper(n[0])); return n + ", wind " + windWords(weatherNow().mean); });
    panel::style("Day of the year", panel::MONTHS); panel::style("Time of day", panel::HOURS); panel::style("Weather", panel::SKIES);
    panel::slider("Weather", "Day of the year", [&a] { return startMoment(a).day; }, [&a](float v) { Moment m = startMoment(a); m.day = v; setMoment(a, m); }, 1, 365.9f, 1, [](float v) { const std::string n = momentName({v, 0, 0}); return n.substr(0, n.find(',')); }, "Shift [ ]");
    panel::slider("Weather", "Time of day", [&a] { return startMoment(a).hour; }, [&a](float v) { Moment m = startMoment(a); m.hour = std::min(v, 23.99f); setMoment(a, m); }, 0, 24, .25f, [](float v) { const std::string n = momentName({1, v, 0}); return n.substr(n.find(',') + 2, n.rfind(',') - n.find(',') - 2); }, "[ ]");
    std::vector<std::string> sky; for (int k = 0; k < kReady; k++) { sky.push_back(weatherName(k)); sky[k][0] = char(toupper(sky[k][0])); } panel::choice("Weather", "Weather", sky, [&a] { return startMoment(a).weather; }, [&a](int k) { Moment m = startMoment(a); m.weather = k; setMoment(a, m); }, "V");
    panel::slider("Weather", "Wind", [] { return weatherNow().mean; }, [](float v) { askWind(v); }, 0, 16, .5f, windWords); panel::toggle("Weather", "Changes by itself", weatherRuns, letWeatherRun);
    std::vector<std::string> looks; for (int k = 0; k < kPresetCount; k++) looks.push_back(std::to_string(k + 1) + "  " + kPresets[k].name); panel::choice("Weather", "Ready-made lights", looks, [&a] { return a.lookNo; }, [&a](int k) { choosePreset(a, k); }, "1 to 6");
    panel::slider("Picture", "Render scale", [&a] { return a.r.scale; }, [&a](float v) { if (std::fabs(v - a.r.scale) > .02f) a.r.resize(a.r.W, a.r.H, v); }, .4f, 1.5f, .05f, panel::percent, "+ -"); panel::slider("Picture", "Brightness", [&a] { return a.r.expoBias; }, [&a](float v) { a.r.expoBias = v; }, -2, 2, .1f, [](float v) { char b[24]; snprintf(b, sizeof b, "%+.1f stops", v); return std::string(b); }, ", .");
    panel::toggle("Picture", "Reflections", [&a] { return a.r.ssrOn; }, [&a](bool on) { a.r.ssrOn = on; }, "R"); panel::toggle("Picture", "Winter covers on hedges", [&a] { return a.r.showDay(); }, [&a](bool on) { a.r.dayOn = on; }, "T"); panel::toggle("Picture", "Help at the left", [&a] { return a.help; }, [&a](bool on) { a.help = on; }, "H");
    panel::toggle("Walking", "Fly", [&a] { return a.fly; }, [&a](bool on) { a.fly = on; a.vz = 0; }, "F");
}
static float penText(std::vector<float>& o, float x, float y, float px, const std::string& s, const float c[4], bool measure);
static void lookRound(App& a, bool on) { a.grabbed = on; glfwSetInputMode(a.win, GLFW_CURSOR, on ? GLFW_CURSOR_DISABLED : GLFW_CURSOR_NORMAL); if (on) glfwGetCursorPos(a.win, &a.mx, &a.my); }      // the mouse belongs to the view, or to the panel
static void update(App& a, float dt) {
    auto K = [&](int k) { return down(a, k); }; Camera& c = a.cam; float f = (K(GLFW_KEY_W) || K(GLFW_KEY_UP)) - (K(GLFW_KEY_S) || K(GLFW_KEY_DOWN)), s = (K(GLFW_KEY_D) || K(GLFW_KEY_RIGHT)) - (K(GLFW_KEY_A) || K(GLFW_KEY_LEFT)); bool run = K(GLFW_KEY_LEFT_SHIFT);
    for (int k = 0; k < kPresetCount; k++) if (pressed(a, GLFW_KEY_1 + k)) choosePreset(a, k); if (pressed(a, GLFW_KEY_F)) { a.fly = !a.fly; a.vz = 0; } if (pressed(a, GLFW_KEY_H)) a.help = !a.help; if (pressed(a, GLFW_KEY_T)) a.r.dayOn = !a.r.showDay(); if (pressed(a, GLFW_KEY_TAB)) { static int sp = 0; sp = (sp + 1) % int(sizeof(kSpots) / sizeof(kSpots[0])); teleport(a, kSpots[sp].x, kSpots[sp].y, kSpots[sp].yaw); a.placeName = kSpots[sp].n; a.place = 4; }
    if (pressed(a, GLFW_KEY_EQUAL)) a.r.resize(a.r.W, a.r.H, a.r.scale < .99f && a.r.scale > .87f ? 1.f : std::min(1.5f, a.r.scale + .1f)); if (pressed(a, GLFW_KEY_MINUS)) a.r.resize(a.r.W, a.r.H, std::max(.4f, a.r.scale - .1f)); if (pressed(a, GLFW_KEY_R)) a.r.ssrOn = !a.r.ssrOn; a.r.expoBias += dt * ((K(GLFW_KEY_PERIOD) ? 1.f : 0) - (K(GLFW_KEY_COMMA) ? 1.f : 0)); clockKeys(a, dt);
    vec3 fw{std::cos(c.yaw), std::sin(c.yaw), 0}, rt{fw.y, -fw.x, 0}; vec3 want = fw * f + rt * s; float l = length(want); if (l > 1) want = want * (1 / l);
    if (a.fly) { vec3 d = c.dir() * f + rt * s + vec3{0, 0, float(K(GLFW_KEY_E) || K(GLFW_KEY_SPACE)) - float(K(GLFW_KEY_Q))}; float sp = run ? 60.f : 14.f; a.vel = mix(a.vel, d * sp, 1 - std::exp(-dt * 6)); c.p += a.vel * dt; a.feet = c.p.z - a.eye; return; }
    float sp = run ? 5.2f : 1.9f; a.vel = mix(a.vel, want * sp, 1 - std::exp(-dt * (a.ground ? 10.f : 1.5f))); vec3 p{c.p.x, c.p.y, a.feet}; int n = std::max(1, int(length(a.vel) * dt / .12f) + 1);
    static float from = 0; if (a.ground) from = p.z;      // the ground last stood on
    for (int i = 0; i < n; i++) { const vec3 step = vec3{a.vel.x, a.vel.y, 0} * (dt / n); vec3 q = slide(a, p, step); float g = floorAt(a, q, .55f, 60);
        for (int e = 0; e < 3 && g > -1e8f && (g < from - LEDGE || (shellAt(a, {q.x, q.y, g}) && !shellAt(a, p))); e++) { if (e == 2) { q = p; g = p.z; break; } q = slide(a, p, e ? vec3{0, step.y, 0} : vec3{step.x, 0, 0}); g = floorAt(a, q, .55f, 60); }      // nobody walks or jumps off a ledge into a light well, nor through a door into an empty shell: along the edge instead
        if (a.ground && g > p.z - .45f && g < p.z + .42f) q.z = g; else if (g > p.z + .42f) q = p; p = q; }
    // wedged between things that stop every step (a hedge and a trunk): after a second of trying, back to the last free place
    { static vec3 good; static float tried = 0; static bool any = false; float gone = length(vec3{p.x - c.p.x, p.y - c.p.y, 0}), far = length(p - good); tried = l > .1f && a.ground && gone < .0015f ? tried + dt : 0; if (any && far > 6) any = false;
      if ((!any || far > 1.2f) && a.ground && gone > .001f && freeAt(a, p)) { good = p; any = true; }
      if (tried > 1.f) { tried = 0; if (!freeAt(a, p)) { vec3 to = any ? good : p; for (int k = 0; !any && k < 96; k++) { float r = .5f * (1 + k / 12), t = k * PI / 6; vec3 q{p.x + r * std::cos(t), p.y + r * std::sin(t), p.z}; float g = floorAt(a, q, .55f, 2); if (g > p.z - 1 && g < p.z + .42f) { q.z = g; if (freeAt(a, q)) { to = q; break; } } } p = to; c.p = {p.x, p.y, p.z + a.eye}; a.vel = {0, 0, 0}; } } }
    float g = floorAt(a, p, .55f, 200); if (g < -1e8f) g = a.w.terrain.at(p.x, p.y); if (p.z > g + .02f) { a.ground = p.z - g < .05f; a.vz -= 9.81f * dt; p.z += a.vz * dt; if (p.z <= g) { p.z = g; a.vz = 0; a.ground = true; } } else { p.z = g; a.vz = 0; a.ground = true; } if (a.ground && pressed(a, GLFW_KEY_SPACE)) { a.vz = 3.4f; p.z += .03f; a.ground = false; }
    float v = length(vec3{a.vel.x, a.vel.y, 0}); a.bob += v * dt * (run ? 1.05f : 1.35f); a.feet = p.z; float tz = p.z + a.eye + std::sin(a.bob * PI * 2 * .72f) * .018f * std::min(1.f, v / 1.9f); c.p.x = p.x; c.p.y = p.y; c.p.z = std::fabs(tz - c.p.z) > 1.2f ? tz : mixf(c.p.z, tz, 1 - std::exp(-dt * 14));
}
// ---- HUD ----------------------------------------------------------------------------
static Json fontMeta;
static float text(std::vector<float>& o, float x, float y, float px, const std::string& s, vec4 col, bool measure = false) {
    if (fontMeta.t == Json::Null) fontMeta = Json::parse(readText(assetPath("assets/ui/font.json"))); float k = px / fontMeta["size"].f(48), W = fontMeta["w"].f(1), H = fontMeta["h"].f(1); auto& G = fontMeta["glyphs"]; float x0 = x;
    for (unsigned char ch : s) { auto& g = G[size_t(std::min(94, std::max(0, ch - 32)))]; float gx = g[0].f(), gy = g[1].f(), gw = g[2].f(), gh = g[3].f(), ox = g[4].f(), oy = g[5].f(), ad = g[6].f(); if (!measure && gw > 0) { float X0 = x + ox * k, Y0 = y + oy * k, X1 = X0 + gw * k, Y1 = Y0 + gh * k, u0 = gx / W, v0 = gy / H, u1 = (gx + gw) / W, v1 = (gy + gh) / H; float q[6][4] = {{X0, Y0, u0, v0}, {X1, Y0, u1, v0}, {X1, Y1, u1, v1}, {X0, Y0, u0, v0}, {X1, Y1, u1, v1}, {X0, Y1, u0, v1}}; for (auto& r : q) o.insert(o.end(), {r[0], r[1], r[2], r[3], col.x, col.y, col.z, col.w}); } x += ad * k; } return x - x0;
}
static float penText(std::vector<float>& o, float x, float y, float px, const std::string& s, const float c[4], bool measure) { return text(o, x, y, px, s, {c[0], c[1], c[2], c[3]}, measure); }
static void drawHud(App& a, int w, int h, float dt) {
    std::vector<float> v; float k = std::max(1.f, h / 900.f); vec4 c{1, 1, 1, .92f}, sh{0, 0, 0, .55f}; auto T = [&](float x, float y, float px, const std::string& s, float al = 1) { text(v, x + k, y + k, px, s, {0, 0, 0, sh.w * al}); text(v, x, y, px, s, {1, 1, 1, c.w * al}); };
    if (a.help) { const char* L[] = {"W A S D to walk, mouse to look", "Shift to run, Space to jump", "F to fly (E up, Q down)", "T to put on or take off the winter covers", "Tab to jump between places", "1-6 to change the light", "[ and ] to move the clock, with Shift the date", "M for the settings: day, hour, weather, picture", "V to change the weather", "+ and - for render scale", "H to hide this"}; float y = h - 34 * k - 11 * 22 * k; for (auto* s : L) { T(28 * k, y, 16 * k, s, .85f); y += 22 * k; } char b[96]; snprintf(b, sizeof b, "%s   %.0f fps   render scale %.0f %%", a.r.look.name, a.fps, a.r.scale * 100); T(28 * k, 24 * k, 16 * k, b, .85f); }
    if (a.clock > 0 && a.r.day.on) {      // the bar at the foot: the hours of the day, light and dark as the sun has it, and where we are in the year
        const float al = std::min(1.f, a.clock), X0 = w * .5f - 300 * k, X1 = w * .5f + 300 * k, Y = h - 46 * k; const Moment& m = a.r.day.m; auto R = [&](float x0, float y0, float x1, float y1, vec4 q) { for (vec2 p : {vec2{x0, y0}, vec2{x1, y0}, vec2{x1, y1}, vec2{x0, y0}, vec2{x1, y1}, vec2{x0, y1}}) v.insert(v.end(), {p.x, p.y, -1, -1, q.x, q.y, q.z, q.w * al}); };
        R(X0 - 16 * k, Y - 38 * k, X1 + 16 * k, Y + 34 * k, {.03f, .05f, .07f, .55f}); for (int i = 0; i < 96; i++) { Moment q = m; q.hour = (i + .5f) / 4; const float s = std::asin(sunAt(q).z) * 180 / PI, d = smoothstep(-8, 8, s), g = std::exp(-s * s / 20); R(mixf(X0, X1, i / 96.f), Y, mixf(X0, X1, (i + 1) / 96.f), Y + 8 * k, {mixf(.10f, .52f, d) + .45f * g, mixf(.14f, .74f, d), mixf(.26f, .95f, d) - .35f * g, 1}); }
        const float x = mixf(X0, X1, m.hour / 24); R(x - 2 * k, Y - 5 * k, x + 2 * k, Y + 13 * k, {1, 1, 1, 1}); R(X0, Y + 20 * k, X1, Y + 23 * k, {1, 1, 1, .25f}); const float z = mixf(X0, X1, (m.day - 1) / 364); R(z - 2 * k, Y + 16 * k, z + 2 * k, Y + 27 * k, {1, 1, 1, .9f}); T(X0, Y - 26 * k, 18 * k, momentName(m), al);
    }
    if (a.place > 0) { a.place -= dt; float al = std::min(1.f, a.place); float px = 34 * k; float tw = text(v, 0, 0, px, a.placeName, c, true); T(w * .5f - tw / 2, h * .16f, px, a.placeName, al); } panel::draw(v, w, h, penText); a.r.drawHud(v, w, h);
}
static void tick() {
    App& a = *A; double t = glfwGetTime(); float dt = float(std::min(.1, t - a.last)); a.last = t; a.fps = mixf(a.fps, dt > 0 ? 1 / dt : 60, .05f); glfwPollEvents();
#ifdef __EMSCRIPTEN__
    { double cw = 0, ch = 0; emscripten_get_element_css_size("#canvas", &cw, &ch); int ow, oh; glfwGetWindowSize(a.win, &ow, &oh); if (cw >= 16 && ch >= 16 && (int(cw) != ow || int(ch) != oh)) glfwSetWindowSize(a.win, int(cw), int(ch)); static int off = 0; EmscriptenPointerlockChangeEvent pl{}; emscripten_get_pointerlock_status(&pl); off = a.grabbed && !pl.isActive ? off + 1 : 0; if (off > 20) { a.grabbed = false; off = 0; glfwSetInputMode(a.win, GLFW_CURSOR, GLFW_CURSOR_NORMAL); } }
#endif
    int w, h; glfwGetFramebufferSize(a.win, &w, &h); if (w < 8 || h < 8) return; if (w != a.r.W || h != a.r.H) a.r.resize(w, h, a.r.ask); if (pressed(a, GLFW_KEY_ESCAPE)) { glfwSetInputMode(a.win, GLFW_CURSOR, GLFW_CURSOR_NORMAL); a.grabbed = false; }
    { const bool was = panel::open(); static bool back = false; panel::poll(a.win, dt, w, h, !a.grabbed); if (panel::open() && !was) { back = a.grabbed; if (back) lookRound(a, false); } if (!panel::open() && was && back) lookRound(a, true); }
    update(a, dt); a.r.frame(a.cam, dt, 0); if (a.hud) drawHud(a, w, h, dt); glfwSwapBuffers(a.win);
}
static void onMouse(GLFWwindow*, double x, double y) { App& a = *A; double dx = x - a.mx, dy = y - a.my; a.mx = x; a.my = y; if (!a.grabbed || std::fabs(dx) > 400 || std::fabs(dy) > 400) return; a.cam.yaw -= float(dx) * .0021f; a.cam.pitch = clampf(a.cam.pitch - float(dy) * .0021f, -1.5f, 1.5f); }
static void onButton(GLFWwindow* w, int, int act, int) { if (act == GLFW_PRESS && !A->grabbed && !panel::over()) { panel::show(false);  glfwSetInputMode(w, GLFW_CURSOR, GLFW_CURSOR_DISABLED); glfwGetCursorPos(w, &A->mx, &A->my); A->grabbed = true; } }
// Stills: each line is "name preset x y z yaw pitch fov [roll]", with z under 10 meaning height above the ground. "-" reads lines from standard input
// and answers "done name" after each one. With LOSSLESS set, a .png goes beside each picture. With MEASURE set, a .msr file with material, normal and depth per pixel goes beside each picture.
static float dayOf(const std::string& s) { static const int m[12] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334}; int v = atoi(s.c_str()); return v < 101 || v > 1231 ? -1.f : float(m[std::min(12, v / 100) - 1] + v % 100); }
static int shots(App& a, const std::string& list, const std::string& dir, int W, int H, int frames) { { std::error_code ec; std::filesystem::create_directories(dir, ec); }
    std::istringstream file(list == "-" ? "" : readText(list)); std::istream& in = list == "-" ? std::cin : file; std::string l;
    while (std::getline(in, l)) {
        if (l == "reload") { a.r.reload(); continue; }
        if (l.rfind("tune ", 0) == 0) { float* q = a.r.tune; sscanf(l.c_str() + 5, "%f %f %f %f %f %f %f %f", q, q + 1, q + 2, q + 3, q + 4, q + 5, q + 6, q + 7); continue; }
        if (l.rfind("scale ", 0) == 0) { a.r.resize(W, H, float(atof(l.c_str() + 6))); continue; } if (l.rfind("move", 0) == 0) { if (l.size() > 5) setenv("MOVE", l.c_str() + 5, 1); else unsetenv("MOVE"); continue; }
        char nm[64], pr[40]; float x, y, z, yaw, pit, fov, roll = 0; if (l.empty() || l[0] == '#' || sscanf(l.c_str(), "%63s %39s %f %f %f %f %f %f %f", nm, pr, &x, &y, &z, &yaw, &pit, &fov, &roll) < 8) continue;
        Moment mo; if (!strncmp(pr, "at:", 3)) { if (!parseMoment(pr, mo)) continue; a.r.setMoment(mo, !getenv("SKYSTEP") /* tests the sky that is drawn bit by bit */); } else { int k = 0; float du = 1; if (char* c = strchr(pr, 64)) { a.r.dayForced = dayOf(c + 1); *c = 0; } else a.r.dayForced = gDay; /* overcast@1106: the light of a December day over the leaves of 6 November */ if (char* c = strchr(pr, 58)) { du = float(atof(c + 1)); *c = 0; } for (int i = 0; i < kPresetCount; i++) if (!strcmp(kPresets[i].id, pr)) k = i; if (k != a.r.preset || du != a.r.dusk || a.r.frameNo == 0 || a.r.day.on) { const float day = a.r.dayForced; a.r.setPreset(k, du); if (a.r.day.on && day >= 0) { Moment m = a.r.day.m; m.day = day; a.r.setMoment(m, true); } } }      // evening:0.5 is half way to the blue hour
        a.cam.p = {x, y, z < 10 ? a.w.groundZ(x, y) + z : z}; a.cam.yaw = yaw * PI / 180; a.cam.pitch = pit * PI / 180; a.cam.fov = fov; a.cam.roll = roll * PI / 180; double t = nowSeconds();
        if (const char* e = getenv("APPROACH")) { const Camera to = a.cam; const int n = atoi(e); for (int f = 0; f < n; f++) { const float u = 1 - float(f) / n; a.cam = to; a.cam.yaw += .5f * u; a.cam.p = to.p + vec3{3 * u, -2 * u, 0}; a.r.accum = 0; a.r.frame(a.cam, .016f, 0); } a.cam = to; }      // comes walking, to try what is kept from frame to frame
        if (getenv("COUNTLISTS")) { fprintf(stderr, "%-13s ", nm); gMeter.count = true; a.r.accum = -1; a.r.frame(a.cam, .016f, 0); continue; }      // what would be drawn, counted only (lists.cpp)
        if (const char* e = getenv("MOVE")) {      // "n,ahead,aside,turn": the last n frames of a walk that ends here, as the window draws them; metres and degrees per frame
            float n = 32, fo = 0, as = 0, tu = 0; sscanf(e, "%f,%f,%f,%f", &n, &fo, &as, &tu); const Camera to = a.cam; a.r.forget(); a.r.accum = -1; a.r.still = true; const vec3 fw{std::cos(to.yaw), std::sin(to.yaw), 0}, rt{fw.y, -fw.x, 0};
            for (int f = int(n) - 1; f >= 0; f--) { a.cam = to; a.cam.yaw -= tu * f * PI / 180; a.cam.p = to.p - (fw * fo + rt * as) * float(f); a.r.frame(a.cam, .016f, 0); }
            std::vector<uint8_t> px; a.r.capture(px); const std::string out = dir + "/" + nm + ".png"; stbi_write_png(out.c_str(), W, H, 3, px.data(), W * 3); fprintf(stderr, "%s moved\n", nm); continue; }
        a.r.accum = frames > 0 ? 0 : -1; for (int f = 0; f < std::max(1, std::abs(frames)); f++) a.r.frame(a.cam, .016f, 0);
        if (const char* e = getenv("HUDSHOT")) { a.clock = 3; if (strlen(e) > 1) { settings(a); panel::show(true, e); a.clock = 0; panel::settle(); } drawHud(a, W, H, 0); } rss("frame drawn"); std::vector<uint8_t> px; a.r.capture(px); std::string out = dir + "/" + nm; stbi_write_jpg((out + ".jpg").c_str(), W, H, 3, px.data(), 93); if (getenv("LOSSLESS")) stbi_write_png((out + ".png").c_str(), W, H, 3, px.data(), W * 3);
        if (const char* e = getenv("MEASURE")) if (*e == '2') { std::vector<float> v; a.r.linear(v); if (FILE* o = fopen((out + ".lin").c_str(), "wb")) { fwrite(v.data(), 4, v.size(), o); fclose(o); } }
        if (getenv("MEASURE")) { std::vector<uint8_t> m; std::vector<float> d; a.r.measure(a.cam, m, d); if (FILE* o = fopen((out + ".msr").c_str(), "wb")) { int32_t hd[2] = {a.r.rw, a.r.rh}; float cm[8] = {a.cam.p.x, a.cam.p.y, a.cam.p.z, a.cam.yaw, a.cam.pitch, a.cam.fov, a.cam.roll, a.w.groundZ(a.cam.p.x, a.cam.p.y)}; fwrite(hd, 4, 2, o); fwrite(cm, 4, 8, o); fwrite(m.data(), 1, m.size(), o); fwrite(d.data(), 4, d.size(), o); fclose(o); } }
        if (const char* e = getenv("TRUTH")) { std::vector<float> v; SkyMap now; if (a.r.day.on) a.r.day.picture(a.r, now); truth(a.r.look, a.cam, W, H, atoi(e), v, a.r.day.on ? &now : nullptr); if (FILE* o = fopen((out + ".truth").c_str(), "wb")) { int32_t hd[2] = {W, H}; fwrite(hd, 4, 2, o); fwrite(v.data(), 4, v.size(), o); fclose(o); } }
        if (list == "-") { printf("done %s\n", nm); fflush(stdout); } else fprintf(stderr, "%s: %.1fs, %d static + %d instanced tris, %d draws\n", nm, nowSeconds() - t, a.r.stats[0], a.r.stats[2], a.r.stats[1]);
    }
    return 0;
}
// Scripted walks without a window: each line is "name x y yawDeg seconds run(0/1)". Prints where the walker ends up and how the ground changed.
static int walkTest(App& a, const std::string& file) {
    gHeadless = true; buildCollision(a); std::string s = readText(file); size_t p = 0; int bad = 0; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); std::string l = s.substr(p, e - p); p = e + 1; char nm[64]; float x, y, yaw, sec, want = -1; int run; int n = sscanf(l.c_str(), "%63s %f %f %f %f %d %f", nm, &x, &y, &yaw, &sec, &run, &want); if (n < 6) continue;
        teleport(a, x, y, yaw); a.ground = true; float z0 = a.feet, lo = 1e9f, hi = -1e9f, drop = 0, last = a.feet; double t = nowSeconds(); gFake[GLFW_KEY_W] = 1; gFake[GLFW_KEY_LEFT_SHIFT] = run; int N = int(sec * 60); for (int k = 0; k < N; k++) { update(a, 1 / 60.f); lo = std::min(lo, a.feet); hi = std::max(hi, a.feet); drop = std::max(drop, last - a.feet); last = a.feet; } gFake[GLFW_KEY_W] = 0;
        if (getenv("WALKDBG")) { float r = .45f; vec3 c{a.cam.p.x, a.cam.p.y, a.feet + 1.f}; vec3 f{std::cos(a.cam.yaw), std::sin(a.cam.yaw), 0}; c = c + f * .3f; int n2 = 0; a.col.query(c - vec3{r, r, .8f}, c + vec3{r, r, .7f}, [&](const Bvh::Tri& t) { if (n2++ < 6) printf("   near tri (%.2f %.2f %.2f) e1(%.2f %.2f %.2f) e2(%.2f %.2f %.2f)\n", t.a.x, t.a.y, t.a.z, t.e1.x, t.e1.y, t.e1.z, t.e2.x, t.e2.y, t.e2.z); }); printf("   floor ahead: here %.2f, +.3 %.2f, +.6 %.2f\n", floorAt(a, {a.cam.p.x, a.cam.p.y, a.feet}, .55f, 60), floorAt(a, vec3{a.cam.p.x, a.cam.p.y, a.feet} + f * .3f, .55f, 60), floorAt(a, vec3{a.cam.p.x, a.cam.p.y, a.feet} + f * .6f, .55f, 60)); }
        float d = length(vec2{a.cam.p.x - x, a.cam.p.y - y}); bool ok = std::isfinite(d) && lo > -5 && (want < 0 || std::fabs(d - want) < 2.5f); bad += !ok; printf("%-22s %s walked %.1f m to (%.1f, %.1f), feet %.2f -> %.2f (min %.2f max %.2f), biggest step down %.2f, %.2f ms/step\n", nm, ok ? "ok  " : "FAIL", d, a.cam.p.x, a.cam.p.y, z0, a.feet, lo, hi, drop, (nowSeconds() - t) * 1000 / N); }
    printf("%s\n", bad ? "walk test FAILED" : "walk test passed"); return bad;
}
// Robots with random intentions: they walk, run, jump and turn using the real controls, and report where they wedge, sink or fall out of the world.
static int robotWander(App& a, int robots, float seconds) {
    Rng g(7); int stuck = 0, lost = 0; double far = 0; const int KS = int(sizeof(kSpots) / sizeof(kSpots[0])); gHeadless = true; for (int r = 0; r < robots; r++) {
        auto& s = kSpots[r % KS]; teleport(a, s.x + g.range(-3, 3), s.y + g.range(-3, 3), g.f() * 360); a.ground = true; vec3 mark = a.cam.p; float still = 0, turn = 0; gFake[GLFW_KEY_W] = 1; gFake[GLFW_KEY_LEFT_SHIFT] = r & 1; vec3 last = a.cam.p;
        for (int k = 0; k < int(seconds * 30); k++) { turn -= 1 / 30.f; if (turn < 0) { a.cam.yaw += g.range(-2.2f, 2.2f); turn = g.range(.5f, 5.f); } gFake[GLFW_KEY_SPACE] = g.f() < .01f; update(a, 1 / 30.f); if (length(vec2{a.cam.p.x - mark.x, a.cam.p.y - mark.y}) > .8f) { mark = a.cam.p; still = 0; } else still += 1 / 30.f;
            if (std::fabs(a.cam.p.x) > 560 || std::fabs(a.cam.p.y) > 640) { a.cam.yaw = std::atan2(-a.cam.p.y, -a.cam.p.x); } float gz = a.w.streetZ(a.cam.p.x, a.cam.p.y); if (a.feet < std::min(gz, a.w.terrain.at(a.cam.p.x, a.cam.p.y)) - 9) { printf("lost       at (%.1f, %.1f, %.1f)\n", last.x, last.y, last.z - a.eye); lost++; break; } last = a.cam.p; if (still > 25) { printf("stuck      at (%.1f, %.1f, %.1f)\n", a.cam.p.x, a.cam.p.y, a.feet); stuck++; break; } }
        far += length(vec2{a.cam.p.x - s.x, a.cam.p.y - s.y}); } std::fill(gFake, gFake + 512, 0); printf("robots: %d wandered %.0f s each, %.0f m from their start on average; %d stuck, %d lost\n", robots, seconds, far / robots, stuck, lost); return stuck + lost;
}
static int robotTest(App& a, const std::string& csv) {
    buildCollision(a); std::vector<vec2> st{{-.5f, -98}}; for (auto& s : kSpots) st.push_back({s.x, s.y}); RobotMove mv{[&](vec3 p, float u, float d) { return floorAt(a, p, u, d); }, [&](vec3 p, vec3 d) { return slide(a, p, d); }, [&](vec3 p) { return ceilingOver(a, p); }, [&](vec3 p) { return shellAt(a, p); }}; int bad = robotFlood(a.w, mv, st, csv); return (getenv("NOWANDER") ? 0 : robotWander(a, 150, 90)) + bad;
}
// what only the building of the world needs, and nothing afterwards
static void dropPlans(World& w) { std::vector<GroundEdge>().swap(w.edges); std::vector<vec3>().swap(w.curbFaces); std::vector<vec3>().swap(w.colTri); w.feat = {}; for (auto& b : w.bld) std::vector<Building::Surf>().swap(b.surf); w.gAll.shrink_to_fit(); giveBack(); }
static void enter(App& a, int preset, float scale) { a.r.dayForced = gDay; dropPlans(a.w); int fw, fh; glfwGetFramebufferSize(a.win, &fw, &fh); a.r.resize(fw, fh, scale); a.r.setPreset(std::max(0, std::min(kPresetCount - 1, preset))); teleport(a, -.5f, -98, 90); a.placeName = "Columbia University"; a.place = 5; glfwSetCursorPosCallback(a.win, onMouse); glfwSetMouseButtonCallback(a.win, onButton); a.last = glfwGetTime(); settings(a); }
#ifdef __EMSCRIPTEN__
extern "C" {
EMSCRIPTEN_KEEPALIVE int web_start(int W, int H, int tex, float city, float scale, float range, int shadow) {
    static App app; A = &app; App& a = app; setAssetRoot("/"); if (!glfwInit()) return 1; glfwWindowHint(GLFW_CLIENT_API, GLFW_OPENGL_ES_API); glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3); glfwWindowHint(GLFW_ALPHA_BITS, 0); glfwWindowHint(GLFW_DEPTH_BITS, 0); a.win = glfwCreateWindow(W, H, "Morningside", nullptr, nullptr); if (!a.win) return 2; glfwMakeContextCurrent(a.win);
    auto ctx = emscripten_webgl_get_current_context(); if (!emscripten_webgl_enable_extension(ctx, "EXT_color_buffer_float")) return 3; for (const char* e : {"OES_texture_float_linear", "EXT_texture_filter_anisotropic", "EXT_float_blend"}) emscripten_webgl_enable_extension(ctx, e);
    a.r.web = true; a.r.bc = emscripten_webgl_enable_extension(ctx, "WEBGL_compressed_texture_s3tc") && emscripten_webgl_enable_extension(ctx, "WEBGL_compressed_texture_s3tc_srgb"); a.r.texSize = tex; a.r.scale = scale; a.r.instRange = range; a.r.shadowSize = shadow; buildAll(a.w, city); buildCollision(a); a.r.init(a.w); enter(a, 0, scale); emscripten_set_main_loop(tick, 0, 0); return 0;
}
EMSCRIPTEN_KEEPALIVE void web_light(int) { if (A) { if (A->want >= 0) choosePreset(*A, A->want); else setMoment(*A, A->wantAt); } }
EMSCRIPTEN_KEEPALIVE void web_pose(float x, float y, float yawDeg) { if (A) teleport(*A, x, y, yawDeg); }
}
#else
int main(int argc, char** argv) {
    static App app; A = &app; App& a = app; std::string shotList, shotDir = ".", bakeId, walkFile, where, robotCsv = "?"; int W = 1600, H = 900, frames = 16, tex = 2048; float city = 1e9f; int preset = 0; float scale = 0; bool full = false, speed = false;
    for (int i = 1; i < argc; i++) { std::string s = argv[i]; auto nx = [&]() { return std::string(i + 1 < argc ? argv[++i] : ""); }; if (s == "--shots") { shotList = nx(); shotDir = nx(); } else if (s == "--size") { W = atoi(nx().c_str()); H = atoi(nx().c_str()); } else if (s == "--frames") frames = atoi(nx().c_str()); else if (s == "--day") gDay = dayOf(nx()); else if (s == "--bake") bakeId = nx(); else if (s == "--walk") walkFile = nx(); else if (s == "--gaps") { gNoCaps = true; buildAll(a.w, 1e9f); return findGaps(a.w); } else if (s == "--robot") robotCsv = nx(); else if (s == "--where") where = nx(); else if (s == "--buildings") { if (!loadWorld(a.w)) return 1; for (auto& b : a.w.bld) printf("%d  x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f  %d  %s  %s\n", b.bin, b.lo.x, b.hi.x, b.lo.y, b.hi.y, b.z0, b.z1, b.year, b.mat.c_str(), b.name.c_str()); return 0; } else if (s == "--tex") tex = atoi(nx().c_str()); else if (s == "--city") city = float(atof(nx().c_str())); else if (s == "--assets") setAssetRoot(nx()); else if (s == "--preset") preset = atoi(nx().c_str()) - 1; else if (s == "--scale") scale = float(atof(nx().c_str())); else if (s == "--pack") { std::string src = nx(), dst = nx(); int st = atoi(nx().c_str()); std::vector<uint8_t> d; if (!readFile(src, d)) return 1; d.resize((d.size() + st - 1) / st * st); return packWrite(dst, d, st) ? 0 : 1; } else if (s == "--stage") gStage = nx(); else if (s == "--fullscreen") full = true; else if (s == "--bench") speed = true; else { fprintf(stderr, "unknown option %s\nmorningside [--size W H] [--fullscreen] [--bench] [--preset 1..%d] [--scale S] [--tex 1024] [--city M] [--assets DIR]\n            [--shots LIST DIR [--frames N]] [--walk FILE] [--robot CSV] [--bake ID] [--gaps] [--buildings]\n", s.c_str(), kPresetCount); return 2; } }
    if (robotCsv != "?") { buildAll(a.w, city); return robotTest(a, robotCsv); }
    if (!walkFile.empty()) { buildAll(a.w, city); return walkTest(a, walkFile); }
    if (!bakeId.empty()) { World w; if (bakeId.compare(0, 3, "sky")) buildAll(w, 1e9f); return bake(w, bakeId); }
    if (!glfwInit()) { fprintf(stderr, "could not start the window system\n"); return 1; }
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, 1);
    glfwWindowHint(GLFW_DEPTH_BITS, 0); glfwWindowHint(GLFW_STENCIL_BITS, 0);      // the window only receives the finished picture
    glfwWindowHint(GLFW_VISIBLE, shotList.empty()); GLFWmonitor* mon = full ? glfwGetPrimaryMonitor() : nullptr; if (mon) { auto* m = glfwGetVideoMode(mon); W = m->width; H = m->height; } a.win = glfwCreateWindow(W, H, "Morningside   (speed test: start it with --bench)", mon, nullptr); if (!a.win) { fprintf(stderr, "no OpenGL 4.1 context\n"); return 1; }
    glfwMakeContextCurrent(a.win);
    if (!glLoad((void* (*)(const char*))glfwGetProcAddress)) return 1; glfwSwapInterval(1);
    a.r.texSize = tex; a.r.scale = a.r.ask = scale; buildAll(a.w, city); rss("world built"); if (const char* e = getenv("TRUTHAT")) { vec2 at{0, 0}; sscanf(e, "%f,%f", &at.x, &at.y); truthInit(a.w, at); }      // before the renderer sorts the props into cells of its own
    if (shotList.empty() && !speed) { buildCollision(a); rss("collision"); }      // needs the meshes, which init() gives away
    a.r.init(a.w);
    if (!shotList.empty()) { dropPlans(a.w); rss("ready"); a.r.resize(W, H, scale > 0 ? scale : 1); return shots(a, shotList, shotDir, W, H, frames); }
    if (speed) { dropPlans(a.w); int fw, fh; glfwGetFramebufferSize(a.win, &fw, &fh); a.r.resize(fw, fh, scale); a.r.setPreset(0); return bench(a.r, a.w, a.win); }
    enter(a, preset, scale); while (!glfwWindowShouldClose(a.win)) tick();
    glfwTerminate(); return 0;
}
#endif
