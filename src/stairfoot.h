// Where a flight in a park meets the walk: a tongue of stone under the edge, so that nothing shows between them, and before a landing asphalt drawn up or down to the walk, which leans sideways while the landing is level.
#pragma once
#include "world.h"

// at(o, z): the point of the flight's end line o metres to the left of its middle; r: outward along the flight; h: half its width; z: height of the last tread; land: that tread is a landing
template <class At> void stairFoot(World& w, At at, vec2 r, float h, float z, bool land, bool last, Tint walk, Mat stone) {
    auto& m = w.st; const float s = last ? h : -h; const vec3 o{r.x, r.y, 0}, dn{0, 0, -.7f};
    const vec3 a = at(s, z - .05f) - o * .1f, b = at(-s, z - .05f) - o * .1f, A = a + o * .45f, B = b + o * .45f;
    m.tint = {92, 88, 82}; m.quad(a, b, B, A, stone); m.quad(A, B, B + dn, A + dn, stone);
    if (land) {
        const int K = std::max(4, int(h / .25f)); m.tint = walk; vec3 a0[5]{};
        for (int k = 0; k <= K; k++) {      // lines: on the landing where the walk lies higher, the end of the flight, and three out on the walk, following it over whatever scrap of another paving the survey left there
            const vec3 p = at(s * (1 - 2.f * k / K), z); const float dz = clampf(w.groundZ(p.x + r.x * .06f, p.y + r.y * .06f) - z, -.3f, .3f), in = dz > 0 ? std::min(.05f + 4 * dz, 1.2f) : .02f, out = std::min(.7f + 3 * std::max(-dz, 0.f), 1.3f);
            vec3 q[5] = {p - o * in, p, p + o * (out * .33f), p + o * (out * .66f), p + o * out}; q[0].z = z + .002f; q[1].z = z + std::max(dz, 0.f) + .006f; for (int l = 2; l < 5; l++) q[l].z = std::max(w.groundZ(q[l].x, q[l].y) + (l < 4 ? .008f : .003f), dz < 0 ? z + dz * (l - 1) / 3.f : -1e9f);
            const size_t v0 = m.v.size(); if (k) for (int l = 0; l < 4; l++) m.quad(a0[l], q[l], q[l + 1], a0[l + 1], M_ASPHALT); for (size_t v = v0; v < m.v.size(); v++) m.v[v].ex[0] = 240;
            for (int l = 0; l < 5; l++) a0[l] = q[l];
        }
    }
    m.tint = {};
}
