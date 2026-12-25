// Those who ride the two delivery bicycles of the traffic (area_traffic.cpp drives them, kind EBIKE): a person on each, posed anew while it is near enough to be seen.
#include "person.h"
#include "traffic.h"
#include "vehicles.h"
#include <unordered_map>
void ridersDraw(vec3 eye, float warmth, bool wet, bool still, std::vector<PersonDraw>& to) {
    struct Last { PersonDraw d; float roll = 0; bool on = false; }; static std::unordered_map<int, Last> last;
    for (auto& m : trafficNow()) {
        if (m.kind != EBIKE) continue; Last& l = last[m.id]; if (length(m.p - eye) > 200) { l.on = false; continue; }
        const bool fresh = !l.on || still || length(m.p - l.d.at) > 4; PersonDraw d; dress(d, 40000 + uint32_t(m.id) * 7, warmth, wet);
        d.height = 1; d.outfit = warmth > 16 ? PP_AUTUMN : PP_WINTER; d.low = 0; d.bag = d.tote = d.coat = d.jacket = d.scarf = d.sling = d.muffs = false; d.thing = d.beside = 0; d.capOn = 3; d.cap = {.06f, .065f, .07f};
        personRide(d.now, d.build, 0, 0);      // the motor does the work: the pedals rest level, as the model has them
        d.at = m.p; d.yaw = std::atan2(m.d.y, m.d.x); d.at0 = fresh ? d.at : l.d.at; d.yaw0 = fresh ? d.yaw : l.d.yaw; d.before = fresh ? d.now : l.d.now; l.d = d; l.on = true; to.push_back(d);
    }
}
