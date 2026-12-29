// See interact.h.
#include "sitters.h"
#include "interact.h"
#include "people.h"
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
constexpr Row ROW[KINDS] = {{"", "", 0, 0}, {"seat", "sit down", 1.35f, 0}, {"plate", "open the door", 1.2f, 10}, {"person", "high five", 1.3f, 5}, {"door", "open the door", 1.45f, 0}, {"coffee", "take a coffee", 1.35f, 0}, {"bin", "throw it away", 1.35f, 0}, {"drink", "take a sip", 0, 0}, {"read", "open a book", 0, 0}, {"tray", "take a meal", 1.35f, 0}};
constexpr float SIDE = 35 * PI / 180, NEARBY = .5f /* two seats closer than that are one */; constexpr int KNOWN = 3 /* so often somebody has to have done a thing to know it */;
double now = 0;      // seconds of this walk: goes on with step()
std::vector<Thing> all; std::map<std::pair<int, int>, std::vector<int>> cell; constexpr float CELL = 4; std::map<int, double> open_;      // which things are pressed, and until when
struct Peer { gesture::Arms arms; desk::Work work, borne; vec3 bagBy{0, 0, -99}; float bagZ = 0; /* where the backpack was put down, and how much lower than the seat */ uint8_t pose = 0, seat = 0 /* STEPS or BACK: how somebody sits */; bool looked = false, sat = false; Steps on; double since = 0, till = 1e18; vec3 at; float height = 1; int mate = -1 /* with whom a high five is under way */; double met = 0, reply = 0; bool seen = false; uint8_t holds = 0 /* what is in the hand: docs/ONLINE.md */; bool phone = false, dry = false /* an open umbrella over them */; float way = 0 /* where the body looks */, minds = 0 /* 0..1: looks into the telephone of somebody else */; vec3 lens; inside::Chair chair; bool scraped = false; double askedAt = -9; int chaired = 0 /* 0 not asked yet, 1 sits or is about to on that chair, -1: on something else */; double opens = -9, sip = -9, drawn = -9; int plate = -1; double press = -9; /* whose hand is at a button, and since when */ };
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
void clapped(vec3 at, bool two) { soundAt(two ? "five" : "clap", at, two ? 72.f : 76.f); birdsStartle(at, two ? 7.f : 11.f); }
vec3 palms(vec3 a, float ha, vec3 b, float hb) { return {(a.x + b.x) * .5f, (a.y + b.y) * .5f, std::min((a.z + 1.387f * ha + b.z + 1.387f * hb) * .5f + .24f, std::min(a.z + 1.387f * ha, b.z + 1.387f * hb) + .36f)}; }
vec3 opens(const Walker& w) { vec3 way; float step; return inside::asking(w.feet, way, step) ? way * 1.2f : w.vel; }      // who has just opened a door has his hand on it, also standing
// ---- the umbrella (docs/INTERACT.md, 22): no key. Some seconds after one has come into the rain it goes up, and under a roof it is shut again
constexpr uint8_t UMBRELLA = 11, CUP = 8, BOOK = 10, PAD = 6, LAPTOP = 7 /* these three lie on the table before them */, TRAYS = 12, BREADS = 13 /* a tray with a meal, with a sandwich */; bool tray(uint8_t holds) { return holds == TRAYS || holds == BREADS; } bool brolly = true;
void rains(Player& me, float dt) {
    static float left = 0, in = 0, out = 0; static bool roof = false; if ((left -= dt) < 0) { left = .25f; const vec3 head = me.s.feet + vec3{0, 0, me.s.eye + .5f}; roof = inside::within(me.s.feet + vec3{0, 0, 1}) || me.open(head, {0, 0, 1}, 30) < 29; }
    const bool falls = weatherNow().rain > .9f && weatherNow().snow < .1f, wants = brolly && falls && !roof && !me.s.flying && !me.seated(); Peer& I = self(); in = wants ? in + dt : 0; out = wants ? 0 : out + dt;
    if (!I.holds && in > 2.2f) I.holds = UMBRELLA; else if (I.holds == UMBRELLA && (out > (falls && brolly && !me.seated() && !me.s.flying ? .7f : 1.6f))) I.holds = 0;
}
// Whoever has a chair at a table draws it out by its back, and it goes with him: nothing is sent for it but the seat. True when he sits there with his arms on the table
bool seatAtTable(int id, Peer& p, const Walker& w, gesture::Reach& r) {
    const auto s = seats.find(id); const bool has = s != seats.end() || w.sit > 0; if (!has) { p.chaired = 0; return false; } if (!gMe) return false;
    if (!p.chaired || (p.chaired < 0 && now - p.askedAt > 1.2) /* the house may not have been here yet: whoever comes in later sees him at his table, too */) { p.askedAt = now; p.chaired = inside::chairAt(gMe->col, w.sit > 0 && s == seats.end() ? w.seat : s->second.at, p.chair) ? 1 : -1; p.scraped = w.sit > 0; } if (p.chaired < 0) return false;
    const inside::Chair& c = p.chair; const vec3 f = c.fwd(); const float out = inside::Chair::OUT_ - c.edge, in = inside::Chair::IN - c.edge, mine = id ? -1 : gMe->draws();
    if (w.sit > .6f) inside::chairTo(c, clampf(-dot(w.feet - c.at, f), in, out), true); else if (id || mine > .08f) { inside::chairTo(c, out, false); if (!p.scraped) p.scraped = true, soundAt("scrape", c.at + vec3{0, 0, .1f}, 50); }
    if (w.sit < .01f && (id ? flat(w.feet - c.at) < 1.1f : mine >= 0 && mine < .26f && !gMe->rising())) { const float back = mine >= 0 ? out * smoothstep(.08f, .24f, mine) : out; r.on = true; r.at = c.at - f * (back + .21f) + vec3{0, 0, .90f}; r.palm = normalize(f * .5f + vec3{0, 0, -1}); r.way = f; r.grip = .45f; }
    return w.sit > .9f;
}
// The backpack of who sits stands beside them: on the seat if that is broad enough, as a bench is, else on the floor. Beside a chair it hung in the air at the height of the seat
void bagBeside(Peer& p, PersonDraw& d, const Walker& w) {
    static const int BAG = personBone("bag"); if (BAG < 0 || !gMe || !d.bag || !d.bagDown || w.sit <= 0) { if (w.sit <= 0) p.bagBy.z = -99; return; } const float s = .43f * d.height * d.wide;
    if (length(p.bagBy - w.seat) > .05f) { p.bagBy = w.seat; p.bagZ = 0; const vec3 o = w.seat + vec3{std::sin(w.heading) * s, -std::cos(w.heading) * s, .20f}; Bvh::Hit h; if (gMe->col.trace(o, {0, 0, -1}, 1.4f, h) && h.t - .20f > .06f) p.bagZ = .20f - h.t; }
    if (p.bagZ < 0) d.now.m[BAG][11] += (w.seat.z + p.bagZ - d.at.z) / d.height, d.before.m[BAG][11] += (w.seat.z + p.bagZ - d.at0.z) / d.height;
}
void dress(int id, PersonDraw& d, const Walker& w, float dt, const stances::Stance* sits = nullptr) {
    auto it = peers.find(id); if (it == peers.end()) { if (length(w.feet - eyeAt) > 25) return; it = peers.emplace(id, Peer{}).first; } Peer& p = it->second; p.at = w.feet; p.height = d.height; p.seen = true; p.way = w.heading;
    if (p.arms.met >= 0 && now - p.met > 1.4) p.arms.met = -1; if (p.reply > 0 && now > p.reply + 2) p.reply = 0; /* nobody saw it: it is over */ if (p.reply > 0 && now > p.reply) { p.reply = 0; pose(p, gesture::WAVE, now, 1.7f); } if (p.pose && now > p.till) p.pose = 0, p.till = 1e18;
    if (p.mate >= 0) { if (now - p.met > 1.2) p.mate = -1; else if (const auto o = peers.find(p.mate); o != peers.end() && o->second.seen) p.arms.mate = palms(p.at, p.height, o->second.at, o->second.height); }
    if (w.sit <= 0) { if (id && p.sat) p.seat = 0; p.sat = p.looked = false; } else p.sat = true; /* the word that it is a step comes before one sees them sit */ if (w.sit <= 0) {} else if (id && !p.looked && gMe) p.looked = true, stepsAt(gMe->col, w.seat, w.heading, p.on); bagBeside(p, d, w);
    gesture::Reach r; if (p.plate >= 0 && now - p.press < .75) { const Thing& t = all[size_t(p.plate)]; r.on = true; r.at = t.at; r.palm = {-std::cos(t.yaw), -std::sin(t.yaw), 0}; r.way = normalize(vec3{r.palm.x * .3f, r.palm.y * .3f, 1}); r.grip = .10f; if (t.kind == COFFEE || t.kind == BIN) r.way = normalize(vec3{r.palm.x, r.palm.y, .15f}), r.palm = {r.palm.y, -r.palm.x, 0}, r.palm = r.palm * -1.f, r.grip = .4f, r.keeps = t.kind == BIN; if (t.kind == BIN) { const vec3 e = t.at - w.feet; r.way = normalize(vec3{e.x, e.y, 0}); r.palm = {-r.way.y, r.way.x, 0}; r.at = t.at + vec3{0, 0, .12f}; } }
    else if (p.plate = -1; w.sit <= 0 && !p.pose && w.onGround() && (!id || length(w.feet - eyeAt) < 25)) if (inside::Grip g; inside::grip(w.feet, !id && gMe ? opens(w) : w.vel, w.heading, g)) { r.on = true; r.at = g.at; r.palm = g.into; r.way = g.pull ? normalize(vec3{g.into.y, -g.into.x, .5f}) : vec3{0, 0, 1}; r.grip = g.pull ? .55f : .08f; }
    const bool desk = seatAtTable(id, p, w, r);
    if (!desk && !p.pose && p.holds != UMBRELLA && p.holds != CUP && !tray(p.holds) && (!p.seat || w.sit <= 0) && !r.on && !gesture::busy(p.arms) && p.arms.met < 0) return;
    gesture::In in; in.carry = p.holds == UMBRELLA && w.sit <= 0 ? gesture::BROLLY : p.holds == CUP ? gesture::CUP : gesture::EMPTY; in.sip = now - p.sip < gesture::SIPS ? float(now - p.sip) : -1; in.pose = p.pose; const float rel = turned(w.view - w.heading), heed = heeds(rel); in.view = p.pose == gesture::POINT ? rel : rel * heed; in.pitch = p.pose == gesture::POINT ? w.pitch : w.pitch * heed; in.sit = w.sit; in.seat = w.sit > 0 ? p.seat : uint8_t(0); in.first = w.first; in.on = p.on; in.reach = &r; in.desk = desk; const uint8_t has = p.holds == PAD ? desk::NOTES : p.holds == LAPTOP ? desk::LAPTOP : p.holds == TRAYS ? desk::MEAL : p.holds == BREADS ? desk::BREAD : desk::has(id); in.tray = tray(p.holds) && !desk; in.reads = desk && p.holds == BOOK && inside::books(p.chair); if (in.reads) inside::bookTo(p.chair, uint32_t(id ? id : myId)); if (desk) in.edge = p.chair.at + p.chair.fwd() * p.chair.edge + vec3{0, 0, p.chair.top}; if (desk) desk::step(p.work, id ? id : myId, p.chair.at, gOthers.now > 0 ? gOthers.now : now, dt, (!p.holds || p.holds == PAD || p.holds == LAPTOP || tray(p.holds)) && !p.pose, has, d.build), in.work = &p.work; else p.work = {}; in.time = float(std::fmod(now, 3600.)); in.dt = dt; in.who = uint32_t(id); in.way = sits;
    if (gesture::apply(p.arms, d, in)) clapped(gesture::hand(d, 1), p.arms.met >= 0);
    if (in.tray) { if (p.arms.up[0] > .4f || p.arms.up[1] > .4f) desk::carry(p.borne, in.who, has, gesture::trayAt(d), d.yaw); } else p.borne = {};
    if (desk && !in.reads) desk::lay(p.work, in.who, in.edge, p.chair.yaw, in.time);
    { const bool up = p.pose == gesture::PHOTO || p.pose == gesture::SELFIE; p.phone = up || (p.phone && p.arms.up[1] > .25f && !p.pose && (!p.arms.doing[1] || p.arms.turns[1] > .45f)); if (p.phone && p.arms.up[1] > .25f) d.thing = 1; const uint8_t has = p.phone ? uint8_t(gesture::EMPTY) : gesture::shows(p.arms); const bool open = has == gesture::BROLLY; if (has == gesture::CUP) d.thing = 2; p.drawn = now; if (open) d.thing = 3; if (open != p.dry && length(w.feet - eyeAt) < 12) soundAt("cloth", w.feet + vec3{0, 0, 1.9f}, open ? 58.f : 50.f); p.dry = open; }      // out of the pocket on the way up, and back into it
}
void meets(int a, int b) {      // both hands go up, wherever they are now, and come together
    if (a == myId && myId) a = 0; if (b == myId && myId) b = 0; if (a == b) return; Peer &p = peers[a], &q = peers[b]; for (Peer* o : {&p, &q}) { gesture::meet(o->arms, {0, 0, -99}); o->met = now; o->pose = 0; o->till = 1e18; } p.mate = b; q.mate = a; p.arms.mate = q.arms.mate = palms(p.at, p.height, q.at, q.height); if (a && b) return; offered = -1; offers.erase(a ? a : b); knows(PERSON); tellHands();
}
double gives = 0, emptyAt = 0; Kind gave = NOTHING; int goal = -1; float going = 0; Perch toChair; float walks = 0 /* seconds he still has to get to the back of that chair */;      // the button one is stepping up to, and for how long already
bool studies(const Player& me) { const Peer& p = self(); return me.draws() >= .97f && !me.rising() && p.chaired > 0 && !p.chair.hall && (!p.holds || p.holds == BOOK || p.holds == PAD || p.holds == LAPTOP); }      // sits at a table and may have something before them: E goes on from one to the next
uint8_t after(uint8_t holds) { return holds == PAD ? LAPTOP : holds == LAPTOP ? 0 : holds == BOOK || !inside::books(self().chair) ? PAD : BOOK; }
const char* wordsFor(uint8_t next) { return next == BOOK ? "open a book" : next == PAD ? "take a pad" : next == LAPTOP ? "open the laptop" : "put it away"; }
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
    for (int a = i - 1; a <= i + 1; a++) for (int b = j - 1; b <= j + 1; b++) if (const auto it = cell.find({a, b}); it != cell.end()) for (int k : it->second) { const Thing& t = all[size_t(k)]; if ((t.kind == BIN && self().holds != CUP) || ((t.kind == COFFEE || t.kind == TRAY) && self().holds && self().holds != UMBRELLA)) continue; const vec3 e = t.at - chest; const float d = length(e); if (d > ROW[t.kind].reach + .05f || open_.count(k)) continue; const float off = std::fabs(turned(std::atan2(e.y, e.x) - yaw)); if (off > (me.s.camera > .5f ? 1.05f : SIDE) && flat(e) > .25f) continue; /* over the shoulder nobody aims that well */ const vec3 f{std::cos(t.yaw), std::sin(t.yaw), 0}; if ((t.kind != BIN && dot(f, e) > .1f) || t.gate < 0) continue; /* from behind it */ if (const float v = d + off * .5f; v < score) score = v, best = k; }
    return best;
}
// A chair at a table: the way to it goes round the side on which one stands
bool chairThere(const Player& me, float yaw, const std::function<bool(vec3)>& taken) {
    inside::Chair c; if (!inside::chairBefore(me.col, me.s.feet, yaw, taken, c)) return false; Perch p; p.chair = true; p.p = c.seat(); p.out = c.out(); p.yaw = c.yaw; const vec3 f = c.fwd(), sd{-f.y, f.x, 0}, e = me.s.feet - c.at; const float on = dot(e, sd) < 0 ? -1.f : 1.f; p.front = c.at + f * (c.edge - .24f);
    for (float g : {on, -on}) { p.by = c.at + sd * (g * .50f) + f * (c.edge - inside::Chair::OUT_ - .12f); const vec3 up{0, 0, .62f}; const float z = me.floorAt(p.by + vec3{0, 0, .2f}, 0, .6f); if (std::fabs(z - c.at.z) > .06f) continue; bool shut = false; for (float h : {.62f, 1.2f}) for (vec3 q : {f, sd, f * -1.f, sd * -1.f}) shut |= me.col.occluded(p.by + vec3{0, 0, h}, q, .17f); (void)up; if (shut || me.col.occluded(me.s.feet + vec3{0, 0, 1.05f}, p.by - me.s.feet, .98f)) continue; found.seat = p; return true; }
    // rows of a dining hall stand so close that there is no room beside it: from where one stands, if that is behind it, and back there again
    const float z = me.floorAt(me.s.feet + vec3{0, 0, .2f}, 0, .6f); if (std::fabs(z - c.at.z) > .06f || dot(e, f) > c.edge - inside::Chair::OUT_ + .10f || flat(e) > 1.05f) return false; p.by = vec3{me.s.feet.x, me.s.feet.y, z}; found.seat = p; return true;
}
}
static size_t nearest(vec3 p) { size_t b = ~size_t(0); float d = .30f; for (size_t t = 0; t < all.size(); t++) if (const float l = length(all[t].at - p); all[t].kind == PLATE && l < d) d = l, b = t; return b; }      // another version of the campus may have it some centimetres away
std::function<void(const uint8_t*, int)> say;
const std::vector<Thing>& things() { return all; }
bool keeps(vec3 p) { for (auto& s : seats) if (length(vec2{s.second.at.x - p.x, s.second.at.y - p.y}) < NEARBY && std::fabs(s.second.at.z - p.z) < 1) return true; return false; }
static int before_ = -1; bool faces() { return before_ >= 0; }
uint8_t hands() { const Peer& p = self(); const int o = inside::opens(); /* that a door goes comes before a gesture, that it is still held behind it */ return uint8_t((o > 1 ? gesture::OPENS : p.pose ? p.pose : now - p.sip < 1.2 && p.holds == CUP ? gesture::SIP : o ? gesture::OPENS : p.seat) | p.holds << 4); } bool opens(int id) { const auto it = peers.find(id); return it != peers.end() && it->second.opens > now; }
void left(int id) { seats.erase(id); offers.erase(id); if (const auto it = peers.find(id); it != peers.end()) { it->second.pose = it->second.seat = it->second.holds = 0; it->second.sat = false; } }
void take(uint8_t what) { self().holds = what & 15; if (what == CUP) emptyAt = now + 300; } int inHand(int id) { const auto it = peers.find(id); return it == peers.end() ? 0 : it->second.holds; }
void gone(int id) { out::gone(id); peers.erase(id); seats.erase(id); offers.erase(id); }
bool moves(int id) { const auto it = peers.find(id); return it != peers.end() && (it->second.pose || gesture::busy(it->second.arms)); }
float held(int plan, int gate) { float t = 0; if (!open_.empty()) for (auto& q : open_) if (const Thing& o = all[size_t(q.first)]; o.of == plan && o.gate == gate && q.second - now < ROW[PLATE].holds - .6) t = std::max(t, float(q.second - now)); return t; }
// The buttons beside doors. They are built by src/pushplates.cpp, which stays at home when the browser's program is made: that one has them from a list, src/things.inc, and the server from another, server/src/things.js. THINGS=1 in the environment of a native start writes both anew.
static const float PLATES[][4] = {
#include "things.inc"
};
static const float BINS[][5] = {
#include "bins.inc"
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
    for (auto& t : all) { if (t.kind != PLATE) continue; const vec3 before = t.at + vec3{std::cos(t.yaw), std::sin(t.yaw), 0}; float best = 5; auto& P = inside::plans(); for (size_t k = 0; k < P.size(); k++) for (size_t g = 0; g < P[k].gate.size(); g++) if (auto& G = P[k].gate[g]; G.kind == 'd' && G.leaves && std::fabs(G.at.z - t.at.z) < 2.5f) if (const float d = flat(G.at - before); d < best) best = d, t.of = int16_t(k), t.gate = int(g); }      // the door on the side from which one presses
    // where one gets coffee, and what one throws it into: those that belong to the rooms by hand, the rest from the world, listed for the browser by a start with THINGS=1
    static const float COUNTERS[][4] = {{-10.77f, -211.82f, 42.25f, PI} /* Butler, the lounge */, {-93.55f, -76.7f, 47.91f, 0} /* Dodge */, {-168.2f, 96.5f, 42.20f, -PI / 2} /* the Diana Center */, {-211.5f, 48.7f, 42.14f, -PI / 2} /* Milstein */, {57.3f, 187.03f, 47.25f, -PI / 2} /* Mudd */};
    const auto add = [&](Kind k, vec3 at, float yaw) { Thing t; t.kind = k; t.at = at; t.yaw = yaw; t.gate = 0; all.push_back(t); }; for (auto& q : COUNTERS) add(COFFEE, {q[0], q[1], q[2]}, q[3]); /* the counter at Ferris Booth, two meals and a sandwich */ for (float x : {-61.2f, -59.2f, -57.0f}) { add(TRAY, {x, -228.34f, 44.93f}, PI / 2); all.back().of = x > -58; } add(TRAY, {74.30f, -242.39f, 40.80f}, PI); all.back().of = 0; /* the stand by the door in John Jay, a meal */ for (float x : {-11.6f, -12.15f}) add(BIN, {x, -217.56f, 41.98f}, 0);
#ifndef __EMSCRIPTEN__
    if (getenv("THINGS")) if (FILE* f = fopen("src/bins.inc", "w")) { fprintf(f, "// carts with coffee (1) and bins (0): place and direction; written by a start with THINGS=1 (src/interact.cpp)\n"); for (size_t p = 0; p < w.protos.size(); p++) { const std::string& n = w.protos[p].name; const bool cart = n == "cl_coffee"; if (!cart && n.compare(0, 12, "trash_campus") && n != "trash_nyc" && n != "cl_basket" && n != "bw_drum" && n.compare(0, 6, "np_bin")) continue; for (auto& i : w.inst[p]) { const float a = i.yaw - PI / 2; const vec3 o = cart ? i.p + vec3{std::cos(a) * .80f, std::sin(a) * .80f, 1.03f} : i.p + vec3{0, 0, .9f}; fprintf(f, "{%.2ff, %.2ff, %.2ff, %.3ff, %d},\n", double(o.x), double(o.y), double(o.z), double(turned(a)), int(cart)); } } fclose(f); }
#endif
    for (auto& q : BINS) add(q[4] > 0 ? COFFEE : BIN, {q[0], q[1], q[2]}, q[3]);
    for (size_t k = 0; k < all.size(); k++) cell[{int(std::floor(all[k].at.x / CELL)), int(std::floor(all[k].at.y / CELL))}].push_back(int(k));
}
void lastKey(bool p) { pad = p; } bool byPad() { return pad; }
// ---- the net --------------------------------------------------------------------------------------------------------------
void server(bool k, int me) {      // also after the line was cut: the server has forgotten what this window held
    if (me != myId) seats.clear(); offers.clear(); for (auto it = seats.begin(); it != seats.end();) it = it->first ? seats.erase(it) : std::next(it); serves = k; myId = me; told = 0; for (auto& q : peers) if (q.first) q.second.holds = 0; /* what they hold now is said again */ out::forget(); tellHands(); if (const auto s = seats.find(0); s != seats.end()) sendUse(SEAT, 1, s->second.a, s->second.b, s->second.c);
}
void heard(const uint8_t* d, int n) {
    if (n && d[0] == 5) return out::heard(d, n);
    if (n < 4 || (d[0] != 3 && d[0] != 4)) return; const auto u16 = [](const uint8_t* p) { return uint16_t(p[0] | p[1] << 8); }; const auto u32 = [](const uint8_t* p) { return uint32_t(p[0]) | uint32_t(p[1]) << 8 | uint32_t(p[2]) << 16 | uint32_t(p[3]) << 24; }; const int many = u16(d + 2), size = d[0] == 3 ? 8 : 12; if (n < 4 + many * size) return;
    for (int k = 0; k < many; k++) { const uint8_t* q = d + 4 + k * size;
        if (d[0] == 3) { const int id = int(u32(q)); if (id <= 0 || id == myId) continue; Peer& p = peers[id]; p.holds = q[4] >> 4; const uint8_t to = q[4] & 15; const float age = q[5] * .1f; if (to == gesture::OPENS) { p.opens = now + 20; continue; } p.opens = std::min(p.opens, now + .3); if (to == gesture::SIP) { if (now - p.sip > 1.5) p.sip = now - age; p.pose = 0; p.till = 1e18; continue; } if (to >= gesture::POSES) continue; const bool wave = to == gesture::WAVE && p.pose != to; if (gesture::seated(to) || !to) p.seat = to; if (to && to == p.pose) { p.till = now + 20; continue; } pose(p, gesture::seated(to) ? uint8_t(0) : to, now - age, 20.f); p.arms.t = std::max(p.arms.t, age); if (wave && age < 1) if (const auto g = gOthers.all.find(id); g != gOthers.all.end()) answers(g->second.p); continue; }
        const int kind = q[0] >> 4, state = q[0] & 15, who = int(u32(q + 8)); const float age = q[1] * .1f; const uint16_t a = u16(q + 2), b = u16(q + 4), c = u16(q + 6);
        if (kind == SEAT) {
            if (who == myId) continue; if (const auto s = seats.find(0); gMe && s != seats.end() && s->second.a == a && s->second.b == b && s->second.c == c && (state || !who)) { walks = 0, gMe->stepBack(); seats.erase(0); }      // somebody was first
            if (who <= 0) continue; if (state) { if (!(seats.count(who) && !state)) seats[who] = {a, b, c, placeOf(a, b, c), now}; } else seats.erase(who);
        } else if (kind == PLATE) { const vec3 p = placeOf(a, b, c); for (size_t t = 0; t < all.size(); t++) if (all[t].kind == PLATE && t == nearest(p)) { if (age < ROW[PLATE].holds) { open_[int(t)] = now + ROW[PLATE].holds - age; if (age < .5f && who != myId) pressed(who, int(t)); } } }
        else if (kind == PERSON) { const int to = int(a) | int(b) << 16; if (state == 2) meets(who, to); else if (state == 1 && to == myId) offers[who] = now + ROW[PERSON].holds - age; }
    }
}
// ---- the player -----------------------------------------------------------------------------------------------------------
static void offer(Player& me, int id) {
    offered = id; offerEnds = now + ROW[PERSON].holds; sendUse(PERSON, 1, uint16_t(id), uint16_t(id >> 16)); pose(self(), gesture::OFFER, now, ROW[PERSON].holds); (void)me;
}
void ridden(Player& me, float dt) { now += dt; walks = 0; out::behind(gOthers.behind()); out::step(now, dt); gMe = &me; eyeAt = me.s.feet; Peer& I = self(); I.pose = I.seat = 0; if (I.holds == UMBRELLA || I.holds == CUP || tray(I.holds)) I.holds = 0; if (seats.count(0)) seats.erase(0), sendUse(SEAT, 0); found.kind = NOTHING; said = ""; there = 0; tellHands(); }
void step(Player& me, Camera& c, const Intent& in, const Keys& k, const std::vector<PersonDraw>& people, float dt) {
    now += dt; out::behind(gOthers.behind()); out::step(now, dt); gMe = &me; eyeAt = me.s.feet; Peer& I = self(); for (auto it = open_.begin(); it != open_.end();) it = it->second < now ? open_.erase(it) : std::next(it);
    for (size_t q = 0; q < later.size();) if (now >= later[q].t) { const Click c = later[q]; if (c.motor) { const Thing& t = all[size_t(c.k)]; if (t.of >= 0) { auto& G = inside::plans()[size_t(t.of)].gate[size_t(t.gate)]; soundAt("opener", G.to(0, G.in, G.leafH), 52); } later[q] = later.back(); later.pop_back(); } else { soundAt("plate", all[size_t(c.k)].at, 58); later[q] = {now + .18, c.k, true}; q++; } } else q++;
    const auto taken = [&](vec3 q) { for (auto& s : seats) if (s.first && length(vec2{s.second.at.x - q.x, s.second.at.y - q.y}) < NEARBY && std::fabs(s.second.at.z - q.z) < 1) return true; for (auto& o : people) if (length(vec2{o.at.x - q.x, o.at.y - q.y}) < NEARBY && (o.folk >= 0 || length(o.at - me.s.feet) > .45f /* another player, not the walker */)) return true; return gPeople.seatDue(q) || sitters::due(q); /* somebody passing by sits there, whether this device draws them or not */ };
    const bool sits = me.seated() || walks > 0, able = !me.s.flying && me.s.onGround() && me.s.climb <= 0 && me.s.speed < 2.2f; ask -= dt;
    if (ask < 0) for (auto s = seats.begin(); s != seats.end();) { const auto g = s->first ? gOthers.all.find(s->first) : gOthers.all.end(); if (s->first && now - s->second.told > 7 /* he may have a chair to draw out first */ && (g == gOthers.all.end() || g->second.away || !(g->second.is.state & Others::SITS))) s = seats.erase(s); else ++s; }      // the word that they got up may be lost, and people on old pages never say it
    const bool tells = k.use || I.holds == CUP /* else the line would say "take a sip", and E sit down */ || online::thumbs() || hintSet == 1 || (!hintSet && known(SEAT) < KNOWN);      // a seat is looked for when somebody is to be told of it
    const auto wall = [&](vec3 q) { return taken(q) || inside::chairHere(me.col, q, me.s.feet.z); };      // a chair at a table that is not to be had was taken for a wall: one sat on its back, or on the table
    // what is before me: four times a second, and at once when the key goes down
    if (sits || !able) found.kind = NOTHING, found.which = -1; else if (k.use || ask < 0) { ask = .25f; const Kind was = found.kind; const int who = found.which; found.kind = NOTHING; found.which = -1; if (const int p = person(me, c.yaw); p >= 0) found.kind = PERSON, found.which = p; else if (int K, g; inside::before(me.s.feet, c.yaw, K, g)) found.kind = DOOR, found.which = K * 1024 + g; else if (const int t = thing(me, c.yaw); t >= 0) found.kind = Kind(all[size_t(t)].kind), found.which = t; else if (tells && chairThere(me, c.yaw, taken)) found.kind = SEAT; else if (tells && (found.seat = {}, true) && (me.perch(c.yaw, found.seat, wall) || me.perchStep(c.yaw, found.seat, wall))) found.kind = SEAT; if (found.kind == NOTHING && self().holds == CUP && now - self().sip > gesture::SIPS) found.kind = DRINK; if (found.kind != was || found.which != who) found.since = 0; }
    if (sits && studies(me)) found.kind = READ;
    found.since += dt;
    if (k.use && !me.s.flying) {
        if (walks > 0) {}
        else if (sits && I.holds == CUP) { if (now - I.sip > gesture::SIPS) I.sip = now, knows(DRINK); }      // up again by walking
        else if (sits && tray(I.holds) && I.chaired > 0 && !me.rising()) { if (me.draws() >= .97f) I.holds = 0, soundAt("cloth", me.s.feet + vec3{0, 0, .8f}, 48); }
        else if (sits && studies(me)) { I.holds = after(I.holds); knows(READ); soundAt("cloth", me.s.feet + vec3{0, 0, .8f}, 48); }
        else if (sits && I.chaired > 0 && !I.chair.hall && !me.rising() && me.draws() < .97f) {}      // the chair is on its way to the table still
        else if (sits) { if (onSteps) I.seat = I.seat == gesture::BACK ? gesture::STEPS : gesture::BACK; else me.getUp(); }
        else if (found.kind == SEAT) { const Seat s = codeOf(found.seat.p); seats[0] = s; sendUse(SEAT, 1, s.a, s.b, s.c); onSteps = found.seat.step; I.on = found.seat.on; I.seat = onSteps ? gesture::STEPS : 0; if (found.seat.chair) toChair = found.seat, walks = 1.8f; else me.sitDown(found.seat); knows(SEAT); found.kind = NOTHING; }
        else if (found.kind == DOOR) { inside::ask(found.which / 1024, found.which % 1024, me.s.feet); found.kind = NOTHING; }
        else if (found.kind == PLATE) { goal = found.which; going = 0; knows(PLATE); found.kind = NOTHING; }
        else if (found.kind == COFFEE || found.kind == BIN || found.kind == TRAY) { I.plate = found.which; I.press = now; gives = now + .55; gave = found.kind; knows(found.kind); found.kind = NOTHING; }      // one reaches out for it, then it is in the hand, or gone
        else if (found.kind == DRINK) { I.sip = now; knows(DRINK); found.kind = NOTHING; }
        else if (found.kind == PERSON) { offer(me, found.which); found.kind = NOTHING; }
    }
    if (gives > 0 && now > gives) { gives = 0; if (gave == COFFEE) { I.holds = CUP; I.sip = -9; emptyAt = now + 300; soundAt("trickle", me.s.feet + vec3{0, 0, 1}, 44); I.plate = -1; } else if (gave == TRAY) { I.holds = I.plate >= 0 && all[size_t(I.plate)].of ? BREADS : TRAYS; emptyAt = now + 900; soundAt("cloth", me.s.feet + vec3{0, 0, 1}, 50); I.plate = -1; } else { I.holds = 0; soundAt("cloth", me.s.feet + vec3{0, 0, .9f}, 52); } }
    if ((I.holds == BOOK || I.holds == PAD || I.holds == LAPTOP) && (!me.seated() || me.rising())) I.holds = 0;
    if (tray(I.holds) && I.chaired > 0 && me.rising() && I.work.thing) I.holds = 0;      // it stays behind on the table and is cleared away
    if ((I.holds == CUP || tray(I.holds)) && (now > emptyAt || me.s.flying)) I.holds = 0;      // nobody carries it about for ever
    if (goal >= 0) { const Thing& t = all[size_t(goal)]; going += dt; const vec3 e = before(t, me.s.feet) - me.s.feet; if (me.s.flying || me.seated() || flat(t.at - me.s.feet) > 1.9f) goal = -1; else if (flat(e) < .07f || flat(t.at - me.s.feet) < STAND || going > 1.1f) { const Seat s = codeOf(t.at); open_[goal] = now + ROW[PLATE].holds; pressed(0, goal); sendUse(PLATE, 1, s.a, s.b, s.c); goal = -1; } }      // pressed when the hand can get there; whoever is held up by something presses all the same
    // the hands: a tap lasts as long as the movement needs, held down it goes on
    before_ = !sits && able && (ring::open() || k.pose == gesture::OFFER) ? person(me, c.yaw) : -1; if (k.pose == gesture::OFFER) { if (before_ >= 0) offer(me, before_); }
    else if (k.pose && !me.s.flying) { if (offered >= 0) sendUse(PERSON, 0), offered = -1; pose(I, k.pose, now, gesture::lasts(k.pose)); if (k.pose == gesture::WAVE) answers(me.s.feet); }      // taken from the wheel
    { static bool was[4] = {}; const bool is[4] = {k.wave, k.point, k.clap, k.come}; static const uint8_t P[4] = {gesture::WAVE, gesture::POINT, gesture::CLAP, gesture::COME}; for (int q = 0; q < 4; q++) { if (is[q] && !was[q] && !me.s.flying) { if (offered >= 0) sendUse(PERSON, 0), offered = -1; pose(I, P[q], now, gesture::lasts(P[q])); if (!q) answers(me.s.feet); } else if (is[q] && I.pose == P[q]) I.till = std::max(I.till, now + .25); was[q] = is[q]; } }
    if (offered >= 0) { const auto g = gOthers.all.find(offered); const bool near = g != gOthers.all.end() && !g->second.away && flat(g->second.p - me.s.feet) < 1.9f; if (now > offerEnds || !near || (me.s.speed > .9f && (in.ahead != 0 || in.aside != 0))) { sendUse(PERSON, 0); offered = -1; if (I.pose == gesture::OFFER) I.pose = 0; } }
    if (I.pose && now > I.till) I.pose = 0;
    { static uint8_t was = 0; if (k.holds) { if (I.pose != k.holds) { if (offered >= 0) sendUse(PERSON, 0), offered = -1; pose(I, k.holds, now, 20); } I.till = now + 1; } else if (was && I.pose == was) I.pose = 0; was = k.holds; }
    // the body turns to whom or what the hand goes: seen from outside it would else reach behind itself
    { float to = 1e9f; if (offered >= 0 || (I.mate >= 0 && now - I.met < 1)) { const auto g = gOthers.all.find(offered >= 0 ? offered : I.mate); if (g != gOthers.all.end()) to = std::atan2(g->second.p.y - me.s.feet.y, g->second.p.x - me.s.feet.x); } else if ((I.pose == gesture::POINT || I.pose == gesture::WAVE || I.pose == gesture::COME || I.pose == gesture::THUMB || I.pose == gesture::BOW) && std::fabs(turned(c.yaw - me.s.heading)) > .8f) to = c.yaw; else if (k.holds && !me.seated()) to = c.yaw; { const Peer& p = peers[0]; const int k = goal >= 0 ? goal : p.plate >= 0 && now - p.press < .75 ? p.plate : -1; if (k >= 0) to = std::atan2(all[size_t(k)].at.y - me.s.feet.y, all[size_t(k)].at.x - me.s.feet.x); } if (to < 9) me.face(to, dt); }
    Intent go = in; if (const int o = offered >= 0 ? offered : I.mate; o > 0 && !me.seated() && (offered >= 0 || now - I.met < gesture::MEET) && in.ahead == 0 && in.aside == 0) if (const auto g = gOthers.all.find(o); g != gOthers.all.end()) {      // half a step closer, if the arms would not reach: each does it for themselves
        const vec3 e = g->second.p - me.s.feet; const float d = flat(e), a = std::atan2(e.y, e.x) - in.yaw; if (d > .90f) { const float v = clampf((d - .84f) * 2.4f, .22f, .48f); go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = true; } }      /* slowly: a long stride there looks like fencing */
    { vec3 way; float step = 0; if (in.ahead == 0 && in.aside == 0 && inside::asking(me.s.feet, way, step) && step != 0) { const float a = std::atan2(way.y, way.x) - in.yaw, v = step > 0 ? .8f : -.75f; go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = step < 0; go.keep = true; } else if (in.ahead == 0 && in.aside == 0 && step == 0 && !me.seated() && inside::aside(me.s.feet, way)) { const float a = std::atan2(way.y, way.x) - in.yaw; go.ahead = .7f * std::cos(a); go.aside = -.7f * std::sin(a); go.slow = go.keep = true; } }      // up to the handle; and when it swings towards one, a step back; who walks on is not stopped
    if (const float m = std::hypot(in.ahead, in.aside); m > .1f) { const float c0 = std::cos(in.yaw), s0 = std::sin(in.yaw), k = inside::yields(me.s.feet, {(in.ahead * c0 + in.aside * s0) / m, (in.ahead * s0 - in.aside * c0) / m, 0}); if (k < 1) { go.ahead *= k, go.aside *= k; if (k < .3f) go.keep = true; } }      // and lets the leaf go by
    if (goal >= 0 && in.ahead == 0 && in.aside == 0) { const vec3 e = before(all[size_t(goal)], me.s.feet) - me.s.feet; const float a = std::atan2(e.y, e.x) - in.yaw, v = clampf(flat(e) * 5, .35f, 1.f); go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = true; }
    if (walks > 0) {      // on his own feet to the back of the chair; who goes elsewhere has changed his mind
        const vec3 e = toChair.by - me.s.feet; if (in.ahead != 0 || in.aside != 0 || in.jump || me.s.flying || flat(e) > 2.2f || std::fabs(e.z) > 1 /* he is elsewhere now */) walks = 0; else if (flat(e) < .06f || (walks -= dt) <= 0) { walks = 0; if (flat(e) < .45f) me.sitDown(toChair); } else { const float a = std::atan2(e.y, e.x) - in.yaw, v = clampf(flat(e) * 4, .30f, .8f); go.ahead = v * std::cos(a); go.aside = -v * std::sin(a); go.slow = go.keep = true; }
        if (walks <= 0 && !me.seated() && seats.count(0)) seats.erase(0), sendUse(SEAT, 0); }
    float turn = 0; if (!me.seated() || !me.sitting(in, dt, turn)) me.update(go, dt); c.yaw += turn; if ((!me.seated() && walks <= 0) || me.rising()) { if (seats.count(0)) { seats.erase(0); sendUse(SEAT, 0); } if (me.rising() && I.seat == gesture::BACK) I.seat = gesture::STEPS; if (!me.seated()) onSteps = false, I.seat = 0, I.arms.back = 0; }
    inside::chairs(c.p, {std::cos(c.yaw), std::sin(c.yaw), 0}, dt);
    { const float b = gesture::leaning(I.arms); me.recline(b * std::min(1.f, .35f + I.on.back)); } rains(me, dt); tellHands();
    const bool talk = found.kind != NOTHING && offered < 0 && goal < 0; said = !talk ? "" : found.kind == READ ? wordsFor(after(I.holds)) : found.kind == TRAY && all[size_t(found.which)].of ? "take a sandwich" : ROW[found.kind].words; there = talk && me.s.speed < 2.2f ? there + dt : 0;
}
void mine(PersonDraw& d, const Walker& w, float dt) {
    if (stances::Stance& s = stances::mine; w.sit <= 0) s = {}; else { const Peer& p = self(); stances::sit(s, myId, gOthers.now > 0 ? gOthers.now : now, dt, w.sit > .99f && !p.holds && !p.pose && p.seat != gesture::BACK && p.chaired <= 0, onStep(0), false, d, [&] { uint32_t b = 0; for (auto& o : gOthers.all) if (const Others::Guest& g = o.second; g.show && !g.away && g.is.state & Others::SITS && length(g.p - w.seat) < 1.3f) b |= 1u << g.show->sat.way; return b; }); }
    dress(0, d, w, dt, &stances::mine);
}
// Whoever stands beside somebody who holds the telephone at arm's length looks into it, and so does whoever is photographed from near by. 0..1 how much
float lens(int id, vec3 feet, vec3& at, float dt) {
    const auto me = peers.find(id); if (me == peers.end()) return 0; bool is = false; for (auto& q : peers) { const Peer& p = q.second; if (q.first == id || !p.phone || !p.pose || p.arms.up[1] < .6f) continue; const vec3 e = feet - p.at; const float d = flat(e), off = std::fabs(turned(std::atan2(e.y, e.x) - p.way)); const bool back = p.pose == gesture::SELFIE; if (std::fabs(e.z) > 1 || (back ? d > 1.8f : d > 6 || off > .42f)) continue; const vec3 f{std::cos(p.way), std::sin(p.way), 0}; me->second.lens = p.at + f * (back ? .62f : .40f) + vec3{f.y, -f.x, 0} * (back ? .10f : 0) + vec3{0, 0, 1.62f * p.height}; is = true; }
    float& m = me->second.minds; m = clampf(m + (is ? dt : -dt) * 2.2f, 0, 1); at = me->second.lens; return smoothstep(0, 1, m);
}
bool waves(int id) { const auto it = peers.find(id); return it != peers.end() && it->second.pose == gesture::WAVE; }
void other(int id, PersonDraw& d, const Walker& w, float dt, const stances::Stance* sits) { dress(id, d, w, dt, sits); }
bool onStep(int id) { const auto it = peers.find(id); return it != peers.end() && gesture::seated(it->second.seat); } bool leans(int id) { const auto it = peers.find(id); return it != peers.end() && it->second.seat == gesture::BACK; } bool atTable(int id) { const auto it = peers.find(id); return it != peers.end() && it->second.chaired > 0; }
int can() { return gMe && gMe->seated() && (self().holds == CUP || (tray(self().holds) && self().chaired > 0) || studies(*gMe)) ? CAN_USE : gMe && gMe->seated() ? onSteps ? CAN_LEAN : CAN_RISE : *said ? CAN_USE : CAN_NOT; }
const char* words() { return gMe && gMe->seated() && self().holds == CUP ? ROW[DRINK].words : gMe && gMe->seated() && studies(*gMe) ? wordsFor(after(self().holds)) : gMe && gMe->seated() && tray(self().holds) && self().chaired > 0 ? "put it away" : gMe && gMe->seated() ? onSteps ? self().seat == gesture::BACK ? "sit up" : "lean back" : "get up" : said; }
float shown(float dt) { const bool on = !self().phone && there > .25f && found.kind && (hintSet == 1 || (hintSet == 0 && (found.kind == DOOR || found.kind == COFFEE || found.kind == TRAY || found.kind == BIN || known(found.kind) < KNOWN || (found.kind == PERSON && holdsUp(found.which))))); line_ = clampf(line_ + (on ? dt : -dt) * 5, 0, 1); return line_; }
void canopies(std::vector<vec3>& at) { for (auto& q : peers) if (q.second.dry && now - q.second.drawn < .5) at.push_back(q.second.at + vec3{0, 0, 2.05f * q.second.height}); }
void settings() { panel::toggle("Controls", "Umbrella in the rain", [] { return brolly; }, [](bool on) { brolly = on; }); panel::toggle("Controls", "Doors open by themselves", [] { return inside::automatic(); }, [](bool on) { inside::automatic(on); }); panel::choice("Controls", "Say what E does", {"Until I know it", "Always", "Never"}, [] { return hintSet; }, [](int k) { hintSet = k; }, "", 3); }
// ---- for films and tests ----------------------------------------------------------------------------------------------------
// "use hands ID N" somebody's byte for the hands, as the server would tell it; "use meet A B" two hands come together (0: the player); "use offer ID" somebody holds up a hand to the player; "use server ID" there is a server, and I am ID there; "use list" what there is
bool line(const std::string& l, Player& me) {
    if (l.rfind("use ", 0)) return false; gMe = &me; char w[16] = ""; int a = 0, b = 0; sscanf(l.c_str(), "use %15s %d %d", w, &a, &b); const std::string c = w; const auto u16 = [](std::vector<uint8_t>& v, int x) { v.push_back(uint8_t(x)); v.push_back(uint8_t(x >> 8)); }; std::vector<uint8_t> m;
    if (c == "server") server(a > 0, a); else if (c == "hold") take(uint8_t(a)); else if (c == "hands") { m = {3, 0, 1, 0}; u16(m, a); u16(m, a >> 16); m.insert(m.end(), {uint8_t(b), 0, 0, 0}); heard(m.data(), int(m.size())); }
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
