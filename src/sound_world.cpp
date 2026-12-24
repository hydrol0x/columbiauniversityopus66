// What sounds where on Morningside Heights, and when: avenues, trains, bells, beasts, weather, water, the walker's own feet; and how it reaches the ear: distance, air, walls, head, courts.
// All strengths are sound pressure levels as a meter would show them, dB(A). 86 of them make a full sine; the ear gets used to noise, so a loud street is turned down a little and a quiet night up.
#include "sound.h"
#include "bvh.h"
#include "player.h"
#include "roads.h"
#include "seasons.h"
#include "sound_mixer.h"
#include "sound_steps.h"
#include "sound_birds.h"
#include <ctime>
#include "panel.h"
#include "traffic.h"
#include <sstream>
namespace {
constexpr float FULL = 86, SHOT = -20, LOOP = -26;      // the levels to which tools/cook_sound.py brings every sound
float hush = 1; float row[SND_ROWS] = {.7f, .7f, .7f, 0};
float gainOf(float db) { return std::pow(10.f, db / 20); }
float lg(float x) { return 10 * std::log10(std::max(x, 1e-6f)); }
float fall(float hour, float a, float b, float soft = .5f) { const float h = hour < a - 12 ? hour + 24 : hour; return smoothstep(a - soft, a + soft, h) * (1 - smoothstep(b - soft, b + soft, h)); }      // 1 between two hours
float season(float day, float a, float b, float soft = 8) { if (b < a) return std::max(smoothstep(a - soft, a + soft, day), 1 - smoothstep(b - soft, b + soft, day)); return smoothstep(a - soft, a + soft, day) * (1 - smoothstep(b - soft, b + soft, day)); }

struct Air { float rain = 0, snow = 0, cover = 0, wet = 0, wind = 2, mean = 2, blow = .4f; int bolts = 0; float boltDist = 0, boltDir = 0; };
Air forced; bool force = false;      // --listen brings its own weather
bool offline = false;
Air airNow(const Moment& m, double t) {      // the wind and what falls are those of the picture (fall.cpp); --listen has no picture and lets the same gusts pass by itself
    if (!offline) { const WeatherNow& n = weatherNow(); Air q; q.rain = n.rain; q.snow = n.snow; q.cover = n.cover; q.wet = n.wet; q.wind = n.wind; q.mean = n.mean; q.blow = n.blow; q.bolts = n.bolts; q.boltDist = n.boltDist; q.boltDir = n.boltDir; return q; }
    Air q; if (force) q = forced; else { static const float W[6] = {2.4f, 2.f, 3.2f, 4.f, 2.f, 2.2f}; q.mean = W[std::max(0, std::min(5, m.weather))]; q.wet = m.weather == W_WET ? 1.f : 0.f; }
    const float u = float(std::fmod(t, 7200.)), gu = .5f * std::sin(u * .31f + 1.7f * std::sin(u * .113f)) + .32f * std::sin(u * .83f + 2 * std::sin(u * .21f)) + .18f * std::sin(u * 2.1f + std::sin(u * .57f)); q.wind = std::max(0.f, q.mean * (1 + mixf(.3f, .6f, smoothstep(2, 8.5f, q.mean)) * gu)); return q;
}

struct Way { std::string name; std::vector<vec2> p; float spl; int kind; };      // kind 2 avenue with buses, 1 street, 3 the parkway. spl: 10 m from its middle, by day
enum Kind { FOUNTAIN, POOL, PLANT, VENT, LEAVES, CICADA, KATYDID, CRICKET, INSECTS, SPARROWS, STARLINGS, COO, MURMUR, WATER, KINDS };
struct Site { vec3 p; uint8_t kind; float spl, size; float seed; };      // size: nearer than this it grows no louder
struct Near { const Way* w; vec2 c, d; float e, z; };
struct Occ { float o = 0, to = 0; };
struct Want { uint32_t key; int clip; vec3 p; float spl; float size; bool diffuse; float cut; float rate; };      // a sound that goes on. spl: a metre away; diffuse, or size below 0: at the ear
struct Held { uint32_t key; int v; Occ occ; bool seen; int clip; float db; double again; };      // db: at the ear, for the list
struct Shot { int v; vec3 p, vel; float spl, t, len, in, out; Occ occ; float cut; bool amb; int bird = -1 /* goes with this one */; };
struct Later { double t; std::string fam; vec3 p; float spl, rate; int pick; };
struct Singer { const char* fam; vec3 p; float spl, gap, next, left; int last; };

struct Sound {
    const Bvh* walls = nullptr; World* w = nullptr; std::vector<Way> ways; std::vector<Site> sites; std::vector<vec4> trees; std::vector<vec3> poles; std::vector<int> nearTrees, nearSites; std::vector<Near> nearWays; double waysAt = -9; vec2 nearAt{1e9f, 1e9f};
    std::thread loader; std::atomic<bool> open{false}, quit{false}; bool started = false, threaded = false; std::string log; bool logging = false;
    double now = 0, clock = -1; float lastHour = -1, lastDay = -1; Rng g{77}; vec3 ear; float yaw = 0; vec3 F, R; const Walker* s = nullptr; Air a; Moment m; float adapt = 0, amb = 50, master = -1, puff = 0 /* 0 between two gusts .. 1 in the middle of one */;
    std::vector<Held> held; std::vector<Shot> shots; std::vector<Later> later; std::vector<Singer> singers; std::unordered_map<int, BirdTalk> talk; std::vector<BirdNow> testBirds; double wings[BIRD_KINDS] = {}; size_t turn = 0; std::map<std::string, int> lastPick;
    static constexpr int ND = 16; float dist[ND] = {}; int hitMat[ND] = {}; float up[4] = {99, 99, 99, 99}; int probe = 0; float cover = 0, shut = 0, rtNow = .4f, wetNow = 0; double roomAt = 0; bool probed = false;      // the walls around, ray by ray
    uint32_t feet = 0, jumps = 0, lands = 0; bool any = false; int bolts = 0; bool anyBolt = false; vec3 was; float light = 1; bool settled = false; float often = 1, frameDt = .016f;

    void note(const char* what, float spl, vec3 p) { if (!logging) return; char b[200]; const vec2 d{p.x - ear.x, p.y - ear.y}; snprintf(b, sizeof b, "%8.2f  %-14s %5.1f dB  %6.1f m  at (%.0f, %.0f, %.0f)\n", now, what, spl, length(d), p.x, p.y, p.z); log += b; }
    int pick(const std::string& fam) { auto& f = mixer().bank.of(fam); if (f.empty()) return -1; auto it = lastPick.find(fam); int k = g.i(int(f.size())); if (it != lastPick.end() && f.size() > 1) { const int l1 = it->second & 255, l2 = it->second >> 8; for (int q = 0; q < 6 && (k == l1 || (f.size() > 3 && k == l2)); q++) k = g.i(int(f.size())); lastPick[fam] = k | (l1 << 8); } else lastPick[fam] = k | (255 << 8); return f[size_t(k)]; }
    float amp(int clip, float spl) const { const Clip& c = mixer().bank.clips[size_t(clip)]; return gainOf(spl + adapt - FULL - (c.loop ? LOOP : SHOT) + c.add); }
    // how a sound at p with so many decibels at the ear arrives: which ear first, which duller, how much of it is the place's answer
    Ears hear(vec3 p, float g0, float o, float cut, bool diffuse) const {
        Ears e; vec3 d = p - ear; const float r = std::max(.3f, length(d)); d = d * (1 / r); const float x = clampf(dot(d, R), -1, 1), y = dot(d, F), side = std::fabs(x), th = std::asin(side), late = .0875f / 343 * (th + side), back = clampf(-y, 0, 1);
        const float air = diffuse ? 20000 : clampf(11000 * std::pow(30 / std::max(r, 1.f), .62f), 260, 20000); float c = std::min(std::min(air, cut), 20000.f) * mixf(1, .62f, back); c = c * std::pow(700 / std::max(c, 700.f), o); g0 *= gainOf(-8 * o);
        const float shade = std::pow(side, .8f); (x > 0 ? e.dl : e.dr) = late; const float gn = g0 * gainOf(1.3f * side - .7f * back), gf = g0 * gainOf(-4.2f * shade - .7f * back), cf = std::min(c, mixf(20000, 2600, shade)); e.gl = x > 0 ? gf : gn; e.gr = x > 0 ? gn : gf; e.cl = x > 0 ? cf : c; e.cr = x > 0 ? c : cf;
        e.send = diffuse ? 0 : g0 * gainOf(4 * o) * clampf(.25f + r / 70, .25f, 1.6f); return e;
    }
    float blocked(vec3 p) const { vec3 d = p - ear; const float r = length(d); if (r < 1.5f) return 0; return walls->occluded(ear, d * (1 / r), r - .8f) ? 1.f : 0.f; }

