def rep(t,a,b,n=1):
    assert t.count(a)>=1,(t.count(a),a[:90]); return t.replace(a,b) if n==0 else t.replace(a,b,n)
# the invented second wall before the south transept
p='src/area_chapelcourt_grounds.cpp'; t=open(p).read()
a=t.index("m.tint = {222, 210, 192}; m.box({80.6f, -14.05f, z - .3f}"); e=t.index("\n",a); t=t[:a].rstrip()+t[e:]; t=rep(t,"{ MeshBuilder& m = w.st; const float z = 45.9f; m.frame({0, 0, 0});\n","{ MeshBuilder& m = w.st; m.frame({0, 0, 0});\n"); open(p,'w').write(t)
p='src/stpauls.h'; t=open(p).read()
t=rep(t,"STC{114, 108, 98}","STC{156, 147, 134}"); t=rep(t,"BK{152, 141, 142}","BK{170, 160, 162}"); t=rep(t,"BKU{170, 160, 156}","BKU{182, 172, 168}"); t=rep(t,"BLK{90, 80, 82}","BLK{112, 96, 98}"); open(p,'w').write(t)
p='src/b_stpauls_porch.cpp'; t=open(p).read()
t=rep(t,"z, z + h, y - .004f, dark(k + int(z * 31))); }","z, z + h, y - .004f, mas::vary({134, 114, 118}, uint32_t((k + int(z * 31)) * 37 + 11), .20f)); }")
t=rep(t,"const Tint T{120, 118, 118};","const Tint T{66, 64, 66};")
t=rep(t,"g.box(m - .006f, m + .006f, zf + .03f, 50.1f, .0f, {12, 8, 8}, M_DARK","g.box(m - .003f, m + .003f, zf + .03f, 50.1f, .0f, {30, 22, 22}, M_WOOD")
open(p,'w').write(t)
p='src/b_stpauls.cpp'; t=open(p).read()
t=rep(t,'D - .055f, zs - .51f, {186, 175, 165}, .58f)','D - .055f, zs - .72f, {186, 175, 165}, .84f)')
# imposts of the arches in the apse: a moulded cap over a block with a drilled rosette
a=t.index("W.box(c - .175f, c + .175f, 52.88f, zs, .07f, ST);"); e=t.index("W.box(x - .15f, x + .15f, 54.18f",a)
t=t[:a]+"W.box(c - .150f, c + .150f, 52.62f, 52.90f, .070f, ST); W.box(c - .158f, c + .158f, 52.88f, 52.93f, .085f, ST); W.box(c - .185f, c + .185f, 52.93f, 53.00f, .115f, ST); W.box(c - .20f, c + .20f, 53.00f, zs, .135f, ST); W.disc(c, 52.755f, .045f, -.073f, {146, 132, 122}, L, 12); W.disc(c, 52.755f, .018f, -.075f, {60, 54, 50}, L, 8); } W.ring(x, zs, 1.265f, 1.325f, -.125f, .02f, ST, L, S); W.ring(x, zs, 1.05f, 1.085f, -.075f, .02f, ST, L, S); W.box(x - .13f, x + .13f, 53.97f, 54.02f, .16f, ST); "+t[e:]
# caps of the piers between them
o="A.slab(x0 - .05f, x1 + .05f, 54.20f, ZB + .05f, .17f);"; t=rep(t,o,"A.slab(x0 - .015f, x1 + .015f, 54.28f, 54.34f, .135f); A.slab(x0 - .03f, x1 + .03f, 54.34f, 54.40f, .15f); A.slab(x0 - .05f, x1 + .05f, 54.40f, 54.45f, .17f); A.slab(x0 - .065f, x1 + .065f, 54.45f, ZB + .05f, .19f);")
# the glass
a=t.index("          { Rng g(71 + k); const int NX = 13"); e=t.index("            for (float z : {50.72f, 51.95f, 53.20f})",a); e2=t.index("\n",e)
glass='''          { Rng g(71 + k * 5); const float yg = .40f, zt = zs + r1, hz = zt - zg; W.quad(x - r1, x + r1, zg, zs, {16, 16, 20}, M_PAINT, yg + .004f); W.disc(x, zs, r1, yg + .004f, {16, 16, 20}, M_PAINT, 16, 0, PI);
            const std::vector<vec2> head = [&] { std::vector<vec2> q{{-r1, 0}, {r1, 0}}; for (int i = 0; i <= 16; i++) q.push_back({r1 * std::cos(PI * i / 16), zs - zg + r1 * std::sin(PI * i / 16)}); return q; }();
            // scenes in blue, violet and olive under small columns, an inscribed foot; the panes are the cells round scattered points, with lead between them
            auto scene = [&](float u, float v, float f) -> Tint { if (k & 1) u = -u; if (v < .11f) return std::fabs(u) < .38f && v > .02f ? Tint{66, 80, 92} : Tint{34, 40, 84}; if (v < .20f) return f < .6f ? Tint{74, 70, 98} : f < .9f ? Tint{88, 82, 110} : Tint{78, 108, 124};
                if (v < .505f) { const float s = (v - .2f) / .3f; if (u < -.52f) return f < .6f ? Tint{46, 64, 98} : Tint{52, 78, 116}; if (u < -.08f) return std::fabs(u + .30f) < .10f && s < .65f && s > .3f ? Tint{36, 36, 48} : s > .32f ? (f < .6f ? Tint{92, 106, 58} : Tint{74, 90, 66}) : f < .7f ? Tint{88, 94, 114} : Tint{62, 74, 104}; if (s > .8f && u > .4f && u < .75f) return Tint{58, 90, 78}; return u < .62f ? (f < .6f ? Tint{80, 66, 90} : f < .85f ? Tint{66, 58, 80} : Tint{100, 92, 116}) : f < .5f ? Tint{50, 48, 66} : Tint{70, 64, 90}; }
                if (v < .83f) { const float s = (v - .505f) / .325f, c = -.18f + (s - .5f) * -.25f; if (s < .3f && u < -.42f) return f < .7f ? Tint{50, 82, 122} : Tint{56, 74, 88}; if (std::fabs(u - .52f) < .09f) return f < .7f ? Tint{88, 92, 112} : Tint{104, 108, 122}; if (std::fabs(u - c) < (s > .8f ? .14f : .34f)) return s > .62f ? (f < .6f ? Tint{62, 76, 62} : Tint{76, 76, 72}) : f < .55f ? Tint{74, 66, 68} : f < .8f ? Tint{84, 80, 70} : Tint{94, 80, 98}; if (s < .38f && u > .1f && u < .45f) return Tint{86, 76, 108}; return u < -.7f && f > .6f ? Tint{58, 108, 142} : f < .55f ? Tint{42, 56, 116} : Tint{50, 60, 104}; }
                const float c = std::fabs(std::fmod(u * 1.75f + 5.5f, 1.f) - .5f); return v > .93f ? (f < .6f ? Tint{66, 64, 84} : Tint{86, 82, 100}) : c < .16f ? Tint{88, 88, 108} : u < -.6f ? Tint{58, 100, 132} : Tint{40, 46, 94}; };
            std::vector<vec2> at; const int NX = 8, NZ = 24; for (int j = 0; j < NZ; j++) for (int i = 0; i < NX; i++) at.push_back({r1 * (2 * (i + .5f + g.range(-.44f, .44f)) / NX - 1), hz * (j + .5f + g.range(-.44f, .44f)) / NZ});
            for (size_t i = 0; i < at.size(); i++) { std::vector<vec2> c = head; const vec2 p = at[i]; const float f = g.f(), l = g.range(.84f, 1.18f); auto cut = [&](vec2 n, float d) { std::vector<vec2> o; for (size_t q = 0; q < c.size(); q++) { const vec2 A = c[q], C = c[(q + 1) % c.size()]; const float a = dot(A, n) - d, e = dot(C, n) - d; if (a <= 0) o.push_back(A); if (a * e < 0) o.push_back(A + (C - A) * (a / (a - e))); } c = o; };
                for (size_t q = 0; q < at.size() && c.size() > 2; q++) if (q != i) { const vec2 d = at[q] - p; const float n = length(d); if (n > .9f || n < 1e-4f) continue; const vec2 e = d * (1 / n); cut(e, dot((p + at[q]) * .5f, e) - .0035f); } if (c.size() < 3) continue;
                const Tint q = scene(p.x / r1, p.y / hz, f); b.tint = {uint8_t(q.r * l), uint8_t(q.g * l), uint8_t(q.b * l)}; std::vector<vec3> v; for (vec2 z : c) v.push_back({x + z.x, yg, zg + z.y}); b.poly(v, M_CARPAINT); }
            for (float z : {50.76f, 52.0f, 53.28f}) W.box(x - r1, x + r1, z, z + .050f, -yg + .045f, LEAD, M_IRON, yg); W.box(x - r1, x + r1, 50.39f, 50.405f, -yg + .012f, {104, 100, 108}, M_PAINT, yg); }'''
