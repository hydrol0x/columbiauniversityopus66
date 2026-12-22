import re
p='src/b_pulitzer.cpp'; s=open(p).read()
def sub1(a,b,all=False):
    global s
    assert s.count(a)>=1,a[:120]; s=s.replace(a,b) if all else s.replace(a,b,1)
# corners where two channelled faces meet: grooves run into each other
sub1('PE{fp(S, xb, yp, 0), S.yaw + PI / 2, -yp}, PW{fp(S, xa, 0, 0), S.yaw - PI / 2, -yp};','PE{fp(S, xb, yp, 0), S.yaw + PI / 2, -yp + VJ.dep}, PW{fp(S, xa, VJ.dep, 0), S.yaw - PI / 2, -yp + VJ.dep};')
sub1('return std::vector<float>{e ? t : 1.62f - t}; }; };','return std::vector<float>{e ? t : 1.62f + VJ.dep - t}; }; };')
sub1('Face Wl = sub(S, 0, PXA, 0, 0), Er = sub(S, PXB, L, 0, 0);','const float dg = VJ.dep; Face Wl = sub(S, 0, PXA + dg, 0, 0), Er = sub(S, PXB - dg, L, 0, 0);')
sub1('r.push_back(cs[k + 8] - PXB); }','r.push_back(cs[k + 8] - PXB + VJ.dep); }')
sub1('smoothBand(w, Er, 0, L - PXB - CP - .06f, true, 2); smoothBand(w, Er, L - PXB - CP - .06f, L - PXB + .012f, false, 3);','smoothBand(w, Er, 0, L - PXB + dg - CP - .06f, true, 2); smoothBand(w, Er, L - PXB + dg - CP - .06f, L - PXB + dg + .012f, false, 3);')
s=s.replace('45.835f','45.83f')
# joints less black
# colours meant as seen on the picture
sub1('using Fn = std::function<void(MeshBuilder&)>;','using Fn = std::function<void(MeshBuilder&)>;\nTint seen(int r, int g, int b) { auto f = [](int c) { return uint8_t(clampf(std::pow(c / 255.f, 2.2f) * 1.7f * 255, 1, 255)); }; return {f(r), f(g), f(b)}; }      // tint of plain paint or print that comes out in this colour under the overcast sky of the film')
sub1('DOOR{158, 104, 72}, STEELB{84, 100, 118}','DOOR{215, 128, 78}, STEELB{16, 26, 40}')
sub1('const Tint D2{128, 80, 54}, D3{176, 120, 84};','const Tint D2{178, 100, 60}, D3{236, 148, 94};')
sub1('{62, 76, 94}, M_PAINT);','{9, 14, 24}, M_PAINT);')
# notices
i=s.index('if (k) { const float z0 = ZF + 1.86f'); j=s.index('// case: a broad fascia',i); blk=s[i:j]
blk=re.sub(r'(note\([^;]*?), \{(\d+), (\d+), (\d+)\}',r'\1, seen(\2, \3, \4)',blk); blk=blk.replace('b.tint = {176, 206, 176}','b.tint = seen(170, 200, 170)'); s=s[:i]+blk+s[j:]
# lamp
sub1('for (float x : {24.35f, 28.99f, 33.61f, 38.25f}) w.put("pz_lamp", fp(S, x, yp, 43.18f), S.yaw);','for (float x : {24.42f, 28.75f, 33.82f, 38.17f}) w.put("pz_lamp", fp(S, x, yp, 43.47f), S.yaw, 0, 0, {}, .87f);')
sub1('m.tint = {118, 132, 138}; m.lathe({{r0','m.tint = {70, 88, 98}; m.lathe({{r0'); sub1('m.tint = {186, 196, 196}; if (l < 2)','m.tint = {112, 134, 140}; if (l < 2)'); sub1('r0 = .178f, r1 = .262f','r0 = .168f, r1 = .246f')
s=s.replace('at(a, -.022f, mixf(z0, z1, .12f)), at(a, .022f, mixf(z0, z1, .12f)), at(b, .022f, mixf(z0, z1, .72f)), at(b, -.022f, mixf(z0, z1, .72f))','at(a, -.016f, mixf(z0, z1, .12f)), at(a, .016f, mixf(z0, z1, .12f)), at(b, .016f, mixf(z0, z1, .72f)), at(b, -.016f, mixf(z0, z1, .72f))')
# gate backing inside the reveal
i=s.index('void gate(MeshBuilder& m, int l) {'); j=s.index('const float APW = 1.26f',i); g=s[i:j].replace('.34f - e','.21f - e').replace('.34f, 0}, {a, .34f, 0}, {a, .34f, H}, {-a, .34f, H}','.21f, 0}, {a, .21f, 0}, {a, .21f, H}, {-a, .21f, H}'); g=re.sub(r'(lit\([^;]*?), \{(\d+), (\d+), (\d+)\}\)',r'\1, seen(\2, \3, \4))',g).replace('m.tint = {52, 34, 22}; m.quad','m.tint = seen(52, 36, 26); m.quad'); s=s[:i]+g+s[j:]
# pinkish stone
sub1('PINK{{240, 226, 214}, M_LIMESTONE, .15f, .045f};','PINK{{253, 224, 213}, M_LIMESTONE, .10f, .035f}, PALEP{{253, 242, 234}, M_LIMESTONE, .07f, .02f};')
sub1('int seed, float lmin = 1.10f) {\n    Skin s = PINK;','int seed, float lmin = 1.10f, const Skin& skin = PINK) {\n    Skin s = skin;')
sub1('std::vector<float>(EBED, EBED + 12), {}, 0, 41, .62f);','std::vector<float>(EBED, EBED + 12), {}, 0, 41, .62f, PALEP);'); sub1('std::vector<float>(EBED, EBED + 12), eh, .30f, 42);','std::vector<float>(EBED, EBED + 12), eh, .30f, 42, 1.1f, PALEP);')
sub1('    ashlar::wall(w, f, c, op, rev, FINE, s, ashlar::RUN, ashlar::RUN);\n}','    ashlar::wall(w, f, c, op, rev, FINE, s, ashlar::RUN, ashlar::RUN); MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.quad({0, .55f, bed[0]}, {f.len, .55f, bed[0]}, {f.len, .55f, bed.back()}, {0, .55f, bed.back()}, M_DARK); b.frame({0, 0, 0});\n}')
sub1('const float zc = (NBED[6] + NBED[10]) / 2; for (size_t q = 0;','MeshBuilder& b = w.st; b.frame({f.o.x, f.o.y, 0}, f.yaw); b.tint = LS; b.quad({0, 0, 45.86f}, {f.len, 0, 45.86f}, {f.len, 0, ZA}, {0, 0, ZA}, LIM); b.tint = {}; b.frame({0, 0, 0}); const float zc = (NBED[6] + NBED[10]) / 2; for (size_t q = 0;')
# windows: coats of old glass
sub1('pane(0, std::max(0.f, ze), 0, 17); pane(std::max(0.f, ze), h, 0, 14); pane(-h, std::min(0.f, ze), y1, 17); pane(std::min(0.f, ze), 0, y1, 14);','pane(0, std::max(0.f, ze), 0, 18); pane(std::max(0.f, ze), h, 0, 19); pane(-h, std::min(0.f, ze), y1, 18); pane(std::min(0.f, ze), 0, y1, 19);')
sub1('14 a drawn blind in the colour given to put(), 17 a dark room','14 a drawn blind in the colour given to put(), 17 a dark room, 18 and 19 the same behind old greenish panes')
sub1('q & 1 ? Tint{104, 132, 128} : Tint{116, 140, 134}','q & 1 ? Tint{70, 104, 98} : Tint{82, 112, 104}')
# pedestal
i=s.index('void pedestal(MeshBuilder& m, int l) {'); j=s.index('void jeffersonBlock(World& w) {',i); g=s[i:j]
g=g.replace('const float A = .44f;','const float A = .495f;')
g=g.replace('{.040f, 1.118f, WARMS}, {.056f, 1.128f, ST}, {.066f, 1.136f, ST}, {.066f, 1.146f, ST}','{.030f, 1.118f, WARMS}, {.040f, 1.128f, ST}, {.047f, 1.136f, ST}, {.047f, 1.146f, ST}')
g=g.replace('{.026f, 1.268f, WARMS}, {.054f, 1.284f, WARMS}, {.092f, 1.294f, {92, 82, 70}}, {.150f, 1.297f, {104, 94, 80}}, {.182f, 1.300f, ST}, {.190f, 1.306f, ST}, {.190f, 1.336f, MOSS}, {.186f, 1.346f, MOSS}, {.176f, 1.352f, PALE}','{.020f, 1.268f, WARMS}, {.040f, 1.284f, WARMS}, {.064f, 1.294f, {150, 136, 120}}, {.098f, 1.297f, {160, 146, 128}}, {.116f, 1.300f, ST}, {.122f, 1.306f, ST}, {.122f, 1.336f, MOSS}, {.119f, 1.346f, MOSS}, {.111f, 1.352f, PALE}')
g=g.replace('p.push_back({.045f + .131f * (1 - std::sin(t))','p.push_back({-.030f + .141f * (1 - std::sin(t))').replace('p.push_back({.045f, 1.50f, PALE}); p.push_back({-.40f, 1.502f, PALE});','p.push_back({-.030f, 1.50f, PALE}); p.push_back({-.45f, 1.502f, PALE});')
g=g.replace('DRK{120, 108, 94}','DRK{186, 170, 150}')
g=g.replace('{-a, y, h[k + 1]}, LIM); } }\n','''{-a, y, h[k + 1]}, LIM); }
        if ((e & 1) && l < 2) { const float cz = (z0 + z1) / 2, W = a - .03f, H = (z1 - z0) / 2 - q.i - .03f; m.tint = PALE; for (int u = 0; u < 2; u++) { float k = 1 - .13f * u, t = .017f, f = 1 + t / std::min(W, H); vec2 c[4] = {{W * k, 0}, {0, H * k}, {-W * k, 0}, {0, -H * k}}; for (int v = 0; v < 4; v++) { vec2 g0 = c[v], g1 = c[(v + 1) & 3]; vec3 i0{g0.x, y - .009f, cz + g0.y}, i1{g1.x, y - .009f, cz + g1.y}, o0{g0.x * f, y, cz + g0.y * f}, o1{g1.x * f, y, cz + g1.y * f}, n0{g0.x / f, y, cz + g0.y / f}, n1{g1.x / f, y, cz + g1.y / f}; m.quad(o0, o1, i1, i0, LIM); m.quad(i0, i1, n1, n0, LIM); } } } }      // a lozenge in low relief on the two sides
''')
s=s[:i]+g+s[j:]
sub1('M.i = keep; MeshBuilder m; pedestal(m, l);','M.i = keep; std::vector<char> seenV(M.v.size(), 0); for (uint32_t k : keep) if (!seenV[k]) { seenV[k] = 1; vec3& q = M.v[k].p; if (q.z < 1.3f) q.y -= .495f - .031f + .004f - .437f; } MeshBuilder m; pedestal(m, l);')
open(p,'w').write(s)
p='tools/blender/letters.py'; t=open(p).read()
for a in ('.142, 1.05, .002, "PAINT"','.165, 1.05, .002, "PAINT"','1, 1.05, .002, "PAINT"'): t=t.replace(a,a.replace('PAINT','LIMESTONE'))
open(p,'w').write(t)
p='src/ashlar.h'; t=open(p).read(); t=t.replace('v.ex[2] = 70;','v.ex[2] = 120;').replace('* .62f','* .74f'); open(p,'w').write(t)
p='shaders/facade.glsl'; t=open(p).read()
a='if (coat == 14) c = vIC.rgb * vIC.rgb * INTERIOR * .75; else if (coat == 17) c = interiorRoom(clamp(p, vec2(.02), size - .02), size, d, seed, 0.);'
assert a in t
t=t.replace(a,'if (coat == 14 || coat == 19) c = vIC.rgb * vIC.rgb * INTERIOR * .75; else if (coat == 17 || coat == 18) c = interiorRoom(clamp(p, vec2(.02), size - .02), size, d, seed, 0.);')
a='    if (coat > 13 && coat < 20) alb = vec3(.030, .055, .066);'
assert a in t
t=t.replace(a,'    if (coat > 13 && coat < 20) alb = coat > 17 ? vec3(.066, .096, .100) : vec3(.030, .055, .066);      // 18 and 19: a dark room, a drawn blind behind old greenish panes (Pulitzer)')
open(p,'w').write(t)
