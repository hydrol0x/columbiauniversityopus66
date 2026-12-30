// Burlap over the low box along the diagonal walks, as it stood in the last week of December 2021. With b_winter.cpp these are the winter covers: shown in the
// overcast light, and T puts them on or takes them off in any light. The event tents of that day are left out on purpose: they were never part of the campus.
#include "campus.h"
static void day(World& w, const char* name, MeshBuilder (*f)(int), int nlod, float d0, float d1) {
    Proto p; p.name = name; p.nlod = nlod; p.dist[0] = d0; p.dist[1] = d1; p.dist[2] = 1e9f; if (nlod < 3) p.dist[nlod - 1] = 1e9f; p.radius = 0; p.day = true;
    for (int l = 0; l < nlod; l++) { p.lod[l] = f(l); for (auto& v : p.lod[l].v) p.radius = std::max(p.radius, length(v.p)); } w.addProto(std::move(p));
}
// low box hedge under burlap, laced with twine: about 2.6 m long, knee high
static MeshBuilder burlap(int lod) {
    MeshBuilder m; const Tint B{150, 127, 92}; m.tint = B; const int nu = lod ? 14 : 44, nv = lod ? 6 : 16; Rng r(77); float ph[6]; for (float& p : ph) p = r.range(0, 6.28f); const float L = 1.32f, W = .42f, H = .52f;
    auto P = [&](float a, float b) { float x = -L + 2 * L * a, end = std::pow(std::max(0.f, 1 - std::pow(std::fabs(x / L), 5.f)), .4f), t = PI * b; float lump = 1 + .10f * std::sin(x * 4.1f + ph[0]) + .06f * std::sin(x * 9.3f + ph[1] + t) + .03f * std::sin(x * 21 + ph[2] + 3 * t); float ty = std::cos(t), tz = std::pow(std::max(0.f, std::sin(t)), .62f); float twine = 0; for (float c : {-.72f, -.05f, .66f}) twine = std::max(twine, std::exp(-std::pow((x - c) / .05f, 2.f))); float k = lump * (1 - .10f * twine); return vec3{x + .02f * std::sin(t * 7 + ph[3]), -ty * W * (.35f + .65f * end) * k, H * tz * (.45f + .55f * end) * k}; };
    std::vector<uint32_t> id; for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { float a = float(i) / nu, b = float(j) / nv, e = .01f; vec3 p = P(a, b), du = P(std::min(1.f, a + e), b) - P(std::max(0.f, a - e), b), dv = P(a, std::min(1.f, b + e)) - P(a, std::max(0.f, b - e)); vec3 n = cross(du, dv); n = length(n) > 1e-7f ? normalize(n) : vec3{a < .5f ? -1.f : 1.f, 0, 0}; id.push_back(m.vert(p, n, p.x, p.z + p.y, M_BURLAP)); }
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t a = id[size_t(j) * (nu + 1) + i], b = id[size_t(j) * (nu + 1) + i + 1], c = id[size_t(j + 1) * (nu + 1) + i + 1], d = id[size_t(j + 1) * (nu + 1) + i]; for (uint32_t q : {a, b, c, a, c, d}) m.i.push_back(q); }
    m.tint = {150, 120, 80}; if (!lod) for (float c : {-.72f, -.05f, .66f}) { std::vector<vec3> t; for (int j = 0; j <= 14; j++) t.push_back(P((c + L) / (2 * L), j / 14.f) * 1.012f); m.tube(t, .008f, 4, M_FABRIC); } return m;
}
static void build(World& w) {
    day(w, "burlap_box", burlap, 2, 22, 0);
    auto& P = w.feat["points"]; for (size_t k = 0; k < P.size(); k++) if (P[k]["k"].s == "burlap") { float x = P[k]["x"].f(), y = P[k]["y"].f(), h = P[k]["h"].f() * PI / 180; if (std::fabs(x) < 10 && y < -130) continue; /* the middle path has its yews since 2026: area_walktoday.cpp */ w.put("burlap_box", {x, y, w.groundZ(x, y) - .01f}, h, 0, 0, {}, .92f + .16f * float((k * 7) % 5) / 4); }
}
static Own reg({}, build, 1);