    // ---- the places ----------------------------------------------------------------------------------------------------------------------------
    void collect(World& W) {
        std::map<std::string, std::vector<const Rd*>> by; auto rd = roads(W); for (auto& r : rd) {
            const std::string& n = r.name; const bool big = n == "Broadway" || n == "Amsterdam Avenue" || n == "West 125th Street"; float spl = big ? 69.f : r.cls == "primary" ? 67.f : r.cls == "secondary" ? (n == "Riverside Drive" ? 62.f : 66.f) : r.cls == "tertiary" ? 60.f : 53.f; int kind = big || r.cls == "primary" || r.cls == "secondary" ? 2 : 1; if (n == "Riverside Drive") kind = 1;
            if (n.empty()) continue; ways.push_back({n, r.p, spl, kind}); }
        ways.push_back({"Parkway", {{-560, 2400}, {-563, 650}, {-492, 386}, {-528, 214}, {-530, 13}, {-520, -162}, {-515, -338}, {-518, -513}, {-524, -700}, {-540, -2400}}, 74, 3});
        for (auto& t : W.trees) trees.push_back({t.p.x, t.p.y, t.p.z, t.dbh}); auto site = [&](vec3 p, Kind k, float spl, float size) { sites.push_back({p, uint8_t(k), spl, size, hashf(int(p.x * 7), int(p.y * 7) + k)}); };
        for (float x : {-23.55f, 22.60f}) site({x, -71, W.groundZ(x, -71) + 2.6f}, FOUNTAIN, 64, 1.6f); site({163.8f, -510, 34}, POOL, 70, 3);
        for (vec4 p : {vec4{94, 189, 89, 90}, vec4{62, 150, 78, 86}, vec4{-63, 191, 84, 84}, vec4{97, 87, 74, 82}, vec4{57, 242, 70, 85}, vec4{-109, 118, 81, 86}, vec4{-109, 32, 71, 80}}) site({p.x, p.y, p.z}, PLANT, p.w, 3);      // roofs of Mudd, Fairchild, Pupin, Schermerhorn, Teachers, Chandler, Mathematics
        for (size_t k = 0; k < W.protos.size(); k++) { const std::string& n = W.protos[k].name; if (n != "ac_unit_roof" && n != "chd_stack") continue; for (auto& i : W.inst[k]) if (std::fabs(i.p.x) < 640 && std::fabs(i.p.y) < 760 && hashf(int(i.p.x), int(i.p.y)) < .35f) site(i.p + vec3{0, 0, 1}, VENT, 70, 1.5f); }
        // trees in squares of 22 m rustle together; every so many of them has its insects and birds, always the same ones
        std::map<std::pair<int, int>, vec4> cell; for (auto& t : trees) { auto& c = cell[{int(std::floor(t.x / 22)), int(std::floor(t.y / 22))}]; const float k = clampf(t.w / .4f, .3f, 2.5f); c = {c.x + t.x * k, c.y + t.y * k, c.z + (t.z + 5 + 8 * std::min(t.w, .8f)) * k, c.w + k}; }
        for (auto& c : cell) { const vec4 q = c.second; site({q.x / q.w, q.y / q.w, q.z / q.w}, LEAVES, 61 + lg(q.w), 7); }
        for (auto& t : trees) { const vec3 top{t.x, t.y, t.z + 4 + 10 * std::min(t.w, .9f)}; const float h = hashf(int(t.x * 3), int(t.y * 3)); if (h < .10f && t.w > .25f) site(top, CICADA, 86, 1.5f); else if (h < .24f) site(top, KATYDID, 74, 1.5f); else if (h > .985f) site({t.x, t.y, t.z + 3}, SPARROWS, 65, 2); else if (h > .977f && t.w > .3f) site(top, STARLINGS, 78, 3); }
        for (const char* n : {"lawn", "mulch", "ivy"}) { auto it = W.ground.find(n); if (it == W.ground.end()) continue; float area = 0; int k = 0; for (auto& t : it->second) { area += length(cross(t.b - t.a, t.c - t.a)) * .5f; if (area > 260) { area = 0; const vec3 c = (t.a + t.b + t.c) * (1 / 3.f); const bool one = ++k % 4 != 0; site(c + vec3{0, 0, .1f}, one ? CRICKET : INSECTS, one ? 62.f : 66.f, one ? .5f : 6.f); } } }
        for (vec3 p : {vec3{-32, -22, 58}, vec3{34, -20, 58}, vec3{0, -186, 60}, vec3{-60, -30, 56}, vec3{104, -4, 58}, vec3{-146, -20, 60}}) site(p, COO, 63, 1);      // ledges: Low, Butler, Dodge, Philosophy, Barnard
        for (vec4 p : {vec4{2, -44, 0, 66}, vec4{-30, -104, 0, 63}, vec4{45, -104, 0, 63}, vec4{0, -172, 0, 64}, vec4{-60, -224, 0, 62}, vec4{-148, -112, 0, 66}, vec4{130, -104, 0, 63}, vec4{60, 44, 0, 60}, vec4{-190, -20, 0, 61}, vec4{-150, -190, 0, 65}, vec4{134, -300, 0, 63}}) site({p.x, p.y, W.groundZ(p.x, p.y) + 1.6f}, MURMUR, p.w, 9);
        for (float y = -660; y < 700; y += 60) site({-562, y, 1}, WATER, 58, 5);
        poles = {{-41.5f, -46.3f, 0}, {41.5f, -46.4f, 0}}; for (auto& p : poles) p.z = W.groundZ(p.x, p.y);
    }
    float traffic() const { const float h = m.hour; return h < 3 ? mixf(-6, -11, h / 3) : h < 5 ? -11 : h < 8 ? mixf(-11, 0, (h - 5) / 3) : h < 19 ? 0 : h < 24 ? mixf(0, -6, (h - 19) / 5) : -6; }      // decibels; as loud as at noon from eight to seven
    void around() {      // what is near, looked for again after every fifteen metres
        if (length(vec2{ear.x, ear.y} - nearAt) < 15) return; nearAt = {ear.x, ear.y}; nearTrees.clear(); nearSites.clear();
        for (size_t i = 0; i < trees.size(); i++) { const float d = length(vec2{trees[i].x - ear.x, trees[i].y - ear.y}); if (d < 130) nearTrees.push_back(int(i)); }
        static const float reach[KINDS] = {130, 130, 260, 90, 75, 170, 110, 60, 80, 70, 120, 60, 90, 160}; for (size_t i = 0; i < sites.size(); i++) if (length(sites[i].p - ear) < reach[sites[i].kind] + 15) nearSites.push_back(int(i));
    }
    void streets() {      // the nearest point of every street within hearing, a few times a second
        if (now - waysAt < .25) return; waysAt = now; nearWays.clear(); const vec2 q{ear.x, ear.y}; for (auto& w2 : ways) { vec2 d{1, 0}; const vec2 c = closest(w2.p, q, d); const float e = length(c - q); if (e > 420) continue; Near* o = nullptr; for (auto& n : nearWays) if (n.w->name == w2.name) o = &n; if (!o) { nearWays.push_back({&w2, c, d, e, 0}); continue; } if (e < o->e) *o = {&w2, c, d, e, 0}; }
        for (auto& n : nearWays) n.z = w->streetZ(n.c.x, n.c.y) + 1.4f; std::sort(nearWays.begin(), nearWays.end(), [](const Near& x, const Near& y) { return x.e < y.e; });
    }
    bool paved(const std::string& n, vec2 q) const { vec2 d; for (auto& w2 : ways) if (w2.name == n && length(closest(w2.p, q, d) - q) < 7) return true; return false; }
    float leafOn() const { return foliageOn(leafKind("London planetree"), m.day, .5f).leaf; }

