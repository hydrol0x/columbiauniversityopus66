import re
f='src/area_lowplaza.cpp'; s=open(f).read(); T=open('/tmp/claude-0/s/948675706019/scratchpad/plaza/theirs_lowplaza.cpp').read()
def rep(a,b,n=1):
    global s
    assert a in s,a[:90]; s=s.replace(a,b,n)
rep('const vec3 O{east ? 41.10f : -41.58f, STY, 0};','const vec3 O{east ? 41.0f : -41.25f, east ? -71.275f : -71.175f, 0};')
i=s.index('F(); const int N = 19;'); j=s.index('railProtos(w);',i)
s=s[:i]+'F(); const int N = 22; const float z0 = w.groundZ(O.x + (east ? -.6f : .6f), O.y), z1 = w.groundZ(O.x + (east ? 11.2f : -11.2f), O.y), r = (z1 - z0) / N, t = 9.85f / N, W0 = 2.525f, XW = east ? 8.50f : 8.75f; '+s[j:]
i=s.index('    for (int k = 0; k < N; k++) { const float x = k * t, z = z0'); j=s.index('        // rail: a deep moulded top'); 
s=s[:i]+'    for (int s = -1; s <= 1; s += 2) {                                    // the flight itself is laid by stonework.cpp\n'+s[j:]
rep('yr = s * (W0 - .17f)','yr = s * (W0 - .13f)')
i=s.index('    b.tint = mul(WT, .32f); b.quad({N * t + .56f'); j=s.index('    b.tint = {}; b.frame({0, 0, 0});\n}',i); s=s[:i]+s[j:]
rep('const float STY = -71.30f;                                               // axis of the two flights; lengths, places and heights from 3000 returns of the 2017 lidar\n','const float STY = -71.25f;                                               // axis of the two flights\n')
rep('x1 = 9.48f, x3 = 7.58f, xk = 9.31f, zb = z1 + .905f, ze = z1 + .31f','x1 = 21 * t + .16f, x3 = x1 - 1.90f, xk = x1 - .17f, zb = z1 + .905f, ze = tread(x3) + .91f')
rep('{9.80f, yb, zb - .035f}','{x1 + .32f, yb, zb - .035f}'); rep('for (float x : {x1, 8.50f, x3})','for (float x : {x1, x1 - .98f, x3})')
rep('at(9.8f, yb, z1), at(9.8f, yb, z1 + .9f)','at(x1 + .3f, yb, z1), at(x1 + .3f, yb, z1 + .9f)')
rep('std::vector<PlazaGap> gaps, float soot0, float soot1, int seed, float maj) {','std::vector<PlazaGap> gaps, float soot0, float soot1, int seed, float maj, PlazaGap win) {')
rep('course(m, X0, X1, {std::max(zf, C[k + 1]), C[k], 0, 1.58f, k & 1 ? .5f : 0.f, seed * 10 + k}, soil);','''{ const Course c{std::max(zf, C[k + 1]), C[k], 0, 1.58f, k & 1 ? .5f : 0.f, seed * 10 + k}; if (win.w > 0 && k < 2) { course(m, X0, win.x - win.w / 2, c, soil); course(m, win.x + win.w / 2, X1, c, soil); } else course(m, X0, X1, c, soil); }
    if (win.w > 0) { cellarWindow(m, win.x - win.w / 2, win.x + win.w / 2, C[2], C[0]); m.tint = WT; }''')
i=T.index('    for (auto& g : win) {'); j=T.index('    const int id = balusterProto(w)'); body=T[i:j]
body=body.replace('for (auto& g : win) { const float x0 = g.x - g.w / 2, x1 = g.x + g.w / 2; ','').replace('g.w','(x1 - x0)').rstrip(); assert body.endswith('}'); body=body[:-1].rstrip()
cw='''// window of the cellar in the wall below Kent (second 260): an iron grille in the face of the wall, a dim lit room behind steel sashes
void cellarWindow(MeshBuilder& m, float x0, float x1, float W0, float W1) {
    m.tint = mul(WT, .8f); size_t v0 = m.v.size(); m.quad({x0, .4f, W0}, {x0, 0, W0}, {x0, 0, W1}, {x0, .4f, W1}, G); m.quad({x1, 0, W0}, {x1, .4f, W0}, {x1, .4f, W1}, {x1, 0, W1}, G); m.quad({x0, 0, W0}, {x1, 0, W0}, {x1, .4f, W0}, {x0, .4f, W0}, G); m.tint = mul(WT, .5f); m.quad({x0, .4f, W1}, {x1, .4f, W1}, {x1, 0, W1}, {x0, 0, W1}, G); for (size_t i = v0; i < m.v.size(); i++) m.v[i].ex[1] = 255;
'''+body+'\n    m.tint = {};\n}\n'
k=s.index('// Retaining wall from a to b, its face'); k2=s.rfind('}  // namespace',0,k); print('ns before wall',k2, repr(s[k-120:k]))
s=s[:k2]+cw+s[k2:] if k2>0 else s[:k]+cw+s[k:]
rep('.2f, 0, 4, 1.85f);','.2f, 0, 4, 1.85f, {13.6f, 2.4f});')
rep('    kentYard(w); bench(w','''    for (auto& s : std::vector<std::array<float, 4>>{{48.87f, -68.3f, 49.38f, -50.55f}, {-50.03f, -60.6f, -49.6f, -57.4f}, {-50.03f, -55.2f, -49.55f, -51.0f}, {-48.2f, -50.55f, -43.0f, -50.12f}, {-37.2f, -50.55f, -32.6f, -50.12f}}) lilyturf(w, {{s[0], s[1]}, {s[2], s[1]}, {s[2], s[3]}, {s[0], s[3]}}, .22f, {132, 146, 128});      // dark ground cover along the foot of the walls
    kentYard(w); bench(w''')
i=T.index('void yew('); j=T.index('void build(World& w)'); a=s.index('void yew('); b=s.index('\n}\n',a)+3; s=s[:a]+T[i:j]+s[b:]
if '#include <array>' not in s: s=s.replace('#include "plazaworks.h"\n','#include "plazaworks.h"\n#include <array>\n',1)
open(f,'w').write(s)
f='src/plazaworks.h'; s=open(f).read(); rep('int seed, float maj = -1);','int seed, float maj = -1, PlazaGap win = {0, 0});'); open(f,'w').write(s)
