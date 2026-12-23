S='/tmp/claude-0/s/948675706019/scratchpad/low4k/'
def edit(p,rs):
    s=open(p).read()
    for a,b in rs:
        assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('tools/blender/b_low_carving.py',[
 ("        G = {}\n        for q in me.polygons:","        G = {}; me.calc_loop_triangles(); mid = {}                                       # the middle of a hollow polygon may lie outside it: take its largest triangle\n        for t in me.loop_triangles:\n            if t.area > mid.get(t.polygon_index, (0, 0))[0]: mid[t.polygon_index] = (t.area, t.center.copy())\n        for q in me.polygons:"),
 ("c = mw @ q.center; n =","c = mw @ (mid[q.index][1] if q.index in mid else q.center); n ="),
 ("col.ionic_capital(b, r1, zc, l); return b.obj(\"low_column\", 40)","col.ionic_capital(b, r1, zc, l)\n    b.lathe([(r1 * .93, zc + .05 * r1), (r1 * .97, zc + .16 * r1), (r1 * .97, H - .06)], (32, 16, 8)[l]); return b.obj(\"low_column\", 40)          # the core of the capital, else one looks through it"),
])
for f in ('tools/blender/b_low.py',S+'b_low.clean.py'): edit(f,[('three(cv.door), (30, 90, 1e9), dict(ao=.3)','three(cv.door), (30, 90, 1e9), dict(ao=.04)')])
s=open('src/b_low.cpp').read(); import re
for m in re.finditer(r'rowFit\((w, \w+, [^,]+, [^,]+, )(\.\d+f|-\.\d+f)(, "low_(leaf|egg)")',s): print(m.group(0))
s=re.sub(r'rowFit\((w, \w+, [^,]+, [^,]+, )(\.\d+)f(, "low_(leaf|egg)")',lambda m:'rowFit(%s%sf%s'%(m.group(1),('%.3f'%(float(m.group(2))+.022)).lstrip('0'),m.group(3)),s)
def R(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
R('if (int k = w.proto("low_door"); k >= 0) w.protos[k].collide = true;','if (int k = w.proto("low_door"); k >= 0) { w.protos[k].collide = true; for (auto& l : w.protos[k].lod) for (auto& v : l.v) if (v.mat == M_GLASS) v.ex[3] = 18; }')
R('{150, 147, 143}, 1.15f);','{140, 137, 133}, .98f);'); R('{150, 147, 144}, 1.18f);','{140, 137, 134}, 1.0f);')
# the lamps' runs lie in the colour of the wall round them
R('auto q = [](float a) { return a * a / 65025.f; }; vec3 a{q(246), q(240), q(232)}, g{q(128), q(178), q(142)}; return a + (g - a) * k; });','auto q = [](float a) { return a * a / 65025.f; }; float z = 52.6f + 2.15f * v, X0 = 0; (void)X0; vec3 a = porchTone({x + u - .34f, YB, z}), g{q(140), q(182), q(150)}; g = g * (a.y * 1.15f); return a + (g - a) * k; });')
R('grime(w, {{{x - .34f, YB - .30f}, {x + .34f, YB - .30f}}, false}, 52.6f, 54.75f, 8, .048f, {255, 255, 255}, L, [](float u, float v) {','grime(w, {{{x - .34f, YB - .30f}, {x + .34f, YB - .30f}}, false}, 52.6f, 54.75f, 8, .048f, TW, L, [&](float u, float v) {')
R('warm = noise2(v.p.x * .42f + 7, v.p.z * .5f); tone = .84f + .22f * noise2(v.p.x * .55f, v.p.z * .7f + 3); }','warm = porchWarm(v.p); tone = porchLight(v.p); }')
i=s.index('// ---- a century of city air'); s=s[:i]+'// the wall behind the columns: every stone of another warmth\ninline float porchWarm(vec3 p) { return noise2(p.x * .42f + 7, p.z * .5f); }\ninline float porchLight(vec3 p) { return .84f + .22f * noise2(p.x * .55f, p.z * .7f + 3); }\n'+s[i:]
j=s.index('\n}\n',s.index('float soot(vec3 p, vec3 n) {'))+3
s=s[:j]+'inline vec3 porchTone(vec3 p) { float f = soot(p, {0, -1, 0}) * porchLight(p), w = porchWarm(p), g = .985f - .02f * w, b = .97f - .09f * w; return {f, f * g * g, f * b * b}; }      // light given back by that wall\n'+s[j:]
open('src/b_low.cpp','w').write(s)
