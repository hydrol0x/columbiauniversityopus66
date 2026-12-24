// Tells every pane of the still world how large it is and how high it hangs, for the dirt on it (shaders/grime.glsl): u, v in metres from its lower left corner; ex 0, 1 width and height,
// 2 height of its lower edge above the ground, each in units of 4 cm; ex 3: 2. Panes that are not rectangles, and the hung units of the Northwest Corner Building (ex 3 = 1) and wire cloth in railings (ex 3 = 3), stay as they are.
#include "world.h"
#include <cmath>
static int mark(Mesh& m, const World& w) {
    int n = 0; for (size_t t = 0; t + 5 < m.i.size(); t += 3) {
        const uint32_t a = m.i[t]; if (a + 3 >= m.v.size()) continue; const int mt = m.v[a].mat; if ((mt != M_GLASS && mt != M_CURTAINWALL && mt != M_LITROOM) || m.v[a].ex[3]) continue;
        const uint32_t want[6] = {a, a + 1, a + 2, a, a + 2, a + 3}; bool ok = true; for (int k = 0; k < 6; k++) ok &= m.i[t + size_t(k)] == want[k]; if (!ok) continue;
        vec3 nn = unpackN(m.v[a].n); if (std::fabs(nn.z) > .5f) continue; vec2 d = normalize(vec2{-nn.y, nn.x}); float u0 = 1e9f, u1 = -1e9f, z0 = 1e9f, z1 = -1e9f; vec3 c{0, 0, 0};
        for (uint32_t k = a; k < a + 4; k++) { const vec3 p = m.v[k].p; const float u = p.x * d.x + p.y * d.y; u0 = std::min(u0, u); u1 = std::max(u1, u); z0 = std::min(z0, p.z); z1 = std::max(z1, p.z); c = c + p * .25f; }
        const float g = w.groundZ(c.x + nn.x * .6f, c.y + nn.y * .6f); auto q = [](float x) { return uint8_t(clampf(x * 25 + .5f, 1, 255)); };
        for (uint32_t k = a; k < a + 4; k++) { Vtx& v = m.v[k]; v.u = v.p.x * d.x + v.p.y * d.y - u0; v.v = v.p.z - z0; v.ex[0] = q(u1 - u0); v.ex[1] = q(z1 - z0); v.ex[2] = q(std::max(0.f, z0 - g)); v.ex[3] = 2; } n++; t += 3;
    } return n;
}
void markPanes(World& w) { const int a = mark(w.st, w), b = mark(w.gl, w); fprintf(stderr, "panes: %d and %d of clear glass know their size\n", a, b); }
