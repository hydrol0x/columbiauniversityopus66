p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
R('const float YC = -210.62f','const float YC = -210.70f')
R('{.095f, .235f}, {.105f, .25f}, {.13f, .255f}, {.13f, .90f}, {.12f, .92f}','{.10f, .235f}, {.115f, .25f}, {.15f, .255f}, {.15f, .90f}, {.14f, .92f}')
a=s.index('const std::vector<Prof> CORN{'); b=s.index('\n',a)
s=s[:a]+'''// drone2 at 20 s against tour 1748: a low bed of small dentils in the dark, corona .32 m, a line, a cyma .35 m
const std::vector<Prof> CBED{{.02f, -.06f}, {.05f, -.05f}, {.08f, -.01f}, {.08f, .02f}, {.12f, .03f}, {.12f, .14f}, {.20f, .15f}, {.87f, .16f}}, CORN{{.86f, .16f}, {.87f, .165f}, {.87f, .48f}, {.91f, .50f}, {.91f, .55f}, {.95f, .60f}, {1.0f, .72f}, {1.03f, .83f}, {1.03f, .90f}, {.98f, .92f}, {-.6f, .97f}};
const Tint BED{158, 146, 133}, BEDD{112, 102, 92};
float CTOP(float o) { return ZK + .925f + .0317f * (.98f - o); }                                       // top of the great cornice at o in front of the wall'''+s[b:]
# cornice calls
R('ringAt(w, p, false, CORN, ZK); teeth(w, {{{A, YS - pr}, {B, YS - pr}}, false}, ZK + .13f, .14f, .24f, .13f, .07f, .13f, T);','ringAt(w, p, false, CBED, ZK, L, BED); ringAt(w, p, false, CORN, ZK); teeth(w, {{{A, YS - pr}, {B, YS - pr}}, false}, ZK + .035f, .12f, .155f, .085f, .05f, .10f, BEDD);')
R('ringAt(w, plan, true, CORN, ZK); teeth(w, {plan, true}, ZK + .13f, .14f, .24f, .13f, .07f, .13f, T); leaves(w, {plan, true}, ZK + .61f, .905f, T, .8f);','ringAt(w, plan, true, CBED, ZK, L, BED); ringAt(w, plan, true, CORN, ZK); teeth(w, {plan, true}, ZK + .035f, .12f, .155f, .085f, .05f, .10f, BEDD); leaves(w, {plan, true}, ZK + .485f, .905f, {200, 190, 178}, .5f); soots(w);')
R('PI / 2 : -PI / 2, pr}, 0, pr, 36.0f, ZE, L, T);','PI / 2 : -PI / 2, pr}, 0, pr, 36.0f, ZK + .9f, L, T);')
R('ringAt(w, q, false, {{-.12f, 0}','ringAt(w, q, false, {{-.12f, -.12f}')
# attic
R('v.push_back({X(k), .65f, 62.75f, 65.18f, "butler_shade"}); strip(w, g, 0, g.len, ZE - .1f, 66.10f, v, L, TA, 0, .38f, 4);','v.push_back({X(k), .68f, 62.78f, 65.18f, "butler_shade"}); strip(w, g, 0, g.len, ZE - .1f, 66.10f, v, L, TA, 0, .20f, 4);')
R('eared(w, g, X(k), .65f, 62.78f, 65.18f, .32f, .035f, TA); block(w, g, X(k) - .74f, X(k) + .74f, 62.66f, 62.76f, .09f, TA);','eared(w, g, X(k), .68f, 62.78f, 65.18f, .30f, .035f, TA); block(w, g, X(k) - .74f, X(k) + .74f, 62.55f, 62.78f, .07f, TA);')
R('grime(w, g, .02f, g.len - .02f, ZE + .02f, 63.22f, -.004f, 260, 4, TA,','for (int k = 7; k >= -8; k--) { const float ga = k == 7 ? .02f : X(k + 1) + .75f, gb = k == -8 ? g.len - .02f : X(k) - .75f; grime(w, g, ga, gb, ZE - .07f, 63.22f, -.004f, 12, 4, TA,')
R('return vec3{1 - .78f * q, 1 - .78f * q, 1 - .76f * q}; });\n','return vec3{1 - .78f * q, 1 - .78f * q, 1 - .76f * q}; }); }\n')
R('return vec3{x, YF + o[q], ZK + 1.006f + .031f * (.99f - o[q])}; };','return vec3{x, YF + o[q], CTOP(o[q]) + .006f}; };')
R('o[5] = {.99f, .70f, .35f, 0.f, -.32f}','o[5] = {.975f, .70f, .35f, 0.f, -.32f}')
R('for (float x : {27.9f, -28.6f}) w.put("butler_endshell", {x, YA + .14f, 66.86f}, PI, 0, 0, {150, 143, 136});','w.put("butler_endshell_e", {28.3f, YA + .18f, 66.69f}, PI, 0, 0, {186, 178, 168}); w.put("butler_endshell_w", {-29.0f, YA + .18f, 66.69f}, PI, 0, 0, {186, 178, 168});')
R('{160, 159, 158}, 2.6f);','{158, 157, 158}, 0);')
# upper block: two tiers of two-light casements with a pale panel between them
a=s.index('std::vector<Win> v; for (int k = -7; k <= 7; k++) v.push_back({X(k), .65f, 69.10f, 70.55f, "butler_pair"});'); b=s.index('    for (int s = -1; s <= 1; s += 2) { const float c = g.len / 2 + s * 28.68f;',a)
s=s[:a]+'''std::vector<Win> v, lo; for (int k = -7; k <= 7; k++) { v.push_back({X(k), .68f, 69.08f, 70.58f, "butler_pair"}); lo.push_back({X(k), .68f, 67.05f, 68.48f, "butler_pair"}); } strip(w, g, 0, g.len, zb, 68.78f, lo, L, T, 0, .16f, 6); strip(w, g, 0, g.len, 68.78f, 70.60f, v, L, T, 0, .16f, 7); flat(w, g, 0, g.len, 70.60f, 71.75f, L, T);
    for (int k = -7; k <= 7; k++) { block(w, g, X(k) - .74f, X(k) + .74f, 66.95f, 67.05f, .06f); block(w, g, X(k) - .68f, X(k) + .68f, 68.48f, 69.08f, .008f, {255, 250, 240}); block(w, g, X(k) - .78f, X(k) + .78f, 70.58f, 70.66f, .05f); for (int s = -1; s <= 1; s += 2) block(w, g, X(k) + s * .73f - .05f, X(k) + s * .73f + .05f, 67.05f, 70.58f, .04f, T, 8 | 16 | 32); }
    for (float k : {6.5f, 5.5f}) { const float x = XC + (BX(int(k + .5f)) + BX(int(k - .5f))) / 2; boxW(w, {x - .85f, YU + .06f, 66.9f}, {x + .85f, YU + .50f, 67.22f}, M_PAINT, {150, 148, 146}, 16); }      // two low vent boxes on the attic roof, 150 s
'''+s[b:]
R('{.80f, .93f}, {.52f, .97f}, {.47f, .97f}}, 71.42f);','{.80f, .93f}, {.52f, .97f}, {.47f, .97f}}, 71.42f, L, {168, 158, 146});')
R('teeth(w, {p, true}, 71.46f, .08f, .30f, .16f, .06f, .17f, T);','teeth(w, {p, true}, 71.46f, .08f, .30f, .16f, .06f, .17f, {150, 140, 128});')
R('w.put("butler_bracket", {q.x, q.y, 72.02f}, yaw, 0, 0, T, .92f);','w.put("butler_bracket", {q.x, q.y, 72.02f}, yaw, 0, 0, {132, 123, 113}, .92f);')
R('72.38f, M_PAINT, {206, 204, 196});','72.38f, M_COPPER, {150, 178, 164});')
# pavilion: plain brick beside the paired windows, an inner arch on tall legs, a stone panel across the middle, a flat keystone (150 s)
a=s.index('      for (int s = -1; s <= 1; s += 2) { const float a = s < 0 ? c - H + .35f'); b=s.index('\n',a)+1; s=s[:a]+s[b:]
a=s.index('      ring(R1 - .07f, R1, 0); ring(.66f, .73f, .02f);'); b=s.index('      w.put("butler_dark"',a)
s=s[:a]+'''      ring(R1 - .06f, R1, 0); ring(.78f, .84f, .02f); for (int s = -1; s <= 1; s += 2) { bar(s > 0 ? R1 - .06f : -R1, s > 0 ? R1 : -R1 + .06f, zi, zs); bar(s * .81f - .03f, s * .81f + .03f, zi, zs, .02f); bar(s > 0 ? .81f : -R1, s > 0 ? R1 : -.81f, zs - .025f, zs + .025f); bar(s > 0 ? .81f : -R1, s > 0 ? R1 : -.81f, 50.55f, 50.60f); } bar(-R1, R1, 52.45f, 52.53f, .02f); bar(-R1, R1, zi, zi + .09f, .02f);
      q.m.tint = {236, 228, 214}; q.m.box({c - R1, y0 - .06f, 51.50f}, {c + R1, y1, 52.45f}, L, 8); q.m.box({c - R1, y0 - .11f, 52.36f}, {c + R1, y1, 52.46f}, L, 8); q.m.box({c - R1, y0 - .11f, 51.46f}, {c + R1, y1, 51.56f}, L, 8); q.m.box({c - .62f, y0 - .085f, 51.72f}, {c + .62f, y1, 52.22f}, L, 8);
      q.m.tint = T; q.m.box({c - .35f, -.30f, 56.60f}, {c + .35f, .06f, 56.80f}, L, 8); q.m.box({c - .30f, -.24f, 56.42f}, {c + .30f, .06f, 56.60f}, L, 8); q.m.box({c - .24f, -.17f, 56.02f}, {c + .24f, .06f, 56.42f}, L, 8);
      for (int s = -1; s <= 1; s += 2) { const float e0 = s < 0 ? 0 : c + H, e1 = s < 0 ? c - H : f.len; for (auto z : {vec3{48.60f, 48.86f, .05f}, vec3{48.86f, 48.94f, .025f}, vec3{60.02f, 60.08f, .03f}, vec3{60.30f, 60.46f, .05f}, vec3{60.46f, 60.62f, .09f}}) q.m.box({e0, -z.z, z.x}, {e1, .02f, z.y}, L, 8); }      // foot and cap of the stone strips either side
'''+s[b:]
R('w.put("butler_console", fp(f, c, -.02f, 55.62f), f.yaw, 0, 0, T, 1.10f);','w.put("butler_drop", fp(f, c, -.17f, 55.45f), f.yaw, 0, 0, T, .60f);')
R('{{c - .75f, .475f, 57.90f, 60.10f, "butler_dh"}, {c + .75f, .475f, 57.90f, 60.10f, "butler_dh"}}, L, T, 0, .28f, 11);','{{c - .77f, .53f, 57.90f, 60.12f, "butler_dh"}, {c + .77f, .53f, 57.90f, 60.12f, "butler_dh"}}, L, T, 0, .20f, 11);')
R('for (float a : {-1.29f, -.275f, .225f, 1.24f}) block(w, f, c + a, c + a + .05f, 57.90f, 60.15f, .035f); block(w, f, c - 1.29f, c + 1.29f, 60.10f, 60.15f, .035f);','for (float a : {-1.36f, -.24f, .19f, 1.31f}) block(w, f, c + a, c + a + .05f, 57.90f, 60.17f, .035f); block(w, f, c - 1.36f, c + 1.36f, 60.12f, 60.17f, .035f);')
# loggia: a lower ceiling of brown panels, the strip over the windows in its colour
R('zc = ZC + .42f;','zc = ZC + .22f;'); R('q.m.box({x - .54f, y0, ZC + .2f}, {x + .54f, y1, zc}, L, 4 | 8 | 32);','q.m.box({x - .54f, y0, ZC + .11f}, {x + .54f, y1, zc}, L, 4 | 8 | 32);')
R('q.m.box({xd - XP, y1 - .25f, ZC + .06f}, {xd + XP, y1, zc}, L, 8 | 32);','q.m.box({xd - XP, y1 - .16f, ZC + .04f}, {xd + XP, y1, zc}, L, 8 | 32); q.m.tint = {104, 88, 82}; q.m.box({xd - XP, y1 - .012f, 59.19f}, {xd + XP, y1 + .02f, zc}, L, 8 | 32);')
# entablature
R('leaves(w, p, ZC + .68f, .09f, {190, 180, 170});','leaves(w, p, ZC + .68f, .09f, {116, 106, 97});')
R('YF + .02f, 61.115f}, PI, ink)','YF + .02f, 61.15f}, PI, ink)'); s=s.replace('y[k], 61.115f}','y[k], 61.15f}'); s=s.replace('ink{158, 150, 138}','ink{132, 122, 110}')
R('m.tri({x + .075f, YF + .028f, 61.05f}, {x - .075f, YF + .028f, 61.05f}, {x, YF + .028f, 61.18f}, L);','m.tri({x + .085f, YF + .028f, 61.08f}, {x - .085f, YF + .028f, 61.08f}, {x, YF + .028f, 61.23f}, L);')
R('const int n = 8; for (int k = 0; k < n; k++) { const float c = -.6f + 1.2f * (k + .5f) / n, h = .066f,','const int n = 12; for (int k = 0; k < n; k++) { const float c = -.6f + 1.2f * (k + .5f) / n, h = .044f,')
R('m.quad({c + h, -.004f, 0}, {c + .15f - h, -.004f, 0}, {c + .15f - h, -.004f, z1}, {c + h, -.004f, z1}, L);','m.quad({c + h, -.004f, 0}, {c + .10f - h, -.004f, 0}, {c + .10f - h, -.004f, z1}, {c + h, -.004f, z1}, L);')
s=s.replace('v.ex[0] = 128; v.ex[3] = 2; }','v.ex[0] = 128; v.ex[1] = 255; v.ex[3] = 2; }')
# dirt in the hollows of the carvings
R('if (v.mat == L) { v.ex[1] = 255; if (v.ex[3] == 0) v.ex[3] = 2; }','if (v.mat == L) { v.ex[1] = 255; if (v.ex[3] == 0) v.ex[3] = 2; const bool seal = P.name.rfind("butler_seal", 0) == 0, wr = P.name == "butler_wreath"; if (seal || wr) { const float q = seal ? clampf((v.p.y + .005f) / .06f, 0, 1) : clampf((v.p.y + .062f) / .05f, 0, 1), k = 1 - (seal ? .66f : .52f) * q; for (int i = 0; i < 3; i++) v.c[i] = uint8_t(v.c[i] * k); } }')
# soot on the wing cornices and parapets, the shade under the great cornice
a=s.index('// ---- set-back upper block:')
s=s[:a]+'''// what the films show on top of and below the great cornice all round: black tops, streaked parapets, a dark band of dirt under the bed mould
void soots(World& w) {
    struct Sg { Face f; bool par; }; const std::vector<Sg> S{{{{X1, YF, 0}, PI, X1 - X0}, false}, {{{XE, YW, 0}, PI, XE - X1}, true}, {{{X0, YW, 0}, PI, X0 - XW}, true}, {{{XE, YS, 0}, PI / 2, YW - YS}, true}, {{{XW, YW, 0}, -PI / 2, YW - YS}, true}};
    auto so = [](float u, float k) { return clampf(.35f + 1.0f * nz2(u * .9f, k * 2.1f, 31) - .50f * nz1(u * 3.1f, 32) + .30f * nz1(u * 8, 33), 0, 1); }; MeshBuilder& m = w.st;
    for (size_t j = 0; j < S.size(); j++) { const Face& f = S[j].f; const float n0 = float(j) * 37;
        grime(w, f, 0, f.len, 61.20f, 61.575f, -.0245f, std::max(2, int(f.len / .6f)), 3, T, [&](float u, float z) { const float t = clampf((61.575f - z) / .375f, 0, 1), q = std::pow(1 - t, 1.3f) * (.52f + .22f * nz1(u * 1.3f + n0, 9)); return vec3{1 - q, 1 - q, 1 - .97f * q}; });
        if (!S[j].par) continue; const int N = int(f.len / .45f); const float o[4] = {.97f, .60f, .25f, -.11f}, e0 = j == 2 ? 0.f : -.9f, e1 = f.len + (j == 1 ? 0.f : .9f); m.frame({f.o.x, f.o.y, 0}, f.yaw); m.tint = T;
        for (int i = 0; i < N; i++) for (int k = 0; k < 3; k++) { const float a = mixf(e0, e1, float(i) / N), b = mixf(e0, e1, float(i + 1) / N); auto P = [&](float x, int q) { return vec3{clampf(x, -o[q] * (e0 < 0), f.len + o[q] * (e1 > f.len)), -o[q], CTOP(o[q]) + .006f}; }; const vec3 c[4] = {P(a, k), P(b, k), P(b, k + 1), P(a, k + 1)}; const size_t v0 = m.v.size(); m.quad(c[0], c[1], c[2], c[3], L); for (size_t v = v0; v < m.v.size() && v < v0 + 4; v++) { const vec3 p = c[v - v0]; const float d = clampf((-p.y + .1f) / 1.1f, 0, 1), q = clampf(so(p.x + n0, d * 3) * (.5f + .5f * d) + .25f * d, 0, 1); for (int g = 0; g < 3; g++) m.v[v].c[g] = uint8_t(m.v[v].c[g] * (1 - .72f * q)); } }
        m.frame({0, 0, 0}); m.tint = {}; grime(w, {fp(f, 0, .12f, 0), f.yaw, f.len}, .13f, f.len - .13f, ZE - .07f, ZE + .61f, -.004f, int(f.len / .4f), 3, T, [&](float u, float z) { const float t = clampf((z - ZE) / .62f, 0, 1), q = clampf(so(u * 1.4f + n0, z * .4f) * (.75f - .45f * t) + .12f, 0, 1); return vec3{1 - .60f * q, 1 - .60f * q, 1 - .58f * q}; }); }
}
'''+s[a:]
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
R('emit *= mix(.12, 1., sat(','emit *= mix(.12, 2.6, sat(')
R('g.y -= H * .60; }','g.y -= H * .60; g *= 2.3; }')
open(p,'w').write(s)
p='src/b_butler_terrace.cpp'; s=open(p).read()
import re
i=s.index('uint8_t(std::min(255.f, q * r * 1.04f))'); print(s[max(0,i-900):i+300])
