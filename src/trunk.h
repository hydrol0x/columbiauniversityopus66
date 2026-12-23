// Trunks and the feet of the main limbs as they look from close by: one body whose surface is really moved. The skeleton comes from treegrow.h. Every piece is a round of points sent out from its own axis until they meet
// the common surface of all pieces, a smooth union, so a limb grows out of its trunk with a collar and a crotch instead of a pipe joint. On that body: root flare and toes, an uneven oval section, burls, scars and stubs of lost limbs,
// the lips of old planes; and on top of it the plates and furrows of the bark sheet itself (assets/textures/bark_relief.bin, tools/cook_bark.py), which the shader goes on with at finer scale. Beyond some metres that last step sinks back
// into the body (gbuffer.vert), so that nothing jumps when a coarser level takes over.
#pragma once
#include "treegrow.h"
struct Build { float flare, toes, toe, oval, lump, burls, scars, lips, stubs, relief, fork; };      // growth above the roots (share of the radius), how many root toes and how far they stand out, flatness, unevenness; how many burls, healed scars, lips and stubs; bark relief in metres; width of the collars
static float vn3(vec3 p) { int x = int(std::floor(p.x)), y = int(std::floor(p.y)), z = int(std::floor(p.z)); float a = p.x - x, b = p.y - y, c = p.z - z; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); auto h = [&](int i, int j, int k) { return hashf(x + i + (z + k) * 157, y + j + (z + k) * 113); }; return mixf(mixf(mixf(h(0, 0, 0), h(1, 0, 0), a), mixf(h(0, 1, 0), h(1, 1, 0), a), b), mixf(mixf(h(0, 0, 1), h(1, 0, 1), a), mixf(h(0, 1, 1), h(1, 1, 1), a), b), c) * 2 - 1; }
struct Bole {
    struct Tube { std::vector<vec3> p, u; std::vector<float> r, s; bool trunk = false; int seg = -1; float k = .05f, cut = 0, u0 = 0, v0 = 0; int rep = 1; vec3 lo, hi; };
    struct Mark { float z, a, w, h, rz; int kind; float q; };      // kind 0 burl, 1 healed scar, 2 lip; w half width round the trunk, rz half height, h how far it stands out
    std::vector<Tube> t; std::vector<Mark> marks; std::vector<std::pair<float, float>> toe; Build B{}; Habit h{}; float R0 = .3f, seed = 0, ph = 0, ph3 = 0; int sheet = -1; float zc = 5;
    static const std::vector<uint8_t>& sheets() { static std::vector<uint8_t> d; static bool once = false; if (!once) { once = true; if (!readFile(assetPath("assets/textures/bark_relief.bin"), d)) d.clear(); } return d; }
    float plate(float u, float v) const {      // height of the bark sheet there, 0 to 1, about .55 on average
        const auto& d = sheets(); if (sheet < 0 || d.size() < size_t(sheet + 1) * 65536) return .55f; const uint8_t* q = &d[size_t(sheet) * 65536]; u = (u - std::floor(u)) * 256 - .5f; v = (v - std::floor(v)) * 256 - .5f; int x = int(std::floor(u)), y = int(std::floor(v)); float a = u - x, b = v - y; auto H = [&](int i, int j) { return q[((y + j) & 255) * 256 + ((x + i) & 255)] / 255.f; }; return mixf(mixf(H(0, 0), H(1, 0), a), mixf(H(0, 1), H(1, 1), a), b);
    }
    static vec3 turn(vec3 u, vec3 d) { return normalize(u - d * dot(u, d) + vec3{1e-5f, 0, 1e-5f}); }
    void add(const Seg& s, bool trunk, float cut, float k, int id, Rng& g) {
        Tube q; q.trunk = trunk; q.seg = id; q.k = k; q.cut = cut; q.p = s.p; q.r = s.rr.empty() ? s.r : s.rr; float a = 0; vec3 u{1, 0, 0}; q.lo = {1e9f, 1e9f, 1e9f}; q.hi = {-1e9f, -1e9f, -1e9f}; const size_t n = q.p.size();
        for (size_t i = 0; i < n; i++) { if (i) a += length(q.p[i] - q.p[i - 1]); q.s.push_back(a); vec3 d = normalize(q.p[std::min(n - 1, i + 1)] - q.p[i ? i - 1 : 0]); u = turn(u, d); q.u.push_back(u); if (a < cut + .5f) { q.lo = vmin(q.lo, q.p[i] - vec3{1, 1, 1} * (q.r[i] * 1.6f + k)); q.hi = vmax(q.hi, q.p[i] + vec3{1, 1, 1} * (q.r[i] * 1.6f + k)); } }
        q.cut = std::min(cut, a); q.rep = std::max(1, int(2 * PI * at(q, std::min(a * .5f, 1.4f)) / 1.2f + .5f)); q.u0 = g.f(); q.v0 = g.f(); t.push_back(std::move(q));
    }
    static size_t seg(const Tube& q, float s) { size_t i = size_t(std::upper_bound(q.s.begin(), q.s.end(), s) - q.s.begin()); return std::min(std::max<size_t>(i, 1), q.s.size() - 1) - 1; }
    static float at(const Tube& q, float s) { size_t i = seg(q, s); return mixf(q.r[i], q.r[i + 1], clampf((s - q.s[i]) / std::max(1e-5f, q.s[i + 1] - q.s[i]), 0, 1)); }
    static vec3 axis(const Tube& q, float s) { size_t i = seg(q, s), n = q.p.size(); float t = clampf((s - q.s[i]) / std::max(1e-5f, q.s[i + 1] - q.s[i]), 0, 1), t2 = t * t, t3 = t2 * t; vec3 p0 = q.p[i ? i - 1 : 0], p1 = q.p[i], p2 = q.p[i + 1], p3 = q.p[std::min(n - 1, i + 2)]; if (!i) p0 = p1 * 2 - p2; if (i + 2 >= n) p3 = p2 * 2 - p1; return (p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t2 + (p1 * 3 - p0 - p2 * 3 + p3) * t3) * .5f; }
    static vec3 along(const Tube& q, float s) { return normalize(axis(q, std::min(s + .05f, q.s.back())) - axis(q, std::max(0.f, s - .05f))); }
    static vec3 side(const Tube& q, float s) { size_t i = seg(q, s); return mix(q.u[i], q.u[i + 1], clampf((s - q.s[i]) / std::max(1e-5f, q.s[i + 1] - q.s[i]), 0, 1)); }
    float lipNoise(float a, float z) const { return .5f * std::sin(a * 5 + z * 9 + seed) + .3f * std::sin(a * 11 - z * 5 + seed * 3); }
    // half width of the trunk at height z in direction a, without its bark
    float girth(float a, float z, float r) const {
        const float dir = std::cos(a), dis = std::sin(a), up = smoothstep(zc, zc - 1.1f, z); vec3 w{dir * R0, dis * R0, z}; vec3 sd{seed * 7.3f, seed * 3.1f, seed * 5.7f};
        float o = r * (1 + up * (B.oval * std::cos(2 * (a - ph) + .22f * z) + B.oval * .5f * std::cos(3 * (a - ph3) - .35f * z))) + up * R0 * B.lump * (.62f * vn3(vec3{w.x * 2.6f, w.y * 2.6f, w.z * 1.15f} + sd) + .38f * vn3(vec3{w.x * 6.5f, w.y * 6.5f, w.z * 3.1f} + sd));
        const float zz = std::max(z, -.12f), f1 = std::exp(-std::max(0.f, zz) / (R0 * 1.15f + .04f)) * (zz < 0 ? 1 - zz * 1.5f : 1), f2 = std::exp(-std::max(0.f, zz) / (R0 * .62f + .02f)) * (zz < 0 ? 1 - zz * 2.f : 1);
        if (f1 > .004f) { size_t n = toe.size(); float best = 0; if (n > 1) for (size_t i = 0; i < n; i++) { const auto &c = toe[i], &q = toe[(i + 1) % n], &b = toe[(i + n - 1) % n]; float x = std::remainder(a + .10f * lipNoise(a, z * .4f) * .5f - c.first, 2 * PI), hw = .5f * std::fabs(std::remainder((x < 0 ? c.first - b.first : q.first - c.first), 2 * PI)); x = std::fabs(x) / std::max(.05f, hw); if (x < 1) best = std::max(best, c.second * std::pow(1 - x * x, .62f)); } o += R0 * (B.flare * f1 * (.45f + .55f * best) + B.toe * f2 * best); }
        for (auto& m : marks) {
            float dz = (z - m.z) / m.rz; if (std::fabs(dz) > 3.4f) continue; float da = std::remainder(a - m.a, 2 * PI) * R0 / m.w; if (std::fabs(da) > 3.2f) continue;
            if (m.kind == 2) { dz += m.q * .5f * da * da * .3f + .22f * std::sin(da * 2.7f + m.q * 9) ; float e = std::exp(-da * da * 1.1f), y = dz > 0 ? std::exp(-dz * dz * .55f) : std::exp(-dz * dz * 4.2f); o += m.h * e * (y - .30f * std::exp(-(dz + .95f) * (dz + .95f) * 3.f)); }
            else if (m.kind == 1) { float d = std::sqrt(da * da + dz * dz) + .13f * std::sin(std::atan2(dz, da) * 3 + m.q * 6) + .06f * std::sin(std::atan2(dz, da) * 7 + m.q * 20); o += m.h * (std::exp(-(d - 1) * (d - 1) / .11f) - .62f * std::exp(-d * d / .30f) + .55f * std::exp(-d * d / 3.2f)); }      // bark rolled in round a cut that has not quite closed
            else { const float g = .021f / m.w, d = std::sqrt(da * da + dz * dz) + .34f * vn3({w.x * 30 * g * 1.6f + m.q * 9, w.y * 30 * g * 1.6f, w.z * 30 * g * 1.6f}); o += m.h * smoothstep(1.75f, .45f, d) * (1 + .5f * vn3({w.x * 62, w.y * 62 + m.q * 9, w.z * 55})); }
        }
        return o;
    }
    // how dark or pale the wood is there: raw rims round knobs, dark hollows of scars
    float shade(float a, float z) const {
        float k = 1; for (auto& m : marks) { if (m.kind == 2) continue; const float dz = (z - m.z) / m.rz, da = std::remainder(a - m.a, 2 * PI) * R0 / m.w, d2 = da * da + dz * dz; if (d2 > 9) continue; k *= 1 - (m.kind ? .70f * std::exp(-d2 * 2.6f) : .62f * std::exp(-d2 * .42f)); } return k;
    }
    float dist(const Tube& q, vec3 p) const {
        if (q.trunk) { size_t i = 0, n = q.p.size(); while (i + 2 < n && p.z > q.p[i + 1].z) i++; vec3 a = q.p[i], b = q.p[i + 1]; const float t = (p.z - a.z) / std::max(1e-4f, b.z - a.z), z = clampf(p.z, q.p[0].z, q.p[n - 1].z); const float s = q.s[i] + clampf(t, 0, 1) * (q.s[i + 1] - q.s[i]); vec3 c = axis(q, s); vec3 d = p - c; const float over = p.z - z; float r = girth(std::atan2(d.y, d.x), z, at(q, s)); const float l = std::sqrt(d.x * d.x + d.y * d.y); vec3 ax = normalize(b - a); if (over > 0) return std::sqrt(l * l + over * over * 1.7f) - r; return (l - r) * std::max(.6f, ax.z); }
        float best = 1e9f; size_t bi = 0; float bt = 0; for (size_t i = 0; i + 1 < q.p.size() && q.s[i] < q.cut + .9f; i++) { vec3 a = q.p[i], e = q.p[i + 1] - a; float t = clampf(dot(p - a, e) / std::max(1e-9f, dot(e, e)), 0, 1); vec3 d = p - a - e * t; float l = dot(d, d); if (l < best) { best = l; bi = i; bt = t; } }
        const float s = q.s[bi] + bt * (q.s[bi + 1] - q.s[bi]); best = length(p - axis(q, s)); const float r = mixf(q.r[bi], q.r[bi + 1], bt); return best - r * (1 + smoothstep(q.cut, q.cut - .4f, s) * (.11f * vn3(p * (.55f / std::max(.03f, r)) + vec3{seed, float(q.seg), 0}) + .05f * vn3(p * (1.7f / std::max(.03f, r)) + vec3{float(q.seg), seed, 0})));
    }
    static bool in(const Tube& q, vec3 p) { return p.x > q.lo.x && p.y > q.lo.y && p.z > q.lo.z && p.x < q.hi.x && p.y < q.hi.y && p.z < q.hi.z; }
    float field(vec3 p, const std::vector<const Tube*>& near) const { float f = 1e9f; for (auto* q : near) { if (near.size() > 1 && !in(*q, p)) continue; float d = dist(*q, p); const float k = q->k; if (f > 1e8f) { f = d; continue; } const float x = std::max(k - std::fabs(f - d), 0.f) / k; f = std::min(f, d) - x * x * x * k / 6; } return f; }
    std::vector<const Tube*> around(vec3 c, float R, const Tube& own) const { std::vector<const Tube*> v; if (&own != &t[0] && c.x > t[0].lo.x - R && c.x < t[0].hi.x + R && c.y > t[0].lo.y - R && c.y < t[0].hi.y + R && c.z < t[0].hi.z + R) v.push_back(&t[0]); v.push_back(&own); if (&own != &t[0] && v[0] != &t[0]) v[0] = &own; for (auto& q : t) if (&q != &own && &q != &t[0] && c.x > q.lo.x - R && c.y > q.lo.y - R && c.z > q.lo.z - R && c.x < q.hi.x + R && c.y < q.hi.y + R && c.z < q.hi.z + R) v.push_back(&q); return v; }
    // out along e from the axis point c until the surface is met
    float out(const Tube& q, vec3 c, vec3 e, float r, const std::vector<const Tube*>& near) const { float x = r * .72f; const float most = r * 1.9f + q.k + .10f; for (int i = 0; i < 18 && x < most; i++) { float f = field(c + e * x, near); if (f > 1e8f) return r; if (f > -4e-4f) { x = std::max(x - f, r * .4f); break; } x += std::max(-f * .92f, 4e-4f); } return x; }
    float reach(int id, vec3 c, vec3 e, float r) const { for (auto& q : t) if (q.seg == id) { const float x = out(q, c, e, r, around(c, r * 2 + .2f, q)); return std::fabs(x - r) < r * .8f + .12f ? x : r; } return r; }      // for the strings of lights
    const Tube* find(int id) const { for (auto& q : t) if (q.seg == id) return &q; return nullptr; }
    void mesh(Mesh& m, int lod) const {
        const auto& hb = h; const bool pl = hb.bark == M_BARK_PLANE; const float vs = hb.bark == M_BARK_ROUGH || hb.bark == M_BARK_SHAG ? .5f : 1.f;
        for (auto& q : t) {
            const float edge0 = lod == 0 ? q.trunk ? .0165f : .021f : lod == 1 ? .050f : .13f, L = q.cut; const float rm = q.trunk ? R0 : at(q, .3f); const int unit = q.trunk && lod < 2 ? 16 : 8; int n0 = unit * std::max(1, int(2 * PI * rm / edge0 / unit + .5f)); if (lod == 2) n0 = std::max(q.trunk ? 16 : 8, std::min(n0, 16));
            struct Ring { float s; int n; }; std::vector<Ring> rg; float s = q.trunk ? std::max(0.f, -.14f - q.p[0].z) : 0; int cur = n0; while (true) {      // rings as far apart as the eye can tell, coarser with the height above it
                const float z = axis(q, s).z, far = std::max(0.f, std::max(z - 2.3f, q.trunk ? 0.f : s - 1.2f)), e = edge0 * (1 + far * (lod ? .35f : .62f)); while (cur / 2 >= (lod == 2 ? 8 : 12) && cur % 2 == 0 && 2 * PI * at(q, s) / cur < e * .62f) cur /= 2; rg.push_back({s, cur}); if (s >= L - 1e-4f) break; float ds = e * (lod == 0 ? sheet == 1 ? 2.0f : 2.4f : 2.2f); if (lod == 2) ds = z < .4f ? .13f : .34f; s = s + ds > L - ds * .4f ? L : s + ds; }
            uint32_t prev = 0; int pn = 0; std::vector<uint8_t> hid; size_t v0 = m.v.size();
            for (size_t k = 0; k < rg.size(); k++) {
                const float s1 = rg[k].s, r = at(q, s1); const int n = rg[k].n; vec3 c = axis(q, s1), d = along(q, s1), u = turn(side(q, s1), d), w = cross(d, u); auto near = around(c, r * 2 + q.k + .12f, q); const uint32_t b = uint32_t(m.v.size()); const float vv = q.v0 * 2.4f * (vs * 2) / 2 + s1;
                const float inner = clampf(.55f + .45f * length(vec2{c.x, c.y}) / (hb.R * .8f) + .35f * clampf(1 - c.z / hb.base, 0, 1), .55f, 1), fade = smoothstep(L + .02f, L - (q.trunk ? .9f : .6f), s1) * smoothstep(.035f, .10f, r);
                const float f0 = smoothstep(.040f, .010f, r), up = pl ? mixf(.74f, 1.10f, smoothstep(.5f, 5.5f, c.z)) : mixf(1.f, .86f, smoothstep(1.5f, 5, c.z)); const float tb[3] = {mixf(hb.bt.r * up, hb.tt.r, f0), mixf(hb.bt.g * up, hb.tt.g, f0), mixf(hb.bt.b * up * (pl ? mixf(.90f, 1.f, smoothstep(.5f, 5, c.z)) : 1), hb.tt.b, f0)};
                for (int j = 0; j <= n; j++) {
                    if (j == n) { Vtx v = m.v[b]; v.u = 1.2f * (q.rep + q.u0); m.v.push_back(v); hid.push_back(hid[b - v0]); continue; }
                    const float a = 2 * PI * j / n; vec3 e = u * std::cos(a) + w * std::sin(a); const float x = out(q, c, e, r, near); vec3 p = c + e * x; bool in = false; float close = 1; vec3 deep{}; if (near.size() > 1) { const float mine = dist(q, p); float own = 1; for (auto* o : near) if (o != &q) { const float dd = dist(*o, p); if (o->trunk ? p.z < o->p.back().z - edge0 : dot(p - o->p[0], normalize(o->p[1] - o->p[0])) > .01f + edge0 * .4f) own = std::min(own, dd - mine); close = std::min(close, smoothstep(.0f, std::max(q.k, o->k) * 1.1f, dd)); } in = own < -(.012f + edge0); deep = e * clampf(-own * .8f, 0, .03f + edge0 * .3f); }      // each stretch of the common surface belongs to the piece it lies nearest to; the others dip under it there
                    vec3 N; { const float h1 = lod == 0 ? .008f : lod == 1 ? .02f : .05f; const vec3 K[4] = {{1, -1, -1}, {-1, -1, 1}, {-1, 1, -1}, {1, 1, 1}}; vec3 g{}; for (auto& k4 : K) g += k4 * field(p + k4 * h1, near); N = normalize(g); if (dot(N, e) < .02f) N = normalize(N + e * (.05f - dot(N, e))); }
                    float ao = 1; if (lod < 2) { ao = clampf(.30f + .70f * field(p + N * .05f, near) / .05f, .25f, 1) * clampf(.45f + .55f * field(p + N * .16f, near) / .16f, .4f, 1); }
                    const float U = 1.2f * (float(q.rep) * j / n + q.u0); float rel = 0; if (lod == 0 && sheet >= 0) { rel = (plate(U / 1.2f, vv * vs / 1.2f) - .60f) * B.relief * fade * (.35f + .65f * close); if (sheet == 1) { const vec3 k9{p.x * 44, p.y * 44, p.z * 9 + seed}; rel += fade * (.030f * std::max(0.f, vn3(k9) - .30f) + .007f * vn3(p * 58)); } }      // strips that have come loose stand off the trunk
                    Vtx v{}; v.p = p; const float q8 = clampf(rel / .045f, -1, 1); const int qi = int(std::lround(q8 * 127)); v.p += N * (qi / 127.f * .045f) - deep; v.n = packN(N); v.u = U; v.v = vv * vs; { const float sh = q.trunk && marks.size() ? std::pow(shade(std::atan2(e.y, e.x), p.z), .6f) : 1; for (int i = 0; i < 3; i++) v.c[i] = uint8_t(std::min(255.f, tb[i] * sh)); } v.mat = uint8_t(hb.bark); v.ex[0] = 255; v.ex[1] = uint8_t(128 + qi); v.ex[2] = uint8_t(inner * ao * 255); v.ex[3] = enc(r); m.v.push_back(v); hid.push_back(in);
                }
                auto tri = [&](uint32_t a, uint32_t x, uint32_t y) { if (hid[a - v0] && hid[x - v0] && hid[y - v0]) return; m.i.push_back(a); m.i.push_back(x); m.i.push_back(y); };
                if (k) { if (pn == n) for (int j = 0; j < n; j++) { uint32_t A = prev + j, C = b + j; if ((j + k) & 1) { tri(A, A + 1, C + 1); tri(A, C + 1, C); } else { tri(A, A + 1, C); tri(A + 1, C + 1, C); } } else { const int f = pn / n; for (int j = 0; j < n; j++) { uint32_t A = prev + j * f, C = b + j; for (int i = 0; i < f; i++) tri(A + i, A + i + 1, i * 2 < f ? C : C + 1); tri(A + f / 2, C + 1, C); } } }
                prev = b; pn = n;
            }
            if (L >= q.s.back() - 1e-3f) { const uint32_t c = uint32_t(m.v.size()); Vtx v = m.v[prev]; vec3 o{}; for (int j = 0; j < pn; j++) o += m.v[prev + j].p; vec3 d = along(q, L); v.p = o * (1.f / pn) + d * (at(q, L) * (q.trunk ? .15f : -.25f)); v.n = packN(d); m.v.push_back(v); hid.push_back(0); for (int j = 0; j < pn; j++) { m.i.push_back(prev + j); m.i.push_back(prev + j + 1); m.i.push_back(c); } }
        }
    }
    static uint8_t enc(float r) { return uint8_t(clampf(std::sqrt(r / .6f) * 255 + .5f, 1, 255)); }
};
