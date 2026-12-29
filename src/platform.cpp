// The people of the subway station. Where each of them is follows from the clock of the trains alone (train.h): nobody is moved on from picture to picture, so the same ones stand in the
// same places for everybody who looks at the same second, and a slow computer shows what a fast one does. For every train there are some who come down from Broadway and wait for it, some who get out and
// go up, and some who only ride through. u: metres from the middle of the station towards one's own wall; y as in the world, so that both platforms share all numbers.
#include "platform.h"
#include "render.h"
#include "moment.h"
#include "people.h"
#include "person.h"
#include "quality.h"
#include "train.h"
#include <algorithm>
#include <unordered_map>
namespace {
constexpr float XC = -142, P = 33.70f, M = P + 17 * .182f, STREET = 18.15f /* the stairs from the pavement */, DOWN = 10.8f /* the stairs from the mezzanine */, FRONT = -50.4f /* of a train that stands */, PITCH = 15.65f, HL = 7.70f, ROUND = 105, STOPS = 16.18f /* second of the round in which the train has come to a stand */, LEAVES = STOPS + 17;
struct Way {      // a path along corners; stairs count for more than their length, they are climbed more slowly
    std::vector<vec3> p; std::vector<float> s; float slow = 1 /* of what is added now: how much more time it takes than at the common pace */;
    void clear() { p.clear(); s.clear(); slow = 1; }
    Way& to(float u, float y, float z) { const vec3 q{u, y, z}; if (p.empty()) s.push_back(0); else { const vec3 d = q - p.back(); s.push_back(s.back() + length(vec2{d.x, d.y}) * (std::fabs(d.z) > .3f ? 1.55f : 1.f) * slow); } p.push_back(q); return *this; }
    float all() const { return s.empty() ? 0 : s.back(); }
    vec3 raw(float d) const { if (d <= 0) return p.front(); if (d >= s.back()) return p.back(); size_t k = size_t(std::upper_bound(s.begin(), s.end(), d) - s.begin()); const float a = s[k - 1], b = s[k]; return mix(p[k - 1], p[k], b > a ? (d - a) / (b - a) : 1); }
    vec3 at(float d) const { const float r = std::min(.55f, std::min(d, all() - d)); if (r < .02f) return raw(d); vec3 q{0, 0, 0}; for (int k = -3; k <= 3; k++) q = q + raw(d + k * r / 3); return q * (1 / 7.f); }      // corners are cut
};
struct Go { float d, v; };      // how far one has come after t seconds who starts and ends standing, and how fast that is
Go go(float t, float L, float v, bool from, bool rest) { const float A = .7f; float d, w = v; if (from && t < A) d = .5f * v / A * t * t, w = v * t / A; else d = v * (t - (from ? A / 2 : 0)); if (t <= 0) d = 0, w = from ? 0 : v; if (rest) { const float T = L / v + (from ? A / 2 : 0) + A / 2, r = T - t; if (r <= 0) d = L, w = 0; else if (r < A) d = L - .5f * v / A * r * r, w = v * r / A; } return {std::min(d, L), d >= L && !rest ? 0 : w}; }
float lasts(float L, float v, bool from, bool rest) { return L / v + (from ? .35f : 0) + (rest ? .35f : 0); }
float turned(float a) { return std::remainder(a, 2 * PI); }
struct Who { vec3 p; float yaw = 0, v = 0, gone = 0 /* metres walked */, rest = 0 /* seconds they have stood */, left = 99 /* seconds until they go */; float down = 0 /* 0 stands, 1 sits */; bool sits = false, rides = false, light = false /* without a bag: they sit at some time, and the benches have arms */; };
float doorY(int k) { return FRONT - HL - (k / 3) * PITCH + (1 - k % 3) * 4.95f; }
int doorNear(float y) { int b = 0; for (int k = 0; k < 30; k++) if (std::fabs(doorY(k) - y) < std::fabs(doorY(b) - y)) b = k; return b; }
// ---- who comes with a train ----------------------------------------------------------------------------------------------
constexpr float K = 1.25f;      // on the common part, from the street to the foot of the stairs, all go at one pace, spaced by the seconds at which they pass it
// Two streams that never cross: a line that much to the right of whoever comes in (south, down the stairs), and to the right of whoever goes out on its other side
void lobby(Way& w, bool in, float r) { const float a = (in ? -.42f : .42f) * r, u = 7.30f + (in ? -.36f : .36f) * r, y = -73.25f + (in ? .35f : -.35f) * r, q = STREET + (in ? .42f : -.42f) * r; const bool south = (in ? r : -r) > 0; const float y1 = south ? -82.8f : -82.1f, y2 = south ? -85.1f : -84.2f;
                const vec3 c[9] = {{q, -86.0f, 40.12f}, {q, -78.3f, M}, {q, y, M}, {u, y, M}, {u, y1, M}, {DOWN + a, y2, M}, {DOWN + a, -87.4f, M}, {DOWN + a, -91.96f, P}, {DOWN + a, -93.0f + (south ? -.3f : .3f), P}}; for (int k = 0; k < 9; k++) { const vec3& v = c[in ? k : 8 - k]; w.to(v.x, v.y, v.z); } }
struct In { int i; float there, begins, y, u, own; int door, rank; bool sits, late; }; struct Out { int i, id; float out, len, foot; int door; float z; };
uint32_t baseOf(long n, int side) { return 50000 + uint32_t((n % 97 + 97) % 97) * 400 + (side > 0 ? 0 : 200); }
double starts(long n, int side) { return double(n) * ROUND - (side > 0 ? 0 : 55); }      // by the clock of the station
// Settled once for each train, by the hour at which it stands there and never by that of the picture: else somebody comes or goes half way when the hour changes
float manyOf(long n, int side, const PlatformSky& sky, int level) { return People::crowd(sky(starts(n, side) + STOPS), false) * (level == People::FEW ? .4f : 1.f); }
std::vector<In> arrivals(uint32_t base, int side, float many) {
    const float r = float(side); Way w; std::vector<In> come; const int B = std::min(24, int(4 + 18 * many)); lobby(w, true, r); const float common = w.all() / K; static const float BENCH[4] = {-101.5f, -112.8f, -128.0f, -141.6f};
    for (int i = 0; i < B; i++) { const auto h = [&](int k) { return hashf(int(base) + i, 900 + k); }; In q{}; q.i = i; q.late = i % 9 == 7; const int slot = i * 11 % 26; q.sits = i % 6 == 2; q.y = q.sits ? BENCH[i / 6] + (h(5) < .5f ? -.38f : .38f) : -97.5f - slot * 2.05f + .4f * (h(2) - .5f); q.u = q.sits ? 10.72f : 6.75f + 1.0f * h(3) * h(3); q.own = K / (1.10f + .35f * h(0));
        const float L = (std::fabs(q.y + 94.6f) + 2.4f) * q.own / K + .7f; q.there = q.late ? STOPS + 2.5f : -58 + 64 * h(7); q.begins = q.there - common - L; come.push_back(q); }      // one who hurries still gets it
    std::sort(come.begin(), come.end(), [](const In& a, const In& b) { return a.begins < b.begins; }); for (size_t k = 1; k < come.size(); k++) if (const float d = come[k - 1].begins + 1.0f - come[k].begins; d > 0) come[k].begins += d, come[k].there += d; for (auto& q : come) { q.door = doorNear(q.y); q.rank = 0; for (auto& o2 : come) if (&o2 == &q) break; else q.rank += o2.door == q.door; }
    return come;
}
std::vector<Out> leavers(uint32_t base, float many) {
    std::vector<Out> leave; const int A = std::min(17, int(3 + 14 * many)); for (int i = 0; i < A; i++) { const auto h = [&](int k) { return hashf(int(base) + 60 + i, 900 + k); }; Out q{}; q.i = i; q.id = int(base) + 60 + i; q.door = 3 + (i * 7 + int(base / 400)) % 17; q.z = h(2) < .5f ? -1.f : 1.f; q.out = STOPS + 2.7f + 1.4f * h(3); q.len = std::fabs(doorY(q.door) + 94.6f) + 7.5f; q.foot = q.out + q.len / (1.2f + .4f * h(0)); leave.push_back(q); }
    std::sort(leave.begin(), leave.end(), [](const Out& a, const Out& b) { return a.foot < b.foot; }); for (size_t k = 1; k < leave.size(); k++) leave[k].foot = std::max(leave[k].foot, leave[k - 1].foot + 1.05f);
    return leave;
}
void outWay(Way& w, const Out& c, float r) {
    const float yd = doorY(c.door), aside = float(c.i % 3 - 1) * .27f, walkOut = 9.45f + .45f * r; const vec3 in{3.5f + .7f * hashf(c.id, 904), yd + c.z * .28f, P};
    const float toward = yd < -94.6f ? 1.f : -1.f; const auto first = [&] { w.to(in.x, in.y, P).to(4.70f, yd + c.z * .15f, P).to(5.60f, yd + c.z * .15f, P).to(walkOut + aside, yd + toward * std::min(2.6f, std::fabs(yd + 94.6f)), P); if (yd < -97.2f) w.to(walkOut + aside, -94.6f, P); };
                w.clear(); first(); w.to(DOWN + .42f * r, -93.0f + (r > 0 ? .3f : -.3f), P); const float need = (c.foot - c.out - .35f) * K; const float slow = std::max(.7f, need / w.all()); w.clear(); w.slow = slow; first(); w.to(DOWN + .42f * r, -93.0f + (r > 0 ? .3f : -.3f), P); w.slow = 1; { Way l; lobby(l, false, r); for (size_t k = 1; k < l.p.size(); k++) w.to(l.p[k].x, l.p[k].y, l.p[k].z); }
}
// how somebody walks along w: place (u, y, z), direction and speed
struct Shown { uint32_t id; bool rides; }; std::vector<Shown> gWho;      // for the test
void along(const Way& w, const Go& g, Who& o) { o.p = w.at(g.d); const vec3 a = w.at(std::max(0.f, g.d - .20f)), b = w.at(std::min(w.all(), g.d + .28f)); const vec2 h{b.x - a.x, b.y - a.y}; if (length(h) > .02f) o.yaw = std::atan2(h.y, h.x); const float da = std::max(.01f, std::min(w.all(), g.d + .28f) - std::max(0.f, g.d - .20f)); o.v = g.v * std::min(1.f, length(h) / da); o.gone = g.d; }
}
void platformDraw(const Camera& cam, vec3 feet, const PlatformSky& sky, int level, bool still, std::vector<PersonDraw>& to) {
    const vec3 eye = cam.p; if (level == People::OFF || std::fabs(eye.x - XC) > 26 || eye.y > -40 || eye.y < -215 || eye.z > 43) return; const bool above = eye.z > 39.7f;      // from the street one sees those on the stairs
    struct Last { PersonDraw d, look /* what they have on: put on once, or a coat goes in sight when the hour turns, and a head when its file comes */; bool dressed = false; int seen = 0; }; static std::unordered_map<uint32_t, Last> last; static int turn = 0; turn++; gWho.clear(); static double before = 0; const float dt = clampf(float(train::clock() - before), 0, .25f); before = train::clock();
    struct One { float far; uint32_t id; Who w; int side; float warm; }; static std::vector<One> o; o.clear(); float wm = 0;      // what they dress for: the hour of their train, as its number of people
    const auto add = [&](uint32_t id, int side, Who w) { if (!tierNow() && hashf(int(id), 977) > (id % 200 >= 100 ? .10f : .30f)) return; /* a telephone draws some of them, always the same ones from the street to the train, and fewer of those who only ride through: the nearest ten in every picture came and went in sight */      // from the platform's own numbers into the world
        w.p.x = XC + side * w.p.x; if (side < 0) w.yaw = PI - w.yaw; const vec3 d = w.p + vec3{0, 0, 1.f} - eye; const float L = length(d); if (L > 130 || (above && w.p.z < M - .4f)) return; const bool in = dot(d, cam.dir()) > .25f * L || L < 4; o.push_back({in ? L : L + 40, id, w, side, wm}); };
    for (int side : {1, -1}) {
        const double C = train::clock() + (side > 0 ? 0 : 55); const long n0 = long(std::floor(C / ROUND)); const float keep = side * .42f;      // everybody keeps to the right
        for (long n = n0 - 1; n <= n0 + 2; n++) {
            const float t = float(C - double(n) * ROUND); if (t < -170 || t > 150) continue; /* some set out two trains ahead */ const uint32_t base = baseOf(n, side); const train::Now tr = train::now(side); const bool his = t >= 0 && t < ROUND;      // this train is the one the clock speaks of
            // Two streams that never cross: lane() is a line that much to the right of whoever comes in (south, down the stairs), and to the right of whoever goes out on its other side. On the common part, from the street to the foot of the stairs, all go at one pace, spaced by the seconds at which they pass it
            const float r = float(side);
            const float walkIn = 9.45f - .45f * r, walkOut = 9.45f + .45f * r; static Way w, e; const float many = manyOf(n, side, sky, level); wm = People::warmth(sky(starts(n, side) + STOPS)); const std::vector<In> come = arrivals(base, side, many);

            for (auto& c : come) {
                const uint32_t id = base + uint32_t(c.i); if (t < c.begins) continue; const auto h = [&](int k) { return hashf(int(id), 900 + k); }; const float aside = float(c.i % 3 - 1) * .27f; Who q; q.light = c.sits; w.clear(); lobby(w, true, r); w.slow = c.own; w.to(walkIn + aside, -94.8f, P).to(walkIn + aside, c.y + .7f, P).to(c.u, c.y, P); const float there = c.begins + lasts(w.all(), K, false, true);
                const float yd = doorY(c.door), z = c.rank & 1 ? 1.f : -1.f, up = STOPS - 1.2f + 2.f * h(9) - (c.sits ? 1.6f : 0), off = std::max(up, there + .2f); const vec3 from{c.u, c.y, P}, seat{11.40f, c.y, P + .45f};
                if (t < there) { along(w, go(t - c.begins, w.all(), K, false, true), q); q.gone += 3 * h(10); }
                else if (t < off) { q.p = from; q.yaw = PI + (c.sits ? 0 : (h(11) - .5f) * 1.1f); q.rest = t - there; q.left = off - t; if (c.sits && off - there > 6) { q.down = smoothstep(.6f, 2.0f, q.rest) * smoothstep(.1f, 1.4f, q.left); q.sits = q.down > 0; q.p = mix(from, seat, q.down); } }
                else {
                    const vec3 by{6.45f + .25f * h(12), yd + z * (1.05f + .62f * float(c.rank / 2)), P}, stand{3.0f + 1.1f * h(15), yd + (float(c.rank) - 1) * .8f, P}; e.clear(); e.to(from.x, from.y, P).to(by.x, by.y, P); const float te = lasts(e.all(), 1.2f, true, true), in = std::max(off + te + .1f, STOPS + 5.8f + 1.15f * float(c.rank) + .4f * h(14));
                    if (t < off + te) along(e, go(t - off, e.all(), 1.2f, true, true), q);
                    else if (t < in) { q.p = by; q.yaw = PI - z * .5f * r; q.rest = t - off - te; q.left = in - t; if (side < 0) q.yaw = PI - z * .5f; }
                    else { e.clear(); e.to(by.x, by.y, P).to(5.55f, yd + z * .15f, P).to(4.70f, yd + z * .10f, P).to(stand.x, stand.y, P); const float tg = lasts(e.all(), 1.05f, true, true);
                        if (t < in + tg) along(e, go(t - in, e.all(), 1.05f, true, true), q); else { if (!his || !tr.here) continue; q.p = stand; q.yaw = h(17) < .5f ? 0 : PI; q.rest = t - in - tg; q.rides = true; }
                        if (t > LEAVES) { if (!his || !tr.here) continue; q.p.y += tr.y * side; } } }
                add(id, side, q);
            }
            // those who get out: each at a door of their own, and slow enough on the platform not to meet at the stairs
            for (auto& c : leavers(base, many)) {
                const uint32_t id = base + 60 + uint32_t(c.i); const auto h = [&](int k) { return hashf(int(id), 900 + k); }; const float yd = doorY(c.door), aside = float(c.i % 3 - 1) * .27f; Who q; const vec3 in{3.5f + .7f * h(4), yd + c.z * .28f, P};
                if (t < c.out) { if (!his || !tr.here) continue; q.p = in; q.p.y += t < STOPS ? tr.y * side : 0; q.yaw = 0; q.rest = 5; q.left = c.out - t; q.rides = true; add(id, side, q); continue; }
                outWay(w, c, r);
                if (t - c.out > lasts(w.all(), K, true, false)) continue; along(w, go(t - c.out, w.all(), K, true, false), q); q.gone += 3 * h(6); add(id, side, q);
            }
            if (his && tr.here) for (int i = 0; i < std::min(34, int(6 + 26 * many)); i++) { const uint32_t id = base + 100 + uint32_t(i); const auto h = [&](int k) { return hashf(int(id), 900 + k); }; Who q; const int car = i % 10; const float mid = FRONT - HL - car * PITCH; q.rides = true; q.rest = 9;
                if (h(1) < .72f) { static const float S[6] = {-3.6f, -2.7f, -1.8f, 1.8f, 2.7f, 3.6f}; const bool near = h(2) < .5f; q.sits = q.light = true; q.down = 1; q.p = {near ? 3.6f + .80f : 3.6f - .80f, mid + S[(i / 10 + int(h(3) * 3) * 2) % 6], P + .44f}; q.yaw = near ? PI : 0; } else { q.p = {3.6f + (h(4) - .5f) * .5f, mid + (h(5) - .5f) * 8.4f, P}; q.yaw = h(6) * 2 * PI; }
                q.p.y += tr.y * side; add(id, side, q); }
        } }
    const size_t most = std::min<size_t>(tierNow() ? 46 : 16, to.size() < 80 ? 80 - to.size() : 0); if (o.size() > most) { for (auto& q : o) if (const auto i = last.find(q.id); i != last.end() && i->second.seen == turn - 1) q.far -= 5; /* whoever is drawn stays until another is 5 m nearer */ std::nth_element(o.begin(), o.begin() + long(most), o.end(), [](const One& a, const One& b) { return a.far < b.far; }); o.resize(most); }
    static int CL[6], SIT[4], PHONE = -1; static bool named = false; if (!named) { named = true; personLoad(); const char* A[6] = {"wait", "wait_lean", "wait_pockets", "wait_pocket", "wait_hip", "wait_clasp"}; const char* S[4] = {"sit_bench_a", "sit_bench_b", "sit_bench_c", "sit_bench_d"}; for (int k = 0; k < 6; k++) CL[k] = personClip(A[k]); for (int k = 0; k < 4; k++) SIT[k] = personClip(S[k]); PHONE = personClip("arm_phone"); }
    const float clock = float(std::fmod(train::clock(), 3600.)); for (auto& q : o) {
        const uint32_t id = q.id; Who& w = q.w; Last& l = last[id]; if (!l.dressed || l.seen != turn - 1) l.look = PersonDraw(), dress(l.look, id, q.warm, false), l.dressed = true; PersonDraw d = l.look; if (w.light) d.bag = d.tote = false; PersonIn in; in.build = d.build; const float wide = personStep(id), v = w.v; in.speed = v / wide; const float len = 2 * (.36f * wide + .26f * std::max(1.2f, .3f)); in.phase = w.gone / len; in.phase -= std::floor(in.phase); in.time = clock * (.92f + .16f * hashf(int(id), 6)) + id % 97 * 1.7f;
        // where they look: about, along the tunnel while a train comes in, at the player who comes close
        const int beat = int((clock + hashf(int(id), 41) * 5) / 3.7f); float look = hashf(int(id), beat) < .5f ? 0 : (hashf(beat, int(id)) - .5f) * 1.6f; const train::Now tr = train::now(q.side); if (!w.rides && w.rest > 0 && tr.here && tr.y < -1 && tr.v > .5f && hashf(int(id), 42) < .75f) { const vec2 f{XC + q.side * 3.6f - w.p.x, (q.side > 0 ? FRONT : FRONT - 10 * PITCH) + tr.y * q.side - w.p.y}; look = clampf(turned(std::atan2(f.y, f.x) - w.yaw), -1.15f, 1.15f); }
        const vec3 e = feet - w.p; const float near = length(vec2{e.x, e.y}); if (near < 2.5f && std::fabs(e.z) < 1) { const float a = turned(std::atan2(e.y, e.x) - w.yaw); if (std::fabs(a) < 1.4f) look = clampf(a, -1.1f, 1.1f); } if (!w.rides && !w.sits && near < .75f && near > .01f && std::fabs(e.z) < 1) w.p = w.p - vec3{e.x, e.y, 0} * ((.75f - near) / near);
        const bool fresh = still || l.seen != turn - 1 || length(l.d.at - w.p) > 2.5f; if (!fresh) look = mixf(l.d.own - 4, look, 1 - std::exp(-dt * 3.5f)); const bool phone = PHONE >= 0 && w.v < .05f && hashf(int(id), 43) < .42f;
        in.lookYaw = look; if (v < .05f) { const float k = smoothstep(0, .7f, w.rest) * smoothstep(0, .6f, w.left); in.clip = w.sits ? SIT[id % 4] : CL[(id / 3) % 6]; if (w.sits || k >= 1) in.phase = in.time / personClipTime(in.clip); in.clipW = w.sits ? w.down : k; if (in.clipW <= 0) in.clip = -1; if (phone) { in.over = PHONE; in.overW = smoothstep(.6f, 1.6f, w.rest) * smoothstep(.3f, 1.2f, w.left); if (in.overW <= 0) in.over = -1; else in.lookPitch = -.62f * in.overW, in.lookYaw *= 1 - in.overW, d.thing = in.overW > .3f; } }
        personManner(in, d, id); const bool up = d.tote && toteUp(id); in.laden = d.tote && !up; in.under = up; if (w.sits) in.stoop = 0, d.tote = false;
        if (fresh || q.far < 45 || (turn + int(id)) % 2 == 0) { personPose(in, d.now); if (d.tote) personTote(d.now, d.build, up); } else d.now = l.d.now;
        d.at = w.p; if (fresh) d.yaw = w.yaw; else d.yaw = l.d.yaw + turned(w.yaw - l.d.yaw) * (1 - std::exp(-dt * 8)); d.at0 = fresh ? d.at : l.d.at; d.yaw0 = fresh ? d.yaw : l.d.yaw; d.before = fresh ? d.now : l.d.now; const float own = d.own; d.own = look + 4; l.d = d; l.seen = turn; d.own = own; to.push_back(d); if (gWho.size() < 256) gWho.push_back({id, w.rides});
    }
    if (turn % 600 == 0) for (auto i = last.begin(); i != last.end();) i = i->second.seen < turn - 600 ? last.erase(i) : std::next(i);
}
int platformTest() {
    personLoad(); Camera cam{}; int bad = 0, leaps = 0, seen = 0; std::unordered_map<uint64_t, float> told; for (int side : {1, -1}) for (float y : {-70.f, -110.f}) { cam.p = {XC + side * 9.f, y, y > -80 ? 38.4f : 35.3f}; std::unordered_map<uint32_t, std::pair<float, vec3>> was; for (float s = 0; s < 2 * ROUND; s += .1f) { train::set(s); std::vector<PersonDraw> v; gWho.clear(); platformDraw(cam, {0, 0, -99}, [](double) { return Moment{}; }, 2 /* as filmed */, true, v); seen += int(v.size());
        for (size_t a = 0; a < v.size(); a++) { const vec3 p = v[a].at; if (auto i = was.find(gWho[a].id); i != was.end() && s - i->second.first < .15f && !gWho[a].rides && length(p - i->second.second) > .45f && leaps++ < 30) fprintf(stderr, "%6.1f s: %u leaps %.2f m to u %.2f y %.1f z %.1f\n", double(s), gWho[a].id, double(length(p - i->second.second)), double(std::fabs(p.x - XC)), double(p.y), double(p.z)); was[gWho[a].id] = {s, p};
            for (size_t b = a + 1; b < v.size(); b++) { const vec3 d = p - v[b].at; if (std::fabs(d.z) > .9f || length(vec2{d.x, d.y}) > .32f) continue; const uint64_t k = uint64_t(std::min(gWho[a].id, gWho[b].id)) << 32 | std::max(gWho[a].id, gWho[b].id); auto t = told.find(k); if (t != told.end() && s - t->second < 3) { t->second = s; continue; } told[k] = s; if (bad++ < 60) fprintf(stderr, "%6.1f s: %u and %u in one place, u %.2f y %.1f z %.1f%s\n", double(s), gWho[a].id, gWho[b].id, double(std::fabs(p.x - XC)), double(p.y), double(p.z), gWho[a].rides ? " (rides)" : ""); } } } }
    fprintf(stderr, "platforms: %d people looked at, %d leaps, %d walked through each other\n", seen, leaps, bad); return leaps; }
