// Doors, rails and boards of the west front of the Cathedral of St John the Divine. Photographs (looked at only): Commons Morningside_Heights_May_2026_105 and _106 (rails, cloths, boards), Flickr
// 76807015@N03/10320415105 (teak and iron of the south portal, close), 125764060@N05/34643591864 and "small south door" of the same walk (upper half fixed, lower leaves folded in, glass doors in brass), LPC LP-2585.
#pragma once
#include "cathedral.h"
#include "doorkit.h"
namespace cath {
const Tint TEAK{112, 60, 44}, WIRON{40, 40, 42};
// a flat plate of wrought iron with its edges, outline counter-clockwise in x and z
inline void ironPlate(MeshBuilder& b, const Pts& p, float y0, float y1) { face(b, p, {}, y0, M_IRON); for (size_t k = 0; k < p.size(); k++) { const vec2 a = p[k], c = p[(k + 1) % p.size()]; b.quad({a.x, y1, a.y}, {c.x, y1, c.y}, {c.x, y0, c.y}, {a.x, y0, a.y}, M_IRON); } }
inline Pts petal(vec2 c, float turn, float r0, float r1, float w, int n) {      // a pointed leaf from r0 to r1 along turn
    const vec2 d{std::cos(turn), std::sin(turn)}, s{-d.y, d.x}; Pts p; for (int k = 0; k < n; k++) { const float t = float(k) / n; p.push_back(c + d * mixf(r0, r1, t) - s * (w * std::sin(PI * std::pow(t, .8f)))); } for (int k = 0; k < n; k++) { const float t = 1 - float(k) / n; p.push_back(c + d * mixf(r0, r1, t) + s * (w * std::sin(PI * std::pow(t, .8f)))); } return p; }
// the openwork rosette in the middle of every field: four leaves about a boss, four smaller between them, and arms that run out to either side and roll up. hw: half the width of the leaf of the door, h: height of the field
inline void rosette(MeshBuilder& b, float x, float y, float z, float hw, float h, int l) {
    b.tint = WIRON; const float H = std::min(h * .33f, .29f), W = hw * .46f; const vec2 c{x, z};
    if (l) { ironPlate(b, {{x - W, z}, {x, z - H}, {x + W, z}, {x, z + H}}, y - .010f, y); b.box({x - hw * .82f, y - .008f, z - .010f}, {x + hw * .82f, y, z + .010f}, M_IRON, NOB); return; }
    for (int k = 0; k < 4; k++) { const float a = k * PI / 2; ironPlate(b, petal(c, a, .035f, k & 1 ? H : W, k & 1 ? .046f : .038f, 5), y - .011f, y); ironPlate(b, petal(c, a + (k & 1 ? .82f : .75f), .030f, (H + W) * .37f, .034f, 4), y - .009f, y); }
    b.sphere({x, y - .010f, z}, {.040f, .020f, .040f}, 10, M_IRON);
    auto roll = [&](float s, float u) { std::vector<vec3> p{{x + s * W * .30f, y - .007f, z + u * H * .42f}, {x + s * W * .85f, y - .007f, z + u * H * .60f}}; const vec2 m{x + s * hw * .76f, z + u * H * .42f}; for (int k = 0; k <= 7; k++) { const float t = k / 7.f, a = PI * .62f - t * PI * 1.75f, r = mixf(H * .24f, H * .10f, t); p.push_back({m.x + s * r * std::cos(a), y - .007f, m.y + u * r * std::sin(a)}); } b.tube(p, .0075f, 4, M_IRON); };
    for (float s : {-1.f, 1.f}) { for (float u : {-1.f, 1.f}) roll(s, u); b.tube({{x + s * W * .95f, y - .007f, z}, {x + s * hw * .62f, y - .007f, z}, {x + s * hw * .84f, y - .009f, z}}, .0085f, 4, M_IRON); b.sphere({x + s * hw * .86f, y - .009f, z}, {.020f, .010f, .020f}, 6, M_IRON); b.sphere({x, y - .008f, z + s * H * 1.04f}, {.017f, .009f, .021f}, 6, M_IRON); }
}
// one leaf of teak from x0 to x1 and z0 to z1, its face at y: boards with open joints, iron along its edges with a row of studs, n fields with a rosette each; part: the height of the joint across the leaf (0: none), pull: height of the small bar one draws it by
inline void teakLeaf(MeshBuilder& b, float x0, float x1, float y, float z0, float z1, int n, int l, float part = 0, float pull = 0, float seed = 0) {
    const float w = x1 - x0, hw = w / 2, xc = (x0 + x1) / 2, h = (z1 - z0) / n; auto shade_ = [&](float k) { return Tint{uint8_t(TEAK.r * k), uint8_t(TEAK.g * k), uint8_t(TEAK.b * k)}; };
    if (l == 2) { b.tint = TEAK; b.quad({x0, y, z0}, {x1, y, z0}, {x1, y, z1}, {x0, y, z1}, M_WOOD); for (int k = 0; k < n; k++) rosette(b, xc, y, z0 + h * (k + .5f), hw, h, 2); b.tint = WIRON; for (float x : {x0, x1 - .05f}) b.box({x, y - .008f, z0}, {x + .05f, y, z1}, M_IRON, NOB); b.tint = {}; return; }
    const int m = std::max(4, int(w / .155f + .5f)); const float pw = w / m; b.tint = {14, 11, 10}; b.quad({x0, y + .012f, z0}, {x1, y + .012f, z0}, {x1, y + .012f, z1}, {x0, y + .012f, z1}, M_DARK);
    std::vector<float> cut{z0}; if (part > 0) cut.push_back(part); cut.push_back(z1);
    for (size_t c = 0; c + 1 < cut.size(); c++) for (int k = 0; k < m; k++) { const float q = hashf(int(seed * 97) + k + int(c) * 31, int(x0 * 50) + 7), g = .0016f, dy = .0018f * (hashf(k + 5, int(x1 * 40) + int(c)) - .5f); b.tint = shade_(.80f + .42f * q); b.box({x0 + pw * k + g, y + dy, cut[c] + (c ? .003f : 0)}, {x0 + pw * (k + 1) - g, y + .016f, cut[c + 1] - .003f}, M_WOOD, NOB); }
    b.tint = WIRON; const float e = .046f; for (float x : {x0, x1 - e}) b.box({x, y - .009f, z0}, {x + e, y, z1}, M_IRON, NOB); for (float z : {z0, z1 - e}) b.box({x0 + e, y - .008f, z}, {x1 - e, y, z + e}, M_IRON, NOB | 1 | 2); if (part > 0) for (float z : {part - .042f, part + .004f}) b.box({x0 + e, y - .009f, z}, {x1 - e, y, z + .038f}, M_IRON, NOB | 1 | 2);
    if (l == 0) { const int s = std::max(2, int((z1 - z0) / .145f)); for (float x : {x0 + e / 2, x1 - e / 2}) for (int k = 0; k < s; k++) b.sphere({x, y - .009f, z0 + (z1 - z0) * (k + .5f) / s}, {.0125f, .010f, .0125f}, 6, M_IRON); if (part > 0) for (int k = 0; k < 6; k++) b.sphere({x0 + e + (w - 2 * e) * (k + .5f) / 6, y - .009f, part - .023f}, {.0110f, .009f, .0110f}, 6, M_IRON); }
    for (int k = 0; k < n; k++) rosette(b, xc, y, z0 + h * (k + .5f), hw, h, l);
    if (pull > 0) { const float z = z0 + pull, u = std::min(.13f, hw * .4f); b.tint = {34, 34, 36}; for (float s : {-1.f, 1.f}) b.box({xc + s * u - .018f, y - .012f, z - .030f}, {xc + s * u + .018f, y, z + .030f}, M_IRON, NOB); b.tube({{xc - u, y - .008f, z}, {xc - u, y - .052f, z}, {xc + u, y - .052f, z}, {xc + u, y - .008f, z}}, .0095f, l ? 4 : 8, M_IRON); }
    b.tint = {};
}
// the way in by the small south door: the lower leaves folded back into the porch, behind them a pair of glass doors in brass under a light, a mat, dark boards on the sides. In the frame of the front (F), the middle at x, the face of the leaves at y
void southWay(World& w, Side& F, float x, float y, float hw, float zf, float zh);
void frontBoards(World& w, Side& F, float zPavement);
}
