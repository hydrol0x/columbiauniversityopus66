exec(open('/tmp/claude-0/s/948675706019/scratchpad/plants2/ed1.py').read().split("sub('src/shrubkit.h'")[0])
sub('src/shrubkit.h',[('{1.f, .96f, .70f}, .055f, .88f, L_EVER','{1.f, .96f, .75f}, .055f, .88f, L_EVER')])
sub('src/area_hedges.cpp',[('mixf(.32f, .90f, smoothstep(.05f, .80f, P.z))','mixf(.25f, .76f, smoothstep(.05f, .80f, P.z))'),('g.gauss() * .16f > .34f;','g.gauss() * .16f > .40f;')])
sub('src/area_shrubs.cpp',[
 ('{.54f, .60f, .52f}, {.76f, .84f, .72f}, {.90f, .95f, .74f}, .12f, 1};','{.70f, .66f, .42f}, {.96f, .90f, .54f}, {1.f, .97f, .56f}, .16f, 1};'),
 ('std::max(.05f, ao * .50f * dark), std::max(.08f, ao * dark), .12f); }; card','std::max(.09f, ao * .50f * dark), std::max(.13f, ao * dark), .12f); }; card')])
sub('shaders/cover.frag',[
 ('    vec3 c = mix(vec3(.056, .062, .032), vec3(.126, .134, .056),','    r = fract(r * 5.31 + .17); vec3 c = mix(vec3(.056, .062, .032), vec3(.126, .134, .056),'),
 ('step(.70, fract(r * 13.3)) * .70);\n','step(.70, fract(r * 13.3)) * .70) * old(r);\n'),
 ('w > .56 ? mix(c, vec3(.15, .12, .035), .6) : c; }','w > .56 ? mix(c, vec3(.15, .12, .035), .6) : c * old(r); }'),
 ('// the colour of a leaf: tone is','// evergreen leaves are of every age and lie at every angle: most of them deep, every fifth pale and greyish, with the sky on it (tour 1700)\nvec3 old(float r) { float q = fract(r * 31.7); return mix(vec3(.62), vec3(2.35, 2.05, 2.5), q * q * q); }\n// the colour of a leaf: tone is')])
sub('shaders/cover.vert',[('mix(.66, 1., smoothstep(.05, .60, hz)), mix(.48, 1.,','mix(.78, 1., smoothstep(.05, .60, hz)), mix(.58, 1.,')])
sub('src/area_beds.cpp',[
 ('L_LEAFY, 1, .18f, 1050, {.52f,','L_LEAFY, 1, .13f, 1750, {.52f,'),
 ('w = .80f * std::sqrt(std::max(0.f, 1 - u * u * u))','w = .88f * std::sqrt(std::max(0.f, 1 - u * u * u))'),('.06f + 1.36f * u}','.06f + 1.52f * u}'),
 ('n = l == 0 ? 170 : l == 1 ? 70 : 22; q < n','n = l == 0 ? 420 : l == 1 ? 130 : 30; q < n'),
 ('normalize(o + vec3{0, 0, .7f}), L, L, L_FINE, 3, 1, .4f, {.46f, .26f, .16f}, {.72f, .40f, .24f}, .5f, .9f, .2f); }','normalize(o + vec3{0, 0, .7f}), L, L * .36f, L_FINE, 3, 1, .4f, {.38f, .24f, .17f}, {.58f, .35f, .24f}, .5f, .9f, .2f); }'),
 ('const int n = l == 0 ? 150 : l == 1 ? 60 : 20; const float L = l == 0 ? .10f : l == 1 ? .15f : .25f;','const int n = l == 0 ? 340 : l == 1 ? 110 : 26; const float L = l == 0 ? .11f : l == 1 ? .16f : .26f;'),
 ('normalize(o + vec3{0, 0, 1}), L, L, L_FINE, 3, 1, .3f, {.40f, .26f, .17f}, {.62f, .38f, .23f}, .6f, .95f, .2f); } }); library("andromeda"','normalize(o + vec3{0, 0, 1}), L, L * .38f, L_FINE, 3, 1, .3f, {.38f, .24f, .17f}, {.58f, .36f, .25f}, .6f, .95f, .2f); } }); library("andromeda"')])
