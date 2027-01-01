// See online.h.
#include "cook.h"
#include "online.h"
#include "finite.h"
#include "out.h"
#include "emotes.h"
#include "ring.h"
#include "flags.h"
#include "look.h"
#include "inside.h"
#include "people.h"
#include "interact.h"
#include "desk.h"
#include "places.h"
#include "mapview.h"
#include "panel.h"
#include "sound.h"
#include <algorithm>
#include "ownhead.h"
#include <cmath>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
Others gOthers;
static float turned(float a) { return std::remainder(a, 2 * PI); }
static void speakOn(Lips& l, const float* b, bool on, float dt, int id, float talks, double now) { static const float none[4] = {0}; if (!on) b = none; l.step(b[0], b[1], b[2], b[3], dt); l.lift(std::max(talks > .01f ? talks * browTalks(id, now) : 0.f, use::waves(id) ? 1.f : 0.f), dt); }
static Lips chewing(Lips l, int id) { l.jaw = std::max(l.jaw, desk::jaw(uint32_t(id))); return l; }      // who eats
static float flat(vec3 a) { return std::sqrt(a.x * a.x + a.y * a.y); }
static bool fine(vec3 p) { return isNumber(p.x) && isNumber(p.y) && isNumber(p.z) && std::fabs(p.x) < 5000 && std::fabs(p.y) < 5000 && std::fabs(p.z) < 2000; }      // no other number, "not a number" included, may come near the walls
// ---- what the server tells ------------------------------------------------------------------------------------------------
void Others::begin(const Bvh& c, const std::string& file) { col = &c; navFile = file; }
void Others::clock(double unixNow, double here) { if (!isNumber(unixNow) || !(unixNow > 1)) return; aim_ = unixNow - here; if (!timed || std::fabs(aim_ - off_) > .25) off_ = aim_; timed = true; now = here + off_; }
void Others::look(int id, const PersonDraw& d) { if (id <= 0) return; Guest& g = all[id]; g.id = id; g.look = d; g.dressed = true; if (g.figure >= 0) figs[size_t(g.figure)].wear(d); }
// Between two messages the way is a smooth curve through both places with the speeds they had there; after the last one it goes on a little, slower and slower.
Others::Now Others::between(const Guest& g, double t) {
    Now o; const auto& s = g.way; const int n = int(s.size()); if (!n) return o; const auto stay = [&](const Sample& a) { o.p = a.p; o.v = {}; o.heading = a.heading; o.view = a.view; o.pitch = a.pitch; o.speed = 0; o.state = a.state; };
    const auto vel = [&](int k) { const Sample& a = s[size_t(k)]; vec3 d{0, 0, 0}; int m = 0; const auto add = [&](int q) { if (q < 1 || q >= n || s[size_t(q)].leap) return; const Sample &b = s[size_t(q - 1)], &c = s[size_t(q)]; d += (c.p - b.p) * float(1 / std::max(.01, c.t - b.t)); m++; }; add(k); add(k + 1); if (!m) return vec3{0, 0, 0}; d = d * (1.f / m); const float f = flat(d), to = a.speed < .06f ? 0 : std::min(a.speed, 14.f); if (f > .01f) d.x *= to / f, d.y *= to / f; return d; };
    if (t <= s[0].t) { stay(s[0]); return o; }
    if (t >= s.back().t) { const Sample& a = s.back(); stay(a); const float E = .3f, d = float(std::min(t - a.t, double(E))) / E; if (a.speed > .1f && d < 1) { const vec3 v = vel(n - 1); o.p = a.p + v * (E * (d - d * d / 2)); o.v = v * (1 - d); o.speed = flat(o.v); } return o; }
    int k = n - 2; while (k > 0 && s[size_t(k)].t > t) k--; const Sample &a = s[size_t(k)], &b = s[size_t(k + 1)]; if (b.leap) { stay(a); return o; }
    const float h = float(b.t - a.t), u = float((t - a.t) / (b.t - a.t)), u2 = u * u, u3 = u2 * u; const vec3 m0 = vel(k) * h, m1 = vel(k + 1) * h;
    o.p = a.p * (2 * u3 - 3 * u2 + 1) + m0 * (u3 - 2 * u2 + u) + b.p * (3 * u2 - 2 * u3) + m1 * (u3 - u2); o.v = (a.p * (6 * u2 - 6 * u) + m0 * (3 * u2 - 4 * u + 1) + b.p * (6 * u - 6 * u2) + m1 * (3 * u2 - 2 * u)) * (1 / h); o.speed = flat(o.v);
    o.heading = a.heading + turned(b.heading - a.heading) * u; o.view = a.view + turned(b.view - a.view) * u; o.pitch = mixf(a.pitch, b.pitch, u); o.state = u < .5f ? a.state : b.state; return o;
}
void Others::move(int id, Sample s, double here) {
    if (id <= 0 || !fine(s.p) || !isNumber(s.t) || !isNumber(s.heading) || !isNumber(s.view) || !isNumber(s.pitch) || !isNumber(s.speed) || !(s.t > 1) || !(std::fabs(s.heading) < 100) || !(std::fabs(s.view) < 100) || !(std::fabs(s.pitch) < 4)) return; if (!timed) clock(s.t, here); Guest& g = all[id]; g.id = id; s.real = s.t; s.speed = clampf(s.speed, 0, 14); const double at = here + off_, T = at - late;
    if (g.away) {      // back again: from where they walked about to where they now stand, and not by way of the place where they once left, which is what the server knows of them for the first moment
        g.away = false; g.way.clear(); if (g.leg.no >= 0) { Sample a; a.t = a.real = at - 1; a.p = g.p; a.heading = a.view = g.yaw; g.way.push_back(a); g.woke = at; } g.leg = {}; g.next = {}; g.dodge = {}; }
    if (g.woke >= 0) { if (at < g.woke + .5 && !g.way.empty()) { g.way.resize(1); s.t = std::max(s.t, g.woke + .45); s.leap = true; g.way.push_back(s); return; } g.woke = -1; }
    if (g.way.empty()) { g.off = {}; g.way.push_back(s); return; }
    // how late messages come tells how far behind the clock one has to stay
    if (const float d = float(at - s.real); d > 0 && d < 1) { took += (d - took) * .05f; jitter = std::max(jitter, d); lateTo = clampf(.11f + jitter, .12f, .35f); }
    const Sample l = g.way.back(); if (s.real <= l.real) { if (l.real - s.real < 2) return; g.way.clear(); g.way.push_back(s); return; }
    const vec3 was = between(g, T).p; const double gap = s.real - l.real; const float far = flat(s.p - l.p);
    if ((far > 8 && far > 16 * gap) || (gap > 1.2 && far > 2.5f)) s.leap = true;
    else if (gap > .35 && (l.speed < .1f || gap > 1.2)) { Sample h = l; h.t = std::max(l.t + .01, s.t - std::max(.1, double(far) / 6)); h.real = l.real + 1e-3; h.speed = 0; g.way.push_back(h); }      // stood still until just now
    else if (l.speed > .4f && s.speed > .4f) { const double due = l.t + clampf(2 * far / (l.speed + s.speed), float(.3 * gap), float(2 * gap)), e = s.t - due; if (std::fabs(e) < .15) s.t = due + .2 * e; }      // their messages wait for the server's next round, some longer than others: the way between two and the speed tell better how much time went by
    s.t = std::max(s.t, g.way.back().t + .02); g.way.push_back(s); if (!s.leap) { const vec3 d = was - between(g, T).p; if (length(d) < 8) g.off += d; } if (g.way.size() > 40) g.way.erase(g.way.begin(), g.way.begin() + 20);
}
void Others::away(int id, double since, vec3 p, float heading) {
    if (id <= 0 || !fine(p) || !isNumber(since) || !isNumber(heading) || !(since > 1) || !(std::fabs(heading) < 100)) return; Guest& g = all[id]; g.id = id; if (g.away && g.who.since == since) return; use::left(id); g.away = true; g.who = {id, since, p, heading}; g.leg = {}; g.next = {}; g.way.clear(); g.off = g.woke < 0 && g.show && length(g.p - p) < 3 ? g.p - p : vec3{0, 0, 0}; g.woke = -1; g.dodge = {};
}
void Others::gone(int id) { use::gone(id); own::forget(id); const auto it = all.find(id); if (it == all.end()) return; if (it->second.figure >= 0) owner[size_t(it->second.figure)] = -1; for (auto& s : slots) if (s.id == id) s.id = -1; all.erase(it); }
void Others::giveFace(int id, const uint8_t* rgba, const int8_t* form) {
    const auto keep = [&](std::vector<uint8_t>& f, std::vector<int8_t>& s) { if (rgba && form) f.assign(rgba, rgba + 512 * 512 * 4), s.assign(form, form + 48 * 48 * 3); else f.clear(), s.clear(); };
    if (id == 0) { keep(face, shape); faceSent = false; return; } if (id < 0) return; Guest& g = all[id]; g.id = id; keep(g.face, g.shape); g.sent = false;
    // a megabyte each: of more than a hundred only the nearest keep theirs
    int n = 0; Guest* last = nullptr; for (auto& q : all) if (!q.second.face.empty()) { n++; if (!last || q.second.d2 > last->d2) last = &q.second; } if (n > 100 && last) { std::vector<uint8_t>().swap(last->face); last->shape.clear(); if (last->slot >= 0) slots[size_t(last->slot)].id = -1, last->slot = -1; }
}
// ---- where everybody is ---------------------------------------------------------------------------------------------------
bool Others::open() {
    if (stroll.ready()) return true; if (navFile.empty() || !cameHere(navFile)) return false;
#ifdef __EMSCRIPTEN__
    if (gPeople.chart(navFile)) nav = &gPeople.map();      // one map for them and the passers-by: 20 MB
#else
    own_ = std::make_unique<Nav>(); if (own_->load(navFile)) nav = own_.get();
#endif
    if (nav && stroll.open(*nav)) return true; fprintf(stderr, "no map of the paths: %s\n", navFile.c_str()); navFile.clear(); return false;
}
vec3 Others::wander(const Stroll::Who& w, float* yaw) {
    if (!open()) { if (yaw) *yaw = w.heading; return w.from; }
    Stroll::Leg l; stroll.plan(w, stroll.leg(w, now), l); const Stroll::At a = stroll.at(l, now); if (yaw) *yaw = a.yaw; return a.p;
}
void Others::walkOn(Guest& g, bool may, int& budget, float dt) {
    Stroll::Leg& l = g.leg; if (l.no < 0 || now >= l.end || now < l.begin - 1) { if (g.next.no < 0 && !(may && budget > 0)) { if (l.no >= 0) g.walk = stroll.at(l, now); return; } const int no = stroll.leg(g.who, now); if (g.next.no == no) l = std::move(g.next); else budget--, stroll.plan(g.who, no, l); g.next = {}; }
    if (may && budget > 0 && g.next.no < 0 && now > l.end - 25) { budget--; stroll.plan(g.who, l.no + 1, g.next); }
    if (g.d2 > 70 * 70 && g.d2 < 1e17f && (turn + g.id) % 8) { const float s = g.walk.v * dt; g.walk.p.x += std::cos(g.walk.yaw) * s; g.walk.p.y += std::sin(g.walk.yaw) * s; g.walk.p.z += g.walk.slope * s; if (g.walk.rest >= 0) g.walk.rest += dt; g.walk.left -= dt; } else g.walk = stroll.at(l, now);      // far away they go straight on between two looks at the clock
}
void Others::step(double here, float dt, const Walker* me, const Camera& eye) {
    off_ += std::max(-.05 * dt, std::min(.05 * dt, aim_ - off_)); now = here + off_; turn++; jitter = std::max(.01f, jitter - .004f * dt); late += clampf(lateTo - late, -.06f * dt, .06f * dt); const double T = now - late; const bool walks = [&] { for (auto& q : all) if (q.second.away) return true; return false; }();
    if (walks) open();
    const double t0 = nowSeconds(); int budget = 1000;      // ways are looked for as long as this frame has time for it
    for (auto& q : all) {
        Guest& g = q.second; const float fall = std::exp(-dt * 7); g.off = g.off * fall;
        if (!g.away && g.way.empty()) { g.d2 = 1e18f; continue; }
        if (!g.away) { g.is = between(g, T); g.p = g.is.p + g.off; g.yaw = g.is.heading; while (g.way.size() > 3 && g.way[2].t < T - .5) g.way.erase(g.way.begin()); }
        else if (stroll.ready()) { walkOn(g, nowSeconds() - t0 < .003, budget, dt); if (g.leg.no < 0) { g.d2 = 1e18f; g.yaw = 99; continue; } g.yaw = g.yaw > 50 ? g.walk.yaw : turned(g.yaw + clampf(turned(g.walk.yaw - g.yaw), -5 * dt, 5 * dt)); g.p = g.walk.p + g.off;
            // steps aside for the player, a little and only as far as there is ground
            vec2 to{0, 0}; if (me && !me->flying) { const vec2 e{g.p.x - me->feet.x, g.p.y - me->feet.y}; const float l = length(e); if (l < 1.05f && l > .01f && std::fabs(g.p.z - me->feet.z) < 1.2f) to = e * ((1.05f - l) / l * .8f); } if (g.d2 < 90 * 90) { vec2 q{g.p.x + g.dodge.x, g.p.y + g.dodge.y}; const vec2 was = q; gPeople.push(q, .55f, g.p.z); q = q - was; /* and for those who pass by, stand and talk or sit there: these go round them as well, but not all can */ if (g.walk.v > .2f) { const vec2 h{std::cos(g.walk.yaw), std::sin(g.walk.yaw)}; const float s = clampf(gPeople.wayRound({g.p.x, g.p.y}, h, g.p.z, -g.dodge.x * h.y + g.dodge.y * h.x, g.walk.v), -1.6f, 1.6f); if (s != 0) to = vec2{-h.y, h.x} * s; } if (length(q) > .001f) to = (length(to) > .01f ? to : g.dodge) + q * 1.6f; } const float r = length(to) > length(g.dodge) ? 4.f : 1.5f; vec2 d = g.dodge + (to - g.dodge) * (1 - std::exp(-dt * r)); if (length(d) < .002f) d = {0, 0}; else if (!nav->under({g.p.x + d.x, g.p.y + d.y, g.p.z}, .5f)) d = g.dodge * .9f; g.dodge = d; g.p.x += d.x; g.p.y += d.y; }
        else { g.p = g.who.from; g.yaw = g.who.heading; g.walk = {}; g.walk.rest = 9; g.walk.left = 9; }
        const vec3 e = g.p + vec3{0, 0, 1} - eye.p; g.d2 = dot(e, e);
    }
}
// what a Figure and the pose of the clips need to know of somebody: the same that the player's own walker tells
void Others::drive(Guest& g, const Now& n, float dt, bool first) {
    Walker& w = g.w; if (first) { w = {}; w.phase = hashf(g.id, 31) < .5f ? .3f : .8f; } const bool was = w.onGround(); const float vz = w.vel.z; const int st = n.state & STAND; w.first = false; w.camera = 99; w.stand = st == RISING ? Walker::RISING : st == FALLING ? Walker::FALLING : Walker::GROUND; const bool on = w.onGround();
    w.heading = n.heading; w.view = n.view; w.pitch = n.pitch; w.speed = n.speed; const float k = first ? 1 : 1 - std::exp(-dt * 20); w.vel = w.vel + (n.v - w.vel) * k; if (on) w.vel.z = 0; w.jumped = was && !on && st == RISING && !first; w.landed = !was && on; w.sinceLand += dt; w.air = on ? 0 : w.air + dt; if (w.landed) w.landSpeed = std::max(0.f, -vz), w.sinceLand = 0, w.phase = landsAt(w.phase, n.speed); w.crouch += ((n.state & DUCK ? 1.f : 0.f) - w.crouch) * (first ? 1 : 1 - std::exp(-dt * 10));
    w.feet = g.p; w.ground = g.p.z; if (on && g.d2 < 45 * 45) { const float f = floorUnder(g.p, .55f, .75f); if (f > -1e8f) w.feet.z = f; }      // the messages carry the height the eye goes by, smooth over steps
    const float len = 2 * (.36f + .26f * n.speed) * (1 - .3f * w.crouch), go = std::min(.5f, n.speed * dt); w.stride += (len - w.stride) * std::min(1.f, go * 6); if (first) w.stride = len; if (on && n.speed > .05f) { w.phase += go / w.stride; w.phase -= std::floor(w.phase); } else if (n.speed < .05f) w.phase = std::fabs(std::remainder(w.phase - .3f, 1.f)) < std::fabs(std::remainder(w.phase - .8f, 1.f)) ? .3f : .8f;
}
// ---- who looks at whom ----------------------------------------------------------------------------------------------------
// Eyes go to the loudest voice within five metres, a fifth of a second after it begins, and the head follows: up to 45 degrees, and only where nothing stands between. Who speaks looks at whoever stands nearest before them. Everybody looks away now and then. That somebody has muted another is known to their own page alone and is told to nobody: here it cannot be shown
void Others::heeds(Guest::Heed& h, int id, vec3 eyes, float yaw, bool speaks, float dt) {
    int who = -1; vec3 at; float level = 0; const auto in = [&](vec3 p) { const vec3 d = p - eyes; return flat(d) > .3f && std::fabs(turned(std::atan2(d.y, d.x) - yaw)) < 1.25f && std::fabs(d.z) < 1.5f; };
    if (speaks) { float near = 4; for (auto& e : ears) if (e.first != id) if (const float d = length(e.second - eyes) * (e.first == h.who ? .75f : 1.f); d < near && in(e.second)) near = d, who = e.first, at = e.second, level = 1; }
    else for (auto& v : voices) if (v.id != id) if (const float d = length(v.at - eyes); d < 5 && in(v.at)) if (const float l = v.level / (1 + d) * (v.id == h.who ? 1.4f : 1.f); l > level) level = l, who = v.id, at = v.at;
    if (who >= 0) { if (who != h.who) h.who = who, h.since = 0, h.look = -9; h.since += dt; h.at = at; if (now - h.look > .5) h.look = now, h.free = !col || between(eyes, at) < .1f; }      // some rays twice a second
    const bool on = who >= 0 && h.free && h.since > .16f; if (who < 0 && h.head < .01f && h.eyes < .01f) { h.who = -1; h.eyes = h.head = 0; return; }
    h.eyes += (float(on && (h.since < 1.5f || !looksAway(id + 1, now, speaks))) - h.eyes) * (1 - std::exp(-dt / .018f)); h.head += (float(on) - h.head) * (1 - std::exp(-dt / .3f));
}
void Others::listen(const Camera& eye, float dt) {
    const double t = nowSeconds(); voices.clear(); ears.clear(); const auto hears = [&](float loud, bool fresh, double& said, float& talks) { if (fresh && loud > .08f) said = now; const bool on = now - said < .8 && now >= said; talks += (float(on) - talks) * (1 - std::exp(-dt / .15f)); return on; };
    if (hears(ownTold.most[0], ownTold.on(t), ownSaid, ownTalks) && mine.z > -90) voices.push_back({0, mine, std::max(.15f, ownTold.most[0])});
    for (auto& q : all) { Guest& g = q.second; if (!g.away && !g.way.empty() && g.d2 < 25 * 25 && hears(g.told.most[0], g.told.on(t), g.said, g.talks)) voices.push_back({g.id, mouth(g), std::max(.15f, g.told.most[0])}); }
    if (!voices.empty()) { if (mine.z > -90) ears.push_back({0, mine}); for (auto& q : all) if (Guest& g = q.second; !g.away && !g.way.empty() && g.d2 < 25 * 25) ears.push_back({g.id, mouth(g)}); }
    (void)eye; const auto speaks = [&](int id) { return std::any_of(voices.begin(), voices.end(), [&](auto& v) { return v.id == id; }); };
    for (auto& q : all) { Guest& g = q.second; if (!g.away && g.d2 < 25 * 25 && (!voices.empty() || g.heed.who >= 0)) heeds(g.heed, g.id, mouth(g), g.is.heading, speaks(g.id), dt); }
    if (mine.z > -90 && (!voices.empty() || ownHeed.who >= 0)) heeds(ownHeed, 0, mine, ownYaw, speaks(0), dt);
}
// ---- shown ----------------------------------------------------------------------------------------------------------------
static bool rolls(int id) { for (auto& o : out::others()) if (o.id == id && o.t.kind != out::DRONE) return true; return false; }      // on a board, a stick or a bicycle, or with it at hand
void Others::draw(const Camera& eye, float dt, std::vector<PersonDraw>& to, bool still) {
    if (!still) listen(eye, dt); order.clear(); drawnAs.clear(); const vec3 dir = eye.dir(); const float wide = std::cos(std::min(1.5f, eye.fov * PI / 180 * .95f));
    for (auto& q : all) { Guest& g = q.second; g.drawn = false; if (!g.dressed || g.d2 > 260 * 260 || (g.away && stroll.ready() && g.leg.no < 0) || (!g.away && g.way.empty())) continue; const vec3 d = g.p + vec3{0, 0, 1} - eye.p; const float L = std::sqrt(g.d2); const bool in = dot(d, dir) > wide * L || L < 4; if (in || L < 25) order.push_back({in ? L : L + 60, &g}); }
    const size_t room = size_t(std::max(0, std::min(most, 120 - int(to.size())))); if (order.size() > room) { std::nth_element(order.begin(), order.begin() + long(room), order.end(), [](auto& a, auto& b) { return a.first < b.first; }); order.resize(room); } std::sort(order.begin(), order.end(), [](auto& a, auto& b) { return a.first < b.first; });
    // two of those who have logged out do not stand in each other
    for (size_t i = 0; i < order.size() && order[i].first < 40; i++) { Guest& a = *order[i].second; if (!a.away) continue; for (size_t j = 0; j < order.size() && order[j].first < 45; j++) if (j != i) { const Guest& b = *order[j].second; const vec2 e{a.p.x - b.p.x, a.p.y - b.p.y}; const float l = length(e); if (l > .58f || l < .001f || std::fabs(a.p.z - b.p.z) > 1) continue; const vec2 d = a.dodge + e * ((.58f - l) / l * std::min(1.f, dt * 5)); if (nav && nav->under({a.walk.p.x + d.x, a.walk.p.y + d.y, a.walk.p.z}, .5f)) a.dodge = d; } }
    // the nearest are walked by the gait of the player, whose soles stay where they touch the ground; it has no poses for standing about, which the clips have
    if (figs.size() != size_t(std::max(0, close))) { for (int id : owner) if (id > 0) if (auto it = all.find(id); it != all.end()) it->second.figure = -1; figs.clear(); figs.resize(size_t(std::max(0, close))); owner.assign(figs.size(), -1); }
    { int n = 0; for (auto& q : order) { Guest& g = *q.second; const bool want = n < close && q.first < 45 && !still && (!g.away ? !g.show || g.show->stood < 1.5f /* who stands about has a way of doing it: stand.h */ : g.walk.rest < 0 || g.walk.rest < .7f || g.walk.left < .4f); n += want; g.asked = want; }
      for (size_t k = 0; k < figs.size(); k++) if (owner[k] > 0) { auto it = all.find(owner[k]); const bool in = it != all.end() && it->second.asked && std::any_of(order.begin(), order.end(), [&](auto& q) { return q.second == &it->second; }); if (!in) { if (it != all.end()) it->second.figure = -1; owner[k] = -1; } }
      for (auto& q : order) if (Guest& g = *q.second; g.asked && g.figure < 0) for (size_t k = 0; k < figs.size(); k++) if (owner[k] < 0) { owner[k] = g.id; g.figure = int(k); figs[k].wear(g.look); figs[k].begin(float(g.id % 61) * 1.7f, uint32_t(g.id)); break; } }
    static int CLIP[Stroll::POSES], STAND_[4] /* and for those who only stand: four ways of it, everybody has theirs */, PHONE = -1, CALL = -1; static bool named = false; if (!named) { named = true; personLoad(); CLIP[Stroll::IDLE] = CLIP[Stroll::PHONE] = CLIP[Stroll::CALL] = personClip("wait"); CLIP[Stroll::LEAN] = personClip("wait_lean"); CLIP[Stroll::POCKETS] = personClip("wait_pockets"); STAND_[0] = CLIP[Stroll::IDLE]; STAND_[1] = personClip("wait_pocket"); STAND_[2] = personClip("wait_hip"); STAND_[3] = personClip("wait_clasp"); PHONE = personClip("arm_phone"); CALL = personClip("arm_call"); }
    for (auto& q : order) {
        Guest& g = *q.second; const bool first = !g.show || (g.show->age != turn - 1 && g.show->age != turn); if (!g.show) g.show = std::make_unique<Shown>(); Shown& S = *g.show; if (first) S.how = 0, S.mix = 0;
        Now n = g.is; const int has = g.away ? 0 : use::inHand(g.id); const bool stands = !g.away && n.speed < .05f && !(n.state & 7) && !(n.state & SITS) && (!has || has == 8 || has == 10 || has == 11) /* cup, book, umbrella: one hand. Whoever holds a lance, a camera or a box with sticks stands for that */ && !rolls(g.id); S.stood = stands ? S.stood + dt : 0; if (first && stands) S.stood = 9, S.rest = 1; /* so they stood before one looked */
        const bool gone = !g.away && stances::elsewhere(S.stance, dt, !(stands || (n.state & SITS && !has && !use::waves(g.id) && !use::atTable(g.id))) || g.talks > .01f || g.heed.who >= 0, n.view, n.pitch); S.phone += (float(gone) - S.phone) * (1 - std::exp(-dt * (gone ? 2.f : 5.f))); if (g.away) { const float c = std::cos(g.yaw), s = std::sin(g.yaw); n = {}; n.p = g.p; n.heading = g.yaw; n.speed = g.walk.v; n.v = {c * n.speed, s * n.speed, 0};
            // now and then they look at something, and at the player when they come close
            const int beat = int((now + hashf(g.id, 41) * 5) / 3.5); float look = hashf(g.id, beat) < .55f ? 0 : (hashf(beat, g.id) - .5f) * 1.5f; const vec3 e = eye.p - g.p; if (flat(e) < 4) { const float a = turned(std::atan2(e.y, e.x) - g.yaw); if (std::fabs(a) < 1.3f) look = clampf(a, -1.1f, 1.1f); } g.glance += (look - g.glance) * (1 - std::exp(-dt * 3)); n.view = g.yaw + g.glance; }
        if (g.heed.head > .01f && n.speed < 2) { const vec3 e = g.heed.at - n.p - vec3{0, 0, 1.63f * g.look.height}; const float to = clampf(turned(std::atan2(e.y, e.x) - n.heading), -.79f, .79f), is = clampf(turned(n.view - n.heading), -1.35f, 1.35f) * ::heeds(turned(n.view - n.heading)), h = g.heed.head * .7f; n.view = n.heading + is + (to - is) * h; n.pitch += (clampf(std::atan2(e.z, std::hypot(e.x, e.y)), -.4f, .4f) - n.pitch) * h; if (g.talks < .1f) n.pitch += headNods(g.id, now) * g.heed.head; }
        if (g.talks > .01f) { const vec2 h = headTalks(g.id, now, g.lips); n.view += h.x; n.pitch += h.y; }
        if (vec3 at; const float k = use::lens(g.id, n.p, at, dt)) { const vec3 e = at - n.p - vec3{0, 0, 1.63f * g.look.height}; const float to = turned(std::atan2(e.y, e.x) - n.heading), is = clampf(turned(n.view - n.heading), -1.35f, 1.35f) * ::heeds(turned(n.view - n.heading)), h = k * ::heeds(to); n.view = n.heading + is + (to - is) * h; n.pitch += (std::atan2(e.z, std::hypot(e.x, e.y)) - n.pitch) * h; }
        drive(g, n, dt, first); PersonDraw d = g.look; const float K = std::max(.5f, d.height * d.wide); const bool sits = !g.away && n.state & SITS; const int how = sits ? 3 : g.figure >= 0 ? 1 : 2;
        if (how == 1) { Figure& f = figs[size_t(g.figure)]; f.step(g.w, dt); d = f.d; }
        else {
            const int id = g.id; PersonIn in; in.build = d.build; in.speed = n.speed / K; in.phase = g.w.phase; in.time = float(std::fmod(now, 3600.)) * (.92f + .16f * hashf(id, 6)) + float(id % 97) * 1.7f; in.lookYaw = clampf(turned(n.view - n.heading), -1.35f, 1.35f) * ::heeds(turned(n.view - n.heading)); in.lookPitch = clampf(n.pitch, -1.f, .8f) * .85f * ::heeds(turned(n.view - n.heading)); 
            const float len = std::max(.3f, personStride(in.speed) * K); if (!first && n.speed > .05f && !(n.state & STAND)) { g.w.phase += std::min(.3f, n.speed * dt) * (1 / len - 1 / g.w.stride); g.w.phase -= std::floor(g.w.phase); }      // drive() has counted the steps of the Figure
            if (g.away && n.speed < .05f) { const float w = smoothstep(0, .7f, g.walk.rest) * smoothstep(0, .6f, g.walk.left); in.clip = CLIP[g.walk.pose]; if (const int own = STAND_[d.tote && id % 4 > 1 ? 0 : id % 4] /* no hand in the hip under a bag of cloth */; g.walk.pose == Stroll::IDLE && own >= 0) in.clip = own; if (in.clip >= 0 && w > 0) { in.clipW = w; if (w >= 1) in.phase = in.time / personClipTime(in.clip); } else in.clip = -1;
                if (g.walk.pose >= Stroll::PHONE) { in.over = g.walk.pose == Stroll::PHONE ? PHONE : CALL; in.overW = smoothstep(.6f, 1.6f, g.walk.rest) * smoothstep(.3f, 1.2f, g.walk.left); if (in.over < 0 || in.overW <= 0) in.over = -1; else { if (in.over == PHONE) in.lookPitch = -.62f * in.overW, in.lookYaw *= 1 - in.overW; d.thing = in.overW > .3f; } } }
            if (!g.away) { S.rest += ((S.stood > .5f) - S.rest) * (1 - std::exp(-dt * (S.stood > .5f ? 2.6f : 15.f))); stances::step(S.stance, id, now, dt, !has && !use::waves(id) && !gone, d, [&] { uint32_t b = 0; for (auto& o : order) if (const Guest& h = *o.second; &h != &g && h.show && !h.away && length(h.p - g.p) < 3) b |= 1u << h.show->stance.way; return b; });
                if (const int own = stances::clip(S.stance.way); S.rest > .01f && own >= 0) in.clip = own, in.clipW = smoothstep(0, 1, S.rest) * smoothstep(0, 1, S.stance.on), in.phase = in.clipW < 1 ? in.phase : in.time / personClipTime(own);
                if (S.phone > .01f && PHONE >= 0) in.over = PHONE, in.overW = smoothstep(0, 1, S.phone), in.lookPitch += (-.62f - in.lookPitch) * in.overW, in.lookYaw *= 1 - in.overW, d.thing = S.phone > .3f ? 1 : d.thing; } if (!d.build) in.curl = .06f, in.curlL = .12f;      // as Figure::step has it
            const bool up = d.tote && d.build && toteUp(uint32_t(id)); if (d.build) personManner(in, d, uint32_t(id)); in.laden = d.tote && !up; in.under = up;      // everybody holds themselves in their own way, the same in every browser
            if (first || still || q.first < 60 || use::moves(id) || (turn + id) % 2 == 0) { personPose(in, d.now); if (d.tote) personTote(d.now, d.build, up); } else d.now = S.bones;
            if (sits) {
                const bool step = use::onStep(id); stances::sit(S.sat, id, now, dt, !has && !use::waves(id) && !use::leans(id) && !use::atTable(id) && (step || !gone), step, gone, d, [&] { uint32_t b = 0; for (auto& o : order) if (const Guest& h = *o.second; &h != &g && h.show && !h.away && h.is.state & SITS && length(h.p - g.p) < 1.3f) b |= 1u << h.show->sat.way; return b; });
                PersonIn i; i.build = d.build; i.time = in.time; i.lookYaw = in.lookYaw; i.lookPitch = in.lookPitch; if (S.phone > .01f && PHONE >= 0) i.over = PHONE, i.overW = in.overW, d.thing = in.overW > .3f && !step ? 1 : d.thing; if (step && S.sat.way == stances::LAP && S.sat.on > .35f) d.thing = 1; if (d.build) personManner(i, d, uint32_t(id)); d.tote = false; stances::seated(i, S.sat, false, d.now); if (d.bag) d.bagDown = true, personBagDown(d.now, d.build, -1, 7); } else S.sat = {};
            d.at = sits ? g.p : vec3{g.p.x, g.p.y, g.w.feet.z + (g.p.z - g.w.feet.z) * (n.state & STAND ? 1.f : .5f)}; d.yaw = n.heading; d.noHead = false; if (sits && g.figure >= 0) figs[size_t(g.figure)].forget(); }
        if (const int half = int(g.w.phase * 2) & 1; !still && !first && q.first < 80 && g.d2 < 14 * 14 && !sits && n.speed > .25f && !(n.state & STAND)) soundWalks(uint32_t(g.id), {g.p.x, g.p.y, g.w.feet.z}, n.speed, half == g.trod ? -1 : half), g.trod = half; else g.trod = half;      // a heel comes down at 0 and at .5 of the cycle
        g.w.sit = sits ? 1 : 0; g.w.seat = g.p; use::other(g.id, d, g.w, still ? 0 : dt, sits ? &S.sat : nullptr);      // waves, points, leans back (interact.h)
        // from the one kind of movement into the other within a quarter of a second
        if (S.how && S.how != how) { S.from = S.bones; S.mix = 1; S.dz = clampf(S.at.z - d.at.z, -.4f, .4f); } S.how = how; if (S.mix > 0) { S.mix = std::max(0.f, S.mix - dt / .28f); const float k = smoothstep(0, 1, S.mix); for (int b = 0; b < PB_BONES; b++) for (int e = 0; e < 12; e++) d.now.m[b][e] += (S.from.m[b][e] - d.now.m[b][e]) * k; d.at.z += S.dz * k; }
        const bool jump = first || still || length(S.at - d.at) > 2.5f; d.before = jump ? d.now : S.bones; d.at0 = jump ? d.at : S.at; d.yaw0 = jump ? d.yaw : S.yaw; d.folk = -1; S.bones = d.now; S.at = d.at; S.yaw = d.yaw; S.age = turn; g.drawn = true; g.top = personTop(d); if (!still && q.first < 70) speakOn(g.lips, g.told.most, !g.away && g.told.on(nowSeconds()), dt, g.id, g.talks, now), lifeOn(d, g.id, now, mine.z > -90 ? mine : eye.p, chewing(g.lips, g.id), g.heed.at, g.heed.eyes); drawnAs.push_back(g.id); to.push_back(d); }
    if (!still) { ownTold.taken(); for (auto& q : all) q.second.told.taken(); }
}
// The pictures of faces: written against Renderer::setFace(slot, rgba, shape), Renderer::faceSlots and PersonDraw::face, and doing nothing where a build has none of them.
template <class R> static auto slotsOf(R& r, int) -> decltype(int(r.faceSlots)) { return r.faceSlots; } template <class R> static int slotsOf(R&, long) { return 0; }
template <class R> static auto send(R& r, int slot, const uint8_t* a, const int8_t* b, int) -> decltype(r.setFace(slot, a, b), void()) { r.setFace(slot, a, b); } template <class R> static void send(R&, int, const uint8_t*, const int8_t*, long) {}
template <class D> static auto give(D& d, int slot, int) -> decltype(d.photo = slot, void()) { d.photo = slot; } template <class D> static void give(D&, int, long) {}
void Others::faces(Renderer& r, std::vector<PersonDraw>& to, int mine) {
    const int n = slotsOf(r, 0); if (n < 1) return; if (int(slots.size()) != n) { for (auto& q : all) q.second.slot = -1; slots.assign(size_t(n), {}); faceSent = false; } int sent = 0;      // place 0 is the player's own; a picture takes the card about a millisecond, so there is one in a frame
    if (!face.empty()) { if (!faceSent) { send(r, 0, face.data(), shape.data(), 0); faceSent = true; sent++; } if (mine >= 0 && mine < int(to.size())) give(to[size_t(mine)], 0, 0); }
    std::vector<Guest*> want; for (auto& q : order) if (!q.second->face.empty() && q.first < 45 && int(want.size()) < n - 1) want.push_back(q.second); const auto wanted = [&](const Guest* g) { return std::find(want.begin(), want.end(), g) != want.end(); };
    for (Guest* g : want) { if (g->slot < 0 && !sent) { int k = 1; while (k < n && slots[size_t(k)].id >= 0) k++; if (k == n) for (k = 1; k < n; k++) { auto it = all.find(slots[size_t(k)].id); if (it == all.end() || !wanted(&it->second)) { if (it != all.end()) it->second.slot = -1; break; } } if (k < n) slots[size_t(k)].id = g->id, g->slot = k, g->sent = false; } if (g->slot > 0 && !g->sent && !sent) { send(r, g->slot, g->face.data(), g->shape.data(), 0); g->sent = true; sent++; } }
    const size_t from = to.size() - drawnAs.size(); for (size_t k = 0; k < drawnAs.size(); k++) if (const Guest& g = all[drawnAs[k]]; g.slot > 0 && g.sent && !g.face.empty()) give(to[from + k], g.slot, 0);
}
// ---- name tags --------------------------------------------------------------------------------------------------------------
bool Others::free_(vec3 a, vec3 p) const {      // can one be seen from the other? Not through walls, but through panes and the unseen fences of the walker
    if (!col) return true; vec3 d = p - a; const float far = length(d); if (far < .2f) return true; d = d * (1 / far); float t = 0; for (int n = 0; n < 6 && t < far; n++) { Bvh::Hit h; if (!col->trace(a + d * t, d, far - t, h)) return true; if (h.id != 255 && h.id != M_GLASS) return false; t += h.t + .02f; } return true;
}
const std::vector<float>& Others::tags(const Camera& c, float aspect, float high, float dt, const PersonDraw* mine, float behind) {
    out.assign(1, 0.f); const vec3 f = c.dir(), up0 = vec3{0, 0, 1} * std::cos(c.roll) + vec3{std::sin(c.yaw), -std::cos(c.yaw), 0} * std::sin(c.roll), rt = normalize(cross(f, up0)), up = cross(rt, f); const float tf = std::tan(c.fov * PI / 360); static const float FAR = 60;
    const auto put = [&](int id, vec3 p, float a, bool away) { const vec3 d = p - c.p; const float z = dot(d, f), L = length(d); float x = -9, y = -9, px = 0; if (z > .15f) { x = .5f + dot(d, rt) / (z * tf * aspect) * .5f; y = .5f - dot(d, up) / (z * tf) * .5f; px = high / (2 * z * tf); } out.insert(out.end(), {float(id), x, y, px, z > .15f ? a : 0, L, away ? 1.f : 0.f}); out[0] += 1; };
    if (mine && behind > .8f) put(0, personTop(*mine) + vec3{0, 0, .10f}, smoothstep(.8f, 1.5f, behind), false);
    static std::vector<std::pair<float, Guest*>> near; near.clear(); for (auto& q : all) if (q.second.d2 < FAR * FAR && q.second.dressed && !(q.second.away && stroll.ready() && q.second.leg.no < 0)) near.push_back({q.second.d2, &q.second}); const auto by = [](const std::pair<float, Guest*>& a, const std::pair<float, Guest*>& b) { return a.first < b.first; }; if (near.size() > 150) { std::nth_element(near.begin(), near.begin() + 150, near.end(), by); near.resize(150); }
    int looks = 0; const size_t n = near.size(); static size_t next = 0; for (size_t k = 0; k < n && looks < 6; k++) { Guest& g = *near[(next + k) % n].second; const float L = std::sqrt(g.d2), most = g.away ? 26.f : 46.f; if (L > most || dot(g.p - c.p, f) < 0) { g.tested = false; continue; } const vec3 head = g.p + vec3{0, 0, 1.62f * g.look.height}, chest = g.p + vec3{0, 0, 1.15f * g.look.height}; g.open = free_(c.p, head) || free_(c.p, chest); g.tested = true; looks++; if (looks == 6) next = (next + k + 1) % n; }      // six looks in a frame are enough: a tag may be a moment late round a corner
    // whoever stands in front hides the names of those behind: a name across somebody's face would be taken for theirs
    struct Body { float L, x, y, px; }; static std::vector<Body> fore; fore.clear(); const auto place = [&](vec3 p, Body& b) { const vec3 d = p - c.p; const float z = dot(d, f); b.L = length(d); b.px = high / (2 * z * tf); b.x = dot(d, rt) * b.px; b.y = -dot(d, up) * b.px; return z > .15f; }; const auto stands = [&](vec3 top) { Body b; if (place(top, b)) fore.push_back(b); }; if (mine && behind > .8f) stands(personTop(*mine)); for (auto& q : near) if (q.second->drawn && q.first < 12 * 12) stands(q.second->top);
    const auto hidden = [&](vec3 p) { Body t; if (!place(p, t)) return false; for (const Body& b : fore) if (b.L < t.L - .35f) { const float down = (t.y - 22 - b.y) / b.px, side = std::fabs(t.x - b.x) / b.px; if (down > -.05f && (down < .34f ? side < .14f + 26 / b.px : down < 1.5f && side < .24f)) return true; } return false; };      // the name is written some 40 pixels high above that place, and at least 50 wide
    for (auto& q : near) { Guest& g = *q.second; const vec3 over = (g.drawn ? g.top : g.p + vec3{0, 0, 1.76f * g.look.height}) + vec3{0, 0, .10f}; const float L = std::sqrt(g.d2), to = g.tested && g.open && !hidden(over) ? 1.f : 0.f; g.seen += clampf(to - g.seen, -dt * 5, dt * 6); const float fade = g.away ? 1 - smoothstep(18, 25, L) : 1 - smoothstep(35, 45, L); put(g.id, over, g.seen * fade, g.away); }
    return out;
}
// ---- voices: the page plays them (web/voice.js), here is only where they come from and what stands in between ------------------
vec3 Others::mouth(const Guest& g) const { return g.p + vec3{0, 0, (g.is.state & SITS ? .72f : g.is.state & DUCK ? 1.1f : 1.55f) * std::max(.6f, g.look.height)}; }
float Others::speaks(int id, double here) const { if (id == 0) return here - ownAt < .25 ? own : 0; const auto it = all.find(id); return it != all.end() && !it->second.away && here - it->second.voiceAt < .25 ? it->second.voice : 0; }
void Others::sound(int id, const float* b, double here) { const auto it = all.find(id); if (id && (it == all.end() || it->second.away)) return; (id ? it->second.told : ownTold).hear(b, here); }
float Others::hear(int id, float loud, vec3 ear, double here) {
    loud = clampf(loud, 0, 1); if (id == 0) { own = loud; ownAt = here; return 0; } const auto it = all.find(id); if (it == all.end() || it->second.away || it->second.way.empty()) return -1; Guest& g = it->second; g.voice = loud; g.voiceAt = here;
    static double last = -9; if (g.wall >= 0 && (here - g.wallAt < .22 || here - last < .004)) return g.wall; last = g.wallAt = here;      // some rays for each speaker four times a second, never those of two in one picture
    return g.wall = between(ear, mouth(g));
}
float Others::between(vec3 ear, vec3 m) const {
    const float far = length(m - ear); if (!col || far < .4f || far > 40) return 0;
    const auto walls = [&](vec3 a, vec3 b, int most) { vec3 d = b - a; const float L = length(d); int n = 0; if (L < .05f) return 0; d = d * (1 / L); float t = 0, was = -9; for (int k = 0; k < 8 && t < L && n < most; k++) { Bvh::Hit h; if (!col->trace(a + d * t, d, L - t, h)) break; t += h.t; if (h.id != 255 /* the unseen fences of the walker */) { if (t - was > .6f) n++; was = t; } t += .03f; } return n; };      // both faces of a wall are one wall; panes count
    float w = float(walls(ear, m, 2)); const float door = w ? 0 : inside::shutBetween(ear, m);
    if (w > 0 || door > .3f) { const vec3 mid = (ear + m) * .5f, side = normalize(vec3{-(m - ear).y, (m - ear).x, 1e-4f}) * std::min(3.f, .35f * far + .8f); bool round = false; for (const vec3 q : {mid + side, mid - side, mid + vec3{0, 0, 1.6f}}) if (!round && !walls(ear, q, 1) && !walls(q, m, 1) && inside::shutBetween(ear, q) < .3f && inside::shutBetween(q, m) < .3f) round = true; w = round ? .4f : w > 1 ? 1.f : .7f; } else w = .7f * door;
    return w;
}
// ---- where one arrives --------------------------------------------------------------------------------------------------------
vec3 Others::spawn(const Player& me, float x, float y, bool spread) const {
    static uint32_t round = 0; Rng r(uint64_t(nowSeconds() * 1e6) * 31 + uint64_t(now * 1e3) + round++); vec3 best{x, y, 0}; const auto alone = [&](vec2 p) { float d = 1e9f; for (auto& q : all) if (q.second.dressed && !q.second.away) d = std::min(d, length(vec2{q.second.p.x - p.x, q.second.p.y - p.y})); return d; };
    // who comes for the first time sees themselves whole and the library before them, and not a lamp post from behind: yaw 90, the camera where Player::look() puts it
    const auto view = [&](vec3 q) { const vec3 eye = q + vec3{.36f, -3.2f, 1.72f}; for (const vec3 to : {vec3{-.4f, 0, 1.6f}, vec3{.4f, 0, 1.6f}, vec3{-.35f, 0, .8f}, vec3{.35f, 0, .8f}, vec3{0, 0, 1.2f}}) if (!free_(eye, q + to)) return false; for (float x = -2.4f; x < 2.5f; x += .3f) if (!free_(eye, q + vec3{x, 6, 1.9f})) return false; return true; };
    for (int k = 0; k < 90; k++) { const float a = k * 2.39996f, far = .42f * std::sqrt(float(k)); const vec2 p = spread ? vec2{r.range(-15, 15), r.range(-107, -92)} : vec2{x + std::cos(a) * far, y + std::sin(a) * far}; const vec3 q{p.x, p.y, me.w ? me.w->groundZ(p.x, p.y) : 0}; if (!k) best = q; if (!me.openAt(q) || (spread && k < 60 && !view(q))) continue; if (alone(p) > (spread && k < 60 ? 1.6f : .8f)) return q; best = q; } return best;
}
// ---- the page ---------------------------------------------------------------------------------------------------------------
namespace online {
static Game G{}; static bool begun = false, keysOn = true; static double touch = -9; static struct { float ahead = 0, aside = 0, turn = 0, tilt = 0; int buttons = 0; } hand; static bool byThumb = false, used = false; static int tapped = 0; static struct { bool on = false, spread = false; float x = 0, y = 0, yaw = 90; } start; static std::string meLook;
static void wearMine() { PersonDraw d; if (meLook.empty() || !begun) return; personLoad(); if (!lookDraw(meLook, d)) return; G.body->wear(d); G.me->tall = clampf(d.height * personEye(d.build), .86f, 1.14f); }
static void arrive() { if (!begun || !start.on) return; gPeople.arrived(); start.on = false; if (vec3 q{start.x, start.y, G.me->w ? G.me->w->groundZ(start.x, start.y) : 0}; !start.spread) { float yaw = start.yaw * PI / 180; if (inside::doorstep(q, &yaw)) { G.go(q.x, q.y, yaw * 180 / PI); G.me->teleport(q.x, q.y, yaw * 180 / PI, q.z + .05f); return; } } /* a doorstep may lie on a porch, above the ground of the survey */ const vec3 p = gOthers.spawn(*G.me, start.x, start.y, start.spread); G.go(p.x, p.y, start.yaw); }
void begin(const Game& g) { G = g; begun = true; gOthers.begin(g.me->col, assetPath("assets/world/nav.bin"));
#ifdef __EMSCRIPTEN__
    gOthers.open();      // while the page still shows that it is loading
#endif
    wearMine(); arrive(); }
bool on() { return gOthers.any(); }
bool keys() { return keysOn; }
bool touched() { return nowSeconds() - touch < 1; }
bool thumbs() { return byThumb; }
bool use() { const bool u = used; used = false; return u; }
int hands() { const int h = (hand.buttons | tapped) >> 5 & 15; tapped = 0; return h; }      // a tap may be over before the next picture
void input(Intent& in, Camera& aim, bool flip) {
    if (flags::writing()) hand = {}; if (hand.ahead != 0 || hand.aside != 0) { in.ahead = clampf(hand.ahead, -1, 1); in.aside = clampf(hand.aside, -1, 1); } in.fast |= (hand.buttons & 1) != 0; in.sprint |= (hand.buttons & 2) != 0; in.jump |= (hand.buttons & 4) != 0; in.duck |= (hand.buttons & 8) != 0;
    aim.yaw += hand.turn; aim.pitch = clampf(aim.pitch + hand.tilt * (flip ? -1 : 1), -1.5f, 1.5f); hand.turn = hand.tilt = 0;
}
static std::vector<float> told(1, 0.f); static int mineAt = -1;
void frame(double here, float dt, bool still) {
    auto& P = G.r->people; mineAt = P.empty() ? -1 : 0; const Walker& me_ = G.me->s; gOthers.ownYaw = me_.heading; gOthers.mine = me_.flying ? vec3{0, 0, -99} : me_.sit > .5f ? me_.seat + vec3{0, 0, .75f} : me_.feet + vec3{0, 0, me_.eye}; if (!still && !P.empty() && !me_.first) speakOn(gOthers.ownLips, gOthers.ownTold.most, gOthers.ownTold.on(nowSeconds()), dt, 0, gOthers.ownTalks, gOthers.clocked() ? gOthers.now : here), lifeOn(P[0], 1 << 20, gOthers.clocked() ? gOthers.now : here, G.shown->p, chewing(gOthers.ownLips, 0), gOthers.ownHeed.at, gOthers.ownHeed.eyes); if (!still) gOthers.step(here, dt, &G.me->s, *G.shown); if (gOthers.all.empty() && gOthers.face.empty()) { gOthers.ownTold.taken(); own::wear(P, mineAt, {}, G.shown->p); return; } gOthers.draw(*G.shown, still ? 0 : dt, P, still); gOthers.faces(*G.r, P, mineAt); own::wear(P, mineAt, gOthers.drawn(), G.shown->p);
}
}
extern "C" {
#ifndef __EMSCRIPTEN__
#define EMSCRIPTEN_KEEPALIVE
#endif
using namespace online;
EMSCRIPTEN_KEEPALIVE void on_clock(double unixNow) { gOthers.clock(unixNow, nowSeconds()); }
EMSCRIPTEN_KEEPALIVE void on_me(const char* look) { if (look) { meLook = look; wearMine(); } }
EMSCRIPTEN_KEEPALIVE void on_spawn(float x, float y, float yawDeg) { if (!isNumber(x) || !isNumber(y)) x = y = 1e6f; /* nowhere: a place is chosen */ start = {true, !(std::fabs(x) < 700 && std::fabs(y) < 1010) || (std::fabs(x) < 4 && std::fabs(y + 98) < 5), x, y, isNumber(yawDeg) ? yawDeg : 90.f}; if (start.spread) start.yaw = 90; arrive(); }
EMSCRIPTEN_KEEPALIVE void on_wake(int id, double since, float x, float y, float z, float heading) { if (id <= 0 || !fine({x, y, z}) || !isNumber(since) || !isNumber(heading) || !begun || !gOthers.clocked()) return on_spawn(x, y, heading * 180 / PI); vec3 from{x, y, z}; inside::doorstep(from, &heading); float yaw = heading; const vec3 p = gOthers.wander({id, since, from, heading}, &yaw); start = {true, false, p.x, p.y, yaw * 180 / PI}; if (length(p - from) < 1 && from.z > G.me->w->groundZ(from.x, from.y) + .5f) { start.on = false; G.go(from.x, from.y, start.yaw); G.me->teleport(from.x, from.y, start.yaw, from.z + .05f); } else arrive(); }
EMSCRIPTEN_KEEPALIVE void on_person(int id, const char* look) { PersonDraw d; personLoad(); if (look && lookDraw(look, d)) gOthers.look(id, d); else if (id > 0 && !gOthers.all[id].dressed) { lookDraw("{}", d); gOthers.look(id, d); } }
EMSCRIPTEN_KEEPALIVE void on_move(int id, double t, int state, float pitch, float speed, float heading, float view, float x, float y, float z) { Others::Sample s; s.t = t; s.p = {x, y, z}; s.heading = heading; s.view = view; s.pitch = pitch; s.speed = speed; s.state = uint8_t(state); gOthers.move(id, s, nowSeconds()); }
EMSCRIPTEN_KEEPALIVE void on_away(int id, double since, float x, float y, float z, float heading) { vec3 from{x, y, z}; if (!fine(from) || !isNumber(heading)) return; inside::doorstep(from, &heading); /* out of a building they left in: everybody sees the same walk */ gOthers.away(id, since, from, heading); }
EMSCRIPTEN_KEEPALIVE void on_gone(int id) { gOthers.gone(id); }
EMSCRIPTEN_KEEPALIVE void on_face(int id, const uint8_t* rgba, const int8_t* shape) { gOthers.giveFace(id, rgba, shape); }
EMSCRIPTEN_KEEPALIVE void on_input(float ahead, float aside, float turn, float tilt, int buttons) { const auto ok = [](float v) { return isNumber(v) && std::fabs(v) < 100 ? v : 0.f; }; hand.ahead = ok(ahead); hand.aside = ok(aside); hand.turn += ok(turn); hand.tilt += ok(tilt); used |= (buttons & 16) && !(hand.buttons & 16); tapped |= buttons & ~hand.buttons; hand.buttons = buttons; if (hand.ahead != 0 || hand.aside != 0 || turn != 0 || tilt != 0 || buttons) touch = nowSeconds(); }
EMSCRIPTEN_KEEPALIVE void on_server(int knows, int me) { use::server(knows != 0, me); }
// the wheel of gestures, for the button of the page and for fingers: opens it or closes it; a place in heights of the picture from its middle, up when it is let go; is it there?
EMSCRIPTEN_KEEPALIVE void on_ring() { if (emotes::wheel() >= 0) ring::show(emotes::wheel()); }
EMSCRIPTEN_KEEPALIVE void on_ring_at(float x, float y, int up) { if (isNumber(x) && isNumber(y) && std::fabs(x) < 9 && std::fabs(y) < 9) ring::at(x, y, up != 0); }
EMSCRIPTEN_KEEPALIVE int ring_open() { return ring::open(); }
EMSCRIPTEN_KEEPALIVE void on_use(const uint8_t* d, int n) { if (d) use::heard(d, n); }
EMSCRIPTEN_KEEPALIVE const char* web_where(float x, float y, float z) { static std::string s; s = placeName({x, y, z}); return s.c_str(); }
EMSCRIPTEN_KEEPALIVE const char* use_words() { return use::words(); }
EMSCRIPTEN_KEEPALIVE const float* on_voice(int id, float loud) {      // asked some twenty times a second for everybody who speaks: metres to the right, up and ahead of the player's own head, as the camera looks; how far; what stands between; then how the room answers
    static float s[9]; for (float& v : s) v = 0; s[4] = -1; if (!begun || !(std::fabs(loud) < 10)) return s; const Walker& w = G.me->s; const vec3 ear = w.sit > .5f ? w.seat + vec3{0, 0, .75f} : w.feet + vec3{0, 0, w.eye}; const float wall = gOthers.hear(id, loud, ear, nowSeconds()); s[4] = wall;
    const SoundRoom q = soundRoom(); s[5] = q.tail; s[6] = q.wet; s[7] = q.damp; s[8] = q.roof; if (id == 0 || wall < 0) return s; const vec3 d = gOthers.mouth(gOthers.all[id]) - ear; const float c = std::cos(G.aim->yaw), n = std::sin(G.aim->yaw); s[0] = d.x * n - d.y * c; s[1] = d.z; s[2] = d.x * c + d.y * n; s[3] = length(d);
    soundVoice(smoothstep(.05f, .3f, loud) * (1 - smoothstep(4, 16, s[3])) * (1 - .8f * wall)); return s;
}
EMSCRIPTEN_KEEPALIVE void on_lips(int id, float loud, float low, float mid, float high) { const float b[4] = {loud, low, mid, high}; for (float v : b) if (!(std::fabs(v) < 100)) return; gOthers.sound(id, b, nowSeconds()); }      // every 21 ms while somebody is heard; id 0: the player
EMSCRIPTEN_KEEPALIVE void on_thumbs(int yes) { byThumb = yes != 0; }
EMSCRIPTEN_KEEPALIVE void on_zoom(float clicks) { if (begun && !flags::writing() && isNumber(clicks) && std::fabs(clicks) < 100) G.me->zoom(clicks); }
EMSCRIPTEN_KEEPALIVE void on_camera() { if (begun && !flags::writing()) G.me->nearer(); }
EMSCRIPTEN_KEEPALIVE void on_keys(int yes) {
    if (keysOn == (yes != 0)) return; keysOn = yes != 0; hand = {}; static bool held = false; if (begun && !keysOn) held = G.mouse(false); else if (begun && held) held = false, G.mouse(true);      // the page takes the mouse with the keys, and gives it back with them; were it still thought to be held, its being gone would open the menu
#ifdef __EMSCRIPTEN__      // GLFW hears every key of the window and keeps some from the page (Tab, Backspace): while the page has the keyboard it does not listen at all, and forgets what was held down
    EM_ASM({ const f = $0 ? 'addEventListener' : 'removeEventListener'; if (!$0) GLFW.onBlur({}); window[f]('keydown', GLFW.onKeydown, true); window[f]('keypress', GLFW.onKeyPress, true); window[f]('keyup', GLFW.onKeyup, true); }, yes);
#endif
}
EMSCRIPTEN_KEEPALIVE void on_crowd(int most, int close) { gOthers.most = std::max(0, std::min(110, most)); gOthers.close = std::max(0, std::min(24, close)); }
EMSCRIPTEN_KEEPALIVE const float* on_state() {
    static float s[12] = {0}; if (!begun) return s; const Walker& w = G.me->s; s[0] = float((w.flying ? Others::FALLING : w.stand == Walker::GROUND ? Others::GROUND : w.stand == Walker::RISING ? Others::RISING : Others::FALLING) | (w.crouch > .5f ? Others::DUCK : 0) | (w.first ? Others::FIRST : 0) | (w.sit > .5f ? Others::SITS : 0)); s[1] = w.pitch; s[2] = w.flying ? 0 : length(vec2{w.vel.x, w.vel.y}); s[3] = turned(w.heading); s[4] = turned(w.view); s[5] = w.feet.x; s[6] = w.feet.y; s[7] = w.sit > .5f ? w.seat.z : w.ground != 0 ? w.ground : w.feet.z; s[8] = w.camera; s[9] = float(use::can()); s[10] = panel::open() ? 1.f : 0.f; s[11] = flags::writing() ? 1.f : 0.f; return s;
}
EMSCRIPTEN_KEEPALIVE const float* on_tags() {      // asked for once a frame of the page; the names go by the picture that was drawn last
    if (!begun) return told.data(); static double was = 0; const double t = nowSeconds(); const float dt = float(std::min(.1, std::max(0., t - was))); was = t; int w = 0, h = 0; G.size(w, h); if (w < 1 || h < 1) return told.data(); const auto& P = G.r->people; told = gOthers.tags(*G.shown, float(w) / float(h), float(h), dt, mineAt == 0 && !P.empty() && !G.me->s.flying ? &P[0] : nullptr, G.me->s.camera); return told.data();
}
}
