p='src/area_lowplaza.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s; assert s.count(a)>=1,a[:80]; s=s.replace(a,b)
i=s.index('    auto volute = [&]'); j=s.index('    const int nu = 32, nv = 96; H.resize'); 
s=s[:i]+'''    auto volute = [&](vec2 c, float r, float a0, float dir, vec2 from, vec2 bend) { std::vector<vec2> l; vec2 q = c + vec2{std::cos(a0), std::sin(a0)} * r; for (int k = 0; k <= 8; k++) { float t = k / 8.f; l.push_back(from * ((1 - t) * (1 - t)) + bend * (2 * t * (1 - t)) + q * (t * t)); } for (int k = 1; k <= 26; k++) { float t = k / 26.f, a = a0 + dir * t * 2.7f * PI; l.push_back(c + vec2{std::cos(a), std::sin(a)} * (r * (1 - .80f * t))); } L.push_back(l); };
    volute({.050f, .243f}, .021f, PI * .95f, -1, {-.030f, .120f}, {.026f, .185f}); volute({.020f, .150f}, .021f, PI * .05f, 1, {.072f, .232f}, {.044f, .200f}); volute({.058f, .062f}, .019f, PI * .95f, -1, {-.004f, -.010f}, {.034f, .025f});
    L.push_back({{0, .108f}, {.006f, .090f}, {.018f, .078f}, {.030f, .074f}}); L.push_back({{.078f, .045f}, {.084f, .022f}, {.082f, 0}});
'''+s[j:]
r('nu = 32, nv = 96','nu = 48, nv = 168'); r('.0095f * dome(d, .0068f)','.0080f * dome(d, .0058f)')
r('void flagFoot(World& w) {\n    if (w.proto("flag_foot") >= 0) return; Proto P; P.name = "flag_foot"; P.nlod = 3; P.dist[0] = 9; P.dist[1] = 32;','void flagFoot(World& w) {\n    if (w.proto("flag_foot_w") >= 0) return;\n    for (bool east : {false, true}) { Proto P; P.name = east ? "flag_foot_e" : "flag_foot_w"; P.nlod = 3; P.dist[0] = 14; P.dist[1] = 36;')
r('    w.addProto(std::move(P));\n    // the die\'s','    w.addProto(std::move(P)); }\n    // the die\'s')
r('const Tint VB{150, 204, 180};','const Tint VB{112, 166, 150};')
r('Q.push_back({q.x * std::cos(a), q.x * std::sin(a), q.y}); D.push_back(h);','Q.push_back({q.x * std::cos(a), q.x * std::sin(a), 1.22f + (q.y - 1.22f) * .975f}); D.push_back(h);')
r('.50f + .62f * clampf(D','.38f + .76f * clampf(D')
r('58 * 14, 34, .0085f','58 * 20, 78, .0080f')
# beads: long ones between two thin discs
r('if (u < .60f) return .024f * dome(length(vec2{(u - .30f) / .30f, q / .86f}), 1); for (float c : {.70f, .88f}) if (std::fabs(u - c) < .062f) return .022f * dome(q, .86f); return 0.f;','if (u < .62f) return .021f * std::sqrt(dome(length(vec2{(u - .31f) / .31f, q / .80f}), 1)); for (float c : {.72f, .90f}) if (std::fabs(u - c) < .065f) return .019f * dome(q, .86f); return 0.f;')
r('40 * 12, 10, .020f','40 * 16, 12, .020f')
# laurel: longer, pointed leaves
r('w = wd * std::pow(std::sin(PI * std::min(1.f, .30f + .70f * t)), .7f)','w = wd * std::min(1.f, 1.15f * std::pow(1 - t, .55f))'); r('h = std::max(h, .003f + .010f * t + .003f * (1 - a * a) - .0025f * (a < .14f) - .002f * (a > .80f))','h = std::max(h, .002f + .012f * t + .003f * (1 - a * a) - .003f * (a < .12f) - .005f * smooth01((a - .72f) / .25f))')
r('laurel(.80f - s, v, .112f, 6, .26f)','laurel(.80f - s, v, .118f, 5, .26f)'); r('}, 480, 34, .015f','}, 640, 48, .015f')
# collar in one piece with its curled lip; the east pole's stands straight (tour 286)
i=s.index('        band({{.322f, 2.262f}'); j=s.index('        b.tint = {}; P.lod[l] = std::move(static_cast<Mesh&>(b));\n    }\n    w.addProto(std::move(P)); }')
s=s[:i]+'''        const float e = east ? 0.f : 1.f; band({{.320f, 2.262f}, {.322f, 2.300f}, {.324f + .006f * e, 2.345f}, {.326f + .016f * e, 2.382f}, {.328f + .032f * e, 2.406f}, {.330f + .050f * e, 2.420f}, {.332f + .058f * e, 2.428f}, {.330f + .056f * e, 2.436f}, {.320f + .050f * e, 2.441f}, {.24f, 2.441f}}, 12 * 34, 44, .016f, [=](float a, float v) {
            const float s = cell(a + PI / 12, 12) * 2 - 1, t = v / .68f, cut = .013f * std::fabs(std::sin(s * PI * 2.5f)) * smooth01((t - .82f) / .12f) * (1 - smooth01((v - .70f) / .06f)); return v > .76f ? .004f : (t < 1 ? acanthus(s, t) : .010f) + (east ? .5f : 1.f) * cut; }, .92f);
'''+s[j:]
r('w.put("flag_foot", {c.x, c.y, z}, 0);','w.put(east ? "flag_foot_e" : "flag_foot_w", {c.x, c.y, z}, 0);')
# stains as a tone over the whole face of the upper block
i=s.index('        const Tint GR{150, 200, 176};'); j=s.index('        if (text) { b.tint = {92, 100, 98};')
s=s[:i]+'''        { const int nx = 28, nz = 8; const float hw = B * T - .001f, z0 = .988f, z1 = 1.207f; const uint32_t base = uint32_t(b.v.size());                                               // what runs out of the bronze stains the upper block: green under every drip, black by the joints
          for (int j = 0; j <= nz; j++) for (int i = 0; i <= nx; i++) { const float x = -hw + 2 * hw * i / nx, up = float(j) / nz, g = clampf(noise2(x * 16 + k * 9.7f, east ? 3 : 11) * 1.6f - .35f, 0, 1) * (.45f + .55f * up), d = text ? 0.f : smoothstep(.075f, .004f, std::fabs(x + .006f)) * (.35f + .65f * noise2(x * 40 + k, z0 + up * 3)), n = .92f + .16f * noise2(x * 9 + k * 3.f, up * 2 + k); b.tint = {uint8_t(clampf(DI.r * n * (1 - .24f * g) * (1 - .62f * d), 0, 255)), uint8_t(clampf(DI.g * n * (1 - .05f * g) * (1 - .55f * d), 0, 255)), uint8_t(clampf(DI.b * n * (1 - .12f * g) * (1 - .56f * d), 0, 255))}; const uint32_t v = b.vert({x, -B - .0005f, z0 + (z1 - z0) * up}, {0, -1, 0}, x, up * .22f, G); b.v[v].ex[1] = 255; }
          for (int j = 0; j < nz; j++) for (int i = 0; i < nx; i++) { uint32_t a = base + uint32_t(j * (nx + 1) + i), d = a + uint32_t(nx) + 1; b.i.insert(b.i.end(), {a, a + 1, d + 1, a, d + 1, d}); } }
'''+s[j:]
r('dk = mul(DI, .42f), md = mul(DI, .62f)','dk = mul(DI, .50f), md = mul(DI, .68f)')
r('const Tint BN{244, 214, 196}','const Tint BN{232, 212, 200}'); r('{{1.27f, -.1f}, {1.29f, .02f}, {1.375f, .335f}, {1.38f, .352f}, {1.372f, .362f}, {1.36f, .365f}','{{1.25f, -.1f}, {1.27f, .02f}, {1.390f, .335f}, {1.395f, .352f}, {1.387f, .362f}, {1.375f, .365f}')
r('{{.254f, 2.42f}, {.254f, 2.500f}, {.268f, 2.508f}, {.290f, 2.518f}, {.294f, 2.537f}, {.288f, 2.553f}, {.262f, 2.562f}','{{.254f, 2.40f}, {.254f, 2.470f}, {.268f, 2.478f}, {.290f, 2.488f}, {.294f, 2.507f}, {.288f, 2.523f}, {.262f, 2.540f}')
open(p,'w').write(s)
