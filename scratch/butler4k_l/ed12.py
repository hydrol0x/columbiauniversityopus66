p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# A attic reveal
R('ZE - .1f, 66.10f, v, L, TA, 0, .20f, 4)','ZE - .1f, 66.10f, v, L, TA, 0, .27f, 4)')
# B letters clear of the soot plane also at 150 m
R('YF + .026f, 61.15f}, PI)','YF + .036f, 61.15f}, PI)'); R('XE + .026f','XE + .036f'); R('XW - .026f','XW - .036f'); R('YF + .028f, 61.','YF + .038f, 61.',3)
# C panels
R('fp(g, X(k), .001f, 50.525f), PI)','fp(g, X(k), -.008f, 50.525f), PI)')
# D sill
R('q.m.box({a, -.15f, 51.02f}, {b, .32f, 51.15f}, L, 8); q.m.box({a, -.10f, 50.96f}, {b, .02f, 51.02f}, L, 8); q.m.tint = {104, 92, 84}; q.m.box({a, -.012f, 50.90f}, {b, .02f, 50.96f}, L, 8); q.m.tint = T; }','q.m.tint = {222, 222, 208}; q.m.box({a, -.15f, 50.985f}, {b, .32f, 51.15f}, L, 8); q.m.tint = {104, 92, 84}; q.m.box({a, -.030f, 50.925f}, {b, .02f, 50.985f}, L, 8); q.m.tint = T; q.m.box({a, -.018f, 50.88f}, {b, .02f, 50.925f}, L, 8);\n          q.m.frame({g.o.x, g.o.y, 0}, g.yaw); if (std::abs(k) > 1) { grime(w, g, a, b, 50.115f, 50.885f, -.002f, 40, 6, T, [&](float u, float z) { const float t = clampf((50.885f - z) / .77f, 0, 1), c = nz1(u * 3.1f + k * 7.f, 41), e = clampf((std::fabs(u - x) - .75f) / .4f, 0, 1), q = clampf((1.25f * c * c + .55f * nz1(u * 11 + k * 3.f, 42) - .35f) * (1 - .55f * t) + .45f * e * nz2(u * 2.2f, z * 3, 43), 0, 1); return vec3{1 - .34f * q, 1 - .39f * q, 1 - .36f * q}; }); } }')
# E second joint
R('{s ? (k == -7 ? 2 * XP : X(k) + 1.40f) : X(k) - .47f, .0f, 50.078f}, M_CONCRETE, 8); }','{s ? (k == -7 ? 2 * XP : X(k) + 1.40f) : X(k) - .47f, .0f, 50.078f}, M_CONCRETE, 8), q.m.box({s ? X(k) + .47f : k == 7 ? 0 : X(k) - 1.40f, -.004f, 49.985f}, {s ? (k == -7 ? 2 * XP : X(k) + 1.40f) : X(k) - .47f, .0f, 49.996f}, M_CONCRETE, 8); }')
# F algae
R('g *= .35f + .65f * nz1(x * .42f, 21); return vec3{1 - .36f * g, 1 - .32f * g, 1 - .37f * g}; });','g *= .45f + .55f * nz1(x * .42f, 21); const float r = clampf(1.7f * nz1(x * 6.3f, 22) - .9f, 0, 1) * (1 - .8f * t) * .35f; return vec3{(1 - .47f * g) * (1 - .30f * r), (1 - .35f * g) * (1 - .34f * r), (1 - .46f * g) * (1 - .36f * r)}; });')
# H streaks
R('(1 - .46f * q - g)','(1 - .26f * q - g)')
# J dark hung windows
R('q.hall = shade ? 41 : 0; q.fc','q.hall = shade ? 41 : dark ? 61 : 0; q.fc'); R('q.hall = shade ? 61 : 0; q.fc','q.hall = shade || dark ? 61 : 0; q.fc')
R('window(w, "butler_pair", {0}, .30f, true, 1, 1, .10f)','window(w, "butler_pair", {0}, .30f, true, 1, 1, .10f); window(w, "butler_pair_d", {0}, .30f, true, 1, 1, .10f, .03f, true)')
R('70.58f, "butler_pair"}); lo.push_back({X(k), .68f, 67.05f, 68.48f, "butler_pair"})','70.58f, k > 5 || k == -3 ? "butler_pair" : "butler_pair_d"}); lo.push_back({X(k), .68f, 67.05f, 68.48f, k > 5 || k == 4 || k == -2 ? "butler_pair" : "butler_pair_d"})')
R('70.60f, "butler_pair"}); b.push_back({x, .65f, 68.0f, 68.85f, "butler_pair"})','70.60f, k % 4 ? "butler_pair_d" : "butler_pair"}); b.push_back({x, .65f, 68.0f, 68.85f, k % 3 ? "butler_pair_d" : "butler_pair"})')
R('70.55f, "butler_pair"}); strip(w, q','70.55f, k % 4 ? "butler_pair_d" : "butler_pair"}); strip(w, q')
# I plant
R('DUCT{40, 42, 48}','DUCT{32, 30, 32}')
for a,b in (('{170, 188, 190}, .5f','{136, 151, 154}, .5f'),('{182, 196, 200});\n','{146, 158, 162});\n'),('{184, 198, 202})','{146, 158, 163})'),('{186, 200, 204})','{148, 160, 165})'),('{196, 198, 200}); ribbed(w, -5.2f','{176, 178, 180}); ribbed(w, -5.2f')): R(a,b)
open(p,'w').write(s)
p='src/area_lettering.cpp'; s=open(p).read()
R('''inscribe(w, ("butler_p" + std::to_string(k)).c_str(), {{P[k][0], .150f, 0, .050f, fit(P[k][0])}, {P[k][1], .150f, 0, -.200f, fit(P[k][1])}}, grime(butler, .92f)); }''','''signProto(w, "butler_p" + std::to_string(k), {20, 110}, [=](MeshBuilder& b, int l) { for (int r = 0; r < 2; r++) type(b, {{0, -.0025f, r ? -.196f : .040f}}, P[k][r], style(T_ROMAN, .124f, butler, M_LIMESTONE, INCISED, l, fit(P[k][r]))); }); }''')
open(p,'w').write(s)
p='tools/blender/b_butler_carved.py'; s=open(p).read(); a=s.index('    rs = (9, 5)[l]; t = np.linspace(0, 1, rs)\n'); print(s[a:s.index('    for s in (-1, 1):',a)])
