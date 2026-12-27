#include <chrono>
#include <ctime>
#include <filesystem>
#include <iostream>
#include <sstream>
#include <thread>
// Entry point: window, input, walking, HUD, and the headless --shots / --bake tools.
#include "bake.h"
#include "bench.h"
#include "crash.h"
#include "fall.h"
#include "player.h"
#include "pad.h"
#include "camfeel.h"
#include "ties.h"
#include "lettering.h"
#include "kept.h"
#include "load.h"
#include "panel.h"
#include "hold.h"
#include "render.h"
#include "rooms.h"
#include "traffic.h"
#include "hdr.h"
#include "meter.h"
#include "robot.h"
#include "nav.h"
#include "gesture.h"
#include "chapel_inside.h"
#include "inside.h"
#include "people.h"
#include "interact.h"
#include "places.h"
#include "online.h"
#include "birds.h"
#include "dogs.h"
#include "aloft.h"
#include "switches.h"
#include "quality.h"
#include "check.h"
#include "warm.h"
#include "cook.h"
#include "cooked.h"
#include "sight.h"
#include "distant.h"
#include "plants.h"
#include "blocks4.h"
#include "flyers.h"
#include "metaldoor.h"
#include "sound.h"
#include "stb_image_write.h"
#ifdef __EMSCRIPTEN__
#include <malloc.h>
#include <emscripten.h>
#include <emscripten/html5.h>
#endif
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include "emotes.h"
#include "gear.h"
#include "things.h"
#include "out.h"
#include "board.h"
#include "pogo.h"
#include "drone.h"
#include "ring.h"
#include "flags.h"
std::string momentCode(const Moment& m);      // daylight.cpp
extern float gFilmed;      // render.cpp
int crowdTest(const std::string& out, World& w);      // people_test.cpp
const int kReady = W_COUNT;      // weathers that can be chosen
int shimmer(Renderer& R, const World& world, const std::string& list, const std::string& dir, int W, int H); void shimmerKeep(const World& w);
struct App {
    World w; Renderer r; Camera cam /* where the mouse points and one walks */, shown /* what the picture shows */; Player me; CamFeel feel; Figure body; GLFWwindow* win = nullptr; double last = 0, mx = 0, my = 0; bool grabbed = false, hud = true, help = true, shared = false /* the day, hour and weather of the campus, which everybody online sees */; float fps = 60; int keyPrev[512] = {0}; float place = 0; std::string placeName; int lookNo = 0; int limit = 0 /* at most 30, 60, 120 pictures a second; 0: no limit */; bool vsync = true; bool night = false; float clock = 0 /* seconds for which the clock bar is still shown */, held = 0; float zoom = 1 /* how many times nearer the picture is drawn */, zoomTo = 3 /* what G brings; the wheel changes it */; int want = 0; Moment wantAt;      // the light a web page is still downloading: a preset, or with -1 a moment
};
// The course that all share (campusday.cpp) goes by the clock of the server. gCampus is that clock as the picture has it: it runs with the pictures and is drawn towards the true one, so that nothing twitches when a message corrects it.
static double gCampus = 0, gAt = 0 /* ?at=SECONDS: another beginning, for tests and pictures */, gPace = 0 /* ?pace=1: from there on as always, 60 times as fast with 60, 0: it stands */; static bool gByHand = false;
static App* A;
static bool gHeadless = false; static int gFake[512] = {0};      // scripted keys for --walk
#ifdef __EMSCRIPTEN__      // GLFW there knows no sticky keys: a tap between two pictures would be lost. Kept from its press to the end of the next picture
static uint8_t gTapped[GLFW_KEY_LAST + 1]; static void onKey(GLFWwindow*, int k, int, int act, int) { if (k >= 0 && k <= GLFW_KEY_LAST && act == GLFW_PRESS) gTapped[k] = 1; }
static bool isDown(GLFWwindow* w, int k) { return glfwGetKey(w, k) == GLFW_PRESS || gTapped[k]; }
#else
static bool isDown(GLFWwindow* w, int k) { return glfwGetKey(w, k) == GLFW_PRESS; }
#endif
static bool down(App& a, int k) { return gHeadless ? gFake[k] != 0 : online::keys() && (k == GLFW_KEY_F12 || (!panel::takes(k) && !flags::writing())) && isDown(a.win, k); }
static std::string gStage;
static void stage(World& w) { float x = 0; size_t p = 0; while (p < gStage.size()) { size_t e = gStage.find(',', p); if (e == std::string::npos) e = gStage.size(); std::string n = gStage.substr(p, e - p); p = e + 1; int k = w.proto(n); if (k < 0) { fprintf(stderr, "no model %s\n", n.c_str()); continue; } float r = w.protos[k].radius * .8f; x += r; w.put(k, {x, -900, 200}); x += r + .5f; } w.st.frame({0, 0, 0}); w.st.tint = {150, 150, 150}; w.st.box({-20, -940, 199}, {x + 20, -860, 200}, M_CONCRETE); w.st.tint = {}; }
void longStones(Mesh& m);      // world.cpp
void jointStyle(Mesh& m);      // which walls of pale stone have open joints (world.cpp)
static bool gNoCaps = false, gNoLids = false; int trimCaps(World& w, const std::string& from, const std::string& to); extern bool gNoFloors, gCheckFloors, gNoWalls; void addFloors(World& w); int findFloors(World& w, const std::string& out); int trimFloors(World& w, const std::string& from, const std::string& to);      // holes.cpp
int keepCheck(); void sumsBegin(); void sumsPlace(const std::string& s); void sumsEnd();      // keepcheck.cpp
void madeBy(const World& w, const char* what); bool zfightGeometry(World& w, const std::string& file); int zfightPictures(Renderer& r, World& w);      // zfight.cpp
int tintTest(const World& w, const std::string& file); void takeTints(World& w); /* tints.cpp */ int clipTest(World& w, const std::string& file, const std::string& mend = ""); void pushAside(World& w); void leanThings(World& w); void benchBoards(World& w); static bool gNoPush = false;      // clips.cpp
static void roundPlants(World& w) {      // The corners of leaves, twigs and blades, forty million of them, are rounded to a sixteenth of a millimetre: nobody sees it, and what lies below is noise that no packing makes smaller. It is a third of the kept world (kept.cpp).
    if (getenv("NOROUND")) return; parallelFor(int(w.protos.size()), [&](int k) { Proto& P = w.protos[size_t(k)]; if (P.tree || P.foliage) for (Mesh& m : P.lod) for (Vtx& v : m.v) for (float* q : {&v.p.x, &v.p.y, &v.p.z}) *q = std::round(*q * 16384) / 16384; });
}
// --city -2: Low Library, its steps and a piece of College Walk before it, without anything else (-3: and a tall grey wall a hundred metres to the south, whose shade in the golden hour ends on the steps; -4: and loose leaves along its top, through which the sun falls on who stands there): people, skin and light are tried there in a tenth of the memory. The light of the sky and the lamps is that of the whole campus.
static bool atLow(vec3 p) { return std::fabs(p.x + (p.y > -125 && p.y < -80 ? 25 : 0)) < (p.y > -125 && p.y < -80 ? 87 : 62) && p.y > -150 && p.y < 45; }
static void onlyLow(World& w) {
    const auto cut = [](Mesh& m) { std::vector<uint32_t> to(m.v.size(), ~0u), ix; std::vector<Vtx> v; for (size_t k = 0; k + 2 < m.i.size(); k += 3) { if (!atLow(m.v[m.i[k]].p)) continue; for (size_t c = 0; c < 3; c++) { uint32_t& t = to[m.i[k + c]]; if (t == ~0u) { t = uint32_t(v.size()); v.push_back(m.v[m.i[k + c]]); } ix.push_back(t); } } m.v.swap(v); m.i.swap(ix); };
    cut(w.st); cut(w.gl); cut(w.stains); for (size_t k = 0; k < w.inst.size(); k++) { auto& q = w.inst[k]; q.erase(std::remove_if(q.begin(), q.end(), [&](const Inst& i) { return !atLow(i.p); }), q.end()); if (q.empty()) for (Mesh& m : w.protos[k].lod) m = {}; } w.ink.erase(std::remove_if(w.ink.begin(), w.ink.end(), [](const Ink& i) { return !atLow(i.o); }), w.ink.end());
    if (w.cityRadius < -2.5f) { w.st.frame({0, 0, 0}); w.st.tint = {150, 150, 150}; w.st.box({-210, -230, 30}, {60, -215, w.cityRadius < -3.5f ? 65.f : 74.f}, M_CONCRETE); w.st.tint = {}; if (w.cityRadius < -3.5f) { Rng g(5); for (int k = 0; k < 42000; k++) { const vec3 c{g.range(-95, -35), g.range(-217, -211), g.range(65, 77)}; const float a = g.range(0, 6.28f), r = g.range(.05f, .11f); const vec3 e{std::cos(a) * r, 0, std::sin(a) * r}, f{-std::sin(a) * r, 0, std::cos(a) * r}; w.st.quad(c - e, c - f, c + e, c + f, M_CONCRETE); } } }
}
static void buildAll(World& w, float cityRadius, bool doors = true /* the interiors as well */) {
    double t = nowSeconds(); w.cityRadius = cityRadius; const struct { const char* words /* for the picture that is shown meanwhile, and for the table of times (load.h) */; std::function<void()> f; } steps[] = {
        {"Reading the maps", [&] { if (!loadWorld(w)) exit(1); }}, {"Cutting windows and doors", [&] { buildKit(w); shrubNames(w); }}, {"Fetching statues and lanterns", [&] { loadModels(w); signModels(w); }}, {"Laying the ground", [&] { buildGround(w); footprints(w); }},
        {"Raising the halls", [&] { buildCampus(w); }}, {"Paving the streets", [&] { buildStreets(w); }}, {"Raising the city", [&] { buildCity(w); }}, {"Drawing the horizon", [&] { buildHorizon(w); }}, {"Setting out lamps and benches", [&] { buildProps(w); }},
        {"Planting trees", [&] { buildTrees(w); }}, {"Planting beds and courts", [&] { upperCampusPlants(w); runOwn(w, 2); resolveShrubs(w); }}, {"Closing gaps and roofs", [&] { assignRooms(w); if (!gNoCaps) { if (!gNoLids) addCaps(w); addFloors(w); } }}, {"Sweeping leaves into corners", [&] { if (!gNoPush) { pushAside(w); leanThings(w); if (!gNoPush) benchBoards(w); } md::renew(w); hangPapers(w); buildBorders(w); }}, {"Cutting joints in the stone", [&] { jointStyle(w.st); longStones(w.st); }}, {"Laying one thing on another", [&] { roundPlants(w); takeTints(w); settle(w); }}};
    const bool tiny = cityRadius < 0;      // --city -1: the ground, lamps and trees without any building, for trying programs and speed where the whole world does not fit
    int nth = 0; for (auto& s : steps) { const int k = nth++; if (cityRadius < -1.5f ? k > 4 && k != 8 : tiny && k > 3 && k != 8 && k != 9) continue; load::Step now(s.words); if (k == 4 && tiny) runOwn(w, 0); else s.f(); if (!k && cityRadius < -1.5f) for (auto& g : w.ground) { auto& q = g.second; q.erase(std::remove_if(q.begin(), q.end(), [](const SurfTri& t) { return !atLow((t.a + t.b + t.c) * (1 / 3.f)); }), q.end()); } madeBy(w, s.words); } if (cityRadius < -1.5f) onlyLow(w); if (doors) inside::open(w); if (!gStage.empty()) stage(w); giveBack(); fprintf(stderr, "world built in %.1fs\n", nowSeconds() - t);
}
static float gDay = -1;      // --day MMDD: the day of the year that the plants show, whatever the light
static void teleport(App& a, float x, float y, float yawDeg) { a.me.teleport(x, y, yawDeg); a.feel.reset(); a.me.look(a.cam, 0); a.cam.yaw = yawDeg * PI / 180; a.cam.pitch = 0; a.r.forget(); }
static const struct { const char* n; float x, y, yaw; } kSpots[] = {{"College Walk, Broadway gate", -114, -104.7f, 0}, {"Low Plaza", -.5f, -84, 90}, {"Alma Mater", 7, -58, 118}, {"South Lawn and Butler Library", -.5f, -122, 270}, {"St Paul's Chapel", 47, 2, -4}, {"Uris Hall and the Curl", 9, 40, 110}, {"Avery Hall", 30, 26, 18}, {"Van Am Quad", 78, -168, -120}, {"Revson Plaza", 150, -22, -140}, {"Broadway at 116th Street", -148, -96, -28}, {"Barnard College", -158, -6, 160}, {"Amsterdam Avenue at 116th", 128, -92, 100}, {"Riverside Church", -338, 262, 48}, {"Grant's Tomb", -380, 400, 80}, {"Riverside Park and the Hudson", -352, 120, 172}};
static bool pressed(App& a, int k) { int s = down(a, k); bool e = s && !a.keyPrev[k]; a.keyPrev[k] = s; return e; }
static void choosePreset(App& a, int k) {
    a.shared = false;
#ifdef __EMSCRIPTEN__
    a.want = k; if (Moment m; kPresets[k].moment && parseMoment(kPresets[k].moment, m)) { if (EM_ASM_INT({ return Module.needHour($0, $1, 0) ? 1 : 0; }, m.day, m.hour)) return; } else if (EM_ASM_INT({ return Module.needLight() ? 1 : 0; })) return;      // the page downloads the light of the grey looks, or of that hour, and calls web_light when it is here
#endif
    a.r.dayForced = gDay; a.r.setPreset(k); a.lookNo = k;
}
// The clock, the calendar and the weather by hand: [ ] move the hour, with Shift the date, V the weather. The first touch starts from the hour that the present look shows.
static Moment startMoment(App& a) { return a.r.day.on ? a.r.day.m : Moment{361, a.r.look.base ? 16.7f : 15.25f, W_OVERCAST}; }
Moment momentShown() { return A ? startMoment(*A) : Moment{}; }
static void hourAhead(Moment (*at)(double)) {      // the page brings the bounce light of the coming hours before they come (web/loader.js: needAhead); where something is late the old light stands, and nobody waits
#ifdef __EMSCRIPTEN__
    static double next = 0; const double t = nowSeconds(); if (t < next) return; next = t + 5; const Moment a = at(0), b = at(75), c = at(150); EM_ASM({ if (Module.needAhead) Module.needAhead($0, [$1, $2, $3]); }, a.day, a.hour, b.hour, c.hour);
#else
    (void)at;
#endif
}
static bool giveMoment(App& a, const Moment& m, bool slowly = false) {
#ifdef __EMSCRIPTEN__
    a.want = -1; a.wantAt = m; if (EM_ASM_INT({ return Module.needHour($0, $1, $2) ? 1 : 0; }, m.day, m.hour, int(a.shared))) return false;      // the page brings the light of that hour; the old one stands until it is here, and then the page calls web_light
#endif
    a.r.setMoment(m, false, slowly); a.lookNo = -1; return true;
}
static void setMoment(App& a, const Moment& m) { a.shared = false; if (giveMoment(a, m)) a.clock = panel::open() ? 0 : 3.5f; }
static double campusClock() {
#ifdef __EMSCRIPTEN__
    static const double at = EM_ASM_DOUBLE({ return Module.at || 0; }), pace = EM_ASM_DOUBLE({ return Module.pace || 0; }); gAt = at; gPace = pace;
#endif
    if (gByHand) return gCampus; static const double from = nowSeconds(); if (gAt > 0) return gAt + gPace * (nowSeconds() - from); return gOthers.clocked() && gOthers.now > 1e9 ? gOthers.now : std::chrono::duration<double>(std::chrono::system_clock::now().time_since_epoch()).count();
}
static double campusPace() { return gAt > 0 || gByHand ? gPace : 1; }
static bool gShort = true;      // the shared day goes round in half an hour; false: in twenty-four, as it did at first (the page says which: web/config.js)
static Moment campusNow() { return gShort ? campusMoment(gCampus) : slowMoment(gCampus); }
static Moment campusAhead(double s) { return campusMoment(gCampus + s * campusPace()); }
static void share(App& a, bool on) { if (on == a.shared) return; a.shared = on; a.r.day.future = nullptr; if (!on) return; letWeatherRun(false); askWind(-1); gCampus = campusClock(); giveMoment(a, campusNow()); if (gShort) fallBefore(gCampus); }
static void campusTime(App& a, float dt) {
    if (!a.shared) { a.r.day.future = nullptr; return; }
    if (!gShort) {      // by itself every three minutes, every minute while the sun is low and every quarter of a minute while it goes down; the renderer blends from one to the next
        static float left = 0; if ((left -= dt) > 0) return; left = 1; gCampus = campusClock(); const Moment m = campusNow(), is = startMoment(a); const float low = std::fabs(std::asin(sunAt(m).z)) * 180 / PI, off = std::fabs((m.day - is.day) * 24 + m.hour - is.hour); if (!a.r.day.on || m.weather != is.weather || off > (low < 2.5f ? .25f : low < 9 ? 1.f : 3.f) / 60) giveMoment(a, m, true); return; }
    const double p = campusPace(); if (gByHand) gCampus += p * dt; else { gCampus += p * dt; const double off = campusClock() - gCampus; if (std::fabs(off) > std::max(2., 3 * p)) { gCampus += off; a.r.day.future = nullptr; giveMoment(a, campusMoment(gCampus)); fallBefore(gCampus); return; } gCampus += off * std::min(1.f, dt); }      // a page that slept wakes up in another hour
    if (!a.r.day.on) { giveMoment(a, campusMoment(gCampus)); return; } if (p <= 0) return; a.r.sunSetsOut(); a.r.day.future = campusAhead; fallChoose(campusMoment(gCampus), false); hourAhead(campusAhead);
}
#ifdef __EMSCRIPTEN__
static constexpr bool kAlone = false;      // others see how one goes: nobody flies or runs at the speed of a car
#else
static constexpr bool kAlone = true;
#endif
static void clockKeys(App& a, float dt) {
    const bool sh = down(a, GLFW_KEY_LEFT_SHIFT) || down(a, GLFW_KEY_RIGHT_SHIFT); const float d = float(down(a, GLFW_KEY_RIGHT_BRACKET)) - float(down(a, GLFW_KEY_LEFT_BRACKET)); a.clock = std::max(0.f, a.clock - dt); a.held = d != 0 ? std::min(1.f, a.held + dt * 1.6f) : 0;      // starts slowly, so that a tap moves a few minutes
    if (d != 0) { Moment m = startMoment(a); if (sh) m.day += d * dt * mixf(2, 24, a.held); else { m.hour += d * dt * mixf(.12f, 1.1f, a.held); if (m.hour >= 24) { m.hour -= 24; m.day += 1; } if (m.hour < 0) { m.hour += 24; m.day -= 1; } } setMoment(a, m); }
    if (!online::on() /* there the weather is everybody's, and V speaks (web/voice.js) */ && pressed(a, GLFW_KEY_V)) { Moment m = startMoment(a); if (a.r.day.on) do m.weather = (m.weather + 1) % kReady; while (m.day > 105 && m.day < 310 && (m.weather == W_FLURRY || m.weather == W_SNOW || m.weather == W_WHITE)); setMoment(a, m); }
}
// The rows of the settings panel (panel.h) that belong to nobody else.
static void settings(App& a) {
    panel::title([&a] { const std::string n = momentName(startMoment(a)); return n.substr(0, n.rfind(',')); }, [&a] { std::string n = weatherName(startMoment(a).weather); n[0] = char(toupper(n[0])); return n + ", wind " + windWords(weatherNow().mean); });
    panel::style("Day of the year", panel::MONTHS); panel::style("Time of day", panel::HOURS); panel::style("Weather", panel::SKIES);
    panel::toggle("Weather", kAlone ? "Time passes" : "Same as everybody", [&a] { return a.shared; }, [&a](bool on) { share(a, on); }); panel::note("Weather", [&a] { return std::string(a.shared ? gShort ? "A day goes round in half an hour, the weather with it" : "New York's date and hour, and the weather that all see here" : kAlone ? "This moment stands still" : "Only you see this day, hour and weather"); }); if (kAlone) panel::dontKeep("Time passes");
    panel::slider("Weather", "Day of the year", [&a] { return startMoment(a).day; }, [&a](float v) { Moment m = startMoment(a); m.day = v; setMoment(a, m); }, 1, 365.9f, 1, [](float v) { const std::string n = momentName({v, 0, 0}); return n.substr(0, n.find(',')); }, "Shift [ ]");
    panel::slider("Weather", "Time of day", [&a] { return startMoment(a).hour; }, [&a](float v) { Moment m = startMoment(a); m.hour = std::min(v, 23.99f); setMoment(a, m); }, 0, 24, .25f, [](float v) { const std::string n = momentName({1, v, 0}); return n.substr(n.find(',') + 2, n.rfind(',') - n.find(',') - 2); }, "[ ]");
    std::vector<std::string> sky; for (int k = 0; k < kReady; k++) { sky.push_back(weatherName(k)); sky[k][0] = char(toupper(sky[k][0])); } panel::choice("Weather", "Weather", sky, [&a] { return startMoment(a).weather; }, [&a](int k) { Moment m = startMoment(a); m.weather = k; setMoment(a, m); }, "V");
    panel::slider("Weather", "Wind", [] { return weatherNow().mean; }, [](float v) { askWind(v); }, 0, 16, .5f, windWords); panel::toggle("Weather", "Changes by itself", weatherRuns, [&a](bool on) { if (on) a.shared = false; letWeatherRun(on); }); panel::toggle("Graphics", "Birds and squirrels", birdsOn, birdsSet); panel::toggle("Graphics", "Drifting clouds", cloudsDrift, letCloudsDrift); panel::toggle("Graphics", "Lightning flashes", lightningOn, lightning);
    std::vector<std::string> looks; for (int k = 0; k < kPresetCount; k++) looks.push_back(std::to_string(k + 1) + "  " + kPresets[k].name); panel::choice("Weather", "Ready-made lights", looks, [&a] { return a.lookNo; }, [&a](int k) { choosePreset(a, k); }, "1 to 6");
    panel::slider("Graphics", "Render scale", [&a] { return hold::top(a.r); }, [&a](float v) { if (std::fabs(v - hold::top(a.r)) > .02f) a.r.resize(a.r.W, a.r.H, v); }, hold::least(), 1.5f, .05f, panel::percent, "+ -"); panel::choice("Graphics", "Hold frame rate", {"Off", "30", "40", "60"}, hold::chosen, hold::choose, "L", 4); panel::note("Graphics", [&a] { return hold::status(a.r); }); panel::slider("Graphics", "Brightness", [&a] { return a.r.expoBias; }, [&a](float v) { a.r.expoBias = v; }, -2, 2, .1f, [](float v) { char b[24]; snprintf(b, sizeof b, "%+.1f stops", v); return std::string(b); }, ", .");
#ifndef __EMSCRIPTEN__      // the browser has no passers-by yet
    panel::choice("Graphics", "People", {"Off", "Few", "As filmed"}, [] { return gPeople.level(); }, [](int k) { gPeople.set(k); }, "", 3);
#endif
    panel::toggle("Graphics", "Look of the phone films", [&a] { return gFilmed > .5f; }, [&a](bool on) { gFilmed = float(on); }); panel::toggle("Graphics", "Reflections", [&a] { return a.r.ssrOn; }, [&a](bool on) { a.r.ssrOn = on; }, "R"); panel::toggle("Graphics", "Winter covers on hedges", [&a] { return a.r.showDay(); }, [&a](bool on) { a.r.dayOn = on; }, "T"); panel::toggle("Graphics", "Help at the left", [&a] { return a.help; }, [&a](bool on) { a.help = on; }, "H");
    panel::slider("Graphics", "Detail distance", [&a] { return a.r.instRange; }, [&a](float v) { a.r.instRange = v; }, .6f, 2, .1f, panel::percent); panel::slider("Graphics", "Field of view", [&a] { return a.me.set.fov; }, [&a](float v) { a.me.set.fov = v; }, 45, 80, 1, [](float v) { return panel::number(std::round(v)) + " degrees"; });
#ifndef __EMSCRIPTEN__
    panel::toggle("Graphics", "Full screen", [&a] { return glfwGetWindowMonitor(a.win) != nullptr; }, [&a](bool on) { static int r[4] = {80, 80, 1280, 800}; if (on == (glfwGetWindowMonitor(a.win) != nullptr)) return; if (on) { glfwGetWindowPos(a.win, r, r + 1); glfwGetWindowSize(a.win, r + 2, r + 3); GLFWmonitor* m = glfwGetPrimaryMonitor(); const GLFWvidmode* v = m ? glfwGetVideoMode(m) : nullptr; if (v) glfwSetWindowMonitor(a.win, m, 0, 0, v->width, v->height, v->refreshRate); } else glfwSetWindowMonitor(a.win, nullptr, r[0], r[1], r[2], r[3], 0); glfwSwapInterval(a.vsync); });
    panel::toggle("Graphics", "Vertical sync", [&a] { return a.vsync; }, [&a](bool on) { a.vsync = on; glfwSwapInterval(on); }); panel::choice("Graphics", "Frame limit", {"None", "30", "60", "120"}, [&a] { return a.limit; }, [&a](int k) { a.limit = k; }, "", 4); panel::onQuit([&a] { glfwSetWindowShouldClose(a.win, 1); });
#endif
    for (int k = 0; k < SND_MUTE; k++) panel::slider("Sound", soundRowName(k), [k] { return soundGet(k); }, [k](float v) { soundSet(k, v); }, 0, 1, .05f, panel::percent); panel::toggle("Sound", soundRowName(SND_MUTE), [] { return soundGet(SND_MUTE) > .5f; }, [](bool on) { soundSet(SND_MUTE, on); }, "N");
    panel::slider("Controls", "Mouse", [&a] { return a.me.set.mouse; }, [&a](float v) { a.me.set.mouse = v; }, .2f, 3, .05f, panel::percent); panel::toggle("Controls", "Mouse up looks down", [&a] { return a.me.set.flipY; }, [&a](bool on) { a.me.set.flipY = on; });
    panel::choice("Controls", "Camera feel", {"Direct", "Smooth", "Body camera"}, [&a] { return a.feel.mode; }, [&a](int k) { a.feel.mode = k; }, "", 3); panel::slider("Controls", "Strength", [&a] { return a.feel.strength; }, [&a](float v) { a.feel.strength = v; }, 0, 1, .05f, panel::percent); panel::slider("Controls", "Head moves while walking", [&a] { return a.me.set.sway; }, [&a](float v) { a.me.set.sway = v; }, 0, 1.5f, .05f, panel::percent);
    panel::toggle("Controls", "Third person", [&a] { return a.me.set.third; }, [&a](bool on) { a.me.behind(on); }, "C"); if (kAlone) { panel::toggle("Controls", "Everything faster", [&a] { return a.me.set.hurry; }, [&a](bool on) { a.me.set.hurry = on; }, "Z"); panel::toggle("Controls", "Fly", [&a] { return a.me.s.flying; }, [&a](bool on) { a.me.fly(on); }, "F"); panel::dontKeep("Fly"); }
    static const char* K[][2] = {{"W A S D", "walk"}, {"Shift", "jog, twice to sprint"}, {"left Alt", "walk slowly"}, {"Space", "jump, climb"}, {"X", "crouch"}, {"Z", "everything faster"}, {"E", "use what is before you, sit down, get up"}, {"I", "wave"}, {"7, 8, 9", "point, clap, come here"}, {"G", "wheel of gestures: hold and let go, or tap and click"}, {"/", "write to the others"}, {"C, wheel", "camera nearer, up to first person, and out again"}, {kAlone ? "Tab" : "Y", "next place"}, {"F, E and Q", "fly, up and down"}, {"right button", "zoom while held (or U), nearer with the wheel"}, {"P", "flag a fault: picture and place"}, {"M", "day, hour and weather"}, {"[ and ]", "clock, with Shift the date"}, {"V", kAlone ? "next weather" : "speak, while held, once voice is on"}, {"1 to 6", "ready-made lights"}, {", and .", "darker, brighter"}, {"+ and -", "render scale"}, {"J", "HDR"}, {"T, R", "winter covers, reflections"}, {"N", "sound off and on"}, {"H", "help at the left"}, {"Esc", "this menu"}}; for (auto& q : K) if (kAlone ? *q[0] != '/' /* online only */ : *q[0] != 'Z' && *q[0] != 'F') panel::hint("Keys", q[0], q[1]);
    panel::button("Controls", "Show the file of flags", flags::show, "Shift P"); panel::choice("Controls", "Clothes", {"By season", "Summer", "Autumn", "Winter"}, [&a] { return a.body.outfit + 1; }, [&a](int k) { a.body.outfit = k - 1; }, "O"); panel::toggle("Controls", "Own body", [&a] { return a.body.show; }, [&a](bool on) { a.body.show = on; }, "B"); panel::toggle("Controls", "Backpack", [&a] { return a.body.bagOn; }, [&a](bool on) { a.body.bagOn = on; }, "K"); use::settings();
    panel::toggle("Graphics", "HDR", hdrAsked, hdrAsk, "J"); panel::dontKeep("HDR"); panel::slider("Graphics", "Brightest light in HDR", hdrLimit, hdrSetLimit, 1.5f, 8, .5f, [](float v) { char b[32]; snprintf(b, sizeof b, "%.1f x white", v); return std::string(b); }); panel::note("Graphics", hdrStatus);
}
static float penText(std::vector<float>& o, float x, float y, float px, const std::string& s, const float c[4], bool measure);
static void lookRound(App& a, bool on) { a.grabbed = on; glfwSetInputMode(a.win, GLFW_CURSOR, on ? GLFW_CURSOR_DISABLED : GLFW_CURSOR_NORMAL); if (on) glfwGetCursorPos(a.win, &a.mx, &a.my); }      // the mouse belongs to the view, or to the panel
// The gamepad: left stick to walk (as fast as it is pushed), right stick to look, A jump, B crouch, right trigger or bumper to jog, left stick pressed to sprint, Y the camera.
static void padKeys(App& a, Intent& in, float dt) {
    Pad p; if (!readPad(p)) return; static Pad was; auto bend = [](float x, float y) { const float l = std::sqrt(x * x + y * y), k = l < .14f ? 0 : std::min(1.f, (l - .14f) / .8f) / l; return vec2{x * k, y * k}; };
    const vec2 m = bend(p.lx, p.ly), t = bend(p.rx, p.ry); if (m.x != 0 || m.y != 0) { in.aside = m.x; in.ahead = -m.y; } const float turn = 2.6f * dt * a.me.set.mouse, q = std::sqrt(t.x * t.x + t.y * t.y); a.cam.yaw -= t.x * q * turn; a.cam.pitch = clampf(a.cam.pitch - t.y * q * turn * .7f * (a.me.set.flipY ? -1 : 1), -1.5f, 1.5f);
    static bool sprint = false; if (p.stick && !was.stick) sprint = true; if (m.x == 0 && m.y == 0) sprint = false; in.sprint |= sprint; in.fast |= p.fast; in.jump |= p.a; in.up += float(p.a) - float(p.b); if (p.b && !was.b) a.me.set.crouch = !a.me.set.crouch; if (p.y && !was.y) a.me.nearer(); was = p;
}
static int gTry = -1; extern "C" __attribute__((used,visibility("default"))) void try_gear(int k) { gTry = k; }      // trial: 2 board, 3 pogo stick, 0 away
extern "C" __attribute__((used,visibility("default"))) const float* try_seen() {      // trial: how many things of others; of the first its kind, place, and how far it is from the feet of its owner; hands of that one
    static float s[8]; s[0] = float(out::others().size()); s[1] = 0; if (!out::others().empty()) { const auto& o = out::others()[0]; s[1] = o.t.kind; s[2] = o.t.at.x; s[3] = o.t.at.y; s[4] = o.t.at.z; const auto g = gOthers.all.find(o.id); s[5] = g == gOthers.all.end() ? -1.f : length(vec2{g->second.p.x - o.t.at.x, g->second.p.y - o.t.at.y}); s[6] = float(use::inHand(o.id)); s[7] = g == gOthers.all.end() ? 0.f : g->second.is.speed; } return s;
}
static void update(App& a, float dt) {
    auto K = [&](int k) { return down(a, k); }; Camera& c = a.cam; float f = (K(GLFW_KEY_W) || (K(GLFW_KEY_UP) && !ring::open())) - (K(GLFW_KEY_S) || (K(GLFW_KEY_DOWN) && !ring::open())), s = (K(GLFW_KEY_D) || (K(GLFW_KEY_RIGHT) && !ring::open())) - (K(GLFW_KEY_A) || (K(GLFW_KEY_LEFT) && !ring::open())); bool run = K(GLFW_KEY_LEFT_SHIFT);
    for (int k = 0; k < kPresetCount; k++) if (pressed(a, GLFW_KEY_1 + k) && !ring::busy()) choosePreset(a, k); if (pressed(a, GLFW_KEY_F) && kAlone) { a.me.fly(!a.me.s.flying); } if (pressed(a, GLFW_KEY_H)) a.help = !a.help; if (pressed(a, GLFW_KEY_J)) hdrAsk(!hdrAsked()); if (pressed(a, GLFW_KEY_N)) soundSet(SND_MUTE, 1 - soundGet(SND_MUTE)); if (pressed(a, GLFW_KEY_T)) a.r.dayOn = !a.r.showDay(); if (pressed(a, kAlone ? GLFW_KEY_TAB : GLFW_KEY_Y /* there Tab is the page's list of people */)) { static int sp = 0; sp = (sp + 1) % int(sizeof(kSpots) / sizeof(kSpots[0])); teleport(a, kSpots[sp].x, kSpots[sp].y, kSpots[sp].yaw); a.placeName = kSpots[sp].n; a.place = 4; }
    // From what the player has set, not from what hold.cpp has made of it for now: each press would have kept its lower size for good. With Cmd, Ctrl or Alt they belong to the browser and the system
    int with = 0; for (int k : {GLFW_KEY_LEFT_SUPER, GLFW_KEY_RIGHT_SUPER, GLFW_KEY_RIGHT_CONTROL, GLFW_KEY_RIGHT_ALT}) with += K(k); const bool more = pressed(a, GLFW_KEY_EQUAL), less = pressed(a, GLFW_KEY_MINUS); if (more || less) with += K(GLFW_KEY_LEFT_CONTROL) + K(GLFW_KEY_LEFT_ALT);      /* a short tap is told only once, and those two have work of their own below */ if ((more || less) && !with) { const float s = hold::top(a.r), to = less ? std::max(hold::least(), s - .1f) : s < .99f && s > .87f ? 1.f : std::min(1.5f, s + .1f); if (to != s) a.r.resize(a.r.W, a.r.H, to); }
    if (pressed(a, GLFW_KEY_R)) a.r.ssrOn = !a.r.ssrOn; if (pressed(a, GLFW_KEY_L)) { static const char* N[] = {"Frame rate as it comes", "Holding 30 frames a second", "Holding 40 frames a second", "Holding 60 frames a second"}; hold::choose((hold::chosen() + 1) % 4); a.placeName = N[hold::chosen()]; a.place = 3; } a.r.expoBias += dt * ((K(GLFW_KEY_PERIOD) ? 1.f : 0) - (K(GLFW_KEY_COMMA) ? 1.f : 0)); clockKeys(a, dt);
    if (pressed(a, GLFW_KEY_O)) a.body.outfit = (a.body.outfit + 2) % 4 - 1; if (pressed(a, GLFW_KEY_B)) a.body.show = !a.body.show; if (pressed(a, GLFW_KEY_K)) a.body.bagOn = !a.body.bagOn;
    if (const bool sh = K(GLFW_KEY_LEFT_SHIFT) || K(GLFW_KEY_RIGHT_SHIFT); pressed(a, GLFW_KEY_P)) { if (sh) flags::show(); else flags::ask(); }
    if (pressed(a, GLFW_KEY_C)) a.me.nearer(); if (pressed(a, GLFW_KEY_X)) a.me.set.crouch = !a.me.set.crouch; if (pressed(a, GLFW_KEY_Z) && kAlone) a.me.set.hurry = !a.me.set.hurry;
    const bool nowE = pressed(a, GLFW_KEY_E), isE = a.keyPrev[GLFW_KEY_E]; /* asked once: a short tap is told only once */ Intent in; in.ahead = f; in.aside = s; in.fast = run; in.slow = K(GLFW_KEY_LEFT_ALT); in.jump = K(GLFW_KEY_SPACE); in.up = float(isE || in.jump) - float(K(GLFW_KEY_Q)); if (!gHeadless) { if (!panel::paused()) padKeys(a, in, dt); online::input(in, c, a.me.set.flipY); } in.yaw = c.yaw; in.pitch = c.pitch;
#ifndef __EMSCRIPTEN__
    in.duck = K(GLFW_KEY_LEFT_CONTROL);      // not in a browser, where Ctrl and W close the page
#endif
    { static std::vector<inside::Goer> o; o.clear(); for (auto& q : gOthers.all) { const Others::Guest& g = q.second; if (g.d2 > 1e17f) continue; o.push_back(g.away ? inside::Goer{g.p, vec3{std::cos(g.yaw), std::sin(g.yaw), 0} * g.walk.v} : inside::Goer{g.p, g.is.v}); } inside::follow(a.me.s.feet, dt, o, a.me.s.vel); } a.me.col.also = inside::solid();
    if (gTry >= 0) { if (board::on()) board::end(); if (pogo::on()) pogo::end(); if (gTry == 2) board::start(a.me, c.yaw); if (gTry == 3) pogo::start(a.me, c.yaw); gTry = -1; }
    if (board::on() || pogo::on()) { if (board::on()) c.yaw += board::step(a.me, {in.ahead, in.aside, in.jump, false}, c.yaw, c.pitch, dt); else pogo::step(a.me, {in.ahead, in.aside, in.jump}, c.yaw, c.pitch, dt); use::ridden(a.me, dt); } else
    {      // E uses what is there (interact.h), X does on a gamepad; I, 7, 8 and 9 are one's own hands, there the left bumper, with the cross for the others
        static bool padWas = false, bump = false, cross = false; static float bumped = 0, waved = 0; Pad g; const bool pad = !gHeadless && !panel::paused() && readPad(g); use::Keys k; const bool x = pad && g.x; if (pad && g.any()) use::lastKey(true); else if (isE || f != 0 || s != 0) use::lastKey(false);
        k.use = nowE || (x && !padWas) || online::use(); padWas = x; const int h = online::hands(); k.wave = K(GLFW_KEY_I) || h & 1; const bool free = !ring::busy(); k.point = (free && K(GLFW_KEY_7)) || h & 2; k.clap = (free && K(GLFW_KEY_8)) || h & 4; k.come = (free && K(GLFW_KEY_9)) || h & 8; k.pose = emotes::taken(); k.use &= free;
        waved -= dt; if (const bool b = pad && g.hand) { if (!bump) bumped = 0, cross = false; bumped += dt; k.point |= g.up; k.clap |= g.left; k.come |= g.right; cross |= g.up || g.left || g.right; k.wave |= !cross && bumped > .28f; bump = true; } else { if (bump && !cross && bumped <= .28f) waved = .1f; bump = false; } k.wave |= waved > 0;
        use::step(a.me, c, in, k, a.r.people, dt);
    }
    a.shown = c; a.shown.roll = 0; a.shown.fov = a.me.set.fov; a.feel.turn(a.shown, a.me.s, dt); a.me.look(a.shown, dt); { const vec3 at = a.shown.p; a.feel.shift(a.shown, a.me.s, dt); if (a.me.cuts(a.shown)) a.shown.p = at; } c.p = a.shown.p; a.r.lens = a.feel.lens();
    {      // U or the right button: nearer, as through a long lens; the camera's own swaying is not made larger with it
        const bool on = K(GLFW_KEY_U) || (!gHeadless && !ring::busy() && a.grabbed && !panel::open() && !flags::writing() && glfwGetMouseButton(a.win, GLFW_MOUSE_BUTTON_RIGHT) == GLFW_PRESS); if (!flags::writing()) a.zoom = std::exp(mixf(std::log(a.zoom), on ? std::log(a.zoomTo) : 0.f, 1 - std::exp(-dt * 14))); if (!on && a.zoom < 1.004f) a.zoom = 1;
        if (a.zoom > 1) { const float q = 1 - 1 / a.zoom; a.shown.yaw += std::remainder(c.yaw - a.shown.yaw, 2 * PI) * q; a.shown.pitch += (c.pitch - a.shown.pitch) * q; a.shown.roll /= a.zoom; a.r.lens /= a.zoom; a.shown.fov = 2 * std::atan(std::tan(a.shown.fov * PI / 360) / a.zoom) * 180 / PI; }
    }
    c.fov = a.shown.fov;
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
    float stay = 1;
#ifdef __EMSCRIPTEN__      // the page has told the keys while it was loading: here they go by themselves after a while, and H brings them back; speed and size are at ?fps=1 (web/fps.js)
    { static float left = 24; static bool was = true; if (a.help && !was) left = 1e9f; was = a.help; left -= dt; stay = online::thumbs() ? 0 : clampf(left * .5f, 0, 1); }
#endif
    if (a.help && stay > 0 && !panel::paused() && !flags::writing() && !ring::open()) { const char* L[] = {"W A S D to walk, mouse to look, Shift to jog, Space to jump", kAlone ? "Tab to go to the next place, C or the wheel for the camera" : "Y to go to the next place, C or the wheel for the camera", "M for day, hour and weather", "Esc for the menu: settings and all keys", "Hold G for gestures, the right mouse button or U to zoom", "P to flag something wrong", "H to hide this"}; float y = h - 34 * k - 7 * 22 * k; for (auto* s : L) { T(28 * k, y, 16 * k, s, .85f * stay); y += 22 * k; }
#ifndef __EMSCRIPTEN__
        char b[96]; snprintf(b, sizeof b, "%s   %.0f fps   render scale %.0f %%", a.r.look.name, a.fps, a.r.scale * 100); T(28 * k, 24 * k, 16 * k, b, .85f);
#endif
    }
    static std::string words; if (*use::words()) words = use::words(); if (const float say = online::thumbs() || panel::paused() ? 0.f : use::shown(dt); say > 0) { const std::string t = (use::byPad() ? "X   " : "E   ") + words; T(w * .5f - text(v, 0, 0, 17 * k, t, c, true) * .5f, h * .74f, 17 * k, t, .85f * say); }
    if (a.clock > 0 && a.r.day.on && !online::thumbs()) {      // the bar at the foot: the hours of the day, light and dark as the sun has it, and where we are in the year
        const float al = std::min(1.f, a.clock), X0 = w * .5f - 300 * k, X1 = w * .5f + 300 * k, Y = h - 46 * k; const Moment& m = a.r.day.m; auto R = [&](float x0, float y0, float x1, float y1, vec4 q) { for (vec2 p : {vec2{x0, y0}, vec2{x1, y0}, vec2{x1, y1}, vec2{x0, y0}, vec2{x1, y1}, vec2{x0, y1}}) v.insert(v.end(), {p.x, p.y, -1, -1, q.x, q.y, q.z, q.w * al}); };
        R(X0 - 16 * k, Y - 38 * k, X1 + 16 * k, Y + 34 * k, {.03f, .05f, .07f, .55f}); for (int i = 0; i < 96; i++) { Moment q = m; q.hour = (i + .5f) / 4; const float s = std::asin(sunAt(q).z) * 180 / PI, d = smoothstep(-8, 8, s), g = std::exp(-s * s / 20); R(mixf(X0, X1, i / 96.f), Y, mixf(X0, X1, (i + 1) / 96.f), Y + 8 * k, {mixf(.10f, .52f, d) + .45f * g, mixf(.14f, .74f, d), mixf(.26f, .95f, d) - .35f * g, 1}); }
        const float x = mixf(X0, X1, m.hour / 24); R(x - 2 * k, Y - 5 * k, x + 2 * k, Y + 13 * k, {1, 1, 1, 1}); R(X0, Y + 20 * k, X1, Y + 23 * k, {1, 1, 1, .25f}); const float z = mixf(X0, X1, (m.day - 1) / 364); R(z - 2 * k, Y + 16 * k, z + 2 * k, Y + 27 * k, {1, 1, 1, .9f}); T(X0, Y - 26 * k, 18 * k, momentName(m), al);
    }
    if (a.zoom > 1.05f && !panel::paused()) { char b[24]; snprintf(b, sizeof b, "%.1f x", a.zoom); T(w * .5f - text(v, 0, 0, 17 * k, b, c, true) * .5f, h - 40 * k, 17 * k, b, .8f); }
    if (flags::writing()) {      // what is wrong here? a line for the flag that was just set
        auto R = [&](float x0, float y0, float x1, float y1, vec4 q) { for (vec2 p : {vec2{x0, y0}, vec2{x1, y0}, vec2{x1, y1}, vec2{x0, y0}, vec2{x1, y1}, vec2{x0, y1}}) v.insert(v.end(), {p.x, p.y, -1, -1, q.x, q.y, q.z, q.w}); }; const float X = w * .5f, Y = h * .5f, X0 = X - 360 * k, X1 = X + 360 * k, Z = h - 168 * k;
        for (int q = 0; q < 2; q++) { const float o = q ? 1 : 2; const vec4 e = q ? vec4{1, .75f, .1f, 1} : vec4{0, 0, 0, .6f}; R(X - 13 * k, Y - o * k, X - 4 * k, Y + o * k, e); R(X + 4 * k, Y - o * k, X + 13 * k, Y + o * k, e); R(X - o * k, Y - 13 * k, X + o * k, Y - 4 * k, e); R(X - o * k, Y + 4 * k, X + o * k, Y + 13 * k, e); }
        R(X0, Z, X1, Z + 104 * k, {.03f, .05f, .07f, .80f}); R(X0 + 18 * k, Z + 74 * k, X1 - 18 * k, Z + 75 * k, {1, .75f, .1f, .9f}); T(X0 + 18 * k, Z + 14 * k, 17 * k, "Flag " + std::to_string(flags::number()) + "   What is wrong here? (may stay empty)"); std::string l = flags::line(); while (l.size() > 1 && text(v, 0, 0, 18 * k, l, c, true) > 670 * k) l.erase(0, 1); T(X0 + 18 * k, Z + 46 * k, 18 * k, l + "_"); T(X0 + 18 * k, Z + 82 * k, 13 * k, "Enter keeps it, Esc drops it", .8f);
    }
    if (a.place > 0) { a.place -= dt; float al = std::min(1.f, a.place); float px = 34 * k; float tw = text(v, 0, 0, px, a.placeName, c, true); T(w * .5f - tw / 2, h * .16f, px, a.placeName, al); } panel::draw(v, w, h, penText); ring::larger(online::thumbs() ? 1.42f : clampf(760.f / h, 1, 1.38f), online::thumbs()); ring::draw(v, w, h, dt, penText); a.r.drawHud(v, w, h);
}
static void tick() {
    App& a = *A; double t = glfwGetTime();
#ifdef __EMSCRIPTEN__
    if (!webReady() || a.r.making() || hold::rest(t)) return; const double began = emscripten_get_now();
#endif
    float dt = float(std::min(.1, t - a.last)); a.last = t; a.fps = mixf(a.fps, dt > 0 ? 1 / dt : 60, .05f); glfwPollEvents();
#ifdef __EMSCRIPTEN__
    { int pw = 0, ph = 0, ow, oh; glfwGetWindowSize(a.win, &ow, &oh); if (webSize(t, pw, ph) && (pw != ow || ph != oh)) glfwSetWindowSize(a.win, pw, ph); static int off = 0; static bool had = false, quiet = false /* Esc was for the wheel */; EmscriptenPointerlockChangeEvent pl{}; emscripten_get_pointerlock_status(&pl); had = a.grabbed && (had || pl.isActive); off = a.grabbed && !pl.isActive ? off + 1 : 0; static bool caught = false; if (caught && !pl.isActive && a.grabbed && ring::open()) ring::cancel(), quiet = true; caught = pl.isActive; if (pl.isActive) quiet = false; if (off > 20) { a.grabbed = false; off = 0; glfwSetInputMode(a.win, GLFW_CURSOR, GLFW_CURSOR_NORMAL); if (flags::writing()) flags::drop(); else if (had && !panel::open() && !quiet && !online::thumbs()) panel::pause(true); quiet = false; } }      // the browser takes Esc for itself; and it may refuse the mouse, for a second after Esc for example: then the next click gets it, and no menu opens
#endif
    int w, h; glfwGetFramebufferSize(a.win, &w, &h); if (w < 8 || h < 8) return; if (w != a.r.W || h != a.r.H) a.r.resize(w, h, a.r.ask);
    const float real = dt; { const bool was = panel::open(); static bool back = false; flags::step(a.win, dt); emotes::begin(); ring::poll(a.win, dt, online::keys() && !a.me.s.flying && !panel::open() && !flags::writing()); if (!flags::writing() && !ring::busy()) panel::poll(a.win, dt, w, h, !a.grabbed); if (panel::open() && !was) { back = a.grabbed; if (back) lookRound(a, false); } if (!panel::open() && was && back && !glfwWindowShouldClose(a.win)) lookRound(a, true); }
    campusTime(a, dt);
    dt *= ring::pace();      // behind the wheel the world goes on more slowly, online as ever
    a.r.paused = panel::paused() && !online::on(); if (!a.r.paused) {
        update(a, dt); trafficStep(a.w, dt, a.me.s.flying ? a.cam.p : a.me.s.feet + vec3{0, 0, 1.6f}, !a.me.s.flying); a.body.day = a.r.dayShown; a.r.people.clear(); a.body.step(a.me.s, dt); if (a.body.seen(a.me.s)) { a.r.people.push_back(a.body.d); use::mine(a.r.people.back(), a.me.s, dt); } else if (!a.me.s.flying) { PersonDraw unseen = a.body.d; use::mine(unseen, a.me.s, dt); } gear::gGear.clear(); board::show(); pogo::show(); things::online(dt); online::frame(nowSeconds(), dt);      // people: the player first (person.h), then the others who play
        const Walker& s = a.me.s; gPeople.step(startMoment(a), a.cam.p, s.flying ? vec3{0, 0, -99} : s.feet, {s.vel.x, s.vel.y}, dt); gPeople.draw(a.shown, a.r.people); dogsStep(startMoment(a), a.cam.p, s.flying ? vec3{0, 0, -99} : s.feet, a.w, a.r.people, dt);      // the others, and the dogs of some of them
        birdsStep(startMoment(a), a.cam.p, s.flying ? vec3{0, 0, -99} : s.feet, {s.vel.x, s.vel.y}, dt);
    } else if (static int shown = -1; shown != gPeople.level() * 2 + gPeople.ready() || gPeople.placing() || gPeople.stale(startMoment(a))) {      // switched in the menu: seen behind it at once, or as soon as they are ready
        shown = gPeople.level() * 2 + gPeople.ready(); a.r.people.clear(); if (a.body.seen(a.me.s)) a.r.people.push_back(a.body.d); gPeople.step(startMoment(a), a.shown.p, {0, 0, -99}, {0, 0}, 0); online::frame(nowSeconds(), 0, true); gPeople.draw(a.shown, a.r.people, true); dogsStep(startMoment(a), a.cam.p, {0, 0, -99}, a.w, a.r.people, 0);
    } else { a.shown.fov = a.me.set.fov + (a.feel.lens() > 0 ? 12 * a.feel.strength : 0); for (auto& d : a.r.people) d.before = d.now, d.at0 = d.at, d.yaw0 = d.yaw; birdsStill(); dogsStill(); }
    soundHush(!glfwGetWindowAttrib(a.win, GLFW_FOCUSED) ? 0.f : a.r.paused ? .35f : 1.f); soundFrame(a.me.s, a.cam.p, a.cam.yaw, startMoment(a), dt);
    if (!check::on() && check::full(a.me, a.cam, a.shown, a.r, dt)) {} else if (check::on()) check::step(a.me, a.cam, a.shown, a.r, dt);      // a device is being tested: the camera goes its own way
    const GLuint out = hdrBegin(a.win, w, h, real); a.r.hdr = out ? hdrPeak() : 0; { std::string s; if (hdrNews(s)) { a.placeName = s; a.place = 4; } } hold::before(a.r); a.r.nearZ = nearPlane(a.me.col, a.shown.p, a.shown.pitch); a.r.frame(a.shown, dt, out); flags::take(a.r, a.w, a.shown, a.r.day.on ? momentCode(a.r.day.m) : a.r.look.id, w, h, out); if (const std::string s = flags::news(); !s.empty()) { a.placeName = s; a.place = 3; } if ((a.hud || flags::writing() || ring::open()) && !check::on() && !check::busy()) drawHud(a, w, h, real); 
#ifdef __EMSCRIPTEN__
    const double worked = (emscripten_get_now() - began) * .001; hold::after(a.r, real, worked); check::note(a.r, worked);
#else
    hold::after(a.r, real); check::note(a.r, 0);
#endif
    load::over(w, h, real, out);
#ifdef __EMSCRIPTEN__
    memset(gTapped, 0, sizeof gTapped);
#endif
#ifndef __EMSCRIPTEN__
    if (static const char* g = getenv("GRAB"); g && pressed(a, GLFW_KEY_F12)) { static int n = 0; std::vector<uint8_t> px(size_t(w) * h * 3); glBindFramebuffer(GL_READ_FRAMEBUFFER, out); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, w, h, GL_RGB, GL_UNSIGNED_BYTE, px.data()); stbi_flip_vertically_on_write(1); stbi_write_jpg((std::string(g) + "/" + std::to_string(n++) + ".jpg").c_str(), w, h, 3, px.data(), 88); stbi_flip_vertically_on_write(0); }      // tests of the menu: F12 keeps the window as it is
