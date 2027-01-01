// Ground that the plan (tools/campus_layout.py) leaves out or lays at the wrong level, where one looked into a trench or saw the sky through it; found with `--holes` (holes.cpp).
// Those on the campus stand in tools/paving_plan.py, which makes the plan of the campus; here are the few beyond it. Each patch cuts what lies in its rectangle out of the ground and lays a new floor there. Faces between levels are drawn by buildGround().
#include "world.h"
#include "bays.h"
#include <algorithm>
#include <cmath>
#include <string>
#include <cstdio>
#include <cstdlib>
#include <set>
#include <unordered_map>
// Before Pupin the paving plan has the old state (kid 940 to 1072): bricks along the whole front, the deck ending at a slope 10 m before the wall. The newer films (tour 522, feb21 586, drone1 186, drone2 330)
// have boards up to the wall and only a mat of new red bricks before the doors, 8.95 x 3.4 m, with grey plates on three sides; the plates along the concrete before the Northwest Corner Building turn the corner and run up to the wall.
static void pupinDeck(World& w) {
    const float XW = -88.42f, XM = -83.3f, XE = -36.26f, YA = 171.45f, YB = 175.7f, YE = 184, P = .55f, AX0 = -67.15f, AX1 = -58.2f, AY0 = 173.4f, PY = 180.55f;
    static const char* const S[] = {"plaza", "deckew", "platex", "platey", "pupinpav"}; std::vector<SurfTri> old; std::set<int> X, Y; auto mm = [](float v) { return int(std::lround(v * 1000)); };
    auto inside = [&](float x, float y) { return x > XW && x < XE && y > (x < XM ? YB : YA) && y < YE; };
    // every old triangle is cut along the two rectangles: the rest outside stays, what lies inside is laid anew
    using Poly = std::vector<vec3>; auto halve = [](const Poly& p, int ax, float at, Poly& lo, Poly& hi) { auto g = [&](vec3 q) { return (ax ? q.y : q.x) - at; }; for (size_t i = 0; i < p.size(); i++) { const vec3 a = p[i], b = p[(i + 1) % p.size()]; const float u = g(a), v = g(b); if (u <= 0) lo.push_back(a); if (u >= 0) hi.push_back(a); if (u * v < 0) { const vec3 m = a + (b - a) * (u / (u - v)); lo.push_back(m); hi.push_back(m); } } };
    auto fan = [](const Poly& p, std::vector<SurfTri>& o) { for (size_t i = 1; i + 1 < p.size(); i++) { const vec3 a = p[i] - p[0], b = p[i + 1] - p[0]; if (std::fabs(a.x * b.y - a.y * b.x) > 1e-6f) o.push_back({p[0], p[i], p[i + 1]}); } };
    for (const char* n : S) { auto it = w.ground.find(n); if (it == w.ground.end()) continue; auto& v = it->second; std::vector<SurfTri> keep; keep.reserve(v.size()); for (auto& t : v) {
            if (std::max({t.a.x, t.b.x, t.c.x}) <= XW || std::min({t.a.x, t.b.x, t.c.x}) >= XE || std::max({t.a.y, t.b.y, t.c.y}) <= YA || std::min({t.a.y, t.b.y, t.c.y}) >= YE || t.a.z < 46) { keep.push_back(t); continue; }
            std::vector<Poly> now{{t.a, t.b, t.c}}; auto cut = [&](int ax, float at) { std::vector<Poly> o; for (auto& p : now) { Poly q[2]; halve(p, ax, at, q[0], q[1]); for (auto& r : q) if (r.size() > 2) o.push_back(r); } now.swap(o); }; cut(0, XW); cut(0, XM); cut(0, XE); cut(1, YA); cut(1, YB); cut(1, YE);
            std::vector<SurfTri> out, in; for (auto& p : now) { vec3 c{0, 0, 0}; for (vec3 q : p) c = c + q; c = c * (1.f / p.size()); fan(p, inside(c.x, c.y) ? in : out); } if (in.empty()) { keep.push_back(t); continue; } keep.insert(keep.end(), out.begin(), out.end()); for (auto& q : in) { old.push_back(q); for (vec3 c : {q.a, q.b, q.c}) X.insert(mm(c.x)), Y.insert(mm(c.y)); } } v.swap(keep); }
    if (old.size() < 50) { fprintf(stderr, "Pupin: the ground before it is not the one this was drawn for, left as it is\n"); auto& v = w.ground["pupinpav"]; v.insert(v.end(), old.begin(), old.end()); return; }
    auto was = [&](float x, float y) { float best = 1e9f, z = 46.9f; for (auto& t : old) { const float d = (t.b.x - t.a.x) * (t.c.y - t.a.y) - (t.b.y - t.a.y) * (t.c.x - t.a.x); if (std::fabs(d) < 1e-7f) continue; const float u = ((x - t.a.x) * (t.c.y - t.a.y) - (y - t.a.y) * (t.c.x - t.a.x)) / d, v = ((t.b.x - t.a.x) * (y - t.a.y) - (t.b.y - t.a.y) * (x - t.a.x)) / d, o = std::max({-u, -v, u + v - 1, 0.f}); if (o < best) best = o, z = t.a.z + (t.b.z - t.a.z) * u + (t.c.z - t.a.z) * v; if (best == 0) break; } return vec2{z, best}; };
    const auto deck = [&](float x) { return x < XM ? was(x, YB + .001f).x : was(x, YA + .001f).x; }; auto wall = [](float x) { return x < -77 || x > -48.7f ? 179.9f : 182.98f; }; auto porch = [](float x, float y) { return x > -67.4f && x < -52.1f && y > (x < -58.4f ? 176.05f : 177.55f); };
    // up from the plates in two slopes, as at the other edges of the deck
    auto rise = [](float z0, float d, float hi, float z1) { return d < .55f ? mixf(z0, z1, d / .55f) : mixf(z1, hi, clampf((d - .55f) / 1.15f, 0, 1)); };
    auto level = [&](float x, float y, bool under) { if (under) return 46.90f; const float hi = deck(x); if (x < XM && y < 177.4f && x <= XW + .002f) return was(x, y).x; float z = hi; { const float dx = std::max(0.f, x - XW), dy = std::max(0.f, 177.4f - y), d = std::sqrt(dx * dx + dy * dy); z = std::min(z, rise(46.932f, d, hi, 46.943f)); }
        { const float e = was(XE - .001f, std::min(y, 181.f)).x; z = std::min(z, rise(e, XE - x, hi, 46.915f)); } { const float dx = std::max({0.f, AX0 - x, x - AX1}), dy = std::max(0.f, AY0 - y), d = std::max(dx, dy); z = std::min(z, d <= 0 ? 46.90f : d < P ? mixf(46.90f, 46.955f, d / P) : mixf(46.955f, hi, clampf((d - P) / .75f, 0, 1))); } return z; };
    for (float v : {XW, XW + P, XW + 1.7f, XM, AX0 - P - .75f, AX0 - P, AX0, AX1, AX1 + P, AX1 + P + .75f, XE - 1.7f, XE - P, XE, -77.f, -48.7f, -67.4f, -58.4f, -52.1f}) X.insert(mm(v)); for (float v : {YA, YB, YE, AY0 - P - .75f, AY0 - P, AY0, 176.85f, 177.4f, 179.9f, 182.98f, 176.05f, 177.55f}) Y.insert(mm(v));
    auto cuts = [](const std::set<int>& in, int lo, int hi) { std::vector<float> o; int last = -1 << 30; for (int v : in) if (v >= lo && v <= hi) { if (v - last < 4 && !o.empty()) continue; if (!o.empty()) { const int n = (v - last) / 1300; for (int k = 1; k <= n; k++) o.push_back((last + (v - last) * float(k) / (n + 1)) * .001f); } o.push_back(v * .001f); last = v; } return o; };
    const auto cx = cuts(X, mm(XW), mm(XE)), cy = cuts(Y, mm(YA), mm(YE)); int laid = 0;
    for (size_t i = 0; i + 1 < cx.size(); i++) for (size_t j = 0; j + 1 < cy.size(); j++) { const float x0 = cx[i], x1 = cx[i + 1], y0 = cy[j], y1 = cy[j + 1], x = (x0 + x1) / 2, y = (y0 + y1) / 2; if (!inside(x, y) || was(x, y).y > 1e-4f) continue; const bool under = y > wall(x) || porch(x, y), mat = x > AX0 && x < AX1 && y > AY0;
        const char* n = under || mat ? "pupinpav" : x > AX0 - P && x < AX1 + P && y > AY0 - P ? (y < AY0 ? "platex" : "platey") : x < XW + P && y > 177.4f - P && y < PY ? "platey" : x > XE - P ? "platey" : "plaza"; auto V = [&](float a, float b) { return vec3{a, b, level(a, b, under)}; }; auto& g = w.ground[n]; g.push_back({V(x0, y0), V(x1, y0), V(x1, y1)}); g.push_back({V(x0, y0), V(x1, y1), V(x0, y1)}); laid++; }
    // the walk along the Northwest Corner Building is one pale sheet
    { auto& c = w.ground["concrete"]; auto& p = w.ground["panel"]; std::vector<SurfTri> keep; keep.reserve(c.size()); for (auto& t : c) { const vec3 m = (t.a + t.b + t.c) * (1 / 3.f); (m.x > -98.5f && m.x < -88.3f && m.y > 139.3f && m.y < 185.5f && m.z > 46 ? p : keep).push_back(t); } c.swap(keep); }
    fprintf(stderr, "Pupin: boards up to the wall, %d pieces\n", laid); w.buildGroundIndex();
}
void groundPatches(World& w) {
    pupinDeck(w);
    typedef std::vector<vec3> Poly; auto cut = [](const Poly& t, float ax, float ay, float d, Poly& in, Poly& out) { in.clear(); out.clear(); for (size_t i = 0; i < t.size(); i++) { vec3 p = t[i], q = t[(i + 1) % t.size()]; float s = p.x * ax + p.y * ay - d, e = q.x * ax + q.y * ay - d; (s >= 0 ? out : in).push_back(p); if ((s >= 0) != (e >= 0)) { vec3 m = p + (q - p) * (s / (s - e)); in.push_back(m); out.push_back(m); } } };
    // floor of material `surf` over x0..x1, y0..y1, its height z(x, y); only ground lower than zTop is taken away. Laid in pieces of `st` metres
    auto patch = [&](const char* surf, float x0, float y0, float x1, float y1, const std::function<float(float, float)>& z, float zTop = 1e9f, float st = 3) {
        const float N[4][3] = {{-1, 0, -x0}, {1, 0, x1}, {0, -1, -y0}, {0, 1, y1}};
        for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk") continue; std::vector<SurfTri> keep; bool any = false; for (auto& t : kv.second) { const float ax = std::min({t.a.x, t.b.x, t.c.x}), bx = std::max({t.a.x, t.b.x, t.c.x}), ay = std::min({t.a.y, t.b.y, t.c.y}), by = std::max({t.a.y, t.b.y, t.c.y}); if (bx <= x0 + 1e-3f || ax >= x1 - 1e-3f || by <= y0 + 1e-3f || ay >= y1 - 1e-3f || std::min({t.a.z, t.b.z, t.c.z}) > zTop) { keep.push_back(t); continue; }
            Poly p{t.a, t.b, t.c}, in, out; std::vector<Poly> rest; for (auto& n : N) { cut(p, n[0], n[1], n[2], in, out); if (out.size() > 2) rest.push_back(out); p = in; if (p.size() < 3) break; } if (p.size() < 3) { keep.push_back(t); continue; } any = true;
            for (auto& r : rest) for (size_t i = 1; i + 1 < r.size(); i++) if (length(cross(r[i] - r[0], r[i + 1] - r[0])) > 1e-4f) keep.push_back({r[0], r[i], r[i + 1]}); } if (any) kv.second.swap(keep); }
        if (!surf) return; auto& S = w.ground[surf]; const int nx = std::max(1, int((x1 - x0) / st + .5f)), ny = std::max(1, int((y1 - y0) / st + .5f)); auto P = [&](int i, int j) { const float x = mixf(x0, x1, float(i) / nx), y = mixf(y0, y1, float(j) / ny); return vec3{x, y, z(x, y)}; };
        for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { S.push_back({P(i, j), P(i + 1, j), P(i + 1, j + 1)}); S.push_back({P(i, j), P(i + 1, j + 1), P(i, j + 1)}); }
    };
    auto beside = [&](float dx, float dy) { return [&w, dx, dy](float x, float y) { return w.groundZ(x + dx, y + dy); }; };      // as high as the ground a step to the side
    // the walk to Kent's steps is 1.95 m wide and spreads before the lowest step; its marble benches, and the one before Philosophy, stand on pads of the same concrete (kid 1742, 1772, 1776; drone2 362). The stone edges stand in features.json
    { const float z = w.groundZ(86.2f, -50.f); auto Z = [z](float, float) { return z; }; auto C = [&](float a, float b, float c, float d) { patch("concrete", a, b, c, d, Z, z + .3f); };
      C(85.2f, -58.6f, 87.15f, -45.6f); C(84.3f, -59.45f, 87.95f, -58.5f); C(87.15f, -56.7f, 87.6f, -56.2f); C(83.85f, -53.5f, 85.2f, -50.3f); C(87.15f, -53.5f, 88.45f, -50.3f); C(89.65f, -46.9f, 92.85f, -45.6f);
      for (int i = 0; i < 5; i++) { const float a = .08f * i, d = .4f - std::sqrt(.16f - (.36f - a) * (.36f - a)); C(85.2f - a - .08f, -45.6f - d, 85.2f - a, -45.6f); C(87.15f + a, -45.6f - d, 87.15f + a + .08f, -45.6f); } }      // outside the rounded corners
    for (float x : walkbay::X) for (int s = 0; s < 2; s++) { const float y = s ? walkbay::YS : walkbay::YN, o = s ? -.35f : .35f, d = s ? walkbay::DEEP : -walkbay::DEEP; patch("brick", x - walkbay::HALF, std::min(y, y + d), x + walkbay::HALF, std::max(y, y + d), [&w, y, o](float a, float) { return w.groundZ(a, y + o); }); }      // the floors of College Walk's benches: they fall with the walk
    // before Havemeyer: brick up to the pale border, which follows the steps round their corners (sept 1370); the slabs stand in features.json
    { const float z = w.groundZ(-86.f, 71.f); auto Z = [z](float, float) { return z; }; patch("brick", -92.32f, 72.17f, -80.38f, 76.2f, Z, z + .3f); for (vec4 q : {vec4{-91.51f, 72.55f, -81.f, 73.3f}, vec4{-91.51f, 73.3f, -90.8f, 75.1f}, vec4{-81.7f, 73.3f, -81.f, 75.1f}, vec4{-92.32f, 74.4f, -91.51f, 75.1f}, vec4{-81.f, 74.4f, -80.38f, 75.1f}}) patch("palestone", q.x, q.y, q.z, q.w, Z, z + .3f); }
    // the strip between 116th Street's paving and the Law School's wall, open above the pit
    for (vec4 q : {vec4{-54.94f, -138.87f, -50.45f, -138.72f}, vec4{-50.45f, -138.31f, -49.25f, -138.05f}}) { const float z = w.groundZ(-48.f, -138.f); patch("brick", q.x, q.y, q.z, q.w, [z](float, float) { return z; }, z + .3f); }      // bed south of Journalism
    // the bricks of the passage to Broadway end between the gate piers: before the dark door they ran out as a wedge over the sidewalk, before the piers and Lerner's corner a strip of 5 to 50 cm was left; the ground keeps its height
    auto same = [&w](float x, float y) { return w.groundZ(x, y); };
    for (vec4 q : {vec4{-118.9f, -189.40f, -117.98f, -187.40f}, vec4{-118.9f, -196.40f, -118.35f, -193.10f}}) patch("sidewalk", q.x, q.y, q.z, q.w, same, 38.05f, .5f);
    patch("sidewalk", -118.9f, -196.63f, -118.35f, -196.40f, [&w](float x, float) { return mixf(w.groundZ(-118.95f, -196.5f), w.groundZ(-118.30f, -196.5f), (x + 118.9f) / .55f); }, 38.05f);      // no ground at all was left there between Lerner's (b_lerner.cpp) and the plan's
    patch("sidewalk", -118.9f, -120.9f, -117.6f, -120.0f, same, 39.75f, .5f);      // the corner of Journalism: the flags of Broadway go straight to its wall, the bricks came round them in a tongue
    // Uris, east of the front: half a metre of the terrace was missing down to the ground of the campus, a slot of eight centimetres outside the wall and a hole behind it
    for (vec4 q : {vec4{24.21f, 70.30f, 24.70f, 72.20f}, vec4{24.21f, 72.70f, 24.70f, 75.14f}}) patch("brick", q.x, q.y, q.z, q.w, [](float, float) { return 47.80f; }, 47.f);
    patch("limestone", 24.21f, 69.80f, 24.70f, 70.30f, [](float, float) { return 47.80f; }, 47.f);
    patch("yard", 150.2f, 20.0f, 163.4f, 23.2f, [](float x, float) { return 41.38f + .051f * (x - 154); }, 41.8f);
    // Morningside Drive beside the look-out at 112th Street: three cells of the pavement fell two metres below their neighbours
    { const auto south = beside(0, 0); std::vector<float> lo, hi; const float x0 = 366.2f, x1 = 373.7f, y0 = -435.3f, y1 = -432.2f; const int n = 13; for (int i = 0; i <= n; i++) { const float x = mixf(x0, x1, float(i) / n); lo.push_back(south(x, y0 - .05f)); hi.push_back(south(x, y1 + .05f)); }
      patch("sidewalk", x0, y0, x1, y1, [=](float x, float y) { const float u = clampf((x - x0) / (x1 - x0) * n, 0, n - .001f); const int i = int(u); const size_t k = size_t(i); return mixf(mixf(lo[k], lo[k + 1], u - i), mixf(hi[k], hi[k + 1], u - i), (y - y0) / (y1 - y0)) - .06f; }, 1e9f, .9f); }
    // the steps behind the gate on 114th Street are five metres wide (area_southeast.cpp): the upper ground still ran along both sides of a narrower flight
    for (vec2 x : {vec2{44.20f, 45.32f}, vec2{48.98f, 49.55f}}) patch(nullptr, x.x, -259.55f, x.y, -254.70f, [](float, float) { return 0.f; });
    w.buildGroundIndex();
}
// The sunk yard on Manhattan Avenue: one wall from the light well to its northern end, set where the upper yard really ends and running down past the floor of the lower one
void sunkWall(const World& w, MeshBuilder& b) {
    bool groundAt(const World&, float, float, float&); std::vector<vec3> e; int found = 0;
    for (int k = 0; k <= 40; k++) { const float y = -63.6f + .34f * k; float x = 464.3f, z = 9.95f, g; while (x < 466.6f && groundAt(w, x, y, g) && g > 9.5f) { z = g; x += .02f; } const bool ok = x > 464.4f && x < 466.5f; found += ok; e.push_back({ok ? x - .04f : 464.49f, y, z - .004f}); }
    b.frame({0, 0, 0}); b.tint = {186, 182, 175}; for (size_t k = 0; k + 1 < e.size(); k++) { const vec3 p = e[k], q = e[k + 1]; b.quad({p.x, p.y, 8.0f}, {q.x, q.y, 8.0f}, q, p, M_CONCRETE); } b.tint = {};
    fprintf(stderr, "sunk yard: edge found at %d of %zu, x %.2f to %.2f\n", found, e.size(), e.front().x, e.back().x);
}
// Light wells and sunk yards between houses that had no floor, and a wall in Riverside Park that ended above the earth. Found with --holes; each a face or two, the parts that lie under the houses are never seen
void pitFloors(MeshBuilder& b) {
    b.frame({0, 0, 0}); b.tint = {186, 182, 175}; auto flat = [&](float x0, float y0, float x1, float y1, float zw, float ze) { b.quad({x0, y0, zw}, {x1, y0, ze}, {x1, y1, ze}, {x0, y1, zw}, M_SLAB); };
    flat(462.6f, -73.0f, 470.7f, -62.3f, 8.16f, 8.16f);      // light well south of the yard on Manhattan Avenue; its western wall: sunkWall
    flat(153.6f, 9.0f, 161.2f, 19.4f, 41.38f, 41.80f); flat(160.8f, 9.0f, 167.0f, 25.2f, 41.76f, 42.0f);      // between the Law School's terrace and the house east of it
    flat(-223.0f, 233.9f, -213.8f, 236.4f, 34.93f, 34.93f);      // areaway at the south-west corner of the seminary
    b.tint = {152, 147, 140}; for (vec3 q : {vec3{-461.2f, -457.2f, 10.7f}, vec3{-457.2f, -454.4f, 10.0f}}) b.quad({-466.78f, q.x, 5.6f}, {-466.78f, q.y, 5.6f}, {-466.78f, q.y, q.z}, {-466.78f, q.x, q.z}, M_GRANITE); b.quad({-467.12f, -455.9f, 5.6f}, {-467.12f, -444.6f, 5.6f}, {-467.12f, -444.6f, 9.4f}, {-467.12f, -455.9f, 9.4f}, M_GRANITE);      // foot of the wall beside the steps at 108th Street; the sheets lap, or one looks between them and past their end
    b.tint = {};
}

