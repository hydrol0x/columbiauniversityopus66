// The railing kit. Measured in the 4K films (tour of 27 December 2021 unless another is named), film | before | now, metres:
//   lawn chains            posts every 1.83 (6 ft), tube .060 with a domed cap .070, .92 tall; links of 8 mm wire, 32 mm pitch, sag .24   | every 2.5, chain a tube of 22 mm
//   Low's brass rails      moulded cap .055 x .035, square posts .032 in moulded shoes .085, .90 tall, volute at the top end | round tubes
//   plaza stairs           verdigris bars .020 at .115 between a moulded rail and a flat foot rail, scroll panels every ten bars, 1.02 tall | a lattice
//   Revson Plaza           flat grey rail .095 x .030 on paired flat posts, framed panels, 1.02 tall
//   Schapiro and Uris      tube .050 at .90, posts .042 every .85, the end post stands on the bricks and the rail drops .45 past it and hooks back (570)
//   terrace on 120th St    flat rail .058 x .030, .20 above the parapet, on leaning flat bars from bolted plates every .85 (630, 634) | tube .070
#include "railkit.h"
namespace rk {
static vec2 rot(vec2 a, float t) { float c = std::cos(t), s = std::sin(t); return {a.x * c - a.y * s, a.x * s + a.y * c}; }
Sec tube(float r, int seg) { Sec s; s.w = s.h = 2 * r; for (int k = 0; k < seg; k++) { vec2 a = rot({1, 0}, 2 * PI * k / seg), b = rot({1, 0}, 2 * PI * (k + 1) / seg); s.f.push_back({a * r, b * r, a, b}); } return s; }
Sec bar(float w, float h, float e, int seg) {
    Sec s; s.w = w; s.h = h; e = std::min({e, w * .49f, h * .49f}); const vec2 c[4] = {{w / 2 - e, h / 2 - e}, {-w / 2 + e, h / 2 - e}, {-w / 2 + e, -h / 2 + e}, {w / 2 - e, -h / 2 + e}}; vec2 last{}, first{}; bool any = false;
    for (int k = 0; k < 4; k++) for (int q = 0; q <= seg; q++) { vec2 n = rot({1, 0}, k * PI / 2 + PI / 2 * q / std::max(1, seg)); vec2 p = c[k] + n * e; if (any && q) { vec2 n0 = rot({1, 0}, k * PI / 2 + PI / 2 * (q - 1) / seg); s.f.push_back({last, p, n0, n}); } else if (any) { vec2 d = normalize(p - last); vec2 fn{d.y, -d.x}; s.f.push_back({last, p, fn, fn}); } else first = p; last = p; any = true; }
    vec2 d = normalize(first - last); s.f.push_back({last, first, {d.y, -d.x}, {d.y, -d.x}}); return s;
}
Sec cap(float w, float h) {          // seen in section: a low dome, a rounded lip each side, an undercut, and a flat bar that carries it
    Sec s; s.w = w; s.h = h; const float a = w / 2; const vec2 q[] = {{a * .42f, -h * .5f}, {a * .42f, -h * .18f}, {a * .80f, -h * .10f}, {a, h * .06f}, {a * .93f, h * .22f}, {a * .60f, h * .40f}, {0, h * .5f}, {-a * .60f, h * .40f}, {-a * .93f, h * .22f}, {-a, h * .06f}, {-a * .80f, -h * .10f}, {-a * .42f, -h * .18f}, {-a * .42f, -h * .5f}};
    const int n = 13; auto fn = [&](int k) { vec2 d = normalize(q[(k + 1) % n] - q[k % n]); return vec2{d.y, -d.x}; }; for (int k = 0; k < n; k++) { vec2 f = fn(k), p = fn((k + n - 1) % n), x = fn((k + 1) % n); s.f.push_back({q[k], q[(k + 1) % n], dot(p, f) > .55f ? normalize(p + f) : f, dot(x, f) > .55f ? normalize(x + f) : f}); } return s;
}
std::vector<vec3> fillet(const std::vector<vec3>& p, float r, int per) {
    std::vector<vec3> o; int n = int(p.size()); for (int k = 0; k < n; k++) {
        if (!k || k == n - 1 || r <= 0) { o.push_back(p[k]); continue; } vec3 a = p[k - 1] - p[k], b = p[k + 1] - p[k]; float la = length(a), lb = length(b); if (la < 1e-4f || lb < 1e-4f) continue; a = a * (1 / la); b = b * (1 / lb);
        float c = clampf(dot(a, b), -1, 1), th = PI - std::acos(c); if (th < .02f) { o.push_back(p[k]); continue; } float t = std::min({r * std::tan(th / 2), la * (k == 1 ? .95f : .49f), lb * (k == n - 2 ? .95f : .49f)}), R = t / std::tan(th / 2); vec3 m = normalize(a + b), C = p[k] + m * (R / std::cos(th / 2)); vec3 s0 = p[k] + a * t - C, s1 = p[k] + b * t - C;
        int N = std::max(1, int(std::ceil(th / (PI / 2) * per))); for (int q = 0; q <= N; q++) { float u = float(q) / N, A = std::sin((1 - u) * th) / std::sin(th), B = std::sin(u * th) / std::sin(th); if (th > PI - .02f) { A = std::cos(u * th); B = 0; } o.push_back(C + s0 * A + s1 * B); } }
    return o;
}
void sweep(MeshBuilder& b, const std::vector<vec3>& p0, const Sec& S, Mat m, int caps) {
    std::vector<vec3> p; for (auto& q : p0) if (p.empty() || length(q - p.back()) > 1e-4f) p.push_back(q); int n = int(p.size()); if (n < 2) return;
    std::vector<vec3> d(n - 1), s(n - 1), u(n - 1); vec3 ps{0, 0, 0}; for (int k = 0; k < n - 1; k++) { d[k] = normalize(p[k + 1] - p[k]); float hz = std::sqrt(d[k].x * d[k].x + d[k].y * d[k].y);
        if (hz > .12f) { s[k] = normalize(vec3{d[k].y, -d[k].x, 0}); if (k && dot(s[k], ps) < -.2f && dot(d[k], d[k - 1]) > -.2f && std::fabs(d[k - 1].z) > .5f) s[k] = s[k] * -1.f; } else if (k) s[k] = normalize(ps - d[k] * dot(ps, d[k])); else { vec3 h{0, 0, 0}; for (int j = 1; j < n - 1; j++) { vec3 e = p[j + 1] - p[j]; if (std::sqrt(e.x * e.x + e.y * e.y) > .01f) { h = normalize(vec3{e.y, -e.x, 0}); break; } } s[k] = length(h) > .5f ? normalize(h - d[k] * dot(h, d[k])) : normalize(vec3{1, 0, 0} - d[k] * d[k].x); }
        u[k] = cross(s[k], d[k]); ps = s[k]; }
    auto off = [&](int k, vec2 q) { return s[k] * q.x + u[k] * q.y; };
    auto at = [&](int j, int k, vec2 q) { vec3 o = off(k, q); if (j == 0 || j == n - 1) return p[j] + o; vec3 mi = d[j - 1] + d[j]; float L = length(mi); if (L < .15f) return p[j] + o; mi = mi * (1 / L); float dn = dot(d[k], mi); return p[j] + o - d[k] * (dot(o, mi) / std::max(.25f, dn)); };
    float len = 0; for (int k = 0; k < n - 1; k++) { bool s0 = k && dot(d[k - 1], d[k]) > .80f, s1 = k + 2 < n && dot(d[k + 1], d[k]) > .80f; float L = length(p[k + 1] - p[k]), per = 0; for (auto& f : S.f) {
            vec3 a = at(k, k, f.a), c = at(k, k, f.b), e = at(k + 1, k, f.b), g = at(k + 1, k, f.a); auto nr = [&](vec2 q, bool sm, int o) { vec3 x = off(k, q); if (sm) x = normalize(x + off(o, q)); return x; }; float w = length(f.b - f.a);
            uint32_t i0 = b.vert(a, nr(f.na, s0, k - 1), per, len, m), i1 = b.vert(c, nr(f.nb, s0, k - 1), per + w, len, m), i2 = b.vert(e, nr(f.nb, s1, k + 1), per + w, len + L, m), i3 = b.vert(g, nr(f.na, s1, k + 1), per, len + L, m); b.i.insert(b.i.end(), {i0, i2, i1, i0, i3, i2}); per += w; } len += L; }
    for (int e = 0; e < 2; e++) if (caps & (1 << e)) {             // slightly domed end
        int k = e ? n - 2 : 0; vec3 P = e ? p[n - 1] : p[0], D = e ? d[k] : d[k] * -1.f; float h = std::min(S.w, S.h) * .16f; uint32_t c0 = b.vert(P + D * h, D, 0, 0, m);
        for (auto& f : S.f) { vec3 a = off(k, f.a), c = off(k, f.b); uint32_t i0 = b.vert(P + a, normalize(D + off(k, f.na) * .5f), f.a.x, f.a.y, m), i1 = b.vert(P + c, normalize(D + off(k, f.nb) * .5f), f.b.x, f.b.y, m); if (e) b.i.insert(b.i.end(), {c0, i1, i0}); else b.i.insert(b.i.end(), {c0, i0, i1}); } }
}
void ball(MeshBuilder& b, vec3 c, float r, Mat m, int seg) { b.sphere(c, {r, r, r}, seg, m); }
void spear(MeshBuilder& b, vec3 p, float r, float h, Mat m, int seg) { b.lathe({{r * .95f, 0}, {r * 1.7f, h * .05f}, {r * 1.7f, h * .10f}, {r * .85f, h * .16f}, {r * .9f, h * .26f}, {r * 1.9f, h * .46f}, {r * 1.55f, h * .62f}, {r * .6f, h * .86f}, {.0005f, h}}, seg, p, m); }
void foot(MeshBuilder& b, vec3 c, float r, Mat m, int kind) {
    if (kind == 1) b.lathe({{r, -.02f}, {r, .006f}, {r * .94f, .010f}, {r * .62f, .013f}, {r * .56f, .022f}, {r * .46f, .032f}, {r * .40f, .034f}}, 12, c, m);
    else if (kind == 2) { auto sq = [&](float a, float z0, float c1, float z1) { for (int k = 0; k < 4; k++) { vec2 p = rot({a, -a}, k * PI / 2), q = rot({a, a}, k * PI / 2), p1 = rot({c1, -c1}, k * PI / 2), q1 = rot({c1, c1}, k * PI / 2); b.quad(c + vec3{p.x, p.y, z0}, c + vec3{q.x, q.y, z0}, c + vec3{q1.x, q1.y, z1}, c + vec3{p1.x, p1.y, z1}, m); } };
        sq(r, -.03f, r, .012f); sq(r, .012f, r * .92f, .016f); sq(r * .92f, .016f, r * .72f, .026f); sq(r * .72f, .026f, r * .68f, .034f); sq(r * .68f, .034f, r * .52f, .044f); sq(r * .52f, .044f, r * .36f, .050f); }
    else if (kind == 3) { b.box({c.x - r, c.y - r, c.z - .02f}, {c.x + r, c.y + r, c.z + .009f}, m, 16); for (int k = 0; k < 4; k++) { vec2 q = rot({r * .68f, r * .68f}, k * PI / 2); b.lathe({{.009f, 0}, {.009f, .006f}, {.004f, .009f}, {0, .009f}}, 6, {c.x + q.x, c.y + q.y, c.z + .009f}, m); } }
}
void scroll(MeshBuilder& b, vec3 at, vec3 out, vec3 up, float r, const Sec& s, Mat m, float turns) {      // the curl hangs below the rail
    std::vector<vec3> p; const int N = int(turns * 14); vec3 c = at - up * r; for (int k = 0; k <= N; k++) { float t = float(k) / N, a = t * turns * 2 * PI, R = r * (1 - .72f * t); p.push_back(c + up * (R * std::cos(a)) + out * (R * std::sin(a))); } sweep(b, p, s, m, 2); ball(b, p.back(), std::max(s.h * .55f, r * .16f), m, 8);
}
void quiet(MeshBuilder& b, size_t v0) { for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[1] = 77; }
void strip(World& w, const std::vector<vec3>& p, float h) { for (size_t k = 0; k + 1 < p.size(); k++) { vec3 U{0, 0, h}, A = p[k], B = p[k + 1]; if (length(B - A) < .02f) continue; for (vec3 q : {A, B, B + U, A, B + U, A + U}) w.colTri.push_back(q); } }

void rail(World& w, const std::vector<vec3>& L, const Rail& r, const std::vector<float>& given) {
    MeshBuilder& b = w.st; const Tint keep = b.tint; const vec3 org = b.org; const float yaw = b.yaw; int n = int(L.size()); if (n < 2) return; size_t v0 = b.v.size(); auto tint = [&](Tint t) { b.tint = t.r | t.g | t.b ? t : r.t; };
    std::vector<float> s(n, 0); for (int k = 1; k < n; k++) s[k] = s[k - 1] + length(L[k] - L[k - 1]); const float T = s[n - 1];
    auto P = [&](float x) { int k = 1; while (k < n - 1 && x > s[k]) k++; float q = s[k] - s[k - 1]; return q < 1e-5f ? L[k] : mix(L[k - 1], L[k], clampf((x - s[k - 1]) / q, 0, 1)); };
    std::vector<float> at = given; if (at.empty()) { for (int k = 0; k + 1 < n; k++) { float a = s[k] + (k ? 0 : r.inset), c = s[k + 1] - (k + 2 == n ? r.inset : 0); int q = std::max(1, int((c - a) / r.pitch + .5f)); for (int j = k ? 1 : 0; j <= q; j++) at.push_back(mixf(a, c, float(j) / q)); } }
    if (!r.ends && at.size() > 2) { at.erase(at.begin()); at.pop_back(); }
    // the handrail
    auto flat = [](vec3 v) { v.z = 0; float l = length(v); return l > 1e-5f ? v * (1 / l) : vec3{1, 0, 0}; }; const vec3 U{0, 0, 1}; std::vector<vec3> top; const vec3 d0 = flat(L[0] - L[1]), d1 = flat(L[n - 1] - L[n - 2]);
    const float lp = r.loop; auto end = [&](End e, vec3 q, vec3 d, std::vector<vec3>& o) {      // points after the last one, going outwards
        if (e == LOOP) { const float dn = r.drop > 0 ? r.drop : 2 * lp; o.push_back(q + d * (r.ext + lp)); o.push_back(q + d * (r.ext + lp) - U * dn); o.push_back(q - U * dn + d * (r.hook ? r.ext + lp - .115f : .004f)); } else if (e == BEND) o.push_back(q - U * r.h); else if (e == LEVEL || e == WALL) o.push_back(q + d * r.ext); };
    std::vector<vec3> a, c; vec3 q0 = L[0] + U * r.h, q1 = L[n - 1] + U * r.h; if (!given.empty() && r.inset) {} end(r.e0, q0, d0, a); end(r.e1, q1, d1, c); top.assign(a.rbegin(), a.rend()); for (auto& p : L) top.push_back(p + U * r.h); top.insert(top.end(), c.begin(), c.end());
    tint(r.tTop); sweep(b, fillet(top, r.bend > .02f && (r.e0 == LOOP || r.e1 == LOOP) ? std::max(r.bend, lp * .98f) : r.bend), r.top, r.m); for (int e = 0; e < 2; e++) if ((e ? r.e1 : r.e0) == VOLUTE) { vec3 q = e ? q1 : q0, d = e ? d1 : d0; scroll(b, q, d, U, r.top.w * .75f, bar(r.top.w * .8f, r.top.h * .42f, .004f), r.m); }
    if (r.e0 == WALL || r.e1 == WALL) for (int e = 0; e < 2; e++) if ((e ? r.e1 : r.e0) == WALL) { vec3 q = (e ? q1 : q0) + (e ? d1 : d0) * r.ext; b.cyl(q, q - (e ? d1 : d0) * .012f, r.top.w * 1.1f, r.top.w * 1.1f, 12, r.m); }
    // lower rails, uprights and posts
    tint(r.tMid); for (float h : r.mids) { std::vector<vec3> q; for (auto& p : L) q.push_back(p + U * h); if (r.e0 == BEND || r.e1 == BEND || r.bend > 0) q = fillet(q, r.bend); sweep(b, q, r.mid, r.m, 3); }
    tint(r.t); if (r.bars > 0) for (size_t j = 0; j + 1 < at.size(); j++) { float l = at[j + 1] - at[j]; int q = int(l / r.bars + .5f); for (int k = 1; k < q; k++) { vec3 f = P(at[j] + l * k / q), dd = P(at[j + 1]) - P(at[j]); float ya = std::atan2(dd.y, dd.x) - PI / 2; (void)ya; sweep(b, {f + U * r.barLo, f + U * std::min(r.barHi, r.h - .01f)}, r.pick, r.m, 0); } }
    tint(r.tPost); for (size_t j = 0; j < at.size(); j++) { if ((r.e0 == BEND && at[j] < .02f) || (r.e1 == BEND && at[j] > T - .02f)) { vec3 f = P(at[j]); if (r.ground) { vec3 o = b.xf(f); f.z = treadZ(w, o.x, o.y) - b.org.z; } if (r.foot) foot(b, f, r.footR, r.m, r.foot); continue; } vec3 f = P(at[j]); int k = 1; while (k < n - 1 && at[j] > s[k] - .001f) k++; vec3 d = flat(L[k] - L[k - 1]); vec3 g = f; if (r.ground) { vec3 o = b.xf(f); g.z = treadZ(w, o.x, o.y) - b.org.z; } std::vector<vec3> q{g - U * .03f, f + U * (r.h - r.top.h * .3f)}; f = g;
        // square posts face along the line
        Sec ps = r.post; float an = std::atan2(d.y, d.x) + PI / 2; for (auto& g : ps.f) { g.a = rot(g.a, an); g.b = rot(g.b, an); g.na = rot(g.na, an); g.nb = rot(g.nb, an); } sweep(b, q, ps, r.m, 0); if (r.foot) { const float y0 = b.yaw; if (r.foot > 1) { vec3 o = b.xf(f); b.frame(o, yaw + std::atan2(d.y, d.x)); foot(b, {0, 0, 0}, r.footR, r.m, r.foot); b.frame(org, y0); } else foot(b, f, r.footR, r.m, 1); } }
    quiet(b, v0); b.tint = keep; if (r.collide) { std::vector<vec3> q; for (auto& p : L) q.push_back(b.xf(p)); strip(w, q, r.h); }
}

void wallRail(World& w, vec3 a, vec3 b, vec2 out, Tint t, Mat m, float r, float pitch) {
    MeshBuilder& k = w.st; const vec3 org = k.org; const float yaw = k.yaw; k.frame({0, 0, 0}); const size_t v0 = k.v.size(); const vec3 o{out.x, out.y, 0}, U{0, 0, 1}; vec3 d = b - a; const float L = length(d); d = d * (1 / L); const vec3 h = normalize(vec3{d.x, d.y, 0}), O = o * .075f;
    k.tint = t; sweep(k, fillet({a - h * .30f + o * .004f, a - h * .30f + O, a + O, b + O, b + h * .30f + O, b + h * .30f + o * .004f}, .06f, 5), tube(r, 12), m); const int n = std::max(1, int(L / pitch + .5f));
    for (int i = 0; i <= n; i++) { const vec3 q = a + d * (L * mixf(.06f, .94f, float(i) / n)); sweep(k, fillet({q - U * .075f, q - U * .075f + O, q - U * (r * .8f) + O}, .045f, 4), tube(.008f, 7), m, 0); k.cyl(q - U * .075f, q - U * .075f + o * .009f, .030f, .028f, 12, m); }
    quiet(k, v0); k.tint = {}; k.frame(org, yaw);
}

// ---- stairs, and the rails of Low Plaza --------------------------------------------------------------------------------------------------------------------
struct Flight { const World::StairR* s = nullptr; int n = 1; float bot = 0, top = 0; };
static Flight flightAt(World& w, float x, float y) { Flight f; float best = -1e9f; for (auto& s : w.stairR) if (x >= s.r[0] && x <= s.r[2] && y >= s.r[1] && y <= s.r[3]) { float t = std::max(s.b[0], s.b[1]); if (t < best) continue; best = t; f.s = &s; f.top = t; f.bot = std::min(s.a[0], s.a[1]); f.n = std::max(1, int((f.top - f.bot) / .152f + .5f)); } return f; }      // the risers as in stairFlight(), world.cpp
static float along(const World::StairR& s, vec2 p) { float u = (p.x - s.r[0]) / (s.r[2] - s.r[0]), v = (p.y - s.r[1]) / (s.r[3] - s.r[1]); return s.d == 'N' ? v : s.d == 'S' ? 1 - v : s.d == 'E' ? u : 1 - u; }
float treadZ(World& w, float x, float y) { Flight f = flightAt(w, x, y); if (!f.s) return w.groundZ(x, y); return f.bot + (f.top - f.bot) * std::min(f.n, int(along(*f.s, {x, y}) * f.n + 1e-3f) + 1) / f.n; }
std::vector<vec3> stairLine(World& w, vec2 a, vec2 b) {
    float L = length(b - a); auto P = [&](float t) { return a + (b - a) * t; }; std::vector<vec3> o; Flight cur; float in = 0; o.push_back({a.x, a.y, treadZ(w, a.x, a.y)}); const int N = std::max(2, int(L / .02f));
    auto edge = [&](Flight& f, float t0, float t1) { float s0 = along(*f.s, P(t0)), s1 = along(*f.s, P(t1)); bool up = s1 > s0; auto T = [&](float s) { return t0 + (t1 - t0) * (s - s0) / (s1 - s0); }; vec2 lo = P(clampf(T(0), 0, 1)), hi = P(clampf(T(1 - 1.f / f.n), 0, 1)); vec3 l{lo.x, lo.y, f.bot + (f.top - f.bot) / f.n}, h{hi.x, hi.y, f.top}; if (up) { if (o.size() == 1) o[0].z = l.z; o.push_back(l); o.push_back(h); } else { o.push_back(h); o.push_back(l); } };
    for (int k = 0; k <= N; k++) { float t = float(k) / N; vec2 p = P(t); Flight f = flightAt(w, p.x, p.y); if (f.s != cur.s) { if (cur.s) edge(cur, in, float(k - 1) / N); cur = f; in = t; } } if (cur.s) edge(cur, in, 1); vec3 e{b.x, b.y, treadZ(w, b.x, b.y)}; if (o.size() > 1 && o.back().z > e.z) e.z = o.back().z; o.push_back(e);
    std::vector<vec3> q; for (auto& p : o) if (q.empty() || length(vec2{p.x - q.back().x, p.y - q.back().y}) > .02f) q.push_back(p); return q;
}
Rail brass() { Rail r; r.m = M_ALU; r.t = {250, 208, 134}; r.h = .90f; r.top = cap(.056f, .034f); r.post = bar(.042f, .030f, .004f, 2); r.foot = 2; r.footR = .056f; r.bend = .05f; r.ext = .10f; r.ground = true; r.e0 = r.e1 = VOLUTE; return r; }      // satin brass dulled by weather, the colour of main's own rails (216 s)
void brassPath(World& w, const std::vector<vec3>& top, const std::vector<vec3>& feet) {      // posts flat across the line, on moulded square feet, a round neck under the rail
    const Rail r = brass(); MeshBuilder& b = w.st; const vec3 org = b.org; const float yaw = b.yaw; b.frame({0, 0, 0}); const size_t v0 = b.v.size(); b.tint = r.t; sweep(b, fillet(top, .055f, 5), r.top, r.m);
    for (auto& f : feet) { float z = -1e9f, an = 0; for (size_t k = 0; k + 1 < top.size(); k++) { vec2 a{top[k].x, top[k].y}, d = vec2{top[k + 1].x, top[k + 1].y} - a; const float L2 = dot(d, d); if (L2 < 1e-4f) continue; const float t = dot(vec2{f.x, f.y} - a, d) / L2; if (t > -.01f && t < 1.01f && length(a + d * t - vec2{f.x, f.y}) < .05f) { z = mixf(top[k].z, top[k + 1].z, t); an = std::atan2(d.y, d.x); } } if (z < f.z + .1f) continue;
        b.frame(f, an); Sec ps = bar(.030f, .042f, .004f, 2); sweep(b, {{0, 0, .02f}, {0, 0, z - f.z - .075f}}, ps, r.m, 2); b.lathe({{.013f, 0}, {.016f, .010f}, {.010f, .022f}, {.010f, .066f}}, 10, {0, 0, z - f.z - .078f}, r.m); foot(b, {0, 0, 0}, .046f, r.m, 2); b.frame({0, 0, 0}); }
    quiet(b, v0); b.tint = {}; b.frame(org, yaw); }
Rail pipe(Tint t, float rad, Mat m) { Rail r; r.m = m; r.t = t; r.top = tube(rad, 12); r.post = tube(rad * .95f, 10); r.e0 = r.e1 = LOOP; r.bend = .09f; r.h = .91f; r.ground = true; return r; }
Rail iron(float pitch, float pick) { Rail r; r.m = M_SASH; r.t = {34, 35, 38}; r.h = .92f; r.top = bar(.044f, .016f, .003f, 1); r.post = bar(.030f, .030f, .003f, 1); r.mid = bar(.032f, .012f, .002f, 0); r.mids = {.11f}; r.bars = pitch; r.barLo = .11f; r.barHi = .905f; r.pick = bar(pick, pick, .002f, 0); r.pitch = 1.5f; r.foot = 0; r.bend = .015f; return r; }
Rail slateBars() { Rail r; r.m = M_SASH; r.t = {66, 78, 76}; r.tPost = {70, 82, 80}; r.tTop = {112, 124, 122}; r.h = .60f; r.top = cap(.050f, .024f); r.post = bar(.034f, .034f, .004f, 2); r.pick = bar(.026f, .026f, .003f); r.mids = {.10f}; r.mid = bar(.020f, .024f, .003f); r.foot = 2; r.footR = .044f; r.pitch = 1.26f; r.bars = .63f; r.barLo = .10f; r.barHi = .585f; r.bend = .02f; return r; }
Rail goldBars(bool bars) { Rail r; r.m = M_SASH; r.t = {58, 50, 40}; r.tPost = {82, 72, 52}; r.tTop = {112, 102, 80}; r.tMid = {92, 82, 60}; /* bronze gone dark (owner's film, 454 to 460) */ r.h = .87f; r.top = cap(.058f, .036f); r.post = bar(.044f, .044f, .004f, 2); r.mid = tube(.015f, 9); r.foot = 3; r.footR = .055f; r.pitch = 1.28f; r.bend = .06f; if (bars) { r.mids = {.60f, .075f}; r.bars = .112f; r.barLo = .03f; r.barHi = .862f; r.pick = tube(.0085f, 7); } return r; }
void brassStair(World& w, vec2 a, vec2 b) { w.st.frame({0, 0, 0}); auto L = stairLine(w, a, b); float T = 0; for (size_t k = 1; k < L.size(); k++) T += length(L[k] - L[k - 1]); std::vector<float> at; for (float t : {0.f, .197f, .40f, .50f, .70f, .90f, 1.f}) at.push_back(.20f + (T - .42f) * t); rail(w, L, brass(), at); }      // singles and pairs: 192, 270, 1254

// One bar with half an arch each side of it, hung from the cap: v stretches the foot down to the tread, ex[0] shears the head to the slope.
static const float VP = .125f, VW = .24f;
static int vbar(World& w) {
    if (int id = w.proto("rk_vbar"); id >= 0) return id; Proto P; P.name = "rk_vbar"; P.nlod = 3; P.dist[0] = 9; P.dist[1] = 30; P.dist[2] = 160; P.radius = .7f;
    for (int l = 0; l < 3; l++) { MeshBuilder m; m.tint = {255, 255, 255}; const int S = l == 0 ? 8 : l == 1 ? 5 : 3; const float r = .0105f; sweep(m, {{0, 0, -.05f}, {0, 0, -.10f}}, tube(r, S), M_SASH, 0); for (auto& v : m.v) if (v.p.z < -.09f) { v.u = 0; v.v = 1; } else v.u = v.v = 0;      // hh < 0 : downwards
        size_t v0 = m.v.size(); if (l < 2) for (int e = -1; e <= 1; e += 2) { std::vector<vec3> q; const int N = l ? 3 : 6; for (int k = 0; k <= N; k++) { float a = PI / 2 * k / N; q.push_back({e * VP / 2 * (1 - std::cos(a)), 0, -.072f + .066f * std::sin(a)}); } sweep(m, q, bar(.012f, .017f, .003f, l ? 0 : 1), M_SASH, 0); } else m.box({-.012f, -.008f, -.05f}, {.012f, .008f, 0}, M_SASH, 16 | 32);
        for (size_t k = v0; k < m.v.size(); k++) { m.v[k].u = m.v[k].v = 0; } for (auto& v : m.v) { v.ex[0] = uint8_t(clampf(128 + 127 * v.p.x / (VP / 2), 0, 255)); v.ex[1] = 255; } P.lod[l] = m; }
    return w.addProto(std::move(P));
}
static int vfoot(World& w) { if (int id = w.proto("rk_vfoot"); id >= 0) return id; Proto P; P.name = "rk_vfoot"; P.nlod = 2; P.dist[0] = 9; P.dist[1] = 45; P.radius = .1f; for (int l = 0; l < 2; l++) { MeshBuilder m; m.tint = {255, 255, 255}; m.lathe({{.030f, -.01f}, {.033f, .006f}, {.028f, .020f}, {.017f, .030f}, {.014f, .048f}, {.0105f, .060f}}, l ? 5 : 10, {0, 0, 0}, M_SASH); for (auto& v : m.v) { v.u = v.v = 0; v.ex[1] = 255; } P.lod[l] = m; } return w.addProto(std::move(P)); }
// openwork panel between two flat bars: a stem with pairs of scrolls and leaves, .24 wide; stretched to its height by v
static int vpanel(World& w) {
    if (int id = w.proto("rk_vpanel"); id >= 0) return id; Proto P; P.name = "rk_vpanel"; P.nlod = 3; P.dist[0] = 8; P.dist[1] = 26; P.dist[2] = 160; P.radius = .7f; const float H = .84f, a = VW / 2 - .012f;
    for (int l = 0; l < 3; l++) { MeshBuilder m; m.tint = {255, 255, 255}; for (int e = -1; e <= 1; e += 2) m.box({e * a - .009f, -.018f, -H - .06f}, {e * a + .009f, .018f, 0}, M_SASH, 32);
        const int N = l == 0 ? 14 : l == 1 ? 7 : 5; auto vol = [&](vec2 c, float r, float a0, float turn, float th) { std::vector<vec3> q; for (int k = 0; k <= N; k++) { float t = float(k) / N, A = a0 + turn * t, R = r * (1 - .68f * t); q.push_back({c.x + R * std::cos(A), 0, c.y + R * std::sin(A)}); } sweep(m, q, bar(.020f, th, .003f, 0), M_SASH, 0); if (l == 0) m.sphere(q.back(), {.010f, .012f, .010f}, 6, M_SASH); };
        auto leaf = [&](vec2 c, float ang, float len, float wd) { if (l == 2) return; const int K = l ? 3 : 5; vec3 d{std::cos(ang), 0, std::sin(ang)}, s{-d.z, 0, d.x}; for (int e = -1; e <= 1; e += 2) for (int k = 0; k < K; k++) { float t0 = float(k) / K, t1 = float(k + 1) / K; auto W = [&](float t) { return wd * std::sin(PI * std::pow(t, .7f)) + .001f; }; vec3 o{c.x, 0, c.y}; auto V = [&](float t, float e1) { return o + d * (len * t) + s * (e1 * W(t)) + vec3{0, e * (e1 == 0 ? .010f : .003f), 0}; }; for (int g = -1; g <= 1; g += 2) { vec3 A = V(t0, 0), B = V(t1, 0), C = V(t1, float(g)), D = V(t0, float(g)); if (e * g > 0) m.quad(A, B, C, D, M_SASH); else m.quad(D, C, B, A, M_SASH); } } };
        for (int k = 0; k < 4; k++) { float z = -.10f - .195f * k; for (int e = -1; e <= 1; e += 2) { vol({e * .050f, z}, .043f, e > 0 ? PI : 0, e * -2 * PI * 1.2f, .011f); vol({e * .046f, z - .085f}, .034f, e > 0 ? PI * .9f : PI * .1f, e * 2 * PI * 1.1f, .010f); leaf({e * .01f, z - .135f}, e > 0 ? .75f : PI - .75f, .085f, .018f); } leaf({0, z - .02f}, PI / 2, .075f, .016f); }
        if (l < 2) m.box({-.006f, -.008f, -H}, {.006f, .008f, 0}, M_SASH, 16 | 32); for (auto& v : m.v) { v.u = v.v = 0; v.ex[0] = uint8_t(clampf(128 + 127 * v.p.x / (VW / 2), 0, 255)); v.ex[1] = 255; } P.lod[l] = m; }
    return w.addProto(std::move(P));
}
void verdigris(World& w, vec2 A, vec2 B) {      // 1254, 1262, 1266: panels every fifteen bars, bars round, no lower rail, each foot in a bulb on the tread
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); auto L = stairLine(w, A, B); const float H = 1.02f, Zb = H - .118f; const Tint GR{112, 172, 144}, DK{104, 146, 130}; size_t v0 = b.v.size(); auto up = [&](float h) { std::vector<vec3> q; for (auto& p : L) q.push_back(p + vec3{0, 0, h}); return fillet(q, .5f, 8); };
    b.tint = DK; sweep(b, up(H - .030f), cap(.118f, .058f), M_SASH); b.tint = GR; sweep(b, up(H - .068f), bar(.084f, .020f, .007f, 2), M_SASH); sweep(b, up(H - .086f), bar(.070f, .018f, .007f, 2), M_SASH); sweep(b, up(H - .105f), bar(.056f, .024f, .006f, 1), M_SASH);
    std::vector<float> s(L.size(), 0); for (size_t k = 1; k < L.size(); k++) s[k] = s[k - 1] + length(vec2{L[k].x - L[k - 1].x, L[k].y - L[k - 1].y}); const float T = s.back(); vec2 d = normalize(B - A); const float yaw = std::atan2(d.y, d.x); auto at = [&](float x, float& slope) { size_t k = 1; while (k + 1 < L.size() && x > s[k]) k++; float q = s[k] - s[k - 1]; slope = q > .01f ? (L[k].z - L[k - 1].z) / q : 0; return mix(L[k - 1], L[k], clampf((x - s[k - 1]) / std::max(q, .01f), 0, 1)); };
    const int bar = vbar(w), ft = vfoot(w), pn = vpanel(w); const Tint VB{104, 160, 134}; auto put = [&](int id, float x, float half, float base) { float sl; vec3 p = at(x, sl); float z0 = treadZ(w, p.x, p.y), zt = p.z + Zb; w.put(id, {p.x, p.y, zt}, yaw, sl * half, id == bar ? z0 - (zt - base) : 0, VB, 1, .5f); return z0; };
    const float x0 = .12f; int nb = int((T - x0 * 2) / VP + .5f); float pit = (T - x0 * 2) / nb; (void)pit;
    // newel at the foot: the panel twice over, crosswise, with a bracket curling out in front
    { float sl; vec3 p = at(.05f, sl); float zt = p.z + Zb; for (int k = 0; k < 2; k++) w.put(pn, {p.x + d.x * (k ? .22f : .11f), p.y + d.y * (k ? .22f : .11f), zt}, yaw + PI / 2, 0, 0, VB, .98f, .5f); w.put(pn, {p.x + d.x * .16f, p.y + d.y * .16f, zt}, yaw, 0, 0, VB, .98f, .5f); b.tint = GR; scroll(b, p + vec3{d.x * .06f, d.y * .06f, .40f}, {-d.x, -d.y, 0}, {0, 0, 1}, .10f, rk::bar(.03f, .016f, .005f), M_SASH, 1.2f); scroll(b, p + vec3{d.x * .06f, d.y * .06f, .02f}, {-d.x, -d.y, 0}, {0, 0, -1}, .07f, rk::bar(.03f, .016f, .005f), M_SASH, 1.2f); b.tint = DK; ball(b, L[0] + vec3{-d.x * .01f, -d.y * .01f, H + .012f}, .034f, M_SASH, 10); }
    int c = 0; bool first = true; for (float x = .42f; x < T - .05f;) { int need = first ? 11 : 15; if (c == need && x + VW < T) { x += VW / 2 - VP / 2; put(pn, x, VW / 2, 0); x += VW / 2 + VP / 2; c = 0; first = false; continue; } float z0 = put(bar, x, VP / 2, .10f); if (c % 3 == 1) { float sl; vec3 p = at(x, sl); w.put(ft, {p.x, p.y, z0}, 0, 0, 0, VB, 1, .5f); } c++; x += VP; }
    quiet(b, v0); b.tint = {}; strip(w, L, H);
}

