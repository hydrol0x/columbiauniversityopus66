// World description: static geometry, instanced prototypes, lights, colliders.
// Local building convention: +X runs right along the wall as seen from outside,
// +Y goes into the building (outward is -Y), +Z is up. Yaw 0 therefore faces south.
#pragma once
#include "core.h"
#include <array>
#include <functional>

enum Mat : uint8_t {
    // textured layers (index == texture array layer)
    M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_MIXED, M_LIMESTONE, M_GRANITE, M_PINKGRANITE, M_HERRINGBONE, M_HEX, M_ASPHALT, M_SIDEWALK, M_COPPER, M_SLATE,
    M_BARK_PLANE, M_BARK_ROUGH, M_BARK_SMOOTH, M_LAWN, M_IVY, M_LITTER, M_GRAVEL, M_PAINT, M_SCHIST, M_ASHLAR, M_CONCRETE, M_WOOD, M_TERRACOTTA, M_LAYERS,
    // derived materials reusing a layer with other parameters
    M_IRON = M_LAYERS, M_BRONZE, M_VERDIGRIS, M_ALU, M_SASH, M_GLASS, M_CURTAINWALL, M_CITYWALL, M_CITYROOF, M_GLOBE, M_LAMPGLOW, M_CARPAINT, M_CARGLASS, M_RUBBER, M_CHROME,
    M_LEAF, M_FABRIC, M_ROADPAINT, M_SIGN, M_TAIL, M_HEAD, M_PAVER, M_BLUESTONE, M_DARK, M_MARBLE, M_ROOFTAR, M_WATER, M_STONEWALL, M_COPPERDARK, M_JURA, M_DECKBRICK, M_SETT, M_TANPAVER, M_LITROOM, M_HEXPALE, M_BANK, M_HEDGE, M_BURLAP, M_LEAFBED, M_PLASTIC, M_FROST, M_STEP, M_STEPPINK, M_MULCH, M_SOIL, M_BRICK_CHAPEL, M_STACKBRICK, M_BRICK_PALE, M_SLAB, M_ASPHBLOCK, M_FOUNT, M_FWATER, M_SUNDIAL, M_GRANITE_PALE, M_AGGREGATE, M_PLAZABRICK, M_QUARRY, M_PALESTONE, M_KERB, M_CATHSTONE, M_ECBRICK, M_BRICK_WING, M_PRECAST, M_ALMASTONE, M_BARK_SHAG, M_BARK_SCALE, M_BRICK_PRESSED, M_ROCK, M_ROOFPALE, M_COUNT
};
struct MatDef { int layer; float scale; float rough; float metal; float nstr; float r, g, b; float flags; };
extern const MatDef kMat[M_COUNT];
enum { L_HEDGE = M_LAYERS, L_MULCH, L_BRICK_CHAPEL, L_SLAB, L_BARK_SHAG, L_BARK_SCALE, L_ROCK, N_LAYERS };      // texture layers added later: models store material numbers, so nothing may be inserted before M_IRON
extern const char* kLayerName[N_LAYERS]; extern const float kDepth[N_LAYERS]; extern const float kBond[N_LAYERS][2];

struct Vtx { vec3 p; uint32_t n; float u, v; uint8_t c[3]; uint8_t mat; uint8_t ex[4]; };   // 32 bytes
static_assert(sizeof(Vtx) == 32, "vertex layout");
uint32_t packN(vec3 n);
vec3 unpackN(uint32_t n);
struct Tint { uint8_t r = 255, g = 255, b = 255; };
struct Mesh { std::vector<Vtx> v; std::vector<uint32_t> i; };

struct Prof { float o, z; };             // moulding profile point: projection from wall, height
struct Opening { float x, z0, z1, hw; bool arch = false; };   // centre x, sill, top (spring line + hw if arched)

