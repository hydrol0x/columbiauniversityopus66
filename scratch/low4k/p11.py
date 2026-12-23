def edit(p,rs):
    s=open(p).read()
    for a,b in rs:
        assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
s=open('src/b_low.cpp').read()
i=s.index('ring(w, P, {{.68f, 2.41f}, {.70f, 2.42f}, {.72f, 2.52f}'); j=s.index('\n',i)
s=s[:i]+'''ring(w, P, {{.68f, 2.41f}, {.70f, 2.42f}, {.70f, 2.45f}, {.72f, 2.51f}, {.79f, 2.58f}, {.87f, 2.63f}, {.90f, 2.65f}, {.92f, 2.65f}, {.92f, 2.70f}}, ZA, L, Tint{104, 110, 106}); ring(w, P, {{.92f, 2.70f}, {.02f, 2.77f}}, ZA, L, Tint{146, 152, 154});
        m.frame({0, 0, 0}); m.tint = {232, 234, 232}; for (float x = -XP + .55f; x < XP; x += 1.67f) m.quad({x - .014f, YF - .74f, ZA + 2.717f}, {x + .014f, YF - .74f, ZA + 2.717f}, {x + .014f, YF - .16f, ZA + 2.762f}, {x - .014f, YF - .16f, ZA + 2.762f}, L); m.tint = {};      // pointed joints of the weathering (drone, 34 s)'''+s[j:]
open('src/b_low.cpp','w').write(s)
edit('src/b_low.cpp',[
 ('return .30f + .16f * runs(x, v) + .55f * smoothstep(.16f, .02f, j','return .17f + .16f * runs(x, v) + .55f * smoothstep(.16f, .02f, j'),
 ('+ .25f * smoothstep(.62f, .8f, noise2(x * 1.3f, 5)); });      // the rain','+ .14f * smoothstep(.62f, .8f, noise2(x * 1.3f, 5)); });      // the rain'),
 ('{226, 215, 196}, L, [](float x, float v) { return .80f + .20f * noise2(x * .55f, v * 1.2f + 2) - .14f * smoothstep(.55f, .9f, noise2(x * 2.6f, 4)) * v - .10f * smoothstep(.3f, 0.f, v) + .30f * smoothstep(.70f, .78f, noise2(x * 3.3f, 11)) * v; });','{230, 223, 208}, L, [](float x, float v) { float f = .82f + .20f * noise2(x * .55f, v * 1.2f + 2) - .16f * smoothstep(.55f, .9f, noise2(x * 2.6f, 4)) * v - .10f * smoothstep(.3f, 0.f, v) + .30f * smoothstep(.70f, .78f, noise2(x * 3.3f, 11)) * v, k = smoothstep(.36f, .66f, noise2(x * .8f + 13, v * .9f + 5)) * (.35f + .65f * v); return vec3{f * (1 - .10f * k), f * (1 - .24f * k), f * (1 - .22f * k)}; });      // mauve where the soot sits, straw yellow where it is washed'),
 ('const float z0 = 64.05f, y1','const float z0 = 63.86f, y1'),
 ('ring(w, A, {{.10f, 0}, {.10f, .42f}, {.06f, .46f}, {.02f, .52f}, {-.10f, .52f}}, z0, L, T);','ring(w, A, {{.10f, 0}, {.10f, .44f}}, z0, L, Tint{146, 150, 148}); ring(w, A, {{.10f, .44f}, {.115f, .45f}, {.115f, .49f}, {.08f, .52f}, {.05f, .58f}, {.03f, .64f}}, z0, L, inkOf(T, .62f)); ring(w, A, {{.03f, .64f}, {.03f, .69f}, {.01f, .72f}, {-.10f, .725f}}, z0, L, T);\n        grime(w, inset(A, -.10f), z0 + .005f, z0 + .435f, 2, .16f, {150, 154, 152}, L, [](float x, float v) { return .74f + .34f * noise2(x * .9f, v + 3) + .16f * runs(x, v) - .12f * v; });      // the plinth is as grey as the weathering before it'),
 ('for (float x : {-13.9f, -10.84f, 10.9f, 13.95f}) w.put("low_wreath", {x, YF - .02f, 62.44f}, 0, 0, 0, CARVE); for (float s : {-1.f, 1.f}) { w.put("low_wreath", {s * (XP + .02f), YF + .75f, 62.44f}, s * PI / 2, 0, 0, CARVE);','for (float x : {-13.9f, -10.84f, 10.9f, 13.95f}) w.put("low_wreath", {x, YF - .02f, 62.44f}, 0, 0, 0, inkOf(CARVE, 1.35f)); for (float s : {-1.f, 1.f}) { w.put("low_wreath", {s * (XP + .02f), YF + .75f, 62.44f}, s * PI / 2, 0, 0, inkOf(CARVE, 1.35f));'),
 ('inline float porchWarm(vec3 p) { return noise2(p.x * .42f + 7, p.z * .5f); }\ninline float porchLight(vec3 p) { return .84f + .22f * noise2(p.x * .55f, p.z * .7f + 3); }',
  'inline float porchDamp(vec3 p) { return smoothstep(1.35f, .15f, p.z - ZF - 1.1f * (noise2(p.x * .8f + 2, p.z * .4f) - .4f)); }      // a mauve grey tide rises from the floor (264 s)\ninline float porchWarm(vec3 p) { return noise2(p.x * .42f + 7, p.z * .5f) - .9f * porchDamp(p); }\ninline float porchLight(vec3 p) { return (.84f + .22f * noise2(p.x * .55f, p.z * .7f + 3)) * (1 - .32f * porchDamp(p)); }'),
])
s=open('src/b_low.cpp').read(); s=s.replace('float z = 52.6f + 2.15f * v, X0 = 0; (void)X0;','float z = 52.6f + 2.15f * v;'); open('src/b_low.cpp','w').write(s)
edit('src/area_lettering.cpp',[('low = grime({232, 226, 232}, .80f), lowf = grime({232, 226, 232}, .58f)','low = grime({232, 226, 232}, .95f), lowf = grime({232, 222, 220}, .74f)')])
edit('tools/blender/b_low_carving.py',[('pt = mat("PAINT", (88, 86, 90)); lt = mat("PAINT", (82, 80, 84))','pt = mat("PAINT", (57, 54, 54)); lt = mat("PAINT", (52, 49, 50))')])
