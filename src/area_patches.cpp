// Ground that the plan (tools/campus_layout.py) leaves out or lays at the wrong level, where one looked into a trench or saw the sky through it; found with `--holes` (holes.cpp).
// Each patch cuts what lies in its rectangle out of the ground and lays a new floor there. Faces between levels are drawn by buildGround().
#include "world.h"
#include <algorithm>
#include <cmath>
#include <string>
void groundPatches(World& w) {
    typedef std::vector<vec3> Poly; auto cut = [](const Poly& t, float ax, float ay, float d, Poly& in, Poly& out) { in.clear(); out.clear(); for (size_t i = 0; i < t.size(); i++) { vec3 p = t[i], q = t[(i + 1) % t.size()]; float s = p.x * ax + p.y * ay - d, e = q.x * ax + q.y * ay - d; (s >= 0 ? out : in).push_back(p); if ((s >= 0) != (e >= 0)) { vec3 m = p + (q - p) * (s / (s - e)); in.push_back(m); out.push_back(m); } } };
    // floor of material `surf` over x0..x1, y0..y1, its height z(x, y); only ground lower than zTop is taken away. Laid in pieces of `st` metres
    auto patch = [&](const char* surf, float x0, float y0, float x1, float y1, const std::function<float(float, float)>& z, float zTop = 1e9f, float st = 3) {
        const float N[4][3] = {{-1, 0, -x0}, {1, 0, x1}, {0, -1, -y0}, {0, 1, y1}};
        for (auto& kv : w.ground) { if (kv.first == "paint" || kv.first == "crosswalk") continue; std::vector<SurfTri> keep; bool any = false; for (auto& t : kv.second) { const float ax = std::min({t.a.x, t.b.x, t.c.x}), bx = std::max({t.a.x, t.b.x, t.c.x}), ay = std::min({t.a.y, t.b.y, t.c.y}), by = std::max({t.a.y, t.b.y, t.c.y}); if (bx <= x0 + 1e-3f || ax >= x1 - 1e-3f || by <= y0 + 1e-3f || ay >= y1 - 1e-3f || std::min({t.a.z, t.b.z, t.c.z}) > zTop) { keep.push_back(t); continue; }
            Poly p{t.a, t.b, t.c}, in, out; std::vector<Poly> rest; for (auto& n : N) { cut(p, n[0], n[1], n[2], in, out); if (out.size() > 2) rest.push_back(out); p = in; if (p.size() < 3) break; } if (p.size() < 3) { keep.push_back(t); continue; } any = true;
            for (auto& r : rest) for (size_t i = 1; i + 1 < r.size(); i++) if (length(cross(r[i] - r[0], r[i + 1] - r[0])) > 1e-4f) keep.push_back({r[0], r[i], r[i + 1]}); } if (any) kv.second.swap(keep); }
        auto& S = w.ground[surf]; const int nx = std::max(1, int((x1 - x0) / st + .5f)), ny = std::max(1, int((y1 - y0) / st + .5f)); auto P = [&](int i, int j) { const float x = mixf(x0, x1, float(i) / nx), y = mixf(y0, y1, float(j) / ny); return vec3{x, y, z(x, y)}; };
        for (int i = 0; i < nx; i++) for (int j = 0; j < ny; j++) { S.push_back({P(i, j), P(i + 1, j), P(i + 1, j + 1)}); S.push_back({P(i, j), P(i + 1, j + 1), P(i, j + 1)}); }
    };
    auto beside = [&](float dx, float dy) { return [&w, dx, dy](float x, float y) { return w.groundZ(x + dx, y + dy); }; };      // as high as the ground a step to the side
    auto northOf = [&](float y0) { return [&w, y0](float x, float) { return w.groundZ(clampf(x, -50.9f, 49.9f), y0); }; };
    // behind the walls of Low Plaza the brick stopped a metre short of the parapet
    patch("brick", -51.0f, -49.6f, -22.4f, -48.5f, northOf(-48.45f), 45); patch("brick", 21.7f, -49.6f, 50.0f, -48.5f, northOf(-48.45f), 45); for (float y = -68.6f; y < -49.7f; y += 4) { const float e = std::min(y + 4, -49.6f); patch("brick", -51.0f, y, -50.55f, e, beside(-.55f, 0), 45); }
    // Uris: between the landings of the two ramps and the terrace, and the slit along their parapets
    auto ramp = [](float x, float) { return mixf(47.76f, 46.3f, clampf((std::fabs(x) - 25) / 15.4f, 0, 1)); }; for (int s = 0; s < 2; s++) { const float a = s ? 24.7f : -26.6f, b = s ? 26.8f : -24.3f; patch("concrete", a, 69.6f, b, 69.9f, ramp, 47); patch("concrete", s ? 24.7f : -40.2f, 67.7f, s ? 40.5f : -24.3f, 67.8f, ramp, 47); }
    // the head of the steps before Butler's west side and the pockets beside the lights at both ends of its long flight
    patch("brick", -48.0f, -120.65f, -42.3f, -120.0f, northOf(-119.95f), 41); patch("brick", -23.6f, -120.8f, -23.2f, -120.0f, northOf(-119.95f), 41.2f); patch("brick", 21.4f, -120.8f, 22.6f, -120.0f, northOf(-119.95f), 41.2f);
    // joints between Uris's coping and its east terrace, and along the paving east of Fairchild; a finger lower than the bands of stone that cross them
    patch("brick", 35.0f, 76.4f, 35.1f, 123.5f, [](float, float) { return 47.785f; }, 47); patch("panel", 48.0f, 126.4f, 48.115f, 146.9f, [](float, float) { return 46.265f; }, 46.27f);
    w.buildGroundIndex();
}
