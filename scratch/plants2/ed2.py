exec(open('/tmp/claude-0/s/948675706019/scratchpad/plants2/ed1.py').read().split("sub('src/shrubkit.h'")[0])
sub('src/shrubkit.h',[('{1.f, .96f, .76f}, .045f, .88f, L_EVER','{1.f, .96f, .70f}, .055f, .88f, L_EVER')])
sub('src/area_hedges.cpp',[
 ('mixf(mixf(.24f, .82f, smoothstep(.05f, .80f, P.z)) * mixf(.48f, 1.22f, lump) + .22f * rim, mixf(.50f, 1.22f, lump), light)','mixf(mixf(.32f, .90f, smoothstep(.05f, .80f, P.z)) * mixf(.56f, 1.20f, lump) + .20f * rim, mixf(.60f, 1.16f, lump), light)'),
 ('mixf(.074f, .060f, P.nz)','mixf(.074f, .054f, P.nz)'),
 ('s.side = {1.f, .76f, .50f}; s.top = {1.f, .80f, .50f};','s.side = {1.f, .80f, .56f}; s.top = {1.f, .85f, .54f};')])
sub('src/area_shrubs.cpp',[
 ('L_MASS, {.13f, .15f, .13f}, .06f, .05f); }      // the dark inside','L_MASS, {.24f, .27f, .24f}, .13f, .05f); }      // the dark inside'),
 ('L = L0 * g.range(.80f, 1.18f), sky =','L = L0 * g.range(.80f, 1.18f), sky ='),
 ('p.z = .05f + .1f * g.f();\n        const vec3 d = normalize(o * (.95f - .6f * u)','p.z = .05f + .1f * g.f();\n        const vec3 d = normalize(o * (.95f - .6f * u) * mixf(.45f, 1.f, smoothstep(.1f, .5f, p.z))'),
 ('{.48f, .54f, .56f}, {.65f, .73f, .76f}, {.76f, .81f, .78f}, .10f, 1};','{.54f, .60f, .52f}, {.76f, .84f, .72f}, {.90f, .95f, .74f}, .12f, 1};'),
])
sub('shaders/gbuffer.frag',[('mat == 33 ? vec3(.80, 1.10, 1.16)','mat == 33 ? vec3(.88, 1.34, 1.60)')])
sub('shaders/cover.frag',[
 ('vec3 c = mix(vec3(.036, .045, .022), vec3(.080, .092, .036), sat(tone + .6 * (r - .5) + .2 * up - .1)); return r > .97 ? vec3(.115, .080, .045) : mix(c, vec3(.066, .038, .030), step(.78, fract(r * 13.3)) * .65);',
  'vec3 c = mix(vec3(.056, .062, .032), vec3(.126, .134, .056), sat(tone + .6 * (r - .5) + .2 * up - .1)); return r > .95 ? vec3(.190, .130, .080) : mix(c, vec3(.128, .076, .056), step(.70, fract(r * 13.3)) * .70);'),
 ('mix(vec3(.050, .104, .012), mix(vec3(.094, .158, .012), vec3(.170, .216, .014),','mix(vec3(.050, .104, .006), mix(vec3(.086, .148, .006), vec3(.146, .196, .008),'),
 ('rough = sp == 0 ? .66 : .62','rough = sp == 0 ? .80 : .62')])
sub('shaders/cover.vert',[('vM = vec4(mix(.42, 1., far), mix(.35, .95, far), tone, d);','vM = vec4(mix(.74, 1., far), mix(.62, .95, far), tone, d);')])
sub('src/area_beds.cpp',[
 ('L_LEAFY, 1, .17f, 1100, {.36f, .34f, .28f}, {.66f, .66f, .52f}, {.94f, .92f, .66f}, {.72f, .62f, .54f}, .008f}','L_LEAFY, 1, .18f, 1050, {.52f, .46f, .34f}, {.86f, .80f, .54f}, {1.f, .92f, .62f}, {.72f, .62f, .54f}, .008f}'),
 ('{ leafy(m, l, 311 + s, 1.05f, 1.75f, ANDRO); Rng g(315 + s); const int n = l == 0 ? 150 : l == 1 ? 60 : 20; const float L = l == 0 ? .10f : l == 1 ? .15f : .25f;',
  '''{ leafy(m, l, 311 + s, 1.05f, 1.75f, ANDRO); Rng g(315 + s);
            const int M = l ? 7 : 11, N = l ? 4 : 6; const uint32_t b0 = uint32_t(m.v.size()); for (int i = 0; i <= N; i++) for (int k = 0; k <= M; k++) { const float u = float(i) / N, a = 2 * PI * (k % M) / M, w = .80f * std::sqrt(std::max(0.f, 1 - u * u * u)) * (1 + .22f * n3(vec3{std::cos(a) * 1.7f, std::sin(a) * 1.7f, u * 3}, int(s) + 5)) * mixf(.62f, 1.f, smoothstep(0, .3f, u)); const vec3 o{std::cos(a), std::sin(a), 0}; vtx(m, o * w + vec3{0, 0, .06f + 1.36f * u}, o + vec3{0, 0, .2f}, k * 1.f, i * .5f, L_MASS, {.40f, .36f, .26f}, .22f, .05f); }      // what one sees between the leaves
            for (int i = 0; i < N; i++) for (int k = 0; k < M; k++) { const uint32_t e = b0 + uint32_t(i * (M + 1) + k), c = e + 1, d = e + uint32_t(M) + 1, f = d + 1; for (uint32_t x : {e, d, f, e, f, c}) m.i.push_back(x); }
            for (int q = 0, n = l == 0 ? 170 : l == 1 ? 70 : 22; q < n; q++) { const float a = q * 2.39996f, z = g.range(.35f, 1.45f), w = 1.04f * std::sqrt(1 - .34f * z * z / 2.1f) * g.range(.9f, 1.06f), L = (l == 0 ? .13f : l == 1 ? .19f : .30f) * g.range(.8f, 1.2f); const vec3 o{std::cos(a), std::sin(a), 0}, d = normalize(o * .9f + vec3{0, 0, g.range(-.25f, .35f)} + rnd3(g) * .3f); spray(m, o * w + vec3{0, 0, z} - d * (L * .5f), d, normalize(cross(d, rnd3(g))), normalize(o + vec3{0, 0, .7f}), L, L, L_FINE, 3, 1, .4f, {.46f, .26f, .16f}, {.72f, .40f, .24f}, .5f, .9f, .2f); }
            const int n = l == 0 ? 150 : l == 1 ? 60 : 20; const float L = l == 0 ? .10f : l == 1 ? .15f : .25f;'''),
 ('{{43.45f, -215.0f, 1.20f, 2.45f}, {42.6f, -213.3f, 1.05f, 2.25f}','{{43.45f, -215.0f, 1.42f, 2.85f}, {42.6f, -213.3f, 1.20f, 2.45f}'),
])
