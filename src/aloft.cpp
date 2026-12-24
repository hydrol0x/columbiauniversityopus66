// Leaves that come down one by one. How many a tree lets go follows from its calendar (seasons.cpp): the share of its foliage that is gone from one day to the next, spread over the day as the wind asks for it. Each is on its
// way for some ten seconds, in one of three ways that real leaves have: it swings from side to side like a boat, turns over and over about its long axis, or spirals round its stalk. It lands on whatever is there and lies as
// the painted litter does (litter.glsl), until the next gust picks it up again or nobody is near.
#include "aloft.h"
#include "bvh.h"
#include "meter.h"
#include "render.h"
#include "seasons.h"
#include <cstring>
#include <unordered_map>
struct AloftArt { using Prog = Renderer::Prog; static Prog build(Renderer& R, const char* v, const char* f) { return R.build(v, f, ""); } };      // what it needs of the renderer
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
            const Proto& P = W.protos[k]; if (P.name.rfind("leaf_", 0) != 0 || W.inst[k].empty() || P.lod[0].v.empty()) continue; std::vector<vec3> s; float wide = 0; for (int i = 0; i < 160; i++) { const vec3 p = P.lod[0].v[size_t(q.i(int(P.lod[0].v.size())))].p; s.push_back(p); wide += length(vec2{p.x, p.y}); } wide *= 1.5f / 160;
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
struct { AloftArt::Prog p; GLuint vao = 0, row = 0; int n[1] = {0}; bool on = false; } G;
}
void aloftBuild(const World& w, const Bvh& col) { if (!getenv("NOLEAVES")) A.build(w, col); }
static bool gRing = false; void aloftRing(bool on) { gRing = on; }
void aloftStep(const Moment& m, vec3 eye, float dt) { if (!gRing) A.run(m, eye, dt); }
void aloftStill() { for (auto& l : A.leaf) { l.q0 = l.q; l.r0 = l.r; } }
void aloftFresh() { A.leaf.clear(); A.near.clear(); A.look = A.owed = A.clock = 0; A.g = Rng(23); }
void aloftStage(const Moment& m, vec3 eye) { aloftFresh(); if (gRing && !A.tree.empty()) { for (int k = 0; k < 60; k++) { A.near = {{1, int(size_t(k) * 577 % A.tree.size())}}; A.let(m.day); Leaf& l = A.leaf.back(); const float a = float(k / 3) * TAU / 20; l.p = eye + vec3{std::cos(a), std::sin(a), .30f * float(k % 3 - 1)}; l.age = 1; l.gone = 1; l.tilt = float(k % 5 - 2) * .6f; l.reach = 0; A.place(l); } aloftStill(); return; } for (int f = 0; f < 900; f++) A.run(m, eye, 1 / 30.f); aloftStill(); if (getenv("BIRDLIST")) { int up = 0; for (auto& l : A.leaf) up += !l.lies; fprintf(stderr, "leaves: %d in the air, %zu on the ground, %.2f a second in calm air\n", up, A.leaf.size() - size_t(up), A.near.empty() ? 0.f : A.near.back().first); if (*getenv("BIRDLIST") == '2') for (auto& l : A.leaf) if (!l.lies) fprintf(stderr, "  %.2f %.2f %.2f over %.2f, way %d, %.2f %.2f %.2f m/s, %.1f s\n", l.q.x - eye.x, l.q.y - eye.y, l.q.z - eye.z, l.q.z - l.floor, l.way, l.v.x, l.v.y, l.v.z, l.age); } }
void aloftShow(bool on) { A.show = on; } int aloftCount() { return int(A.leaf.size()); }
// ---- drawing ---------------------------------------------------------------------
void aloftLoad(Renderer& R) {
    G.p = AloftArt::build(R, "aloft.vert", "aloft.frag"); std::vector<vec3> v; auto sheet = [&](int nx, int ny, float part) { for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) for (int k : {0, 1, 3, 0, 3, 2}) v.push_back({float(i + (k & 1)) / nx, float(j + (k >> 1)) / ny, part}); }; sheet(7, 4, 0); G.n[0] = int(v.size());      // the blade of a leaf, bent in the shader
    glGenVertexArrays(1, &G.vao); glBindVertexArray(G.vao); GLuint b[2]; glGenBuffers(2, b); G.row = b[1]; glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * sizeof(vec3)), v.data(), GL_STATIC_DRAW); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, 0, sizeof(vec3), (void*)0);
    glBindBuffer(GL_ARRAY_BUFFER, G.row); for (int k = 0; k < 5; k++) { glEnableVertexAttribArray(GLuint(1 + k)); glVertexAttribPointer(GLuint(1 + k), 4, GL_FLOAT, 0, sizeof(Flake), (void*)size_t(k * 16)); glVertexAttribDivisor(GLuint(1 + k), 1); } glBindVertexArray(0); static_assert(sizeof(Flake) == 80, "attributes of aloft.vert"); G.on = G.p.id != 0;
}
void aloftSee(Renderer& R, const Camera& cam, const vec4 pl[6]) {
    if (!G.on || !A.show || A.leaf.empty()) return; static std::vector<Flake> rows; rows.clear(); const float k = float(R.H) / (2 * std::tan(cam.fov * PI / 360));
    for (auto& l : A.leaf) { bool in = true; for (int q = 0; q < 6 && in; q++) in = pl[q].x * l.q.x + pl[q].y * l.q.y + pl[q].z * l.q.z + pl[q].w > -.1f * length(vec3{pl[q].x, pl[q].y, pl[q].z}); const float d = length(l.q - cam.p); if (!in || l.size * k < .55f * d) continue; rows.push_back({l.q, l.size * l.gone * smoothstep(GONE, NEAR, d), l.r, l.q0, float(l.form), l.r0, l.col, l.seed}); }
    if (rows.empty()) return; glUseProgram(G.p.id); glBindVertexArray(G.vao); glBindBuffer(GL_ARRAY_BUFFER, G.row); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rows.size() * sizeof(Flake)), rows.data(), GL_STREAM_DRAW); glDisable(GL_CULL_FACE); glDrawArraysInstanced(GL_TRIANGLES, 0, G.n[0], GLsizei(rows.size())); glEnable(GL_CULL_FACE); glBindVertexArray(0);
    const int n = G.n[0] / 3 * int(rows.size()); gMeter.draws++; gMeter.tris += n; R.stats[1]++; R.stats[2] += n;
}
