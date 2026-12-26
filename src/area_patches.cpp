// Ground that the plan (tools/campus_layout.py) leaves out or lays at the wrong level, where one looked into a trench or saw the sky through it; found with `--holes` (holes.cpp).
// Each patch cuts what lies in its rectangle out of the ground and lays a new floor there. Faces between levels are drawn by buildGround().
#include "world.h"
#include <algorithm>
#include <cmath>
#include <string>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
void groundPatches(World& w) {
    typedef std::vector<vec3> Poly; auto cut = [](const Poly& t, float ax, float ay, float d, Poly& in, Poly& out) { in.clear(); out.clear(); for (size_t i = 0; i < t.size(); i++) { vec3 p = t[i], q = t[(i + 1) % t.size()]; float s = p.x * ax + p.y * ay - d, e = q.x * ax + q.y * ay - d; (s >= 0 ? out : in).push_back(p); if ((s >= 0) != (e >= 0)) { vec3 m = p + (q - p) * (s / (s - e)); in.push_back(m); out.push_back(m); } } };
    // floor of material `surf` over x0..x1, y0..y1, its height z(x, y); only ground lower than zTop is taken away. Laid in pieces of `st` metres
    auto patch = [&](const char* surf, float x0, float y0, float x1, float y1, const std::function<float(float, float)>& z, float zTop = 1e9f, float st = 3) {
        const float N[4][3] = {{-1, 0, -x0}, {1, 0, x1}, {0, -1, -y0}, {0, 1, y1}};
        for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk") continue; std::vector<SurfTri> keep; bool any = false; for (auto& t : kv.second) { const float ax = std::min({t.a.x, t.b.x, t.c.x}), bx = std::max({t.a.x, t.b.x, t.c.x}), ay = std::min({t.a.y, t.b.y, t.c.y}), by = std::max({t.a.y, t.b.y, t.c.y}); if (bx <= x0 + 1e-3f || ax >= x1 - 1e-3f || by <= y0 + 1e-3f || ay >= y1 - 1e-3f || std::min({t.a.z, t.b.z, t.c.z}) > zTop) { keep.push_back(t); continue; }
            Poly p{t.a, t.b, t.c}, in, out; std::vector<Poly> rest; for (auto& n : N) { cut(p, n[0], n[1], n[2], in, out); if (out.size() > 2) rest.push_back(out); p = in; if (p.size() < 3) break; } if (p.size() < 3) { keep.push_back(t); continue; } any = true;
            for (auto& r : rest) for (size_t i = 1; i + 1 < r.size(); i++) if (length(cross(r[i] - r[0], r[i + 1] - r[0])) > 1e-4f) keep.push_back({r[0], r[i], r[i + 1]}); } if (any) kv.second.swap(keep); }
        auto& S = w.ground[surf]; const int nx = std::max(1, int((x1 - x0) / st + .5f)), ny = std::max(1, int((y1 - y0) / st + .5f)); auto P = [&](int i, int j) { const float x = mixf(x0, x1, float(i) / nx), y = mixf(y0, y1, float(j) / ny); return vec3{x, y, z(x, y)}; };
        for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { S.push_back({P(i, j), P(i + 1, j), P(i + 1, j + 1)}); S.push_back({P(i, j), P(i + 1, j + 1), P(i, j + 1)}); }
    };
    // what lies in the rectangle as surface `from` becomes `to`; heights stay. For the slivers and scraps the union of the plan's polygons leaves between two surfaces
    auto merge = [&](const char* from, const char* to, float x0, float y0, float x1, float y1) {
        const float N[4][3] = {{-1, 0, -x0}, {1, 0, x1}, {0, -1, -y0}, {0, 1, y1}}; auto f = w.ground.find(from); if (f == w.ground.end()) return; std::vector<SurfTri> keep, moved;
        for (auto& t : f->second) { if (std::max({t.a.x, t.b.x, t.c.x}) <= x0 || std::min({t.a.x, t.b.x, t.c.x}) >= x1 || std::max({t.a.y, t.b.y, t.c.y}) <= y0 || std::min({t.a.y, t.b.y, t.c.y}) >= y1) { keep.push_back(t); continue; }
            Poly p{t.a, t.b, t.c}, in, out; auto fan = [](const Poly& r, std::vector<SurfTri>& o) { for (size_t i = 1; i + 1 < r.size(); i++) if (length(cross(r[i] - r[0], r[i + 1] - r[0])) > 1e-6f) o.push_back({r[0], r[i], r[i + 1]}); };
            for (auto& n : N) { cut(p, n[0], n[1], n[2], in, out); fan(out, keep); p = in; if (p.size() < 3) break; } fan(p, moved); }
        f->second.swap(keep); auto& S = w.ground[to]; S.insert(S.end(), moved.begin(), moved.end()); if (moved.empty()) fprintf(stderr, "patches: no %s to merge at %.1f %.1f\n", from, x0, y0);
    };
    auto beside = [&](float dx, float dy) { return [&w, dx, dy](float x, float y) { return w.groundZ(x + dx, y + dy); }; };      // as high as the ground a step to the side
    auto northOf = [&](float y0) { return [&w, y0](float x, float) { return w.groundZ(clampf(x, -50.9f, 49.9f), y0); }; };
    // behind the walls of Low Plaza the brick stopped a metre short of the parapet
    patch("brick", -51.0f, -49.6f, -22.4f, -48.5f, northOf(-48.45f), 45); patch("brick", 21.7f, -49.6f, 50.0f, -48.5f, northOf(-48.45f), 45); for (float y = -68.6f; y < -49.7f; y += 4) { const float e = std::min(y + 4, -49.6f); patch("brick", -51.0f, y, -50.55f, e, beside(-.55f, 0), 45); }
    // Kent's terrace meets the walk past Buell without a step, a band of pale stone across it (sept 664 to 672); campus_layout.py says the same for the next cook
    { auto z = [&w](float x, float y) { const float a = w.groundZ(x, -65.6f), b = std::min(a, w.groundZ(x, -61.1f)); return a + (b - a) * clampf((59 - x) / 2, 0, 1) * clampf((y + 65.5f) / 4.3f, 0, 1); }; std::vector<float> h; for (int i = 0; i <= 9; i++) for (int j = 0; j <= 4; j++) h.push_back(z(50.8f + 8.2f * i / 9, -65.5f + 4.3f * j / 4));
      auto at = [&](float x, float y) { const float u = clampf((x - 50.8f) / 8.2f * 9, 0, 8.999f), v = clampf((y + 65.5f) / 4.3f * 4, 0, 3.999f); const int i = int(u), j = int(v); const float a = u - i, b = v - j; const float* q = &h[size_t(i * 5 + j)]; return (q[0] * (1 - b) + q[1] * b) * (1 - a) + (q[5] * (1 - b) + q[6] * b) * a; }; patch("brick", 50.8f, -65.5f, 59.0f, -61.2f, at, 47, .95f); patch("palestone", 50.8f, -61.75f, 56.0f, -61.2f, at, 47, .95f); }
    // brick through the gap in the hedge before Hartley, up to its wire gate (sept 384, 386)
    // earth, not grass, under the hedges by the walk before Earl Hall (sept 1488)
    patch("mulch", -82.2f, 15.72f, -44.05f, 17.25f, [&w](float x, float) { return w.groundZ(x, 17.3f); }); patch("mulch", -55.23f, 9.0f, -53.98f, 13.98f, [&w](float, float y) { return w.groundZ(-53.9f, std::min(y, 13.9f)); }); patch("mulch", -53.98f, 13.02f, -44.0f, 13.98f, [&w](float x, float) { return w.groundZ(x, 12.95f); });
    patch("brick", 74.05f, -173.25f, 75.45f, -171.45f, [&w](float, float y) { return w.groundZ(75.7f, y); }, 45);
    // Uris: between the landings of the two ramps and the terrace, and the slit along their parapets
    auto ramp = [](float x, float) { return mixf(47.76f, 46.3f, clampf((std::fabs(x) - 25) / 15.4f, 0, 1)); }; for (int s = 0; s < 2; s++) { const float a = s ? 24.7f : -26.6f, b = s ? 26.8f : -24.3f; patch("concrete", a, 69.6f, b, 69.9f, ramp, 47); patch("concrete", s ? 24.7f : -40.2f, 67.7f, s ? 40.5f : -24.3f, 67.8f, ramp, 47); }
    // the head of the steps before Butler's west side and the pockets beside the lights at both ends of its long flight
    patch("brick", -48.0f, -120.65f, -42.3f, -120.0f, northOf(-119.95f), 41); patch("brick", -23.6f, -120.8f, -23.2f, -120.0f, northOf(-119.95f), 41.2f); patch("brick", 21.4f, -120.8f, 22.6f, -120.0f, northOf(-119.95f), 41.2f);
    // joints between Uris's coping and its east terrace, and along the paving east of Fairchild; a finger lower than the bands of stone that cross them
    // the strip between 116th Street's paving and the Law School's wall, open above the pit
    patch("yard", 150.2f, 20.0f, 163.4f, 23.2f, [](float x, float) { return 41.38f + .051f * (x - 154); }, 41.8f);
    patch("brick", 35.0f, 76.4f, 35.1f, 123.5f, [](float, float) { return 47.785f; }, 47); patch("bandx", 47.9f, 126.4f, 48.115f, 146.9f, [](float, float) { return 46.265f; }, 46.27f);
    // Morningside Drive beside the look-out at 112th Street: three cells of the pavement fell two metres below their neighbours
    { const auto south = beside(0, 0); std::vector<float> lo, hi; const float x0 = 366.2f, x1 = 373.7f, y0 = -435.3f, y1 = -432.2f; const int n = 13; for (int i = 0; i <= n; i++) { const float x = mixf(x0, x1, float(i) / n); lo.push_back(south(x, y0 - .05f)); hi.push_back(south(x, y1 + .05f)); }
      patch("sidewalk", x0, y0, x1, y1, [=](float x, float y) { const float u = clampf((x - x0) / (x1 - x0) * n, 0, n - .001f); const int i = int(u); const size_t k = size_t(i); return mixf(mixf(lo[k], lo[k + 1], u - i), mixf(hi[k], hi[k + 1], u - i), (y - y0) / (y1 - y0)) - .06f; }, 1e9f, .9f); }
    // --- scraps of one paving in another (owner's flags 59, 77, 79, 111 and what tools/floor_check.cpp lists beside them)
    struct M { const char *from, *to; float x0, y0, x1, y1; }; static const M SCRAPS[] = {
        {"brick", "aggregate", 58.8f, -14.6f, 59.3f, -13.4f}, {"brick", "aggregate", 61.6f, 11.9f, 62.4f, 12.7f}, {"brick", "concrete", 20.0f, 20.0f, 21.4f, 21.4f}, {"brick", "concrete", -101.8f, 134.4f, -99.4f, 135.1f}, {"brick", "concrete", -78.2f, 13.97f, -59.9f, 14.06f}, {"brick", "concrete", -54.1f, 124.1f, -53.6f, 124.3f},
        {"brick", "palestone", -78.9f, -145.52f, -76.9f, -145.43f}, {"brick", "palestone", -54.17f, 57.8f, -43.6f, 57.97f}, {"brick", "palestone", -54.17f, 57.8f, -54.03f, 61.9f}, {"palestone", "limestone", -94.4f, -144.57f, -72.9f, -144.48f}, {"palestone", "brick", -86.98f, 34.45f, -84.7f, 34.9f},
        {"plaza", "panel", -28.7f, 180.8f, -27.2f, 185.2f}, {"plaza", "panel", -36.2f, 180.9f, -35.95f, 184.1f}, {"plaza", "bandy", -53.2f, 125.2f, -52.95f, 127.25f},
        {"bandx", "bandy", -36.3f, 142.0f, -36.1f, 178.5f}, {"bandy", "bandx", -34.0f, 139.15f, -29.6f, 139.35f}, {"bandx", "bandy", 40.8f, 159.2f, 45.5f, 159.4f}, {"bandx", "bandy", -34.0f, 178.35f, -30.0f, 178.5f}, {"bandx", "bandy", -26.25f, 163.0f, -25.95f, 171.0f}, {"bandx", "bandy", 40.8f, 163.9f, 41.3f, 164.1f}, {"bandx", "bandr", 47.85f, 172.9f, 48.05f, 174.8f},
        {"brick", "hex", -10.0f, -129.4f, -9.3f, -128.5f}, {"brick", "limestone", 34.9f, 116.87f, 38.6f, 116.97f}, {"brick", "limestone", -38.6f, 116.87f, -34.9f, 116.97f}, {"palestone", "chapelwalk", 72.55f, 19.35f, 72.72f, 20.1f}, {"palestone", "chapelwalk", 99.95f, 19.35f, 100.45f, 20.1f}, {"plaza", "concrete", -60.05f, 124.15f, -53.55f, 124.42f}, {"bandy", "panel", 30.55f, 156.15f, 31.15f, 156.35f},
        {"yard", "bandx", 27.3f, 141.4f, 28.0f, 142.0f}, {"yard", "concrete", -20.2f, 141.0f, 23.0f, 153.0f}};
    for (auto& q : SCRAPS) merge(q.from, q.to, q.x0, q.y0, q.x1, q.y1);
    // the walk below the overhang of Fairchild, a hole in the city's plan: the slabs and bands of the plaza go on to a band of brick along the wall (tour 688, 704, kid 1176). It was a sheet laid over the ground, whose own bands and borders showed in it as black bars (77, 79, 80)
    { auto z = [](float, float) { return 46.28f; }; patch("panel", 49.15f, 127.41f, 51.15f, 161.2f, z); patch("bandx", 51.15f, 127.41f, 52.4f, 161.2f, z); for (vec2 q : {vec2{127.41f, 128.45f}, vec2{131.13f, 132.16f}, vec2{134.64f, 135.67f}, vec2{138.15f, 139.18f}, vec2{141.66f, 142.69f}, vec2{145.38f, 146.41f}, vec2{148.88f, 149.92f}, vec2{156.12f, 157.15f}, vec2{159.42f, 160.45f}}) patch("bandy", 48.0f, q.x, 52.4f, q.y, z); }
    // the walk along the Northwest Corner Building goes on level into the passage under it, one concrete (54); it stopped at a step of up to 6 cm
    patch("concrete", -98.4f, 184.0f, -90.6f, 185.36f, [](float x, float y) { return mixf(mixf(47.05f, 46.96f, clampf((x + 97.6f) / 2.4f, 0, 1)), 47.02f, clampf((y - 184) / 1.36f, 0, 1)); }, 1e9f, .8f);
    // beside the landing slabs of the two side stairs of Low Plaza: no sliver of stone along the eastern one, brick up to the foot of the pier at the western
    merge("palestone", "brick", 51.86f, -73.98f, 52.02f, -68.74f); patch("brick", -52.62f, -73.74f, -52.05f, -72.98f, [&w](float x, float) { return w.groundZ(x, -72.9f); });
    // the way to the steps of Philosophy: cast slabs up to the first step, beside it lawn and bushes against the wall, no path (113 to 115; kid 1750)
    { auto z = [&w](float x, float y) { return w.groundZ(clampf(x, 94.7f, 100.3f), clampf(y, -45.0f, -43.05f)); }; patch("concrete", 94.55f, -44.0f, 96.2f, -42.98f, z, 1e9f, .8f); patch("lawn", 94.62f, -45.1f, 98.4f, -43.99f, z, 1e9f, .8f); patch("mulch", 98.4f, -45.1f, 100.4f, -43.99f, z, 1e9f, .8f); }
    w.buildGroundIndex();
}
// Light wells and sunk yards between houses that had no floor, and a wall in Riverside Park that ended above the earth. Found with --holes; each a face or two, the parts that lie under the houses are never seen
void pitFloors(MeshBuilder& b) {
    b.frame({0, 0, 0}); b.tint = {186, 182, 175}; auto flat = [&](float x0, float y0, float x1, float y1, float zw, float ze) { b.quad({x0, y0, zw}, {x1, y0, ze}, {x1, y1, ze}, {x0, y1, zw}, M_SLAB); };
    flat(462.6f, -73.0f, 470.7f, -62.3f, 8.16f, 8.16f); b.quad({464.5f, -63.6f, 8.1f}, {464.5f, -62.2f, 8.1f}, {464.5f, -62.2f, 9.93f}, {464.5f, -63.6f, 9.93f}, M_CONCRETE);      // light well south of the yard on Manhattan Avenue
    flat(153.6f, 9.0f, 161.2f, 19.4f, 41.38f, 41.80f); flat(160.8f, 9.0f, 167.0f, 25.2f, 41.76f, 42.0f);      // between the Law School's terrace and the house east of it
    flat(-223.0f, 233.9f, -213.8f, 236.4f, 34.93f, 34.93f);      // areaway at the south-west corner of the seminary
    b.tint = {152, 147, 140}; for (vec3 q : {vec3{-461.2f, -457.2f, 10.7f}, vec3{-457.2f, -455.2f, 10.0f}}) b.quad({-466.78f, q.x, 5.6f}, {-466.78f, q.y, 5.6f}, {-466.78f, q.y, q.z}, {-466.78f, q.x, q.z}, M_GRANITE); b.quad({-467.12f, -455.3f, 5.6f}, {-467.12f, -446.8f, 5.6f}, {-467.12f, -446.8f, 9.4f}, {-467.12f, -455.3f, 9.4f}, M_GRANITE);      // foot of the wall beside the steps at 108th Street
    b.tint = {};
}

