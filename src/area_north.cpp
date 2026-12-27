// Streets of Manhattanville and the head of Riverside Drive north of the detailed ground: heights from the lidar (tools/cook_north_z.py), roads, kerbs, pavements, yards, lawn and woods and
// the trees from tools/cook_north.py. Parked cars, lamps and markings follow by themselves.
#include "campus.h"
void riversideAdd(World& w, const char* name, const std::vector<SurfTri>& t);      // area_riverside.cpp
static Terrain::Grid oldNear, oldFar;
static float easeIn(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
void northHeights(World& w) {      // right after the terrain is read: the 4 m grid goes on to y = 1000 and takes the survey's heights north of 640 (same mix as H() of cook_north.py)
    Reader r; if (!readFile(assetPath("assets/world/north_z.bin"), r.d)) { fprintf(stderr, "missing assets/world/north_z.bin\n"); return; }
    Terrain::Grid n; n.x0 = r.get<float>(); n.y0 = r.get<float>(); n.st = r.get<float>(); n.w = r.get<int>(); n.h = r.get<int>(); n.z.resize(size_t(n.w) * n.h); for (float& z : n.z) z = r.get<int16_t>() * .01f;
    auto& g = w.terrain.nearG; oldNear = g; oldFar = w.terrain.farG; const int h = int((1000 - g.y0) / g.st) + 1; if (h <= g.h) return; g.z.resize(size_t(g.w) * h);
    for (int j = 0; j < h; j++) for (int i = 0; i < g.w; i++) { const float x = g.x0 + i * g.st, y = g.y0 + j * g.st; if (y <= 640) continue; const float a = j < oldNear.h ? oldNear.z[size_t(j) * g.w + i] : oldFar.at(x, y); const float k = easeIn(640, 656, y) * (1 - easeIn(950, 985, y)) * easeIn(-590, -560, x) * (1 - easeIn(150, 185, x)); g.z[size_t(j) * g.w + i] = k > 0 ? mixf(a, n.at(x, y), k) : a; }
    g.h = h;
}
float northShift(const World& w, float x, float y) { if (y <= 640 || oldNear.z.empty()) return 0; return (w.terrain.nearG.in(x, y) ? w.terrain.nearG.at(x, y) : w.terrain.farG.at(x, y)) - (oldNear.in(x, y) || oldNear.in(x, y - .5f) ? oldNear.at(x, y) : oldFar.at(x, y)); }      // what was baked over the old heights moves by this
bool northBox(float x, float y) { return y > 640 && y < 980 && x < 180 && x > (y < 700 ? -300 : -640); }      // here horizon.cpp leaves out its coarse land
const Json& northRiver() { static const Json N = Json::parse(readText(assetPath("assets/world/north_river.json"))); return N; }
void northJson(Json& J) {      // parkway, railway, rails and lamps of Riverside Park go on beyond its survey's end at y = 700
    const Json& N = northRiver(); auto at = [](Json& q, const char* k) -> Json* { for (auto& p : q.o) if (p.first == k) return &p.second; return nullptr; }; auto app = [&](Json* to, const Json& from) { if (to) to->a.insert(to->a.end(), from.a.begin(), from.a.end()); }; auto before = [](Json& line, const Json& add) { line.a.insert(line.a.begin(), add.a.rbegin(), add.a.rend()); };
    if (Json* P = at(J, "parkway")) for (auto& q : P->a) { Json* c = at(q, "center"); if (!c || c->a.empty() || q["lanes"].f() < 3) continue; if (q["dir"].s == "S") before(c->a[0], N["parkway"]["S"]); else app(&c->a[0], N["parkway"]["N"]); }
    app(at(J, "guardrails"), N["guardrails"]); app(at(J, "parkway_lamps"), N["lamps"]); app(at(J, "fences"), N["fences"]); if (Json* s = at(J, "shore")) if (Json* l = at(*s, "line")) if (!l->a.empty()) before(l->a[0], N["shore"]);
    if (Json* r = at(J, "rail")) if (Json* t = at(*r, "open_tracks")) for (auto& l : t->a) for (auto& q : N["tracks"].a) if (l.size() && std::fabs(l[0][0].f() - q[0][0].f()) < 2.2f && l[0][1].f() > 699) { before(l, q); break; }
}
static void more(World& w, const char* file) {
    Reader r; if (!readFile(assetPath(file), r.d)) { fprintf(stderr, "missing %s\n", file); return; }
    int n = r.get<int>(); for (int k = 0; k < n; k++) { std::string s = r.str(); int t = r.get<int>(); std::vector<SurfTri> v; v.resize(size_t(t)); if (t) memcpy(&v[0], &r.d[r.p], size_t(t) * sizeof(SurfTri)); r.p += size_t(t) * sizeof(SurfTri); if (s.compare(0, 3, "rp_") == 0) riversideAdd(w, s.c_str(), v); else { auto& o = w.ground[s]; o.insert(o.end(), v.begin(), v.end()); } }
    n = r.get<int>(); for (int k = 0; k < n; k++) { float q[8]; for (float& f : q) f = r.get<float>(); for (vec3 p : {vec3{q[0], q[1], q[2]}, vec3{q[4], q[5], q[6]}, vec3{q[4], q[5], q[7]}, vec3{q[0], q[1], q[3]}}) w.curbFaces.push_back(p); }
    std::vector<std::string> sp; n = r.get<int>(); for (int k = 0; k < n; k++) sp.push_back(r.str()); n = r.get<int>(); for (int k = 0; k < n; k++) { float x = r.get<float>(); const float y = r.get<float>(), d = r.get<float>(); if (y > 846 && x > (y < 882 ? -433.5f : -430.4f) && x < (y < 882 ? -396.5f : -399.6f)) x = x < -415 ? (y < 882 ? -434.5f : -431.6f) : (y < 882 ? -395.4f : -398.4f); /* beside the viaduct, not in it */ w.trees.push_back({{x, y, 0}, d, sp[size_t(r.get<float>())]}); }
}
void northGround(World& w) { more(w, "assets/world/north_ground.bin"); more(w, "assets/world/south_ground.bin" /* down to 108th Street: tools/cook_south.py */); more(w, "assets/world/south_far.bin" /* and what one sees from there: down to y = -940 */);
    // where two sheets of ground meet each took the cut for a kerb: a step straight across the roadways
    auto& c = w.curbFaces; std::vector<vec3> k; k.reserve(c.size()); auto on = [](float a, float b, float at) { return std::fabs(a - at) < .03f && std::fabs(b - at) < .03f; };
    // and turned it round a corner there: on Riverside Drive the kerb goes straight on
    auto turn = [](float x, float y) { return y > 699.5f && y < 700.05f && ((x > -318.205f && x < -317.7f) || (x > -309.75f && x < -309.32f)); };
    { auto &g = w.ground["curb"], &r = w.ground["road"]; size_t n = 0; for (auto t : g) { if (turn((t.a.x + t.b.x + t.c.x) / 3, (t.a.y + t.b.y + t.c.y) / 3)) { for (vec3* q : {&t.a, &t.b, &t.c}) q->z -= .15f; r.push_back(t); } else g[n++] = t; } g.resize(n); }
    for (size_t i = 0; i + 3 < c.size(); i += 4) { const vec3 a = c[i], b = c[i + 1]; if ((turn((a.x + b.x) / 2, (a.y + b.y) / 2) && std::fabs(a.y - b.y) < 2 * std::fabs(a.x - b.x)) || on(a.y, b.y, -760) || on(a.y, b.y, -700) || (on(a.y, b.y, 700) && a.x < -309 && a.x > -349) || (a.y < -699 && on(a.x, b.x, 180)) || (a.y < -699 && std::fabs(a.x - b.x) + std::fabs(a.y - b.y) < .002f)) continue; k.insert(k.end(), c.begin() + long(i), c.begin() + long(i) + 4); } c.swap(k); }      // called by loadWorld before the ground is indexed
bool southBox(float x, float y) { return y > -940 && y < -700 && x > -280 && x < 480; }