// ---- chains ---------------------------------------------------------------------------------------------------------------------------------------
// A span is one instance: the prototype for its number of links is stretched to the exact length (hw) and sheared to the fall of the ground (hh).
static int span(World& w, int N, float sagOverL) {
    char nm[24]; snprintf(nm, sizeof nm, "rk_chain%d_%d", N, int(sagOverL * 100 + .5f)); int id = w.proto(nm); if (id >= 0) return id;
    Proto P; P.name = nm; P.nlod = 3; P.dist[0] = 7; P.dist[1] = 24; P.dist[2] = 130; P.shadow = true; const float pit = .0325f, L0 = N * pit * .93f, wire = .0042f; P.radius = L0 * .6f;
    auto z = [&](float t) { return -sagOverL * L0 * (1 - t * t); }; auto dz = [&](float t) { return 2 * sagOverL * L0 * t / (L0 / 2); };      // t runs -1 .. 1 from post to post
    for (int l = 0; l < 3; l++) { Mesh& M = P.lod[l]; auto put = [&](vec3 p, vec3 nr, float t) { Vtx v{}; v.p = p; v.n = packN(normalize(nr)); v.u = t; v.v = t; v.c[0] = v.c[1] = v.c[2] = 255; v.mat = M_IRON; v.ex[0] = 128; v.ex[1] = 0; v.ex[2] = 255; M.v.push_back(v); return uint32_t(M.v.size() - 1); };
        if (l == 2) { const int S = 10; for (int k = 0; k <= S; k++) { float t = -1 + 2.f * k / S; vec3 d = normalize(vec3{1, 0, dz(t)}), u{-d.z, 0, d.x}; const float r = .0075f; for (int q = 0; q < 4; q++) { vec3 o = q == 0 ? vec3{0, 1, 0} : q == 1 ? u : q == 2 ? vec3{0, -1, 0} : u * -1.f; put(vec3{0, 0, z(t)} + o * r, o, t); } }
            for (int k = 0; k < S; k++) for (int q = 0; q < 4; q++) { uint32_t a = k * 4 + q, b = k * 4 + (q + 1) % 4; M.i.insert(M.i.end(), {a, a + 4, b + 4, a, b + 4, b}); } continue; }
        const int R = l ? 6 : 12, C = l ? 3 : 5; for (int k = 0; k < N; k++) { float t = -1 + 2 * (k + .5f) / N; vec3 d = normalize(vec3{1, 0, dz(t)}), u{-d.z, 0, d.x}, y{0, 1, 0}; float tw = (k & 1 ? 1.f : -1.f) * PI / 4 + .12f * std::sin(k * 2.3f); vec3 s = u * std::cos(tw) + y * std::sin(tw), nn = cross(d, s);
            const float hl = pit / 2 + wire * .9f - .0002f, hw = .0098f; uint32_t b0 = uint32_t(M.v.size()); for (int j = 0; j < R; j++) { float a = 2 * PI * (j + (l ? .5f : 0)) / R, ca = std::cos(a), sa = std::sin(a); float e = hl - hw; vec3 c = d * ((ca > .01f ? e : ca < -.01f ? -e : 0) + hw * ca) + s * (hw * sa), rad = d * ca + s * sa; for (int q = 0; q < C; q++) { float g = 2 * PI * q / C + .4f; vec3 o = rad * std::cos(g) + nn * std::sin(g); put(vec3{0, 0, z(t)} + c + o * wire, o, t); } }
            for (int j = 0; j < R; j++) for (int q = 0; q < C; q++) { uint32_t a = b0 + j * C + q, b = b0 + j * C + (q + 1) % C, c = b0 + ((j + 1) % R) * C + q, e = b0 + ((j + 1) % R) * C + (q + 1) % C; M.i.insert(M.i.end(), {a, c, e, a, e, b}); } } }
    return w.addProto(std::move(P));
}
void chain(World& w, vec3 a, vec3 b, float sag) {
    float L = length(vec2{b.x - a.x, b.y - a.y}); if (L < .12f) return; float q = sag / L; q = std::round(q * 50) / 50; float arc = L * (1 + 8.f / 3 * q * q); int N = std::max(4, int(arc / .0325f + .5f)); N = N < 40 ? N : (N + 1) / 2 * 2; int id = span(w, N, q); w.put(id, (a + b) * .5f, std::atan2(b.y - a.y, b.x - a.x), L / 2, (b.z - a.z) / 2, {}, L / (N * .0325f * .93f) > 1.25f ? 1.f : 1.f, .5f);
}
static void postProto(World& w) {
    if (w.proto("rk_post") >= 0) return; Proto P; P.name = "rk_post"; P.nlod = 3; P.dist[0] = 8; P.dist[1] = 35; P.dist[2] = 260; P.radius = .6f; P.collide = true;
    for (int l = 0; l < 3; l++) { MeshBuilder b; const int S = l == 0 ? 18 : l == 1 ? 8 : 5; const float r = .0302f, R = .0345f; if (l == 2) b.cyl({0, 0, -.1f}, {0, 0, .915f}, r, r, S, M_IRON); else {
            b.lathe({{r, -.12f}, {r, .868f}}, S, {0, 0, 0}, M_IRON); std::vector<vec2> c{{r, .866f}, {R, .868f}, {R, .888f}}; const int Q = l ? 2 : 5; for (int k = 1; k <= Q; k++) { float a = PI / 2 * k / Q; c.push_back({R * std::cos(a), .888f + .032f * std::sin(a)}); } b.lathe(c, S, {0, 0, 0}, M_IRON);
            if (l == 0) for (int e = -1; e <= 1; e += 2) { std::vector<vec3> h; for (int k = 0; k <= 8; k++) { float a = PI * (k / 8.f - .5f); h.push_back({e * (r - .002f + .016f * std::cos(a)), 0, .853f + .010f * std::sin(a)}); } sweep(b, h, tube(.0042f, 5), M_IRON, 0); } }      // welded eyes for the chain
        P.lod[l] = b; }
    w.addProto(std::move(P));
}
void chainLoop(World& w, const std::vector<vec2>& p, bool closed, float pitch, const ChainPost& c) {
    postProto(w); int id = w.proto(c.model); if (id < 0) id = w.proto("rk_post"); std::vector<vec2> q; const size_t m = p.size(), segs = closed ? m : m - 1; for (size_t k = 0; k < segs; k++) { vec2 a = p[k], b = p[(k + 1) % m]; int n = std::max(1, int(length(b - a) / pitch + .5f)); for (int j = 0; j < n; j++) q.push_back(a + (b - a) * (float(j) / n)); } if (!closed) q.push_back(p.back());
    const size_t N = q.size(); Rng g(int(p[0].x * 13 + p[0].y * 7) & 0xffff); std::vector<vec3> f; for (auto& t : q) f.push_back({t.x, t.y, w.groundZ(t.x, t.y)});
    const float k = c.h / .92f; for (size_t j = 0; j < N; j++) { vec2 d = j + 1 < N ? q[j + 1] - q[j] : closed ? q[0] - q[j] : q[j] - q[j - 1]; w.put(id, f[j], std::atan2(d.y, d.x), 0, 0, {}, k, .5f); }
    for (size_t j = 0; j + 1 < N + (closed ? 1 : 0); j++) { vec3 a = f[j], b = f[(j + 1) % N]; vec2 d = normalize(vec2{b.x - a.x, b.y - a.y}); vec3 o{d.x * c.r * 1.45f, d.y * c.r * 1.45f, 0}, up{0, 0, c.h - c.hook}; chain(w, a + o + up, b - o + up, c.sag + g.gauss() * .02f); }
}

