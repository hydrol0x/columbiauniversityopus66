// See people.h. Everybody has somewhere to go: a door, a shop, the subway, the edge of the map, a place to stand and talk. The way comes from the net of nav.cpp and is pulled straight as one walks along it;
// round it one keeps to the right, makes room for whoever comes the other way, waits at a kerb for the light. Who is far from the camera is moved seldom and looks at nobody.
#include "people.h"
#include "world.h"
#include "person.h"
#include "render.h"
#include <condition_variable>
#include <mutex>
#if __has_include("traffic.h")
#include "traffic.h"
#define HAVE_TRAFFIC 1
#define LEFT walkLeft
#else
#define LEFT(a, b) 99.f
static int walkSign(vec2, vec2 d) { const float t = std::fmod(float(nowSeconds()), 90.f); const bool ns = std::fabs(d.y) > std::fabs(d.x); const float u = ns ? t : std::fmod(t + 45, 90.f); return u < 25 ? 2 : u < 38 ? 1 : 0; }
#endif
People gPeople;
static const int CELL = 4; static int key(float x, float y) { return int((y + 800) / CELL) * 512 + int((x + 700) / CELL); }
static float turnTo(float a, float b, float most) { const float d = std::remainder(b - a, 2 * PI); return a + clampf(d, -most, most); }
// ---- how many, and when -----------------------------------------------------------------------------------------------
float People::warmth(const Moment& m) { static const float T[13] = {1, 1.5f, 6, 12, 17.5f, 22.5f, 26, 25, 21, 15, 9, 4, 1}; const float u = clampf((m.day - 16) / 30.4f, -.5f, 11.5f); const int k = std::max(0, std::min(11, int(std::floor(u)))); const float day = mixf(T[k], T[k + 1], clampf(u - k, 0, 1)); return day + 3.5f * std::cos((m.hour - 15) / 12 * PI) + (m.weather == W_CLEAR || m.weather == W_FAIR ? 1.5f : m.weather >= W_FLURRY ? -5 : m.weather >= W_OVERCAST ? -1.5f : 0); }
static bool falls(int w) { return w == W_MIST || w == W_RAIN || w == W_POUR || w == W_STORM; }      // umbrellas up
static bool snows(int w) { return w == W_FLURRY || w == W_SNOW; }
float People::crowd(const Moment& m, bool campus) {
    static const float H[25] = {.16f, .08f, .05f, .03f, .03f, .05f, .10f, .25f, .60f, .85f, .90f, .95f, 1, 1, .95f, .95f, 1, 1, .92f, .75f, .60f, .48f, .36f, .24f, .16f}; const int h = int(m.hour) % 24; float n = mixf(H[h], H[h + 1], m.hour - std::floor(m.hour));
    const int wd = (int(m.day) + 4) % 7;      // 2021 began on a Friday; 0 is Sunday
    const bool end = wd == 0 || wd == 6, term = (m.day > 18 && m.day < 134) || (m.day > 247 && m.day < 354 && !(m.day > 326 && m.day < 332)); if (campus) { n *= end ? .55f : 1; n *= term ? 1 : m.day > 147 && m.day < 230 ? .60f : .35f; } else n *= end ? .95f : 1;
    if (campus && term && !end) for (float t : {9.92f, 11.42f, 12.92f, 14.42f, 15.92f, 17.42f, 18.92f}) { const float u = (m.hour - t) / .22f; if (u > -.4f) n *= 1 + .8f * std::exp(-(u - .5f) * (u - .5f) * 1.6f); }      // between lectures
    const float T = warmth(m); return n * (m.weather == W_POUR || m.weather == W_STORM ? .30f : m.weather == W_RAIN ? .55f : m.weather == W_SNOW ? .6f : falls(m.weather) || snows(m.weather) ? .8f : 1) * mixf(.62f, 1, smoothstep(-2, 14, T));
}
// ---- the places ---------------------------------------------------------------------------------------------------------
void People::build(const World& w, const Bvh& c) {
    const double began = nowSeconds();
    col = &c; if (!nav.load(assetPath("assets/world/nav.bin"))) { fprintf(stderr, "no map for people: assets/world/nav.bin\n"); return; }
    { const std::string s = readText(assetPath("assets/world/doors.txt")); size_t p = 0; while (p < s.size()) { size_t e = s.find('\n', p); if (e == std::string::npos) e = s.size(); float x, y, v; char k[16]; if (sscanf(s.substr(p, e - p).c_str(), "%f %f %f %15s", &x, &y, &v, k) == 4) { int best = -1; float d = 9; for (int dz = -1; dz <= 1; dz++) { const int n = nav.nearest({x, y, w.groundZ(x, y) + dz * 2.f}, 9); if (n < 0) continue; const vec3 q = nav.nodes[size_t(n)].p; const float f = length(vec2{q.x - x, q.y - y}); if (f < d) { d = f; best = n; } } if (best >= 0) { vec3 at{x, y, nav.nodes[size_t(best)].p.z}; const vec3 q = nav.nodes[size_t(best)].p; for (int i = 0; i < 24 && !nav.under(at, .8f); i++) at = mix(vec3{x, y, q.z}, q, i / 23.f); if (auto* u = nav.under(at, .8f)) at.z = u->h(); goals.push_back({at, v, best, 0}); } } p = e + 1; } }
    for (size_t k = 0; k < nav.nodes.size(); k++) { auto& n = nav.nodes[k]; const vec3 p = n.p; const bool rim = p.x < -424 || p.x > 322 || p.y < -552 || p.y > 492, street = std::fabs(p.x + 141) < 26 || std::fabs(p.x - 133) < 20 || std::fabs(p.x + 236) < 16; if (rim && n.kind == Nav::PAVED && n.room > 1.2f && (street || p.x < -424 || p.x > 322)) goals.push_back({p, street ? 2.6f : .5f, int(k), 1});
        const bool campus = p.x > -112 && p.x < 122 && p.y > -205 && p.y < 200; if (campus && n.kind == Nav::PAVED && n.room > 2.4f && hashf(int(k), 5) < (std::fabs(p.x) < 52 && p.y > -130 && p.y < -30 ? .5f : .16f)) goals.push_back({p, .22f, int(k), 2}); }
    // benches, the steps, the lawns
    auto bench = [&](const char* name, std::vector<float> xs) { const int k = w.proto(name); if (k < 0) return; for (auto& i : w.inst[size_t(k)]) { const float a = i.yaw - PI / 2; for (float x : xs) { const vec3 q{i.p.x + x * std::cos(i.yaw), i.p.y + x * std::sin(i.yaw), i.p.z}; Bvh::Hit h; if (!c.trace({q.x, q.y, q.z + .85f}, {0, 0, -1}, 1.2f, h) || h.n.z < .8f) continue; const float top = q.z + .85f - h.t, high = top - q.z; if (high < .32f || high > .60f) continue; seats.push_back({{q.x, q.y, top}, a, 0, -1, 1, {}, -1}); } } };
    bench("cu_bench", {-.55f, .1f, .62f}); bench("cu_strap_bench", {-.6f, .5f}); bench("cu_strap_long", {-.9f, -.2f, .8f}); bench("cu_slab_bench", {-.5f, .4f}); bench("cu_bench3", {-1.1f, -.3f, .9f}); bench("wf_bench", {-.55f, .5f}); bench("cu_butler_bench", {-.7f, .3f});
    struct Flight { float x0, x1, y0, y1; float w; }; for (Flight f : {Flight{-20, 19.5f, -61.6f, -56.8f, 1.6f}, Flight{-20, 19.5f, -54.3f, -49.8f, 1.2f}, Flight{-15, 14.4f, -42.6f, -33.4f, 1.4f}, Flight{-49, 48.5f, -88.6f, -84.4f, .4f}}) {
        Rng r(uint64_t(f.y0 * -10)); for (int n = 0; n < 260; n++) { const float x = r.range(f.x0, f.x1), y = r.range(f.y0, f.y1); Bvh::Hit h; const float top = w.groundZ(x, y) + 1; if (!c.trace({x, y, top}, {0, 0, -1}, 3, h) || h.n.z < .9f) continue; const float z = top - h.t; float e = 0; bool ok = false; for (float q = .02f; q < .7f; q += .02f) { if (!c.trace({x, y - q, top}, {0, 0, -1}, 3, h)) break; if (top - h.t < z - .08f) { e = y - q; ok = true; break; } } if (!ok) continue;      // the edge of the tread
            bool free = true; for (auto& s : seats) if (s.kind == 1 && std::fabs(s.p.y - e) < 1.1f && std::fabs(s.p.x - x) < .62f) free = false; if (free) seats.push_back({{x, e + .14f, z}, -PI / 2 + r.range(-.2f, .2f), 1, -1, f.w, {}, -1}); } }
    { Rng r(4711); int made_ = 0; for (int n = 0; n < 4000 && made_ < 44; n++) {      // on the two great lawns before Butler, which are open in summer; the strip between them stays empty, as in the film of September
        const float x = r.range(15, 41) * (n & 1 ? 1 : -1), y = r.range(-201, -132); const Nav::Cell* u = nav.under({x, y, w.groundZ(x, y)}, .5f); if (!u || u->kind != Nav::LAWN || u->room < 10) continue; bool free = true; for (auto& s : seats) if (s.kind == 2 && length(vec2{s.p.x - x, s.p.y - y}) < 5) free = false; if (!free) continue; made_++; const int m = r.f() < .5f ? 1 : 2 + r.i(2); const float a0 = r.range(0, 2 * PI);
        for (int k = 0; k < m; k++) { const float a = a0 + 2 * PI * k / m + r.range(-.35f, .35f), R = m > 1 ? r.range(1.f, 1.35f) : 0; const vec3 q{x + std::cos(a) * R, y + std::sin(a) * R, 0}; const Nav::Cell* v = nav.under({q.x, q.y, u->h()}, .5f); if (v && v->kind == Nav::LAWN) seats.push_back({{q.x, q.y, nav.height({q.x, q.y, v->h()})}, a + PI + r.range(-.6f, .6f), 2, -1, 1.5f, {}, -1}); } } }
    { std::vector<Seat> ok; for (auto& q : seats) { const float f = q.kind == 2 ? .30f : q.kind ? .60f : .44f, d = q.kind == 2 ? 0 : q.kind ? .31f : .45f; q.front = q.p + vec3{std::cos(q.yaw) * f, std::sin(q.yaw) * f, -d}; const Nav::Cell* u = nav.under(q.front, .4f); if (!u) continue; q.front.z = q.kind == 1 ? q.p.z - d : nav.height({q.front.x, q.front.y, u->h()}); q.node = nav.nearest(q.front, 9); if (q.node >= 0) ok.push_back(q); } seats.swap(ok); }
    // as in the film of 23 October (--crowd counts them): College Walk between the station at 116th Street and Amsterdam Avenue is full, the paths by the lawns less, the streets north of it nearly empty
    for (vec2 v : {vec2{131, -92}, vec2{131, -117}}) if (const int n = nav.nearest({v.x, v.y, w.groundZ(v.x, v.y)}, 8); n >= 0) goals.push_back({nav.nodes[size_t(n)].p, 26, n, 1});      // buses, and the Law School over the way
    for (auto& q : goals) { const bool in = q.p.x > -112 && q.p.x < 122 && q.p.y > -205 && q.p.y < 200; if (q.kind == 0 && q.w > 5 && q.p.y > -100) q.w = 24; else if (in) q.w *= q.kind == 0 ? 3.6f : 2.2f; }
    sum.clear(); float t = 0; for (auto& q : goals) sum.push_back(t += q.w); fprintf(stderr, "people: %zu ways, %zu goals, %zu seats, read in %.0f ms\n", nav.nodes.size(), goals.size(), seats.size(), (nowSeconds() - began) * 1e3); built = true;
}
bool People::seen(vec3 p, float r) const { const vec3 d = p + vec3{0, 0, 1.2f} - eye; const float L = length(d); if (L > r) return false; return L < 3 || !col || !col->occluded(eye, d * (1 / L), L - .5f); }
// a goal near enough to be walked to, those with more coming and going more often; hidden: not where the camera would see somebody appear
int People::pick(vec3 from, bool hidden) { for (int n = 0; n < 40; n++) { const float t = g.f() * sum.back(); const int k = int(std::lower_bound(sum.begin(), sum.end(), t) - sum.begin()); const Goal& q = goals[size_t(std::min(k, int(goals.size()) - 1))]; const float d = length(vec2{q.p.x - from.x, q.p.y - from.y}); if (d < 25 || g.f() > std::exp(-d / 260)) continue; if (hidden && seen(q.p, q.kind == 2 ? 1e9f : 35)) continue; return std::min(k, int(goals.size()) - 1); } return -1; }
bool People::trip(Folk& f, int from, int to) { const uint32_t s = f.id * 7919u + uint32_t(g.i(1 << 20)); if (from < 0 || to < 0 || !nav.way(from, goals[size_t(to)].node, f.way, 5, s) || f.way.size() < 2) return false; f.way.push_back(goals[size_t(to)].p); f.at = 1; f.goal = to; f.act = Folk::WALK; f.stuck = f.wait = 0; f.think = 0; f.gone = false; return true; }
// ---- the thread that finds the ways ---------------------------------------------------------------------------------------
struct People::Works { std::mutex m; std::condition_variable c, idle; std::thread t; bool stop = false, busy = false, still = false /* single pictures: a step waits for the answers, so that they come at the same step on a slow machine and on a fast one */, anew = false /* its dice from the beginning */; };
int People::far(Rng& r, vec3 from) const { for (int n = 0; n < 40; n++) { const int k = std::min(int(goals.size()) - 1, int(std::lower_bound(sum.begin(), sum.end(), r.f() * sum.back()) - sum.begin())); const float d = length(vec2{goals[size_t(k)].p.x - from.x, goals[size_t(k)].p.y - from.y}); if (d > 25 && r.f() < std::exp(-d / 260)) return k; } return -1; }
void People::work() {
    auto one = [this](Errand& e, Rng& r) {
        if (e.who < 0) { e.from = std::min(int(goals.size()) - 1, int(std::lower_bound(sum.begin(), sum.end(), r.f() * sum.back()) - sum.begin())); e.p = goals[size_t(e.from)].p; e.at = goals[size_t(e.from)].node; } if (e.seat >= 0) { e.way.clear(); return nav.way(e.at, e.end, e.way, 5, r.next()); } e.to = far(r, e.p); e.way.clear(); return e.to >= 0 && e.to != e.from && nav.way(e.at, goals[size_t(e.to)].node, e.way, 5, r.next()) && e.way.size() > 1; };
#ifndef __EMSCRIPTEN__
    works = new Works; works->t = std::thread([this, one, r = Rng(4711)]() mutable {      // owns its dice: it outlives this function
         std::unique_lock<std::mutex> l(works->m); while (!works->stop) { if (ask.empty() && ready_.size() >= 40) { works->idle.notify_all(); works->c.wait(l); continue; } works->busy = true; if (works->anew) works->anew = false, r = Rng(4711); Errand e; if (!ask.empty()) { e = std::move(ask.back()); ask.pop_back(); } l.unlock(); const bool ok = one(e, r); l.lock(); works->busy = false; if (e.who >= 0) { if (e.seat >= 0) e.to = 0; if (!ok) e.to = -1; done.push_back(std::move(e)); } else if (ok) ready_.push_back(std::move(e)); else if (!works->still) works->c.wait_for(l, std::chrono::milliseconds(5)); } });
#else
    (void)one;
#endif
}
People::~People() { if (builder.joinable()) builder.join(); if (works) { { std::lock_guard<std::mutex> l(works->m); works->stop = true; } works->c.notify_all(); works->t.join(); delete works; } }
void People::errands() {      // hands the ways that were found to those who asked
    std::vector<Errand> d; if (works) { std::unique_lock<std::mutex> l(works->m); const bool go = !ask.empty() || ready_.size() < 40; if (go) works->c.notify_one(); if (go && works->still) works->idle.wait_for(l, std::chrono::seconds(5), [&] { return ask.empty() && ready_.size() >= 40 && !works->busy; }); d.swap(done); } for (auto& e : d) { if (e.round != round || e.who >= int(all.size())) continue; Folk& f = all[size_t(e.who)]; if (!f.on || f.id != e.id) continue; f.asked = false;
        if (e.seat >= 0) { if (f.seat != e.seat) continue; if (e.to < 0) { seats[size_t(e.seat)].by = -1; f.seat = -1; nSit--; if (f.act != Folk::WALK) { f.goal = -1; f.left = .3f; } continue; } f.way = std::move(e.way); f.way.push_back(seats[size_t(e.seat)].front); f.at = 1; f.goal = -1; f.act = Folk::WALK; f.stuck = f.wait = f.think = 0; continue; }
        if (e.to < 0 || (f.beside && !level(e.way))) { f.left = .5f; continue; } f.way = std::move(e.way); f.way.push_back(goals[size_t(e.to)].p); f.at = 1; f.goal = e.to; f.act = Folk::WALK; f.stuck = f.wait = f.think = 0; }
}
float People::sitters() const { return now.weather == W_WET || falls(now.weather) || snows(now.weather) || now.weather == W_WHITE ? 0 : (.13f * smoothstep(4, 18, warmth(now)) + .19f * smoothstep(17, 24, warmth(now))) * (now.hour > 7.5f && now.hour < 21 ? 1 : .25f); }      // which part of all
bool People::toSeat(Folk& f) {      // a free seat not far from here, if there are fewer sitting than there should be
    if (!works || f.asked || f.seat >= 0 || f.lead >= 0 || seats.empty() || nSit >= int(sitters() * nOn)) return false; const int me = int(&f - &all[0]); for (auto& o : all) if (o.on && o.lead == me) return false; const int n = nav.nearest(f.p, 20); if (n < 0) return false;
    const bool sun = lawns() && g.f() < .62f; for (int t = 0; t < (sun ? 120 : 40); t++) { const int s = g.i(int(seats.size())); Seat& q = seats[size_t(s)]; const float d = length(q.p - f.p); if (q.by >= 0 || (sun && q.kind != 2) || !suits(f, q) || g.f() * 1.6f > q.w || d > 260 || g.f() > std::exp(-d / 110)) continue; q.by = me; f.seat = s; nSit++; Errand e; e.who = me; e.id = f.id; e.round = round; e.at = n; e.p = f.p; e.seat = s; e.end = q.node; f.asked = true; std::lock_guard<std::mutex> l(works->m); ask.push_back(std::move(e)); return true; } return false;
}
int People::slot() { for (size_t k = 0; k < all.size(); k++) if (!all[k].on) return int(k); all.emplace_back(); return int(all.size()) - 1; }
void People::leave(Folk& f) { if (f.seat >= 0) { seats[size_t(f.seat)].by = -1; nSit--; } f.seat = -1; f.on = false; f.lead = -1; nOn--; const int me = int(&f - &all[0]); for (auto& o : all) if (o.on && o.lead == me) { o.lead = -1; o.goal = -1; next(o); } }
bool People::level(const std::vector<vec3>& w) const { for (size_t i = 1; i < w.size(); i++) { const vec3 d = w[i] - w[i - 1]; const int n = int(length(d) / .4f) + 1; for (int k = 0; k <= n; k++) { const Nav::Cell* c = nav.under(w[i - 1] + d * (float(k) / n), 1.2f); if (c && c->kind == Nav::STAIR) return false; } } return true; }
void People::beside(Folk& f) { const float q = hashf(int(f.id), 95); f.beside = f.goal < 0 || q > .05f || falls(now.weather) || snows(now.weather) || !level(f.way) ? 0 : q < .032f ? 1 : 2; if (f.beside) { f.pace = std::min(f.pace, 1.35f); f.hold = f.beside == 1 ? Folk::BIKE : Folk::CASE; f.arm = 1; } }      // one in thirty pushes a bicycle, one in fifty has a suitcase, when there are no stairs on the way
bool People::lawns() const { return warmth(now) > 17 && sitters() > 0; }
int People::wears(Folk& f) { if (!f.wears) { PersonDraw d; dress(d, f.id, warmth(now), falls(now.weather)); f.wears = uint8_t(1 | (d.tote ? 2 : 0) | (d.low > 1 ? 4 : 0)); } return f.wears; }
bool People::suits(Folk& f, const Seat& q) { return (q.kind != 2 || lawns()) && (!q.kind || !(wears(f) & 4)); }
void People::sit(Folk& f, int s) { Seat& q = seats[size_t(s)]; q.by = int(&f - &all[0]); f.seat = s; nSit++; f.act = Folk::SIT; f.down = 1; f.fade = 1; f.up = false; f.from = q.front; f.p = f.was = q.p; f.yaw = q.yaw; f.v = 0; f.lead = -1; f.left = g.range(120, 1500); f.way.clear(); }
// somebody new. anywhere: in the middle of a way, for the first time the place is filled; else out of a door the camera does not see
bool People::start(Folk& f, bool anywhere) {
    const uint32_t id = uint32_t(++made); const int me = int(&f - &all[0]); std::vector<vec3> keepWay; f = Folk(); f.id = id; Rng r(id * 31 + 5); f.pace = clampf(1.36f + .19f * r.gauss(), 1.f, 1.8f); f.keep = r.range(.1f, 1); f.phase = r.f(); f.yaw = r.f() * 2 * PI; f.think = r.f() * .4f;
    if (anywhere && !seats.empty() && sitters() > 0 && nSit < int(sitters() * most() * .8f)) { const bool sun = lawns() && g.f() < .62f; for (int n = 0; n < (sun ? 90 : 30); n++) { const int s = g.i(int(seats.size())); if (seats[size_t(s)].by >= 0 || (sun && seats[size_t(s)].kind != 2) || !suits(f, seats[size_t(s)]) || g.f() * 1.6f > seats[size_t(s)].w) continue; f.on = true; nOn++; sit(f, s); f.beside = seats[size_t(s)].kind == 2 && hashf(int(f.id), 96) < .5f ? 3 : 0; return true; } }
    if (works && !anywhere) { std::unique_lock<std::mutex> l(works->m); for (size_t k = 0; k < ready_.size(); k++) { const Goal& a = goals[size_t(ready_[k].from)]; if (seen(a.p, a.kind == 2 ? 1e9f : 35)) continue; f.way = std::move(ready_[k].way); f.goal = ready_[k].to; f.way.push_back(goals[size_t(f.goal)].p); ready_.erase(ready_.begin() + long(k)); l.unlock(); f.at = 1; f.p = f.was = a.p; const vec3 d = f.way[1] - f.p; f.yaw = std::atan2(d.y, d.x); f.v = f.pace * .7f; f.on = true; nOn++; beside(f); if (!f.beside && g.f() < .5f) toSeat(f); return true; } if (!ready_.empty() && turn % 60 == 0) ready_.erase(ready_.begin()); return false; }
    for (int n = 0; n < 6; n++) { const Goal* a = nullptr; int k = -1; if (anywhere) { k = std::min(int(goals.size()) - 1, int(std::lower_bound(sum.begin(), sum.end(), g.f() * sum.back()) - sum.begin())); } else k = pick(feet, true); if (k < 0) continue; a = &goals[size_t(k)]; const int to = pick(a->p, false); if (to < 0 || to == k || !trip(f, a->node, to)) continue;
        f.p = a->p; if (anywhere) { float L = 0; for (size_t i = 1; i < f.way.size(); i++) L += length(f.way[i] - f.way[i - 1]); float u = g.f() * L; for (size_t i = 1; i < f.way.size(); i++) { const float l = length(f.way[i] - f.way[i - 1]); if (u < l || i + 1 == f.way.size()) { f.p = mix(f.way[i - 1], f.way[i], l > 0 ? clampf(u / l, 0, 1) : 0); f.at = int(i); break; } u -= l; } if (auto* c = nav.under(f.p, 1.5f)) f.p.z = c->h(); }
        const vec3 d = f.way[size_t(f.at)] - f.p; f.yaw = std::atan2(d.y, d.x); f.v = f.pace; f.was = f.p; f.on = true; nOn++; beside(f); (void)me; return true; }
    return false;
}
// friends of f, who walk with it
void People::party(Folk& f0, int n) { const int me = int(&f0 - &all[0]); for (int k = 1; k < n; k++) { const int s = slot(); Folk& L = all[size_t(me)]; Folk f; f.id = uint32_t(++made); f.on = true; f.lead = me; f.side = int8_t(k & 1 ? 1 : -1); f.act = L.act; f.yaw = L.yaw; f.pace = L.pace; f.phase = hashf(int(f.id), 3); f.v = L.v; f.think = .2f * k; const vec3 q = L.p + vec3{-std::sin(L.yaw), std::cos(L.yaw), 0} * (.72f * f.side); f.p = nav.under(q) ? q : L.p; f.was = f.p; all[size_t(s)] = f; nOn++; } }
void People::next(Folk& f) {      // what now?
    const int n = nav.nearest(f.p, 20); if (f.goal >= 0 && goals[size_t(f.goal)].kind == 2 && f.act == Folk::WALK && length(vec2{f.p.x - feet.x, f.p.y - feet.y}) > 4) { f.act = g.f() < .5f ? Folk::PHONE : Folk::STAND; for (auto& o : all) if (o.on && o.lead == int(&f - &all[0])) { f.act = Folk::TALK; break; } f.left = f.act == Folk::TALK ? g.range(60, 420) : g.range(15, 120); f.aim = f.p + vec3{std::cos(f.yaw), std::sin(f.yaw), 0}; return; }
    if (f.seat >= 0 && f.act == Folk::WALK && !f.asked) {      // before the seat: turn round and sit down
        const Seat& q = seats[size_t(f.seat)]; if (length(vec2{q.front.x - f.p.x, q.front.y - f.p.y}) < 1) { f.act = Folk::SIT; f.v = 0; f.down = 0; f.up = false; f.from = f.p; f.left = g.range(120, 1300); f.way.clear(); return; } seats[size_t(f.seat)].by = -1; f.seat = -1; nSit--; }
    if (f.goal < 0 && !f.beside && g.f() < .6f && toSeat(f)) { f.left = 5; f.act = Folk::STAND; return; }
    if (works) { if (n < 0) { f.gone = true; return; } if (!f.asked) { Errand e; e.who = int(&f - &all[0]); e.id = f.id; e.round = round; e.at = n; e.p = f.p; f.asked = true; std::lock_guard<std::mutex> l(works->m); ask.push_back(std::move(e)); } f.left = 5; f.act = Folk::STAND; return; }
    for (int k = 0; k < 5; k++) { const int to = pick(f.p, false); if (to >= 0 && trip(f, n, to)) return; } f.left = 5; f.act = Folk::STAND;
}
// one step that way if the ground allows it
bool People::step(Folk& f, vec2 d, float s) {
    const vec3 q{f.p.x + d.x * s, f.p.y + d.y * s, f.p.z}; const Nav::Cell* c = nav.under(q, .5f); if (!c) return false; if (c->kind == Nav::LAWN && !f.grass) { const Nav::Cell* a = nav.under(f.p, .5f); if (a && a->kind != Nav::LAWN) return false; } if (c->room < 5 && s > 1e-4f) { const Nav::Cell* a = nav.under(f.p, .5f); if (a && c->room < a->room && c->room < (f.plain > 0 ? 2 : 4)) return false; }
    f.p = q; const float z = nav.height({q.x, q.y, c->h()}); f.slope = s > 1e-3f ? mixf(f.slope, clampf((z - f.p.z) / s, -.7f, .7f), .15f) : f.slope; f.p.z = mixf(f.p.z, z, std::min(1.f, .15f + s * 8)); return true;
}
// others: where shall we be nearest to each other, and when? Gives a push to the side for the direction d and how much slower to go
vec2 People::avoid(Folk& f, vec2 d, float& slow, float dt) {
    vec2 push{0, 0}, apart{0, 0};
    const vec2 vel{std::cos(f.yaw) * f.v, std::sin(f.yaw) * f.v}; const int me = int(&f - &all[0]); auto other = [&](vec2 p, vec2 v, float r, bool friendOf, bool still, bool player = false) {
        const vec2 e{p.x - f.p.x, p.y - f.p.y}, u = v - vel; const float dd = dot(e, e); if (dd > 49 || dd < 1e-6f) return;  const float uu = dot(u, u), ahead = e.x * d.x + e.y * d.y; float t = uu > 1e-3f ? clampf(-dot(e, u) / uu, 0, 3.2f) : 0; const vec2 m = e + u * t; const float near = length(m), R = friendOf ? .55f : r; const float dist = std::sqrt(dd);
        const float body = player ? .95f : .55f; if (dist < body) apart = apart - e * ((body - dist) / dist); if (dist < R) push = push - e * ((R - dist) / dist * 3.f);      // too close now
        if (near < R && t > .02f && ahead > 0 && !friendOf) { vec2 n{d.y, -d.x}; float s = m.x * n.x + m.y * n.y; const bool facing = dot(u, d) < -.6f * f.v - .2f; const float to = std::fabs(s) < .14f ? (facing || still ? 1.f : -1.f) : s > 0 ? -1.f : 1.f; push = push + n * (to * (R - near + .12f) / std::max(.55f, t) * 1.5f); if (t < 1.1f && dist < 1.3f) slow = std::min(slow, clampf((dist - .55f) / .8f, player ? .6f : .15f, 1)); }      // straight at each other: both go to the right
    };
    const int k0 = key(f.p.x, f.p.y); for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { auto it = cell.find(k0 + j * 512 + i); if (it == cell.end()) continue; for (int o : it->second) if (o != me) { const Folk& q = all[size_t(o)]; other({q.p.x, q.p.y}, {std::cos(q.yaw) * q.v, std::sin(q.yaw) * q.v}, f.stuck > 2 ? .42f : .78f, q.lead == me || f.lead == o || (q.lead >= 0 && q.lead == f.lead), q.v < .1f); } }
    if (std::fabs(feet.z - f.p.z) < 1.5f) other({feet.x, feet.y}, pv, f.stuck > 2 ? .70f : 1.25f, false, length(pv) < .1f, true);
    const float al = length(apart); if (al > 1e-4f) step(f, apart * (1 / al), std::min(al * 3 * dt, .02f)); return push;      // too close already: a little apart, whoever one is
}
// which way a crossing leads: it is longer than it is wide
static vec2 across(const Nav& nav, vec3 p, vec2 d, float* far) {      // far: metres to its other side
    int n[2] = {0, 0}, up[2][2] = {{0, 0}, {0, 0}}; for (int k = 0; k < 2; k++) for (int s = -1; s <= 1; s += 2) for (int i = 1; i < 44; i++) { const float l = i * .5f * s; const Nav::Cell* c = nav.under({p.x + (k ? 0 : l), p.y + (k ? l : 0), p.z}, .7f); if (!c || c->kind != Nav::CROSS) break; n[k]++; up[k][s > 0]++; }
    const bool x = std::abs(n[0] - n[1]) < 3 ? std::fabs(d.x) > std::fabs(d.y) : n[0] > n[1]; *far = 2 + .5f * (x ? up[0][d.x > 0] : up[1][d.y > 0]); return x ? vec2{d.x > 0 ? 1.f : -1.f, 0} : vec2{0, d.y > 0 ? 1.f : -1.f};
}
// would somebody at p who goes to d meet a car within so many metres? kerb: before stepping off; else on the way over, where whoever is in a car's way already goes on
static bool carComes(vec2 p, vec2 d, float ahead, bool kerb, bool bold) {
#ifdef HAVE_TRAFFIC
    for (auto& c : movingCars()) { if (c.v < 1 || (c.brake && (kerb || c.v < 4))) continue; const vec2 e{p.x - c.p.x, p.y - c.p.y}; if (dot(e, e) > 90 * 90) continue; const float side = d.x * -c.d.y + d.y * c.d.x; if (std::fabs(side) < .5f) continue;      // along the street with us, not across
        const float to = -(e.x * -c.d.y + e.y * c.d.x) / side, half = (c.hw + .5f) / std::fabs(side); if (to < (kerb ? -half : half) || to > ahead) continue; const float run = -dot(vec2{e.x + d.x * to, e.y + d.y * to}, c.d);      // metres the car has still to go to where the ways cross
        if (run < -c.hl - .5f) continue; const float car = (run - c.hl) / c.v, gone = (run + c.hl) / c.v, in = (to - half) / 1.35f, out = (to + half) / 1.35f; if (car < out + (bold ? .3f : 1.2f) && gone > in - .4f) return true; }
#else
    (void)p; (void)d; (void)ahead; (void)kerb; (void)bold;
#endif
    return false;
}
void People::walk(Folk& f, float dt, bool close) {
    if (f.at >= int(f.way.size())) { next(f); return; }
    // pull the way straight
    f.think -= dt; if (f.think < 0) { f.think = .35f + .1f * hashf(int(f.id), turn); const int last = std::min(int(f.way.size()) - 1, f.at + 9); if (f.plain <= 0) for (int k = last; k > f.at; k--) if (length(f.way[size_t(k)] - f.p) < 26 && nav.clear(f.p, f.way[size_t(k)], .5f, false)) { f.at = k; break; }
        const vec3 t = f.way[size_t(f.at)]; f.aim = t; if (f.plain <= 0 && f.at + 1 < int(f.way.size())) { const vec3 d = t - f.p; const float L = std::sqrt(d.x * d.x + d.y * d.y); const Nav::Cell* c = nav.under(t, 1); const float r = c ? clampf(c->room / 8.f - .6f, 0, 2.2f) * f.keep : 0; if (L > 2 && r > .05f) { const vec3 q = t + vec3{d.y / L, -d.x / L, 0} * r; if (nav.clear(f.p, q, .4f, false)) f.aim = q; } } }
    vec2 d{f.aim.x - f.p.x, f.aim.y - f.p.y}; float L = length(d); const bool more = f.at + 1 < int(f.way.size()); bool round = L < (more ? .3f : .45f); if (more && !round && L < 1) round = nav.clear(f.p, f.way[size_t(f.at + 1)], .5f, true);
    if (round && more && L < .3f && !nav.clear(f.p, f.way[size_t(f.at + 1)], .5f, true)) { const vec3 c = f.way[size_t(f.at)]; if (length(vec2{c.x - f.p.x, c.y - f.p.y}) > .3f) { f.aim = c; f.plain = std::max(f.plain, 1.5f); round = false; d = {c.x - f.p.x, c.y - f.p.y}; L = length(d); } }      // something stands between here and the next corner: first to this corner itself
    if (round) { f.at++; f.think = 0; if (f.at >= int(f.way.size())) { if (f.goal >= 0 && goals[size_t(f.goal)].kind != 2) { if (!seen(f.p, 35)) { f.gone = true; return; } f.goal = -1; } next(f); return; } f.aim = f.way[size_t(f.at)]; d = {f.aim.x - f.p.x, f.aim.y - f.p.y}; L = length(d); } if (L > 1e-3f) d = d * (1 / L);
    // a door the player watches from close by is not gone into: nobody dissolves before one's eyes
    if (f.goal >= 0 && goals[size_t(f.goal)].kind != 2 && f.at + 1 >= int(f.way.size()) && L < 7 && close && seen(goals[size_t(f.goal)].p, 22)) { f.goal = -1; next(f); return; }
    float pace = f.pace; const Nav::Cell* here = nav.under(f.p, .6f); if (here && here->kind == Nav::STAIR) pace = std::min(pace * .74f, 1.0f);
    // at the kerb
    if (here && here->kind != Nav::CROSS) { const Nav::Cell* a = nav.under({f.p.x + d.x * 1.1f, f.p.y + d.y * 1.1f, f.p.z}, .5f); if (a && a->kind == Nav::CROSS) { float far = 0; const vec2 axis = across(nav, {f.p.x + d.x * 1.6f, f.p.y + d.y * 1.6f, f.p.z}, d, &far), mid{f.p.x + axis.x * 6, f.p.y + axis.y * 6}; if (walkSign(mid, axis) < 2 || LEFT(mid, axis) < std::min(20.f, far / 1.4f) || carComes({f.p.x, f.p.y}, axis, far, true, f.wait > 25)) { f.v = std::max(0.f, f.v - 2.4f * dt); f.act = Folk::WAIT; f.wait += dt; f.yaw = turnTo(f.yaw, std::atan2(d.y, d.x), 1.2f * dt); if (f.v > .05f) step(f, {std::cos(f.yaw), std::sin(f.yaw)}, f.v * dt); return; } } }
    if (here && here->kind == Nav::CROSS && carComes({f.p.x, f.p.y}, {std::cos(f.yaw), std::sin(f.yaw)}, 4, false, true)) { f.v = std::max(0.f, f.v - 4 * dt); if (f.v > .05f) step(f, {std::cos(f.yaw), std::sin(f.yaw)}, f.v * dt); return; }
    f.act = Folk::WALK; f.wait = 0;
    float slow = 1; const vec2 push = close ? avoid(f, d, slow, dt) : vec2{0, 0};
    vec2 go = d + push; const float gl = length(go); if (gl > 1e-3f) go = go * (1 / gl); const float want_ = std::atan2(go.y, go.x), off = std::fabs(std::remainder(want_ - f.yaw, 2 * PI)); f.yaw = turnTo(f.yaw, want_, (1.5f + 1.6f * (off > 1)) * dt); const float target = pace * slow * (off > 1.f ? .35f : off > .5f ? .8f : 1); f.v += clampf(target - f.v, -2.6f * dt, 1.3f * dt);
    const vec2 h{std::cos(f.yaw), std::sin(f.yaw)}; const float s = f.v * dt; bool ok = step(f, h, s); if (!ok) for (float a : {.5f, -.5f, 1.f, -1.f, 1.6f, -1.6f}) { const float b = f.yaw + a; if (step(f, {std::cos(b), std::sin(b)}, s * .7f)) { f.yaw = turnTo(f.yaw, b, 2.5f * dt); ok = true; break; } }
    f.plain -= dt; const vec3 c = f.way[size_t(f.at)]; const float gone = length(vec2{c.x - f.p.x, c.y - f.p.y}); if (f.bestAt != f.at || gone < f.best - .25f) f.bestAt = f.at, f.best = gone, f.since = 0; else if ((f.since += dt) > 4) {      // walks, but comes no nearer: back to a corner that can be reached, and from there without short cuts
        const bool again = f.plain > 0; f.since = 0; f.best = 1e9f; f.plain = 8; int to = -1; if (!again) for (int k = std::min(int(f.way.size()) - 1, f.at); k >= std::max(0, f.at - 6); k--) if (nav.clear(f.p, f.way[size_t(k)], .25f, true)) { to = k; break; }
        if (to >= 0) f.at = to; else if (!seen(f.p, 60)) f.p = f.way[size_t(f.at)]; else if (again) f.stuck = 6; f.aim = f.way[size_t(f.at)]; }
    f.stuck = ok && f.v > .25f ? std::max(0.f, f.stuck - 2 * dt) : f.stuck + dt; if (!ok) f.v *= .8f; if (f.stuck > 5) { f.stuck = 0; if (!seen(f.p, 60)) { const int n = nav.nearest(f.p, 20); if (n >= 0) f.p = nav.nodes[size_t(n)].p; } next(f); }
}
// beside or, where it is narrow, behind the one that leads
// whoever stands steps aside for the walker who comes straight at them, or stops too near
bool People::aside(Folk& f, float t) {
    const vec2 e{f.p.x - feet.x, f.p.y - feet.y}; const float l = length(e), pace = length(pv), ahead = pace > .3f ? (e.x * pv.x + e.y * pv.y) / pace : 0, off = pace > .3f ? (e.y * pv.x - e.x * pv.y) / pace : l; if (std::fabs(feet.z - f.p.z) > 1.5f || l < .01f || !(l < .95f || (l < 2.6f && ahead > 0 && std::fabs(off) < .95f))) return false;
    const vec2 to = pace > .3f ? vec2{-pv.y, pv.x} * ((off < 0 ? -1.f : 1.f) / pace) : e * (1 / l); f.v = std::min(1.1f, f.v + 4 * t); if (!step(f, to, f.v * t)) step(f, e * (1 / l), f.v * t); return true;
}
void People::follow(Folk& f, float dt) {
    const Folk& L = all[size_t(f.lead)]; const vec2 h{std::cos(L.yaw), std::sin(L.yaw)}, n{-h.y, h.x}; if (L.act != Folk::WALK && L.act != Folk::WAIT) {      // a circle of friends round the point before the leader
        if (aside(f, dt)) { f.act = L.act; return; }
        int me = 1, n_ = 2; for (auto& o : all) if (o.on && o.lead == f.lead && &o != &f) { n_++; if (&o < &f) me++; } const float R = .42f + .10f * n_, a0 = std::atan2(L.p.y - L.aim.y, L.p.x - L.aim.x); const vec2 c{L.p.x + h.x * R, L.p.y + h.y * R}; const float a = a0 + 2 * PI * me / n_ * 1.f; const vec2 to{c.x + std::cos(a) * R, c.y + std::sin(a) * R}, e{to.x - f.p.x, to.y - f.p.y}; const float l = length(e);
        if (l > .25f) { f.act = Folk::WALK; f.v += clampf(std::min(1.1f, l) - f.v, -2.f * dt, 1.3f * dt); f.yaw = turnTo(f.yaw, std::atan2(e.y, e.x), 3 * dt); if (!step(f, e * (1 / l), f.v * dt)) f.v = 0; } else { f.v = 0; f.act = L.act; f.yaw = turnTo(f.yaw, std::atan2(c.y - f.p.y, c.x - f.p.x), 2.2f * dt); } return; }
    const Nav::Cell* c = nav.under(L.p, .6f); const float w = c ? smoothstep(.9f, 1.5f, c->room / 8.f) : 0, s = f.side * .74f * w, b = -1.05f * (1 - w) - (f.side < 0 ? .12f : .05f); const vec2 to{L.p.x + n.x * s + h.x * b, L.p.y + n.y * s + h.y * b}, e{to.x - f.p.x, to.y - f.p.y}; vec2 want_ = h * L.v + e * 1.1f; if (f.d2 < 80 * 80 && length(want_) > .1f) { float slow = 1; const float l = length(want_); want_ = want_ + avoid(f, want_ * (1 / l), slow, dt) * (l * .8f); const float q = length(want_); if (q > 1e-3f) want_ = want_ * (l * std::max(slow, .4f) / q); } const float v = std::min(length(want_), 2.1f); f.act = L.act;
    if (length(e) > 14) { f.lead = -1; next(f); return; } if (v > .12f) { const float a = std::atan2(want_.y, want_.x); if (length(e) > .3f || L.v > .3f) f.yaw = turnTo(f.yaw, a, 2.4f * dt); f.v += clampf(v - f.v, -2.6f * dt, 1.8f * dt); const vec2 m{std::cos(f.yaw), std::sin(f.yaw)}; if (!step(f, m, f.v * dt)) if (!step(f, normalize(want_), f.v * dt) && !step(f, h, f.v * dt)) { f.v *= .7f; if (!seen(f.p, 70)) f.p = L.p; } } else { f.v = std::max(0.f, f.v - 2 * dt); f.yaw = turnTo(f.yaw, L.yaw, dt); }
}
// which clip lies over the gait, and what the right hand does
void People::body(Folk& f, float t) {
    const uint32_t own = hash2(int(f.id), 41); uint8_t want_ = Folk::GAIT; const int self = int(&f - &all[0]);
    if (f.act == Folk::SIT) { const int kind = seats[size_t(f.seat)].kind, four = int(own >> 3 & 3); static const uint8_t LAWN[8] = {0, 1, 3, 2, 3, 0, 3, 1}; want_ = uint8_t(kind == 2 ? Folk::LAWN0 + LAWN[own >> 3 & 7] : four == 3 ? (kind ? Folk::STEP2 : Folk::BENCH2) : Folk::SIT0 + four + 3 * kind); }
    else if (f.v < .15f && f.act == Folk::TALK) { const int L = f.lead >= 0 ? f.lead : self; int n = 1, me = 0; for (size_t k = 0; k < all.size(); k++) if (all[k].on && all[k].lead == L) { if (int(k) == self) me = n; n++; } want_ = int(hash2(int(clock / 7 + L * .37f), L) % uint32_t(n)) == me && !f.beside && !(wears(f) & 2) ? (own & 16 ? Folk::SPEAK2 : Folk::SPEAK) : own & 32 && !f.beside && !(wears(f) & 2) ? Folk::LISTEN2 : Folk::LISTEN; }      // one speaks, the others listen
    else if (f.v < .15f) { static const uint8_t W[8] = {Folk::GAIT, Folk::IDLE, Folk::IDLE2, Folk::IDLE2, Folk::IDLE2, Folk::IDLE3, Folk::IDLE3, Folk::IDLE}; want_ = W[hash2(int(clock / 24 + hashf(int(f.id), 43)), int(own)) & 7]; if (want_ == Folk::IDLE3 && (f.beside || wears(f) & 2)) want_ = Folk::IDLE2; }      // after a while the weight goes to the other leg
    if (f.act == Folk::SIT) { f.pose = want_; f.fade = f.down * f.down * (3 - 2 * f.down); } else if (f.pose != want_) { f.fade -= t * 2.4f; if (f.fade <= 0) { f.fade = 0; f.pose = want_; } } else if (want_ != Folk::GAIT) f.fade = std::min(1.f, f.fade + t * 2.4f);
    const float q = float(own >> 8 & 1023) / 1024; const bool alone = f.lead < 0; uint8_t h = falls(now.weather) && q < (now.weather == W_MIST ? .35f : .82f) && f.act != Folk::SIT ? Folk::UMBRELLA : f.act == Folk::PHONE ? Folk::PHONING : f.act == Folk::SIT ? (q < .45f ? Folk::PHONING : Folk::NOTHING) : q < .10f && alone ? Folk::PHONING : q < .14f && alone ? Folk::CALLING : q < .24f ? Folk::CUP : q < .33f ? Folk::STRAP : Folk::NOTHING; if (f.pose == Folk::SPEAK || f.pose == Folk::SPEAK2 || f.pose == Folk::LISTEN2 || f.pose >= Folk::BENCH2) h = Folk::NOTHING; if (f.beside == 1 || f.beside == 2) h = f.beside == 1 ? Folk::BIKE : Folk::CASE;
    if (h == f.hold) f.arm = std::min(1.f, f.arm + (h ? t * 1.6f : 0)); else if ((f.arm -= t * 1.6f) <= 0) { f.arm = 0; f.hold = h; }
}
bool People::near(vec2 p, float r) const { for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { auto it = cell.find(key(p.x, p.y) + j * 512 + i); if (it != cell.end()) for (int k : it->second) { const Folk& f = all[size_t(k)]; if (f.on && (f.p.x - p.x) * (f.p.x - p.x) + (f.p.y - p.y) * (f.p.y - p.y) < r * r) return true; } } return false; }
void People::again() { all.clear(); for (auto& s : seats) s.by = -1; nOn = nSit = tries = 0; full = false; round++; shown.clear(); index_.clear(); }
bool People::stale(const Moment& m) const { if (!full) return false; const float jump = std::fabs(m.hour - placed.hour); return int(m.day) != int(placed.day) || (jump > .35f && jump < 23.6f); }
void People::stage(const Moment& m, vec3 e) { if (!built || want == OFF) return; again();
#ifndef __EMSCRIPTEN__
    if (goals.empty()) return; if (!works) work(); { std::unique_lock<std::mutex> l(works->m); works->still = true; works->c.notify_one(); works->idle.wait_for(l, std::chrono::seconds(5), [&] { return ask.empty() && ready_.size() >= 40 && !works->busy; }); ask.clear(); done.clear(); ready_.clear(); works->anew = true; }
#endif
    g = Rng{77}; made = 0; clock = 0; turn = 0; for (int k = 0; k < 400 && !full; k++) step(m, e, {0, 0, -99}, {0, 0}, 1 / 30.f); }
