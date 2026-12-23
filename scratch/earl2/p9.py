def ed(p,L):
    s=open(p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:80]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('tools/campus_layout.py',[
 ('add("lawn", "upper", curved([(-86.9, 15.9), (-43.5, 15.9),','add("lawn", "upper", curved([(-86.9, 14.45), (-43.5, 14.45),'),
 ('add("concrete", "upper", R(-100, 14.6, -43.9, 16.6));','add("concrete", "upper", R(-63.0, 14.6, -43.9, 16.6));'),
 ('bed(-84, 5.4, -57.3, 14.6, m="leafbed")','bed(-84, 5.4, -57.3, 14.4, m="leafbed"); add("concrete", "upper", unary_union([R(-86.2, 11.3, -61.0, 13.0), R(-63.0, 11.3, -61.0, 14.8)]))      # the walk runs behind the hedge, the lawn reaches up to it (drone2 300, April 2026)'),
 ('hedge([[-85.4, 13.9], [-62.4, 13.9]], 1.0, .95)','hedge([[-85.4, 13.9], [-63.6, 13.9]], 1.05, 1.0)'),
 ('(-72.3, 13.0, 14, "Crabapple|h6.6','(-72.3, 10.7, 14, "Crabapple|h6.1'),
 ('(-92.8, 26.6, 14, "Old Japanese Maple|h8.6")','(-92.0, 25.6, 14, "Old Japanese Maple|h8.2")'),
 ('(-71.25, -42.7), ','(-71.9, -42.7), '),('(-98.4, 16.3),','(-98.4, 16.3), (-88.75, 23.4),')])
ed('src/b_earl.cpp',[('.96f, {128, 176, 170}, 0, false}, {"earl_s11e", .56f, 1.41f, 1, 1, 1, .96f, {128, 176, 170}','.96f, {92, 146, 142}, 0, false}, {"earl_s11e", .56f, 1.41f, 1, 1, 1, .96f, {92, 146, 142}'),
 ('ROOF{124, 154, 146}','ROOF{100, 124, 117}'),('{1.f, .94f, .86f}, 220, 6)','{1.f, .94f, .86f}, 110, 6)')])
ed('src/b_lewisohn.cpp',[('{-104.26f, q.y, 45.36f}, M_GRANITE, {226, 220, 208}','{-104.26f, q.y, 45.24f}, M_GRANITE, {190, 185, 174}')])
ed('src/area_earlcourt.cpp',[('10.9f + q.range(-.35f, .35f)','9.95f + q.range(-.35f, .35f)'),('{176, 156, 146}, 1.5f + .12f * k','{112, 104, 102}, 1.25f + .1f * k'),('4.4f, {168, 176, 160}','3.9f, {126, 134, 124}'),
 ('void planting(World& w) {\n','''// The clipped yews before the west door and beside the steps from Broadway spend the winter under sacking: one lumpy bolster along each run, following the slope (drone2 202, tour 2264)
void sacking(World& w) {
    struct Run { vec2 a, e; float hw, h; }; int id = 0; const Run R[] = {{{-103.85f, 3.0f}, {-103.85f, 10.0f}, .74f, 1.16f}, {{-103.85f, 12.0f}, {-103.85f, 17.2f}, .74f, 1.16f}, {{-103.85f, -1.6f}, {-103.85f, -9.8f}, .74f, 1.16f}, {{-115.6f, 3.2f}, {-104.6f, 3.2f}, .57f, 1.06f}, {{-115.6f, -1.8f}, {-104.6f, -1.8f}, .57f, 1.06f}};
    for (const Run& r : R) {
        const vec2 d = r.e - r.a, u = normalize(d), s{-u.y, u.x}; const float L = length(d), ph = id * 2.1f; const vec2 c = (r.a + r.e) * .5f; const vec3 o{c.x, c.y, w.groundZ(c.x, c.y)};
        Proto P; P.name = "earl_sack" + std::to_string(id++); P.nlod = 2; P.dist[0] = 30; P.dist[1] = 1e9f; P.radius = L * .5f + 1.5f; P.day = true;
        for (int l = 0; l < 2; l++) { MeshBuilder m; const int U = std::max(4, int(L * (l ? 2.5f : 9.f))), V = l ? 6 : 14; const float gz0 = o.z;
            auto at = [&](float x, float t) { const float end = std::pow(std::max(0.f, 1 - std::pow(std::fabs(2 * x / L - 1), 14.f)), .4f), a = PI * t, lump = (1 + .055f * std::sin(x * 3.3f + ph) + .05f * std::sin(x * 7.9f + 1 + ph) + .02f * std::sin(x * 17 + 2)) * (.55f + .45f * end), side = std::fabs(std::cos(a)); const float W = r.hw * lump, H = r.h * lump, v = -W * std::copysign(std::pow(side, .72f), std::cos(a)); const vec2 p = r.a + u * x; return vec3{p.x + s.x * v - o.x, p.y + s.y * v - o.y, w.groundZ(p.x, p.y) - gz0 - .06f + H * std::pow(std::max(0.f, std::sin(a)), .62f)}; };
            const uint32_t b0 = uint32_t(m.v.size()); for (int j = 0; j <= V; j++) for (int i = 0; i <= U; i++) { const float x = clampf(L * i / U, .01f, L - .01f), t = float(j) / V, e = .02f; vec3 n = cross(at(std::min(L, x + e), t) - at(std::max(0.f, x - e), t), at(x, std::min(1.f, t + e)) - at(x, std::max(0.f, t - e))); n = length(n) > 1e-8f ? normalize(n) : vec3{0, 0, 1}; const float up = std::sin(PI * t), k = mixf(.62f, 1.f, smoothstep(0, .75f, up)) * (1 - .09f * std::sin(x * 14 + 2 * std::sin(x * 5)) * (1 - up)); m.tint = {uint8_t(228 * k), uint8_t(184 * k), uint8_t(136 * k)}; m.vert(at(x, t), n, x, t * 2.4f, M_BURLAP); }
            for (int j = 0; j < V; j++) for (int i = 0; i < U; i++) { const uint32_t a = b0 + uint32_t(j * (U + 1) + i), c2 = a + uint32_t(U) + 1; for (uint32_t q : {a, a + 1, c2 + 1, a, c2 + 1, c2}) m.i.push_back(q); } P.lod[l] = m; }
        const std::string n = P.name; w.addProto(std::move(P)); w.put(n, o);
    }
}
void planting(World& w) {
    sacking(w);
''')])
