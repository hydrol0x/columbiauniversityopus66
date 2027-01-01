#include "cook.h"
#include "blocks4.h"
#include "rooms.h"
#include "kept.h"
#include "render.h"
#include "inside.h"
#include "stb_image.h"
#include "stb_dxt.h"
#include <algorithm>
#include <cstring>
#include <unordered_map>
std::vector<Room> gRooms;
void keepsRooms(kept::File& f) {      // handed on by itself, before the world: the renderer wants the rooms together with the materials
    if (f.writing) for (auto& r : gRooms) { auto [x0, w, z0, h, depth, dir, pic, flip, use, paint, storey, seed, glass, at, out, hall, always, film] = r; memset(static_cast<void*>(&r), 0, sizeof r); r.x0 = x0; r.w = w; r.z0 = z0; r.h = h; r.depth = depth; r.dir = dir; r.pic = pic; r.flip = flip; r.use = use; r.paint = paint; r.storey = storey; r.seed = seed; r.glass = glass; r.at = at; r.out = out; r.hall = hall; r.always = always; r.film = film; }      // nothing between the members
    f(gRooms);
}
namespace {
// Pictures of rooms in the order of the texture; a small one takes half a layer. tools/cook_rooms.py writes their measures into assets/textures/rooms/rooms.txt
const char* const kPic[] = {"office2", "prof", "classroom", "seminar", "lab", "studio", "openoffice", "stacks", "reading", "corridor", "lounge", "stonelobby", "vestibule", "goldlobby", "cafe", "greathall", "marblehall", "libraryhall", "oakhall", "whitelobby",
    "quickmeal", "bistro", "diner", "grocery", "drugstore", "boutique", "bookshop", "wineshop", "bankhall", "salon", "hamhall", "mathroom", "oldclass", "scholar", "dept", "narrow", "gradroom",
    "cell0", "cell1", "living0", "living1", "living2", "bedroom", "kitchen", "dining", "study", "dorm0", "dorm1", "dorm2", "stairs", "houselobby"};
enum { OFFICE2, PROF, CLASSROOM, SEMINAR, LAB, STUDIO, OPENOFFICE, STACKS, READING, CORRIDOR, LOUNGE, STONELOBBY, VESTIBULE, GOLDLOBBY, CAFE, GREATHALL, MARBLEHALL, LIBRARYHALL, OAKHALL, WHITELOBBY, QUICKMEAL, BISTRO, DINER, GROCERY, DRUGSTORE, BOUTIQUE, BOOKSHOP, WINESHOP, BANKHALL, SALON, HAMHALL, MATHROOM, OLDCLASS, SCHOLAR, DEPT, NARROW, GRADROOM, WIDE, CELL0 = WIDE, CELL1, LIVING0, LIVING1, LIVING2, BEDROOM, KITCHEN, DINING, STUDY, DORM0, DORM1, DORM2, STAIRS, HOUSELOBBY, PICS };
struct Pic { float W = 4, D = 5, H = 3, gl = 1, gd = 1; }; Pic gPic[PICS];
const int LAYERS = WIDE + (PICS - WIDE + 1) / 2, TW = 1024, PER = TW / 3;      // table: a row for the pictures, rows of rooms with three values each, rows of lamps
int layerOf(int p) { return p < WIDE ? p : WIDE + (p - WIDE) / 2; }
int halfOf(int p) { return p < WIDE ? 0 : 1 + (p - WIDE) % 2; }
float fr(float x) { return x - std::floor(x); }
float hash11(float p) { p = fr(p * .1031f); p *= p + 33.33f; p *= p + p; return fr(p); }      // as in shaders/frame.glsl
float u01(size_t id, int k) { return hashf(int(id), 7001 + k * 131); }
void readPics() {
    static bool done = false; if (done) return; done = true; std::string t = readText(assetPath("assets/textures/rooms/rooms.txt")); const char* s = t.c_str(); char n[64]; Pic q; int used = 0;
    while (sscanf(s, " %63s %f %f %f %f %f%n", n, &q.W, &q.D, &q.H, &q.gl, &q.gd, &used) == 6) { s += used; for (int k = 0; k < PICS; k++) if (!strcmp(n, kPic[k])) gPic[k] = q; }
}
struct Win { int bld; int yaw; float pl, x0, x1, z0, z1, seed; bool door; float foot; std::vector<Inst*> q; vec3 at; float dir; };
}
float roomBusy(RoomUse u, float h) {
    static const float T[R_USES][9][2] = {      // hour, share. Offices and classrooms as in films made between nine in the morning and nine at night, the rest is a guess at student life
        {{0, .05f}, {5, .04f}, {7.5f, .16f}, {9.5f, .55f}, {17, .66f}, {18.5f, .52f}, {20, .30f}, {22, .14f}, {24, .05f}},
        {{0, .04f}, {6, .04f}, {8, .35f}, {9.5f, .62f}, {18, .72f}, {20.5f, .60f}, {21.7f, .22f}, {23, .07f}, {24, .04f}},
        {{0, .24f}, {4, .13f}, {7, .22f}, {9.5f, .70f}, {17, .76f}, {19, .62f}, {21, .46f}, {23, .32f}, {24, .24f}},
        {{0, .75f}, {2, .45f}, {6, .40f}, {8.5f, .85f}, {12, .92f}, {18, .97f}, {21, .97f}, {23, .90f}, {24, .75f}},
        {{0, .46f}, {1.5f, .32f}, {3, .15f}, {5.5f, .06f}, {8, .10f}, {15, .05f}, {17.5f, .46f}, {22, .54f}, {24, .46f}},
        {{0, .18f}, {2, .06f}, {5, .03f}, {7, .18f}, {9, .14f}, {16, .20f}, {18.5f, .42f}, {21.5f, .36f}, {24, .15f}},
        {{0, .97f}, {24, .97f}, {24, .97f}, {24, .97f}, {24, .97f}, {24, .97f}, {24, .97f}, {24, .97f}, {24, .97f}},
        {{0, 1}, {24, 1}, {24, 1}, {24, 1}, {24, 1}, {24, 1}, {24, 1}, {24, 1}, {24, 1}}};
    h = std::fmod(h + 24, 24.f); auto& t = T[u]; for (int k = 1; k < 9; k++) if (h <= t[k][0]) return t[k][0] > t[k - 1][0] ? mixf(t[k - 1][1], t[k][1], (h - t[k - 1][0]) / (t[k][0] - t[k - 1][0])) : t[k][1]; return t[8][1];
}
static vec3 homeLamp(float s) { return s < .52f ? mix(vec3{1, .60f, .27f}, vec3{1, .72f, .42f}, s / .52f) : s < .82f ? mix(vec3{1, .78f, .52f}, vec3{1, .88f, .70f}, (s - .52f) / .30f) : vec3{.90f, .97f, 1}; }      // bulbs of 2700 K, warm white, a few cold tubes or screens; as in shaders/facade.glsl
// Lit windows after dark as rooms and not as cold oblongs: warm lamps in homes, at work tubes of one colour for a whole house with a desk lamp here and there, stairs alike from cellar to roof, few rooms bright and many low. Off until the owner has chosen: ON=nightrooms, or "set nightrooms 1" in a list of pictures. The shader reads the switch from a free cell of the table (gEve in shaders/rooms.glsl)
int gShopDay = 0;      // 1: rooms of shops a stop lighter by day ("shopday"); off, they are as dark as in photographs of 2012 and 2024
int gNightRooms = 0; static float gEve = 0;      // gEve: 0 by day, 1 once the lamps in the street burn
static vec3 kelvin(float k) { static const float T[6][4] = {{2600, 1, .67f, .34f}, {2900, 1, .765f, .45f}, {3200, 1, .83f, .55f}, {3600, 1, .895f, .68f}, {4200, 1, .95f, .84f}, {5400, .95f, 1, 1.04f}}; k = clampf(k, 2600, 5400); int i = 0; while (i < 4 && k > T[i + 1][0]) i++; const float f = (k - T[i][0]) / (T[i + 1][0] - T[i][0]); return {mixf(T[i][1], T[i + 1][1], f), mixf(T[i][2], T[i + 1][2], f), mixf(T[i][3], T[i + 1][3], f)}; }      // as an eye used to about 4300 K sees them; in the picture 4200 is white
static vec3 eveningLamp(const Room& r, size_t id) {
    const float house = 2900 + 55.f * float(r.paint >> 3), c = u01(id, 5), v = u01(id, 3), n = (u01(id, 6) - .5f) * 200; const bool home = r.use == R_HOME || r.use == R_DORM;
    if (r.use == R_STAIR) return kelvin(house) * (home ? .50f : .62f);
    if (home) { const float lum = .15f + .48f * v + .70f * v * v * v * v; if (r.use == R_DORM && c > .97f) return (u01(id, 6) < .5f ? vec3{.30f, .24f, 1} : vec3{.85f, .25f, .75f}) * (.10f + .2f * v);      /* a strip of coloured light over a bed: three in forty in a photograph of December 2026 */ return kelvin(c < .74f ? 2650 + 480 * c : c < .94f ? 3250 + n : 4300 + n) * lum; }
    if (r.use == R_OFFICE && c < .22f) return kelvin(2750 + n) * (.12f + .22f * v);      // the desk lamp only
    return kelvin(c < .82f ? house + n * .6f : c < .95f ? 3300 + n : 4500) * (.24f + .50f * v * v);
}
vec3 roomLamp(const Room& r, size_t id, bool dated, float hour, float lit, int plan) {
    const float eve = gEve, e = r.seed * 911 + 1; const bool home = r.use == R_HOME || r.use == R_DORM; float on, lum = 1;
    if (!dated && r.film) { const float t = smoothstep(.42f, .6f, lit); on = hash11(e * 1.93f) >= 1 - lit * mixf(.5f, 1, t) && (!home || hash11(e * 5.1f) >= .45f) ? 1.f : 0.f; lum = .5f + .8f * hash11(e * 4.7f); }      // as the films had it: buildings were given seeds for that
    else { const float busy = roomBusy(r.use, hour + (u01(id, 2) - .5f)), own = u01(id, 1), all = u01(size_t(r.storey), 11); on = r.always || (r.storey ? (all < busy ? own < .86f : own < .10f) : own < busy) ? 1.f : 0.f; if (plan >= 0) on = float(plan); const float v = u01(id, 3); lum = home ? .13f + 1.2f * v * v * v : r.use == R_STAIR ? .55f + .3f * v : r.use == R_LOBBY ? .72f + .2f * v : .34f + .42f * v * v; if (r.use == R_OFFICE && u01(id, 4) < .18f) lum *= .28f; }      // a desk lamp only
    const bool new_ = gNightRooms && eve > 0 && r.use != R_LOBBY; if (on < .5f) return new_ && r.use == R_STAIR ? eveningLamp(r, id) * eve : vec3{0, 0, 0}; const float c = u01(id, 5); vec3 t = home ? homeLamp(r.use == R_DORM ? c : c * .9f) : c < .35f ? vec3{1, .92f, .82f} : c < .85f ? vec3{1, .97f, .92f} : vec3{.93f, .99f, 1.06f}; if (r.use == R_LOBBY) t = {.97f, .98f, 1}; return new_ ? mix(t * lum, eveningLamp(r, id), eve) : t * lum;      // 2700 K at home, 3500 to 4000 K at work, as an eye used to about 4300 K sees them
}
void assignRooms(World& w) {
    readPics(); const double t0 = nowSeconds(); gRooms.assign(1, Room());
    static const int kWork[] = {1084846 /* Hamilton */, 1059497 /* International Affairs */, 1084028 /* St Luke's */, 1085867, 1084470, 1089411, 1085355, 1000000};
    static const char* const kNames[] = {"Butler Library", "Lerner", "Pulitzer", "Dodge", "Kent", "Lewisohn", "Philosophy", "Buell", "Low Memorial", "Barnard Hall", "Chapel", "Casa Italiana", "Earl Hall", "Fayerweather", "Avery", "Mathematics", "Milstein", "University Hall", "Schermerhorn", "Havemeyer", "Diana", "Chandler", "Altschul", "Fairchild", "Computer Science", "Northwest Corner", "Milbank", "Interchurch", "CEPSR", "Mudd", "Pupin", "Russell", "Horace Mann", "Thompson", "Zankel", "Macy", "Thorndike", "Jerome Greene", "Faculty House", "Warren Hall", "Knox", "School", "Church", "Library", "College of Education", "Center", "Synod", "Cathedral House", "Town Building", "Prentis"};
    static const char* const kTypes[] = {"Church", "School", "Library", "College", "Hospital", "Office", "Station", "Club", "Monument"};
    static const char* const kDorm[] = {"Hartley", "Wallach", "Furnald", "Carman", "John Jay Hall", "Broadway Residence", "Schapiro Hall", "River Hall", "Ruggles", "Hewitt", "Brooks", "Reid Hall", "Sulzberger", "Plimpton", "Elliott", "McBain", "Hogan", "Watt", "East Campus", "Wien", "47 Claremont", "Woodbridge", "Nussbaum", "Harmony Hall", "Bancroft", "Whittier", "Grant Hall"};
    static const char* const kLab[] = {"Pupin", "Mudd", "Havemeyer", "Chandler", "Fairchild", "Northwest Corner", "CEPSR", "Altschul", "Computer Science"};
    static const char* const kNew[] = {"Mudd", "Fairchild", "Northwest Corner", "CEPSR", "Altschul", "Computer Science", "International Affairs", "Jerome Greene", "Warren", "Uris", "Lerner", "Diana", "Milstein", "University Hall", "Interchurch"};
    auto any = [](const std::string& s, const char* const* a, size_t n) { for (size_t k = 0; k < n; k++) if (s.find(a[k]) != std::string::npos) return true; return false; };
#define ANY(s, a) any(s, a, sizeof a / sizeof a[0])
    struct Kind { RoomUse use; bool modern; };      // of a building
    auto kindOf = [&](const Building& b) -> Kind { const bool neu = b.year > 1955 || ANY(b.name, kNew); if (ANY(b.name, kDorm)) return {R_DORM, neu}; bool work = ANY(b.name, kNames) || ANY(b.type, kTypes); for (int k : kWork) work |= b.bin == k; if (!work) return {R_HOME, neu}; if (b.name.find("Library") != std::string::npos) return {R_LIBRARY, neu}; return {ANY(b.name, kLab) || b.bin == 1000000 ? R_LAB : R_OFFICE, neu}; };
    std::vector<const Building*> near; for (auto& b : w.bld) if (!b.surf.empty() || b.hero) near.push_back(&b);
    std::vector<Kind> kind; for (auto* b : near) kind.push_back(kindOf(*b));
    const float C = 40; auto cell = [&](float x, float y) { return int64_t(std::floor(x / C)) * 100003 + int64_t(std::floor(y / C)); }; std::unordered_map<int64_t, std::vector<int>> grid;
    for (size_t k = 0; k < near.size(); k++) { auto* b = near[k]; for (float x = std::floor((b->lo.x - 1) / C) * C; x < b->hi.x + 1; x += C) for (float y = std::floor((b->lo.y - 1) / C) * C; y < b->hi.y + 1; y += C) grid[cell(x, y)].push_back(int(k)); }
    std::vector<Win> win; size_t homes = 0;
    for (size_t k = 0; k < w.protos.size(); k++) {
        Proto& P = w.protos[k]; if (P.vehicle || P.tree || w.inst[k].empty()) continue;
        const bool door = P.name.find("door") != std::string::npos || P.name.find("gate") != std::string::npos; bool pane = false, bay = false; std::vector<const Vtx*> gv; for (auto& v : P.lod[0].v) if (v.mat == M_GLASS) { pane = true; const float n = unpackN(v.n).y; if (n < -.98f) gv.push_back(&v); else if (n < .98f) bay = true; } if (!pane) continue;      // panes with two faces are fine, bays are not
        for (auto& q : w.inst[k]) {
            if (q.ex[0] || q.ex[1] || q.ex[2]) continue; auto g = grid.find(cell(q.p.x, q.p.y)); if (g == grid.end()) continue; int best = -1; float area = 1e18f;
            for (int i : g->second) { auto* b = near[size_t(i)]; if (q.p.x < b->lo.x - 1 || q.p.x > b->hi.x + 1 || q.p.y < b->lo.y - 1 || q.p.y > b->hi.y + 1) continue; float a = (b->hi.x - b->lo.x) * (b->hi.y - b->lo.y); if (a < area) { area = a; best = i; } }
            if (best < 0) continue; const RoomUse bu = kind[size_t(best)].use; if (bu == R_HOME || bu == R_DORM) { q.ex[0] = 255; homes++; } if (bay || gv.empty()) continue;
            float x0 = 1e9f, x1 = -1e9f, z0 = 1e9f, z1 = -1e9f, y = 0; for (auto* v : gv) { const float x = v->p.x * q.scale + v->u * q.hw, z = v->p.z * q.scale + v->v * q.hh; x0 = std::min(x0, x); x1 = std::max(x1, x); z0 = std::min(z0, z); z1 = std::max(z1, z); y = v->p.y * q.scale; }
            if (x1 - x0 < .25f || z1 - z0 < .3f || x1 - x0 > 16) continue; const float c = std::cos(q.yaw), s = std::sin(q.yaw), a = q.p.x * c + q.p.y * s, xm = (x0 + x1) / 2;
            Win o; o.bld = best; o.dir = q.yaw; float d = q.yaw * 180 / PI; d -= 360 * std::floor(d / 360); o.yaw = int(d + .5f) % 360; o.pl = q.p.x * s - q.p.y * c; o.x0 = a + x0; o.x1 = a + x1; o.z0 = q.p.z + z0; o.z1 = q.p.z + z1; o.seed = q.seed; o.door = door; o.foot = o.z0; if (door) for (auto& v : P.lod[0].v) o.foot = std::min(o.foot, q.p.z + v.p.z * q.scale + v.v * q.hh); o.q = {&q}; o.at = {q.p.x + xm * c - y * s, q.p.y + xm * s + y * c, q.p.z + (z0 + z1) / 2}; win.push_back(std::move(o));
        }
    }
    std::vector<std::vector<int>> by(near.size()); for (size_t k = 0; k < win.size(); k++) by[size_t(win[k].bld)].push_back(int(k));
    std::vector<int> order; for (size_t k = 0; k < near.size(); k++) if (!by[k].empty()) order.push_back(int(k));
    auto far = [&](int k) { auto* b = near[size_t(k)]; const float dx = std::max({b->lo.x - 120, -120 - b->hi.x, 0.f}), dy = std::max({b->lo.y - 260, -270 - b->hi.y, 0.f}); return dx * dx + dy * dy; }; std::sort(order.begin(), order.end(), [&](int a, int b) { const float x = far(a), y = far(b); return x != y ? x < y : a < b; });      // the campus first: there are numbers for 65534 rooms
    static const std::vector<int> Q[R_USES][2] = {{{PROF, SCHOLAR, CELL1, NARROW, OFFICE2, DEPT, GRADROOM, CELL0}, {OFFICE2, OPENOFFICE, CELL0, CELL0}}, {{CLASSROOM, SEMINAR, MATHROOM, OLDCLASS}, {SEMINAR, CLASSROOM}}, {{LAB, LAB, OFFICE2}, {LAB, LAB, OPENOFFICE}}, {{READING, STACKS, READING}, {STACKS, STACKS, OPENOFFICE}}, {{DORM0, DORM1, DORM2}, {DORM0, DORM1, DORM2}}, {{LIVING0, LIVING1, LIVING2, BEDROOM, KITCHEN, DINING, STUDY}, {LIVING0, LIVING2, LIVING1, BEDROOM, KITCHEN, STUDY}}, {{STAIRS}, {STAIRS}}, {{STONELOBBY}, {GOLDLOBBY}}};
    size_t seen = 0, noRoom = 0;
    for (int bi : order) {
        const Kind K = kind[size_t(bi)]; const bool lives = K.use == R_DORM || K.use == R_HOME; Rng g(uint64_t(near[size_t(bi)]->bin) * 31 + 7); auto& L = by[size_t(bi)]; if (gRooms.size() + L.size() >= 65535) { noRoom += L.size(); continue; }
        // the lamps of a house were bought together: 0 is 2900 K, each step 55 more (eveningLamp). Old halls 3000 to 3600, new ones and laboratories 3400 to 4300; two are known from photographs of an evening
        const std::string& own_ = near[size_t(bi)]->name; const float hb = hash11(float(near[size_t(bi)]->bin % 9973) + .5f); const int tubes = own_.find("Philosophy") != std::string::npos ? 24 : own_.find("John Jay") != std::string::npos ? 5 : lives ? int(2 + 14 * hb) : K.modern || K.use == R_LAB ? int(9 + 17 * hb) : int(2 + 12 * hb);
        auto plane = [&](int k) { return std::make_pair(win[size_t(k)].yaw, int(std::floor(win[size_t(k)].pl / .7f))); };
        std::sort(L.begin(), L.end(), [&](int a, int b) { const Win &p = win[size_t(a)], &q = win[size_t(b)]; const auto pa = plane(a), pb = plane(b); return std::tie(pa, p.z0, p.x0, a) < std::tie(pb, q.z0, q.x0, b); });
        for (size_t i = 0; i < L.size();) {
            size_t j = i; while (j < L.size() && plane(L[j]) == plane(L[i])) j++;
            // one plane of the front: sashes and lights that sit over each other are one opening
            std::vector<Win*> o; for (size_t k = i; k < j; k++) { Win& a = win[size_t(L[k])]; bool put = false; for (size_t m = o.size(); m-- > 0 && !put;) { Win& b = *o[m]; const float ov = std::min(a.x1, b.x1) - std::max(a.x0, b.x0); if (ov > .6f * std::min(a.x1 - a.x0, b.x1 - b.x0) && a.z0 - b.z1 < .4f && a.z0 - b.z1 > -.3f && std::max(a.z1, b.z1) - b.z0 < 4.6f) { b.x0 = std::min(a.x0, b.x0); b.x1 = std::max(a.x1, b.x1); b.z1 = std::max(a.z1, b.z1); b.door |= a.door; b.foot = std::min(a.foot, b.foot); b.q.insert(b.q.end(), a.q.begin(), a.q.end()); put = true; } } if (!put) o.push_back(&a); }
            auto level = [](const Win* p) { return int(std::floor((p->z0 + p->z1) / 1.2f)); }; std::sort(o.begin(), o.end(), [&](Win* a, Win* b) { const int x = level(a), y = level(b); return x != y ? x < y : a->x0 != b->x0 ? a->x0 < b->x0 : a < b; }); i = j;
            float stair = -1e9f; if (o.size() > 24 && g.f() < .8f) { Win* s = o[size_t(g.i(int(o.size())))]; stair = (s->x0 + s->x1) / 2; }      // one column of windows lights the stairs
            std::vector<std::pair<float, int>> below, row; float belowZ = -1e9f;
            for (size_t a = 0, b; a < o.size(); a = b) {
                b = a + 1; while (b < o.size() && level(o[b]) == level(o[a])) b++; if (o[a]->z0 > belowZ + 1) { below.swap(row); row.clear(); belowZ = o[a]->z0; } int last = -1, last2 = -1; const std::string& bn_ = near[size_t(bi)]->name; const int fav = bn_.find("Mathematics") != std::string::npos ? int(MATHROOM) : bn_.find("Kent") != std::string::npos ? int(SCHOLAR) : near[size_t(bi)]->bin == 1084846 ? int(OLDCLASS) : -1;
                for (size_t k = a; k < b;) {
                    Win& f = *o[k]; const float h = f.z1 - f.z0, W1 = f.x1 - f.x0, mid = (f.x0 + f.x1) / 2, sill = h > 3.2f ? .15f : h > 2.4f ? .45f : h > 1.5f ? .75f : .95f, gz = w.groundZ(f.at.x + 1.2f * std::sin(f.dir), f.at.y - 1.2f * std::cos(f.dir)); const bool door = f.door || (f.z0 - gz < .35f && f.z0 - gz > -1.2f && h > 1.9f && W1 > 1.1f);
                    Room r; r.dir = f.dir; r.z0 = door ? std::fabs(gz - f.foot) < 1.3f ? gz : f.foot : f.z0 - sill; if (!door && r.z0 < gz && f.z0 > gz) r.z0 = std::max(r.z0, gz - .3f); r.seed = f.seed; r.at = f.at; r.out = {std::sin(f.dir), -std::cos(f.dir), 0}; const float need = f.z1 + .22f - r.z0;
                    RoomUse u = K.use; const float d = g.f(); if (K.use == R_OFFICE) u = d < (h > 2.5f || W1 > 2.2f ? .45f : .24f) ? R_CLASS : R_OFFICE; else if (K.use == R_LAB) u = d < .45f ? R_LAB : d < .62f ? R_CLASS : R_OFFICE; else if (K.use == R_LIBRARY) u = d < .78f ? R_LIBRARY : R_OFFICE; if (std::fabs(mid - stair) < .4f) u = R_STAIR; if (door) u = R_LOBBY; r.use = u; r.hall = r.always = door; r.film = !door; if (K.use == R_LAB && !door && u != R_STAIR) r.storey = near[size_t(bi)]->bin % 100000 * 64 + int(f.z0 / 3.6f) + 1;
                    // how many windows the room may have: they must be alike, near each other and, where the films show them, lit alike
                    auto lit = [&](const Win& x) { const float e = x.seed * 911 + 1; return hash11(e * 1.93f) > .61f && (!lives || hash11(e * 5.1f) >= .45f); }; size_t most = k + 1; const size_t lim = u == R_STAIR || u == R_DORM ? 1 : u == R_HOME ? 2 : u == R_OFFICE ? 3 : 5; const float gap = door ? 4.5f : 2.6f;
                    while (most < b && most - k < lim) { Win &p = *o[most - 1], &q = *o[most]; if (q.x0 - p.x1 > gap || q.door != f.door || q.x0 - p.x1 < -.05f || std::fabs(q.z0 - f.z0) > .35f || std::fabs(q.z1 - f.z1) > .5f || (!door && lit(q) != lit(f)) || std::fabs((q.x0 + q.x1) / 2 - stair) < .4f) break; most++; }
                    const float lo = std::min(f.x0 - .08f, k > a ? (o[k - 1]->x1 + f.x0) / 2 : f.x0 - 1.3f); float bestS = 1e9f, bx = f.x0, bw = W1; int bp = CELL0; size_t bn = k + 1; bool bf = false; static const std::vector<int> H[3] = {{HOUSELOBBY}, {OAKHALL, VESTIBULE, STONELOBBY}, {WHITELOBBY, GOLDLOBBY}}, own[] = {{MARBLEHALL}, {LIBRARYHALL}, {STONELOBBY}, {VESTIBULE}, {OAKHALL}, {WHITELOBBY}, {LOUNGE, OAKHALL}, {HAMHALL}}; static const std::pair<const char*, int> hall[] = {{"Low Memorial", 0}, {"Butler Library", 1}, {"Hamilton", 7}, {"Casa Italiana", 2}, {"Pupin", 3}, {"Mathematics", 3}, {"Lerner", 5}, {"Avery", 2}, {"Philosophy", 4}, {"Fayerweather", 4}, {"Computer Science", 5}, {"Mudd", 5}, {"John Jay", 6}, {"Hartley", 6}, {"Wallach", 6}, {"Furnald", 6}};
                    int which = near[size_t(bi)]->bin == 1084846 ? 7 : -1; if (door) for (auto& q : hall) if (near[size_t(bi)]->name.find(q.first) != std::string::npos) which = q.second; auto& list = door ? which >= 0 ? own[which] : H[lives ? 0 : 1 + K.modern] : Q[u][K.modern];
                    for (size_t e = k + 1; e <= most; e++) {
                        const Win& z = *o[e - 1]; const float hi = std::max(z.x1 + .08f, e < b ? (z.x1 + o[e]->x0) / 2 : z.x1 + 1.3f), span = z.x1 - f.x0;
                        for (int p0 : list) for (int tall = 0; tall < (need > 4.3f && !lives && !door ? 2 : 1); tall++) {
                            const int p = tall ? (u == R_LIBRARY ? int(GREATHALL) : g.f() < .5f ? int(STUDIO) : int(LOUNGE)) : p0; const Pic& c = gPic[p]; const float ww = clampf(c.W * g.range(.88f, 1.14f), span + .16f, hi - lo), fl = g.f();
                            float s = g.f() * .7f + 2.5f * std::max(0.f, std::fabs(std::log(ww / c.W)) - .18f) + 3 * std::max(0.f, std::log(need / c.H) - .12f) + tall * .5f; if (p == last) s += .8f; if (p == last2) s += .45f; if (p == fav) s -= .22f; for (auto& q : below) if (std::fabs(q.first - mid) < 1.5f && q.second == p * 2 + (fl < .5f)) s += .6f;
                            if (s < bestS) { bestS = s; bp = p; bw = ww; bn = e; bf = fl < .5f; const float cx = (f.x0 + z.x1) / 2 + g.range(-.35f, .35f) * (ww - span); bx = clampf(cx - ww / 2, std::max(lo, z.x1 + .08f - ww), std::max(std::max(lo, z.x1 + .08f - ww), std::min(f.x0 - .08f, hi - ww))); }
                        }
                    }
                    const Pic& c = gPic[bp]; r.pic = uint16_t(bp); r.flip = bf; r.x0 = bx; r.w = bw; r.h = std::max(need, c.H * g.range(.94f, 1.06f)); r.depth = c.D * g.range(.86f, 1.12f); r.paint = uint8_t(g.i(8) | tubes << 3); last2 = last; last = bp; if (door && (bp == MARBLEHALL || bp == LIBRARYHALL || bp == HAMHALL)) { if (bp == HAMHALL) bn = most; r.flip = false; r.w = c.W; r.depth = c.D; r.h = std::max(need, c.H); r.x0 = (f.x0 + o[bn - 1]->x1 - c.W) / 2; }      // a hall of its own stands as it was built, its middle before the door
                    row.push_back({mid, bp * 2 + bf}); const size_t id = gRooms.size();
                    for (; k < bn; k++) { r.glass += (o[k]->x1 - o[k]->x0) * (o[k]->z1 - o[k]->z0); for (Inst* q : o[k]->q) { q->ex[0] = 255; q->ex[1] = uint8_t(id & 255); q->ex[2] = uint8_t(id >> 8); seen++; } } gRooms.push_back(r);
                }
            }
        }
    }
    fprintf(stderr, "rooms: %zu behind %zu windows (%zu of homes, %zu far ones without) %.2fs\n", gRooms.size() - 1, seen, homes, noRoom, nowSeconds() - t0);
}
// the table the shader reads: after the materials a row for the pictures, then the rooms, then their lamps
void Renderer::loadRooms(std::vector<float>& m, int& rows) {
    readPics(); const int n = int(gRooms.size()), r0 = (n + PER - 1) / PER, r1 = (n + TW - 1) / TW; roomRow = M_COUNT + 1 + r0; rows = roomRow + r1; m.resize(size_t(rows) * TW * 4); auto T = [&](int x, int y) { return &m[(size_t(y) * TW + size_t(x)) * 4]; };
    for (int k = 0; k < PICS; k++) { float* q = T(k, M_COUNT); q[0] = float(layerOf(k) * 2 + 256 * halfOf(k)); q[1] = gPic[k].gl; q[2] = gPic[k].gd; q[3] = gPic[k].W; }
    static const float P[8][3] = {{1, 1, 1}, {1, .97f, .88f}, {.94f, .98f, 1}, {.93f, 1, .93f}, {1, .91f, .84f}, {.86f, .88f, .90f}, {1.04f, 1.03f, 1}, {.95f, .86f, .72f}};
    for (int k = 0; k < n; k++) { const Room& r = gRooms[size_t(k)]; const float* p = P[r.paint & 7]; const float v[12] = {r.x0, r.w, r.z0, r.h, float(r.pic) + (r.flip ? .5f : 0), r.depth, std::cos(r.dir), std::sin(r.dir), p[0], p[1], p[2], .6f + .8f * u01(size_t(k), 9) + (r.hall ? 4 : 0)}; memcpy(T((k % PER) * 3, M_COUNT + 1 + k / PER), v, sizeof v); }
    // the pictures: pairs of layers, the room by its own lamps with the distances, and by daylight with the marks
    const int w0 = web ? 512 : 1024, h0 = w0 / 2, levels = web ? 7 : 8; std::vector<size_t> at{0}; for (int l = 0; l < levels; l++) at.push_back(at[size_t(l)] + size_t(w0 >> l) * size_t(h0 >> l) * (bc ? 1 : 4)); const GLenum fmt = bc ? packedForm(true, true) : 0x8C43; std::vector<std::vector<uint8_t>> out(LAYERS * 2); const double t0 = nowSeconds();
    parallelFor(LAYERS, [&](int L) {
        std::vector<uint8_t> im[2]; for (auto& i : im) i.assign(size_t(w0) * h0 * 4, 90);
        for (int k = 0; k < PICS; k++) if (layerOf(k) == L) {
            const std::string f = assetPath(std::string("assets/textures/rooms/") + kPic[k]); int w[3] = {0, 0, 0}, h[3] = {0, 0, 0}, c; uint8_t* px[3]; const char* ext[3] = {"_l.jpg", "_d.jpg", "_z.png"}; for (int i = 0; i < 3; i++) { std::vector<uint8_t> d; px[i] = readFile(f + ext[i], d) ? stbi_load_from_memory(d.data(), int(d.size()), &w[i], &h[i], &c, 3) : nullptr; }
            const int ww = k < WIDE ? w0 : w0 / 2, ox = halfOf(k) == 2 ? w0 / 2 : 0;
            if (px[0] && px[1] && px[2] && w[0] == w[1] && w[0] == w[2]) { const int s = std::max(1, w[0] / ww); for (int y = 0; y < h0; y++) for (int x = 0; x < ww; x++) for (int i = 0; i < 2; i++) { uint8_t* q = &im[i][(size_t(y) * w0 + size_t(ox + x)) * 4]; for (int j = 0; j < 4; j++) { const uint8_t* p = px[j < 3 ? i : 2]; int sum = 0; for (int b = 0; b < s; b++) for (int a = 0; a < s; a++) sum += p[(size_t(y * h[0] / h0 + b) * w[0] + size_t(x * w[0] / ww + a)) * 3 + size_t(j < 3 ? j : i)]; q[j] = uint8_t(sum / (s * s)); } } }
            else fprintf(stderr, "picture of a room missing: %s\n", f.c_str()); for (auto* p : px) if (p) stbi_image_free(p);
        }
        for (int i = 0; i < 2; i++) { auto& o = out[size_t(L * 2 + i)]; o.resize(at[size_t(levels)]); int w = w0, h = h0; for (int l = 0; l < levels; l++) {
            uint8_t* d = &o[at[size_t(l)]]; if (!bc) memcpy(d, im[i].data(), size_t(w) * h * 4); else { uint8_t blk[64]; for (int y = 0; y < h; y += 4) for (int x = 0; x < w; x += 4) { for (int b = 0; b < 4; b++) memcpy(&blk[b * 16], &im[i][(size_t(y + b) * w + x) * 4], 16); packBlock(d, blk, true, STB_DXT_NORMAL); d += 16; } }
            if (l + 1 < levels) { std::vector<uint8_t> s(size_t(w / 2) * (h / 2) * 4); for (int y = 0; y < h / 2; y++) for (int x = 0; x < w / 2; x++) for (int c = 0; c < 4; c++) { const uint8_t* p = &im[i][(size_t(y * 2) * w + x * 2) * 4 + size_t(c)]; s[(size_t(y) * (w / 2) + x) * 4 + size_t(c)] = uint8_t((p[0] + p[4] + p[w * 4] + p[w * 4 + 4] + 2) / 4); } im[i].swap(s); w /= 2; h /= 2; } } }
    });
    glGenTextures(1, &texRooms); glBindTexture(GL_TEXTURE_2D_ARRAY, texRooms); for (int l = 0; l < levels; l++) { const int w = w0 >> l, h = h0 >> l; const size_t sz = at[size_t(l) + 1] - at[size_t(l)]; std::vector<uint8_t> a; for (auto& o : out) a.insert(a.end(), o.begin() + long(at[size_t(l)]), o.begin() + long(at[size_t(l)] + sz)); if (bc) glCompressedTexImage3D(GL_TEXTURE_2D_ARRAY, l, fmt, w, h, LAYERS * 2, 0, GLsizei(a.size()), a.data()); else glTexImage3D(GL_TEXTURE_2D_ARRAY, l, GLint(fmt), w, h, LAYERS * 2, 0, GL_RGBA, GL_UNSIGNED_BYTE, a.data()); }
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_MAX_LEVEL, levels - 1); for (GLenum p : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, p, GL_CLAMP_TO_EDGE);
    fprintf(stderr, "pictures of rooms: %d, %.1f MB, %.2fs\n", int(PICS), double(at[size_t(levels)]) * LAYERS * 2 / 1048576, nowSeconds() - t0);
}
// Lamps go on and off room by room as the clock moves: one row of the table in every frame, all of them after a jump.
void Renderer::stepRooms(bool dated, float hour, float lit) {
    const int n = int(gRooms.size()), rows = (n + TW - 1) / TW; if (n < 2 || !texMat) return; gEve = clampf(look.lamps * 3000 / std::max(day.rooms, 1e-4f), 0.f, 1.f);
    { static int was = 0; if (const int now = gNightRooms + 2 * gShopDay; was != now) { was = now; roomKey = -1e9f; const float f[4] = {float(gNightRooms), float(gShopDay), 0, 0}; glBindTexture(GL_TEXTURE_2D, texMat); glTexSubImage2D(GL_TEXTURE_2D, 0, 1001, M_COUNT, 1, 1, GL_RGBA, GL_FLOAT, f); } }
    const float key = dated ? hour : -1 - lit; const bool jump = roomKey < -1e8f || (key < 0) != (roomKey < 0) || std::fabs(key - roomKey) > .1f; if (!jump && !dated) return; if (dated && world) inside::markPanes(*world);
    static std::vector<float> v; const int a = jump ? 0 : roomNext % rows, c = jump ? rows : 1; roomNext = a + 1; roomKey = jump ? key : roomKey + (key - roomKey) * .1f; v.assign(size_t(c) * TW * 4, 0); for (int k = a * TW; k < std::min(n, (a + c) * TW); k++) { const int plan = dated && world ? inside::burnsPane(size_t(k), hour, look.el, day.m.day) : -1; const vec3 l = roomLamp(gRooms[size_t(k)], size_t(k), dated, hour, lit, plan); float* q = &v[size_t(k - a * TW) * 4]; q[0] = l.x; q[1] = l.y; q[2] = l.z; q[3] = plan < 0 ? 1 : 2; }      // 2: facade.glsl does not draw again whether somebody is in
   
    glBindTexture(GL_TEXTURE_2D, texMat); glTexSubImage2D(GL_TEXTURE_2D, 0, 0, roomRow + a, TW, c, GL_RGBA, GL_FLOAT, v.data());
}
// How bright the picture was (lum.frag, log2) is laid into a free cell of the table that the shader of the rooms reads (eyeKeeps in rooms.glsl). After dark the eye opens before a wall that no lamp reaches, and a lit window in it would burn white: there the rooms are seen dimmer, as they are when one stands before them.
// The number never leaves the graphics card: reading it back made every frame wait, even three frames late.
void Renderer::eyeOnRooms(GLuint f) {
    static GLuint to = 0; if (!texMat || !roomRow || !gCan.float32) return; if (!to) { glGenFramebuffers(1, &to); glBindFramebuffer(GL_FRAMEBUFFER, to); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, texMat, 0); }
    glBindFramebuffer(GL_READ_FRAMEBUFFER, f); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, to); glBlitFramebuffer(0, 0, 1, 1, 1000, M_COUNT, 1001, M_COUNT + 1, GL_COLOR_BUFFER_BIT, GL_NEAREST);
}
void hallPane(World& w, vec3 p, float yaw, float hw, float hh, float seed) {
    if (w.proto("hall_doorpane") < 0) { Proto q; q.name = "hall_doorpane"; q.nlod = 1; q.dist[0] = 1e9f; q.radius = 1.6f; q.shadow = false; MeshBuilder b; b.quad({-1, 0, -1}, {1, 0, -1}, {1, 0, 1}, {-1, 0, 1}, M_GLASS); for (auto& v : b.v) { v.u = v.p.x; v.v = v.p.z; v.p = {0, 0, 0}; } q.lod[0].v = b.v; q.lod[0].i = b.i; w.addProto(std::move(q)); }
    w.put("hall_doorpane", p, yaw, hw, hh, {}, 1, seed);
}
void roomsArk(Ark& a) { a(gRooms); }
