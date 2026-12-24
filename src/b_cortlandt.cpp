// The Amherst and The Cortlandt, 504 to 510 Cathedral Parkway: over the two white wings of each house a low pediment between square piers (drone1 154 s, drone2 240 s). The houses themselves stand in blocks_mid.inl.
#include "campus.h"
namespace {
void build(World& w) {
    const Tint S{246, 243, 236}; const Mat M = M_LIMESTONE; auto& m = w.st; const float Y = -608.45f, B = -609.5f, Z = 73.3f;
    for (vec2 q : {vec2{78.0f, 86.2f}, vec2{57.0f, 65.8f}, vec2{47.0f, 55.8f}, vec2{26.0f, 35.0f}}) {
        const float a = q.x, c = q.y; for (float x : {a, c - 1.3f}) { boxW(w, {x, B, Z}, {x + 1.3f, Y + .12f, 76.0f}, M, S, 16); boxW(w, {x - .1f, B - .1f, 76.0f}, {x + 1.4f, Y + .22f, 76.35f}, M, S); }
        const float l = a + 1.3f, r = c - 1.3f, k = (l + r) / 2, z = 74.7f, t = 76.0f; boxW(w, {l, B + .2f, Z}, {r, Y, z}, M, S, 16);
        m.frame({0, 0, 0}); m.tint = S; const float b = B + .2f; m.poly({{r, Y, z}, {l, Y, z}, {k, Y, t}}, M); m.poly({{l, b, z}, {r, b, z}, {k, b, t}}, M);      // the gable, its back, and a raking moulding on each slope
        for (int s = 0; s < 2; s++) { const float e = s ? r : l; const vec3 A{e, b, z}, C{e, Y + .22f, z}, D{k, Y + .22f, t + .05f}, E{k, b, t + .05f}; const vec3 u{0, 0, .22f}; if (s) { m.quad(A + u, E + u, D + u, C + u, M); m.quad(C, C + u, D + u, D, M); } else { m.quad(C + u, D + u, E + u, A + u, M); m.quad(D, D + u, C + u, C, M); } m.tint = {214, 210, 202}; if (s) m.quad({e, Y, z}, C, D, {k, Y, t + .05f}, M); else m.quad(C, {e, Y, z}, {k, Y, t + .05f}, D, M); m.tint = S; }
        m.tint = {}; }
}
static Own reg({}, build);
}
