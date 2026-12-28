// Two round cream pots with clipped cones of evergreen at the head of the steps before Computer Science, from May to October (summer film; both winter films lack them, docs/BACKLOG.md): about 1 m high, one behind the top step, clear of the end of its rail, one at the other end of the landing.
#include "campus.h"
namespace {
void build(World& w) {
    Proto t; t.name = "cs_pot_warm"; t.nlod = 3; t.dist[0] = 14; t.dist[1] = 45; t.dist[2] = 220; t.radius = 1.1f;
    for (int l = 0; l < 3; l++) { MeshBuilder b; b.tint = {216, 209, 190}; const int n = l ? l > 1 ? 10 : 18 : 40;      // a tall bowl on a low foot, with a rolled rim and one bead under it
        if (l < 2) b.lathe({{.215f, 0}, {.235f, .015f}, {.235f, .05f}, {.215f, .075f}, {.245f, .14f}, {.315f, .42f}, {.362f, .72f}, {.376f, .83f}, {.392f, .838f}, {.395f, .855f}, {.382f, .866f}, {.386f, .90f}, {.418f, .915f}, {.430f, .945f}, {.424f, .98f}, {.402f, .995f}, {.380f, .985f}, {.366f, .92f}}, n, {0, 0, 0}, M_SASH);
        else b.lathe({{.225f, 0}, {.245f, .14f}, {.362f, .72f}, {.384f, .88f}, {.428f, .945f}, {.402f, .995f}, {.366f, .92f}}, n, {0, 0, 0}, M_SASH);
        b.tint = {62, 48, 36}; b.lathe({{.372f, 0}, {0, .02f}}, l ? 10 : 24, {0, 0, .925f}, M_SOIL); t.lod[l].v = b.v; t.lod[l].i = b.i; } w.addProto(std::move(t));
    int k = 0; for (vec2 q : {vec2{25.90f, 149.85f}, vec2{17.0f, 152.0f}}) { const float z = w.groundZ(q.x, q.y); w.put("cs_pot_warm", {q.x, q.y, z}, 1.3f * float(++k)); plant(w, "fair:arbor", q.x, q.y, .36f, 1.42f, {214, 232, 196}, z + .90f); }
}
Own reg({}, build, 2);
}  // namespace