struct Ink { vec3 o, r, u; uint16_t uv[4]{0, 0, 0, 0}; uint8_t c[4]{0, 0, 0, 255}, k[4]{0, 0, 0, 0}; float far = 0; };      // something printed on, let into or worn off a surface: print.h
struct MeshBuilder : Mesh {
    std::vector<Ink>* ink = nullptr;      // where small lettering goes instead of into triangles
    // local frame
    vec3 org; float yaw = 0, cs = 1, sn = 0, scl = 1; Tint tint; bool flip = false;
    void frame(vec3 o, float yawRad = 0, float s = 1) { org = o; yaw = yawRad; cs = std::cos(yaw); sn = std::sin(yaw); scl = s; }
    vec3 xf(vec3 p) const { p = p * scl; return {org.x + p.x * cs - p.y * sn, org.y + p.x * sn + p.y * cs, org.z + p.z}; }
    vec3 xn(vec3 n) const { return {n.x * cs - n.y * sn, n.x * sn + n.y * cs, n.z}; }
    uint32_t vert(vec3 p, vec3 n, float u, float v, Mat m);                 // already-local input, transformed here
    void tri(vec3 a, vec3 b, vec3 c, Mat m);
    void bars(vec3 a, vec3 b, vec3 c, vec3 d, float period, float share, bool slats = false) /* for the still world: a row of equal bars from a-b to d-c as one face, drawn by the shader (gbuffer.frag, "bars"), which cannot glitter however far away */; void quad(vec3 a, vec3 b, vec3 c, vec3 d, Mat m);                       // counter-clockwise seen from the front
    void box(vec3 lo, vec3 hi, Mat m, int skip = 0);                        // skip bits: 1 -x 2 +x 4 -y 8 +y 16 -z 32 +z
    void lathe(const std::vector<vec2>& prof, int seg, vec3 at, Mat m, float a0 = 0, float a1 = 2 * PI, bool smooth = true);
    void cyl(vec3 a, vec3 b, float r0, float r1, int seg, Mat m, bool caps = true);
    void tube(const std::vector<vec3>& path, float r, int seg, Mat m);
    void sphere(vec3 c, vec3 r, int seg, Mat m, float zmin = -1);
    void sweep(const std::vector<vec2>& path, bool closed, const std::vector<Prof>& prof, float z, Mat m);  // path CCW with outside on the right
    void poly(const std::vector<vec3>& p, Mat m);                            // planar polygon, ear-clipped, CCW from the front
    void wall(float x0, float x1, float z0, float z1, const std::vector<Opening>& op, float reveal, Mat m, float y = 0);
    void column(vec3 base, float h, float r, int order, Mat m, bool flutes = true, int seg = 0);  // order 0 doric 1 ionic 2 corinthian
    void balustrade(vec3 a, vec3 b, float h, Mat m, float pier = 0);         // stone balusters with rail
    void railing(const std::vector<vec3>& p, float h, Mat m, float post = 2.f, int bars = 0);
};
void ribbon(MeshBuilder& b, const std::vector<vec3>& p, float w, Mat m);

