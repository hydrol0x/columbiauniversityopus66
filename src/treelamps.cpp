// Strings of lamps in the trees of College Walk. Measured in the film of 27 December 2021 (76 s, 350 pixels to the metre) and on dated evening photographs of December 2026: dark green wire, turns
// about 11 cm apart on trunk and boughs and looser on the shoots, a lamp to every 10 cm of wire, standing 4 to 5 cm off in its socket and pointing every way; wound from a hand above the ground to
// some 40 cm short of the tips. Only the trees next to the kerbs wear them, 44 in all.
// Wire, sockets and bulbs are a model like any other ("wire_"), for the nearest 20 m. The light of the lamps is drawn apart, one point to a lamp, added to the lit picture (drawStrings): a round spot
// that is never narrower than the pixels can show and always carries the light of its lamp, so nothing flickers, and far trees merge into glowing limbs. The lamps of a tree are stored in random
// order: from afar only the first part of them is drawn, each standing for several.
#include "treelamps.h"
#include "render.h"
#include "lists.h"
#include "meter.h"
#include <algorithm>
#include <cstddef>
#include <map>
namespace {
struct Lamp { vec3 p; int8_t d[3]; uint8_t wind; };      // 16 bytes: place, where it points, how much its limb gives to the wind
static_assert(sizeof(Lamp) == 16, "layout of a lamp");
struct Model { std::vector<Lamp> l; uint32_t first = 0; vec3 lo{1e9f, 1e9f, 1e9f}, hi{-1e9f, -1e9f, -1e9f}; };
struct Hung { int model; vec3 p; float yaw, k, seed; };
std::map<std::string, int> names; std::vector<Model> models; std::vector<Hung> hung;
constexpr float kApart = .10f, kStand = .034f, kLumens = 1.6f;      // metres of wire from lamp to lamp; from the wire to where the light sits; of one lamp: fitted to the grass under the trees against the paving on a photograph of 4 December 2026
}
bool wearsStrings(vec3 p) { return std::fabs(p.x) < 118 && (std::fabs(p.y + 99.1f) < 1.3f || std::fabs(p.y + 109.9f) < 1.3f); }
void windStrings(World& w, const std::string& tree, const std::vector<StringLimb>& limbs, float top, const std::function<float(int, vec3, vec3, float)>& reach) {
    Model M; Proto F; F.name = "wire_" + tree; F.tree = true; F.shadow = false; F.nlod = 2; F.dist[0] = 6; F.dist[1] = 20; MeshBuilder m[2]; float wire = 0;
    for (auto& s : limbs) {
        Rng q(uint64_t(s.id) * 7 + 31); const size_t n = s.p.size(); if (n < 2) continue; std::vector<float> at{0}; for (size_t k = 1; k < n; k++) at.push_back(at[k - 1] + length(s.p[k] - s.p[k - 1])); const float L = at.back(), end = L - .25f; if (end < .30f) continue;
        vec3 u{1, 0, 0}; float th = q.f() * 6.283f, left = q.f() * kApart, a = 0; const float ph = q.f() * 6.283f; uint32_t last[2] = {}; bool on[2] = {}; int step = 0; size_t k = 0;
        auto inside = [&](vec3 o, float own) { for (auto& t : limbs) if (t.id != s.id && t.level <= s.level && t.level < 2) for (size_t j = 0; j + 1 < t.p.size(); j++) { const vec3 e = t.p[j + 1] - t.p[j]; const float x = clampf(dot(o - t.p[j], e) / std::max(1e-6f, dot(e, e)), 0, 1); const float r = mixf(t.r[j], t.r[j + 1], x); if ((r > own || (r == own && t.id < s.id)) && length(o - t.p[j] - e * x) < r + std::min(.03f, own)) return true; } return false; };
        while (a < end) {
            while (k + 2 < n && at[k + 1] < a) k++; const float t = clampf((a - at[k]) / std::max(1e-5f, at[k + 1] - at[k]), 0, 1), r = mixf(s.r[k], s.r[k + 1], t); const vec3 c = mix(s.p[k], s.p[k + 1], t), d = normalize(s.p[std::min(n - 1, k + 2)] - s.p[k ? k - 1 : 0]); u = normalize(u - d * dot(u, d) + vec3{1e-5f, 0, 1e-5f}); const vec3 v = cross(d, u);
            const int per = r > .05f ? 14 : r > .02f ? 8 : 5; const float pitch = mixf(.17f, .112f, smoothstep(.006f, .030f, r)) * (1 + .22f * std::sin(a * 5.1f + ph) + .12f * std::sin(a * 13.7f + ph * 3)), dth = 6.2831853f / per; const vec3 e = u * std::cos(th) + v * std::sin(th);
            const float R = s.level < 2 ? reach(s.id, c, e, r) : r; const vec3 o = c + e * (R + .004f) + d * (r > .04f ? .010f * std::sin(th * 1.7f + ph) + .012f * std::sin(th * .37f) : 0.f); const float run = std::sqrt(R * R * dth * dth + pitch * pitch / float(per * per)); th += dth; a += pitch / per; step++;
            if (c.z > top) break; if (o.z < .16f || (s.level && inside(o, r))) { on[0] = on[1] = false; continue; } wire += run;
            static const float wd[4] = {0, .07f, .28f, .5f}; const float swing = wd[s.level];      // as the wood itself (tubeV in trees.cpp)
            for (int l = 0; l < 2; l++) {      // the wire: a ridge of two faces near by, one face farther off with every other corner left out
                if (l && per > 5 && step % 2) continue; auto& B = m[l]; const uint32_t b = uint32_t(B.v.size()); for (int i = 0; i < (l ? 2 : 3); i++) { Vtx x{}; const float side = l ? i ? 1.f : -1.f : i == 1 ? 0.f : i ? 1.f : -1.f; x.p = o + d * (side * .0026f) + e * (side == 0 ? .005f : .0005f); x.n = packN(normalize(e * (side == 0 ? 1.f : .45f) + d * side)); x.c[0] = 22; x.c[1] = 46; x.c[2] = 34; x.mat = M_PAINT; x.ex[1] = uint8_t(swing * 255); x.ex[3] = 17; B.v.push_back(x); }
                if (on[l]) { for (uint32_t i = 0; i + 1 < (l ? 2u : 3u); i++) for (uint32_t x : {last[l] + i, b + i, b + i + 1, last[l] + i, b + i + 1, last[l] + i + 1}) B.i.push_back(x); } last[l] = b; on[l] = true;
            }
            for (left -= run; left < 0; left += kApart * q.range(.75f, 1.25f)) {
                const vec3 g = o - cross(d, e) * (run * clampf(-left / run, 0, 1)), x = normalize(e * q.range(.55f, 1.1f) + d * (q.gauss() * .40f) + cross(d, e) * (q.gauss() * .45f)); Lamp y; y.p = g + x * kStand; const vec3 z = x * 127.f; y.d[0] = int8_t(z.x); y.d[1] = int8_t(z.y); y.d[2] = int8_t(z.z); y.wind = uint8_t(swing * 255); M.l.push_back(y); M.lo = vmin(M.lo, y.p); M.hi = vmax(M.hi, y.p);
                for (int l = 0; l < 2; l++) { auto& B = m[l]; const size_t v0 = B.v.size(); if (!l) { B.tint = {22, 46, 34}; B.cyl(g, g + x * .021f, .0042f, .0034f, 4, M_PAINT, false); } const size_t v1 = B.v.size(); const uint8_t p0 = uint8_t(150 + q.i(80)); B.tint = {p0, uint8_t(p0 + 6), uint8_t(p0 - 4)}; B.cyl(l ? g : g + x * .020f, g + x * .043f, .0030f, .0012f, 3, M_LAMPGLOW, false);
                    for (size_t i = v0; i < B.v.size(); i++) { B.v[i].ex[0] = i < v1 ? 0 : 250; B.v[i].ex[1] = uint8_t(swing * 255); B.v[i].ex[3] = 17; } }
            }
        }
    }
    for (int l = 0; l < 2; l++) { for (auto& v : m[l].v) v.ex[2] = 255; F.lod[l].v = m[l].v; F.lod[l].i = m[l].i; F.radius = std::max(F.radius, length(vmax(M.hi, M.lo * -1.f))); }
    if (M.l.empty()) return; Rng q(9); for (size_t k = M.l.size(); k-- > 1;) std::swap(M.l[k], M.l[size_t(q.i(int(k) + 1))]);
    if (getenv("TREESTATS")) fprintf(stderr, "%-10s %zu lamps on %.0f m of wire, %zu and %zu triangles\n", F.name.c_str(), M.l.size(), wire, F.lod[0].i.size() / 3, F.lod[1].i.size() / 3);
    names[tree] = int(models.size()); models.push_back(std::move(M)); w.addProto(std::move(F));
}
// lumens to a metre of a row, for the light on what stands around (light.frag): the lamps that are there, less a seventh that their own shoots catch
float stringLight() { static float all = 0; if (all == 0) { for (auto& h : hung) all += float(models[size_t(h.model)].l.size()); all *= kLumens * .86f / 250.f; } return all; }
void hangStrings(const std::string& tree, vec3 p, float yaw, float scale, float seed) { auto it = names.find(tree); if (it != names.end()) hung.push_back({it->second, p, yaw, scale, seed}); }
// the light of the lamps, after everything solid has been lit
void Renderer::drawStrings(const vec4 pl[6], const Camera& cam) {
    if (hung.empty() || idPass || !festoon()) return; static const bool off = getenv("NOSTRINGS"); if (off) return; auto& S = strings;
    if (!S.vao) {
        S.p = build("treelamps.vert", "treelamps.frag"); S.pool = build("treelamps.vert", "treelamps.frag", "#define POOL\n"); std::vector<Lamp> all; for (auto& m : models) { m.first = uint32_t(all.size()); all.insert(all.end(), m.l.begin(), m.l.end()); } glGenVertexArrays(1, &S.vao); glBindVertexArray(S.vao); glGenBuffers(1, &S.vbo); glBindBuffer(GL_ARRAY_BUFFER, S.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(all.size() * sizeof(Lamp)), all.data(), GL_STATIC_DRAW);
        for (GLuint k = 0; k < 3; k++) glEnableVertexAttribArray(k); fprintf(stderr, "strings: %zu lamps in %zu models, %zu trees\n", all.size(), models.size(), hung.size());
    }
    auto from = [](size_t first) { const size_t o = first * sizeof(Lamp); glVertexAttribPointer(0, 3, GL_FLOAT, 0, sizeof(Lamp), (void*)o); glVertexAttribPointer(1, 3, GL_BYTE, 1, sizeof(Lamp), (void*)(o + offsetof(Lamp, d))); glVertexAttribPointer(2, 1, GL_UNSIGNED_BYTE, 1, sizeof(Lamp), (void*)(o + offsetof(Lamp, wind))); };      // so that gl_VertexID counts from 0
    struct Seen { const Hung* h; const Model* m; float d; }; static std::vector<Seen> on; on.clear();
    for (auto& h : hung) {
        const Model& m = models[size_t(h.model)]; const float c = std::fabs(std::cos(h.yaw)), s = std::fabs(std::sin(h.yaw)), hx = std::max(-m.lo.x, m.hi.x), hy = std::max(-m.lo.y, m.hi.y); const vec3 e{(hx * c + hy * s) * h.k, (hx * s + hy * c) * h.k, 0}, lo = h.p + vec3{-e.x, -e.y, 0}, hi = h.p + vec3{e.x, e.y, m.hi.z * h.k};
        const float d = boxDist(cam.p, lo, hi); if (d < 420 && seen(pl, lo, hi) && !(occOn && d > 8 && occ.hidden(lo, hi))) on.push_back({&h, &m, d});
    }
    if (on.empty()) return; glBindVertexArray(S.vao); glBindBuffer(GL_ARRAY_BUFFER, S.vbo); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); glViewport(0, 0, rw, rh);
