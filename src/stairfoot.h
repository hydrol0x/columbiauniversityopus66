// Where a flight in a park meets the walk: a tongue of stone under the edge, so that nothing shows between them, and before a landing asphalt drawn up or down to the walk, which leans sideways while the landing is level.
#pragma once
#include "world.h"

// at(o, z): the point of the flight's end line o metres to the left of its middle; r: outward along the flight; h: half its width; z: height of the last tread; land: that tread is a landing
template <class At> void stairFoot(World& w, At at, vec2 r, float h, float z, bool land, bool last, Tint walk, Mat stone) {
    auto& m = w.st; const float s = last ? h : -h; const vec3 o{r.x, r.y, 0}, dn{0, 0, -.7f};
    const vec3 a = at(s, z - .05f) - o * .1f, b = at(-s, z - .05f) - o * .1f, A = a + o * .45f, B = b + o * .45f;
    m.tint = {92, 88, 82}; m.quad(a, b, B, A, stone); m.quad(A, B, B + dn, A + dn, stone);
    if (land) {
        const int K = std::max(4, int(h / .25f)); m.tint = walk; vec3 p0{}, q0{};
        for (int k = 0; k <= K; k++) {
            vec3 p = at(s * (1 - 2.f * k / K), z), q; const float dz = clampf(w.groundZ(p.x + r.x * .06f, p.y + r.y * .06f) - z, -.3f, .3f), len = std::min(.25f + 4 * std::fabs(dz), 1.2f);
            if (dz < 0) { q = p + o * len; q.z = std::min(z, w.groundZ(q.x, q.y) - .004f); }
            else { q = p; q.z = z + dz; p = p - o * len; p.z = z + .002f; }
            if (k) m.quad(p0, p, q, q0, M_ASPHALT);
            p0 = p; q0 = q;
        }
    }
    m.tint = {};
}
