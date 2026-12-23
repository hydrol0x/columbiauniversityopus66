import re
def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        assert s.count(a)==1,(p,s.count(a),a[:100]); s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/world.h',[("M_COPPERDARK, M_JURA, M_COUNT","M_COPPERDARK, M_JURA, M_HEDGE, M_COUNT"),
 ("extern const char* kLayerName[M_LAYERS]; extern const float kDepth[M_LAYERS];","enum { L_HEDGE = M_LAYERS, N_LAYERS };      // texture layers added later: models store material numbers, so nothing may be inserted before M_IRON\nextern const char* kLayerName[N_LAYERS]; extern const float kDepth[N_LAYERS];")])
ed('src/world.cpp',[("const char* kLayerName[M_LAYERS]","const char* kLayerName[N_LAYERS]"),('"wood", "terracotta"};','"wood", "terracotta", "hedge"};'),
 ("{M_HERRINGBONE, 1.75f, 1, 0, 1.1f,","{M_HERRINGBONE, 1.5026f, 1, 0, 1.f,"),("{M_HEX, 1.72f, 1, 0, 1.1f,","{M_HEX, 1.4245f, 1, 0, 1.f,"),("{M_ASPHALT, 4.f,","{M_ASPHALT, 2.6f,"),("{M_SIDEWALK, 4.4f,","{M_SIDEWALK, 2.2f,"),
 ("{M_BARK_SMOOTH, 1.1f,","{M_BARK_SMOOTH, 1.0f,"),("{M_HERRINGBONE, 1.75f, 1, 0, 1, 1.0f, 3.0f, 3.8f, 9}","{M_HERRINGBONE, 1.5026f, 1, 0, 1, 1.0f, 3.0f, 3.8f, 9}"),("{M_SIDEWALK, 3.4f, .9f,","{M_SIDEWALK, 1.7f, .9f,"),("{M_ASPHALT, 5.f, 1, 0, .8f,","{M_ASPHALT, 3.2f, 1, 0, .8f,"),
 ("/* JURA */ {M_LIMESTONE, 2.8f, .9f, 0, .8f, 1.04f, 1.12f, 1.32f, 9},","/* JURA */ {M_LIMESTONE, 2.8f, .9f, 0, .8f, 1.04f, 1.12f, 1.32f, 9}, /* HEDGE */ {Mat(L_HEDGE), .9f, 1, 0, 1, 1, 1, 1, 6},"),
 ("const float kDepth[M_LAYERS]","const float kDepth[N_LAYERS]"),(".022f, .012f, .035f, .008f, .035f, .055f, .022f, .012f, .0f, .055f, .030f, .0f, .0f, .0f};",".022f, .014f, .024f, .008f, .018f, .055f, .026f, .014f, .0f, .055f, .030f, .0f, .0f, .0f, .042f};")])
s=open('src/render.cpp').read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
r1("for (int k = 0; k < M_LAYERS; k++) { snprintf(b, sizeof b, \"assets/textures/%02d_%s_c.jpg\"","for (int k = 0; k < N_LAYERS; k++) { snprintf(b, sizeof b, \"assets/textures/%02d_%s_c.jpg\"")
r1('"leaf4_autumn", "leaf5_magnolia"}','"leaf4_autumn", "leaf5_magnolia", "leaf6_yew", "leaf7_ivy"}')
r1('IVY=%d,LEAFM=%d;\\n"','IVY=%d,LEAFM=%d,HERRING=%d,HEXP=%d,PAVERM=%d,ASPH=%d,WALKM=%d;\\n"'); r1("M_LAWN, M_IVY, M_LEAF);","M_LAWN, M_IVY, M_LEAF, M_HERRINGBONE, M_HEX, M_PAVER, M_ASPHALT, M_SIDEWALK);")
open('src/render.cpp','w').write(s)
s=open('src/bake.cpp').read(); assert s.count("M_LAYERS")==2; s=s.replace("M_LAYERS","N_LAYERS"); open('src/bake.cpp','w').write(s)
