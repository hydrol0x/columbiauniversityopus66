import json,re
def edit(f,pairs):
    s=open(f).read()
    for a,b,*c in pairs:
        n=c[0] if c else 1
        assert s.count(a)==n,(f,a[:80],s.count(a)); s=s.replace(a,b)
    open(f,'w').write(s)
# data: the lidar smeared the corner between the arcade face and its south end block
f='assets/world/riverside.json'; s=open(f).read(); R=json.loads(s); w=R['walls'][1]; old=w['top']; i=s.index(json.dumps(old,separators=(',',':'))) if json.dumps(old,separators=(',',':')) in s else -1
print('top list found at',i)
new=[11.35]*len(old); s=s.replace(json.dumps(old,separators=(',',':')),json.dumps(new,separators=(',',':')),1); open(f,'w').write(s)
edit('src/world.h',[("M_STONEWALL, M_COPPERDARK, M_JURA, M_COUNT","M_STONEWALL, M_COPPERDARK, M_JURA, M_HEXPALE, M_COUNT")])
edit('src/world.cpp',[("/* JURA */ {M_LIMESTONE, 2.8f, .9f, 0, .8f, 1.04f, 1.12f, 1.32f, 9},","/* JURA */ {M_LIMESTONE, 2.8f, .9f, 0, .8f, 1.04f, 1.12f, 1.32f, 9}, /* HEXPALE: worn asphalt block of the park promenades */ {M_HEX, 1.72f, 1, 0, .9f, 2.1f, 2.05f, 2.02f, 9},")])
edit('src/props.cpp',[("if (std::fabs(q.x) > 650 || std::fabs(q.y) > 800 || !nearestRoad(R, q, c, d)) continue; float yaw","if (std::fabs(q.x) > 650 || std::fabs(q.y) > 800 || ((s == \"busstop\" || s == \"bench\") && inRiverside(q.x, q.y)) || !nearestRoad(R, q, c, d)) continue; float yaw")])
edit('tools/cook_riverpark.py',[
('rip = U(Polygon(r[0], r[1:]).buffer(0) for r in R["shore"]["riprap"]); shore = LineString(R["shore"]["line"][0])',
 'rip = U(Polygon(r[0], r[1:]).buffer(0) for r in R["shore"]["riprap"]); shore = LineString(R["shore"]["line"][0])\nrip = U([rip.difference(cherry.buffer(2.7)), rip.intersection(shore.buffer(3.2)).difference(cherry.buffer(.5))])      # a grass strip separates the walk from the stones (2024 photos)'),
('cherry = P(R["paths"][5]["rings"])','cherry = P(R["paths"][5]["rings"]); cherry = cherry.buffer(-1.1, quad_segs=6).buffer(1.1, quad_segs=6).union(cherry.buffer(.9, quad_segs=6).buffer(-.9, quad_segs=6)).simplify(.03)'),
('.difference(sb.buffer(.01)).intersection(box(-535, -700, X1, 700)).intersection(U(LineString([(max(q.bounds[2] for q in polys(sb.intersection(box(X0, y, -480, y + 4)))) , y + 2)] * 2).buffer(2.6) for y in range(-700, 700, 4)))',
 '.intersection(U(box(e - .12, y, e + .5, y + 1) for y in range(-700, 700) for e in [max([q.bounds[2] for q in polys(sb.intersection(box(X0, y + .4, -480, y + .6)))] or [-999])]))'),
('stop = []                                                    # stop bars before the crossings\n',
 '''stop = []                                                    # stop bars before the crossings, on the lane beside the island only
for y, s in ((-424.2, 1), (-489.6, -1), (-336.2, 1), (-368, -1), (-255.4, 1), (-283.6, -1), (-178, 1), (-202, -1), (-87.4, 1), (-121.6, -1), (153.2, 1), (130.2, -1)):
    r = rows(y, solid)
    if not r: continue
    a, b = r[0]; m = (a + b) / 2; J = isl.intersection(LineString([(a, y), (b, y)])); jb = [q.bounds for q in getattr(J, "geoms", [J]) if not q.is_empty]; m0, m1 = (min(q[0] for q in jb), max(q[2] for q in jb)) if jb else (m, m)
    stop.append(box((a + 2.45 + m0 - .3) / 2, y - .16, m0 - .3, y + .16) if s > 0 else box(m1 + .3, y - .16, (b - 2.45 + m1 + .3) / 2, y + .16))
'''),
('white = U([U(white).difference(xz), U(bars),','white = U([U(white).difference(xz), U(bars), U(stop),'),
])
A='src/area_riverside.cpp'; s=open(A).read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(a[:80],s.count(a)); s=s.replace(a,b)
sub('"rp_hex", {M_HEX, {255, 255, 255}, .06f}','"rp_hex", {M_HEXPALE, {232, 230, 230}, .10f}')
sub('{"rp_dirt", {M_GRAVEL, {184, 156, 126}, .16f}}, {"rp_rip", {M_CONCRETE, {120, 116, 108}, .2f}}','{"rp_dirt", {M_GRAVEL, {178, 162, 148}, .16f}}, {"rp_rip", {M_GRAVEL, {104, 96, 86}, .2f}}')
sub('W[4] = {{"red oak", 18, .50f}, {"American elm", 20, .55f}, {"black locust", 13.5f, .36f}, {"planetree", 19, .66f}}','W[4] = {{"planetree", 19, .66f}, {"American elm", 20, .55f}, {"black locust", 13.5f, .36f}, {"planetree", 19, .66f}}')
# galvanised steel: matt paint instead of mirror metal
i=s.index('    for (int two = 0; two < 2; two++)'); j=s.index('    auto picket = '); t=s[i:j].replace('M_ALU','M_PAINT').replace('ST{176, 180, 182}','ST{150, 154, 156}'); s=s[:i]+t+s[j:]
for nm in ('"rp_gpost"','"rp_beam"','"rp_chainpost"'):
    i=s.index('P.name = '+nm); j=s.index('w.addProto',i); s=s[:i]+s[i:j].replace('M_ALU','M_PAINT').replace('G{150, 154, 156}','G{140, 143, 144}').replace('{188, 192, 194}','{160, 164, 166}')+s[j:]
