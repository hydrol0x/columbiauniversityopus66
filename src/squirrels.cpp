// What the squirrels do: each has a tree of its own by a lawn. It hops about there, noses in the grass, sits up with a nut, goes up its tree and out on a limb, and when somebody comes near it runs to a trunk and up on the far side.
// It moves along paths that are found first, step by step on whatever is really there: grass, the flare of the roots, bark, a limb. See birds.h; the body is in birdbody.cpp, made by tools/birds/squirrel.py.
#include "cook.h"
#include "birds.h"
#include "bvh.h"
#include "people.h"
#include "quality.h"
#include <cstring>
#include <map>
namespace {
constexpr float TAU = 2 * PI; constexpr int MOST = 15;
float ease(float t) { t = clampf(t, 0, 1); return t * t * (3 - 2 * t); }
struct Tree { int proto; vec3 p; float yaw, scale; };
struct Node { vec3 p, n; float s = 0; };
struct Stand { vec3 p, n, d; };      // where, which way is out, which way it faces
enum Act : uint8_t { GO, LOOK, FORAGE, SIT, ALERT, CLING, REST };
struct Squirrel {
    int home = 0, plum = 0; float size = 1, own = 0, u = 0 /* it is about while the hour suits so well */; bool here = false, up = false /* in a tree */; Rng g{1}; Stand at; Act act = LOOK; float t = 0, left = 1, clock = 0, next = 60 /* seconds until it goes up of itself */;
    std::vector<Node> way, climbed /* from the ground to where it is in the tree */; float s = 0, v = 0, fast = 1, stride = .3f; Act then = LOOK; bool scared = false, nut = false; float calm = 0, flick = 0; SquirrelPose pose; BirdBones now, before; vec3 at0; bool shown = false, open0 = false; float look = 0, lookTo = 0;
};
struct Woods {
    const World* w = nullptr; const Bvh* col = nullptr; mutable std::map<int, Bvh> wood; struct Shut { std::vector<uint8_t> d; float last = 0; bool open = false, stretch = false; int tier = 0; }; mutable std::map<int, Shut> shut; /* telephones: the bark of a kind of tree stays packed until a squirrel is at one, and is given back some seconds after (all of it: 31 MB) */ std::vector<Tree> tree; std::vector<Squirrel> all; std::vector<int> homes; Moment m; bool fresh = true; float clock = 0; int budget = 0;
    static bool lawn(int k) { return k == M_LAWN || k == M_LEAFBED; }      // litter on this campus is what lies under planted beds: one would not see them there
    static bool bark(int k) { return k == M_BARK_PLANE || k == M_BARK_ROUGH || k == M_BARK_SHAG || k == M_BARK_SMOOTH || k == M_BARK_SCALE; }
    static bool road(int k) { return k == M_ASPHALT || k == M_ROADPAINT || k == M_WATER || k == M_FWATER || k == M_GLASS || k == M_CARPAINT; }
    // ---- the surface: ground and walls, and the trees round here with all their bark
    struct Hit { vec3 p, n; float t = 1e9f; int mat = 0; bool wood = false; };
    bool atTree(vec3 p) const { for (auto& t : tree) { const float x = p.x - t.p.x, y = p.y - t.p.y; if (x * x + y * y < 1.7f) return true; } return false; }      // there a walker is stopped by plain posts that nobody sees
    const Bvh* barkOf(int proto) const {
        auto it = wood.find(proto); if (it == wood.end()) return nullptr; if (auto s = shut.find(proto); s != shut.end()) { s->second.last = clock; if (!s->second.open) { Ark a; a.out = false; a.tier = s->second.tier; a.stretch = s->second.stretch; a.d = s->second.d; walkArk(a, it->second, 2048.f); s->second.open = true; } } return &it->second; }
    void shutBark() { for (auto& s : shut) if (s.second.open && clock - s.second.last > 5) wood[s.first] = Bvh(), s.second.open = false; }
    bool probe(vec3 o, vec3 d, float far, Hit& h) const {
        h.t = far; bool ok = false; Bvh::Hit q; vec3 from = o; float gone = 0; for (int k = 0; k < 4 && col->trace(from, d, far - gone, q); k++) { if (bark(int(q.id)) || (q.id == 255 && atTree(from + d * q.t))) { gone += q.t + .004f; from = o + d * gone; if (gone >= far) break; continue; } h.t = gone + q.t; h.n = q.n; h.mat = int(q.id); h.wood = false; ok = true; break; }      // the trunks a walker bumps into are coarser than those one sees
        for (auto& t : tree) { const float x = o.x - t.p.x, y = o.y - t.p.y; if (x * x + y * y > 49 || o.z > t.p.z + 9.5f * t.scale) continue; const Bvh* it = barkOf(t.proto); if (!it) continue; const float c = std::cos(t.yaw), s = std::sin(t.yaw), k = 1 / t.scale; const vec3 a{(x * c + y * s) * k, (-x * s + y * c) * k, (o.z - t.p.z) * k}, e{d.x * c + d.y * s, -d.x * s + d.y * c, d.z}; Bvh::Hit r; if (!it->trace(a, e, h.t * k, r) || r.t * t.scale >= h.t) continue; h.t = r.t * t.scale; h.n = {r.n.x * c - r.n.y * s, r.n.x * s + r.n.y * c, r.n.z}; h.wood = true; h.mat = 0; ok = true; }
        if (ok) { h.p = o + d * h.t; if (dot(h.n, d) > 0) h.n = h.n * -1.f; } return ok;
    }
    bool ground(float x, float y, float z, Hit& h) const { return probe({x, y, z + .5f}, {0, 0, -1}, 1.3f, h) && !h.wood && h.n.z > .75f; }
    // one step of ds on the surface towards d; what stands in the way is climbed
    bool creep(Stand& a, float ds) const {
        Hit h; const vec3 o = a.p + a.n * .035f; vec3 n = a.n; if (probe(o, a.d, ds + .045f, h)) { a.p = h.p; a.n = normalize(a.n * .55f + h.n); } else if (probe(o + a.d * ds + a.n * .03f, a.n * -1.f, .19f, h)) { a.p = h.p; a.n = normalize(a.n * 2.2f + h.n); } else if (probe(a.p + a.d * ds - a.n * .05f, a.d * -1.f, ds + .12f, h)) { a.p = h.p; a.n = normalize(a.n + h.n); } else return false;
        const float c = dot(n, a.n); if (c < -.2f) return false; a.d = normalize(a.d - a.n * dot(a.d, a.n)); return true;
    }
    static void steer(Stand& a, vec3 want, float most) { want = want - a.n * dot(want, a.n); const float l = length(want); if (l < 1e-3f) return; want = want * (1 / l); const vec3 s = cross(a.n, a.d); float q = std::atan2(dot(want, s), dot(want, a.d)); q = clampf(q, -most, most); a.d = normalize(a.d * std::cos(q) + s * std::sin(q)); }
    static void finish(std::vector<Node>& w) { if (w.empty()) return; for (int k = 0; k < 3; k++) { std::vector<Node> q = w; for (size_t i = 1; i + 1 < w.size(); i++) { w[i].n = normalize(q[i - 1].n + q[i].n * 2 + q[i + 1].n); if (k < 2) w[i].p = (q[i - 1].p + q[i].p * 2 + q[i + 1].p) * .25f; } } w[0].s = 0; for (size_t i = 1; i < w.size(); i++) w[i].s = w[i - 1].s + length(w[i].p - w[i - 1].p); }
    static Stand along(const std::vector<Node>& w, float s) { if (w.size() < 2) return {w[0].p, w[0].n, {1, 0, 0}}; s = clampf(s, 0, w.back().s); auto P = [&](float q) { q = clampf(q, 0, w.back().s); size_t i = size_t(std::upper_bound(w.begin(), w.end(), q, [](float a, const Node& b) { return a < b.s; }) - w.begin()); i = std::min(std::max<size_t>(i, 1), w.size() - 1); const float t = (q - w[i - 1].s) / std::max(1e-5f, w[i].s - w[i - 1].s); return Node{mix(w[i - 1].p, w[i].p, t), normalize(mix(w[i - 1].n, w[i].n, t)), q}; }; const Node a = P(s), b = P(s + .05f), c = P(s - .05f); vec3 d = b.p - c.p; d = d - a.n * dot(d, a.n); return {a.p, a.n, normalize(d)}; }

