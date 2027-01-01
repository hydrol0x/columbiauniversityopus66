// Loads the cooked survey data and builds the ground: paving, lawns, streets, curbs, stairs, terrace skirts, walls, hedges.
#include "markings.h"
#include "world.h"
#include "cover.h"
#include "seasons.h"
#include <array>
#include <unordered_map>
#include <unordered_set>
const char* kLayerName[N_LAYERS] = {"brick_hall", "brick_red", "brick_buff", "brick_mixed", "limestone", "granite", "granite_pink", "herringbone", "hexpaver", "asphalt", "sidewalk", "copper", "slate",
    "bark_plane", "bark_rough", "bark_smooth", "lawn", "ivy", "litter", "gravel", "paint", "schist", "ashlar", "concrete", "wood", "terracotta", "hedge", "mulch", "brick_chapel", "slab", "bark_shag", "bark_scale", "rock"};
// layer, tile size (m), roughness multiplier (negative: absolute), metalness, normal strength, albedo multiplier (linear), flags
// flags: 1 macro variation  2 anti-tile blend  4 vegetation  8 wet-able ground  16 no texture (constant albedo)  32 sheds water: no puddles
// the copper layer holds masks, not colours: shaders/metal.glsl colours all aged metals, and the multipliers here only give the light bake their mean albedo
const MatDef kMat[M_COUNT] = {      // multipliers bring the mean of each linearised scan to the measured albedo of the real surface
    {M_BRICK_HALL, 1.770f, 1, 0, 1, 1.611f, 2.552f, 2.73f, 1}, {M_BRICK_RED, 1.6256f, 1, 0, 1, 0.7263f, 1.814f, 2.335f, 1}, {M_BRICK_BUFF, 2.365f, 1, 0, 1, 0.9231f, 1.083f, 1.321f, 1}, {M_BRICK_MIXED, 2.365f, 1, 0, 1, 1.103f, 1.357f, 1.44f, 1},
    {M_LIMESTONE, 1.6f, 1, 0, 1, 0.7299f, 0.8309f, .978f, 1}, {M_GRANITE, 1.1f, 1, 0, 1, 0.9700f, 1.012f, 1.145f, 9}, {M_PINKGRANITE, 1.1f, 1, 0, 1, 0.7269f, 0.9815f, 1.345f, 9}, {M_HERRINGBONE, 1.16814f, .74f, 0, 1.f, 0.512f, 0.415f, 0.306f, 9}, {M_HEX, 1.4245f, 1, 0, .8f, .435f, .4425f, .4575f, 40},
    {M_ASPHALT, 2.6f, 1, 0, .7f, 1.0224f, 0.9712f, 0.9048f, 40}, {M_SIDEWALK, 1.8f, 1, 0, 1, 0.4216f, 0.4092f, 0.4063f, 40}, {M_COPPER, 1.6f, 1, 0, 1, 0.6195f, 2.255f, 0.7008f, 1}, {M_SLATE, 2.4f, 1, 0, 1, 1.38f, 1.42f, 1.55f, 1},
    {M_BARK_PLANE, 1.2f, 1, 0, 1, 1.726f, 1.676f, 1.674f, 0}, {M_BARK_ROUGH, 1.2f, 1, 0, 1, 1.36f, 1.30f, 1.14f, 0}, {M_BARK_SMOOTH, 1.2f, 1, 0, 1, 1, 1, 1, 0},
    {M_LAWN, 1.7f, 1, 0, 1, 1.457f, 1.363f, 1.49f, 7}, {M_IVY, 1.5f, 1.15f, 0, .8f, 2.698f, 2.565f, 1.892f, 7}, {M_LITTER, 2.f, 1, 0, 1, 2.538f, 3.1f, 2.52f, 7}, {M_GRAVEL, 1.1f, 1, 0, 1, .8f, .78f, .74f, 11},
    {M_PAINT, 2.f, 1, 0, .6f, 1, 1, 1, 0}, {M_SCHIST, 3.f, 1, 0, 1.2f, 1.4f, 1.4f, 1.45f, 1}, {M_ASHLAR, 2.6f, 1, 0, 1, 1.1f, 1.15f, 1.25f, 1}, {M_CONCRETE, 2.4f, 1, 0, 1, 1.155f, 1.23f, 1.375f, 9}, {M_WOOD, 1.6f, 1, 0, .34f, 1.28f, 1.08f, 1.45f, 0}, {M_TERRACOTTA, 1.6f, .8f, 0, 1, 0.7726f, 0.781f, 0.7214f, 1},
    /* IRON */ {M_PAINT, 1.f, -.48f, 0, .8f, 0.02546f, 0.02521f, 0.02993f, 0}, /* BRONZE */ {M_COPPER, 1.6f, -.42f, 0, .7f, 0.2846f, 0.8259f, 0.2788f, 0}, /* VERDIGRIS */ {M_COPPER, 1.6f, -.62f, 0, 1.3f, .45f, 1.75f, .45f, 1},
    /* ALU */ {M_PAINT, 1.f, -.36f, 1, .3f, 0.7186f, 0.915f, 1.072f, 0}, /* SASH */ {M_PAINT, 1.f, -.5f, 0, .5f, 0.5791f, 0.6178f, 0.5626f, 0}, /* GLASS */ {M_PAINT, 1.f, -.06f, 0, 0, .02f, .024f, .024f, 16}, /* CURTAIN */ {M_PAINT, 1.f, -.08f, 0, 0, .03f, .035f, .04f, 16},
    /* CITYWALL */ {M_BRICK_MIXED, 2.7f, 1, 0, 1, 1, 1, 1, 1}, /* CITYROOF */ {M_CONCRETE, 5.f, 1, 0, 1, .57f, .57f, .56f, 3}, /* GLOBE */ {M_PAINT, 1.f, -.35f, 0, 0, .85f, .84f, .8f, 16}, /* LAMPGLOW */ {M_PAINT, 1.f, -.4f, 0, 0, .8f, .8f, .8f, 16},
    /* CARPAINT */ {M_PAINT, 1.f, -.18f, 0, 0, 1, 1, 1, 16}, /* CARGLASS */ {M_PAINT, 1.f, -.04f, 0, 0, .02f, .022f, .024f, 16}, /* RUBBER */ {M_PAINT, 1.f, -.8f, 0, .5f, .02f, .02f, .02f, 16}, /* CHROME */ {M_PAINT, 1.f, -.12f, 1, 0, .8f, .8f, .8f, 16},
    /* LEAF */ {M_PAINT, 1.f, -.62f, 0, 0, 1, 1, 1, 16}, /* FABRIC */ {M_PAINT, .8f, -.9f, 0, .5f, .9f, .9f, .9f, 0}, /* ROADPAINT */ {M_PAINT, 2.f, -.6f, 0, .6f, .68f, .68f, .66f, 40}, /* SIGN */ {M_PAINT, 1.f, -.5f, 0, 0, 1, 1, 1, 16},
    /* TAIL */ {M_PAINT, 1.f, -.2f, 0, 0, .35f, .02f, .02f, 16}, /* HEAD */ {M_PAINT, 1.f, -.1f, 0, 0, .8f, .8f, .8f, 16}, /* PAVER */ {M_HERRINGBONE, 1.16814f, .68f, 0, 1, 1.2f, 2.4f, 2.45f, 9}, /* BLUESTONE: fine sandstone, no pebbles in it */ {M_LIMESTONE, 1.3f, .9f, 0, 1, 0.4015f, 0.5483f, 0.7896f, 9},
    /* DARK */ {M_PAINT, 1.f, -.9f, 0, 0, .008f, .008f, .008f, 16}, /* MARBLE: veined by the shader */ {M_TERRACOTTA, 1.6f, -.45f, 0, .5f, 1.018f, 1.033f, 1.178f, 1}, /* ROOFTAR */ {M_ASPHALT, 3.2f, 1, 0, .8f, .92f, .97f, .97f, 3}, /* WATER */ {M_PAINT, 1.f, -.08f, 0, 0, .02f, .03f, .03f, 16},
    /* STONEWALL */ {M_SCHIST, 3.f, 1, 0, 1.2f, 1.9f, 1.9f, 1.95f, 1}, /* COPPERDARK */ {M_COPPER, 1.6f, .8f, 0, 1, .24f, .85f, .23f, 1}, /* JURA */ {M_LIMESTONE, 1.6f, .9f, 0, .8f, 0.7211f, 0.7916f, .948f, 9},
    /* DECKBRICK */ {M_HERRINGBONE, 1.16814f, .66f, 0, 1, .930f, .800f, .630f, 9}, /* SETT */ {M_GRANITE, 1.6f, 1, 0, .8f, 0.2753f, 0.2542f, 0.2319f, 40}, /* TANPAVER */ {M_HERRINGBONE, 1.16814f, .75f, 0, 1, 0.298f, 0.428f, 0.316f, 9}, /* LITROOM */ {M_PAINT, 1.f, -.06f, 0, 0, .02f, .024f, .024f, 16}, /* HEXPALE: worn asphalt block of the park promenades */ {M_HEX, 1.4245f, 1, 0, .9f, 2.6f, 2.5f, 2.42f, 40}, /* BANK: trodden litter and bare soil under the park's trees */ {M_LITTER, 2.f, 1, 0, .8f, 1.98f, 1.97f, 2.30f, 7},
    /* HEDGE */ {Mat(L_HEDGE), .9f, 1.25f, 0, 1, 2.50f, 2.35f, 2.8f, 6}, /* BURLAP */ {M_PAINT, .8f, -.95f, 0, .5f, 0.448f, 0.572f, 0.624f, 0}, /* LEAFBED: the closed cover of plane leaves in the beds round Low */ {M_LITTER, 2.f, 1, 0, .75f, 1.84f, 1.83f, 1.68f, 7}, /* PLASTIC: black film */ {M_PAINT, 1.f, -.24f, 0, 0, 0.0132f, 0.013f, 0.0144f, 16}, /* FROST: spun white fleece */ {M_PAINT, .8f, -.92f, 0, .5f, 0.2621f, 0.3049f, 0.3044f, 0},
    /* STEP: granite laid block by block (stonework.cpp); brought to a mean albedo of .44, .44, .39, less blue than even grey because the films show it so; the tint of each block gives its own */ {M_GRANITE, 1.1f, 1, 0, 1, 1.1280f, 1.2340f, 1.2700f, 8}, /* STEPPINK */ {M_PINKGRANITE, 1.1f, 1, 0, 1, 1.045f, 1.806f, 2.118f, 8},
    /* MULCH */ {Mat(L_MULCH), 1.f, 1, 0, 1, 2.338f, 2.906f, 3.108f, 7}, /* SOIL: trodden earth and grey chips at the foot of the old planes */ {Mat(L_MULCH), 1.7f, 1, 0, 1.f, .95f, 1.78f, 2.65f, 7},
    /* BRICK_CHAPEL */ {Mat(L_BRICK_CHAPEL), 1.836f, 1, 0, 1, 2.473f, 3.347f, 3.228f, 1}, /* STACKBRICK: clay units set upright, joint over joint */ {M_TERRACOTTA, 1.24f, -.46f, 0, .5f, .195f, .098f, .112f, 1},
    /* BRICK_PALE: cream and white-grey face brick of the apartment houses */ {M_BRICK_BUFF, 2.365f, 1, 0, 1, 1.10f, 1.52f, 2.24f, 1},
    /* SLAB: poured concrete underfoot */ {Mat(L_SLAB), 2.4f, 1, 0, 1, 0.7268f, 0.5952f, 0.5531f, 40}, /* ASPHBLOCK: the deck before Pupin, weathered boards */ {M_WOOD, 1.6f, -.80f, 0, .5f, .466f, .880f, 1.27f, 40},
    /* FOUNT: the fountains' granite, its mean brought to 1 so that the tint is the stone's colour (shaders/fountain.glsl) */ {M_PINKGRANITE, .40f, 1.05f, 0, .5f, 2.46f, 3.77f, 5.02f, 0}, /* FWATER: water in the fountains */ {M_PAINT, 1.f, -.05f, 0, 0, 1, 1, 1, 16},
    /* SUNDIAL: coloured in stone.glsl */ {M_PINKGRANITE, .85f, 1, 0, 1, 1, 1, 1, 8},
    /* GRANITE_PALE: dressed grey granite of cheek walls, bases and ramps; mean albedo .50, .50, .48, the tint gives the stone's own (stoneTint) */ {M_GRANITE, 1.1f, 1, 0, 1, 1.484f, 1.623f, 1.724f, 9},
    /* AGGREGATE: the slabs of Low Plaza, tan concrete with its gravel laid bare */ {M_SIDEWALK, 1.8f, 1, 0, 1, 0.420f, 0.388f, 0.378f, 40}, /* PLAZABRICK: its bricks (shaders/plaza.glsl) */ {M_HERRINGBONE, 1.16814f, .74f, 0, 1.f, 0.465f, 0.390f, 0.365f, 9},
    /* QUARRY: red quarry tiles of 5 by 10 inches in metal trays (Fairchild) */ {M_TERRACOTTA, 1.24f, -.50f, 0, .35f, 0.2464f, 0.08356f, 0.08764f, 1},
    /* PALESTONE: fine-grained trim stone, washed nearly white */ {M_TERRACOTTA, 2.3f, 1.35f, 0, .6f, 1.141f, 1.191f, 1.481f, 1},
    /* KERB: pale granite of kerbs and flush strips, each stone modelled (area_edging.cpp) */ {M_GRANITE, .62f, 1, 0, .6f, 0.464f, 0.435f, 0.479f, 8},
    /* CATHSTONE: limestone of St John the Divine, coloured in shaders/cathedral.glsl; the numbers here serve the light bake */ {M_LIMESTONE, 1.6f, 1, 0, .8f, .70f, .74f, .80f, 0},
    /* ECBRICK: smooth face brick of 4 by 8 inches in running bond (East Campus); its mean brought to 1 so that the tint is the colour of the brick */ {M_TERRACOTTA, 1.24f, -.64f, 0, .35f, 2.053f, 2.288f, 3.003f, 1},
    /* BRICK_WING: Flemish bond with glazed green headers in lozenges (Havemeyer extension; the rule for them stands in gbuffer.frag) */ {Mat(L_BRICK_CHAPEL), 1.836f, 1, 0, 1, 2.190f, 2.820f, 3.130f, 1},
    /* PRECAST: smooth pale beige concrete cast in the works (International Affairs); mean albedo .37, .36, .22, the tint tells cleaner panels from older ones */ {Mat(L_SLAB), 3.1f, .8f, 0, .7f, 1.29f, 1.25f, .857f, 1},
    /* ALMASTONE: granite and breccia under Alma Mater, drawn in shaders/pedestal.glsl; the tint is the mean colour */ {M_PINKGRANITE, .40f, 1, 0, .5f, 1.722f, 2.639f, 3.313f, 0},
    /* BARK_SHAG: bark that comes off in long upright strips */ {L_BARK_SHAG, 1.2f, 1, 0, 1, 2.2f, 2.2f, 2.3f, 0},
    /* BARK_SCALE: the old bark low on a London plane; the shader lays it under the pale skins of BARK_PLANE */ {L_BARK_SCALE, 1.2f, 1, 0, 1, 1.62f, 1.58f, 1.95f, 0},
    /* BRICK_PRESSED: Lerner's smooth crimson brick, Flemish bond, course 67 mm, pair 310 (feb21 1586); gbuffer.frag evens its bricks and gives it its mortar */ {Mat(L_BRICK_CHAPEL), 1.86f, 1, 0, .8f, 1, 1, 1, 1},
    /* ROCK: the bare face of Manhattan schist, on the outcrops of Morningside Park and on single stones of its great wall; a tint of 160 is its own colour */ {L_ROCK, 2.f, -1.f, 0, 1.f, 1.20f, 1.23f, 1.29f, 1},
    /* ROOFPALE: the white and silver coatings of the city's flat roofs */ {M_CONCRETE, 5.f, 1, 0, .7f, 2.98f, 3.11f, 3.36f, 3},
};
// displacement amplitude per layer in metres (mortar joints, paver gaps, stone relief)
const float kDepth[N_LAYERS] = {.007f, .006f, .006f, .007f, .0f, .0f, .0f, .0045f, .005f, .006f, .0f, .0f, .010f, .0f, .022f, .0f, .018f, .032f, .026f, .014f, .0f, .028f, .014f, .0f, .0f, .0f, .042f, .014f, .008f, .0f, .026f, .0125f, .024f};
// brickwork sheets laid by tools/cook_walls.py: pairs (or bricks) across the sheet, then courses + 100 x bond (1 Flemish, 2 running, 3 running with a header course every sixth)
const float kBond[N_LAYERS][2] = {{6, 128}, {8, 224}, {11, 336}, {11, 336}, {}, {}, {}, {}, {}, {}, {}, {}, {10, 214}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {}, {6, 128}};
bool packRead(const std::string& path, std::vector<uint8_t>& raw);
bool builtSteps(float x, float y);      // stonework.cpp: a flight laid stone by stone stands here
void kerbBed(size_t i0, size_t i1);      // kerbstones.cpp
bool parkKerb(float x, float y);      // area_riverside.cpp: the brown old kerb on the park side of Riverside Drive
static bool readAny(const char* stem, std::vector<uint8_t>& d) { return readFile(assetPath(std::string("assets/world/") + stem + ".bin"), d); }
static bool readWorld(const char* stem, std::vector<uint8_t>& d) { std::string p = assetPath(std::string("assets/world/") + stem); return readFile(p + ".bin", d) || packRead(p + ".pak", d); }      // the web bundle ships these packed
bool leafSlope(const SurfTri& t);      // area_p4edges.cpp
void kerbJoins(World& w);      // area_kerbjoins.cpp
void lowKerbs(World& w);      // area_lowkerbs.cpp: ramps where a crossing or a drive meets the kerb
void northHeights(World& w); void driveGround(World& w); void driveLevel(World& w);      // area_north.cpp, area_drive.cpp, area_drivelevel.cpp
bool loadWorld(World& w) {
    Reader r;
    if (!readWorld("terrain", r.d)) { fprintf(stderr, "missing assets/world/terrain.bin\n"); return false; }
    for (auto* g : {&w.terrain.nearG, &w.terrain.farG}) { g->x0 = r.get<float>(); g->y0 = r.get<float>(); g->st = r.get<float>(); g->w = r.get<int>(); g->h = r.get<int>(); g->z.clear(); if (g->w < 1 || g->h < 1 || !r.many(g->z, g->w * g->h)) { fprintf(stderr, "assets/world/terrain.bin is cut short\n"); return false; } }
    northHeights(w);
    r = Reader(); if (!readWorld("buildings", r.d)) return false;
    int n = r.get<int>(); w.bld.resize(n);
    for (auto& b : w.bld) {
        b.bin = r.get<int>(); b.year = r.get<int>(); b.levels = r.get<int>(); b.z0 = r.get<float>(); b.z1 = r.get<float>(); b.c.x = r.get<float>(); b.c.y = r.get<float>(); b.name = r.str(); b.mat = r.str(); b.style = r.str(); b.type = r.str();
        int m = r.get<int>(); b.surf.resize(m); b.lo = {1e9f, 1e9f, 1e9f}; b.hi = {-1e9f, -1e9f, -1e9f};
        for (auto& s : b.surf) { s.t = char(r.get<uint8_t>()); int k = r.get<uint8_t>(); s.p.resize(k); for (auto& p : s.p) { p.x = r.get<int16_t>() * .01f + b.c.x; p.y = r.get<int16_t>() * .01f + b.c.y; p.z = r.get<int16_t>() * .01f + b.z0; b.lo = vmin(b.lo, p); b.hi = vmax(b.hi, p); } }
    }
    // how pale each flat roof is: medians of the state's orthophoto of 2022, made by tools/cook_rooftone.py
    r = Reader(); if (readAny("rooftone", r.d)) { std::map<int, size_t> at; for (size_t k = 0; k < w.bld.size(); k++) at.emplace(w.bld[k].bin, k); int k = r.get<int>(); while (k-- > 0) { int bin = r.get<int>(), i = r.get<uint16_t>(); uint8_t t[3]; for (uint8_t& c : t) c = r.get<uint8_t>(); auto q = at.find(bin); if (q != at.end() && size_t(i) < w.bld[q->second].surf.size()) memcpy(w.bld[q->second].surf[size_t(i)].tone, t, 3); } }
    r = Reader(); if (!readWorld("ground", r.d)) return false;
    n = r.get<int>();
    for (int k = 0; k < n; k++) { std::string name = r.str(); int t = r.get<int>(); auto& v = w.ground[name]; v.clear(); r.many(v, t); }
    n = r.get<int>(); for (int k = 0; k < n; k++) { float q[8]; for (float& f : q) f = r.get<float>(); w.curbFaces.push_back({q[0], q[1], q[2]}); w.curbFaces.push_back({q[4], q[5], q[6]}); w.curbFaces.push_back({q[4], q[5], q[7]}); w.curbFaces.push_back({q[0], q[1], q[3]}); }
    w.feat = Json::parse(readText(assetPath("assets/world/features.json")));
    auto& T = w.feat["trees"]; for (size_t k = 0; k < T.size(); k++) { auto& t = T[k]; bool twin = false; for (auto& o : w.trees) twin |= std::fabs(o.p.x - t[0].f()) < .9f && std::fabs(o.p.y - t[1].f()) < .9f; if (twin) continue;      // the registers list some trees twice
        w.trees.push_back({{t[0].f(), t[1].f(), t[4].f()}, t[2].f() * .0254f, t[3].s}); }
    correctTrees(w.trees);
    if (float x, y, by; const char* e = getenv("NUDGE")) if (sscanf(e, "tree:%f,%f,%f", &x, &y, &by) == 3) { Tree* t = nullptr; for (auto& q : w.trees) if (!t || length(vec2{q.p.x - x, q.p.y - y}) < length(vec2{t->p.x - x, t->p.y - y})) t = &q; if (t) fprintf(stderr, "nudge: the %s at %.1f, %.1f stands %.1f m farther east\n", t->species.c_str(), t->p.x, t->p.y, by), t->p.x += by; }
    auto& SR = w.feat["stairs"]; for (size_t k = 0; k < SR.size(); k++) { auto& q = SR[k]; World::StairR r; for (int i = 0; i < 4; i++) r.r[i] = q["r"][i].f(); r.d = q["d"].s[0]; for (int i = 0; i < 2; i++) { r.a[i] = q["a"][i].f(); r.b[i] = q["b"][i].f(); } w.stairR.push_back(r); }
    // the paving round John Jay Hall was drawn up to a metre too wide: bring its street edge, and the pavement below it, back to the walls
    for (auto& kv : w.ground) for (auto& t : kv.second) for (vec3* p : {&t.a, &t.b, &t.c}) { if (std::fabs(p->y + 262) < .03f && p->x > 53.9f && p->x < 117.95f) p->y = -260.6f; if (std::fabs(p->x - 117.9f) < .03f && p->y > -262.1f && p->y < -237) p->x = 117.1f; if (std::fabs(p->x - 117.9f) < .03f && std::fabs(p->y - 135) < .1f && p->z > 45) p->x = 117.0f; if (std::fabs(p->x + 54.7f) < .02f && p->y > 101.f && p->y < 122.45f && p->z < 46.5f) p->x = -54.80f; if (std::fabs(p->y - 8) < .01f && p->x > 72.85f && p->x < 102.05f && p->z > 45.2f && p->z < 46.2f) p->y = 7.55f; }      // (the floor of the chapel stood out ten centimetres before its north wall, with a face of brick; before that: the edge of the campus floor stood out of the set-back foot of Computer Science)
    riversideLoad(w); morningsideLoad(w); grantGround(w); sakuraGround(w); zebraGround(w);
    r = Reader(); if (!getenv("NOMEND") && readAny("mend", r.d)) { void mendLevel(World&, std::vector<SurfTri>&); std::vector<std::pair<std::string, size_t>> of; std::vector<SurfTri> all;      // patches where two cooks leave a gap (tools/street_corners.py)
        for (int n = r.get<int>(); n-- > 0;) { const std::string name = r.str(); const size_t k0 = all.size(); for (int k = r.get<int>(); k-- > 0;) { SurfTri q; for (vec3* p : {&q.a, &q.b, &q.c}) *p = r.get<vec3>(); all.push_back(q); } of.push_back({name, all.size() - k0}); }
        mendLevel(w, all); size_t k = 0; for (auto& o : of) { auto& g = w.ground[o.first]; g.insert(g.end(), all.begin() + long(k), all.begin() + long(k + o.second)); k += o.second; } }
    kerbJoins(w);
    if (const char* f = getenv("GROUNDDUMP")) if (FILE* o = fopen(f, "wb")) { for (auto& kv : w.ground) { fprintf(o, "%s %d\n", kv.first.c_str(), int(kv.second.size())); for (auto& t : kv.second) for (vec3 p : {t.a, t.b, t.c}) { const float v[3] = {p.x, p.y, p.z}; fwrite(v, 4, 3, o); } } fclose(o); }      // the finished ground of all cooks together, for tools/street_corners.py
    if (const char* f = getenv("CURBDUMP")) if (FILE* o = fopen(f, "wb")) { fwrite(w.curbFaces.data(), 12, w.curbFaces.size(), o); fclose(o); }
    w.buildGroundIndex(); riversideStairs(w); morningsideStairs(w);
    // Barnard's lawn, walks and forecourt, traced from the aerial (the street data only knows this block as a yard)
    barnardGround(w); lernerGround(w); revsonGround(w); apseCourtGround(w); { void groveGround(World&); groveGround(w); } { void oldQuadGround(World&); oldQuadGround(w); } muddGround(w); cepsrGround(w); wienGround(w); closeGround(w); unionGround(w); dodgeGymGround(w); northGround(w); driveGround(w); viaductGround(w); gardenGround(w); seminaryGround(w); benchGround(w); driveLevel(w); w.buildGroundIndex(); northGaps(w); { void forecourts(World&); forecourts(w); /* area_kerbjoins.cpp */ } lowKerbs(w); w.buildGroundIndex(); return true;
}
// To see how much of a cooked world a small change makes new (tools/cook_diff.py): NUDGE=tree:x,y,metres moves the tree next to that place (loadWorld), lamp:x,y sets one more lamp there, front:x,y,z,yaw lays a stone of a metre by sixty on a wall
void nudge(World& w) {
    const char* e = getenv("NUDGE"); float x, y, z, yaw; if (!e) return;
    if (sscanf(e, "lamp:%f,%f", &x, &y) == 2) { const vec3 p{x, y, w.groundZ(x, y)}; w.put("campus_lamp", p); w.lights.push_back({p + vec3{0, 0, 3.2f}, 14, {1, .76f, .5f}, 2200}); fprintf(stderr, "nudge: one lamp more at %.1f, %.1f\n", x, y); }
    if (sscanf(e, "front:%f,%f,%f,%f", &x, &y, &z, &yaw) == 4) { const float c = std::cos(yaw), s = std::sin(yaw); const vec3 o{x, y, z}, u{-s * .5f, c * .5f, 0}, v{0, 0, .3f}, n{c * .12f, s * .12f, 0}; const uint32_t b = uint32_t(w.st.v.size()); int k = 0; for (vec2 q : {vec2{-1, -1}, vec2{1, -1}, vec2{1, 1}, vec2{-1, 1}}) { Vtx t{}; t.p = o + u * q.x + v * q.y + n; t.n = packN({c, s, 0}); t.u = q.x * .5f; t.v = q.y * .3f; t.c[0] = 210; t.c[1] = 206; t.c[2] = 198; t.mat = M_LIMESTONE; w.st.v.push_back(t); k++; } for (uint32_t q : {0u, 1u, 2u, 0u, 2u, 3u}) w.st.i.push_back(b + q); fprintf(stderr, "nudge: a stone on the wall at %.1f, %.1f, %.1f\n", x, y, z); }
}
static const float GX0 = -760, GY0 = -1320, GS = 6; static const int GW = 260, GH = 420;
void indexGround(World& w) {      // which triangles of the ground touch each square of 6 m
    auto& gIdx = w.gIdx; gIdx.assign(size_t(GW) * GH, {}); for (size_t k = 0; k < w.gAll.size(); k++) {
        const int id = int(k); const SurfTri t = w.gAll[k]; float x0 = std::min({t.a.x, t.b.x, t.c.x}), x1 = std::max({t.a.x, t.b.x, t.c.x}), y0 = std::min({t.a.y, t.b.y, t.c.y}), y1 = std::max({t.a.y, t.b.y, t.c.y});
        for (int j = std::max(0, int((y0 - GY0) / GS)); j <= std::min(GH - 1, int((y1 - GY0) / GS)); j++) for (int i = std::max(0, int((x0 - GX0) / GS)); i <= std::min(GW - 1, int((x1 - GX0) / GS)); i++) gIdx[size_t(j) * GW + i].push_back(id);
    }
}
const std::vector<std::string>& World::leafy() { static const std::vector<std::string> k{"bedsoil" /* where nobody walks, on the whole map: people.cpp */, "blackmulch", "brick", "courtbrick", "hallbrick", "hex", "ivy", "lawn", "leafbed", "litter", "mulch", "paver", "plazabrick"}; return k; }
std::vector<SurfTri> World::laid(const std::string& k) const {      // leaves are only thought of round the campus
    if (auto it = ground.find(k); it != ground.end()) return it->second; std::vector<SurfTri> o; const auto it = gAll.kind.find(k); if (it == gAll.kind.end()) return o; const auto& [runs, own] = it->second; const bool all = k == "bedsoil";
    auto add = [&](const SurfTri& v) { if (all || (std::max({v.a.x, v.b.x, v.c.x}) > -190 && std::min({v.a.x, v.b.x, v.c.x}) < 214 && std::max({v.a.y, v.b.y, v.c.y}) > -330 && std::min({v.a.y, v.b.y, v.c.y}) < 330)) o.push_back(v); };
    for (size_t r = 0; r + 1 < runs.size(); r += 2) for (size_t j = runs[r]; j < runs[r + 1] && j < gAll.size(); j++) add(gAll[j]); for (auto& v : own) add(v); return o; }