    // ---- sounds that go on ----------------------------------------------------------------------------------------------------------------------
    static vec2 closest(const std::vector<vec2>& p, vec2 q, vec2& dir) { float best = 1e9f; vec2 r = p[0]; for (size_t i = 0; i + 1 < p.size(); i++) { const vec2 d = p[i + 1] - p[i]; const float t = clampf(dot(q - p[i], d) / std::max(dot(d, d), .01f), 0, 1); const vec2 c = p[i] + d * t; const float e = length(q - c); if (e < best) { best = e; r = c; dir = normalize(d); } } return r; }
    static vec2 along(const std::vector<Way>& W, const std::string& n, vec2 q) { float best = 1e9f; vec2 r = q, d; for (auto& w : W) if (w.name == n) { const vec2 c = closest(w.p, q, d); if (length(c - q) < best) { best = length(c - q); r = c; } } return r; }
    void wants(std::vector<Want>& o) {
        auto& B = mixer().bank; auto one = [&](const char* f, int k = 0) { auto& v = B.of(f); return v.empty() ? -1 : v[size_t(k) % v.size()]; }; auto add = [&](uint32_t key, int clip, vec3 p, float spl, float size, bool diff, float cut = 20000, float rate = 1) { if (clip >= 0 && B.ready(clip)) o.push_back({key, clip, p, spl, size, diff, cut, rate}); };
        const vec2 q{ear.x, ear.y}; const float T = traffic(), damp = -3.5f * a.cover, lower = -7 * cover, height = clampf((ear.z - 45) / 60, 0, 1), leaf = leafOn();
        // the hum of a city of eight million: a dark breath at the edge of hearing that comes and goes, no hiss; what one notices are single cars, voices, birds
        const float gale = std::max(puff, .3f * smoothstep(6, 11, a.mean)); auto swell = [&](float seed, float a1) { return a1 * (fbm2(float(std::fmod(now, 36000.)) * .045f, seed, 3) - .5f) * 2; };
        for (int k = 0; k < 4; k++) { const float an = .7f + k * PI / 2; add(uint32_t(100 + k), one("bed_hum"), ear + vec3{std::cos(an), std::sin(an), 0} * 300, 28.f + .55f * T + damp + lower - 4 * shut + 3 * height + swell(3.1f + 7.7f * k, 9), 1, true, mixf(900, 550, std::max(shut, cover))); }
        // streets: the nearest point of each, for the avenues also a stretch to both sides; lights hold and release the cars
        for (auto& r : nearWays) { const uint32_t key = 1000 + 8 * uint32_t(std::hash<std::string>()(r.w->name) % 100000); const float d = std::max(r.e, 22.f), far = smoothstep(30, 100, r.e), ph = hashf(int(key), 3) * 90, wave = 2.4f * std::sin(2 * PI * (float(std::fmod(now, 90.)) + ph) / 90) + 5 * (fbm2(float(now) * .14f, ph, 2) - .5f), l = r.w->spl + (r.w->kind == 1 ? 1.4f : 1.f) * T + damp + lower - 10 * std::log10(d / 10) - .012f * d + (r.w->kind == 3 ? 0 : wave) - far * 17 + far * swell(ph, 9);      // beside an avenue its whole noise, from the campus a dark murmur behind the houses
            if (l < 22) continue; const bool three = r.w->kind == 2 && r.e < 160; const int cl = r.w->kind == 3 ? one("bed_fast") : one("bed_street"); auto put = [&](int k, vec2 c, float x) { const vec3 p{c.x, c.y, r.z}; add(key + uint32_t(k), cl, p, l + x, -1, false, mixf(r.w->kind == 1 ? 6000.f : 20000.f, 1000, std::sqrt(far)), 1 + .03f * float(k - 1)); if (k == 0 && a.wet > .05f) add(key + 4, one("bed_wet"), p, l - 1 + 6 * (a.wet - 1), -1, false, mixf(20000, 1600, far)); };
            put(0, r.c, (three ? -4.f : 0.f) - (r.e < 70 ? 5 * driving : 0.f)); if (three) { const float s2 = 24 + .8f * r.e; put(1, r.c + r.d * s2, -5); put(2, r.c - r.d * s2, -5); } }
        cars(add, one);
        // things with a place of their own
        const float warm = season(m.day, 135, 288, 15), dayl = smoothstep(-.05f, .12f, light), hot = season(m.day, 190, 252, 10), late = season(m.day, 208, 276, 10), calm = 1 - smoothstep(5, 11, a.wind), dry = 1 - smoothstep(.2f, 2, a.rain), nite = 1 - smoothstep(-.12f, .02f, light);
        for (int i : nearSites) { const Site& s = sites[size_t(i)]; float l = -99; int c = -1; float cut = 20000, rate = 1 + .05f * (s.seed - .5f); const uint32_t key = 2000000 + uint32_t(i); auto on = [&](const char* f, float share, int k = 0) { if (share > .003f) { c = one(f, k); l = s.spl + lg(share); } };
            switch (s.kind) {
            case FOUNTAIN: if (yearAt(m.day).y > .5f) /* as fountainsRun() in fountains.h: drained in winter */ { on("fountain", 1); rate = 1.14f; /* small drops */ add(key + 1000000, one("trickle"), s.p - vec3{0, 0, 1.6f}, s.spl - 11, s.size, false); /* single threads into the lower basin */ } break; case POOL: on("fountain", season(m.day, 110, 300)); rate = .9f; break;
            case PLANT: on("plant", mixf(.05f, .22f, warm)); rate = .85f + .2f * s.seed; cut = 1100; break; case VENT: on("plant", mixf(.05f, .4f, warm) * (.4f + .6f * s.seed), 1); cut = 2200; break;
            case LEAVES: { const float v = std::max(a.wind, .3f), gust = 28 * std::log10(v / 6) + 1.5f * lg(gale * smoothstep(2.6f, 6, v)); if (leaf > .04f) { if (gust > -30) { on("leaves", leaf); l += gust - 3; } add(key + 1000000, one("rain_leaves"), s.p, s.spl - 6 + lg(leaf) + 11 * std::log10(std::max(a.rain, 1e-3f) / 5), s.size, false); } const float bare = 1 - leaf * .85f; if (gust > -30) add(key + 2000000, one("wind_twigs"), s.p, s.spl - 15 + lg(bare) + 1.1f * gust, s.size, false, 500 + 110 * v, .8f + .03f * v); rate *= .95f + .012f * v; break; }      // they rustle while a gust goes through, and are still before and after
            case CICADA: { const float per = 38 + 30 * s.seed, u = std::fmod(float(std::fmod(now, 36000.)) + s.seed * per, per) / per; on("cicada", hot * dayl * dry * smoothstep(.0f, .12f, u) * (1 - smoothstep(.35f, .5f, u)) * smoothstep(8.5f, 11, m.hour)); break; }
            case KATYDID: on("katydid", late * nite * dry * calm); break; case CRICKET: on("cricket", late * nite * dry * (s.seed < .6f ? 1.f : 0.f), int(s.seed * 97)); rate = .92f + .16f * s.seed; break; case INSECTS: on("crickets", late * std::max(nite, .12f) * dry); break;
            case SPARROWS: if (BIRD_CALLS && flock().empty()) on("sparrows", smoothstep(14, 30, length(s.p - ear)) * dayl * dry * (light < .25f ? 1.f : std::fmod(float(std::fmod(now, 36000.)) + s.seed * 300, 150.f) < 60 ? .5f : 0.f)); break; case STARLINGS: if (BIRD_CALLS && flock().empty()) on("starlings", smoothstep(14, 30, length(s.p - ear)) * dry * season(m.day, 270, 60, 15) * smoothstep(-.12f, -.02f, light) * (1 - smoothstep(.06f, .2f, light)) * (m.hour > 12 ? 1.f : .4f)); break;
            case COO: if (BIRD_CALLS && flock().empty()) on("coo", dayl * dry * (std::fmod(float(std::fmod(now, 36000.)) + s.seed * 200, 95.f) < 30 ? 1.f : 0.f)); break;
            case MURMUR: { const float r = length(s.p - ear); on("murmur", fall(m.hour, 8, 22.5f, 1.5f) * (1 - .85f * smoothstep(.2f, 4, a.rain)) * mixf(.4f, 1, warm) * smoothstep(13, 28, r) * smoothstep(.40f, .62f, fbm2(float(std::fmod(now, 36000.)) * .12f, s.seed * 90, 3)) * 2.5f); cut = 2600; break; }      // nobody is to be seen, so it thins out where one comes near
            case WATER: on("trickle", .3f + .05f * a.mean); rate = .7f; cut = 2600; break; }
            if (c >= 0) add(key, c, s.p, l, s.size, false, cut, rate); }
        // rain: a curtain on three sides, its drops on the stones close by; the roof keeps it off
        if (a.rain > .05f) { const float l = 47 + 14 * std::log10(a.rain / 2.5f), hv = smoothstep(4, 16, a.rain), roof = -9 * cover; for (int k = 0; k < 3; k++) { const float an = .3f + k * 2 * PI / 3; const vec3 p = ear + vec3{std::cos(an), std::sin(an), -.15f} * 12; if (hv < .98f) add(uint32_t(200 + k), one("rain_light"), p, l - 5 + lg(1 - hv), 1, true, mixf(14000, 2600, cover)); if (hv > .02f) add(uint32_t(210 + k), one("rain_heavy"), p, l - 5 + lg(hv), 1, true, mixf(16000, 3000, cover)); }
            if (a.wet > .4f) add(220, one("rain_puddle"), ear + vec3{2.5f, 1.5f, -1.6f}, l - 7 + roof, 1, true, mixf(16000, 3000, cover)); }
        if (a.wet > .3f && a.snow <= 0) { int k = 0; for (int i = 1; i < ND; i++) if (dist[i] < dist[k]) k = i; if (dist[k] < 14) { const float an = 2 * PI * k / ND; add(230, one("drip"), ear + vec3{std::cos(an), std::sin(an), -.2f} * dist[k], 52 * 1.f + 8 * (a.wet - 1) + (a.rain > .05f ? 4.f : 0.f), 1, false); } }
        // the wind at one's own ear, also that of running
        { const float own = std::max(0.f, length(s->vel) - 5) * .7f, open_ = (1 - .5f * shut) * (1 - .6f * cover) * (1 + .8f * height), u = std::max(a.wind * open_, own); if (u > 3.2f && (gale > .02f || own > 0)) {      // nothing in calm air or from walking; a low, moving buffet while a strong gust passes
            const vec3 v = vec3{std::cos(a.blow), std::sin(a.blow), 0} * a.wind - s->vel, from = normalize(v) * -1, side = from + R * (.5f * std::copysign(1.f, dot(from, R))); const float k = std::max(a.wind * open_ > 3.2f ? gale : 0.f, std::min(1.f, own)), l = 28 + 55 * std::log10(u / 4) + 2 * lg(k) + swell(61, 4), c = 150 + 14 * u + 170 * k * fbm2(float(now) * .9f, 5.5f, 2) * 2;
            add(240, one("wind_ear"), ear + side * 2, l, 1, true, c); add(241, one("wind_ear"), ear - side * 2, l - 4, 1, true, c * .8f, .9f); } }
    }
    std::unordered_map<int, int> carDoors; std::unordered_map<int, float> carV; float driving = 0;      // doors and speeds as they were; how much of the street is played car by car
    template <class A, class O> void cars(A add, O one) {
        const auto& C = movingCars(); struct N { float d; size_t i; }; std::vector<N> n; const float dt = std::max(frameDt, .001f);
        for (size_t i = 0; i < C.size(); i++) { const Moving& c = C[i]; const float d = length(c.p - ear); if (d > 110) continue; const vec3 door = c.p + vec3{c.d.y * c.hw, -c.d.x * c.hw, .9f} + vec3{c.d.x, c.d.y, 0} * (c.hl * .6f); n.push_back({d, i}); auto it = carDoors.find(c.id); if (it == carDoors.end()) { carDoors[c.id] = c.doors; carV[c.id] = c.v; continue; }
            if (c.doors != it->second) { it->second = c.doors; if (d < 70) shot("air", door, 80, {}, 0, 0, .3f, g.range(.95f, 1.05f)); } float& was2 = carV[c.id]; if (was2 > .5f && c.v <= .5f && c.hl > 4.5f && d < 80) shot("air", c.p + vec3{0, 0, .6f}, 85, {}, 0, 0, .3f, g.range(.8f, .9f)); was2 = c.v; }      // doors and brakes work with air
        std::sort(n.begin(), n.end(), [](const N& x, const N& y) { return x.d < y.d; }); if (n.size() > 7) n.resize(7); driving += ((n.empty() ? 0.f : 1.f) - driving) * std::min(1.f, dt / 2);
        for (auto& q : n) { const Moving& c = C[q.i]; const float big = c.hl > 3.4f ? 8.f : c.hl > 2.7f ? 2.f : 0.f, v = c.v, dop = 1 / (1 + dot(vec3{c.d.x * v, c.d.y * v, 0}, c.p - ear) / std::max(q.d, 1.f) / 343), gear = v < 5 ? v / 5 : std::fmod(v - 5, 5.f) / 5 * .5f + .5f, pull = clampf(c.a / 1.6f, 0, 1); const uint32_t key = 5000000 + 4 * uint32_t(c.id);
            if (v > .8f) { add(key, one("tyre"), c.p + vec3{0, 0, .3f}, 84 + big * .5f + 32 * std::log10(v / 14), 1.8f, false, 20000, dop * (.75f + .025f * v)); if (a.wet > .1f) add(key + 1, one("bed_wet"), c.p + vec3{0, 0, .3f}, 85 + 5 * a.wet + 34 * std::log10(v / 14), 1.8f, false, 20000, dop); }
            add(key + 2, one("engine"), c.p + vec3{0, 0, .6f}, 63 + big + 9 * std::min(1.f, v / 10) + 7 * pull, 1.6f, false, big > 4 ? 2600.f : 5200.f, dop * (big > 4 ? .55f : .72f) * (1 + .5f * gear + .25f * pull)); }
    }
    void goOn(float dt) { frameDt = dt;
        std::vector<Want> W; wants(W); const float amb0 = gainOf(20 * std::log10(std::max(1e-6f, row[SND_AMBIENCE] / .7f)) * 2);
        for (auto& h : held) h.seen = false; struct Q { float db; size_t i; }; std::vector<Q> q; for (size_t i = 0; i < W.size(); i++) { Want& x = W[i]; if (!x.diffuse && x.size > 0) x.spl -= 20 * std::log10(std::max(length(x.p - ear), x.size)); if (x.spl > std::max(14.f, amb - 24)) q.push_back({x.spl, i}); }
        for (auto& e : q) for (auto& h : held) if (h.key == W[e.i].key) e.db += 3 - 8 * h.occ.o; std::sort(q.begin(), q.end(), [](const Q& x, const Q& y) { return x.db > y.db; }); if (q.size() > 24) q.resize(24); float sum = 1e3f;
        for (auto& e : q) { const Want& x = W[e.i]; Held* h = nullptr; for (auto& k : held) if (k.key == x.key) h = &k; const bool fresh = !h; if (fresh) { held.push_back({x.key, -1, {}, true, x.clip, -60, now + g.range(20, 60)}); h = &held.back(); if (!x.diffuse) h->occ.o = h->occ.to = blocked(x.p); } h->seen = true; h->db = x.spl - 8 * h->occ.o; h->occ.o += (h->occ.to - h->occ.o) * std::min(1.f, dt / .45f);
            sum += std::pow(10.f, (x.spl - 8 * h->occ.o) / 10); Ears E = hear(x.p, amp(x.clip, x.spl) * amb0, x.diffuse ? 0 : h->occ.o, x.cut, x.diffuse); E.rate = x.rate; if (h->v < 0 || !mixer().busy(h->v)) { const Clip& c = mixer().bank.clips[size_t(x.clip)]; h->v = mixer().play(x.clip, E, now < 1.5 ? .4f : 1.5f, hashf(int(x.key), 17) * c.count / 32000.); if (h->v < 0) h->seen = false; } else mixer().set(h->v, E);
            if (now > h->again && h->v >= 0) { h->again = now + g.range(25, 60); const Clip& c = mixer().bank.clips[size_t(x.clip)]; const int nv = c.count > 32000 * 9 ? mixer().play(x.clip, E, 2.5f, g.f() * c.count / 32000.) : -1; if (nv >= 0) { mixer().stop(h->v, 2.5f); h->v = nv; } } }      // goes on from another place of the recording, so that its forty seconds never come round again in the same order
        for (size_t i = 0; i < held.size();) if (!held[i].seen) { if (held[i].v >= 0) mixer().stop(held[i].v, .9f); held[i] = held.back(); held.pop_back(); } else i++;
        if (!held.empty()) { Held& h = held[turn++ % held.size()]; for (auto& x : W) if (x.key == h.key && !x.diffuse) h.occ.to = blocked(x.p); }      // one ray a frame goes round among them
        const float L = lg(sum); amb = now < 2 ? L : amb + (L - amb) * std::min(1.f, dt / 2.5f); adapt = clampf(.42f * (42 - amb), -11, 1);      // the ear gets used to a loud street; a quiet place stays quiet
    }

