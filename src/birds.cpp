// What the birds do: who is about at which hour, in which season and weather, where each kind feeds and perches, how it walks, hops, startles and flies. See birds.h; the body is in birdbody.cpp.
// All of them live in groups that belong to a square of the map. A square near the eye has its groups, always the same ones for the same day; squares left behind are forgotten.
#include "birds.h"
#include "aloft.h"
#include "bvh.h"
#include "people.h"
#include <cstring>
#include <unordered_map>
namespace {
constexpr float TAU = 2 * PI, SQ = 50 /* side of a square */, NEAR = 165, GONE = 205;
struct Kind {
    float drawn, down /* how far the head is carried back and down at ease, of the length */, len /* of two steps, or of a hop, in lengths */, pace /* m/s on foot */; bool hop; float bob /* how much the head waits for the body */;
    float cruise /* m/s */, beat /* a second */, up, dn /* how far the wings go, radians */; int way /* of flying: 0 beats on and on, 1 bounds with closed wings, 2 beats and glides */; float on, off /* seconds of each */;
    float shy /* metres to somebody who walks */; float many /* groups in a square that suits them wholly */; int least, most; float ground /* share of the time spent there by day */; float low, high /* of the perches they like, metres above the ground */; int seat /* bits: 1 trees, 2 shrubs and hedges, 4 ledges and edges */;
};
const Kind K[BIRD_KINDS] = {
    {.022f, .020f, .70f, .42f, false, .25f, 14, 11, 1.0f, .65f, 2, .9f, .35f, 4.5f, .55f, 4, 11, .66f, 5, 30, 1 | 4},      // starling
    {.020f, .020f, .55f, .55f, true, 0, 11, 15, 1.15f, .8f, 1, .30f, .16f, 2.2f, .42f, 3, 8, .62f, .4f, 6, 1 | 2 | 4},      // house sparrow
    {.022f, .028f, .52f, .38f, false, 1, 15, 6.5f, 1.25f, .85f, 0, 0, 0, 2.4f, .60f, 3, 10, .72f, 3, 40, 4},      // rock pigeon
    {.015f, .015f, .62f, .50f, false, .3f, 12, 4.2f, .75f, .50f, 0, 0, 0, 10, .09f, 1, 3, .40f, 9, 60, 1 | 4},      // american crow
    {.012f, .015f, .50f, .55f, true, 0, 10, 11, 1.1f, .8f, 1, .55f, .14f, 5.5f, .10f, 2, 2, .25f, .8f, 6, 1 | 2},      // cardinal
    {.015f, .015f, .48f, .60f, true, 0, 11, 5.5f, .85f, .55f, 2, 1.3f, .7f, 7, .14f, 1, 3, .25f, 3, 16, 1},      // blue jay
    {.012f, .010f, .60f, .60f, false, .1f, 10, 8, 1.0f, .65f, 2, .8f, .3f, 5, .07f, 1, 1, .30f, 4, 25, 1 | 4},      // mockingbird
    {.012f, .012f, .50f, .40f, true, 0, 9, 18, 1.15f, .8f, 1, .4f, .15f, 4, .07f, 1, 2, .08f, .3f, 1.6f, 2}};      // yellowthroat
const float UP[BIRD_KINDS] = {0, 0, 0, 0, .20f, 0, 0, .36f};      // how much more upright they stand than they are modelled
// Where people sit, eat and walk there are nearly always some: crumbs. p pigeons, s sparrows, t starlings; what belongs to such a place comes back to it after a fright.
struct Haunt { float x, y, r; const char* who; };
const Haunt HAUNTS[] = {
    {1, -105, 7, "ps"}, {-18, -96, 9, "p"}, {20, -97, 9, "s"}, {-44, -97, 9, "sp"}, {46, -97, 9, "p"}, {-72, -97, 9, "p"}, {74, -97, 9, "sp"}, {-108, -97, 10, "ps"}, {106, -97, 10, "p"},      // College Walk: before the sundial, both arms, the two gates with their carts
    {-20, -76, 10, "ps"}, {20, -74, 10, "p"}, {2, -82, 8, "ps"}, {2, -52, 8, "p"},      // Low Plaza by the fountains; the steps
    {0, -128, 7, "ps"}, {-20, -140, 10, "t"}, {22, -138, 10, "st"}, {1, -146, 7, "s"}, {-24, -162, 10, "s"}, {0, -168, 9, "p"},      // South Lawn: the middle walk and the grass beside it
    {64, -66, 8, "sp"}, {86, -166, 8, "sp"}, {86, -216, 8, "s"}, {-52, -216, 8, "sp"}, {-63, -139, 7, "s"}, {-81, -163, 7, "s"}, {126, -34, 11, "ps"}, {151, -44, 9, "s"}, {204, -44, 9, "s"}, {207, 8, 8, "s"}, {63, 68, 7, "s"}, {86, 40, 8, "s"}, {36, 180, 8, "s"}, {-56, 156, 11, "ps"}, {-33, 168, 7, "s"}, {41, 134, 7, "s"}, {-65, 72, 8, "s"}, {10, 152, 9, "s"}};      // wherever tables stand
constexpr int HAUNT0 = 1 << 28;      // the keys of their groups
float ease(float t) { t = clampf(t, 0, 1); return t * t * (3 - 2 * t); }
float turnTo(float a, float b, float step) { float d = std::remainder(b - a, TAU); return a + clampf(d, -step, step); }
vec3 ahead(float yaw) { return {std::cos(yaw), std::sin(yaw), 0}; }
bool soft(int m) { return m == M_LAWN || m == M_LITTER || m == M_LEAFBED || m == M_SOIL || m == M_MULCH || m == M_BANK; }
bool bare(int m) { return m == M_SOIL || m == M_MULCH || m == M_GRAVEL; }
bool road(int m) { return m == M_ASPHALT || m == M_ROADPAINT || m == M_CARPAINT || m == M_CARGLASS || m == M_RUBBER || m == M_CHROME || m == M_WATER || m == M_FWATER || m == M_GLASS; }

struct Perch { vec3 p; float yaw; uint8_t kind; /* bit of Kind::seat */ };
struct Square { bool made = false; float lawn = 0, paved = 0, seats = 0 /* benches, tables, carts, bins */; int trees = 0, shrubs = 0; };
enum Act : uint8_t { STAND, WALK, PECK, LOOK, PREEN, BATHE, FLASH, SING, SLEEP };
struct Bird {
    int id, kind, plum, group; bool male; float size, own /* 0..1, what makes this one different */; enum { GROUND, PERCH, FLY } state = GROUND; vec3 p; float yaw = 0, v = 0; Act act = STAND; float t = 0, left = 1; vec3 goal;
    float phase = 0; vec3 foot[2], from[2]; bool swing[2] = {false, false}; float to[2] = {0, 0}; float hop = -1; vec3 hop0, hop1; float next = 0;      // on foot
    std::vector<vec3> way; std::vector<float> at; float s = 0, wing = 0, fly = 0, landYaw = 0, flare = 0, roll = 0; Perch seat; bool toGround = false, leaves = false, flock = false; float wait = -1;      // in the air; wait: seconds until it flies up
    int takeoffs = 0; bool wary = false; float headYaw = 0, headTo = 0, headPitch = 0, alert = 0, crouch = 0, open = 0; vec3 vel; bool shown = false; BirdPose pose; BirdBones now, before; vec3 at0; float yaw0 = 0; bool open0 = false;
};
struct Group { int kind, square, n; vec2 mid /* the middle of its ground */; float wide /* and how far that goes */; bool haunt = false /* one that comes back to its place */; vec3 hub; float ring = 0 /* it wheels round there first, so wide */, turns = 1; float u /* it is about while the hour suits so well */; uint64_t seed; vec3 c; bool ground = true, here = false; float left = 20, r = 4; };
struct Life {
    const World* w = nullptr; const Bvh* col = nullptr; bool on = true, ready = false; std::vector<Perch> perch; std::unordered_map<int, std::vector<int>> perchAt; std::vector<vec4> stuff /* place, kind: 1 tree, 2 shrub, 3 seat */; std::unordered_map<int, std::vector<int>> stuffAt; std::unordered_map<int, Square> square;
    std::vector<Bird> bird; std::unordered_map<int, Group> group; std::map<int, bool> live /* squares that have their groups */; int ids = 0; Moment m; float clock = 0, look = 0; Rng g{5}; std::vector<BirdNow> now; vec3 eye, feet; vec2 vel; std::vector<vec2> people; bool walker = false; float nearest = 1e9f /* any has flown to the eye */; int work = 0 /* rays sent for flights in this step: the rest has to wait for the next */;
    static int key(float x, float y, float s) { return (int(std::floor(y / s)) + 512) * 1024 + int(std::floor(x / s)) + 512; }

