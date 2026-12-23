import re
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-abf2d63e7d6227ebd/'
p=W+'src/area_lowplaza.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1,(s.count(a),a[:90]); s=s.replace(a,b)
# --- eagle: gull wings, wrists high, pointed tips turned out
i=s.index('    const int nf = lod == 0 ? 11'); j=s.index('    uint32_t base = uint32_t(b.v.size()); b.v.insert(b.v.end(), e.v.begin()')
s=s[:i]+r'''    const int nf = lod == 0 ? 14 : lod == 1 ? 8 : 5;                    // wings: up from the shoulder to the wrist, then out to a pointed tip; the hind edge follows below in quills
    static const vec2 Le[7] = {{.05f, .34f}, {.09f, .56f}, {.145f, .77f}, {.215f, .92f}, {.31f, .955f}, {.41f, .90f}, {.53f, .815f}}, Tr[7] = {{.05f, .10f}, {.125f, .26f}, {.19f, .42f}, {.245f, .575f}, {.305f, .70f}, {.39f, .77f}, {.53f, .805f}};
    auto cr = [](const vec2* P, float u) { float q = clampf(u, 0, 1) * 6; int k = std::min(5, int(q)); float f = q - k; vec2 a = P[std::max(0, k - 1)], c = P[k], d = P[k + 1], g = P[std::min(6, k + 2)]; return (c * 2.f + (d - a) * f + (a * 2.f - c * 5.f + d * 4.f - g) * (f * f) + (c * 3.f - a - d * 3.f + g) * (f * f * f)) * .5f; };
    for (int side = -1; side <= 1; side += 2) { auto L = [&](float u) { vec2 q = cr(Le, u); return vec3{side * q.x * spread, .02f - .07f * std::sin(u * PI), q.y}; }; auto Q = [&](float u) { vec2 q = cr(Tr, u); return vec3{side * q.x * spread, .10f - .05f * u, q.y}; };
        for (int k = 0; k < nf; k++) { float u0 = float(k) / nf, u1 = float(k + 1) / nf; vec3 a = L(u0), c = L(u1), p = Q(u0 + .15f / nf), q = Q(u1), T = (p + q) * .5f + normalize(p - a) * (k + 1 < nf ? .022f : 0), th = normalize(cross(c - a, p - a)) * (.014f + .010f * (k & 1)) * (1 - .6f * u1); if (th.y > 0) th = th * -1.f; for (int f = 0; f < 2; f++) { vec3 o2 = f ? th * -1.f : th; std::vector<vec3> P{a + o2, c + o2, q + o2 * .5f, T + o2 * .3f, p + o2 * .5f}; bool ccw = dot(cross(P[1] - P[0], P[4] - P[0]), o2) > 0; for (int i = 1; i < 4; i++) ccw ? e.tri(P[0], P[size_t(i)], P[size_t(i + 1)], m) : e.tri(P[0], P[size_t(i + 1)], P[size_t(i)], m); } e.quad(a - th, c - th, c + th, a + th, m); e.quad(a + th, c + th, c - th, a - th, m); } }
'''+s[j:]
rep('{.4f, .10f, 0, .16f}, {.45f, .09f, .06f, .135f}, {.75f, .03f, .14f, .115f}, {.9f, -.01f, .24f, .135f}, {.95f, -.03f, .34f, .150f}, {.95f, -.03f, .42f, .140f}','{.4f, .12f, -.06f, .10f}, {.45f, .10f, .04f, .100f}, {.75f, .03f, .14f, .088f}, {.9f, -.01f, .24f, .110f}, {.95f, -.03f, .34f, .125f}, {.95f, -.03f, .42f, .115f}')
rep('0, .30f, 1.05f, V, VT, l)','0, .31f, .78f, V, VT, l)')
# --- urn
rep('const Tint U{150, 146, 144};','const Tint U{206, 199, 200};')
rep('{.19f, .70f}, {.27f, .735f}, {.345f, .80f}, {.392f, .88f}, {.405f, .96f}, {.395f, 1.02f}, {.375f, 1.045f}','{.16f, .70f}, {.24f, .735f}, {.31f, .80f}, {.352f, .88f}, {.365f, .96f}, {.355f, 1.02f}, {.335f, 1.045f}')
rep('{.372f, 1.04f}, {.385f, 1.055f}, {.372f, 1.07f}, {.350f, 1.09f}, {.340f, 1.20f}, {.352f, 1.36f}, {.385f, 1.50f}, {.445f, 1.605f}, {.52f, 1.66f}, {.56f, 1.67f}','{.335f, 1.04f}, {.350f, 1.055f}, {.335f, 1.07f}, {.315f, 1.09f}, {.305f, 1.20f}, {.320f, 1.36f}, {.365f, 1.50f}, {.450f, 1.605f}, {.555f, 1.66f}, {.61f, 1.67f}')
rep('{.54f, 1.66f}, {.585f, 1.675f}, {.60f, 1.70f}, {.585f, 1.728f}, {.54f, 1.735f}, {.46f, 1.70f}, {.36f, 1.60f}','{.59f, 1.66f}, {.64f, 1.675f}, {.655f, 1.70f}, {.64f, 1.728f}, {.59f, 1.735f}, {.50f, 1.70f}, {.36f, 1.60f}')
rep('{.215f, .50f}, {.185f, .55f}, {.215f, .565f}, {.235f, .59f}, {.225f, .615f}, {.165f, .635f}, {.150f, .66f}, {.165f, .69f}, {.20f, .71f}','{.205f, .50f}, {.170f, .55f}, {.200f, .565f}, {.220f, .59f}, {.210f, .615f}, {.145f, .635f}, {.128f, .66f}, {.140f, .69f}, {.17f, .71f}')
rep('b.tint = mul(U, .55f); b.frame({.385f * std::cos(a), .385f * std::sin(a), 1.12f}, a);','b.tint = mul(U, .82f); b.frame({.345f * std::cos(a), .345f * std::sin(a), 1.12f}, a);')
# --- pier
i=s.index('void gatePier('); j=s.index('// Side stair, built for the west')
s=s[:i]+r'''void gatePier(World& w, vec2 c, int seed) {
    MeshBuilder& b = w.st; const float h = .72f, st = .155f, rc = .036f; pierUrn(w, c, 0); auto own = [&](size_t v0) { for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; };
    for (int f = 0; f < 4; f++) { b.frame({c.x, c.y, 0}, f * PI / 2);
        auto blk = [&](float z0, float z1, float hw, float y, float under) { float k = .95f + .06f * h1(int(z0 * 10) + f * 3, seed); dressed(b, {-hw, -hw + .035f, 0, hw - .035f, hw}, {z0 + .004f, z0 + .05f, z1 - .05f, z1 - .004f}, -y, [&](float x, float z) { return (std::fabs(x) > hw - .01f ? .94f : 1) * (z < z0 + .02f || z > z1 - .02f ? .90f : 1) * (1 - under * std::exp((z - 47.8f) * 1.6f) * (.5f + .5f * std::fabs(x) / hw)); }, mul(WT, k), -1); b.tint = mul(WT, .40f); size_t v0 = b.v.size(); b.quad({-hw + .006f, -y + .008f, z0 - .005f}, {hw - .006f, -y + .008f, z0 - .005f}, {hw - .006f, -y + .008f, z0 + .005f}, {-hw + .006f, -y + .008f, z0 + .005f}, G); own(v0); };
        const float Z[] = {40.2f, 41.05f, 42.05f, 42.96f}; for (int k = 0; k < 3; k++) blk(Z[k], Z[k + 1], h + .13f, h + .13f, 0);
        const float J[] = {43.50f, 44.42f, 45.39f, 46.22f, 47.08f, 47.80f}; for (int k = 0; k < 5; k++) { blk(J[k], J[k + 1], h - rc, h - rc, .25f); blk(J[k], J[k + 1], h - st, h, .20f); } b.tint = mul(WT, .74f); size_t v0 = b.v.size(); for (int e = -1; e <= 1; e += 2) { float x = e * (h - st); if (e < 0) b.quad({x, -h + rc, 43.4f}, {x, -h, 43.4f}, {x, -h, 47.8f}, {x, -h + rc, 47.8f}, G); else b.quad({x, -h, 43.4f}, {x, -h + rc, 43.4f}, {x, -h + rc, 47.8f}, {x, -h, 47.8f}, G); }
        // necking with a faint carved band between two fillets
        b.tint = mul(WT, .88f); b.quad({-h, -h, 47.80f}, {h, -h, 47.80f}, {h, -h, 48.42f}, {-h, -h, 48.42f}, G); b.tint = mul(WT, .80f); for (float z : {47.92f, 48.31f}) b.box({-h + .06f, -h - .010f, z}, {h - .06f, -h + .01f, z + .022f}, G, 8 | 1 | 2); own(v0);
        for (int k = 0; k < 6; k++) { float x = -.525f + k * .21f; b.tint = mul(WT, .82f); size_t v1 = b.v.size(); vec3 o{x, -h - .001f, 48.125f}; for (int q = 0; q < 10; q++) { float a0 = q * PI / 5, a1 = a0 + PI / 5; auto P = [&](float r, float a, float d) { return o + vec3{r * std::sin(a), -d, r * std::cos(a)}; }; b.quad(P(.098f, a0, 0), P(.098f, a1, 0), P(.078f, a1, .012f), P(.078f, a0, .012f), G); b.quad(P(.078f, a0, .012f), P(.078f, a1, .012f), P(.060f, a1, .002f), P(.060f, a0, .002f), G); if (q % 2 == 0) b.tri(o + vec3{0, -.014f, 0}, P(.05f, a1, .003f), P(.05f, a0, .003f), G); } own(v1); } }
    b.frame({0, 0, 0}); auto ring = [&](const std::vector<Prof>& p, float z, float k) { b.tint = mul(CT, k); size_t v0 = b.v.size(); b.sweep({{c.x - h, c.y - h}, {c.x + h, c.y - h}, {c.x + h, c.y + h}, {c.x - h, c.y + h}}, true, p, z, G); own(v0); };
    ring({{.13f, 0}, {.128f, .03f}, {.10f, .06f}, {.05f, .10f}, {.022f, .15f}, {.018f, .20f}, {.018f, .45f}, {.05f, .465f}, {.062f, .49f}, {.062f, .515f}, {.045f, .54f}, {-.04f, .55f}}, 42.94f, .95f); ring({{0, -.02f}, {.022f, -.01f}, {.022f, .025f}, {0, .04f}}, 47.80f, .92f);
    ring({{0, -.03f}, {.022f, -.02f}, {.040f, .025f}, {.050f, .065f}, {.10f, .09f}, {.17f, .13f}}, 48.41f, .70f); ring({{.17f, .13f}, {.20f, .14f}, {.205f, .16f}, {.205f, .28f}, {.19f, .31f}, {.225f, .335f}, {.225f, .355f}, {.20f, .385f}, {-.25f, .43f}}, 48.41f, .92f); b.tint = CT; b.box({c.x - .52f, c.y - .52f, 48.80f}, {c.x + .52f, c.y + .52f, 48.84f}, G, 16); b.tint = {}; colBox(w, {c.x - .85f, c.y - .85f, 40}, {c.x + .85f, c.y + .85f, 50.5f});
}
'''+s[j:]
# --- walls: even blocks, hairline joints, open joints every three metres through the upper courses
rep('struct Course { float z0, z1, y, len, shift; int id; };','struct Course { float z0, z1, y, len, shift; int id; float maj = -1; };        // maj: where the first of the open joints falls that run through the upper courses every 3.03 m')
rep('else { int n = std::max(1, int((x1 - x0) / c.len + .5f)); for (int k = 0; k <= n; k++)','else if (c.maj >= 0) { std::vector<float> M{x0}; for (float q = c.maj; q < x1 - .3f; q += 3.03f) if (q > x0 + .3f) M.push_back(q); M.push_back(x1); for (size_t i = 0; i + 1 < M.size(); i++) { int n = std::max(1, int((M[i + 1] - M[i]) / c.len + .5f)); if (i) J.push_back(M[i]); for (int k = 1; k < n; k++) J.push_back(M[i] + (M[i + 1] - M[i]) * k / n + (h1(k + int(i) * 5, c.id) - .5f) * .1f); } } else { int n = std::max(1, int((x1 - x0) / c.len + .5f)); for (int k = 0; k <= n; k++)')
rep('const float g = .006f; const Tint keep = b.tint; b.tint = mul(WT, .34f);','const float g = .0035f; auto open = [&](float x) { if (c.maj < 0) return false; float q = (x - c.maj) / 3.03f; return std::fabs(q - std::round(q)) < .01f; }; const Tint keep = b.tint; b.tint = mul(WT, .30f);')
rep('const float a = J[k] + g, e = J[k + 1] - g, r = h1','const bool oa = open(J[k]), oe = open(J[k + 1]); const float a = J[k] + (oa ? .008f : g), e = J[k + 1] - (oe ? .008f : g), r = h1')
rep('vec3{1.02f, .975f, .965f} : r < .62f ? vec3{.97f, .985f, 1.01f}','vec3{1.01f, .985f, .98f} : r < .62f ? vec3{.985f, .99f, 1.005f}')
rep('.93f + .11f * q, hue), d0','.93f + .11f * q, hue), d0') if '.93f + .11f * q, hue), d0' in s else rep('mul(WT, .93f + .11f * q, hue)','mul(WT, .955f + .065f * q, hue)')
rep('const float d0 = h1(int(k), c.id + 7), d1 = h1(int(k) + 1, c.id + 7)','const float d0 = oa ? 1 : .8f * h1(int(k), c.id + 7), d1 = oe ? 1 : .8f * h1(int(k) + 1, c.id + 7)')
rep('s *= 1 - (.12f + .30f * d0 * d0) * (x < a + .01f) - (.12f + .30f * d1 * d1) * (x > e - .01f) - .13f * (z < za + .01f) - .16f * (z > zb - .01f)','s *= 1 - (.05f + .26f * d0 * d0) * (x < a + .01f) - (.05f + .26f * d1 * d1) * (x > e - .01f) - .07f * (z < za + .01f) - .09f * (z > zb - .01f)')
rep('(d0 > .45f ? .34f : .05f) * up','(d0 > .7f ? .30f : .04f) * up'); rep('(d1 > .45f ? .34f : .05f) * up','(d1 > .7f ? .30f : .04f) * up')
rep('float soot0, float soot1, int seed) {\n    MeshBuilder& m = w.st;','float soot0, float soot1, int seed, float maj) {\n    MeshBuilder& m = w.st;')
rep('{46.05f, 46.46f, .035f, 1.75f, .3f, seed * 10 + 7}','{46.05f, 46.46f, .035f, 1.75f, .3f, seed * 10 + 7, maj}'); rep('{46.55f, 46.80f, -.005f, 2.9f, .5f, seed * 10 + 8}','{46.55f, 46.80f, -.005f, 2.9f, .5f, seed * 10 + 8, maj}')
rep('.03f, 1.18f, 0, seed * 10 + 9 + int(k) * 3}','.03f, 1.18f, 0, seed * 10 + 9 + int(k) * 3, maj}')
rep('m.tint = mul(WT, .9f); m.box({X0, T - .03f, 46.3f}','m.tint = mul(WT, .92f); m.quad({X0, -.006f, 46.797f}, {X1, -.006f, 46.797f}, {X1, .06f, 46.797f}, {X0, .06f, 46.797f}, G);\n    m.tint = mul(WT, .9f); m.box({X0, T - .03f, 46.3f}')
rep('coping(m, q0, q1, T, PLAZA_TOP);','coping(m, q0, q1, T, PLAZA_TOP); F(); m.tint = mul(CT, .34f); for (float q = maj; q < X1 - .3f && maj >= 0; q += 3.03f) if (q > X0 + .3f) { m.box({q - .006f, -.1265f, PLAZA_TOP - .165f}, {q + .006f, .3f, PLAZA_TOP + .0055f}, G, 8 | 16); m.box({q - .006f, -.05f, PLAZA_TOP - .24f}, {q + .006f, .1f, PLAZA_TOP - .165f}, G, 16 | 32); } m.frame({0, 0, 0});')
rep('0, .34f, 0, 1); plazaWall','0, .34f, 0, 1, 2.93f); plazaWall') if '0, .34f, 0, 1); plazaWall' in s else rep('.34f, 0, 1); plazaWall','.34f, 0, 1, 2.93f); plazaWall')
rep('0, .2f, 2);','0, .2f, 2, std::fmod(XE - 22.42f - 2.93f, 3.03f));'); rep('0, .34f, 3);','0, .34f, 3, std::fmod(YN - YA - 1.85f, 3.03f));'); rep('.2f, 0, 4);','.2f, 0, 4, 1.85f);'); rep('.12f, 0, 5);','.12f, 0, 5, 1.6f);'); rep('0, .12f, 6);','0, .12f, 6, 1.6f);')
# --- flagpole
i=s.index('    oct({{1.10f, -.1f}'); j=s.index('    for (int k = 0; k < 8; k++) { b.frame({c.x, c.y, z}, k * PI / 4); const float r = .767f;')
s=s[:i]+'''    oct({{1.36f, -.1f}, {1.36f, .12f}, {1.42f, .36f}, {1.47f, .40f}, {1.48f, .44f}, {1.46f, .475f}, {1.40f, .49f}, {.7f, .49f}}, {236, 228, 222}); oct({{.80f, .48f}, {.80f, .965f}, {.785f, .985f}, {.60f, .99f}}, {240, 236, 230}); oct({{.755f, .985f}, {.755f, 1.20f}, {.73f, 1.22f}, {.4f, 1.22f}}, {240, 238, 232}, .97f);
'''+s[j:]
rep('const float r = .767f;','const float r = .802f;'); rep('z0 = .49f, z1 = .85f, e = .012f','z0 = .56f, z1 = .92f, e = .012f'); rep('zz = .80f - .05f * j','zz = .87f - .05f * j')
i=s.index('    b.frame({c.x, c.y, z}); b.tint = VT; const Tint VB'); j=s.index('    b.tint = {232, 234, 236}; b.lathe({{.245f, 2.17f}')
blk=s[i:j]
def up(m): return '{%.3ff, %.3ff}'%(float(m[1])*1.03,1.22+(float(m[2])-1.15)*1.18)
blk=re.sub(r'\{([\d.]+)f, ([\d.]+)f\}',up,blk); s=s[:i]+blk+s[j:]
rep('{{.245f, 2.17f}, {.258f, 2.20f}, {.258f, 2.235f}, {.245f, 2.26f}, {.225f, 2.29f}, {.221f, 2.4f}, {.214f, 8}, {.198f, 14}, {.170f, 20}, {.128f, 24.05f}, {.128f, 24.10f}, {.158f, 24.12f}, {.158f, 24.17f}, {.10f, 24.19f}, {.05f, 24.20f}, {.045f, 24.33f}}','{{.245f, 2.42f}, {.258f, 2.45f}, {.258f, 2.485f}, {.245f, 2.51f}, {.225f, 2.54f}, {.221f, 2.65f}, {.214f, 8.2f}, {.198f, 14.3f}, {.166f, 20.3f}, {.112f, 24.45f}, {.112f, 24.48f}, {.135f, 24.50f}, {.135f, 24.56f}, {.09f, 24.59f}, {.03f, 24.60f}, {.022f, 24.62f}, {.022f, 24.78f}}')
rep('const float zb = 24.46f;','const float zb = 24.86f;'); rep('b.sphere({0, 0, zb}, {.155f, .155f, .15f}, 18, M_BRONZE); if (!east) eagle(b, {c.x, c.y, z + zb + .12f}, .5f, .78f, 1.75f, M_BRONZE, GD, 0);','b.sphere({0, 0, zb}, {.115f, .115f, .10f}, 18, M_BRONZE); if (!east) eagle(b, {c.x, c.y, z + zb + .07f}, .5f, .92f, 1.02f, M_BRONZE, GD, 0);')
rep('const float zt = 22.95f, H = 3.65f','const float zt = 23.35f, H = 3.65f'); rep('Tint{44, 48, 92} : st & 1 ? Tint{226, 222, 218} : Tint{178, 36, 50}; C.push_back(mul(t, .90f','Tint{36, 40, 78} : st & 1 ? Tint{206, 200, 198} : Tint{150, 26, 44}; C.push_back(mul(t, .88f')
rep('24.0f}}, .008f','24.4f}}, .008f'); rep('colBox(w, {c.x - 1.05f, c.y - 1.05f, z - .1f}, {c.x + 1.05f, c.y + 1.05f, z + .42f})','colBox(w, {c.x - 1.3f, c.y - 1.3f, z - .1f}, {c.x + 1.3f, c.y + 1.3f, z + .49f})')
# --- plaque of the basin
rep('float a0 = -2.42f + k * .06f - .09f','float a0 = -1.62f + k * .06f - .09f')
rep(' rev(b, {{0, 0}}, 3, V); }',' }')
# --- benches
a='// ---- flagpoles ---'; rep(a,r'''void bench(World& w, vec2 c) {                                             // 4 m of stone on three waisted blocks
    MeshBuilder& b = w.st; const float z = w.groundZ(c.x, c.y); const Tint S{196, 192, 190}; const size_t v0 = b.v.size(); b.frame({c.x, c.y, z - .02f}); b.tint = S;
    b.sweep({{-2.02f, -.28f}, {2.02f, -.28f}, {2.02f, .28f}, {-2.02f, .28f}}, true, {{-.14f, .355f}, {-.05f, .36f}, {-.03f, .385f}, {.0f, .40f}, {.012f, .43f}, {.012f, .465f}, {-.005f, .485f}, {-.03f, .49f}}, 0, G); b.quad({-2.0f, -.26f, .49f}, {2.0f, -.26f, .49f}, {2.0f, .26f, .49f}, {-2.0f, .26f, .49f}, G);
    for (float x : {-1.42f, 0.f, 1.42f}) { b.tint = mul(S, .86f); b.sweep({{x - .19f, -.15f}, {x + .19f, -.15f}, {x + .19f, .15f}, {x - .19f, .15f}}, true, {{.075f, 0}, {.08f, .035f}, {.065f, .06f}, {.030f, .09f}, {.0f, .14f}, {-.012f, .20f}, {.0f, .26f}, {.022f, .30f}, {.030f, .325f}, {.030f, .37f}}, 0, G); }
    b.frame({0, 0, 0}); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; b.tint = {}; colBox(w, {c.x - 2.02f, c.y - .28f, z}, {c.x + 2.02f, c.y + .28f, z + .48f});
}
'''+a)
rep('    for (float x : {-50.1f, 49.1f}) for (float y : {-83.25f, -88.1f}) gatePier','    bench(w, {-32.1f, -60.0f}); bench(w, {31.6f, -60.0f});\n    for (float x : {-50.1f, 49.1f}) for (float y : {-83.25f, -88.1f}) gatePier')
# --- pedestal panels and the landing's dark bed
rep('bx(-.06f, -.06f, PLAZA_TOP - .01f, PLAZA_TOP + .30f, .95f, true);',r'''bx(-.06f, -.06f, PLAZA_TOP - .01f, PLAZA_TOP + .30f, .95f, true);
        { const float a = std::min(yi, yo), c = std::max(yi, yo), za = 46.88f, zb = 47.60f, e = .018f; size_t v0 = b.v.size(); auto fr = [&](vec3 o, vec3 u, float len, vec3 n) { auto Q = [&](float s0, float s1, float z2, float z3, float d0, float d1) { vec3 A = o + u * s0 + n * d0, B = o + u * s1 + n * d0; (void)d1; b.quad({A.x, A.y, z2}, {B.x, B.y, z2}, {B.x, B.y, z3}, {A.x, A.y, z3}, G); }; b.tint = WT; Q(0, .16f, za, zb, e, e); Q(len - .16f, len, za, zb, e, e); Q(.16f, len - .16f, za, za + .11f, e, e); Q(.16f, len - .16f, zb - .11f, zb, e, e); b.tint = mul(WT, .70f); vec3 P = o + u * .16f, R2 = o + u * (len - .16f); auto V3 = [&](vec3 q, float z, float d) { return vec3{q.x + n.x * d, q.y + n.y * d, z}; };
              b.quad(V3(P, zb - .13f, 0), V3(R2, zb - .13f, 0), V3(R2, zb - .11f, e), V3(P, zb - .11f, e), G); b.quad(V3(P, za + .11f, e), V3(R2, za + .11f, e), V3(R2, za + .13f, .001f), V3(P, za + .13f, .001f), G); b.quad(V3(P, za + .11f, e), V3(P + u * .02f, za + .11f, .001f), V3(P + u * .02f, zb - .11f, .001f), V3(P, zb - .11f, e), G); b.quad(V3(R2 - u * .02f, za + .11f, .001f), V3(R2, za + .11f, e), V3(R2, zb - .11f, e), V3(R2 - u * .02f, zb - .11f, .001f), G); };
          fr({xp, a, 0}, {1, 0, 0}, xq - xp, {0, -1, 0}); fr({xq, c, 0}, {-1, 0, 0}, xq - xp, {0, 1, 0}); fr({xq, a, 0}, {0, 1, 0}, c - a, {1, 0, 0}); fr({xp, c, 0}, {0, -1, 0}, c - a, {-1, 0, 0}); for (size_t i = v0; i < b.v.size(); i++) b.v[i].ex[1] = 255; }''')
rep('    for (int k = 0; k < 4; k++) { float y = -W1 + k * W1 * .5f;','    b.tint = mul(WT, .32f); b.quad({N * t + .56f, -W1, z1 - .006f}, {N * t + .56f, W1, z1 - .006f}, {N * t + .02f, W1, z1 - .006f}, {N * t + .02f, -W1, z1 - .006f}, G);\n    for (int k = 0; k < 4; k++) { float y = -W1 + k * W1 * .5f;')
open(p,'w').write(s)
p=W+'src/plazaworks.h'; h=open(p).read(); h=h.replace('int seed);','int seed, float maj = -1);'); open(p,'w').write(h)
p=W+'tools/campus_layout.py'; s=open(p).read(); s=s.replace('(-33.6, -60.4, 0), (32.6, -60.4, 0), ',''); s=s.replace('pt("flagpole", 41.2, -46.3); pt("flagpole", -41.2, -46.5)','pt("flagpole", 41.5, -46.4); pt("flagpole", -41.5, -46.3)'); open(p,'w').write(s)
