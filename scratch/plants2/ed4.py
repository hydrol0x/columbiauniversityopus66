exec(open('/tmp/claude-0/s/948675706019/scratchpad/plants2/ed1.py').read().split("sub('src/shrubkit.h'")[0])
import re
sub('src/b_planting.cpp',[('r < .46f ? vec3{34, 64, 46} : r < .78f ? vec3{25, 48, 38} : r < .93f ? vec3{56, 88, 64} : r < .97f ? vec3{92, 100, 60} : vec3{96, 62, 42}','r < .34f ? vec3{46, 66, 58} : r < .60f ? vec3{30, 43, 38} : r < .80f ? vec3{74, 92, 88} : r < .91f ? vec3{128, 142, 154} : r < .96f ? vec3{104, 112, 66} : vec3{112, 72, 50}')])
s=open('src/area_southeast.cpp').read(); assert s.count('uint8_t g = uint8_t(140 + r.i(56));')==1; s=s.replace('uint8_t g = uint8_t(140 + r.i(56));','uint8_t g = uint8_t(196 + r.i(56));'); open('src/area_southeast.cpp','w').write(s)
sub('src/area_beds.cpp',[('ao = mixf(.16f, 1.f, clampf(w, 0, 1)) * mixf(.55f, 1.f, smoothstep(K.skirt * H * .8f, H * .8f, z));','ao = mixf(K.deep, 1.f, clampf(w, 0, 1)) * mixf(.55f + .5f * (K.deep - .16f), 1.f, smoothstep(K.skirt * H * .8f, H * .8f, z));'),
 ('{.72f, .62f, .54f}, .008f}','{.72f, .62f, .54f}, .008f, .50f}'),('L_MASS, {.40f, .36f, .26f}, .22f, .05f)','L_MASS, {.80f, .74f, .50f}, .42f, .05f)'),
 ('{.52f, .46f, .34f}, {.86f, .80f, .54f}, {1.f, .92f, .62f}','{.70f, .60f, .42f}, {.96f, .86f, .58f}, {1.f, .92f, .64f}')])
s=open('src/area_beds.cpp').read(); m=re.search(r'struct Leafy \{[^}]*\}',s); print(m.group(0)); s=s.replace(m.group(0),m.group(0)[:-1].rstrip()+' float deep = .16f; }'); open('src/area_beds.cpp','w').write(s)
