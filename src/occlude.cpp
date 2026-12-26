// Leaves out what stands behind buildings. A 1 m map of solid building columns is made from the finished walls and roofs when the world loads; every frame the
// horizon those columns draw around the eye is traced outwards, and a box whose top stays under that horizon in every direction it covers cannot be seen.
#include "inside.h"
#include "render.h"
#include <cstring>
float roofAt(vec2 q, int skip);
static const float OX = -470, OY = -780; static const int GW = 960, GH = 1761, AZ = 720;
static float ringAt(int k) { return k < 90 ? 3.f + k * 1.5f : k < 170 ? 138.f + (k - 90) * 3.f : 378.f + (k - 170) * 6.f; }      // sample distances
static int ringOf(float d) { return d < 138 ? int((d - 3.f) / 1.5f) : d < 378 ? 90 + int((d - 138.f) / 3.f) : 170 + int((d - 378.f) / 6.f); }  // last sample not beyond d
void Occluder::build(const World& w) {
    auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<float> top(size_t(GW) * GH, -1e9f); std::vector<uint8_t> wall(top.size(), 0), foot(top.size(), 0); std::vector<float> gz(top.size(), -1e9f);
    parallelFor(GH, [&](int j) { for (int i = 0; i < GW; i++) foot[size_t(j) * GW + i] = roofAt({OX + i + .5f, OY + j + .5f}, -1) > -1e8f; }, 32);
    auto solid = [&](vec3 a, vec3 b, vec3 c) {
        float x0 = std::min({a.x, b.x, c.x}) - OX, x1 = std::max({a.x, b.x, c.x}) - OX, y0 = std::min({a.y, b.y, c.y}) - OY, y1 = std::max({a.y, b.y, c.y}) - OY; if (x1 < 1 || y1 < 1 || x0 > GW - 2 || y0 > GH - 2) return;
        float det = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y), area = length(cross(b - a, c - a));
        if (std::fabs(det) > .05f * area) {         // roofs and floors: highest surface over each cell centre
            for (int j = std::max(0, int(y0)); j <= std::min(GH - 1, int(y1)); j++) for (int i = std::max(0, int(x0)); i <= std::min(GW - 1, int(x1)); i++) { float px = OX + i + .5f - a.x, py = OY + j + .5f - a.y, u = (px * (c.y - a.y) - (c.x - a.x) * py) / det, v = ((b.x - a.x) * py - px * (b.y - a.y)) / det; if (u < 0 || v < 0 || u + v > 1) continue; float& z = top[size_t(j) * GW + i]; z = std::max(z, a.z + (b.z - a.z) * u + (c.z - a.z) * v); }
        } else {                                     // walls: the cells they cross between knee and head height
            vec3 nn = cross(b - a, c - a); float nl = std::sqrt(nn.x * nn.x + nn.y * nn.y) + 1e-9f, mx = (a.x + b.x + c.x) / 3, my = (a.y + b.y + c.y) / 3; for (float sd : {1.6f, -1.6f}) { int gi = int(mx + nn.x / nl * sd - OX), gj = int(my + nn.y / nl * sd - OY); if (gi < 0 || gj < 0 || gi >= GW || gj >= GH) continue; float& g = gz[size_t(gj) * GW + gi]; if (g < -1e8f) g = w.groundZ(OX + gi + .5f, OY + gj + .5f);        // the pavement on either side of it
            float lo = std::min({a.z, b.z, c.z}), hi = std::max({a.z, b.z, c.z}); if (lo > g + 3 || hi < g + 1) continue; vec3 e[3] = {a, b, c};
            for (int k = 0; k < 3; k++) { vec3 p = e[k], q = e[(k + 1) % 3]; if (std::max(p.z, q.z) < g + 1 || std::min(p.z, q.z) > g + 3) continue; int n = 1 + int(length(vec2{q.x - p.x, q.y - p.y}) * 3); for (int s = 0; s <= n; s++) { float f = float(s) / n; int i = int(p.x + (q.x - p.x) * f - OX), j = int(p.y + (q.y - p.y) * f - OY); if (i >= 0 && j >= 0 && i < GW && j < GH) wall[size_t(j) * GW + i] = 1; } } }
        }
    };
    for (size_t t = 0; t < nt; t++) solid(m.v[m.i[t * 3]].p, m.v[m.i[t * 3 + 1]].p, m.v[m.i[t * 3 + 2]].p);
    // what the rooms cut out of a house (inside.cpp: doors, their frames, panes) closes it as before; without it the search below ran in at the door and the whole house hid nothing any more
    for (size_t k = 0; k < w.protos.size(); k++) if (w.protos[k].name.rfind("in_", 0) == 0) for (auto& q : w.inst[k]) { auto& M = w.protos[k].lod[0]; const float c = std::cos(q.yaw), s = std::sin(q.yaw); auto at = [&](uint32_t i) { const vec3 v = M.v[i].p * q.scale; return q.p + vec3{v.x * c - v.y * s, v.x * s + v.y * c, v.z}; }; for (size_t t = 0; t + 2 < M.i.size(); t += 3) solid(at(M.i[t]), at(M.i[t + 1]), at(M.i[t + 2])); }
    for (int j = 868; j < 885; j++) for (int i = 445; i < 496; i++) { float& z = top[size_t(j) * GW + i]; z = std::min(z, 83.1f); }      // the cage on the roof of Uris Hall stands on legs (b_uris.cpp): one looks through under it
    // porches, arcades and passages are reached from outside without crossing a wall, so they are not solid
    for (int j : {778, 779, 780}) wall[size_t(j) * GW + 540] = 1;      // the great door of St Paul's hangs apart from the walls (b_chapel_inside.cpp)
    std::vector<uint8_t> open(top.size(), 0); std::vector<int> q; for (int j = 1; j < GH - 1; j++) for (int i = 1; i < GW - 1; i++) { int k = j * GW + i; if (!foot[k]) { open[k] = 1; if (wall[k]) continue; if (foot[k - 1] || foot[k + 1] || foot[k - GW] || foot[k + GW]) q.push_back(k); } }
    for (size_t s = 0; s < q.size(); s++) for (int d : {-1, 1, -GW, GW}) { int k = q[s] + d; if (k < GW || k >= GW * (GH - 1) || k % GW == 0 || k % GW == GW - 1) continue; if (!open[k] && foot[k] && !wall[k]) { open[k] = 1; q.push_back(k); } }
    h.assign(top.size(), -1e9f); size_t n = 0; for (int j = 2; j < GH - 2; j++) for (int i = 2; i < GW - 2; i++) { float z = 1e9f; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { int k = (j + y) * GW + i + x; if (open[k] || !foot[k]) { z = -1e9f; break; } z = std::min(z, top[k]); } if (z > -1e8f) { h[size_t(j) * GW + i] = z - .4f; n++; } }
    {   // a door stands at the end of a way in: from each one a lane is cleared outwards until it comes to open air, so that a deep porch or a passage with steps in it, which the search above took for solid, hides none (East Campus's passage)
        int doors = 0, freed = 0, shut = 0; auto at = [&](float x, float y) -> float* { const int i = int(std::floor(x - OX)), j = int(std::floor(y - OY)); return i < 2 || j < 2 || i >= GW - 2 || j >= GH - 2 ? nullptr : &h[size_t(j) * GW + i]; };
        for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) { const std::string& nm = w.protos[k].name; const bool gate = nm.find("gateleaf") != std::string::npos || nm.find("leafgate") != std::string::npos; if (!gate && (nm.find("door") == std::string::npos || nm == "hall_doorpane")) continue; for (const Inst& i : w.inst[k]) for (int way = 0; way < (gate ? 2 : 1); way++) { doors++; const float sg = way ? -1.f : 1.f; const vec2 o{sg * std::sin(i.yaw), -sg * std::cos(i.yaw)}, t{o.y, -o.x}; const float z = i.p.z + 2.5f; int far = -1; bool solid = false;
            for (int d = 1; d <= 30 && far < 0; d++) { const float x = i.p.x + o.x * d, y = i.p.y + o.y * d; const float* c = at(x, y); if (!c || !foot[size_t(c - h.data())]) { far = d; break; } for (float e : {-1.f, 0.f, 1.f}) if (const float* q = at(x + t.x * e, y + t.y * e); q && *q > z) solid = true; }      // as far as the edge of the building it stands under
            if (!solid) continue; if (far < 0) { shut++; if (getenv("OCCDOORS")) fprintf(stderr, "occluder: door shut in at %.1f %.1f %.1f %s\n", i.p.x, i.p.y, i.p.z, w.protos[k].name.c_str()); continue; } freed++; if (getenv("OCCDOORS")) fprintf(stderr, "occluder: door freed at %.1f %.1f %.1f, %d m %s\n", i.p.x, i.p.y, i.p.z, far, w.protos[k].name.c_str());
            for (float d = 0; d <= far + 1.f; d += .5f) for (float e = -2.5f; e <= 2.5f; e += .5f) if (float* c = at(i.p.x + o.x * d + t.x * e, i.p.y + o.y * d + t.y * e)) *c = -1e9f; } }
        fprintf(stderr, "occluder: %d of %d doors stood in a way that counted as solid, %d are shut in\n", freed, doors, shut); }
    {   // the ground itself: whoever stands in Manhattan Valley or down in the parks sees nothing of the streets on the heights. Lowest ground within 9 m, less a metre: no pit, cutting or stair is closed by it
        const int Q = 3, W = GW / Q, H = GH / Q; std::vector<float> a(size_t(W) * H), b(a.size()); parallelFor(H, [&](int j) { for (int i = 0; i < W; i++) { const float x = OX + (i + .5f) * Q, y = OY + (j + .5f) * Q; a[size_t(j) * W + i] = std::min({w.groundZ(x, y), w.streetZ(x, y), w.terrain.at(x, y)}); } }, 8);
        for (int pass = 0; pass < 2; pass++) { for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) { float z = 1e9f; for (int d = -3; d <= 3; d++) { const int x = pass ? i : std::clamp(i + d, 0, W - 1), y = pass ? std::clamp(j + d, 0, H - 1) : j; z = std::min(z, a[size_t(y) * W + x]); } b[size_t(j) * W + i] = z; } a.swap(b); }
        land.assign(a.size(), 0); for (size_t k = 0; k < a.size(); k++) land[k] = a[k] - 1; }
    if (getenv("OCCMAP")) { FILE* f = fopen(getenv("OCCMAP"), "wb"); fprintf(f, "P6 %d %d 255\n", GW, GH); for (int j = GH - 1; j >= 0; j--) for (int i = 0; i < GW; i++) { size_t k = size_t(j) * GW + i; uint8_t c[3] = {uint8_t(foot[k] ? 90 + 90 * open[k] : 0), uint8_t(h[k] > -1e8f ? 200 : 0), uint8_t(wall[k] ? 255 : 0)}; fwrite(c, 1, 3, f); } fclose(f); }
    hz.assign(size_t(AZ) * RINGS, -1e9f); fprintf(stderr, "occluder: %.0f ha of solid building\n", n / 1e4);
}
void Occluder::look(vec3 e) {
    const float still = tierNow() < 2 ? .3f : 0.f;      // on small devices the horizon of a place a step away does: the columns are taken half a metre lower than they are, and this is the dearest thing a walking eye asks for
    if (h.empty() || (on && std::fabs(e.x - eye.x) <= still && std::fabs(e.y - eye.y) <= still && std::fabs(e.z - eye.z) <= still * .3f)) return; eye = e; int i = int(e.x - OX), j = int(e.y - OY); on = !(i >= 0 && j >= 0 && i < GW && j < GH && h[size_t(j) * GW + i] > e.z);
    inside::Box own; const bool in = inside::within(e, &own); if (in) { on = true; own.lo = own.lo - vec3{3, 3, 0}; own.hi = own.hi + vec3{3, 3, 0}; }      // the walls round the eye have doors and windows
    // hz lies ring by ring, all directions side by side: whoever asks (hidden) looks along one ring
    static std::vector<vec2> way; static float at[RINGS]; if (way.empty()) { for (int k = 0; k < RINGS; k++) at[k] = ringAt(k); way.resize(AZ); for (int a = 0; a < AZ; a++) { const float t = (a + .5f) * 2 * PI / AZ; way[size_t(a)] = {std::cos(t), std::sin(t)}; } }
    parallelFor(AZ / 16, [&](int b) { float r[16][RINGS]; for (int q = 0; q < 16; q++) { const float cx = way[size_t(b * 16 + q)].x, cy = way[size_t(b * 16 + q)].y; float m = -1e9f; for (int k = 0; k < RINGS; k++) { const float d = at[k]; int i = int(std::floor(e.x + cx * d - OX)), j = int(std::floor(e.y + cy * d - OY)); if (in && e.x + cx * d > own.lo.x && e.x + cx * d < own.hi.x && e.y + cy * d > own.lo.y && e.y + cy * d < own.hi.y) { r[q][k] = m; continue; } if (i >= 0 && j >= 0 && i < GW && j < GH) { float z = h[size_t(j) * GW + i]; if (d > 60) z = std::max(z, land[size_t(j / 3) * size_t(GW / 3) + size_t(i / 3)]); m = std::max(m, (z - e.z) / d); } r[q][k] = m; } }
        for (int k = 0; k < RINGS; k++) for (int q = 0; q < 16; q++) hz[size_t(k) * AZ + size_t(b * 16 + q)] = r[q][k]; }, 6);
}
// Good to a fiftieth of the step between two directions, and five times as fast; thousands of boxes ask in every frame.
static float turnOf(float y, float x) { const float ax = std::fabs(x), ay = std::fabs(y), a = std::min(ax, ay) / std::max(std::max(ax, ay), 1e-9f), s = a * a; float r = ((-.0464964749f * s + .15931422f) * s - .327622764f) * s * a + a; if (ay > ax) r = PI / 2 - r; if (x < 0) r = PI - r; return y < 0 ? -r : r; }
bool Occluder::hidden(vec3 lo, vec3 hi) const {
    if (!on) return false; const float x0 = lo.x - eye.x, x1 = hi.x - eye.x, y0 = lo.y - eye.y, y1 = hi.y - eye.y, dx = std::max({0.f, x0, -x1}), dy = std::max({0.f, y0, -y1}), d2 = dx * dx + dy * dy; if (d2 < 36) return false; const float dn = std::sqrt(d2);
    const float rise = hi.z - eye.z; float s = rise / dn; if (rise <= 0) { const float fx = std::max(std::fabs(x0), std::fabs(x1)), fy = std::max(std::fabs(y0), std::fabs(y1)); s = rise / std::sqrt(fx * fx + fy * fy); } const int k = std::min(RINGS - 1, ringOf(dn));
    float a, b;      // from which direction to which it stands: two of its corners
    if (y0 > 0) a = turnOf(x1 > 0 ? y0 : y1, x1), b = turnOf(x0 < 0 ? y0 : y1, x0); else if (y1 < 0) a = turnOf(x0 < 0 ? y1 : y0, x0), b = turnOf(x1 > 0 ? y1 : y0, x1); else if (x0 > 0) a = turnOf(y0, x0), b = turnOf(y1, x0); else a = turnOf(y1, x1), b = turnOf(y0, x1) + 2 * PI;
    const int a0 = int(std::floor(a * (AZ / (2 * PI)) - .5f)) - 1, a1 = int(std::ceil(b * (AZ / (2 * PI)) - .5f)) + 1; const float* r = &hz[size_t(k) * AZ]; for (int q = a0; q <= a1; q++) if (r[q < 0 ? q + AZ : q >= AZ ? q - AZ : q] < s) return false; return true;
}
// The lowest and the highest slope of the horizon that any box inside this one can meet: most of its pieces lie clearly below or above and need no look of their own.
vec2 Occluder::band(vec3 lo, vec3 hi) const {
    if (!on || (lo.x < eye.x + 6 && hi.x > eye.x - 6 && lo.y < eye.y + 6 && hi.y > eye.y - 6)) return {-1e9f, 1e9f};
    const float dx = std::max({0.f, lo.x - eye.x, eye.x - hi.x}), dy = std::max({0.f, lo.y - eye.y, eye.y - hi.y}), fx = std::max(std::fabs(lo.x - eye.x), std::fabs(hi.x - eye.x)), fy = std::max(std::fabs(lo.y - eye.y), std::fabs(hi.y - eye.y)); const int k0 = std::min(RINGS - 1, ringOf(std::sqrt(dx * dx + dy * dy))), k1 = std::min(RINGS - 1, ringOf(std::sqrt(fx * fx + fy * fy)));
    const float c = std::atan2((lo.y + hi.y) / 2 - eye.y, (lo.x + hi.x) / 2 - eye.x); float mn = 0, mx = 0; for (float x : {lo.x, hi.x}) for (float y : {lo.y, hi.y}) { float d = std::atan2(y - eye.y, x - eye.x) - c; d -= std::round(d / (2 * PI)) * 2 * PI; mn = std::min(mn, d); mx = std::max(mx, d); }
    vec2 b{1e9f, -1e9f}; const int a0 = int(std::floor((c + mn) * AZ / (2 * PI) - .5f)) - 2, a1 = int(std::ceil((c + mx) * AZ / (2 * PI) - .5f)) + 2; for (int a = a0; a <= a1; a++) { const float* r = &hz[size_t(((a % AZ) + AZ) % AZ)]; b.x = std::min(b.x, r[k0 * AZ]); b.y = std::max(b.y, r[k1 * AZ]); } return b;
}
bool Occluder::hidden(vec3 lo, vec3 hi, vec2 b) const {      // the same answer as hidden(lo, hi); b: band() of a box round this one
    const float rise = hi.z - eye.z, dx = rise > 0 ? std::max({0.f, lo.x - eye.x, eye.x - hi.x}) : std::max(std::fabs(lo.x - eye.x), std::fabs(hi.x - eye.x)), dy = rise > 0 ? std::max({0.f, lo.y - eye.y, eye.y - hi.y}) : std::max(std::fabs(lo.y - eye.y), std::fabs(hi.y - eye.y)), s = rise / std::max(1e-3f, std::sqrt(dx * dx + dy * dy)); return s < b.x || (s <= b.y && hidden(lo, hi));
}
