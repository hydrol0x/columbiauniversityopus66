// Sample walls of the masonry kit, drawn only when MASONRY_TEST=1 (on the lawn south of Low): for looking at bond, arches and mouldings close up.
#include "campus.h"
#include "masonry.h"
static void build(World& w) {
    if (!getenv("MASONRY_TEST")) return; using namespace mas; MeshBuilder& b = w.st; const float g = 60; size_t i0 = b.i.size();
    auto wallAt = [&](float x, float y, float yaw) { b.frame({x, y, 0}, yaw); };
    {   wallAt(-5, -20, 0); Wall W(b, M_BRICK_HALL, {238, 226, 226}, 0, 10, g, g + 7); W.pier(0, 1.2f, g, g + 7, .06f); W.pier(8.8f, 10, g, g + 7, .06f); int a = W.open(3.2f, .62f, g + 1, g + 3.2f, .28f); W.jack(a, .27f); int c = W.open(6.6f, .8f, g + .6f, g + 3.4f, .3f, .8f); W.rings(c, 3); W.soldiers(1.2f, 8.8f, W.course(g + 4.6f)); W.headers(1.2f, 8.8f, W.course(g + 4.6f) - W.courses(1)); W.headers(1.2f, 8.8f, W.course(g + 4.6f) + W.courses(3)); W.slant(0, 1.2f, W.course(g + 4.6f), W.courses(4), 60); W.zigzag(1.2f, 8.8f, W.course(g + 5.4f), W.courses(4)); W.oval(5, g + 6.3f, .45f, .3f, .2f); W.build(); fprintf(stderr, "wall A %d triangles\n", W.triangles);
        b.tint = LS; sill(b, 3.2f, .62f, g + 1, .16f, .2f, .06f, .1f, M_LIMESTONE); run(b, 0, 10, -.06f, profile("cornice", .6f, .5f), g + 7, M_LIMESTONE, .3f, .3f); run(b, 0, 10, -.06f, profile("string", .2f, .1f), g + .2f, M_LIMESTONE, .3f, .3f); b.tint = {}; }
    {   wallAt(5, -20, PI / 2); Wall W(b, M_BRICK_HALL, {238, 226, 226}, 0, 6, g, g + 7); W.diaper(1.0f, 5.0f, g + .5f, g + 3.f, 6); W.quoins(0, .6f, g, g + 7, 5, 1, .03f); W.herringbone(2, 4, g + 4, g + 5); W.panel(1.5f, 4.5f, g + 3.6f, g + 5.4f, .08f); W.build(); fprintf(stderr, "wall B %d triangles\n", W.triangles); dogtooth(b, .6f, 6, g + 6, M_BRICK_HALL); corbel(b, .6f, 6, g + 6.2f, {.03f, .06f, .09f}, M_BRICK_HALL); }
    {   wallAt(-5, -14, -PI / 2); Rustic r; std::vector<std::vector<vec2>> ob; ob.push_back({{2.4f, g + .8f}, {3.6f, g + .8f}, {3.6f, g + 2.f}, {2.4f, g + 2.f}}); ob.push_back(voussoirs(b, 3, .6f, g + 2.f, .5f, 7, .25f, .03f, .03f, M_LIMESTONE, LS)); rustic(b, 0, 6, g, g + 4, r, ob); Wall W(b, M_BRICK_HALL, {238, 226, 226}, 0, 6, g + 4, g + 7); int a = W.open(3, .6f, g + 4.6f, g + 6.2f, .25f, .2f); W.rings(a, 1, .2f); W.build(); b.tint = {}; quoins(b, 0, 1, g + 4, g + 7, .35f, .6f, .35f, .03f, .02f, M_LIMESTONE, LS); jambBlocks(b, 3, .6f, g + 4.6f, g + 6.0f, .3f, .3f, .15f, .02f, .01f, M_LIMESTONE, LS); }
    b.frame({0, 0, 0}); b.tint = {}; fprintf(stderr, "masonry test: %d triangles\n", int((b.i.size() - i0) / 3));
}
static Own reg({}, build);