#ifndef __EMSCRIPTEN__
    glEnable(GL_PROGRAM_POINT_SIZE);
#endif
    const float full = clampf(float(H) / 720 * 24, 20, 40) * .52f / std::tan(cam.fov * PI / 360);      // so far every lamp is drawn
    static const float kPict = getenv("STRINGPICT") ? float(atof(getenv("STRINGPICT"))) : kLumens;
    auto draw = [&](Prog& p, const Seen& t, float a, float b, float held, int n) { const Hung& h = *t.h; glUniform4f(p.u("uAt"), h.p.x, h.p.y, h.p.z, h.k); glUniform4f(p.u("uTurn"), std::cos(h.yaw), std::sin(h.yaw), h.seed, kPict / held); glUniform2f(p.u("uThin"), a, b); from(t.m->first); glDrawArrays(GL_POINTS, 0, n); gMeter.draws++; gMeter.tris += n; stats[1]++; };
    // within a few metres each lamp throws its own small pool of light on the bark
    bool near = false; for (auto& t : on) if (t.d < 4.5f) { if (!near) { near = true; glBindFramebuffer(GL_FRAMEBUFFER, fLit); glDisable(GL_DEPTH_TEST); glUseProgram(S.pool.id); bind(0, GL_TEXTURE_2D, depth.id, S.pool, "uDepth"); bind(1, GL_TEXTURE_2D, g0.id, S.pool, "uG0"); bind(2, GL_TEXTURE_2D, g1.id, S.pool, "uG1"); } const int n = int(t.m->l.size()); draw(S.pool, t, float(n), float(n) + 1, 1, n); }
    glBindFramebuffer(GL_FRAMEBUFFER, fGlass); glEnable(GL_DEPTH_TEST); glDepthMask(GL_FALSE); glUseProgram(S.p.id);
    for (auto& t : on) {      // the share of the lamps drawn: they thin out one after the other, never all at once, and the rest take over their light
        const float N = float(t.m->l.size()), f = clampf(std::pow(full / std::max(t.d, 1.f), 1.4f), .05f, 1.f), a = f >= 1 ? 1.f : f * .8f, b = f >= 1 ? 1.01f : f; draw(S.p, t, a * N, b * N, f >= 1 ? 1.f : (a + b) * .5f, std::min(int(N), int(N * b) + 1));
    }
    glDisable(GL_BLEND); glDepthMask(GL_TRUE); glDisable(GL_DEPTH_TEST); glBindVertexArray(0);
}