    // ---- sounds that come and go -------------------------------------------------------------------------------------------------------------
    int shot(const std::string& fam, vec3 p, float spl, vec3 vel = {}, float len = 0, float in = 0, float out = .3f, float rate = 1, float cut = 20000, int which = -1, bool amb_ = true, float o = -1, float wait = 0) {
        auto& f = mixer().bank.of(fam); if (f.empty()) return -1; const int c = which >= 0 ? f[size_t(which) % f.size()] : pick(fam); if (!mixer().bank.ready(c) || shots.size() > 20) return -1; const Clip& k = mixer().bank.clips[size_t(c)]; Shot S{-1, p, vel, spl, 0, k.loop ? len : len > 0 ? len : 1e9f, in, out, {}, cut, amb_}; S.occ.o = S.occ.to = o >= 0 ? o : blocked(p);
        const float r = length(p - ear), l = spl - 20 * std::log10(std::max(r, 1.f)); if (l < 12 || l - 6 * S.occ.o < amb - 21) return -1;      // drowned by what goes on anyway
         Ears e = hear(p, level(S, c), S.occ.o, cut, false); e.rate = rate * doppler(S); S.v = mixer().play(c, e, std::max(in, .002f), k.loop ? g.f() * 5 : -double(wait)); if (S.v < 0) return -1; clipOf[size_t(Mixer::voice(S.v))] = {c, rate}; shots.push_back(S); note(fam.c_str(), l - 8 * S.occ.o, p); return S.v;
    }
    std::pair<int, float> clipOf[Mixer::NV];
    float level(const Shot& S, int c) const { const float v = row[SND_AMBIENCE] / .7f; return amp(c, S.spl - 20 * std::log10(std::max(length(S.p - ear), 1.f)) - (cover > 0 && S.p.z > ear.z + 60 ? 6 * cover : 0)) * v * v; }
    float doppler(const Shot& S) const { const vec3 d = S.p - ear; return 1 / (1 + dot(S.vel, d) / std::max(length(d), 1.f) / 343); }
    void moveShots(float dt) {
        for (size_t i = 0; i < shots.size();) { Shot& S = shots[i]; S.t += dt; if (S.bird >= 0) { for (auto& b : flock()) if (b.id == S.bird) { S.p = b.p; S.vel = b.v; } } else S.p += S.vel * dt; if (!mixer().busy(S.v)) { shots[i] = shots.back(); shots.pop_back(); continue; } if (S.t > S.len - S.out && S.len < 1e8f) { mixer().stop(S.v, S.out); S.len = 2e9f; } S.occ.o += (S.occ.to - S.occ.o) * std::min(1.f, dt / .4f); auto c = clipOf[size_t(Mixer::voice(S.v))]; Ears e = hear(S.p, level(S, c.first), S.occ.o, S.cut, false); e.rate = c.second * doppler(S); mixer().set(S.v, e); i++; }
        if (!shots.empty()) { Shot& S = shots[size_t(now * 60) % shots.size()]; if (S.vel.x != 0 || S.vel.y != 0) S.occ.to = blocked(S.p); }
        for (size_t i = 0; i < later.size();) if (now >= later[i].t) { const Later l = later[i]; later[i] = later.back(); later.pop_back(); shot(l.fam, l.p, l.spl, {}, 0, 0, .3f, l.rate, 20000, l.pick); } else i++;
    }
    bool chance(float perMinute, float dt) { return perMinute > 0 && g.f() < perMinute * often * dt / 60; }
    vec3 treeSpot(float lo, float hi) { for (int k = 0; k < 24 && !nearTrees.empty(); k++) { const vec4 t = trees[size_t(nearTrees[size_t(g.i(int(nearTrees.size())))])]; const float d = length(vec2{t.x - ear.x, t.y - ear.y}); if (d > lo && d < hi) return {t.x + g.range(-2, 2), t.y + g.range(-2, 2), t.z + 3 + g.range(4, 12) * std::min(t.w * 1.4f, 1.f)}; } const float an = g.f() * 2 * PI, d = g.range(lo, hi); return ear + vec3{std::cos(an) * d, std::sin(an) * d, 8}; }
    void vehicle(const Way& w, vec2 q, bool bus) {      // passes at a distance, for none is to be seen moving: never within 35 m of the ear
        if (driving > .3f && w.kind != 3) return; vec2 dir{1, 0}; const vec2 c = closest(w.p, q, dir); const float d = length(c - q); if (g.f() < .5f) dir = dir * -1; const float v = w.kind == 3 ? 24.f : bus ? 7.5f : w.kind == 2 ? 11.f : 8.f, len = bus ? 13.f : g.range(9, 14); vec2 a0; if (d > 35) a0 = c - dir * (v * len / 2) + dir * g.range(-60, 60); else a0 = c + dir * (g.range(0, 60) + std::sqrt(45 * 45 - d * d));
        { const vec2 a1 = a0 + dir * (v * len); if (!paved(w.name, a0) || !paved(w.name, (a0 + a1) * .5f) || !paved(w.name, a1)) return; } const vec3 p{a0.x, a0.y, this->w->streetZ(a0.x, a0.y) + 1}; const vec3 vel{dir.x * v, dir.y * v, 0}; if (bus) shot("bus", p, 91, vel, len, 2.5f, 3); else { shot("tyre", p, w.kind == 3 ? 95.f : w.kind == 2 ? 87.f : 82.f, vel, len, 2.5f, 3, g.range(.9f, 1.15f)); if (g.f() < .5f) shot("engine", p, w.kind == 2 ? 82.f : 80.f, vel, len, 2.5f, 3, g.range(.8f, 1.2f)); } if (a.wet > .3f) shot("bed_wet", p, 84, vel, len, 2.5f, 3); 
    }
    void events(float dt) {
        const vec2 q{ear.x, ear.y}; const float T = std::pow(10.f, traffic() / 10), h = m.hour, dry = 1 - smoothstep(.3f, 3, a.rain), dayl = smoothstep(-.08f, .05f, light), leaf = leafOn(); if (s->flying && ear.z > 400) return;
        { const int N3 = std::min<int>(3, int(nearWays.size())); for (int k = 0; k < N3; k++) if (nearWays[size_t(k)].e < 260) { const Way* best[3]; best[k] = nearWays[size_t(k)].w; const bool av = best[k]->kind == 2; if (chance((av ? 6 : best[k]->kind == 3 ? 5 : .9f) * T, dt)) vehicle(*best[k], q, false); if (av && chance(.45f * T, dt)) vehicle(*best[k], q, true);
              if (av && chance(.35f * T, dt)) { vec2 d; const vec2 c = closest(best[k]->p, q, d); const float o = g.range(45, 130) * (g.f() < .5f ? -1 : 1); shot("air", {c.x + d.x * o, c.y + d.y * o, w->streetZ(c.x, c.y) + .8f}, 88); }
              if (chance((av ? .42f : .05f) * T * (fall(h, 7.5f, 19, 1) * .7f + .3f), dt)) { vec2 d; const vec2 c = closest(best[k]->p, q, d); const float o = g.range(50, 220) * (g.f() < .5f ? -1 : 1); shot("horn", {c.x + d.x * o, c.y + d.y * o, w->streetZ(c.x, c.y) + 1}, g.range(97, 104), {}, 0, 0, .3f, g.range(.93f, 1.06f)); } } }
        if (chance(.16f * (.45f + .55f * T), dt)) { static const char* N[] = {"Broadway", "Amsterdam Avenue", "West 125th Street", "Riverside Drive", "Saint Nicholas Avenue"}; const vec2 c = along(ways, N[g.i(5)], q + vec2{g.range(-300, 300), g.range(-700, 700)}); vec2 d = normalize(vec2{g.range(-.2f, .2f), g.f() < .5f ? -1.f : 1.f}); if (length(c - q) > 180) shot("siren", {c.x, c.y, w->streetZ(c.x, c.y) + 2}, 110, {d.x * 12, d.y * 12, 0}, 0, 1, 3, 1, 2200); }
        // the 1 train: under Broadway to 122nd Street, on its steel over the valley of 125th
        if (chance((h > 1 && h < 5.5f ? .10f : .38f), dt) && std::fabs(q.x + 148) < 700) { const bool down = g.f() < .5f; const float y = clampf(ear.y + (down ? 90 : -90), -1300, 1000), v = down ? -9.f : 9.f; const bool air = ear.y > 260; const float ey = clampf(ear.y, 470, 900) + (down ? 80 : -80); vec2 d; const vec2 c = along(ways, "Broadway", {-148, air ? ey : y}); (void)d;
            if (air) shot("train", {c.x, ey, w->streetZ(c.x, ey) + 14}, 104, {0, v, 0}, 0, 1.5f, 3); else { const float r = std::fabs(c.x - ear.x); const bool below = ear.z < w->streetZ(ear.x, ear.y) - 1; if (r < 110) shot("train", {c.x, y, w->streetZ(c.x, y) - 6}, below ? 92.f : 84.f, {0, v, 0}, 0, 1.5f, 3, .92f, below ? 5000.f : r < 14 ? 420.f : 170.f, -1, true, 0); } }
        if (chance((h > 6 && h < 23.5f ? .22f : .03f), dt)) { const float an = g.f() * 2 * PI; const vec3 d{std::cos(an), std::sin(an), 0}, n{-d.y, d.x, 0}; shot("plane", ear + d * -900 + n * g.range(-1500, 1500) + vec3{0, 0, g.range(800, 1500)}, 111, d * 85, 0, 4, 6, .95f, 20000, -1, true, 0); }
        if (chance(.025f * dayl * dry, dt)) shot("heli", {-900, ear.y - 700, 320}, 116, {0, 55, 0}, 0, 4, 6, 1, 20000, -1, true, 0);
        if (chance(.010f, dt)) shot("ship", {-900, ear.y + g.range(-900, 900), 8}, 124);
        if (chance(.10f * fall(h, 7, 22, 1) * dry, dt)) { static const vec2 P[] = {{-330, 60}, {-350, -150}, {330, -60}, {-140, -240}, {128, -240}, {-350, 330}}; vec2 b = P[0]; float bd = 1e9f; for (vec2 p : P) { const float d = length(p - q); if (d > 45 && d < bd) { bd = d; b = p; } } if (bd < 260) { const vec3 p{b.x, b.y, w->groundZ(b.x, b.y) + .5f}; const int n = 1 + g.i(4); for (int k = 0; k < n; k++) later.push_back({now + .1 + k * g.range(.45f, .9f), "dog", p, 92, 1.f, -1}); } }
        // pigeons go up from a ledge
        if (BIRD_CALLS && flock().empty() && chance(.10f * dayl * dry, dt)) { int k = g.i(ND); for (int t = 0; t < ND && !(dist[k] > 28 && dist[k] < 60); t++) k = (k + 1) % ND; if (dist[k] > 28 && dist[k] < 60) { const float an = 2 * PI * k / ND; const vec3 d{std::cos(an), std::sin(an), 0}; shot("bird_pigeon.off", ear + d * (dist[k] - 1) + vec3{0, 0, 9}, 74, vec3{-d.y, d.x, .3f} * 5); } }
        // rope against pole, cloth in the wind
        const float gust = 1.6f * smoothstep(.75f, 1.25f, a.wind / std::max(a.mean, .5f)); if (a.wind > 2.5f) for (auto& p : poles) if (length(vec2{p.x, p.y} - q) < 110) { if (chance(26 * smoothstep(3, 11, a.wind) * gust, dt)) shot("halyard", p + vec3{0, 0, g.range(4, 18)}, g.range(68, 82), {}, 0, 0, .3f, g.range(.9f, 1.1f)); if (chance(24 * smoothstep(5, 13, a.wind) * gust, dt)) shot("flag", p + vec3{0, 0, 22}, 76, {}, 0, 0, .3f, g.range(.8f, 1.2f)); }
        // dry leaves over the stones
        { const float n = season(m.day, 290, 12, 10) * (1 - smoothstep(.1f, .5f, a.wet)) * (1 - smoothstep(.02f, .3f, a.cover)) * smoothstep(2.2f, 7, a.wind); if (chance(34 * n, dt) && !s->flying) { const float an = g.f() * 2 * PI, d = g.range(3, 13); const vec3 v{std::cos(a.blow) * a.wind * .35f, std::sin(a.blow) * a.wind * .35f, 0}; shot("scrape", vec3{ear.x, ear.y, s->feet.z} + vec3{std::cos(an) * d, std::sin(an) * d, .02f}, g.range(56, 64), v, 0, .02f, .3f, g.range(.85f, 1.2f)); } }
        (void)leaf;
    }
    // ---- birds: one sits down in a tree that stands here and sings for a while ----
    void birds(float dt) {
        const float d = m.day, el = light, up = smoothstep(-.10f, .02f, el), dawn = m.hour < 12 ? 1 + 2.2f * smoothstep(-.12f, -.03f, el) * (1 - smoothstep(.15f, .4f, el)) : 1 + .7f * (1 - smoothstep(.1f, .35f, el)), calm = (1 - .75f * smoothstep(1, 6, a.rain)) * (1 - .6f * smoothstep(6, 13, a.wind)); const float sp = season(d, 70, 205, 12);
        const bool live = !flock().empty(); const float dn = clampf((dawn - 1) / 2.2f, 0, 1), one8 = live || !BIRD_CALLS ? 0.f : 1.f; auto Z = [&](int k) { return birdZeal(k, up, dn, season, d); };      // where birds are to be seen, only those speak; robin, wren, titmouse and finch are heard from trees farther off
        struct Kind2 { const char* f; float per, spl, gap, stay; }; const Kind2 K[] = {{"robin", .7f * season(d, 78, 215, 10) * dawn * dawn * smoothstep(-.17f, -.06f, el), 83, 4.5f, 60}, {"wren", .22f * season(d, 112, 230) * up, 82, 7, 50}, {"titmouse", .15f * season(d, 32, 170) * up, 80, 5, 30}, {"finch", .25f * season(d, 60, 220) * up * dawn, 79, 8, 45},
            {"bird_cardinal.song", .5f * one8 * Z(BIRD_CARDINAL), 83, 8, 50}, {"bird_jay.song", .2f * one8 * Z(BIRD_JAY), 90, 1.6f, 6}, {"bird_crow.song", .2f * one8 * Z(BIRD_CROW), 93, .8f, 4}, {"bird_sparrow.song", .5f * one8 * Z(BIRD_SPARROW), 75, 1.1f, 16}, {"bird_starling.song", .25f * one8 * Z(BIRD_STARLING), 75, 25, 30}, {"bird_mockingbird.song", .2f * one8 * Z(BIRD_MOCKINGBIRD), 83, 2.1f, 45}, {"bird_yellowthroat.song", .03f * one8 * Z(BIRD_YELLOWTHROAT), 82, 15, 60}};
        const float span = settled ? dt : 25; settled = true; for (auto& k : K) if (singers.size() < 4 && chance(k.per * calm, span)) { const bool far = k.spl > 90; bool have = false; int same = 0; for (auto& s2 : singers) same += s2.fam == k.f; have = same > 0; if (!have) singers.push_back({k.f, treeSpot(far ? 60.f : 40.f, far ? 128.f : 95.f), k.spl, k.gap, float(now) + g.range(0, 2), g.range(.5f, 1.5f) * k.stay, -1}); }
        for (size_t i = 0; i < singers.size();) { Singer& S = singers[i]; S.left -= dt; if (const float r = length(S.p - ear); S.left < 0 || r > 170 || r < 26 /* there is none to be seen */) { singers[i] = singers.back(); singers.pop_back(); continue; } if (float(now) > S.next) { S.next = float(now) + S.gap * g.range(.7f, 1.6f); shot(S.fam, S.p, S.spl + g.range(-2, 1), {}, 0, 0, .3f, 1 + .02f * std::sin(S.p.x)); } i++; }
    }
    // ---- the birds one sees ----
    const std::vector<BirdNow>& flock() const { static const std::vector<BirdNow> none; return !BIRD_CALLS ? none : testBirds.empty() ? birdsNow() : testBirds; }
    void perched() {
        const auto& B = flock(); for (auto& t : talk) t.second.seen = false;
        const float up = smoothstep(-.10f, .02f, light), dn = m.hour < 12 ? smoothstep(-.12f, -.03f, light) * (1 - smoothstep(.15f, .4f, light)) : 0, calm = (1 - .8f * smoothstep(1, 6, a.rain)) * (1 - .6f * smoothstep(6, 13, a.wind)), all = std::max(often, .1f);
        int many[BIRD_KINDS] = {}; for (const BirdNow& b : B) if (b.kind >= 0 && b.kind < BIRD_KINDS && length(b.p - ear) < 100) many[b.kind]++;      // of a flock not each one talks as if it were alone
        for (const BirdNow& b : B) {
            if (b.kind < 0 || b.kind >= BIRD_KINDS) continue; const float more = all / std::pow(std::max(1.f, many[b.kind] * .5f), .85f); BirdTalk& t = talk[b.id]; t.seen = true; const BirdHabit& h = birdHabit(b.kind); const float r = length(b.p - ear); const bool air = b.flying && b.kind != BIRD_CROW && b.kind != BIRD_JAY; if (!t.known) { t.known = true; t.takeoffs = b.takeoffs; t.next = now + g.f() * h.r1 / more; }
            const float Z = b.male || b.kind == BIRD_CROW || b.kind == BIRD_JAY || b.kind == BIRD_SPARROW || b.kind == BIRD_STARLING ? birdZeal(b.kind, up, dn, season, m.day) * calm : 0; auto rest = [&] { t.left = 0; t.next = now + g.range(h.r0, h.r1) / (std::max(std::max(Z, .3f * up * calm), .08f) * more); };
            if (b.takeoffs != t.takeoffs) {      // wings; a song breaks off, and who was startled calls
                t.takeoffs = b.takeoffs; double& busy = wings[b.kind]; busy = std::max(busy, now - .1); if (r < 70 && busy < now + .29) { busy += .1;      // a whole flock goes up: four pairs of wings of a kind are as many as one tells apart
                     const int v = b.kind == BIRD_STARLING ? 1 + 2 * g.i(3) : b.kind == BIRD_PIGEON ? g.i(6) : b.kind == BIRD_CROW ? g.i(3) : 2 * g.i(3); if (shot(h.off, b.p, b.kind == BIRD_PIGEON ? 74.f : b.kind == BIRD_CROW ? 64.f : 57.f, b.v, 0, 0, .2f, g.range(.95f, 1.06f), 20000, v, true, -1, r / 343) >= 0) shots.back().bird = b.id; }
                if (t.left > 0 && t.song) rest(); if (b.wary && *h.call && g.f() < .4f) { t.song = false; t.left = 1 + g.i(3); t.next = now + g.range(.2f, .8f); }
            }
            if (now < t.next) continue;
            if (t.left <= 0) { t.song = !b.wary && !air && Z > .02f && g.f() > h.share; if (!t.song && (!*h.call || up < .3f)) { rest(); continue; } t.left = t.song ? h.n0 + g.i(h.n1 - h.n0 + 1) : h.c0 + g.i(h.c1 - h.c0 + 1); t.which = -1; t.same = 0; }
            if (t.song && (air || Z < .02f)) { rest(); continue; }      // it flew, or night fell
            const char* fam = t.song ? h.song : h.call; auto& f = mixer().bank.of(fam); if (f.empty() || !mixer().bank.ready(f[0])) { rest(); continue; } int k = g.i(int(f.size())); if (f.size() > 2 && k == t.which) k = (k + 1) % int(f.size());
            if (t.song && b.kind == BIRD_CARDINAL) { if (t.same > 0) { k = t.which; t.same--; } else t.same = 3 + g.i(5); } else if (t.song && b.kind == BIRD_YELLOWTHROAT) k = b.id % int(f.size());      // the cardinal sings one strophe several times, then another; the yellowthroat has but one
            t.which = k; t.clip = f[size_t(k)]; t.since = now; t.rate = 1 + .025f * std::sin(b.id * 2.4f); if (r < 160 && shot(fam, b.p, (t.song ? h.splSong : h.splCall) + g.range(-1.5f, 1), b.v, 0, 0, .1f, t.rate, 20000, k, true, -1, r / 343) >= 0) shots.back().bird = b.id;
            const Clip& c = mixer().bank.clips[size_t(t.clip)]; const float len = float(c.count) / float(std::max(1, mixer().bank.files[size_t(c.file)]->rate)), gap = t.song ? g.range(h.g0, h.g1) : g.range(h.h0, h.h1); if (--t.left <= 0) rest(); t.next = std::max(t.next, now + (t.song && b.kind == BIRD_MOCKINGBIRD ? len + gap : std::max(gap, len + .1f))) ;
        }
        for (auto it = talk.begin(); it != talk.end();) if (!it->second.seen) it = talk.erase(it); else ++it;
    }
    float voiceOf(int id) const {      // how far the beak is open: the loudness of the call at this moment
        auto it = talk.find(id); if (it == talk.end() || it->second.clip < 0) return 0; const BirdTalk& t = it->second; const Clip& c = mixer().bank.clips[size_t(t.clip)]; const SoundFile& f = *mixer().bank.files[size_t(c.file)]; if (!f.ready.load(std::memory_order_acquire)) return 0; const int n = f.rate / 60, i = int((now - t.since) * t.rate * f.rate); if (i < 0 || i >= c.count) return 0;
        double e = 0; int k = 0; for (int q = std::max(0, i - n / 2); q < std::min(c.count, i + n / 2); q += 2, k++) { const double v = f.s[size_t(c.first + q)] / 32768.; e += v * v; } return k ? clampf(float(std::pow(std::sqrt(e / k) / .10, .6)), 0, 1) : 0;
    }
    // ---- bells: Riverside Church strikes the hour on the great bell; St Paul's Chapel rings a short peal of its own at noon and at six ----
    void bells(float dt) {
        const float day = m.day, hour = m.hour; if (clock < 0 || std::fabs(hour - lastHour) > 1e-5f || day != lastDay) { const double c = hour, d = c - (clock < 0 ? c : clock); if (clock < 0 || std::fabs(d) > .03) clock = c; else { if (d > 0) strike(clock, c); clock = c; } lastHour = hour; lastDay = day; } else { const double c = clock + dt / 3600.; strike(clock, c); clock = c; }      // where the clock of the light stands still, this one runs on
    }
    void strike(double a0, double a1) {
        const int h0 = int(std::floor(a0)), h1 = int(std::floor(a1)); const vec3 T{-285, 295, 128}, C{47, 2, 66}; if (h1 == h0) { const int q0 = int(std::floor(a0 * 4)), q1 = int(std::floor(a1 * 4)); if (q1 != q0 && h1 >= 7 && h1 < 23) { static const float N[4] = {.75f, .63f, .561f, .5f}; const int n = q1 % 4; for (int k = 0; k < 2 * n + 1; k++) later.push_back({now + .2 + k * 1.35, "bell", T, 104, N[(k * 3 + n) % 4], 0}); } return; }
        const int h = (h1 + 11) % 12 + 1; if (h1 % 24 >= 7) for (int k = 0; k < h; k++) later.push_back({now + 1 + k * 3.1, "bourdon", T, 113, 1, 0});
        if (h1 == 12 || h1 == 18) { static const float P[5] = {1.f, .891f, .794f, .749f, .667f}; static const int R5[4][5] = {{0, 1, 2, 3, 4}, {1, 0, 3, 2, 4}, {1, 3, 0, 4, 2}, {3, 1, 4, 0, 2}}; for (int k = 0; k < 20; k++) later.push_back({now + 42 + k * .62 + (k / 5) * .5, "bell", C, 88, P[R5[k / 5][k % 5]], 0}); }
    }
    void thunder() { if (!anyBolt) { bolts = a.bolts; anyBolt = true; } if (a.bolts > bolts) { const float d = std::max(150.f, a.boltDist); const vec3 p = ear + vec3{std::cos(a.boltDir), std::sin(a.boltDir), .35f} * std::min(d, 2500.f); later.push_back({now + d / 343, d < 2200 ? "thunder" : "thunder_far", p, 144 - 20 * std::log10(d / std::min(d, 2500.f)) - (d < 2200 ? 0.f : 4.f) - 8 * (1 - smoothstep(200, 900, d)), g.range(.88f, 1.05f), -1}); note("lightning", 0, p); } bolts = a.bolts; }

