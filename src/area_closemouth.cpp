// The two drives of the cathedral close where they meet Amsterdam Avenue, after the state's orthophotos of 2022 and 2024: the pavement runs on across both of them and only its kerb is dropped, the asphalt begins behind it;
// the walk beside the northern drive is three and a half metres wide and lies right against the asphalt; the southern drive turns away before the avenue, round a corner of garden, and comes out before Synod House (y -563.5 to -557.4).
// The heights stay those of the lidar. A guess: that the walk has no kerb of its own towards the drive (none can be told from above).
#include "world.h"
#include <algorithm>
#include <functional>
namespace {
using Poly = std::vector<vec2>;      // convex, counter-clockwise
void fan(const std::vector<vec3>& p, std::vector<SurfTri>& to) { for (size_t k = 2; k < p.size(); k++) { const vec3 a = p[0], b = p[k - 1], c = p[k]; if (std::fabs((b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)) > 2e-5f) to.push_back({a, b, c}); } }
void split(const SurfTri& t, const Poly& P, std::vector<SurfTri>& in, std::vector<SurfTri>& out) {
    std::vector<vec3> p{t.a, t.b, t.c}; if ((t.b.x - t.a.x) * (t.c.y - t.a.y) - (t.b.y - t.a.y) * (t.c.x - t.a.x) < 0) std::swap(p[1], p[2]);
    for (size_t e = 0; e < P.size() && p.size() > 2; e++) { const vec2 a = P[e], d = normalize(P[(e + 1) % P.size()] - a); auto s = [&](vec3 q) { const float v = d.x * (q.y - a.y) - d.y * (q.x - a.x); return std::fabs(v) < .002f ? 0.f : v; }; std::vector<vec3> l, r;
        for (size_t k = 0; k < p.size(); k++) { const vec3 u = p[k], v = p[(k + 1) % p.size()]; const float su = s(u), sv = s(v); if (su >= 0) l.push_back(u); if (su <= 0) r.push_back(u); if (su * sv < 0) { const vec3 m = u + (v - u) * (su / (su - sv)); l.push_back(m); r.push_back(m); } } fan(r, out); p.swap(l); }
    fan(p, in);
}
bool apart(const SurfTri& t, const Poly& P) { float x0 = 1e9f, y0 = 1e9f, x1 = -1e9f, y1 = -1e9f; for (vec2 q : P) x0 = std::min(x0, q.x), x1 = std::max(x1, q.x), y0 = std::min(y0, q.y), y1 = std::max(y1, q.y); return std::max({t.a.x, t.b.x, t.c.x}) <= x0 || std::min({t.a.x, t.b.x, t.c.x}) >= x1 || std::max({t.a.y, t.b.y, t.c.y}) <= y0 || std::min({t.a.y, t.b.y, t.c.y}) >= y1; }
// what lies inside P under one of these names becomes `to` (or goes, where that is empty); cut along the edges of P, heights as they were
void name(World& w, const Poly& P, std::initializer_list<const char*> from, const char* to) {
    std::vector<SurfTri> in; for (const char* n : from) { auto f = w.ground.find(n); if (f == w.ground.end() || (to && !std::string(to).compare(n))) continue; std::vector<SurfTri> o; for (auto& t : f->second) { if (apart(t, P)) { o.push_back(t); continue; } const size_t a = in.size(); std::vector<SurfTri> r; split(t, P, in, r); if (in.size() == a) o.push_back(t); else o.insert(o.end(), r.begin(), r.end()); } f->second.swap(o); }
    if (to) { auto& g = w.ground[to]; g.insert(g.end(), in.begin(), in.end()); }
}
Poly rect(float x0, float y0, float x1, float y1) { return {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; }
// pavement across the mouth of a drive between y = S and y = N: the kerb sinks to a finger's breadth over the gutter, the flags behind it rise to the pavement's own level within a stride and a half
void mouth(World& w, float Xf, float S, float N) {
    const float E = 150.5f, y0 = S - 1.1f, y1 = N + .4f, KW = .18f; std::vector<SurfTri> old; for (const char* n : {"sidewalk", "closedrive", "yard", "lawn", "leafbed", "concrete"}) for (auto& t : w.ground[n]) if (!apart(t, rect(Xf - 1, y0 - 1, E + 1, y1 + 1))) old.push_back(t);
    auto Z = [&](float x, float y) { float best = -1e9f; for (auto& t : old) { const vec2 a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}, p{x, y}; const float A = cross(b - a, c - a); if (std::fabs(A) < 1e-6f) continue; const float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u < -1e-3f || v < -1e-3f || q < -1e-3f) continue; best = std::max(best, u * t.a.z + v * t.b.z + q * t.c.z); } return best; };
    std::vector<vec2> gut; { std::vector<vec3> f; auto& q = w.curbFaces; for (size_t k = 0; k + 3 < q.size(); k += 4) { const vec3 a = q[k], b = q[k + 1]; const bool line = std::fabs(a.x - Xf) < .12f && std::fabs(b.x - Xf) < .12f; if (line && std::max(a.y, b.y) > y0 - 4 && std::min(a.y, b.y) < y1 + 4) gut.push_back({a.y, a.z}), gut.push_back({b.y, b.z}); const vec3 c = (a + b) * .5f; const float lo = std::min(a.y, b.y), hi = std::max(a.y, b.y);
            if (c.x < Xf - .15f || c.x > E || hi < y0 + .001f || lo > y1 - .001f) { f.insert(f.end(), {q[k], q[k + 1], q[k + 2], q[k + 3]}); continue; } if (!line) continue;      // the kerb's own returns into the drive go
            auto part = [&](float u, float v) { auto at = [&](vec3 p, vec3 r, float y) { return p + (r - p) * ((y - p.y) / (r.y - p.y)); }; if (u - v < .01f) return; f.insert(f.end(), {at(a, b, u), at(a, b, v), at(q[k + 3], q[k + 2], v), at(q[k + 3], q[k + 2], u)}); }; if (a.y > y1) part(a.y, y1); if (b.y < y0) part(y0, b.y); } q.swap(f); }
    if (gut.size() < 2) return; std::sort(gut.begin(), gut.end(), [](vec2 a, vec2 b) { return a.x < b.x; }); auto G = [&](float y) { size_t k = 1; while (k + 1 < gut.size() && gut[k].x < y) k++; const vec2 a = gut[k - 1], b = gut[k]; return b.x - a.x < .01f ? a.y : mixf(a.y, b.y, clampf((y - a.x) / (b.x - a.x), 0, 1)); };
    name(w, rect(Xf, y0, E, y1), {"road", "closedrive", "sidewalk", "curb", "lawn", "leafbed", "yard", "concrete"}, nullptr);
    std::vector<float> X{Xf, Xf + KW}, Y; while (X.back() < E - .01f) X.push_back(std::min(E, X.back() + (X.back() < Xf + 2.2f ? .3f : .6f))); { const int n = int((y1 - y0) / .32f) + 1; for (int k = 0; k <= n; k++) Y.push_back(mixf(y0, y1, float(k) / n)); for (float v : {S, S + .95f, N - .95f, N}) *std::min_element(Y.begin() + 1, Y.end() - 1, [&](float a, float b) { return std::fabs(a - v) < std::fabs(b - v); }) = v; }
    auto top = [&](size_t i, size_t j) { const float x = X[i], y = Y[j], v = (y - y0) / (y1 - y0), xs = std::max(x, Xf + .24f), rim = std::min(xs, E - .3f), h = mixf(.03f, .15f, std::max(clampf((y - (N - .95f)) / .95f, 0, 1), clampf(((S + .95f) - y) / .95f, 0, 1))); const float e = Z(E + .004f, y), g = G(y); auto P = [&](float q) { return mixf(Z(q, y0 - .02f), Z(q, y1 + .02f), v); }; if (i < 2) return g + h;
        float z = P(rim); const float s = smoothstep(E - 3.6f, E, x); z = mixf(z, e, s); const float dip = std::max(0.f, P(Xf + .24f) - g - h) * (1 - smoothstep(0, 1.7f, x - Xf - KW)); return z - dip; };
    std::vector<std::vector<float>> T(X.size(), std::vector<float>(Y.size())); for (size_t i = 0; i < X.size(); i++) for (size_t j = 0; j < Y.size(); j++) T[i][j] = top(i, j);
    for (size_t j = 0; j + 1 < Y.size(); j++) { for (size_t i = 0; i + 1 < X.size(); i++) { auto V = [&](size_t a, size_t b) { return vec3{X[a], Y[b], T[a][b]}; }; auto& g = w.ground[i ? "sidewalk" : "curb"]; g.push_back({V(i, j), V(i + 1, j), V(i + 1, j + 1)}); g.push_back({V(i, j), V(i + 1, j + 1), V(i, j + 1)}); }
        const float a = Y[j + 1], b = Y[j]; for (vec3 q : {vec3{Xf, a, G(a)}, vec3{Xf, b, G(b)}, vec3{Xf, b, T[0][j]}, vec3{Xf, a, T[0][j + 1]}}) w.curbFaces.push_back(q);
        const size_t n = X.size() - 1; auto U = [&](float x, size_t b) { return vec3{x, Y[b], T[n][b] - .008f}; }; auto& g = w.ground["closedrive"]; if (j > 2 && j + 4 < Y.size()) g.push_back({U(E - .05f, j), U(E + .05f, j), U(E + .05f, j + 1)}), g.push_back({U(E - .05f, j), U(E + .05f, j + 1), U(E - .05f, j + 1)}); }      // under the seam towards the asphalt
}
}
// The garden at the tip of the block, before the tower on Morningside Drive (orthophotos of 2022 and 2024): a grey court before the door, a ramp up to it from the pavement in the west and a broad walk in the south, a path to a round place in the lawn,
// a planted bed along the house, and between the low walls and the pavement a bank of stones and plants. The walls and what grows there: garden() in b_parkway110.cpp.
void towerGarden(World& w) {
    const std::initializer_list<const char*> G{"lawn", "leafbed", "concrete"}, P{"lawn", "leafbed", "concrete", "greywalk"}; const char* W = "greywalk";
    name(w, {{338.9f, -576.9f}, {352.5f, -572.95f}, {351.3f, -570.f}, {338.9f, -571.f}}, {"lawn"}, "leafbed"); name(w, {{343.f, -578.2f}, {358.5f, -578.2f}, {357.f, -573.65f}}, {"lawn"}, "leafbed"); name(w, {{362.2f, -578.2f}, {383.6f, -578.2f}, {381.6f, -570.2f}, {361.7f, -575.5f}}, {"lawn"}, "leafbed"); name(w, {{381.6f, -570.2f}, {383.6f, -578.2f}, {387.6f, -578.2f}, {383.6f, -560.7f}, {379.1f, -560.7f}}, {"lawn"}, "leafbed");
    name(w, {{339.f, -578.2f}, {343.f, -578.2f}, {357.f, -573.65f}, {352.5f, -572.95f}, {339.f, -576.9f}}, G, W); name(w, {{352.5f, -572.95f}, {357.f, -573.65f}, {361.f, -571.3f}, {361.2f, -569.2f}, {358.f, -567.5f}, {352.f, -567.5f}, {351.3f, -570.f}}, G, W);
    name(w, {{358.5f, -578.2f}, {362.2f, -578.2f}, {361.f, -571.3f}, {357.f, -573.65f}}, G, W); name(w, {{361.f, -571.3f}, {370.2f, -568.6f}, {370.2f, -567.f}, {361.2f, -569.2f}}, G, W); Poly r; for (int k = 0; k < 24; k++) r.push_back({370.2f + 2.6f * std::cos(k * PI / 12), -564.7f + 2.6f * std::sin(k * PI / 12)}); name(w, r, G, W);
    name(w, {{357.4f, -568.7f}, {361.2f, -569.2f}, {362.f, -568.8f}, {360.8f, -565.6f}, {357.8f, -566.6f}}, P, "bedsoil");
}
// The plaza of the Peace Fountain is smaller than the plan had it (12 m from its middle, 11 to the south), and no brick runs from it to the round place in the lawn: beds lie between (orthophotos of 2022 and 2024).
std::vector<vec2> closePlaza() { std::vector<vec2> p; for (int k = 0; k < 36; k++) { const float a = k * PI / 18, s = std::sin(a); p.push_back({164.2f + 12.2f * std::cos(a), -509.4f + (s > 0 ? 11.6f : 10.9f) * s}); } return p; }
void plazaGround(World& w) {
    name(w, rect(150.4f, -526, 196, -494), {"brick"}, "leafbed"); name(w, {{150.4f, -513.2f}, {153.5f, -515.f}, {153.5f, -504.4f}, {150.4f, -506.8f}}, {"leafbed", "lawn"}, "concrete"); name(w, closePlaza(), {"leafbed", "lawn", "concrete"}, "brick");
    name(w, rect(172, -507, 187, -503.9f), {"lawn"}, "leafbed"); name(w, {{172.f, -522.f}, {184.f, -517.f}, {186.f, -511.8f}, {174.4f, -515.6f}}, {"lawn"}, "leafbed");
    Poly r; for (int k = 0; k < 24; k++) r.push_back({189.8f + 2.4f * std::cos(k * PI / 12), -507.6f + 2.4f * std::sin(k * PI / 12)}); name(w, r, {"leafbed", "lawn"}, "brick");
}
std::vector<vec2> closeTurn() { return {{150.5f, -557.4f}, {153.f, -557.1f}, {157.f, -555.f}, {160.f, -552.f}, {162.3f, -549.3f}, {163.f, -548.5f}, {164.4f, -545.f}, {165.2f, -541.8f}}; }      // the outer edge of the southern drive where it turns to the avenue
void closeDrives(World& w) {
    const std::initializer_list<const char*> ANY{"closedrive", "lawn", "leafbed", "concrete", "sidewalk", "yard"};
    // the pieces of the plan stop up to a centimetre short of each other along these lines: brought together
    for (const char* n : ANY) for (auto& t : w.ground[n]) for (vec3* p : {&t.a, &t.b, &t.c}) if (p->x > 150 && p->x < 262) for (float y : {-484.6f, -485.9f, -541.76f, -549.3f}) if (std::fabs(p->y - y) < (y < -541 && y > -542 ? .045f : .016f)) p->y = y;
    for (const char* n : ANY) for (auto& t : w.ground[n]) for (vec3* p : {&t.a, &t.b, &t.c}) { const float x = p->x - 140, y = -482.6f - x / 15, z = -471.f - x * 3 / 56; if (x > 10 && x < 29.9f && std::fabs(p->y - y) < .014f) p->y = y; if (x > 10 && x < 55.9f && std::fabs(p->y - z) < .014f) p->y = z; }
    name(w, rect(141.3f, -490, 150.5f, -466), {"lawn", "closedrive", "concrete"}, "sidewalk"); name(w, rect(141.3f, -557.3f, 150.5f, -539), {"closedrive", "lawn", "leafbed"}, "sidewalk");
    // the walk along the northern drive, and the asphalt up to it
    static const vec4 L[] = {{150.5f, -480.7f, -484.2f, 0}, {160.f, -481.2f, -484.7f, 0}, {170.f, -482.0f, -485.6f, 0}, {180.f, -483.0f, -486.3f, 0}, {200.f, -485.1f, -488.0f, 0}, {222.f, -486.3f, -489.5f, 0}, {237.7f, -487.f, -490.3f, 0}};
    for (int k = 0; k < 6; k++) { const vec4 a = L[k], b = L[k + 1]; name(w, {{a.x, a.y}, {b.x, b.y}, {b.x, -476}, {a.x, -476}}, {"concrete", "lawn"}, "closedrive"); name(w, {{a.x, -494}, {b.x, -494}, {b.x, b.z}, {a.x, a.z}}, {"concrete", "closedrive"}, "lawn"); name(w, {{a.x, a.z}, {b.x, b.z}, {b.x, b.y}, {a.x, a.y}}, ANY, "concrete"); }
    plazaGround(w);
    // the southern drive: garden where it ran straight on, asphalt round the corner and before the house
    name(w, {{150.5f, -541.8f}, {150.5f, -549.3f}, {162.3f, -549.3f}, {163.f, -548.5f}, {164.4f, -545.f}, {165.2f, -541.8f}}, {"closedrive"}, "leafbed"); name(w, {{150.5f, -549.3f}, {150.5f, -557.4f}, {153.f, -557.1f}, {157.f, -555.f}, {160.f, -552.f}, {162.3f, -549.3f}}, ANY, "leafbed");
    const auto C = closeTurn(); for (int k = 0; k < 4; k++) name(w, {{C[k].x, -563.5f}, {C[k + 1].x, -563.5f}, C[k + 1], C[k]}, ANY, "closedrive"); name(w, rect(162.3f, -563.5f, 169.f, -549.2f), ANY, "closedrive");
    // paving between the drive and the steps of the house (the drive's edge there: the city's plan), a walk a metre wide along its southern side and one across to the porch (orthophotos)
    name(w, {{155.5f, -563.5f}, {160.f, -563.5f}, {160.f, -561.7f}}, {"closedrive"}, "concrete"); name(w, {{160.f, -565.4f}, {169.f, -565.4f}, {169.f, -549.2f}, {168.6f, -549.2f}, {166.f, -552.5f}, {163.2f, -556.6f}, {160.f, -561.7f}}, {"closedrive", "lawn", "leafbed"}, "concrete");
    name(w, rect(169.f, -550.3f, 248.f, -549.2f), {"lawn", "leafbed", "closedrive"}, "concrete"); name(w, rect(204.4f, -557.f, 208.3f, -550.3f), {"lawn", "leafbed"}, "concrete");
    mouth(w, 141.115f, -478.81f, -470.31f); mouth(w, 141.04f, -563.45f, -557.5f);
}
// The railing of the close on Amsterdam Avenue stood four metres too far east. In the orthophotos of 2022 and 2024 the pavement between 110th Street and the steps of the cathedral is 5.3 m wide from kerb to railing (both kerbs of the avenue lie there 0.6 m
// further east than in the city's plan: measured from the kerb), and the city's plan ends its pavement at x 145.5 to 146.2 as well. The strip behind the line gets what the close has beside it, its heights stay. Called when everything else has named its ground.
void closeFront(World& w) {
    const float F = 146.3f, E = 150.62f; auto strip = [&](float y0, float y1, const char* to) { name(w, rect(F, y0, E, y1), {"sidewalk"}, to); };
    strip(-577.17f, -568.1f, "lawn"); strip(-568.1f, -565.3f, "concrete"); strip(-565.3f, -563.5f, "lawn"); name(w, {{F, -563.5f}, {E, -563.5f}, {E, -557.4f}, {F, -557.6f}}, {"sidewalk"}, "closedrive"); strip(-557.7f, -537.6f, "leafbed"); strip(-537.6f, -525.f, "lawn"); strip(-525.f, -495.f, "leafbed");
    name(w, {{F, -480.5f}, {E, -480.7f}, {E, -471.6f}, {F, -471.4f}}, {"sidewalk"}, "closedrive"); name(w, {{F, -483.9f}, {E, -484.2f}, {E, -480.7f}, {F, -480.5f}}, {"sidewalk"}, "concrete"); strip(-495.f, -483.8f, "lawn");
    // between the northern drive and the steps of the cathedral a garden, no paving
    name(w, rect(F, -471.7f, 182.f, -458.7f), {"sidewalk", "yard"}, "leafbed");
    // two ways in to the fountain, and a bed like a lens between them
    name(w, {{F, -518.4f}, {151.2f, -517.8f}, {153.9f, -516.7f}, {154.2f, -510.f}, {153.4f, -504.f}, {151.6f, -502.9f}, {F, -502.3f}}, {"sidewalk", "leafbed", "lawn"}, "concrete");
    name(w, {{F, -515.7f}, {147.4f, -515.5f}, {149.4f, -513.7f}, {150.7f, -511.6f}, {150.8f, -510.f}, {150.f, -507.8f}, {148.7f, -505.8f}, {147.f, -504.9f}, {F, -504.8f}}, {"concrete"}, "leafbed");
}
