// See places.h. Rooms are known from the plans of the interiors, which every page has; the rest is a short list, in the order in which it is asked.
#include "places.h"
#include "inside.h"
#include <array>
#include <cctype>
namespace {
struct Area { float x0, y0, x1, y1; const char* name; };
// from Broadway to Amsterdam Avenue, and what is known by name beyond them
const Area kAreas[] = {{-32, -64, 32, -28, "Low Steps"}, {-62, -90, 62, -64, "Low Plaza"}, {-118, -112, 118, -90, "College Walk"}, {-30, -212, 30, -186, "in front of Butler Library"}, {-80, -186, 60, -112, "South Lawn"}, {60, -192, 98, -138, "Van Am Quad"}, {128, -60, 192, 14, "Revson Plaza"}, {34, -24, 68, 16, "in front of St. Paul's Chapel"}, {-26, 28, 38, 64, "the Curl, Uris Hall"}, {-520, -900, -372, 340, "Riverside Park"}, {-372, 0, -345, 340, "Riverside Park"}, {-420, 372, -340, 440, "Grant's Tomb"}, {-268, -250, -152, 210, "Barnard College"}, {-24, 64, 60, 206, "North Campus"}, {-118, -270, 118, 212, "Columbia campus"}};
struct Line { float at; const char* name; }; const Line kAvenues[] = {{-138, "Broadway"}, {134.5f, "Amsterdam Avenue"}, {-236.5f, "Claremont Avenue"}}, kStreets[] = {{-351, "113th Street"}, {-271, "114th Street"}, {-192, "115th Street"}, {-104.5f, "116th Street"}, {60, "118th Street"}, {140, "119th Street"}, {217.5f, "120th Street"}, {299.5f, "121st Street"}, {379.5f, "122nd Street"}, {459, "123rd Street"}, {538, "124th Street"}};
bool has(const std::string& s, const char* w) { return s.find(w) != std::string::npos; }
void cut(std::string& s, const char* w) { if (const size_t n = strlen(w); s.size() > n && !s.compare(s.size() - n, n, w)) s.resize(s.size() - n); }
std::string lower(std::string s) { for (char& c : s) c = char(tolower(c)); return s; }
}
static std::string inRoom(const inside::Plan& p, const std::string& room) {
    std::string hall = p.title.substr(0, p.title.find(',')), brief = hall; for (auto& q : {std::array<const char*, 3>{"low", "Low Library", "Low"}, {"mudd", "Mudd Building", "Mudd"}, {"warren", "Warren Hall", "Warren"}, {"lerner", "Lerner Hall", "Lerner"}, {"law", "Greene Hall", "Greene"}, {"noco", "Northwest Corner Building", "Northwest Corner"}}) if (p.name == q[0]) hall = q[1], brief = q[2]; for (const char* w : {" Library", " Memorial", " Hall", " Building"}) cut(brief, w); const std::string r = lower(room);
    size_t d = room.size(); while (d && isalnum(uint8_t(room[d - 1]))) d--; if (d < room.size() && isdigit(uint8_t(room[d])) && room.size() - d >= 3 && room.size() - d <= 4) { const std::string before = room.substr(0, d ? d - 1 : 0); return (has(before, " ") || before.empty() || has(r, "room") || has(r, "hall") ? brief : before) + " " + room.substr(d); }      // "Room 301" of Butler Library; "Chandler 402" has its own
    for (const char* w : {"lobby", "corridor", "stair", "passage", "landing", "porch", "way ", "street", "floor", "hall of", "great hall", "entrance", "vestibule", "anteroom", "lifts", "hall", "light court", "galleries", "level ", "bridges", "oval hall", "raised room", "station", "rim"}) if (r == w || r.rfind(w, 0) == 0 || (strcmp(w, "hall") && strcmp(w, "way ") && has(r, w))) return hall;
    const size_t c = room.find(','); const std::string own = room.substr(0, c); return has(own, brief.c_str()) || has(own, " Theatre") || has(own, " Auditorium") || has(own, " Commons") || has(own, " Library") || own.size() > 18 ? own : own + ", " + hall;
}
static std::string named(vec3 p, std::string* house);
std::string placeName(vec3 p, std::string* house) { std::string s = named(p, house); for (std::string* t : {&s, house}) if (t) if (const size_t k = t->find("St Paul"); k != std::string::npos) t->insert(k + 2, "."); return s; }      // the plans of the interiors write him without the point
static std::string named(vec3 p, std::string* house) {
    const auto of = [&](const inside::Plan& q) { const std::string t = q.title.substr(0, q.title.find(',')); if (house) *house = t; return t; };
    const inside::Plan* near = nullptr; float best = 7; for (auto& q : inside::plans()) { if (p.x < q.all.lo.x - 9 || p.y < q.all.lo.y - 9 || p.x > q.all.hi.x + 9 || p.y > q.all.hi.y + 9) continue; const int r = inside::roomAt(q, p + vec3{0, 0, .9f}); if (r != inside::OUT) return of(q), inRoom(q, q.room[size_t(r)].name); for (auto& g : q.gate) if (g.kind == 'd') if (const float d = length(g.at - p); d < best) best = d, near = &q; }
    if (near && near->name == "subway") return of(*near), "at the subway stairs, 116th Street"; if (near) return "at the door of " + of(*near);
    const Line *a = nullptr, *s = nullptr; for (auto& l : kAvenues) if (std::fabs(p.x - l.at) < 17) a = &l; if (a == &kAvenues[2] && p.y < -112) a = nullptr; for (auto& l : kStreets) if (std::fabs(p.y - l.at) < 13) s = &l; const bool campus = p.x > -119 && p.x < 119 && p.y > -262 && p.y < 208; if (campus) s = nullptr;
    if (a && s) return std::string(a->name) + " at " + s->name; if (a) return a->name; if (s) return s->name; for (auto& q : kAreas) if (p.x > q.x0 && p.x < q.x1 && p.y > q.y0 && p.y < q.y1) return q.name; return "Morningside Heights";
}
int placeTest() {      // the plans are there; the list on the screen is for reading
    int bad = 0; const struct { vec3 p; const char* n; } K[] = {{{0, -98, 41.6f}, "College Walk"}, {{5, -75, 43}, "Low Plaza"}, {{-10, -40, 47.6f}, "Low Steps"}, {{-20, -150, 41}, "South Lawn"}, {{-138, -100, 40}, "Broadway at 116th Street"}, {{-135, 20, 45}, "Broadway"}, {{134, 180, 40}, "Amsterdam Avenue"}, {{160, -20, 45}, "Revson Plaza"}, {{0, 0, 51.2f}, "Rotunda, Low Library"}, {{600, 330, 20}, "Morningside Heights"}};
    for (auto& k : K) if (const std::string n = placeName(k.p); n != k.n && !has(n, k.n)) { printf("place FAIL at %.0f %.0f: %s, not %s\n", k.p.x, k.p.y, n.c_str(), k.n); bad++; }
    for (auto& q : inside::plans()) { std::string l = q.name + ":"; for (auto& r : q.room) { const std::string n = inRoom(q, r.name); l += "  " + r.name + " = " + n + ";"; bad += n.empty() || n.size() > 44; } printf("%s\n", l.c_str()); } printf("places %s\n", bad ? "FAILED" : "ok"); return bad;
}