    // ---- the walls around ------------------------------------------------------------------------------------------------------------------------
    void look(float dt) {
        auto ray = [&](int k) { Bvh::Hit h; if (k < ND) { const float an = 2 * PI * k / ND; const vec3 d{std::cos(an), std::sin(an), .02f}; const bool hit = walls->trace(ear, d, 90, h); dist[k] = hit ? h.t : 99; hitMat[k] = hit ? int(h.id) : 255; } else { static const vec3 D[4] = {{0, 0, 1}, {.45f, .1f, .89f}, {-.3f, .35f, .89f}, {-.1f, -.45f, .89f}}; const bool hit = walls->trace(ear, normalize(D[k - ND]), 25, h); up[k - ND] = hit ? h.t : 99; } };
        if (!probed) { for (int k = 0; k < ND + 4; k++) ray(k); probed = true; } else { ray(probe); probe = (probe + 1) % (ND + 4); }
        float c = 0, e = 0, mean = 0; for (float u : up) c += u < 12 ? .25f : 0.f; for (float d : dist) { e += 1 - smoothstep(12, 60, d); mean += std::min(d, 60.f); } e /= ND; mean /= ND; const float k = std::min(1.f, dt / .5f); const bool first = roomAt == 0; cover = first ? c : cover + (c - cover) * k; shut = first ? e : shut + (e - shut) * k;
        if (now - roomAt < .2 && !first) return; roomAt = now + 1e-6; const float hi = std::min(std::min(up[0], up[1]), std::min(up[2], up[3]));
        // outdoors sound leaves through the sky: a court answers for a second and a half, a lawn hardly at all; a low vault answers at once and densely
        rtNow = mixf(.35f + 1.35f * smoothstep(.15f, .75f, shut), mixf(.55f, 1.5f, smoothstep(3, 9, hi)), cover); wetNow = mixf(.02f + .30f * shut * shut, .32f + .25f * shut, cover) * (1 - .5f * a.cover);
        Tap t[Mixer::NT]; int n = 0; struct C { float d; int k; }; std::vector<C> q; for (int i = 0; i < ND; i++) if (dist[i] < 38 && dist[i] <= dist[(i + 1) % ND] && dist[i] < dist[(i + ND - 1) % ND]) q.push_back({dist[i], i}); std::sort(q.begin(), q.end(), [](const C& x, const C& y) { return x.d < y.d; });
        auto tapOf = [&](float d, float an, bool roof, int mat) { Tap o; const float path = std::sqrt(4 * d * d + 2.6f), soft = mat == M_HEDGE || mat == M_IVY || mat == M_LEAF ? .3f : 1.f, g = .75f * 1.6f / path * soft; const float x = roof ? 0 : std::cos(an) * R.x + std::sin(an) * R.y; o.delay = std::max(.0008f, (path - 1.6f) / 343); o.gl = g * std::sqrt(.5f * (1 - .8f * x)); o.gr = g * std::sqrt(.5f * (1 + .8f * x)); o.cut = soft < 1 ? 2500 : 7000; return o; };
        if (hi < 12) t[n++] = tapOf(hi + .4f, 0, true, M_LIMESTONE); for (auto& c2 : q) if (n < Mixer::NT) t[n++] = tapOf(c2.d, 2 * PI * c2.k / ND, false, hitMat[c2.k]); mixer().room(rtNow, mixf(5200, 3800, cover), wetNow, clampf(mean / 343, .004f, .09f), t);
    }

