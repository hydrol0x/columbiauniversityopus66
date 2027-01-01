// Broadway from W 114th to W 122nd Street: lamp-posts, signals, name signs, stops, boxes, baskets, the planted median and the scars in the asphalt.
// Kerbs, crosswalks and stop bars come from the survey and the aerial (tools/broadway.py); furniture by the gate and up to Barnard stands where it was triangulated
// in the walking tour (0 to 16 s and 2180 to 2344 s). The generic street code in props.cpp and trees.cpp leaves this stretch alone: see onBroadway().
#include "campus.h"
#include "markings.h"
#include "roads.h"
static const float Y0 = -284.5f, Y1 = 396.f;
bool studPlate(World& w, vec2 c, vec2 in, vec2 row);      // area_ramps.cpp
bool onBroadway(float x, float y) { return x > -162 && x < -120.5f && y > Y0 && y < Y1; }
static float lut(float y, const std::vector<vec2>& t) { size_t k = 1; while (k + 1 < t.size() && t[k].x < y) k++; return mixf(t[k - 1].y, t[k].y, clampf((y - t[k - 1].x) / (t[k].x - t[k - 1].x), 0, 1)); }
static float kerbW(float y) { return lut(y, {{-240, -156.9f}, {-120, -156.3f}, {60, -156.1f}, {180, -156.0f}, {300, -155.6f}, {396, -155.2f}}); }
static float kerbE(float y) { return lut(y, {{-240, -125.8f}, {-120, -125.6f}, {-60, -125.4f}, {48, -125.0f}, {150, -124.9f}, {300, -124.5f}, {396, -124.1f}}); }
// junctions: crosswalk south, crosswalk north (south and north edges), name of the side street, state of Broadway's lights in the footage
struct Junction { float s0, s1, n0, n1; const char* side; bool go; };
static const Junction J[] = {{-279.5f, -275.4f, -264.7f, -259.9f, "blade_west_114th_street", false}, {-200.2f, -195.4f, -185.6f, -180.8f, "blade_west_115th_street", false}, {-118.3f, -113.5f, -95.5f, -89.3f, "blade_west_116th_street", false}, {51.f, 55.6f, 65.6f, 70.2f, "blade_west_118th_street", false}, {132.1f, 136.9f, 144.7f, 149.7f, "blade_west_119th_street", false}, {200.f, 206.6f, 224.4f, 230.4f, "blade_west_120th_street", false}, {290.5f, 295.7f, 305.7f, 310.4f, "blade_west_121st_street", false}, {368.8f, 374.f, 387.f, 391.6f, "blade_west_122nd_street", false}};
static const Tint YL{246, 178, 22};
static World* W; static float gz(float x, float y) { return W->groundZ(x, y); }
float broadwayKerb(bool east, float y) { return east ? kerbE(y) : kerbW(y); }
static void put(const char* n, float x, float y, float yaw = 0, Tint t = {}, float dz = 0, float s = 1) { if (W->proto(n) >= 0) W->put(n, {x, y, gz(x, y) + dz}, yaw, 0, 0, t, s); else { static std::map<std::string, int> said; if (!said[n]++) fprintf(stderr, "broadway: no model %s\n", n); } }
static vec3 glow(const char* n, int half) { int id = W->proto(n); vec3 s{0, 0, 0}; int c = 0; if (id >= 0) for (auto& v : W->protos[size_t(id)].lod[0].v) if (v.mat == M_LAMPGLOW && (half == 0 || (v.p.y > 0) == (half > 0))) { s += v.p; c++; } return c ? s * (1.f / c) : vec3{0, 0, 0}; }
// yaw that turns a model's front (-y) to the west, east, south, north
static const float TOW = -PI / 2, TOE = PI / 2, TOS = 0, TON = PI;
// The posts themselves are modelled elsewhere (names as in props.cpp); here each one is brought to the height measured on Broadway, whatever model stands behind the name
static float fit(const char* n, float h) { int id = W->proto(n); float z = 0; if (id >= 0) for (auto& v : W->protos[size_t(id)].lod[0].v) z = std::max(z, v.p.z); return z > 1 ? h / z : 1.f; }
static const float KERB_LAMP = 10.9f, CORNER_LAMP = 10.2f, MEDIAN_LAMP = 9.35f, SIGNAL = 6.45f;
static void lamp(float h, float x, float y, float yaw) {
    float k = fit("nyc_lamp", h); put("nyc_lamp", x, y, yaw, {}, 0, k); for (int half : {-1, 1}) { vec3 l = glow("nyc_lamp", half) * k; if (l.z < 1) continue; float c = std::cos(yaw), s = std::sin(yaw); W->lights.push_back({{x + l.x * c - l.y * s, y + l.x * s + l.y * c, gz(x, y) + l.z - .15f}, half < 0 ? 24.f : 17.f, half < 0 ? vec3{1.f, .80f, .56f} : vec3{1.f, .66f, .34f}, half < 0 ? 9500.f : 4200.f, 0, half < 0 ? 7 : 0}); W->lights.back().tone = half < 0 ? .45f : 1.f; }
}
static void names(const char* side, float x, float y, float dx, float dy, float z) {        // the blade along Broadway points dy, the one along the side street dx
    put("blade_broadway", x, y + dy * .55f, PI / 2, {}, z); if (side) put(side, x + dx * .55f, y, 0, {}, z - .25f);
}
static void banner(float x, float y, float dx) {          // blue campus banner on two arms
    auto& m = W->st; float z = gz(x, y); m.frame({x, y, z}); m.tint = {150, 155, 158}; for (float h : {4.35f, 6.42f}) m.cyl({0, 0, h}, {dx * .82f, 0, h}, .014f, .014f, 5, M_SASH); m.tint = {}; m.frame({0, 0, 0}); put("bw_banner", x, y, dx < 0 ? PI : 0);
}
static void drumProto(World& w) {           // galvanised basket of perforated sheet, as at the south-east corner (10, 2184 s)
    Proto p; p.name = "bw_drum"; p.nlod = 2; p.dist[0] = 30; p.dist[1] = 260; p.radius = .8f; p.collide = true; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {176, 182, 186}; m.lathe({{.27f, .04f}, {.285f, .06f}, {.30f, .93f}, {.325f, .95f}, {.325f, .99f}, {.29f, .99f}, {.275f, .55f}}, l ? 10 : 24, {0, 0, 0}, M_SASH); m.tint = {40, 42, 44}; m.lathe({{.28f, .56f}, {0, .60f}}, 10, {0, 0, 0}, M_SASH); m.tint = {128, 134, 138}; if (!l) for (int k = 0; k < 24; k++) { float a = k * PI / 12, c = std::cos(a), s = std::sin(a); m.cyl({.292f * c, .292f * s, .07f}, {.307f * c, .307f * s, .92f}, .010f, .010f, 4, M_SASH, false); } p.lod[l] = m; } w.addProto(std::move(p));
}
static float oneWay(World& w, const char* side) {      // which way the traffic of a side street runs: 1 towards Amsterdam Avenue, -1 towards the river, 0 both
    static const std::vector<Rd> R = roads(w); if (!side) return 0; const std::string s = side + 6; float d = 0; for (auto& r : R) { std::string n; for (char c : r.name) n += std::isalnum((unsigned char)c) ? char(std::tolower(c)) : '_'; if (n == s) for (size_t k = 0; k + 1 < r.p.size(); k++) if (std::min(r.p[k].x, r.p[k + 1].x) < -130 && std::max(r.p[k].x, r.p[k + 1].x) > -152) { if (!r.oneway) return 0; d = r.p[k + 1].x > r.p[k].x ? 1.f : -1.f; } } return d;
}
static void corners(World& w) {
    for (auto& j : J) {
        const char* far_ = j.go ? "sig_green" : "sig_red"; const char* across = j.go ? "sig_red" : "sig_green"; bool gate = j.s0 == -118.3f; const char* bin = gate ? "bw_drum" : "trash_nyc"; float ys = j.s0 + .9f, yn = j.n1 + 1.3f, xe = kerbE(ys) + .85f, xe2 = kerbE(yn) + .85f, xw = kerbW(ys) - .85f, xw2 = kerbW(yn) - .85f;
        // a post does not stand in a tree's pit: it moves on towards the crossing (the elm at 114th Street, the ginkgo at 121st)
        for (int k = 0; k < 2; k++) for (float x : {k ? xe2 : xe, k ? xw2 : xw}) for (auto& t : w.trees) if (std::fabs(t.p.x - x) < 1.05f && std::fabs(t.p.y - (k ? yn : ys)) < 1.55f) (k ? yn : ys) = t.p.y + (k ? -1.f : 1.f) * (t.p.y < -62 ? 2.08f /* a guard round the pit */ : 1.57f);
        // north-east: the tall mast over the northbound lanes, with the lights that face the traffic coming from the south
        lamp(CORNER_LAMP, xe2, yn, TOW); put(far_, xe2, yn, TOS); put("sig_ped", xe2, yn, TOW); put("sig_ped", xe2, yn, TOS); names(j.side, xe2, yn, -1, 1, 4.25f);
        // south-east: post with the long curved arm (measured at 10 s by the gate)
        lamp(KERB_LAMP, xe, ys, TOW); put("sig_ped", xe, ys, TOW, {}, -.3f); put("sig_ped", xe, ys, TON, {}, -.3f); if (gate) names(j.side, xe, ys, 1, -1, 3.38f); else { put(across, xe, ys, TOW); names(j.side, xe, ys, -1, -1, 4.25f); }
        // the same two across Broadway, turned round
        lamp(CORNER_LAMP, xw, ys, TOE); put(far_, xw, ys, TON); put("sig_ped", xw, ys, TOE); put("sig_ped", xw, ys, TON); names(j.side, xw, ys, 1, -1, 4.25f);
        lamp(KERB_LAMP, xw2, yn, TOE); put("sig_ped", xw2, yn, TOE); put("sig_ped", xw2, yn, TOS); put(across, xw2, yn, TOE); names(j.side, xw2, yn, 1, 1, 4.25f);
        if (const float d = oneWay(w, j.side); d != 0) for (vec2 q : {vec2{xe, ys}, vec2{xw2, yn}}) put("one_way", q.x, q.y, d > 0 ? 0 : PI, {}, 3.80f);      // arrows along the side street, for the drivers on Broadway
        // on either nose of the median, behind the end wall, a pole whose arm carries lights and street name over the lanes (14, 16, 2188)
        for (int k = 0; k < 2; k++) { float y = k ? j.n0 + 1.55f : j.s1 - 1.0f, x = (kerbE(y) + kerbW(y)) / 2 - (k ? .15f : -.15f), d = k ? 1.f : -1.f, r = 0; if (gate && !k) { x = -142.8f; y = -112.75f; r = -.17f; } const bool side = gate && !k; if (!gate) { static RoadMask M; if (M.b.empty()) M.init(w); if (M.on(x, y)) for (int e = 0; e < 12 && (M.on(x, y) || M.on(x, y - d * .35f)); e++) y += d * .2f; } /* at 120th Street it stood before the nose, in the roadway */ const float sc = fit("nyc_signal", SIGNAL); put("nyc_signal", x, y, side ? TON : (k ? TOE : TOW) + r, {}, 0, sc);      /* the southern arm at the gate reaches over 116th Street and says Broadway (tour 14, oct23 2240) */ put(across, x, y, k ? TOW : TOE, {}, -.70f); put("sig_ped", x, y, k ? TOW : TOE, {}, -.55f); if (side) put("armblade_broadway", x, y + 2.9f, PI / 2, {}, 5.10f * sc); else if (j.side) put(("arm" + std::string(j.side)).c_str(), x + d * 2.9f * std::cos(r), y + d * 2.9f * std::sin(r), r, {}, 5.10f * sc);
            put("no_uturn", x, y + (k ? -.125f : .125f), k ? 0 : PI, {}, 3.42f); }
        // wire baskets
        if (!gate) put(bin, kerbE(ys) + .42f, ys - .3f, TOW); else for (int k = 0; k < 3; k++) { const float y = -114.35f - .72f * k, x = kerbE(y) + .52f + .03f * (k == 1); put(bin, x, y, .5f * k); if (k == 1) continue; MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = k ? Tint{44, 84, 140} : Tint{52, 128, 84}; const float z = w.streetZ(x, y); b.lathe({{.333f, .985f}, {.338f, 1.0f}, {.325f, 1.02f}, {.18f, 1.05f}, {.10f, 1.052f}, {.095f, 1.0f}}, 20, {x, y, z}, M_PLASTIC); b.tint = {}; }      /* three in a row beside the gate, lids for bottles and paper on two of them (oct23 2308 to 2320) */ put("trash_nyc", gate ? -124.76f : kerbE(yn) + .8f, gate ? -96.1f : j.n0 - .7f, TOW); put("trash_nyc", kerbW(yn) - .7f, j.n0 - .8f, TOE); put("trash_nyc", kerbW(ys) - .7f, j.s1 + .8f, TOE);
    }
    // the crossing between the gates of Barnard and Earl Hall
    { float e = -124.45f, wx = -157.0f; put("nyc_signal", e, 2.9f, TOW); put("bladecaps_broadway", e, 3.47f, PI / 2, {}, 4.46f); put("bladecaps_117", e - .52f, 2.9f, 0, {}, 4.16f); put("street_pole", -142.55f, .49f, 0, {}, 0, 1.2f); put("sig_red", -142.55f, .49f, TON, {}, -2.2f); put("sig_ped", -142.55f, .49f, TOW, {}, -.85f); put("newsbox", wx - .75f, -2.6f, TOW, {240, 180, 40}); lamp(CORNER_LAMP, wx, -1.2f, TOE); put("sig_red", wx, -1.2f, TON); put("sig_ped", wx, -1.2f, TOE); put("bladecaps_broadway", wx, -.55f, PI / 2, {}, 4.3f); put("trash_nyc", -124.15f, -1.7f, TOW); put("trash_nyc", wx - .1f, 5.0f, TOE); }
    put("sign_speed", kerbE(-88) + .93f, -88.11f, TOS, {}, 7.80f); put("sign_standing", kerbE(-88) + .77f, -88.f, PI, {}, 3.62f);      // under the arm (16, 2188) and below the blades (2202)
}
static void pavement(World& w) {
    // lamp-posts beside Dodge and Lewisohn carry a second, warm lamp over the pavement (2220, 2244)
    lamp(KERB_LAMP, -124.75f, -56.f, TOW); lamp(KERB_LAMP, -124.7f, -23.7f, TOW); names("blade_west_117th_street", -124.7f, -23.7f, -1, -1, 4.1f);
    for (float y : {28.f, 98.f, 178.f, 262.f, 341.f /* beside the tree's pit */}) lamp(KERB_LAMP, kerbE(y) + .7f, y, TOW);
    for (float y : {-236.f, -150.f, -56.f, -30.f, 32.f, 98.f, 186.f, 262.f, 340.f}) lamp(KERB_LAMP, kerbW(y) - .7f, y, TOE); for (float y : {-236.f, -152.f}) lamp(KERB_LAMP, kerbE(y) + .7f, y, TOW);
    // on the median the arms reach over one side and then the other; some posts carry banners (2256, 2292, 2344)
    int k = 0; for (float y : {-243.f, -215.f, -165.f, -137.f, -70.f, -40.f, -13.f, 30.3f, 90.f, 121.f, 162.f, 189.f, 247.f, 275.f, 327.f, 353.f}) { bool west = k++ % 2; if (y > 30 && y < 31) west = true; float x = (kerbE(y) + kerbW(y)) / 2 + (west ? -.7f : .7f); lamp(MEDIAN_LAMP, x, y, west ? TOE - PI : TOW + PI); if (y > -80 && y < 130) banner(x, y, west ? -1.f : 1.f); }
    // from the gate north: boxes by the kerb, the letter box behind the subway stair, hydrants and bollards
    struct { float x, y; Tint t; } box[] = {{-125.02f, -84.75f, {232, 236, 240}}, {-125.05f, -84.15f, {70, 110, 180}}, {-125.06f, -83.55f, {246, 196, 40}}, {-125.07f, -82.95f, {236, 104, 34}}, {-124.72f, -85.35f, {214, 30, 40}}, {-122.95f, -76.7f, {240, 176, 40}}, {-125.05f, -76.55f, {222, 34, 40}}, {-125.05f, -75.95f, {222, 34, 40}}, {-124.85f, -56.9f, {214, 30, 40}}, {-124.85f, -57.5f, {214, 30, 40}}, {-124.72f, 5.45f, {50, 130, 84}}, {-124.5f, 10.6f, {50, 96, 170}}, {-124.5f, 11.2f, {90, 130, 180}},
        {-157.1f, -91.2f, {214, 30, 40}}, {-157.1f, -90.6f, {232, 236, 240}}, {-157.1f, -122.2f, {246, 196, 40}}, {-157.1f, -122.8f, {214, 30, 40}}, {-157.1f, -123.4f, {50, 90, 170}}, {-124.2f, 152.6f, {214, 30, 40}}, {-124.2f, 153.2f, {232, 236, 240}}, {-124.7f, -178.6f, {246, 196, 40}}};
    for (auto& b : box) put("newsbox", b.x, b.y, b.x < -140 ? TOW : TOE, b.t); put("mailbox", -124.95f, -77.3f, TOE);
    for (int i = 0; i < 3; i++) put("bollard", -124.95f, -20.8f + i * .75f);
    put("bus_pole", kerbE(-121) + .5f, -121.6f, 0); put("bus_pole", kerbE(194) + .5f, 200.8f, 0); put("bus_pole", kerbW(176) - .5f, 169.0f, PI); put("bus_pole", kerbW(-143) - .5f, -142.8f, PI);
    put("halal_cart", -158.4f, -86.9f, TOW); put("halal_cart", -123.7f, 156.5f, TOE);
}
// ---- things that lie in the ground --------------------------------------------------------
static void decal(float x0, float y0, float x1, float y1, Mat mat, Tint t, float lift) {      // follows the surface in half-metre steps
    auto& m = W->st; m.frame({0, 0, 0}); m.tint = t; int nx = std::max(1, int((x1 - x0) / 1.2f + .5f)), ny = std::max(1, int((y1 - y0) / 1.2f + .5f)); auto P = [&](int i, int j) { float x = mixf(x0, x1, float(i) / nx), y = mixf(y0, y1, float(j) / ny); return vec3{x, y, gz(x, y) + lift}; };
    for (int j = 0; j < ny; j++) for (int i = 0; i < nx; i++) m.quad(P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), mat); m.tint = {};
}
static void cover(float x, float y, float r, Tint t) {       // cast cover with a raised rim and waffle bars
    auto& m = W->st; m.frame({x, y, gz(x, y) + .003f}); m.tint = t; m.lathe({{r, 0}, {r - .01f, .009f}, {r - .045f, .009f}, {r - .05f, .004f}, {0, .004f}}, 28, {0, 0, 0}, M_SASH); for (int k = -3; k <= 3; k++) { float a = k * r * .24f, h = std::sqrt(std::max(.01f, (r - .06f) * (r - .06f) - a * a)); m.box({-h, a - .008f, .004f}, {h, a + .008f, .008f}, M_SASH, 16); m.box({a - .008f, -h, .004f}, {a + .008f, h, .008f}, M_SASH, 16); } m.tint = {}; m.frame({0, 0, 0});
}
static void grating(float x0, float y0, float x1, float y1, bool rim) {         // steel bars over a dark shaft
    if (rim) decal(x0 - .14f, y0 - .14f, x1 + .14f, y1 + .14f, M_CONCRETE, {196, 190, 180}, .005f); decal(x0, y0, x1, y1, M_DARK, {}, .008f); auto& m = W->st; m.tint = {64, 66, 70}; const float n = float(std::max(2, int((y1 - y0) / .11f))), h = .016f; m.bars({x0, y0, gz(x0, y0) + h}, {x1, y0, gz(x1, y0) + h}, {x1, y1, gz(x1, y1) + h}, {x0, y1, gz(x0, y1) + h}, (y1 - y0) / n, .43f); for (float x : {x0, (x0 + x1) / 2, x1}) { float a = gz(x, y0) + .021f, b = gz(x, y1) + .021f; m.quad({x - .02f, y0, a}, {x + .02f, y0, a}, {x + .02f, y1, b}, {x - .02f, y1, b}, M_SASH); } m.tint = {};
}
static void inGround() {
    // open tree pits with litter, edged in steel and level with the flags (2318, 2326, 2340); guards stand only south of 116th Street
    for (auto& t : W->trees) if (onBroadway(t.p.x, t.p.y) && t.p.y > -62 && (t.p.x < -156 || t.p.x > -124.8f)) { float x = t.p.x, y = t.p.y; bool dup = false; for (auto& u : W->trees) dup |= &u < &t && std::fabs(u.p.x - x) < 1 && std::fabs(u.p.y - y) < 1.5f; if (dup) continue; const float a = x - .735f, b = x + .735f; decal(a - .035f, y - 1.285f, b + .035f, y + 1.285f, M_SASH, {92, 88, 84}, .004f); decal(a, y - 1.25f, b, y + 1.25f, M_LITTER, {200, 194, 188}, .012f); }
    cover(-158.6f, 21.9f, .36f, {92, 88, 86}); cover(-158.9f, -6.2f, .30f, {92, 88, 86}); decal(-157.6f, 33.2f, -156.8f, 34.6f, M_CONCRETE, {150, 146, 142}, .006f);      // covers in Barnard's pavement (2322, 2330)
    Rng g(77);
    cover(-120.84f, 1.83f, .40f, {104, 88, 84}); cover(-122.0f, -16.2f, .42f, {92, 82, 80}); 
    for (float y : {-248.f, -222.f, -168.f, -146.f, -104.5f, -76.f, -52.f, -31.f, 12.f, 33.f, 61.f, 84.f, 111.f, 141.f, 166.f, 188.f, 215.f, 244.f, 271.f, 300.f, 332.f, 356.f}) for (int s = 0; s < 2; s++) if (g.f() < .8f) { float x = (s ? -132.8f : -149.4f) + g.range(-1.3f, 1.3f), q = y + g.range(-4, 4); addCover(x, q, g.f() < .3f ? .50f : .37f, s ^ (int(y) & 1), int(y) % 3 ? 0 : -.6f, .76f); }
    // repairs: the filled trench across 116th Street (10 s), a square by the kerb at Lewisohn (2256), long narrow strips where mains were opened
    addPatch(-146.f, -110.2f, -125.9f, -108.8f, .60f, .02f, false, .075f); addPatch(-128.9f, -20.4f, -127.0f, -18.2f, .66f, .03f);
    for (int k = 0; k < 34; k++) { float y = -275 + 19.6f * k + g.range(-5, 5), x = (k & 1 ? -132.6f : -150.f) + g.range(-3.2f, 3.2f), wd = g.f() < .4f ? 1.f : g.range(1.3f, 2.6f), len = wd < 1.1f ? g.range(7, 16) : g.range(1.6f, 4.5f); float t = g.f() < .7f ? g.range(.56f, .80f) : 1.16f; bool cross = false; for (auto& j : J) for (float c : {j.s0, j.n0}) cross |= y < c + 6.5f && y + len > c - 4; if (cross || (y < 5 && y + len > -9)) continue; addPatch(x - wd / 2, y, x + wd / 2, y + len, t, g.range(.02f, .045f), g.f() < .5f); }
    for (float y : {-250.f, -160.f, -22.f, 40.f, 128.f, 196.f, 286.f}) for (int s = 0; s < 2; s++) { float x = s ? kerbE(y) : kerbW(y); grating(s ? x - .52f : x + .04f, y - .38f, s ? x - .04f : x + .52f, y + .38f, false); }       // storm drains at the kerb
    // (the areaway gratings along Lewisohn are in b_lewisohn.cpp) vents of the subway in the median south of 116th Street
    for (int k = 0; k < 5; k++) grating(-143.2f, -141.8f + k * 4.9f, -139.9f, -137.5f + k * 4.9f, true);
    // vents in the sidewalk of 116th Street before the Law School: three rows of two, a bar of pavement between them (drone1 246)
    for (vec4 q : {vec4{191.0f, -94.36f, 194.18f, -93.50f}, {194.40f, -94.36f, 197.42f, -93.50f}, {200.72f, -94.32f, 201.82f, -93.50f}, {202.02f, -94.36f, 204.93f, -93.50f}, {207.12f, -91.92f, 209.20f, -91.05f}, {209.38f, -91.92f, 211.60f, -91.05f}}) grating(q.x, q.y, q.z, q.w, false);
}
// ---- the median ----------------------------------------------------------------------------
static bool medianAt(const std::vector<SurfTri>& T, float y, float& lo, float& hi) {
    lo = 1e9f; hi = -1e9f; for (auto& t : T) { const vec3 v[3] = {t.a, t.b, t.c}; for (int k = 0; k < 3; k++) { vec3 a = v[k], b = v[(k + 1) % 3]; if ((a.y > y) == (b.y > y)) continue; float x = a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y); lo = std::min(lo, x); hi = std::max(hi, x); } } return hi - lo > 2.4f;
}
static std::vector<SurfTri> medianBed(World& w) { std::vector<SurfTri> T; for (const char* n : {"parkgrass", "ivy"}) { auto it = w.ground.find(n); if (it != w.ground.end()) for (auto& t : it->second) if (std::min({t.a.x, t.b.x, t.c.x}) > -150 && std::max({t.a.x, t.b.x, t.c.x}) < -131 && t.a.y > Y0 - 2 && t.a.y < Y1 + 2) T.push_back(t); } return T; }
static void ledge(vec2 a, vec2 b, float wd, float h, Tint t, Mat mat) {      // low wall with a rounded top edge; the path runs along its outer face, the wall lies to the left of it
    auto& m = W->st; m.frame({0, 0, 0}); m.tint = t; vec2 d = normalize(b - a), n{-d.y, d.x}; float za = gz(a.x, a.y), zb = gz(b.x, b.y); const vec2 pr[] = {{0, -.3f}, {0, h - .03f}, {.03f, h}, {wd - .03f, h}, {wd, h - .03f}, {wd, -.1f}}; for (int k = 0; k + 1 < 6; k++) { vec2 p = a + n * pr[k].x, q = b + n * pr[k].x, r = b + n * pr[k + 1].x, s = a + n * pr[k + 1].x; m.quad({p.x, p.y, za + pr[k].y}, {q.x, q.y, zb + pr[k].y}, {r.x, r.y, zb + pr[k + 1].y}, {s.x, s.y, za + pr[k + 1].y}, mat); } m.tint = {};
    vec3 A{a.x, a.y, za}, B{b.x, b.y, zb}, U{0, 0, h}; for (vec3 q : {A, B, B + U, A, B + U, A + U}) W->colTri.push_back(q);
}
static std::vector<std::pair<vec2, vec2>> gEnds;      // where they stand
static void endWall(const std::vector<vec2>& p, float h) {         // painted concrete, 30 cm thick, ends battered down
    for (size_t i = 1; i < p.size(); i++) gEnds.push_back({p[i - 1], p[i]});
    auto& m = W->st; m.frame({0, 0, 0}); const Tint t{186, 187, 168}; const float th = .30f; std::vector<float> at{0}; for (size_t i = 1; i < p.size(); i++) at.push_back(at.back() + length(p[i] - p[i - 1])); float L = at.back(); std::vector<std::pair<vec2, float>> q; auto P = [&](float s) { size_t i = 1; while (i + 1 < p.size() && at[i] < s) i++; return p[i - 1] + (p[i] - p[i - 1]) * ((s - at[i - 1]) / (at[i] - at[i - 1])); };
    std::vector<float> S{0, .22f}; for (float a : at) if (a > .3f && a < L - .3f) S.push_back(a); S.push_back(L - .22f); S.push_back(L); std::vector<vec3> o0, i0, o1, i1; for (size_t k = 0; k < S.size(); k++) { vec2 c = P(S[k]), d = normalize(P(std::min(L, S[k] + .2f)) - P(std::max(0.f, S[k] - .2f))), n{-d.y, d.x}; float z = gz(c.x, c.y), top = k == 0 || k + 1 == S.size() ? .12f : h; vec2 a = c - n * (th / 2), b = c + n * (th / 2); o0.push_back({a.x, a.y, z - .3f}); i0.push_back({b.x, b.y, z - .3f}); o1.push_back({a.x, a.y, z + top}); i1.push_back({b.x, b.y, z + top}); }
    m.tint = t; for (size_t k = 0; k + 1 < S.size(); k++) { m.quad(o0[k], o0[k + 1], o1[k + 1], o1[k], M_CONCRETE); m.quad(i0[k + 1], i0[k], i1[k], i1[k + 1], M_CONCRETE); m.quad(o1[k], o1[k + 1], i1[k + 1], i1[k], M_CONCRETE); for (vec3 v : {o0[k], o0[k + 1], o1[k + 1], o0[k], o1[k + 1], o1[k]}) W->colTri.push_back(v); } size_t e = S.size() - 1; m.quad(i0[0], o0[0], o1[0], i1[0], M_CONCRETE); m.quad(o0[e], i0[e], i1[e], o1[e], M_CONCRETE); m.tint = {};
}
static void medianStone(World& w) {
    gEnds.clear(); auto T = medianBed(w); float a0 = 0, b0 = 0, y0 = 0; bool on = false; const Tint RO{222, 204, 194}; const float st = 2.f, in = .30f, wd = .58f, h = .34f; float lo, hi;
    for (float y = Y0; y < Y1; y += st) { bool now = medianAt(T, y, lo, hi); lo += in; hi -= in; if (now && on) { ledge({b0, y0}, {hi, y}, wd, h, RO, M_LIMESTONE); ledge({lo, y}, {a0, y0}, wd, h, RO, M_LIMESTONE); } a0 = lo; b0 = hi; y0 = y; on = now; }
    // end walls: one across the tip in front of the crossing, following the rounded kerb of the survey, one where the bed begins behind it
    std::vector<SurfTri> N; for (const char* n : {"sidewalk", "brick", "parkgrass", "ivy"}) { auto it = w.ground.find(n); if (it != w.ground.end()) for (auto& t : it->second) if (std::min({t.a.x, t.b.x, t.c.x}) > -148 && std::max({t.a.x, t.b.x, t.c.x}) < -133) N.push_back(t); }
    auto nose = [&](float x, float y, float dir) { float best = 1e9f; for (auto& t : N) { const vec3 v[3] = {t.a, t.b, t.c}; if (std::fabs(t.a.y - y) > 14) continue; for (int k = 0; k < 3; k++) { vec3 a = v[k], b = v[(k + 1) % 3]; if ((a.x > x) == (b.x > x)) continue; float q = a.y + (b.y - a.y) * (x - a.x) / (b.x - a.x); if ((q - y) * dir > -7) best = std::min(best, (q - y) * dir); } } return best > 1e8f ? 1e9f : y + dir * best; };
    auto across = [&](float y) { float c = (kerbE(y) + kerbW(y)) / 2 + .2f; endWall({{c - 2.6f, y}, {c + 2.6f, y}}, .66f); };
    auto tip = [&](float y, float dir) { float c = (kerbE(y) + kerbW(y)) / 2 + .2f; std::vector<vec2> p; for (int k = -5; k <= 5; k++) { float x = c + k * .49f, q = nose(x, y, dir); if (q < 1e8f) p.push_back({x, q + dir * .42f}); } if (p.size() > 6) endWall(p, .62f); };
    for (auto& j : J) { if (j.s0 == -118.3f) { endWall({{-143.75f, -112.65f}, {-142.7f, -112.2f}, {-140.9f, -112.05f}, {-139.1f, -112.2f}, {-137.95f, -112.65f}}, .70f); endWall({{-144.0f, -94.75f}, {-143.1f, -95.25f}, {-141.0f, -95.45f}, {-138.9f, -95.2f}, {-138.0f, -94.55f}}, .70f); } else { tip(j.s1, -1); tip(j.n0, 1); } across(j.s0 - .9f); if (j.n1 < 380) across(j.n1 + 1.9f); /* behind 122nd Street the tracks come out: no bed there */ for (float y : {(j.s0 + j.s1) / 2, (j.n0 + j.n1) / 2}) for (float s : {-1.f, 1.f}) {      // studded plates behind the kerb as at every corner: three in a row where the island is wide enough for whole ones, moved along if an end wall stands there
            const auto fits = [&](int i, vec2& at) { const float c = y + i * .61f; float in = 0, lo, hi; for (float d : {-.31f, 0.f, .31f}) { if (!medianAt(N, c + d, lo, hi) || hi - lo > 9 || hi - lo < 1.6f) return false; in = d == -.31f ? (s < 0 ? lo : -hi) : std::max(in, s < 0 ? lo : -hi); }
                at = {-s * (in + .10f + .305f), c}; for (auto& e : gEnds) for (float a : {-.3f, -.1f, .1f, .3f}) for (float b : {-.3f, -.1f, .1f, .3f}) { const vec2 q = at + vec2{a, b}, d = e.second - e.first; const float t = clampf(dot(q - e.first, d) / std::max(1e-6f, dot(d, d)), 0, 1); if (length(q - e.first - d * t) < .19f) return false; } return true; };
            int most = 0, mid = 0; vec2 at; for (int m : {0, 1, -1, 2, -2}) { int n = 0; for (int i = m - 1; i <= m + 1; i++) n += fits(i, at); if (n > most) most = n, mid = m; } for (int i = mid - 1; most && i <= mid + 1; i++) if (fits(i, at)) studPlate(w, at, {-s, 0}, {-140, y}); } }
    for (float s : {-1.f, 1.f}) { float c = -140.55f, x = c + s * 2.9f; endWall({{x, -7.7f}, {x, .85f}}, .62f); endWall({{x, 4.1f}, {x, 7.6f}}, .62f); for (float y : {-6.2f, -3.5f, -.8f}) put("wf_bench", c + s * 2.15f, y, s > 0 ? TOW : TOE); } endWall({{-143.2f, -7.7f}, {-137.9f, -7.7f}}, .62f); endWall({{-143.2f, 7.6f}, {-137.9f, 7.6f}}, .62f);
    for (auto& j : J) for (float y : {j.s0 - 2.4f, j.n1 + 3.4f}) { if (y > 393) continue; float c = (kerbE(y) + kerbW(y)) / 2 + .2f; if (j.s0 != -118.3f || y > -100) for (float s : {-1.f, 1.f}) put("wf_bench", c + s * 1.3f, y, y < j.n0 ? TOS : TON); }
}
// Planting, called from trees.cpp once the shrubs exist: banks of clipped yew up to 1.6 m, lighter and lower shrubs between them, open ground cover under the trees (2256, 2292, 2344)
void broadwayPlants(World& w) {
    W = &w; auto T = medianBed(w); Rng g(88); int c = 0; float lo, hi;
    for (float y = Y0; y < Y1; y += 1.35f) {
        if (!medianAt(T, y, lo, hi) || (y > -9 && y < 9)) continue; bool ends = false; for (auto& j : J) ends |= y > j.s0 - 5 && y < j.n1 + 5; if (ends || (y > -144 && y < -112)) continue; float a = std::sin(y * .21f + 2 * std::sin(y * .047f)), b = std::sin(y * .33f + 1.3f + 1.6f * std::sin(y * .029f)); if (a < -.45f) continue; bool low = b > .55f;
        for (float x = lo + 1.75f; x < hi - 1.5f; x += low ? 1.35f : 1.5f) { vec2 q{x + g.gauss() * .16f, y + g.gauss() * .2f}; bool near = false; for (auto& t : w.trees) near |= std::fabs(t.p.x - q.x) < .9f && std::fabs(t.p.y - q.y) < .9f; if (near || g.f() < .06f) continue; uint8_t v = uint8_t(low ? 215 + g.i(40) : 206 + g.i(46) /* as the hedges elsewhere: at 150 the banks stood black in full sun */); Tint t = low ? Tint{v, v, uint8_t(v * .72f)} : Tint{uint8_t(v * .92f), v, uint8_t(v * .96f)}; vec3 p{q.x, q.y, w.groundZ(q.x, q.y) - .05f}; float k = low ? g.range(.52f, .72f) : g.range(.98f, 1.26f), yaw = g.f() * 6.283f, sd = g.f(); w.put("bush", p, yaw, 0, 0, t, k, sd); w.put("bush_core", p, yaw, 0, 0, {}, k, sd); c++; }
    }
    // low shrubs in the pits along the campus side, as far as Earl Hall
    for (auto& t : w.trees) if (t.p.x > -127 && t.p.x < -121.5f && t.p.y > -56 && t.p.y < 12) for (int k = 0; k < 9; k++) { vec2 q{t.p.x + g.range(-.5f, .5f), t.p.y + (k - 4) * .36f}; if (k == 4) q.x += .5f; float sd = g.f(), s = g.range(.26f, .36f); vec3 p{q.x, q.y, w.groundZ(q.x, q.y) - .03f}; w.put("bush", p, sd * 6, 0, 0, {230, 230, 230}, s, sd); w.put("bush_core", p, sd * 6, 0, 0, {}, s, sd); }
    fprintf(stderr, "broadway: %d shrubs in the median\n", c);
}
// The kerb and what lies beside it are separate surfaces; where a ramp makes them part by a few centimetres this keeps the sky from showing through
static void kerbBed(World& w) {
    auto& m = w.st; m.frame({0, 0, 0}); m.tint = {190, 190, 192}; for (int s = 0; s < 2; s++) for (float y = -274; y < 390; y += 2) { auto K = [&](float q) { return s ? kerbE(q) : kerbW(q); }; float o = s ? 1.f : -1.f, a = K(y), b = K(y + 2); if (std::fabs(a - b) > .5f) continue;
        vec3 A{a - o * .4f, y, gz(a - o * .4f, y) - .07f}, B{b - o * .4f, y + 2, gz(b - o * .4f, y + 2) - .07f}, C{b + o * .5f, y + 2, gz(b + o * .5f, y + 2) - .12f}, D{a + o * .5f, y, gz(a + o * .5f, y) - .12f}; if (std::fabs(A.z - D.z) > .3f || std::fabs(B.z - C.z) > .3f) continue; if (s) m.quad(A, D, C, B, M_GRANITE); else m.quad(D, A, B, C, M_GRANITE); } m.tint = {};
}
static void build(World& w) { W = &w; size_t n0 = w.st.i.size(); drumProto(w); corners(w); pavement(w); inGround(); medianStone(w); kerbBed(w); w.st.tint = {}; w.st.frame({0, 0, 0}); fprintf(stderr, "broadway: %zu static triangles\n", (w.st.i.size() - n0) / 3); }
static Own reg({}, build, 1);
