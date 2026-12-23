R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5a7fd7eae456067e/'
def sub(f,pairs):
    s=open(R+f).read()
    for a,b,*n in pairs:
        n=n[0] if n else 1; assert s.count(a)==n,(f,s.count(a),a[:100]); s=s.replace(a,b)
    open(R+f,'w').write(s)
sub('tools/campus_layout.py',[
 ('unary_union([R(-36.6, 139.2, -27.2, 181), R(-27.3, 171','unary_union([R(-36.17, 139.2, -27.2, 181), R(-27.3, 171'),
 ('add("flagstone", "north", R(-37.0, 139.5, -36.45, 181))','add("flagstone", "north", R(-37.2, 139.5, -36.17, 181))      # dark ground under the grey planks and their pale edge (area_northplaza.cpp)'),
 ('add("bandy", "north", R(-36.45, bandc(y)','add("bandy", "north", R(-36.17, bandc(y)'),
 ('Point(-33.35, 153.3).buffer(2.75, 32).intersection(R(-36.45, 150.15, -30.21, 156.35))); add("bandr", "north", Point(-33.35, 153.35).buffer(2.47, 32)); add("panel", "north", Point(-33.35, 153.35).buffer(1.5, 24))',
  'Point(-33.35, 153.21).buffer(2.78, 32).intersection(R(-36.17, 150.13, -30.21, 156.32))); add("bandr", "north", Point(-33.35, 153.21).buffer(2.52, 32)); add("panel", "north", Point(-33.35, 153.21).buffer(1.487, 24))'),
])
s=open(R+'tools/campus_layout.py').read(); i=s.index('strip(-36.725, 139.5, -36.725, 181'); j=s.index('\n',i)+1; s=s[:i]+s[j:]; open(R+'tools/campus_layout.py','w').write(s)
sub('src/world.cpp',[
 ('band == 1 && bx > -30.4f && bx < -29.1f ? 5','band == 1 && bx > -34.f && bx < -29.1f ? 5'),
 ('/* ASPHBLOCK: pressed asphalt blocks, 5 x 12 inches */ {M_ASPHALT, 2.6f, .95f, 0, .6f, 0.8095f, 0.7142f, 0.6995f, 40}','/* ASPHBLOCK: the deck before Pupin, weathered boards */ {M_WOOD, 1.6f, -.80f, 0, .5f, .555f, 1.447f, 3.14f, 40}'),
])
sub('shaders/paving.glsl',[
 ('    if (k == 2) return running(p.y, -p.x, vec2(0, 1), 4., FW); if (k < 2) return running(p.x, p.y, vec2(1, 0), 3., FW);\n',
  '''    const float B = 5. * PL; if (k == 2 && p.x < 0.) { const int K[10] = int[10](688, 705, 722, 757, 773, 790, 808, 825, 842, 859); for (int i = 0; i < 10; i++) { float e = p.y - float(K[i]) * PL; if (e > 0. && e < B) return e < FW ? running(p.x, e, vec2(1, 0), 5., FW) : e > B - FW ? running(p.x, e, vec2(1, 0), 6., FW) : running(e - FW, -p.x, vec2(0, 1), 4., FW); } }      // beside the deck: a course along either edge here too
    if (k == 2) return running(p.y, -p.x, vec2(0, 1), 4., FW); if (k < 2) return running(p.x, p.y, vec2(1, 0), 3., FW);
'''),
 ('float e = p.x + 30.3555; const float B = 5. * PL; return','float e = p.x + (p.x < -31.5 ? 33.866 : 30.3555); return'),
 ('(k == 4 ? vec2(-33.35, 153.35) : vec2(42.41, 170.72))','(k == 4 ? vec2(-33.35, 153.21) : vec2(42.41, 170.72))'),
 ('R = k == 4 ? 2.47 : 6.81, v = R - r, row = k == 3 ? floor(v / PL) : v < PL ? 0. : 9.;','R = k == 4 ? 2.52 : 6.81, v = R - r, row = k == 3 ? floor(v / PL) : v < PL ? 0. : v > 1.033 - PL ? (1.033 / PL - 1.) : 9.;'),
 ('    v -= PL; return running(a * (R - PL - (floor(v / FW) + .5) * FW), v, vec2(-n.y, n.x), 7., FW);','    return running(p.x, p.y, vec2(1, 0), 7., FW);      // between the two rings of headers the bricks lie straight, cut to the curve'),
 ('4 round the sculpture, headers outside (536); 5 as 1 with a course along either edge','4 round the sundial, a ring of headers outside and inside; 5 as 1 with a course along either edge'),
])
sub('shaders/gbuffer.frag',[
 ('// setts: courses of 166 mm, stones 26 to 40 cm long; asphalt blocks: 5 by 12 inches in running bond, courses running uptown','// setts: courses of 166 mm, stones 26 to 40 cm long; the deck before Pupin: boards 15 cm wide running uptown, four wider ones along its grey edge'),
 ('    bool st = mat == SETT; vec2 q = st ? p : p.yx; float L = st ? .33 : .3075, H = st ? .166 : .1295,','    if (mat == ABLOCK) { float u = -37.2 - p.x, w = u > 0. && u < .82 ? .205 : .1495, v = w > .2 ? u : u - .82, r = floor(v / w), x = p.y / 3.66 + hash11(r * 3.1 + w), k = floor(x); id = vec2(k, r + 900. * w); f = vec2(x - k, .5 - v / w + r + .5) * 2. - 1.; b = vec2(3.66, w) * .5; return; }\n    bool st = mat == SETT; vec2 q = st ? p : p.yx; float L = st ? .33 : .3075, H = st ? .166 : .1295,'),
])
s=open(R+'shaders/gbuffer.frag').read()
i=s.index('            } else {                                        // asphalt blocks: the joints'); j=s.index('            rough = min(1., rough + .12 * j);',i)
s=s[:i]+'''            } else {                                        // boards: open gaps between them, their ends butted; grey-brown with age, the soft grain washed out, an edge standing up here and there
                vec2 d = ((1. - e) * sb).yx; float lift = smoothstep(.72, .90, vnoise(vec2(vP.y * .31, sid.y * 7.3))), g0 = .0019 + .0032 * lift; vec2 cv = clamp((vec2(g0, .0014) - d) / fw + .5, 0., 1.) * min(vec2(2. * g0, .0028) / fw, 1.); seen = clamp(1.4 - max(fw.x / .15, fw.y / 1.5) * 2., 0., 1.); j = max(cv.x, cv.y * .8);
                vec3 q = textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint; float gr = dot(alb / q, vec3(.3, .5, .2)), fine = vnoise(vec2(vP.x * 210. + h1 * 60., vP.y * 3.1)), run = vnoise(vec2(vP.x * 38. + h2 * 40., vP.y * .9)); gr = mix(1., gr, .55 * clamp(1.6 - fw.x * 260., 0., 1.)) * (1. + .22 * (fine - .5) * clamp(1.5 - fw.x * 300., 0., 1.) + .16 * (run - .5));
                alb = q * gr * mix(1., .86 + .28 * h1, seen) * mix(vec3(1.), mix(vec3(.96, 1., 1.05), vec3(1.07, 1., .92), h2), seen); alb *= 1. - .30 * smoothstep(.62, .92, vnoise(vP.xy * vec2(1.1, .35) + 23.)); alb = mix(alb, vec3(.012, .011, .010), j * .92);
                g = vec2(-sign(sf.y), sign(sf.x)) * smoothstep(.009, .001, d) * step(fw, vec2(.008)); N = normalize(N + vec3(g * .45 + vec2(h1 - .5, h2 - .5) * vec2(.050, .012) * seen, 0.)); ao *= 1. - .45 * j;
            }
'''+s[j:]
open(R+'shaders/gbuffer.frag','w').write(s)
# geometry
f=R+'src/area_northplaza.cpp'; s=open(f).read()
i=s.index('    { const Tint B{122, 130, 146}; for (float y = 139.5f;'); j=s.index('C, B); }',i)+len('C, B); }')
s=s[:i]+'''    // three rows of long grey planks between the deck and the slabs, and the pale raised strip that holds the slabs' edge (the owner's photograph; 516, 522)
    { Rng g(77); const float X[3][2] = {{-37.182f, -36.806f}, {-36.800f, -36.456f}, {-36.450f, -36.266f}}; for (int r = 0; r < 3; r++) for (float y = 139.5f - g.f() * 1.5f; y < 181.f;) { const float L = g.range(1.45f, 3.15f), a = std::max(y, 139.5f), b = std::min(y + L - .005f, 181.f), c = g.range(.88f, 1.1f); y += L; if (b - a < .1f) continue; auto P = [&](float x, float q) { return vec3{x, q, w.groundZ(x, q) + .006f}; }; quadW(w, P(X[r][0], a), P(X[r][1], a), P(X[r][1], b), P(X[r][0], b), M_BLUESTONE, mul(Tint{118, 128, 140}, c)); }
      for (float y = 139.5f; y < 180.9f; y += 5.19f) { const float z = w.groundZ(-36.22f, y + 2.6f); boxW(w, {-36.262f, y, z - .02f}, {-36.197f, std::min(y + 5.185f, 181.f), z + .013f}, M_PAINT, {206, 206, 200}, 16); } }'''+s[j:]