void World::buildGroundIndex() { gAll = {}; for (auto& kv : ground) if (kv.first != "paint" && kv.first != "crosswalk") gAll.own.insert(gAll.own.end(), kv.second.begin(), kv.second.end()); indexGround(*this); }
bool groundUnder(const World& w, float x, float y, float most, float& best) {      // the laid ground alone, no higher than `most` (under a bridge); false where there is none
    int i = int((x - GX0) / GS), j = int((y - GY0) / GS); best = -1e9f; if (i < 0 || j < 0 || i >= GW || j >= GH) return false;
    for (int id : w.gIdx[size_t(j) * GW + i]) {
        const SurfTri t = w.gAll[size_t(id)]; vec2 p{x, y}, a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue;
        float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u < -1e-4f || v < -1e-4f || q < -1e-4f) continue; const float z = u * t.a.z + v * t.b.z + q * t.c.z; if (z <= most) best = std::max(best, z);
    }
    return best > -1e8f;
}
bool groundAt(const World& w, float x, float y, float& best) { return groundUnder(w, x, y, 1e9f, best); }
float World::groundZ(float x, float y) const {
    int i = int((x - GX0) / GS), j = int((y - GY0) / GS); float best = -1e9f; if (i < 0 || j < 0 || i >= GW || j >= GH) return terrain.at(x, y);
    for (int id : gIdx[size_t(j) * GW + i]) {
        const SurfTri t = gAll[size_t(id)]; vec2 p{x, y}, a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue;
        float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u < -1e-4f || v < -1e-4f || q < -1e-4f) continue; best = std::max(best, u * t.a.z + v * t.b.z + q * t.c.z);
    }
    for (auto& s : stairR) if (x >= s.r[0] && x <= s.r[2] && y >= s.r[1] && y <= s.r[3]) { float u = (x - s.r[0]) / (s.r[2] - s.r[0]), v = (y - s.r[1]) / (s.r[3] - s.r[1]); bool ns = s.d == 'N' || s.d == 'S'; float along = s.d == 'N' ? v : s.d == 'S' ? 1 - v : s.d == 'E' ? u : 1 - u, across = ns ? u : v; best = std::max(best, mixf(mixf(s.a[0], s.a[1], across), mixf(s.b[0], s.b[1], across), along)); }
    return best > -1e8f ? best : terrain.at(x, y);
}
bool overDeck(float x, float y) { return (x > 120.3f && x < 148.5f && y > -71.2f && y < -13.2f) || (x > -427.6f && x < -402.4f && y > 881.f && y < 1180); }      // Revson's deck; the viaduct of Riverside Drive
float World::streetZ(float x, float y) const {
    if (!overDeck(x, y)) return groundZ(x, y); int i = int((x - GX0) / GS), j = int((y - GY0) / GS); float best = 1e9f; for (int id : gIdx[size_t(j) * GW + i]) { const SurfTri t = gAll[size_t(id)]; vec2 p{x, y}, a{t.a.x, t.a.y}, b{t.b.x, t.b.y}, c{t.c.x, t.c.y}; float A = cross(b - a, c - a); if (std::fabs(A) < 1e-9f) continue; float u = cross(b - p, c - p) / A, v = cross(c - p, a - p) / A, q = 1 - u - v; if (u < -1e-4f || v < -1e-4f || q < -1e-4f) continue; best = std::min(best, u * t.a.z + v * t.b.z + q * t.c.z); } return best < 1e8f ? best : terrain.at(x, y);
}
static Mat matByName(const std::string& s) { return s == "limestone" ? M_JURA : s == "granite" ? M_GRANITE : s == "brick" ? M_BRICK_HALL : s == "pinkgranite" ? M_PINKGRANITE : s == "concrete" ? M_CONCRETE : M_GRANITE; }
void stairFlight(MeshBuilder& b, float x0, float y0, float x1, float y1, char d, float a0, float a1, float b0, float b1, Mat m, float rise, const World* gw); void stepSlabs(World& w);      // src/stonework.cpp
static void capWall(MeshBuilder& b, const std::vector<vec2>& path, const std::function<float(vec2)>& zb, const std::function<float(vec2)>& zt, float t, float cap, Mat m, Mat mc = M_COUNT, Tint tc = {}) {
    if (mc == M_COUNT) { mc = m; tc = b.tint; } const Tint tm = b.tint; float run = 0; auto along = [&](float u0, float u1) { if (m == M_STONEWALL) { size_t k = b.v.size() - 4; b.v[k].u = b.v[k + 3].u = u0; b.v[k + 1].u = b.v[k + 2].u = u1; } };      // rubble runs on unbroken round the bends
    for (size_t k = 0; k + 1 < path.size(); k++) {
        vec2 p = path[k], q = path[k + 1]; float L = length(q - p); if (L < .05f) continue; vec2 d = (q - p) * (1 / L), s{-d.y, d.x}; int n = std::max(1, int(L / 3)); vec2 e = d * (t / 2);
        for (int i = 0; i < n; i++) {
            vec2 a = p + d * (L * i / n) - (i ? vec2{0, 0} : e), c = p + d * (L * (i + 1) / n) + (i == n - 1 ? e : vec2{0, 0}); float zb0 = zb(a), zb1 = zb(c), z0 = zt(a), z1 = zt(c); float h = t / 2 - .04f, H = t / 2;
            auto V = [&](vec2 o, float w, float z) { return vec3{o.x + s.x * w, o.y + s.y * w, z}; };
            const float u0 = run + dot(a - p, d), u1 = run + dot(c - p, d); b.quad(V(a, -h, zb0 - .4f), V(c, -h, zb1 - .4f), V(c, -h, z1 - cap), V(a, -h, z0 - cap), m); along(u0, u1); b.quad(V(c, h, zb1 - .4f), V(a, h, zb0 - .4f), V(a, h, z0 - cap), V(c, h, z1 - cap), m); along(7.3f - u1, 7.3f - u0);
            b.tint = tc;
            b.quad(V(a, -H, z0 - cap), V(c, -H, z1 - cap), V(c, -H, z1 - .015f), V(a, -H, z0 - .015f), mc); b.quad(V(c, H, z1 - cap), V(a, H, z0 - cap), V(a, H, z0 - .015f), V(c, H, z1 - .015f), mc);
            b.quad(V(a, -H, z0 - .015f), V(c, -H, z1 - .015f), V(c, -H + .015f, z1), V(a, -H + .015f, z0), mc); b.quad(V(c, H, z1 - .015f), V(a, H, z0 - .015f), V(a, H - .015f, z0), V(c, H - .015f, z1), mc);
            b.quad(V(a, -H + .015f, z0), V(c, -H + .015f, z1), V(c, H - .015f, z1), V(a, H - .015f, z0), mc); b.quad(V(c, -H, z1 - cap), V(a, -H, z0 - cap), V(a, H, z0 - cap), V(c, H, z1 - cap), mc); b.tint = tm;
            if (!i) b.quad(V(a, H, zb0 - .4f), V(a, -H, zb0 - .4f), V(a, -H, z0), V(a, H, z0), m); if (i == n - 1) b.quad(V(c, -H, zb1 - .4f), V(c, H, zb1 - .4f), V(c, H, z1), V(c, -H, z1), m);
        }
        run += L;
    }
}
// Dressed pale stone is laid with joints so fine that the footage does not show them beyond a few paces (dormitories, Kent, Butler, John Jay). Only the walls
// listed here have open dark ones. The lowest bit of the course phase tells the shader which (it moves the course by 4 mm at most).
void jointStyle(Mesh& m) {
    // The pale dressed granite was too light by a fifth in both films (Butler's terrace, Earl, the bridge plaza); round Low Plaza it was right and stays
    for (auto& v : m.v) if (v.mat == M_GRANITE_PALE && !(std::fabs(v.p.x) < 45 && v.p.y > -105 && v.p.y < -38)) for (int k = 0; k < 3; k++) v.c[k] = uint8_t(v.c[k] * .905f + .5f);
    static const struct { float x0, x1, y0, y1, z1; } open[] = {{-121, -112, -92, -15, 53} /* Dodge, Lewisohn to Broadway */, {4, 62, 150, 215, 62} /* Schapiro */};
    for (auto& v : m.v) if ((v.mat == M_LIMESTONE || v.mat == M_TERRACOTTA || v.mat == M_PALESTONE || v.mat == M_MARBLE) && v.ex[3] > 5) { bool o = false; for (auto& b : open) o |= v.p.x > b.x0 && v.p.x < b.x1 && v.p.y > b.y0 && v.p.y < b.y1 && v.p.z < b.z1; v.ex[1] = uint8_t((v.ex[1] & 254) | int(o)); }
}
// Copings and kerbs of granite are laid in long stones: note on every long narrow face which way it runs, so that the shader can joint it (slabAt in stone.glsl).
// The code is found for a whole face, not for each triangle: the two halves of a coping with mitred ends have other longest sides, and between corners with different codes the joints ran askew.
void longStones(Mesh& m) {
    size_t faces = 0; auto of = [&](size_t t, int c) -> Vtx& { return m.v[m.i[t * 3 + size_t(c)]]; }; std::vector<uint32_t> id; std::vector<std::pair<uint32_t, uint32_t>> ed;
    for (size_t t = 0, n = m.i.size() / 3; t < n;) {
        const int mat = of(t, 0).mat; if (mat != M_GRANITE && mat != M_PINKGRANITE && mat != M_GRANITE_PALE) { t++; continue; }
        id.assign({m.i[t * 3], m.i[t * 3 + 1], m.i[t * 3 + 2]}); size_t e = t + 1; auto has = [&](uint32_t v) { return std::find(id.begin(), id.end(), v) != id.end(); }; const uint32_t nrm = of(t, 0).n;
        for (; e < n && e - t < 64; e++) { bool share = false, flat = true; for (int c = 0; c < 3; c++) { share |= has(m.i[e * 3 + size_t(c)]); flat &= of(e, c).n == nrm && of(e, c).mat == mat; } if (!share || !flat) break; for (int c = 0; c < 3; c++) if (!has(m.i[e * 3 + size_t(c)])) id.push_back(m.i[e * 3 + size_t(c)]); }
        bool free = true; for (uint32_t v : id) { const Vtx& q = m.v[v]; free &= !q.ex[3] && q.ex[2] >= 2 && q.ex[1] != 255; }      // 255: the model draws its own joints
        if (free) {
            ed.clear(); for (size_t k = t; k < e; k++) for (int c = 0; c < 3; c++) { const uint32_t a = m.i[k * 3 + size_t(c)], b = m.i[k * 3 + size_t((c + 1) % 3)]; auto r = std::find(ed.begin(), ed.end(), std::make_pair(b, a)); if (r != ed.end()) { *r = ed.back(); ed.pop_back(); } else ed.push_back({a, b}); }      // the outline
            int code = 0; if (std::fabs(unpackN(nrm).z) > .72f) {
                vec2 d{1, 0}; float best = 0; for (auto& q : ed) { const vec3 w = m.v[q.second].p - m.v[q.first].p; const float l = std::hypot(w.x, w.y); if (l > best) best = l, d = {w.x / l, w.y / l}; }
                float a0 = 1e9f, a1 = -1e9f, b0 = 1e9f, b1 = -1e9f; for (uint32_t v : id) { const vec3& p = m.v[v].p; const float a = p.x * d.x + p.y * d.y, b = -p.x * d.y + p.y * d.x; a0 = std::min(a0, a); a1 = std::max(a1, a); b0 = std::min(b0, b); b1 = std::max(b1, b); }
                const float L = a1 - a0, s = b1 - b0; if (L > s * 2.2f && (L > 1.6f || s < .23f)) { const float a = std::fmod(std::atan2(d.y, d.x) + PI * 2.25f, PI); code = 1 + int(a / PI * 253 + .5f); }
            } else { float L = 0, h = 0; for (auto& q : ed) { const vec3 w = m.v[q.second].p - m.v[q.first].p; L = std::max(L, std::hypot(w.x, w.y)); h = std::max(h, std::fabs(w.z)); } if (h < 1.35f && (L > 1.6f || (h < .3f && L > .4f))) code = 128; }
            if (code) { faces++; for (uint32_t v : id) m.v[v].ex[1] = uint8_t(code); }
        }
        t = e;
    }
    fprintf(stderr, "long stones: %zu faces\n", faces);
}
// Riverside Park: everything between Riverside Drive's western sidewalk and the river, plus the green around Grant's Tomb
static Mat parkland(float x, float y) {
    static const float E[14][2] = {{-700, -324}, {-600, -330}, {-500, -342}, {-400, -355}, {-300, -361}, {-200, -362}, {-100, -342}, {200, -341}, {300, -373}, {400, -418}, {500, -430}, {600, -443}, {640, -446}, {900, -450}};
    float e = E[0][1]; for (int k = 1; k < 14; k++) if (y > E[k - 1][0]) e = mixf(E[k - 1][1], E[k][1], clampf((y - E[k - 1][0]) / (E[k][0] - E[k - 1][0]), 0, 1)); if (x < -518 && x > -546) return M_ASPHALT;      // Henry Hudson Parkway
    if (x < e) return M_LAWN; if (y > 300 && x > e + 3.5f && x < e + 14.5f) return M_ASPHALT; if (y > 350 && x < -334 && x > e + 18 && (std::fabs(y - 459) > 48 || std::fabs(x + 370) > 26)) return M_LAWN; return M_SIDEWALK;      // yards go on with the flags of the pavement (tools/paving.py)
}
// openings cut through the pavement for the subway stairs (centre, axes, half-open model-space rectangle)
struct Hole { vec2 c, ax, ay; float x0 = -.88f, x1 = .88f, y0 = -2.65f, y1 = 2.53f; };
static std::vector<std::vector<vec3>> cutHole(const Hole& h, std::vector<vec3> t, bool& hit) {
    std::vector<std::vector<vec3>> out; const vec2 n[4] = {h.ax * -1.f, h.ax, h.ay * -1.f, h.ay}; const float d[4] = {-h.x0, h.x1, -h.y0, h.y1}; hit = false;
    auto side = [&](vec3 p, int k) { return (p.x - h.c.x) * n[k].x + (p.y - h.c.y) * n[k].y - d[k]; }; for (int k = 0; k < 4; k++) { bool all = true; for (auto& p : t) all = all && side(p, k) >= 0; if (all) return out; }
    for (int k = 0; k < 4 && t.size() > 2; k++) { std::vector<vec3> a, b; for (size_t i = 0; i < t.size(); i++) { vec3 p = t[i], q = t[(i + 1) % t.size()]; float s = side(p, k), e = side(q, k); (s >= 0 ? a : b).push_back(p); if ((s >= 0) != (e >= 0)) { vec3 m = p + (q - p) * (s / (s - e)); a.push_back(m); b.push_back(m); } } if (a.size() > 2) out.push_back(a); t = b; }
    hit = true; return out;
}
static std::vector<Hole> gHoles;
static void subwayHoles(World& w) {
    // Broadway's 1 train: each pair of stairs starts at its outer ends and descends towards the other
    gHoles.clear(); if (w.proto("subway_entrance") < 0) return; auto& S = w.feat["street"]; std::vector<vec2> q; for (size_t k = 0; k < S.size(); k++) if (S[k][0].s == "subway") q.push_back({S[k][1].f(), S[k][2].f()});
    // the map marks the open end of a stair; the middle of each railing was measured in the aerial and at 2204 and 2218 s
    static const vec2 AT[] = {{-123.85f, -80.8f}, {-123.85f, -67.f}, {-158.4f, -80.75f}, {-158.4f, -67.1f}, {-124.35f, -156.7f}}; for (auto& p : q) for (vec2 a : AT) if (std::fabs(p.x - a.x) < 2 && std::fabs(p.y - a.y) < 5) { p = a; break; }
    for (auto& p : q) { float yaw = p.y < -150 && p.y > -160 && p.x < -120 ? PI : 0; for (auto& o : q) if (&o != &p && std::fabs(o.x - p.x) < 4 && std::fabs(o.y - p.y) < 45) yaw = o.y > p.y ? 0 : PI; if (length(p) > w.cityRadius + 300) continue; float z = w.groundZ(p.x, p.y); const bool out = p.y < -150 && p.y > -160 && p.x < -120; /* the stair by 115th Street: a way out only, under red globes */ w.put(p.y < -400 && w.proto("subway_110") >= 0 ? "subway_110" : out && w.proto("subway_115") >= 0 ? "subway_115" : "subway_entrance", {p.x, p.y, z}, yaw, 0, 0, {}, 1, -1, 116 /* light in the shaft: gbuffer.frag */); { bool far = false; for (auto& o : q) far = far || (&o != &p && std::fabs(o.x - p.x) < 4 && p.y - o.y > 0 && p.y - o.y < 45); w.put(far ? "sub_poster" : "sub_screen", {p.x, p.y, z}, yaw); } for (float e : {-.99f, .99f}) w.lights.push_back({{p.x + e * std::cos(yaw) + 2.64f * std::sin(yaw), p.y + e * std::sin(yaw) - 2.64f * std::cos(yaw), z + 3.34f}, 9, out ? vec3{1.f, .62f, .46f} : vec3{.55f, 1.f, .62f}, 260}); w.lights.push_back({{p.x, p.y, z - 1.5f}, 5, {1.f, .84f, .58f}, 260}); gHoles.push_back({p, {std::cos(yaw), std::sin(yaw)}, {-std::sin(yaw), std::cos(yaw)}}); }
}
// Halls whose Broadway wall comes straight down to the pavement: the survey carries the campus terrace a little past them, so
// that strip is cut out and paved at the level of the sidewalk beside it. (x of the sidewalk edge, x inside the wall, y0, y1)
static void streetFoot(World& w) {
    static const float F[][4] = {{-118.90f, -116.40f, 17.85f, 63.30f} /* Mathematics */, {-118.90f, -116.40f, 63.30f, 133.90f} /* the wall north of it, Havemeyer, Chandler */};
    for (auto& f : F) {
        std::vector<vec2> e; for (auto& t : w.ground["sidewalk"]) for (vec3 p : {t.a, t.b, t.c}) if (std::fabs(p.x - f[0]) < .03f) e.push_back({p.y, p.z}); if (e.size() < 2) continue; std::sort(e.begin(), e.end(), [](vec2 a, vec2 b) { return a.x < b.x; });
        auto zAt = [&](float y) { size_t k = 1; while (k + 1 < e.size() && e[k].x < y) k++; float d = e[k].x - e[k - 1].x; return d < 1e-3f ? e[k].y : mixf(e[k - 1].y, e[k].y, clampf((y - e[k - 1].x) / d, 0, 1)); };
        Hole h{{(f[0] + f[1]) / 2, (f[2] + f[3]) / 2}, {1, 0}, {0, 1}, (f[0] - f[1]) / 2, (f[1] - f[0]) / 2, (f[2] - f[3]) / 2, (f[3] - f[2]) / 2};
        for (auto& kv : w.ground) { std::vector<SurfTri> o; for (auto& t : kv.second) { bool hit = false; if (std::fabs(t.a.x - h.c.x) > 40 || std::fabs(t.a.y - h.c.y) > 60 || t.a.z < 44) { o.push_back(t); continue; } auto r = cutHole(h, {t.a, t.b, t.c}, hit); if (!hit) { o.push_back(t); continue; } for (auto& p : r) for (size_t i = 1; i + 1 < p.size(); i++) if (length(cross(p[i] - p[0], p[i + 1] - p[0])) > 1e-4f) { SurfTri q = t; q.a = p[0]; q.b = p[i]; q.c = p[i + 1]; o.push_back(q); } } kv.second.swap(o); }
        auto& S = w.ground["sidewalk"]; int n = int((f[3] - f[2]) / 4) + 1; for (int k = 0; k < n; k++) { float a = mixf(f[2], f[3], float(k) / n), b = mixf(f[2], f[3], float(k + 1) / n); vec3 A{f[0], a, zAt(a)}, B{f[1], a, zAt(a) + .02f}, C{f[1], b, zAt(b) + .02f}, D{f[0], b, zAt(b)}; S.push_back({A, B, C}); S.push_back({A, C, D}); }
    }
    w.buildGroundIndex();
}
void groundPatches(World& w);                // area_patches.cpp
void softEdges(World& w);                    // rounded corners and wandering lines between lawn, beds and earth (soft_edges.cpp)
void edgingGround(World& w);                 // strips, kerbs and borders between the surfaces (area_edging.cpp)
void buildGround(World& w) {
    streetFoot(w); groundPatches(w); subwayHoles(w); if (!gHoles.empty()) for (auto& kv : w.ground) { std::vector<SurfTri> o; o.reserve(kv.second.size()); for (auto& t : kv.second) { bool done = false; for (auto& h : gHoles) { if (std::fabs(t.a.x - h.c.x) > 60 || std::fabs(t.a.y - h.c.y) > 60) continue; bool hit; auto r = cutHole(h, {t.a, t.b, t.c}, hit); if (!hit) continue; for (auto& p : r) for (size_t i = 1; i + 1 < p.size(); i++) { SurfTri s = t; s.a = p[0]; s.b = p[i]; s.c = p[i + 1]; if (length(cross(s.b - s.a, s.c - s.a)) > 1e-4f) o.push_back(s); } done = true; break; } if (!done) o.push_back(t); } kv.second.swap(o); }
    edgingGround(w); softEdges(w); MeshBuilder& b = w.st; b.frame({0, 0, 0});
    static const std::map<std::string, Mat> SM = {{"road", M_ASPHALT}, {"sidewalk", M_SIDEWALK}, {"curb", M_GRANITE}, {"brick", M_HERRINGBONE}, {"hex", M_HEX}, {"granite", M_GRANITE}, {"limestone", M_JURA}, {"pinkgranite", M_PINKGRANITE}, {"lawn", M_LAWN}, {"ivy", M_IVY}, {"mulch", M_MULCH}, {"gravel", M_GRAVEL},
        {"concrete", M_SLAB}, {"playcourt", M_ASPHALT}, {"courtslab", M_SLAB}, {"bedsoil", M_LITTER}, {"greywalk", M_AGGREGATE}, {"pupinpav", M_DECKBRICK}, {"deckew", M_ASPHBLOCK}, {"platex", M_ASPHBLOCK}, {"platey", M_ASPHBLOCK}, {"bluestone", M_PAVER}, {"flagstone", M_ASPHALT}, {"blacktop", M_ASPHALT}, {"panel", M_SLAB}, {"palewalk", M_SLAB}, {"plaza", M_ASPHBLOCK}, {"parkgrass", M_LAWN}, {"parkpath", M_HEX}, {"hexpale", M_HEXPALE}, {"water", M_WATER}, {"yard", M_SIDEWALK}, {"median", M_IVY}, {"crosswalk", M_ROADPAINT}, {"paint", M_ROADPAINT}, {"courtbrick", M_DECKBRICK}, {"palestone", M_JURA}, {"deckbrick", M_DECKBRICK}, {"bandx", M_DECKBRICK}, {"bandy", M_DECKBRICK}, {"bandr", M_DECKBRICK}, {"sett", M_SETT}, {"tanpaver", M_TANPAVER}, {"terracebrick", M_PAVER}, {"aggregate", M_AGGREGATE}, {"plazabrick", M_PLAZABRICK}, {"leafbed", M_LEAFBED}, {"litter", M_LITTER}, {"closedrive", M_ASPHALT}, {"lanebrick", M_DECKBRICK}, {"rosebrick", M_DECKBRICK}, {"hallbrick", M_HERRINGBONE}, {"blackmulch", M_LITTER}, {"courtpav", M_PAVER}};
    std::unordered_map<uint64_t, std::pair<int, std::pair<vec3, vec3>>> edge; std::vector<std::array<vec3, 4>> step, sunk, tall; std::unordered_set<uint64_t> earth; /* edges of soil and mulch: their steps show soil, no stone */      // step: an edge two surfaces share in plan but not in height, the upper one first
    auto kv3 = [](vec3 p) { return (uint64_t(int(std::lround(p.x * 200)) + 400000) * 73856093u) ^ (uint64_t(int(std::lround(p.y * 200)) + 600000) * 19349663ull << 11); };
    size_t turned = 0; for (auto& kv : w.ground) {
        if (kv.first.compare(0, 3, "rp_") == 0 || kv.first == "edging" || kv.first == "edgeband") continue;      // drawn by area_riverside.cpp and area_edging.cpp
        auto it = SM.find(kv.first); Mat m = it == SM.end() ? M_SLAB : it->second; bool paint = kv.first == "paint" || kv.first == "crosswalk" || kv.first == "median" /* the double yellow lines */; float lift = paint ? .012f : 0; b.tint = kv.first == "concrete" ? Tint{197, 195, 191} : kv.first == "rampslab" ? Tint{224, 250, 255} : kv.first == "courtslab" ? Tint{187, 191, 192} : kv.first == "bedsoil" ? Tint{132, 120, 110} : kv.first == "greywalk" ? Tint{191, 192, 191} : kv.first == "hexpale" ? Tint{202, 200, 204} : kv.first == "panel" ? Tint{228, 241, 233} : kv.first == "palewalk" ? Tint{240, 238, 230} : kv.first == "playcourt" ? Tint{112, 150, 112} : kv.first == "plaza" ? Tint{} : kv.first == "sett" ? Tint{190, 200, 212} : kv.first == "flagstone" ? Tint{76, 92, 108} : kv.first == "blacktop" ? Tint{138, 146, 153} : kv.first == "closedrive" ? Tint{214, 214, 214} : kv.first == "deckbrick" ? Tint{197, 174, 173} /* Revson: a deep red, not orange (sept 744, 780, 796) */ : kv.first == "lanebrick" ? Tint{176, 206, 182} : kv.first == "rosebrick" ? Tint{255, 190, 146} : kv.first == "hallbrick" ? Tint{224, 253, 242} : kv.first == "blackmulch" ? Tint{84, 78, 74} : kv.first == "terracebrick" ? Tint{246, 230, 190} : kv.first == "courtpav" ? Tint{204, 188, 172} : kv.first == "gravel" ? Tint{122, 113, 98} : kv.first == "palestone" ? Tint{172, 172, 172} : kv.first == "limestone" ? Tint{206, 208, 210} : kv.first == "chapelwalk" ? Tint{212, 204, 180} : kv.first == "parkgrass" ? Tint{235, 235, 225} : kv.first == "curb" ? Tint{182, 176, 159} : Tint{};
        const bool kerbed = kv.first == "road" || kv.first == "curb" || kv.first == "sidewalk" || kv.first == "yard" || kv.first == "parkgrass" || kv.first == "parkpath" || kv.first == "hexpale";      // their faces are cooked
        std::unordered_map<uint64_t, uint32_t> weld; Mat m0 = m; if (kv.first == "ivy") b.tint = {146, 142, 146}; const int band = kv.first == "bandx" ? 1 : kv.first == "bandy" || kv.first == "pupinpav" ? 2 : kv.first == "bandr" ? 3 : kv.first == "deckew" || kv.first == "courtbrick" ? 1 : kv.first == "platex" ? 2 : kv.first == "platey" ? 3 : 0 /* the boarded plaza: deckAt() in shaders/deck.glsl */; if (band && m0 == M_DECKBRICK) b.tint = {206, 198, 178}; /* the bands of the north courts: a warm red, not purple (kid 1128, feb21 672) */ if (kv.first == "pupinpav") b.tint = {142, 150, 166}; if (kv.first == "courtbrick") b.tint = {230, 247, 228}; /* one even dark red with tight joints (tour 826, feb21 834) */ const Tint t0 = b.tint; bool med = kv.first == "median";
        const bool bank = kv.first == "leafbed" || kv.first == "lawn"; const size_t bed0 = b.i.size(); for (auto& t : kv.second) {
            if (bank && (closeRock(t, true) || (kv.first == "leafbed" && leafSlope(t)))) continue; if (m0 == M_GRANITE && builtSteps((t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3)) continue; m = m0; b.tint = t0; if (kv.first == "leafbed" && std::fabs(t.a.x) < 62 && t.a.y > -48 && t.a.y < 12) b.tint = {195, 194, 187}; /* round Low the ground between the leaves is no paler than they are (tour 304) */ if (m0 == M_MULCH && std::fabs(t.a.x) < 60 && std::fabs(t.a.y) < 46) { const float cx = (t.a.x + t.b.x + t.c.x) / 3, cy = (t.a.y + t.b.y + t.c.y) / 3; for (auto& q : w.trees) if (q.dbh > .5f && std::hypot(q.p.x - cx, q.p.y - cy) < .55f + 1.55f * q.dbh) { m = M_SOIL; b.tint = {206, 200, 198}; break; } } /* round the old planes lies trodden grey earth, not orange bark (tour 348) */ if (m0 == M_AGGREGATE && t.a.y > 30 && kv.first == "greywalk") b.tint = {201, 188, 170}; /* the ring walk by Mathematics is warm tan (1424) */ if (m0 == M_AGGREGATE && t.a.y > -46 && kv.first == "aggregate") b.tint = {255, 255, 246}; /* browner by the chapel than on Low Plaza (884) */ if (kv.first == "greywalk" && t.a.x < -86.9f && t.b.x < -86.9f && t.c.x < -86.9f) { m = M_JURA; b.tint = {150, 148, 147}; } /* under the bins before Mathematics lie plain grey slabs, not washed gravel (sept 1434) */ if (m0 == M_GRANITE && kv.first == "curb" && parkKerb(t.a.x, t.a.y)) b.tint = {134, 120, 110}; if (kv.first == "yard") { float cx = (t.a.x + t.b.x + t.c.x) / 3, cy = (t.a.y + t.b.y + t.c.y) / 3; if (cx < -601) continue; m = parkland(cx, cy); if (m == M_LAWN) b.tint = {235, 235, 225}; else if (m == M_ASPHALT) b.tint = {}; } if (m0 == M_IVY) { const float cx = (t.a.x + t.b.x + t.c.x) / 3, cy = (t.a.y + t.b.y + t.c.y) / 3; if (walkCherries() && std::fabs(cy + 104.75f) < 10.6f && std::fabs(cx) > 46 && std::fabs(cx) < 114) { m = M_MULCH; b.tint = {110, 95, 82}; } /* old dark bark under the cherries and between the periwinkle: photograph of 16 April 2026 */ else if (coverKind(cx, cy) >= 0) { m = M_LITTER; b.tint = {206, 186, 164}; } else if (bareBed(cx, cy)) { m = M_LITTER; b.tint = {128, 116, 106}; } } if (m0 == M_MULCH) { const float cx = (t.a.x + t.b.x + t.c.x) / 3, cy = (t.a.y + t.b.y + t.c.y) / 3; if (cx > -38 && cx < -16 && cy > 132 && cy < 150) { m = M_SOIL; b.tint = {122, 108, 96}; } /* brown garden soil before Schapiro (530) */ else if (std::fabs(cx) < 122 && cy > -270 && cy < 200) b.tint = {216, 172, 143}; /* bark chips, red-brown in the sun and not grey-white (sept 1484: 216, 172, 138) */ } if (med) { m = M_ROADPAINT; b.tint = {250, 196, 60}; }
            if (kv.first == "courtslab" && t.a.y < 0) b.tint = {118, 120, 122};      // the field at the corner of Dodge: the grey of the strips round it, seven tenths as light (film and aerial 2024); the courts before Uris are lighter
            if (kv.first == "flagstone" && t.a.y < 78 && !(t.a.x > 140 && t.a.x < 170)) { if (t.a.x > 75) { m = M_GRAVEL; b.tint = {132, 134, 142}; } else b.tint = {138, 146, 153}; } else if (kv.first == "flagstone" && t.a.y < 78) b.tint = {104, 114, 124};      // stone dust under the tables of the Van Amringe court (autumn film 356), blacktop behind Havemeyer's bay
            const float bx = (t.a.x + t.b.x + t.c.x) / 3; const uint8_t bond = uint8_t(m0 != M_DECKBRICK ? band : band == 1 && bx > -34.f && bx < -29.1f ? 5 : band == 3 && bx < 0 ? 4 : band);      // how the bricks of the north plaza's bands lie (shaders/paving.glsl)
            uint32_t id[3]; vec3 q[3] = {t.a, t.b, t.c}; vec3 n = cross(t.b - t.a, t.c - t.a); if (std::fabs(n.z) < 2e-5f && std::max({t.a.z, t.b.z, t.c.z}) - std::min({t.a.z, t.b.z, t.c.z}) < .5f && kerbed) n = {0, 0, 1}; else n = normalize(n); /* a triangle without breadth closes a hairline (tools/street_corners.py) */ const bool under = n.z < 0; if (under) { n = -n; turned++; }      // folded over where heights were fitted: it lay on its face, was not drawn, and one looked through the pavement
            float up = lift; if (paint) { const vec3 c = (t.a + t.b + t.c) * (1.f / 3); float g; if (!groundAt(w, c.x, c.y, g) || g < c.z - .10f) up = 0; }      // paint that was cut out of the asphalt lies flush with it: one looked through the crack under a raised line
            for (int k = 0; k < 3; k++) { q[k].z += up; uint64_t key = kv3(q[k]) * 31 + uint64_t(int(q[k].z * 100) + 100000); auto f = weld.find(key); if (f != weld.end() && dot(unpackN(b.v[f->second].n), n) > .97f) id[k] = f->second; else { id[k] = b.vert(q[k], n, q[k].x, q[k].y, m); if (bond) b.v[id[k]].ex[1] = bond; weld[key] = id[k]; } }
            b.i.insert(b.i.end(), {id[0], id[under ? 2 : 1], id[under ? 1 : 2]});
            if (!paint && q[0].x > -135 && q[0].x < 235 && q[0].y > -275 && q[0].y < 215) for (int k = 0; k < 3; k++) { vec3 A = q[k], B = q[(k + 1) % 3]; uint64_t a = kv3(A), c = kv3(B); const uint64_t ek = a < c ? a * 1000003u + c : c * 1000003u + a; auto& e = edge[ek]; const bool soil = m == M_SOIL || m == M_MULCH, both = soil && earth.count(ek); if (soil) earth.insert(ek); if (e.first == 1) { vec3 P = e.second.first, Q = e.second.second; if (length(vec2{P.x - A.x, P.y - A.y}) > .02f) std::swap(P, Q); float da = A.z - P.z, db = B.z - Q.z; if (std::max(da, db) >= 1.2f && std::min(da, db) > -.01f) tall.push_back({A, B, P, Q}); else if (std::min(da, db) <= -1.2f && std::max(da, db) < .01f) tall.push_back({Q, P, B, A}); else if (kerbed && std::max(std::fabs(da), std::fabs(db)) < .22f) {} else if (std::max(da, db) > .035f && std::max(da, db) < 1.2f && std::min(da, db) > -.01f) (both ? sunk : step).push_back({A, B, P, Q}); else if (std::min(da, db) < -.035f && std::min(da, db) > -1.2f && std::max(da, db) < .01f) (both ? sunk : step).push_back({Q, P, B, A}); } e.first++; e.second = {A, B}; }
        }
        if (kv.first == "curb") kerbBed(bed0, b.i.size());
    }
    b.tint = {}; if (turned) fprintf(stderr, "ground: %zu triangles lay on their face and were turned over\n", turned);
    { void groundRims(World&, MeshBuilder&); groundRims(w, b); }
    { void streetKerbs(World&, MeshBuilder&); streetKerbs(w, b); }      // kerbstones.cpp
    for (const bool own : {false, true}) for (auto& q : own ? sunk : step) { b.tint = own ? Tint{122, 108, 96} : Tint{235, 232, 226}; vec2 d = normalize(vec2{q[1].x - q[0].x, q[1].y - q[0].y}); vec3 in{-d.y * .009f, d.x * .009f, 0}, dn{0, 0, -.10f}; b.quad(q[2] + in + dn, q[3] + in + dn, q[1] + in, q[0] + in, own ? M_SOIL : M_GRANITE); }
    // where the drop is higher there is nearly always a wall; behind it, or where it stops short, this face keeps the sky out. It leans, so that it lies in the plane of no wall
    for (auto& q : tall) { vec2 d = normalize(vec2{q[1].x - q[0].x, q[1].y - q[0].y}); { const float x = (q[0].x + q[1].x) / 2, y = (q[0].y + q[1].y) / 2; if (x > -55.4f && x < -54.2f && y > 98.7f && y < 123.f) continue; if (q[0].z > 45 && x > 30.35f && x < 118.6f && y > 197.8f && y < 199.2f) continue; /* they stood before the recessed windows and the door of Mudd on 120th Street */ }      /* cellar windows of Havemeyer's wing: its own wall goes down there */ { const float x = (q[0].x + q[1].x) / 2, y = (q[0].y + q[1].y) / 2; if (q[0].z > 45 && x > 72.2f && x < 102.f && y > 95 && y < (x < 78.6f ? 126.7f : 134.f)) continue; } /* the yard behind Schermerhorn has walls of its own: area_grove.cpp */ if (overDeck((q[0].x + q[1].x) / 2, (q[0].y + q[1].y) / 2) || std::max(q[0].z - q[2].z, q[1].z - q[3].z) > 14) continue; vec3 in{-d.y * .03f, d.x * .03f, -.004f}, dn{-d.y * .004f, d.x * .004f, -.05f}; const size_t v0 = b.v.size(); b.quad(q[2] + dn, q[3] + dn, q[1] + in, q[0] + in, M_GRANITE); for (size_t v = v0; v < b.v.size(); v++) b.v[v].ex[3] = 60; }
    // terrace skirts: any campus paving edge standing above what lies just outside it becomes a stone face
    b.tint = {235, 232, 226};
    struct Lone { vec3 first, second; uint64_t key; }; std::vector<Lone> lone; for (auto& e : edge) if (e.second.first == 1) lone.push_back({e.second.second.first, e.second.second.second, e.first});
    std::sort(lone.begin(), lone.end(), [](const Lone& p, const Lone& q) { const float a[6] = {p.first.x, p.first.y, p.first.z, p.second.x, p.second.y, p.second.z}, b[6] = {q.first.x, q.first.y, q.first.z, q.second.x, q.second.y, q.second.z}; return std::lexicographical_compare(a, a + 6, b, b + 6); });      // by place, not as the table has them
    for (auto& e : lone) {
        vec3 A = e.first, B = e.second; vec2 d = normalize(vec2{B.x - A.x, B.y - A.y}), o{d.y, -d.x}; float L = length(B - A); if (L < .01f) continue; int n = std::max(1, int(L / 2.5f));
        for (int i = 0; i < n; i++) {
            vec3 a = mix(A, B, float(i) / n), c = mix(A, B, float(i + 1) / n); float e0 = std::min(.03f, L * .2f); vec2 pa{a.x + o.x * .06f + d.x * e0, a.y + o.y * .06f + d.y * e0}, pc{c.x + o.x * .06f - d.x * e0, c.y + o.y * .06f - d.y * e0};
            float za = w.groundZ(pa.x, pa.y), zc = w.groundZ(pc.x, pc.y); if (a.x > -55.f && a.x < -48.9f && a.y > 99.1f && a.y < 122.4f && a.z < 47) continue;      /* the walls of the way to the fitness centre: area_dodgegym.cpp */ if (a.z > 45 && std::max(a.x, c.x) > 72.2f && a.x < 102.f && a.y > 95 && a.y < (a.x < 78.6f ? 126.7f : 134.f) && std::min(za, zc) < 40) continue; /* the yard behind Schermerhorn: area_grove.cpp */ if (a.z > 45 && a.x > 30.35f && a.x < 118.6f && a.y > 197.8f && a.y < 199.2f && c.y > 197.8f) continue; /* the street front of Mudd: b_muddhall.cpp */ if (a.z > 47.5f && std::min(za, zc) < 44 && a.x > 116.3f && a.x < 148.7f && a.y > -71.5f && a.y < -12.9f) continue; if (a.z > 47.5f && a.z - za > 2.5f && a.y > -14.6f && a.y < 52.5f && a.x > 148 && a.x < (a.y > 23 ? 226.5f : 204.f)) continue; if (a.z > 47.5f && a.x > 214.2f && a.x < 281.5f && a.y > -33 && a.y < 36) continue; if (a.z > 47.9f && a.x > 148.4f && a.x < 208.9f && a.y > -90.2f && a.y < -28.7f && (a.x > 208.4f || a.y < -67)) continue;      /* walls of their own: b_eastcampus.cpp, b_law.cpp */ if (a.z - za < .035f && c.z - zc < .035f) continue; za = std::min(za, a.z); zc = std::min(zc, c.z); if (a.z - za > 14 || (a.x < -54.2f && a.x > -55.2f && c.x < -54.2f && std::max(a.y, c.y) > 101.f && std::max(a.y, c.y) < 119.05f)) continue; { bool owned(int); if (a.z > 45.9f && a.z < 46.5f && a.z - za > 2 && a.x > 31 && a.x < 118.6f && a.y > 173.1f && a.y < 199.1f && c.x > 31 && c.y > 173.1f && owned(1084474)) continue; }      // Mudd's podium has walls of its own, and a doorway in them
            const vec3 in{-o.x * .009f, -o.y * .009f, 0};      // behind the edge by 9 mm: many a wall was built in just this plane and hides it, and the split faces of the kerbs run in and out by 6 (2 mm let pale triangles show through them)
            const bool bare = std::max(a.z - za, c.z - zc) < .3f && earth.count(e.key); b.tint = bare ? Tint{122, 108, 96} : Tint{235, 232, 226};
            b.quad(vec3{a.x, a.y, za - .06f} + in, vec3{c.x, c.y, zc - .06f} + in, c + in, a + in, bare ? M_SOIL : M_GRANITE); if (std::max(a.z - za, c.z - zc) > 1.3f) for (size_t q = b.v.size() - 4; q < b.v.size(); q++) b.v[q].ex[3] = 60;      // coursed when tall
        }
    }
    b.tint = {};
    pavingCovers(w); auto& S = w.feat["stairs"]; for (size_t k = 0; k < S.size(); k++) { auto& s = S[k]; auto& r = s["r"]; if (s.has("tint")) b.tint = {uint8_t(s["tint"][0].f()), uint8_t(s["tint"][1].f()), uint8_t(s["tint"][2].f())}; else b.tint = {}; stairFlight(b, r[0].f(), r[1].f(), r[2].f(), r[3].f(), s["d"].s[0], s["a"][0].f(), s["a"][1].f(), s["b"][0].f(), s["b"][1].f(), matByName(s["mat"].s), .152f, &w); b.tint = {}; }
    stepSlabs(w);
    auto path = [](const Json& p) { std::vector<vec2> r; for (size_t i = 0; i < p.size(); i++) r.push_back({p[i][0].f(), p[i][1].f()}); return r; };
    auto& W = w.feat["walls"]; for (size_t k = 0; k < W.size(); k++) { auto& s = W[k]; { bool owned(int); float x = s["p"][0][0].f(), y = s["p"][0][1].f(); if (y == -43 && std::fabs(x) < 17 && owned(1084472)) continue; } float h = s["h"].f(), t = s["t"].f(); if (h <= .125f && t <= .41f) continue; /* a kerb: area_edging.cpp */ auto zg = [&](vec2 p) { float z = -1e9f; for (float dx : {-.6f, 0.f, .6f}) for (float dy : {-.6f, 0.f, .6f}) z = std::max(z, w.groundZ(p.x + dx, p.y + dy)); return z; }; auto zl = [&](vec2 p) { float z = 1e9f; for (float dx : {-.6f, 0.f, .6f}) for (float dy : {-.6f, 0.f, .6f}) z = std::min(z, w.groundZ(p.x + dx, p.y + dy)); return p.x > 119 && p.x < 147.5f && p.y > -71.5f && p.y < -12.5f ? std::max(z, 48.f) : z; };
        capWall(b, path(s["p"]), zl, [&](vec2 p) { return zg(p) + h; }, t, s["cap"].f(.1f), matByName(s["mat"].s)); }
    // Riverside / Morningside Park perimeter walls: rough schist with a granite coping
    auto& P = w.feat["parkwalls"]; for (size_t k = 0; k < P.size(); k++) { bool owned(int); if (std::fabs(P[k][0][0].f() + 117.3f) < .1f && std::fabs(P[k][0][1].f() - 63.4f) < .1f && owned(1084468)) continue; auto zg = [&](vec2 p) { return w.groundZ(p.x, p.y); }; b.tint = {220, 220, 220}; capWall(b, path(P[k]), zg, [&](vec2 p) { return w.groundZ(p.x, p.y) + 1.05f; }, .5f, .14f, M_STONEWALL, M_GRANITE, {214, 208, 200}); }
    b.tint = {};
}