// ---- instancing --------------------------------------------------------------
// Vertex = offset * scale + (ax*hw, 0, ay*hh + cy*hw): "nine-slice" stretch that keeps frame widths constant.
struct Inst { vec3 p; float yaw; float hw, hh, scale, seed; uint8_t c[4]; uint8_t ex[4]; };     // 40 bytes
static_assert(sizeof(Inst) == 40, "instance layout");
struct Proto { std::string name; std::vector<Ink> ink; Mesh lod[3]; float dist[3] = {60, 160, 1e9f}; float radius = 2, body = 0 /* models that hand over to each other with the distance (trees.cpp) measure it from this radius, each copy for itself */; bool tree = false, foliage = false, shadow = true, collide = false, day = false /* only on the day of the walking tour */, eve = false /* only at dusk */, snowy = false /* only while snow lies deep */, fair = false /* not on that day */, veil = false /* its shader leaves pixels out: render.cpp, kindOf */, leafy = false /* only while the trees are in leaf */; bool clear = false /* its panes are drawn over the picture, what stands behind them shows: autos.cpp */; int nlod = 1, vehicle = 0 /* kind: shaders/car.glsl */, farAs = -1 /* its farthest version is drawn as that of this thing, together with it */, shadeAs = -1 /* the same in the outermost shadow map */, shadowLod = 0 /* finest level that casts shadows */, wideLod = 0 /* the same for the maps beyond the nearest; 9: casts only in the nearest */; };
struct Light { vec3 p; float radius; vec3 color; float lumens; float from = 0; int kind = 0 /* 1 all round, 2 downward only, 3 upward only, 4 a strip of light on the ground, 5 as 1 but only by the free clock; 0: by its strength */; float tone = 0 /* 0: as its colour says; up to 1: from orange-white to neutral, by the free clock only (lamptone.h) */; };      // from: the strength of the evening at which this lamp is switched on
struct Building {
    int bin, year, levels; float z0, z1; vec2 c; std::string name, mat, style, type;
    struct Surf { char t; std::vector<vec3> p; uint8_t tone[3] = {0, 0, 0}; /* flat roofs: square root of the measured albedo, 0 not known */ }; std::vector<Surf> surf;    // world coordinates
    vec3 lo, hi; bool hero = false;
};
const uint8_t SUNK = 251;      // ex[1] of limestone with ex[3] = 0: a face of the groove between two courses, which the wall shader draws as one even line (gbuffer.frag)
// large faces of a furnished room (floor, ceiling, walls; M_SASH lit from inside, ex[2] = 0) made since vertex v0: shaders/palestone.glsl, indoors(), gives them tiles, panels and paint
inline void roomSkin(MeshBuilder& b, size_t v0) { for (; v0 < b.v.size(); v0++) if (b.v[v0].mat == M_SASH && !b.v[v0].ex[2] && !b.v[v0].ex[3]) b.v[v0].ex[3] = 3; }
uint8_t leanOf(vec2 p, float yaw, float most, vec2* L); void leanLast(MeshBuilder& b, size_t v0, size_t i0, float z, vec2 L);      // lean.cpp: posts that do not stand quite upright
void roofSkin(MeshBuilder& m, const Building::Surf& s, Tint old);      // city.cpp
struct Tree;
void correctTrees(std::vector<Tree>& t);      // trees.cpp: where the films show a tree elsewhere than the registers
struct Tree { vec3 p; float dbh; std::string species; };
struct Terrain {
    struct Grid { float x0, y0, st; int w, h; std::vector<float> z; bool in(float x, float y) const { return x >= x0 && y >= y0 && x < x0 + st * (w - 1) && y < y0 + st * (h - 1); }
        float at(float x, float y) const { float u = clampf((x - x0) / st, 0, w - 1.001f), v = clampf((y - y0) / st, 0, h - 1.001f); int i = int(u), j = int(v); float a = u - i, b = v - j; auto Z = [&](int p, int q) { return z[q * w + p]; };
            return mixf(mixf(Z(i, j), Z(i + 1, j), a), mixf(Z(i, j + 1), Z(i + 1, j + 1), a), b); } };
    Grid nearG, farG, parkG, parkM; float at(float x, float y) const { return !parkM.z.empty() && parkM.in(x, y) ? parkM.at(x, y) : !parkG.z.empty() && parkG.in(x, y) ? parkG.at(x, y) : nearG.in(x, y) ? nearG.at(x, y) : farG.at(x, y); }      // parkG: 2 m survey of Riverside Park, parkM: 1 m survey of Morningside Park
};
struct SurfTri { vec3 a, b, c; };
struct GroundEdge { vec2 a, b; float za, zb, dz; uint8_t ml, mr, kind; Tint tl, tr; uint8_t fall = 0; };      // borders.cpp: from a to b with material ml on the left and mr on the right, dz how much higher the right side is; kind 1: the foot of something upright on the right, 2: the rim of a step higher than 4.5 cm; fall: how many dead leaves come down here, 0 to 31
void shrubNames(struct World& w); void resolveShrubs(World& w); void plant(World& w, const char* species, float x, float y, float r, float h, Tint t = {}, float z = -1e9f); void lilyturf(World& w, const std::vector<vec2>& outline, float gap = .34f, Tint t = {}, const char* species = "lilyturf");      // shrubs and bed plants by species, half width and height (area_shrubs.cpp)
void ivyMat(World& w, vec3 p, float s, uint64_t seed, float shade = 1); void paleHydrangea(World& w, vec3 p, float h, uint64_t seed); void ivyRim(World& w, vec3 a, vec3 b, float hang, float dens, uint64_t seed, float shade = 1); void ivyTub(World& w, vec3 p, float yaw, float hx, float hy, float hang, float dens, uint64_t seed, float shade = 1);      // b_planting.cpp: ivy in troughs and tubs
struct World {
    MeshBuilder st;                      // static geometry (chunked by the renderer)
    MeshBuilder gl;                      // clear glass drawn over the lit picture: tint is what it lets through
    MeshBuilder stains;                  // leaks and runs drawn over walls (weather.h)
    std::vector<Ink> ink;                // print on the still world (print.h)
    std::vector<vec4> mirrorTree;                    // bare trees that stand in the clear glass opposite: foot, height
    std::vector<Proto> protos; std::vector<std::vector<Inst>> inst;
    std::vector<Light> lights; std::vector<Building> bld; std::vector<Tree> trees; Terrain terrain; Json feat;
    std::vector<vec2> corners;      // middles of the bits of bed outside a rounded kerb that went over to the paving (area_edging.cpp): no border of bricks follows their outline
    std::map<std::string, std::vector<SurfTri>> ground; std::vector<vec3> curbFaces; std::vector<GroundEdge> edges;
    std::map<std::string, int> protoId; std::vector<vec3> colTri;            // extra collision triangles
    int proto(const std::string& n) const { auto it = protoId.find(n); return it == protoId.end() ? -1 : it->second; }
    // Things put up by name before their model is there wait for it here: houses are built in no set order, and what stood before its model was left out with a line in the log that nobody read
    struct Owed { std::string n; vec3 p; float yaw, hw, hh; Tint t; float scale, seed; int e0, e1; }; std::vector<Owed> owed;
    int addProto(Proto p) { int k = int(protos.size()); const std::string n = p.name; protoId[n] = k; protos.push_back(std::move(p)); inst.emplace_back(); for (size_t q = 0; q < owed.size();) if (owed[q].n == n) { const Owed o = owed[q]; owed.erase(owed.begin() + long(q)); put(k, o.p, o.yaw, o.hw, o.hh, o.t, o.scale, o.seed, o.e0, o.e1); } else q++; return k; }
    void put(int id, vec3 p, float yaw = 0, float hw = 0, float hh = 0, Tint t = {}, float scale = 1, float seed = -1, int e0 = 0, int e1 = 0);
    void put(const std::string& n, vec3 p, float yaw = 0, float hw = 0, float hh = 0, Tint t = {}, float scale = 1, float seed = -1, int e0 = 0, int e1 = 0) { int k = proto(n); if (k >= 0) put(k, p, yaw, hw, hh, t, scale, seed, e0, e1); else owed.push_back({n, p, yaw, hw, hh, t, scale, seed < 0 ? std::fabs(std::fmod(p.x * 7.31f + p.y * 3.17f + p.z * 5.03f, 1.f)) /* not from rng: whoever draws next must get what they always got */ : seed, e0, e1}); }
    // the window put last with this kit part looks into a room it shares with its neighbours: kind 0 office, 1 library, 2 studio, 3 lobby (roomBehind in facade.glsl)
    void commonRoom(const std::string& n, int kind, float floor, float high) { int k = proto(n); if (k < 0 || inst[size_t(k)].empty()) return; Inst& q = inst[size_t(k)].back(); q.ex[0] = uint8_t(kind + 1); q.ex[1] = uint8_t(clampf((q.p.z - floor) * 20 + .5f, 0, 255)); q.ex[2] = uint8_t(clampf(high * 20 + .5f, 0, 255)); }
    Building* byBin(int bin) { for (auto& b : bld) if (b.bin == bin) return &b; return nullptr; }
    Rng rng{42};
    float cityRadius = 1e9f;             // buildings beyond this distance from campus are skipped (web build)
    // campus surface height from the cooked ground triangles (built on first use)
    float groundZ(float x, float y) const; float streetZ(float x, float y) const;   // walkable top surface; carriageway level (differs under the Revson deck)
    struct StairR { float r[4]; char d; float a[2], b[2]; }; std::vector<StairR> stairR;
    std::vector<std::vector<int>> gIdx; struct Laid { std::vector<SurfTri> own; std::vector<vec3> place; std::vector<uint32_t> of; /* of a cooked world each corner once, and three numbers for a triangle */ size_t size() const { return own.size() + of.size() / 3; } SurfTri operator[](size_t k) const { if (!own.empty()) return own[k]; const uint32_t* q = &of[k * 3]; return {place[q[0]], place[q[1]], place[q[2]]}; }
        std::map<std::string, std::pair<std::vector<uint32_t>, std::vector<SurfTri>>> kind; /* of a cooked world: where each kind of ground lies in it, in stretches from one triangle to another, and those that do not */ } gAll; void buildGroundIndex();
    static const std::vector<std::string>& leafy();                // kinds of ground on which leaves come to lie, and the beds, by name
    std::vector<SurfTri> laid(const std::string& kind) const;      // the triangles of one kind: `ground`, or for a cooked world, which has no such list, what gAll holds of it
};
void nudge(World& w);                       // world.cpp: a small change, for tests
vec3 instXf(const Inst& i, const Vtx& v);    // CPU version of the instance vertex shader
vec3 instN(const Inst& i, const Vtx& v);

