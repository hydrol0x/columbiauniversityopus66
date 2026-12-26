// Kerb ramps at the crossings (tools/city_walks.py shapes the ground and lists them in assets/world/ramps.bin): the studded mats behind the kerb, six feet by two, of three square plates of moulded plastic
// screwed to the concrete, brick red at most corners, yellow at some. No film shows one near by: measures after the city's standard (domes 23 mm wide, 5 mm high, every 61 mm).
#include "campus.h"
#include "core.h"
#include <cmath>
#include <cstring>
bool groundAt(const World& w, float x, float y, float& z);      // world.cpp
namespace {
const float SIDE = .61f, STEP = .061f, THICK = .007f, BACK = .31f;      // the mat begins behind the kerb stone
// a plate that leans by a along x and by b along y (rise for each metre): the ground of no two ramps is alike, but one in seventy a hundredth apart serves them all
void plate(MeshBuilder& m, int lod, float a, float b) {
    const float h = SIDE / 2 - .0015f, c = .004f; const vec3 n = normalize(vec3{-a, -b, 1}); auto at = [&](float x, float y, float z) { return vec3{x, y, a * x + b * y + z}; };
    const vec2 q[4] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}; m.quad(at(-h + c, -h + c, THICK), at(h - c, -h + c, THICK), at(h - c, h - c, THICK), at(-h + c, h - c, THICK), M_PAINT);
    for (int k = 0; k < 4; k++) { const vec2 s = q[k], e = q[(k + 1) % 4]; m.quad(at(s.x * h, s.y * h, -.012f), at(e.x * h, e.y * h, -.012f), at(e.x * (h - c), e.y * (h - c), THICK), at(s.x * (h - c), s.y * (h - c), THICK), M_PAINT); }
    if (lod > 1) return; const int S = lod ? 4 : 8; const float r0 = .0125f, r1 = .0065f, H = .005f;
    for (int j = 0; j < 10; j++) for (int i = 0; i < 10; i++) {
        const float x = (i - 4.5f) * STEP, y = (j - 4.5f) * STEP; uint32_t v[16], t = 0;
        for (int k = 0; k < S; k++) { const float w = 2 * PI * (k + .5f) / S, u = std::cos(w), o = std::sin(w); v[k] = m.vert(at(x + u * r0, y + o * r0, THICK), normalize(n + vec3{u, o, 0} * .75f), x, y, M_PAINT); v[k + 8] = m.vert(at(x + u * r1, y + o * r1, THICK + H), normalize(n + vec3{u, o, 0} * .35f), x, y, M_PAINT); }
        t = m.vert(at(x, y, THICK + H + .0006f), n, x, y, M_PAINT); for (int k = 0; k < S; k++) { const int e = (k + 1) % S; m.i.insert(m.i.end(), {v[k], v[e], v[e + 8], v[k], v[e + 8], v[k + 8], v[k + 8], v[e + 8], t}); }
    }
}
void mats(World& w) {
    std::vector<uint8_t> d; if (!readFile(assetPath("assets/world/ramps.bin"), d) || d.size() < 4) { fprintf(stderr, "missing assets/world/ramps.bin\n"); return; } int n, put = 0, made = 0; memcpy(&n, &d[0], 4); if (d.size() < 4 + size_t(n) * 16) return;
    for (int k = 0; k < n; k++) {
        float q[4]; memcpy(q, &d[4 + size_t(k) * 16], 16); const vec2 o{q[0], q[1]}, in{q[2], q[3]}, u{in.y, -in.x}; const float yaw = std::atan2(u.y, u.x);
        const float lot = hashf(int(std::floor(o.x / 24)), int(std::floor(o.y / 24))), old = hashf(k * 7 + 3, 41); Tint t = lot < .72f ? Tint{158, 74, 58} : lot < .90f ? Tint{206, 160, 62} : Tint{112, 84, 70}; const float g = .86f + .22f * old; t = {uint8_t(t.r * g), uint8_t(t.g * g), uint8_t(t.b * g)};      // both ramps of a corner were laid together
        for (int i = -1; i <= 1; i++) {
            const vec2 c = o + in * (BACK + SIDE / 2) + u * (SIDE * i); const float e = .24f; float z, x0, x1, y0, y1; if (!groundAt(w, c.x, c.y, z) || !groundAt(w, c.x - u.x * e, c.y - u.y * e, x0) || !groundAt(w, c.x + u.x * e, c.y + u.y * e, x1) || !groundAt(w, c.x - in.x * e, c.y - in.y * e, y0) || !groundAt(w, c.x + in.x * e, c.y + in.y * e, y1)) continue;
            if (std::fabs(x1 - x0) > .10f || std::fabs(y1 - y0) > .14f || std::fabs(x0 + x1 + y0 + y1 - 4 * z) > .05f) continue;      // something else was built here
            const int a = int(std::lround((x1 - x0) / (2 * e) / .015f)), b = int(std::lround((y1 - y0) / (2 * e) / .015f)); char nm[32]; snprintf(nm, sizeof nm, "studmat_%d_%d", a, b);
            if (w.proto(nm) < 0) { const float A = a * .015f, B = b * .015f; Proto p; p.name = nm; p.nlod = 3; p.dist[0] = 11; p.dist[1] = 26; p.dist[2] = 160; p.radius = .5f; p.shadow = false; for (int l = 0; l < 3; l++) { MeshBuilder m; plate(m, l, A, B); for (auto& v : m.v) { v.ex[0] = 128; v.ex[1] = 255; } /* painted by the instance */ p.lod[l].v = m.v; p.lod[l].i = m.i; } w.addProto(std::move(p)); made++; }
            w.put(nm, {c.x, c.y, (x0 + x1 + y0 + y1 + 2 * z) / 6}, yaw, 0, 0, t); put++;
        }
    }
    fprintf(stderr, "kerb ramps: %d, %d studded plates in %d slopes\n", n, put, made);
}
Own reg({}, mats, 0);
}
