// Leaves that come down one by one. How many a tree lets go follows from its calendar (seasons.cpp): the share of its foliage that is gone from one day to the next, spread over the day as the wind asks for it. Each is on its
// way for some ten seconds, in one of three ways that real leaves have: it swings from side to side like a boat, turns over and over about its long axis, or spirals round its stalk. It lands on whatever is there and lies as
// the painted litter does (litter.glsl), until the next gust picks it up again or nobody is near.
#include "stow.h"
#include "cook.h"
#include "tree_walls.h"
#include "aloft.h"
#include "birds.h"
#include "bvh.h"
#include "flora.h"
#include "meter.h"
#include "render.h"
#include "seasons.h"
#include "soar.h"
#include "stb_image.h"
#include <cstring>
#include <unordered_map>
struct AloftArt { using Prog = Renderer::Prog; static Prog build(Renderer& R, const char* v, const char* f) { return R.build(v, f, ""); } static void bind(Renderer& R, int unit, GLuint id, Prog& p, const char* n) { R.bind(unit, GL_TEXTURE_2D, id, p, n); } };      // what it needs of the renderer
namespace {
constexpr float TAU = 2 * PI, NEAR = 46 /* trees this near let go of leaves one may see */, GONE = 54, CELL = 24; constexpr size_t MOST = 600;
struct Quat { float x = 0, y = 0, z = 0, w = 1; };
Quat about(vec3 a, float t) { const float s = std::sin(t * .5f); return {a.x * s, a.y * s, a.z * s, std::cos(t * .5f)}; }
Quat operator*(const Quat& a, const Quat& b) { return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z}; }
struct Flake { vec3 p; float size; Quat q; vec3 p0; float form; Quat q0; vec3 col; float seed; };      // one instance: now, in the last frame, its look
struct Tree1 { vec3 p; float yaw, scale, seed, wide /* half the crown */; int crown, kind; };
struct Leaf {
    vec3 p, v; float fall /* m/s */, phi = 0, rate /* radians a second */, dir /* where it swings to */, turn /* and how fast that wanders */, amp, reach, yaw /* of the blade against that */, tilt = 0, base = 0 /* 0 or half turns: which side is up */, rest, size, seed, floor = -1e9f, look = 0, age = 0, still = 0, gone = 1; int form, way /* 0 swings, 1 tumbles, 2 spirals */; bool wet = false, set = false /* about to touch */, lies = false, drawn = false; vec3 col, q, q0; Quat r, r0;
};
struct Air {
    const World* w = nullptr; const Bvh* col = nullptr; std::vector<std::vector<vec3>> crown; std::vector<Tree1> tree; std::unordered_map<int, std::vector<int>> at; std::vector<Leaf> leaf; std::vector<std::pair<float, int>> near /* leaves a second so far, tree */; float look = 0, owed = 0, clock = 0; Rng g{23}; bool show = true;
    static int key(float x, float y) { return (int(std::floor(y / CELL)) + 512) * 1024 + int(std::floor(x / CELL)) + 512; }
    void build(const World& W, const Bvh& c) {
        w = &W; col = &c; Rng q(31);
        for (size_t k = 0; k < W.protos.size(); k++) {
            const Proto& P = W.protos[k]; if (P.name.rfind("leaf_", 0) != 0 || W.inst[k].empty()) continue; const stow::Open plain(W, k); if (P.lod[0].v.empty()) continue; std::vector<vec3> s; float wide = 0; for (int i = 0; i < 160; i++) { const vec3 p = P.lod[0].v[size_t(q.i(int(P.lod[0].v.size())))].p; s.push_back(p); wide += length(vec2{p.x, p.y}); } wide *= 1.5f / 160;
            for (auto& i : W.inst[k]) if (i.ex[0]) { at[key(i.p.x, i.p.y)].push_back(int(tree.size())); tree.push_back({i.p, i.yaw, i.scale, i.seed, wide * i.scale, int(crown.size()), i.ex[0]}); } crown.push_back(std::move(s));
        }
        if (getenv("BIRDLIST")) fprintf(stderr, "leaves may fall from %zu trees\n", tree.size());
    }
    // how many leaves the trees round here let go in a second on a calm day
    void around(float day, vec3 eye) {
        near.clear(); if (day < 244 || day > 350) return; float sum = 0; const int i0 = int(std::floor(eye.x / CELL)), j0 = int(std::floor(eye.y / CELL));
        for (int j = j0 - 2; j <= j0 + 2; j++) for (int i = i0 - 2; i <= i0 + 2; i++) { auto f = at.find((j + 512) * 1024 + i + 512); if (f == at.end()) continue; for (int k : f->second) {
            const Tree1& t = tree[size_t(k)]; if (length(vec2{t.p.x - eye.x, t.p.y - eye.y}) > NEAR + t.wide || std::fabs(t.p.z - eye.z) > 60) continue; const Foliage a = foliageOn(t.kind, day - 1, t.seed), b = foliageOn(t.kind, day + 1, t.seed);
            const float share = std::max(0.f, a.leaf - b.leaf) * .5f + (.0008f + .004f * smoothstep(262, 290, day)) * b.leaf; if (share <= 0) continue; const float d = std::max(0.f, length(vec2{t.p.x - eye.x, t.p.y - eye.y}) - t.wide) / 15; sum += share * 11000 * t.wide * t.wide / 86400 * (.30f + 2.4f * std::exp(-d * d)) /* far ones are lost to the eye against the crowns: rather more from the trees one stands under */; near.push_back({sum, k}); } }      // some eleven thousand leaves to every square metre of the square over its half width; single ones let go before their time, from September on
    }
    vec3 wind(vec3 p) const {      // near the ground and between the houses there is less of it, and it is never even
        const WeatherNow& n = weatherNow(); const float t = clock, W = n.wind, k = W * (.38f + .62f * clampf((p.z - w->terrain.at(p.x, p.y)) / 14, 0, 1)); const float a = std::sin(p.x * .37f + t * .9f + 1.3f * std::sin(p.y * .23f + t * .31f)), b = std::sin(p.y * .41f - t * .8f + 1.7f * std::sin(p.x * .19f - t * .37f)), c = std::sin(p.x * .29f - p.y * .33f + t * 1.1f + p.z * .5f);
        return {std::cos(n.blow) * k * (1 + .35f * a) - std::sin(n.blow) * k * .35f * b + .10f * b, std::sin(n.blow) * k * (1 + .35f * a) + std::cos(n.blow) * k * .35f * b + .10f * a, k * .24f * c};
    }
    void let(float day) {
        const float u = g.f() * near.back().first; const int k = std::lower_bound(near.begin(), near.end(), std::pair<float, int>{u, -1})->second; const Tree1& t = tree[size_t(k)]; const auto& c = crown[size_t(t.crown)]; const vec3 s = c[size_t(g.i(int(c.size())))] * t.scale; const float cs = std::cos(t.yaw), sn = std::sin(t.yaw); Leaf l;
        const vec4* K = &leafTable()[size_t(t.kind) * 5]; auto srgb = [](const vec4& v) { return vec3{v.x, v.y, v.z}; }; const Foliage f = foliageOn(t.kind, day, t.seed); const float tw = g.f(); l.col = g.f() < .22f + .5f * (1 - f.turned) ? srgb(K[1]) : mix(srgb(K[2]), srgb(K[3]), tw); l.col = mix(l.col, vec3{.235f, .115f, .045f}, .35f * tw * tw) * g.range(.42f, .88f);      // of all that hang there the ones that have turned let go
        const int sprout = int(K[0].w + .5f); l.form = sprout == 0 ? 0 : sprout == 2 ? 2 : 1; l.size = (l.form == 0 ? .049f : l.form == 1 ? .040f : .026f) * g.range(.72f, 1.22f); l.p = t.p + vec3{s.x * cs - s.y * sn, s.x * sn + s.y * cs, s.z}; l.seed = g.f(); l.rest = g.range(-.16f, .16f); l.gone = 0; start(l); l.phi = g.f() * TAU; leaf.push_back(l);
    }
    void start(Leaf& l) {
        const float u = g.f(), gust = smoothstep(3.5f, 9, weatherNow().wind); l.way = u < .50f - .3f * gust ? 0 : u < .80f || l.form == 2 ? 1 : 2; l.fall = (l.way == 1 ? g.range(.75f, 1.1f) : g.range(.95f, 1.5f)) * (1 + .3f * std::min(1.f, weatherNow().rain)); l.dir = g.f() * TAU; l.set = l.lies = false; l.still = 0; l.look = 0; l.base = std::round(l.tilt / PI) * PI; l.phi = 0;
        if (l.way == 0) { l.rate = g.range(4.2f, 7.f); l.amp = g.range(.55f, 1.0f); l.reach = g.range(.09f, .22f); l.turn = g.range(-.9f, .9f); l.yaw = g.f() * TAU; } else if (l.way == 1) { l.rate = g.range(11, 22) * (g.f() < .5f ? -1 : 1); l.amp = 0; l.reach = 0; l.turn = g.range(-1.2f, 1.2f); l.yaw = PI / 2; } else { l.rate = 0; l.amp = g.range(.45f, .8f); l.reach = g.range(.05f, .12f); l.turn = g.range(6, 11) * (g.f() < .5f ? -1 : 1); l.yaw = g.f() < .5f ? 0 : PI; }
    }
    void place(Leaf& l) {
        const float s = std::sin(l.phi), in = std::min(1.f, l.age * 1.5f); vec3 o{0, 0, 0}; const vec3 d{std::cos(l.dir), std::sin(l.dir), 0}; if (l.way == 0) o = d * (l.reach * s * in) + vec3{0, 0, l.reach * .45f * s * s * in}; else if (l.way == 2) o = d * (l.reach * in);
        l.q = l.p + o; l.r = about({-d.y, d.x, 0}, -l.tilt) * about({0, 0, 1}, l.dir + l.yaw);
    }
    void step(Leaf& l, float dt) {
        l.age += dt; l.gone = std::min(1.f, l.gone + dt * 4); const vec3 blow = wind(l.p); const float W = length(vec2{blow.x, blow.y});
        if (l.lies) {
            l.still += dt; l.tilt += (l.base + l.rest - l.tilt) * (1 - std::exp(-12 * dt)); const float hold = 1.9f + 2.2f * l.seed; if (W > hold && !l.wet && g.f() < dt * .30f * (W - hold)) { place(l); const vec3 q = l.q; const float tilt = l.tilt; start(l); l.p = q + vec3{0, 0, .004f}; l.tilt = tilt; l.base = std::round(tilt / PI) * PI; if (l.way == 2) l.p = l.p - vec3{std::cos(l.dir), std::sin(l.dir), 0} * l.reach; l.v = {blow.x * .4f, blow.y * .4f, g.range(.5f, 1.3f)}; }
            else { place(l); return; }
        }
        const float a = 1 - std::exp(-dt * 4.5f); l.v.x += (blow.x - l.v.x) * a; l.v.y += (blow.y - l.v.y) * a; l.v.z += (blow.z - l.fall * (l.way == 0 ? .72f + .56f * std::cos(l.phi) * std::cos(l.phi) : 1.f) - l.v.z) * a;
        if ((l.look -= dt) <= 0) {      // what is under it and before it
            l.look = .22f; Bvh::Hit h; l.floor = col->trace(l.p + vec3{0, 0, .25f}, {0, 0, -1}, 5, h) ? l.p.z + .25f - h.t : -1e9f; if (l.floor > -1e8f) l.wet = h.id == M_WATER || h.id == M_FWATER; const float v = length(l.v); if (v > .05f && col->trace(l.p, l.v * (1 / v), v * .24f + .06f, h) && std::fabs(h.n.z) < .6f) { const float n = l.v.x * h.n.x + l.v.y * h.n.y; l.v = l.v - vec3{h.n.x, h.n.y, 0} * (1.15f * n); l.p = l.p + vec3{h.n.x, h.n.y, 0} * (n < 0 ? .01f : -.01f); }
        }
        l.p = l.p + l.v * dt; if (l.floor > -1e8f && l.p.z < l.floor + .2f && !l.set && l.v.z < 0) { l.set = true; l.base = std::round((l.way == 1 ? l.tilt : l.base) / PI) * PI; }
        if (l.set) { l.tilt += (l.base + l.rest - l.tilt) * (1 - std::exp(-9 * dt)); l.v.x *= std::exp(-3 * dt); l.v.y *= std::exp(-3 * dt); }
        else { l.dir += l.turn * dt; l.phi += l.rate * dt; const float to = l.way == 0 ? l.base + l.amp * std::sin(l.phi) : l.way == 1 ? l.tilt + l.rate * dt : l.base + l.amp; l.tilt = l.way == 1 ? to : l.tilt + (to - l.tilt) * std::min(1.f, dt * 14); }
        place(l); const float lift = l.wet ? .004f : .006f + .05f * l.size; if (l.floor > -1e8f && l.q.z < l.floor + lift) { l.p.z += l.floor + lift - l.q.z; l.lies = true; l.set = true; l.v = {0, 0, 0}; place(l); }
    }
    void run(const Moment& m, vec3 eye, float dt) {
        if (!w || !col) return; clock += dt; for (auto& l : leaf) { l.q0 = l.q; l.r0 = l.r; } if ((look -= dt) <= 0) { look = .5f; around(m.day, eye); }
        if (!near.empty()) { const WeatherNow& n = weatherNow(); const float hour = .15f + 2.4f * smoothstep(6, 9, m.hour) * (1 - .75f * smoothstep(15, 20, m.hour)); /* most let go in the morning, when the night's frost thaws */ owed += dt * near.back().first * hour * (.22f + .135f * n.wind * n.wind) * (1 + .06f * std::min(20.f, n.rain)); while (owed > 0 && leaf.size() < MOST) { owed += std::log(std::max(1e-6f, g.f())); let(m.day); leaf.back().q0 = {0, 0, -1e9f}; } owed = std::min(owed, 1.f); }
        for (size_t k = 0; k < leaf.size();) {
            Leaf& l = leaf[k]; step(l, dt); if (l.q0.z < -1e8f) { l.q0 = l.q; l.r0 = l.r; } const float d = length(vec2{l.p.x - eye.x, l.p.y - eye.y}); if (d > GONE || l.age > 400 || l.p.z < eye.z - 60 || (l.lies && d > 26 && l.still > 4) || (m.day < 244)) { leaf[k] = leaf.back(); leaf.pop_back(); } else k++; }
        size_t down = 0, far = 0; float most = 0; for (size_t k = 0; k < leaf.size(); k++) if (leaf[k].lies) { down++; const float d = length(leaf[k].p - eye); if (d > most) most = d, far = k; } if (down > 260) { leaf[far] = leaf.back(); leaf.pop_back(); }
    }
} A;
// Bees and butterflies at the beds (flora.cpp), from May to September, by day, when it is dry and not too windy; nobody sees them farther than some six metres, so there are none farther away. A bee goes from flower to flower and
// crawls about on each; a butterfly wanders over the bed, settles, opens and shuts its wings and is off when somebody comes close.
enum { BOMBUS = 4, HONEY, CARPENTER, WHITE = 8, MONARCH, TIGER, ADMIRAL, LADY };
struct Bug {
    int kind = BOMBUS; vec3 p, v, up{0, 0, 1}, goal, q, q0; Quat r, r0; float size, yaw = 0, roll = 0, pitch = 0, t = 0 /* seconds left of what it does */, phase = 0, glide = 0, wing = 0, wing0 = 0, seed = 0, stay = 40; int over = 0 /* places it still flies to before it settles */; bool sits = false, off = false; bool bee() const { return kind < WHITE; }
};
struct Beds {
    struct Bloom { vec3 p, n; float id; }; struct Sort { std::string name; float bee, fly; std::vector<Bloom> spot; void ark(Ark& a) { a(name, bee, fly, spot); } }; struct Plant1 { Inst i; int sort; }; struct Here { float sum; int plant; float share, scale; };
    std::vector<Sort> sort; std::vector<Plant1> plant; std::unordered_map<int, std::vector<int>> at; std::vector<Here> near; std::vector<Bug> bug; float look = 0, act = 0, sum = 0, clock = 0; vec3 eye0; Rng g{77};
    static int key(float x, float y) { return (int(std::floor(y / 6)) + 2048) * 8192 + int(std::floor(x / 6)) + 2048; }
    void build(const World& W) {
        static const struct { const char* n; float bee, fly; } LIKES[] = {{"azalea_white", .5f, .1f}, {"salvia", 1, .7f}, {"phlox", .5f, 1}, {"anemone", .8f, .3f}, {"aster", 1.2f, 1.2f}, {"coneflower", 1.2f, 1.3f}, {"rudbeckia", .9f, .8f}, {"sedum", 1.3f, 1}, {"joepye", 1.5f, 2}, {"shrubrose", .5f, .1f}, {"rose", .4f, .1f}, {"hibiscus", .8f, .2f}, {"paniculata", 1, .4f}, {"oakleaf", .8f, .3f}, {"hydrangea", .15f, .05f}, {"lilyspike", .8f, .3f}, {"petunia", .15f, .12f}, {"impatiens", .06f, .05f}, {"geranium", .08f, .08f}};
        Rng q(5); for (size_t k = 0; k < W.protos.size(); k++) {
            const Proto& P = W.protos[k]; if (P.name.rfind("flora_", 0) != 0 || W.inst[k].empty()) continue; Sort s; s.name = P.name; s.bee = -1; for (auto& l : LIKES) if (s.bee < 0 && P.name.rfind(l.n, 6) == 6) s.bee = l.bee, s.fly = l.fly; if (s.bee < 0) continue; const stow::Open plain(W, k); float top = 0; for (auto& v : P.lod[0].v) top = std::max(top, v.p.z);
            int seen = 0; for (auto& v : P.lod[0].v) { if (v.v <= .5f || v.p.z < top * .5f) continue; const vec3 n = unpackN(v.n); if (n.z < .4f) continue; seen++; const Bloom b{v.p, n, v.ex[0] / 255.f}; if (s.spot.size() < 90) s.spot.push_back(b); else { const int j = q.i(seen); if (j < 90) s.spot[size_t(j)] = b; } } if (s.spot.empty()) continue;
            for (auto& i : W.inst[k]) { at[key(i.p.x, i.p.y)].push_back(int(plant.size())); plant.push_back({i, int(sort.size())}); } sort.push_back(std::move(s));
        }
        if (const char* e = getenv("BIRDLIST"); e && *e == '2') { std::vector<std::pair<float, vec3>> v; for (auto& a : at) { std::pair<float, vec3> s{0, {}}; for (int k : a.second) s.first += sort[size_t(plant[size_t(k)].sort)].bee, s.second = plant[size_t(k)].i.p; v.push_back(s); } std::sort(v.begin(), v.end(), [](auto& a, auto& b) { return a.first > b.first; }); fprintf(stderr, "beds: %zu plants bees like\n", plant.size()); for (size_t k = 0; k < std::min<size_t>(60, v.size()); k++) { int n = plant[size_t(at[key(v[k].second.x, v[k].second.y)][0])].sort; fprintf(stderr, "  bed %.1f at %.1f %.1f %.1f, %s\n", v[k].first, v[k].second.x, v[k].second.y, v[k].second.z, sort[size_t(n)].name.c_str()); } }
    }
    void around(const Moment& m, vec3 eye) {
        const WeatherNow& n = weatherNow(); static const float SKY[W_COUNT] = {1, .95f, 1, .8f, .45f}; const float day = m.day; near.clear(); sum = 0; act = day < 121 || day > 275 ? 0 : SKY[m.weather] * smoothstep(7.2f, 9.5f, m.hour) * (1 - smoothstep(17.6f, 19.3f, m.hour)) * (n.rain < .05f ? 1 : 0) * smoothstep(.55f, .25f, n.wet) * smoothstep(9, 5, n.wind); if (act <= 0) return;
        const int i0 = int(std::floor(eye.x / 6)), j0 = int(std::floor(eye.y / 6)); for (int j = j0 - 1; j <= j0 + 1; j++) for (int i = i0 - 1; i <= i0 + 1; i++) { auto f = at.find((j + 2048) * 8192 + i + 2048); if (f == at.end()) continue; for (int k : f->second) {
            Inst c = plant[size_t(k)].i; if (length(c.p - eye) > 6.5f) continue; const Sort& s = sort[size_t(plant[size_t(k)].sort)]; if (!floraOn(s.name, day, c) || c.ex[3] < 25) continue; sum += s.bee * c.ex[3] / 255.f; near.push_back({sum, k, c.ex[3] / 255.f, c.scale}); } }
    }
    bool pick(vec3 from, bool close, vec3& out, vec3* up = nullptr) {      // an open flower, of five the one that is highest and best seen; close: rather one by
        int good = 0; float best = 0; for (int t = 0; t < 24 && !near.empty(); t++) {
            const float u = g.f() * sum; const Here& h = *std::lower_bound(near.begin(), near.end(), u, [](const Here& a, float b) { return a.sum < b; }); const Plant1& P = plant[size_t(h.plant)]; const Sort& s = sort[size_t(P.sort)]; const Bloom& b = s.spot[size_t(g.i(int(s.spot.size())))]; if (b.id >= h.share * .97f) continue;
            const float w = h.scale * (1 + P.i.hw), c = std::cos(P.i.yaw), e = std::sin(P.i.yaw), x = b.p.x * w, y = b.p.y * w; const vec3 q = P.i.p + vec3{x * c - y * e, x * e + y * c, b.p.z * h.scale * (1 + upBy(P.i))}; if (close && length(q - from) > .5f + .1f * t) continue; const vec3 n{b.n.x * c - b.n.y * e, b.n.x * e + b.n.y * c, b.n.z}; const float s2 = q.z + .30f * dot(n, normalize(eye0 - q)) - .05f * length(eye0 - q); if (!good || s2 > best) { best = s2; out = q; if (up) *up = n; } if (++good == 5) break; }
        return good > 0;
    }
    void come(const Moment& m, bool bee, vec3 eye) {
        Bug b; b.seed = g.f(); vec3 f; if (!pick(eye, false, f, &b.up)) return; const float d = m.day;
        if (bee) { const float u = g.f(); b.kind = u < .55f ? BOMBUS : u < .88f ? HONEY : CARPENTER; b.size = (b.kind == BOMBUS ? .0074f : b.kind == HONEY ? .0064f : .0105f) * g.range(.88f, 1.12f); b.p = b.goal = f; b.sits = true; b.t = g.range(1, 5); b.stay = g.range(30, 120); }
        else { const float W[5] = {4, .1f + 2.6f * smoothstep(190, 250, d), .9f * smoothstep(135, 160, d) * (1 - smoothstep(235, 262, d)), .8f, .4f + smoothstep(215, 250, d)}, S[5] = {.0245f, .0480f, .0520f, .0285f, .0300f}; float u = g.f() * (W[0] + W[1] + W[2] + W[3] + W[4]); int k = 0; while (k < 4 && (u -= W[k]) > 0) k++;
            b.kind = WHITE + k; b.size = S[k] * g.range(.9f, 1.08f); const float a = g.f() * TAU; b.p = eye + vec3{std::cos(a) * 8, std::sin(a) * 8, g.range(.5f, 1.8f)}; b.goal = f + vec3{0, 0, g.range(.3f, 1)}; b.over = g.i(4); b.stay = g.range(25, 80); }
        b.yaw = g.f() * TAU; b.q0 = {0, 0, -1e9f}; bug.push_back(b);
    }
    void step(Bug& b, vec3 eye, vec3 eyeV, float dt) {
        b.stay -= dt; if ((b.stay < 0 || act <= 0) && !b.off) { b.off = true; b.sits = false; const float a = g.f() * TAU; b.goal = b.p + vec3{std::cos(a) * 14, std::sin(a) * 14, 5}; }
        const float beat = b.kind == WHITE ? 11 : b.kind == MONARCH ? 6.5f : b.kind == TIGER ? 6 : 10;
        if (b.sits) {
            b.t -= dt; b.v = {0, 0, 0}; if (b.bee()) { const float c = clock * 1.3f + b.seed * 40; b.yaw += dt * 1.6f * std::sin(c) * (std::sin(c * .43f) > 0 ? 1.f : 0.f); b.wing = 0; b.pitch = -.15f + .20f * std::sin(c * .7f); b.roll = 0; }
            else { const float c = std::sin(clock * (.9f + b.seed) + b.seed * 30), o = b.kind == WHITE ? 1.42f - 1.0f * smoothstep(.55f, .95f, c) : b.kind == MONARCH || b.kind == TIGER ? .85f + .55f * c : .22f + 1.1f * smoothstep(.2f, .9f, c); b.wing += (o - b.wing) * (1 - std::exp(-6 * dt)); b.pitch = .18f; b.roll = 0; if (length(b.p - eye) < 1.1f && length(eyeV) > .5f) b.t = 0; }
            if (b.t <= 0) { b.sits = false; if (!pick(b.p, b.bee() && g.f() < .85f, b.goal, &b.up)) b.goal = b.p; b.phase = 0; b.over = b.bee() ? 0 : 1 + g.i(4); if (b.over) b.goal.z += g.range(.3f, 1.1f); }
        } else {
            vec3 to = b.goal - b.p; const float d = length(to); const float fast = b.bee() ? std::min(b.off ? 3.f : 1.5f, .10f + d * 3) : b.over || b.off ? 1.9f : std::min(1.7f, .12f + d * 2.6f); vec3 want = to * (fast / std::max(d, 1e-3f)); const float c = clock + b.seed * 50, mess = b.bee() ? .22f * std::min(1.f, d * 3) : .95f * std::min(1.f, d * 2.2f);
            want = want + vec3{std::sin(c * 5.1f + 1.7f * std::sin(c * 2.3f)), std::sin(c * 4.3f + 2.1f * std::sin(c * 1.9f) + 2), .8f * std::sin(c * 6.1f + 1.9f * std::sin(c * 2.9f) + 4)} * mess; const WeatherNow& n = weatherNow(); if (d > .3f) want = want + vec3{std::cos(n.blow), std::sin(n.blow), 0} * (.10f * n.wind);
            const vec3 v0 = b.v; const float a = 1 - std::exp(-dt * (b.bee() ? 9 : 6)); b.v = b.v + (want - b.v) * a; b.p = b.p + b.v * dt; if (length(vec2{b.v.x, b.v.y}) > .06f) { const float y = std::atan2(b.v.y, b.v.x), e = std::remainder(y - b.yaw, TAU); b.yaw += e * (1 - std::exp(-dt * 8)); b.roll += (clampf(e * 1.4f, -.7f, .7f) - b.roll) * (1 - std::exp(-dt * 8)); } (void)v0;
            if (b.bee()) { b.wing = 1; b.pitch = .30f - .15f * std::min(1.f, length(b.v)); }
            else { b.glide -= dt; if (b.glide < -g.range(.4f, 3)) b.glide = (b.kind == MONARCH || b.kind == TIGER) && b.over ? g.range(.2f, .9f) : 0; if (b.glide > 0) b.wing += (.42f - b.wing) * (1 - std::exp(-dt * 14)); else { b.phase += TAU * beat * dt; b.wing = .50f + .98f * std::sin(b.phase); } b.pitch = .25f; b.p.z += std::cos(b.phase) * (b.glide > 0 ? 0.f : .18f) * dt * -1; }
            if (d < (b.over || b.off ? .25f : b.bee() ? .012f : .02f)) { if (b.over > 0) { if (--b.over || !pick(b.p, false, b.goal, &b.up)) b.goal = b.p + vec3{g.range(-1.6f, 1.6f), g.range(-1.6f, 1.6f), clampf(eye.z - .3f - b.p.z, -.5f, .5f) + g.range(-.4f, .4f)}; } else if (!b.off) { b.sits = true; b.p = b.goal; b.t = b.bee() ? g.range(.8f, 5) : g.range(4, 14); } }
        }
        b.q = b.p + (b.sits ? b.up * (b.size * (b.bee() ? .42f : .20f) + .0045f) : vec3{0, 0, 0}); if (!b.bee() && !b.sits && b.glide <= 0) b.q.z -= b.size * .22f * std::sin(b.phase);      // the body goes up as the wings go down
        b.r = about({0, 0, 1}, b.yaw) * about({0, 1, 0}, -b.pitch) * about({1, 0, 0}, -b.roll); if (b.sits && b.bee()) { const vec3 ax{-b.up.y, b.up.x, 0}; const float s = length(ax); if (s > .01f) b.r = about(ax * (1 / s), std::atan2(s, b.up.z)) * b.r; }      // it stands on the flower as that leans
    }
    void run(const Moment& m, vec3 eye, float dt) {
        clock += dt; for (auto& b : bug) { b.q0 = b.q; b.r0 = b.r; b.wing0 = b.wing; } if ((look -= dt) <= 0) { look = .5f; around(m, eye); } if (clock < .1f) eye0 = eye; if (bug.empty() && near.empty()) { eye0 = eye; return; }
        int bees = 0, flies = 0; for (auto& b : bug) (b.bee() ? bees : flies)++; if (bees < std::min(7, int(sum * act * .15f + .6f)) && g.f() < dt * 1.5f) come(m, true, eye); if (flies < 3 && g.f() < dt * std::min(.05f, .0016f * sum) * act) come(m, false, eye);
        const vec3 ev = dt > 0 ? (eye - eye0) * (1 / dt) : vec3{0, 0, 0}; eye0 = eye; for (size_t k = 0; k < bug.size();) { Bug& b = bug[k]; step(b, eye, ev, dt); if (b.q0.z < -1e8f) { b.q0 = b.q; b.r0 = b.r; b.wing0 = b.wing; } if (length(b.p - eye) > (b.bee() ? 7.5f : 10.5f)) { bug[k] = bug.back(); bug.pop_back(); } else k++; }
    }
} F;
struct { AloftArt::Prog p; GLuint vao = 0, row = 0, wings = 0; int first[4] = {0}; bool on = false; } G;      // first: corner of the leaf, the bee, the butterfly, and the end
}
void aloftBuild(const World& w, const Bvh& col) { if (!getenv("NOLEAVES")) A.build(w, col); if (!getenv("NOBIRDS")) F.build(w); soarBuild(w, col); }
static int gRing = 0; void aloftRing(int what) { gRing = what; }
void aloftStep(const Moment& m, vec3 eye, float dt, bool alive) { if (gRing) return; A.run(m, eye, dt); if (alive) F.run(m, eye, dt); else F.bug.clear(); soarStep(m, eye, dt, alive); }
void aloftStill() { for (auto& l : A.leaf) { l.q0 = l.q; l.r0 = l.r; } for (auto& b : F.bug) { b.q0 = b.q; b.r0 = b.r; b.wing0 = b.wing; } soarStill(); }
void aloftFresh() { soarFresh(); F.bug.clear(); F.near.clear(); F.look = F.act = F.sum = F.clock = 0; F.g = Rng(77); A.leaf.clear(); A.near.clear(); A.look = A.owed = A.clock = 0; A.g = Rng(23); }
void aloftStage(const Moment& m, vec3 eye) { aloftFresh(); if (gRing == 2) { for (int k = 0; k < 40; k++) { Bug b; static const int K[8] = {BOMBUS, HONEY, CARPENTER, WHITE, MONARCH, TIGER, ADMIRAL, LADY}; b.kind = K[k % 8]; b.size = k % 8 < 3 ? .009f : .045f; const float a = float(k) * TAU / 40, r = b.bee() ? .24f : .42f; b.q = b.q0 = b.p = eye + vec3{std::cos(a) * r, std::sin(a) * r, b.bee() ? -.017f : -.05f}; b.yaw = a + (k / 8) * 1.1f; b.wing = b.wing0 = b.bee() ? float(k / 8 % 2) : .2f + .3f * float(k / 8); b.sits = !b.bee(); b.seed = .3f; b.r = b.r0 = about({0, 0, 1}, b.yaw) * about({0, 1, 0}, -.3f); F.bug.push_back(b); } return; } if (gRing && !A.tree.empty()) { for (int k = 0; k < 60; k++) { A.near = {{1, int(size_t(k) * 577 % A.tree.size())}}; A.let(m.day); Leaf& l = A.leaf.back(); const float a = float(k / 3) * TAU / 20; l.p = eye + vec3{std::cos(a), std::sin(a), .30f * float(k % 3 - 1)}; l.age = 1; l.gone = 1; l.tilt = float(k % 5 - 2) * .6f; l.reach = 0; A.place(l); } aloftStill(); return; } for (int f = 0; f < 900; f++) A.run(m, eye, 1 / 30.f), F.run(m, eye, 1 / 30.f), soarStep(m, eye, 1 / 30.f, true); aloftStill(); if (getenv("BIRDLIST")) { if (F.sum > 0) fprintf(stderr, "beds: %zu plants in flower within reach, worth %.1f, share of the insects about %.2f\n", F.near.size(), F.sum, F.act); for (auto& b : F.bug) fprintf(stderr, "  %s %d: %.2f %.2f %.2f, %s\n", b.bee() ? "bee" : "butterfly", b.kind, b.q.x - eye.x, b.q.y - eye.y, b.q.z - eye.z, b.sits ? "on a flower" : "flying"); int up = 0; for (auto& l : A.leaf) up += !l.lies; fprintf(stderr, "leaves: %d in the air, %zu on the ground, %.2f a second in calm air\n", up, A.leaf.size() - size_t(up), A.near.empty() ? 0.f : A.near.back().first); if (*getenv("BIRDLIST") == '2') for (auto& l : A.leaf) if (!l.lies) fprintf(stderr, "  %.2f %.2f %.2f over %.2f, way %d, %.2f %.2f %.2f m/s, %.1f s\n", l.q.x - eye.x, l.q.y - eye.y, l.q.z - eye.z, l.q.z - l.floor, l.way, l.v.x, l.v.y, l.v.z, l.age); } }
void aloftShow(bool on) { A.show = on; } int aloftCount() { return int(A.leaf.size()); }
// ---- drawing ---------------------------------------------------------------------
void aloftLoad(Renderer& R) {
    soarLoad(R); G.p = AloftArt::build(R, "aloft.vert", "aloft.frag"); std::vector<vec3> v; auto sheet = [&](int nx, int ny, float part) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) for (int k : {0, 1, 3, 0, 3, 2}) v.push_back({float(i + (k & 1)) / nx, float(j + (k >> 1)) / ny, part}); };
    sheet(7, 4, 0); G.first[1] = int(v.size()); for (int k = 1; k < 4; k++) sheet(8, 6, float(k)); for (int k = 4; k < 8; k++) sheet(1, 1, float(k)); G.first[2] = int(v.size()); sheet(6, 9, 1); sheet(4, 1, 4); sheet(4, 1, 5); G.first[3] = int(v.size());      // the blade of a leaf, bent in the shader; head, breast, abdomen and four wings; body and two wings
    glGenVertexArrays(1, &G.vao); glBindVertexArray(G.vao); GLuint b[2]; glGenBuffers(2, b); G.row = b[1]; glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(vec3)), v.data(), GL_STATIC_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, 0, sizeof(vec3), (void*)0);
    for (GLuint k = 1; k < 6; k++) { glEnableVertexAttribArray(k); glVertexAttribDivisor(k, 1); } glBindVertexArray(0); static_assert(sizeof(Flake) == 80, "attributes of aloft.vert"); G.on = G.p.id != 0;
    int w = 0, h = 0, c = 0; std::vector<uint8_t> file; uint8_t* px = readFile(assetPath("assets/birds/wings.png"), file) && !file.empty() ? stbi_load_from_memory(file.data(), int(file.size()), &w, &h, &c, 4) : nullptr; if (!px) { fprintf(stderr, "no wings\n"); w = h = 1; }
    static const uint8_t grey[4] = {128, 128, 128, 255}; glGenTextures(1, &G.wings); glBindTexture(GL_TEXTURE_2D, G.wings); glTexImage2D(GL_TEXTURE_2D, 0, GL_SRGB8_ALPHA8, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, px ? px : grey); glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAX_LEVEL, 4); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); if (px) stbi_image_free(px);
}
void aloftSee(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (A.show) soarSee(R, cam, pl); if (!G.on || !A.show || (A.leaf.empty() && F.bug.empty())) return; static std::vector<Flake> rows; rows.clear(); const float k = float(R.H) / (2 * std::tan(cam.fov * PI / 360)); auto seen = [&](vec3 p, float size) { for (int q = 0; q < 6; q++) if (pl[q].x * p.x + pl[q].y * p.y + pl[q].z * p.z + pl[q].w < -.1f * length(vec3{pl[q].x, pl[q].y, pl[q].z})) return false; return size * k > .55f * length(p - cam.p); };
    for (auto& l : A.leaf) if (seen(l.q, l.size)) rows.push_back({l.q, l.size * l.gone * smoothstep(GONE, NEAR, length(l.q - cam.p)), l.r, l.q0, float(l.form), l.r0, l.col, l.seed}); size_t to[4] = {0, rows.size(), 0, 0};
    for (int s = 0; s < 2; s++) { for (auto& b : F.bug) if (b.bee() == !s && seen(b.q, b.size)) rows.push_back({b.q, b.size, b.r, b.q0, float(b.kind), b.r0, {b.wing, b.wing0, b.glide > 0 || b.sits ? 0.f : 1.f}, b.seed}); to[2 + s] = rows.size(); }
    if (rows.empty()) return; AnimalWatch watch; glUseProgram(G.p.id); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * sizeof(Flake)), rows.data(), GL_STREAM_DRAW); AloftArt::bind(R, 0, G.wings, G.p, "uWings"); glDisable(GL_CULL_FACE);
    for (int s = 0; s < 3; s++) { const size_t n = to[s + 1] - to[s]; if (!n) continue; for (int q = 0; q < 5; q++) glVertexAttribPointer(GLuint(1 + q), 4, GL_FLOAT, 0, sizeof(Flake), (void*)(to[s] * sizeof(Flake) + size_t(q) * 16)); glDrawArraysInstanced(GL_TRIANGLES, G.first[s], G.first[s + 1] - G.first[s], GLsizei(n)); const int t = (G.first[s + 1] - G.first[s]) / 3 * int(n); gMeter.draws++; gMeter.tris += t; R.stats[1]++; R.stats[2] += t; }
    glEnable(GL_CULL_FACE); glBindVertexArray(0);
}
void aloftArk(Ark& a, const World& w, const Bvh& col) {
    uint32_t n = uint32_t(A.crown.size()); a(n); if (!a.out) A.crown.resize(n); for (auto& c : A.crown) a.rounded(c, a.tier > 2 ? 0 : 64); a.rounded(A.tree, a.tier > 2 ? 0 : 256, 7); a(F.sort, F.plant); if (a.out) return;
    A.w = &w; A.col = &col; for (size_t k = 0; k < A.tree.size(); k++) A.at[A.key(A.tree[k].p.x, A.tree[k].p.y)].push_back(int(k)); for (size_t k = 0; k < F.plant.size(); k++) F.at[F.key(F.plant[k].i.p.x, F.plant[k].i.p.y)].push_back(int(k));
}
