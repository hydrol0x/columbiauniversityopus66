import re
p='src/b_pulitzer.cpp'; s=open(p).read()
def sub1(a,b,all=False):
    global s
    assert s.count(a)>=1,a[:120]; s=s.replace(a,b) if all else s.replace(a,b,1)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
cut('Tint seen(int r, int g, int b) {','\n','Tint seen(int r, int g, int b) { auto L = [](float c) { return std::pow(c / 255.f, 2.2f) / 3.1f; }; float q[3] = {L(r), L(g), L(b)}, m = (q[0] + q[1] + q[2]) / 3; auto f = [&](float c) { return uint8_t(clampf(std::pow(std::max(0.f, m + 1.32f * (c - m)), 1 / 2.2f) * 255, 1, 255)); }; return {f(q[0]), f(q[1]), f(q[2])}; }      // tint of print, paint or a lit room (M_SIGN) that comes out in this colour under the overcast sky of the film')
# door wood and lobby
sub1('DOOR{215, 128, 78}','DOOR{186, 132, 84}'); sub1('D2{178, 100, 60}, D3{236, 148, 94}','D2{150, 102, 64}, D3{208, 152, 100}')
i=s.index('void vestibule('); j=s.index('// the varnished doors',i); g=s[i:j]
g=g.replace('m.tint = {58, 46, 41};','m.tint = seen(46, 34, 30);').replace('{92, 58, 36}','seen(112, 70, 36)').replace('{178, 112, 48}','seen(196, 138, 62)').replace('{218, 146, 56}','seen(222, 164, 80)').replace('{188, 114, 54}','seen(178, 116, 66)').replace('bar{74, 48, 34}','bar = seen(62, 38, 26)')
s=s[:i]+g+s[j:]
# gate light: even amber behind the right leaf, a dim glow behind the left
i=s.index('void gate('); j=s.index('// ---- iron and carving',i); g=s[i:j]
g=g.replace('seen(52, 36, 26)','seen(44, 30, 24)').replace('seen(150, 92, 40)','seen(150, 100, 44)').replace('seen(74, 44, 26)','seen(74, 48, 30)').replace('seen(216, 142, 62)','seen(206, 146, 62)').replace('seen(248, 184, 96)','seen(226, 166, 76)')
s=s[:i]+g+s[j:]
# lantern
sub1('extrude(m, {{0, .02f}, {0, .40f}, {-.56f, .42f}, {-.60f, .385f}, {-.585f, .33f}, {-.53f, .30f}, {-.47f, .285f}, {-.40f, .225f}, {-.30f, .13f}, {-.17f, .06f}, {-.06f, .04f}}','extrude(m, {{0, .11f}, {0, .40f}, {-.56f, .42f}, {-.60f, .395f}, {-.59f, .355f}, {-.54f, .335f}, {-.47f, .325f}, {-.40f, .285f}, {-.30f, .215f}, {-.17f, .15f}, {-.06f, .125f}}')
sub1('m.box({-.09f, -.03f, -.02f}, {.09f, .01f, .42f}, M_IRON);','m.box({-.09f, -.03f, .09f}, {.09f, .01f, .42f}, M_IRON);')
sub1('for (float x : {24.42f, 28.75f, 33.82f, 38.17f}) w.put("pz_lamp", fp(S, x, yp, 43.47f)','for (float x : {24.50f, 28.88f, 33.70f, 38.05f}) w.put("pz_lamp", fp(S, x, yp, 43.29f)')
sub1('{0, y, z1 + 1.12f}}, .022f','{0, y, z1 + 1.24f}}, .022f')
# inscriptions
sub1('fp(S, dx[0] + 1.40f + 1.82f * .665f, yp - .001f, 43.155f), S.yaw, {74, 68, 62}','fp(S, dx[0] + 1.40f + 1.82f * .665f, yp - .001f, 43.150f), S.yaw, {150, 140, 132}'); sub1('fp(S, dx[1] + 1.40f + 1.82f * .33f, yp - .001f, 43.145f), S.yaw, {74, 68, 62}','fp(S, dx[1] + 1.40f + 1.82f * .36f, yp - .001f, 43.145f), S.yaw, {150, 140, 132}, .92f')
# windows
sub1('q & 1 ? Tint{70, 104, 98} : Tint{82, 112, 104}','q % 3 == 0 ? Tint{40, 62, 58} : q & 1 ? Tint{54, 84, 80} : Tint{84, 116, 110}')
sub1('EBED[12] = {38.4f, 39.10f, 39.80f, 40.49f, 41.19f, 41.88f, 42.58f, 43.27f, 43.97f, 44.67f, 45.37f, 45.80f}','EBED[12] = {38.4f, 39.10f, 39.80f, 40.49f, 41.19f, 41.88f, 42.58f, 43.27f, 43.97f, 44.67f, 45.37f, 45.84f}')
s=s.replace('M_LIMESTONE, .10f, .035f}, PALEP{{253, 242, 234}, M_LIMESTONE, .07f, .02f};','M_LIMESTONE, .085f, .03f, 1e9f, 0, 0, .02f}, PALEP{{253, 242, 234}, M_LIMESTONE, .06f, .02f, 1e9f, 0, 0, .02f};')
# pedestal
cut('void pedestal(MeshBuilder& m, int l) {','void jeffersonBlock(World& w) {',r'''void pedestal(MeshBuilder& m, int l) {
    const float A = .495f; const Tint ST{240, 230, 217}, W1{226, 212, 195}, STAIN{140, 129, 110}, DRK{204, 190, 172}, PALE{247, 240, 229}, WET{214, 226, 218};
    struct P { float o, z; Tint t; }; std::vector<P> p{{.17f, -.36f, ST}, {.17f, .055f, PALE}, {.162f, .065f, ST}, {.130f, .070f, ST}, {.123f, .095f, ST}, {.103f, .125f, ST}, {.070f, .155f, ST}, {.042f, .180f, ST}, {.026f, .200f, W1}, {.020f, .216f, Tint{120, 108, 92}}, {.0f, .220f, ST}, {.0f, 1.110f, W1}, {.007f, 1.113f, ST}, {.009f, 1.122f, W1}, {.020f, 1.134f, ST}, {.026f, 1.138f, ST}, {.026f, 1.149f, PALE}, {.004f, 1.156f, ST}, {.0f, 1.160f, ST}, {.0f, 1.245f, DRK}, {.006f, 1.262f, DRK}, {.022f, 1.280f, W1}, {.050f, 1.291f, W1}, {.090f, 1.295f, W1}, {.110f, 1.297f, ST}, {.113f, 1.312f, STAIN}, {.108f, 1.318f, STAIN}, {.111f, 1.334f, STAIN}, {.120f, 1.348f, {176, 166, 146}}, {.124f, 1.352f, PALE}, {.124f, 1.364f, PALE}, {.116f, 1.369f, PALE}};
    for (int k = 1; k <= 8; k++) { float t = PI / 2 * k / 8; p.push_back({-.030f + .146f * (1 - std::sin(t)), 1.369f + .122f * (1 - std::cos(t)), k > 4 ? WET : PALE}); } p.push_back({-.030f, 1.50f, PALE}); p.push_back({-.45f, 1.502f, PALE});
    if (l) { std::vector<P> q; for (size_t k = 0; k < p.size(); k++) if (k < 2 || k + 2 >= p.size() || k == 10 || k == 11 || k == 16 || k == 18 || k == 19 || k == 24 || k == 29 || k == 31 || (k % (l == 2 ? 6 : 3)) == 0) q.push_back(p[k]); p = q; }
    for (int e = 0; e < 4; e++) { m.frame({0, 0, 0}, e * PI / 2); for (size_t k = 0; k + 1 < p.size(); k++) { const P &a = p[k], &b = p[k + 1]; if (a.z > .21f && a.z < .23f && b.z > 1.f) continue; m.tint = a.t; float x = A + a.o, y = A + b.o; m.quad({-x, -x, a.z}, {x, -x, a.z}, {y, -y, b.z}, {-y, -y, b.z}, LIM); }
        // the die: a margin, a small ogee down to a flat band, a second one down to the panel
        const float z0 = .220f, z1 = 1.110f; struct S { float i, d; Tint t; }; std::vector<S> r{{0, 0, ST}, {.052f, 0, W1}, {.056f, .008f, ST}, {.066f, .011f, ST}, {.070f, .016f, ST}, {.108f, .016f, W1}, {.112f, .011f, PALE}, {.120f, .012f, ST}, {.130f, .022f, W1}, {.136f, .027f, ST}}; if (l) r = {{0, 0, ST}, {.052f, 0, W1}, {.068f, .016f, ST}, {.110f, .016f, W1}, {.134f, .027f, ST}}; if (l == 2) r = {{0, 0, ST}, {.10f, .0f, W1}, {.12f, .027f, ST}};
        for (size_t k = 0; k + 1 < r.size(); k++) { float a = A - r[k].i, b = A - r[k + 1].i, ya = -A + r[k].d, yb = -A + r[k + 1].d, la = z0 + r[k].i, lb = z0 + r[k + 1].i, ha = z1 - r[k].i, hb = z1 - r[k + 1].i; m.tint = r[k].t; m.quad({-a, ya, la}, {a, ya, la}, {b, yb, lb}, {-b, yb, lb}, LIM); m.quad({b, yb, lb}, {a, ya, la}, {a, ya, ha}, {b, yb, hb}, LIM); m.quad({-b, yb, hb}, {b, yb, hb}, {a, ya, ha}, {-a, ya, ha}, LIM); m.quad({-a, ya, la}, {-b, yb, lb}, {-b, yb, hb}, {-a, ya, ha}, LIM); }
        const S& q = r.back(); float a = A - q.i, y = -A + q.d; for (int k = 0; k < 3; k++) { const float h[4] = {z0 + q.i, .60f, .90f, z1 - q.i}; m.tint = k == 0 ? Tint{236, 230, 222} : k == 1 ? Tint{240, 231, 219} : Tint{234, 222, 206}; m.quad({-a, y, h[k]}, {a, y, h[k]}, {a, y, h[k + 1]}, {-a, y, h[k + 1]}, LIM); }
        if ((e & 1) && l < 2) { const float cz = (z0 + z1) / 2, H = (z1 - z0) / 2 - q.i - .006f; for (int u = 0; u < 2; u++) { float k = u ? .80f : 1.f, t = u ? .006f : .010f; vec2 c[4] = {{H * k, 0}, {0, H * k}, {-H * k, 0}, {0, -H * k}}; for (int v = 0; v < 4; v++) { if (u && v > 1) continue; vec2 g0 = c[v], g1 = c[(v + 1) & 3]; float f = 1 - t / (H * k), g = 1 - 2 * t / (H * k); auto P3 = [&](vec2 g, float f, float o) { return vec3{g.x * f, y - o, cz + g.y * f}; }; m.tint = ST; m.quad(P3(g0, 1, 0), P3(g1, 1, 0), P3(g1, f, .005f), P3(g0, f, .005f), LIM); m.tint = W1; m.quad(P3(g0, f, .005f), P3(g1, f, .005f), P3(g1, g, 0), P3(g0, g, 0), LIM); } } } }      // a lozenge in low relief on the two sides
    m.frame({0, 0, 0}); m.tint = {};
}
''')
cut('void jeffersonBlock(World& w) {','const float APW = 1.26f',r'''void jeffersonBlock(World& w) {      // give the statue its measured pedestal: the old block's stone leaves the model, the new one takes its place under the same feet, the bronze name moves onto its panel
    int id = w.proto("jefferson"); if (id < 0) return; Proto& p = w.protos[id]; for (int l = 0; l < p.nlod; l++) { Mesh& M = p.lod[l]; std::vector<uint32_t> keep, name; std::vector<char> used(M.v.size(), 0); vec3 lo{9, 9, 9}, hi{-9, -9, -9}; for (size_t t = 0; t + 2 < M.i.size(); t += 3) if (M.v[M.i[t]].mat != M_LIMESTONE) for (int k = 0; k < 3; k++) keep.push_back(M.i[t + k]); if (keep.size() == M.i.size()) return; M.i = keep; for (uint32_t k : keep) if (!used[k]) { used[k] = 1; vec3 q = M.v[k].p; if (q.z < 1.3f) { name.push_back(k); lo = {std::min(lo.x, q.x), std::min(lo.y, q.y), std::min(lo.z, q.z)}; hi = {std::max(hi.x, q.x), std::max(hi.y, q.y), std::max(hi.z, q.z)}; } }
        for (uint32_t k : name) { vec3& q = M.v[k].p; q.x = (lo.x + hi.x) / 2 + (q.x - (lo.x + hi.x) / 2) * .84f; q.z = (lo.z + hi.z) / 2 + .065f + (q.z - (lo.z + hi.z) / 2) * .84f; q.y = -.468f + (q.y - hi.y) * .6f; }
        MeshBuilder m; pedestal(m, l); uint32_t o = uint32_t(M.v.size()); for (auto& v : m.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 0; float z = v.p.z; v.ex[2] = uint8_t(z > 1.24f && z < 1.296f ? 215 : 255); M.v.push_back(v); } for (uint32_t k : m.i) M.i.push_back(o + k); }
}
''')
# shrubs and pots
cut('void twigs(MeshBuilder& m,','void gate(MeshBuilder& m, int l) {',r'''void twigs(MeshBuilder& m, float z0, float h, float r0, float r1, int n, float th, int seed) {      // small conifer gone red-brown for the winter: a dense cone of short upturned sprays with a ragged outline
    auto R = [&](int k, float q) { float v = std::sin((k + seed * 131) * 12.9898f + q * 78.233f) * 43758.547f; return v - std::floor(v); }; auto env = [&](float u) { return u < .32f ? mixf(r0, r1, std::sin(u / .32f * PI / 2)) : r1 * std::pow(1 - (u - .32f) / .72f, .72f); };
    const float in = n ? .74f : .94f; m.tint = n ? Tint{74, 52, 42} : Tint{104, 72, 56}; m.lathe({{r0 * .8f, z0 - .04f}, {env(.12f) * in, z0 + h * .12f}, {env(.32f) * in, z0 + h * .32f}, {env(.6f) * in, z0 + h * .58f}, {env(.82f) * in, z0 + h * .78f}, {0, z0 + h * .93f}}, n ? 9 : 7, {0, 0, 0}, M_LITTER);
    for (int k = 0; k < n; k++) { float u = R(k, 1) * .98f, g = 2 * PI * R(k, 2), r = env(u) * (.66f + .30f * R(k, 3)), L = .075f + .085f * R(k, 4), c = std::cos(g), s = std::sin(g), up = .35f + .8f * u + .3f * R(k, 5); vec3 o{r * c, r * s, z0 + h * u}, d = normalize(vec3{c + .7f * (R(k, 6) - .5f), s + .7f * (R(k, 7) - .5f), up}), t = normalize(cross(d, vec3{R(k, 8) - .5f, R(k, 9) - .5f, .6f})), w = cross(d, t); float q = R(k, 10); m.tint = q < .25f ? Tint{196, 128, 84} : q < .6f ? Tint{150, 94, 64} : q < .85f ? Tint{112, 74, 54} : Tint{124, 106, 66};
        vec3 e = o + d * L; float b = th * 1.7f; m.tri(o - t * b, o + t * b, e, M_LITTER); m.tri(o + t * b, o - t * b, e, M_LITTER); m.tri(o - w * b, o + w * b, e, M_LITTER); m.tri(o + w * b, o - w * b, e, M_LITTER); for (int v = 0; v < 2; v++) { vec3 a = o + d * (L * (.25f + .3f * v)), f = a + (d * .5f + (v ? t : t * -1.f) + w * (R(k, 11 + v) - .5f)) * (L * .42f); m.tri(a - w * (b * .6f), a + w * (b * .6f), f, M_LITTER); m.tri(a + w * (b * .6f), a - w * (b * .6f), f, M_LITTER); } }
    m.tint = {};
}
void slatPot(MeshBuilder& m, int l) {      // round pot of flat steel slats that curl outwards over the top ring
    m.tint = {34, 35, 38}; m.lathe({{.235f, .02f}, {.262f, .46f}}, l ? 9 : 20, {0, 0, 0}, M_IRON); m.lathe({{.245f, .02f}, {.262f, .035f}, {.262f, .06f}, {.248f, .07f}}, l ? 9 : 20, {0, 0, 0}, M_IRON); if (l) { m.lathe({{.262f, .46f}, {.33f, .56f}, {.33f, .59f}, {.26f, .52f}}, 9, {0, 0, 0}, M_IRON); m.tint = {}; return; }
    const int n = 30; for (int k = 0; k < n; k++) { float g = 2 * PI * k / n; const vec2 q[7] = {{.258f, .06f}, {.268f, .25f}, {.277f, .43f}, {.284f, .49f}, {.300f, .54f}, {.322f, .572f}, {.342f, .585f}}; for (int j = 0; j < 6; j++) { const float w = .017f; float c = std::cos(g), s = std::sin(g); vec3 t{-s * w, c * w, 0}, a{q[j].x * c, q[j].x * s, q[j].y}, b{q[j + 1].x * c, q[j + 1].x * s, q[j + 1].y}; m.quad(a - t, a + t, b + t, b - t, M_IRON); if (j > 2) m.quad(a + t, a - t, b - t, b + t, M_IRON); } }
    m.lathe({{.334f, .575f}, {.350f, .580f}, {.350f, .598f}, {.334f, .600f}, {.334f, .575f}}, 30, {0, 0, 0}, M_IRON); m.lathe({{.272f, .425f}, {.284f, .425f}, {.284f, .445f}, {.272f, .445f}}, 24, {0, 0, 0}, M_IRON); m.tint = {120, 96, 74}; m.lathe({{0, .50f}, {.25f, .50f}}, 12, {0, 0, 0}, M_LITTER); m.tint = {};
}
''')
cut('    fixedProto(w, "pz_tub",','}\n// round steel table',r'''    fixedProto(w, "pz_tub", {{60, [](MeshBuilder& m) { m.tint = DK; m.box({-.36f, -.24f, 0}, {.36f, .24f, .42f}, M_IRON, 16); m.box({-.38f, -.26f, .42f}, {.38f, .26f, .47f}, M_IRON); m.tint = {}; }}}, true, true);
    fixedProto(w, "pz_pot", {{26, [](MeshBuilder& m) { slatPot(m, 0); twigs(m, .52f, .92f, .22f, .36f, 620, .010f, 2); }}, {80, [](MeshBuilder& m) { slatPot(m, 1); twigs(m, .52f, .92f, .22f, .36f, 180, .018f, 2); }}, {500, [](MeshBuilder& m) { slatPot(m, 1); twigs(m, .52f, .92f, .22f, .36f, 0, .01f, 2); }}}, true, true);
''')
sub1('w.put("pz_tub", {-84.05f, -139.12f, 41.23f}, 0);','w.put("pz_tub", {-84.35f, -139.02f, 41.23f}, 0); w.put("pz_pot", {-83.92f, -139.26f, 41.23f}, .7f);')
open(p,'w').write(s)
p='src/ashlar.h'; t=open(p).read()
t=t.replace('float jy = 0; };       // vary','float jy = 0, slide = 1; };       // vary').replace('jy: how far a block may stand in or out','jy: how far a block may stand in or out; slide: how far apart neighbours lie in the texture sheet')
t=t.replace('float du = (h % 613) * .137f, dv = (h % 419) * .211f;','float du = (h % 613) * .137f * s.slide, dv = (h % 419) * .211f * s.slide;')
t=t.replace('auto deep = [&](int n0, int n1) { for (int k : {n0, n1}) if (k) { Vtx& v = b.v[b.v.size() - k]; v.ex[2] = 120; for (int q = 0; q < 3; q++) v.c[q] = uint8_t(v.c[q] * .74f); } };','auto deep = [&](int n0, int n1, float f = .60f, int ao = 95) { for (int k : {n0, n1}) if (k) { Vtx& v = b.v[b.v.size() - k]; v.ex[2] = uint8_t(ao); for (int q = 0; q < 3; q++) v.c[q] = uint8_t(v.c[q] * f); } };')
i=t.index('for (auto& g : H) {'); j=t.index('for (auto& g : L) {',i); g=t[i:j].replace('deep(2, 1);','deep(2, 1, .90f, 235);').replace('deep(1, 0);','deep(1, 0, .90f, 235);').replace('deep(3, 0);','deep(3, 0, .90f, 235);'); t=t[:i]+g+t[j:]
open(p,'w').write(t)
p='tools/blender/letters.py'; t=open(p).read()
t=t.replace('.142, 1.05, .002, "LIMESTONE"','.128, 1.05, .002, "IRON"').replace('.165, 1.05, .002, "LIMESTONE"','.150, 1.05, .002, "IRON"').replace('"txt_pz_corner": (["PULITZER"], .11, .62, 1, 1.05, .002, "LIMESTONE")','"txt_pz_corner": (["PULITZER"], .11, .62, 1, 1.05, .002, "IRON")')
open(p,'w').write(t)
