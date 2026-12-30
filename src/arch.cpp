// Classical building blocks shared by every hero building: cornices, crests, porticoes, domes, roofs,
// and "dress", which turns surveyed LoD2 wall polygons into detailed facades.
#include "world.h"
Path rectPath(float x0, float y0, float x1, float y1) { return {{{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}, true}; }
static vec2 nrmOut(vec2 a, vec2 b) { vec2 d = normalize(b - a); return {d.y, -d.x}; }
Path inset(const Path& p, float d) {
    Path r; r.closed = p.closed; int n = int(p.p.size());
    for (int k = 0; k < n; k++) { vec2 a = p.closed || k ? nrmOut(p.p[(k + n - 1) % n], p.p[k]) : nrmOut(p.p[0], p.p[1]), b = p.closed || k + 1 < n ? nrmOut(p.p[k], p.p[(k + 1) % n]) : a, h = normalize(a + b); float c = std::max(.35f, dot(h, a)); r.p.push_back(p.p[k] - h * (d / c)); }
    return r;
}
Path facePath(const Face& f, const std::vector<vec2>& l) { float c = std::cos(f.yaw), s = std::sin(f.yaw); Path r; r.closed = false; for (auto& q : l) r.p.push_back({f.o.x + q.x * c - q.y * s, f.o.y + q.x * s + q.y * c}); return r; }
void along(const Path& p, float sp, float out, const std::function<void(vec2, float)>& fn) {
    int n = int(p.p.size()), S = p.closed ? n : n - 1;
    for (int k = 0; k < S; k++) { vec2 a = p.p[k], b = p.p[(k + 1) % n]; float L = length(b - a); if (L < sp * .5f) continue; vec2 d = (b - a) * (1 / L), o{d.y, -d.x}; float yaw = std::atan2(d.y, d.x); int m = std::max(1, int(L / sp + .5f)); for (int i = 0; i < m; i++) { vec2 q = a + d * (L * (i + .5f) / m) + o * out; fn(q, yaw); } }
}
static void ring(World& w, const Path& p, const std::vector<Prof>& pr, float z, Mat m, Tint t) { w.st.frame({0, 0, 0}); w.st.tint = t; w.st.sweep(p.p, p.closed, pr, z, m); w.st.tint = {}; }
void band(World& w, const Path& p, float z, float h, float pr, Mat m, Tint t) { ring(w, p, {{0, 0}, {pr * .35f, 0}, {pr * .45f, h * .22f}, {pr, h * .38f}, {pr, h * .82f}, {pr * .9f, h * .9f}, {0, h}}, z, m, t); }
void crestRow(World& w, const Path& p, float z, float sp, float sc, const char* proto, Tint t, float out) { int id = w.proto(proto); if (id >= 0) along(p, sp, out, [&](vec2 q, float yaw) { w.put(id, {q.x, q.y, z}, yaw, 0, 0, t, sc); }); }
void cornice(World& w, const Path& p, float zt, float h, float pr, Mat m, Tint t, int fl, float ms) {
    float z = zt - h; ring(w, p, corniceClassical(h, pr), z, m, t);
    if (fl & CO_DENTIL) along(p, .26f * std::max(.8f, h), pr * .165f, [&](vec2 q, float yaw) { w.put("dentil", {q.x, q.y, z + h * .17f}, yaw, 0, 0, t, std::max(.8f, h)); });
    if (fl & CO_MOD) { int id = w.proto("modillion"); float s = clampf(pr * .5f / .55f, .5f, 1.6f); if (id >= 0) along(p, ms, pr * .35f, [&](vec2 q, float yaw) { w.put(id, {q.x, q.y, z + h * .5f - .35f * s}, yaw, 0, 0, t, s); }); }
    if (fl & CO_COPPER) { ring(w, p, {{0, -.02f}, {pr + .015f, -.02f}, {pr + .02f, 0}, {pr + .10f, .10f}, {pr + .13f, .24f}, {pr + .13f, .30f}, {pr + .05f, .32f}, {pr - .30f, .20f}, {0, .26f}}, zt, M_COPPER, {}); if (fl & CO_CREST) crestRow(w, p, zt + .28f, .62f, 1.15f, "antefix_copper", {}, pr + .02f); }
    else if (fl & CO_CREST) crestRow(w, p, zt, .80f, 1.35f, "antefix", t, pr - .12f);
}
void entablature(World& w, const Path& p, float z, float h, float pr, Mat m, Tint t, int fl) {   // architrave (three fasciae), frieze, cornice
    float a = h * .30f, f = h * .60f; ring(w, p, {{.0f, 0}, {.03f, 0}, {.03f, a * .28f}, {.06f, a * .30f}, {.06f, a * .60f}, {.09f, a * .62f}, {.09f, a * .86f}, {.15f, a * .92f}, {.15f, a}, {.03f, a + .02f}, {.03f, f}}, z, m, t); cornice(w, p, z + h, h - f, pr, m, t, fl);
}
vec2 gSeam{.012f, .035f};      // half the breadth and the height of a roof's standing seams; a hall with battens sets its own and puts these back
void hipRoof(World& w, const Path& p, float z, float over, float in, float rise, Mat em, Mat tm, Tint te, Tint tt) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); Path o = inset(p, -over), i = inset(p, in); int n = int(p.p.size()); b.tint = te;
    for (int k = 0; k < n; k++) { int q = (k + 1) % n; vec3 A{o.p[k].x, o.p[k].y, z}, B{o.p[q].x, o.p[q].y, z}, C{i.p[q].x, i.p[q].y, z + rise}, D{i.p[k].x, i.p[k].y, z + rise}; b.quad(A, B, C, D, em); if (em == M_COPPER) { vec3 u = B - A; float L = length(u); u = u * (1 / L); vec3 nn = normalize(cross(B - A, D - A)); for (float ta = seam0(dot(A, u)); ta < L; ta += .56f) { vec3 a = A + u * ta; vec3 dn = normalize(D - A - u * dot(D - A, u)); float len = length(D - A - u * dot(D - A, u)); float c0 = dot(D - A, u), c1 = L - dot(C - A, u); float lim = 1; if (c0 > 0 && ta < c0) lim = ta / c0; if (c1 > 0 && L - ta < c1) lim = std::min(lim, (L - ta) / c1); vec3 e = a + dn * (len * lim), sd = u * gSeam.x, up = nn * gSeam.y; b.quad(a - sd + up, a + sd + up, e + sd + up, e - sd + up, em); b.quad(a - sd, a - sd + up, e - sd + up, e - sd, em); b.quad(a + sd + up, a + sd, e + sd, e + sd + up, em); } } }
    std::vector<vec3> t; for (auto& q : i.p) t.push_back({q.x, q.y, z + rise}); b.tint = tt; b.poly(t, tm); b.tint = {};
}
void text3d(World& w, const std::string& s, vec3 p, float yaw, Tint t, float sc) { int id = w.proto(s); if (id >= 0) w.put(id, p, yaw, 0, 0, t, sc); }
void pediment(World& w, const Face& f, float xc, float hw, float y0, float y1, float z, float rise, Mat m, Tint t, Mat roof) {
    MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = t; float th = rise * .17f + .12f; b.tri({xc - hw + .3f, y0 + .35f, z}, {xc + hw - .3f, y0 + .35f, z}, {xc, y0 + .35f, z + rise}, m); vec3 ap{xc, 0, z + rise};
    for (int s = -1; s <= 1; s += 2) { vec3 e{xc + s * hw, 0, z}; vec3 d = ap - e; vec3 n = normalize(vec3{s > 0 ? d.z : -d.z, 0, s > 0 ? -d.x : d.x}); const float o[4] = {0, .45f, .75f, 1.f}, pr[3] = {.22f, .02f, -.05f}; for (int q = 0; q < 3; q++) { vec3 u0 = n * (th * o[q]), u1 = n * (th * o[q + 1]), Y{0, y0 + pr[q], 0}; vec3 A = e + u0 + Y, B = ap + u0 + Y, C = ap + u1 + Y, D = e + u1 + Y; if (s < 0) b.quad(A, B, C, D, m); else b.quad(B, A, D, C, m); vec3 Yb{0, y0 + .5f, 0}; if (s < 0) b.quad(e + u0 + Yb, ap + u0 + Yb, B, A, m); else b.quad(ap + u0 + Yb, e + u0 + Yb, A, B, m); }
        vec3 u = n * th, F0{0, y0 - .05f, 0}, F1{0, y1, 0}; b.tint = {}; if (s < 0) b.quad(e + u + F0, ap + u + F0, ap + u + F1, e + u + F1, roof); else b.quad(ap + u + F0, e + u + F0, e + u + F1, ap + u + F1, roof); b.tint = t; b.quad(e + F0, e + u + F0, e + u + F1, e + F1, m); b.quad(e + u + F0, e + F0, e + F1, e + u + F1, m); }
    b.tri({xc + hw, y1, z}, {xc - hw, y1, z}, {xc, y1, z + rise}, m); b.tint = {}; b.frame({0, 0, 0});
}
void portico(World& w, const Face& f, const Portico& o) {
    MeshBuilder& b = w.st; float half = (o.n - 1) * o.spacing / 2, x0 = o.xc - half - o.r * 1.15f, x1 = o.xc + half + o.r * 1.15f, D = o.depth, yc = -D + o.r * 1.4f, zt = o.zFloor + o.colH, yf = yc - o.r * .95f; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = {};
    float sx0 = x0 - .35f, sx1 = x1 + .35f, sy = yc - o.r * 1.55f;
    if (o.zFloor > o.zGround + .05f) { b.box({sx0, sy, o.zGround - .6f}, {sx1, .1f, o.zFloor}, M_GRANITE, 8 | 16); if (o.steps) { int n = std::max(1, int((o.zFloor - o.zGround) / .16f + .5f)); float r = (o.zFloor - o.zGround) / n; for (int k = 1; k < n; k++) b.box({sx0 - (o.n > 4 ? 0 : k * .32f), sy - k * .34f, o.zGround - .6f}, {sx1 + (o.n > 4 ? 0 : k * .32f), .1f, o.zFloor - k * r}, M_GRANITE, 8 | 16); } }
    int id = o.col ? w.proto(o.col) : -1; for (int k = 0; k < o.n; k++) { float x = o.xc - half + k * o.spacing; if (id >= 0) { vec3 p = b.xf({x, yc, o.zFloor}); w.put(id, p, f.yaw, 0, 0, o.t, o.scaleOf(w)); } else { b.tint = o.t; b.column({x, yc, o.zFloor}, o.colH, o.r, o.order, o.m, o.flutes); b.tint = {}; } }
    if (o.antae > 0) { b.tint = o.t; for (int s = 0; s < 2; s++) { float x = s ? x1 - o.antae : x0; b.box({x, -.35f, o.zFloor}, {x + o.antae, .05f, zt}, o.m, 8 | 16 | 32); b.box({x - .06f, -.42f, o.zFloor}, {x + o.antae + .06f, .05f, o.zFloor + .4f}, o.m, 8); b.box({x - .06f, -.42f, zt - .4f}, {x + o.antae + .06f, .05f, zt}, o.m, 8); } b.tint = {}; }
    // soffit, entablature block and roof slab
    b.tint = o.t; float bi = yc + o.r * .95f; b.box({x0, yf, zt}, {x1, .1f, zt + o.entH - .02f}, o.m, 8 | 16); b.quad({x0, 0, zt + .35f}, {x1, 0, zt + .35f}, {x1, bi, zt + .35f}, {x0, bi, zt + .35f}, o.m); b.quad({x0, bi, zt}, {x1, bi, zt}, {x1, yf, zt}, {x0, yf, zt}, o.m); b.quad({x1, bi, zt}, {x0, bi, zt}, {x0, bi, zt + .36f}, {x1, bi, zt + .36f}, o.m); b.quad({x0 + o.r * 1.9f, bi, zt}, {x0 + o.r * 1.9f, 0, zt}, {x0, 0, zt}, {x0, bi, zt}, o.m); b.quad({x1, bi, zt}, {x1, 0, zt}, {x1 - o.r * 1.9f, 0, zt}, {x1 - o.r * 1.9f, bi, zt}, o.m); b.tint = {}; b.frame({0, 0, 0});
    Path p = facePath(f, {{x0, 0}, {x0, yf}, {x1, yf}, {x1, 0}}); float pr = o.entH * .42f; entablature(w, p, zt, o.entH, pr, o.m, o.t, CO_DENTIL);
    b.frame({f.o.x, f.o.y, 0}, f.yaw); if (o.text) text3d(w, o.text, b.xf({o.xc, yf - .035f, zt + o.entH * .45f}), f.yaw);
    b.tint = {}; b.quad({x0 - pr, yf - pr, zt + o.entH + .02f}, {x1 + pr, yf - pr, zt + o.entH + .02f}, {x1 + pr, .1f, zt + o.entH + .12f}, {x0 - pr, .1f, zt + o.entH + .12f}, M_COPPER); b.frame({0, 0, 0});
    if (o.pediment) pediment(w, f, o.xc, (x1 - x0) / 2 + pr, yf - pr + .2f, .1f, zt + o.entH + .05f, ((x1 - x0) / 2 + pr) * .24f, o.m, o.t, M_COPPER);
}
void domeCap(World& w, vec2 c, float r, float z0, float z1, int st, Mat m, Tint t, int seg) {
    // low stepped rings at the springing, then a smooth spherical cap with faint course joints
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); b.tint = t; std::vector<vec2> p; float h = z1 - z0, R = (r * r + h * h) / (2 * h); auto rad = [&](float z) { float q = z + R - h; return std::sqrt(std::max(0.f, R * R - q * q)); }; float zs = 0; p.push_back({r, 0});
    for (int k = 0; k < st; k++) { float sh = h * .045f; p.push_back({p.back().x, zs + sh}); zs += sh; p.push_back({rad(zs + sh * (k + 1 < st ? 1.f : 0.f)) + .02f, zs}); }
    b.lathe(p, seg, {c.x, c.y, z0}, m, 0, 2 * PI, false); std::vector<vec2> q; int n = 28; for (int k = 0; k <= n; k++) { float a = float(k) / n, z = zs + (h - zs) * std::sin(a * PI / 2); q.push_back({rad(z), z}); if (k && k < n - 2 && k % 2 == 0) { q.push_back({rad(z) - .03f, z + .012f}); } }
    q.back().x = 0; b.lathe(q, seg, {c.x, c.y, z0}, m); b.tint = {};
}
void lanternTop(World& w, vec2 c, float r, float z0, float z1, Mat s, Mat cap) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); float h = z1 - z0; b.lathe({{r * 1.5f, 0}, {r * 1.5f, h * .05f}, {r * 1.25f, h * .07f}, {r * 1.25f, h * .12f}, {r * 1.05f, h * .13f}}, 32, {c.x, c.y, z0}, s); for (int k = 0; k < 8; k++) { float a = k * PI / 4; b.column({c.x + r * std::cos(a), c.y + r * std::sin(a), z0 + h * .13f}, h * .36f, r * .11f, 0, s, false, 12); } b.cyl({c.x, c.y, z0 + h * .12f}, {c.x, c.y, z0 + h * .5f}, r * .62f, r * .62f, 24, M_DARK, false);
    b.lathe({{r * 1.1f, h * .49f}, {r * 1.1f, h * .53f}, {r * 1.32f, h * .57f}, {r * 1.32f, h * .59f}, {r * 1.05f, h * .60f}, {r * 1.0f, h * .64f}, {r * .85f, h * .70f}, {r * .55f, h * .76f}, {r * .22f, h * .80f}, {r * .16f, h * .83f}, {r * .30f, h * .87f}, {r * .30f, h * .90f}, {r * .10f, h * .94f}, {.02f, h}}, 32, {c.x, c.y, z0}, cap);
}
// ---- surveyed walls -> facades ---------------------------------------------------------------
std::vector<WallFace> wallFaces(const Building& b, std::vector<const Building::Surf*>* odd) {
    std::vector<WallFace> r;
    for (auto& s : b.surf) {
        if (s.t != 'W' || s.p.size() < 3) continue; vec3 n{0, 0, 0}; for (size_t i = 0; i < s.p.size(); i++) n += cross(s.p[i], s.p[(i + 1) % s.p.size()]); n = normalize(n); vec2 t{-n.y, n.x}; float u0 = 1e9f, u1 = -1e9f, z0 = 1e9f, z1 = -1e9f; for (auto& p : s.p) { float u = p.x * t.x + p.y * t.y; u0 = std::min(u0, u); u1 = std::max(u1, u); z0 = std::min(z0, p.z); z1 = std::max(z1, p.z); }
        float off = s.p[0].x * n.x + s.p[0].y * n.y, area = 0; for (size_t i = 0; i < s.p.size(); i++) { auto &a = s.p[i], &c = s.p[(i + 1) % s.p.size()]; area += (a.x * t.x + a.y * t.y) * c.z - (c.x * t.x + c.y * t.y) * a.z; } area = std::fabs(area) / 2; if (std::fabs(n.z) > .1f || area < .93f * (u1 - u0) * (z1 - z0)) { if (odd) odd->push_back(&s); continue; } if (u1 - u0 < .02f) continue;
        WallFace f; f.f.o = {t.x * u0 + n.x * off, t.y * u0 + n.y * off, z0}; f.f.yaw = std::atan2(t.y, t.x); f.f.len = u1 - u0; f.z0 = z0; f.z1 = z1; r.push_back(f);
    }
    for (bool ch = true; ch;) { ch = false; for (size_t i = 0; i < r.size() && !ch; i++) for (size_t j = 0; j < r.size(); j++) { if (i == j || std::fabs(r[i].z1 - r[j].z1) > .15f || std::fabs(r[i].z0 - r[j].z0) > .3f) continue; float dy = std::fabs(std::remainder(r[i].f.yaw - r[j].f.yaw, 2 * PI)); if (dy > .04f) continue; vec2 e{r[i].f.o.x + std::cos(r[i].f.yaw) * r[i].f.len, r[i].f.o.y + std::sin(r[i].f.yaw) * r[i].f.len}; if (length(e - vec2{r[j].f.o.x, r[j].f.o.y}) > .12f) continue; vec2 e2{r[j].f.o.x + std::cos(r[j].f.yaw) * r[j].f.len, r[j].f.o.y + std::sin(r[j].f.yaw) * r[j].f.len}, a{r[i].f.o.x, r[i].f.o.y}, d = e2 - a; r[i].f.yaw = std::atan2(d.y, d.x); r[i].f.len = length(d); r.erase(r.begin() + j); ch = true; break; } }
    return r;
}
std::vector<std::pair<Path, float>> roofPaths(const std::vector<WallFace>& F, float minLen) {
    std::vector<std::pair<Path, float>> out; std::vector<char> used(F.size()); auto A = [&](size_t k) { return vec2{F[k].f.o.x, F[k].f.o.y}; }; auto B = [&](size_t k) { return vec2{F[k].f.o.x + std::cos(F[k].f.yaw) * F[k].f.len, F[k].f.o.y + std::sin(F[k].f.yaw) * F[k].f.len}; };
    for (size_t s = 0; s < F.size(); s++) {
        if (used[s]) continue; std::vector<size_t> c{s}; used[s] = 1; bool closed = false; auto find = [&](vec2 q, bool fwd) { for (size_t k = 0; k < F.size(); k++) if (!used[k] && std::fabs(F[k].z1 - F[s].z1) < .3f && length((fwd ? A(k) : B(k)) - q) < .25f) return int(k); return -1; };
        while (true) { if (c.size() > 2 && length(B(c.back()) - A(c.front())) < .25f) { closed = true; break; } int k = find(B(c.back()), true); if (k < 0) break; used[k] = 1; c.push_back(k); } if (!closed) while (true) { int k = find(A(c.front()), false); if (k < 0) break; used[k] = 1; c.insert(c.begin(), k); }
        Path p; p.closed = closed; float L = 0; for (size_t k : c) { p.p.push_back(A(k)); L += F[k].f.len; } if (!closed) p.p.push_back(B(c.back())); if (L >= minLen) out.push_back({p, F[s].z1});
    }
    return out;
}
void dress(World& w, const Building& b, const std::function<bool(const WallFace&, FacadeSpec&)>& spec, Mat wm, Tint wt, Mat rm, Tint rt) {
    std::vector<const Building::Surf*> odd; auto F = wallFaces(b, &odd); MeshBuilder& m = w.st; m.frame({0, 0, 0}); int self = int(&b - w.bld.data());
    for (auto* s : odd) { m.tint = wt; m.poly(s->p, wm); } for (auto& s : b.surf) if (s.t == 'R') { m.tint = rt; m.poly(s.p, rm); } m.tint = {};
    for (auto& f : F) {
        float cx = f.f.o.x + std::cos(f.f.yaw) * f.f.len / 2, cy = f.f.o.y + std::sin(f.f.yaw) * f.f.len / 2, nx = std::sin(f.f.yaw), ny = -std::cos(f.f.yaw); float nb = roofAt({cx + nx * .7f, cy + ny * .7f}, self); if (nb > f.z1 - .5f && (cy < 600 || std::min({roofAt({cx + nx * .2f, cy + ny * .2f}, self), roofAt({cx - ny * f.f.len * .48f + nx * .2f, cy + nx * f.f.len * .48f + ny * .2f}, self), roofAt({cx + ny * f.f.len * .48f + nx * .2f, cy - nx * f.f.len * .48f + ny * .2f}, self)}) > f.z1 - .5f)) continue; float g = std::min({w.groundZ(cx + nx * .8f, cy + ny * .8f), w.groundZ(f.f.o.x + nx * .8f, f.f.o.y + ny * .8f), w.groundZ(2 * cx - f.f.o.x + nx * .8f, 2 * cy - f.f.o.y + ny * .8f)});
        FacadeSpec s; bool ok = f.f.len > .8f && spec(f, s); if (!ok) { m.frame({f.f.o.x, f.f.o.y, 0}, f.f.yaw); m.tint = wt; m.quad({0, 0, f.z0}, {f.f.len, 0, f.z0}, {f.f.len, 0, f.z1}, {0, 0, f.z1}, wm); m.tint = {}; m.frame({0, 0, 0}); continue; } (void)g; if (s.seedBase < 0) continue; facade(w, f.f, s);
    }
}
std::vector<Row> levels(float z0, const std::vector<std::pair<float, Row>>& lv) { std::vector<Row> r; float z = z0; for (auto& l : lv) { if (l.first <= z + .01f) continue; Row q = l.second; q.h = l.first - z; if (q.sill > 5) q.sill -= z; r.push_back(q); z = l.first; } return r; }