void loadModels(World& w);                   // Blender-built parts from assets/models
bool loadWorld(World& w);                    // cooked data
void buildGround(World& w);                  // surfaces, curbs, stairs, walls, hedges
const vec2 PAVE_FROM{0, -98};      // from here outwards the tiles of slabs are numbered
struct PaveMap { float x0, y0, s; int W, H; std::vector<uint16_t> t, strip; int rows = 0; /* where the strips of the borders begin */ }; void pavingMap(const World& w, PaveMap& m); void slabCells(PaveMap& m); void pavingStrips(PaveMap& m); void pavingCovers(World& w);      // nearest edges and the bond of the brick walks, paving.cpp
void buildKit(World& w);                     // window / ornament / prop prototypes
void buildCity(World& w);                    // surrounding blocks and skyline
void buildCampus(World& w);                  // hero buildings
void wienGround(World& w);  // court of Wien Hall and the ground east of it (b_wiencourt.cpp)
void revsonGround(World& w); void revsonPlants(World& w, void (*hedge)(World&, const std::vector<vec2>&, float, float));   // Revson Plaza and the East Campus (area_revson.cpp)
void buildUpperCampus(World& w); void upperCampusPlants(World& w);              // north of Low: Uris, Schapiro, Fairchild, Mudd and their plazas
void runOwn(World& w, int order);            // buildings and areas that live in their own files, see campus.h
void muddGround(World& w);                   // the terrace strip between Mudd and Amsterdam Avenue (b_mudd.cpp)
void cepsrGround(World& w);                  // the edges of the two street terraces of the Schapiro Center (b_cepsr.cpp)
void apseCourtGround(World& w);              // the sunken court east of St Paul's Chapel (area_apsecourt.cpp)
void northGaps(World& w); void sakuraGround(World& w);                 // Sakura Park: the terrace as it is, not the slope of the coarse terrain (area_sakura.cpp)
void grantGround(World& w);                  // terrace, steps and plaza of Grant's Tomb (b_grant.cpp)
void closeGround(World& w);                  // the close of the cathedral (b_close.cpp)
bool northBox(float x, float y); void parkwayGround(World& w); bool closeRock(const SurfTri& t, bool take); void closeRocks(World& w); /* b_parkway110.cpp */ bool southBox(float x, float y); bool southBed(const World& w, vec2 p); void southPlants(World& w); void northGround(World& w);      // area_north.cpp
void gardenGround(World& w);                 // lawns of Morningside Gardens (b_gardens.cpp)
void seminaryGround(World& w);               // court of the Jewish Theological Seminary (b_jts.cpp)
bool underLine(float x, float y); void viaductGround(World& w);      // area_viaduct.cpp
void dodgeGymGround(World& w);               // stairs and floor of the way down to the fitness centre (area_dodgegym.cpp)
void dodgeNorth(World& w);                   // doors, rooms, steps and ramp of Dodge Hall's north front, balustrades of the terrace before it (area_dodgenorth.cpp)
void shrubsInWalls(World& w, bool list);           // SHRUBWALLS=1: shrubs that stand in a wall or a stair (check_beds.cpp)
void checkTreeBeds(const World& w);           // TREEBEDS=1: how far every trunk stands from the middle of its bed, pit or grate (check_beds.cpp)
void benchGround(World& w);                  // floors of the two curved seats beside Low (area_benches.cpp)
void unionGround(World& w);                  // quadrangle and beds of Union Seminary (b_union.cpp)
void barnardGround(World& w);                // the yard of Barnard Hall and the street in front of it (b_barnard.cpp)
void lernerGround(World& w);                 // the sloping passage beside Lerner Hall and the paving round it (b_lerner.cpp)
void chapelCourt(World& w);                  // St Paul's, Buell, Avery, Fayerweather, Schermerhorn, Philosophy, Kent (area_chapelcourt.cpp)
void deadLeaves(Mesh& M, Rng& g, int n, float s0, float s1, float tilt, float lift, bool coarse); bool roomAt(vec3 feet); void findRooms(); bool overDeck(float x, float y);              // footprint of Revson Plaza over Amsterdam Avenue
void riversideLoad(World& w); void riversideStairs(World& w); void riversidePlant(World& w); bool inRiverside(float x, float y);      // area_riverside.cpp: the park's own ground, cut into the street data while it loads
void morningsidePlant(World& w); void morningsideLoad(World& w); void morningsideStairs(World& w); bool inMorningside(float x, float y);      // area_morningside.cpp: Morningside Park and the streets east of it
void buildHorizon(World& w); void buildStreets(World& w);                 // dressed blocks around campus and landmarks
std::vector<uint64_t> findCorners(World& w);                 // outside edges of masonry faces (edges.cpp)
void addCaps(World& w); int findGaps(World& w);   // lids over gaps between roofs and parapets (gaps.cpp)
void buildBorders(World& w); bool softMat(int m), groundMat(int m);      // where materials meet, borders.cpp; call when all static geometry stands
void buildProps(World& w);                   // lamps, benches, statues, street furniture, cars
void buildTrees(World& w); void treeCrown(const Tree& t, float& R, float& seed); void putTree(World& w, const std::string& id, vec3 p, float yaw, Tint wood, Tint leaf, float k, float seed, int kind = 0);   // "cherry0": trunk, twigs and summer leaves at every range