#endif
    hdrShow(a.win);
#ifndef __EMSCRIPTEN__
    if (const bool rest = a.r.paused || glfwGetWindowAttrib(a.win, GLFW_ICONIFIED); rest || a.limit) { /* behind the menu, or put away: 30 pictures a second are enough */ static const double L[4] = {0, 1 / 30., 1 / 60., 1 / 120.}; const double left = L[rest ? 1 : a.limit & 3] - (glfwGetTime() - t); if (left > .0005) std::this_thread::sleep_for(std::chrono::duration<double>(left)); }
#endif
}
static void onMouse(GLFWwindow*, double x, double y) { App& a = *A; double dx = x - a.mx, dy = y - a.my; a.mx = x; a.my = y; if (std::fabs(dx) < 400 && std::fabs(dy) < 400 && ring::move(float(dx), float(dy))) return; if (!a.grabbed || std::fabs(dx) > 400 || std::fabs(dy) > 400 || flags::writing()) return; const float k = .0021f * a.me.set.mouse / a.zoom; a.cam.yaw -= float(dx) * k; a.cam.pitch = clampf(a.cam.pitch - float(dy) * k * (a.me.set.flipY ? -1 : 1), -1.5f, 1.5f); }
static void onWheel(GLFWwindow*, double, double y) { App& a = *A; if (ring::wheel(float(y)) || panel::open() || flags::writing() || !online::keys()) return; if (a.zoom > 1.02f) a.zoomTo = clampf(a.zoomTo * std::exp(.13f * clampf(float(y), -3, 3)), 1.5f, 14); else a.me.zoom(float(y)); }
static void onButton(GLFWwindow* w, int b, int act, int) { if (act == GLFW_PRESS && ring::click(b == GLFW_MOUSE_BUTTON_LEFT)) return; if (act == GLFW_PRESS && !A->grabbed && !panel::over() && online::keys() && !online::touched()) { panel::show(false); glfwSetInputMode(w, GLFW_CURSOR, GLFW_CURSOR_DISABLED); glfwGetCursorPos(w, &A->mx, &A->my); A->grabbed = true; } }
// Stills: each line is "name preset x y z yaw pitch fov [roll]", with z under 10 meaning height above the ground. "-" reads lines from standard input
// and answers "done name" after each one. With LOSSLESS set, a .png goes beside each picture. With MEASURE set, a .msr file with material, normal and depth per pixel goes beside each picture.
static float dayOf(const std::string& s) { static const int m[12] = {0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334}; int v = atoi(s.c_str()); return v < 101 || v > 1231 ? -1.f : float(m[std::min(12, v / 100) - 1] + v % 100); }
// In a list of --shots:  act name preset x y yaw keys from step pictures side distance height fov      the player walks by the real rules and is photographed from beside (side: degrees from ahead, anticlockwise; distance 0: through its own eyes).
// keys: W@0-9,SHIFT@1-3,SPACE@2-2.1,TURN90@1-2 ... with seconds; prints how far the soles slide while they are down
static bool act(App& a, const std::string& l, const std::string& dir, int W, int H) {
    char nm[64], pr[40], keys[200]; float x, y, yaw, from, step, side, dist, high, fov, aim = .92f; int n; if (sscanf(l.c_str(), "act %63s %39s %f %f %f %199s %f %f %d %f %f %f %f %f", nm, pr, &x, &y, &yaw, keys, &from, &step, &n, &side, &dist, &high, &fov, &aim) < 13) return false; { Moment mo; if (!strncmp(pr, "at:", 3)) { if (!parseMoment(pr, mo)) return false; a.r.setMoment(mo, true); } else for (int i = 0; i < kPresetCount; i++) if (!strcmp(kPresets[i].id, pr)) { a.r.dayForced = gDay; a.r.setPreset(i); } }
    struct Key { int k; float a, b, v; }; std::vector<Key> ks; for (std::stringstream ss(keys); ss.good();) { std::string t; std::getline(ss, t, ','); char k[24]; float u = 0, v = 1e9f; if (sscanf(t.c_str(), "%23[A-Z0-9.-]@%f-%f", k, &u, &v) < 1) continue; std::string s = k; ks.push_back({s == "SHIFT" ? GLFW_KEY_LEFT_SHIFT : s == "CTRL" ? GLFW_KEY_LEFT_CONTROL : s == "SPACE" ? GLFW_KEY_SPACE : s.rfind("TURN", 0) == 0 ? -1 : s.rfind("LOOK", 0) == 0 ? -2 : int(s[0]), u, v, s.size() > 4 ? float(atof(s.c_str() + 4)) : 0}); }
    gHeadless = true; a.me.set.third = dist > 0; teleport(a, x, y, yaw); if (a.body.wears()) a.body.forget(); else a.body = {}; if (isdigit(nm[0])) a.body.outfit = nm[0] - '0'; /* a name that begins with a digit says what is worn */ a.r.forget(); a.r.accum = -1; a.r.still = false; float t = 0, sum = 0, worst = 0, run[4] = {0}; int stances = 0, shot = 0; bool on[4] = {false}; const float dt = 1 / 60.f; std::string way;
    for (int f = 0; shot < n; f++) { std::fill(gFake, gFake + 512, 0); for (auto& k : ks) { const bool in = t >= k.a && t < k.b; if (k.k > 0) gFake[k.k] |= in; else if (in && k.k == -1) a.cam.yaw += k.v * PI / 180 * dt; else if (in) a.cam.pitch += k.v * PI / 180 * dt; }
        update(a, dt); const Walker& w = a.me.s; a.body.day = a.r.dayShown; a.body.step(w, dt);
        for (int k = 0; k < 4; k++) { const vec3 p = a.body.sole(k / 2, k & 1), q = a.body.sole(k / 2, k & 1, true); const float g = floorUnder({p.x, p.y, p.z}, .25f, .3f), g2 = floorUnder({q.x, q.y, q.z}, .25f, .3f); const bool down = p.z - g < .006f && q.z - g2 < .006f; if (down && on[k]) run[k] += length(vec2{p.x - q.x, p.y - q.y}); else if (!down && on[k] && run[k] >= 0) { sum += run[k]; worst = std::max(worst, run[k]); stances++; } if (!down) run[k] = 0; on[k] = down; }
        const bool take = t + 1e-4f >= from + shot * step;
        if (t > from + shot * step - .14f) { Camera c = a.shown; if (dist > 0) { const float q = a.me.s.heading + side * PI / 180; const vec3 to{std::cos(q), std::sin(q), 0}; c.p = a.me.s.feet + to * dist + vec3{0, 0, high}; c.yaw = q + PI; c.pitch = std::atan2(aim - high, dist); c.fov = fov; } a.r.people = {a.body.d}; a.r.frame(c, dt, 0); if (take) { std::vector<uint8_t> px; if (!a.r.capture(px)) return 3; char o[24]; snprintf(o, sizeof o, "_%02d.jpg", shot); stbi_write_jpg((dir + "/" + nm + o).c_str(), W, H, 3, px.data(), 93); } }
        if (take) { char o[90]; snprintf(o, sizeof o, " %.2f:v%.1f p%.2f%s", t, a.me.s.speed, a.me.s.phase, a.me.s.onGround() ? "" : " air"); way += o; shot++; } t += dt; if (t > 60) break; }
    std::fill(gFake, gFake + 512, 0); gHeadless = a.me.set.third = false; a.r.people.clear(); fprintf(stderr, "act %s: soles slide %.1f cm a stance on average, %.1f at most (%d);%s\n", nm, stances ? sum / stances * 100 : 0, worst * 100, stances, way.c_str()); return true;
}
static int route(App& a, const std::string& l);
static int shots(App& a, const std::string& list, const std::string& dir, int W, int H, int frames) { birdsSet(false); { std::error_code ec; std::filesystem::create_directories(dir, ec); }
    std::istringstream file(list == "-" ? "" : readText(list)); std::istream& in = list == "-" ? std::cin : file; std::string l; bool steady = false; int clip = 0; std::string moves;
    while (std::getline(in, l)) {
        if (char nm[32]; true) { int on = 0; if (sscanf(l.c_str(), "set %31s %d", nm, &on) == 2) { if (!setSwitch(nm, on)) fprintf(stderr, "no switch %s\n", nm); steady = true; continue; } }
        if (float s = .5f; l == "check" || sscanf(l.c_str(), "check %f", &s) == 1) { if (check::run(a.me, a.r, a.w, dir, s)) return 4; continue; }      // the way of "Test this device" (check.h): what each place of it draws if (l.rfind("filmed ", 0) == 0) { gFilmed = float(atof(l.c_str() + 7)); continue; } if (int k = 0; sscanf(l.c_str(), "tier %d", &k) == 1) { const bool more = l.find("up") != std::string::npos; quality(a.r, k); ease(a.r, more ? -3 : 0); a.r.resize(W, H, k < 2 && !more ? 0.f : 1.f); continue; }      // what follows as another kind of device draws it; "tier 0 up": with all that hold.cpp gives it when there is time
        if (l == "reload") { a.r.reload(); continue; }
        if (l.rfind("filmed ", 0) == 0) { gFilmed = float(atof(l.c_str() + 7)); continue; } if (l.rfind("split ", 0) == 0) { a.r.split = l[6] == '1'; continue; }
        if (int w = 0, h = 0; sscanf(l.c_str(), "size %d %d", &w, &h) == 2 && w > 0 && h > 0) { a.r.resize(W = w, H = h, tierNow() < 2 ? 0.f : 1.f); continue; }      // the pictures that follow in another size
        if (online::line(l, a.me, a.body) || use::line(l, a.me) || birdLine(l, a.w) || dogLine(l, a.w) || personLine(l, a.r.people, a.w) || gesture::line(l, a.r.people) || emotes::line(l) || faceLine(l, a.r) || (l.rfind("act ", 0) == 0 && act(a, l, dir, W, H))) continue;
        if (l.rfind("cost ", 0) == 0 && l.rfind("cost of ", 0) != 0) {      // "cost FAR": what drawing the bodies placed before costs the card, seen from FAR metres in front (0: the first one's own look down at itself)
            const float far = float(atof(l.c_str() + 5)); const bool crowd = l == "cost all" && gPeople.level();      // "cost all": the crowd as the last picture showed it
            if (crowd) { double u = 0; for (int k = 0; k < 60; k++) { a.r.people.clear(); gPeople.step(startMoment(a), a.cam.p, {0, 0, -99}, {0, 0}, 1 / 60.f); const double t0 = nowSeconds(); gPeople.draw(a.cam, a.r.people); u += nowSeconds() - t0; } fprintf(stderr, "%zu people sent, %.3f ms a frame to choose and pose them\n", a.r.people.size(), u / 60 * 1e3); if (getenv("WHO")) for (auto& d : a.r.people) if (const float l = length(d.at - a.cam.p); l < 45) fprintf(stderr, "who %.1f %.1f yaw %.0f body %d at %.1f m\n", d.at.x, d.at.y, d.yaw * 180 / PI, d.build, l); }
            if (a.r.people.empty()) continue; std::vector<PersonDraw> all = a.r.people; PersonDraw& d = all[0]; if (!crowd) { const vec3 fw{std::cos(d.yaw), std::sin(d.yaw), 0}; a.cam.p = d.at + (far > 0 ? fw * far : fw * .12f) + vec3{0, 0, 1.6f}; a.cam.yaw = d.yaw + (far > 0 ? PI : 0); a.cam.pitch = far > 0 ? std::atan2(-.6f, far) : -1.1f; d.noHead = far <= 0; } a.r.accum = -1; a.r.still = false; std::vector<double> t[3]; auto& C = gPeopleCost; int dr = 0, tri = 0, cast = 0;
            for (int k = 0; k < 90; k++) { C = {}; C.on = k > 9; a.r.people = all; a.r.frame(a.cam, .016f, 0); if (C.on) { t[0].push_back(C.see); t[1].push_back(C.shade); t[2].push_back(C.see + C.shade); dr = std::max(dr, C.draws); tri = std::max(tri, C.tris); cast = std::max(cast, C.casts); } } C = {};
            for (auto& v : t) std::sort(v.begin(), v.end()); const double mid = t[1][40]; fprintf(stderr, "cost at %.1f m: seen %.3f ms, shadows %.3f (best %.3f), together %.3f (best %.3f); %d draws, %d triangles at most, %d more for shadows\n", far, t[0][40], mid, t[1][0], t[0][40] + mid, t[2][0], dr, tri, cast); if (crowd) a.r.people.clear(); continue;
        }
#ifndef __EMSCRIPTEN__
        if (l == "birds cost") {      // in the view of the last picture: frames with and without the birds by turns; and what a step of their lives costs the processor
            a.r.accum = -1; a.r.still = false; const std::vector<BirdDraw> all = gBirdDraws; const std::vector<DogDraw> dogs = gDogDraws; std::vector<double> t[4], c; auto own = [] { timespec q; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &q); return (double(q.tv_sec) + q.tv_nsec * 1e-9) * 1e3; };      // the processor's time of this thread only, whoever else is at work
            for (int k = 0; k < 480; k++) { const int what = k / 5 % 4; gBirdDraws = what != 1 ? all : std::vector<BirdDraw>(); gDogDraws = what == 0 ? dogs : std::vector<DogDraw>(); aloftShow(what != 2); double ms = 0; if (k % 5 > 1) gAnimalClock = &ms; a.r.frame(a.cam, .016f, 0); gAnimalClock = nullptr; if (k % 5 > 1) t[what].push_back(ms); }
            gBirdDraws = all; aloftShow(true); std::vector<PersonDraw> with = a.r.people; if (gPeople.level() && gPeople.ready()) { a.r.people.clear(); gPeople.draw(a.cam, a.r.people); with = a.r.people; a.r.people.clear(); } double dog = 0; for (int k = 0; k < 300; k++) { const double c0 = own(); dogsStep(startMoment(a), a.cam.p, {0, 0, -99}, a.w, with, 1 / 60.f); dog += (own() - c0) / 300; } for (int k = 0; k < 900; k++) { const double c0 = own(); birdsStep(startMoment(a), a.cam.p, {0, 0, -99}, {0, 0}, 1 / 60.f); c.push_back(own() - c0); } double sum = 0; for (double x : c) sum += x / double(c.size()); std::sort(c.begin(), c.end()); for (auto& v : t) std::sort(v.begin(), v.end());
            fprintf(stderr, "birds: %zu drawn of %d, %d in the air; the graphics card %.3f ms for all (quarter %.3f, best %.3f), leaves and insects alone %.3f, birds and squirrels alone %.3f; a step %.3f ms, half of them under %.3f, one in a hundred over %.2f, the longest %.2f; dogs: %zu drawn, %.3f of the graphics card, a step %.3f\n", all.size(), birdsCount(), aloftCount(), t[0][t[0].size() / 2], t[0][t[0].size() / 4], t[0][0], t[1][t[1].size() / 2], t[2][t[2].size() / 2], sum, c[c.size() / 2], c[c.size() * 99 / 100], c.back(), dogs.size(), t[0][t[0].size() / 2] - t[3][t[3].size() / 2], dog); continue;
        }
        if (l.rfind("cost of ", 0) == 0) {      // "cost of cl_,bike": in the view of the last picture, frames with and without all models whose names begin so, by turns
            a.r.accum = -1; a.r.still = false; const std::string who = l.substr(8); std::vector<double> t[2]; double tri[2] = {0, 0}, dr[2] = {0, 0}; size_t n = 0; GLuint q; glGenQueries(1, &q);
            for (int k = 0; k < 616; k++) { const bool on = k / 7 & 1; if (k % 7 == 0) { if (on) a.r.setAside(who, false); else n = a.r.setAside(who, true); } if (k % 7 > 2) { glFinish(); glBeginQuery(GL_TIME_ELAPSED, q); } a.r.frame(a.cam, .016f, 0); if (k % 7 > 2) { glEndQuery(GL_TIME_ELAPSED); GLuint64 ns = 0; glGetQueryObjectui64v(q, GL_QUERY_RESULT, &ns); t[on].push_back(double(ns) * 1e-6); tri[on] += (a.r.stats[0] + a.r.stats[2]) / 176.; dr[on] += a.r.stats[1] / 176.; } }
            a.r.setAside(who, false); auto mid = [](std::vector<double>& v) { std::sort(v.begin(), v.end()); double m = 0; for (size_t i = v.size() / 4; i < v.size() * 3 / 4; i++) m += v[i]; return m / double(v.size() * 3 / 4 - v.size() / 4); }; const double off = mid(t[0]), with = mid(t[1]); fprintf(stderr, "cost of %s: %zu in the world; %.3f ms without, %.3f ms with: %.3f; %.0f draws, %.0f triangles more\n", who.c_str(), n, off, with, with - off, dr[1] - dr[0], tri[1] - tri[0]); continue;
        }
#endif
        if (l.rfind("route ", 0) == 0) { gHeadless = true; route(a, l); gHeadless = false; std::fill(gFake, gFake + 512, 0); a.r.people.clear(); continue; }      // as in --walk, for lists that build the campus anyway
        if (l.rfind("doors ", 0) == 0) { inside::hold(l == "doors open" ? 1.f : l == "doors shut" ? 0.f : -1.f); continue; }      // "doors open", "doors shut", "doors by themselves": of the buildings one can enter
        if (l.rfind("birds ", 0) == 0) { birdsLine(l, startMoment(a), a.cam.p); continue; }      // "birds on", off; "birds eye x y z", "birds wait SECONDS", "birds walker x y vx vy": lets them live between pictures, somebody walks there
        if (l.rfind("people ", 0) == 0) { gPeople.set(l == "people filmed" ? People::FILMED : l == "people few" ? People::FEW : People::OFF); continue; }
        if (l.rfind("tune ", 0) == 0) { float* q = a.r.tune; sscanf(l.c_str() + 5, "%f %f %f %f %f %f %f %f", q, q + 1, q + 2, q + 3, q + 4, q + 5, q + 6, q + 7); continue; }
        if (l.rfind("swing ", 0) == 0) { sscanf(l.c_str() + 6, "%f %f %f %f", &a.r.swing, &a.r.cubic, &a.r.crisp, &a.r.trust); continue; }      // taa.frag: swings()
        if (char nm[40]; true) { float x, y, z, yaw, fast = 0, fps = 60; int most = 1; a.r.spare = 0; if (const char* e = getenv("SPARE")) a.r.spare = float(atof(e)); if (sscanf(l.c_str(), "pieces %39s %f %f %f %f %f %f %d", nm, &x, &y, &z, &yaw, &fast, &fps, &most) >= 5) {      // how long do the pieces take to come after a jump there, or a flight at `fast` metres a second, `most` of them a picture? Nothing is drawn; files are read from the disk
            Camera c = a.cam; const vec3 from = c.p, to{x, y, z}; const int way = fast > 0 ? int(length(to - from) / fast * fps) : 0; c.yaw = yaw * PI / 180; c.pitch = 0; c.fov = 62; int lacking = 0, open = -1, last = 0, pieces = 0; double ms = 0, worst = 0;
            for (int f = -way; f < 3000 && f - last < 60; f++) { c.p = f < 0 ? to + (from - to) * (float(-f) / float(way)) : to; const size_t was = a.r.piecesHeld(); const double t0 = nowSeconds(); const bool all = a.r.stepNearby(c, most); a.r.lacks = !all; const double t = (nowSeconds() - t0) * 1000; if (a.r.piecesHeld() != was) last = std::max(f, 0), pieces++, ms += t, worst = std::max(worst, t); if (!all) { if (f < 0) lacking++; else open = f; } }
            a.cam = c; printf("%-14s %d a picture, %.0f/s: %s%d of %d pictures of the way lacked something that shows; there: nothing that shows is missing after %d pictures (%.1f s), the last piece after %d (%.1f s); %d pictures brought something, %.1f ms each, %.1f at most\n", nm, most, fps, way ? "flown, " : "jump, ", lacking, way, open + 1, double(open + 1) / fps, last, last / fps, pieces, ms / std::max(1, pieces), worst); continue; } }
        if (l.rfind("move ", 0) == 0) { moves = l.substr(5); continue; }      // like MOVE below, for the views that follow; "move 0": stand again
        if (float s = 0; sscanf(l.c_str(), "share %f", &s) == 1) { a.r.resize(W, H, s); continue; }      // so much of each side is drawn from here on
        if (l.rfind("clip ", 0) == 0) { clip = atoi(l.c_str() + 5); continue; }      // the views that follow are filmed: so many pictures, 30 a second, as the window draws them
        if (l.rfind("restep", 0) == 0) { if (l.size() > 7) setenv("RESTEP", l.c_str() + 7, 1); else unsetenv("RESTEP"); continue; }      // "restep 3,.8": in a "move", from the third frame before the last on with this render scale, changed as hold.cpp does it
        if (l.rfind("scale ", 0) == 0) { a.r.resize(W, H, float(atof(l.c_str() + 6))); continue; } if (l.rfind("move", 0) == 0) { if (l.size() > 5) setenv("MOVE", l.c_str() + 5, 1); else unsetenv("MOVE"); continue; }
        char nm[64], pr[40]; float x, y, z, yaw, pit, fov, roll = 0; if (l.empty() || l[0] == '#' || sscanf(l.c_str(), "%63s %39s %f %f %f %f %f %f %f", nm, pr, &x, &y, &z, &yaw, &pit, &fov, &roll) < 8) continue;
        Moment mo; if (!strncmp(pr, "at:", 3)) { if (!parseMoment(pr, mo)) continue; a.r.setMoment(mo, !getenv("SKYSTEP") /* tests the sky that is drawn bit by bit */); } else { int k = 0; float du = 1; if (char* c = strchr(pr, 64)) { a.r.dayForced = dayOf(c + 1); *c = 0; } else a.r.dayForced = gDay; /* overcast@1106: the light of a December day over the leaves of 6 November */ if (char* c = strchr(pr, 58)) { du = float(atof(c + 1)); *c = 0; } for (int i = 0; i < kPresetCount; i++) if (!strcmp(kPresets[i].id, pr)) k = i; if (k != a.r.preset || du != a.r.dusk || a.r.frameNo == 0 || a.r.day.on) { const float day = a.r.dayForced; a.r.setPreset(k, du); if (a.r.day.on && day >= 0) { Moment m = a.r.day.m; m.day = day; a.r.setMoment(m, true); } } }      // evening:0.5 is half way to the blue hour
        a.cam.p = {x, y, z < 10 ? a.w.groundZ(x, y) + z : z}; a.cam.yaw = yaw * PI / 180; a.cam.pitch = pit * PI / 180; a.cam.fov = fov; a.cam.roll = roll * PI / 180; double t = nowSeconds(); sumsPlace(std::string("view ") + nm);
        if (steady) { a.r.again(); trafficAgain(a.w); }
        if (const char* e = getenv("APPROACH")) { const Camera to = a.cam; const int n = atoi(e); for (int f = 0; f < n; f++) { const float u = 1 - float(f) / n; a.cam = to; a.cam.yaw += .5f * u; a.cam.p = to.p + vec3{3 * u, -2 * u, 0}; a.r.accum = 0; a.r.frame(a.cam, .016f, 0); } a.cam = to; }      // comes walking, to try what is kept from frame to frame
        if (getenv("COUNTLISTS")) { fprintf(stderr, "%-13s ", nm); gMeter.count = true; a.r.accum = -1; a.r.frame(a.cam, .016f, 0); continue; }      // what would be drawn, counted only (lists.cpp)
        const std::vector<PersonDraw> placed = a.r.people;      // by hand, in the list
        if (const char* e = moves.empty() ? getenv("MOVE") : moves == "0" ? nullptr : moves.c_str()) {      // "n,ahead,aside,turn": the last n frames of a walk that ends here, as the window draws them; metres and degrees per frame
            float n = 32, fo = 0, as = 0, tu = 0; sscanf(e, "%f,%f,%f,%f", &n, &fo, &as, &tu); const Camera to = a.cam; a.r.forget(); a.r.accum = -1; a.r.still = true; const vec3 fw{std::cos(to.yaw), std::sin(to.yaw), 0}, rt{fw.y, -fw.x, 0}; gPeople.stage(startMoment(a), a.cam.p); for (int k = 0; k < 50 && !a.r.stepNearby(a.cam, 1000); k++) {}      /* else the trees and railings near by come one a frame, and a short walk ends before they are there */
            for (int f = int(n) - 1; f >= 0; f--) { if (const char* q = getenv("RESTEP")) { float k = 0, sc = 1; if (sscanf(q, "%f,%f", &k, &sc) == 2 && f == int(k)) a.r.rescale(sc); } a.cam = to; a.cam.yaw -= tu * f * PI / 180; a.cam.p = to.p - (fw * fo + rt * as) * float(f); trafficStep(a.w, .033f, a.cam.p, false); if (gPeople.ready() && gPeople.level()) { a.r.people = placed; gPeople.step(startMoment(a), a.cam.p, {0, 0, -99}, {0, 0}, 1 / 30.f); gPeople.draw(a.cam, a.r.people); } a.r.frame(a.cam, .016f, 0); }
            std::vector<uint8_t> px; if (!a.r.capture(px)) return 3; const std::string out = dir + "/" + nm + ".png"; stbi_write_png(out.c_str(), W, H, 3, px.data(), W * 3); fprintf(stderr, "%s moved\n", nm); continue; }
        if (birdsOn()) { Moment n = startMoment(a); if (!a.r.day.on && a.r.look.season) n.day = 200; birdsStage(n, a.cam.p); }      // the same ones in the same places every time
        if (gPeople.ready() && gPeople.level()) { Moment n = startMoment(a); if (!a.r.day.on && a.r.look.season) n.day = 200; a.r.people = placed; gPeople.stage(n, a.cam.p); for (int f = 0; f < 90; f++) gPeople.step(n, a.cam.p, {0, 0, -99}, {0, 0}, 1 / 30.f); gPeople.draw(a.cam, a.r.people, true); dogsStep(n, a.cam.p, {0, 0, -99}, a.w, a.r.people, 0); }
        online::stage(a.r, a.cam, W, H, nm);
        if (clip > 0) { a.r.forget(); a.r.accum = -1; std::vector<uint8_t> px; const bool folks = gPeople.ready() && gPeople.level(); for (int f = -40; f < clip; f++) { for (int k = 0; k < 2; k++) { trafficStep(a.w, 1 / 60.f, a.cam.p, false); if (f >= 0) { birdsFilm(1 / 60.f); dogsFilm(1 / 60.f); if (folks) { a.r.people = placed; gPeople.step(startMoment(a), a.cam.p, {0, 0, -99}, {0, 0}, 1 / 60.f); gPeople.draw(a.cam, a.r.people); dogsStep(startMoment(a), a.cam.p, {0, 0, -99}, a.w, a.r.people, 1 / 60.f); } } a.r.frame(a.cam, 1 / 60.f, 0); } if (f < 0) continue; a.r.capture(px); char n[96]; snprintf(n, sizeof n, "/%s_%03d.jpg", nm, f); stbi_write_jpg((dir + n).c_str(), W, H, 3, px.data(), 92); } fprintf(stderr, "%s filmed\n", nm); if (folks) a.r.people = placed; continue; } if (!gPeople.ready() || !gPeople.level()) { if (!online::on()) a.r.people = placed; ridersDraw(a.cam.p, People::warmth(startMoment(a)), false, true, a.r.people); }
        if (frames > 0) for (int k = 0; k < 2; k++) { const int n = a.r.frameNo; a.r.forget(); a.r.accum = 0; a.r.last = false; a.r.frame(a.cam, 0, 0); a.r.frameNo = n; }      // two pictures to throw away (the second knows how dark it is here, see eyeOnRooms), with all clocks held: what is mirrored and thrown back is taken from the picture before, and that one showed another place
        a.r.accum = frames > 0 ? 0 : -1; for (int f = 0, n = std::max(1, std::abs(frames)); f < n; f++) { a.r.last = f == n - 1; a.r.frame(a.cam, .016f, 0); }
        if (const char* e = getenv("HUDSHOT")) { a.clock = 3; if (strlen(e) > 1) { settings(a); if (strcmp(e, "sheet")) panel::pause(true, *e == '-' ? nullptr : e); else panel::show(true); a.clock = 0; panel::settle(); } drawHud(a, W, H, 0); } rss("frame drawn"); std::vector<uint8_t> px; if (!a.r.capture(px)) return 3; std::string out = dir + "/" + nm; stbi_write_jpg((out + ".jpg").c_str(), W, H, 3, px.data(), 93); if (getenv("LOSSLESS")) stbi_write_png((out + ".png").c_str(), W, H, 3, px.data(), W * 3); if (getenv("HDRSHOT")) hdrTest(a.r, a.cam, out);
        if (const char* e = getenv("MEASURE")) if (*e == '2') { std::vector<float> v; a.r.linear(v); if (FILE* o = fopen((out + ".lin").c_str(), "wb")) { fwrite(v.data(), 4, v.size(), o); fclose(o); } }
        if (getenv("MEASURE")) { std::vector<uint8_t> m; std::vector<float> d; a.r.measure(a.cam, m, d); if (FILE* o = fopen((out + ".msr").c_str(), "wb")) { int32_t hd[2] = {a.r.rw, a.r.rh}; float cm[8] = {a.cam.p.x, a.cam.p.y, a.cam.p.z, a.cam.yaw, a.cam.pitch, a.cam.fov, a.cam.roll, a.w.groundZ(a.cam.p.x, a.cam.p.y)}; fwrite(hd, 4, 2, o); fwrite(cm, 4, 8, o); fwrite(m.data(), 1, m.size(), o); fwrite(d.data(), 4, d.size(), o); fclose(o); } }
        if (const char* e = getenv("TRUTH")) { std::vector<float> v; SkyMap now; if (a.r.day.on) a.r.day.picture(a.r, now); truth(a.r.look, a.cam, W, H, atoi(e), v, a.r.day.on ? &now : nullptr, a.r.dayShown); if (FILE* o = fopen((out + ".truth").c_str(), "wb")) { int32_t hd[2] = {W, H}; fwrite(hd, 4, 2, o); fwrite(v.data(), 4, v.size(), o); fclose(o); } }
        a.r.people = placed;      // the crowd is chosen anew for every picture
        if (list == "-") { printf("done %s\n", nm); fflush(stdout); } else fprintf(stderr, "%s: %.1fs, %d static + %d instanced tris, %d draws\n", nm, nowSeconds() - t, a.r.stats[0], a.r.stats[2], a.r.stats[1]);
    }
    return 0;
}
// A walk as the window shows it, by a script, frame by frame at 30 a second into DIR: "light PRESET or at:...", "then at:..." (the same, but changing as in the window), "wait SECONDS" (no pictures), "count SECONDS FPS" (nothing is drawn, only counted), "campus UTC PACE" (the day that all share, from that second on), "memory WEIGHT WIDTH" (how long and how loosely a picture at rest is kept while the clock runs: taa.frag, uKeep), "at X Y YAW PITCH", "third 0|1 [METRES]", "feel 0|1|2 [STRENGTH]", "keep N" (every Nth frame), "near M" (the picture begins at M metres; 0: as in the window), "name WORD", and
// "go SECONDS KEYS [TURN PITCH]": KEYS out of w a s d, f (Shift), r (sprint), j (jump), c (crouch) or -, TURN and PITCH in degrees a second.
static int film(App& a, const std::string& list, const std::string& dir, int W, int H) {
    { std::error_code ec; std::filesystem::create_directories(dir, ec); } gHeadless = true; use::begin(a.w); std::istringstream f(readText(list)); std::string l, name = "f"; int keep = 1, n = 0, shot = 0; const float dt = 1 / 30.f; a.r.setPreset(0);
    while (std::getline(f, l)) { std::istringstream q(l); std::string c, s; if (!(q >> c) || c[0] == '#' || online::line(l, a.me, a.body) || use::line(l, a.me) || emotes::line(l)) continue; if (!l.rfind("ride ", 0)) { gTry = atoi(l.c_str() + 5); continue; } float x = 0, y = 0, z = 0, p = 0;
        if (c == "wait") { q >> x; std::fill(gFake, gFake + 512, 0); for (int k = 0; k < int(x / dt + .5f); k++) { update(a, dt); campusTime(a, dt); a.r.people.clear(); a.r.frame(a.shown, dt, 0); } { const WeatherNow& n = weatherNow(); fprintf(stderr, "after %.1f s: rain %.2f mm/h, snow %.2f, wet %.3f, depth %.3f m\n", x, n.rain, n.snow, n.wet, n.depth); } } else if (c == "light" || c == "then" || c == "slowly") { q >> s; Moment m; float more = 0; q >> more; /* minutes, also parts of them */ if (parseMoment(s.c_str(), m)) { m.hour += more / 60; a.r.setMoment(m, c == "light", c == "slowly"); } else for (int i = 0; i < kPresetCount; i++) if (s == kPresets[i].id) a.r.setPreset(i); } else if (c == "at") { q >> x >> y >> z >> p; teleport(a, x, y, z); if (float up; q >> up) { a.me.teleport(x, y, z, up); inside::settle(a.me.s.feet); } /* a floor above the ground: its height */ a.cam.pitch = p * PI / 180; a.r.forget(); } else if (c == "count") { /* so many seconds in which only the lists are made, 60 pictures a second, or as many as the second number says: with KEPTSTAT=1 what the shadows of a sun under way cost */ float fps = 60; q >> x >> fps; std::fill(gFake, gFake + 512, 0); gMeter.count = true; for (int k = 0; k < int(x * fps + .5f); k++) { update(a, 1 / fps); campusTime(a, 1 / fps); a.r.people.clear(); a.r.frame(a.shown, 1 / fps, 0); } gMeter.count = false; a.r.shadowsAnew(); a.r.forget(); } else if (c == "memory") q >> a.r.sunKeep[0] >> a.r.sunKeep[1]; else if (c == "campus") { double t = 0; float p = 1; q >> t >> p; gByHand = true; gCampus = t; gPace = p; a.shared = true; a.r.day.future = nullptr; a.r.setMoment(campusMoment(t), true); fallBefore(t); } else if (c == "third") { q >> x; a.me.set.third = x > 0; if (q >> y) a.me.set.far = y; } else if (c == "feel") { q >> x; a.feel.mode = int(x); if (q >> y) a.feel.strength = y; } else if (c == "swing") q >> a.r.swing >> a.r.cubic >> a.r.crisp; else if (c == "keep") { q >> keep; n = 0; } else if (c == "fov") q >> a.me.set.fov; else if (c == "near") q >> gNearFixed; else if (c == "name") { q >> name; shot = 0; }
        else if (c == "go") { q >> x >> s >> y >> z; std::fill(gFake, gFake + 512, 0); const int m = int(x / dt + .5f); for (int k = 0; k < m; k++) { for (char h : s) if (const int key = h == 'w' ? GLFW_KEY_W : h == 'a' ? GLFW_KEY_A : h == 's' ? GLFW_KEY_S : h == 'd' ? GLFW_KEY_D : h == 'f' || h == 'r' ? GLFW_KEY_LEFT_SHIFT : h == 'j' ? GLFW_KEY_SPACE : h == 'c' ? GLFW_KEY_LEFT_CONTROL : h == 'e' ? GLFW_KEY_E : h == 'i' ? GLFW_KEY_I : h == '7' ? GLFW_KEY_7 : h == '8' ? GLFW_KEY_8 : h == '9' ? GLFW_KEY_9 : 0) gFake[key] = h == 'r' ? k != 2 : 1; a.cam.yaw += y * dt * PI / 180; a.cam.pitch += z * dt * PI / 180;
                update(a, dt); campusTime(a, dt); a.body.day = a.r.dayShown; a.body.step(a.me.s, dt); a.r.people.clear(); if (a.body.seen(a.me.s)) { a.r.people.push_back(a.body.d); use::mine(a.r.people.back(), a.me.s, dt); } gear::gGear.clear(); board::show(); pogo::show(); online::pass(a.shown, &a.me.s, dt, a.r.people); a.r.nearZ = nearPlane(a.me.col, a.shown.p, a.shown.pitch); a.r.frame(a.shown, dt, 0); if (n++ % keep == 0) { std::vector<uint8_t> px; if (!a.r.capture(px)) return 3; char o[80]; snprintf(o, sizeof o, "/%s_%04d.jpg", name.c_str(), shot++); stbi_write_jpg((dir + o).c_str(), W, H, 3, px.data(), 90); } } } }
    return 0;
}
// A way with bends, also inside of buildings: "route NAME x y z  X Y Z  yaw:metres yaw:metres ...", z the floor one starts on, X Y Z where it has to end (within .6 m, half a step of height). Doors open by themselves (inside.cpp).
static int route(App& a, const std::string& l) {
    std::istringstream q(l); std::string s, nm; vec3 p, to; q >> s >> nm >> p.x >> p.y >> p.z >> to.x >> to.y >> to.z; inside::settle(p); std::fill(gFake, gFake + 512, 0); a.me.teleport(p.x, p.y, 0, p.z); a.cam.pitch = 0; const int still = 40; float yaw, way; char c; const bool third = getenv("THIRD"); a.me.set.third = third; int seen = 0, lost = 0; float back = 0; auto look = [&] { if (!third || !inside::within(a.me.s.feet + vec3{0, 0, 1})) return; seen++; back += a.me.s.camera; lost += !inside::within(a.shown.p) && !inside::within(a.shown.p + a.shown.dir() * .3f); };      // THIRD=1: the camera behind the walker has to stay in the rooms
    for (int k = 0; k < still; k++) update(a, 1 / 60.f); std::string where;
    while (q >> yaw >> c >> way) { a.cam.yaw = yaw * PI / 180; const vec3 from = a.me.s.feet; float far = 0; gFake[GLFW_KEY_W] = 1; for (int k = 0; k < int(way * 60) + 120 && far < way - .12f; k++) { if (k % 12 == 0) inside::settle(a.me.s.feet); /* a walk must not depend on how fast packs are read */ update(a, 1 / 60.f); look(); far = length(vec2{a.me.s.feet.x - from.x, a.me.s.feet.y - from.y}); } gFake[GLFW_KEY_W] = 0; for (int k = 0; k < 20; k++) update(a, 1 / 60.f); char b[60]; snprintf(b, sizeof b, " (%.1f %.1f %.2f)", a.me.s.feet.x, a.me.s.feet.y, a.me.s.feet.z); where += b; }
    const vec3 d = a.me.s.feet - to; const bool ok = std::hypot(d.x, d.y) < .6f && std::fabs(d.z) < .25f; printf("%-22s %s%s, wanted (%.1f %.1f %.2f)\n", nm.c_str(), ok ? "ok  " : "FAIL", where.c_str(), to.x, to.y, to.z); if (seen) printf("    camera: %.1f m behind on average, in %d of %d pictures not in a room\n", back / seen, lost, seen); a.me.set.third = false; return !ok;
}
// Scripted walks without a window: each line is "name x y yawDeg seconds run(0/1; 2 and 3: with a jump every second)". The seconds are those of the first walker, who went 1.9 m/s and ran 5.2: they stand for a way in metres, whatever the pace is now. Prints where the walker ends up and how the ground changed.
// --walk doors: at every door with leaves of every house: shut it is a wall; E opens it from outside and one gets in; it shuts behind one; E opens it from within and one gets out. What stands in the way before a door is told apart from the door.
static int doorTest(App& a) {
    gHeadless = true; a.me.build(a.w); use::begin(a.w); kept::end(); a.me.set.third = false; int bad = 0, n = 0, skipped = 0; const float dt = 1 / 60.f; const auto& P = inside::plans(); const auto go = [&](float s, bool walk, bool e = false) { for (int f = 0; f < int(s * 60 + .5f); f++) { std::fill(gFake, gFake + 512, 0); gFake[GLFW_KEY_W] = walk; gFake[GLFW_KEY_E] = e && f < 3; update(a, dt); } };
    for (size_t k = 0; k < P.size(); k++) for (size_t g = 0; g < P[k].gate.size(); g++) { const inside::Gate& G = P[k].gate[g]; if (G.kind != 'd' || !G.leaves) continue; const char* why = nullptr; float at = 0; const float x = G.leaves > 1 ? G.lw * .25f : 0, L = G.lw / G.leaves; const auto y = [&] { return G.from(a.me.s.feet).y - G.in; };
        const auto stand = [&](float d, bool in) { const vec3 p = G.to(x, G.in + d, .02f), q = G.to(x, G.in, .02f); inside::settle(p); const float f = a.me.floorAt(p + vec3{0, 0, .4f}, 0, 2); const float yaw = std::atan2(q.y - p.y, q.x - p.x); a.me.teleport(p.x, p.y, yaw * 180 / PI, f > -1e8f ? f : p.z); a.cam.yaw = yaw; a.cam.pitch = 0; (void)in; };
        // is there a way at all, with doors that open by themselves?
        inside::automatic(true); stand(-1.2f, false); go(2.6f, true); const bool way = y() > .5f; inside::automatic(false); if (!way) { skipped++; printf("door  %-22s %2d  no way from 1.2 m before it, not tried\n", P[k].name.c_str(), int(g)); continue; } n++;
        stand(-1.2f, false); go(9, false); int K, q; if (!inside::before(a.me.s.feet, a.cam.yaw, K, q)) why = "is not offered from outside"; go(2.f, true); if (!why && y() > -.2f) why = "shut, and one gets through", at = y(); a.cam.pitch = 0; go(1.2f, true, true); go(1.8f, true); if (!why && y() < .6f) why = "E, and one does not get in", at = y();
        go(9, false); stand(std::max(1.15f, L + .45f), true); go(.4f, false); if (!why && !inside::before(a.me.s.feet, a.cam.yaw, K, q)) why = "is not offered from within, or did not shut", at = y(); if (!why) { go(1.4f, true); if (y() < .15f) why = "shut, and one gets out", at = y(); } go(1.6f, false, true); go(2.6f, true); if (!why && y() > -.5f) why = "E, and one does not get out", at = y();
        if (why && getenv("ALL")) { const vec3 l = G.from(a.me.s.feet); printf("      leaves %d, %.2f wide, hung at %.2f, wall %.2f to %.2f, feet at %.2f %.2f %.2f, height %.2f\n", G.leaves, G.lw, G.in, G.d0, G.d1, l.x, l.y - G.in, l.z, a.me.floorAt(G.to(x, G.in + .5f, .4f), 0, 2) - a.me.s.feet.z); }
        if (why) bad++, printf("door  %-22s %2d  %s (%.2f m)\n", P[k].name.c_str(), int(g), why, double(at)); fflush(stdout); }
    printf("%d doors tried, %d without a way before them, %d bad\ndoor test %s\n", n, skipped, bad, bad ? "FAILED" : "passed"); return bad ? 1 : 0;
}
static int walkTest(App& a, const std::string& file) {
    gHeadless = true; a.me.build(a.w); use::begin(a.w); kept::end(); if (const char* e = getenv("REACH")) return reachMap(a.me, -114, -104.7f, {-140, -310}, {300, 330}, e); std::string s = readText(file); size_t p = 0; int bad = 0; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); std::string l = s.substr(p, e - p); p = e + 1; if (l.rfind("route ", 0) == 0) { bad += route(a, l); continue; } char nm[64]; float x, y, yaw, sec, want = -1; int run; int n = sscanf(l.c_str(), "%63s %f %f %f %f %d %f", nm, &x, &y, &yaw, &sec, &run, &want); if (n < 6) continue;
        teleport(a, x, y, yaw); inside::settle(a.me.s.feet); float z0 = a.me.s.feet.z, lo = 1e9f, hi = -1e9f, drop = 0, last = a.me.s.feet.z; double t = nowSeconds(); gFake[GLFW_KEY_W] = 1; gFake[GLFW_KEY_LEFT_SHIFT] = run & 1; const float way = sec * (run & 1 ? 5.2f : 1.9f); int N = 0; a.me.asked = 0; for (; a.me.asked < way && N < sec * 600 + 600; N++) { gFake[GLFW_KEY_SPACE] = (run & 2) && N % 60 == 59; if (N % 12 == 0) inside::settle(a.me.s.feet); update(a, 1 / 60.f); lo = std::min(lo, a.me.s.feet.z); hi = std::max(hi, a.me.s.feet.z); drop = std::max(drop, last - a.me.s.feet.z); last = a.me.s.feet.z; } gFake[GLFW_KEY_W] = gFake[GLFW_KEY_SPACE] = 0;
        if (getenv("WALKDBG")) { float r = .45f; vec3 c{a.cam.p.x, a.cam.p.y, a.me.s.feet.z + 1.f}; vec3 f{std::cos(a.cam.yaw), std::sin(a.cam.yaw), 0}; c = c + f * .3f; int n2 = 0; a.me.col.query(c - vec3{r, r, .8f}, c + vec3{r, r, .7f}, [&](const Bvh::Tri& t) { if (n2++ < 6) printf("   near tri (%.2f %.2f %.2f) e1(%.2f %.2f %.2f) e2(%.2f %.2f %.2f)\n", t.a.x, t.a.y, t.a.z, t.e1.x, t.e1.y, t.e1.z, t.e2.x, t.e2.y, t.e2.z); }); printf("   floor ahead: here %.2f, +.3 %.2f, +.6 %.2f\n", a.me.floorAt({a.cam.p.x, a.cam.p.y, a.me.s.feet.z}, .55f, 60), a.me.floorAt(vec3{a.cam.p.x, a.cam.p.y, a.me.s.feet.z} + f * .3f, .55f, 60), a.me.floorAt(vec3{a.cam.p.x, a.cam.p.y, a.me.s.feet.z} + f * .6f, .55f, 60)); }
        float d = length(vec2{a.me.s.feet.x - x, a.me.s.feet.y - y}); bool ok = std::isfinite(d) && lo > -5 && (want < 0 || std::fabs(d - want) < 2.5f); bad += !ok; printf("%-22s %s walked %.1f m to (%.1f, %.1f), feet %.2f -> %.2f (min %.2f max %.2f), biggest step down %.2f, %.2f ms/step\n", nm, ok ? "ok  " : "FAIL", d, a.me.s.feet.x, a.me.s.feet.y, z0, a.me.s.feet.z, lo, hi, drop, (nowSeconds() - t) * 1000 / N); }
    if (s.rfind("sit", 0) == 0) return sitTest(a.w, a.me); if (s.rfind("body", 0) == 0) { std::istringstream q(s); for (std::string l; std::getline(q, l);) bad += bodyTest(a.me, l.substr(std::min<size_t>(4, l.size()))); } else { bad += bodyTest(a.me, ""); bad += moveTest(a.w) + cameraTest(a.me); } printf("%s\n", bad ? "walk test FAILED" : "walk test passed"); return bad;
}
// Robots with random intentions: they walk, run, jump and turn using the real controls, and report where they wedge, sink or fall out of the world.
static int robotWander(App& a, int robots, float seconds) {
    Rng g(7); int stuck = 0, lost = 0; double far = 0; const int KS = int(sizeof(kSpots) / sizeof(kSpots[0])); gHeadless = true; for (int r = 0; r < robots; r++) {
        auto& s = kSpots[r % KS]; teleport(a, s.x + g.range(-3, 3), s.y + g.range(-3, 3), g.f() * 360);  vec3 mark = a.cam.p; float still = 0, turn = 0; gFake[GLFW_KEY_W] = 1; gFake[GLFW_KEY_LEFT_SHIFT] = r & 1; vec3 last = a.cam.p;
        for (int k = 0; k < int(seconds * 30); k++) { turn -= 1 / 30.f; if (turn < 0) { a.cam.yaw += g.range(-2.2f, 2.2f); turn = g.range(.5f, 5.f); } gFake[GLFW_KEY_SPACE] = g.f() < .01f; update(a, 1 / 30.f); if (length(vec2{a.cam.p.x - mark.x, a.cam.p.y - mark.y}) > .8f) { mark = a.cam.p; still = 0; } else still += 1 / 30.f;
            if (std::fabs(a.cam.p.x) > 560 || std::fabs(a.cam.p.y) > 640) { a.cam.yaw = std::atan2(-a.cam.p.y, -a.cam.p.x); } float gz = a.w.streetZ(a.cam.p.x, a.cam.p.y); if (a.me.s.feet.z < std::min(gz, a.w.terrain.at(a.cam.p.x, a.cam.p.y)) - 9) { printf("lost       at (%.1f, %.1f, %.1f)\n", last.x, last.y, last.z - a.me.s.eye); lost++; break; } last = a.cam.p; if (still > 25) { printf("stuck      at (%.1f, %.1f, %.1f)\n", a.cam.p.x, a.cam.p.y, a.me.s.feet.z); stuck++; break; } }
        far += length(vec2{a.cam.p.x - s.x, a.cam.p.y - s.y}); } std::fill(gFake, gFake + 512, 0); printf("robots: %d wandered %.0f s each, %.0f m from their start on average; %d stuck, %d lost\n", robots, seconds, far / robots, stuck, lost); return stuck + lost;
}
static int robotTest(App& a, const std::string& csv) {
    a.me.build(a.w); std::vector<vec2> st{{-.5f, -98}}; for (auto& s : kSpots) st.push_back({s.x, s.y}); RobotMove mv{[&](vec3 p, float u, float d) { return a.me.floorAt(p, u, d); }, [&](vec3 p, vec3 d) { return a.me.slide(p, d); }, [&](vec3 p) { return a.me.ceilingOver(p); }, [&](vec3 p) { return a.me.shellAt(p); }, [&](vec3 p, vec3 d, vec3& to) { return a.me.edgeAhead(p, d, LEDGE + .05f, to) || a.me.fenceAhead(p, d, to); }}; int bad = robotFlood(a.w, mv, st, csv); return (getenv("NOWANDER") ? 0 : robotWander(a, 150, 90)) + bad;
}
// what only the building of the world needs, and nothing afterwards
static void dropPlans(World& w) { std::vector<GroundEdge>().swap(w.edges); std::vector<vec3>().swap(w.curbFaces); std::vector<vec3>().swap(w.colTri); w.feat = {}; for (auto& b : w.bld) std::vector<Building::Surf>().swap(b.surf); w.gAll.own.shrink_to_fit(); giveBack(); }
static void enter(App& a, int preset, float scale) { a.r.dayForced = gDay; dropPlans(a.w); int fw, fh; glfwGetFramebufferSize(a.win, &fw, &fh); a.r.resize(fw, fh, scale); 
#ifdef __EMSCRIPTEN__
    if (preset < 0) { a.r.look = kPresets[0]; a.shared = true; gCampus = campusClock(); a.r.setMoment(campusNow()); if (gShort) fallBefore(gCampus); } else      // the light of any hour is what the page has brought (tools/web_bundle.py)
#endif
    a.r.setPreset(std::max(0, std::min(kPresetCount - 1, preset))); teleport(a, -.5f, -98, 90); a.placeName = "Columbia University"; a.place = 5; 
#ifdef __EMSCRIPTEN__
    glfwSetKeyCallback(a.win, onKey); ring::keys = [](int k) { return isDown(A->win, k); };
#endif
    glfwSetCursorPosCallback(a.win, onMouse); glfwSetMouseButtonCallback(a.win, onButton); glfwSetScrollCallback(a.win, onWheel); glfwSetCharCallback(a.win, [](GLFWwindow*, unsigned c) { flags::letter(c); }); glfwSetInputMode(a.win, GLFW_STICKY_KEYS, 1); glfwSetInputMode(a.win, GLFW_STICKY_MOUSE_BUTTONS, 1);      /* a short tap counts even when pictures come slowly */ a.last = glfwGetTime(); use::begin(a.w); board::begin(); pogo::begin(); inside::automatic(false); settings(a); a.me.set.third = true;
#ifdef __EMSCRIPTEN__
    panel::dontKeep("Render scale");      // hold.cpp finds it anew at each visit: a size set once, or by a slip, on a screen that was perhaps another one, was kept for ever
#endif
    panel::load();
    online::begin({&a.me, &a.cam, &a.shown, &a.r, &a.body, [](float x, float y, float yaw) { teleport(*A, x, y, yaw); }, [](int& w, int& h) {
#ifdef __EMSCRIPTEN__
        double x = 0, y = 0; emscripten_get_element_css_size("#canvas", &x, &y); w = int(x); h = int(y);
#else
        glfwGetWindowSize(A->win, &w, &h);
#endif
    }, [](bool take) { const bool held = A->grabbed; if (held != take) lookRound(*A, take); return held; }}); }
