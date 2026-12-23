def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:110]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/world.cpp',[("0, 1, 2.65f, 2.25f, 3.3f, 6}","0, 1, 2.45f, 2.40f, 2.7f, 6}")])
ed('src/trees.cpp',[("0, 0, {uint8_t(p.z > 48.5f && p.x > 118 && p.x < 205 ? b * .7f : b), b, b}, g.range(s0, s1) * sz","0, 0, tn, g.range(s0, s1) * sz"),
 ("if (kerb) p.z += .06f; } uint8_t b = uint8_t(205 + g.i(50)); w.put(","if (kerb) p.z += .06f; } else if (w.groundZ(p.x, p.y) > p.z + .008f) continue;      // paving lies over the grass here\n        uint8_t b = uint8_t(205 + g.i(50)); Tint tn{b, b, b}; if (p.z > 48.5f && p.x > 118 && p.x < 205) tn = bed < 0 ? Tint{uint8_t(b * .80f), uint8_t(b * .94f), uint8_t(b * .66f)} : Tint{uint8_t(b * .7f), b, b}; w.put(")])
ed('tools/cook_ground.py',[("mm, 1024, 46, .92, 61, (.099, .096, .060))","mm, 1024, 46, .92, 61, (.092, .103, .049))")])
