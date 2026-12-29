// Whom the camera looks at: faces close before the lens count more than the wall behind them, as on a telephone. Where a sunny house stood behind somebody in the shade the exposure went by the house, and every skin came out at a tenth of what it is.
// Here only: which faces, where in the picture and how large. How much light falls on them is measured in shaders/lum.frag. A face that looks away, as one's own does while one walks, counts for nothing, and with none the picture is the same to the bit.
#include "render.h"
#include "person.h"
int facesBefore(const std::vector<PersonDraw>& all, const Camera& c, const mat4& m, float aspect, float share, vec4 at[4], float w[4]) {
    int n = 0; for (int k = 0; k < 4; k++) at[k] = {0, 0, 0, 0}, w[k] = 0; if (share <= 0) return 0;
    for (auto& d : all) {
        if (d.noHead || std::fabs(d.at.x - c.p.x) > 5 || std::fabs(d.at.y - c.p.y) > 5) continue; const float* b = d.now.m[PB_HEAD]; const float s = std::sin(d.yaw), q = std::cos(d.yaw); const auto turned = [&](float x, float y, float z) { return normalize(vec3{q * x - s * y, s * x + q * y, z}); };
        const vec3 ahead = turned(b[0], b[4], b[8]), up = turned(b[2], b[6], b[10]), p = personTop(d) - up * (.155f + (d.capOn ? .03f : 0.f)) + ahead * .06f, to = c.p - p; const float far = length(to), sees = smoothstep(.15f, .55f, dot(ahead, to) / std::max(far, .05f)); if (sees <= 0 || far < .25f || far > 4.5f) continue;
        const vec4 v = m * vec4{p.x, p.y, p.z, 1}; if (v.w < .1f) continue; const float x = v.x / v.w, y = v.y / v.w, r = .105f / (v.w * std::tan(c.fov * PI / 360)); /* of half the height of the picture */ if (std::fabs(x) > 1 || std::fabs(y) > 1) continue;
        const float k = share * sees * smoothstep(.030f, .105f, r) * (1 - smoothstep(3.6f, 4.5f, far)) * (1 - smoothstep(.75f, 1.f, std::max(std::fabs(x), std::fabs(y)))); if (k <= 0) continue;
        int to_ = n < 4 ? n++ : int(std::min_element(w, w + 4) - w); if (k <= w[to_]) continue; w[to_] = k; at[to_] = {x * .5f + .5f, y * .5f + .5f, .5f * .62f * r / aspect, .5f * .85f * r};
    }
    return n;
}