sub('b.tint = {222, 214, 204}; b.quad(V(a, na, -h, r0)','float sh = .90f + .13f * hashf(int(a.p.x * 7), int(a.p.y * 7)); b.tint = {uint8_t(218 * sh), uint8_t(216 * sh), uint8_t(212 * sh)}; b.quad(V(a, na, -h, r0)')
sub('b.tint = {222, 214, 204};','b.tint = {206, 204, 200};')
# arcade
i=s.index('static void arcade(World& w) {'); j=s.index('// ---- prototypes ---')
s=s[:i]+'''static void quadTo(MeshBuilder& m, vec3 a, vec3 b, vec3 c, vec3 d, vec3 n, Mat mt) { if (dot(cross(c - a, d - b), n) < 0) m.quad(d, c, b, a, mt); else m.quad(a, b, c, d, mt); }
static const vec2 ARC0{-487.56f, -84.82f}, ARC1{-488.38f, -115.88f};       // north and south ends of the arcade face (centre line of the wall)
static void arcade(World& w) {       // the 116th Street overlook: five barred arches in a wall of random ashlar, looking over the parkway
    auto& m = w.st; const float zt = 11.35f, zp = zt + .99f, L = length(ARC1 - ARC0), yaw = std::atan2(ARC1.y - ARC0.y, ARC1.x - ARC0.x); vec2 out{std::sin(yaw), -std::cos(yaw)}; float zb = 1e9f; for (float t : {.1f, .3f, .5f, .7f, .9f}) { vec2 q = ARC0 + (ARC1 - ARC0) * t + out * .9f; zb = std::min(zb, w.groundZ(q.x, q.y)); } m.frame({ARC0.x + out.x * .3f, ARC0.y + out.y * .3f, 0}, yaw); std::vector<Opening> op; for (int k = 0; k < 5; k++) op.push_back({L / 2 + (k - 2) * 6.2f, zb + .02f, zb + 3.75f, 2.05f, true});
    const Tint WL{212, 210, 206}, GP{250, 247, 240}; m.tint = WL; m.wall(0, L, zb - .8f, zp - .15f, op, 1.1f, M_STONEWALL); m.tint = GP;
    for (auto& o : op) { const int N = 13; float zs = o.z1 - o.hw; for (int k = 0; k < N; k++) { float a = PI * k / N + .010f, b = PI * (k + 1) / N - .010f, r0 = o.hw - .01f, r1 = o.hw + (k == N / 2 ? .78f : k % 2 ? .60f : .70f); auto P = [&](float r, float t, float y) { return vec3{o.x - r * std::cos(t), y, zs + r * std::sin(t)}; }; float mid = (a + b) / 2; vec3 rad{-std::cos(mid), 0, std::sin(mid)}; const float f = -.06f; quadTo(m, P(r0, a, f), P(r0, b, f), P(r1, b, f), P(r1, a, f), {0, -1, 0}, M_GRANITE); quadTo(m, P(r1, a, f), P(r1, b, f), P(r1, b, .02f), P(r1, a, .02f), rad, M_GRANITE); quadTo(m, P(r0, a, f), P(r0, b, f), P(r0, b, .5f), P(r0, a, .5f), rad * -1.f, M_GRANITE); }
        for (float s : {-1.f, 1.f}) for (int q = 0; q < 5; q++) { float w0 = q & 1 ? .42f : .66f, z0 = mixf(zb - .1f, zs, q / 5.f), z1 = mixf(zb - .1f, zs, (q + 1) / 5.f) - .012f, x0 = o.x + s * (o.hw - .01f), x1 = o.x + s * (o.hw + w0); m.box({std::min(x0, x1), -.06f, z0}, {std::max(x0, x1), .02f, z1}, M_GRANITE, 8); }
        m.tint = {}; for (float x = -o.hw + .13f; x < o.hw; x += .13f) { float h = zs + std::sqrt(std::max(0.f, o.hw * o.hw - x * x)); m.box({o.x + x - .012f, .55f, zb}, {o.x + x + .012f, .574f, h}, M_IRON, 8 | 16 | 32); } for (float z : {zb + .12f, zs - .05f}) m.box({o.x - o.hw, .53f, z}, {o.x + o.hw, .59f, z + .06f}, M_IRON, 8); m.box({o.x - .04f, .52f, zb}, {o.x + .04f, .6f, o.z1}, M_IRON, 8); m.quad({o.x - o.hw - .1f, 1.09f, zb - .1f}, {o.x + o.hw + .1f, 1.09f, zb - .1f}, {o.x + o.hw + .1f, 1.09f, o.z1 + .1f}, {o.x - o.hw - .1f, 1.09f, o.z1 + .1f}, M_DARK); m.tint = GP; }
    m.tint = {214, 210, 202}; m.box({-.1f, -.06f, zp - .15f}, {L + .1f, .66f, zp}, M_GRANITE); m.tint = WL; m.quad({L, .6f, zt - .6f}, {0, .6f, zt - .6f}, {0, .6f, zp - .15f}, {L, .6f, zp - .15f}, M_STONEWALL);
    // blind end blocks with pairs of small grilles
    for (int e = 0; e < 2; e++) for (float yy : e ? std::vector<float>{-118.6f, -120.4f, -126.8f, -128.6f} : std::vector<float>{-73.6f, -75.4f, -80.4f, -82.2f}) { m.frame({e ? -491.93f : -491.02f + (yy + 78) * -.012f, yy, 0}, -PI / 2); const float z0 = zb + 2.0f; m.tint = GP; m.box({-.66f, -.05f, z0 - .14f}, {.66f, .02f, z0 + 1.1f}, M_GRANITE, 8); m.tint = {}; m.box({-.48f, -.055f, z0}, {.48f, 0, z0 + .96f}, M_DARK, 8); for (int k = 0; k < 8; k++) { m.box({-.48f + k * .13f, -.07f, z0}, {-.455f + k * .13f, -.05f, z0 + .96f}, M_IRON, 8); m.box({-.48f, -.07f, z0 + k * .13f}, {.48f, -.05f, z0 + .025f + k * .13f}, M_IRON, 8); } } m.frame({0, 0, 0}); m.tint = {};
}

'''+s[j:]
i=s.index('auto& W = J["walls"]; for (size_t k = 0; k < W.size(); k++) { auto q = wallPts'); j=s.index('    arcade(w); size_t n2')
s=s[:i]+'''auto& W = J["walls"]; for (size_t k = 0; k < W.size(); k++) { auto q = wallPts(W[k]); bool left = W[k]["up"].s == "L"; float para = W[k]["para"].f(), t = W[k]["t"].f(.6f); std::vector<WP> run; auto flush = [&]() { wallRun(w.st, run, para, t, left); run.clear(); };
        for (auto& e : q) { if (e.p.y < -693) continue; bool face = e.p.x > -488.5f && e.p.x < -487.4f && e.p.y < ARC0.y + .1f && e.p.y > ARC1.y - .1f; if (face && !(length(e.p - ARC0) < .2f || length(e.p - ARC1) < .2f)) continue; if (run.size() && length(run.back().p - ARC1) < .2f && length(e.p - ARC0) < .2f) flush(); run.push_back(e); } flush(); }      // the arcade fills the gap
'''+s[j:]
# riprap
i=s.index('    for (int v = 0; v < 5; v++) { // quarried blocks'); j=s.index('    for (int v = 0; v < 3; v++) { // understorey')
s=s[:i]+'''    for (int v = 0; v < 9; v++) { // quarried blocks for the river's edge: split slabs lying at all angles, corners knocked off
        Proto P; P.name = "rp_block" + std::to_string(v); P.collide = true; P.dist[0] = 20; P.dist[1] = 900; Rng g(uint64_t(v) * 77 + 900); const vec3 he{g.range(.55f, .9f), g.range(.36f, .60f), g.range(.18f, .38f)}; vec3 c[8]; for (int k = 0; k < 8; k++) c[k] = {(k & 1 ? 1 : -1) * he.x * g.range(.62f, 1.1f), (k & 2 ? 1 : -1) * he.y * g.range(.60f, 1.12f), (k & 4 ? 1 : -1) * he.z * g.range(.6f, 1.2f)};
        float rx = g.range(-.6f, .6f), ry = g.range(-.45f, .45f); auto rot = [&](vec3 p) { float cx = std::cos(rx), sx = std::sin(rx), cy = std::cos(ry), sy = std::sin(ry); vec3 q{p.x, p.y * cx - p.z * sx, p.y * sx + p.z * cx}; return vec3{q.x * cy + q.z * sy, q.y, -q.x * sy + q.z * cy}; }; for (auto& q : c) q = rot(q);
        static const int F[6][4] = {{0, 1, 5, 4}, {1, 3, 7, 5}, {3, 2, 6, 7}, {2, 0, 4, 6}, {4, 5, 7, 6}, {2, 3, 1, 0}};
        for (int l = 0; l < 2; l++) { for (auto& f : F) { vec3 a = c[f[0]], b = c[f[1]], d = c[f[2]], e = c[f[3]], n = normalize(cross(d - a, e - b)), mid = (a + b + d + e) * .25f; if (n.z < -.75f) continue; int fi = int(&f - &F[0]); uint8_t sh = uint8_t(196 + g.i(60)); m.tint = {sh, uint8_t(sh - 2 - g.i(5)), uint8_t(sh - 6 - g.i(10))}; if (l) { m.quad(a, b, d, e, M_CONCRETE); continue; }
                // each face: a ring of chipped edge and an uneven, slightly bulging middle split once
                vec3 q[4] = {a, b, d, e}, in[4]; for (int k = 0; k < 4; k++) in[k] = mix(mid, q[k], .74f + .16f * hashf(v * 31 + k, fi + 3)) + n * (.02f + .055f * hashf(v * 31 + k, fi + 20)); vec3 h = mix(in[0], in[2], .35f + .3f * hashf(v, fi + 40)) + n * (.05f * hashf(v, fi + 60) - .01f); for (int k = 0; k < 4; k++) m.tri(h, in[k], in[(k + 1) & 3], M_CONCRETE); m.tint = {uint8_t(sh * .86f), uint8_t(sh * .85f), uint8_t(sh * .82f)}; for (int k = 0; k < 4; k++) m.quad(q[k], q[(k + 1) & 3], in[(k + 1) & 3], in[k], M_CONCRETE); } m.tint = {}; lod(P, l, m); for (auto& x : P.lod[l].v) { x.ex[0] = 128; x.ex[1] = 255; x.u = x.v = 0; } } w.addProto(std::move(P)); }
    for (int v = 0; v < 2; v++) { Proto P; P.name = "rp_drift" + std::to_string(v); P.dist[0] = 40; P.dist[1] = 160; Rng g(uint64_t(v) + 41); for (int l = 0; l < 2; l++) { m.tint = {214, 204, 190}; vec3 p{-1.4f, 0, .12f}; float r = v ? .07f : .12f; std::vector<vec3> t; for (int k = 0; k < 5; k++) { t.push_back(p); p += vec3{.7f, g.range(-.14f, .14f), g.range(-.05f, .09f)}; } for (int k = 0; k < 4; k++) m.cyl(t[size_t(k)], t[size_t(k) + 1], r * (1 - k * .16f), r * (1 - (k + 1) * .16f), l ? 4 : 7, M_BARK_SMOOTH, k == 0 || k == 3); m.tint = {}; lod(P, l, m); for (auto& x : P.lod[l].v) { x.ex[0] = 128; x.ex[1] = 255; x.u = x.v = 0; } } w.addProto(std::move(P)); }
'''+s[j:]
i=s.index('    auto it = S.find("rp_rip"); if (it == S.end()) return;'); j=s.index('void riversidePlant(World& w) {')
s=s[:i]+'''    auto it = S.find("rp_rip"); if (it == S.end()) return; Rng g(611); int id[9]; for (int k = 0; k < 9; k++) id[k] = w.proto("rp_block" + std::to_string(k)); auto& s = it->second; double carry = 0, scrub = 0, drift = 0;
    for (size_t k = 0; k + 2 < s.i.size(); k += 3) { vec3 a = s.v[s.i[k]], b = s.v[s.i[k + 1]], c = s.v[s.i[k + 2]]; float A = length(cross(b - a, c - a)) * .5f; auto rnd = [&]() { float u = g.f(), v = g.f(); if (u + v > 1) { u = 1 - u; v = 1 - v; } return a + (b - a) * u + (c - a) * v; };
        carry += A * 1.9f; int n = int(carry); carry -= n; for (int i = 0; i < n; i++) { vec3 p = rnd(); if (p.z < -.3f) continue; float t = g.f(); float sc = t < .62f ? g.range(.34f, .62f) : t < .92f ? g.range(.62f, .95f) : g.range(.95f, 1.25f); float wet = 1 - ss(.6f, 1.05f, p.z); int cc = 168 + g.i(80); float br = g.f() < .3f ? .93f : 1; Tint tt{u8(cc * mixf(1, .42f, wet)), u8(cc * br * mixf(1, .46f, wet)), u8(cc * br * .97f * mixf(1, .38f, wet))}; w.put(id[g.i(9)], {p.x, p.y, p.z + sc * g.range(-.08f, .26f)}, g.f() * 6.283f, 0, 0, tt, sc, g.f()); }
        vec3 q = rnd(); if (q.z > 1.05f) { scrub += A * .07f * (ss(.45f, .7f, fbm2(q.x * .06f, q.y * .06f + 9, 2)) * 2.2f + .1f); drift += A * .012f; for (; scrub >= 1; scrub--) { vec3 p = rnd(); bool br = g.f() < .3f; w.put("rp_shrub" + std::to_string(g.i(3)), p, g.f() * 6.283f, 0, 0, br ? Tint{236, 168, 108} : Tint{206, 196, 188}, g.range(.55f, 1.0f), g.f()); } for (; drift >= 1; drift--) w.put("rp_drift" + std::to_string(g.i(2)), rnd() + vec3{0, 0, .35f}, g.f() * 6.283f, 0, 0, {}, g.range(.5f, 1.0f), g.f()); } }
}
'''+s[j:]
sub('const Tint T{232, 226, 214}, RF{60, 58, 56};','const Tint T{246, 243, 234}, RF{40, 37, 35};')
sub('m.tint = {52, 50, 49}; m.box({-X, -Y, z0}','m.tint = {36, 34, 33}; m.box({-X, -Y, z0}')
open(A,'w').write(s)
