exec(open('/tmp/claude-0/s/948675706019/scratchpad/plants2/ed1.py').read().split("sub('src/shrubkit.h'")[0])
sub('src/b_planting.cpp',[('r < .90f ? vec3{124, 138, 148}','r < .90f ? vec3{112, 131, 135}')])
sub('src/area_southeast.cpp',[('uint8_t(g * (u > .88f ? 1.12f : .97f)), uint8_t(g * .90f), uint8_t(g * 1.02f)','uint8_t(g * (u > .88f ? 1.12f : .95f)), uint8_t(g * .98f), uint8_t(g * 1.01f)')])
s=open('src/area_shrubs.cpp').read(); a='const vec3 d = normalize(o * (.95f - .6f * u) * mixf(.45f, 1.f, smoothstep(.1f, .5f, p.z)) + vec3{0, 0, (shoot ? .7f : .22f) + 1.1f * u * u} + rnd3(g) * .40f), s ='
assert s.count(a)==1; s=s.replace(a,'vec3 e0 = normalize(o * (.95f - .6f * u) * mixf(.45f, 1.f, smoothstep(.1f, .5f, p.z)) + vec3{0, 0, (shoot ? .7f : .22f) + 1.1f * u * u} + rnd3(g) * .40f); if (p.z < .45f) e0.z = std::max(e0.z, .35f); const vec3 d = normalize(e0), s ='); open('src/area_shrubs.cpp','w').write(s)
