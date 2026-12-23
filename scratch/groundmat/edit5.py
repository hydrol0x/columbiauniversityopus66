def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/world.h',[("M_JURA, M_HEDGE, M_COUNT","M_JURA, M_HEDGE, M_BURLAP, M_COUNT")])
ed('src/render.cpp',[('ASPH=%d,WALKM=%d;\\n"','ASPH=%d,WALKM=%d,BURLAP=%d;\\n"'),("M_ASPHALT, M_SIDEWALK);","M_ASPHALT, M_SIDEWALK, M_BURLAP);")])
ed('src/world.cpp',[("/* HEDGE */ {Mat(L_HEDGE), .9f, 1, 0, 1, 1, 1, 1, 6},","/* HEDGE */ {Mat(L_HEDGE), .9f, 1, 0, 1, 1, 1, 1, 6}, /* BURLAP */ {M_PAINT, .8f, -.95f, 0, .5f, .9f, .9f, .9f, 0},"),
 ("1.f, 3.2f, 2.5f, 2.6f, 7}","1.f, 2.4f, 1.9f, 2.2f, 7}")])
ed('src/b_planting.cpp',[("M_FABRIC","M_BURLAP"),("m.tint = {uint8_t(158 + g.i(14)), uint8_t(149 + g.i(12)), uint8_t(122 + g.i(10))};","{ int t = g.i(16); m.tint = {uint8_t(136 + t), uint8_t(127 + t), uint8_t(103 + t)}; }"),
 ("m.vert(p, N, L * i / n, wd * 1.2f * k / (K - 1), ","m.vert(p, N, a.y + L * i / n, wd * 1.2f * k / (K - 1), ")])
ed('src/trees.cpp',[
 ("for (int e = 0; e < 8; e++) { float o = lump(","for (int j = 0; j < 10; j++) { int e = j == 8 ? 3 : j == 9 ? 4 : j; float o = lump("),
 ("L * i / n + a.x + a.y, e < 4 ? arc[e] : arc[7] - arc[e], M_HEDGE); } }","L * i / n + a.x + a.y, j == 8 ? 0.f : j == 9 ? wd : e < 4 ? arc[e] : arc[7] - arc[e], M_HEDGE); } }"),
 ("for (uint32_t e = 0; e < 7; e++) { uint32_t o = base + uint32_t(i) * 8 + e; m.i.insert(m.i.end(), {o, o + 9, o + 1, o, o + 8, o + 9}); }","for (uint32_t e = 0; e < 7; e++) { uint32_t o = base + uint32_t(i) * 10 + (e == 3 ? 8 : e); m.i.insert(m.i.end(), {o, o + 11, o + 1, o, o + 10, o + 11}); }"),
 ("int c = int(L * 38);","int c = int(L * 44);"),
 ("z = h * .06f + u; }","z = h * .04f + u * .87f; }"),("z = h * .06f + u - .9f * h - wd; yaw += PI; }","z = h * .04f + (u - .9f * h - wd) * .87f; yaw += PI; }"),
 ("up ? Tint{b2, uint8_t(b2 * .98f), uint8_t(b2 * .72f)} : Tint{uint8_t(b2 * .86f), uint8_t(b2 * .90f), uint8_t(b2 * .80f)}","up ? Tint{uint8_t(b2 * 1.06f), uint8_t(b2 * .90f), uint8_t(b2 * 1.02f)} : Tint{uint8_t(b2 * .90f), uint8_t(b2 * .77f), uint8_t(b2 * .97f)}"),
 ("float sz = l ? .27f : .21f, a = g.gauss() * .5f + k * PI;","float sz = l ? .23f : .16f, a = g.gauss() * .5f + k * PI;"),
 ("vec3{std::cos(a), std::sin(a), .26f}","vec3{std::cos(a), std::sin(a), .20f}"),("vec3{0, 0, -.045f} : vec3{g.gauss() * .06f, .055f, -.08f}","vec3{0, 0, -.02f} : vec3{g.gauss() * .05f, .040f, -.06f}"),
 ("uint8_t b = uint8_t(150 + g.i(105)); card(P.lod[l], vec3{g.gauss() * .13f, g.gauss() * .13f, .004f}, d, s, sz, sz, 7, {b, b, b}, normalize(vec3{g.gauss() * .45f, g.gauss() * .45f, 1}), .95f, .06f);","uint8_t b = uint8_t(195 + g.i(60)); card(P.lod[l], vec3{g.gauss() * .13f, g.gauss() * .13f, .004f}, d, s, sz, sz, 7, {b, b, b}, normalize(vec3{g.gauss() * .3f, g.gauss() * .3f, 1}), 1.f, .06f);"),
 (".ex[2] = 90; }",".ex[2] = 130; }"),
 ('scatter(w, "ivy", 8.5f, {"ivy_tuft"}','scatter(w, "ivy", 11.f, {"ivy_tuft"}')])
ed('shaders/gbuffer.frag',[("void main() {\n    vec3 N = normalize(vN)","""// burlap: slack folds that run round the roll, small creases between them (height in metres)
float folds(vec2 q) { q += .10 * vec2(vnoise(q * 3.1), vnoise(q * 3.1 + 7.)); return .016 * pow(1. - abs(2. * vnoise(q * vec2(5.5, 1.5)) - 1.), 4.) + .006 * pow(1. - abs(2. * vnoise(q * vec2(13., 4.) + 5.) - 1.), 3.) + .003 * vnoise(q * 31.); }
void main() {
    vec3 N = normalize(vN)"""),
 ("        if (mat == LEAFM) cls = 2. / 3.;\n","""        if (mat == BURLAP) { float f0 = folds(uv), e = .006 + dist * .0012; vec2 dh = vec2(folds(uv + vec2(e, 0)), folds(uv + vec2(0, e))) - f0; N = normalize(gN - (T * dh.x + B * dh.y) / e); vec2 w = abs(fract(uv * 210.) - .5); alb *= (.80 + 22. * f0) * (1. - .35 * smoothstep(3., .8, dist) * smoothstep(.25, .5, max(w.x, w.y))) * (.9 + .2 * vnoise(uv * 1.7)); }
        if (mat == LEAFM) cls = 2. / 3.;
""")])
p='tools/cook_ground.py'; s=open(p).read()
i=s.index("PLANE = [(0"); j=s.index("\n",i); s=s[:i]+"PLANE = [(0, 1., .33, .62), (46, .88, .29, .66), (-46, .88, .29, .66), (102, .64, .23, .6), (-102, .64, .23, .6)]"+s[j:]
a="pal = [(.44, .32, .20), (.36, .25, .15), (.52, .41, .27), (.30, .21, .14), (.47, .38, .20)]"; assert a in s
s=s.replace(a,"pal = [(.40, .31, .22), (.33, .25, .18), (.47, .39, .29), (.28, .21, .16), (.43, .36, .24)]")
a='T, 26., cav=.05,'; assert s.count(a)==1; s=s.replace(a,'T, 26., mean=(.045, .0285, .0155), cav=.05,')
open(p,'w').write(s)