// A few patches of mend.bin took a height off a triangle without breadth, far beyond its corners: hair-thin pieces four metres long rose to 75 cm over the pavement (Morningside Drive at 117th Street), and groundRims hung a face under them
// down to the ground. A corner that is higher than all the ground round it, two to twenty centimetres away, comes down to what lies next to it. MENDLEVEL=0 leaves them, =1 names them.
void mendLevel(World& w, std::vector<SurfTri>& T) {
    bool groundAt(const World&, float, float, float&); const char* say = getenv("MENDLEVEL"); if (say && !std::atoi(say)) return; w.buildGroundIndex(); std::vector<uint8_t> low(T.size()); std::vector<float> by(T.size());
    parallelFor(int(T.size()), [&](int i) { for (vec3* p : {&T[size_t(i)].a, &T[size_t(i)].b, &T[size_t(i)].c}) { float top = -1e9f, next = -1e9f; for (float r : {.02f, .05f, .10f, .20f}) { for (int k = 0; k < 8 && top < p->z - .04f; k++) { const float a = .2f + k * PI / 4; float z; if (groundAt(w, p->x + r * std::cos(a), p->y + r * std::sin(a), z)) top = std::max(top, z); } if (next < -1e8f) next = top; }
        if (top < -1e8f || top >= p->z - .04f) continue; by[size_t(i)] = std::max(by[size_t(i)], p->z - next); low[size_t(i)] = 1; p->z = next; } }, 512);
    int n = 0; float most = 0; for (size_t i = 0; i < T.size(); i++) { n += low[i]; most = std::max(most, by[i]); if (low[i] && say) printf("mend lowered: %.2f %.2f %.2f by %.3f\n", T[i].a.x, T[i].a.y, T[i].a.z, by[i]); } fprintf(stderr, "mends: %d of %zu stood over the ground, by %.0f cm at most\n", n, T.size(), most * 100);
}