// ---- facade grammar (facade.cpp) ----------------------------------------------
struct Row {                                 // one horizontal band of a facade
    float h;                                 // band height
    Mat wall = M_BRICK_HALL; Tint wt;
    const char* win = nullptr; float ww = 1.2f, wh = 2.f, sill = .9f;   // window prototype, width, height, sill height above band base
    const char* trim = nullptr; Tint tt{236, 226, 206};                  // surround prototype
    bool arch = false; float reveal = .28f; int every = 1; int phase = 0; // place a window in every Nth bay
    const char* trim2 = nullptr; int rust = 0;                           // rusticated courses (count) across the band
};
struct FacadeSpec {
    std::vector<Row> rows; float bay = 3.6f; float margin = 1.6f; std::vector<float> centers;   // explicit bay centres override spacing
    std::vector<Prof> cornice; Mat corniceMat = M_LIMESTONE; float quoin = 0; Mat quoinMat = M_LIMESTONE; bool pilasters = false; float pilFrom = 0, pilTo = 0, pilW = .9f;
    Tint ct{255, 255, 255}; Tint sash{52, 58, 52}; std::vector<std::pair<float, float>> strings;  // string courses: height, projection
    int seedBase = 0; bool evenQuoin = false; float quoinFrom = 0, quoinTo = 0;   // evenQuoin: constant-width rusticated corner pier
    std::function<void(const struct Face&, int row, int bay, int n, Row&)> mod;   // per-bay override
};
struct Face { vec3 o; float yaw; float len; };                           // o = left end at the base, seen from outside
void facade(World& w, const Face& f, const FacadeSpec& s);
std::vector<Prof> corniceClassical(float h, float proj);
struct Loop { std::vector<vec2> p; float z0, z1; };                      // CCW outline
void faces(const Loop& l, std::vector<Face>& out);
void copperRoof(World& w, const Building& b, Mat m, bool seams, float zmin = -1e9f, Tint t = {});   // LoD2 roof surfaces, optional standing seams
std::vector<Loop> wallLoops(const Building& b);                          // reconstruct outlines from the LoD2 shell
void shell(World& w, const Building& b, Mat wallM, Tint wt, Mat roofM, Tint rt);   // plain LoD2 fallback
void dentils(MeshBuilder& b, float x0, float x1, float z, float size, float proj, Mat m);

