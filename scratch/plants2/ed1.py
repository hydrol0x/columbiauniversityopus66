def sub(f,L):
    s=open(f).read()
    for a,b in L:
        assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(f,'w').write(s)
sub('src/shrubkit.h',[('{.50f, .50f, .52f}, {.86f, .86f, .90f}, {1.f, 1.f, .86f}, .032f, .88f, L_EVER','{.54f, .50f, .46f}, {.88f, .84f, .80f}, {1.f, .96f, .76f}, .045f, .88f, L_EVER')])
sub('src/area_hedges.cpp',[
 ('const float gap = n3(vec3{x * 5.5f + seed * 3.1f, P.y * 5.5f, P.z * 5.5f}, int(seed) + 4); if (P.nz < .5f && gap > (thin ? (P.z < .16f ? -.40f : mixf(.74f, .05f, smoothstep(.70f, .30f, P.z))) : mixf(.95f, .74f, foot))) continue;',
  'const float gap = n3(vec3{x * 5.5f + seed * 3.1f, P.y * 5.5f, P.z * 5.5f}, int(seed) + 4); if (P.nz < .5f ? gap > (thin ? (P.z < .16f ? -.40f : mixf(.74f, .05f, smoothstep(.70f, .30f, P.z))) : mixf(.95f, .74f, foot)) : gap > .60f && g.f() < .6f) continue;'),
 ('const bool proud = !lod && P.nz > .3f && g.f() < .035f; const float dep = proud ? -g.range(.004f, .022f) : g.f() * .034f + smoothstep(.25f, .8f, gap) * .040f + (1 - lump) * mixf(.070f, .034f, P.nz), L = K.L * sc;',
  'const bool proud = !lod && P.nz > .3f && g.f() < .06f; const float dep = proud ? -g.range(.004f, .036f) : g.f() * .042f + smoothstep(.15f, .7f, gap) * .050f + (1 - lump) * mixf(.074f, .060f, P.nz), L = K.L * sc; const bool rusty = win * n3(vec3{x * 4.1f + seed * 5.7f, P.y * 4.6f, P.z * 4.6f}, int(seed) + 31) + g.gauss() * .16f > .34f;      // shoots the frost or the shears have bronzed, in patches of a hand or two'),
 ('mixf(mixf(.13f, .72f, smoothstep(.05f, .80f, P.z)) * mixf(.38f, 1.25f, lump) + .26f * rim, mixf(.82f, 1.25f, lump), light) * (1 - .35f * smoothstep(.0f, .6f, gap)) * (1 - 4.f * std::max(0.f, dep - .060f));',
  'mixf(mixf(.24f, .82f, smoothstep(.05f, .80f, P.z)) * mixf(.48f, 1.22f, lump) + .22f * rim, mixf(.50f, 1.22f, lump), light) * (1 - .40f * smoothstep(.0f, .6f, gap)) * (1 - 4.f * std::max(0.f, dep - .075f));'),
 ('boss(m, g, c, n, K, sc, lod, open, light * .72f + rim * .22f + (proud ? .3f : 0));','boss(m, g, c, n, rusty ? BRONZE : K, sc, lod, open, light * mixf(.30f, .95f, lump) + rim * .22f + (proud ? .3f : 0));'),
 ('    if (lod < 2) {      // stems: a few','    if (!lod) for (int k = 0; k < 9; k++) { const float y = g.range(-.42f, .42f) * wd, h = .955f - .02f * g.f(), a = g.f() * 6.283f; const vec3 b{g.range(-.48f, .48f), y, h - .10f}, v = normalize(vec3{std::cos(a) * .55f, std::sin(a) * .55f, 1}); stick(m, {b, b + v * .06f, b + v * (.105f + .05f * g.f()) + rnd3(g) * .008f}, .0042f, .0024f, {1.f, .80f, .62f}, .35f, 1.f); }      // cut ends that stand in the shoots, bare and brown\n    if (lod < 2) {      // stems: a few'),
 ('void length1(','const Skin BRONZE = [] { Skin s = YEWSKIN; s.deep = {.66f, .48f, .34f}; s.side = {1.f, .76f, .50f}; s.top = {1.f, .80f, .50f}; return s; }();\nvoid length1('),
])
sub('src/area_shrubs.cpp',[
 ('L0 = .225f * sc; const int sd = int(seed);\n    auto wide','L0 = .275f * sc; const int sd = int(seed);\n    auto wide'),
 ('return 1 + .17f * n3(q * (1.5f / std::sqrt(R)), sd) + .11f * n3(q * 2.9f, sd + 3);','return 1 + .22f * n3(q * (1.5f / std::sqrt(R)), sd) + .13f * n3(q * 2.9f, sd + 3);'),
 ('const bool shoot = !hollow && g.f() < .045f; float dep = shoot ? -g.range(.03f, .11f)','const bool shoot = !hollow && g.f() < .10f; float dep = shoot ? -g.range(.03f, .17f)'),
 ('ao = std::exp(-std::max(0.f, dep) * 6.5f) * mixf(.40f, 1.f,','ao = std::exp(-std::max(0.f, dep) * 5.0f) * mixf(.50f, 1.f,'),
 ('mixc({.84f * b, .92f * b, .94f * b}, {1.f, 1.f, .90f},','mixc({.96f * b, 1.f * b, .96f * b}, {1.f, 1.f, .84f},'),
 ('std::max(.02f, ao * .42f * dark), std::max(.03f, ao * dark), .12f); }; card','std::max(.05f, ao * .50f * dark), std::max(.08f, ao * dark), .12f); }; card'),
 ('K.L = .19f; K.cover = 1.9f; K.stray = .14f; K.oneL = .062f; K.deep = {.52f, .58f, .44f}; K.side = {.86f, .88f, .62f}; K.top = {1.f, .72f, .46f};','K.L = .19f; K.cover = 3.0f; K.stray = .18f; K.oneL = .062f; K.dark = .16f; K.deep = {.66f, .62f, .46f}; K.side = {.96f, .92f, .62f}; K.top = {1.f, .70f, .44f};'),
])
sub('shaders/gbuffer.frag',[('mat == 33 ? vec3(.72, 1.10, .84)','mat == 33 ? vec3(.80, 1.10, 1.16)')])
sub('shaders/cover.frag',[
 ('mix(vec3(.022, .042, .014), vec3(.078, .102, .024),','mix(vec3(.040, .062, .024), vec3(.118, .138, .040),'),
 ('mix(vec3(.070, .036, .022), vec3(.150, .088, .046), fract(r * 5.7))','mix(vec3(.100, .055, .036), vec3(.200, .125, .070), fract(r * 5.7))'),
 ('mix(vec3(.036, .084, .015), mix(vec3(.076, .148, .015), vec3(.158, .222, .018),','mix(vec3(.050, .104, .012), mix(vec3(.094, .158, .012), vec3(.170, .216, .014),'),
 ('rough = sp == 0 ? .54 : .60','rough = sp == 0 ? .66 : .62'),
])
sub('shaders/cover.vert',[('vM = vec4(mix(.55, 1., smoothstep(.10, .70, hz)), mix(.36, 1., smoothstep(.25, .85, hz)), tone, d);','vM = vec4(mix(.66, 1., smoothstep(.05, .60, hz)), mix(.48, 1., smoothstep(.15, .75, hz)), tone, d);')])
s=open('src/area_revson.cpp').read(); L=s.split('\n'); i=[k for k,l in enumerate(L) if 'Rng h(1052)' in l][0]
L[i]='''    { Rng h(1052); lilyturf(w, {{145.5f, -70.2f}, {147.4f, -70.2f}, {147.4f, -68.1f}, {146.75f, -67.95f}, {145.5f, -69.05f}}, .44f, {225, 245, 190}); lilyturf(w, {{147.2f, -68.75f}, {151.4f, -69.3f}, {151.2f, -68.95f}, {146.9f, -67.9f}}, .42f, {225, 245, 190}); for (int k = 0; k < 11; k++) plant(w, k % 4 == 1 ? "rose" : k % 4 == 3 ? "palelow" : "rosepale", 147.1f + (k % 6) * .74f + h.gauss() * .14f, -69.95f + (k / 6) * .62f + h.gauss() * .10f, h.range(.40f, .55f), h.range(.55f, .88f), {225, 226, 190}); for (int k = 0; k < 5; k++) plant(w, "sedge", 146.3f + k * 1.05f + h.gauss() * .15f, -69.0f + h.gauss() * .12f, h.range(.26f, .36f), h.range(.34f, .46f), {235, 245, 200}); }      // lilyturf to the coping, a few tufts of sedge in it, low pale shrubs behind (1050, 1052, 1062)'''
open('src/area_revson.cpp','w').write('\n'.join(L))
