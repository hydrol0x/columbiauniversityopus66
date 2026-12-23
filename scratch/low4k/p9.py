def edit(p,rs):
    s=open(p).read()
    for a,b in rs:
        assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
edit('tools/blender/b_low_carving.py',[('vg = mat("VERDIGRIS", (196, 226, 214)); md = mat("VERDIGRIS", (150, 186, 170)); dk = mat("VERDIGRIS", (62, 76, 70))','vg = mat("VERDIGRIS", (206, 200, 200)); md = mat("VERDIGRIS", (160, 166, 160)); dk = mat("VERDIGRIS", (84, 90, 88))'),
 ('mat("VERDIGRIS", (96, 124, 112))','mat("VERDIGRIS", (104, 112, 108))'),('gr = mat("VERDIGRIS", (176, 208, 196))','gr = mat("VERDIGRIS", (186, 184, 183))')])
edit('src/b_low.cpp',[('return mixf(1.f, .42f, ease(55.f, 60.6f, p.z));','return mixf(1.f, .40f, ease(52.6f, 60.4f, p.z));'),
 ('TC{224, 224, 232}','TC{204, 203, 211}'),
 ('{.10f, .38f}, {-.3f, .385f}}, z4, GS, TC);','{.10f, .38f}, {-.3f, .385f}}, z4, GS, inkOf(TC, .66f));'),
 ('return 1 - .45f * smoothstep(.45f, .8f, noise2(x * .9f + 3 * k, 8) * .7f + .35f * runs(x, h, .6f)) * h * h; });','return 1 - .22f * h * h - .50f * smoothstep(.40f, .75f, noise2(x * .9f + 3 * k, 8) * .7f + .35f * runs(x, h, .6f)) * h * h; });'),
 ('m.tint = {168, 166, 164}; m.lathe(p1','m.tint = {154, 157, 163}; m.lathe(p1'),
 ('m.frame({0, 0, 0}); m.tint = {214, 214, 212};','m.frame({0, 0, 0}); m.tint = {252, 254, 255};'),
 ('const float q = t.b == TW.b ? .4f : 1;','const float q = t.b == TW.b || f.o.y < -28.5f ? .4f : 1;')])
