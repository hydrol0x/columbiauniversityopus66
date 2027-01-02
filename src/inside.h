// Buildings one can walk into. What the running program knows of an interior is a plan (assets/inside/NAME.plan, a few lines of text read at the start: hulls of the rooms, doors, windows) and a pack (assets/inside/NAME.pak: meshes, light,
// reflections, collision), which is fetched when somebody comes near and given back when they are far. Both are made by "morningside --insidelight NAME" from src/in_NAME.cpp (inside_kit.h, inside_bake.cpp); docs/INTERIORS.md tells how to write one.
#pragma once
#include "bvh.h"
#include "world.h"
struct Renderer; struct Camera; struct Ark;
namespace inside {
constexpr int OUT = -1, SUNP = 6;      // the number of the outside among the rooms; places of the sun whose bounce is baked
struct Box { vec3 lo, hi; bool has(vec3 p, float g = 0) const { return p.x > lo.x - g && p.y > lo.y - g && p.z > lo.z - g && p.x < hi.x + g && p.y < hi.y + g && p.z < hi.z + g; } };
struct Room { std::string name; std::vector<Box> hull; };
// A way from room to room or out. at: middle of its sill, on the outer face of an outside wall or in the middle of an inner one; yaw: as of the faces of buildings (0: the outside lies to the south), the way leads along local +Y from a to b.
struct Gate { char kind = 'w' /* w window, d door to the outside, o opening between rooms */; vec3 at; float yaw = 0, w = 1, h = 2, d0 = 0, d1 = 0; /* from where to where along +Y the wall is cut */ int a = OUT, b = 0; bool arch = false;
    int leaves = 0; float leafH = 2.2f, in = 0; /* of doors: how many leaves swing, their height, where they hang along +Y */ float swing = -88; /* degrees inwards; below 0 outwards, as doors open by which people have to get out in New York. 88 clears the jambs whatever the leaf hangs in. Those that open inwards; below 0: outwards in life: docs/INTERIORS.md, The threshold */ float glass = 1; /* windows: share of the light let through */ float lw = 1; /* breadth of the leaves */ bool barred = false; /* the campus has a sash of its own in this window, which is seen from within too: the room's is left out (a line `bars` in the plan) */
    vec3 to(float x, float y, float z) const { const float c = std::cos(yaw), s = std::sin(yaw); return {at.x + x * c - y * s, at.y + x * s + y * c, at.z + z}; } vec3 from(vec3 p) const { const float c = std::cos(yaw), s = std::sin(yaw); p = p - at; return {p.x * c + p.y * s, p.y * c - p.x * s, p.z}; } };
struct Plan { std::string name, title; float key = 0; /* stops by which this house comes out lighter or darker than the meter would have it (a line `key -.7` in the plan; Kit::plan.key): the chapel is dark in life */ std::vector<Room> room; std::vector<Box> yard; /* porches and courts that a neighbour or the house itself has where a hall reaches out: who stands there is outdoors (Kit::yard) */ std::vector<Gate> gate; std::vector<std::array<float, SUNP>> sun; /* of each room, for each place of the sun: the share of the sun at its windows that comes past the campus (--insideshade, lines `sun` in the plan); none: all of it, as it was traced */ Box all; int plug = -1 /* what closed the shell behind the doors and in the rooms: away when the interior is here */, dark = -1 /* what stood behind the panes: away when the eye is within */; std::vector<std::array<int, 2>> leaf; /* gate and prototype of each leaf that swings */ std::vector<std::array<int, 2>> pane; /* the same of the dark glass in such leaves: away while the true hall is seen through them */ std::vector<std::array<int, 2>> light; /* and of the fixed panes over and beside the leaves: away for an eye on their inner side */ };
bool readPlan(const std::string& text, Plan& p); std::string writePlan(const Plan& p);
const std::vector<Plan>& plans();
int roomAt(const Plan& p, vec3 q, bool* sill = nullptr);      // the room of a point, OUT if it is in none; sill: in the thickness of a wall, between a door's two sides

// ---- the world's side (inside.cpp)
void open(World& w);                       // last step of buildAll, also to be called for a world that was kept after it: reads the plans, cuts the shells at the doors and what stands in the rooms, lets the leaves of the doors swing
void ark(Ark& a, World& w);               // for a world that is cooked (cook.h): the plans, and what was found out about doors and windows from meshes that are not there any more afterwards; takes the place of open()
bool yard(vec3 p);      // outdoors, though the hull of a hall reaches there (Plan::yard)
bool within(vec3 p, Box* all = nullptr);   // inside a building that can be entered; all: a box round its interior
bool doorstep(vec3& p, float* yaw = nullptr);      // p lies in a room, or on the ground under one: moves it before the nearest door of that building, looking away from it. For who comes back after having left in there: its rooms may not be here yet, and nobody walks through walls
int hollow(vec3 p);                        // 0 no interior here, 1 one that stands, -1 one whose pack is not here yet: nobody may walk in
float leafTurn(const Gate& G, float open, float side); /* of the leaf on that side (-1, 1), radians */ float opened(vec3 p);      // how far the outer door nearest to p stands open, for tests; -1 while its house is not here
struct Goer { vec3 at, v; /* metres a second */ int player = 0 /* the number of somebody who plays: shut doors wait for their word, opens; 0: whoever comes near opens them */; bool opens = false; }; void follow(vec3 feet, float dt, const std::vector<Goer>& others = {} /* whoever else walks about: doors open for them as well */, vec3 own = {} /* how fast the walker himself goes */);          // once a frame for the walker: fetches and gives back packs, opens doors
struct Grip { vec3 at, into /* the way the palm looks */; bool pull = false; }; bool grip(vec3 feet, vec3 v, float yaw, Grip& g);      // where the hand of somebody who walks through goes on the leaf that is opening before them
// ---- doors with leaves stay shut for the walker until he opens them (interact.cpp); for everybody else they open as they come, and what has an eye opens as ever
void automatic(bool on); bool automatic();                // the old way: they open for the walker, too. On in tests and scripts, off in the window
bool before(vec3 feet, float yaw, int& plan, int& gate);  // the shut door he stands before, from either side
void ask(int plan, int gate, vec3 feet);                  // he opens it: one leaf of two, and it shuts again by itself, never on anybody
bool asking(vec3 feet, vec3& way, float& step);           // he has just done so. way: to the leaf, or to its handle if he pulls; step: 1 he has to step up to it, -1 it swings towards him and he stands where it needs room
int opens();                                               // the player has just set a door going: the others are told (interact.cpp)
bool aside(vec3 feet, vec3& way);                          // a leaf that somebody opens waits for him who stands there: way is where he makes room
float yields(vec3 feet, vec3 way);                         // how fast he may go on (way: where to, of length 1) while the leaf he has pulled swings towards him: 1 as he likes, below 0 a step back
vec3 led(vec3 p, vec3 d);                                // so much sideways, for who walks at the door he has opened and would catch on its jamb
vec3 barred(vec3 from, vec3 to);                          // a shut leaf is as good as a wall
struct Shut { vec3 at; float wide; bool opens = false; /* no: it has just been set going */ }; std::vector<Shut> shuts();      // doors that have fallen shut, or begun to open, since this was last asked for: sound_world.cpp
const Bvh* solid();                        // walls and furniture of the building one is near, or none: Bvh::also of the walker's mesh
void settle(vec3 eye);                     // waits until everything near is there (stills and tests)
bool heard(vec3 ear, vec3& door, float& open, float* deep = nullptr /* metres from the outer side of that door's opening */);      // is the ear inside, and where and how far open is the door by which sound comes in
bool shutBy(vec3 p, vec3 way);      // does somebody who goes that way push against a shut door?
extern float gDoorTime;      // seconds a leaf takes to open, for a film; 0 as in the window
float shutBetween(vec3 a, vec3 b);      // 0 .. 1: how far shut the doors are that lie on the straight way from a to b; a window is always shut. The walls of solid() have a hole there, whatever the leaves do
struct Leaf { int plan = -2 /* -1: hangs on no door */, gate = 0; float side = 1, turn[4] = {0, 0, 1, 0}; }; bool swung(vec3 lo, vec3 hi, Leaf& l);      // does something printed that lies there turn with an open leaf now? round which place and by how much (cosine, sine)
void hold(float doors);                    // stills: how far the doors stand open, -1 by who is near
// ---- the renderer's side
vec2 half(); float quick();                               // for camera.glsl: how much less the meter makes up for a dark or light corner of a room (0 out of doors), and how light the room is on the whole
float lit(); vec3 white(); /* what the camera multiplies the colours with to take the lamps of the room one is in for half as white; 1 out of doors */                                             // 1: the eye is in a room, 0: it is not (gliding over)
float held(float h);                                     // from which brightness on light is held back while frames are put together (taa.frag): higher in a room, where lamps make white paper far brighter than anything outside at night
bool rests(float hour, float el, float day); void markPanes(const World& w); int burnsPane(size_t id, float hour, float el, float day);      // burning.inl: 1 the room behind that pane (rooms.h) burns after dark, 0 it does not, -1 as it comes
float bright();                                          // which share of the dimming that night has outside a room with burning lamps is spared, 0 to 1
float key();                                             // stops by which the meter of the camera is raised in the room where the eye is: a white room is not to come out as grey as a dark one
void begin(Renderer& r, const Camera& c, vec4 pl[6]);     // what can be seen; from within, the world outside is narrowed to what doors and windows show
void cast(Renderer& r, const mat4& m, int map, const mat4* part = nullptr);           // into a shadow map
void draw(Renderer& r, const Camera& c);
bool calm();                                             // rays that look for what a floor of the room mirrors pass over its lamps (ssr.frag): the few that meet one make blots
bool gleams();                                           // at the full setting the lamps of the room where the eye is are mirrored by a pass of their own (gleam.frag)
void glass(Renderer& r);                                  // that, and clear panes, over the lit picture
void windows();                                         // clear panes of windows that show the true room to those outside
void end(Renderer& r);
void tread(vec3 at, float yaw, int foot);      // somebody treads there: who comes in out of rain or snow leaves some wet prints behind the door
struct Spill { vec3 at, way, power; /* radiance times area, in the units of the picture */ float half; }; std::vector<Spill> spill(Renderer& r, vec3 eye);      // light that falls out of doors at night, for the light pass (sendCarLamps)
// ---- tools (inside_bake.cpp, not in the browser)
int bakeOne(const std::string& name, const std::string& dir);      // --insidelight NAME: traces the light and writes plan and pack
int shadeAll(const Bvh& campus, const World& w, const std::string& dir, const std::string& only);      // --insideshade NAME or all: which part of the sun comes past the campus to the windows of each room, written into the plans
int sizes();      // --insidelight sizes: how large every pack is, whole and as a telephone reads it
bool drawing(World& w, const std::string& name); bool prepare(World& w, const std::string& name);      // --inside NAME VIEWS DIR: the interior alone on a bare plain, without the campus; traced roughly unless its pack is newer than its source (RAYS=fine: as for the pack)
// ---- the pack
struct GVtx { int16_t p[3]; uint8_t mat, a0; int16_t n[2], uv[2]; uint8_t c[3], a1; uint16_t dayL; uint8_t dayC[2]; uint16_t lampL; uint8_t lampC[2]; uint8_t sun[SUNP]; uint8_t ao, a2; }; static_assert(sizeof(GVtx) == 36, "interior vertex");
struct Part { int room = 0; vec3 org; float unit = 0; std::vector<GVtx> v; std::vector<uint32_t> i; std::vector<uint32_t> pid; std::vector<std::array<uint32_t, 2>> par; };      // fixed things of a room, light in every corner; pid, par: while it is being divided (inside_pack.cpp)
struct Thing { std::string name; float reach[3] = {9, 25, 1e9f}; float R = 1; float unit = 0; std::vector<GVtx> v; std::vector<uint32_t> i; uint32_t first[3] = {}, count[3] = {}; int nlod = 1; bool moves = false; /* a part of a train (train.h): told by its name, not written */ };
struct Put { int thing = 0, room = 0; vec3 p; float yaw = 0, scale = 1; uint8_t c[4] = {255, 255, 255, 0}; uint32_t day[12] = {}, lamp[12] = {}; uint8_t sun[SUNP] = {}; };      // light on six sides, at two heights
constexpr int ENV = 64, ENVL = 5; constexpr int envSize() { int n = 0; for (int l = 0; l < ENVL; l++) n += (ENV >> l) * (ENV >> l); return n; }
struct Mirror { Box box; vec3 at; float sunPart = 0 /* the sun's bounce as a share of the daylight, by place */; float sun[SUNP] = {}; float mean[2] = {1, 1}; std::vector<uint32_t> day, lamp; };      // what a room looks like from its middle, blurred level by level, octahedral
struct Grid { vec3 org, cell; int n[3] = {0, 0, 0}; struct C { uint32_t day, lamp; int8_t dd[3], ld[3]; uint8_t sun[SUNP]; }; std::vector<C> c; };      // light in the air, for whoever walks there
constexpr float SUNK = .25f;      // the largest bounce of the sun that is kept, as a share of its light square to the beam / pi
// The sun's bounce in one byte. A dim ceiling over a sunlit floor has a ten thousandth of what the wall beside the sunlight has: by the square root that was level 2 or 3 of 255, and it lay in steps on the plaster.
inline float sunBack(uint8_t c, float k) { const float x = c / 255.f * (c / 255.f); return k > 0 ? x * x * k : x * SUNK; } inline uint8_t sunCode(float v, float k) { const float x = std::sqrt(v / (k > 0 ? k : SUNK)); return uint8_t(clampf((k > 0 ? std::sqrt(x) : x) * 255 + .5f, 0, 255)); }
// A chair that stands at a table and can be drawn out: things of the room that are drawn elsewhere than they were laid (chairs in inside.cpp)
struct Chair { int site = -1; uint32_t put = 0; vec3 at /* as it was laid, on the floor */; float yaw = 0 /* where one looks who sits on it */, edge = 0 /* from there to the edge of the table */, high = .46f /* of the seat */, top = .75f /* of the table */; bool hall = false /* of a dining hall */; vec3 fwd() const { return {std::cos(yaw), std::sin(yaw), 0}; } vec3 seat() const { return at + fwd() * (edge - IN) + vec3{0, 0, high}; } vec3 out() const { return at + fwd() * (edge - OUT_) + vec3{0, 0, high}; } static constexpr float IN = .27f, OUT_ = .66f /* the hips from the edge: at the table, and as one sits down */; };
bool chairBefore(const Bvh& col, vec3 feet, float yaw, const std::function<bool(vec3)>& taken, Chair& c);      // the one a walker who looks that way would take
bool chairAt(const Bvh& col, vec3 seat, Chair& c);      // the one on which somebody sits there
void chairTo(const Chair& c, float back, bool now);      // it stands so far back from where it was laid; slowly, or now
enum Lies : uint8_t { NOTHING, LAPTOP, BOOK, NOTES }; struct Place { Chair chair; int room = 0; uint8_t lies = NOTHING /* on the table before it */; };
const Bvh* wallsOf(int site); int laid(int site); /* how many things stand in that house; 0: it is not here */ bool placeAt(const Bvh& col, int site, int n, Place& p);      // is thing n a chair at a table where somebody could sit, whatever lies there? For sitters.cpp, which asks for some in every picture
int siteAt(vec3 p, int& room);      // the house whose room p lies in, -1: none
std::vector<Chair> chairsFree(const Bvh& col, bool others = false /* those that are not */);      // all that can be had in the houses that are here (tests)
struct Laid { std::string name; vec3 at /* on the floor */; float yaw = 0; vec3 lo, hi /* its box, as it is turned */, fwd{0, 0, 0} /* where one looks who sits on it, by the back that is drawn; none: it has none */; bool seat = false /* by its name */, taken = false /* a coat hangs on it, or its place at the table is taken */; }; std::vector<Laid> laidAll(int site);      // all that stands in a house, for the test of its seats
struct Seat { vec3 p /* under the hips */, front /* the ground before it */; float yaw = 0; bool tight = false /* no room to stand there */; }; bool seatBefore(const Bvh& col, vec3 feet, float yaw, const std::function<bool(vec3)>& taken, Seat& s);      // the seat of a house, with a back and not at a table (Chair), that a walker who looks that way would take
bool seatNot(vec3 p, float yaw);      // in a house: this is a table, or the back of this seat is not at his back, or a wall is before his face
bool chairHere(const Bvh& col, vec3 p, float floor, const vec3* feet = nullptr /* where they would rest: not on a chair or a table, or whoever stands on one sits down on the next */);      // in a house: one of those at a table stands at this place, or it is higher over the floor one stands on than any seat. On neither does one sit as on a wall
bool books(const Chair& c);      // is there a book to be had in that house: one of those that lie open on its tables
void bookTo(const Chair& c, uint32_t who);      // it lies open before whoever sits there, for this picture and some more
void chairs(vec3 eye, vec3 looks, float dt);      // they move; and those nobody sits on stand as they were laid when nobody looks
struct Pack { std::vector<Part> part; std::vector<Thing> thing; std::vector<Put> put; std::vector<Mirror> mirror; Grid grid; std::vector<vec3> colV; std::vector<uint32_t> colM; std::vector<uint8_t> pic; /* a square picture that only this house has, as tools/cook_figures.cpp writes it (F_PICTURE): colour, and height in its alpha */ float lampsByDay = 1, sunK = 0 /* scale of the sun's bounce: the brightest there is, kept by its fourth root; 0: packs from before 25 December 2026, square root and SUNK */; std::vector<float> pale; /* of each room: how much of the light its surfaces throw back on average (not in the file) */ struct Air { float day = 0, lamp = 0, sun[SUNP] = {}; }; std::vector<Air> air; /* light in the middle of the air of each room, without the lamps themselves: InsideArt::level (not in the file) */ };
// Surfaces are divided until light can be told along them. A pack holds the undivided mesh and one bit for every edge and round, so the corners in between cost only their light, and that only as far as it differs from the mean of the two ends.
void places(Part& p);                                                   // numbers the places where corners stand
int divide(Part& p, const std::function<bool(uint32_t, uint32_t)>& want);      // one round: asked once for every edge between two places whether it is to be halved; how many were
struct Made { uint32_t v = 0, i = 0; int rounds = 0; std::vector<uint8_t> bits; std::vector<uint32_t> base; };      // how a part was divided: corners and indices before, rounds, the answers, the undivided triangles
void leaveBars(const Plan& p, Part& a);      // takes the sashes of barred windows out of a room
std::vector<uint8_t> writePack(const Pack& p, const std::vector<Made>& how); bool readPack(const std::vector<uint8_t>& d, Pack& p); void asKept(GVtx& g);      // rounds the light to the steps of the file
void firstUse(std::vector<GVtx>& v, std::vector<uint32_t>& i);      // corners in the order in which the triangles name them, as the file wants them
size_t cardBytes(const Pack& p);      // what the graphics card will hold of it
constexpr int TELEPHONE = 4; extern int gLighter;      // for telephones: how many of the last rounds in which surfaces were divided for their light are left out when a pack is read (0: none, TELEPHONE: all four that follow the light; the even cells stay), and above 0 the closest version of large things that stand about four times or more
struct Unpack { std::vector<uint8_t> d; int less = gLighter; Pack p; bool step(); /* about a millisecond of work; false when done */ bool bad = false; size_t left() const { return d.size() - at; } /* bytes not yet read */ size_t parts() const { return stage > 3 && stage < 20 ? p.part.size() : stage ? size_t(k) : 0; } /* so many are whole */ Unpack(); ~Unpack(); Unpack(Unpack&&) noexcept; Unpack& operator=(Unpack&&) noexcept;
private: struct Work; std::unique_ptr<Work> w; size_t at = 0; int stage = 0, k = 0, r = 0; size_t bit = 0, next = 0; uint32_t all = 0; bool headed = false, laid = false; vec3 low{0, 0, 0}; float unit = 0; Made how; std::vector<uint8_t> tmp, late; bool bit1(); bool take(void* to, size_t n); int pour(std::vector<uint8_t>& o); bool stream(std::vector<uint8_t>& o); bool lay(std::vector<GVtx>& v, size_t room); bool list(std::vector<uint32_t>& i, size_t corners); };
// Light is kept as brightness on a logarithmic scale and two shares of colour.
inline uint16_t lightCode(vec3 c, uint8_t q[2]) { const float s = c.x + c.y + c.z; if (s < 1e-5f) { q[0] = q[1] = 85; return 0; } q[0] = uint8_t(clampf(c.x / s * 255 + .5f, 0, 255)); q[1] = uint8_t(clampf(c.z / s * 255 + .5f, 0, 255)); return uint16_t(clampf((std::log2(s) + 17) * 64 + .5f, 1, 2047)); }
inline vec3 lightOf(uint16_t l, const uint8_t q[2]) { if (!l) return {0, 0, 0}; const float s = std::exp2(l / 64.f - 17), r = q[0] / 255.f, b = q[1] / 255.f; return {s * r, s * std::max(0.f, 1 - r - b), s * b}; }
vec3 sunSpot(int k); void sunMix(vec3 dir, float w[SUNP]);      // the places of the sun, and the shares of a direction
}
