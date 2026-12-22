import re
p='src/halls_roof.h'; s=open(p).read()
a='}  // namespace halls'; assert s.count(a)==1
s=s.replace(a,'''// Copper roof plane with standing seams: one strip of metal between two seams, tint(middle of the strip, its place along the eave) gives each its own patina
inline void seamed(MeshBuilder& s, const std::vector<vec3>& p, const std::function<Tint(vec3, float)>& tint) {
    s.frame({0, 0, 0}); vec3 n{0, 0, 0}; for (size_t k = 0; k < p.size(); k++) n += cross(p[k] - p[0], p[(k + 1) % p.size()] - p[0]); n = normalize(n); vec3 dn = normalize(vec3{n.x * n.z, n.y * n.z, -(n.x * n.x + n.y * n.y)}), al = cross(dn, n); float a0 = 1e9f, a1 = -1e9f; for (auto& q : p) { float a = dot(q - p[0], al); a0 = std::min(a0, a); a1 = std::max(a1, a); }
    std::vector<float> A{a0}; for (float a = a0 + seam0(a0 + dot(p[0], al)); a < a1; a += .56f) if (a > a0 + .02f && a < a1 - .02f) A.push_back(a); A.push_back(a1); const float o0 = dot(p[0], al);
    auto clip = [&](std::vector<vec3> v, float c, float sg) { std::vector<vec3> o; for (size_t k = 0; k < v.size(); k++) { vec3 a = v[k], b = v[(k + 1) % v.size()]; float da = sg * (dot(a - p[0], al) - c), db = sg * (dot(b - p[0], al) - c); if (da >= 0) o.push_back(a); if (da * db < 0) o.push_back(mix(a, b, da / (da - db))); } return o; };
    for (size_t k = 0; k + 1 < A.size(); k++) { std::vector<vec3> v = clip(clip(p, A[k], 1), A[k + 1], -1); if (v.size() < 3) continue; vec3 c{0, 0, 0}; for (auto& q : v) c += q * (1.f / v.size()); s.tint = tint(c, A[k] + o0); s.poly(v, M_COPPER); }
    for (size_t j = 1; j + 1 < A.size(); j++) { const float a = A[j]; float lo = 1e9f, hi = -1e9f; for (size_t k = 0; k < p.size(); k++) { vec3 u = p[k] - p[0], v = p[(k + 1) % p.size()] - p[0]; float da = dot(u, al) - a, db = dot(v, al) - a; if (da * db < 0) { float t = dot(mix(u, v, da / (da - db)), dn); lo = std::min(lo, t); hi = std::max(hi, t); } } if (hi - lo < .2f) continue; vec3 b = p[0] + al * a, P = b + dn * lo, B = b + dn * hi, u = n * .045f, sd = al * .014f; s.tint = tint(P, a + o0); s.quad(P - sd + u, B - sd + u, B + sd + u, P + sd + u, M_COPPER); s.quad(P - sd, B - sd, B - sd + u, P - sd + u, M_COPPER); s.quad(B + sd, P + sd, P + sd + u, B + sd + u, M_COPPER); }
    s.tint = {};
}
// one strip's colour: h random number of the strip, y: how far it goes to yellow-green
inline Tint aged(Tint t, float g, float y) { return {uint8_t(clampf(t.r * g * (1 + .07f * y), 0, 255)), uint8_t(clampf(t.g * g * (1 + .02f * y), 0, 255)), uint8_t(clampf(t.b * g * (1 - .05f * y), 0, 255))}; }
'''+a)
open(p,'w').write(s)
p='src/b_johnjay.cpp'; s=open(p).read()
a=s.index('void slope(World& w, const std::vector<vec3>& p) {'); e=s.index('void roof(World& w) {',a)
s=s[:a]+'''void slope(World& w, const std::vector<vec3>& p) { vec3 n = cross(p[1] - p[0], p.back() - p[0]); const bool north = n.y > .3f * length(n); halls::seamed(w.st, p, [&](vec3 q, float a) { return patina(q, a, north); }); }
'''+s[e:]
a=s.index('    return {uint8_t(clampf(CU.r * g * (1 + .07f * y)'); e=s.index('\n',a); s=s[:a]+'    return halls::aged(CU, g, y);'+s[e:]
open(p,'w').write(s)
p='src/b_hartley.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep('#include "halls_kit.h"\n','#include "halls_kit.h"\n#include "halls_roof.h"\n')
# dormer
a=s.index('Mesh dormer(int l) {'); e=s.index('\n}\n',a)+3
s=s[:a]+'''Mesh dormer(int l) {                                                                         // copper bay with three lights under a faceted cap (drone2, 572 s); origin at the foot of its front, the body runs back into the slope
    MeshBuilder b; const float zf = -.12f, ze = .96f, zp = 1.80f, sl = .635f, o = .11f; const vec2 P[6] = {{-1.18f, 1.52f}, {-1.18f, .62f}, {-.56f, 0}, {.56f, 0}, {1.18f, .62f}, {1.18f, 1.52f}}, O[6] = {{-1.18f - o, 1.52f}, {-1.18f - o, .62f - o * .45f}, {-.56f - o * .45f, -o}, {.56f + o * .45f, -o}, {1.18f + o, .62f - o * .45f}, {1.18f + o, 1.52f}}; const Tint CA = halls::dim(CU, .80f), CE = halls::dim(CU, .92f); const vec3 T{0, .72f, zp}, R{0, zp / sl, zp};
    for (int k = 0; k < 5; k++) { vec2 p = P[k], q = P[k + 1]; const bool side = k == 0 || k == 4; b.tint = CA; b.quad({p.x, p.y, side && k == 4 ? zf : zf}, {q.x, q.y, zf}, {q.x, q.y, ze}, {p.x, p.y, ze}, M_COPPER); vec3 A{O[k].x, O[k].y, ze - .02f}, B{O[k + 1].x, O[k + 1].y, ze - .02f}; b.tint = CE; if (k == 0) b.quad(A, B, T, R, M_COPPER); else if (k == 4) b.quad(A, B, R, T, M_COPPER); else b.tri(A, B, T, M_COPPER);
        const vec3 D{0, 0, .06f}; b.tint = CA; b.quad(A - D, B - D, B, A, M_COPPER); b.tint = halls::dim(CU, .5f); b.quad({p.x, p.y, ze - .08f}, {q.x, q.y, ze - .08f}, B - D, A - D, M_COPPER); b.tint = CE; if (k < 4) b.cyl(B, T, .028f, .028f, 4, M_COPPER, false); }
    b.tint = CE; b.cyl(T, R, .035f, .035f, 5, M_COPPER, false);
    // lights: a broad one with louvres in front, a narrow one in each splay
    auto light = [&](vec2 p, vec2 q, float hw, float z0, float z1, bool louv) { vec2 d = normalize(q - p), n{d.y, -d.x}, c = (p + q) * .5f; auto X = [&](float u, float v, float z) { vec2 r = c + d * u + n * v; return vec3{r.x, r.y, z}; }; auto bx = [&](float u0, float u1, float za, float zb, float v) { b.quad(X(u0, v, za), X(u1, v, za), X(u1, v, zb), X(u0, v, zb), M_SASH); b.quad(X(u0, v, zb), X(u1, v, zb), X(u1, 0, zb), X(u0, 0, zb), M_SASH); b.quad(X(u0, 0, za), X(u1, 0, za), X(u1, v, za), X(u0, v, za), M_SASH); b.quad(X(u0, 0, za), X(u0, v, za), X(u0, v, zb), X(u0, 0, zb), M_SASH); b.quad(X(u1, v, za), X(u1, 0, za), X(u1, 0, zb), X(u1, v, zb), M_SASH); };
        b.tint = {40, 46, 50}; b.quad(X(-hw, .008f, z0), X(hw, .008f, z0), X(hw, .008f, z1), X(-hw, .008f, z1), louv ? M_PAINT : M_GLASS); b.tint = {212, 214, 214}; const float f = .055f; bx(-hw - f, -hw, z0 - f, z1 + f, .035f); bx(hw, hw + f, z0 - f, z1 + f, .035f); bx(-hw, hw, z0 - f, z0, .035f); bx(-hw, hw, z1, z1 + f, .035f); if (louv && !l) for (int k = 0; k < 5; k++) { float z = z0 + (k + .12f) * (z1 - z0) / 5; b.quad(X(-hw, .045f, z), X(hw, .045f, z), X(hw, .012f, z + .10f), X(-hw, .012f, z + .10f), M_SASH); } };
    light(P[2], P[3], .42f, .13f, .82f, true); light(P[1], P[2], .13f, .34f, .76f, false); light(P[3], P[4], .13f, .34f, .76f, false); return take(b);
}
'''+s[e:]
# skylight in pale sheets
a=s.index('void skylight(World& w, float x0'); e=s.index('\n}\n',a)+3
s=s[:a]+'''void skylight(World& w, float x0, float y0, float x1, float y1, float zc, float ze, float zr) {      // pale translucent sheets in a dark frame on a copper curb, ridged (drone2, 572 s)
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); boxW(w, {x0 + .06f, y0 + .06f, zc}, {x1 - .06f, y1 - .06f, ze - .06f}, M_COPPER, {84, 104, 98}, 48); b.frame({0, 0, 0}); const float xm = (x0 + x1) / 2; const int n = std::max(2, int((y1 - y0) / 1.05f + .5f)); b.tint = {96, 102, 102}; b.box({x0, y0, ze - .06f}, {x1, y1, ze}, M_SASH, 32);
    for (int k = 0; k < n; k++) { const float a = mixf(y0, y1, float(k) / n) + .025f, c = mixf(y0, y1, float(k + 1) / n) - .025f; b.tint = k % 2 ? Tint{196, 198, 204} : Tint{204, 206, 210}; b.quad({x1, a, ze + .02f}, {x1, c, ze + .02f}, {xm, c, zr}, {xm, a, zr}, M_SASH); b.quad({x0, c, ze + .02f}, {x0, a, ze + .02f}, {xm, a, zr}, {xm, c, zr}, M_SASH); }
    b.tint = {168, 172, 174}; for (int k = 0; k <= n; k++) { const float y = mixf(y0, y1, float(k) / n); for (float x : {x0, x1}) b.cyl({x, y, ze + .02f}, {xm, y, zr + .01f}, .03f, .03f, 4, M_SASH, false); } b.cyl({xm, y0, zr + .01f}, {xm, y1, zr + .01f}, .035f, .035f, 5, M_SASH, false); b.tint = {120, 126, 126}; b.tri({x0, y0, ze}, {x1, y0, ze}, {xm, y0, zr}, M_SASH); b.tri({x1, y1, ze}, {x0, y1, ze}, {xm, y1, zr}, M_SASH); b.tint = {};
}
'''+s[e:]
# slope
a=s.index('void slope(World& w, std::vector<vec3> p, float gap = .56f) {'); e=s.index('\n}\n',a)+3
s=s[:a]+'''void slope(World& w, const std::vector<vec3>& p) { halls::seamed(w.st, p, [&](vec3 q, float a) { float h = halls::h1(std::floor(a * 1.79f) * .37f + std::floor(q.x * .11f) * 1.3f), v = vnoise(q.x * .21f + 5, q.y * .17f); return halls::aged(CU, .93f + .09f * h + .08f * (v - .5f), 1.1f * halls::h1(h * 71.f) * v); }); }
'''+s[e:]
rep('CU{220, 202, 192}','CU{176, 206, 194}')
# huts
a=s.index('void boxTop(World& w'); e=s.index('\n}\n',a)+3
s=s[:a]+'''void boxTop(World& w, float x0, float y0, float x1, float y1, float z0, float z1, Mat cap, Tint ct, bool copper) {         // roof house in dark sheet metal under an overhanging hipped lid, or a copper box with a moulded head (drone2, 572 s)
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); if (copper) { b.tint = halls::dim(CU, .72f); const std::vector<vec2> p{{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; b.sweep(p, true, {{.05f, z0 - z1}, {.05f, z0 - z1 + .9f}, {0, z0 - z1 + 1.0f}, {0, -.38f}, {.035f, -.36f}, {.035f, -.30f}, {0, -.28f}, {0, -.20f}, {.06f, -.12f}, {.10f, -.03f}, {.14f, 0}, {.14f, .05f}, {0, .09f}}, z1, M_COPPER); b.quad({x0, y0, z1 + .09f}, {x1, y0, z1 + .09f}, {x1, y1, z1 + .09f}, {x0, y1, z1 + .09f}, M_COPPER); b.tint = {}; return; }
    const Tint DK{66, 62, 66}; const vec2 c[4] = {{x0, y0}, {x1, y0}, {x1, y1}, {x0, y1}}; for (int k = 0; k < 4; k++) { vec2 p = c[k], q = c[(k + 1) % 4], d = q - p; const float L = length(d); b.frame({p.x, p.y, 0}, std::atan2(d.y, d.x)); halls::siding(b, 0, L, z0, [&](float) { return z1; }, DK, .42f, {}, M_SASH, .022f); } b.frame({0, 0, 0});
    boxW(w, {x0 - .30f, y0 - .30f, z1 - .02f}, {x1 + .30f, y1 + .30f, z1 + .12f}, cap, ct); Path p = rectPath(x0 - .30f, y0 - .30f, x1 + .30f, y1 + .30f); hipRoof(w, p, z1 + .12f, 0, std::min(x1 - x0, y1 - y0) * .5f + .22f, .46f, cap, cap, ct, ct);
}
'''+s[e:]
rep('auto hut = [&](float y0, float y1, float z) { boxTop(w, 106.65f, y0 + .35f, 108.95f, y1 - .35f, 69, z, M_COPPERDARK, z > 72 ? DC : DB); };','auto hut = [&](float y0, float y1, float z, bool cu = false) { boxTop(w, 106.65f, y0 + .35f, 108.95f, y1 - .35f, 69, z, z > 72 ? M_COPPER : M_COPPERDARK, z > 72 ? halls::dim(CU, .85f) : DB, cu); };'); rep('const Tint DC{150, 168, 160}, DB{110, 104, 98};','const Tint DB{84, 82, 84};')
rep('hut(-180.0f, -178.05f, 72.40f);','hut(-180.2f, -177.85f, 72.30f, true); halls::stack(w.st, {107.2f, -176.6f, 71.3f}, .17f, .75f, {92, 90, 92});')
a=s.index(' for (float y : {-158.3f, -173.1f}) boxW(w, {106.1f'); e=s.index('\n',a)
s=s[:a]+'''
    // small pale roof lights in two groups above the eaves of the court side, pairs of vent pipes, a hooded copper vent on the ridge side of the middle bay (drone2, 572 s)
    { MeshBuilder& b = w.st; auto Z = [&](float x) { return GUT + rise * (x - xm); }; for (float o : {8.45f, 7.25f, 6.05f, -5.75f, -7.05f, -8.35f}) { const float y = -165.95f + o + dy, x = xm + 1.35f, z = Z(x); b.frame({x, y, z}, 0); b.tint = {74, 84, 82}; b.box({-.36f, -.36f, -.45f}, {.36f, .36f, .22f}, M_SASH, 16 | 32); b.tint = {214, 216, 218}; const float s2 = .22f; b.quad({-.44f, -.44f, .22f - s2 * .44f}, {.44f, -.44f, .22f + s2 * .44f}, {.44f, .44f, .22f + s2 * .44f}, {-.44f, .44f, .22f - s2 * .44f}, M_SASH); b.quad({-.44f, .44f, .12f - s2 * .44f}, {-.44f, -.44f, .12f - s2 * .44f}, {-.44f, -.44f, .22f - s2 * .44f}, {-.44f, .44f, .22f - s2 * .44f}, M_SASH); for (float e : {-.44f, .44f}) b.quad({-.44f, e, .12f - s2 * .44f}, {.44f, e, .12f + s2 * .44f}, {.44f, e, .22f + s2 * .44f}, {-.44f, e, .22f - s2 * .44f}, M_SASH); b.frame({0, 0, 0}); }
      b.tint = {70, 82, 78}; for (vec2 q : {vec2{7.6f, 2.9f}, vec2{2.0f, 2.8f}, vec2{-1.2f, 4.6f}, vec2{-6.9f, 3.1f}}) for (float e : {-.11f, .11f}) { const float x = xm + q.y, y = -165.95f + q.x + dy + e; b.tube({{x, y, Z(x) - .1f}, {x, y, Z(x) + .30f}, {x - .05f, y, Z(x) + .36f}, {x - .14f, y, Z(x) + .36f}}, .05f, 6, M_IRON); }
      const float x = xm + 4.4f, y = -165.95f + dy, z = Z(x); b.tint = halls::dim(CU, .60f); b.box({x - .5f, y - .62f, z - .6f}, {x + .5f, y + .62f, z + .50f}, M_COPPER, 16); b.box({x - .62f, y - .76f, z + .50f}, {x + .62f, y + .76f, z + .86f}, M_COPPER); b.tint = {}; }'''+s[e:]
