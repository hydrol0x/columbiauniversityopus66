import re
p='shaders/metal.glsl'; s=open(p).read()
a='vec2 r = vec2(dot(vP.xy, T.xy), dot(vP, B)); float c = floor(r.x / .56), y = r.y / 2.4 + hash11(c * 1.7 + 3.), k = floor(y); vec2 h = hash22(vec2(c, k) + 61.); tone = (h.x - .5) * seen; vec2 e = vec2(fract(r.x / .56), fract(y)) * vec2(.56, 2.4), d = min(e, vec2(.56, 2.4) - e)'
assert a in s
s=s.replace(a,'float P = vE.w > .1 ? vE.w * 2.55 : .56; vec2 r = vec2(dot(vP.xy, T.xy), dot(vP, B)); float c = floor(r.x / P), y = r.y / 2.4 + hash11(c * 1.7 + 3.), k = floor(y); vec2 h = hash22(vec2(c, k) + 61.); tone = (h.x - .5) * seen; vec2 e = vec2(fract(r.x / P), fract(y)) * vec2(P, 2.4), d = min(e, vec2(P, 2.4) - e)')
s=s.replace('// a slope laid in sheets: 56 cm between the standing seams, cross-locked every 2.4 m','// a slope laid in sheets: 56 cm between the standing seams (or ex[3] cm), cross-locked every 2.4 m'); open(p,'w').write(s)
p='src/hall1896.h'; s=open(p).read()
def sub(a,b,n=1):
    global s
    assert a in s,a[:100]; s=s.replace(a,b,n)
s=s.replace('M_LIMESTONE','look.stone')
sub('namespace h96 {\n','''namespace h96 {
// what a hall may have of its own: the trim stone. With another stone than the usual limestone recast() gives it copies of all stone models, and nm() finds them.
struct Look { Mat stone = M_LIMESTONE; }; inline Look look;
inline std::string nm(World& w, const std::string& n) { return look.stone != M_LIMESTONE && w.proto("pale_" + n) >= 0 ? "pale_" + n : n; }
''')
s=re.sub(r'w\.put\(("h96_(?:round|lunette|carving|console|shield|boss|doric|block)")',r'w.put(nm(w, \1)',s)
s=s.replace('w.put(key(thin ? "N" : q.k == \'P\' && t == 2 ? "P" : "W", t),','w.put(nm(w, key(thin ? "N" : q.k == \'P\' && t == 2 ? "P" : "W", t)),')
s=s.replace('{ w.put(n, fp(f, m + x,','{ w.put(nm(w, n), fp(f, m + x,')
sub('inline void walls(World& w, const Spec& s) {\n    kit(w, s);','''// copies of the stone models in the stone of `look`; the carved slabs of the attic lie flatter there, as the drone film shows them
inline void recast(World& w) {
    if (look.stone == M_LIMESTONE) return; for (size_t k = 0, n = w.protos.size(); k < n; k++) { const std::string a = w.protos[k].name; if ((a.compare(0, 4, "h96_") && a != "baluster") || w.proto("pale_" + a) >= 0) continue; bool st = false; for (auto& v : w.protos[k].lod[0].v) st |= v.mat == M_LIMESTONE; if (!st) continue;
        Proto p = w.protos[k]; p.name = "pale_" + a; for (auto& l : p.lod) for (auto& v : l.v) { if (v.mat == M_LIMESTONE) v.mat = look.stone; if (a == "h96_carving") v.p.y *= .5f; } w.addProto(std::move(p)); }
}
inline void walls(World& w, const Spec& s) {
    { Look own = look; look = Look{}; kit(w, s); look = own; recast(w); }''')
# attic: stone slab behind the carvings
sub('        w.put(nm(w, "h96_carving"), fp(f, f.len - .515f,','''        if (look.stone != M_LIMESTONE) { w.st.frame(f.o, f.yaw); w.st.tint = s.stone; for (float x : {0.f, f.len}) w.st.box({x - (x > 1 ? s.pier : .03f), -.03f, s.attic}, {x + (x > 1 ? .03f : s.pier), .05f, s.eave - .15f}, look.stone, 8 | (x > 1 ? 1 : 2)); if (isLong(s, k)) for (float x : {s.pav - s.pierIn, f.len - s.pav}) w.st.box({x, -.03f, s.attic}, {x + s.pierIn, .05f, s.eave - .15f}, look.stone, 1 | 2 | 8); w.st.tint = {}; w.st.frame({0, 0, 0}); }
        w.put(nm(w, "h96_carving"), fp(f, f.len - .515f,''')
