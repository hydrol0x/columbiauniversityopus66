// What of our things the others online see, and we of theirs: drone, skateboard, pogo stick, sled. The way between is src/out.* (docs/ONLINE.md, "What is out"); without it in the tree nothing happens here.
#include "things.h"
#include "gear.h"
#include "drone.h"
#include "board.h"
#include "pogo.h"
#include "sled.h"
#include "washer.h"
#include "snowball.h"
#include <map>
#if __has_include("out.h")
#include "out.h"
#include "interact.h"
#define THEIRS 1
#endif
namespace things {
namespace {
// the numbers that both sides have agreed on
struct Kind { int id; int (*model)(); int held; }; const Kind K[] = {{1, drone::model, 1}, {2, board::model, 2}, {3, pogo::model, 3}, {5, sled::model, 0}};
}
Pose pose(const gear::Turn& t) { return {std::atan2(t.x.y, t.x.x), std::asin(clampf(t.x.z, -1, 1)), std::atan2(t.y.z, t.z.z)}; }
void online(float dt) {      // once a picture, after our own have been put into gear::gGear
#ifdef THEIRS
    static bool was = false; static int held = 0; bool is = false; int hold = washer::on() ? 4 : snowball::on() ? 5 : 0; const size_t own = gear::gGear.size();
    for (size_t k = 0; k < own && !is; k++) for (auto& q : K) if (gear::gGear[k].model == q.model()) {
        const auto& d = gear::gGear[k]; const Pose a = pose(d.now.t); out::Thing t; t.kind = uint8_t(q.id); t.at = d.now.p; t.yaw = a.yaw; t.pitch = a.pitch; t.roll = a.roll; t.speed = std::min(25.5f, length(d.now.p - d.was.p) / std::max(dt, 1e-3f)); t.state = q.id == 1 && drone::craft().down ? 1 : 0; out::mine(t); if (q.held) hold = q.held; is = true; break; }
    if (was && !is) out::away(); was = is; if (hold != held) use::take(uint8_t(held = hold));
    struct Last { gear::Frame f; int kind; }; static std::map<int, Last> last; std::map<int, Last> now;      // where each stood in the picture before: what moves is drawn as moving
    for (auto& o : out::others()) for (auto& q : K) if (q.id == o.t.kind) {
        const gear::Turn t = gear::facing(o.t.yaw, o.t.pitch, o.t.roll); switch (q.id) { case 1: drone::place(o.t.at, t, o.t.state & 1 ? 0 : 1); break; case 2: board::place(o.t.at, t); break; case 3: pogo::place(o.t.at, t); break; default: sled::place(o.t.at, t); }
        auto& d = gear::gGear.back(); const auto it = last.find(o.id); if (it != last.end() && it->second.kind == q.id && length(it->second.f.p - o.t.at) < 3) d.was = it->second.f; now[o.id] = {d.now, q.id}; break; }
    last.swap(now);
#else
    (void)dt; (void)K;
#endif
}
int testOnline() {
    int bad = 0; for (int k = 0; k < 400; k++) { const float y = std::sin(k * 1.7f) * 3.1f, p = std::sin(k * 2.9f) * 1.5f, r = std::sin(k * .77f) * 3.1f; const Pose a = pose(gear::facing(y, p, r)); const gear::Turn t = gear::facing(y, p, r), u = gear::facing(a.yaw, a.pitch, a.roll); if (length(t.x - u.x) + length(t.y - u.y) + length(t.z - u.z) > .01f) bad++; }
    printf("gear told to others: %d of 400 turns come out wrong\n", bad); return bad;
}
}