i=s.index('void sculpture(World& w) {'); j=s.index('\n}\n',i)+3; k=s.rfind('\n',0,i-1); 
print('before sculpture:',s[k:i][:300])
s=s[:i]+'''// The equatorial sundial in the middle of the ring: half a cylinder of bronze whose axis points at the pole, a round arm from its noon line to the axis and a thin rod along it;
// it stands with a flanged foot on a rough grey stone, and that on a drum of pink granite. Camera solved on the owner's photograph; heights and turn to 2 px of it, and against 516 and 518
void sculpture(World& w) {
    auto& m = w.st; const vec2 c{-33.35f, 153.21f}; const float z = w.groundZ(c.x, c.y); const vec3 O{c.x, c.y, z}; m.frame({0, 0, 0}); const Tint LT{176, 250, 240}, DK{92, 140, 132};
    m.tint = {236, 214, 200}; m.lathe({{.522f, -.05f}, {.522f, .278f}, {.510f, .290f}, {0, .290f}}, 48, O, M_PINKGRANITE, 0, 2 * PI, false);
    { Rng g(19); const int n = 22; const float ZR[4] = {.286f, .342f, .398f, .446f}, RR[4] = {.274f, .296f, .298f, .284f}; std::vector<vec3> r[4]; for (int l = 0; l < 4; l++) for (int k = 0; k < n; k++) { const float a = 2 * PI * (k + g.range(-.22f, .22f) * (l && l < 3)) / n, q = RR[l] * (1 + .030f * std::sin(3 * a + 1) + .012f * std::sin(5 * a)) + g.range(-.011f, .009f) * (l && l < 3 ? 1.f : .4f); r[l].push_back(O + vec3{q * std::cos(a), q * std::sin(a), ZR[l] + (l && l < 3 ? g.range(-.014f, .014f) : 0)}); }
      m.tint = {104, 110, 106}; for (int l = 0; l < 3; l++) for (int k = 0; k < n; k++) { const int e = (k + 1) % n; if ((k + l) & 1) { m.tri(r[l][k], r[l][e], r[l + 1][e], M_GRANITE); m.tri(r[l][k], r[l + 1][e], r[l + 1][k], M_GRANITE); } else { m.tri(r[l][k], r[l][e], r[l + 1][k], M_GRANITE); m.tri(r[l][e], r[l + 1][e], r[l + 1][k], M_GRANITE); } }
      std::vector<vec3> t; for (auto& q : r[3]) t.push_back(q + (O + vec3{0, 0, .456f} - q) * .05f); for (int k = 0; k < n; k++) { const int e = (k + 1) % n; m.quad(r[3][k], r[3][e], t[e], t[k], M_GRANITE); } m.tint = {150, 158, 150}; m.poly(t, M_GRANITE); }
    const float az = 117.8f * PI / 180, al = 39.9f * PI / 180, R = .368f, T = .022f, W = .431f, F = 89.f * PI / 180; const vec3 A{std::cos(al) * std::cos(az), std::cos(al) * std::sin(az), std::sin(al)}, E{std::sin(az), -std::cos(az), 0}, D{std::sin(al) * std::cos(az), std::sin(al) * std::sin(az), -std::cos(al)}, C = O + vec3{.117f, -.187f, .982f};
    auto out = [&](float f) { return D * std::cos(f) + E * std::sin(f); }; auto P = [&](float r, float f, float s) { return C + out(f) * r + A * s; };
    auto face = [&](vec3 a, vec3 b, vec3 d, vec3 e, vec3 na, vec3 nb, vec2 ua, vec2 ub, Mat mt) { if (dot(cross(b - a, d - a), na + nb) < 0) { std::swap(b, e); const vec2 t = {ub.x, ua.y}; const uint32_t i = m.vert(a, na, ua.x, ua.y, mt); m.vert(b, na, ua.x, ub.y, mt); m.vert(d, nb, ub.x, ub.y, mt); m.vert(e, nb, t.x, t.y, mt); for (uint32_t q : {0u, 1u, 2u, 0u, 2u, 3u}) m.i.push_back(i + q); } else { const uint32_t i = m.vert(a, na, ua.x, ua.y, mt); m.vert(b, nb, ub.x, ua.y, mt); m.vert(d, nb, ub.x, ub.y, mt); m.vert(e, na, ua.x, ub.y, mt); for (uint32_t q : {0u, 1u, 2u, 0u, 2u, 3u}) m.i.push_back(i + q); } };
    const int N = 40; m.tint = LT; for (int k = 0; k < N; k++) { const float f0 = -F + 2 * F * k / N, f1 = -F + 2 * F * (k + 1) / N; const vec3 a = out(f0), b = out(f1);
        face(P(R, f0, -W / 2), P(R, f1, -W / 2), P(R, f1, W / 2), P(R, f0, W / 2), a * -1.f, b * -1.f, {R * f0, 0}, {R * f1, W}, M_VERDIGRIS); face(P(R + T, f0, -W / 2), P(R + T, f1, -W / 2), P(R + T, f1, W / 2), P(R + T, f0, W / 2), a, b, {R * f0 + 2, 0}, {R * f1 + 2, W}, M_VERDIGRIS);
        for (float s : {-W / 2, W / 2}) { const vec3 n = A * (s < 0 ? -1.f : 1.f); face(P(R, f0, s), P(R, f1, s), P(R + T, f1, s), P(R + T, f0, s), n, n, {R * f0, 0}, {R * f1, T}, M_VERDIGRIS); } }
    for (float f : {-F, F}) { const vec3 n = cross(A, out(f)) * (dot(cross(A, out(f)), out(f > 0 ? f - .1f : f + .1f)) > 0 ? -1.f : 1.f); face(P(R, f, -W / 2), P(R + T, f, -W / 2), P(R + T, f, W / 2), P(R, f, W / 2), n, n, {0, 0}, {T, W}, M_VERDIGRIS); }
    // what is cut into the bronze: a line for every hour, and the paths of the shadow at the equinox and both solstices
    m.tint = {226, 255, 250}; for (int h = -5; h <= 5; h++) { const float f = h * 15 * PI / 180, e = .0012f / R; const vec3 n = out(f) * -1.f; face(P(R - .0009f, f - e, -W * .44f), P(R - .0009f, f + e, -W * .44f), P(R - .0009f, f + e, W * .44f), P(R - .0009f, f - e, W * .44f), n, n, {0, 0}, {.003f, W}, M_VERDIGRIS); }
    for (float s : {-.159f, 0.f, .159f}) for (int k = 0; k < 30; k++) { const float f0 = -1.3f + 2.6f * k / 30, f1 = -1.3f + 2.6f * (k + 1) / 30; face(P(R - .0009f, f0, s - .0012f), P(R - .0009f, f1, s - .0012f), P(R - .0009f, f1, s + .0012f), P(R - .0009f, f0, s + .0012f), out(f0) * -1.f, out(f1) * -1.f, {R * f0, 0}, {R * f1, .003f}, M_VERDIGRIS); }
    m.tint = DK; m.cyl(C + D * (R + .004f), C - D * .034f, .0235f, .0235f, 16, M_VERDIGRIS); m.tint = {156, 118, 104}; m.cyl(C - A * .129f, C + A * .268f, .0052f, .0052f, 8, M_BRONZE); m.sphere(C - A * .067f, {.010f, .010f, .010f}, 8, M_BRONZE);
    m.tint = DK; m.lathe({{.158f, .452f}, {.158f, .474f}, {.150f, .480f}, {.092f, .484f}, {.070f, .510f}, {.062f, .560f}, {.060f, .69f}}, 32, O, M_VERDIGRIS); for (int k = 0; k < 6; k++) { const float a = .4f + k * PI / 3; m.cyl(O + vec3{.126f * std::cos(a), .126f * std::sin(a), .478f}, O + vec3{.126f * std::cos(a), .126f * std::sin(a), .490f}, .010f, .010f, 6, M_VERDIGRIS); }
    m.tint = LT; m.cyl(O + vec3{.075f, -.115f, .478f}, P(R + T, -.10f, -.13f), .008f, .008f, 8, M_VERDIGRIS);
    { std::vector<vec3> q; for (vec2 p : {vec2{.229f, -.219f}, vec2{.161f, -.154f}, vec2{.142f, -.107f}, vec2{-.001f, -.164f}, vec2{-.011f, -.241f}, vec2{.044f, -.271f}, vec2{.141f, -.250f}}) q.push_back(O + vec3{p.x * .92f, p.y * .92f, .4605f}); vec3 n = cross(q[1] - q[0], q[2] - q[0]); if (n.z < 0) std::reverse(q.begin(), q.end()); m.tint = {120, 176, 166}; m.poly(q, M_VERDIGRIS); }
    m.frame(O + vec3{.155f, -.376f, .29f}, 22.9f * PI / 180); m.tint = {74, 92, 84}; m.box({-.10f, -.056f, 0}, {.10f, .056f, .011f}, M_BRONZE, 16); m.tint = {104, 122, 112}; for (float y : {-.030f, -.010f, .010f, .030f}) m.box({-.075f, y - .003f, .011f}, {.075f, y + .003f, .0118f}, M_BRONZE, 16); m.tint = {}; m.frame({0, 0, 0});
}
'''+s[j:]
a='bin(1, -41.85f, 160.2f, 90); bin(0, -41.85f, 161.1f, 90);'; assert s.count(a)==1
s=s.replace(a,'bin(2, -41.83f, 158.22f, 90); bin(1, -41.83f, 159.15f, 90); bin(0, -41.83f, 160.08f, 90);')
a='    line({{34.7f, 173.40f}, {36.1f, 173.40f}}'; assert s.count(a)==1
s=s.replace(a,'    line({{-36.17f, 150.68f}, {-34.2f, 150.70f}}, .003f, C, {104, 100, 98}, .003f); line({{-33.9f, 155.70f}, {-33.9f, 156.32f}}, .003f, C, {104, 100, 98}, .003f);\n'+a)
open(f,'w').write(s)
