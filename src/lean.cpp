// Nothing that stands in a street stands quite upright: posts were set by eye, knocked by bumpers, lifted by frost and roots; bins and boxes stand on whatever the pavement does (BACKLOG no. 56 and 65).
// Every copy gets a lean of its own, most of them hardly any, a few what one notices at a second look. It comes from the place alone, so it is the same after every start. gbuffer.vert reads it from ex[3]:
// four bits of direction in the model's own frame and four of amount, a fifth of a degree each. What is stuck to a post goes with it.
#include "world.h"
#include "core.h"
#include <algorithm>
#include <cmath>
#include <cstdio>

#include <cstring>
#include <string>
#include <unordered_map>
#include <vector>
static const float STEP = .2f * PI / 180, DIR = PI / 8;
// the byte for a thing at p turned by yaw that leans by up to most degrees; L: how far it then goes sideways for each metre of height, in the world
uint8_t leanOf(vec2 p, float yaw, float most, vec2* L) {
    const int x = int(std::lround(p.x * 20)), y = int(std::lround(p.y * 20)); const float h = hashf(x, y * 3 + 1); const int k = std::min(15, int(most * (.12f + .88f * h * h * h) / .2f + .5f)), d = int(hashf(x * 5 + 2, y) * 16) & 15;
    if (L) { const float a = yaw + float(d) * DIR, t = std::tan(float(k) * STEP); *L = {std::cos(a) * t, std::sin(a) * t}; } return uint8_t(k ? k << 4 | d : 0);
}
static vec2 leanFrom(const Inst& i) { const float a = i.yaw + float(i.ex[3] & 15) * DIR, t = std::tan(float(i.ex[3] >> 4) * STEP); return {std::cos(a) * t, std::sin(a) * t}; }
// the same for what was built into the still world since v0 and printed since i0, about a foot at height z
void leanLast(MeshBuilder& b, size_t v0, size_t i0, float z, vec2 L) {
    for (size_t k = v0; k < b.v.size(); k++) { vec3& p = b.v[k].p; p.x += L.x * (p.z - z); p.y += L.y * (p.z - z); }
    if (b.ink) for (size_t k = i0; k < b.ink->size(); k++) { Ink& q = (*b.ink)[k]; q.o.x += L.x * (q.o.z - z); q.o.y += L.y * (q.o.z - z); for (vec3* e : {&q.r, &q.u}) { e->x += L.x * e->z; e->y += L.y * e->z; } }
}
void leanThings(World& w) {
    struct Rule { const char* name; float most /* degrees */, reach /* metres to what is stuck to it */; };
    static const Rule R[] = {{"muni_meter", 1.4f, .32f}, {"hydrant", 2.0f, .30f}, {"gate_picket", .3f, .02f}, {"gate_claw", .3f, .02f}, {"mailbox", 1.0f, .50f}, {"newsbox", 1.4f, .45f}, {"bike_rack", 1.6f, .50f}, {"bike_post", 1.4f, .40f}, {"bollard", 1.2f, .2f}, {"chain_bollard", 1.0f, .2f}, {"cl_flexpost", 3.0f, .15f}, {"cl_toter", 1.4f, .45f}, {"np_bin", 1.2f, .45f}, {"stop_", 1.4f, .30f}, {"lent_post", .8f, .1f}, {"rk_post", .8f, .1f}, {"cl_dock", .6f, .3f}, {"cone_sign", 2.0f, .3f}, {"cl_stand", 1.2f, .3f}, {"campus_lamp", .6f, .25f}, {"yd_lamp", .8f, .2f}, {"rp_lamp", .8f, .25f}};
    struct Post { vec2 p; float z; vec2 L; float reach; }; std::unordered_map<int64_t, std::vector<Post>> at; auto cell = [](float x, float y, int i = 0, int j = 0) { return int64_t(std::floor(x) + i) * 100003 + int64_t(std::floor(y) + j); }; int n = 0, stuck = 0;
    for (size_t k = 0; k < w.protos.size(); k++) {
        const std::string& s = w.protos[k].name; const Rule* r = nullptr; for (auto& q : R) if (s.rfind(q.name, 0) == 0) r = &q; const bool done = s.rfind("parking_rail_", 0) == 0; if (!r && !done) continue;
        for (Inst& i : w.inst[k]) { if (!done) i.ex[3] = leanOf({i.p.x, i.p.y}, i.yaw, r->most, nullptr); if (!i.ex[3]) continue; n++; at[cell(i.p.x, i.p.y)].push_back({{i.p.x, i.p.y}, i.p.z, leanFrom(i), done ? .15f : r->reach}); }
    }
    for (size_t k = 0; k < w.protos.size(); k++) {
        const std::string& s = w.protos[k].name; bool on = false; for (const char* q : {"cl_sticker", "cl_tag", "cl_flyer", "cl_sleeve"}) on |= s.rfind(q, 0) == 0; if (!on) continue;
        for (Inst& i : w.inst[k]) { const Post* b = nullptr; float m = 9; for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) if (auto it = at.find(cell(i.p.x, i.p.y, x, y)); it != at.end()) for (auto& q : it->second) { const float d = length(q.p - vec2{i.p.x, i.p.y}); if (d < q.reach && d < m && i.p.z > q.z - .1f && i.p.z < q.z + 4) { m = d; b = &q; } }
            if (b) { i.p.x += b->L.x * (i.p.z - b->z); i.p.y += b->L.y * (i.p.z - b->z); stuck++; } }
    }
    // What is not bolted down never stands square to the wall or the table for long: turned by a few degrees where it stands, most of them little, some of them clearly.
    struct Loose { const char* name; float turn /* degrees at most */, lean; }; static const Loose Q[] = {{"trash_campus", 7, .9f}, {"trash_nyc", 7, 1.2f}, {"cart_bin", 5, 0}, {"rv_bin", 6, .8f}, {"cl_toter", 6, 0}, {"tub_slat", 4, 0}, {"rv_tub", 4, 0}, {"sw_tub", 4, 0}, {"pz_tub", 4, 0}, {"dg_tub_warm", 4, 0}, {"bc_chair", 16, 0}, {"tb_chair", 10, 0}, {"fu_chair", 8, 0}, {"cone_sign", 9, 0}}; int turned = 0;
    std::unordered_map<int64_t, std::vector<vec2>> row; for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("trash_", 0) == 0 || w.protos[k].name == "cart_bin" || w.protos[k].name == "cl_toter") for (Inst& i : w.inst[k]) row[cell(i.p.x, i.p.y)].push_back({i.p.x, i.p.y});
    auto inRow = [&](vec3 p) { for (int x = -1; x < 2; x++) for (int y = -1; y < 2; y++) if (auto it = row.find(cell(p.x, p.y, x, y)); it != row.end()) for (vec2 q : it->second) { const float d = length(q - vec2{p.x, p.y}); if (d > .05f && d < .85f) return true; } return false; };      // bins side by side have a hand between them: turned like the others their corners went into each other
    for (size_t k = 0; k < w.protos.size(); k++) for (auto& q : Q) if (w.protos[k].name.rfind(q.name, 0) == 0) for (Inst& i : w.inst[k]) {
        const int x = int(std::lround(i.p.x * 20)), y = int(std::lround(i.p.y * 20)); const float h = 2 * hashf(x * 3 + 7, y) - 1; i.yaw += h * (.35f + .65f * h * h) * q.turn * (inRow(i.p) ? .2f : 1.f) * PI / 180; if (q.lean > 0 && !i.ex[3] && i.hw < 50) i.ex[3] = leanOf({i.p.x, i.p.y}, i.yaw, q.lean * (inRow(i.p) ? .25f : 1.f), nullptr); turned++; }
    // Round baskets in a row keep three centimetres of air between their rims: those set or pushed closer go apart along the line that joins them, each by half of what is missing.
    struct Can { Inst* i; float r; vec2 from; }; std::vector<Can> cans; for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("trash_", 0) == 0) { float r = 0; for (auto& v : w.protos[k].lod[0].v) r = std::max(r, std::hypot(v.p.x, v.p.y)); if (r > .2f && r < .6f) for (Inst& i : w.inst[k]) cans.push_back({&i, r * i.scale, {i.p.x, i.p.y}}); }
    std::vector<std::pair<size_t, size_t>> pairs; for (size_t a = 0; a < cans.size(); a++) for (size_t b = a + 1; b < cans.size(); b++) { const vec3 d = cans[b].i->p - cans[a].i->p; if (std::fabs(d.x) < 1.2f && std::fabs(d.y) < 1.2f && std::fabs(d.z) < .4f) pairs.push_back({a, b}); }
    for (int turn = 0; turn < 8; turn++) for (auto& q : pairs) { Can &a = cans[q.first], &b = cans[q.second]; const vec2 d{b.i->p.x - a.i->p.x, b.i->p.y - a.i->p.y}; const float l = length(d), miss = a.r + b.r + .035f - l; if (miss <= 0 || miss > .25f || l < .2f) continue; const vec2 s = d * (miss * .5f / l); a.i->p.x -= s.x; a.i->p.y -= s.y; b.i->p.x += s.x; b.i->p.y += s.y; }
    int apart = 0; float most = 0, wide = 0; for (auto& c : cans) { const float l = length(vec2{c.i->p.x, c.i->p.y} - c.from); if (l > .001f) apart++; most = std::max(most, l); wide = std::max(wide, c.r); } fprintf(stderr, "bins in rows: %d of %zu set apart, by %.3f m at most; the widest is %.2f m across\n", apart, cans.size(), most, wide * 2);
    fprintf(stderr, "out of plumb: %d posts, boxes and bins, with %d things stuck to them; %d loose things turned a little\n", n, stuck, turned);
}
