p='tools/campus_layout.py'; s=open(p).read()
def r(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:110]); s=s.replace(a,b)
r("[[-44.3, 38.7], [-44.3, 17.6], [-45.5, 16.7], [-84.8, 16.7], [-86.2, 18.2], [-86.4, 26.0], [-86.1, 38.6], [-84.3, 39.6]]","[[-44.3, 38.7], [-44.3, 17.6], [-45.5, 16.7], [-57.0, 16.7]]")      
r("[[-85.0, -16.1], [-45.1, -16.1], [-44.45, -16.8]","[[-46.6, -16.1], [-45.1, -16.1], [-44.45, -16.8]")
r("# along the west walk and round the lawns beside Earl Hall, Mathematics and Lewisohn","# along the west walk and round the lawns beside Earl Hall, Mathematics and Lewisohn; the lawn north of Earl Hall has a low rail on its west side and nothing on the south (drone2 300, April 2026), the one south of it round box bushes (both in src/area_earlcourt.cpp)")
r("hedge([[-83.4, 13.9], [-62.4, 13.9]], 1.0, .95); hedge([[-85.1, -27.0], [-85.1, -42.8]], .95, .95)","hedge([[-85.4, 13.9], [-62.4, 13.9]], 1.0, .95); hedge([[-85.1, -16.6], [-85.1, -42.8]], .95, .95)")
r("hedge([[-58.0, -9.2], [-58.0, -13.3], [-75.4, -13.3], [-75.4, -10.2]], 1.1, 1.0)","hedge([[-58.0, -9.2], [-58.0, -13.3], [-62.6, -13.3]], 1.1, 1.0)")
r("(-71.1, -16.8), (-58.1, -42.9)","(-80.7, -20.0), (-77.8, -12.2), (-67.8, -10.9), (-58.1, -42.9)"); r("(-75.9, 24.0), (-86.6, 32)","(-85.9, 14.8), (-89.2, 14.6), (-86.6, 32)")
r("pt(\"lamp\", x, y, t=\"b\")      # round Earl Hall, Lewisohn and Dodge","pt(\"lamp\", x, y, t=\"b\")      # round Earl Hall, Lewisohn and Dodge\npt(\"lamp\", -71.1, -16.8, t=\"b\", s=.7)      # a low one, April 2026")
r('[(x, 13.0, 7, "Chanticleer Pear|h%.1f" % h) for x, h in ((-86.8, 7.0), (-90.1, 7.6), (-93.0, 6.6), (-95.7, 6.9), (-98.4, 6.4))]','[(x, 13.0, 7, "Chanticleer Pear|h%.1f" % h) for x, h in ((-86.5, 7.9), (-90.3, 7.9), (-92.4, 6.8), (-94.3, 6.0))]')
r('[(x, -11.6, 7, "Chanticleer Pear|h%.1f" % h) for x, h in ((-78.0, 7.2), (-82.3, 6.8), (-86.5, 7.4), (-90.7, 6.7), (-94.9, 7.1))]','[(x, -11.6, 7, "Chanticleer Pear|h%.1f" % h) for x, h in ((-78.6, 10.1), (-81.2, 9.7), (-84.1, 9.4), (-87.2, 9.4), (-90.2, 9.4), (-93.5, 8.4))]')
a='add("lawn", "upper", R(-85.6, -43.4, -44.4, -15.4));'; r(a,'add("ivy", "upper", R(-86.95, 16.7, -85.75, 39.2)); '+a)      # strip of ivy along the rail
open(p,'w').write(s)
p='src/area_earlcourt.cpp'; s=open(p).read()
r("void build(World& w) {","""// a low black rail on the west side of the lawn north of Earl Hall: slim posts with acorn tops two metres apart, two pipes (drone2 300, April 2026)
void lawnRail(World& w) {
    MeshBuilder& m = w.st; m.frame({0, 0, 0}); m.tint = {30, 31, 34}; vec3 last{}; const int N = 12; for (int k = 0; k <= N; k++) { const float t = float(k) / N, y = 15.0f + 23.6f * t, x = -86.0f - .45f * smoothstep(0, .5f, t); const vec3 p{x, y, w.groundZ(x, y)};
        m.cyl(p, p + vec3{0, 0, .84f}, .024f, .024f, 8, M_SASH, false); m.lathe({{.024f, .82f}, {.040f, .835f}, {.040f, .855f}, {.022f, .87f}, {.036f, .895f}, {.042f, .92f}, {.036f, .95f}, {.018f, .985f}, {.004f, 1.03f}}, 10, p, M_SASH);
        if (k) { for (float h : {.40f, .74f}) m.cyl(last + vec3{0, 0, h}, p + vec3{0, 0, h}, .017f, .017f, 7, M_SASH, false); const vec3 u{0, 0, .8f}; for (vec3 v : {last, p, p + u, last, p + u, last + u}) w.colTri.push_back(v); } last = p; } m.tint = {};
    // the call box on the lamp post at the crossing of the walks
    const vec3 c{-89.2f, 14.6f, w.groundZ(-89.2f, 14.6f)}; const float ya = 2.0f; vec3 f{std::cos(ya), std::sin(ya), 0}; m.frame(c + f * .20f, ya + PI / 2); m.tint = {214, 208, 192}; m.box({-.10f, -.07f, 1.28f}, {.10f, .07f, 1.98f}, M_PAINT); m.tint = {176, 30, 32}; for (float s : {-1.f, 1.f}) m.box({s * .101f - .003f, -.05f, 1.34f}, {s * .101f + .003f, .05f, 1.92f}, M_PAINT); m.box({-.075f, -.074f, 1.34f}, {.075f, -.07f, 1.92f}, M_PAINT); m.box({-.075f, .07f, 1.34f}, {.075f, .074f, 1.92f}, M_PAINT); m.tint = {60, 62, 66}; for (float h : {1.40f, 1.86f}) m.box({-.02f, -.16f, h - .015f}, {.02f, -.06f, h + .015f}, M_SASH); m.frame({0, 0, 0}); m.tint = {};
}
void build(World& w) {""")
r("rails(w);\n}","rails(w); lawnRail(w);\n}")
r("    Rng g(388); for (int k = 0; k < 15; k++)","""    // south side, April 2026: a row of round box bushes along the lawn, a gap by the lamp; evergreens and a bare weeping shrub before the granite foot
    { Rng q(411); for (float x = -84.3f; x < -47.4f; x += .86f) { if (x > -76.7f && x < -75.6f) continue; plant(w, "box", x + q.range(-.05f, .05f), -16.1f + q.range(-.08f, .08f), q.range(.47f, .56f), q.range(.78f, .94f), {uint8_t(196 + q.i(24)), 208, 176}); }
      plant(w, "rhodo", -76.6f, -10.9f, 1.0f, 2.1f, {206, 216, 200}); plant(w, "rhodo", -73.2f, -10.6f, 1.1f, 2.2f, {210, 220, 196}); plant(w, "laurel", -65.0f, -9.4f, 1.35f, 4.4f, {214, 220, 190}); plant(w, "rhodo", -63.4f, -10.9f, .9f, 1.5f, {226, 226, 196});
      if (w.proto("shrub_twig1") >= 0) for (int k = 0; k < 4; k++) w.put("shrub_twig1", {-69.7f + .35f * (k & 1), -9.8f - .3f * (k >> 1), w.groundZ(-69.7f, -9.8f) - .03f}, k * 1.7f, 0, 0, {176, 156, 146}, 1.5f + .12f * k, .2f * k); }
    Rng g(388); for (int k = 0; k < 15; k++)""")
open(p,'w').write(s)
