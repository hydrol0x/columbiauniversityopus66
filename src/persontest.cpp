// Do the soles stay where they touch the ground? Walks the player's body without drawing it, on paving and on the Low steps; part of --walk.
#include "person.h"
#include "player.h"
int bodyTest(Player& me, std::string only) {
    struct Leg { const char* n; float x, y, yaw; Intent in; float sec, turn, most; }; auto want = [](float a, float s, bool fast = false, bool sprint = false, bool slow = false) { Intent i; i.ahead = a; i.aside = s; i.fast = fast; i.sprint = sprint; i.slow = slow; return i; };
    const Leg T[] = {{"stroll", -70, -98, 180, want(1, 0, false, false, true), 7, 0, 1.5f}, {"walk", -70, -98, 180, want(1, 0), 7, 0, 1}, {"jog", -20, -98, 180, want(1, 0, true), 7, 0, 2.5f}, {"sprint", -60, -98, 180, want(1, 0, false, true), 5, 0, 3}, {"aside", -70, -96, 90, want(0, 1), 5, 0, 1.5f}, {"backwards", -70, -98, 0, want(-1, 0), 6, 0, 1.5f}, {"askew", -70, -98, 200, want(1, 1), 5, 0, 1.5f},
        {"in a circle", -76, -98, 180, want(1, 0), 8, 60, 2}, {"turning, standing", -70, -98, 180, want(0, 0), 6, 60, 1.5f}, {"up the steps", 6, -62, 90, want(1, 0), 14, 0, 2.5f}, {"down the steps", 6, -36, 270, want(1, 0), 14, 0, 2.5f}};
    personLoad(); while (!only.empty() && only[0] == ' ') only.erase(0, 1); const bool talk = !only.empty(); int bad = 0; const float D = 1 / 60.f; me.set = {}; me.set.third = true;
    for (auto& t : T) { if (talk && !strstr(t.n, only.c_str())) continue; Figure b; Intent in = t.in; in.yaw = t.yaw * PI / 180; me.teleport(t.x, t.y, t.yaw); float run[4] = {0}, sum = 0, worst = 0, when = 0, sink = 0, hang = 0; int n = 0; bool on[4] = {false}; const int N = int(t.sec / D);
        for (int k = 0; k < N; k++) { in.yaw += t.turn * PI / 180 * D; me.update(in, D); b.step(me.s, D); float lowest = 9; for (int q = 0; q < 4; q++) { const vec3 p = b.sole(q / 2, q & 1), o = b.sole(q / 2, q & 1, true); const float g = floorUnder({p.x, p.y, p.z}, .3f, .4f), h = floorUnder({o.x, o.y, o.z}, .3f, .4f); const float over = p.z - g; lowest = std::min(lowest, over); if (k > 60) sink = std::max(sink, -over);
                const bool down = over < .006f && o.z - h < .006f; if (down && k > 60) { const float s = length(vec2{p.x - o.x, p.y - o.y}); run[q] += s; if (talk && s > .004f) printf("      %.3f s %s %s phase %.2f slides %.1f cm, %.3f over the ground, v %.2f\n", k * D, q / 2 ? "right" : "left", q & 1 ? "ball" : "heel", me.s.phase, s * 100, over, me.s.speed); } else if (on[q] && run[q] > 0) { sum += run[q]; n++; if (run[q] > worst) worst = run[q], when = k * D; run[q] = 0; } on[q] = down; }
            if (k > 60 && me.s.speed < 2) hang = std::max(hang, lowest); }
        const float a = n ? sum / n * 100 : 0; const bool ok = a < t.most && n > 0; bad += !ok; printf("body  %-22s %s soles slide %.2f cm a stance, %.1f at most (at %.1f s, %d stances); %.1f cm into the ground, %.1f over it, %.2f m/s\n", t.n, ok ? "ok  " : "FAIL", a, worst * 100, when, n, sink * 100, hang * 100, me.s.speed); }
    me.set = {}; return bad;
}
