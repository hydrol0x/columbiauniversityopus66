p='tools/blender/b_butler_carved.py'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# grille
R('GW, GH, D = 2.36, 8.0, (50, 56, 54)','GW, GH, D = 2.36, 8.19, (50, 56, 54)')
i=s.index('    for z in (1.51, 3.18, 4.85, 6.52): bx(-x1'); j=s.index('    b.mat(mat("VERDIGRIS", (84, 112, 104)))',i)
s=s[:i]+'''    Z = [.045, .7775, 1.51, 2.345, 3.18, 4.015, 4.85, 5.685, 6.52, 7.355, GH - .045]      # two rows of stars between the transoms of the window, which stand behind the lattice
    for z in Z[2:-1:2]: bx(-x1, x1, .035, .11, z - .055, z + .055, "blr")
    for z in Z[1:-1]:
        if l < 2: bx(-x1, x1, -.035, .02, z - .017, z + .017, "blr")
        else: b.ngon([(-x1, -.03, z - .02), (x1, -.03, z - .02), (x1, -.03, z + .02), (-x1, -.03, z + .02)])
    if l < 2:
        for c in (-.780, 0, .780):
            for z0, z1 in zip(Z, Z[1:]):
                zc = (z0 + z1) / 2; hx, hz = .352, (z1 - z0) / 2 - .015
                for dx, dz in ((hx, 0), (0, hz), (hx, hz), (-hx, hz)): bar((c - dx, zc - dz), (c + dx, zc + dz), .018 if l == 0 else .022, -.030 + .001 * (dx == 0), .0)
                boss(b, c, -.028, zc, [(.060, 0), (.060, .012), (.045, .020), (.040, .034), (.016, .042), (.001, .043)] if l == 0 else [(.060, .012), (.001, .03)], 8 if l == 0 else 6)
'''+s[j:]
R('b.mat(mat("VERDIGRIS", (84, 112, 104)))','b.mat(mat("VERDIGRIS", (92, 108, 104)))')
R('p, q = A(p, float), A(q, float); d = unit(q - p); n = V(-d[1], d[0]) * w / 2; f = [(k[0], y0, k[1]) for k in (p - n, q - n, q + n, p + n)]','p, q = A(p, float), A(q, float); d = unit(q - p); n = V(-d[1], d[0]) * w / 2; f = [(k[0], y0, k[1]) for k in (p - n, q - n, q + n, p + n)]')
# palmette: lobes squeezed to .48 m and drawn up to .85 m, like a cockle
R('rows.append([P - q * e, P - q * e * .62 + V(0, -.026 * u - .006, 0), P + V(0, -.034 * u - .008, 0), P + q * e * .62 + V(0, -.026 * u - .006, 0), P + q * e])','cc = lambda P: V(P[0] * .84, P[1] - .05 * (1 - (P[0] / .5) ** 2), .16 + (P[2] - .16) * 1.24); rows.append([cc(k) for k in (P - q * e, P - q * e * .62 + V(0, -.026 * u - .006, 0), P + V(0, -.034 * u - .008, 0), P + q * e * .62 + V(0, -.026 * u - .006, 0), P + q * e)])')
# swag: the rings are turned pieces placed by the building; flat ribbon ends with three folds
i=s.index('        G.apply((s * W - .12, -.05, .32)'); j=s.index('        G.tube([(s * (W - .02), -.024, .335)',i)
s=s[:i]+'''        def ribbon(P): x = W - s * P[0]; z = P[2]; g = np.min([np.abs(z - (k + .20 * x)) for k in (.115, .185, .255)], 0); return np.maximum(np.maximum(.012 - x, x - (.135 + .10 * np.clip(.16 - z, 0, 1) - .06 * np.clip(z - .25, 0, 1))), np.maximum(np.maximum(.045 - z, z - .325), -P[1] - .020 + .012 * np.clip(1 - g / .009, 0, 1)))
        G.apply((s * W - (.26 if s > 0 else 0), -.04, .02), (s * W + (.26 if s < 0 else 0), .02, .36), .004, ribbon)
'''+s[j:]
R('G.tube([(s * (W - .012), -.022, .045), (s * (W - .09), -.024, .022)','G.tube([(s * (W - .012), -.022, .050), (s * (W - .09), -.024, .026)')
R('swag([4200, 1100, 220])','swag([6000, 1500, 260])')
# seal: a wreath of short rays instead of two locks
R('        G.tube([(s * .03, y0, fz + .42 * k), (s * .11 * k, y0 - .015, fz + .46 * k), (s * .17 * k, y0, fz + .40 * k)], [.018, .022, .006], .006, sp=4, flat=((0, 1, 0), g))\n','        for q in (12, 42, 72): c, n = math.cos(math.radians(q)), math.sin(math.radians(q)); G.tube([(s * .062 * k * c, y0 + .008, fz + (.33 + .072 * n) * k), (s * .125 * k * c, y0 + .010, fz + (.33 + .135 * n) * k)], [.010, .004], .002, sp=2, flat=((0, 1, 0), g))\n')
# lantern: two stays from the crown, one straight back from the foot of the cage
i=s.index('    for s in (-1, 1):\n        for x, za, zw, r in ((.80'); j=s.index('    return b.obj("lantern", 32)',i)
s=s[:i]+'''    for p, e in ((V(-.30, Y + .12, z1 + .19), V(-.80, -.03, z1 + .33)), (V(.30, Y + .12, z1 + .19), V(.80, -.03, z1 + .33)), (V(0, Y + .30, 1.63), V(0, -.03, 1.63))):      # stays to the wall, ball at the end
        b.tube([p, lerp(p, e, .5), e], [.013, .017, .013], 5 if l == 0 else 3, False)
        if l < 2: b.ball(e, .045, 8, 5); b.ball(lerp(p, e, .5), .026, 6, 4)
'''+s[j:]
R('S = (246, 241, 234); b = new("LIMESTONE", S); D = mat("LIMESTONE", (214, 204, 194))','S = (255, 251, 244); b = new("LIMESTONE", S); D = mat("LIMESTONE", (234, 226, 217))')
R('b.mat(mat("PAINT", (206, 158, 88)))','b.mat(mat("PAINT", (172, 132, 84)))')
R('(.09, 1), (.13, .20), (.50, .28), (.90, .80), (1, .35)','(.09, 1), (.14, .42), (.50, .46), (.90, .84), (1, .45)'); R('(.12, .25), (1, .8)','(.12, .45), (1, .85)')
open(p,'w').write(s)

