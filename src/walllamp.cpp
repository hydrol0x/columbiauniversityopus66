#include "walllamp.h"
#include "signkit.h"
#include <cmath>
void wallPack(MeshBuilder& m, float x, float y, float z, float w, float h, float d, Tint body, float glow) {
    const float X = w / 2, Z = h / 2, b = .019f, yf = y - d; const Tint dark{uint8_t(body.r * .8f), uint8_t(body.g * .8f), uint8_t(body.b * .8f)};
    m.tint = dark; rplate(m, x - X - .010f, x + X + .010f, z - Z - .010f, z + Z + .010f, y - .007f, y, .016f, M_PAINT);      // back plate with its gasket
    m.tint = body; rbox(m, {x - X, yf + .012f, z - Z}, {x + X, y - .006f, z + Z}, .013f, M_PAINT);
    // bezel: four bars round the glass, screws in its corners
    for (int s = 0; s < 2; s++) { const float a = s ? x + X - b : x - X - .003f, c = s ? z + Z - b : z - Z - .003f; rbox(m, {a, yf - .004f, z - Z - .003f}, {a + b + .003f, yf + .016f, z + Z + .003f}, .005f, M_PAINT); rbox(m, {x - X + b - .002f, yf - .0035f, c}, {x + X - b + .002f, yf + .016f, c + b + .003f}, .005f, M_PAINT); }
    for (float i : {-1.f, 1.f}) for (float j : {-1.f, 1.f}) screw(m, x + i * (X - b * .5f + .001f), yf - .004f, z + j * (Z - b * .5f + .001f), .0048f, {150, 148, 142});
    // the pane: bowed out to the street, upright ribs, a tube behind it that shows as a brighter field. The amount of light lies in red, green 0 tells gbuffer.frag so
    const float gx = X - b + .002f, gz = Z - b + .002f, bow = std::min(.026f, d * .3f); const int ribs = std::max(6, int(2 * gx / .012f)), nx = ribs * 4, nz = 8; const uint32_t v0 = uint32_t(m.v.size());
    auto P = [&](float u, float v) { return vec3{x + u * gx, yf + .006f - bow * (1 - u * u) * (1 - v * v * v * v) - .0011f * std::cos((u + 1) * ribs * PI), z + v * gz}; };
    for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++) { const float u = 2.f * i / nx - 1, v = 2.f * j / nz - 1, e = .002f, c = std::cos((u + 1) * ribs * PI); const vec3 n = normalize(cross(P(u + e, v) - P(u - e, v), P(u, v + e) - P(u, v - e))); const float k = glow * (.13f + .87f * std::exp(-u * u * 1.9f - (v - .12f) * (v - .12f) * 3.2f)) * (.80f + .20f * c); m.tint = {uint8_t(clampf(k * 255, 2, 255)), 0, 200}; m.vert(P(u, v), n, u * gx, v * gz, M_LAMPGLOW); }
    for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { const uint32_t A = v0 + uint32_t(j * (nx + 1) + i), B = A + 1, D = A + uint32_t(nx) + 1, E = D + 1; for (uint32_t q : {A, B, E, A, E, D}) m.i.push_back(q); }
    m.tint = {};
}
void hoodLamp(MeshBuilder& m, float x, float y, float z, float h, float r0, float r1, Tint body) {
    const int n = 14; const float t = .003f, z0 = z - h / 2, z1 = z + h / 2; auto P = [&](float r, float a, float zz) { return vec3{x - r * std::cos(a), y - .004f - r * 1.12f * std::sin(a), zz}; }; m.tint = body; rplate(m, x - r1 - .012f, x + r1 + .012f, z0 + .02f, z1 + .012f, y - .004f, y, .012f, M_PAINT);
    auto shell = [&](float d, bool in) { const uint32_t v0 = uint32_t(m.v.size()); const float R[4] = {r1 - d, mixf(r1, r0, .82f) - d, r0 * .93f - d, r0 * .72f - d}, Z[4] = {z0, mixf(z0, z1, .82f), z1 - .012f, z1}; for (int j = 0; j < 4; j++) for (int i = 0; i <= n; i++) { const float a = PI * i / n; vec3 v = normalize(vec3{-std::cos(a), -std::sin(a), j < 2 ? .16f : j == 2 ? .8f : 2.f}); m.vert(P(R[j], a, Z[j] - (in ? d : 0)), in ? v * -1.f : v, a * r1, Z[j] - z0, M_PAINT); } for (int j = 0; j < 3; j++) for (int i = 0; i < n; i++) { const uint32_t A = v0 + uint32_t(j * (n + 1) + i), B = A + 1, D = A + n + 1, E = D + 1; if (in) for (uint32_t q : {B, A, D, B, D, E}) m.i.push_back(q); else for (uint32_t q : {A, B, E, A, E, D}) m.i.push_back(q); } };
    m.tint = body; shell(0, false); m.tint = {150, 146, 136}; shell(t, true); m.tint = body; for (int i = 0; i < n; i++) { const float a = PI * i / n, b = PI * (i + 1) / n; m.quad(P(r1, b, z0), P(r1, a, z0), P(r1 - t, a, z0), P(r1 - t, b, z0), M_PAINT); m.tri(P(r0 * .72f, a, z1), P(r0 * .72f, b, z1), P(0, 0, z1 + .001f), M_PAINT); }
    // the pane a hand's breadth inside, brighter in its middle
    const float zg = z0 + .045f, R = mixf(r1, r0, .045f / h) - t - .001f; for (int i = 0; i < n; i++) { const float a = PI * i / n, b = PI * (i + 1) / n; const uint32_t v0 = uint32_t(m.v.size()); m.tint = {255, 0, 200}; m.vert(P(R * .25f, PI / 2, zg - .004f), {0, 0, -1}, 0, 0, M_LAMPGLOW); m.tint = {120, 0, 200}; m.vert(P(R, b, zg), {0, 0, -1}, 0, 0, M_LAMPGLOW); m.vert(P(R, a, zg), {0, 0, -1}, 0, 0, M_LAMPGLOW); m.i.insert(m.i.end(), {v0, v0 + 1, v0 + 2}); }
    for (float s : {-1.f, 1.f}) screw(m, x + s * (r1 * .55f), y - .004f - r1 * .93f, z0 + .02f, .004f, {120, 118, 112}); m.tint = {};
}
