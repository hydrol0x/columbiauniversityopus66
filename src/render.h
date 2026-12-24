// Deferred renderer: G-buffer, cascaded soft shadows, GTAO, SSR, baked GI volumes, temporal AA, bloom, tone mapping.
#pragma once
#include "gl.h"
#include <array>
#include <functional>
#include <map>
#include "world.h"
#include "moment.h"
#include "daylight.h"
#include "bounce.h"
#include "person.h"
#include <functional>
#include "matclass.h"
struct Preset { const char* id; const char* name; float az, el; vec3 sun; float disc; float lamps, lit, wet, fog, expo, interior; float cover, cloudBase, haze; vec3 grade; float minEV, maxEV; int season; const char* base = nullptr; vec3 tint{1, 1, 1}; const char* moment = nullptr; };      // base: the preset whose baked sky and light it shares, with the sky's light multiplied by tint; moment: nothing baked, but this day, hour and weather
extern const Preset kPresets[]; extern const int kPresetCount;
vec3 sunDirOf(const Preset& p);
struct Volume { int nx = 0, ny = 0, nz = 0; vec3 org, cell; std::vector<uint8_t> S, D; std::vector<uint32_t> B; };   // sky visibility, bounce direction, bounce colour (RGB9E5)
struct SkyMap { int w = 0, h = 0; std::vector<uint32_t> px; vec3 sh[9]; vec3 avgE; vec3 light{1, 1, 1}; };      // upper hemisphere radiance as seen (RGB9E5); sh is the light it sends down: the picture times `light`
bool loadSky(const char* id, SkyMap& s); void finishSky(SkyMap& s); void lateSky(SkyMap& s, float t, vec3 tint); void bakeSky(int preset, int W = 4096, int H = 1024, const char* to = nullptr);      // sky.cpp
bool loadVolume(const std::string& stem, const std::string& light, Volume& v); bool saveVolume(const std::string& stem, const std::string& light, const Volume& v, bool open = true);
uint8_t coarse(int a, int bits); void packLight(vec3 c, uint8_t* q); bool packWrite(const std::string& path, const std::vector<uint8_t>& raw, int stride); bool packRead(const std::string& path, std::vector<uint8_t>& raw);
uint32_t rgb9e5(vec3 c); vec3 unrgb9e5(uint32_t v);
struct Camera { vec3 p{0, -60, 45}; float yaw = PI / 2, pitch = 0, fov = 62, roll = 0; vec3 dir() const { return {std::cos(pitch) * std::cos(yaw), std::cos(pitch) * std::sin(yaw), std::sin(pitch)}; } };
struct FrameData { mat4 vp, invVP, prevVP, curVP, view, proj, shadow[4]; vec4 cam, res, sunDir, sunCol, sh[9], v0a, v0b, v1a, v1b, fog, fogCol, misc, misc2, cascade, jit, grid, year, moon, disc, bounce, hour, wrap[4], fall, wind; };
struct Occluder { static const int RINGS = 260; bool on = false; vec3 eye{0, 0, 0}; std::vector<float> h, hz; void build(const World& w); void look(vec3 eye); bool hidden(vec3 lo, vec3 hi) const; };
struct MirrorMap { std::vector<float> hgt; std::vector<uint8_t> wall, roof; void build(const World& w, const std::vector<vec3>& layerMean); vec4 rect() const; int nx() const; int ny() const; };
void rss(const char* what); void giveBack();      // freed memory back to the system, where that has to be asked for
struct Renderer {
    float hdr = 0; /* how many times brighter than paper white the picture may get (hdr.h); 0: the ordinary picture */ std::vector<std::pair<float, GLuint>> hdrToo; /* tests: the same frame once more, with this much light, into this framebuffer */ int W = 0, H = 0, texSize = 2048, shadowSize = 2048; float scale = 1, ask = 1 /* 0: by the size of the picture */; int rw = 0, rh = 0, hw = 0, hh = 0 /* drawn, and put together (taa.frag) */; bool up = false, still = false /* no wind: tests */, paused = false /* the menu is open: nothing moves but the sky that is being chosen */; double clock = 0 /* seconds the world has run: everything that moves goes by it */; bool web = false, bc = true; int preset = 0; Preset look = kPresets[0] /* the light in use: one of the fixed looks, or made by Daylight */; Daylight day; Bounce bounce; void setMoment(const Moment& m, bool snap = false); float dusk = 1 /* how far a tinted preset has gone towards its tint */; vec3 tintNow() const { vec3 t = look.tint; return {std::pow(t.x, dusk), std::pow(t.y, dusk), std::pow(t.z, dusk)}; } bool overcast() const { return look.cover > .9f; } int frameNo = 0; int accum = -1; float instRange = 1, lodPx = 1; Occluder occ; bool occOn = true; int dayOn = 0 /* winter covers of the tour day (black film, burlap): off until T is pressed, like the tents they were never part of the campus */; bool showDay() const { return dayOn > 0; } bool ssrOn = true, aoOn = true; float expoBias = 0; int stats[4] = {0, 0, 0, 0};
    
#ifdef __EMSCRIPTEN__
    bool split = false;      // a browser would compile for minutes
#else
    bool split = !getenv("NOSPLIT");      // one program for each class of materials (matclass.cpp)
#endif
     std::string trial /* parts of its shader left out, for the speed test: the same programs once more */; void dropTrials();
    int early = getenv("EARLY") ? atoi(getenv("EARLY")) : 1;      // depth of the still world laid down first: 0 none, 1 what is near, 2 all
    float tune[8] = {4.5f, 20, 3, 3, 1, -.25f, 2, 2.29f}; void forget() { haveLast = false; } bool init(World& w); void resize(int w, int h, float scale); void setPreset(int k, float t = 1); void setDay(float day); void layLitter(float day); float dayForced = -1 /* day of the year that is shown, whatever the light; -1: the day the light belongs to */, dayShown = -1; std::vector<uint8_t> live; bool festoon() const; void frame(const Camera& cam, float dt, GLuint outFbo); void sendModels(World& w); void sendCorners(World& w); void uploadWorld(World& w); void capture(std::vector<uint8_t>& rgb); void reload() /* reads the shaders of panes and mirrors again, for trying things out */; void measure(const Camera& cam, std::vector<uint8_t>& mat, std::vector<float>& z); void linear(std::vector<float>& o);
    void drawHud(const std::vector<float>& verts, int ow, int oh);           // x,y,u,v,r,g,b,a per vertex, pixels
    struct Tex { GLuint id = 0; int w = 0, h = 0; };
    std::vector<PersonDraw> people;          // who is about in the next frame (person.h)
private:
    friend struct Daylight; friend struct Bounce; struct Prog { GLuint id = 0; std::map<std::string, GLint> loc; GLint u(const char* n) { auto it = loc.find(n); if (it != loc.end()) return it->second; return loc[n] = glGetUniformLocation(id, n); } };
    Prog build(const char* vs, const char* fs, const std::string& def = ""); std::string source(const std::string& f, int depth = 0);
    Prog pEarly, pGlass, pMirror, pAir, pClouds, pBounce; GLuint texHgt = 0, texWallC = 0, texRoofC = 0; vec4 mirR; GLuint vaoG = 0, fGlass = 0; int nGlass = 0; Prog pStain; GLuint vaoSt = 0, fStain = 0; int nStain = 0;     // clear glass, see World::gl
    Prog pStill[NCLASS][NBAND], pStat[NBAND] /* measuring pass */, pInst[2][4] /* [measuring pass], [kind: kit part, tree, foliage, vehicle] */; bool idPass = false; std::vector<uint8_t> corner /* only while loading */; Prog pShS, pShI[4], pLight, pAO, pThin, pBlur, pSSR, pTAA, pTAAU, pDown, pUp, pLum, pPost, pPostH, pEye, pHud; GLuint ubo = 0, vaoS = 0, vboS = 0, iboS = 0, vaoP = 0, vboP = 0, iboP = 0, dyn = 0, vaoE = 0, vaoH = 0, vboH = 0; FrameData F; mat4 lastVP; bool haveLast = false;
    Tex target(GLenum ifmt, int w, int h, GLenum fmt, GLenum type, bool lin, bool mips = false); GLuint fbo(std::vector<Tex> c, GLuint depth = 0); void bind(int unit, GLenum t, GLuint id, Prog& p, const char* n); bool bound = false /* the textures are there already */; void pass(Prog& p, GLuint fb, int w, int h, bool fresh = false /* nothing of what was there is wanted */);
    Tex g0, g1, g2, depth, thin, ao, aoB, ssr, lit, hist[2], ldr, bloom[6], lumT, lumA[2], eye[2]; GLuint fG = 0, fThin[4] = {0, 0, 0, 0}, fAO = 0, fAOB = 0, fSSR = 0, fLit = 0, fHist[2] = {0, 0}, fBloom[6] = {0}, fLum = 0, fLumA[2] = {0, 0}, fEye[2] = {0, 0}; int hi = 0; std::vector<GLuint> owned, ownedF;
    GLuint texAlb = 0, texNrm = 0, texLeaf = 0, texMat = 0, texGz = 0, texEdge = 0, texSky = 0, texLights = 0, texLG = 0, shadowTex = 0, shadowFbo[4] = {0}, vol[6] = {0}, texFont = 0; bool volOn[2] = {false, false}; SkyMap sky; vec3 volOrg[2], volInv[2];
    struct Part { uint32_t first, count; uint8_t cls; }; std::vector<Part> parts; struct Chunk { uint32_t first, count; vec3 lo, hi; int cell; uint32_t part = 0, parts = 0; /* the same, class by class */ }; std::vector<Chunk> chunks; struct Cell { vec3 lo, hi; int first, last; /* its pieces */ }; std::vector<Cell> cells; struct Range { uint32_t first, count; vec3 lo, hi; uint32_t on = 0; /* so many of them are drawn today */ }; struct PG { uint32_t first[3], count[3]; vec3 lo, hi; std::vector<Range> r; float R = 0, A = 1; /* farthest point as modelled; and how often a side part goes along with a stretched width */ }; struct Runs { std::vector<GLsizei> n; std::vector<const void*> at; void clear() { n.clear(); at.clear(); } template <class T> void add(const T& c) { const size_t o = size_t(c.first) * 4; if (!n.empty() && size_t(at.back()) + size_t(n.back()) * 4 == o) n.back() += GLsizei(c.count); else { at.push_back((const void*)o); n.push_back(GLsizei(c.count)); } } } runs; void drawRuns(Runs& r); std::vector<PG> pg; World* world = nullptr;
    // What a pass draws of the placed things. The lists of all passes of a frame are made together, on all threads, and their copies go to the graphics card in one piece (lists.cpp).
    struct Pick { uint32_t proto; int lod; const Range* r; uint32_t first, n; /* copies */ }; struct Draw { int proto, lod; uint32_t first, count; };
    struct List { std::vector<Pick> pick; std::vector<Draw> draws; Runs runs; uint32_t n = 0; GLuint buf = 0; } seenList, picList; GLuint dynPic = 0; std::vector<Inst> stream; std::vector<uint8_t> kindP /* of each prototype: 0 kit part, 1 tree, 2 foliage, 3 vehicle */;
    struct Cast { int map; mat4 part; int vx, vy, x, y, w, h; List list; }; std::vector<Cast> casts; size_t nCast = 0; struct Wide { std::vector<Pick> pick; std::vector<int> chunk; } wide[4];      // the pieces of the shadow maps that are drawn in this frame; for each map what its whole square holds
    void choose(std::vector<Pick>& out, const vec4 pl[6], vec3 eye, float bias, bool shadow, float maxD) const; void arrange(List& l, const std::vector<Pick>& from, const vec4* pl) const; void send(List** l, size_t n, GLuint& to); void makeLists(const Camera& cam, const vec4 pl[6]); void movers();
    // blades of grass (grass.cpp): half-metre patches on every lawn, in blocks of four metres, and a map of how far the edge of the turf is
    struct TurfPatch { float x, y, z; int8_t slope[2]; uint8_t day, pad; uint8_t tint[3], seed; }; struct TurfBlock { uint32_t first, count; vec3 lo, hi; };
    struct { Prog p, pm; GLuint vao = 0, vbo = 0, ibo = 0, dyn = 0, map = 0; vec4 r; uint32_t first[6], count[6]; std::vector<TurfPatch> patch; std::vector<TurfBlock> block; bool on = true; } turf; void loadGrass(World& w); void drawGrass(const vec4 pl[6], const Camera& c); void grassUniforms(Prog& p, const Camera& c, int unit, bool tip);
    // leaves of the ground cover (cover.cpp): half-metre patches of each plant
    struct CoverPatch { float x, y, z; int8_t dz[4]; uint8_t d[4]; uint8_t seed, tone /* yellower than usual */, leafy /* how many fallen leaves are caught in it */, kind; };
    struct { Prog p, pm; GLuint vao = 0, vbo = 0, ibo = 0, dyn = 0, tex = 0; uint32_t first[4][8], count[4][8]; std::vector<CoverPatch> patch; std::vector<TurfBlock> block; } cover; void loadCover(World& w); void drawCover(const vec4 pl[6], const Camera& c);
    GLuint texLitter = 0; vec4 litterR{0, 0, 0, 0};      // fallen leaves (seasons.cpp, litter.glsl)
    GLuint texEd[3] = {0, 0, 0}; vec4 brR; void loadEdges(World& w); void edgeUniforms(Prog& p, int unit);      // where materials meet (borders.cpp)
    struct { GLuint col = 0, dist = 0, fb = 0; Prog prog; int next = 0; bool ready = false; vec4 season; } pic; int crowns = 1;      /* 1 trees and all else, 0 no plants, 2 only trees, 3 all but trees */  void pictures(); void mirrorMaps(Prog& p, int unit);      // what the glass fronts mirror (pictures.cpp)
    GLuint texSilt = 0; vec4 slR{0, 0, 0, 0}; std::vector<uint8_t> openData; void loadSilt(World& w);      // silt, earth, feet and damp on the ground (silt.cpp, silt.glsl)
    struct { Prog p, sh; GLuint vao = 0, row = 0, bones = 0, alb = 0, nrm = 0; int n = 0; bool on = false; } folk; void loadPeople(); void sendPeople(const Camera& c); void drawPeople(Prog& p, const std::function<int(const PersonDraw&)>& range, bool head); void seePeople(const Camera& c, const vec4 pl[6]); void castPeople(const mat4& m, int map);      // people (person.cpp)
    struct PrintGroup { uint32_t first, count; vec3 lo, hi; float far; }; struct { Prog p; GLuint vao = 0, vbo = 0, tex = 0, art = 0; std::vector<PrintGroup> g; } print; void loadPrint(World& w); void drawPrint(const vec4 pl[6], const Camera& c);      // letters, maps and wear on signs (print.cpp)
    GLuint texMarks = 0; vec4 mkR; void loadMarks(World& w);      // paint, covers and repairs of the streets (area_markings.cpp, marks.glsl)
    vec4 gzR, edR, opR; GLuint texOpen = 0; void loadOpenMap(); void group(size_t proto); float reach(size_t proto, const Inst& i) const; void loadGroundMap(World& w); void loadPaving(World& w); void loadMaterials(); void loadVolumes(); void drawInst(List& l, Prog* kinds, const std::function<void(Prog&)>& ready); void buildSurface(bool ids); Prog& stillProg(int c, int band); void drawStill(const std::vector<int>& show, const std::function<float(const Chunk&)>& away, const Camera& cam); void warmStill(const Camera& cam); std::map<std::string, std::array<Prog, NCLASS * NBAND>> trials; void surface(Prog& p, const Camera& c); void placeShadows(const Camera& c); void shadows();
    struct ShadowMap { bool ok = false; long ox = 0, oy = 0 /* first texel of the square */, bx = 0, by = 0 /* the texel kept at the corner of the map */; float r = 0, z = 0; int tile = 0; } sm[4]; vec3 shL{0, 0, 0}; float shKey = -1;
};
