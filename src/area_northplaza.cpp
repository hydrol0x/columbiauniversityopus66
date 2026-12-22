// The plaza over the gymnasium, between Havemeyer, Uris, Schapiro and Pupin: planting beds behind broad granite kerbs, the lift house, the ramp and the sunken way
// to the fitness centre, garden walls, furniture. Levels and outlines from the city's 2017 lidar and the leaf-off aerial, faces and colours from the walking tour
// (seconds 464 to 540). Paving, soil and stairs are authored in tools/campus_layout.py.
#include "campus.h"
namespace {
const Mat C = M_CONCRETE;
const Tint WHITE{236, 238, 236}, PALE{214, 216, 208}, BOARD{204, 206, 196}, BLACK{22, 22, 24}, KTOP{196, 182, 172}, KSIDE{92, 78, 82};
Tint mul(Tint t, float k) { auto f = [&](uint8_t c) { return uint8_t(clampf(c * k, 0, 255)); }; return {f(t.r), f(t.g), f(t.b)}; }
void quadW(World& w, vec3 a, vec3 b, vec3 c, vec3 d, Mat m, Tint t) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.quad(a, b, c, d, m); w.st.tint = {}; }
// a kerb or wall given by matching points of its outer and inner outline (counter-clockwise, outer edge on the right hand); zt may slope from point to point
struct Rim { vec2 o, i; float z; };
void rim(World& w, const std::vector<Rim>& p, bool closed, float zb, float zi, Mat body, Tint side, Mat top, Tint tt, float bevel = .015f, float cap = 0) {
    const size_t n = p.size(), s = closed ? n : n - 1; const float r = bevel;
    for (size_t k = 0; k < s; k++) {
        const Rim &a = p[k], &b = p[(k + 1) % n]; vec2 d = b.o - a.o; if (length(d) < 1e-3f) continue; vec2 e = normalize(d), q{e.y, -e.x}; auto V = [](vec2 p, float z) { return vec3{p.x, p.y, z}; };
        quadW(w, V(a.o, zb), V(b.o, zb), V(b.o, b.z - r - cap), V(a.o, a.z - r - cap), body, side);
        if (cap > 0) quadW(w, V(a.o, a.z - r - cap), V(b.o, b.z - r - cap), V(b.o, b.z - r), V(a.o, a.z - r), top, tt);
        quadW(w, V(a.o, a.z - r), V(b.o, b.z - r), V(b.o - q * r, b.z), V(a.o - q * r, a.z), top, tt);
        quadW(w, V(a.o - q * r, a.z), V(b.o - q * r, b.z), V(b.i, b.z), V(a.i, a.z), top, tt); quadW(w, V(b.i, zi), V(a.i, zi), V(a.i, a.z), V(b.i, b.z), top, tt);
    }
    if (!closed) for (int k = 0; k < 2; k++) { const Rim& a = k ? p[n - 1] : p[0]; vec2 l = k ? a.o : a.i, r2 = k ? a.i : a.o; quadW(w, {l.x, l.y, zb}, {r2.x, r2.y, zb}, {r2.x, r2.y, a.z}, {l.x, l.y, a.z}, body, side); }
}
// joints between the kerb stones: hairlines across the top and down the face
void rimJoints(World& w, const std::vector<Rim>& p, float zb, float pitch) {
    for (size_t k = 0; k < p.size(); k++) { const Rim &a = p[k], &b = p[(k + 1) % p.size()]; vec2 d = b.o - a.o; float L = length(d); if (L < pitch * .8f) continue; vec2 e = d * (1 / L), q{e.y, -e.x}; int n = std::max(1, int(L / pitch + .5f));
        for (int i = 1; i < n; i++) { float u = float(i) / n; vec2 o = a.o + d * u, in = a.i + (b.i - a.i) * u, h = e * .004f, f = q * .002f; quadW(w, {o.x - h.x, o.y - h.y, a.z + .002f}, {o.x + h.x, o.y + h.y, a.z + .002f}, {in.x + h.x, in.y + h.y, a.z + .002f}, {in.x - h.x, in.y - h.y, a.z + .002f}, M_GRANITE, {92, 84, 82}); o = o + f; quadW(w, {o.x - h.x, o.y - h.y, zb}, {o.x + h.x, o.y + h.y, zb}, {o.x + h.x, o.y + h.y, a.z}, {o.x - h.x, o.y - h.y, a.z}, M_GRANITE, {44, 38, 42}); } }
}
void rectKerb(World& w, float x0, float y0, float x1, float y1, float a, float wide) {      // the kerb widens inward along the middle of each side
    const float z = 47.41f; std::vector<Rim> p; const float lx = (x1 - x0) * .29f, ly = (y1 - y0) * .29f, t = .6f;
    auto side = [&](vec2 c, vec2 e, vec2 in, float L, float l) { auto P = [&](float s, float d) { vec2 o = c + e * s; p.push_back({o, o + in * d, z}); }; p.push_back({c, c + e * a + in * a, z}); if (wide > 0) { P(l - t, a); P(l, wide); P(L - l, wide); P(L - l + t, a); } };
    side({x0, y0}, {1, 0}, {0, 1}, x1 - x0, lx); side({x1, y0}, {0, 1}, {-1, 0}, y1 - y0, ly); side({x1, y1}, {-1, 0}, {0, -1}, x1 - x0, lx); side({x0, y1}, {0, -1}, {1, 0}, y1 - y0, ly);
    rim(w, p, true, 46.7f, 47.2f, M_GRANITE, KSIDE, M_GRANITE, KTOP); rimJoints(w, p, 46.8f, 1.85f);
}
// rain-streaked board-marked concrete on the right of a -> b: narrow strips, dark under the rim and thinning downwards
void stained(World& w, vec2 a, vec2 b, float z0a, float z0b, float z1a, float z1b, Tint base, float stain, uint64_t seed) {
    auto& m = w.st; Rng g(seed); vec2 d = b - a; float L = length(d); d = d * (1 / L); const vec2 o{d.y * .004f, -d.x * .004f}; m.frame({0, 0, 0}); float x = 0, run = .3f;
    while (x < L) {
        const float e = std::min(L, x + g.range(.045f, .15f)); run = .6f * run + .4f * std::pow(g.f(), 2.5f) * 1.9f; const float dk = clampf(stain * run, 0, .72f), reach = g.range(.25f, .95f), t0 = x / L, t1 = e / L; const vec2 p = a + d * x + o, q = a + d * e + o; const float la = mixf(z0a, z0b, t0), lb = mixf(z0a, z0b, t1), ha = mixf(z1a, z1b, t0), hb = mixf(z1a, z1b, t1), k0 = .97f + .05f * g.f();
        const float ma = mixf(ha, la, reach), mb = mixf(hb, lb, reach); size_t v = m.v.size(); const Tint lo = mul(base, k0 * (1 - .10f * run)), mi = mul(base, k0 * (1 - dk * .35f)), hi = mul(base, k0 * (1 - dk));
        m.quad({p.x, p.y, la}, {q.x, q.y, lb}, {q.x, q.y, mb}, {p.x, p.y, ma}, C); m.quad({p.x, p.y, ma}, {q.x, q.y, mb}, {q.x, q.y, hb}, {p.x, p.y, ha}, C); const Tint c[8] = {lo, lo, mi, mi, mi, mi, hi, hi}; for (int k = 0; k < 8; k++) { auto& z = m.v[v + size_t(k)]; z.c[0] = c[k].r; z.c[1] = c[k].g; z.c[2] = c[k].b; } x = e;
    }
}
// raking black rail on brackets along a wall, with a short level return at the head
void wallRail(World& w, std::vector<vec3> p, vec2 wall) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {}; m.tube(p, .021f, 7, M_IRON); const vec3 a = p[1], b = p[p.size() - 2]; for (float u : {.08f, .5f, .92f}) { vec3 q = mix(a, b, u); m.tube({q - vec3{0, 0, .02f}, q + vec3{wall.x * .5f, wall.y * .5f, -.07f}, q + vec3{wall.x, wall.y, -.07f}}, .011f, 5, M_IRON); }
}
// letters of the sign, one stroke font for the two lines
const char* glyph(char c) {
    switch (c) { case 'A': return "00 26 40;12 32"; case 'C': return "45 36 16 05 01 10 30 41"; case 'D': return "00 06 26 44 42 20 00"; case 'E': return "40 00 06 46;03 33"; case 'F': return "00 06 46;03 33"; case 'G': return "45 36 16 05 01 10 30 41 43 23"; case 'H': return "00 06;40 46;03 43"; case 'I': return "20 26"; case 'L': return "06 00 40"; case 'N': return "00 06 40 46"; case 'O': return "10 01 05 16 36 45 41 30 10"; case 'R': return "00 06 36 45 44 33 03;23 40"; case 'S': return "45 36 16 05 04 13 33 42 41 30 10 01"; case 'T': return "06 46;26 20"; case 'Y': return "06 23 46;23 20"; default: return ""; }
}
void sign(World& w, const char* s, float xc, float y, float z, float h, Tint t) {      // on a wall facing south
    const float u = h / 6, sw = h * .06f; auto A = [&](char c) { return c == ' ' ? u * 4.2f : c == 'I' ? u * 2.8f : u * 5.4f; }; float tot = 0; for (const char* c = s; *c; c++) tot += A(*c); float x = xc - tot / 2;
    for (const char* c = s; *c; c++) { const float ox = x + (A(*c) - 4 * u) / 2; vec2 pv{}; bool have = false; for (const char* g = glyph(*c); *g;) { if (*g == ' ') { g++; continue; } if (*g == ';') { have = false; g++; continue; } vec2 q{ox + (g[0] - '0') * u, (g[1] - '0') * u}; g += 2; if (have) { vec2 d = normalize(q - pv), n{-d.y * sw, d.x * sw}, e = d * (sw * .8f), a = pv - e - n, b = q + e - n, k = q + e + n, l = pv - e + n; quadW(w, {a.x, y, z + a.y}, {b.x, y, z + b.y}, {k.x, y, z + k.y}, {l.x, y, z + l.y}, M_SASH, t); } pv = q; have = true; } x += A(*c); }
}
float rampZ(float y) { const float Y[] = {98, 99, 103, 110, 116, 121, 125.3f}, Z[] = {46.23f, 46.25f, 46.39f, 46.60f, 46.77f, 46.90f, 46.96f}; for (int k = 0; k < 6; k++) if (y < Y[k + 1]) return mixf(Z[k], Z[k + 1], clampf((y - Y[k]) / (Y[k + 1] - Y[k]), 0, 1)); return Z[6]; }
void rampAndPassage(World& w) {
    auto& m = w.st; const float y0 = 98.45f, y1 = 118.5f;
    // west parapet of the ramp: rises with it, drops five metres into the passage on the other side
    const std::vector<vec2> TW{{98.45f, 47.40f}, {100.f, 47.41f}, {104.f, 47.61f}, {110.f, 47.82f}, {116.f, 47.99f}, {y1 + .6f, 48.04f}}, TE{{97.9f, 47.38f}, {100.f, 47.44f}, {110.f, 47.73f}, {117.f, 48.0f}, {125.0f, 48.02f}};
    auto wall = [&](float x0, float x1, const std::vector<vec2>& t, float zbW, float zbE, uint64_t seed) {      // x0..x1 thick, t: (y, top)
        for (size_t k = 0; k + 1 < t.size(); k++) { const vec2 a = t[k], b = t[k + 1]; const float r = .02f; quadW(w, {x0 + r, a.x, a.y}, {x1 - r, a.x, a.y}, {x1 - r, b.x, b.y}, {x0 + r, b.x, b.y}, C, {238, 238, 232}); quadW(w, {x1, a.x, a.y - r}, {x1, b.x, b.y - r}, {x1 - r, b.x, b.y}, {x1 - r, a.x, a.y}, C, PALE); quadW(w, {x0, b.x, b.y - r}, {x0, a.x, a.y - r}, {x0 + r, a.x, a.y}, {x0 + r, b.x, b.y}, C, PALE);
            quadW(w, {x1, a.x, zbE}, {x1, b.x, zbE}, {x1, b.x, b.y - r}, {x1, a.x, a.y - r}, C, BOARD); quadW(w, {x0, b.x, zbW}, {x0, a.x, zbW}, {x0, a.x, a.y - r}, {x0, b.x, b.y - r}, C, BOARD);
            const float ea = std::max(zbE, rampZ(a.x)), eb = std::max(zbE, rampZ(b.x)); stained(w, {x1, a.x}, {x1, b.x}, x1 > -46 ? a.y - 1.6f : ea, x1 > -46 ? b.y - 1.6f : eb, a.y - r, b.y - r, BOARD, .85f, seed + k); stained(w, {x0, b.x}, {x0, a.x}, x0 > -46 ? rampZ(b.x) : zbW, x0 > -46 ? rampZ(a.x) : zbW, b.y - r, a.y - r, x0 > -46 ? BOARD : WHITE, x0 > -46 ? .95f : .35f, seed + 20 + k); }
        const vec2 s = t.front(), n = t.back(); quadW(w, {x0, s.x, std::min(zbW, zbE)}, {x1, s.x, std::min(zbW, zbE)}, {x1, s.x, s.y}, {x0, s.x, s.y}, C, BOARD); quadW(w, {x1, n.x, std::min(zbW, zbE)}, {x0, n.x, std::min(zbW, zbE)}, {x0, n.x, n.y}, {x1, n.x, n.y}, C, BOARD); };
    wall(-48.98f, -48.50f, TW, 43.0f, 45.9f, 60); wall(-43.88f, -43.42f, TE, 45.9f, 37.0f, 90);
    // small dark patches where form ties and boxes were filled, and the drain slots low on the east wall
    for (vec3 p : {vec3{-48.5f, 107.6f, .74f}, vec3{-48.5f, 116.6f, .62f}}) quadW(w, {p.x + .008f, p.y - .10f, rampZ(p.y) + p.z - .12f}, {p.x + .008f, p.y + .10f, rampZ(p.y) + p.z - .12f}, {p.x + .008f, p.y + .10f, rampZ(p.y) + p.z + .12f}, {p.x + .008f, p.y - .10f, rampZ(p.y) + p.z + .12f}, C, {96, 98, 94});
    for (vec3 p : {vec3{111.4f, .66f, .14f}, vec3{120.6f, .68f, .15f}, vec3{102.6f, .60f, .12f}}) quadW(w, {-43.888f, p.x + p.z, rampZ(p.x) + p.y - .10f}, {-43.888f, p.x - p.z, rampZ(p.x) + p.y - .10f}, {-43.888f, p.x - p.z, rampZ(p.x) + p.y + .10f}, {-43.888f, p.x + p.z, rampZ(p.x) + p.y + .10f}, C, {86, 84, 76});
    for (float y = 101.5f; y < 124; y += 2.1f) quadW(w, {-43.888f, y + .07f, rampZ(y) + .10f}, {-43.888f, y - .07f, rampZ(y) + .10f}, {-43.888f, y - .07f, rampZ(y) + .16f}, {-43.888f, y + .07f, rampZ(y) + .16f}, C, {52, 50, 46});
    // the pier at the foot of the west parapet: the retaining wall of the stair and the parapet side by side, a gap between them
    boxW(w, {-49.38f, y0 - .05f, 43.0f}, {-48.99f, y0 + 1.05f, 47.39f}, C, WHITE, 16); boxW(w, {-48.975f, y0 - .06f, 45.9f}, {-48.42f, y0 + .5f, 47.43f}, C, {226, 224, 214}, 16); stained(w, {-48.975f, y0 - .06f}, {-48.42f, y0 - .06f}, 46.2f, 46.2f, 47.42f, 47.42f, {226, 222, 212}, .9f, 5); boxW(w, {-49.40f, y0 - .075f, 45.9f}, {-49.02f, y0 + .02f, 46.49f}, M_GRANITE, {150, 162, 176}, 16);
    // passage side of that wall, whitewashed, with a ledge at the height of the low wall opposite
    quadW(w, {-49.0f, y1, 43.1f}, {-49.0f, y0 + 1, 43.1f}, {-49.0f, y0 + 1, 47.3f}, {-49.0f, y1, 47.3f}, C, WHITE); { const float s[][2] = {{99.5f, 47.0f}, {101.6f, 45.75f}, {103.4f, 45.70f}, {105.9f, 44.33f}, {y1, 44.33f}}; for (int k = 0; k < 4; k++) { quadW(w, {-49.42f, s[k + 1][0], 43.1f}, {-49.42f, s[k][0], 43.1f}, {-49.42f, s[k][0], s[k][1]}, {-49.42f, s[k + 1][0], s[k + 1][1]}, C, WHITE); quadW(w, {-49.42f, s[k][0], s[k][1]}, {-48.98f, s[k][0], s[k][1]}, {-48.98f, s[k + 1][0], s[k + 1][1]}, {-49.42f, s[k + 1][0], s[k + 1][1]}, C, WHITE); } }
    // white wall on the building side: level pier, slope, level over the landing, slope; an opening to the areaway, then the low wall
    { const float x0 = -53.78f, x1 = -53.14f; const float s[][2] = {{y0, 47.35f}, {99.35f, 47.35f}, {101.45f, 45.92f}, {103.35f, 45.92f}, {105.85f, 44.45f}}; for (int k = 0; k < 4; k++) { const float a = s[k][0], b = s[k + 1][0], za = s[k][1], zb = s[k + 1][1]; quadW(w, {x1, a, 43.0f}, {x1, b, 43.0f}, {x1, b, zb}, {x1, a, za}, C, WHITE); quadW(w, {x0, b, 37.0f}, {x0, a, 37.0f}, {x0, a, za}, {x0, b, zb}, C, WHITE); quadW(w, {x0, a, za}, {x1, a, za}, {x1, b, zb}, {x0, b, zb}, C, WHITE); }
      quadW(w, {x0, y0, 45.9f}, {x1, y0, 45.9f}, {x1, y0, 47.35f}, {x0, y0, 47.35f}, C, WHITE); quadW(w, {x1, 105.85f, 43.0f}, {x0, 105.85f, 43.0f}, {x0, 105.85f, 44.45f}, {x1, 105.85f, 44.45f}, C, WHITE); boxW(w, {x0 - .02f, y0 - .03f, 45.9f}, {x0 + .33f, y0 + .3f, 46.47f}, M_GRANITE, {150, 162, 176}, 16);
      boxW(w, {-53.72f, 107.6f, 37.0f}, {-53.06f, y1 + .05f, 44.36f}, C, WHITE, 16); wallRail(w, {{x1 + .09f, 99.35f, 46.98f}, {x1 + .09f, 99.6f, 46.98f}, {x1 + .09f, 101.75f, 45.62f}, {x1 + .09f, 102.0f, 45.62f}}, {-.09f, 0}); wallRail(w, {{x1 + .09f, 103.15f, 45.62f}, {x1 + .09f, 103.4f, 45.62f}, {x1 + .09f, 105.95f, 44.12f}, {x1 + .09f, 106.2f, 44.12f}}, {-.09f, 0}); }
    for (int k = 0; k < 2; k++) { const float a = k ? 103.4f : 99.6f, b = k ? 105.95f : 101.75f, za = k ? 45.62f : 46.98f, zb = k ? 44.12f : 45.62f; wallRail(w, {{-49.51f, a - .25f, za}, {-49.51f, a, za}, {-49.51f, b, zb}, {-49.51f, b + .25f, zb}}, {.09f, 0}); }
    m.frame({0, 0, 0}); m.tube({{-52.9f, 106.1f, 43.2f}, {-52.9f, 106.1f, 44.15f}, {-52.9f, 103.5f, 45.7f}, {-52.9f, 103.5f, 44.8f}}, .022f, 7, M_IRON);
    // doors of the fitness centre under a thick white lintel with the name in two lines: recessed, a dark brown transom panel, bronze-framed glass and a warm hall behind
    { const float yf = y1, x0 = -53.75f, a = -52.96f, b = -49.42f, x1 = -48.98f, zs = 47.17f, z1 = 48.03f, yd = yf + 1.55f; boxW(w, {x0, yf, zs}, {x1, yf + .62f, z1}, C, WHITE, 0); boxW(w, {x0, yf, 43.0f}, {a, yf + .62f, zs}, C, WHITE, 16); boxW(w, {b, yf, 43.0f}, {x1, yf + .62f, zs}, C, WHITE, 16);
      boxW(w, {a, yf + .22f, 46.42f}, {b, yf + .5f, zs}, M_PAINT, {40, 24, 20}); boxW(w, {a, yf + .14f, 46.34f}, {b, yf + .55f, 46.42f}, C, {176, 168, 158}); quadW(w, {a, yf + .5f, 46.42f}, {a, yd + 2, 46.42f}, {b, yd + 2, 46.42f}, {b, yf + .5f, 46.42f}, C, {120, 104, 92}); quadW(w, {a, yd + 2, 43.2f}, {a, yf + .6f, 43.2f}, {a, yf + .6f, 46.42f}, {a, yd + 2, 46.42f}, C, {110, 84, 74}); quadW(w, {b, yf + .6f, 43.2f}, {b, yd + 2, 43.2f}, {b, yd + 2, 46.42f}, {b, yf + .6f, 46.42f}, C, {110, 84, 74});
      quadW(w, {a, yd + 2, 43.2f}, {b, yd + 2, 43.2f}, {b, yd + 2, 46.42f}, {a, yd + 2, 46.42f}, C, {186, 142, 92}); const Tint FR{42, 30, 26}; const float L = b - a; for (int k = 0; k <= 4; k++) { const float x = a + L * k / 4; boxW(w, {x - .045f, yd - .04f, 43.2f}, {x + .045f, yd + .05f, 46.42f}, M_PAINT, FR); } for (float z : {43.2f, 45.42f, 46.34f}) boxW(w, {a, yd - .04f, z}, {b, yd + .05f, z + .10f}, M_PAINT, FR);
      for (int k = 0; k < 4; k++) { const float xc = a + L * (k + .5f) / 4; w.put("win_fixed", {xc, yd, 44.32f}, 0, L / 8 - .05f, 1.03f, FR, 1, .30f); w.put("win_fixed", {xc, yd, 45.92f}, 0, L / 8 - .05f, .42f, FR, 1, .30f); boxW(w, {xc + (k % 2 ? -.34f : .28f), yd - .12f, 44.1f}, {xc + (k % 2 ? -.28f : .34f), yd - .07f, 44.5f}, M_CHROME, {}); }
      for (int k = 0; k < 3; k++) boxW(w, {a + .5f + k * 1.15f, yd + .7f, 46.10f}, {a + .72f + k * 1.15f, yd + .92f, 46.32f}, M_LAMPGLOW, {255, 206, 120}); light(w, {(a + b) / 2, yd + .9f, 45.9f}, WARM, 1500, 7); light(w, {(a + b) / 2, yd - .7f, 46.2f}, WARM, 420, 5);
      sign(w, "HARTLEY DODGE", (x0 + x1) / 2, yf - .006f, 47.66f, .23f, {92, 90, 88}); sign(w, "FITNESS CENTER", (x0 + x1) / 2, yf - .006f, 47.30f, .23f, {92, 90, 88}); }
    // the plaza carried over the hall behind the doors
    quadW(w, {-53.7f, 119.0f, rampZ(119)}, {-48.9f, 119.0f, rampZ(119)}, {-48.9f, 122.4f, rampZ(122.4f)}, {-53.7f, 122.4f, rampZ(122.4f)}, M_SLAB, {222, 228, 226}); quadW(w, {-49.0f, 119.0f, 46.4f}, {-49.0f, 122.4f, 46.4f}, {-48.9f, 122.4f, 46.93f}, {-48.9f, 119.0f, 46.86f}, C, {222, 219, 212});
    // the weathered wall that keeps the areaway of Havemeyer's brick wing from the plaza; it returns behind the bed to the west
    { const float xa = -53.62f, xb = -53.02f; const Tint G{196, 200, 196}; rim(w, {{{xb, y1 + .62f}, {xa, y1 + .62f}, 48.05f}, {{xb, 125.0f}, {xa, 124.3f}, 48.05f}}, false, 46.0f, 37.0f, C, G, C, {226, 226, 220}); stained(w, {xb, y1 + .62f}, {xb, 125.0f}, 46.85f, 46.95f, 48.03f, 48.03f, G, .85f, 41);
      rim(w, {{{xb, 125.0f}, {xa, 124.3f}, 48.05f}, {{-77.2f, 125.0f}, {-77.2f, 124.3f}, 48.10f}}, false, 46.0f, 37.0f, C, G, C, {226, 226, 220}); quadW(w, {xb + .006f, 121.3f, 47.42f}, {xb + .006f, 121.75f, 47.42f}, {xb + .006f, 121.75f, 47.68f}, {xb + .006f, 121.3f, 47.68f}, C, {104, 104, 100}); }
    // joints of the ramp slabs and of the band of flags at its foot
    { auto line = [&](vec2 a, vec2 b, float h) { vec2 d = normalize(b - a), n{-d.y * h, d.x * h}; const int k = std::max(1, int(length(b - a) / 2)); for (int i = 0; i < k; i++) { vec2 p = a + (b - a) * (float(i) / k), q = a + (b - a) * (float(i + 1) / k); auto Z = [&](vec2 v) { return vec3{v.x, v.y, rampZ(v.y) + .004f}; }; quadW(w, Z(p - n), Z(q - n), Z(q + n), Z(p + n), C, {104, 104, 100}); } };
      line({-46.2f, 99.2f}, {-46.2f, 125.2f}, .008f); for (float y : {99.2f, 105.6f, 112.0f, 118.4f}) line({-48.5f, y}, {-43.88f, y}, .008f); line({-53.0f, 121.9f}, {-48.5f, 121.9f}, .008f); line({-50.4f, 119.2f}, {-50.4f, 125.2f}, .008f); for (float x = -52.6f; x < -43.6f; x += 1.27f) line({x, 98.05f}, {x, 99.18f}, .007f); line({-53.7f, 99.19f}, {-48.5f, 99.19f}, .012f); }
}
void beds(World& w) {
    rectKerb(w, -83.2f, 151.1f, -68.0f, 166.5f, .55f, 1.15f); rectKerb(w, -57.65f, 151.1f, -42.28f, 166.5f, .55f, 1.15f); rectKerb(w, -83.2f, 138.5f, -68.0f, 146.05f, .55f, 0); rectKerb(w, -50.2f, 138.5f, -42.28f, 146.05f, .55f, 0); rectKerb(w, -83.0f, 171.6f, -72.0f, 175.9f, .5f, 0); rectKerb(w, -53.8f, 171.6f, -42.3f, 175.85f, .5f, 0);
    // bed round the lift house: brown granite kerb with a pale top, cut off at the corner
    { const float z = 47.41f; const std::vector<Rim> p{{{-62.5f, 135.35f}, {-62.5f, 134.9f}, z}, {{-68.95f, 135.35f}, {-68.5f, 134.9f}, z}, {{-68.95f, 125.0f}, {-68.5f, 125.0f}, z}}, q{{{-52.68f, 125.0f}, {-53.1f, 125.0f}, z}, {{-52.68f, 127.35f}, {-53.1f, 127.2f}, z}, {{-56.75f, 132.45f}, {-56.95f, 132.0f}, z}, {{-58.6f, 132.45f}, {-58.6f, 132.0f}, z}}; rim(w, p, false, 46.7f, 47.2f, M_GRANITE, {116, 92, 90}, M_GRANITE, KTOP); rim(w, q, false, 46.7f, 47.2f, M_GRANITE, {116, 92, 90}, M_GRANITE, KTOP); rimJoints(w, {q[1], q[2]}, 46.8f, 1.7f); }
    // brick planter with a pale cap at the head of the ramp, and the brick garden wall with its very broad cap before Schapiro
    const Tint BT{196, 128, 116}, CAP{236, 230, 214}; const Mat B = M_BRICK_RED;
    { const float z = 47.42f; const std::vector<Rim> p{{{-43.65f, 125.0f}, {-43.25f, 125.4f}, z}, {{-34.1f, 125.0f}, {-34.5f, 125.4f}, z}, {{-34.1f, 132.4f}, {-34.5f, 132.0f}, z}, {{-41.35f, 132.4f}, {-40.95f, 132.0f}, z}, {{-41.35f, 129.85f}, {-40.95f, 129.45f}, z}, {{-43.65f, 129.85f}, {-43.25f, 129.45f}, z}}; rim(w, p, true, 46.6f, 47.2f, B, BT, C, CAP, .012f, .07f); }
    { const float z = 47.30f; const std::vector<Rim> p{{{-26.85f, 150.35f}, {-25.75f, 149.05f}, z}, {{-26.95f, 148.8f}, {-25.95f, 148.0f}, z}, {{-27.4f, 147.95f}, {-26.6f, 147.1f}, z}, {{-28.2f, 147.3f}, {-27.6f, 146.3f}, z}, {{-29.3f, 146.95f}, {-28.9f, 145.8f}, z}, {{-30.38f, 146.75f}, {-29.3f, 145.7f}, z}, {{-30.38f, 139.54f}, {-29.3f, 138.45f}, z}, {{-37.4f, 139.54f}, {-36.3f, 138.45f}, z}, {{-37.4f, 133.75f}, {-36.3f, 134.45f}, z}, {{-33.3f, 133.75f}, {-33.3f, 134.45f}, z}};
      rim(w, p, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .10f); const std::vector<Rim> e{{{-16.8f, 150.35f}, {-16.8f, 149.05f}, z}, {{-26.85f, 150.35f}, {-25.75f, 149.05f}, z}}; rim(w, e, false, 46.6f, 47.0f, B, BT, C, CAP, .012f, .10f); }
}
// one-storey head of the lift from the gymnasium: pale walls without openings, a thin flat canopy on the north and east, the brown brick motor room above
void liftHouse(World& w) {
    const float x0 = -62.4f, x1 = -58.6f, y0 = 131.8f, y1 = 136.4f; const Tint WALL{216, 216, 214}, MR{150, 104, 104}; boxW(w, {x0, y0, 46.6f}, {x1, y1, 49.92f}, M_TERRACOTTA, WALL, 16); for (float z = 47.35f; z < 49.8f; z += .31f) { quadW(w, {x0, y0 - .003f, z}, {x1, y0 - .003f, z}, {x1, y0 - .003f, z + .010f}, {x0, y0 - .003f, z + .010f}, M_SASH, {188, 188, 188}); quadW(w, {x1 + .003f, y0, z}, {x1 + .003f, y1, z}, {x1 + .003f, y1, z + .010f}, {x1 + .003f, y0, z + .010f}, M_SASH, {188, 188, 188}); }
    boxW(w, {x0 - .05f, y0 - .10f, 49.90f}, {x1 + 1.0f, y1 + 1.0f, 50.17f}, M_PAINT, {44, 32, 30}); boxW(w, {x0 + .1f, y0 + .1f, 49.86f}, {x1 + .85f, y1 + .85f, 49.90f}, C, {120, 112, 108}); boxW(w, {x0, y0 + .02f, 50.17f}, {x1, y1, 51.42f}, M_BRICK_RED, MR, 16); boxW(w, {x0 - .03f, y0 - .02f, 51.42f}, {x1 + .03f, y1 + .03f, 51.52f}, M_SASH, {74, 56, 56});
    // its doors face the plaza on the north, under the canopy
    boxW(w, {-61.6f, y1 - .02f, 47.05f}, {-59.6f, y1 + .03f, 49.35f}, M_ALU, {150, 152, 156}); boxW(w, {-60.62f, y1 + .02f, 47.05f}, {-60.58f, y1 + .04f, 49.35f}, M_DARK, {}); boxW(w, {-59.35f, y1, 48.0f}, {-59.2f, y1 + .03f, 48.3f}, M_ALU, {190, 192, 196}); boxW(w, {-60.8f, y1 + .4f, 49.84f}, {-60.4f, y1 + .7f, 49.87f}, M_LAMPGLOW, {}); light(w, {-60.6f, y1 + .55f, 49.7f}, WARM, 420, 5);
}
// two square plates of green bronze folded against each other like wings, on a low disc and a round drum of pinkish granite
void sculpture(World& w) {
    auto& m = w.st; const vec2 c{-33.4f, 153.45f}; const float z = w.groundZ(c.x, c.y); m.frame({c.x, c.y, z}, 0); m.tint = {206, 186, 178}; m.lathe({{.665f, -.05f}, {.665f, .315f}, {.65f, .33f}, {0, .33f}}, 40, {0, 0, 0}, M_GRANITE, 0, 2 * PI, false); m.tint = {92, 116, 104}; m.lathe({{.35f, .33f}, {.35f, .50f}, {.335f, .515f}, {0, .515f}}, 32, {0, 0, 0}, M_VERDIGRIS, 0, 2 * PI, false); m.tint = {112, 160, 146};
    auto plate = [&](vec3 o, vec3 u, vec3 v, float t) { const vec3 n = normalize(cross(u, v)) * t, a = o, b = o + u, d = o + u + v, e = o + v; m.quad(a + n, b + n, d + n, e + n, M_VERDIGRIS); m.quad(b - n, a - n, e - n, d - n, M_VERDIGRIS); const vec3 q[4] = {a, b, d, e}; for (int k = 0; k < 4; k++) { const vec3 p = q[k], r = q[(k + 1) % 4]; m.quad(p - n, r - n, r + n, p + n, M_VERDIGRIS); } };
    plate({-.03f, .10f, .52f}, {-.46f, .05f, .32f}, {.02f, -.30f, .42f}, .035f); plate({.03f, -.16f, .52f}, {.44f, .02f, .34f}, {-.05f, .32f, .40f}, .035f); plate({-.20f, -.10f, .515f}, {.40f, .04f, 0}, {-.02f, .10f, .36f}, .035f); m.tint = {}; m.frame({0, 0, 0});
}
void place(World& w, const char* n, float x, float y, float yawDeg = 0, float dz = 0, Tint t = {}, float s = 1) { w.put(n, {x, y, w.groundZ(x, y) + dz}, yawDeg * PI / 180, 0, 0, t, s); }
void rail(World& w, vec3 a, vec3 b, float h, float pitch) { auto& m = w.st; m.frame({0, 0, 0}); m.tint = {}; const int n = std::max(1, int(length(b - a) / pitch + .5f)); m.tube({a + vec3{0, 0, h}, b + vec3{0, 0, h}}, .021f, 7, M_IRON); m.tube({a + vec3{0, 0, h * .55f}, b + vec3{0, 0, h * .55f}}, .014f, 6, M_IRON); for (int k = 0; k <= n; k++) { vec3 p = mix(a, b, float(k) / n); m.tube({p, p + vec3{0, 0, h}}, .021f, 7, M_IRON); } }
// two risers up to Schapiro's terrace between brick piers with broad caps, bent black rails, the ramp beside them
void schapiroSteps(World& w) {
    auto& m = w.st; const Tint BT{196, 128, 116}, CAP{226, 218, 206}; auto pier = [&](float x0, float y0, float x1, float y1, float top) { boxW(w, {x0, y0, 46.6f}, {x1, y1, top - .09f}, M_BRICK_RED, BT, 16); boxW(w, {x0 - .05f, y0 - .05f, top - .09f}, {x1 + .05f, y1 + .05f, top}, M_CONCRETE, CAP); };
    pier(-26.95f, 156.62f, -26.15f, 157.32f, 47.36f); pier(-26.95f, 159.85f, -26.15f, 160.65f, 47.40f); boxW(w, {-26.15f, 156.72f, 46.6f}, {-16.6f, 157.28f, 47.22f}, M_CONCRETE, CAP); boxW(w, {-26.15f, 159.92f, 46.6f}, {-17.6f, 160.75f, 47.23f}, M_CONCRETE, CAP);
    // bed north of the ramp: brick wall under a broad cap, along the ramp and round to the plaza
    { const float z = 47.86f; const std::vector<Rim> p{{{-26.95f, 172.1f}, {-26.35f, 172.1f}, z}, {{-26.95f, 160.7f}, {-26.35f, 161.35f}, z}, {{-20.3f, 160.7f}, {-20.3f, 161.35f}, z}}; rim(w, p, false, 46.6f, 47.3f, M_BRICK_RED, BT, M_CONCRETE, CAP, .012f, .09f); }
    for (float y : {152.05f, 154.3f, 156.35f, 150.45f}) { const float g0 = 46.92f, g1 = 47.2f; m.frame({0, 0, 0}); m.tint = {}; for (float h : {.90f, .52f}) m.tube({{-26.36f, y, g0 + h}, {-26.05f, y, g0 + h + .02f}, {-24.95f, y, g1 + h + .02f}, {-24.62f, y, g1 + h}}, .021f, 7, M_IRON); m.tube({{-26.36f, y, g0}, {-26.36f, y, g0 + .84f}, {-26.33f, y, g0 + .90f}}, .021f, 7, M_IRON); m.tube({{-24.62f, y, g1}, {-24.62f, y, g1 + .84f}, {-24.65f, y, g1 + .90f}}, .021f, 7, M_IRON); }
    for (float y : {157.55f, 159.7f}) rail(w, {-26.0f, y, 46.93f}, {-16.4f, y, 47.19f}, .92f, 1.9f);
    for (vec2 q : {vec2{-30.7f, 156.05f}, vec2{-28.4f, 159.0f}}) { const float z = w.groundZ(q.x, q.y); m.frame({q.x, q.y, z}); m.tint = {92, 90, 88}; m.lathe({{.34f, 0}, {.34f, .008f}, {0, .008f}}, 24, {0, 0, 0}, M_IRON, 0, 2 * PI, false); m.tint = {}; m.frame({0, 0, 0}); }
}
void furniture(World& w) {
    // round tables with four seats: where the film shows them (510 to 540), the rest as on the aerial
    for (auto& q : std::vector<vec3>{{-41.2f, 142.2f, 35}, {-41.1f, 152.75f, 50}, {-41.05f, 165.8f, 15}, {-59.1f, 153.1f, 20}, {-59.1f, 164.6f, 60}, {-66.7f, 153.3f, 40}, {-67.0f, 164.4f, 5}, {-84.7f, 153.5f, 30}, {-84.7f, 164.2f, 70}, {-31.7f, 144.2f, 10}, {-31.7f, 141.2f, 40}}) place(w, "uc_table", q.x, q.y, q.z);
    for (auto& q : std::vector<vec3>{{-33.2f, 164.0f, 0}, {-33.35f, 168.1f, 0}, {-33.4f, 172.2f, 0}, {-33.6f, 176.6f, 0}, {-35.2f, 180.8f, 0}}) place(w, "uc_tablelong", q.x, q.y, q.z);
    for (vec3 q : {vec3{-41.85f, 160.2f, 0}, vec3{-41.85f, 161.1f, 0}, vec3{-52.35f, 125.45f, 0}, vec3{-51.5f, 125.55f, 0}, vec3{-50.65f, 125.65f, 0}, vec3{-52.7f, 110.3f, 0}, vec3{-52.7f, 111.15f, 0}, vec3{-48.75f, 119.75f, 0}}) place(w, "trash_campus", q.x, q.y, q.z);
    for (float y : {119.9f, 121.35f, 122.8f, 124.2f}) w.put("uc_bikepost", {-52.55f, y, rampZ(y)}, PI / 2);
    if (w.proto("map_stand") < 0) place(w, "uc_mapstand", -43.55f, 151.95f, 0, .0f);
    // single lamps of the inner plaza: a thin square head flat on the post (the two with twin heads by the ramp are in area_uppercampus.cpp)
    { const Tint BRZ{74, 66, 60}; MeshBuilder b; b.tint = BRZ; b.box({-.07f, -.07f, 0}, {.07f, .07f, 3.5f}, M_PAINT); b.box({-.46f, -.46f, 3.5f}, {.46f, .46f, 3.64f}, M_PAINT); b.tint = {}; b.box({-.36f, -.36f, 3.49f}, {.36f, .36f, 3.5f}, M_LAMPGLOW, 32); for (auto& v : b.v) { v.ex[0] = 128; v.ex[1] = 0; v.ex[2] = 255; v.ex[3] = 0; } Proto p; p.name = "np_lamp"; p.nlod = 1; static_cast<Mesh&>(p.lod[0]) = std::move(b); p.dist[0] = 400; p.radius = 3.7f; p.collide = true; w.addProto(std::move(p)); }
    for (vec2 q : {vec2{-55.4f, 149.5f}, vec2{-80.2f, 149.5f}, vec2{-70.1f, 149.5f}, vec2{-45.1f, 167.9f}, vec2{-55.4f, 168.0f}, vec2{-80.2f, 177.6f}, vec2{-45.2f, 177.5f}}) { place(w, "np_lamp", q.x, q.y); light(w, {q.x, q.y, w.groundZ(q.x, q.y) + 3.4f}, WARM, 1200, 12); }
    place(w, "uc_planter", -27.1f, 168.5f); place(w, "uc_planter", -27.1f, 174.5f);
    schapiroSteps(w);
}
void build(World& w) { rampAndPassage(w); beds(w); liftHouse(w); sculpture(w); furniture(w); }
// ---- planting ----
void plants(World& w) {
    Rng g(4711); auto put = [&](const char* n, float x, float y, float s, Tint t = {}, float dz = 0) { if (w.proto(n) >= 0) w.put(n, {x, y, w.groundZ(x, y) + dz}, g.f() * 6.28f, 0, 0, t, s, g.f()); };
    // before the lift house: a low green edge along the kerb, then a band of cream-variegated shrubs, dark evergreens and russet twigs behind
    const vec2 K[4] = {{-53.3f, 125.4f}, {-53.4f, 127.1f}, {-57.0f, 131.7f}, {-58.4f, 131.8f}}; for (int k = 0; k < 3; k++) { vec2 a = K[k], b = K[k + 1], d = normalize(b - a), in{-d.y, d.x}; float L = length(b - a); for (float s = .15f; s < L; s += .26f) for (int r = 0; r < 4; r++) { vec2 q = a + d * (s + g.range(-.1f, .1f)) + in * (.12f + .30f * r + g.range(-.1f, .1f)); if (q.x > -53.25f || (q.x < -58.5f && q.y > 131.7f)) continue; put("shrub_leafy", q.x, q.y, g.range(.24f, .34f), {uint8_t(96 + g.i(24)), uint8_t(150 + g.i(30)), 84}); }
        for (float s = .3f; s < L; s += .52f) for (int r = 0; r < 2; r++) { vec2 q = a + d * s + in * (1.75f + .6f * r + g.range(-.15f, .15f)); if (q.x > -54.0f || q.y < 125.4f) continue; put("shrub_leafy", q.x, q.y, g.range(.78f, 1.02f), g.f() < .22f ? Tint{216, 178, 150} : Tint{uint8_t(236 + g.i(19)), uint8_t(226 + g.i(24)), uint8_t(178 + g.i(50))}); } }
    for (int k = 0; k < 26; k++) { float x = g.range(-67.6f, -60.5f), y = g.range(125.6f, 131.2f); put(g.f() < .4f ? "shrub_loose" : g.f() < .5f ? "shrub_twig0" : "shrub_low", x, y, g.range(.7f, 1.05f), g.f() < .4f ? Tint{190, 130, 120} : Tint{170, 180, 150}); }
    for (float x = -68.0f; x < -62.8f; x += .62f) put("shrub_loose", x, 134.3f + g.range(-.2f, .2f), g.range(.95f, 1.15f), {150, 170, 130}); for (float y = 126; y < 134; y += .7f) put("shrub_loose", -67.9f + g.range(-.15f, .15f), y, g.range(.8f, 1.05f), {150, 165, 130});
    // ivy over the west wall of the lift house up to its roof, hanging round the corner
    if (int id = w.proto("hedge_card"); id >= 0) { for (int k = 0; k < 1500; k++) { float y = g.range(131.7f, 136.3f), z = 47.4f + 4.2f * std::pow(g.f(), .8f), out = (.12f + .55f * g.f() * std::sin(clampf((z - 47.2f) / 4.4f, 0, 1) * 3.0f)); uint8_t b = uint8_t(96 + g.i(66)); w.put(id, {-62.4f - out, y, z}, PI / 2 * 3 + g.gauss() * .5f, 0, 0, {uint8_t(b * .74f), b, uint8_t(b * .62f)}, g.range(.9f, 1.5f), g.f()); } for (int k = 0; k < 220; k++) { float x = -62.45f + 1.3f * g.f() * g.f(), z = 47.6f + 3.9f * g.f(); uint8_t b = uint8_t(96 + g.i(66)); w.put(id, {x, 131.72f - .22f * g.f(), z}, g.gauss() * .4f, 0, 0, {uint8_t(b * .74f), b, uint8_t(b * .62f)}, g.range(.8f, 1.3f), g.f()); } }
    // bed of the plum: a bright green edge of ground cover, inside it loose bushes, yellow-green towards the corners and dry pinkish tan between, bare soil round the stems
    for (float u = 0; u < 26.4f; u += .27f) for (int r = 0; r < 3; r++) { const float d = .10f + .27f * r + g.range(-.08f, .08f), W = 6.82f, H = 6.45f; float v = std::fmod(u + g.range(-.1f, .1f) + 26.54f, 26.54f); vec2 q = v < W ? vec2{v, d} : v < W + H ? vec2{W - d, v - W} : v < 2 * W + H ? vec2{2 * W + H - v, H - d} : vec2{d, 2 * W + 2 * H - v}; put("shrub_low", -49.65f + q.x, 139.05f + q.y, g.range(.26f, .38f), {uint8_t(120 + g.i(34)), uint8_t(172 + g.i(30)), 84}); }
    for (int k = 0; k < 120; k++) { const vec2 c{-46.3f, 142.25f}, p{g.range(-48.9f, -43.6f), g.range(139.8f, 144.7f)}; const vec2 e = p - c; const float r = length(e); if (r < 1.0f || (p.y < 140.6f && std::fabs(e.x) < 1.6f)) continue; const bool corner = std::min(std::fabs(e.x), std::fabs(e.y)) > .75f + .3f * g.f(); if (corner) put(g.f() < .5f ? "shrub_leafy" : "shrub_loose", p.x, p.y, g.range(.62f, .95f), {uint8_t(176 + g.i(44)), uint8_t(186 + g.i(34)), 92}); else put(g.f() < .75f ? "shrub_loose" : "shrub_twig0", p.x, p.y, g.range(.5f, .8f), {uint8_t(214 + g.i(40)), uint8_t(162 + g.i(34)), 138}); }
    for (int e = 0; e < 2; e++) for (int k = 0; k < 60; k++) { float x = e ? g.range(-53.1f, -42.9f) : g.range(-82.3f, -72.7f), y = g.range(172.3f, 175.2f); if (g.f() < .5f) put("shrub_low", x, y, g.range(.4f, .7f), {150, 166, 110}); else put("shrub_loose", x, y, g.range(.45f, .8f), {190, 170, 130}); }
    // spruces at the head of the ramp stand in low juniper and pale grasses
    for (int k = 0; k < 90; k++) { float x = g.range(-43.0f, -34.8f), y = g.range(125.6f, 131.7f); if (x < -40.8f && y > 129.2f) continue; float d = std::min(x + 43.25f, 1.f); put(d < .6f || g.f() < .3f ? "shrub_low" : x > -38.6f ? "shrub_leafy" : "shrub_juniper", x, y, x > -38.6f ? g.range(.55f, .85f) : g.range(.4f, .7f), x > -38.6f ? Tint{214, 226, 150} : Tint{170, 186, 140}); }
}
}
static Own reg({}, build, 1), regPlants({}, plants, 2);