    // ---- the ground and what stands on it
    struct Ground { bool ok = false; float z = 0; int mat = 0; };
    Ground under(float x, float y, float z, float up, float down) const { Bvh::Hit h; Ground r; if (!col->trace({x, y, z + up}, {0, 0, -1}, up + down, h) || std::fabs(h.n.z) < .82f) return r; r.ok = true; r.z = z + up - h.t; r.mat = int(h.id); return r; }
    Ground open(float x, float y) const { const float z = w->groundZ(x, y); Ground r = under(x, y, z, 2.2f, 1.5f); if (!r.ok || r.z > z + .30f || road(r.mat) || col->occluded({x, y, r.z + .1f}, {0, 0, 1}, 60)) r.ok = false; return r; }
    void build(const World& W, const Bvh& c) {
        w = &W; col = &c; Rng q(11); auto in = [](vec3 p) { return std::fabs(p.x) < 635 && std::fabs(p.y) < 755; };
        for (size_t k = 0; k < W.protos.size(); k++) {
            const Proto& P = W.protos[k]; const std::string& n = P.name; const bool tree = n.rfind("tree_", 0) == 0; auto has = [&](const char* t) { return n.find(t) != std::string::npos; };
            if (has("bench") || has("cafetable") || has("bistro") || has("cart") || has("bin")) { if (!P.tree && !has("cabin")) for (auto& i : W.inst[k]) if (in(i.p)) stuff.push_back({i.p.x, i.p.y, i.p.z, 3}); continue; }
            const bool shrub = !tree && (P.foliage || P.tree) && P.radius < 3.2f && (has("shrub") || has("hydra") || has("azalea") || has("boxwood") || has("yew") || has("holly") || has("rhodo") || has("laurel") || has("bush") || has("rose") || has("sh_"));
            if (!tree && !shrub) continue; const Mesh& g = P.lod[0]; struct Spot { vec3 p; float yaw; }; std::vector<Spot> spots; int seen = 0; const size_t want = tree ? 26 : 5; float top = 0; for (auto& v : g.v) top = std::max(top, v.p.z);
            for (size_t i = 0; i + 2 < g.i.size(); i += 3) {
                const Vtx &a = g.v[g.i[i]], &b = g.v[g.i[i + 1]], &d = g.v[g.i[i + 2]]; const vec3 n2 = cross(b.p - a.p, d.p - a.p), mid = (a.p + b.p + d.p) * (1 / 3.f); const float l = length(n2); if (l < 1e-9f || n2.z / l < (tree ? .72f : .3f)) continue;
                if (tree ? mid.z < 2.2f : mid.z < top * .55f) continue; vec3 e = b.p - a.p; for (vec3 f : {d.p - b.p, a.p - d.p}) if (length(f) > length(e)) e = f; const float wide = l / std::max(1e-4f, length(e)); if (tree && (wide > .11f || length(e) < .05f || std::fabs(e.z) > .45f * length(e))) continue;
                Spot s{mid, std::atan2(e.y, e.x) + PI / 2}; seen++; if (spots.size() < want) spots.push_back(s); else { const int j = q.i(seen); if (j < int(want)) spots[size_t(j)] = s; }
            }
            for (auto& i : W.inst[k]) { if (!in(i.p)) continue; stuff.push_back({i.p.x, i.p.y, i.p.z, tree ? 1.f : 2.f}); const float cs = std::cos(i.yaw), sn = std::sin(i.yaw); for (auto& s : spots) { const vec3 o = s.p * i.scale; perch.push_back({{i.p.x + o.x * cs - o.y * sn, i.p.y + o.x * sn + o.y * cs, i.p.z + o.z}, s.yaw + i.yaw, uint8_t(tree ? 1 : 2)}); } }
        }
        for (size_t i = 0; i < perch.size(); i++) perchAt[key(perch[i].p.x, perch[i].p.y, 20)].push_back(int(i)); for (size_t i = 0; i < stuff.size(); i++) stuffAt[key(stuff[i].x, stuff[i].y, SQ)].push_back(int(i)); ready = true;
        if (getenv("BIRDLIST")) { size_t n[4] = {0, 0, 0, 0}; for (auto& s : stuff) n[int(s.w)]++; fprintf(stderr, "birds: %zu places to sit, %zu trees, %zu shrubs, %zu seats\n", perch.size(), n[1], n[2], n[3]); for (size_t k = 0; k < W.protos.size(); k++) if ((W.protos[k].foliage || W.protos[k].tree) && W.inst[k].size() > 20) fprintf(stderr, " %s:%zu", W.protos[k].name.c_str(), W.inst[k].size()); fprintf(stderr, "\n"); }
    }
    vec2 corner(int k) const { return {(k % 1024 - 512) * SQ, (k / 1024 - 512) * SQ}; }
    const Square& know(int k) {      // what a square is like: tried at 40 places
        Square& s = square[k]; if (s.made) return s; s.made = true; const vec2 o = corner(k); if (std::fabs(o.x + 25) > 610 || std::fabs(o.y + 25) > 730) return s; Rng r(uint64_t(k) * 977 + 3); int n = 0; for (int i = 0; i < 40; i++) { const Ground q = open(o.x + r.f() * SQ, o.y + r.f() * SQ); if (q.ok) { (soft(q.mat) ? s.lawn : s.paved) += 1 / 40.f; n++; } }
        auto it = stuffAt.find(k); if (it != stuffAt.end()) for (int i : it->second) { const float t = stuff[size_t(i)].w; if (t == 1) s.trees++; else if (t == 2) s.shrubs++; else s.seats++; } return s;
    }
    static bool park(vec2 c) { return c.x < -330 || c.x > 330; }      // Riverside Park and Morningside Park lie along the two sides of the map
    float suits(int kind, const Square& s, vec2 c) const {
        const float tr = std::min(1.f, s.trees / 6.f), sh = std::min(1.f, s.shrubs / 14.f), se = std::min(1.f, s.seats / 5.f);
        switch (kind) {
        case BIRD_PIGEON: return s.paved * (.5f + .9f * se) * (park(c) ? .5f : 1) * (std::fabs(c.x) < 60 && c.y > -130 && c.y < -40 ? 2.2f : 1) /* the plaza and the steps of Low */ + .15f * s.lawn; case BIRD_SPARROW: return (.35f + .5f * se + .5f * sh) * (s.paved + s.lawn) * (.5f + .5f * std::max(tr, sh)); case BIRD_STARLING: return s.lawn * 1.1f; case BIRD_CROW: return s.lawn * .9f + .5f * tr;
        case BIRD_CARDINAL: return (.3f * tr + .9f * sh) * std::min(1.f, 2 * s.lawn + .3f); case BIRD_JAY: return tr * std::min(1.f, s.lawn * 2 + .2f); case BIRD_MOCKINGBIRD: return std::min(1.f, .5f * tr + .6f * sh) * std::min(1.f, 1.6f * s.lawn + .15f); default: return park(c) ? std::max(sh, .7f * tr * std::min(1.f, 2 * s.lawn)) : .10f * sh; }
    }
    // ---- who is about: 0 nobody .. 1 all
    static float dayOf(const Moment& m) { return smoothstep(-.10f, -.01f, sunAt(m).z); }
    static float season(int kind, float d) {
        auto span = [&](float a, float b, float e) { return smoothstep(a - e, a + e, d) * (1 - smoothstep(b - e, b + e, d)); }; const float winter = 1 - span(80, 300, 25);
        switch (kind) { case BIRD_YELLOWTHROAT: return d < 114 || d > 299 ? 0 : span(120, 290, 6); case BIRD_STARLING: return .65f + .35f * winter; case BIRD_CROW: return .6f + .4f * winter; case BIRD_JAY: return .6f + .4f * span(255, 300, 12); case BIRD_MOCKINGBIRD: return .8f; default: return 1; }
    }
    float about(int kind) const { const float d = dayOf(m), h = m.hour, busy = .62f + .38f * smoothstep(5, 7, h) * (1 - smoothstep(9.5f, 12, h)) + .2f * smoothstep(15, 17, h); const WeatherNow& a = weatherNow(); const float wet = 1 - .30f * smoothstep(.3f, 2.5f, a.rain + a.snow) - .55f * smoothstep(4, 16, a.rain + a.snow * 2), wind = 1 - .4f * smoothstep(9, 16, a.mean); return season(kind, m.day) * mixf(.30f, std::min(1.f, busy), d) * wet * wind; }
    float down(int kind) const { const WeatherNow& a = weatherNow(); return K[kind].ground * smoothstep(-.03f, .06f, sunAt(m).z) * (1 - .9f * smoothstep(2.5f, 10, a.rain + 2 * a.snow)); }      // share of the groups that feed on the ground now

