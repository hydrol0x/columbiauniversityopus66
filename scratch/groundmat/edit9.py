def ed(p,reps,n=1):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==n,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/world.cpp',[("{M_HEX, 1.4245f, 1, 0, 1.f, .882f, .864f, .824f, 9}","{M_HEX, 1.4245f, 1, 0, 1.f, .84f, .84f, .79f, 9}"),("{M_ASPHALT, 2.6f, 1, 0, 1, 1.25f, 1.25f, 1.26f, 9}","{M_ASPHALT, 2.6f, 1, 0, 1, 1.05f, .97f, .90f, 9}"),("{M_SIDEWALK, 2.2f, 1, 0, 1, 1.05f, 1.08f, 1.12f, 9}","{M_SIDEWALK, 2.2f, 1, 0, 1, 1.31f, 1.27f, 1.25f, 9}"),
 ("{M_BARK_ROUGH, 1.1f, 1, 0, 1, 1.15f, 1.1f, 1.1f, 0}","{M_BARK_ROUGH, 1.1f, 1, 0, 1, 1.35f, 1.42f, 1.42f, 0}"),("0, 1, 2.8f, 2.2f, 2.8f, 6}","0, 1, 2.65f, 2.25f, 3.3f, 6}"),("/* BURLAP */ {M_PAINT, .8f, -.95f, 0, .5f, .9f, .9f, .9f, 0}","/* BURLAP */ {M_PAINT, .8f, -.95f, 0, .5f, .56f, .65f, .80f, 0}")])
ed('src/b_planting.cpp',[("m.tint = {uint8_t(128 + g.i(18)), uint8_t(96 + g.i(12)), uint8_t(92 + g.i(12))};","m.tint = {uint8_t(178 + g.i(18)), uint8_t(162 + g.i(16)), uint8_t(188 + g.i(16))};"),(", M_GRAVEL); float ph",", M_LITTER); float ph"),("q.x, q.y, M_GRAVEL); }","q.x, q.y, M_LITTER); }")])
ed('src/trees.cpp',[("sz = l ? .27f : g.range(.15f, .21f)","sz = l ? .27f : g.range(.18f, .25f)"),('scatter(w, "ivy", 12.f, {"ivy_tuft"}','scatter(w, "ivy", 14.f, {"ivy_tuft"}')])
ed('tools/cook_ground.py',[("mm, 1024, 44, .90, 62, (.105, .150, .050), .6)","mm, 1024, 25, .98, 62, (.105, .150, .050), .6)"),("mm, 1024, 46, .92, 61, (.103, .094, .051))","mm, 1024, 46, .92, 61, (.099, .096, .060))")])
