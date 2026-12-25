// Plain houses six hundred metres and more from campus, as they are seen up and down the avenues: a cornice, a ledge over the stone storey, shops with their signs where the wall stands on an avenue.
// Kinds and colours follow from the year and the number of the house (guessed), the walls and heights are the survey's. A few dozen triangles a front.
struct Road1 { vec2 a, b; bool shops; };
static const std::vector<Road1>& roads1(World& w) {
    static std::vector<Road1> R; if (R.empty()) for (auto& r : roads(w)) { const bool s = r.name.find("Broadway") != std::string::npos || r.name.find("Avenue") != std::string::npos || r.name.find("125th") != std::string::npos || r.name.find("Cathedral") != std::string::npos; for (size_t k = 0; k + 1 < r.p.size(); k++) R.push_back({r.p[k], r.p[k + 1], s}); }
    return R;
}
// 0 no street before this wall, 1 a street, 2 one with shops
static int streetBefore(World& w, vec2 q, vec2 n) {
    int is = 0; for (auto& r : roads1(w)) { const vec2 d = r.b - r.a; const float L = length(d); if (L < 1 || std::fabs(dot(d, n)) > .4f * L) continue; const float k = clampf(dot(q - r.a, d) / (L * L), 0, 1); const vec2 e = r.a + d * k - q; const float out = dot(e, n); if (out > 4 && out < 27 && length(e) < out + 4) is = std::max(is, r.shops ? 2 : 1); } return is;
}
// the part of a wall over a height, where a shop floor of its own takes the place of the rest
static std::vector<vec3> above(const std::vector<vec3>& p, float z) { std::vector<vec3> o; for (size_t i = 0; i < p.size(); i++) { const vec3 a = p[i], b = p[(i + 1) % p.size()]; if (a.z >= z) o.push_back(a); if ((a.z >= z) != (b.z >= z)) o.push_back(a + (b - a) * ((z - a.z) / (b.z - a.z))); } return o; }
// draws what stands out from the wall; returns the height up to which it has drawn the wall itself too
static float cityFront(World& w, const Building& b, const Style& s, vec2 o, vec2 t, vec2 n, float L, float zb, float zt, uint32_t h) {
    const float NONE = -1e9f; if (L < 4 || zt - zb < 6) return NONE; const vec2 mid = o + t * (L / 2); const int st = streetBefore(w, mid, n); if (!st) return NONE; const float g0 = w.groundZ(o.x + n.x * 1.5f, o.y + n.y * 1.5f), g1 = w.groundZ(o.x + t.x * L + n.x * 1.5f, o.y + t.y * L + n.y * 1.5f), g = std::max(g0, g1); if (zb > g + 3) return NONE;
    auto& m = w.st; const bool old = (b.year ? b.year : 1910) < 1938; const int r = int(h >> 7 & 7), NB = 8 | 1 | 2; static const Tint STONE{206, 198, 184}, C[8] = {{206, 198, 184}, {92, 72, 62}, {150, 178, 164}, {206, 198, 184}, {74, 82, 78}, {188, 176, 156}, {110, 86, 74}, {206, 198, 184}};
    m.frame({o.x, o.y, 0}, std::atan2(n.x, -n.y)); auto box = [&](float out, float z0, float z1, Mat a, Tint c, int skip) { m.tint = c; m.box({-out * .6f, -out, z0}, {L + out * .6f, .02f, z1}, a, skip); };
    if (old && zt - zb > 9 && r != 5) { const float H = zt - zb > 26 ? 1.25f : .95f; const Mat a = r == 1 || r == 2 || r == 4 || r == 6 ? M_PAINT : M_LIMESTONE; box(.28f, zt - H, zt - H * .45f, a, C[r], 8 | 32); box(.70f, zt - H * .45f, zt + .12f, a, C[r], 8); }
    else box(.07f, zt - .30f, zt + .05f, M_LIMESTONE, STONE, 8 | 16);
    // the first floor above the pavement at which a storey of the painted wall ends
    float z = b.z0 + s.floor * std::ceil((g + 2.9f - b.z0) / s.floor); if (z > zt - 3) { m.tint = {}; m.frame({0, 0, 0}); return NONE; } if (z > g + 5.2f) z = g + 4.6f; const float low = std::min(g0, g1) - .4f;
    if (old) box(.13f, z - .16f, z + .18f, M_LIMESTONE, STONE, 8); if (old && zt - zb > 24) box(.10f, zt - 1.25f - s.floor - .1f, zt - 1.25f - s.floor + .16f, M_LIMESTONE, STONE, 8);
    if (st == 2 && L > 5 && z > g + 2.9f && length(vec2{std::max(0.f, std::fabs(mid.x) - 340), std::max(0.f, std::fabs(mid.y))}) < 1000) {      // near enough to walk up to: the shops of the other houses
        m.tint = {}; m.frame({0, 0, 0}); shopFloor(w, {b.bin, {{o.x, o.y, zb}, std::atan2(n.x, -n.y), L}, zb, g0, g1, z - .16f, old ? M_LIMESTONE : M_CONCRETE, old ? STONE : Tint{178, 174, 168}}); m.tint = {}; m.frame({0, 0, 0}); return z - .16f; }
    if (st == 2) {      // shops: a sign over each, glass between piers, now and then an awning or a shutter
        const int k = std::max(1, int(L / 6.2f + .5f)); const float W = L / k; m.tint = old ? STONE : Tint{150, 146, 140}; m.quad({0, -.05f, low}, {L, -.05f, low}, {L, -.05f, z - .16f}, {0, -.05f, z - .16f}, old ? M_LIMESTONE : M_CONCRETE);
        static const Tint S[8] = {{38, 40, 44}, {126, 34, 32}, {36, 74, 58}, {44, 62, 104}, {214, 206, 186}, {60, 50, 44}, {176, 128, 48}, {92, 96, 100}};
        for (int i = 0; i < k; i++) { const uint32_t q = hash2(h, uint32_t(i) + 17); const float x0 = W * i + .35f, x1 = W * (i + 1) - .35f, gz = mixf(g0, g1, (i + .5f) / k), top = std::max(gz + 2.2f, z - 1.05f), sill = gz + .45f; m.tint = S[q & 7]; m.box({x0, -.20f, top}, {x1, -.05f, z - .30f}, M_PAINT, 8);
            if ((q >> 3 & 7) == 0) { m.tint = {120, 122, 124}; m.quad({x0, -.07f, gz - .3f}, {x1, -.07f, gz - .3f}, {x1, -.07f, top}, {x0, -.07f, top}, M_PAINT); continue; }
            const float d = (q >> 6 & 1) ? x0 + 1.1f : x1 - 1.1f; m.tint = {46, 46, 48}; m.quad({x0, -.07f, gz - .3f}, {x1, -.07f, gz - .3f}, {x1, -.07f, top}, {x0, -.07f, top}, M_PAINT); const int warm = int(q >> 14 & 15); auto pane = [&](float a, float e, float lo) { const size_t v0 = m.v.size(); m.tint = {uint8_t(52 + warm), uint8_t(52 + warm), uint8_t(52 + warm / 2)}; m.quad({a, -.09f, lo}, {e, -.09f, lo}, {e, -.09f, top - .08f}, {a, -.09f, top - .08f}, M_PAINT); for (size_t v = v0; v < m.v.size(); v++) { m.v[v].ex[0] = uint8_t(q >> 18 & 3 ? 20 + warm * 2 : 0); m.v[v].ex[1] = uint8_t(150 + warm * 5); m.v[v].ex[2] = 0; m.v[v].ex[3] = 128; } };      // no mirror: far off a pane under the houses opposite is dark; most are lit in the evening
            
            const bool left = d < (x0 + x1) / 2; const float a = left ? d + .08f : x0 + .08f, e = left ? x1 - .08f : d - .08f; pane(left ? x0 + .1f : d + .1f, left ? d - .02f : x1 - .1f, gz + .1f); pane(a, (a + e) / 2 - .04f, sill); pane((a + e) / 2 + .04f, e, sill);
            if ((q >> 9 & 3) == 0) { m.tint = S[q >> 11 & 7]; m.quad({x0, -1.25f, top - .55f}, {x1, -1.25f, top - .55f}, {x1, -.2f, top + .25f}, {x0, -.2f, top + .25f}, M_FABRIC); } }
    }
    m.tint = {}; m.frame({0, 0, 0}); return NONE;
}
