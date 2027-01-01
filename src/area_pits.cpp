// Nothing stands in the earth of a street tree: hydrants, meters, sign posts and boxes that the city's lists put inside the frame of a pit move along the kerb to its nearer end.
// And a tree that grows out of a lawn has no pit with a guard: those are taken away again, for some lawns are laid only after the streets.
#include "campus.h"
#include <unordered_map>
bool onBroadway(float x, float y); void stickersAlong(World& w, const Inst& box, vec3 by);      // area_clutter.cpp
namespace {
// the material of the uppermost ground at each place, -1: none
std::vector<int> groundAt(const World& w, const std::vector<vec2>& P) {
    auto key = [](int i, int j) { return j * 4096 + i; }; auto c8 = [](float x) { return int(std::floor(x / 8)); }; std::unordered_map<int, std::vector<uint32_t>> at; for (size_t k = 0; k < P.size(); k++) at[key(c8(P[k].x), c8(P[k].y))].push_back(uint32_t(k));
    std::vector<int> mat(P.size(), -1); std::vector<float> top(P.size(), -1e9f), base(P.size()); for (size_t k = 0; k < P.size(); k++) base[k] = w.groundZ(P[k].x, P[k].y); auto& V = w.st.v; auto& I = w.st.i;
    for (size_t k = 0; k + 2 < I.size(); k += 3) {
        const vec3 a = V[I[k]].p, b = V[I[k + 1]].p, c = V[I[k + 2]].p, n = cross(b - a, c - a); if (std::fabs(n.z) < .01f || std::fabs(n.z) < .8f * length(n)) continue; const vec3 lo = vmin(a, vmin(b, c)), hi = vmax(a, vmax(b, c));
        for (int j = c8(lo.y); j <= c8(hi.y); j++) for (int i = c8(lo.x); i <= c8(hi.x); i++) { auto it = at.find(key(i, j)); if (it == at.end()) continue;
            for (uint32_t q : it->second) { const vec2 p = P[q]; const float u = ((p.x - a.x) * (c.y - a.y) - (p.y - a.y) * (c.x - a.x)) / n.z, v = ((b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)) / n.z; if (u < 0 || v < 0 || u + v > 1) continue;
                const float z = a.z + (b.z - a.z) * u + (c.z - a.z) * v; if (std::fabs(z - base[q]) < 2.5f && z > top[q]) { top[q] = z; mat[q] = V[I[k]].mat; } } } }
    return mat;
}
int offLawns(World& w) {
    std::vector<vec2> P; auto pit = [&](size_t k) { return w.protos[k].name.rfind("planter_tree_pit", 0) == 0; }; for (size_t k = 0; k < w.protos.size(); k++) if (pit(k)) for (auto& i : w.inst[k]) P.push_back({i.p.x, i.p.y});
    const auto mat = groundAt(w, P); size_t q = 0; int n = 0; for (size_t k = 0; k < w.protos.size(); k++) if (pit(k)) { auto& I = w.inst[k]; size_t to = 0; for (size_t i = 0; i < I.size(); i++, q++) { if (getenv("PITS")) fprintf(stderr, "ground of pit %.1f %.1f: %d\n", P[q].x, P[q].y, mat[q]); if (mat[q] == M_LAWN || mat[q] == M_IVY || mat[q] == M_LITTER) { if (getenv("PITS")) fprintf(stderr, "offlawn %.1f %.1f\n", P[q].x, P[q].y); n++; continue; } I[to++] = I[i]; } I.resize(to); }
    return n;
}
// What gives a pit away as grown and not laid: roots that come out of the trunk and dive into the earth, leaves blown against the edging, now and then a cup or a paper. c, u: middle and long side, X and Y: half its size
void dress(World& w, vec2 c, vec2 u, float X, float Y, float s) {
    const vec3* tree = nullptr; float dbh = .3f; for (auto& t : w.trees) if (std::fabs(t.p.x - c.x) < 1 && std::fabs(t.p.y - c.y) < 1) { tree = &t.p; dbh = t.dbh; break; } const vec2 v{-u.y, u.x}, o = tree ? vec2{tree->x, tree->y} : c; Rng g{uint64_t(uint32_t(int(c.x * 7))) * 73856093u ^ uint64_t(uint32_t(int(c.y * 7))) * 19349663u}; g.f(); MeshBuilder& b = w.st; b.frame({0, 0, 0});
    auto Z = [&](vec2 p) { return w.groundZ(p.x, p.y); }; auto in = [&](vec2 p, float m) { const vec2 q = p - c; return std::fabs(dot(q, u)) < X - m && std::fabs(dot(q, v)) < Y - m; }; auto heap = [&](vec2 p) { const vec2 q = p - c; const float r = std::max(std::fabs(dot(q, u)) / X, std::fabs(dot(q, v)) / Y); return (.012f + .075f * std::max(0.f, 1 - r * r)) * s; };
    if (tree && dbh > .18f && std::fabs(c.x) < 330 && c.y > -640 && c.y < 520) /* 1600 pits: beyond this nobody stands before them */ { const int n = 2 + g.i(3); float a0 = g.f() * 6.28f; for (int k = 0; k < n; k++) { a0 += 6.28f / float(n) + g.range(-.5f, .5f); const float L = g.range(.45f, 1.05f), r0 = std::min(.055f, dbh * .13f) * g.range(.7f, 1.2f); float a = a0; vec2 p = o + vec2{std::cos(a), std::sin(a)} * (dbh * .42f); vec3 was; float rw = 0; const int S = 5; const uint8_t q = uint8_t(150 + g.i(50)); b.tint = {q, uint8_t(q - 10), uint8_t(q - 20)};
        for (int i = 0; i <= S; i++) { const float t = float(i) / S, r = r0 * (1 - .72f * t); const vec3 now{p.x, p.y, Z(p) + heap(p) + r * mixf(.75f, -1.05f, t * t) + .010f * std::sin(t * 9 + a0)}; if (i) b.cyl(was, now, rw, r, 5, M_BARK_ROUGH, false); was = now; rw = r; a += g.range(-.30f, .30f); const vec2 to = p + vec2{std::cos(a), std::sin(a)} * (L / S); if (!in(to, .10f)) { b.cyl(now, now + vec3{std::cos(a) * .04f, std::sin(a) * .04f, -.07f}, r, r * .8f, 5, M_BARK_ROUGH, false); break; } p = to; } } b.tint = {}; }
    if (const int lf = w.proto("leaf_drift"); lf >= 0) for (int k = 0, n = 3 + g.i(4); k < n; k++) { const float h = .32f + .30f * g.f(); vec2 p = c + u * ((k & 1 ? 1.f : -1.f) * (X - h * .75f) * g.range(.35f, 1)) + v * ((Y - h * .75f) * (g.f() < .5f ? -1.f : 1.f) * g.range(.4f, 1)); const uint8_t q = uint8_t(140 + g.i(80)); w.put("leaf_drift", {p.x, p.y, Z(p) + heap(p) + .004f}, 6.28f * g.f(), 0, 0, {q, uint8_t(q - 14), uint8_t(q - 28)}, h, g.f()); }
    if (g.f() < .16f) { const bool cup = g.f() < .4f; const vec2 p = c + u * (X * g.range(-.7f, .7f)) + v * (Y * .6f * (g.f() < .5f ? -1.f : 1.f)); if (w.proto(cup ? "cl_cup" : "cl_paper") >= 0) w.put(cup ? "cl_cup" : "cl_paper", {p.x, p.y, Z(p) + heap(p)}, 6.28f * g.f(), 0, 0, {216, 212, 202}, cup ? .9f : .5f + .4f * g.f()); }
}
void build(World& w) {
    struct Pit { vec2 c, u; float s; }; std::vector<Pit> pits; int n = 0; const int grass = offLawns(w);
    for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("planter_tree_pit", 0) == 0) for (auto& i : w.inst[k]) pits.push_back({{i.p.x, i.p.y}, {std::cos(i.yaw), std::sin(i.yaw)}, i.scale});
    std::vector<Pit> all = pits; for (auto& t : w.trees) if (onBroadway(t.p.x, t.p.y) && t.p.y > -62 && (t.p.x < -156 || t.p.x > -124.8f)) all.push_back({{t.p.x, t.p.y}, {0, 1}, .95f});      // and the open ones of Broadway
    for (size_t k = 0; k < w.protos.size(); k++) { const std::string& s = w.protos[k].name; if (s.rfind("parking_rail_", 0) == 0) continue; /* their plates are drawn in place (area_streetsigns.cpp) and stayed hanging in the air */ if (s != "hydrant" && s != "muni_meter" && s != "parking_sign" && s != "mailbox" && s != "newsbox" && s != "bike_rack" && s != "trash_nyc" && s != "bw_drum" && s != "cl_basket" && s.rfind("parking_", 0) != 0) continue;
        for (auto& i : w.inst[k]) for (auto& p : all) { const vec2 d = vec2{i.p.x, i.p.y} - p.c; const float a = dot(d, p.u), b = d.x * -p.u.y + d.y * p.u.x, L = 1.35f * p.s; if (std::fabs(a) > L + .12f || std::fabs(b) > .85f * p.s) continue;
            const vec2 q = p.c + p.u * ((a < 0 ? -1 : 1) * (L + .38f)) + vec2{-p.u.y, p.u.x} * b; const vec3 by{q.x - i.p.x, q.y - i.p.y, w.groundZ(q.x, q.y) - w.groundZ(i.p.x, i.p.y)}; if (s == "mailbox") stickersAlong(w, i, by); i.p = i.p + by; n++; break; } }
    for (auto& p : pits) if (std::fabs(p.c.x) < 460 && p.c.y > -950 && p.c.y < 1000) dress(w, p.c, p.u, 1.30f * p.s, .70f * p.s, p.s);
    for (size_t k = 0; k < w.trees.size(); k++) { const auto& t = w.trees[k]; if (onBroadway(t.p.x, t.p.y) && t.p.y > -62 && (t.p.x < -156 || t.p.x > -124.8f)) dress(w, {t.p.x, t.p.y}, {0, 1}, 1.23f, .72f, .3f); }      // the open ones of Broadway: area_broadway.cpp
    fprintf(stderr, "tree pits: %zu, %d more would have stood on lawns, %d things beside them moved out\n", pits.size(), grass, n);
}
Own reg({}, build, 2);
}
void pitDress(World& w, vec2 c, vec2 u, float X, float Y) { dress(w, c, u, X, Y, 1); }      // for the open pits of area_p4streets.cpp
