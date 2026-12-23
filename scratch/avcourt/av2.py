p='src/b_avery.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('COUNT %d: %s'%(c,a[:130]))
    s=s.replace(a,b)
# arches: smooth steps
R('{1.955f, -.018f}, {1.808f, -.018f}, {1.804f, .008f}, {1.790f, .008f}, {1.775f, -.008f}, {1.745f, -.024f}, {1.700f, -.034f}, {1.625f, -.034f}, {1.578f, -.022f}, {1.556f, .0f}, {1.548f, .034f}, {1.520f, .04f}, {1.515f, .085f}, {1.370f, .085f}, {1.366f, .106f}, {1.350f, .106f}, {1.335f, .092f}, {1.300f, .078f}, {1.235f, .078f}, {1.200f, .092f}, {1.186f, .118f}','{1.955f, -.012f}, {1.808f, -.012f}, {1.800f, -.002f}, {1.782f, -.012f}, {1.745f, -.028f}, {1.700f, -.036f}, {1.625f, -.034f}, {1.578f, -.020f}, {1.552f, .004f}, {1.535f, .045f}, {1.515f, .075f}, {1.370f, .085f}, {1.345f, .090f}, {1.320f, .078f}, {1.290f, .072f}, {1.245f, .074f}, {1.212f, .086f}, {1.190f, .112f}')
R('{1.604f, .014f}, {1.590f, .014f}, {1.588f, .004f}','{1.600f, .006f}, {1.592f, .003f}')
R('m.tint = {196, 190, 166}; const float zc = .50f','m.tint = {126, 126, 112}; const float zc = .50f')
# quoins: deep V joints, stained by side
R('const float e = l == 0 ? .012f : 0, g = .030f;','const float e = l == 0 ? .024f : 0, g = .036f;'); R('const float d = .045f; auto rust','const float d = .055f; auto rust'); R('m.tint = {176, 164, 150}; Q(a, b, -d + .022f','m.tint = {132, 122, 110}; Q(a, b, -d + .034f'); R('const float jz = .014f','const float jz = .010f')
R('    MeshBuilder& b = w.st; const bool lng = s == 1 || s == 3, W = s == 3, E = s == 1;','    const float soot[4] = {1.f, .95f, .78f, .82f}; const Tint T = mas::shade(::T, soot[s]), TP = mas::shade(::TP, soot[s]);      // the shaded sides are greyer (360 and 748 s)\n    MeshBuilder& b = w.st; const bool lng = s == 1 || s == 3, W = s == 3, E = s == 1;')
s=s.replace('mas::shade(::T, soot[s]), TP = mas::shade(::TP, soot[s])','mas::shade(STONE, soot[s]), TP = mas::shade(FOOT, soot[s])')
R('const Tint T{218, 209, 193}, TP{214, 206, 191}, TW','const Tint STONE{218, 209, 193}, FOOT{214, 206, 191}, T = STONE, TP = FOOT, TW')
# lintels with a sunk field and black runs
R('bx(w, f, {x - .655f, -.02f, 51.03f}, {x + .655f, .40f, 51.52f}, L, T);','bx(w, f, {x - .655f, -.01f, 51.03f}, {x + .655f, .40f, 51.52f}, L, mas::shade(T, .96f)); bx(w, f, {x - .655f, -.035f, 51.03f}, {x + .655f, -.01f, 51.085f}, L, T); bx(w, f, {x - .655f, -.035f, 51.465f}, {x + .655f, -.01f, 51.52f}, L, T); for (float e : {-.655f, .60f}) bx(w, f, {x + e, -.035f, 51.085f}, {x + e + .055f, -.01f, 51.465f}, L, T, 8 | 16 | 32); on(w, f, mas::shade(T, .55f)); for (int k = 0; k < 9; k++) { const float h = hashf(k, s * 7 + int(q)), u = x - .52f + .115f * (k + h), l = .10f + .22f * hashf(k, 5); b.quad({u - .012f, -.0115f, 51.46f - l}, {u + .012f, -.0115f, 51.46f - l}, {u + .030f, -.0115f, 51.465f}, {u - .030f, -.0115f, 51.465f}, L); } off(w);')
# columns: greyer stain
R('ck::blend({255, 252, 246}, {196, 176, 138}, k); t = ck::blend(t, {128, 116, 98}, cap ? .4f * r : .55f * clampf(r * u * 1.6f - .55f, 0, 1));','ck::blend({250, 250, 248}, {190, 178, 150}, k); t = ck::blend(t, {126, 118, 104}, cap ? .5f * r : .65f * clampf(r * u * 1.7f - .5f, 0, 1));')
R('.8f * std::exp(-(a - .9f)','.7f * std::exp(-(a - .9f)')
# spandrels dirtier, mullion pale with rust below; sashes as pale as the frames
R('ck::blend(ck::blend({222, 204, 188}, {206, 160, 130}, r), {158, 100, 68}, low * (.35f + n)) : ck::blend(ck::blend({222, 216, 198}, {206, 194, 158}, n), {132, 108, 84}, r * r * .75f)','ck::blend(ck::blend({212, 204, 198}, {204, 168, 144}, r * n), {158, 100, 68}, low * clampf(2.4f * n - .5f, 0, 1)) : ck::blend(ck::blend({216, 208, 188}, {196, 182, 146}, n), {120, 96, 74}, clampf(r * 1.1f, 0, 1) * (.4f + .6f * n))')
R('BAR{150, 156, 156}','BAR{196, 200, 204}')
R('static const char A[] = "00000000011112223364", B[] = "00001122333344449667"; const char* t = court ? B : A;','static const char A[] = "00000000000011223362", B[] = "00001122333344449364"; const char* t = court ? B : A;')
R('state(h, E, false)','state(porch(k) ? -1 : h, E, false)')
# second cornice
R('ck::blend(ck::blend({255, 250, 240}, {222, 196, 142}, 1.5f * ck::cloud(q * .55f, 3, 7) - .2f), {150, 138, 118}, 1.4f * ck::cloud(q * .9f, 9, 8) - .55f)','ck::blend(ck::blend({255, 252, 246}, {240, 222, 182}, 1.5f * ck::cloud(q * .55f, 3, 7) - .2f), {196, 184, 162}, 1.4f * ck::cloud(q * .9f, 9, 8) - .55f)')
R('b.tint = {132, 120, 106}; b.sweep(P.p, true, {{.03f, 0}, {.05f, 0}, {.055f, .015f}, {.10f, .025f}, {.20f, .045f}, {.24f, .055f}, {.46f, .06f}}, 59.87f, L);','b.tint = {206, 192, 172}; b.sweep(P.p, true, {{.03f, 0}, {.05f, 0}, {.055f, .015f}, {.10f, .025f}, {.20f, .045f}, {.24f, .055f}, {.46f, .06f}}, 59.87f, L);')
R('b.tint = {104, 100, 98}; b.sweep(P.p, true, {{.48f, 0}, {.52f, .03f}, {.545f, .08f}, {.545f, .11f}, {.30f, .17f}, {0, .21f}}, 60.07f, M_SASH); b.tint = {}; }','b.tint = {126, 118, 110}; b.sweep(P.p, true, {{.48f, 0}, {.52f, .03f}, {.545f, .08f}, {.545f, .10f}}, 60.07f, L); b.tint = {164, 156, 144}; mas::stones(b, P.p, true, {{.545f, 60.17f}, {.52f, 60.18f}, {.30f, 60.24f}, {0, 60.28f}}, L, 1.4f, .6f, 14); b.tint = {}; }')
# main soffit, portico cornice
R('ZE, L, {124, 112, 102});','ZE, L, {204, 190, 174});'); R('b.tint = {150, 136, 124}; for (int i = 0; i < n; i++)','b.tint = {186, 172, 156}; for (int i = 0; i < n; i++)')
R('b.tint = {112, 96, 82}; b.sweep(q.p, false, {{0, 1.16f}','b.tint = {188, 170, 148}; b.sweep(q.p, false, {{0, 1.16f}'); R('b.tint = {158, 144, 126}; b.sweep(q.p, false, {{.72f, 1.42f}, {.72f, 1.58f}}, ZT, L); b.tint = {104, 95, 88};','b.tint = {176, 162, 144}; b.sweep(q.p, false, {{.72f, 1.42f}, {.72f, 1.58f}}, ZT, L); b.tint = {128, 118, 107};'); R('b.tint = {78, 74, 72};','b.tint = {92, 88, 84};')
R('w.put(ck::stone(w, "av_medal", .6f, .5f), fp(f, m + s * PX1, yo - .001f, ZT + .88f), f.yaw, 0, 0, mas::shade(T, .92f), .74f);','{ const Tint c = mas::shade(T, .92f); const std::string nm = ck::stone(w, "av_medal", .6f, .5f); w.put(nm, fp(f, m + s * PX1, yo - .001f, ZT + .88f), f.yaw, 0, 0, c, .74f); w.put(nm, fp(f, m + s * (XE + .001f), yo + .50f, ZT + .88f), f.yaw + s * PI / 2, 0, 0, c, .74f); w.put(nm, fp(f, m + s * (XE + .001f), -.62f, ZT + .88f), f.yaw + s * PI / 2, 0, 0, c, .74f); }')
# lunettes, memorials, door
R('k < 0 ? Tint{112, 118, 122} : Tint{240, 212, 150}','k < 0 ? Tint{112, 118, 122} : Tint{232, 216, 170}'); R('k < 0 ? .012f : .13f, false','k < 0 ? .012f : .10f, false'); R('c = z0 + k * .118f;','c = z0 + k * .150f;'); R('for (int k = -9; k < 18; k++)','for (int k = -7; k < 14; k++)')
R('Tint{236, 200, 158} : Tint{226, 206, 158}','Tint{244, 214, 176} : Tint{232, 218, 168}'); R('e = (k ? .22f : .17f) * (.55f + 1.3f * u)','e = std::min(.95f, (k ? .62f : .50f) * (.55f + 1.0f * u))')
R('k > 0 ? Tint{70, 74, 70} : Tint{170, 172, 96}','k > 0 ? Tint{150, 164, 170} : Tint{196, 194, 118}'); R('g.glow(v1, k > 0 ? .004f : .030f, false);','g.glow(v1, k > 0 ? .022f : .050f, false);')
s=s.replace('b.tint = {92, 44, 40};','b.tint = {70, 32, 34};').replace('b.tint = {104, 48, 42};','b.tint = {78, 34, 36};')
R('light(w, fp(f, m, -.6f, 49.6f), WARM, 500, 6);','light(w, fp(f, m, -.6f, 49.6f), WARM, 260, 5);')
R('{   Room r{w, w.st, {}}; r.day = .04f; r.k = .85f;','{   Room r{w, w.st, {}}; r.day = .04f; r.k = 1; const size_t vl = b.v.size();')
R('        for (float y : {1.2f, 2.5f}) { size_t v0 = b.v.size();','        for (size_t i = vl; i < b.v.size(); i++) b.v[i].ex[0] = uint8_t(std::min(255.f, b.v[i].ex[0] * 1.9f));\n        for (int j = 0; j < 8; j++) for (int i = 0; i < 4; i++) { const float x0 = m - .98f + .245f * i, z0 = 47.0f + .42f * j; size_t v0 = b.v.size(); b.tint = {214, 220, 168}; b.quad({x0, 1.05f, z0}, {x0 + .245f, 1.05f, z0}, {x0 + .245f, 1.05f, z0 + .42f}, {x0, 1.05f, z0 + .42f}, M_SASH); b.tint = {}; r.glow(v0, .1f, false); for (size_t v = v0; v < b.v.size(); v++) { const vec2 d{b.v[v].p.x - 0, b.v[v].p.z - 49.05f}; const vec3 lp = fp(f, m - .12f, 1.05f, 49.05f), dd = b.v[v].p - lp; (void)d; b.v[v].ex[0] = uint8_t(255 * std::sqrt(.20f + .50f * std::exp(-dot(dd, dd) / .22f))); } }      // the pale inner wall behind the left leaf with its bracket lamp\n        for (float q : {-.12f, .24f}) { size_t v0 = b.v.size(); b.tint = {255, 246, 214}; b.sphere({m + q, q < 0 ? .98f : 1.6f, q < 0 ? 49.0f : 48.75f}, {.06f, .06f, .08f}, 8, M_SASH); b.tint = {}; r.glow(v0, .85f, true); }\n        for (float y : {1.2f, 2.5f}) { size_t v0 = b.v.size();')
R('pane(w, f, m, .275f, .86f, ZD + .3f, 49.76f, false, {220, 220, 220});','pane(w, f, m, .275f, .86f, ZD + .3f, 49.76f, false, {220, 220, 220}); bx(w, f, {m + .20f, .262f, 48.05f}, {m + .46f, .272f, 48.40f}, M_PAINT, {58, 150, 116}); bx(w, f, {m + .24f, .258f, 48.09f}, {m + .40f, .263f, 48.24f}, M_PAINT, {196, 150, 96}); bx(w, f, {m + .50f, .262f, 48.16f}, {m + .64f, .272f, 48.40f}, M_PAINT, {206, 206, 200});')
# granite steps: dark with a pale nosing
R('GR0{150, 152, 160}','GR0{150, 152, 158}, GR1{84, 88, 96}')
R('{m + wd, y + .36f, ZD - rs * k}, M_GRANITE, GR0, 8 | 16);','{m + wd, y + .36f, ZD - rs * k}, M_GRANITE, GR1, 8 | 16);')
R('ZD - rs * k}, M_GRANITE, {176, 178, 186}, 8);','ZD - rs * k}, M_GRANITE, {196, 198, 204}, 8);')
# roof
R('b.tint = {104, 106, 104}; for (int k = 0; k < 4; k++) { const float y0 = Y0','b.tint = {62, 64, 62}; for (int k = 0; k < 4; k++) { const float y0 = Y0')
R('ck::blend({160, 154, 160}, {188, 184, 188}, hashf(j, i + ny))','ck::blend({104, 100, 103}, {128, 124, 126}, hashf(j, i + ny))'); R('Tint{244, 232, 204}','Tint{196, 188, 158}')
R('b.tint = {232, 234, 232}; slab(1.75f','b.tint = {196, 200, 198}; slab(1.75f'); R('M_PAINT, {232, 233, 233}, 16);','M_PAINT, {206, 208, 210}, 16);')
R('Tint{196, 150, 116} : Tint{190, 112, 80}','Tint{180, 130, 100} : Tint{170, 86, 60}')
# floodlight
R('b.frame({X1 + .34f, 61.02f, 60.42f}, PI / 2 + .35f); b.tint = {96, 100, 106}; b.box({-.13f, -.08f, .0f}, {.13f, .12f, .30f}, M_PAINT); b.tint = {214, 218, 224}; b.box({-.105f, -.09f, .03f}, {.105f, -.075f, .27f}, M_PAINT, 8); b.tint = {60, 62, 66}; b.box({-.02f, .02f, -.16f}, {.02f, .06f, .02f}, M_PAINT);','b.frame({X1 + .30f, 60.82f, 60.36f}, PI / 2 - .55f); { auto V = [&](float x, float y, float z) { return vec3{x, y * .94f - z * .34f, z * .94f + y * .34f}; }; auto bk = [&](vec3 a, vec3 c, Tint t) { const uint32_t v = uint32_t(b.v.size()); b.tint = t; b.box(a, c, M_PAINT); for (uint32_t i = v; i < b.v.size(); i++) { vec3 p = b.v[i].p; (void)p; } }; (void)V; bk({-.20f, -.10f, .0f}, {.20f, .14f, .36f}, {74, 78, 84}); bk({-.17f, -.112f, .03f}, {.17f, -.10f, .33f}, {150, 156, 162}); bk({-.07f, -.118f, .07f}, {.07f, -.112f, .19f}, {250, 250, 246}); bk({-.02f, .02f, -.14f}, {.02f, .06f, .02f}, {60, 62, 66}); }')
open(p,'w').write(s)