// Where two pieces of ground meet that were cooked apart (the park and the street, a walk and a yard) they seldom end on the same corners or at the same height, and one looks through the step between them.
// Every edge that no second triangle shares gets a face down to the ground beside it, as far as that lies lower, or across a joint of less than a hand's width.
void groundRims(World& w, MeshBuilder& b) {
    bool groundAt(const World&, float, float, float&); bool overDeck(float, float); struct Rim { vec3 a, b, c; bool soft; int n = 0; }; std::vector<Rim> R; std::unordered_map<uint64_t, Rim> E; E.reserve(200000);
    auto key = [](vec3 p) { return uint64_t(uint32_t(int(std::lround(p.x * 50)) + 100000)) << 20 | uint32_t(int(std::lround(p.y * 50)) + 100000); };
    for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk") continue; const bool soft = kv.first == "yard" || kv.first == "parkgrass" || kv.first == "lawn" || kv.first == "ivy" || kv.first == "mulch" || kv.first == "leafbed" || kv.first == "litter" || kv.first == "parkpath";
        for (auto& t : kv.second) { if (t.a.x < -475 || t.a.x > 485 || t.a.y < -495 || t.a.y > 690) continue; const vec3 q[3] = {t.a, t.b, t.c}; for (int k = 0; k < 3; k++) { const vec3 A = q[k], B = q[(k + 1) % 3]; const uint64_t i = key(A), j = key(B); if (i == j) continue; auto& e = E[(i < j ? i : j) * 1000003u ^ (i < j ? j : i)]; if (!e.n++) { e.a = A, e.b = B, e.c = q[(k + 2) % 3], e.soft = soft; continue; }
                if (A.x > -135 && A.x < 235 && A.y > -275 && A.y < 215) continue;      // there the plan's own steps are drawn (world.cpp)
                const bool same = key(e.a) == i; if (std::fabs((same ? e.a.z : e.b.z) - A.z) > .012f || std::fabs((same ? e.b.z : e.a.z) - B.z) > .012f) { Rim o; o.a = A, o.b = B, o.c = q[(k + 2) % 3], o.soft = soft; R.push_back(o); R.push_back(e); } } } }
    for (auto& e : E) if (e.second.n == 1) R.push_back(e.second); std::vector<std::vector<vec3>> out(R.size());
    parallelFor(int(R.size()), [&](int r) { const Rim& e = R[size_t(r)]; const vec2 d{e.b.x - e.a.x, e.b.y - e.a.y}; const float L = length(d); if (L < .03f) return; vec2 n{d.y / L, -d.x / L}; if (n.x * (e.c.x - e.a.x) + n.y * (e.c.y - e.a.y) > 0) n = {-n.x, -n.y}; const int N = std::max(1, int(L / 2.5f + .5f));
        for (int i = 0; i < N; i++) { const vec3 A = e.a + (e.b - e.a) * (float(i) / N), B = e.a + (e.b - e.a) * (float(i + 1) / N); float dz[3], gap = 0; int hit = 0; bool deck = false; for (int k = 0; k < 3; k++) { const vec3 p = A + (B - A) * (.08f + .42f * k); dz[k] = -9; deck = deck || overDeck(p.x, p.y); for (float o : {.015f, .05f, .10f}) { float g; if (!groundAt(w, p.x + n.x * o, p.y + n.y * o, g)) continue; dz[k] = p.z - g; if (o > .02f) gap = std::max(gap, o); hit++; break; } }
            if (deck || !hit) continue; float hi = std::max({dz[0], dz[1], dz[2]}), lo = 9; for (float z : dz) if (z > -8) lo = std::min(lo, z); if (hi > 1.5f || (hi < .012f && gap == 0) || hi < 0) continue; for (float& z : dz) if (z < -8) z = hi; const float da = std::max({dz[0], dz[0] * 1.2f - dz[1] * .2f, 0.f}) + .02f, db = std::max({dz[2], dz[2] * 1.2f - dz[1] * .2f, 0.f}) + .02f, m = dz[1] - (dz[0] + dz[2]) / 2 > .03f ? dz[1] - (dz[0] + dz[2]) / 2 : 0;
            const vec3 o{n.x * gap, n.y * gap, 0}; auto& v = out[size_t(r)]; const vec3 in{-n.x * .01f, -n.y * .01f, -.003f}; /* a finger behind a kerb that has its own face */ v.insert(v.end(), {A + in, A + o - vec3{0, 0, da + m}, B + o - vec3{0, 0, db + m}, B + in}); } }, 256);
    size_t n = 0; for (size_t r = 0; r < R.size(); r++) for (size_t k = 0; k + 3 < out[r].size(); k += 4) { auto& v = out[r]; if (R[r].soft) { b.tint = {150, 138, 124}; b.quad(v[k], v[k + 1], v[k + 2], v[k + 3], M_SOIL); } else { b.tint = {214, 210, 204}; b.quad(v[k], v[k + 1], v[k + 2], v[k + 3], M_CONCRETE); } n++; } b.tint = {};
    pitFloors(b); b.frame({0, 0, 0}); b.tint = {206, 200, 192}; b.box({-118.72f, -120.88f, 39.25f}, {-118.40f, -120.05f, 39.895f}, M_GRANITE); b.tint = {};      // the end of the granite band above the pavement of Broadway stood hollow
    fprintf(stderr, "rims: %zu single edges, %zu faces\n", R.size(), n);
}