// ---- hoops and chain-link -----------------------------------------------------------------------------------------------------------------------------
void hoops(World& w, const std::vector<vec2>& p, float h, float pitch, float lift) {      // each hoop is two pitches wide and crosses its neighbours half way; two thin rails tie them
    char nm[32]; snprintf(nm, sizeof nm, "rk_hoop_%d_%d", int(h * 100 + .5f), int(pitch * 1000 + .5f)); int id = w.proto(nm); const int K = 6;
    if (id < 0) { Proto P; P.name = nm; P.nlod = 3; P.dist[0] = 9; P.dist[1] = 32; P.dist[2] = 150; P.radius = pitch * K; for (int l = 0; l < 3; l++) { MeshBuilder b; const float r = .0078f, hw = pitch * .98f; for (int k = 0; k < K; k++) { const float x = (k - (K - 1) / 2.f) * pitch, y = (k & 1 ? 1 : -1) * r * .7f; std::vector<vec3> q{{x - hw, y, -.10f}}; const int S = l == 0 ? 12 : l == 1 ? 6 : 4; for (int j = 0; j <= S; j++) { float a = PI - PI * j / S; q.push_back({x + hw * std::cos(a), y, h - hw + hw * std::sin(a)}); } q.push_back({x + hw, y, -.10f}); sweep(b, q, tube(r, l == 0 ? 7 : l == 1 ? 4 : 3), M_IRON, 0); }
            sweep(b, {{-K * pitch / 2, 0, .012f}, {K * pitch / 2, 0, .012f}}, bar(.012f, .040f, l ? 0 : .002f, l ? 0 : 1), M_IRON, 0); quiet(b, 0); P.lod[l] = b; } id = w.addProto(std::move(P)); }
    for (size_t k = 0; k + 1 < p.size(); k++) { vec2 d = p[k + 1] - p[k]; float L = length(d); if (L < .1f) continue; int n = std::max(1, int(L / (pitch * K) + .5f)); float s = L / (n * pitch * K); if (s < .6f) s = 1; for (int j = 0; j < n; j++) { vec2 q = p[k] + d * ((j + .5f) / n); w.put(id, {q.x, q.y, w.groundZ(q.x, q.y) + lift}, std::atan2(d.y, d.x), 0, 0, {}, clampf(s, .85f, 1.18f), .5f); } }
}
void meshFence2(World& w, const std::vector<vec2>& p, float h, float pitch, float lift, float hi) {      // hi: height of a second rail above the mesh, as on the lawns of the south campus (owner's film, 46 and 1858)
    MeshBuilder& b = w.st; const float H1 = std::max(h, hi); b.frame({0, 0, 0}); b.tint = {255, 255, 255}; size_t v0 = b.v.size(); std::vector<vec3> f; for (size_t k = 0; k + 1 < p.size(); k++) { vec2 d = p[k + 1] - p[k]; int n = std::max(1, int(length(d) / pitch + .5f)); for (int j = k ? 1 : 0; j <= n; j++) { vec2 q = p[k] + d * (float(j) / n); f.push_back({q.x, q.y, w.groundZ(q.x, q.y) + lift}); } }
    std::vector<vec3> t; for (auto& q : f) { t.push_back(q + vec3{0, 0, h}); b.lathe({{.030f, -.1f}, {.030f, H1 - .02f}, {.034f, H1 - .015f}, {.034f, H1 + .03f}, {.022f, H1 + .055f}, {0, H1 + .062f}}, 10, q, M_IRON); } sweep(b, t, tube(.021f, 8), M_IRON); if (hi > h) { for (auto& q : t) q.z += hi - h; sweep(b, t, tube(.021f, 8), M_IRON); } quiet(b, v0);
    // the wire: one panel a metre wide per instance, sheared to the ground
    char nm[32]; snprintf(nm, sizeof nm, "rk_mesh_%d", int(h * 100 + .5f)); int id = w.proto(nm); if (id < 0) { Proto P; P.name = nm; P.nlod = 2; P.dist[0] = 13; P.dist[1] = 70; P.radius = 1; P.shadow = false; for (int l = 0; l < 2; l++) { MeshBuilder m; const float W = 1.f, st = l ? .10f : .05f * 1.4142f, r = l ? .0022f : .0018f, H = h - .03f; auto line = [&](vec3 a, vec3 c) { uint32_t v = uint32_t(m.v.size()); m.tube({a, c}, r, 3, M_IRON); for (uint32_t k = v; k < m.v.size(); k++) { m.v[k].u = m.v[k].v = m.v[k].p.x * 2; } }; for (float x = -W / 2 - H; x < W / 2; x += st) for (int s = 0; s < 2; s++) { float x0 = x, x1 = x + H, z0 = 0, z1 = H; if (x0 < -W / 2) { z0 = -W / 2 - x0; x0 = -W / 2; } if (x1 > W / 2) { z1 = H - (x1 - W / 2); x1 = W / 2; } if (x1 - x0 < .01f) continue; line({s ? -x0 : x0, s * .004f, z0 + .02f}, {s ? -x1 : x1, s * .004f, z1 + .02f}); } P.lod[l] = m; } id = w.addProto(std::move(P)); }
    for (size_t k = 0; k + 1 < f.size(); k++) { vec3 a = f[k], d = f[k + 1] - f[k]; float L = length(vec2{d.x, d.y}); int n = std::max(1, int(L + .5f)); for (int j = 0; j < n; j++) { vec3 q = a + d * ((j + .5f) / n); w.put(id, q, std::atan2(d.y, d.x), (L / n - 1) / 2, d.z / n / 2, {}, 1, .5f); } } strip(w, f, H1); b.tint = {};
}
void meshFence(World& w, const std::vector<vec2>& p, float h, float pitch, float lift) { meshFence2(w, p, h, pitch, lift, 0); }
}  // namespace rk