# attic windows: double hung, taller
rep('A.rows = levels(ATT, {{SOF + .1f, R(L, ST, "", 1, .88f, 65.42f, nullptr, false, .16f)}});','A.rows = levels(ATT, {{SOF + .1f, R(L, AT, "", 1, 1.12f, 65.42f, nullptr, false, .16f)}});')
rep('if (q.ww < .8f) { q.wh = .76f; q.sill += .06f; }','if (q.ww < .7f) { q.wh = 1.0f; q.sill += .06f; }')
rep('wh = ww < .8f ? .76f : .88f, z = (ww < .8f ? 65.48f : 65.42f) + wh / 2; bool small = ww < .56f; w.put("win_fixed", fp(g, att[k].x, .10f, z), g.yaw, ww / 2, wh / 2, SW, 1, small ? DARKS[k % 3] : SHADE[(k * 5 + size_t(bin)) % 4]);','wh = ww < .7f ? 1.0f : 1.12f, z = (ww < .7f ? 65.48f : 65.42f) + wh / 2; w.put("win_dh", fp(g, att[k].x, .10f, z), g.yaw, ww / 2, wh / 2, SW, 1, halls::pane(k % 3 ? halls::PART : halls::OPEN, halls::h1(k * 3.1f + bin % 41)));')
rep('for (float y : M) MA.push_back({y, .30f});','for (float o : {8.72f, 6.50f, 5.50f, 2.78f, -.08f, -3.0f, -5.16f, -7.0f, -8.05f}) MA.push_back({yM + o, .42f});')
rep('SUR{250, 242, 236}','SUR{250, 242, 236}, AT{214, 212, 210}')
open(p,'w').write(s)
