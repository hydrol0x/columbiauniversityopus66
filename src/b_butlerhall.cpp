// Butler Hall, 400 West 119th Street: its west wall over the low houses, which every look east from the campus roofs meets (drone2, 198 s): dark brown brick in panels framed by thin white courses, single and paired windows, a flue down the wall. The street fronts stand in blocks_east.inl.
#include "frontkit.h"
namespace {
using namespace fk;
void build(World& w) {
    const Tint B{140, 138, 148}, W{206, 202, 196}, FR{58, 54, 50}; const Mat M = M_BRICK_BUFF;
    Front F(w, {237.5f, 130.9f}, {237.5f, 101.6f}, 88.5f); const float L = F.len(), g = 42.4f, Z = 85.0f; std::vector<Op> o, t; std::vector<char> two;
    struct Col { float x, hw; bool pair; }; for (auto& c : {Col{2.0f, .46f, false}, Col{5.6f, .28f, false}, Col{7.8f, .46f, false}, Col{11.1f, .48f, false}, Col{14.6f, .98f, true}, Col{18.2f, .98f, true}, Col{21.6f, .46f, false}, Col{25.1f, .98f, true}, Col{28.2f, .46f, false}}) for (int k = 0; k < 14; k++) { const float h = 84.6f - 2.95f * k; if (h - 1.5f < g + .6f) break; o.push_back({c.x, c.hw, h - (c.hw < .3f ? .8f : 1.5f), h}); two.push_back(c.pair); }
    F.wall(0, L, 37.6f, Z, o, M, B, .16f); for (size_t k = 0; k < o.size(); k++) { const Op& a = o[k]; F.win(two[k] ? "win_pair" : a.hw < .3f ? "win_fixed" : "win_dh", a, .13f, FR); F.box(a.x - a.hw - .05f, a.x + a.hw + .05f, -.05f, .02f, a.z0 - .11f, a.z0, M_LIMESTONE, W, 8); }
    for (float x : {2.6f, 4.9f, 7.8f, 10.8f}) t.push_back({x, .8f, 86.7f, 88.0f}); for (float x : {13.9f, 15.4f, 17.6f, 19.1f, 20.9f, 22.4f}) t.push_back({x, .28f, 86.7f, 88.0f}); const float e = 130.9f - 107.1f;      // the top storey under the parapet, and the lower corner beside it
    F.wall(0, e, Z, 89.3f, t, M, B, .16f); for (auto& a : t) F.win(a.hw > .5f ? "win_pair" : "win_fixed", a, .13f, FR); F.wall(e, L, Z, 86.2f, {}, M, B, 0); F.box(0, e, 0, .30f, 89.2f, 89.36f, M_LIMESTONE, W, 0); F.box(e, L, 0, .30f, 86.1f, 86.24f, M_LIMESTONE, W, 0);
    for (float z : {86.0f, 79.85f, 79.15f, 70.1f, 68.1f, 56.4f, 55.7f}) F.box(1.1f, L - .1f, -.05f, .02f, z, z + .16f, M_LIMESTONE, W, 0); for (float x : {1.1f, L - .42f}) for (vec2 q : {vec2{79.95f, 86.1f}, vec2{70.2f, 79.2f}, vec2{56.5f, 68.2f}}) F.box(x, x + .16f, -.05f, .02f, q.x, q.y, M_LIMESTONE, W, 48);
    F.box(12.4f, 13.0f, -.32f, .02f, g, 90.6f, M, B, 16); F.box(12.35f, 13.05f, -.36f, .36f, 90.6f, 90.75f, M_LIMESTONE, W, 0);
}
static Own reg({}, build);
}