    // ---- places to sit
    bool free(vec3 p, float r) const { for (auto& b : bird) { if (length(b.p - p) < r) return false; if (b.state == Bird::FLY && !b.way.empty() && length(b.way.back() - p) < r) return false; } return true; }
    bool ledge(vec3 c, float r, float low, float high, Perch& out) {      // the edge of a roof, a cornice, a wall or a bench: down from the sky somewhere, then outwards until it falls away
        for (int t = 0; t < 5; t++) {
            const float a = g.f() * TAU, d = r * std::sqrt(g.f()), x = c.x + std::cos(a) * d, y = c.y + std::sin(a) * d; const float base = w->groundZ(x, y); Ground q = under(x, y, base, 120, 121); if (!q.ok || q.z < base + low || q.z > base + high || road(q.mat) || q.mat == M_LEAF || q.mat == 255) continue; const float b = g.f() * TAU, dx = std::cos(b), dy = std::sin(b); float s = 0, z = q.z; bool fell = false;
            for (int i = 0; i < 24; i++) { const Ground e = under(x + dx * (s + .5f), y + dy * (s + .5f), z, 1.2f, .9f); if (!e.ok) { fell = true; break; } if (std::fabs(e.z - z) > .6f) { fell = e.z < z; break; } z = e.z; s += .5f; } if (!fell) continue;
            float lo = s, hi = s + .5f; for (int i = 0; i < 6; i++) { const float mid = (lo + hi) / 2; const Ground e = under(x + dx * mid, y + dy * mid, z, .5f, .5f); if (e.ok && std::fabs(e.z - z) < .3f) lo = mid; else hi = mid; }
            const float in = lo - .06f - .05f * g.f(); const Ground e = under(x + dx * in, y + dy * in, z, .5f, .5f), f = under(x + dx * (in - .05f), y + dy * (in - .05f), z, .5f, .5f); if (!e.ok || !f.ok || std::fabs(e.z - f.z) > .02f || e.z < base + low || col->occluded({x + dx * in, y + dy * in, e.z + .03f}, {0, 0, 1}, .6f) || w->groundZ(x + dx * (lo + .3f), y + dy * (lo + .3f)) > e.z - 1.2f * std::min(1.f, low)) continue;
            out = {{x + dx * in, y + dy * in, e.z}, b + g.range(-.5f, .5f), 4}; return true; }
        return false;
    }
    bool sitAt(int kind, vec3 c, float r0, float r1, Perch& out) {
        const Kind& k = K[kind]; const float L = birdLength(kind); float best = 1e9f;
        for (int t = 0; t < 26; t++) {
            const float a = g.f() * TAU, d = std::sqrt(mixf(r0 * r0, r1 * r1, g.f())); auto it = perchAt.find(key(c.x + std::cos(a) * d, c.y + std::sin(a) * d, 20)); if (it == perchAt.end()) continue; const Perch& p = perch[size_t(it->second[size_t(g.i(int(it->second.size())))])]; if (!(p.kind & k.seat)) continue;
            const float h = p.p.z - w->groundZ(p.p.x, p.p.y), q = length(vec2{p.p.x - c.x, p.p.y - c.y}); if (h < k.low * .8f || h > k.high * 1.2f || q < r0 || q > r1 * 1.4f) continue; float cost = std::fabs(h - mixf(k.low, k.high, .4f)) / (k.high - k.low) + g.f() * .8f; if (kind == BIRD_MOCKINGBIRD || kind == BIRD_CROW) cost -= h * .15f; if (cost < best && free(p.p, L * .8f)) { best = cost; out = p; } }
        if ((k.seat & 4) && (best > 1e8f || g.f() < (kind == BIRD_PIGEON ? 1.f : .45f))) { Perch q; const float a = g.f() * TAU, d = (r0 + r1) * .5f; if (ledge(c + vec3{std::cos(a) * d, std::sin(a) * d, 0}, (r1 - r0) * .5f + 8, k.low, k.high, q) && free(q.p, L * .8f)) { out = q; return true; } }
        return best < 1e8f;
    }
    bool likes(int kind, const Ground& q) const { return q.ok && (kind == BIRD_PIGEON || kind == BIRD_SPARROW ? !soft(q.mat) || q.mat == M_LAWN || (kind == BIRD_SPARROW && bare(q.mat)) : soft(q.mat) && !(kind == BIRD_STARLING && q.mat == M_LITTER)); }
    bool feedAt(int kind, vec3 c, float r0, float r1, vec3& out) { vec3 seat = c; if ((kind == BIRD_PIGEON || kind == BIRD_SPARROW) && g.f() < .6f) { auto it = stuffAt.find(key(c.x, c.y, SQ)); if (it != stuffAt.end()) for (int t = 0; t < 6; t++) { const vec4 q = stuff[size_t(it->second[size_t(g.i(int(it->second.size())))])]; if (q.w >= 2 && length(vec2{q.x - c.x, q.y - c.y}) < r1 * 1.4f) { seat = {q.x, q.y, q.z}; if (r0 > 1 && length(vec2{seat.x - c.x, seat.y - c.y}) < r0) { seat = c; continue; } r0 = 0; r1 = 3.5f; break; } } }
        for (int t = 0; t < 14; t++) { const float a = g.f() * TAU, d = std::sqrt(mixf(r0 * r0, r1 * r1, g.f())); const Ground q = open(seat.x + std::cos(a) * d, seat.y + std::sin(a) * d); if (likes(kind, q)) { out = {seat.x + std::cos(a) * d, seat.y + std::sin(a) * d, q.z}; if (length(out - eye) > 6 || !walker) return true; } } return false; }
    bool spotNear(int kind, vec3 c, float r, vec3& out) { for (int t = 0; t < 8; t++) { const float a = g.f() * TAU, d = r * std::sqrt(g.f()); const Ground q = under(c.x + std::cos(a) * d, c.y + std::sin(a) * d, c.z, .7f, 1.2f); if (!likes(kind, q) || road(q.mat)) continue; const vec3 p{c.x + std::cos(a) * d, c.y + std::sin(a) * d, q.z}; if (col->occluded(p + vec3{0, 0, .05f}, {0, 0, 1}, .8f) || !clearRound(p, .16f) || !free(p, birdLength(kind) * .9f)) continue; out = p; return true; } return false; }
    bool clearRound(vec3 p, float r) const { for (int k = 0; k < 4; k++) if (col->occluded(p + vec3{0, 0, .09f}, ahead(k * PI / 2), r)) return false; return true; }

