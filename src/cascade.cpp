#include "cascade.h"
#include "kept.h"
namespace { struct Strike { vec3 p, out; float fall, wide; }; std::vector<Strike> all; }
void addStrike(vec3 at, vec3 out, float fall, float wide) { for (auto& s : all) if (length(s.p - at) < .45f) { if (fall > s.fall) s = {at, out, fall, wide}; return; } all.push_back({at, out, fall, wide}); }
void keepsCascade(kept::File& f) { f(all); }
void cascadeDrops(vec3 eye, float time, float pixel, float open, const std::function<void(vec3, float, vec3, float)>& put) {
    const float G = 9.81f; if (all.empty()) return; const float far = length(all[0].p - eye); if (far > 60) return; const float few = clampf(1.25f - far / 60, .2f, 1);
    for (size_t k = 0; k < all.size(); k++) {
        const Strike& s = all[k]; const vec3 side{-s.out.y, s.out.x, 0}; const float V = std::sqrt(2 * G * s.fall); const int n = int(clampf(s.fall * 90, 14, 70) * few);
        for (int i = 0; i < n; i++) {
            const bool torn = i % 3 == 0; const float T = torn ? V / G + .15f : .16f + .34f * V / 4 + .2f * hashf(i, int(k) + 5), turn = time / T + hashf(i, int(k)), no = std::floor(turn); const int c = int(no) * 131 + i; auto h = [&](int q) { return hashf(c, int(k) * 17 + q); }; const float t = (turn - no) * T;
            vec3 p, v; float r = .0011f + .0022f * h(1) * h(1);
            if (torn) { v = s.out * (.55f + .5f * h(2)) + side * ((h(3) - .5f) * .5f); p = s.p + side * ((h(4) < .5f ? -1 : 1) * s.wide * (.7f + .5f * h(5))) + vec3{0, 0, s.fall} - v * (V / G); }
            else { const float a = h(2) * 2 * PI, o = V * (.08f + .22f * h(3)); v = vec3{std::cos(a) * o, std::sin(a) * o, V * (.12f + .34f * h(4))} + s.out * .35f; p = s.p + side * ((h(5) - .5f) * 2 * s.wide) + vec3{0, 0, .03f}; }
            const vec3 q = p + v * t - vec3{0, 0, .5f * G * t * t}, u = v - vec3{0, 0, G * t}; if (q.z < s.p.z - .25f || r < length(q - eye) * pixel * .016f) continue; const float sp = length(u); put(q, r, u * (.5f * open), std::max(.17f, 2 * r / (2 * r + sp * open)));
        }
    }
}