    // ---- the walker ----------------------------------------------------------------------------------------------------------------------------------
    float turnedBy = 0, wasView = 0, shoes = 0; bool walking = false;      // shoes: how wet they are
    std::unordered_map<std::string, uint32_t> tread[2];      // the last three of each foot
    int pickFoot(const std::string& fam, bool left) {      // every foot has its own half of the sounds, for no two feet or shoes are alike, and none of its last three comes again
        auto& f = mixer().bank.of(fam); const int n = int(f.size()) / 2; if (n < 4) return pick(fam); uint32_t& h = tread[left].try_emplace(fam, 0xffffffu).first->second; int k = g.i(n); for (int q = 0; q < 12 && (k == int(h & 255) || k == int(h >> 8 & 255) || k == int(h >> 16 & 255)); q++) k = g.i(n); h = (h << 8 | uint32_t(k)) & 0xffffff; return f[size_t(2 * k + (left ? 1 : 0))];
    }
    void toe(const std::string& fam, float spl, float rate, float cut, bool left, float after = 0) { const float v = row[SND_STEPS] / .7f, vol = v * v; if (vol <= 0 || spl < 10) return; const int c = pickFoot(fam, left); if (c < 0) return; Ears e; const float x = amp(c, spl) * vol, pan = left ? -.10f : .10f; e.gl = x * (1 - pan); e.gr = x * (1 + pan); e.cl = e.cr = cut; e.send = .5f; e.rate = rate * (left ? .985f : 1.015f) * g.range(.97f, 1.03f); mixer().play(c, e, 0, after > 0 ? -double(after) : 0., true); }
    void sole(int mat, const Gait& q, float more = 0) {      // one foot comes down
        if (mat == M_LITTER && season(m.day, 120, 285, 12) > g.f()) mat = M_MULCH; /* last year's leaves have crumbled by the summer */ if (mat == M_ASPHALT && std::fabs(s->feet.x) < 116 && s->feet.y > -240 && s->feet.y < 190) mat = GROUND_COURT; /* no road */ const GroundSound& G = groundSound(mat);
        const float roof = smoothstep(.6f, .95f, cover), wet = a.wet * (1 - roof), snow = smoothstep(.12f, .6f, a.cover) * (1 - roof); const char how = gaitOf(q, G.soft); const bool L = q.left; const std::string f = std::string("step_") + G.name + "." + how; shoes = std::max(wet, shoes - .035f);
        const float moody = 2.2f * (fbm2(float(now) * .35f, 7.3f, 2) - .5f) + g.range(-.9f, .9f) + (L ? .35f : -.35f), late = q.stair || how == 'r' ? g.range(0, .008f) : g.range(0, .022f);      // one treads now a little harder, now softer, and not like a clock
        const float spl = treadLevel(q) + clampf(.2f * (amb - 55), 0, 2) + more + moody, rate = how == 'w' ? clampf(std::pow(q.speed / 1.4f, .3f), .9f, 1.1f) : 1, slow = q.speed < 1 && how == 'w' ? 6000.f : 20000.f, cut = mixf(std::min(G.cut, slow), 1300, snow), crisp = !strcmp(G.name, "leaves") ? 7 * wet : 0, down = spl + G.spl - 12 * snow - crisp;      // a slow step is a dull one
        toe(f, down, G.rate * rate, cut, L, late); if (G.over) toe(std::string("step_") + G.over + (how == 'r' ? ".r" : ".w"), down - G.spl + G.overSpl - 5 * wet, 1.05f, 14000, L);
        // sand lies in patches a few metres wide, more in the open than under a roof: there the ground crunches a little; and now and then a sole drags
        const float dry1 = (1 - smoothstep(.05f, .4f, wet)) * (1 - smoothstep(.02f, .2f, snow)); if (!G.soft && !G.over) { const float grit = smoothstep(.46f, .72f, fbm2(s->feet.x * .22f + 31, s->feet.y * .22f, 2)) * dry1 * (roof > .5f ? .25f : 1); if (grit > .05f && g.f() < .35f + .5f * grit) toe(how == 'r' ? "step_dust.r" : "step_dust.w", down - 13 + 5 * grit + g.range(-2, 1.5f), g.range(.95f, 1.12f), 11000, L, late + g.range(0, .02f)); }
        if (how == 'w' && q.crouch < .3f && g.f() < (G.soft ? .03f : .06f) + .05f * smoothstep(1.2f, .7f, q.speed)) toe(std::string("step_") + G.name + ".s", down - g.range(5, 10), g.range(.92f, 1.08f), 9000, L, late + g.range(.03f, .09f));
        if (snow > .02f) toe(how == 'r' ? "step_snow.r" : "step_snow.w", spl + 1 + 2 * lg(snow), 1, 15000, L); if (wet > .08f && snow < .7f) toe("step_wet", spl - (G.soft ? 4.f : 7.f) + 6 * (wet - 1), G.soft ? .85f : 1.08f, G.soft ? 7000 : 18000, L); if (wet > .6f && snow < .7f && g.f() < (a.rain > 4 ? .22f : .07f)) toe("step_splash", spl, g.range(.9f, 1.1f), 16000, L);
        if (G.smooth && shoes > .15f && g.f() < .22f * shoes) toe("squeak", spl - 6 + g.range(-5, 2), 1, 14000, L, g.range(.10f, .20f)); float under = 0; for (int i : nearTrees) if (length(vec2{trees[size_t(i)].x - ear.x, trees[size_t(i)].y - ear.y}) < 9) { under = 1; break; }
        const float fallen = season(m.day, 300, 352, 8) * (1 - wet) * (1 - snow); if (fallen > .1f && mat != M_LEAFBED && mat != M_LITTER && roof < .5f && g.f() < (mat == M_LAWN ? .55f : under > 0 ? .28f : .05f) * fallen) toe("step_leaves.w", spl - (mat == M_LAWN ? 2.f : 6.f), 1, 16000, L);
        toe("cloth", spl - 14 + (how == 'r' ? 3.f : 0.f) + g.range(-2, 2), 1, 9000, L); if (logging) { char b[160]; snprintf(b, sizeof b, "step %s %s.%c %.1f m/s (ground %d)", L ? "L" : "R", G.name, how, q.speed, mat); note(b, down, s->feet); }
    }
    void walkerSounds() {
        if (!any || s->flying) { feet = s->footfalls; jumps = s->jumps; lands = s->landings; any = true; wasView = s->heading; walking = false; return; } const std::string f = std::string("step_") + groundSound(s->mat).name;
        if (s->footfalls != feet) { feet = s->footfalls; const auto& q0 = s->fell; Gait q; q.speed = std::max(q0.speed, .5f); q.left = q0.left; q.crouch = s->crouch; q.stair = q0.kind == Walker::STAIR_UP || q0.kind == Walker::STAIR_DOWN; q.rise = q0.rise; q.slope = !q.stair && q0.run > .2f && q0.run < 3 ? clampf(q0.rise / q0.run, -.4f, .4f) : 0; sole(q0.mat, q); walking = true; }
        // coming to a halt the other foot is set beside the first; turning on the spot the soles shuffle
        const float base = 46 + groundSound(s->mat).spl; if (walking && s->speed < .15f && s->onGround()) { walking = false; toe(f + ".w", base + g.range(-2, 2), .95f, 6000, !s->leftFoot, g.range(.16f, .24f)); }
        const float turn = std::remainder(s->heading - wasView, 2 * PI); wasView = s->heading; if (s->speed > .2f || !s->onGround()) turnedBy = 0; else turnedBy += turn; if (std::fabs(turnedBy) > .9f) { turnedBy = 0; const bool l = turn > 0; toe(f + ".s", base - 3 + g.range(-2, 2), 1, 12000, l); toe(f + ".s", base - 5 + g.range(-2, 2), 1, 12000, !l, .23f); }
        if (s->jumps != jumps) { jumps = s->jumps; Gait q; q.speed = 1.6f; q.left = s->leftFoot; sole(s->mat, q, -1); }
        if (s->landings != lands) { lands = s->landings; const float l = 16 * std::log10(clampf(s->landSpeed, 1, 9) / 2.f); for (int k = 0; k < 2; k++) { Gait q; q.stair = true; q.rise = -.3f; q.left = k; q.speed = 1.6f; sole(s->mat, q, 4 + l - 3 * k); } }
    }
    void frame(const Walker& S, vec3 eye, float yw, const Moment& mo, float dt) {
        if (!started) return; if (!open.load(std::memory_order_acquire)) return; if (!threaded) mixer().bank.step(.002);      // on the web a little of the recordings is unpacked in every frame
        dt = clampf(dt, .0005f, .1f); now += dt; s = &S; ear = eye; yaw = yw; F = {std::cos(yaw), std::sin(yaw), 0}; R = {F.y, -F.x, 0}; m = mo; a = airNow(mo, now); light = sunAt(mo).z; { const float x = smoothstep(.02f, .28f, a.wind / std::max(a.mean, .4f) - 1); puff += (x - puff) * std::min(1.f, dt / .7f); } if (length(ear - was) > 25) { probed = false; roomAt = 0; nearAt = {1e9f, 1e9f}; waysAt = -9; singers.clear(); settled = false; } was = ear;
        const float g0 = row[SND_MUTE] > .5f ? 0.f : hush * (row[SND_MASTER] / .7f) * (row[SND_MASTER] / .7f); if (g0 != master) { master = g0; mixer().gain(g0); }
        around(); streets(); look(dt); goOn(dt); events(dt); birds(dt); perched(); bells(dt); thunder(); moveShots(dt); walkerSounds();
    }
} S;
}
// ---- from outside --------------------------------------------------------------------------------------------------------------------------------
float soundGet(int r) { return r >= 0 && r < SND_ROWS ? row[r] : 0; }
void soundSet(int r, float v) { if (r >= 0 && r < SND_ROWS) row[r] = r == SND_MUTE ? float(v > .5f) : clampf(v, 0, 1); }
const char* soundRowName(int r) { static const char* N[SND_ROWS] = {"Volume", "Ambience", "Footsteps", "Mute"}; return r >= 0 && r < SND_ROWS ? N[r] : ""; }
static void menu() {
    static bool done = false; if (done) return; done = true; for (int k = 0; k < SND_MUTE; k++) panel::slider("Sound", soundRowName(k), [k] { return soundGet(k); }, [k](float v) { soundSet(k, v); }, 0, 1, .05f, panel::percent);
    panel::toggle("Sound", soundRowName(SND_MUTE), [] { return soundGet(SND_MUTE) > .5f; }, [](bool on) { soundSet(SND_MUTE, on); }, "N");
}
void soundStart(World& w, const Bvh& walls, bool device) {
    if (S.started) return; menu(); S.walls = &walls; S.w = &w; S.collect(w); S.started = true;
#ifdef __EMSCRIPTEN__
    if (mixer().bank.open()) { S.open = true; deviceOpen(); }
#else
    if (!device) { if (mixer().bank.open()) { while (mixer().bank.step(1)) {} S.open = true; } return; }
    S.threaded = true; S.loader = std::thread([] { if (!mixer().bank.open()) { fprintf(stderr, "sound: no recordings in assets/sound\n"); return; } S.open = true; if (!deviceOpen()) { S.open = false; fprintf(stderr, "sound: no loudspeaker here, silent walk\n"); return; } while (!S.quit && mixer().bank.step(.02)) {} });
#endif
}
void soundFrame(const Walker& s, vec3 eye, float yaw, const Moment& m, float dt) { S.frame(s, eye, yaw, m, dt); }
float birdVoice(int id) { return S.voiceOf(id); }
void soundHush(float l) { hush = clampf(l, 0, 1); }
void soundStop() { if (!S.started) return; S.quit = true; if (S.loader.joinable()) S.loader.join(); deviceClose(); S.started = false; }