    // ---- flights: a curve that touches nothing
    float nearEye(vec3 a, vec3 b) const { const vec3 d = b - a; return length(a + d * clampf(dot(eye - a, d) / std::max(1e-6f, dot(d, d)), 0, 1) - eye); }
    vec3 aside(vec3 p, float s, float left) const { const vec3 d = p - eye; const float r = length(d), c = 1.35f * std::min(1.f, std::min(s, left) / 1.5f); return r > 6 || r < 1e-3f ? p : eye + d * (mixf(std::sqrt(r * r + c * c), r, smoothstep(3, 6, r)) / r); }      // the curve bends round the eye, never nearer than an arm's length and a half
    void go(Bird& b, const std::vector<vec3>& q, float yaw, bool ground) { b.way = q; b.at.assign(q.size(), 0); for (size_t i = 1; i < q.size(); i++) b.at[i] = b.at[i - 1] + length(q[i] - q[i - 1]); b.s = 0; b.v = 1.8f; b.fly = 0; b.state = Bird::FLY; b.toGround = ground; b.landYaw = yaw; b.takeoffs++; b.act = STAND; b.hop = -1; b.wait = -1; b.wing = 1.2f; b.flock = false; b.swing[0] = b.swing[1] = false; }
    bool wheel(Bird& b, vec3 to, float yaw, bool ground, const Group& G) {      // up, once or twice round with the others, and down
        const vec3 a = b.p, u = a - G.hub, v = to - G.hub; const float r0 = std::max(3.f, length(vec2{u.x, u.y})), r1 = std::max(3.f, length(vec2{v.x, v.y})), a0 = std::atan2(u.y, u.x), sg = G.turns < 0 ? -1.f : 1.f; float sweep = std::remainder(std::atan2(v.y, v.x) - a0, TAU) * sg; if (sweep < 0) sweep += TAU; sweep += TAU * std::floor(std::fabs(G.turns)); if (sweep < 4.5f) sweep += TAU;
        const float R = G.ring + (b.own - .5f) * 3.2f, H = G.hub.z + 1.6f * std::sin(b.own * 40); const int n = int(clampf(sweep * R / 3, 24, 150)); std::vector<vec3> q; for (int i = 0; i <= n; i++) { const float t = sweep * float(i) / n, in = ease(t / 2.4f), out = ease((sweep - t) / 2.6f), an = a0 + sg * t; const float r = i == n ? r1 : mixf(r1, mixf(r0, R, in), out), z = mixf(to.z + .25f * std::min(1.f, (n - i) * .5f), mixf(a.z, H, std::min(1.f, in * 1.0f + .3f * std::min(1.f, t * 2) * (1 - in))), out) + 1.3f * std::sin(t * 1.7f + b.group) * in * out; q.push_back({G.hub.x + std::cos(an) * r, G.hub.y + std::sin(an) * r, z}); }
        q.front() = a; q.back() = to; for (size_t i = 1; i < q.size(); i++) { work++; const vec3 o = q[i - 1] + vec3{0, 0, .08f}, d = q[i] - q[i - 1]; const float l = length(d); if (l > 1e-4f && col->occluded(o, d * (1 / l), l)) return false; } go(b, q, yaw, ground); b.flock = true; return true;
    }
    bool fly(Bird& b, vec3 to, float yaw, bool ground, bool hurry) {
        const vec3 a = b.p, d = to - a; const float D = length(d); if (D < .4f) return false; vec3 flat = normalize(vec3{d.x, d.y, 0}), side{-flat.y, flat.x, 0}; const float bow = (g.f() - .5f) * .35f * std::min(D, 40.f); std::vector<vec3> q;
        for (int t = 0; t < 7; t++) {
            static const float H[7] = {.10f, .22f, .22f, .5f, .5f, .9f, 1.4f}; const float h = std::min(H[t] * D + (hurry ? 1.2f : .5f) + (t > 3 ? 5.f : 0), 30.f), s = t == 1 || t == 3 ? bow + .3f * std::min(D, 30.f) : t == 2 || t == 4 ? bow - .3f * std::min(D, 30.f) : bow;
            const float hi = std::max(a.z, to.z); const vec3 c1 = a + flat * (.28f * D) + side * s + vec3{0, 0, std::max(h, (hi - a.z) * .8f + h * .5f)}, c2 = to - flat * (.32f * D) + side * (s * .6f) + vec3{0, 0, std::max(h * .7f, (hi - to.z) * .35f + .3f)}; const int n = int(clampf(D * .8f, 10, 34)); q.clear(); bool ok = true;
            if (work > 3000 && clock > 1) return false;  for (int i = 0; i <= n && ok; i++) { work += 3; const float u = float(i) / n, v = 1 - u; q.push_back(a * (v * v * v) + c1 * (3 * v * v * u) + c2 * (3 * v * u * u) + to * (u * u * u)); if (!i) continue; if (t < 6 && length(q.back() - a) > 1.2f && length(q.back() - to) > 1.2f && nearEye(q[size_t(i) - 1], q.back()) < 1.7f) { ok = false; break; } vec3 o = q[size_t(i) - 1] + vec3{0, 0, .08f}, e = q[size_t(i)] + vec3{0, 0, .08f}; const vec3 r = e - o; const float l = length(r); if (l > 1e-4f && col->occluded(o, r * (1 / l), l)) ok = false; const float wide = K[b.kind].cruise > 13 || b.kind == BIRD_CROW ? .4f : .2f; if (ok && i > 2 && i < n - 1 && l > 1e-4f) for (float w2 : {wide, -wide}) if (col->occluded(o + side * w2, r * (1 / l), l)) ok = false; }
            if (!ok) continue; go(b, q, yaw, ground); return true;
        } return false;
    }
    vec3 along(const Bird& b, float s, vec3* dir = nullptr) const { size_t i = size_t(std::upper_bound(b.at.begin(), b.at.end(), s) - b.at.begin()); i = std::min(std::max<size_t>(i, 1), b.at.size() - 1); auto P = [&](size_t j) { return b.way[std::min(j, b.way.size() - 1)]; }; const vec3 p0 = P(i > 1 ? i - 2 : 0), p1 = P(i - 1), p2 = P(i), p3 = P(i + 1); const float u = clampf((s - b.at[i - 1]) / std::max(1e-5f, b.at[i] - b.at[i - 1]), 0, 1); if (dir) *dir = normalize((p2 - p0) * (1 - u) + (p3 - p1) * u); const vec3 m1 = (p2 - p0) * .5f, m2 = (p3 - p1) * .5f; const float u2 = u * u, u3 = u2 * u; return p1 * (2 * u3 - 3 * u2 + 1) + m1 * (u3 - 2 * u2 + u) + p2 * (3 * u2 - 2 * u3) + m2 * (u3 - u2); }