// Where two pieces of ground meet that were cooked apart (the park and the street, a walk and a yard) they seldom end on the same corners or at the same height, and one looks through the step between them.
// Every edge that no second triangle shares gets a face down to the ground beside it, as far as that lies lower, or across a joint of up to two hands' width; one of 4 to 15 mm in a road shows as a bright line.
bool kerbJoined(vec2 p);      // area_kerbjoins.cpp
void groundRims(World& w, MeshBuilder& b) {
    bool groundAt(const World&, float, float, float&); bool overDeck(float, float); struct Rim { vec3 a, b, c; bool soft; int n = 0; }; std::vector<Rim> R; std::unordered_map<uint64_t, Rim> E; E.reserve(200000);
    auto key = [](vec3 p) { return uint64_t(uint32_t(int(std::lround(p.x * 50)) + 100000)) << 20 | uint32_t(int(std::lround(p.y * 50)) + 100000); };
    for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk") continue; const bool soft = kv.first == "yard" || kv.first == "parkgrass" || kv.first == "lawn" || kv.first == "ivy" || kv.first == "mulch" || kv.first == "leafbed" || kv.first == "litter" || kv.first == "parkpath";
        for (auto& t : kv.second) { if (t.a.x < -475 || t.a.x > 485 || t.a.y < -495 || t.a.y > 690) continue; const vec3 q[3] = {t.a, t.b, t.c}; for (int k = 0; k < 3; k++) { const vec3 A = q[k], B = q[(k + 1) % 3]; const uint64_t i = key(A), j = key(B); if (i == j) continue; auto& e = E[(i < j ? i : j) * 1000003u ^ (i < j ? j : i)]; if (!e.n++) { e.a = A, e.b = B, e.c = q[(k + 2) % 3], e.soft = soft; continue; }
                if (A.x > -135 && A.x < 235 && A.y > -275 && A.y < 215) continue;      // there the plan's own steps are drawn (world.cpp)
                const bool same = key(e.a) == i; if (std::fabs((same ? e.a.z : e.b.z) - A.z) > .012f || std::fabs((same ? e.b.z : e.a.z) - B.z) > .012f) { Rim o; o.a = A, o.b = B, o.c = q[(k + 2) % 3], o.soft = soft; R.push_back(o); R.push_back(e); } } } }
    for (auto& e : E) if (e.second.n == 1) R.push_back(e.second);
    std::sort(R.begin(), R.end(), [](const Rim& p, const Rim& q) { const float a[9] = {p.a.x, p.a.y, p.a.z, p.b.x, p.b.y, p.b.z, p.c.x, p.c.y, p.c.z}, b[9] = {q.a.x, q.a.y, q.a.z, q.b.x, q.b.y, q.b.z, q.c.x, q.c.y, q.c.z}; return std::lexicographical_compare(a, a + 9, b, b + 9); });      // in the order of their places: the table's own order changes everywhere with anything that is laid anywhere (docs/COOKED_PIECES.md)
    std::vector<std::vector<vec3>> out(R.size());
    parallelFor(int(R.size()), [&](int r) { const Rim& e = R[size_t(r)]; const vec2 d{e.b.x - e.a.x, e.b.y - e.a.y}; const float L = length(d); if (L < .03f || (e.a.x < -310 && e.a.x > -345 && kerbJoined(vec2{(e.a.x + e.b.x) / 2, (e.a.y + e.b.y) / 2}))) return; vec2 n{d.y / L, -d.x / L}; if (n.x * (e.c.x - e.a.x) + n.y * (e.c.y - e.a.y) > 0) n = {-n.x, -n.y}; const int N = std::max(1, int(L / 2.5f + .5f));
        for (int i = 0; i < N; i++) { const vec3 A = e.a + (e.b - e.a) * (float(i) / N), B = e.a + (e.b - e.a) * (float(i + 1) / N); float dz[3], gap = 0; int hit = 0; bool deck = false; for (int k = 0; k < 3; k++) { const vec3 p = A + (B - A) * (.08f + .42f * k); dz[k] = -9; deck = deck || overDeck(p.x, p.y); for (float o : {.004f, .015f, .05f, .10f, .15f, .21f}) { float g; if (!groundAt(w, p.x + n.x * o, p.y + n.y * o, g)) continue; if (o > .11f && std::fabs(p.z - g) > .25f) break; dz[k] = p.z - g; if (o > .01f) gap = std::max(gap, o); hit++; break; } }
            if (deck || !hit) continue; float hi = std::max({dz[0], dz[1], dz[2]}), lo = 9; for (float z : dz) if (z > -8) lo = std::min(lo, z); if (hi > 1.5f || (hi < .012f && gap == 0) || hi < 0) continue; for (float& z : dz) if (z < -8) z = hi; const float da = std::max({dz[0], dz[0] * 1.2f - dz[1] * .2f, 0.f}) + .02f, db = std::max({dz[2], dz[2] * 1.2f - dz[1] * .2f, 0.f}) + .02f, m = dz[1] - (dz[0] + dz[2]) / 2 > .03f ? dz[1] - (dz[0] + dz[2]) / 2 : 0;
            const vec3 o{n.x * gap, n.y * gap, 0}; auto& v = out[size_t(r)]; const vec3 in{-n.x * .01f, -n.y * .01f, -.003f}; /* a finger behind a kerb that has its own face */ v.insert(v.end(), {A + in, A + o - vec3{0, 0, da + m}, B + o - vec3{0, 0, db + m}, B + in}); } }, 256);
    size_t n = 0; for (size_t r = 0; r < R.size(); r++) for (size_t k = 0; k + 3 < out[r].size(); k += 4) { auto& v = out[r]; if (R[r].soft) { b.tint = {150, 138, 124}; b.quad(v[k], v[k + 1], v[k + 2], v[k + 3], M_SOIL); } else { b.tint = {214, 210, 204}; b.quad(v[k], v[k + 1], v[k + 2], v[k + 3], M_CONCRETE); } n++; } b.tint = {};
    // Four places left over by the rule (--holes, 27 December): a plate a finger under the ground, from the heights beside it
    { b.frame({0, 0, 0}); b.tint = {150, 144, 134}; auto under = [&](float x0, float y0, float x1, float y1) { const vec2 c[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; float z[4], lo = 1e9f; bool ok[4]; for (int k = 0; k < 4; k++) { ok[k] = groundAt(w, c[k].x, c[k].y, z[k]); if (ok[k]) lo = std::min(lo, z[k]); } if (lo > 1e8f) return; vec3 q[4]; for (int k = 0; k < 4; k++) q[k] = {c[k].x, c[k].y, (ok[k] && z[k] - lo < .4f ? z[k] : lo) - .045f}; b.quad(q[0], q[1], q[2], q[3], M_CONCRETE); };
      under(-249.75f, 530.95f, -248.75f, 531.30f); under(392.3f, 348.0f, 394.6f, 349.9f);
      // Round the house by the ball courts of Morningside Park the lawn has creases with slits in them, and it stops a finger before the wall: earth close under it, that follows it by hand's breadths
      auto earth = [&](float x0, float y0, float x1, float y1) { const float S = .12f; const int X = int((x1 - x0) / S + .5f) + 1, Y = int((y1 - y0) / S + .5f) + 1; std::vector<float> z(size_t(X * Y), 1e9f); for (int j = 0; j < Y; j++) for (int i = 0; i < X; i++) { float g; float& q = z[size_t(j * X + i)]; for (int k = 0; k < 9; k++) if (groundAt(w, x0 + (i + .5f * (k % 3 - 1)) * S, y0 + (j + .5f * (k / 3 - 1)) * S, g)) q = std::min(q, g); }
          for (int turn = 0; turn < 6; turn++) { const std::vector<float> o = z; for (int j = 0; j < Y; j++) for (int i = 0; i < X; i++) if (o[size_t(j * X + i)] > 1e8f) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) if (i + a >= 0 && i + a < X && j + b >= 0 && j + b < Y) z[size_t(j * X + i)] = std::min(z[size_t(j * X + i)], o[size_t((j + b) * X + i + a)]); }
          for (int j = 0; j + 1 < Y; j++) for (int i = 0; i + 1 < X; i++) { vec3 q[4]; bool all = true; for (int k = 0; k < 4; k++) { const int a = i + (k == 1 || k == 2), c = j + (k > 1); const float h = z[size_t(c * X + a)]; all = all && h < 1e8f; q[k] = {x0 + a * S, y0 + c * S, h - .012f}; } if (all) b.quad(q[0], q[1], q[2], q[3], M_SOIL); } };
      b.tint = {150, 138, 124}; earth(334.4f, 417.12f, 338.0f, 418.9f); earth(337.9f, 418.16f, 344.9f, 418.9f); earth(344.62f, 417.12f, 348.4f, 418.9f); earth(334.4f, 401.4f, 335.36f, 417.3f); earth(347.52f, 401.4f, 348.4f, 417.3f); earth(335.2f, 401.4f, 347.7f, 402.24f);
      b.tint = {186, 182, 175}; b.quad({147.7f, 51.10f, 48.37f}, {226.f, 51.10f, 48.37f}, {226.f, 51.95f, 48.37f}, {147.7f, 51.95f, 48.37f}, M_SLAB); b.tint = {}; }      // between the roof and the parapet of the house east of the Law School's terrace
    b.frame({0, 0, 0}); b.tint = {176, 164, 144}; b.box({318.00f, 64.50f, 37.0f}, {318.62f, 65.06f, 39.872f}, M_GRANITE_PALE, 16); b.tint = {};      // Morningside Drive, head of the stairs: between the end of the stair wall and the parapet one looked down a gap into the park
    pitFloors(b); sunkWall(w, b);
    fprintf(stderr, "rims: %zu single edges, %zu faces\n", R.size(), n);
}