t=t[:a]+glass+t[e2:]
# attic: sunk frames round the discs, blocks at the feet of the piers, their small stone caps, teeth round the discs
a=t.index("for (int k = -5; k <= 5; k++) { float x = k * P; A.ledge(x - .24f, x + .24f, 57.2f"); e=t.index("\n",a)
t=t[:a]+'''for (int k = -5; k <= 5; k++) { float x = k * P; A.ledge(x - .20f, x + .20f, 57.2f, 59.72f, Y, .07f, BK, B); A.ledge(x - .25f, x + .25f, 57.2f, 57.90f, Y, .15f, ST, L); A.ledge(x - .235f, x + .235f, 59.47f, 59.60f, Y, .115f, ST, L); }
      for (int k = -5; k < 5; k++) { const float x = (k + .5f) * P; b.tint = BK; surround(b, x - .37f, x + .37f, 57.86f, 59.18f, {{0, 0}, {0, .032f}, {.105f, .032f}, {.105f, 0}}, B, true, [&](float X, float z, float p) { return vec3{X, Y - p, z}; }); W.disc(x, 58.46f, .265f, Y - .03f, {214, 200, 194}, L, 20); W.ring(x, 58.46f, .245f, .265f, Y - .045f, Y, ST, L, 20, 0, 2 * PI); b.tint = MORT; W.ring(x, 58.46f, .265f, .335f, Y - .010f, Y, {176, 164, 154}, L, 26, 0, 2 * PI); brickRing(b, x, 58.46f, .268f, .335f, 0, 2 * PI, 26, Y - .016f, [](int k) { return mas::vary(RED, uint32_t(k * 61 + 3), .12f); }, .012f); }'''+t[e:]
# pipes in the angles between the choir and the apse, with their copper collars at the cornice
o="washed(b, v00); lift(b, v00);\n}"; t=rep(t,o,'''for (int s = -1; s <= 1; s += 2) { const float y = s < 0 ? arc[0].y : arc.back().y; downpipe(w, 102.76f, y + s * .04f, 45.5f, 56.35f, {.7071f, s * .7071f}); b.frame({102.76f + .064f, y + s * .104f, 0}, std::atan2(.7071f, -s * .7071f)); b.tint = {118, 138, 122}; b.box({-.11f, -.10f, 56.30f}, {.11f, .09f, 57.62f}, M_FABRIC); b.box({-.085f, -.085f, 54.52f}, {.085f, .09f, 55.10f}, M_FABRIC); b.tint = {70, 34, 42}; b.box({-.055f, .0f, 57.6f}, {.055f, .12f, 59.62f}, M_PAINT); b.frame({0, 0, 0}); b.tint = {}; }
    washed(b, v00); lift(b, v00);\n}''')
t=rep(t,"b.tint = {52, 26, 29}; b.box({-.055f","b.tint = {70, 34, 42}; b.box({-.055f")
open(p,'w').write(t)
