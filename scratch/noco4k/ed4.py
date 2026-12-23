p='src/b_noco.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:90]); assert n==0 or s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
R("SHADE{78, 152, 158}, FRIT{96, 172, 178}","SHADE{88, 160, 165}, FRIT{104, 178, 183}")
R("bl = 1.12f;","bl = 1.34f;")
R("// each side: a blank panel at Chandler, three panes in white bars, joints through the bands above and below, a dark slot along the lower band","// each side: a blank panel at Chandler, joints through the bands above and below, a dark slot along the lower band; three panes in white bars towards the campus, dark louvres towards Broadway")
R("pw = (p1 - p0) / 3; f->clear(p0, p1, g0, g1, 0, {168, 194, 193}, false); f->put(\"nc_tint\", p0, p1, g1 - .34f, g1 - .02f, -.004f, mul(FRIT, .92f));","pw = E ? 1.335f : (p1 - p0) / 3; if (E) { f->clear(p0, p1, g0, g1, 0, {168, 194, 193}, false); f->put(\"nc_tint\", p0, p1, g1 - .34f, g1 - .02f, -.004f, mul(FRIT, .92f)); } else { f->quad(p0, p1, g0, g1, .02f, M_SASH, {40, 42, 44}); r.quad(f->at(p1, .05f, g0), f->at(p0, .05f, g0), f->at(p0, .05f, g1), f->at(p1, .05f, g1), M_SASH, {112, 118, 120}); const int nb = int((g1 - g0) / .17f); for (int i = 0; i < nb; i++) f->box(p0, p1, -.10f, .0f, g0 + .17f * i + .03f, g0 + .17f * i + .09f, M_SASH, {120, 124, 126}, 3 | 8); }")
R("const float u = clampf(p0 + pw * i, .05f, l - .05f); f->box(u - .045f, u + .045f, -.05f, .03f, g0, g1, M_SASH, MUL, NOB | 48); }","const float u = clampf(i < 3 ? p0 + pw * i : p1, .05f, l - .05f); f->box(u - .045f, u + .045f, E ? -.05f : -.12f, .03f, g0, g1, M_SASH, MUL, NOB | 48); }")
R("const float h = k ? 1.05f : 1.25f; if (E) r.bar(*f, {1.6f, g0 - .1f}, {l - .02f, g0 + h}, .26f, .5f, .8f, STEEL, true); else r.bar(*f, {l - 1.6f, g0 - .1f}, {.02f, g0 + h}, .26f, .5f, .8f, STEEL, true); }","const float h = k ? 1.05f : 1.25f; if (E) { r.day = .75f; r.bar(*f, {1.6f, g0 - .1f}, {l - .02f, g0 + h}, .26f, .5f, .8f, {255, 255, 255}, true); r.day = .42f; } }")
open(p,'w').write(s)