# gutter
i=s.index('    b.tint = s.copper; run(b, O, true, {{.50f, e + .56f}, {.53f, e + .57f}'); j=s.index('    b.tint = {}; b.frame({0, 0, 0});\n}',i)
s=s[:i]+'''    // Copper gutter (4K drone film, 202 s): a dark band of eggs, a smooth face stained by the water, along its rim merlons, dripping cups and, every six or eight steps, a leaf between two festoons.
    // One step is 0.378 m. Behind it the open trough, then the first sheets of the roof.
    if (w.proto("h96_eggs") < 0) {
        const float st = .378f; auto C = M_COPPER; auto cup = [&](MeshBuilder& m, float z, float r, float h, float d, int n, int rows) { for (int i = 0; i < rows; i++) for (int k = 0; k < n; k++) { auto P = [&](int a, int c) { float t = PI * a / n, u = PI / 2 * c / rows; return vec3{-r * std::cos(t) * std::cos(u), -.60f - d * std::sin(t) * std::cos(u), z - h * std::sin(u)}; }; m.quad(P(k, i + 1), P(k + 1, i + 1), P(k + 1, i), P(k, i), C); } };
        proto(w, "h96_eggs", [&](MeshBuilder& m, int l) { m.tint = {84, 92, 74}; for (int k = 0; k < (l ? 0 : 3); k++) { float x = -st / 2 + st * (k + .5f) / 3; m.sphere({x, -.568f, .055f}, {.036f, .030f, .046f}, 6, C); m.box({x + st / 6 - .008f, -.590f, .01f}, {x + st / 6 + .008f, -.55f, .10f}, C, 8 | 32); } m.tint = {}; }, 30, 1e9f, 1e9f, false);
        proto(w, "h96_rimM", [&](MeshBuilder& m, int l) { m.box({-.175f, -.625f, -.03f}, {.175f, -.50f, .05f}, C, 32); if (!l) m.box({-.155f, -.640f, .00f}, {.155f, -.60f, .032f}, C, 8 | 16 | 32); }, 34);
        proto(w, "h96_rimD", [&](MeshBuilder& m, int l) { cup(m, .010f, .155f, .055f, .075f, l ? 4 : 10, l ? 1 : 3); if (l) return; cup(m, -.050f, .115f, .045f, .050f, 8, 2); cup(m, -.100f, .070f, .040f, .035f, 6, 2); for (float z : {-.175f, -.225f}) m.sphere({0, -.60f, z}, {.032f, .022f, .026f}, 6, C); m.box({-.013f, -.612f, -.27f}, {.013f, -.59f, -.13f}, C, 8 | 32); }, 34);
        proto(w, "h96_rimF", [&](MeshBuilder& m, int l) { cup(m, .012f, .185f, .130f, .085f, l ? 5 : 12, l ? 2 : 4); if (!l) { cup(m, .022f, .195f, .035f, .100f, 12, 2); } }, 34);
        proto(w, "h96_rimA", [&](MeshBuilder& m, int l) { m.lathe({{.035f, -.04f}, {.060f, .02f}, {.075f, .06f}, {.070f, .11f}, {.040f, .155f}, {.016f, .185f}, {.022f, .205f}, {.0f, .225f}}, l ? 5 : 10, {0, -.585f, 0}, C); if (!l) { m.box({-.085f, -.625f, -.05f}, {.085f, -.56f, .02f}, C, 32); for (float z : {-.13f, -.17f}) m.sphere({0, -.60f, z}, {.026f, .02f, .022f}, 6, C); } }, 34);
    }
    b.tint = mas::shade(s.copper, .42f); run(b, O, true, {{.50f, e + .56f}, {.52f, e + .57f}, {.525f, e + .60f}, {.545f, e + .61f}, {.560f, e + .66f}, {.575f, e + .70f}, {.600f, e + .705f}}, 0, M_COPPER);
    b.tint = mas::shade(s.copper, .80f); run(b, O, true, {{.600f, e + .705f}, {.600f, e + .735f}, {.580f, e + .75f}, {.585f, e + 1.17f}, {.612f, e + 1.18f}, {.612f, e + 1.215f}, {.530f, e + 1.215f}}, 0, M_COPPER); b.tint = mas::shade(s.copper, .50f); run(b, O, true, {{.530f, e + 1.215f}, {.520f, e + .95f}, {.05f, e + .97f}}, 0, M_COPPER);
    const Tint rim = mas::shade(s.copper, .93f), egg = mas::shade(s.copper, .55f);
    for (size_t k = 0; k < O.size(); k++) { vec2 a = O[k], c = O[(k + 1) % O.size()]; float len = length(c - a); if (len < 2) continue; vec2 d = (c - a) * (1 / len); vec2 pr = normalize(a - O[(k + O.size() - 1) % O.size()]), nx = normalize(O[(k + 2) % O.size()] - c); auto turn = [](vec2 u, vec2 v) { return u.x * v.y - u.y * v.x > 0; }; bool c0 = length(a - O[(k + O.size() - 1) % O.size()]) > 2, c1 = length(O[(k + 2) % O.size()] - c) > 2; float x0 = c0 ? -.36f : turn(pr, d) ? -.36f : .72f, x1 = c1 ? len + .36f : turn(d, nx) ? len + .36f : len - .72f; int m = std::max(3, int(std::lround((x1 - x0) / .378f)) | 1), mid = m / 2; float yaw = std::atan2(d.y, d.x), step = (x1 - x0) / m;
        static const char* const seq[14] = {"A", "F", "M", "D", "M", "D", "M", "F", "A", "F", "M", "D", "M", "F"}; for (int i = 0; i < m; i++) { vec2 q = a + d * (x0 + step * (i + .5f)); vec3 P{q.x, q.y, s.zf + e + 1.215f}; w.put(std::string("h96_rim") + seq[std::abs(i - mid) % 14], P, yaw, 0, 0, rim); w.put("h96_eggs", {q.x, q.y, s.zf + e + .605f}, yaw, 0, 0, egg); } }
    for (int k = 0; k < 4; k++) { Face f = side(s, k); auto acro = [&](float x, float y, float yaw) { w.put("h96_acro", fp(f, x, y, s.zf + e + .80f), yaw, 0, 0, rim); }; acro(f.len + .56f, -.56f, f.yaw); if (isLong(s, k)) { acro(s.pav + .56f, -.56f, f.yaw); acro(f.len - s.pav - .56f, -.56f, f.yaw - PI / 2); } }
'''+s[j:]
# roof
i=s.index('inline void roof(World& w, const Spec& s, float ridge) {'); j=s.index('\n',i)
s=s[:i]+'''// slopes laid in copper sheets with standing seams `pitch` apart, on the grid the shader draws (ex[3], in centimetres), and rolls along the hips and the ridge
inline void copperHip(World& w, const Path& p, float z, float over, float in, float rise, float pitch, Tint t) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); Path o = inset(p, -over), i = inset(p, in); int n = int(p.p.size()); const Tint sm = mas::shade(t, .62f); size_t v0 = b.v.size();
    for (int k = 0; k < n; k++) { int q = (k + 1) % n; vec3 A{o.p[k].x, o.p[k].y, z}, B{o.p[q].x, o.p[q].y, z}, C{i.p[q].x, i.p[q].y, z + rise}, D{i.p[k].x, i.p[k].y, z + rise}; b.tint = t; b.quad(A, B, C, D, M_COPPER); vec3 u = normalize(B - A), nn = normalize(cross(B - A, D - A)), v = D - A - u * dot(D - A, u); float L = length(B - A), h = length(v), c0 = dot(D - A, u), c1 = L - dot(C - A, u), a0 = dot(A, u); v = v * (1 / h);
        for (float ta = pitch * std::ceil(a0 / pitch) - a0; ta < L - .05f; ta += pitch) { float lim = 1; if (c0 > 0 && ta < c0) lim = ta / c0; if (c1 > 0 && L - ta < c1) lim = std::min(lim, (L - ta) / c1); if (h * lim < .15f) continue; vec3 a = A + u * ta, e = a + v * (h * lim), s0 = u * .015f, s1 = u * .010f, up = nn * .045f; b.tint = sm; b.quad(a - s0, a - s1 + up, e - s1 + up, e - s0, M_COPPER); b.quad(a + s1 + up, a + s0, e + s0, e + s1 + up, M_COPPER); b.quad(a - s1 + up, a + s1 + up, e + s1 + up, e - s1 + up, M_COPPER); b.quad(a - s0, a + s0, a + s1 + up, a - s1 + up, M_COPPER); }
        b.tint = mas::shade(t, .86f); b.cyl(A + vec3{0, 0, .01f}, D + vec3{0, 0, .01f}, .050f, .050f, 6, M_COPPER, false); if (length(C - D) > 1) b.cyl(D + vec3{0, 0, .01f}, C + vec3{0, 0, .01f}, .060f, .060f, 6, M_COPPER, false); }
    std::vector<vec3> top; for (auto& q : i.p) top.push_back({q.x, q.y, z + rise}); b.tint = t; b.poly(top, M_COPPER); b.tint = {}; for (size_t k = v0; k < b.v.size(); k++) b.v[k].ex[3] = uint8_t(std::lround(pitch * 100));
}
inline void roof(World& w, const Spec& s, float ridge) { float d = std::min(s.x1 - s.x0, s.y1 - s.y0) / 2, z = s.zf + s.eave + 1.06f; copperHip(w, rectPath(s.x0, s.y0, s.x1, s.y1), z, .10f, d - .10f, ridge - z, .706f, s.slope); boxW(w, {s.x0 + .95f, s.y0 + .95f, s.zf - 5}, {s.x1 - .95f, s.y1 - .95f, z}, M_DARK, W0); }'''+s[j:]
sub('copper{216, 218, 222}, sash{52, 50, 46};','copper{216, 218, 222}, slope{246, 255, 236}, sash{52, 50, 46};')
sub('#include "campus.h"\n','#include "campus.h"\n#include "masonry.h"\n')
open(p,'w').write(s)
