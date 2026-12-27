// Grows every tree of the program by itself, without the world, and names the limbs that dive and shoot up again. A second or two, no graphics.
//   g++ -std=c++17 -O1 -Isrc -I. tools/limb_check.cpp -o /tmp/limb_check && /tmp/limb_check
// prints tree, level (1 limb, 2 branch), radius at its foot, how far it falls and climbs after that (m). Planes may wind; nothing else should fall more than a metre.
#include "treegrow.h"
#include <cstdio>
int main() {
    int bad = 0; auto one = [&](const Habit& h, const Shape* f, int seed, const std::string& name) {
        Grow G(h, seed); if (f && *f->limbs) G.steer(*f); else G.build(f); if (f && settled(*f)) G.settle(*f);
        for (auto& q : G.s) { if (q.stub || q.level > 2 || q.r.empty() || q.r[0] < .02f) continue; float top = q.p[0].z, fall = 0, low = 0, climb = 0;
            for (auto& p : q.p) { top = std::max(top, p.z); if (top - p.z > fall) { fall = top - p.z; low = p.z; climb = 0; } else climb = std::max(climb, p.z - low); }
            if (fall > .9f && climb > .7f) { printf("%-8s level %d  radius %.3f  falls %.2f  climbs %.2f\n", name.c_str(), q.level, q.r[0], fall, climb); bad++; } } };
    for (auto& h : H) { const int s = int(&h - H); for (int k = 0; k < variants(s); k++) one(h, nullptr, s * 10 + k + 1, std::string(h.id) + char('0' + k)); }
    for (auto& f : kShapes) one(shapeHabit(f), &f, 900 + int(&f - kShapes), f.id);
    printf("%d limbs\n", bad); return 0;
}
