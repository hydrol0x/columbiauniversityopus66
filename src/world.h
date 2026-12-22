// World description: static geometry, instanced prototypes, lights, colliders.
// Local building convention: +X runs right along the wall as seen from outside,
// +Y goes into the building (outward is -Y), +Z is up. Yaw 0 therefore faces south.
#pragma once
#include "core.h"

enum Mat : uint8_t {
    // textured layers (index == texture array layer)
    M_BRICK_HALL, M_BRICK_RED, M_BRICK_BUFF, M_BRICK_MIXED, M_LIMESTONE, M_GRANITE, M_PINKGRANITE, M_HERRINGBONE, M_HEX, M_ASPHALT, M_SIDEWALK, M_COPPER, M_SLATE,
    M_BARK_PLANE, M_BARK_ROUGH, M_BARK_SMOOTH, M_LAWN, M_IVY, M_LITTER, M_GRAVEL, M_PAINT, M_SCHIST, M_ASHLAR, M_CONCRETE, M_WOOD, M_TERRACOTTA, M_LAYERS,
    // derived materials reusing a layer with other parameters
    M_IRON = M_LAYERS, M_BRONZE, M_VERDIGRIS, M_ALU, M_SASH, M_GLASS, M_CURTAINWALL, M_CITYWALL, M_CITYROOF, M_GLOBE, M_LAMPGLOW, M_CARPAINT, M_CARGLASS, M_RUBBER, M_CHROME,
    M_LEAF, M_FABRIC, M_ROADPAINT, M_SIGN, M_TAIL, M_HEAD, M_PAVER, M_BLUESTONE, M_DARK, M_MARBLE, M_ROOFTAR, M_WATER, M_STONEWALL, M_COPPERDARK, M_JURA, M_COUNT
};
struct MatDef { int layer; float scale; float rough; float metal; float nstr; float r, g, b; float flags; };
extern const MatDef kMat[M_COUNT];
extern const char* kLayerName[M_LAYERS]; extern const float kDepth[M_LAYERS];

struct Vtx { vec3 p; uint32_t n; float u, v; uint8_t c[3]; uint8_t mat; uint8_t ex[4]; };   // 32 bytes
static_assert(sizeof(Vtx) == 32, "vertex layout");
uint32_t packN(vec3 n);
vec3 unpackN(uint32_t n);
struct Tint { uint8_t r = 255, g = 255, b = 255; };
struct Mesh { std::vector<Vtx> v; std::vector<uint32_t> i; };

struct Prof { float o, z; };             // moulding profile point: projection from wall, height
struct Opening { float x, z0, z1, hw; bool arch = false; };   // centre x, sill, top (spring line + hw if arched)

struct MeshBuilder : Mesh {
    // local frame
    vec3 org; float yaw = 0, cs = 1, sn = 0, scl = 1; Tint tint; bool flip = false;
    void frame(vec3 o, float yawRad = 0, float s = 1) { org = o; yaw = yawRad; cs = std::cos(yaw); sn = std::sin(yaw); scl = s; }
    vec3 xf(vec3 p) const { p = p * scl; return {org.x + p.x * cs - p.y * sn, org.y + p.x * sn + p.y * cs, org.z + p.z}; }
    vec3 xn(vec3 n) const { return {n.x * cs - n.y * sn, n.x * sn + n.y * cs, n.z}; }
    uint32_t vert(vec3 p, vec3 n, float u, float v, Mat m);                 // already-local input, transformed here
    void tri(vec3 a, vec3 b, vec3 c, Mat m);
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, Mat m);                       // counter-clockwise seen from the front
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
struct Proto { std::string name; Mesh lod[3]; float dist[3] = {60, 160, 1e9f}; float radius = 2; bool tree = false, foliage = false, shadow = true, collide = false; int nlod = 1; };
struct Light { vec3 p; float radius; vec3 color; float lumens; };
struct Building {
    int bin, year, levels; float z0, z1; vec2 c; std::string name, mat, style, type;
    struct Surf { char t; std::vector<vec3> p; }; std::vector<Surf> surf;    // world coordinates
    vec3 lo, hi; bool hero = false;
};
struct Tree { vec3 p; float dbh; std::string species; };
struct Terrain {
    struct Grid { float x0, y0, st; int w, h; std::vector<float> z; bool in(float x, float y) const { return x >= x0 && y >= y0 && x < x0 + st * (w - 1) && y < y0 + st * (h - 1); }
        float at(float x, float y) const { float u = clampf((x - x0) / st, 0, w - 1.001f), v = clampf((y - y0) / st, 0, h - 1.001f); int i = int(u), j = int(v); float a = u - i, b = v - j; auto Z = [&](int p, int q) { return z[q * w + p]; };
            return mixf(mixf(Z(i, j), Z(i + 1, j), a), mixf(Z(i, j + 1), Z(i + 1, j + 1), a), b); } };
    Grid nearG, farG; float at(float x, float y) const { return nearG.in(x, y) ? nearG.at(x, y) : farG.at(x, y); }
};
struct SurfTri { vec3 a, b, c; };
struct World {
    MeshBuilder st;                      // static geometry (chunked by the renderer)
    std::vector<Proto> protos; std::vector<std::vector<Inst>> inst;
    std::vector<Light> lights; std::vector<Building> bld; std::vector<Tree> trees; Terrain terrain; Json feat;
    std::map<std::string, std::vector<SurfTri>> ground; std::vector<vec3> curbFaces;
    std::map<std::string, int> protoId; std::vector<vec3> colTri;            // extra collision triangles
    int proto(const std::string& n) const { auto it = protoId.find(n); return it == protoId.end() ? -1 : it->second; }
    int addProto(Proto p) { int k = int(protos.size()); protoId[p.name] = k; protos.push_back(std::move(p)); inst.emplace_back(); return k; }
    void put(int id, vec3 p, float yaw = 0, float hw = 0, float hh = 0, Tint t = {}, float scale = 1, float seed = -1, int e0 = 0, int e1 = 0);
    void put(const std::string& n, vec3 p, float yaw = 0, float hw = 0, float hh = 0, Tint t = {}, float scale = 1, float seed = -1, int e0 = 0, int e1 = 0) { int k = proto(n); if (k >= 0) put(k, p, yaw, hw, hh, t, scale, seed, e0, e1); else fprintf(stderr, "no proto %s\n", n.c_str()); }
    Building* byBin(int bin) { for (auto& b : bld) if (b.bin == bin) return &b; return nullptr; }
    Rng rng{42};
    float cityRadius = 1e9f;             // buildings beyond this distance from campus are skipped (web build)
    // campus surface height from the cooked ground triangles (built on first use)
    float groundZ(float x, float y) const;
    std::vector<std::vector<int>> gIdx; std::vector<SurfTri> gAll; void buildGroundIndex();
};
vec3 instXf(const Inst& i, const Vtx& v);    // CPU version of the instance vertex shader
vec3 instN(const Inst& i, const Vtx& v);

void loadModels(World& w);                   // Blender-built parts from assets/models
bool loadWorld(World& w);                    // cooked data
void buildGround(World& w);                  // surfaces, curbs, stairs, walls, hedges
void buildKit(World& w);                     // window / ornament / prop prototypes
void buildCity(World& w);                    // surrounding blocks and skyline
void buildCampus(World& w);                  // hero buildings
void buildProps(World& w);                   // lamps, benches, statues, street furniture, cars
void buildTrees(World& w);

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
    int seedBase = 0;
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