#ifdef __EMSCRIPTEN__
bool soundReady();      // sound_world.cpp
int askedLeft();      // render.cpp: programs that the driver has not finished
extern "C" {
// The page (web/loader.js) calls web_start once and then web_step until it says 1000. tier: 0 telephones, 1 ordinary computers, 2 strong ones. Below zero: what is missing.
static Cook *gCook = nullptr, *gMore = nullptr /* the same when one is in: more is on its way */; static const char* gWords = "Reading the maps";
EMSCRIPTEN_KEEPALIVE int web_start(int W, int H, int tier) {
    static App app; A = &app; App& a = app; setAssetRoot(""); if (!glfwInit()) return -1; glfwWindowHint(GLFW_CLIENT_API, GLFW_OPENGL_ES_API); glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3); glfwWindowHint(GLFW_ALPHA_BITS, 0); glfwWindowHint(GLFW_DEPTH_BITS, 0); glfwWindowHint(GLFW_STENCIL_BITS, 0); a.win = glfwCreateWindow(W, H, "Morningside", nullptr, nullptr); if (!a.win) return -2; glfwMakeContextCurrent(a.win);
    auto ctx = emscripten_webgl_get_current_context(); a.r.web = true; gShort = EM_ASM_INT({ return Module.day === 30 ? 1 : 0; }) != 0; if (gShort) a.r.sunSetsOut(); a.me.whole = false; if (!webCan()) return -3; tier = gCan.float32 ? std::max(0, std::min(2, tier)) : 0; a.r.webTier = tier; quality(a.r, tier); if (int pw = 0, ph = 0; webSize(0, pw, ph)) glfwSetWindowSize(a.win, pw, ph);      // how much of everything goes by the tier: quality.h
    a.r.bc = emscripten_webgl_enable_extension(ctx, "WEBGL_compressed_texture_s3tc") && emscripten_webgl_enable_extension(ctx, "WEBGL_compressed_texture_s3tc_srgb"); if (!a.r.bc && emscripten_webgl_enable_extension(ctx, "WEBGL_compressed_texture_etc")) a.r.bc = gEtc = true; a.r.texSize = tier ? 1024 : 512; inside::gLighter = tier ? tier == 1 ? 2 : 0 : inside::TELEPHONE; static Cook cook{a.w, a.me, a.r}; cook.tier = tier; gCook = &cook; return 0;
}
EMSCRIPTEN_KEEPALIVE void web_tier(int k) { if (A && A->win && !gCook) quality(A->r, gCan.float32 ? std::max(0, std::min(2, k)) : 0); }      // another tier while one walks: programs and shadow maps are made anew, which takes some seconds; the world itself stays the one that was brought
EMSCRIPTEN_KEEPALIVE const char* web_status() { static std::string s; if (!A || !A->win) return ""; char b[300]; const Renderer& r = A->r; snprintf(b, sizeof b, "%s; %d x %d shown, %.0f pictures a second, %d draws; %s", tierOf(tierNow()).name, r.W, r.H, A->fps, r.stats[1], hold::status(r).c_str()); s = b; return s.c_str(); }
EMSCRIPTEN_KEEPALIVE const char* web_words() { return gWords; }
static const double LINGER = 2.5;      // seconds that the start is held up at most for what could also follow while one walks
static bool gFirst = false;      // the programs of the first picture are made
static int moreBit(Cook& c, bool only = false, bool programs = true);
// One step of the start: a block of the world if the next one has come, else something that this device does for itself and for which all is there. The share that is done, in thousandths; where neither is ready the same number again.
static bool webHere(const std::string& f) { return f.empty() || EM_ASM_INT({ return Module.has(UTF8ToString($0)) ? 1 : 0; }, f.c_str()); }
static bool webBlock(Cook& c, int k) { const std::string f = "cooked/" + c.name(k) + ".blk"; Ark b; b.out = false; if (!readFile(f, b.d)) return false; c.block(b, k); if (!b.good) fprintf(stderr, "%s is damaged\n", f.c_str()); return b.good; }
EMSCRIPTEN_KEEPALIVE int web_step() {
    if (!gCook) return -4; App& a = *A; if (gCan.shares) a.r.compiled(); Cook& c = *gCook; static int blk = 0, own = 0, done = 0; static std::vector<int> want{0}; const int nb = int(want.size()), nr = blk ? c.rest(-1) : 1; auto share = [&] { return (blk ? 600 * blk / nb : 0) + 390 * own / nr; };
    if (blk < nb) { if (blk + 1 < nb) webHere("cooked/" + c.name(want[size_t(blk) + 1]) + ".blk"); if (webHere("cooked/" + c.name(want[size_t(blk)]) + ".blk")) { if (!webBlock(c, want[size_t(blk)])) return -5; gWords = want[size_t(blk)] < Cook::OWN ? "Laying the ground" : "Carrying in the buildings"; if (!blk++) for (int k = 1; k < c.blocks(); k++) if (!c.late(k)) want.push_back(k); done = blk; return share(); } }
    if (own < nr && done >= 5) { std::string needs; const char* words = gWords; c.rest(own, &needs, &words); if (webHere(needs)) { if (blk == nb) gWords = words; c.rest(own); own++; return share(); } }
    if (blk < nb || own < nr || !webHere("assets/light/*")) { if (warmLeft() && EM_ASM_INT({ return Module.fetching ? 1 : 0; })) a.r.warmTake(); return share(); }      // nothing to do but to wait for the net: that is the time for programs which can also come later. With a driver that makes them in the thread that draws they would hold up the pictures otherwise
    static int last = 0; if (!last) {
        if (warmLeft()) a.r.warmTake(); static double since = 0; const float k = a.r.compiled(); const bool first = !gFirst && askedLeft() > warmMaking(); if (!first) { gFirst = true; if (!since) since = nowSeconds(); } const bool wait = first || nowSeconds() - since < LINGER;      // since: what the first picture needs is there; from then on the time runs, whatever else is asked for
        if (k < 1 && wait) { static char w[60]; snprintf(w, sizeof w, gCan.shares ? "Preparing the light, %d %%" : "Preparing the light", int(100 * k)); gWords = w; if (!first) moreBit(c, false, false); return 990 + int(7 * k); }
        if (wait) if (const int m = moreBit(c, false, false); m >= 0 && m < 1000) { gWords = "Opening the gate"; return 997; }      // what stands farther off, if it is here already: put together now it does not hold up the first steps
        if (!glWell("the start")) return -6; a.me.start(a.w); enter(a, -1, 0); gWords = "Opening the gate"; last = 1; a.r.atOnce(); return 998; }      // the browser compiles beside the page
    if (last == 1) { static int waited = 0; static const double since = nowSeconds(); static bool far = false; if (!far) far = Distant::ready(a.r, a.cam) || nowSeconds() - since > 60; /* these first: only so many files are brought at a time, and things near by have a coarser version until then */ const bool close = a.r.stepNearby(a.cam); if (!far || (!close && ++waited < 400)) return 998; last = 2; tick(); return 999; } if (last == 2) { last = 3; webDone(); return 999; }      // what stands round the player comes first of all; the first picture is where drivers do the rest of their work: it is drawn behind the loading screen
    emscripten_set_main_loop(tick, 0, 0); gMore = gCook; gCook = nullptr; return 1000;
}
// In front of the door, when all the rest is done: on Windows the programs take their time, and may go on while somebody still types a name. In hundredths; 100: there is nothing to do.
// calm: nobody types or points either: then the parts farther off are put together too. Nothing of it is there any more when the first step is taken.
EMSCRIPTEN_KEEPALIVE int web_ahead(int calm) { if (!gCook) return 100; Renderer& r = A->r; if (const int k = gCan.shares && gCan.parallel ? int(100 * r.compiled()) : 100; k < 100) return k; if (warmLeft()) { r.warmTake(); return 99; } if (!calm) return moreBit(*gCook, true, !gCan.shares) ? 99 : 100; const int m = moreBit(*gCook, false, !gCan.shares); return m >= 0 && m < 1000 ? 99 : 100; }
// Afterwards, while one is walking already: what stands farther from the gate, bit by bit. 1000: all is there; -1: the next one has not come; below that it is damaged.
static int moreBit(Cook& c, bool only, bool programs) {      // only: is there a bit to do now? nothing is done. programs false: not what asks the driver for programs of its own, which the first picture would then wait for (on Windows each takes seconds)
    static const std::vector<int> want = c.lates(); static size_t at = 0; static bool all = false, open = false; static int bit = 0; static Ark b; App& a = *A; if (all) return only ? 0 : 1000; if (at == want.size()) { if (only) return 1; a.r.arrive(true); all = true; return 1000; } const int k = want[at]; if (!programs && (k == Cook::LETTERS || k == Cook::BIRDS)) return only ? 0 : -1;
    if (!open) { const bool ready = webHere("cooked/" + c.name(k) + ".blk") && (k != Cook::LETTERS || webHere("assets/type/*")) && (k != Cook::BIRDS || webHere("assets/birds/*,assets/dogs/*")); if (only) return ready; if (!ready) return -1; b = Ark(); b.out = false; bit = 0; open = readFile("cooked/" + c.name(k) + ".blk", b.d); if (!open) return -5; } if (only) return 1;
    if (c.bits(b, k, bit)) return int(999 * at / want.size()); open = false; const bool good = b.good; b = Ark(); if (!good) { fprintf(stderr, "%s is damaged\n", c.name(k).c_str()); return -5; } if (k == Cook::WALKFAR) a.me.whole = true; at++; return int(999 * at / want.size());
}
EMSCRIPTEN_KEEPALIVE int web_more() { if (!gMore) return 1000; const int m = moreBit(*gMore); if (m == 1000) gMore = nullptr, hold::anew(); return m; }
// The rows of the menu for a page with controls of its own (web/day.js): panel.h says what is in them. No page and no name: what was changed is kept for the next visit.
EMSCRIPTEN_KEEPALIVE const char* web_panel() { static std::string s; s = panel::rows(); return s.c_str(); }
EMSCRIPTEN_KEEPALIVE void web_panel_set(const char* page, const char* name, float v) { if (*page) panel::press(page, name, v); else panel::save(); }
EMSCRIPTEN_KEEPALIVE int web_lacks() { return A && A->r.lacks; }      // something that shows from here is still on its way, for tests
EMSCRIPTEN_KEEPALIVE double web_heap() { return double(size_t(mallinfo().uordblks)); }      // bytes of the page's memory that the engine uses of those it has taken, for tests
EMSCRIPTEN_KEEPALIVE int web_sound() { return soundReady(); }      // the recordings have come; 1: call it again after the next picture
EMSCRIPTEN_KEEPALIVE void web_light() { if (A) { if (A->want >= 0) choosePreset(*A, A->want); else giveMoment(*A, A->wantAt); } }      // the light that was asked for is here
EMSCRIPTEN_KEEPALIVE void web_hours() { if (A) A->r.bounce.arrived(A->r); }      // so is some that the present hour can do with
EMSCRIPTEN_KEEPALIVE void web_pose(float x, float y, float yawDeg) { if (A) teleport(*A, x, y, yawDeg); }      // on the ground: in a room that comes afterwards one then stands up to the waist in its floor
EMSCRIPTEN_KEEPALIVE float web_door(float x, float y) { return inside::opened({x, y, 0}); }      // how far the outer door nearest to x, y stands open here, 0 to 1; -1: its house is not here
EMSCRIPTEN_KEEPALIVE void web_stand(float x, float y, float yawDeg, float z) { if (A) { teleport(*A, x, y, yawDeg); A->me.teleport(x, y, yawDeg, z); } }      // on the floor of a room that is there; both are for tests
}
#else
int main(int argc, char** argv) { crashReports(); setvbuf(stdout, nullptr, _IOLBF, 1 << 16); /* also into a file or a pipe line by line: a crash must not take the last ones with it */
    if (argc > 2) { const std::string s = argv[1]; if (s == "--see") return seeBake(argc, argv); if (s == "--far") return farMake(argc, argv); if (s == "--shades") return shadesMake(argc, argv); if (s == "--corners") return cornersMake(argc, argv); if (s == "--plants") return plantsMake(argc, argv); }      // what is worked out from a cooked world (sight.h, distant.h, plants.h)
    static App app; A = &app; App& a = app; std::string filmList, shimmerList /* shimmer.cpp */, shotList, shotDir = ".", bakeId, walkFile, where, clips, zfight, robotCsv = "?", navOut, crowdOut, chapelOut, insideOf, insideLight; int W = 1600, H = 900, frames = 16, tex = 2048; float city = 1e9f; int preset = 0; float scale = 0; const char* keepWorld = getenv("KEEPWORLD"); int keep = keepWorld ? atoi(keepWorld) : -1 /* the kept world (kept.h): 1 always, 0 never, else only in the window where one walks: tests and pictures leave nothing on the disk */; bool full = false, speed = false, silent = false, folks = false; std::string listen, listenTo, cookTo, cookTiers, cooked;
    for (int i = 1; i < argc; i++) { std::string s = argv[i]; auto nx = [&]() { return std::string(i + 1 < argc ? argv[++i] : ""); }; if (s == "--clips") clips = nx(); else if (s == "--tints") { const std::string o = nx(); buildAll(a.w, 1e9f); return tintTest(a.w, o); } else if (s == "--clips-mend") { gNoPush = true; buildAll(a.w, 1e9f); return clipTest(a.w, "", assetPath("assets/world/moves.txt")); } else if (s == "--shots") { shotList = nx(); shotDir = nx(); } else if (s == "--check") { shotList = "tests/check.txt"; shotDir = nx(); } else if (s == "--film") { filmList = nx(); shotDir = nx(); } else if (s == "--shimmer") { shimmerList = nx(); shotDir = nx(); } else if (s == "--size") { W = atoi(nx().c_str()); H = atoi(nx().c_str()); } else if (s == "--frames") frames = atoi(nx().c_str()); else if (s == "--day") gDay = dayOf(nx()); else if (s == "--bake") bakeId = nx(); else if (s == "--chapellight") chapelOut = nx(); else if (s == "--insidelight") insideLight = nx(); else if (s == "--insidewalk") { insideOf = nx(); if (!inside::prepare(a.w, insideOf)) return 1; walkFile = nx(); } else if (s == "--inside") { insideOf = nx(); shotList = nx(); shotDir = nx(); } else if (s == "--walk") { walkFile = nx(); gCheckFloors = true; } else if (s == "--listen") { listen = nx(); listenTo = nx(); } else if (s == "--silent") silent = true; else if (s == "--cook") { cookTo = nx(); cookTiers = nx(); silent = true; } else if (s == "--cooked") cooked = nx(); else if (s == "--gaps") { gNoCaps = true; buildAll(a.w, 1e9f); return findGaps(a.w); } else if (s == "--lids-trim") { gNoLids = true; buildAll(a.w, 1e9f); return trimCaps(a.w, assetPath("assets/world/caps.txt"), nx()); } else if (s == "--floors-trim") { gNoFloors = true; buildAll(a.w, 1e9f); return trimFloors(a.w, assetPath("assets/world/floors.txt"), nx()); } else if (s == "--floors") { gNoFloors = true; buildAll(a.w, 1e9f); return findFloors(a.w, assetPath("assets/world/floors.txt")); } else if (s == "--walls") { int findWalls(World&, const std::string&); gNoWalls = true; buildAll(a.w, 1e9f); return findWalls(a.w, assetPath("assets/world/walls.txt")); } else if (s == "--open") { int findOpen(World&, const std::string&); std::string o = nx(); buildAll(a.w, 1e9f); return findOpen(a.w, o); } else if (s == "--closed") { int findClosed(World&, const std::string&, float); std::string o = nx(), d = nx(); buildAll(a.w, 1e9f); return findClosed(a.w, o, d.empty() ? 1.f : float(atof(d.c_str()))); } else if (s == "--faults") { int findFaults(World&, const std::string&); std::string o = nx(); buildAll(a.w, 1e9f); return findFaults(a.w, o); } else if (s == "--floor") { int floorDump(World&, const std::string&); const std::string o = nx(); gCheckFloors = true; buildAll(a.w, 1e9f); return floorDump(a.w, o); } else if (s == "--holes") { int findHoles(World&, const std::string&, float); std::string o = nx(), d = nx(); gCheckFloors = true; buildAll(a.w, 1e9f); return findHoles(a.w, o, d.empty() ? 1.f : float(atof(d.c_str()))); } else if (s == "--zfight") zfight = nx(); else if (s == "--zfight-quick") { extern bool gQuick; zfight = nx(); gQuick = true; tex = 256; setenv("NOPICS", "1", 1); setenv("ZFVIEWS", "tests/zfight_quick.txt", 0); } else if (s == "--robot") robotCsv = nx(); else if (s == "--nav") navOut = nx(); else if (s == "--crowd") crowdOut = nx(); else if (s == "--people") { folks = true; gPeople.set(People::FILMED); } else if (s == "--where") where = nx(); else if (s == "--buildings") { if (!loadWorld(a.w)) return 1; for (auto& b : a.w.bld) printf("%d  x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f  %d  %s  %s\n", b.bin, b.lo.x, b.hi.x, b.lo.y, b.hi.y, b.z0, b.z1, b.year, b.mat.c_str(), b.name.c_str()); return 0; } else if (s == "--tex") tex = atoi(nx().c_str()); else if (s == "--city") city = float(atof(nx().c_str())); else if (s == "--assets") setAssetRoot(nx()); else if (s == "--preset") preset = atoi(nx().c_str()) - 1; else if (s == "--tier") quality(a.r, atoi(nx().c_str())); else if (s == "--scale") scale = float(atof(nx().c_str())); else if (s == "--pack") { std::string src = nx(), dst = nx(); int st = atoi(nx().c_str()); std::vector<uint8_t> d; if (!readFile(src, d)) return 1; d.resize((d.size() + st - 1) / st * st); return packWrite(dst, d, st) ? 0 : 1; } else if (s == "--stage") gStage = nx(); else if (s == "--holdtest") return hold::test(); else if (s == "--crash") { std::thread([] { throw std::bad_alloc(); }).join(); } /* does the report work? */ else if (s == "--fullscreen") full = true; else if (s == "--bench") speed = true; else if (s == "--start-times") load::table = true; else if (s == "--kept") keep = 1; else if (s == "--fresh") keep = 0; else if (s == "--keep-check") return keepCheck(); /* keepcheck.cpp */ else if (s == "--statics") { staticsBefore(); buildAll(a.w, city); for (auto& c : staticsAfter()) printf("STATIC\t%llx\t%s\t%s\n", (unsigned long long)c.place, c.file.c_str(), c.name.c_str()); return 0; } else if (s == "--hdr") hdrAsk(true); else if (s == "--hdr-info") return hdrInfo(); else { fprintf(stderr, "unknown option %s\nmorningside [--size W H] [--fullscreen] [--hdr] [--hdr-info] [--bench] [--start-times] [--preset 1..%d] [--scale S] [--tier 0..2] [--tex 1024] [--city M] [--assets DIR]\n            [--shots LIST DIR [--frames N]] [--film SCRIPT DIR] [--walk FILE] [--robot CSV] [--bake ID] [--cook DIR 012] [--cooked DIR] [--gaps] [--holes OUT.txt] [--zfight OUT.txt] [--buildings]\n", s.c_str(), kPresetCount); return 2; } }
    auto fetch = [&] { kept::begin(std::to_string(city), gStage.empty() && !gNoCaps && keep > 0); if (!kept::world(a.w)) { buildAll(a.w, city, false); kept::keepWorld(a.w); } inside::open(a.w); };      // the world of last time, or a new one
    if (!chapelOut.empty()) { buildAll(a.w, city); return chapel::bakeInside(chapelOut); }      // the light in St Paul's
    if (insideLight == "sizes") return inside::sizes(); if (!insideLight.empty()) return inside::bakeOne(insideLight, assetPath("assets/inside"));      // the light of an interior: assets/inside/NAME.pak and .plan (inside_bake.cpp)
    if (!navOut.empty()) { buildAll(a.w, city); a.me.build(a.w); Nav n; navBake(a.w, a.me, n); return n.save(navOut) ? 0 : 1; }      // where people walk (nav.cpp)
    if (!crowdOut.empty()) { buildAll(a.w, city); a.me.build(a.w); gPeople.build(a.w, a.me.col); return crowdTest(crowdOut, a.w); }
    if (!clips.empty()) { buildAll(a.w, city); return clipTest(a.w, clips); }
    if (robotCsv != "?") { buildAll(a.w, city); return robotTest(a, robotCsv); }
    if (!listen.empty()) { fetch(); return soundListen(a.w, listen, listenTo); }
    if (getenv("PICSPOTS")) { void checkPictures(const World&); buildAll(a.w, city); checkPictures(a.w); return 0; }
    if (getenv("ONLINETEST")) return onlineTest();      // needs no world
    if (getenv("GESTURETEST")) return gesture::test(); if (getenv("USETEST")) return use::test(); if (getenv("PLACETEST")) { static World none; inside::open(none); return placeTest(); }      // neither do these
    if (getenv("TREEBEDS")) { buildAll(a.w, city); checkTreeBeds(a.w); return 0; }
    if (!walkFile.empty() && !insideOf.empty()) { gHeadless = true; a.me.build(a.w); std::istringstream f(readText(walkFile)); int bad = 0, n = 0; for (std::string l; std::getline(f, l);) if (l.rfind("route ", 0) == 0) bad += route(a, l), n++; printf("%d of %d ways\n", n - bad, n); return bad; }      // --insidewalk NAME FILE: only the interior, without the campus
    if (!walkFile.empty()) { fetch(); if (load::table) load::done(); return walkFile == "doors" ? doorTest(a) : walkTest(a, walkFile); }
    if (!bakeId.empty()) { World w; if (bakeId.compare(0, 3, "sky")) buildAll(w, 1e9f); return bake(w, bakeId); }
    if (!glfwInit()) { fprintf(stderr, "could not start the window system\n"); return 1; }
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 4); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 1); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, 1);
    glfwWindowHint(GLFW_DEPTH_BITS, 0); glfwWindowHint(GLFW_STENCIL_BITS, 0);      // the window only receives the finished picture
    if (!zfight.empty() && W == 1600) W = 640, H = 360; const bool walk = cookTo.empty() && shotList.empty() && zfight.empty() && filmList.empty() && shimmerList.empty() && !speed;      // the window in which one walks: it opens with a picture (load.cpp)
    glfwWindowHint(GLFW_VISIBLE, cookTo.empty() && shotList.empty() && zfight.empty() && filmList.empty() && shimmerList.empty() && !walk); GLFWmonitor* mon = full ? glfwGetPrimaryMonitor() : nullptr; if (mon) { auto* m = glfwGetVideoMode(mon); W = m->width; H = m->height; } a.win = glfwCreateWindow(W, H, "Morningside   (speed test: start it with --bench)", mon, nullptr); if (!a.win) { fprintf(stderr, "no OpenGL 4.1 context\n"); return 1; }
    glfwMakeContextCurrent(a.win);
    if (!glLoad((void* (*)(const char*))glfwGetProcAddress)) return 1; sumsBegin(); glfwSwapInterval(1); if (walk) load::screen(a.win, penText);
    gCan.shares = getenv("SHARES") != nullptr;
    { const char* v = (const char*)glGetString(GL_VENDOR); if (v && strstr(v, "Apple")) { setSwitch("twin", 1); setSwitch("blockers", 1); setSwitch("runs", 1); setSwitch("strips", 1); setSwitch("farshade", 1); if (!getenv("EARLY")) a.r.early = 0; } }      // measured on an M5 on 25 December, mean of 14 places at 29.8 ms: blockers -.7, wedge (on everywhere) -.8, strips -.4, farshade -.4 ms, the pictures the same; the depth laid down first costs .2 ms since each class of materials has its own program
    if (const char* e = getenv("OFF")) { std::istringstream in(e); for (std::string n; std::getline(in, n, ',');) if (!setSwitch(n.c_str(), 0)) fprintf(stderr, "no switch %s\n", n.c_str()); }      // OFF=wedge,strips: without these ways of saving work (switches.h); ON= likewise
    if (const char* e = getenv("ON")) { std::istringstream in(e); for (std::string n; std::getline(in, n, ',');) if (!setSwitch(n.c_str(), 1)) fprintf(stderr, "no switch %s\n", n.c_str()); } shadowsOf(a.r);      // before the first program is made: each knows how large the shadow maps are
    if (walk && cooked.empty()) warmBegin(a.r, a.win); const bool slim = !getenv("NOWELD") && cooked.empty() && (sw(SW_SLIM) || speed || !shotList.empty()); a.r.weld(slim);      // NOWELD=1: a gigabyte and a half less for pictures
    a.r.texSize = tex; a.r.scale = a.r.ask = scale; if (!insideOf.empty() && !inside::prepare(a.w, insideOf)) return 1; const bool found = insideOf.empty() && kept::begin(std::to_string(city), cooked.empty() && gStage.empty() && !gNoCaps && zfight.empty() /* asks who made what, while it is made */ && (keep > 0 || (keep && walk))) && kept::early(); const auto make = [&] { if (!insideOf.empty()) return; if (!kept::world(a.w)) { buildAll(a.w, city, false); kept::keepWorld(a.w); } load::Step now("Opening the doors"); inside::open(a.w); }; /* the interiors keep things of their own beside the world, so they are opened at every start */ a.r.gently = walk;
    if (!cooked.empty()) { const double t = nowSeconds(); if (!cookRead(a.w, a.me, a.r, cooked, !cookTo.empty())) return 1; fprintf(stderr, "cooked world read in %.1fs\n", nowSeconds() - t); } else if (found) load::beside([&] { load::Step now("Fetching the world of last time"); make(); }, [&] { warmWait(); a.r.stuffs(); }); else load::away(make);
    rss("world built"); if (getenv("TRUTH")) { std::vector<vec2> at; std::istringstream f(readText(shotList)); for (std::string l; std::getline(f, l);) { vec2 q; if (l[0] != '#' && sscanf(l.c_str(), "%*s %*s %f %f", &q.x, &q.y) == 2) at.push_back(q); } truthInit(a.w, at); }      // before the renderer sorts the props into cells of its own
    if (!zfight.empty() && !zfightGeometry(a.w, zfight)) return 0;
    if (!shotList.empty()) { const std::string l = "\n" + readText(shotList); folks |= l.find("\npeople f") != std::string::npos; }      // "people few" or "people filmed" in the list
    if (!cooked.empty()) { if (folks) gPeople.build(a.w, a.me.col); else if (shotList.empty() && !speed) gPeople.prepare(a.w, a.me.col); } else { if (!shimmerList.empty()) shimmerKeep(a.w); if ((shotList.empty() && shimmerList.empty() && !speed && zfight.empty()) || (!shotList.empty() && (readText(shotList).find("act ") != std::string::npos || readText(shotList).find("\nroute ") != std::string::npos || readText(shotList).find("birds on") != std::string::npos)) || folks) { load::away([&] { load::Step now("Making walls solid"); a.me.build(a.w); }); rss("collision"); if (!silent && shotList.empty()) { load::Step now("Listening to the street"); soundStart(a.w, a.me.col); } if (folks) gPeople.build(a.w, a.me.col); else if (shotList.empty()) gPeople.prepare(a.w, a.me.col); birdsBuild(a.w, a.me.col); }      // needs the meshes, which init() gives away
    a.r.init(a.w); kept::end(); }
    if (!cookTo.empty()) return cookWrite(a.w, a.me, a.r, cookTo, cookTiers);
    if (!zfight.empty()) { a.r.resize(W, H, scale > 0 ? scale : 1); return zfightPictures(a.r, a.w); }
    if (!shotList.empty()) { dropPlans(a.w); rss("ready"); a.r.resize(W, H, scale > 0 ? scale : tierNow() < 2 ? 0.f : 1.f); if (const char* e = getenv("MISSING")) return seeWalk(a.r, a.me, e); if (!glWell("the start")) return 3; const int c = shots(a, shotList, shotDir, W, H, frames); sumsEnd(); return c;      /* 3: not enough graphics memory, or a wholly black picture */ }
    if (!shimmerList.empty()) { dropPlans(a.w); a.r.resize(W, H, scale > 0 ? scale : 1); return shimmer(a.r, a.w, shimmerList, shotDir, W, H); }
    if (!filmList.empty()) { dropPlans(a.w); a.r.resize(W, H, scale > 0 ? scale : tierNow() < 2 ? 0.f : 1.f); const int c = film(a, filmList, shotDir, W, H); soundStop(); return c; }
    if (speed) { dropPlans(a.w); int fw, fh; glfwGetFramebufferSize(a.win, &fw, &fh); a.r.resize(fw, fh, scale); a.r.setPreset(0); return bench(a.r, a.w, a.win); }
    { load::Step now("Opening the gate"); warmWait(); enter(a, preset, scale); load::pump(); tick(); } load::done(); a.last = glfwGetTime(); glfwSwapInterval(a.vsync); while (!glfwWindowShouldClose(a.win)) tick(); panel::save();
    warmEnd(); soundStop(); glfwTerminate(); return 0;
}
#endif
