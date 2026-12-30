// Cloth, bent sheet metal and other skins that are given by a formula: used by the small things in the streets (bikes.cpp, area_kerbkit.cpp).
#pragma once
#include "world.h"
// a skin over a grid: at(u, v) with u and v from 0 to 1, its normals from the shape itself; dye(u, v) its colour; round: u closes on itself
template <class F, class G> void sheet(MeshBuilder& m, int nu, int nv, const F& at, const G& dye, Mat mat, bool round, bool flip = false) {
    const uint32_t b0 = uint32_t(m.v.size()); const float eu = .35f / float(nu), ev = .35f / float(nv); for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { const float u = float(i) / float(nu), v = float(j) / float(nv); const vec3 p = at(u, v), du = at(round ? u + eu : std::min(1.f, u + eu), v) - at(round ? u - eu : std::max(0.f, u - eu), v), dv = at(u, std::min(1.f, v + ev)) - at(u, std::max(0.f, v - ev)); vec3 n = cross(du, dv); n = length(n) > 1e-10f ? normalize(n) : vec3{0, 0, 1}; m.tint = dye(u, v); m.vert(p, flip ? -n : n, p.x + p.y, p.z, mat); }
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { const uint32_t a = b0 + uint32_t(j * (nu + 1) + i), d = a + uint32_t(nu) + 1; if (flip) m.i.insert(m.i.end(), {a, d + 1, a + 1, a, d, d + 1}); else m.i.insert(m.i.end(), {a, a + 1, d + 1, a, d + 1, d}); }
}
inline Tint dim(Tint t, float f) { auto q = [&](uint8_t c) { return uint8_t(clampf(float(c) * f, 0, 255)); }; return {q(t.r), q(t.g), q(t.b)}; }
