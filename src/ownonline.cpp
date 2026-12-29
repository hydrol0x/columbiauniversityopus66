// Whose head stands in which place: the players of the online game (online.cpp) and the 40 places of ownhead.cpp. Place 0 is the player's own; the others go to whoever is nearest, and are given back when somebody nearer needs one.
#include "ownhead.h"
#include "person.h"
#include <algorithm>
#include <map>
#ifdef __EMSCRIPTEN__
#include <emscripten.h>
#else
#define EMSCRIPTEN_KEEPALIVE
#endif
namespace {
struct Kept { std::vector<uint8_t> file; int place = -1; bool sent = false; float d2 = 1e18f; };
std::map<int, Kept> gKept; int gOwner[own::PLACES]; bool gMade = false; const size_t MOST = 100; const float REACH = 45;
}
namespace own {
void offer(int id, const uint8_t* f, size_t n) {      // nothing: none any more
    if (id < 0) return; if (!f || !n) { forget(id); return; } Kept& k = gKept[id]; k.file.assign(f, f + n); k.sent = false;
    if (gKept.size() > MOST) { auto far = gKept.end(); for (auto i = gKept.begin(); i != gKept.end(); ++i) if (i->first && i->first != id && i->second.place < 0 && (far == gKept.end() || i->second.d2 > far->second.d2)) far = i; if (far != gKept.end()) gKept.erase(far); }
}
void forget(int id) { auto i = gKept.find(id); if (i == gKept.end()) return; if (i->second.place >= 0) gOwner[i->second.place] = -1, drop(i->second.place); gKept.erase(i); }
void wear(std::vector<PersonDraw>& to, int mine, const std::vector<int>& ids, vec3 eye) {      // ids: of the last ids.size() of them; mine: which one is the player, -1 not there
    if (gKept.empty()) return; if (!gMade) { gMade = true; for (int& o : gOwner) o = -1; } const size_t from = to.size() - std::min(ids.size(), to.size());
    const auto give_ = [&](PersonDraw& d, Kept& k) { if (k.place < 0) return; if (!k.sent) { k.sent = true; if (!give(k.place, k.file.data(), k.file.size())) { fprintf(stderr, "not a head\n"); gOwner[k.place] = -1; k.place = -1; k.file.clear(); return; } } d.head = k.place + 1; if (const vec3* t = tones(k.place)) d.skin = arms(d.build, t[5]), d.hairC = t[1], d.photo = -1; };
    if (auto m = gKept.find(0); m != gKept.end() && mine >= 0 && mine < int(to.size())) { m->second.place = 0; gOwner[0] = 0; give_(to[size_t(mine)], m->second); }
    struct Want { float d2; Kept* k; size_t at; int id; }; static std::vector<Want> want; want.clear(); for (size_t e = 0; e < ids.size() && from + e < to.size(); e++) if (auto i = gKept.find(ids[e]); ids[e] > 0 && i != gKept.end() && !i->second.file.empty()) { const vec3 v = to[from + e].at - eye; i->second.d2 = dot(v, v) * (i->second.place >= 0 ? .8f : 1.f) /* who has a place keeps it until somebody is clearly nearer */; if (i->second.d2 < REACH * REACH) want.push_back({i->second.d2, &i->second, from + e, ids[e]}); }
    std::sort(want.begin(), want.end(), [](const Want& a, const Want& b) { return a.d2 < b.d2; }); if (want.size() > size_t(PLACES - 1)) want.resize(size_t(PLACES - 1)); bool moved = false;
    for (auto& w : want) { if (w.k->place < 0 && !moved) { int p = 1; while (p < PLACES && gOwner[p] >= 0) p++; if (p == PLACES) for (p = 1; p < PLACES; p++) { bool here = false; for (auto& q : want) here |= q.id == gOwner[p]; if (!here) { if (auto o = gKept.find(gOwner[p]); o != gKept.end()) o->second.place = -1; break; } } if (p < PLACES) { gOwner[p] = w.id; w.k->place = p; w.k->sent = false; moved = true; /* one in a frame */ } } give_(to[w.at], *w.k); }
}
}
extern "C" {
EMSCRIPTEN_KEEPALIVE void on_head(int id /* 0: mine */, const uint8_t* f, int n) { own::offer(id, f, size_t(std::max(0, n))); }      // the bytes of the file (docs/OWNHEADS.md); none: that person has no head of their own any more
EMSCRIPTEN_KEEPALIVE void head_cooked(int place, const uint8_t* p, int n) { own::cooked(place, p, size_t(std::max(0, n))); }      // what web/headworker.js has made
}