// Script, a line each: "at X Y YAW", "light at:0925-1430:fair", "air rain|snow|cover|wet|wind VALUE", "bolt METRES", "walk|run|stand SECONDS", "turn DEGREES SECONDS", "jump", "clock HOUR", "often FACTOR" (more or fewer passing things), "seed N", "set ROW VALUE", "bird KIND X Y HEIGHT" (one more that sits there), "off" (all of them fly up), "nobirds". Sixty frames a second.
bool parseMoment(const char* s, Moment& m);
static double cpu() { timespec t; clock_gettime(CLOCK_THREAD_CPUTIME_ID, &t); return double(t.tv_sec) + 1e-9 * double(t.tv_nsec); }      // of this thread alone, whatever else the machine does
int soundListen(World& w, const std::string& script, const std::string& wav) {
    Player me; me.build(w); double t0 = nowSeconds(); soundStart(w, me.col, false); fprintf(stderr, "sound: %zu sounds, %zu places, %zu roads, ready in %.1f s\n", mixer().bank.clips.size(), S.sites.size(), S.ways.size(), nowSeconds() - t0); S.logging = offline = true;
    Moment m; float yaw = 0; std::vector<int16_t> pcm; std::vector<float> b(size_t(800 * 2)); double tf = 0, tm = 0, worst = 0; int nf = 0, most = 0; std::string rep; std::istringstream in(readText(script)); std::string l;
    auto go = [&](float sec, float ahead, bool run, float turn, bool jump, bool sprint = false) { const int n = int(sec * 60 + .5f); double e = 0; float pk = 0; for (int k = 0; k < n; k++) { yaw += turn / n * PI / 180; Intent i; i.ahead = ahead; i.fast = run; i.sprint = sprint; i.jump = jump && k < 3; i.yaw = yaw; me.update(i, 1 / 60.f); trafficStep(w, 1 / 60.f, me.s.feet + vec3{0, 0, me.s.eye}); double t = cpu(); soundFrame(me.s, me.s.feet + vec3{0, 0, me.s.eye}, yaw, m, 1 / 60.f); double u = cpu(); mixer().process(b.data(), 800); const double x = cpu(); tf += u - t; tm += x - u; worst = std::max(worst, u - t); nf++; most = std::max(most, mixer().voices.load()); for (float f : b) { e += double(f) * f; pk = std::max(pk, std::fabs(f)); pcm.push_back(int16_t(clampf(f, -1, 1) * 32767)); } }
        char o[200]; snprintf(o, sizeof o, "%7.1f s  %-28s %6.1f dB rms %6.1f dB peak  outside %.0f dB(A)  closed %.2f roof %.2f tail %.1f s\n", S.now, l.c_str(), 10 * std::log10(e / std::max<size_t>(1, size_t(n) * b.size()) + 1e-12), 20 * std::log10(pk + 1e-6), S.amb, S.shut, S.cover, S.rtNow); rep += o; std::sort(S.held.begin(), S.held.end(), [](const Held& p, const Held& q2) { return p.db > q2.db; }); rep += "           "; for (size_t k = 0; k < S.held.size() && k < 9; k++) { auto& h = S.held[k]; snprintf(o, sizeof o, " %s %.0f%s", mixer().bank.files[size_t(mixer().bank.clips[size_t(h.clip)].file)]->name.c_str(), h.db, h.occ.o > .5f ? "*" : ""); rep += o; } rep += "   (* behind a wall)\n"; };
    // "feel GROUND flat|up|down|rampup|rampdown|run|jog SECONDS": walks on a ground of that name wherever it is, without the campus' help
    auto feel = [&](const std::string& ground, const std::string& how, float sec) {
        static const std::map<std::string, int> N{{"brick", M_HERRINGBONE}, {"plaza", M_PLAZABRICK}, {"hex", M_HEX}, {"granite", M_STEP}, {"polished", M_MARBLE}, {"limestone", M_LIMESTONE}, {"bluestone", M_BLUESTONE}, {"concrete", M_SIDEWALK}, {"asphalt", M_ASPHALT}, {"tile", M_TERRACOTTA}, {"wood", M_WOOD}, {"deck", M_ASPHBLOCK}, {"grate", M_IRON}, {"dust", GROUND_DUST}, {"court", GROUND_COURT}, {"gravel", M_GRAVEL}, {"grass", M_LAWN}, {"soil", M_SOIL}, {"mulch", M_MULCH}, {"leaves", M_LEAFBED}, {"sett", M_SETT}, {"schist", M_SCHIST}, {"road", M_ASPHALT}}; auto it = N.find(ground); if (it == N.end()) { fprintf(stderr, "no ground %s\n", ground.c_str()); return; }
        const bool up = how == "up", dn = how == "down", run = how == "run", jog = how == "jog"; const float v = run ? 5.5f : jog ? 3 : up ? .62f : dn ? .72f : how == "rampup" ? 1.25f : 1.4f, every = run ? .33f : jog ? .37f : up ? .56f : dn ? .48f : .72f / 1.4f, climb = up ? .15f : dn ? -.15f : how == "rampup" ? .09f : how == "rampdown" ? -.09f : 0; float t = 0; const int n = int(sec * 60 + .5f); Walker o = me.s; o.mat = it->second; const vec3 p0 = me.s.feet; S.any = false; double e = 0;
        for (int k = 0; k < n; k++) { t += 1 / 60.f; o.speed = v; o.step = 0; o.feet.x += v / 60; if (o.feet.x > p0.x + 6) o.feet.x -= 6; if (k > 5 && t >= every) { t -= every * S.g.range(.97f, 1.03f) - every + every; o.footfalls++; o.leftFoot = !o.leftFoot; o.feet.z += climb; if (std::fabs(o.feet.z - p0.z) > 1.2f) o.feet.z = p0.z; o.fell = {o.leftFoot, up ? Walker::STAIR_UP : dn ? Walker::STAIR_DOWN : Walker::FLAT, climb, v * every, v, it->second, o.feet}; } if (k > n - 20) o.footfalls = S.feet; soundFrame(o, p0 + vec3{0, 0, 1.63f}, yaw, m, 1 / 60.f); mixer().process(b.data(), 800); for (float f : b) { e += double(f) * f; pcm.push_back(int16_t(clampf(f, -1, 1) * 32767)); } }
        S.any = false; char q[200]; snprintf(q, sizeof q, "%7.1f s  %-28s %6.1f dB rms\n", S.now, l.c_str(), 10 * std::log10(e / (double(n) * 1600) + 1e-12)); rep += q; };
    while (std::getline(in, l)) { std::istringstream q(l); std::string c; if (!(q >> c) || c[0] == '#') continue; float x = 0, y = 0, z = 0;
        if (c == "at") { q >> x >> y >> z; me.teleport(x, y, z); yaw = z * PI / 180; } else if (c == "light") { std::string n; q >> n; if (!parseMoment(n.c_str(), m)) fprintf(stderr, "no moment %s\n", n.c_str()); } else if (c == "clock") { q >> m.hour; } else if (c == "often") { q >> S.often; } else if (c == "seed") { q >> x; S.g = Rng(uint64_t(x)); } else if (c == "set") { int r; q >> r >> x; soundSet(r, x); }
        else if (c == "air") { std::string n; q >> n >> x; force = true; (n == "rain" ? forced.rain : n == "snow" ? forced.snow : n == "cover" ? forced.cover : n == "wet" ? forced.wet : forced.mean) = x; if (n == "calm") { forced = {}; force = false; } } else if (c == "bolt") { q >> x; force = true; forced.bolts++; forced.boltDist = x; forced.boltDir = 1; }
        else if (c == "walk" || c == "run" || c == "sprint" || c == "stand") { q >> x; go(x, c == "stand" ? 0.f : 1.f, c == "run", 0, false, c == "sprint"); } else if (c == "turn") { q >> x >> y; go(y, 0, false, x, false); } else if (c == "jump") go(1.5f, 0, false, 0, true); else if (c == "bird") { std::string n; q >> n >> x >> y >> z; BirdNow b{}; b.id = 100 + int(S.testBirds.size()); b.male = true; b.p = {x, y, z + w.groundZ(x, y)}; for (int k = 0; k < BIRD_KINDS; k++) if (n == birdHabit(k).name) { b.kind = k; S.testBirds.push_back(b); } } else if (c == "off") { for (auto& b : S.testBirds) b.takeoffs++; } else if (c == "nobirds") S.testBirds.clear(); else if (c == "feel") { std::string n, how; q >> n >> how >> x; feel(n, how, x); } else fprintf(stderr, "what is %s?\n", c.c_str()); }
    FILE* f = fopen(wav.c_str(), "wb"); if (!f) return 1; const uint32_t bytes = uint32_t(pcm.size() * 2), h1 = 36 + bytes, sixteen = 16, rate = Mixer::FS, bps = rate * 4; const uint16_t h2[] = {1, 2}, h3[] = {4, 16}; fwrite("RIFF", 1, 4, f); fwrite(&h1, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f); fwrite(&sixteen, 4, 1, f); fwrite(h2, 2, 2, f); fwrite(&rate, 4, 1, f); fwrite(&bps, 4, 1, f); fwrite(h3, 2, 2, f); fwrite("data", 1, 4, f); fwrite(&bytes, 4, 1, f); fwrite(pcm.data(), 2, pcm.size(), f); fclose(f);
    char o[300]; snprintf(o, sizeof o, "mixing %.2f %% of one core, giving orders %.3f ms a frame (worst %.2f), at most %d voices\n", 100 * tm / (nf / 60.), 1000 * tf / nf, 1000 * worst, most); rep += o; printf("%s", rep.c_str()); if (FILE* g = fopen((wav + ".txt").c_str(), "w")) { fprintf(g, "%s\n%s", rep.c_str(), S.log.c_str()); fclose(g); } return 0;
}