    static uint64_t lot(vec3 p) { return uint64_t(std::lround(p.x * 2) + 4096) * 8192 + uint64_t(std::lround(p.y * 2) + 4096); }      // chance hangs on the place of a tree: a tree planted elsewhere changes nothing here
    void build(const World& W, const Bvh& c) {
        w = &W; col = &c; const char* need[] = {"bole_", "tree_"}; std::vector<Tree> every; std::vector<float> green;
        for (size_t k = 0; k < W.protos.size(); k++) if (!W.protos[k].name.compare(0, 5, need[0])) for (auto& i : W.inst[k]) if (std::fabs(i.p.x) < 235 && i.p.y > -245 && i.p.y < 205 && i.p.z < W.groundZ(i.p.x, i.p.y) + .8f) {
            int g = 0; for (int a = 0; a < 16; a++) { const float r = 2.5f + 2.5f * (a & 1), x = i.p.x + std::cos(a * TAU / 16) * r, y = i.p.y + std::sin(a * TAU / 16) * r; Bvh::Hit h; if (c.trace({x, y, W.groundZ(x, y) + 1}, {0, 0, -1}, 2, h) && lawn(int(h.id))) g++; } every.push_back({int(k), i.p, i.yaw, i.scale}); green.push_back(g / 16.f + .3f * Rng(lot(i.p)).f()); }
        // the greenest places first, well apart, and those by South Lawn and College Walk before the others
        std::vector<int> o; for (size_t k = 0; k < every.size(); k++) { o.push_back(int(k)); const vec3 p = every[k].p; if (std::fabs(p.x) < 110 && p.y < -85) green[k] += .25f; const Mesh& g = W.protos[size_t(every[k].proto)].lod[0]; float h = 0; for (auto& v : g.v) h = std::max(h, v.p.z); if (h * every[k].scale < 2.2f || green[k] < .35f) green[k] = -1; } std::sort(o.begin(), o.end(), [&](int a, int b) { return green[size_t(a)] > green[size_t(b)]; });
        for (int k : o) { if (int(homes.size()) >= MOST || green[size_t(k)] < 0) break; bool far = true; for (int h : homes) if (length(vec2{every[size_t(h)].p.x - every[size_t(k)].p.x, every[size_t(h)].p.y - every[size_t(k)].p.y}) < 26) far = false; if (far) homes.push_back(k); }
        const std::vector<int> at = homes; /* homes itself is numbered anew while this goes on: read here it led to places outside of `every`, and how many trees they had was chance */ for (size_t k = 0; k < every.size(); k++) { bool near = false; for (int h : at) near |= length(vec2{every[size_t(h)].p.x - every[k].p.x, every[size_t(h)].p.y - every[k].p.y}) < 24; if (near) { for (int& h : homes) if (h == int(k)) h = -1 - int(tree.size()); tree.push_back(every[k]); } } for (int& h : homes) h = -1 - h;
        std::vector<int> kinds; for (auto& t : tree) if (!wood.count(t.proto)) { wood[t.proto]; kinds.push_back(t.proto); } size_t n = 0;
        parallelFor(int(kinds.size()), [&](int k) { std::vector<vec3> v; std::vector<uint32_t> id; float small = 9; for (auto& t : tree) if (t.proto == kinds[size_t(k)]) small = std::min(small, t.scale); const float top = 6.2f / small, out = 4.4f / small;      /* climb() goes no farther */ for (const char* a : need) { const int p = W.proto(a + W.protos[size_t(kinds[size_t(k)])].name.substr(5)); if (p < 0) continue; const Mesh& g = W.protos[size_t(p)].lod[0]; for (size_t i = 0; i + 2 < g.i.size(); i += 3) { const vec3 &x = g.v[g.i[i]].p, &y = g.v[g.i[i + 1]].p, &z = g.v[g.i[i + 2]].p; if (std::min({x.z, y.z, z.z}) > top || x.x * x.x + x.y * x.y > out * out || std::max({length(y - x), length(z - x)}) < .004f) continue; v.push_back(x); v.push_back(y); v.push_back(z); id.push_back(1); } } if (!v.empty()) wood[kinds[size_t(k)]].build(std::move(v), id, 4); });
        size_t bytes = 0; for (auto& b : wood) { n += b.second.many(); bytes += b.second.bytes(); } if (getenv("BIRDLIST")) fprintf(stderr, "squirrels: %zu homes, %zu trees of %zu kinds, %zu triangles of bark, %.1f MB\n", homes.size(), tree.size(), wood.size(), n, double(bytes) / 1e6);
    }
    float about() const {      // share of them that is out: from dawn to dusk, most in the morning and in the late afternoon; in winter fewer, and those in the afternoon
        const float z = sunAt(m).z, day = smoothstep(-.02f, .10f, z), h = m.hour, warm = smoothstep(60, 110, m.day) * (1 - smoothstep(318, 350, m.day)), busy = .60f + .40f * smoothstep(5, 6.5f, h) * (1 - smoothstep(9.5f, 12, h)) + .30f * smoothstep(14, 16, h); const WeatherNow& a = weatherNow(); return day * mixf(.34f + .22f * smoothstep(12.5f, 14.5f, h), std::min(1.f, busy), warm) * (1 - .7f * smoothstep(.5f, 5, a.rain + 2 * a.snow)) * (1 - .4f * smoothstep(9, 16, a.mean));
    }
    // ---- where to
    const Tree& home(const Squirrel& b) const { return tree[size_t(homes[size_t(b.home)])]; }
    bool walkTo(Squirrel& b, vec3 to, float most) {      // over the ground in a curve
        Stand a = b.at; a.n = {0, 0, 1}; a.d = normalize(vec3{b.at.d.x, b.at.d.y, 1e-4f}); std::vector<Node> w{{a.p, b.at.n}}; const float ds = .07f; for (int k = 0; k < 260; k++) { const vec3 q = to - a.p; const float l = length(vec2{q.x, q.y}); if (l < .09f || k * ds > most) break; steer(a, {q.x, q.y, 0}, .42f); const float x = a.p.x + a.d.x * ds, y = a.p.y + a.d.y * ds; Hit h; if (!ground(x, y, a.p.z, h) || std::fabs(h.p.z - a.p.z) > .10f || road(h.mat)) break; Hit f; if (probe(a.p + vec3{0, 0, .09f}, vec3{a.d.x, a.d.y, 0}, .22f, f)) break; a.p = h.p; w.push_back({h.p, normalize(vec3{0, 0, .7f} + h.n)}); }
        if (w.size() < 4) return false; finish(w); b.way = std::move(w); b.s = 0; return true;
    }
    bool go(Squirrel& b, float fast, float hop, Act then) { const float L = b.way.back().s; if (L < .1f) return false; b.stride = L / std::max(1.f, std::floor(L / hop + .5f)); b.fast = fast; b.then = then; b.act = GO; b.t = 0; b.v = std::min(b.v, fast); b.left = 99; return true; }
    bool nearLawn(Squirrel& b, float r, vec3& to) { const vec3 c = home(b).p; for (int k = 0; k < 12; k++) { const float a = b.g.f() * TAU, q = k < 6 ? r * (.4f + .6f * b.g.f()) : 9 * std::sqrt(b.g.f()); const vec3 o = k < 6 ? b.at.p : c; const float x = o.x + std::cos(a) * q, y = o.y + std::sin(a) * q; Hit h; if (length(vec2{x - c.x, y - c.y}) > 12 || !ground(x, y, w->groundZ(x, y), h) || !lawn(h.mat)) continue; to = h.p; return true; } return false; }
    // up a trunk: first on the side away from what frightens it, then on up, out along a limb if it is to go so far
    bool climb(Squirrel& b, vec3 from, float high, bool limb) {
        int best = -1; float cost = 1e9f; for (size_t k = 0; k < tree.size(); k++) { const vec3 d = tree[k].p - b.at.p; const float l = length(vec2{d.x, d.y}); if (l > 22) continue; const vec3 e = tree[k].p - from; const float c = l + (from.z > -50 ? 1.6f * std::max(0.f, l - length(vec2{e.x, e.y})) : 0) + (int(k) == homes[size_t(b.home)] ? -1.5f : 0); if (c > cost) continue; Hit h; const vec3 o = b.at.p + vec3{0, 0, .12f}; vec3 u = normalize(vec3{d.x, d.y, 0}); if (l > .6f && (!probe(o, u, l, h) || !h.wood || length(vec2{h.p.x - tree[k].p.x, h.p.y - tree[k].p.y}) > 1.2f)) continue; cost = c; best = int(k); }
        if (best < 0) return false; const Tree& T = tree[size_t(best)]; Stand a = b.at; std::vector<Node> w{{a.p, a.n}}; const float ds = .045f; const bool danger = from.z > -50; const float spin = b.g.f() < .5f ? 1.f : -1.f; float base = -1; vec3 out; int still = 0;
        for (int k = 0; k < 700; k++) {
            const bool wood = a.n.z < .55f || base >= 0; vec3 want; const vec3 off{a.p.x - T.p.x, a.p.y - T.p.y, 0};
            if (!wood) want = off * -1.f; else { if (base < 0) base = a.p.z; const float rise = a.p.z - base; if (danger) { const vec3 r = normalize(vec3{a.n.x, a.n.y, 0}), e = normalize(vec3{a.p.x - from.x, a.p.y - from.y, 0}); const float hid = dot(r, e); vec3 s{-r.y, r.x, 0}; if (dot(s, e) < 0) s = s * -1.f; want = vec3{0, 0, .75f} + s * (hid > .75f ? 0 : 1.1f * (.9f - hid)); } else want = vec3{0, 0, 1} + vec3{-a.n.y, a.n.x, 0} * (spin * .28f);
                if (limb && rise > 1.2f && a.n.z > .35f) want = normalize(vec3{off.x, off.y, 0}) + vec3{0, 0, .4f} + vec3{a.n.y, -a.n.x, 0} * 0.f; if (limb && a.n.z < .8f && rise > 1.5f && std::fabs(a.d.z) < .75f) want += vec3{0, 0, .8f}; if (rise > high && (!limb || a.n.z > .8f || rise > high + 2.5f)) break; if (rise > 5.2f || length(vec2{off.x, off.y}) > 3.6f) break; }
            const Stand keep = a; steer(a, want, wood ? .35f : .5f); if (!creep(a, ds)) { a = keep; break; } if (length(a.p - keep.p) < ds * .2f) { if (++still > 4) break; } else still = 0; w.push_back({a.p, a.n}); if (base < 0 && k * ds > 26) return false; }
        if (base < 0 || w.back().p.z - base < .7f) return false; finish(w); size_t foot = 0; while (foot + 1 < w.size() && w[foot].n.z > .55f) foot++; b.climbed.assign(w.begin() + long(foot > 2 ? foot - 2 : 0), w.end()); b.way = std::move(w); b.s = 0; b.up = true; return true;
    }
    bool down(Squirrel& b) {      // back the way it came, head first
        if (b.climbed.size() < 6) return false; std::vector<Node> w(b.climbed.rbegin(), b.climbed.rend()); Stand a = b.at; a.p = w[0].p; a.n = w[0].n; std::vector<Node> r{{b.at.p, b.at.n}}; size_t i = 3;      // it turns round on the bark first
        for (int k = 0; k < 24; k++) { i = std::min(w.size() - 1, size_t(4 + k)); steer(a, w[i].p - a.p, .40f); if (!creep(a, .03f)) break; r.push_back({a.p, a.n}); const vec3 e = normalize(w[i].p - a.p); if (dot(a.d, e) > .97f) break; } size_t j = 0; float best = 1e9f; for (size_t k = 0; k < std::min<size_t>(w.size(), 40); k++) { const float d = length(w[k].p - (r.back().p + a.d * .10f)); if (d < best) { best = d; j = k; } } r.insert(r.end(), w.begin() + long(j), w.end()); finish(r); b.way = std::move(r); b.climbed.clear(); b.s = 0; return true;
    }
    bool round(Squirrel& b, vec3 from) {      // keeps the trunk between itself and whoever walks round it
        Stand a = b.at; std::vector<Node> w{{a.p, a.n}}; for (int k = 0; k < 60; k++) { const vec3 r = normalize(vec3{a.n.x, a.n.y, 0}), e = normalize(vec3{a.p.x - from.x, a.p.y - from.y, 0}); if (dot(r, e) > .85f && k > 5) break; vec3 s{-r.y, r.x, 0}; if (dot(s, e) < 0) s = s * -1.f; steer(a, s + vec3{0, 0, .35f}, .5f); if (!creep(a, .035f)) break; w.push_back({a.p, a.n}); } if (w.size() < 5) return false; finish(w); std::vector<Node> c = b.climbed; c.insert(c.end(), w.begin() + 1, w.end()); b.climbed = std::move(c); b.way = std::move(w); b.s = 0; return true;
    }
    // ---- one of them
    void place(Squirrel& b) {      // it is there, nobody saw it come
        b.here = true; b.up = false; b.v = 0; b.nut = false; b.calm = 0; b.climbed.clear(); b.shown = false; vec3 p; b.at.p = home(b).p; b.next = b.g.range(25, 120); if (!nearLawn(b, 6, p)) { b.here = false; return; } Hit h; ground(p.x, p.y, p.z, h); const float a = b.g.f() * TAU; b.at = {h.p, normalize(vec3{0, 0, .7f} + h.n), {std::cos(a), std::sin(a), 0}}; b.at.d = normalize(b.at.d - b.at.n * dot(b.at.d, b.at.n)); b.act = LOOK; b.t = 0; b.left = b.g.range(.2f, 2);
        if (b.g.f() < .22f && climb(b, {0, 0, -99}, b.g.range(1.5f, 3.5f), true)) { b.at = along(b.way, b.way.back().s); b.act = REST; b.left = b.g.range(5, 30); }
    }
    void choose(Squirrel& b) {
        const float u = b.g.f(); b.t = 0; b.scared = false; vec3 to;
        if (b.up) { if (b.calm < 5 && b.act == CLING) { b.left = 2; return; } if (b.act != REST && b.at.n.z > .6f && u < .7f) { b.act = REST; b.left = b.g.range(5, 20); b.nut = false; return; } if (down(b) && go(b, 1.1f, .14f, LOOK)) return; b.left = 3; b.act = CLING; return; }
        if (b.next < 0) { b.next = b.g.range(60, 200); if (climb(b, {0, 0, -99}, b.g.range(1.6f, 3.6f), true) && go(b, 1.7f, .19f, CLING)) { b.nut = false; return; } }
        if (b.act == FORAGE && u < .42f) { b.act = SIT; b.nut = true; b.left = b.g.range(7, 22); return; } b.nut = false;
        if (b.act == GO || u < .30f) { b.act = u < .72f ? FORAGE : u < .86f ? ALERT : LOOK; b.left = b.act == FORAGE ? b.g.range(1.6f, 5) : b.act == ALERT ? b.g.range(1, 3.5f) : b.g.range(.5f, 1.6f); return; }
        const float r = b.g.f() < .8f ? b.g.range(.35f, 1.3f) : b.g.range(2, 6); if (nearLawn(b, r, to) && walkTo(b, to, 9) && go(b, r > 2 ? 1.9f : 1.05f, r > 2 ? .46f : .29f, FORAGE)) return; b.act = LOOK; b.left = .6f;
    }
    void live(Squirrel& b, float dt, vec3 feet, bool walker, const std::vector<vec3>& people) {
        b.t += dt; b.clock += dt; b.next -= dt; b.calm += dt; vec3 from{0, 0, -99}; float near = 1e9f; auto see = [&](vec3 p, float shy) { const float l = length(vec2{p.x - b.at.p.x, p.y - b.at.p.y}); if (std::fabs(p.z - b.at.p.z) < 7 && l / shy < near) { near = l / shy; from = p; } }; if (walker) see(feet, 4); for (auto& p : people) see(p, 2.2f);
        if (near < 1.9f && !b.up && b.act != GO && b.act != ALERT && near >= 1) { b.act = ALERT; b.t = 0; b.left = 2; b.nut = false; }
        if (near < (b.up ? 1.5f : 1)) b.calm = 0;
        if (near < 1 && !b.up && !b.scared && budget > 0) { budget--; b.scared = true; b.nut = false; b.flick = 6; if (climb(b, from, b.g.range(2.2f, 4.4f), false)) go(b, 5.2f, .66f, CLING); else { const vec3 e = normalize(vec3{b.at.p.x - from.x, b.at.p.y - from.y, 0}); if (walkTo(b, b.at.p + e * 7.f, 8)) go(b, 5.2f, .66f, ALERT); } }
        if (b.up && b.act == CLING && near < 3 && b.t > .4f) { const vec3 r = normalize(vec3{b.at.n.x, b.at.n.y, 0}), e = normalize(vec3{from.x - b.at.p.x, from.y - b.at.p.y, 0}); if (std::fabs(b.at.n.z) < .6f && dot(r, e) > .25f && budget > 0) { budget--; b.flick = 3; if (round(b, from)) go(b, 1.6f, .15f, CLING); else b.t = -2; } }
        if (b.act == GO) { const float L = b.way.back().s, left = L - b.s; const Stand q = along(b.way, b.s); const float most = q.n.z < .6f ? std::min(b.fast, b.fast > 3 ? 3.1f : b.fast) : b.fast, want = std::min(most, std::sqrt(.02f + 2 * (b.fast > 3 ? 9.f : 4.f) * std::max(0.f, left))); b.v += clampf(want - b.v, -22 * dt, (b.fast > 3 ? 13.f : 6.f) * dt); b.s += b.v * dt; if (b.s >= L - .002f) { b.at = along(b.way, L); b.v = 0; b.t = 0; b.act = b.then; b.left = b.act == CLING ? b.g.range(4, 12) : b.act == ALERT ? 2 : .3f; if (b.up && b.climbed.empty()) b.up = false; if (b.act == FORAGE) b.left = b.g.range(1.6f, 5); } else b.at = along(b.way, b.s); }
        else if (b.t > b.left && budget > 0) { budget--; choose(b); }
    }
    // ---- how it holds itself: poses as rows of numbers that are mixed
    static SquirrelPose still(Act a, bool nut, bool head_down) {
        SquirrelPose p; auto tail = [&](std::initializer_list<float> q) { int k = 0; for (float v : q) p.tail[k++] = v; };
        switch (a) {
        case FORAGE: p.up = -.012f; p.pitch = -.02f; p.bend = -.30f; p.neck = -.42f; p.head = -.30f; tail({.45f, .40f, .35f, .25f, .1f, -.2f, -.45f}); break;
        case SIT: p.pitch = .96f; p.up = -.034f; p.ahead = -.010f; p.bend = -.70f; p.neck = -.06f; p.head = -.32f; p.foot[0][0] = p.foot[1][0] = .016f; (nut ? p.mouth : p.breast) = 1; tail({1.30f, .62f, .36f, .10f, -.35f, -.75f, -.85f}); break;
        case ALERT: p.pitch = 1.18f; p.up = -.016f; p.ahead = -.012f; p.bend = .12f; p.neck = -.32f; p.head = -.92f; p.breast = 1; tail({1.12f, .12f, .10f, .10f, .16f, .18f, .12f}); break;
        case CLING: p.up = -.026f; p.neck = head_down ? .62f : .26f; p.head = head_down ? .30f : .02f; p.bend = head_down ? .16f : .04f; tail({.06f, .02f, .02f, .03f, .05f, .08f, .10f}); for (int k = 0; k < 4; k++) p.foot[k][1] = (k & 1 ? -1.f : 1.f) * .010f; break;
        case REST: p.pitch = .10f; p.up = -.020f; p.neck = .10f; p.head = -.08f; tail({.75f, .80f, .75f, .45f, .10f, -.35f, -.60f}); break;
        case GO: tail({.16f, .10f, .05f, .02f, 0, 0, .02f}); p.neck = .06f; break;
        default: p.neck = .16f; p.head = -.10f; tail({.85f, .72f, .55f, .28f, -.10f, -.55f, -.75f}); } return p;
    }
    static void blend(SquirrelPose& a, const SquirrelPose& b, float k) { float* x = reinterpret_cast<float*>(&a); const float* y = reinterpret_cast<const float*>(&b); for (size_t i = 0; i < sizeof(SquirrelPose) / 4; i++) x[i] += (y[i] - x[i]) * k; }
    void hold(Squirrel& b, float dt, vec3& ahead, vec3& up) {
        const vec3 side = cross(b.at.n, b.at.d); ahead = b.at.d; up = b.at.n; const bool wood = b.at.n.z < .6f, down = b.at.d.z < -.5f; SquirrelPose q = still(b.act == GO && wood ? CLING : b.act, b.nut, down); const float t = b.t; b.flick = std::max(0.f, b.flick - dt);
        if (std::fmod(b.clock, 1.3f) < dt) b.lookTo = b.act == ALERT || b.act == LOOK || b.act == CLING || b.act == REST ? b.g.range(-.8f, .8f) : 0; b.look += (b.lookTo - b.look) * std::min(1.f, dt * 9);
        if (b.act == FORAGE) { const float d = std::sin(t * 23), on = std::fmod(t, 1.7f) < .9f ? 1.f : 0.f; q.neck += .10f * std::sin(t * 2.3f); q.headYaw = .25f * std::sin(t * 1.1f + b.own * 9); q.foot[2][0] = .008f * d * on; q.foot[3][0] = -.008f * d * on; q.foot[2][2] = .006f * std::max(0.f, -d) * on; q.foot[3][2] = .006f * std::max(0.f, d) * on; }
        else if (b.act == SIT) { q.head += .05f * std::sin(t * 17) * (std::fmod(t, 3.f) < 2.2f); q.headRoll = .05f * std::sin(t * 1.3f); } if (b.act != FORAGE && b.act != SIT && b.act != GO) { q.headYaw += b.look * .6f; q.neckYaw += b.look * .4f; }
        q.tailYaw[1] += .06f * std::sin(b.clock * .9f + b.own * 7); q.tailYaw[4] += .10f * std::sin(b.clock * .7f + b.own * 5); if (b.flick > 0 && b.act != GO) { const float f = std::max(0.f, std::sin(b.clock * 3.1f)) * std::min(1.f, b.flick); for (int k = 1; k < 7; k++) q.tail[k] += .16f * f * std::sin(b.clock * 19 - k * .8f); }
        blend(b.pose, q, b.shown ? 1 - std::exp(-dt * (b.act == GO ? 16.f : 7.f)) : 1.f); SquirrelPose& p = b.pose;
        if (b.act == GO || wood) for (int k = 0; k < 4; k++) if (b.act != GO) { p.foot[k][4] = down && k < 2 ? (k ? -2.6f : 2.6f) : p.foot[k][4]; }
        if (b.act != GO) { if (wood || b.up) for (int k = 0; k < 4; k++) if (!(k > 1 && p.mouth + p.breast > .3f)) grip(b, p, k, {}, {}); return; }
        // a bound: the hands leave first and reach far ahead, the hind feet push, fly, and land beside or before the hands
        const float n = std::floor(b.s / b.stride), f = b.s / b.stride - n, A = clampf(b.stride / .55f, .25f, 1.15f), over = clampf((b.stride - .36f) / .3f, 0, 1) * .075f, L = b.way.back().s; SquirrelPose r = p; const float push = ease((f - .02f) / .28f) * (1 - ease((f - .48f) / .22f)), land = ease((f - .50f) / .16f) * (1 - ease((f - .84f) / .16f)), fly = std::sin(PI * clampf((f - .22f) / .62f, 0, 1)), arch = .5f + .5f * std::cos(TAU * f);
        r.pitch += (wood ? .10f : .34f) * A * push - (wood ? .06f : .30f) * A * land; r.up += (wood ? .06f : .15f) * b.stride * fly - .010f * A * arch; r.bend += (wood ? .5f : 1.f) * A * (.12f * push - .34f * arch * (over > .02f ? 1 : .6f)); r.neck += (wood ? .3f : 1.f) * A * (.22f * arch - .10f * push + .16f * land); for (int k = 0; k < 7; k++) r.tail[k] += (wood ? .3f : 1.f) * A * .13f * std::sin(TAU * f - k * .75f); r.mouth = 0; r.breast = 0;
        for (int k = 0; k < 4; k++) {
            const bool fore = k > 1; const float lead = (k & 1 ? .05f : 0) * (fore ? 1 : .4f), a = (fore ? .04f : .40f) + lead * .6f, e = (fore ? .60f : .93f) + lead, x0 = n > 0 || fore ? (fore ? 0 : over) : 0, x1 = fore ? 0 : (n + 1) * b.stride > L - .01f ? 0 : over, u = clampf((f - a) / (e - a), 0, 1), h = ease(u); const float s0 = n * b.stride + x0, s1 = (n + 1) * b.stride + x1; grip(b, r, k, footAt(b, k, s0), footAt(b, k, s1), h, std::sin(PI * u) * (wood ? .018f : fore ? .030f : .034f) * (.5f + A), u);
        } show = r;
    }
    SquirrelPose show;
    static vec3 rest(int k) { static vec3 q[4]; static bool done = false; if (!done) { for (int i = 0; i < 4; i++) q[i] = birdJoint(SQUIRREL, (i < 2 ? 11 + i * 3 : 17 + (i - 2) * 3) + 2); done = true; } return q[k]; }
    vec3 footAt(const Squirrel& b, int k, float s) const {      // the place on the way where this foot is set down when the body is at s
        const vec3 r = rest(k); const float L = b.way.back().s, q = s + r.x * b.size; const Stand a = along(b.way, q); const float past = q - clampf(q, 0, L); const bool wood = a.n.z < .6f; return a.p + a.d * past + cross(a.n, a.d) * ((r.y + (wood ? (k & 1 ? -1 : 1) * .010f : 0)) * b.size); }
    void grip(Squirrel& b, SquirrelPose& p, int k, vec3 from, vec3 to, float h = -1, float lift = 0, float u = 0) const {      // the foot goes to a place in the world, and that place is on the bark
        const vec3 r = rest(k), side = cross(b.at.n, b.at.d); vec3 q; if (h < 0) { q = b.at.p + b.at.d * (r.x * b.size) + side * ((r.y + p.foot[k][1]) * b.size); } else q = mix(from, to, h); if (h <= 0 || h >= 1 || h < 0) { Hit t; if (probe(q + b.at.n * .07f, b.at.n * -1.f, .15f, t)) q = t.p; }
        const vec3 o = q - b.at.p; p.foot[k][0] = dot(o, b.at.d) / b.size - r.x; p.foot[k][1] = dot(o, side) / b.size - r.y; p.foot[k][2] = clampf(dot(o, b.at.n) / b.size, -.045f, .06f) + lift / b.size; p.foot[k][3] = h > 0 && h < 1 ? (k > 1 ? -.9f : -1.1f) * std::sin(PI * std::min(1.f, u * 1.4f)) * (1 - u) + .25f * u * (1 - u) : 0; if (h >= 0 && b.at.d.z < -.5f && k < 2) p.foot[k][4] = (k ? -2.6f : 2.6f); else if (h >= 0) p.foot[k][4] = 0;
    }
    void start() {
        all.clear(); clock = 0; fresh = false; std::vector<std::pair<uint32_t, size_t>> day, coat;
        for (size_t k = 0; k < homes.size(); k++) { const uint64_t own = lot(tree[size_t(homes[k])].p); Squirrel b; b.home = int(k); b.g = Rng(own + uint64_t(int(m.day)) * 131); b.own = b.g.f(); b.size = Rng(own + 5).range(.94f, 1.05f); day.push_back({Rng(own * 3 + uint64_t(int(m.day))).next(), k}); coat.push_back({Rng(own + 11).next(), k}); all.push_back(b); }
        std::sort(day.begin(), day.end()); std::sort(coat.begin(), coat.end()); for (size_t i = 0; i < day.size(); i++) { Squirrel& b = all[day[i].second]; b.u = (float(i) + b.g.f()) / float(day.size()); all[coat[i].second].plum = birdPlumage(SQUIRREL, i < 2 ? "black" : "grey"); }      // evenly spread chances, and always two black ones
    }
    void run(const Moment& q, vec3 eye, vec3 feet, float dt) {
        if (homes.empty()) return; const float jump = std::fabs(q.hour - m.hour); if (int(q.day) != int(m.day) || (jump > .35f && jump < 23.6f)) fresh = true; m = q; if (fresh) start(); clock += dt; budget = clock < .5f ? 99 : 2; const bool walker = feet.z > -50; std::vector<vec3> people; if (gPeople.ready() && gPeople.level()) for (auto& o : gPeople.all) if (o.on && o.d2 < 60 * 60) people.push_back(o.p);
        shutBark(); const float now = about(); for (auto& b : all) {
            const vec3 d = b.at.p - eye; const float r = length(d); const bool want = b.u < now; if (!b.here) { b.shown = false; const vec3 h = home(b).p - eye; if (want && (clock < .5f || length(h) > 55) && budget > 0) { budget--; place(b); } if (!b.here) continue; } else if (!want && ((b.up && b.act != GO && r > 12) || r > 70)) { b.here = b.shown = false; continue; } else if (!want) b.next = std::min(b.next, 0.f);
            if (r > (gPhone ? 150 : 220)) { b.shown = false; continue; } const bool rests = gPhone && r > 70 && b.shown; /* on a telephone three pixels: it stays as it is until one comes nearer, and its tree can stay packed */ if (!rests) live(b, dt, feet, walker, people); if (r > 150) { b.shown = false; continue; }
            const bool was = b.shown; b.before = b.now; vec3 a, n; if (!rests) hold(b, dt, a, n), squirrelPose(b.act == GO ? show : b.pose, a, n, b.now); const bool open = b.pose.mouth < .5f; if (!was || open != b.open0) { b.before = b.now; } if (!was) b.at0 = b.at.p; b.shown = true; BirdDraw o; o.at = b.at.p; o.at0 = b.at0; o.size = b.size; o.kind = SQUIRREL; o.plum = b.plum; o.open = open; o.now = b.now; o.before = b.before; gBirdDraws.push_back(o); b.at0 = b.at.p; b.open0 = open; }
    }
} W;
}
void squirrelsBuild(const World& w, const Bvh& col) { if (birdJoint(SQUIRREL, 1).z > 0) W.build(w, col); }
void squirrelsStep(const Moment& m, vec3 eye, vec3 feet, vec2, float dt) { W.run(m, eye, feet, dt); }
void squirrelsFresh() { W.fresh = true; W.all.clear(); }
void squirrelsList(vec3 eye) { static const char* A[] = {"goes", "looks", "forages", "sits", "stands up", "clings", "rests"}; int n = 0; for (auto& b : W.all) n += b.here; printf("squirrels: %d of %zu about\n", n, W.homes.size()); for (auto& b : W.all) if (b.here) { const vec3 h = W.home(b).p; printf("  squirrel %d %s%s at %.2f %.2f %.2f, %.0f m off, %.2f of %.2f m of its way; faces %.2f %.2f %.2f, out %.2f %.2f %.2f; tree %.1f %.1f\n", b.home, A[b.act], b.up ? " in the tree" : "", b.at.p.x, b.at.p.y, b.at.p.z, length(b.at.p - eye), b.s, b.way.empty() ? 0 : b.way.back().s, b.at.d.x, b.at.d.y, b.at.d.z, b.at.n.x, b.at.n.y, b.at.n.z, h.x, h.y); } }
void squirrelShow(const char* pose, float t, SquirrelPose& p, vec3& ahead, vec3& up) {      // for pictures: "bird squirrel grey x y yaw sit"
    static const char* A[] = {"go", "stand", "forage", "sit", "alert", "cling", "rest"}; if (!strcmp(pose, "model")) return; Act a = LOOK; for (int k = 0; k < 7; k++) if (!strcmp(pose, A[k])) a = Act(k); (void)ahead; (void)up; p = Woods::still(a, a == SIT, false);
    if (a == GO) { Squirrel b; b.act = GO; b.at.n = {0, 0, 1}; b.at.d = {1, 0, 0}; const float hop = t < 1 ? .32f : .66f; for (int k = 0; k <= 60; k++) b.way.push_back({{k * .066f, 0, 0}, {0, 0, 1}, k * .066f}); b.stride = hop; b.s = hop * (2 + t - std::floor(t)); b.at = Woods::along(b.way, b.s); b.plum = 0; static Woods q; static Bvh none; q.col = &none; vec3 x, y; q.hold(b, 1 / 60.f, x, y); p = q.show; }
}
void squirrelsArk(Ark& a, const World& w, const Bvh& col) { std::vector<int> kinds; for (auto& q : W.wood) kinds.push_back(q.first); a(kinds, W.tree, W.homes); for (int k : kinds) { if (a.out || !gPhone || a.tier > 2) { walkArk(a, W.wood[k], a.tier > 2 ? 0 : 2048.f); continue; }
        const size_t from = a.at; Bvh once; walkArk(a, once, 2048.f); W.wood[k]; auto& s = W.shut[k]; s = {}; if (!a.good) return; s.d.assign(a.d.begin() + std::ptrdiff_t(from), a.d.begin() + std::ptrdiff_t(a.at)); s.stretch = a.stretch; s.tier = a.tier; static double all = 0, packed = 0; all += double(once.bytes()) * 1e-6; packed += double(s.d.size()) * 1e-6; if (getenv("SMALLTELL")) fprintf(stderr, "bark: kind %d, %.1f MB open, %.1f packed so far\n", k, all, packed); } if (!a.out) W.w = &w, W.col = &col; }
