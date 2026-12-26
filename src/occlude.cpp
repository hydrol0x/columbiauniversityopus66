// Leaves out what stands behind buildings. A 1 m map of solid building columns is made from the finished walls and roofs when the world loads; every frame the
// horizon those columns draw around the eye is traced outwards, and a box whose top stays under that horizon in every direction it covers cannot be seen.
#include "render.h"
#include <cstring>
float roofAt(vec2 q, int skip);
static const float OX = -470, OY = -780; static const int GW = 960, GH = 1761, AZ = 720;
static float ringAt(int k) { return k < 90 ? 3.f + k * 1.5f : k < 170 ? 138.f + (k - 90) * 3.f : 378.f + (k - 170) * 6.f; }      // sample distances
static int ringOf(float d) { return d < 138 ? int((d - 3.f) / 1.5f) : d < 378 ? 90 + int((d - 138.f) / 3.f) : 170 + int((d - 378.f) / 6.f); }  // last sample not beyond d
void Occluder::build(const World& w) {
    auto& m = w.st; size_t nt = m.i.size() / 3; std::vector<float> top(size_t(GW) * GH, -1e9f); std::vector<uint8_t> wall(top.size(), 0), foot(top.size(), 0); std::vector<float> gz(top.size(), -1e9f);
    parallelFor(GH, [&](int j) { for (int i = 0; i < GW; i++) foot[size_t(j) * GW + i] = roofAt({OX + i + .5f, OY + j + .5f}, -1) > -1e8f; }, 32);
    auto strike = [&](vec3 a, vec3 b, vec3 c) {      // a wall: the cells it crosses between knee and head height
        vec3 nn = cross(b - a, c - a); float nl = std::sqrt(nn.x * nn.x + nn.y * nn.y) + 1e-9f, mx = (a.x + b.x + c.x) / 3, my = (a.y + b.y + c.y) / 3; for (float sd : {1.6f, -1.6f}) { int gi = int(mx + nn.x / nl * sd - OX), gj = int(my + nn.y / nl * sd - OY); if (gi < 0 || gj < 0 || gi >= GW || gj >= GH) continue; float& g = gz[size_t(gj) * GW + gi]; if (g < -1e8f) g = w.groundZ(OX + gi + .5f, OY + gj + .5f);        // the pavement on either side of it
            float lo = std::min({a.z, b.z, c.z}), hi = std::max({a.z, b.z, c.z}); if (lo > g + 3 || hi < g + 1) continue; vec3 e[3] = {a, b, c};
            for (int k = 0; k < 3; k++) { vec3 p = e[k], q = e[(k + 1) % 3]; if (std::max(p.z, q.z) < g + 1 || std::min(p.z, q.z) > g + 3) continue; int n = 1 + int(length(vec2{q.x - p.x, q.y - p.y}) * 3); for (int s = 0; s <= n; s++) { float f = float(s) / n; int i = int(p.x + (q.x - p.x) * f - OX), j = int(p.y + (q.y - p.y) * f - OY); if (i >= 0 && j >= 0 && i < GW && j < GH) wall[size_t(j) * GW + i] = 1; } } }
    };
    const bool filled = !getenv("OCCBARE");      // for comparison: only what is built fast counts
    for (size_t t = 0; t < nt; t++) {
        vec3 a = m.v[m.i[t * 3]].p, b = m.v[m.i[t * 3 + 1]].p, c = m.v[m.i[t * 3 + 2]].p; float x0 = std::min({a.x, b.x, c.x}) - OX, x1 = std::max({a.x, b.x, c.x}) - OX, y0 = std::min({a.y, b.y, c.y}) - OY, y1 = std::max({a.y, b.y, c.y}) - OY; if (x1 < 1 || y1 < 1 || x0 > GW - 2 || y0 > GH - 2) continue;
        float det = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y), area = length(cross(b - a, c - a));
        if (filled && std::fabs(det) > .05f * area && std::fabs(det) < .7f * area) strike(a, b, c);      // tilted slats of a roller door
        if (std::fabs(det) > .05f * area) {         // roofs and floors: highest surface over each cell centre
            for (int j = std::max(0, int(y0)); j <= std::min(GH - 1, int(y1)); j++) for (int i = std::max(0, int(x0)); i <= std::min(GW - 1, int(x1)); i++) { float px = OX + i + .5f - a.x, py = OY + j + .5f - a.y, u = (px * (c.y - a.y) - (c.x - a.x) * py) / det, v = ((b.x - a.x) * py - px * (b.y - a.y)) / det; if (u < 0 || v < 0 || u + v > 1) continue; float& z = top[size_t(j) * GW + i]; z = std::max(z, a.z + (b.z - a.z) * u + (c.z - a.z) * v); }
        } else {                                     // walls: the cells they cross between knee and head height
            strike(a, b, c);
        }
    }
    if (filled) {      // What fills an opening closes it as well as the wall round it does, though it is set down as a copy of a part: panes, whose rooms are painted (clear glass lies in w.gl and is no part of any copy), door leaves and shutters. Not where clear glass is let into the leaf: there one looks in
        std::vector<uint8_t> clear(top.size(), 0); auto& G = w.gl; for (size_t t = 0; t + 2 < G.i.size(); t += 3) { const vec3 a = G.v[G.i[t]].p, b = G.v[G.i[t + 1]].p, c = G.v[G.i[t + 2]].p; const float g = w.groundZ((a.x + b.x + c.x) / 3, (a.y + b.y + c.y) / 3); if (std::min({a.z, b.z, c.z}) > g + 4 || std::max({a.z, b.z, c.z}) < g) continue; const vec3 e[3] = {a, b, c};
            for (int k = 0; k < 3; k++) { const vec3 p = e[k], q = e[(k + 1) % 3]; const int n = 1 + int(length(vec2{q.x - p.x, q.y - p.y}) * 3); for (int s = 0; s <= n; s++) { const float f = float(s) / n; const int i = int(p.x + (q.x - p.x) * f - OX), j = int(p.y + (q.y - p.y) * f - OY); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) if (i + x >= 0 && j + y >= 0 && i + x < GW && j + y < GH) clear[size_t(j + y) * GW + i + x] = 1; } } }
        auto has = [](const std::string& n, const char* a) { return n.find(a) != std::string::npos; }; size_t parts = 0, set = 0;
        for (size_t k = 0; k < w.protos.size() && k < w.inst.size(); k++) { const Proto& P = w.protos[k]; if (P.tree || P.foliage || P.vehicle || w.inst[k].empty()) continue; const std::string& nm = P.name; const bool leaf = !has(nm, "gateleaf") && !has(nm, "leafgate") && (has(nm, "door") || has(nm, "shutter")); const Mesh& L = P.lod[0];
            std::vector<uint32_t> T; for (uint32_t t = 0; t + 2 < L.i.size(); t += 3) { const int mt = L.v[L.i[t]].mat; if (leaf || mt == M_GLASS || mt == M_CURTAINWALL || mt == M_LITROOM) T.push_back(t); } if (T.empty()) continue; parts++;
            for (const Inst& in : w.inst[k]) { const int i = int(in.p.x - OX), j = int(in.p.y - OY); if (i < 4 || j < 4 || i >= GW - 4 || j >= GH - 4) continue; bool under = false; for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) under |= foot[size_t(j + y) * GW + i + x] != 0; if (!under) continue; const float g = w.groundZ(in.p.x, in.p.y), reach = std::max({P.radius * in.scale, in.hh, in.hw}) + 3; if (in.p.z - reach > g + 12 && in.p.z - reach > w.streetZ(in.p.x, in.p.y) + 12) continue; set++;
                for (uint32_t t : T) { const vec3 a = instXf(in, L.v[L.i[t]]), b = instXf(in, L.v[L.i[t + 1]]), c = instXf(in, L.v[L.i[t + 2]]); const float det = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y), area = length(cross(b - a, c - a)); if (area < 1e-6f || std::fabs(det) > .7f * area) continue; const int ci = int((a.x + b.x + c.x) / 3 - OX), cj = int((a.y + b.y + c.y) / 3 - OY); if (leaf && ci >= 0 && cj >= 0 && ci < GW && cj < GH && clear[size_t(cj) * GW + ci]) continue; strike(a, b, c); } } }
        fprintf(stderr, "occluder: %zu parts with panes or leaves, %zu set near the ground\n", parts, set);
    }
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
    if (getenv("OCCLIST")) for (auto& b : w.bld) {      // houses that hide nothing or little: number, ground plan, share that hides, a place
        int all = 0, hid = 0, op = 0; for (int j = std::max(0, int(b.lo.y - OY)); j <= std::min(GH - 1, int(b.hi.y - OY)); j++) for (int i = std::max(0, int(b.lo.x - OX)); i <= std::min(GW - 1, int(b.hi.x - OX)); i++) { const size_t k = size_t(j) * GW + i; if (!foot[k]) continue; all++; hid += h[k] > -1e8f; op += open[k]; }
        if (all > 60 && b.z1 - b.z0 > 6) fprintf(stderr, "occlist %d %d %.2f %.2f %.0f %.0f %.0f %s\n", b.bin, all, float(hid) / all, float(op) / all, b.c.x, b.c.y, b.z1 - b.z0, b.name.c_str()); }
    if (getenv("OCCMAP")) { FILE* f = fopen(getenv("OCCMAP"), "wb"); fprintf(f, "P6 %d %d 255\n", GW, GH); for (int j = GH - 1; j >= 0; j--) for (int i = 0; i < GW; i++) { size_t k = size_t(j) * GW + i; uint8_t c[3] = {uint8_t(foot[k] ? 90 + 90 * open[k] : 0), uint8_t(h[k] > -1e8f ? 200 : 0), uint8_t(wall[k] ? 255 : 0)}; fwrite(c, 1, 3, f); } fclose(f); }
    hz.assign(size_t(AZ) * RINGS, -1e9f); fprintf(stderr, "occluder: %.0f ha of solid building\n", n / 1e4);
}
void Occluder::look(vec3 e) {
    if (h.empty() || (e.x == eye.x && e.y == eye.y && e.z == eye.z && on)) return; eye = e; int i = int(e.x - OX), j = int(e.y - OY); on = !(i >= 0 && j >= 0 && i < GW && j < GH && h[size_t(j) * GW + i] > e.z);
    parallelFor(AZ, [&](int a) { float t = (a + .5f) * 2 * PI / AZ, cx = std::cos(t), cy = std::sin(t), m = -1e9f; float* r = &hz[size_t(a) * RINGS]; for (int k = 0; k < RINGS; k++) { float d = ringAt(k); int i = int(std::floor(e.x + cx * d - OX)), j = int(std::floor(e.y + cy * d - OY)); if (i >= 0 && j >= 0 && i < GW && j < GH) { float z = h[size_t(j) * GW + i]; if (d > 60) z = std::max(z, land[size_t(j / 3) * size_t(GW / 3) + size_t(i / 3)]); m = std::max(m, (z - e.z) / d); } r[k] = m; } }, 90);
}
bool Occluder::hidden(vec3 lo, vec3 hi) const {
    if (!on) return false; float dx = std::max({0.f, lo.x - eye.x, eye.x - hi.x}), dy = std::max({0.f, lo.y - eye.y, eye.y - hi.y}), dn = std::sqrt(dx * dx + dy * dy); if (dn < 6) return false;
    float fx = std::max(std::fabs(lo.x - eye.x), std::fabs(hi.x - eye.x)), fy = std::max(std::fabs(lo.y - eye.y), std::fabs(hi.y - eye.y)), rise = hi.z - eye.z, s = rise > 0 ? rise / dn : rise / std::sqrt(fx * fx + fy * fy); int k = std::min(RINGS - 1, ringOf(dn));
    float c = std::atan2((lo.y + hi.y) / 2 - eye.y, (lo.x + hi.x) / 2 - eye.x), mn = 0, mx = 0; for (float x : {lo.x, hi.x}) for (float y : {lo.y, hi.y}) { float d = std::atan2(y - eye.y, x - eye.x) - c; d -= std::round(d / (2 * PI)) * 2 * PI; mn = std::min(mn, d); mx = std::max(mx, d); }
    int a0 = int(std::floor((c + mn) * AZ / (2 * PI) - .5f)) - 1, a1 = int(std::ceil((c + mx) * AZ / (2 * PI) - .5f)) + 1; for (int a = a0; a <= a1; a++) if (hz[size_t(((a % AZ) + AZ) % AZ) * RINGS + k] < s) return false; return true;
}
// The lowest and the highest slope of the horizon that any box inside this one can meet: most of its pieces lie clearly below or above and need no look of their own.
vec2 Occluder::band(vec3 lo, vec3 hi) const {
    if (!on || (lo.x < eye.x + 6 && hi.x > eye.x - 6 && lo.y < eye.y + 6 && hi.y > eye.y - 6)) return {-1e9f, 1e9f};
    const float dx = std::max({0.f, lo.x - eye.x, eye.x - hi.x}), dy = std::max({0.f, lo.y - eye.y, eye.y - hi.y}), fx = std::max(std::fabs(lo.x - eye.x), std::fabs(hi.x - eye.x)), fy = std::max(std::fabs(lo.y - eye.y), std::fabs(hi.y - eye.y)); const int k0 = std::min(RINGS - 1, ringOf(std::sqrt(dx * dx + dy * dy))), k1 = std::min(RINGS - 1, ringOf(std::sqrt(fx * fx + fy * fy)));
    const float c = std::atan2((lo.y + hi.y) / 2 - eye.y, (lo.x + hi.x) / 2 - eye.x); float mn = 0, mx = 0; for (float x : {lo.x, hi.x}) for (float y : {lo.y, hi.y}) { float d = std::atan2(y - eye.y, x - eye.x) - c; d -= std::round(d / (2 * PI)) * 2 * PI; mn = std::min(mn, d); mx = std::max(mx, d); }
    vec2 b{1e9f, -1e9f}; const int a0 = int(std::floor((c + mn) * AZ / (2 * PI) - .5f)) - 2, a1 = int(std::ceil((c + mx) * AZ / (2 * PI) - .5f)) + 2; for (int a = a0; a <= a1; a++) { const float* r = &hz[size_t(((a % AZ) + AZ) % AZ) * RINGS]; b.x = std::min(b.x, r[k0]); b.y = std::max(b.y, r[k1]); } return b;
}
bool Occluder::hidden(vec3 lo, vec3 hi, vec2 b) const {      // the same answer as hidden(lo, hi); b: band() of a box round this one
    const float rise = hi.z - eye.z, dx = rise > 0 ? std::max({0.f, lo.x - eye.x, eye.x - hi.x}) : std::max(std::fabs(lo.x - eye.x), std::fabs(hi.x - eye.x)), dy = rise > 0 ? std::max({0.f, lo.y - eye.y, eye.y - hi.y}) : std::max(std::fabs(lo.y - eye.y), std::fabs(hi.y - eye.y)), s = rise / std::max(1e-3f, std::sqrt(dx * dx + dy * dy)); return s < b.x || (s <= b.y && hidden(lo, hi));
}
