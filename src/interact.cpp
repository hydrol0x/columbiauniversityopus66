// See interact.h.
#include "interact.h"
#include "birds.h"
#include "emotes.h"
#include "inside.h"
#include "look.h"
#include "online.h"
#include "out.h"
#include "panel.h"
#include "pushplates.h"
#include "ring.h"
#include "sound.h"
#include <algorithm>
#include <cmath>
#include <map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#endif
namespace use {
namespace {
struct Row { const char* name; const char* words /* one verb, three words at most */; float reach /* metres from the chest */; float holds /* seconds until it is as before, 0: until it is let go */; };
constexpr Row ROW[KINDS] = {{"", "", 0, 0}, {"seat", "sit down", 1.35f, 0}, {"plate", "open the door", 1.2f, 10}, {"person", "high five", 1.3f, 5}, {"door", "open the door", 1.45f, 0}};
constexpr float SIDE = 35 * PI / 180, NEARBY = .5f /* two seats closer than that are one */; constexpr int KNOWN = 3 /* so often somebody has to have done a thing to know it */;
double now = 0;      // seconds of this walk: goes on with step()
std::vector<Thing> all; std::map<std::pair<int, int>, std::vector<int>> cell; constexpr float CELL = 4; std::map<int, double> open_;      // which things are pressed, and until when
struct Peer { gesture::Arms arms; uint8_t pose = 0, seat = 0 /* STEPS or BACK: how somebody sits */; bool looked = false, sat = false; Steps on; double since = 0, till = 1e18; vec3 at; float height = 1; int mate = -1 /* with whom a high five is under way */; double met = 0, reply = 0; bool seen = false; uint8_t holds = 0 /* what is in the hand: docs/ONLINE.md */; int plate = -1; double press = -9; /* whose hand is at a button, and since when */ };
std::map<int, Peer> peers;      // 0: the player
Peer& self() { return peers[0]; }
bool serves = false; int myId = 0; int hintSet = 0; bool pad = false;
struct Seat { uint16_t a, b, c; vec3 at; double told = 0; }; std::map<int, Seat> seats;      // who sits where, as the server says; 0: what I have asked for or hold
struct Click { double t; int k; bool motor = false; }; std::vector<Click> later; std::map<int, double> offers;      // who holds up a hand to me, until when
struct { Kind kind = NOTHING; int which = -1; Perch seat; float since = 0; } found; float ask = 0, there = 0, line_ = 0; int offered = -1; double offerEnds = 0; bool onSteps = false; const char* said = ""; uint8_t told = 0; double toldAt = 0;
constexpr float STEP = 1800.f / 65536;
Seat codeOf(vec3 p) { const auto q = [](float v) { return uint16_t(std::max(0.f, std::min(65535.f, std::round((v + 900) / STEP)))); }; Seat s{q(p.x), q(p.y), q(p.z), p}; return s; }
vec3 placeOf(uint16_t a, uint16_t b, uint16_t c) { return {a * STEP - 900, b * STEP - 900, c * STEP - 900}; }
void send(std::initializer_list<uint8_t> q) {
    if (!serves) return; uint8_t b[8]; int n = 0; for (uint8_t v : q) b[n++] = v; if (say) return say(b, n);
#ifdef __EMSCRIPTEN__
    EM_ASM({ if (Module.say) Module.say(HEAPU8.slice($0, $0 + $1)); }, b, n);
#endif
}
void sendUse(Kind k, int state, uint16_t a = 0, uint16_t b = 0, uint16_t c = 0) { send({4, uint8_t(k << 4 | state), uint8_t(a), uint8_t(a >> 8), uint8_t(b), uint8_t(b >> 8), uint8_t(c), uint8_t(c >> 8)}); }
Player* gMe = nullptr; vec3 eyeAt;
float turned(float a) { return std::remainder(a, 2 * PI); }
float flat(vec3 a) { return std::sqrt(a.x * a.x + a.y * a.y); }
int known(Kind k) { return int(panel::recall(ROW[k].name)); } void knows(Kind k) { if (const int n = known(k); n < KNOWN) panel::remember(ROW[k].name, float(n + 1)); }
void pose(Peer& p, uint8_t to, double from, float lasts) { p.pose = to; p.since = from; p.till = from + lasts; gesture::start(p.arms, to); }
void tellHands() { const uint8_t b = hands(); if (b == told && !((b & 15) && !gesture::seated(b & 15) && now - toldAt > 9)) return; told = b; toldAt = now; send({3, b}); }
// characters whose players are away lift a hand to somebody who waves close by, one after the other, without stopping
void answers(vec3 at) { for (auto& q : gOthers.all) { Others::Guest& g = q.second; if (!g.away || g.d2 > 60 * 60 || length(g.p - at) > 8 || length(g.p - at) < .3f) continue; Peer& p = peers[q.first]; if (p.pose || p.reply > now) continue; p.reply = now + .55 + .9 * hashf(q.first, 51); } }
void clapped(vec3 at, bool two) { soundAt(two ? "five" : "clap", at, two ? 80.f : 76.f); birdsStartle(at, two ? 7.f : 11.f); }
vec3 palms(vec3 a, float ha, vec3 b, float hb) { return {(a.x + b.x) * .5f, (a.y + b.y) * .5f, std::min((a.z + 1.387f * ha + b.z + 1.387f * hb) * .5f + .24f, std::min(a.z + 1.387f * ha, b.z + 1.387f * hb) + .36f)}; }
vec3 opens(const Walker& w) { vec3 way; bool back; return inside::asking(w.feet, way, back) ? way * 1.2f : w.vel; }      // who has just opened a door has his hand on it, also standing
void dress(int id, PersonDraw& d, const Walker& w, float dt) {
    auto it = peers.find(id); if (it == peers.end()) { if (length(w.feet - eyeAt) > 25) return; it = peers.emplace(id, Peer{}).first; } Peer& p = it->second; p.at = w.feet; p.height = d.height; p.seen = true;
    if (p.arms.met >= 0 && now - p.met > 1.4) p.arms.met = -1; if (p.reply > 0 && now > p.reply + 2) p.reply = 0; /* nobody saw it: it is over */ if (p.reply > 0 && now > p.reply) { p.reply = 0; pose(p, gesture::WAVE, now, 1.7f); } if (p.pose && now > p.till) p.pose = 0, p.till = 1e18;
    if (p.mate >= 0) { if (now - p.met > 1.2) p.mate = -1; else if (const auto o = peers.find(p.mate); o != peers.end() && o->second.seen) p.arms.mate = palms(p.at, p.height, o->second.at, o->second.height); }
    if (w.sit <= 0) { if (id && p.sat) p.seat = 0; p.sat = p.looked = false; } else p.sat = true; /* the word that it is a step comes before one sees them sit */ if (w.sit <= 0) {} else if (id && !p.looked && gMe) p.looked = true, stepsAt(gMe->col, w.seat, w.heading, p.on); 
    gesture::Reach r; if (p.plate >= 0 && now - p.press < .75) { const Thing& t = all[size_t(p.plate)]; r.on = true; r.at = t.at; r.palm = {-std::cos(t.yaw), -std::sin(t.yaw), 0}; r.way = normalize(vec3{r.palm.x * .3f, r.palm.y * .3f, 1}); r.grip = .10f; }
    else if (p.plate = -1; w.sit <= 0 && !p.pose && w.onGround() && (!id || length(w.feet - eyeAt) < 25)) if (inside::Grip g; inside::grip(w.feet, !id && gMe ? opens(w) : w.vel, w.heading, g)) { r.on = true; r.at = g.at; r.palm = g.into; r.way = g.pull ? normalize(vec3{g.into.y, -g.into.x, .5f}) : vec3{0, 0, 1}; r.grip = g.pull ? .55f : .08f; }
    if (!p.pose && (!p.seat || w.sit <= 0) && !r.on && !gesture::busy(p.arms) && p.arms.met < 0) return;
    gesture::In in; in.pose = p.pose; const float rel = turned(w.view - w.heading), heed = heeds(rel); in.view = p.pose == gesture::POINT ? rel : rel * heed; in.pitch = p.pose == gesture::POINT ? w.pitch : w.pitch * heed; in.sit = w.sit; in.seat = w.sit > 0 ? p.seat : uint8_t(0); in.first = w.first; in.on = p.on; in.reach = &r; in.time = float(std::fmod(now, 3600.)); in.dt = dt; in.who = uint32_t(id);
    if (gesture::apply(p.arms, d, in)) clapped(gesture::hand(d, 1), p.arms.met >= 0);
}
void meets(int a, int b) {      // both hands go up, wherever they are now, and come together
    if (a == myId && myId) a = 0; if (b == myId && myId) b = 0; if (a == b) return; Peer &p = peers[a], &q = peers[b]; for (Peer* o : {&p, &q}) { gesture::meet(o->arms, {0, 0, -99}); o->met = now; o->pose = 0; o->till = 1e18; } p.mate = b; q.mate = a; p.arms.mate = q.arms.mate = palms(p.at, p.height, q.at, q.height); if (a && b) return; offered = -1; offers.erase(a ? a : b); knows(PERSON); tellHands();
}
int goal = -1; float going = 0;      // the button one is stepping up to, and for how long already
constexpr float STAND = .45f;        // so far from a button an arm rests on it easily
vec3 before(const Thing& t, vec3 feet) { const vec3 n{std::cos(t.yaw), std::sin(t.yaw), 0}, e = normalize(vec3{feet.x - t.at.x, feet.y - t.at.y, 0} + n * 1e-3f); const vec3 d = normalize(e + n * 1.2f); return {t.at.x + d.x * STAND, t.at.y + d.y * STAND, feet.z}; }
void pressed(int who, int k) { Peer& p = peers[who]; p.plate = k; p.press = now; later.push_back({now + .46, k}); }      // the hand has to get there first
bool holdsUp(int id) { const auto it = offers.find(id); return it != offers.end() && it->second > now; }
// somebody within reach whom I look at and who looks back
int person(const Player& me, float yaw) {
    if (!serves) return -1; int best = -1; float score = 1e9f; for (auto& q : gOthers.all) { const Others::Guest& g = q.second; if (g.away || !g.dressed || g.way.empty()) continue; const vec3 e = g.p - me.s.feet; const float d = flat(e), L = ROW[PERSON].reach + (holdsUp(q.first) ? .3f : 0); if (d < .35f || d > L || std::fabs(e.z) > .6f || g.is.speed > .8f || (g.is.state & Others::SITS)) continue;
        const float way = std::atan2(e.y, e.x), off = std::fabs(turned(way - yaw)), back = std::fabs(turned(way + PI - g.is.view)); if (off > (holdsUp(q.first) ? 1.2f : SIDE) || (back > 60 * PI / 180 && !holdsUp(q.first))) continue; if (const float v = d + off; v < score) score = v, best = q.first; } return best;
}
int thing(const Player& me, float yaw) {
    if (all.empty()) return -1; const vec3 chest = me.s.feet + vec3{0, 0, 1.25f}; const int i = int(std::floor(chest.x / CELL)), j = int(std::floor(chest.y / CELL)); int best = -1; float score = 1e9f;
    for (int a = i - 1; a <= i + 1; a++) for (int b = j - 1; b <= j + 1; b++) if (const auto it = cell.find({a, b}); it != cell.end()) for (int k : it->second) { const Thing& t = all[size_t(k)]; const vec3 e = t.at - chest; const float d = length(e); if (d > ROW[t.kind].reach + .05f || open_.count(k)) continue; const float off = std::fabs(turned(std::atan2(e.y, e.x) - yaw)); if (off > (me.s.camera > .5f ? 1.05f : SIDE) && flat(e) > .25f) continue; /* over the shoulder nobody aims that well */ const vec3 f{std::cos(t.yaw), std::sin(t.yaw), 0}; if (dot(f, e) > .1f || t.gate < 0) continue; /* from behind it */ if (const float v = d + off * .5f; v < score) score = v, best = k; }
    return best;
}
}
static size_t nearest(vec3 p) { size_t b = ~size_t(0); float d = .30f; for (size_t t = 0; t < all.size(); t++) if (const float l = length(all[t].at - p); all[t].kind == PLATE && l < d) d = l, b = t; return b; }      // another version of the campus may have it some centimetres away
std::function<void(const uint8_t*, int)> say;
const std::vector<Thing>& things() { return all; }
bool keeps(vec3 p) { for (auto& s : seats) if (length(vec2{s.second.at.x - p.x, s.second.at.y - p.y}) < NEARBY && std::fabs(s.second.at.z - p.z) < 1) return true; return false; }
static int before_ = -1; bool faces() { return before_ >= 0; }
uint8_t hands() { const Peer& p = self(); return uint8_t((p.pose ? p.pose : p.seat) | p.holds << 4); }
void left(int id) { seats.erase(id); offers.erase(id); if (const auto it = peers.find(id); it != peers.end()) { it->second.pose = it->second.seat = 0; it->second.sat = false; } }
void take(uint8_t what) { self().holds = what & 15; } int inHand(int id) { const auto it = peers.find(id); return it == peers.end() ? 0 : it->second.holds; }
void gone(int id) { out::gone(id); peers.erase(id); seats.erase(id); offers.erase(id); }
bool moves(int id) { const auto it = peers.find(id); return it != peers.end() && (it->second.pose || gesture::busy(it->second.arms)); }
float held(int plan, int gate) { float t = 0; if (!open_.empty()) for (auto& q : open_) if (const Thing& o = all[size_t(q.first)]; o.of == plan && o.gate == gate && q.second - now < ROW[PLATE].holds - .6) t = std::max(t, float(q.second - now)); return t; }
// The buttons beside doors. They are built by src/pushplates.cpp, which stays at home when the browser's program is made: that one has them from a list, src/things.inc, and the server from another, server/src/things.js. THINGS=1 in the environment of a native start writes both anew.
static const float PLATES[][4] = {
#include "things.inc"
};
void begin(World& w) {
    all.clear(); cell.clear(); const int listed = int(sizeof PLATES / sizeof *PLATES); (void)listed;
#ifndef __EMSCRIPTEN__
    for (int k = 0; k < kPushPlateCount; k++) { const PushPlate& p = kPushPlates[k]; Thing t; t.kind = PLATE; vec3 o = p.at; if (o.z == 0) o.z = w.groundZ(o.x, o.y); float a = p.yaw; if (p.kind < 4) { a += p.face * PI / 2; const float h = p.kind == 1 ? .076f : p.kind == 2 ? .070f : .080f, H = p.kind == 0 ? 1.075f : p.kind == 1 ? 1.07f : p.kind == 2 ? 1.05f : 1.f; o = o + vec3{std::sin(a), -std::cos(a), 0} * h; o.z += H - (p.kind == 3 ? .24f : p.kind == 2 || (p.kind == 1 && p.reader >= 0) ? .16f : .105f); } t.at = o; t.yaw = turned(a - PI / 2); all.push_back(t); }
    if (getenv("THINGS")) { FILE* f = fopen("src/things.inc", "w"); FILE* g = fopen("server/src/things.js", "w"); if (f && g) { fprintf(f, "// place and direction of each button beside a door; written by a start with THINGS=1 (src/interact.cpp)\n"); fprintf(g, "// Which things the server lets people use, and where they are: what is not in here nobody can press, whatever a page says. Written by a start of the program with THINGS=1 (src/interact.cpp).\n// Seats are not listed: everybody has one at most, there where they stand, and it is theirs only while they sit.\nexport const PLATES = [\n"); for (auto& t : all) { fprintf(f, "{%.3ff, %.3ff, %.3ff, %.4ff},\n", double(t.at.x), double(t.at.y), double(t.at.z), double(t.yaw)); fprintf(g, "    [%.3f, %.3f, %.3f],\n", double(t.at.x), double(t.at.y), double(t.at.z)); } fprintf(g, "];\n"); } if (f) fclose(f); if (g) fclose(g); }
    else for (size_t k = 0; k < all.size(); k++) { const vec3 is = int(k) < listed ? vec3{PLATES[k][0], PLATES[k][1], PLATES[k][2]} : vec3{}; if (flat(all[k].at - is) < .1f) all[k].at = is; /* the ground of a cooked world answers otherwise under a post: the list knows */ else fprintf(stderr, "src/things.inc is not that of this world (button %d): start once with THINGS=1\n", int(k)); }
#else
    (void)w; for (auto& p : PLATES) { Thing t; t.kind = PLATE; t.at = {p[0], p[1], p[2]}; t.yaw = p[3]; all.push_back(t); }
#endif
    for (auto& t : all) { const vec3 before = t.at + vec3{std::cos(t.yaw), std::sin(t.yaw), 0}; float best = 5; auto& P = inside::plans(); for (size_t k = 0; k < P.size(); k++) for (size_t g = 0; g < P[k].gate.size(); g++) if (auto& G = P[k].gate[g]; G.kind == 'd' && G.leaves && std::fabs(G.at.z - t.at.z) < 2.5f) if (const float d = flat(G.at - before); d < best) best = d, t.of = int16_t(k), t.gate = int(g); }      // the door on the side from which one presses
    for (size_t k = 0; k < all.size(); k++) cell[{int(std::floor(all[k].at.x / CELL)), int(std::floor(all[k].at.y / CELL))}].push_back(int(k));
}
void lastKey(bool p) { pad = p; } bool byPad() { return pad; }
// ---- the net --------------------------------------------------------------------------------------------------------------
void server(bool k, int me) {      // also after the line was cut: the server has forgotten what this window held
    if (me != myId) seats.clear(); offers.clear(); for (auto it = seats.begin(); it != seats.end();) it = it->first ? seats.erase(it) : std::next(it); serves = k; myId = me; told = 0; out::forget(); tellHands(); if (const auto s = seats.find(0); s != seats.end()) sendUse(SEAT, 1, s->second.a, s->second.b, s->second.c);
}
void heard(const uint8_t* d, int n) {
    if (n && d[0] == 5) return out::heard(d, n);
    if (n < 4 || (d[0] != 3 && d[0] != 4)) return; const auto u16 = [](const uint8_t* p) { return uint16_t(p[0] | p[1] << 8); }; const auto u32 = [](const uint8_t* p) { return uint32_t(p[0]) | uint32_t(p[1]) << 8 | uint32_t(p[2]) << 16 | uint32_t(p[3]) << 24; }; const int many = u16(d + 2), size = d[0] == 3 ? 8 : 12; if (n < 4 + many * size) return;
    for (int k = 0; k < many; k++) { const uint8_t* q = d + 4 + k * size;
        if (d[0] == 3) { const int id = int(u32(q)); if (id <= 0 || id == myId) continue; Peer& p = peers[id]; p.holds = q[4] >> 4; const uint8_t to = q[4] & 15; const float age = q[5] * .1f; if (to >= gesture::POSES) continue; const bool wave = to == gesture::WAVE && p.pose != to; if (gesture::seated(to) || !to) p.seat = to; if (to && to == p.pose) { p.till = now + 20; continue; } pose(p, gesture::seated(to) ? uint8_t(0) : to, now - age, 20.f); p.arms.t = std::max(p.arms.t, age); if (wave && age < 1) if (const auto g = gOthers.all.find(id); g != gOthers.all.end()) answers(g->second.p); continue; }
        const int kind = q[0] >> 4, state = q[0] & 15, who = int(u32(q + 8)); const float age = q[1] * .1f; const uint16_t a = u16(q + 2), b = u16(q + 4), c = u16(q + 6);
        if (kind == SEAT) {
            if (who == myId) continue; if (const auto s = seats.find(0); gMe && s != seats.end() && s->second.a == a && s->second.b == b && s->second.c == c && (state || !who)) { gMe->stepBack(); seats.erase(0); }      // somebody was first
            if (who <= 0) continue; if (state) { if (!(seats.count(who) && !state)) seats[who] = {a, b, c, placeOf(a, b, c), now}; } else seats.erase(who);
        } else if (kind == PLATE) { const vec3 p = placeOf(a, b, c); for (size_t t = 0; t < all.size(); t++) if (all[t].kind == PLATE && t == nearest(p)) { if (age < ROW[PLATE].holds) { open_[int(t)] = now + ROW[PLATE].holds - age; if (age < .5f && who != myId) pressed(who, int(t)); } } }
        else if (kind == PERSON) { const int to = int(a) | int(b) << 16; if (state == 2) meets(who, to); else if (state == 1 && to == myId) offers[who] = now + ROW[PERSON].holds - age; }
    }
}
// ---- the player -----------------------------------------------------------------------------------------------------------
static void offer(Player& me, int id) {
    offered = id; offerEnds = now + ROW[PERSON].holds; sendUse(PERSON, 1, uint16_t(id), uint16_t(id >> 16)); pose(self(), gesture::OFFER, now, ROW[PERSON].holds); (void)me;
}
void ridden(Player& me, float dt) { now += dt; out::behind(gOthers.behind()); out::step(now, dt); gMe = &me; eyeAt = me.s.feet; Peer& I = self(); I.pose = I.seat = 0; if (seats.count(0)) seats.erase(0), sendUse(SEAT, 0); found.kind = NOTHING; said = ""; there = 0; tellHands(); }
void step(Player& me, Camera& c, const Intent& in, const Keys& k, const std::vector<PersonDraw>& people, float dt) {
    now += dt; out::behind(gOthers.behind()); out::step(now, dt); gMe = &me; eyeAt = me.s.feet; Peer& I = self(); for (auto it = open_.begin(); it != open_.end();) it = it->second < now ? open_.erase(it) : std::next(it);
    for (size_t q = 0; q < later.size();) if (now >= later[q].t) { const Click c = later[q]; if (c.motor) { const Thing& t = all[size_t(c.k)]; if (t.of >= 0) { auto& G = inside::plans()[size_t(t.of)].gate[size_t(t.gate)]; soundAt("opener", G.to(0, G.in, G.leafH), 52); } later[q] = later.back(); later.pop_back(); } else { soundAt("plate", all[size_t(c.k)].at, 58); later[q] = {now + .18, c.k, true}; q++; } } else q++;
    const auto taken = [&](vec3 q) { for (auto& s : seats) if (s.first && length(vec2{s.second.at.x - q.x, s.second.at.y - q.y}) < NEARBY && std::fabs(s.second.at.z - q.z) < 1) return true; for (auto& o : people) if (length(vec2{o.at.x - q.x, o.at.y - q.y}) < NEARBY && (o.folk >= 0 || length(o.at - me.s.feet) > .45f /* another player, not the walker */)) return true; return false; };
    const bool sits = me.seated(), able = !me.s.flying && me.s.onGround() && me.s.climb <= 0 && me.s.speed < 2.2f; ask -= dt;
    if (ask < 0) for (auto s = seats.begin(); s != seats.end();) { const auto g = s->first ? gOthers.all.find(s->first) : gOthers.all.end(); if (s->first && now - s->second.told > 4 && (g == gOthers.all.end() || g->second.away || !(g->second.is.state & Others::SITS))) s = seats.erase(s); else ++s; }      // the word that they got up may be lost, and people on old pages never say it
    const bool tells = k.use || online::thumbs() || hintSet == 1 || (!hintSet && known(SEAT) < KNOWN);      // a seat is looked for when somebody is to be told of it
    // what is before me: four times a second, and at once when the key goes down
    if (sits || !able) found.kind = NOTHING, found.which = -1; else if (k.use || ask < 0) { ask = .25f; const Kind was = found.kind; const int who = found.which; found.kind = NOTHING; found.which = -1; if (const int p = person(me, c.yaw); p >= 0) found.kind = PERSON, found.which = p; else if (int K, g; inside::before(me.s.feet, c.yaw, K, g)) found.kind = DOOR, found.which = K * 1024 + g; else if (const int t = thing(me, c.yaw); t >= 0) found.kind = Kind(all[size_t(t)].kind), found.which = t; else if (tells && (found.seat = {}, true) && (me.perch(c.yaw, found.seat, taken) || me.perchStep(c.yaw, found.seat, taken))) found.kind = SEAT; if (found.kind != was || found.which != who) found.since = 0; }
    found.since += dt;
    if (k.use && !me.s.flying) {
        if (sits) { if (onSteps) I.seat = I.seat == gesture::BACK ? gesture::STEPS : gesture::BACK; else me.getUp(); }
        else if (found.kind == SEAT) { const Seat s = codeOf(found.seat.p); seats[0] = s; sendUse(SEAT, 1, s.a, s.b, s.c); onSteps = found.seat.step; I.on = found.seat.on; I.seat = onSteps ? gesture::STEPS : 0; me.sitDown(found.seat); knows(SEAT); found.kind = NOTHING; }
        else if (found.kind == DOOR) { inside::ask(found.which / 1024, found.which % 1024, me.s.feet); found.kind = NOTHING; }
        else if (found.kind == PLATE) { goal = found.which; going = 0; knows(PLATE); found.kind = NOTHING; }
        else if (found.kind == PERSON) { offer(me, found.which); found.kind = NOTHING; }
    }
    if (goal >= 0) { const Thing& t = all[size_t(goal)]; going += dt; const vec3 e = before(t, me.s.feet) - me.s.feet; if (me.s.flying || me.seated() || flat(t.at - me.s.feet) > 1.9f) goal = -1; else if (flat(e) < .07f || flat(t.at - me.s.feet) < STAND || going > 1.1f) { const Seat s = codeOf(t.at); open_[goal] = now + ROW[PLATE].holds; pressed(0, goal); sendUse(PLATE, 1, s.a, s.b, s.c); goal = -1; } }      // pressed when the hand can get there; whoever is held up by something presses all the same
    // the hands: a tap lasts as long as the movement needs, held down it goes on
    before_ = !sits && able && (ring::open() || k.pose == gesture::OFFER) ? person(me, c.yaw) : -1; if (k.pose == gesture::OFFER) { if (before_ >= 0) offer(me, before_); }
    else if (k.pose && !me.s.flying) { if (offered >= 0) sendUse(PERSON, 0), offered = -1; pose(I, k.pose, now, gesture::lasts(k.pose)); if (k.pose == gesture::WAVE) answers(me.s.feet); }      // taken from the wheel
    { static bool was[4] = {}; const bool is[4] = {k.wave, k.point, k.clap, k.come}; static const uint8_t P[4] = {gesture::WAVE, gesture::POINT, gesture::CLAP, gesture::COME}; for (int q = 0; q < 4; q++) { if (is[q] && !was[q] && !me.s.flying) { if (offered >= 0) sendUse(PERSON, 0), offered = -1; pose(I, P[q], now, gesture::lasts(P[q])); if (!q) answers(me.s.feet); } else if (is[q] && I.pose == P[q]) I.till = std::max(I.till, now + .25); was[q] = is[q]; } }
    if (offered >= 0) { const auto g = gOthers.all.find(offered); const bool near = g != gOthers.all.end() && !g->second.away && flat(g->second.p - me.s.feet) < 1.9f; if (now > offerEnds || !near || (me.s.speed > .9f && (in.ahead != 0 || in.aside != 0))) { sendUse(PERSON, 0); offered = -1; if (I.pose == gesture::OFFER) I.pose = 0; } }
    if (I.pose && now > I.till) I.pose = 0;
    // the body turns to whom or what the hand goes: seen from outside it would else reach behind itself
    { float to = 1e9f; if (offered >= 0 || (I.mate >= 0 && now - I.met < 1)) { const auto g = gOthers.all.find(offered >= 0 ? offered : I.mate); if (g != gOthers.all.end()) to = std::atan2(g->second.p.y - me.s.feet.y, g->second.p.x - me.s.feet.x); } else if ((I.pose == gesture::POINT || I.pose == gesture::WAVE || I.pose == gesture::COME || I.pose == gesture::THUMB || I.pose == gesture::BOW) && std::fabs(turned(c.yaw - me.s.heading)) > .8f) to = c.yaw; { const Peer& p = peers[0]; const int k = goal >= 0 ? goal : p.plate >= 0 && now - p.press < .75 ? p.plate : -1; if (k >= 0) to = std::atan2(all[size_t(k)].at.y - me.s.feet.y, all[size_t(k)].at.x - me.s.feet.x); } if (to < 9) me.face(to, dt); }
    Intent go = in; if (const int o = offered >= 0 ? offered : I.mate; o > 0 && !me.seated() && (offered >= 0 || now - I.met < gesture::MEET) && in.ahead == 0 && in.aside == 0) if (const auto g = gOthers.all.find(o); g != gOthers.all.end()) {      // half a step closer, if the arms would not reach: each does it for themselves
        const vec3 e = g->second.p - me.s.feet; const float d = flat(e), a = std::atan2(e.y, e.x) - in.yaw; if (d > .90f) { const float v = clampf((d - .84f) * 2.4f, .22f, .48f); go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = true; } }      /* slowly: a long stride there looks like fencing */
    { vec3 way; bool back; if (in.ahead == 0 && in.aside == 0 && inside::asking(me.s.feet, way, back) && back) { const float a = std::atan2(-way.y, -way.x) - in.yaw; go.ahead = .75f * std::cos(a); go.aside = -.75f * std::sin(a); go.slow = go.keep = true; } }      // it swings towards one: a step back; who walks on is not stopped
    if (goal >= 0 && in.ahead == 0 && in.aside == 0) { const vec3 e = before(all[size_t(goal)], me.s.feet) - me.s.feet; const float a = std::atan2(e.y, e.x) - in.yaw, v = clampf(flat(e) * 5, .35f, 1.f); go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = true; }
    float turn = 0; if (!me.seated() || !me.sitting(in, dt, turn)) me.update(go, dt); c.yaw += turn; if (!me.seated() || me.rising()) { if (seats.count(0)) { seats.erase(0); sendUse(SEAT, 0); } if (me.rising() && I.seat == gesture::BACK) I.seat = gesture::STEPS; if (!me.seated()) onSteps = false, I.seat = 0, I.arms.back = 0; }
    { const float b = gesture::leaning(I.arms); me.recline(b * std::min(1.f, .35f + I.on.back)); } tellHands();
    const bool talk = found.kind != NOTHING && offered < 0 && goal < 0; said = talk ? ROW[found.kind].words : ""; there = talk && me.s.speed < 2.2f ? there + dt : 0;
}
void mine(PersonDraw& d, const Walker& w, float dt) { dress(0, d, w, dt); }
void other(int id, PersonDraw& d, const Walker& w, float dt) { dress(id, d, w, dt); }
int can() { return gMe && gMe->seated() ? onSteps ? CAN_LEAN : CAN_RISE : *said ? CAN_USE : CAN_NOT; }
const char* words() { return gMe && gMe->seated() ? onSteps ? self().seat == gesture::BACK ? "sit up" : "lean back" : "get up" : said; }
float shown(float dt) { const bool on = there > .25f && found.kind && (hintSet == 1 || (hintSet == 0 && (found.kind == DOOR || known(found.kind) < KNOWN || (found.kind == PERSON && holdsUp(found.which))))); line_ = clampf(line_ + (on ? dt : -dt) * 5, 0, 1); return line_; }
void settings() { panel::toggle("Controls", "Doors open by themselves", [] { return inside::automatic(); }, [](bool on) { inside::automatic(on); }); panel::choice("Controls", "Say what E does", {"Until I know it", "Always", "Never"}, [] { return hintSet; }, [](int k) { hintSet = k; }, "", 3); }
// ---- for films and tests ----------------------------------------------------------------------------------------------------
// "use hands ID N" somebody's byte for the hands, as the server would tell it; "use meet A B" two hands come together (0: the player); "use offer ID" somebody holds up a hand to the player; "use server ID" there is a server, and I am ID there; "use list" what there is
bool line(const std::string& l, Player& me) {
    if (l.rfind("use ", 0)) return false; gMe = &me; char w[16] = ""; int a = 0, b = 0; sscanf(l.c_str(), "use %15s %d %d", w, &a, &b); const std::string c = w; const auto u16 = [](std::vector<uint8_t>& v, int x) { v.push_back(uint8_t(x)); v.push_back(uint8_t(x >> 8)); }; std::vector<uint8_t> m;
    if (c == "server") server(a > 0, a); else if (c == "hands") { m = {3, 0, 1, 0}; u16(m, a); u16(m, a >> 16); m.insert(m.end(), {uint8_t(b), 0, 0, 0}); heard(m.data(), int(m.size())); }
    else if (c == "meet" || c == "offer") { const bool five = c == "meet"; const int who = a ? a : myId, to = five ? b ? b : myId : myId; m = {4, 0, 1, 0, uint8_t(PERSON << 4 | (five ? 2 : 1)), 0}; u16(m, to); u16(m, to >> 16); u16(m, 0); u16(m, who); u16(m, who >> 16); heard(m.data(), int(m.size())); }
    else if (c == "steps") { float x = 0, y0 = 0, y1 = 0; sscanf(l.c_str(), "use steps %f %f %f", &x, &y0, &y1); int can = 0, step = 0, n = 0; std::string o; for (float y = y0; y < y1; y += .25f) { const float g = me.w->groundZ(x, y), f = me.floorAt({x, y, g + 3}, 0, 12); if (f < -1e8f || !me.freeAt({x, y, f})) continue; me.teleport(x, y, 270, f); for (int t = 0; t < 4; t++) me.update({}, 1 / 60.f); Perch p; const bool ok = me.perch(-PI / 2, p) || me.perchStep(-PI / 2, p); n++; can += ok; const bool st = p.step; step += st; if (st && !(n % 5)) fprintf(stderr, "  %.2f %.2f yaw %.0f foot %.2f drop %.2f back %.2f rise %.2f\n", p.p.x, p.p.y, p.yaw * 180 / PI, p.on.foot, p.on.drop, p.on.back, p.on.rise); char b[64]; snprintf(b, sizeof b, " %.2f:%.2f%s", y, f, ok ? st ? "S" : "b" : "-"); o += b; } fprintf(stderr, "steps at x %.1f: %d places, %d to sit on, %d of them steps:%s\n", x, n, can, step, o.c_str()); }
    else if (c == "doors") inside::automatic(l.find("shut") == std::string::npos);
    else if (c == "list") { for (auto& t : all) fprintf(stderr, "%s at %.2f %.2f %.2f, yaw %.0f, building %d door %d\n", ROW[t.kind].name, t.at.x, t.at.y, t.at.z, t.yaw * 180 / PI, t.of, t.gate); } else fprintf(stderr, "not understood: %s\n", l.c_str());
    return true;
}
int test() {
    int bad = 0; const auto ok = [&](bool is, const char* what, double a = 0) { bad += !is; printf("use  %-44s %s %.2f\n", what, is ? "ok  " : "FAIL", a); }; std::vector<std::vector<uint8_t>> sent; say = [&](const uint8_t* d, int n) { sent.push_back(std::vector<uint8_t>(d, d + n)); };
    personLoad(); static World w; Player me; me.w = &w; std::vector<vec3> t; const auto box = [&](vec3 a, vec3 b) { const vec3 p[8] = {{a.x, a.y, a.z}, {b.x, a.y, a.z}, {b.x, b.y, a.z}, {a.x, b.y, a.z}, {a.x, a.y, b.z}, {b.x, a.y, b.z}, {b.x, b.y, b.z}, {a.x, b.y, b.z}}; static const int Q[6][4] = {{0, 3, 2, 1}, {4, 5, 6, 7}, {0, 1, 5, 4}, {1, 2, 6, 5}, {2, 3, 7, 6}, {3, 0, 4, 7}}; for (auto& q : Q) for (int k : {0, 1, 2, 0, 2, 3}) t.push_back(p[q[k]]); };
    box({-20, -20, 39}, {20, 20, 40}); box({-1, 2, 40}, {1, 2.45f, 40.45f}); /* a bench without a back */ for (int k = 0; k < 8; k++) box({8, 5 + k * .37f, 40}, {14, 12, 40 + .155f * float(k + 1)}); me.col.build(t, std::vector<uint32_t>(t.size() / 3, uint32_t(M_CONCRETE))); me.teleport(0, 1.2f, 90, 40);
    Camera c; c.yaw = PI / 2; Intent in; in.yaw = c.yaw; std::vector<PersonDraw> none; const auto go = [&](Keys k, float s) { for (int f = 0; f < int(s * 60 + .5f); f++) { in.yaw = c.yaw; step(me, c, in, k, none, 1 / 60.f); k.use = false; PersonDraw q; q.at = me.s.feet; personPose({}, q.now); mine(q, me.s, 1 / 60.f); } }; Keys e; e.use = true;
    go({}, .6f); ok(found.kind == SEAT && !strcmp(words(), "sit down"), "the bench is found"); go(e, .02f); go({}, 1.6f); ok(me.seated() && me.s.sit > .99f && can() == CAN_RISE, "alone one sits without asking anybody", double(sent.size())); go(e, .02f); go({}, 1.2f); ok(!me.seated(), "and gets up again");
    server(true, 5); sent.clear(); c.yaw = PI / 2; go({}, .5f); const vec3 stood = me.s.feet; go(e, .02f); ok(sent.size() == 1 && sent[0].size() == 8 && sent[0][0] == 4 && sent[0][1] == (SEAT << 4 | 1), "with others one asks the server", double(sent.size())); if (sent.empty()) return bad; std::vector<uint8_t> no{4, 0, 1, 0}; no.insert(no.end(), sent[0].begin() + 1, sent[0].begin() + 2); no.push_back(0); no.insert(no.end(), sent[0].begin() + 2, sent[0].end()); for (int k : {9, 0, 0, 0}) no.push_back(uint8_t(k)); go({}, .12f); heard(no.data(), int(no.size())); go({}, 1.f); ok(!me.seated() && length(me.s.feet - stood) < .06f, "whose seat it is already steps back to where one stood", length(me.s.feet - stood)); c.yaw = PI / 2; go({}, .5f); ok(found.kind != SEAT || length(found.seat.p - placeOf(uint16_t(no[6] | no[7] << 8), uint16_t(no[8] | no[9] << 8), uint16_t(no[10] | no[11] << 8))) > NEARBY, "and is offered another place only");
    no[4] = SEAT << 4; heard(no.data(), int(no.size())); go({}, .5f); ok(found.kind == SEAT, "free again when they get up");
    // steps
    me.teleport(11, 6.6f, 270, me.floorAt({11, 6.6f, 42}, 0, 4)); c.yaw = -PI / 2; go({}, .6f); ok(found.kind == SEAT && found.seat.step, "a step is a seat", found.seat.on.drop); sent.clear(); go(e, .02f); go({}, 1.7f); ok(me.seated() && can() == CAN_LEAN && hands() == gesture::STEPS && sent.size() == 2, "the others are told that it is a step", double(sent.size())); const float up = me.s.eye; go(e, .02f); go({}, 1.4f); ok(me.seated() && hands() == gesture::BACK && me.s.eye < up - .05f, "the key again: leaning back", up - me.s.eye); in.ahead = 1; go({}, 1.6f); in.ahead = 0; ok(!me.seated() && hands() == 0, "any step gets up"); go({}, .8f);
    // hands
    sent.clear(); Keys i; i.wave = true; go(i, .05f); ok(sent.size() == 1 && sent[0] == std::vector<uint8_t>({3, gesture::WAVE}), "a wave is two bytes"); go({}, 2.5f); ok(sent.size() == 2 && sent[1][1] == 0 && hands() == 0, "and is over by itself"); Keys p; p.point = true; go(p, 4); ok(hands() == gesture::POINT, "held down one goes on pointing"); go({}, 1.f); ok(hands() == 0, "let go it ends");
    // a high five
    std::vector<PersonDraw> out; PersonDraw d; lookDraw("{}", d); gOthers.clock(1e9, 10); gOthers.look(7, d); { Others::Sample s; s.p = me.s.feet + vec3{0, -.95f, 0}; s.t = 1e9 + 1; s.heading = s.view = PI / 2; gOthers.move(7, s, 11); } Camera eye; eye.p = me.s.feet + vec3{0, 3, 1.7f}; eye.yaw = -PI / 2; gOthers.step(12, .02f, nullptr, eye); go({}, .5f); ok(found.kind == PERSON, "who looks at me can be asked"); sent.clear(); go(e, .02f); ok(hands() == gesture::OFFER && sent.size() == 2 && sent[0][1] == (PERSON << 4 | 1) && sent[0][2] == 7, "the hand goes up, and they are told"); go({}, 5.2f); ok(hands() == 0 && offered < 0, "after five seconds it sinks"); { Keys w; w.pose = gesture::OFFER; sent.clear(); go({}, 1); step(me, c, in, w, none, 1 / 60.f); ok(faces() && hands() == gesture::OFFER && offered == 7, "the same from the wheel"); go({}, 5.2f); } line("use meet 7 5", me); ok(self().mate == 7 && peers[7].mate == 0 && self().arms.met >= 0, "two hands find each other");
    // what it costs: one picture with nothing to use, one beside a bench, one person whose arms do something
    if (getenv("COST")) { server(false, 0); gOthers.all.clear(); Player bare; bare.w = &w; bare.col = me.col; const auto cost = [&](const char* n, float x, float y, float yaw, bool on, bool wave) { me.teleport(x, y, yaw, 40); c.yaw = yaw * PI / 180; in = {}; in.yaw = c.yaw; hintSet = 1; const int N = 6000; double t[2]; PersonDraw d2; personPose({}, d2.now); const Bones raw = d2.now; for (int k = 0; k < 2; k++) { const double t0 = nowSeconds(); for (int f = 0; f < N; f++) { if (k) { Keys q; q.wave = wave; step(me, c, in, q, none, 1 / 60.f); if (wave) d2.now = raw, d2.at = me.s.feet, mine(d2, me.s, 1 / 60.f); } else if (on) me.update(in, 1 / 60.f); } t[k] = (nowSeconds() - t0) / N * 1e6; } printf("use  cost, %-32s %.1f microseconds a picture more than walking alone (%.1f)\n", n, t[1] - t[0], t[0]); }; cost("nothing near", -10, -10, 90, true, false); cost("before a bench", 0, 1.2f, 90, true, false); cost("on steps", 11, 9, 270, true, false); cost("waving", -10, -10, 90, true, true); }
    // nonsense
    for (int k = 0; k < 4; k++) {      // a button by a door, high and low, from the front, from the side and from as far as it is offered: one goes up to it, and the palm lies on it
        static const float P[4][4] = {{0, 1.05f, .99f, 90}, {.55f, .78f, .99f, 90}, {-.60f, .70f, 1.10f, 90}, {.30f, .40f, .92f, 90}}; all.clear(); cell.clear(); Thing t; t.kind = PLATE; t.at = {-10 + P[k][0], -10 + P[k][1], 40 + P[k][2]}; t.yaw = -PI / 2; t.gate = 0; all.push_back(t); cell[{int(std::floor(t.at.x / CELL)), int(std::floor(t.at.y / CELL))}].push_back(0); open_.clear(); me.teleport(-10, -10, 90, 40); c.yaw = PI / 2 - std::atan2(P[k][0], P[k][1]) * .5f; found.kind = NOTHING; go({}, .6f); ok(found.kind == PLATE, "a button is found", k); sent.clear(); go(e, .02f); float took = .02f; for (; sent.empty() && took < 2; took += 1 / 60.f) go({}, 1 / 60.f); ok(sent.size() == 1 && sent[0][1] == (PLATE << 4 | 1) && took < 1.2f, "pressed when one is there, after so many seconds", took);
        float off = 9; for (int f = 0; f < 44; f++) { in.yaw = c.yaw; step(me, c, in, {}, none, 1 / 60.f); PersonDraw q; q.at = me.s.feet; q.yaw = me.s.heading; personPose({}, q.now); mine(q, me.s, 1 / 60.f); for (int s = 0; s < 2; s++) off = std::min(off, length(gesture::hand(q, s) - t.at)); } ok(off < .04f, "the palm lies on it, so many metres off", off); go({}, 1.5f); }
    all.clear(); cell.clear();
    for (int k = 0; k < 4000; k++) { uint8_t b[64]; for (int q = 0; q < 64; q++) b[q] = uint8_t(hash2(k, q)); b[0] = 3 + (k & 1); if (k & 2) b[2] = uint8_t(k % 5), b[3] = 0; heard(b, int(hash2(k, 99) % 65)); } ok(true, "nonsense does no harm"); bad += out::test(); bad += emotes::test(); printf("use test %s\n", bad ? "FAILED" : "passed"); say = nullptr; return bad;
}
}
