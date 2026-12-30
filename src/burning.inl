// Which rooms of the houses one can walk into burn after dark (docs/INTERIORS.md, "Lit rooms after dark"). One rule for both, the painted room behind a pane seen from afar and the true one seen from near, so that nothing goes on or off as one comes closer.
// In term every other one from dusk until ten at night, then one in three (in the last days before Christmas from dusk on: the drone film of 17 December 2022 shows about a third lit); from one o'clock to six only halls, stairs and what lies behind an outer door.
// In the winter recess one in ten, besides those.
// Butler is open all night in term; in the recess, when its hours are shorter (which ones is not known for this year), all of it until nine, then as the others. Room 301, whose great windows are painted by a rule of their own (greatRoom in facade.glsl), is dark in the recess from midnight to eight: SWITCH is 2 then. Diana, Milstein and the Law School keep the draw of the other buildings: no film shows them fully lit.
// 1 the room burns, 0 it is dark, -1 no rule: by day. The turn of a room comes while the sun sinks from 4 degrees to the horizon, when it is still so light that one hardly sees it: later, a painted pane stood dark while the true room, whose lamps are on all day, shone behind the next one
static bool hallLike(const Plan& p, int room) {
    for (auto& g : p.gate) if (g.kind == 'd' && g.a == OUT && g.b == room) return true;
    std::string n = p.room[size_t(room)].name; for (auto& c : n) c = char(std::tolower(static_cast<unsigned char>(c)));
    for (const char* no : {"lecture hall", "dining hall", "great hall"}) if (n.find(no) != std::string::npos) return false;
    for (const char* yes : {"hall", "stair", "lobby", "lobbies", "corridor", "passage", "landing", "vestibule", "entrance", "foyer", "narthex", "lifts", "porch", "way ", "rotunda"}) if (n.find(yes) != std::string::npos) return true;
    return false;
}
static bool recess(float day) { return day >= 357 || day < 19; }      // 23 December to the day before the spring term, 19 January in 2027 (calendars of Teachers College and the medical campus)
int burns(size_t k, int room, float hour, float el, float day) {
    if (k >= gPlans.size() || room < 0 || size_t(room) >= gPlans[k].room.size()) return -1; const Plan& p = gPlans[k]; if (p.name == "diana" || p.name == "milstein" || p.name == "law" || p.name == "stacks" || p.name == "subway" /* never shuts */) return -1;
    static std::vector<std::vector<uint8_t>> hall; if (hall.size() != gPlans.size()) { hall.clear(); for (auto& q : gPlans) { hall.emplace_back(); for (size_t i = 0; i < q.room.size(); i++) hall.back().push_back(hallLike(q, int(i))); } }
    uint32_t h = 2166136261u; for (char c : p.name) h = (h ^ uint8_t(c)) * 16777619u; h = (h ^ uint32_t(room + 1)) * 16777619u; h ^= h >> 15; h *= 0x85ebca6bu; h ^= h >> 13; h *= 0xc2b2ae35u; h ^= h >> 16; const float own = float(h & 0xffff) / 65536, late = float(h >> 16) / 65536;      // the same on every machine
    if (el > 4 - 4 * own) return -1; const bool butler = p.name == "butler", away = recess(day); if (hall[k][size_t(room)] || (butler && !away)) return 1;
    if (butler && !room) return std::fmod(hour + 24, 24.f) >= 8;
    hour = std::fmod(hour + 24, 24.f); const float t = hour < 12 ? hour + 24 : hour; if (butler && away && t < 20.75f + own * .5f) return 1;
    const bool last = day >= 348; const float share = butler && away ? 1 / 3.f : away ? .10f : last || t > 21.6f + own * .8f ? 1 / 3.f : .5f;      // late: the same rooms stay when the share falls
    return late < share && (t < 24.5f + own || t > 30 + own);
}
bool rests(float hour, float el, float day) { static int k = -1; for (size_t q = 0; k < 0 && q < gPlans.size(); q++) if (gPlans[q].name == "butler") k = int(q); return k >= 0 && burns(size_t(k), 0, hour, el, day) == 0; }      // Butler 301
// how much of its lamps the true room shows: they come on, as lamps with an eye do, while somebody walks into the house: into this one (gVisited), or the windows of the neighbours shone as well and went out as one stepped into the open
int gVisited = -1;
float burning(size_t k, int room, float hour, float el, float day) { return burns(k, room, hour, el, day) ? 1.f : mixf(.03f, 1, int(k) == gVisited ? smoothstep(.15f, .85f, gLit) : 0.f); }
// the rooms behind panes (rooms.h) that belong to a room of a plan, found from the panes that stand in the windows of the plans. In a cooked world most copies come while one walks already (Cook::COPIES): looked for once at the start they stayed without a mark. So every frame takes what is new, and there it is cheap
struct Mark { int k = -1, room = 0; };
static std::vector<Mark> gMarks;
void markPanes(const World& w) {
    static std::unordered_map<int64_t, std::vector<std::array<uint32_t, 2>>> at; static std::vector<size_t> known; static size_t n = 0; const float C = 8; auto cell = [&](float x, float y) { return int64_t(std::floor(x / C)) * 1000003 + int64_t(std::floor(y / C)); };
    if (gMarks.size() != gRooms.size()) { gMarks.assign(gRooms.size(), Mark()); known.clear(); at.clear(); n = 0;
        for (size_t k = 0; k < gPlans.size(); k++) for (size_t g = 0; g < gPlans[k].gate.size(); g++) { auto& G = gPlans[k].gate[g]; if (G.kind != 'w' || G.a != OUT) continue; const float R = G.w / 2 + 1; for (float x = std::floor((G.at.x - R) / C); x <= std::floor((G.at.x + R) / C); x++) for (float y = std::floor((G.at.y - R) / C); y <= std::floor((G.at.y + R) / C); y++) at[cell(x * C + 1, y * C + 1)].push_back({uint32_t(k), uint32_t(g)}); } }
    known.resize(w.inst.size(), 0); const size_t was = n; for (size_t p = 0; p < w.inst.size(); p++) { auto& I = w.inst[p]; size_t e = std::min(known[p], I.size()); known[p] = I.size(); for (; e < I.size(); e++) { const Inst& i = I[e]; if (i.ex[0] != 255) continue; const size_t id = i.ex[1] | size_t(i.ex[2]) << 8; if (!id || id >= gMarks.size() || gMarks[id].k >= 0 || gRooms[id].hall) continue; const auto f = at.find(cell(i.p.x, i.p.y)); if (f == at.end()) continue;
        for (auto& q : f->second) { auto& G = gPlans[q[0]].gate[q[1]]; const vec3 l = G.from(i.p); if (std::fabs(l.x) > G.w / 2 + .15f || l.z < -.3f || l.z > G.h + .3f || l.y < G.d0 - .6f || l.y > G.d1 + .3f || std::cos(i.yaw - G.yaw) < .8f) continue; gMarks[id] = {int(q[0]), G.b}; n++; break; } } }
    if (n != was) fprintf(stderr, "rooms behind panes that belong to a plan: %zu\n", n);
}
int burnsPane(size_t id, float hour, float el, float day) { return id < gMarks.size() && gMarks[id].k >= 0 ? burns(size_t(gMarks[id].k), gMarks[id].room, hour, el, day) : -1; }