void People::step(const Moment& m, vec3 e, vec3 ft, vec2 vel, float dt) {
    if (!ready()) {      // wanted for the first time: the map and the places are read beside the game, a moment later they are there
        if (want == OFF || !world || builder.joinable()) return; const World* w = world; world = nullptr;
#ifndef __EMSCRIPTEN__
        builder = std::thread([this, w] { build(*w, *col); }); return;
#else
        build(*w, *col);
#endif
    }
#ifdef HAVE_TRAFFIC
    peopleNear = [](vec2 p, float r) { return gPeople.near(p, r); };      // cars stop for them
#endif
    if (goals.empty()) return; const Moment before = now; now = m; eye = e; feet = ft; pv = vel; clock += dt; turn++; errands(); if (want == OFF) { if (nOn) { again(); } full = false; return; }
    // the day or the hour was put on or back: the others are those of that hour now, not of the old one. While somebody still turns the clock they wait; behind the open menu they change at once
    held = m.day == before.day && m.hour == before.hour ? held + dt : 0; if (full && stale(m) && (dt <= 0 || held > .4f)) again(); if (!full && !nOn) placed = m;
    if (!works) work();
    // how many there should be; the streets and the campus each by their own clock
    const float n = most() * (.5f * crowd(m, true) + .5f * crowd(m, false)); const int N = int(n); if (!full) { static double last = 0, most_ = 0, gap = 0; static int n_ = 0; const double t0 = nowSeconds(); if (!tries) most_ = gap = 0, n_ = 0; else gap = std::max(gap, t0 - last); last = t0; n_++;
        for (int k0 = 0; k0 < 12 && !full; k0++) { if (nOn >= N || ++tries > N * 3) { full = true; tries = 0; break; }      // twelve a picture: nobody notices, and the game does not halt
        const int k = slot(); if (start(all[size_t(k)], true) && all[size_t(k)].act == Folk::WALK) { const float q = g.f(); party(all[size_t(k)], q < .64f ? 1 : q < .92f || all[size_t(k)].beside ? 2 : 3); } } most_ = std::max(most_, nowSeconds() - t0); if (full) fprintf(stderr, "people: %d about, placed in %d pictures, at most %.1f ms in one; longest from picture to picture meanwhile %.0f ms\n", nOn, n_, most_ * 1e3, gap * 1e3); }
    else if (nOn < N && turn % 6 == 0) { const int k = slot(); if (start(all[size_t(k)], false)) { const float q = g.f(); party(all[size_t(k)], q < .64f ? 1 : q < .92f || all[size_t(k)].beside ? 2 : 3); } }
    for (auto& c : cell) c.second.clear(); for (size_t k = 0; k < all.size(); k++) { Folk& f = all[k]; if (!f.on) continue; const vec3 q = f.p - eye; f.d2 = dot(q, q); bool in = f.d2 < 100 * 100; if (!in && f.act == Folk::WALK) { const Nav::Cell* c = nav.under(f.p, .6f); in = c && c->kind == Nav::CROSS; } if (in) cell[key(f.p.x, f.p.y)].push_back(int(k)); }
    for (size_t k = 0; k < all.size(); k++) { Folk& f = all[k]; if (!f.on) continue; f.dt += dt; f.foot = -1;  const bool close = f.d2 < 80 * 80; const int every = close ? 1 : f.d2 < 200 * 200 ? 3 : 12; if (every > 1 && (turn + int(k)) % every) continue; const float t = std::min(f.dt, .5f); f.dt = 0; if (t <= 0) continue; const vec3 a = f.p; f.was = f.p; f.yaw0 = f.yaw;
        if (f.act == Folk::SIT) { const Seat& q = seats[size_t(f.seat)]; f.v = 0; if (f.down <= 0 && !f.up) { f.yaw = turnTo(f.yaw, q.yaw, 2.6f * t); f.p = f.p + (q.front - f.p) * (1 - std::exp(-t * 3)); f.from = f.p; if (std::fabs(std::remainder(q.yaw - f.yaw, 2 * PI)) < .06f) f.down = 1e-3f; }
            else { f.left -= t; if ((f.left < 0 && !(f.beside && f.d2 < 60 * 60)) || sitters() == 0) f.up = true; f.down = clampf(f.down + (f.up ? -t : t) / 1.5f, 0, 1); f.yaw = turnTo(f.yaw, q.yaw, t); const float u = f.down * f.down * (3 - 2 * f.down); f.p = mix(f.from, q.p, u); if (f.up && f.down <= 0) { seats[size_t(f.seat)].by = -1; f.seat = -1; nSit--; f.goal = -1; f.act = Folk::STAND; f.left = 0; f.beside = 0; } } }
        else if (f.lead >= 0) { if (!all[size_t(f.lead)].on) { f.lead = -1; next(f); } else follow(f, t); }
        else if (f.act == Folk::WALK || f.act == Folk::WAIT) walk(f, t, close);
        else { if (!aside(f, t)) f.v = std::max(0.f, f.v - 2.4f * t); if ((f.left -= t) < 0) { f.goal = -1; next(f); } }
        if (f.act != Folk::SIT && f.act != Folk::STAND && std::fabs(f.p.x - feet.x) < .8f && std::fabs(f.p.y - feet.y) < .8f) { const float v = f.v; f.v = std::max(v, .6f); aside(f, t); f.v = v; }      // the player walks into them from behind, or their friend pulls them there: a step to the side whatever they are doing
        if (f.gone) { const int me = int(k); for (auto& o : all) if (o.on && o.lead == me) { o.on = false; o.lead = -1; nOn--; } leave(f); continue; }
        const float s = length(vec2{f.p.x - a.x, f.p.y - a.y}); f.lean = {f.p.x - a.x, f.p.y - a.y}; if (s > 0 && s < 1.5f) { const float to = f.phase + s / (2 * (.36f + .26f * std::max(f.v, .3f))); f.foot = to >= 1 ? 0 : f.phase < .5f && to >= .5f ? 1 : -1; f.phase = to - std::floor(to); f.roll += s / .335f; }
        body(f, t);
        // eyes: along the way, now and then at somebody or something
        f.left -= f.act == Folk::WALK ? t : 0; if (f.act == Folk::WALK && f.left < 0) { f.left = 1.5f + 5 * hashf(int(f.id), turn); f.lookTo = hashf(turn, int(f.id)) < .55f ? 0 : (hashf(turn + 9, int(f.id)) - .5f) * 1.5f; } if (f.lead >= 0 && hashf(int(clock * .35f), int(f.id)) < .4f) { f.lookTo = -.9f * f.side; if (hashf(int(clock * .35f) + 5, f.lead) < .6f) all[size_t(f.lead)].lookTo = .85f * f.side; } f.look += (f.lookTo - f.look) * (1 - std::exp(-t * 3.5f));
    }
}
// ---- shown ----------------------------------------------------------------------------------------------------------------
void People::draw(const Camera& cam, std::vector<PersonDraw>& to, bool still) {
    drawn = 0; if (want == OFF || !nOn) return; static std::vector<std::pair<float, int>> o; o.clear(); const vec3 dir = cam.dir(); const float wide = std::cos(std::min(1.5f, cam.fov * PI / 180 * .95f));
    for (size_t k = 0; k < all.size(); k++) { const Folk& f = all[k]; if (!f.on) continue; const vec3 d = f.p + vec3{0, 0, 1} - cam.p; const float L = length(d); if (L > 260) continue; const bool in = dot(d, dir) > wide * L || L < 4; if (!in && L > 25) continue; o.push_back({in ? L : L + 60, int(k)}); }
    const size_t most = 120 - std::min<size_t>(to.size(), 100); if (o.size() > most) { std::nth_element(o.begin(), o.begin() + long(most), o.end()); o.resize(most); }
    const float T = warmth(now); std::vector<char> used(shown.size(), 0); std::map<int, size_t>& at = index_; for (auto& q : o) {
        const Folk& f = all[size_t(q.second)]; PersonDraw d; auto it = at.find(q.second); size_t s; bool fresh = false; if (it == at.end() || shown[it->second].id != f.id) { if (it != at.end()) s = it->second; else { s = 0; while (s < shown.size() && shown[s].who >= 0) s++; if (s == shown.size()) { shown.emplace_back(); shown[s].b = std::make_shared<Bones>(); used.push_back(0); } } shown[s].who = q.second; shown[s].id = f.id; at[q.second] = s; fresh = true; } else s = it->second; Shown& S = shown[s]; used[s] = 1; S.age = 0;
        PersonIn in; in.speed = f.v; in.phase = f.phase; in.time = clock * (.92f + .16f * hashf(int(f.id), 6)) + f.id * 1.7f; in.lookYaw = f.look; static int CL[Folk::POSES], AR[8]; static bool named = false; if (!named) { named = true; const char* A[Folk::POSES] = {"", "wait", "listen", "talk", "sit_bench_a", "sit_bench_b", "sit_bench_c", "sit_step_a", "sit_step_b", "sit_step_c", "wait_lean", "wait_pockets", "listen_folded", "talk_lean", "sit_bench_d", "sit_step_d", "lawn_a", "lawn_b", "lawn_c", "lie_a"}; const char* B[8] = {"", "arm_phone", "arm_call", "arm_cup", "arm_umbrella", "arm_strap", "arm_bike", "arm_case"}; for (int k = 0; k < Folk::POSES; k++) CL[k] = personClip(A[k]); for (int k = 0; k < 8; k++) AR[k] = personClip(B[k]); }
        if (f.pose && CL[f.pose] >= 0) { in.clip = CL[f.pose]; in.clipW = f.fade; if (f.fade >= 1) in.phase = in.time / personClipTime(in.clip); } if (f.hold && AR[f.hold] >= 0) { in.over = AR[f.hold]; in.overW = f.arm * f.arm * (3 - 2 * f.arm); if (f.hold == Folk::PHONING) { in.lookPitch = -.62f * in.overW; in.lookYaw *= 1 - in.overW; } }
        in.build = personOf(f.id); in.swing = .45f + .6f * hashf(int(f.id), 91); in.toe = .05f + .11f * hashf(int(f.id), 93); if (f.pose == Folk::IDLE || f.pose == Folk::IDLE2 || f.pose == Folk::LISTEN) in.hang = .55f + .45f * hashf(int(f.id), 94); in.laden = f.act != Folk::SIT && !f.beside && wears(all[size_t(q.second)]) & 2; if (!f.beside) in.elbow = -.16f + .42f * hashf(int(f.id), 95) * (f.pose == Folk::GAIT ? 1 : .4f); in.stoop = f.pose >= Folk::LAWN0 ? 0 : (in.build == 4 || in.build == 7 ? .10f + .18f * hashf(int(f.id), 92) : -.03f + .12f * hashf(int(f.id), 92)) + (f.hold == Folk::PHONING ? .07f * f.arm : 0); if (fresh || still || q.first < 40 || (turn + int(s)) % 2 == 0) { if (!fresh) d.before = *S.b; personPose(in, d.now); if (fresh || still) d.before = d.now; *S.b = d.now; } else d.now = d.before = *S.b;
        d.at = f.p; d.at0 = fresh || still ? f.p : f.was; d.yaw = f.yaw; d.yaw0 = fresh || still ? f.yaw : f.yaw0;
        dress(d, f.id, T, falls(now.weather)); if (f.act == Folk::SIT && f.down > .4f) d.tote = false; if (d.tote && !f.beside) personTote(d.now, d.build), personTote(d.before, d.build); if (f.beside == 3) { d.beside = 3; d.bag = d.tote = d.tail = false; static const vec3 C[6] = {{.62f, .58f, .50f}, {.10f, .13f, .24f}, {.50f, .10f, .09f}, {.30f, .36f, .42f}, {.68f, .66f, .62f}, {.16f, .26f, .22f}}; d.bagC = C[f.id % 6]; personBeside(d.now, 0, 0, 0); personBeside(d.before, 0, 0, 0); } else if (f.beside) { d.beside = f.beside; d.bag = d.tote = d.tail = false; const vec3 h{std::cos(f.yaw), std::sin(f.yaw), 0}, s_ = f.p + vec3{h.y, -h.x, 0} * .5f; float z[2]; for (int k = 0; k < 2; k++) { const vec3 a = s_ + h * (f.beside == 2 ? -.56f : k ? .60f : -.42f); z[k] = f.p.z; if (const Nav::Cell* c = nav.under(a, .5f)) z[k] = nav.height({a.x, a.y, c->h()}); } const float up = (z[1] - z[0]) / 1.02f, lift = ((z[0] + z[1]) / 2 - f.p.z) / d.height; personBeside(d.now, up, lift, f.roll); personBeside(d.before, up, lift, still ? f.roll : f.roll - f.v / 60 / .335f); } d.thing = f.arm < .3f ? 0 : f.hold == Folk::PHONING || f.hold == Folk::CALLING ? 1 : f.hold == Folk::CUP ? 2 : f.hold == Folk::UMBRELLA ? 3 : 0; to.push_back(d); drawn++; }
    for (size_t s = 0; s < shown.size(); s++) if (shown[s].who >= 0 && !used[s] && ++shown[s].age > 2) { at.erase(shown[s].who); shown[s].who = -1; }
}
