p='src/court_kit.h'; s=open(p).read()
a='inline Tint blend(Tint a, Tint c, float k)'
assert s.count(a)==1
if 'cloud(' in s: a='@@'
s=s.replace(a,'''inline float cloud(float x, float z, int seed) { const int i = int(std::floor(x)), j = int(std::floor(z)); float u = x - i, v = z - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); auto h = [&](int a, int b) { return hashf(a * 57 + seed * 131, b); }; return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v; }      // smooth noise, 0 to 1
'''+a)
open(p,'w').write(s)
p='src/b_schermerhorn.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if n and c!=n: raise SystemExit('COUNT %d: %s'%(c,a[:110]))
    s=s.replace(a,b)
R('card(.31f, .50f, .61f, .87f, {40, 78, 168}, 0); card(.325f, .53f, .595f, .84f, {62, 168, 76}, .001f); card(.37f, .56f, .50f, .70f, {214, 104, 62}, .002f); card(.47f, .54f, .56f, .62f, {236, 214, 190}, .003f);','card(.31f, .50f, .61f, .87f, {40, 78, 168}, 0); card(.325f, .53f, .595f, .84f, {62, 168, 76}, .004f); card(.37f, .56f, .50f, .70f, {214, 104, 62}, .008f); card(.47f, .54f, .56f, .62f, {236, 214, 190}, .012f);')
R('bx(w, f, {.24f, y - .013f, .355f}, {.56f, y - .009f, .372f}','bx(w, f, {.24f, y - .016f, .355f}, {.56f, y - .009f, .372f}')
R('{ dial(w, g, zc, hole); ','{ dial(w, g, zc, hole); on(w, g, ST); ')
R('return ck::blend({255, 250, 240}, {214, 190, 156}, (p.z - .9f) / 2.8f);','return ck::blend({255, 251, 243}, {226, 208, 182}, (p.z - 1.2f) / 2.6f);')
R('return ck::blend({255, 252, 246}, {226, 206, 178}, (p.z - 2.f) / 1.8f);','return ck::blend({255, 253, 248}, {240, 230, 212}, (p.z - 2.f) / 1.8f);')
R('ck::stone(w, n, .55f, .55f) : n == "sch_brk"','ck::stone(w, n, .75f, .34f) : n == "sch_brk"')
R('Tint{84, 77, 74} : z < -.16f ? Tint{204, 214, 198} : Tint{148, 192, 168}','Tint{100, 92, 90} : z < -.16f ? Tint{200, 214, 200} : Tint{170, 212, 188}')
R('''const float h = hashf(seed, int(x * 100)), g = hashf(seed + 3, int(x * 100)), hw = .06f + .22f * h * h; streak(b, x + hw, hw, CR - .40f, CR - .172f, -.753f, face, ck::blend({92, 124, 108}, {150, 172, 152}, g)); x += 2 * hw + .05f + .75f * g * g; }''','''const float h = hashf(seed, int(x * 100)), g = hashf(seed + 3, int(x * 100)), hw = .10f + .34f * h * h; streak(b, x + hw, hw, CR - .40f, CR - .172f, -.753f, face, ck::blend({70, 104, 88}, {150, 186, 162}, g)); x += 2 * hw + .02f + .40f * g * g; }''')
# rake: last pieces down to the level cresting
R('if (x > X(0) - .25f) break; w.put(e < 0 ? "sch_crestU" : "sch_crestD", fp(g, e * x, -.92f, ZF + A + .03f - s * x), f.yaw); }','const float sc = x > X(0) - .25f ? .80f : 1.f; if (sc < 1) x = k * px + .54f; w.put(e < 0 ? "sch_crestU" : "sch_crestD", fp(g, e * x, -.92f, ZF + A + .03f - s * x), f.yaw, 0, 0, CREST, sc); if (sc < 1) { w.put(pal(w, "h96_acro"), fp(g, e * 7.95f, -1.02f, ZF + CR + .10f), f.yaw + (e < 0 ? -PI / 2 : 0), 0, 0, CREST, .72f); break; } }')
R('f.yaw, 0, 0, {}, .9f); ','f.yaw, 0, 0, CREST, .9f); ',0)
R('std::atan2(d.y, d.x), 0, 0, {}, 1, .1f * float(i % 7));','std::atan2(d.y, d.x), 0, 0, CREST, 1, .1f * float(i % 7));')
R('ZF + CR + .05f}, std::atan2(d.y, d.x)); }','ZF + CR + .05f}, std::atan2(d.y, d.x), 0, 0, CREST, .92f); }')
R('SOOT{104, 97, 92};','CREST{222, 255, 236};')
# wreath with leaves
R('h = .5f + .5f * std::sin(43 * a + 4.2f * t) * std::sin(29 * a - 5.5f * t + 1.7f), g = .8f * h + .2f * hashf(i, j + 40),','h = std::fabs(std::sin(21 * a + 2.6f * t) * std::sin(21 * a - 2.6f * t + .4f)), g = clampf(.62f * h + .60f * hashf(i / 2, j / 2 + 40) - .08f, 0, 1),')
R('const int nu = 168, nv = 9;','const int nu = 216, nv = 9;')
R('q = rr * (.90f + .22f * g);','q = rr * (.84f + .34f * g);')
R('(.115f + .075f * g) * std::sin(t)','(.095f + .115f * g) * std::sin(t)')
R('ck::blend({128, 120, 112}, ST, .12f + 1.25f * D[I(i, j)])','ck::blend({112, 106, 100}, {232, 224, 212}, .05f + 1.9f * D[I(i, j)])')
R('y = -.050f; brick(w, f, q.x - hw','y = -.075f; brick(w, f, q.x - hw'); R('hw - m, 0}}, .050f); on(w, f, BK);','hw - m, 0}}, .075f); on(w, f, BK);')
# stains of the case
a=s.index('        auto run2 = [&]'); b=s.index('        for (int e = -1; e <= 1; e += 2) { const float a = DW, y1')
s=s[:a]+'''        auto run2 = [&](float x, float z, int k) { const float side = x > 0 ? 1.f : .6f, n = ck::cloud(x * 13, z * .55f, k), m = ck::cloud(x * 5 + 9, z * .9f, k + 3), u = clampf((z - FLOOR) / 4.4f, 0, 1), a = clampf(side * (n * .75f + m * .45f - .62f + .30f * u) * 1.9f, 0, 1); return ck::blend(ck::blend(OLD, {186, 160, 118}, m * u), {78, 72, 70}, a * .8f); };
'''+s[b:]
R('ck::blend(OLD, {88, 80, 76}, .45f + .45f * std::sin(x * 9 + 1.5f * std::sin(x * 23)))','ck::blend(OLD, {88, 80, 76}, 1.5f * ck::cloud(x * 2.6f, z * 3, 21) - .25f)')
R('ck::blend(OLD, {80, 74, 70}, .55f + .4f * std::sin(x * 7 + 2 + 1.5f * std::sin(x * 19)))','ck::blend(OLD, {80, 74, 70}, 1.5f * ck::cloud(x * 2.2f + 5, z * 3, 22) - .1f)')
R('for (int k = 0; k < 26; k++) { const float h = hashf(k, e + 90), x = -2.45f + 4.9f * (k + h) / 26; if (hashf(k + 9, e) < (e == 2 ? .72f : .35f)) continue; streak(b, x, .06f + .16f * h,','for (int k = 0; k < 17; k++) { const float h = hashf(k, e + 90), x = -2.35f + 4.7f * (k + h) / 17; if (hashf(k + 9, e) < (e == 2 ? .72f : .30f)) continue; streak(b, x, .12f + .30f * h,')
# tablet: dark head of the frame
R('const vec2 S[4] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}; for (int i = 0; i < 4; i++) { vec2 s = S[i],','const vec2 S[4] = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}}; for (int i = 0; i < 4; i++) { b.tint = i == 2 ? k > 3 ? Tint{134, 118, 102} : Tint{178, 158, 130} : Tint{214, 196, 168}; vec2 s = S[i],')

# interior as bright as in the walk-through (808, 814)
R('float e = amb * .7f; for','float e = amb; for'); R('e += .095f * std::max','e += .15f * std::max')
R('{{255, 252, 214}, {246, 244, 200}, {206, 210, 178}, {158, 170, 156}, {124, 138, 132}, {100, 114, 112}}','{{255, 250, 208}, {248, 242, 190}, {212, 208, 164}, {168, 168, 142}, {132, 134, 118}, {106, 108, 98}}')
R('b.tint = {126, 116, 110}; const int nd = 34;','b.tint = {176, 164, 154}; const int nd = 34;')
R('b.tint = z < -.90f ? ST : aged(z);','b.tint = z < -.90f ? ST : z < -.41f ? Tint{150, 140, 134} : aged(z);')
R('const std::vector<vec2> q2{{x0, .02f}, {x0, -1.27f}, {x1, -1.27f}, {x1, .02f}}; b.box(','const std::vector<vec2> q2{{x0, .02f}, {x0, -1.27f}, {x1, -1.27f}, {x1, .02f}}; b.tint = {200, 190, 176}; b.box(')
R('{0, -.86f}, {.035f, -.86f}' ,'',0)
open(p,'w').write(s)
