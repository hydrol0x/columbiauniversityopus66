import re
p='src/area_chapelcourt_grounds.cpp'; t=open(p).read()
def rep(a,b,n=1):
    global t
    assert a in t,a[:90]; t=t.replace(a,b,n)
rep('w.put("sp_gateleaf", {xc + s * 1.25f, y + .10f, z}, s < 0 ? -1.30f : -1.84f);','w.put("sp_gateleaf", {xc + s * 1.34f, y + 1.13f, z + .08f}, s < 0 ? -1.277f : -1.865f);')
a=t.index("    const float Y0 = 19.72f; posts(w,"); e=t.index("\n",a)
t=t[:a]+'''const float Y0 = 19.62f; const float zk = w.groundZ(80, Y0); auto toGate = [&](float xb, float xp) { chain(w, {xb, Y0 - .05f, zk + .50f}, {xp, Y0, zk + .575f}, .20f); }; posts(w, {{72.9f, Y0}, {74.2f, Y0}}); posts(w, {{78.9f, Y0}, {80.85f, Y0}, {82.6f, Y0}}); toGate(84.58f, 82.6f); posts(w, {{89.95f, Y0}, {92.0f, Y0}, {94.0f, Y0}}); toGate(88.02f, 89.95f); posts(w, {{97.9f, Y0}, {99.6f, Y0}}); ironArch(w, 86.3f, 19.9f, ZL); for (float x : {74.35f, 78.7f, 93.85f, 97.5f}) stairRail(w, {x, 19.0f, ZL}, {x, 17.4f, 45.45f});      // where they stand at 860 to 868
    for (int r = 0; r < 2; r++) for (int k = 0; k < 262; k++) { const float x = 72.72f + k * .104f, y = 18.725f + r * .207f, z0 = w.groundZ(x, 18.9f) + .006f; w.st.frame({0, 0, 0}); w.st.tint = mas::vary({126, 108, 110}, uint32_t(k * 37 + r * 911), .16f); mas::brickFace(w.st, {x + .096f, y, z0}, {x + .096f, y + .199f, z0}, {x, y + .199f, z0}, {x, y, z0}, false, k * 7 + r * 1300, M_BRICK_CHAPEL); } w.st.tint = {};      // two rows of brown bricks along the head of the steps'''.replace("const float Y0 = 19.62f; const","    const float Y0 = 19.62f, zk0 = 0; (void)zk0; const",1)+t[e:]
t=t.replace("    const float Y0 = 19.62f, zk0 = 0; (void)zk0; const float zk","    const float Y0 = 19.62f, zk")
if '#include "masonry.h"' not in t: rep('#include "campus.h"','#include "campus.h"\n#include "masonry.h"')
open(p,'w').write(t)
p='tools/campus_layout.py'; t=open(p).read()
a=t.index('add("deckbrick", "avery"'); e=t.index("\n",a); t=t[:a]+'add("chapelwalk", "avery", R(72.7, 18.72, 100, 20.05))      # poured kerb at the head of the steps; its two rows of brown brick are laid in area_chapelcourt_grounds.cpp (862, 864, 866)'+t[e:]
rep('unary_union([R(72.6, 19.4, 100.4, 20.05), R(72.7, 19.14, 100, 19.5)])','unary_union([R(72.6, 19.4, 72.7, 20.05), R(100, 19.4, 100.4, 20.05)])')
open(p,'w').write(t)
p='tools/cook_world.py'; t=open(p).read(); t=t.replace('"chapelwalk", "deckbrick"]','"chapelwalk"]'); open(p,'w').write(t)
p='src/stpauls.h'; t=open(p).read(); rep("BK{160, 147, 148}","BK{152, 141, 142}"); rep("? .27f : .18f, q.mat == B ? .32f : .20f, q.mat == B ? .22f : .20f}","? .34f : .18f, q.mat == B ? .38f : .20f, q.mat == B ? .27f : .20f}"); open(p,'w').write(t)
p='src/b_stpauls.cpp'; t=open(p).read()
rep("PK{222, 209, 204}, WH{222, 214, 206}","PK{206, 193, 189}, WH{216, 208, 200}"); rep(".015f, {214, 207, 198}); for",".015f, {198, 192, 184}); for")
rep("W.disc(m, 50.76f, .115f, D - .105f, {150, 140, 128}, M, 18); W.disc(m, 50.76f, .075f, D - .107f, {196, 188, 172}, M, 14);","W.disc(m, 50.76f, .125f, D - .105f, {72, 66, 60}, M, 18); W.disc(m, 50.76f, .07f, D - .108f, {186, 178, 164}, M, 14);")
rep('W.put("baluster", a0 + (a1 - a0) * (i + .5f) / k, y0, gz + .16f, ST, sc);','W.put("sp_bal", a0 + (a1 - a0) * (i + .5f) / k, y0, gz + .16f, ST, sc * .82f / .70f);')
open(p,'w').write(t)
p='tools/blender/b_stpauls.py'; t=open(p).read(); rep("(96, 90, 74)","(116, 108, 90)"); t=t.replace(".165 * math.cos(q), 0, .175 * math.sin(q)) for q in a], .060",".175 * math.cos(q), 0, .180 * math.sin(q)) for q in a], .052"); open(p,'w').write(t)