    // ---- groups
    void settle(Bird& b) { b.foot[0] = b.foot[1] = b.p; for (int s = 0; s < 2; s++) plant(b, s); b.swing[0] = b.swing[1] = false; b.shown = false; b.v = 0; b.hop = -1; }
    vec3 home(const Bird& b, int s) const { const vec3 f = birdFoot(b.kind, s) * b.size, a = ahead(b.yaw); return b.p + vec3{a.x * f.x - a.y * f.y, a.y * f.x + a.x * f.y, 0}; }      // where the foot stands when nothing is the matter
    void plant(Bird& b, int s) { b.foot[s] = home(b, s); if (b.state == Bird::GROUND) { const Ground q = under(b.foot[s].x, b.foot[s].y, b.p.z, .16f, .2f); b.foot[s].z = q.ok ? q.z : b.p.z; } else b.foot[s].z = b.p.z; }
    void come(int gi, Group& G) {      // a group is there, without having been seen to come
        Rng r(G.seed); const Rng keep = g; g = Rng(G.seed ^ 0x55); const Kind& k = K[G.kind]; G.ground = r.f() < down(G.kind); const vec3 mid{G.mid.x, G.mid.y, w->groundZ(G.mid.x, G.mid.y)}; bool ok = false; Perch seat;
        if (G.haunt) G.ground = r.f() < (G.u < .35f ? 1 / k.ground : 1.15f) * down(G.kind); if (G.ground) ok = feedAt(G.kind, mid, 0, G.wide, G.c); if (!ok) { G.ground = false; ok = sitAt(G.kind, mid, 0, std::max(G.wide, 20.f), seat); G.c = seat.p; } G.here = ok; G.left = clock < 1 ? r.range(.5f, G.haunt ? 35.f : 80.f) : r.range(25, 90);      // at the start some are just about to leave, as at any other moment
        G.r = 1.2f + .45f * std::sqrt(float(G.n)) * (birdLength(G.kind) * 5 + .6f); if (!ok) { g = keep; G.left = 20; return; }
        for (int i = 0; i < G.n; i++) {
            Bird b; b.id = ++ids; b.kind = G.kind; b.group = gi; b.own = r.f(); b.size = r.range(.95f, 1.05f); b.male = G.kind == BIRD_CARDINAL || G.kind == BIRD_YELLOWTHROAT ? i == 0 : r.f() < .55f; if (b.male && (b.kind == BIRD_CARDINAL || b.kind == BIRD_CROW)) b.size *= 1.02f; b.yaw = b.yaw0 = r.f() * TAU; b.left = r.range(.2f, 3); b.wing = r.f() * TAU; b.plum = plumage(b, r);
            if (G.ground) { vec3 p = G.c; if (!spotNear(b.kind, G.c, G.r, p)) { if (i) continue; } b.p = p; b.state = Bird::GROUND; } else { Perch q = seat; if (i && !sitAt(b.kind, G.c, 0, 9, q)) continue; b.p = q.p; b.seat = q; b.state = Bird::PERCH; b.yaw = b.yaw0 = face(q); } b.at0 = b.p; bird.push_back(b); settle(bird.back()); (void)k; }
        g = keep;
    }
    float face(const Perch& q) { return q.yaw + (q.kind != 4 && g.f() < .5f ? PI : 0) + g.range(-.25f, .25f); }
    int plumage(const Bird& b, Rng& r) const { const float d = m.day, u = r.f(); switch (b.kind) { case BIRD_PIGEON: return birdPlumage(b.kind, u < .34f ? "blue" : u < .58f ? "check" : u < .75f ? "dark" : u < .84f ? "red" : u < .92f ? "pied" : "pale"); case BIRD_STARLING: return birdPlumage(b.kind, d > 45 + 40 * u && d < 225 + 25 * u ? "spring" : "winter"); case BIRD_SPARROW: case BIRD_CARDINAL: case BIRD_YELLOWTHROAT: return birdPlumage(b.kind, b.male ? "m" : "f"); default: return birdPlumage(b.kind, "a"); } }
    void squares() {      // which squares have their groups, and whether the hour suits each of them
        const int R = int(NEAR / SQ) + 1; int fresh = 0; const int i0 = int(std::floor(eye.x / SQ)), j0 = int(std::floor(eye.y / SQ));
        for (int j = j0 - R; j <= j0 + R; j++) for (int i = i0 - R; i <= i0 + R; i++) {
            const int k = (j + 512) * 1024 + i + 512; const vec2 o = corner(k), c{o.x + SQ / 2, o.y + SQ / 2}; if (length(c - vec2{eye.x, eye.y}) > NEAR || live.count(k) || (clock > 1 && fresh > 1)) continue; live[k] = true; fresh++; const Square& s = know(k); if (s.lawn + s.paved < .04f) continue;
            for (int kd = 0; kd < BIRD_KINDS; kd++) { Rng r(uint64_t(k) * 8191 + uint64_t(kd) * 131 + uint64_t(int(m.day)) * 7919 + 17); r.f(); const float e = std::min(3.f, K[kd].many * suits(kd, s, c) * (kd == BIRD_PIGEON || kd == BIRD_SPARROW ? (std::fabs(c.x) < 230 && c.y > -240 && c.y < 200 ? .08f : .22f) : kd == BIRD_STARLING ? .3f : 1)); int n = int(e) + (r.f() < e - std::floor(e)); for (int q = 0; q < n && q < 3; q++) { Group G; G.kind = kd; G.square = k; G.mid = c; G.wide = SQ * .6f; G.n = K[kd].least + int(r.f() * float(K[kd].most - K[kd].least + 1) * .999f); G.u = r.f(); G.seed = uint64_t(k) * 64 + uint64_t(kd) * 8 + uint64_t(q) + uint64_t(int(m.day)) * 1000003; group[k * 32 + kd * 4 + q] = G; } } }
        for (size_t h = 0; h < sizeof(HAUNTS) / sizeof(*HAUNTS); h++) {
            const Haunt& H = HAUNTS[h]; const int k = HAUNT0 + int(h) * 8; const float d = length(vec2{H.x, H.y} - vec2{eye.x, eye.y}); if (d > 125) { if (group.count(k)) for (int q = 0; q < 8; q++) group.erase(k + q); continue; } if (d > 92 || group.count(k)) continue;
            for (int q = 0; H.who[q]; q++) { Rng r(uint64_t(h) * 5003 + uint64_t(q) * 71 + uint64_t(int(m.day)) * 104729 + 3); r.f(); Group G; G.kind = H.who[q] == 'p' ? BIRD_PIGEON : H.who[q] == 's' ? BIRD_SPARROW : BIRD_STARLING; G.square = 0; G.mid = {H.x, H.y}; G.wide = H.r; G.haunt = true; G.n = G.kind == BIRD_PIGEON ? 4 + r.i(q ? 3 : 6) : G.kind == BIRD_SPARROW ? 3 + r.i(4) : 5 + r.i(6); G.u = (q ? .35f : 0) + .35f * r.f(); G.seed = uint64_t(int(m.day)) * 1000003 + uint64_t(k + q) * 977; group[k + q] = G; } }
        for (auto it = live.begin(); it != live.end();) { const vec2 o = corner(it->first); if (length(vec2{o.x + SQ / 2 - eye.x, o.y + SQ / 2 - eye.y}) > GONE) { for (int e = 0; e < 32; e++) group.erase(it->first * 32 + e); it = live.erase(it); } else ++it; }
        bird.erase(std::remove_if(bird.begin(), bird.end(), [&](const Bird& b) { const float d = length(b.p - eye); return d > GONE + 30 || (!group.count(b.group) && d > 110) || (b.leaves && b.state != Bird::FLY && d > 60); }), bird.end());
    }
    std::vector<Bird*> of(int gi) { std::vector<Bird*> r; for (auto& b : bird) if (b.group == gi) r.push_back(&b); return r; }
    void move(int gi, Group& G, vec3 away, bool scared) {      // all of them somewhere else: one after the other when at ease, nearly at once when startled
        const Kind& k = K[G.kind]; auto who = of(gi); if (who.empty()) return; vec3 c = G.c; const float far = scared ? (k.shy > 4 ? 38.f : 24.f) : 16; const vec3 flee = length(away) > .1f ? normalize(vec3{away.x, away.y, 0}) : vec3{}; const bool ground = g.f() < down(G.kind) * (scared ? .55f : 1); vec3 to; Perch seat; bool ok = false, onGround = false;
        if (G.haunt && !scared) { const vec3 h{G.mid.x, G.mid.y, w->groundZ(G.mid.x, G.mid.y)}; if (length(vec2{c.x - h.x, c.y - h.y}) > G.wide * 1.5f ? g.f() < .85f : g.f() < .55f) { ok = onGround = g.f() < std::min(1.f, 1.3f * down(G.kind)) && feedAt(G.kind, h, 0, G.wide, to); } if (!ok) { ok = sitAt(G.kind, h, 0, 28, seat); to = seat.p; } }      // up to a ledge or a tree close by, and down again
        if (G.kind == BIRD_CROW && !scared && g.f() < .5f) { ok = sitAt(G.kind, c, 60, 130, seat); to = seat.p; }      // crows go far, high over everything
        if (!ok && ground) { ok = onGround = feedAt(G.kind, c + flee * far, scared ? 4 : 10, scared ? 16 : 34, to); } if (!ok) { ok = sitAt(G.kind, c + flee * (far * .6f), scared ? 6 : 4, 32, seat); to = seat.p; } if (!ok) ok = onGround = feedAt(G.kind, c + flee * far, 0, 30, to); if (!ok) { G.left = 5; return; }
        G.ring = 0; if (G.haunt && G.kind != BIRD_SPARROW && G.n > 2 && g.f() < (scared ? .5f : .75f)) { G.ring = g.range(17, 27); G.turns = (g.f() < .5f ? 1 : -1) * (1.2f + 2 * g.f()); G.hub = {(G.mid.x + c.x) / 2 + g.range(-6, 6), (G.mid.y + c.y) / 2 + g.range(-6, 6), w->groundZ(G.mid.x, G.mid.y) + g.range(11, 19)}; }      // in the open they like to go round in the air first
        float wait = 0; const float lag = scared || G.ring > 0 ? .07f : .8f; G.c = to; G.ground = onGround; G.left = g.range(30, 110) * (onGround ? 1 : .7f) * (G.haunt ? scared ? .3f : .45f : 1); for (Bird* b : who) if (b->state != Bird::FLY) { b->wait = wait; wait += g.f() * lag * 2; b->wary = scared; }
    }
    void lift(Bird& b) {      // up and away to where its group goes
        b.wait = -1; auto it = group.find(b.group); if (it == group.end()) { b.leaves = true; return; } Group& G = it->second; const bool scared = b.wary; if (G.ground) { vec3 p; if (spotNear(b.kind, G.c, G.r, p) && ((G.ring > 0 && wheel(b, p, b.yaw, true, G)) || fly(b, p, b.yaw, true, scared))) return; } Perch q; for (int t = 0; t < 4; t++) if (sitAt(b.kind, G.c, 0, G.ground ? 25.f : 10.f, q) && ((G.ring > 0 && !t && wheel(b, q.p, face(q), false, G)) || fly(b, q.p, face(q), false, scared))) { b.seat = q; return; }
        for (int t = 0; t < 6; t++) if (sitAt(b.kind, b.p, 6, 45, q) && fly(b, q.p, face(q), false, scared)) { b.seat = q; return; }
    }
    // ---- one bird
    vec3 danger(const Bird& b, float r) const { vec3 q; if (walker) { const vec3 d = b.p - feet; if (d.x * d.x + d.y * d.y < r * r && std::fabs(d.z) < 3) q = q + d; } return q; }
    void choose(Bird& b, Group* G) {      // what next
        const float u = g.f(); b.t = 0; b.goal = b.p; const bool dark = dayOf(m) < .35f; b.open = 0;
        if (dark && b.state == Bird::PERCH) { b.act = SLEEP; b.left = 30; return; }
        if (b.state == Bird::PERCH) { b.act = u < .20f ? PREEN : u < .45f && b.male && b.kind != BIRD_PIGEON ? SING : u < .85f ? LOOK : STAND; b.left = b.act == PREEN ? g.range(3, 7) : g.range(1, 5); if (b.kind == BIRD_MOCKINGBIRD && u < .7f) b.act = SING, b.left = 9; return; }
        const float far = G ? length(vec2{b.p.x - G->c.x, b.p.y - G->c.y}) : 0; const Ground q = under(b.p.x, b.p.y, b.p.z, .2f, .3f);
        if (b.kind == BIRD_SPARROW && bare(q.mat) && u < .25f && weatherNow().wet < .2f) { b.act = BATHE; b.left = g.range(4, 9); return; } if (b.kind == BIRD_MOCKINGBIRD && u < .22f) { b.act = FLASH; b.left = 1.6f; return; }
        if (b.act == WALK && u < .72f) { b.act = PECK; b.left = b.kind == BIRD_STARLING ? g.range(1.2f, 3) : g.range(.7f, 2.6f); return; }      // walk, peck, walk, peck
        if (u < .82f || (G && far > G->r)) { vec3 to; if (spotNear(b.kind, G ? G->c : b.p, G ? G->r : 2, to) && (length(to - b.p) < 6 || far > G->r)) { b.goal = to; b.act = WALK; b.left = 1.5f + length(to - b.p) / K[b.kind].pace * 1.6f; return; } }
        b.act = u < .93f ? LOOK : PREEN; b.left = b.act == PREEN ? g.range(2, 5) : g.range(.6f, 2.5f);
    }
    bool step(const Bird& b, vec3 p, vec3& out) const { const Ground q = under(p.x, p.y, b.p.z, .30f, .35f); if (!q.ok || road(q.mat) || std::fabs(q.z - b.p.z) > .21f) return false; const vec3 d = p - b.p; const float l = std::sqrt(d.x * d.x + d.y * d.y); if (l > 1e-4f && col->occluded(b.p + vec3{0, 0, .07f + std::max(0.f, q.z - b.p.z)}, vec3{d.x / l, d.y / l, 0}, l + .10f)) return false; out = {p.x, p.y, q.z}; return true; }
    void walk(Bird& b, float dt, bool close) {
        const Kind& k = K[b.kind]; const float L = birdLength(b.kind) * b.size; const vec3 d = b.goal - b.p; const float far = std::sqrt(d.x * d.x + d.y * d.y), aim = std::atan2(d.y, d.x); const bool go = b.act == WALK && far > L * .25f; const float hurry = b.alert > .5f ? 1.7f : 1;
        if (k.hop) {
            if (b.hop < 0) { b.next -= dt; b.v = 0; if (go && b.next <= 0) { b.yaw = turnTo(b.yaw, aim, 1.3f); const float l = std::min(far, k.len * L * g.range(.75f, 1.25f)); vec3 to; if (std::fabs(std::remainder(b.yaw - aim, TAU)) < .9f && step(b, b.p + ahead(b.yaw) * l, to)) { b.hop = 0; b.hop0 = b.p; b.hop1 = to; b.from[0] = b.foot[0]; b.from[1] = b.foot[1]; } else if (std::fabs(std::remainder(b.yaw - aim, TAU)) < .9f) b.left = 0; else b.next = .12f; } else if (b.act == WALK && !go) b.left = 0; }
            if (b.hop >= 0) { const float T = .115f + .10f * std::sqrt(L); b.hop += dt / T; const float u = std::min(1.f, b.hop), h = (.06f + .12f * k.len) * L; b.p = mix(b.hop0, b.hop1, u); const float up = 4 * h * u * (1 - u); b.p.z += up; for (int s = 0; s < 2; s++) { const vec3 t = home(b, s); const float e = ease(u); b.foot[s] = {mixf(b.from[s].x, t.x, e), mixf(b.from[s].y, t.y, e), mixf(b.from[s].z, b.hop1.z, u) + up * .85f}; } b.v = length(b.hop1 - b.hop0) / T; if (b.hop >= 1) { b.hop = -1; b.p = b.hop1; plant(b, 0); plant(b, 1); b.next = g.f() < .25f ? g.range(.25f, .8f) : g.range(.03f, .12f) / hurry; } }
            return;
        }
        const float len = k.len * L, want = go ? k.pace * hurry * std::max(.15f, std::cos(clampf(std::remainder(aim - b.yaw, TAU), -1.4f, 1.4f))) * std::min(1.f, far / (L * .8f) + .3f) : 0; b.v += clampf(want - b.v, -2.2f * dt, 1.6f * dt); if (b.act == WALK && !go) b.left = 0; if (go) b.yaw = turnTo(b.yaw, aim, 2.6f * dt);
        const float move = b.v * dt; if (move > 0) { vec3 to; const vec3 p = b.p + ahead(b.yaw) * move; b.next -= move; if (b.next <= 0) { if (!step(b, b.p + ahead(b.yaw) * (.12f + move), to)) { b.v = 0; b.act = STAND; b.left = .4f; b.goal = b.p; return; } b.next = .10f; b.hop1 = to; } b.p.x = p.x; b.p.y = p.y; }
        const bool busy = b.swing[0] || b.swing[1], off = !busy && !go && (length(vec2{b.foot[0].x - home(b, 0).x, b.foot[0].y - home(b, 0).y}) > .16f * len || length(vec2{b.foot[1].x - home(b, 1).x, b.foot[1].y - home(b, 1).y}) > .16f * len); const float rate = std::max(b.v / len, busy || off ? 1.6f : 0.f); b.phase += rate * dt; b.phase -= std::floor(b.phase);
        const float on = .60f; for (int s = 0; s < 2; s++) {      // a foot stands still for six tenths of the time, then swings to where it will be needed
            float t = b.phase + s * .5f; t -= std::floor(t); if (t < on) { if (b.swing[s]) { b.swing[s] = false; b.foot[s].z = b.to[s]; } continue; } const float u = (t - on) / (1 - on); vec3 h = home(b, s) + ahead(b.yaw) * (b.v / std::max(.05f, rate) * ((1 - u) * (1 - on) + on * .5f));
            if (!b.swing[s]) { b.swing[s] = true; b.from[s] = b.foot[s]; const Ground q = close ? under(h.x, h.y, b.p.z, .22f, .3f) : Ground{}; b.to[s] = q.ok ? q.z : b.p.z; } const float e = ease(u); b.foot[s] = {mixf(b.from[s].x, h.x, e), mixf(b.from[s].y, h.y, e), mixf(b.from[s].z, b.to[s], e) + std::sin(PI * u) * .06f * L}; }
        const float z = (std::min(b.foot[0].z, b.swing[0] ? b.to[0] : 1e9f) + std::min(b.foot[1].z, b.swing[1] ? b.to[1] : 1e9f)) / 2; b.p.z += (std::min(z, std::min(b.swing[0] ? b.to[0] : b.foot[0].z, b.swing[1] ? b.to[1] : b.foot[1].z) + .05f * L) - b.p.z) * std::min(1.f, dt * 14);
    }
    void air(Bird& b, float dt) {
        const Kind& k = K[b.kind]; const float L = b.at.back(); b.fly += dt; const float v = std::min({k.cruise * (b.flock ? .84f + .03f * b.own : .9f + .2f * b.own), std::sqrt(3.f + 2 * 7.5f * b.s), std::sqrt(.5f + 2 * 5.f * std::max(0.f, L - b.s))}); b.v += clampf(v - b.v, -12 * dt, 12 * dt); b.s += b.v * dt; vec3 dir; const vec3 p = aside(along(b, std::min(b.s, L), &dir), b.s, L - b.s); const float yaw = std::atan2(dir.y, dir.x), old = b.yaw, near = ease(1 - (L - b.s) / 1.2f);
        b.yaw = turnTo(b.yaw, near > .4f ? b.landYaw : yaw, (b.fly < .3f ? 9.f : 6.f) * dt); const float rate = std::remainder(b.yaw - old, TAU) / std::max(1e-4f, dt); b.roll += (clampf(std::atan(b.v * rate / 9.81f), -1.f, 1.f) * (1 - near) - b.roll) * std::min(1.f, dt * 7); b.vel = (p - b.p) * (1 / std::max(1e-4f, dt)); b.p = p; nearest = std::min(nearest, length(p - eye)); const float hard = std::max(1 - b.fly / .8f, near); b.wing += dt * TAU * k.beat * (1 + .3f * std::max(0.f, hard)); b.flare = near;
        if (b.s >= L - .004f) { b.p = b.way.back(); b.way.clear(); b.at.clear(); b.state = b.toGround ? Bird::GROUND : Bird::PERCH; b.v = 0; b.roll = 0; b.flare = 0; b.vel = {}; b.act = LOOK; b.t = 0; b.left = g.range(.8f, 2); b.wary = false; b.next = .2f; for (int s = 0; s < 2; s++) plant(b, s); b.swing[0] = b.swing[1] = false; b.wait = -1; }
    }
    void live1(Bird& b, float dt) {
        auto it = group.find(b.group); Group* G = it == group.end() ? nullptr : &it->second; const Kind& k = K[b.kind]; const float d = length(b.p - eye); if (b.wait >= 0 && b.state != Bird::FLY) { b.wait -= dt; if (b.wait < 0) { if (work > 900 && clock > 1) b.wait = 0; else lift(b); } } if (b.state == Bird::FLY) { air(b, dt); return; }
        const float speed = std::sqrt(vel.x * vel.x + vel.y * vel.y), shy = k.shy * (.8f + .4f * b.own) * (.75f + .3f * speed) * (b.state == Bird::PERCH ? .8f : 1); b.wary = b.wait >= 0; if (d < 40) { const vec3 a = danger(b, shy * 2); const float n = length(vec2{a.x, a.y}); if (n > 0) { b.wary = true; b.alert = std::min(1.f, b.alert + dt * 4); if (n < shy && b.wait < 0) { if (G) { G->c = b.p; move(b.group, *G, a, true); b.wait = 0; } } else if (b.state == Bird::GROUND && b.act != WALK && n < shy * 1.5f && b.hop < 0) { const vec3 to = b.p + normalize(vec3{a.x, a.y, 0}) * 1.5f; const Ground q = under(to.x, to.y, b.p.z, .4f, .5f); if (q.ok && !road(q.mat)) { b.goal = {to.x, to.y, q.z}; b.act = WALK; b.left = 3; b.t = 0; } } }
            if (b.state == Bird::GROUND && b.wait < 0) for (auto& q : people) { const vec2 e{b.p.x - q.x, b.p.y - q.y}; const float l = length(e); if (l < 1.f + .25f * k.shy && l > .01f) { if (l < .45f + .12f * k.shy) { b.wary = true; b.wait = g.f() * .1f; } else if (b.act != WALK) { b.goal = b.p + vec3{e.x / l, e.y / l, 0} * 1.2f; b.act = WALK; b.left = 2; b.t = 0; } } } }
        if (!b.wary) b.alert = std::max(0.f, b.alert - dt * .5f); b.t += dt; if (b.t > b.left && b.hop < 0) choose(b, G); if (b.state == Bird::GROUND) { if (b.act == WALK || b.v > 0 || b.hop >= 0 || b.swing[0] || b.swing[1] || !k.hop) walk(b, dt, d < 25); }
        if (b.act == LOOK || b.act == STAND || b.act == SING) { b.headTo = std::fmod(b.t, .9f) < dt ? g.range(-1.2f, 1.2f) : b.headTo; } else b.headTo = 0;
    }
    // ---- how it holds itself
    void hold(Bird& b, float dt) {
        const Kind& k = K[b.kind]; const float L = birdLength(b.kind); BirdPose p; const vec3 a = ahead(b.yaw); p.jaw = .42f * birdVoice(b.id); const float t = b.t; const float level = std::atan2(birdJoint(b.kind, BB_NECK1).z - birdJoint(b.kind, BB_TAILL).z, birdJoint(b.kind, BB_NECK1).x - birdJoint(b.kind, BB_TAILL).x);
        if (b.state == Bird::FLY) {
            const float left = b.at.back() - b.s, start = ease(b.fly / .28f), near = b.flare, mid = std::min(1.f, std::min(b.s / 2.5f, left / 3.5f)), climb = std::atan2(b.vel.z, std::sqrt(b.vel.x * b.vel.x + b.vel.y * b.vel.y) + .1f); float amp = mixf(1, .72f, mid), rest = 0; bool closed = false;
            if (k.way && mid > .9f) { const float c = std::fmod(b.fly + b.own * 3, k.on + k.off); if (c > k.on) { rest = std::sin(PI * (c - k.on) / k.off); rest = std::min(1.f, rest * 2.2f); closed = k.way == 1 && rest > .6f; } } else if (b.kind == BIRD_PIGEON && left < 7 && left > 2 && b.at.back() > 14) rest = std::min(1.f, std::min(7 - left, left - 2) * .8f);
            const float ph = b.wing, up = std::max(0.f, -std::sin(ph)); p.open = !closed; p.lift = mixf((k.up - k.dn) * .5f + .5f * (k.up + k.dn) * std::cos(ph) * amp, k.way == 2 || k.way == 0 ? (b.kind == BIRD_PIGEON ? .55f : .10f) : 0, rest); p.bend = mixf(.05f + (b.kind == BIRD_CROW ? .22f : .42f) * up * up, k.way == 1 ? .9f : .06f, rest); p.tip = mixf(.55f * up - .18f * std::max(0.f, std::sin(ph)), -.05f, rest); p.twist = (.30f * std::sin(ph) * (1 - mid * .4f)) * (1 - rest); p.sweep = -.05f + .10f * near;
            const float angle = mixf(0, -level + clampf(climb, -.5f, .9f) * .55f + .10f + .75f * near + .35f * (1 - mid) * (1 - near), start); p.pitch = angle; p.tuck = start * (1 - ease((near - .35f) / .5f)); p.fan = .10f + .55f * std::max(near, 1 - ease(b.fly / .6f)); p.tail = -.12f * near; p.roll = b.roll; const vec3 J = birdJoint(b.kind, BB_BODY), n = birdJoint(b.kind, BB_NECK1) - J, h = birdJoint(b.kind, BB_HEAD); const float c = std::cos(angle), s = std::sin(angle), e = clampf(climb, -.5f, .6f) * .5f + .22f + .5f * near, nl = length(h - J - n) * .86f; const vec3 base = J + vec3{n.x * c - n.z * s, 0, n.x * s + n.z * c}, at = base + vec3{std::cos(e), 0, std::sin(e)} * nl;
            p.head = mix(vec3{}, at - h, start); p.headYaw = clampf(std::remainder(b.landYaw - b.yaw, TAU) * near, -.6f, .6f); for (int f = 0; f < 2; f++) p.foot[f] = {.10f * L * near, 0, 0}; p.curl[0] = p.curl[1] = .3f * near; p.sink = mixf(0, .04f * L, std::sin(PI * std::min(1.f, b.fly / .2f))); b.pose = p; return;
        }
        // on its feet: they stay where they stand in the world, the body moves over them
        const float up = b.alert; p.head = vec3{-k.drawn, 0, -k.down} * (L * (1 - up)) + vec3{0, 0, .035f * L * up}; const float len = k.len * L * b.size; if (!k.hop && k.bob > 0 && b.v > .02f) { float q = b.phase * 2; q -= std::floor(q); const float hold = .62f, x = q < hold ? -q : -hold + (q - hold) * hold / (1 - hold); p.head.x += (x + hold * .5f) * len * .5f * k.bob * std::min(1.f, b.v / (k.pace * .5f)) / b.size; }
        const float in = ease(std::min(t, b.left - t) * 4), fast = std::min(1.f, dt * 14); float hy = b.headTo, hp = 0, crouch = 0;
        if (b.act == PECK) { const bool probe = b.kind == BIRD_STARLING || b.kind == BIRD_MOCKINGBIRD; const float c = probe ? .95f : .62f, q = std::fmod(t, c) / c; const float dip = in * (.55f + .45f * (q < .35f ? ease(q / .3f) : 1 - ease((q - .45f) / .35f))); const vec3 h = birdJoint(b.kind, BB_HEAD), n = birdJoint(b.kind, BB_NECK1); const vec3 tip = birdBill(b.kind) - h; const float reach = h.z - tip.x * std::sin(1.05f) + tip.z * std::cos(1.05f) - .012f * L * (probe ? -1.f : 1.f); p.pitch = -.62f * dip; p.sink = .06f * L * dip; p.head = mix(p.head, {(n.x - h.x) + .20f * L, 0, -reach}, dip); hp = -1.05f * dip; p.tail = .18f * dip; if (probe) p.jaw = std::max(p.jaw, .22f * dip * std::sin(t * 9) * std::sin(t * 9)); hy = .5f * std::sin(b.own * 40 + std::floor(t / c) * 2.4f) * dip; }
        else if (b.act == PREEN) { const float s = b.own < .5f ? 1.f : -1.f; p.head = mix(p.head, vec3{-.20f * L, s * .10f * L, -.06f * L + .012f * L * std::sin(t * 17)}, in); hy = s * 2.0f * in; hp = -.55f * in; p.shrug = .12f * in; }
        else if (b.act == SLEEP) { p.head = mix(p.head, {-.15f * L, .02f * L, -.045f * L}, in); hy = 2.4f * in; hp = -.2f * in; crouch = .10f * in; }
        else if (b.act == SING) { p.head = p.head + vec3{0, 0, .03f * L * in}; hp = (.22f + .5f * birdVoice(b.id)) * in; p.tail = -.12f * in; p.shrug = .05f * birdVoice(b.id); }
        else if (b.act == BATHE) { crouch = .16f * in; p.shrug = (.16f + .16f * std::sin(t * 31)) * in; p.roll = .22f * std::sin(t * 13) * in; p.fan = .3f * in; p.head.z -= .05f * L * in; }
        else if (b.act == FLASH) { const float f = std::max(0.f, std::sin(std::min(t, 1.55f) / 1.55f * PI * 2)); if (f > .12f) { p.open = true; p.lift = .62f + .50f * f; p.bend = .80f - .55f * f; p.pitch += .22f * f; } }
        if (const float up2 = UP[b.kind] * (b.act == PECK ? 1 - in : 1); up2 > 0) { const vec3 J = birdJoint(b.kind, BB_BODY), h = birdJoint(b.kind, BB_NECK1) - J; const float c = std::cos(up2), s = std::sin(up2); p.pitch += up2; p.head = p.head + vec3{h.x * c - h.z * s - h.x, 0, h.x * s + h.z * c - h.z}; p.tail += .45f * up2; p.sink -= .16f * up2 * L; p.head.z += .10f * up2 * L; }      // the outline was read from one that crouches
        if (b.state == Bird::PERCH) { const float s = std::sin(clock * 1.7f + b.own * 9); p.curl[0] = p.curl[1] = b.seat.kind == 4 ? 0 : .55f; if (b.kind == BIRD_JAY || b.kind == BIRD_MOCKINGBIRD || b.kind == BIRD_CARDINAL) p.tail += .05f * s; }
        b.headYaw += (hy - b.headYaw) * fast; b.headPitch += (hp - b.headPitch) * std::min(1.f, dt * 18); b.crouch += (crouch - b.crouch) * std::min(1.f, dt * 8); p.headYaw = b.headYaw; p.headPitch = b.headPitch; p.sink += b.crouch * L; if (b.wait >= 0 && b.wait < .15f) p.sink += .06f * L;
        for (int s = 0; s < 2; s++) { const vec3 d = b.foot[s] - b.p, f = birdFoot(b.kind, s); p.foot[s] = vec3{(d.x * a.x + d.y * a.y) / b.size - f.x, (-d.x * a.y + d.y * a.x) / b.size - f.y, d.z / b.size}; if (b.swing[s]) { float q = b.phase + s * .5f; q -= std::floor(q); const float u = clampf((q - .6f) / .4f, 0, 1); p.curl[s] = .9f * std::sin(PI * u); p.footPitch[s] = -.7f * (1 - u) * (1 - u); } else if (b.hop >= 0) { p.curl[s] = .5f; p.footPitch[s] = -.4f; } }
        if (b.v > .02f && !k.hop) { p.roll += .05f * std::sin(b.phase * TAU); p.bodyYaw = .04f * std::sin(b.phase * TAU); } if (b.hop >= 0) p.pitch += .10f * std::cos(PI * std::min(1.f, b.hop)); b.pose = p;
    }
    void fresh() { bird.clear(); group.clear(); live.clear(); now.clear(); ids = 0; g = Rng(5); clock = 0; look = 0; }
    void run(const Moment& q, vec3 e, vec3 f, vec2 v, float dt) {
        gBirdDraws.resize(gBirdsPlaced); now.clear(); if (!on || !ready) { if (!bird.empty() || !live.empty()) fresh(); return; }
        const float jump = std::fabs(q.hour - m.hour); if (int(q.day) != int(m.day) || (jump > .35f && jump < 23.6f)) { m = q; fresh(); } m = q; eye = e; feet = f; vel = v; walker = f.z > -50; clock += dt; work = 0; people.clear(); if (gPeople.ready() && gPeople.level()) for (auto& o : gPeople.all) if (o.on && o.d2 < 45 * 45) people.push_back({o.p.x, o.p.y});
        look -= dt; if (look <= 0) { look = .5f; squares(); std::vector<int> keys; for (auto& G : group) keys.push_back(G.first); std::sort(keys.begin(), keys.end());
            for (int gi : keys) { Group& G = group[gi]; const bool want = G.u < about(G.kind); const float d = length(vec2{G.mid.x - eye.x, G.mid.y - eye.y}); if (want && !G.here && G.left <= 20 && (clock < 1 || d > 55)) { come(gi, G); continue; } if (!G.here) continue; if (!want && G.left > 0) { for (Bird* b : of(gi)) b->leaves = true; G.here = false; G.left = 1e9f; continue; } G.left -= .5f; if (G.left <= 0) move(gi, G, {}, false); } }
        for (size_t i = 0; i < bird.size(); i++) live1(bird[i], dt);
        for (auto& b : bird) {
            const vec3 d = b.p - eye; const float r = length(d); if (r < 150) { if (b.state != Bird::FLY) b.vel = ahead(b.yaw) * b.v; now.push_back({b.id, b.kind, b.p + vec3{0, 0, birdLength(b.kind) * .5f}, b.vel, b.state == Bird::FLY, b.takeoffs, b.male, b.wary || b.alert > .3f}); }
            if (r > 420 * birdLength(b.kind) + 30) { b.shown = false; continue; } const bool was = b.shown; b.before = b.now; hold(b, dt); birdPose(b.kind, b.pose, b.now); if (!was || b.open0 != b.pose.open) b.before = b.now; if (!was) { b.at0 = b.p; b.yaw0 = b.yaw; } b.shown = true;
            BirdDraw o; o.at = b.p; o.at0 = b.at0; o.yaw = b.yaw; o.yaw0 = b.yaw0; o.size = b.size; o.kind = b.kind; o.plum = b.plum; o.open = b.pose.open; o.now = b.now; o.before = b.before; gBirdDraws.push_back(o); b.at0 = b.p; b.yaw0 = b.yaw; b.open0 = b.pose.open; }
    }
} L;
}
void birdShow(int kind, const char* pose, float t, BirdPose& p) {      // one of them as it holds itself in the middle of something, for pictures
    if (birdLength(kind) <= 0) return; Bird b{}; b.kind = kind; b.size = 1; b.own = .3f; b.left = 100; b.t = 50 + t; b.id = -1; auto is = [&](const char* n) { return !strcmp(pose, n); }; if (is("model")) return; for (int s = 0; s < 2; s++) b.foot[s] = birdFoot(kind, s) * vec3{1, 1, 0};
    b.act = is("peck") ? PECK : is("preen") ? PREEN : is("sleep") ? SLEEP : is("sing") ? SING : is("bathe") ? BATHE : is("flash") ? FLASH : STAND; if (is("look")) b.headTo = t; if (is("alert")) b.alert = 1; if (is("flash")) b.t = .4f;
    if (is("walk")) { const float len = K[kind].len * birdLength(kind); b.v = K[kind].pace; b.phase = t; b.act = WALK; for (int s = 0; s < 2; s++) { float q = t + s * .5f; q -= std::floor(q); b.swing[s] = q >= .6f; const float u = (q - .6f) / .4f; b.foot[s].x += (q < .6f ? .3f - q : -.3f + .6f * ease(u)) * len; if (b.swing[s]) b.foot[s].z = std::sin(PI * u) * .06f * birdLength(kind); } }
    if (is("up") || is("mid") || is("down") || is("land") || is("start")) { b.state = Bird::FLY; b.at = {0, 30}; b.s = is("start") ? .3f : is("land") ? 29.7f : 15; b.fly = is("start") ? .22f : 2; b.flare = is("land") ? 1 : 0; b.vel = is("start") ? vec3{2, 0, 2.5f} : is("land") ? vec3{1.4f, 0, -.6f} : vec3{9, 0, .5f}; b.wing = is("down") ? PI : is("mid") ? .55f * PI : t * TAU; b.own = 0; if (K[kind].way) b.fly = .5f * K[kind].on; }
    L.hold(b, 1); p = b.pose;
}
void birdsBuild(const World& w, const Bvh& col) { aloftBuild(w, col); if (birdLength(BIRD_PIGEON) > 0 && !getenv("NOBIRDS")) L.build(w, col), squirrelsBuild(w, col); }
void birdsStep(const Moment& m, vec3 eye, vec3 feet, vec2 vel, float dt) { L.run(m, eye, feet, vel, dt); if (L.on && L.ready) squirrelsStep(m, eye, feet, vel, dt); else squirrelsFresh(); aloftStep(m, eye, dt, L.on); }
void birdsStill() { for (auto& d : gBirdDraws) { d.before = d.now; d.at0 = d.at; d.yaw0 = d.yaw; } aloftStill(); }
bool birdsOn() { return L.on; } void birdsSet(bool on) { L.on = on; } void birdsFresh() { L.fresh(); squirrelsFresh(); } int birdsCount() { return int(L.bird.size()); }
const std::vector<BirdNow>& birdsNow() { return L.now; }
__attribute__((weak)) float birdVoice(int) { return 0; }      // the sound (sound_world.cpp) has the real one
// Pictures from a list: without "birds on" there are none, with it always the same ones. "birds eye" and "birds wait" make them live on from one picture to the next.
static bool gFilm = false; static vec3 gEye, gWho{0, 0, -99}; static vec2 gGo; static Moment gWhen;
void birdsStage(const Moment& m, vec3 eye) { if (gFilm) { birdsStep(m, eye, gWho, gGo, 0); return; } L.fresh(); squirrelsFresh(); for (int f = 0; f < 240; f++) birdsStep(m, eye, {0, 0, -99}, {0, 0}, 1 / 30.f); birdsStill(); aloftStage(m, eye); }
void birdsLine(const std::string& l, const Moment& m, vec3 eye) {
    float x = 0, y = 0, z = 0, u = 0; if (l == "birds on" || l == "birds off") { L.on = l == "birds on"; L.fresh(); gFilm = false; gWho = {0, 0, -99}; gBirdDraws.resize(gBirdsPlaced); squirrelsFresh(); aloftFresh(); aloftRing(0); return; } if (l == "birds leaves") { aloftRing(1); return; } if (l == "birds insects") { aloftRing(2); return; } if (!L.w) return; (void)eye;
    if (sscanf(l.c_str(), "birds eye %f %f %f", &x, &y, &z) == 3) { gEye = {x, y, L.w->groundZ(x, y) + z}; gFilm = true; gWhen = m; L.fresh(); squirrelsFresh(); return; }
    if (sscanf(l.c_str(), "birds walker %f %f %f %f", &x, &y, &z, &u) == 4) { gWho = {x, y, L.w->groundZ(x, y)}; gGo = {z, u}; return; }
    if (sscanf(l.c_str(), "birds wait %f", &x) == 1) { for (float t = 0; t < x - 1e-4f; t += 1 / 60.f) { gWho.x += gGo.x / 60; gWho.y += gGo.y / 60; if (gWho.z > -50) gWho.z = L.w->groundZ(gWho.x, gWho.y); birdsStep(gWhen, gEye, gWho, gGo, 1 / 60.f); } return; }
    if (l == "birds list") { printf("birds: none flew nearer to the eye than %.2f m\n", L.nearest); L.nearest = 1e9f; std::map<int, std::array<int, 3>> n; for (auto& b : L.bird) n[b.kind][size_t(b.state)]++; for (auto& q : n) printf("birds kind %d: %d on the ground, %d perched, %d in the air\n", q.first, q.second[0], q.second[1], q.second[2]); for (auto& b : L.bird) if (length(b.p - gEye) < 60) printf("  %d %d state %d act %d at %.2f %.2f %.2f yaw %.0f\n", b.id, b.kind, int(b.state), int(b.act), b.p.x, b.p.y, b.p.z, b.yaw * 180 / PI); squirrelsList(gEye); fflush(stdout); return; }
}