p='src/b_butler.cpp'; s=open(p).read()
R('1.19f, 4.01f, {}, 1, (7 - k + .5f) / 16.f)','1.19f, 4.095f, {}, 1, (7 - k + .5f) / 16.f)'); R('fp(g, X(k), .28f, 55.16f)','fp(g, X(k), .30f, 55.245f)')
R('up.push_back({X(k), 1.19f, 51.15f, 59.17f, nullptr});','else lo.push_back({X(k), .90f, 49.10f, 50.52f, nullptr}); up.push_back({X(k), 1.19f, 51.15f, 59.34f, nullptr});')
R('q.m.tint = {104, 88, 82}; q.m.box({xd - XP, y1 - .012f, 59.19f}','q.m.tint = {66, 56, 53}; q.m.box({xd - XP, y1 - .012f, 59.36f}')
R('Fr q(w, f, {148, 121, 112});','Fr q(w, f, {236, 190, 174});')
R('text3d(w, pn + std::to_string(n++), fp(g, X(k), .003f, 50.525f), PI, {132, 122, 112});','text3d(w, pn + std::to_string(n++), fp(g, X(k), .003f, 50.525f), PI, {158, 148, 137});')
R('ZL + .262f, ZL + .895f, -.132f, 300, 5, T,','ZL + .262f, ZL + .895f, -.152f, 420, 6, T,')
R('BED{158, 146, 133}, BEDD{112, 102, 92}','BED{214, 200, 186}, BEDD{92, 83, 75}')
R('w.put("butler_swag", fp(f, xd + s * (6.86f + 1.2115f * k), 0, 46.56f), PI, 0, 0, TL); }','w.put("butler_swag", fp(f, xd + s * (6.86f + 1.2115f * k), 0, 46.56f), PI, 0, 0, TL); for (int k = 0; k < 18; k++) w.put("butler_ring", fp(f, xd + s * (6.86f + 1.2115f * (k - .5f)), .002f, 46.995f), PI, 0, 0, TL); }')
# rings of the swags
R('void leaves(World& w, const Path& p,','''void ringKit(World& w) {      // the plain double ring from which the swags hang, .19 m
    if (w.proto("butler_ring") >= 0) return; Proto P; P.name = "butler_ring"; P.nlod = 2; P.dist[0] = 20; P.dist[1] = 60; P.radius = .2f; P.shadow = false;
    for (int l = 0; l < 2; l++) { MeshBuilder m; const int n = l ? 12 : 28; const std::vector<vec2> pr = l ? std::vector<vec2>{{.098f, 0}, {.094f, .026f}, {.060f, .008f}, {.045f, .020f}, {0, .022f}} : std::vector<vec2>{{.099f, 0}, {.099f, .012f}, {.094f, .025f}, {.084f, .029f}, {.074f, .022f}, {.069f, .009f}, {.052f, .008f}, {.048f, .020f}, {.040f, .024f}, {0, .024f}};
        for (size_t k = 0; k + 1 < pr.size(); k++) for (int i = 0; i < n; i++) { auto at = [&](size_t q, int j) { const float t = 2 * PI * j / n; return vec3{pr[q].x * std::sin(t), -pr[q].y, pr[q].x * std::cos(t)}; }; m.quad(at(k, i + 1), at(k, i), at(k + 1, i), at(k + 1, i + 1), L); } for (auto& v : m.v) { v.u = v.v = 0; v.ex[0] = 128; v.ex[1] = 255; v.ex[3] = 2; } P.lod[l].v = m.v; P.lod[l].i = m.i; } w.addProto(std::move(P));
}
void leaves(World& w, const Path& p,''')
R('leafKit(w); bossKit(w);','leafKit(w); bossKit(w); ringKit(w);')
# column: soot at the neck and behind the volutes
R('(z < 10.62f ? 1.f : 0.f) * (v.p.y < .2f ? 1.f : .3f); const float g = z < .6f ? .10f : 0; for (int i = 0; i < 3; i++) v.c[i] = uint8_t(v.c[i] * (1 - .34f * q - g)','(z < 10.52f ? 1.f : 0.f) * (v.p.y < .2f ? 1.f : .5f); const float g = z < .6f ? .08f : z > 10.52f ? .34f * clampf((v.p.y + .50f) / .25f, 0, 1) : .22f * clampf((v.p.y - .1f) / .3f, 0, 1); for (int i = 0; i < 3; i++) v.c[i] = uint8_t(v.c[i] * (1 - .46f * q - g)')
# frieze: ragged soot under the cornice
R('const float t = clampf((61.575f - z) / .375f, 0, 1), q = std::pow(1 - t, 1.3f) * (.52f + .22f * nz1(u * 1.3f + n0, 9));','const float t = clampf((61.575f - z) / .375f, 0, 1), r = clampf(.30f + .75f * nz1(u * .55f + n0, 9) + .45f * (nz1(u * 2.3f + n0, 10) - .5f), .15f, 1), q = std::pow(clampf(1 - t / (.45f + .75f * r), 0, 1), .8f) * (.36f + .34f * r);')
R('std::max(2, int(f.len / .6f)), 3, T, [&](float u, float z)','std::max(2, int(f.len / .35f)), 5, T, [&](float u, float z)')
# floodlight on the great cornice, right of the middle window (drones and 1748 s)
s=s.replace('// ---- set-back upper block:','''// ---- set-back upper block:''')
R('leaves(w, {plan, true}, ZK + .485f, .905f, {200, 190, 178}, .5f); soots(w);','leaves(w, {plan, true}, ZK + .485f, .905f, {200, 190, 178}, .5f); soots(w); { MeshBuilder& m = w.st; const float z = CTOP(.85f); m.frame({-1.15f, -209.16f, z}, 0); m.tint = {70, 70, 74}; m.cyl({0, 0, -.02f}, {0, 0, .13f}, .022f, .022f, 8, M_IRON); m.box({-.09f, -.05f, 0}, {.09f, .05f, .012f}, M_IRON); m.box({-.15f, -.02f, .12f}, {.15f, .02f, .14f}, M_IRON); m.tint = {150, 150, 148}; m.box({-.20f, -.085f, .14f}, {.20f, .085f, .40f}, M_PAINT); m.tint = {74, 74, 78}; m.box({-.215f, .085f, .125f}, {.215f, .10f, .415f}, M_IRON); m.frame({0, 0, 0}); m.tint = {}; }')
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
R('if (vE.w > .7) { alb *= .12;','if (vE.w > .7) { alb *= .07;')
R(': vec3(.56, .50, .50); return c * lum','  : vec3(.64, .47, .38); return c * lum'.replace('  :',':'))
R('+ glow * tint * (','+ glow * (kind == 0 ? on * 1.6 : 1.) * tint * (')
open(p,'w').write(s)