// ---- architecture helpers (arch.cpp). Paths are world XY, counter-clockwise with the outside on the right. -----
struct Path { std::vector<vec2> p; bool closed = true; };
Path rectPath(float x0, float y0, float x1, float y1);
Path inset(const Path& p, float d);                                       // positive d moves inward
Path facePath(const Face& f, const std::vector<vec2>& local);             // wall-local points to world
void along(const Path& p, float spacing, float out, const std::function<void(vec2, float yaw)>& fn);
enum { CO_DENTIL = 1, CO_MOD = 2, CO_CREST = 4, CO_COPPER = 8 };
void cornice(World& w, const Path& p, float zTop, float h, float proj, Mat m, Tint t, int flags, float modSpacing = .75f);
void band(World& w, const Path& p, float z, float h, float proj, Mat m, Tint t);     // string course with a weathered top
void entablature(World& w, const Path& p, float z, float h, float proj, Mat m, Tint t, int flags);
inline float seam0(float a) { return .56f * std::ceil(a / .56f) - a; }     // to the next standing seam of a copper roof, a = place along the horizontal of the slope in the world: shaders/metal.glsl lays its sheets on the same grid
void hipRoof(World& w, const Path& p, float z, float over, float in, float rise, Mat edge, Mat top, Tint te, Tint tt);
void crestRow(World& w, const Path& p, float z, float spacing, float scale, const char* proto, Tint t, float out = 0);
struct Portico { float xc = 0, spacing = 3; int n = 4; float zGround = 0, zFloor = 0, colH = 6, r = .4f, depth = 2, entH = 1.4f; const char* col = nullptr; int order = 1; bool flutes = true; const char* text = nullptr; int pediment = 0; float antae = 0; Mat m = M_LIMESTONE; Tint t{250, 244, 232}; bool steps = true; float protoH = 0; float scaleOf(const World&) const { return protoH > 0 ? colH / protoH : 1; } };
void portico(World& w, const Face& f, const Portico& o);
void pediment(World& w, const Face& f, float xc, float half, float y0, float y1, float z, float rise, Mat m, Tint t, Mat roof);
void domeCap(World& w, vec2 c, float r, float z0, float z1, int steps, Mat m, Tint t, int seg = 96);
void lanternTop(World& w, vec2 c, float r, float z0, float z1, Mat stone, Mat cap);
struct WallFace { Face f; float z0, z1; int bld = -1; };
std::vector<WallFace> wallFaces(const Building& b, std::vector<const Building::Surf*>* odd = nullptr);   // merged vertical LoD2 walls
std::vector<std::pair<Path, float>> roofPaths(const std::vector<WallFace>& f, float minLen = 3);          // chains of equal-height wall tops
void dress(World& w, const Building& b, const std::function<bool(const WallFace&, FacadeSpec&)>& spec, Mat wall, Tint wt, Mat roof, Tint rt);
std::vector<Row> levels(float z0, const std::vector<std::pair<float, Row>>& lv);    // rows given as (absolute top, row with absolute sill)
void footprints(World& w); float roofAt(vec2 q, int skip);
void text3d(World& w, const std::string& proto, vec3 p, float yaw, Tint t = {92, 84, 72}, float scale = 1);
