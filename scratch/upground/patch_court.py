import re
f='tools/campus_layout.py'; s=open(f).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('def z_avery(x, y):  return lerp(y, [58.6, 64.2], [46.1, 46.28])   # walks round the Avery-Fayerweather court',
    'def z_avery(x, y):  return lerp(y, [20, 24, 32, 40.3, 48.6, 56.5, 58.6, 64.2], [46.0, 46.05, 46.14, 46.23, 46.14, 46.05, 46.09, 46.28])   # walks round the Avery-Fayerweather court, crowned at its middle (lidar)')
for k,(a,b) in enumerate((('46.25','46.21'),('46.40','46.37'),('46.55','46.53'),('46.70','46.69'))): rep(f'def z_ct{k+1}(x, y):    return {a}',f'def z_ct{k+1}(x, y):    return {b}')
rep('def z_ct4(x, y):    return 46.69\n','def z_ct4(x, y):    return 46.69\ndef z_avdoor(x, y): return 46.50             # the landings before Avery\'s two glazed doors, two risers above the walk\n')
i=s.index('add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5))'); j=s.index('add("brick", "schm", R(72.6, 64.2, 118, 76.3))')
s=s[:i]+'''add("courtbrick", "avery", R(72.6, 19.4, 100.4, 63.5)); add("palestone", "avery", R(72.6, 19.4, 100.4, 20.05))
for y in (23.1, 28.0, 32.5, 37.85, 42.75, 48.1, 52.6, 57.5): add("palestone", "avery", R(72.6, y - .24, 100.4, y + .24))
add("palestone", "avery", R(72.6, 60.42, 100.4, 61.38)); add("palestone", "avery", R(72.6, 63.62, 100.4, 64.58))      # each with a slot drain along its middle (tour 802, 806)
for x in (76.3, 96.5): add("palestone", "avery", R(x - .3, 20, x + .3, 60.2))
for x in (81.5, 91.1): add("palestone", "avery", unary_union([R(x - .25, 57.7, x + .25, 60.2), R(x - .25, 20, x + .25, 22.9)]))
# five risers 1.1 m apart; the two lowest treads run on in front of the planters' ends to the low beds (806, 828, lidar)
for k, z in enumerate(("ct1", "ct2", "ct3", "ct4")): h = 5.15 if k < 2 else 3.2; add("courtbrick", z, ns(R(86.3 - h, 52.8, 86.3 + h, 57.2 - 1.1 * k)))
add("courtbrick", "avdoor", ns(R(72.6, 43.0, 76.1, 46.4)))
add("courtbrick", "court", unary_union([R(81.3, 27.8, 91.3, 52.8), R(72.6, 37.6, 91.9, 43.0)]))
for y in (32.5, 48.1): add("palestone", "court", R(81.3, y - .24, 91.3, y + .24))
for y in (37.85, 42.75): add("palestone", "court", R(76.6, y - .25, 91.6, y + .25))
add("palestone", "court", R(91.05, 37.6, 91.55, 43.0)); add("palestone", "court", ns(R(83.1, 52.1, 89.5, 52.52)))      # a pale strip behind the nosing at the head of each flight (842, 856)
'''+s[j:]
rep('stair((72.7, 44.2, 78.4, 45.9), "S", 46.1, 46.85, "brick"); stair((72.7, 34.7, 78.4, 36.4), "N", 46.1, 46.85, "brick"); stair((91.6, 35.9, 93.3, 43.3), "W", 46.1, 46.85, "brick")',
    'stair((76.4, 43.0, 78.88, 44.5), "S", "avery", 46.85, "brick"); stair((76.4, 36.1, 78.88, 37.6), "N", "avery", 46.85, "brick"); stair((91.9, 37.6, 93.45, 43.0), "W", "avery", 46.85, "brick")\n'
    'stair((72.7, 46.4, 76.1, 47.0), "S", "avery", 46.50, "brick"); stair((72.7, 33.6, 76.1, 34.2), "N", "avery", 46.50, "brick")      # up to Avery\'s doors (800, 870)')
open(f,'w').write(s)

f='src/area_chapelcourt_grounds.cpp'; s=open(f).read()
i=s.index('    // the four planted corners;'); j=s.index('    // south edge: chained posts on the pale kerb')
new=r'''    // The four planted corners mirror about both axes, x 86.3 and y 40.3: each has a block by the steps to its side, a strip behind it, an arm towards the middle and a long block
    // that ends beside the broad steps. A low bed wraps its outer end. Outlines from the 2017 lidar, heights from seconds 806 to 850.
    const vec2 hi[] = {{5.1f, 2.7f}, {7.65f, 2.7f}, {7.65f, 8.3f}, {5.2f, 8.3f}, {5.2f, 14.7f}, {3.15f, 14.7f}, {3.15f, 11.7f}, {1.0f, 11.7f}, {1.0f, 8.45f}, {3.25f, 8.45f}, {3.25f, 4.95f}, {5.1f, 4.95f}}, lo[] = {{4.88f, 7.98f}, {7.75f, 7.98f}, {7.75f, 16.8f}, {5.15f, 16.8f}, {5.15f, 14.38f}, {4.88f, 14.38f}};
    for (int q = 0; q < 4; q++) { const float ex = q & 1 ? 1.f : -1.f, ey = q & 2 ? 1.f : -1.f; auto put = [&](const vec2* a, int n, float zt) { std::vector<vec2> p; for (int k = 0; k < n; k++) p.push_back({86.3f + ex * a[k].x, YC + ey * a[k].y}); if (ex * ey < 0) std::reverse(p.begin(), p.end()); planter(w, p, zt, ZL - .2f); }; put(hi, 12, ZW); put(lo, 6, ZB); }
    auto P = [&](const char* n, float x, float y, float r, float h, Tint t = {255, 255, 255}) { plant(w, n, x, y, r, h, t, ZW - .1f); }; auto B = [&](float x0, float y0, float x1, float y1, float wd, float h) { plantRow(w, "block", {x0, y0}, {x1, y1}, wd, h, {250, 252, 235}, ZW - .12f); }; auto F = [&](const char* n, float x, float y, float r, float h, Tint t = {255, 255, 255}) { plant(w, n, x, y, r, h, t, ZB - .1f); };
    // the beds plant by plant, read off seconds 798, 800, 806, 826 to 832, 838 to 852 and 870: north-west, north-east, south-west, south-east
    const Tint STRAW{242, 230, 236}, RUST{222, 192, 204}, MAROON{198, 158, 178}, LEMON{238, 240, 216}, MAUVE{214, 200, 204}, DEEP{205, 215, 205}, LIME{255, 255, 205};
    B(81.4f, 54.05f, 82.9f, 54.05f, 1.5f, .87f); P("yew", 82.0f, 51.9f, 1.15f, 1.38f); P("hydrangea", 81.6f, 50.2f, .5f, .8f); P("fall", 83.0f, 50.5f, .8f, 1.45f, STRAW); P("fall", 84.3f, 51.0f, .42f, .72f, RUST); P("rhodo", 83.6f, 49.6f, .48f, .58f, {230, 225, 190}); P("strap", 84.8f, 50.3f, .52f, .52f, LIME); P("strap", 84.7f, 51.2f, .5f, .5f, LIME); P("haze", 81.3f, 48.0f, .75f, .55f, MAUVE); P("yew", 82.3f, 46.2f, .75f, .68f); P("yew", 80.4f, 47.2f, .85f, .95f); P("box", 79.6f, 47.9f, .62f, .80f, DEEP); B(79.2f, 44.1f, 80.9f, 44.1f, 1.7f, .80f); P("strap", 80.9f, 45.5f, .5f, .55f, {225, 240, 225}); P("cover", 82.5f, 47.1f, .5f, .16f); P("strap", 82.6f, 48.2f, .4f, .4f); P("cover", 81.3f, 46.0f, .5f, .16f); P("canes", 82.2f, 49.1f, .4f, 1.05f);
    B(89.7f, 54.05f, 91.2f, 54.05f, 1.5f, .87f); P("juniper", 90.0f, 52.7f, .5f, .42f); P("yew", 90.4f, 50.6f, 1.15f, 1.60f, DEEP); P("box", 90.6f, 47.2f, 1.10f, 1.40f, LIME); P("yew", 92.9f, 46.4f, 1.0f, 1.36f); P("yew", 92.8f, 47.7f, .95f, 1.60f); B(91.8f, 44.1f, 93.6f, 44.1f, 1.7f, .88f); P("rhodo", 91.6f, 48.1f, .55f, 1.2f, {215, 209, 187}); P("canes", 91.7f, 46.1f, .3f, .8f); P("strap", 90.7f, 45.6f, .36f, .42f); P("strap", 90.0f, 45.6f, .34f, .36f, LIME); P("yew", 87.9f, 50.0f, .62f, .80f, DEEP); P("fall", 88.2f, 51.0f, .55f, 1.22f, STRAW); P("nandina", 89.2f, 50.9f, .5f, 1.28f, {176, 161, 144}); P("fall", 88.8f, 50.0f, .42f, .8f, LEMON); P("strap", 87.7f, 51.4f, .45f, .5f, LIME);
    B(81.4f, 26.55f, 82.9f, 26.55f, 1.5f, 1.0f); P("spirea", 81.9f, 28.4f, .62f, .85f, RUST); P("azalea", 81.9f, 29.9f, .8f, 1.32f, {255, 225, 205}); P("haze", 82.3f, 31.6f, 1.0f, 1.7f, MAUVE); P("haze", 83.7f, 30.4f, .8f, 1.2f, {180, 156, 156}); P("yew", 79.9f, 33.0f, .9f, 1.1f, DEEP); P("yew", 82.2f, 34.6f, .8f, .72f); P("laurel", 80.9f, 33.9f, .7f, .95f, {240, 240, 200}); P("yew", 84.5f, 30.0f, .5f, .6f); P("strap", 84.7f, 29.2f, .55f, .7f, LIME); P("strap", 83.6f, 29.2f, .5f, .7f, LIME); P("strap", 82.6f, 33.2f, .4f, .4f); P("cover", 81.2f, 35.1f, .5f, .16f); P("juniper", 84.9f, 31.1f, .5f, .35f); B(79.2f, 36.5f, 80.9f, 36.5f, 1.7f, .82f);
    B(89.7f, 26.55f, 91.2f, 26.55f, 1.5f, 1.0f); B(91.8f, 36.5f, 93.6f, 36.5f, 1.7f, .94f); P("yew", 93.0f, 34.2f, 1.15f, 1.62f); P("canes", 91.2f, 34.7f, .40f, 1.12f, {200, 175, 159}); P("box", 90.4f, 34.4f, .72f, .72f, {225, 225, 195}); P("strap", 91.0f, 35.2f, .42f, .46f, LIME); P("strap", 90.0f, 33.4f, .42f, .46f, LIME); P("box", 91.7f, 33.6f, .60f, 1.0f, LIME); P("rhodo", 92.6f, 32.8f, .95f, 1.56f, {238, 240, 205}); P("spirea", 90.7f, 32.0f, .74f, .92f, LEMON); P("nandina", 90.9f, 30.3f, .52f, 1.36f, {176, 147, 143}); P("nandina", 90.8f, 29.2f, .42f, 1.2f, MAROON); P("fall", 89.3f, 30.6f, .9f, 1.5f, {186, 176, 144}); P("nandina", 89.7f, 29.4f, .6f, 1.62f, {168, 139, 126}); P("strap", 88.5f, 31.2f, .5f, .85f, {225, 240, 225}); P("yew", 88.0f, 30.7f, .6f, .56f, DEEP); P("juniper", 87.8f, 29.4f, .75f, .5f); P("yew", 88.9f, 29.3f, .5f, .75f, DEEP);
    // low beds: wide spreading yews at the corners by the steps, low ones and bare twigs along the walks (830, 840), clipped domes in the south-west (870)
    F("yew", 79.95f, 55.7f, 1.45f, 1.25f, DEEP); F("yew", 79.7f, 53.2f, 1.2f, 1.1f, DEEP); F("rhodo", 80.2f, 51.3f, .7f, 1.0f); F("yew", 79.7f, 49.9f, .85f, .7f, DEEP);
    F("yew", 92.7f, 55.6f, 1.5f, 1.2f, DEEP); F("haze", 92.7f, 53.1f, .95f, 1.15f, MAUVE); F("yew", 93.0f, 51.0f, 1.1f, .85f, DEEP); F("yew", 92.6f, 49.6f, .6f, .7f, DEEP);
    F("box", 79.85f, 24.5f, 1.0f, 1.12f); F("box", 79.5f, 26.2f, .85f, 1.02f, DEEP); F("box", 80.4f, 25.7f, .7f, .9f); F("azalea", 79.9f, 28.0f, .8f, 1.3f, {240, 225, 205}); F("box", 79.6f, 29.7f, .8f, .8f, DEEP); F("juniper", 79.9f, 31.2f, .8f, .5f);
    F("yew", 92.8f, 24.9f, 1.5f, 1.35f, DEEP); F("yew", 93.0f, 27.4f, 1.0f, .8f, DEEP); F("juniper", 92.8f, 29.2f, .9f, .6f); F("yew", 93.0f, 31.0f, .75f, .65f, DEEP);
    for (int s = -1; s <= 1; s += 2) { auto Y = [&](float y) { return s > 0 ? y : 2 * YC - y; };
        for (int e = -1; e <= 1; e += 2) { auto X = [&](float d) { return 86.3f + e * d; }; const float ye = s > 0 ? PI : 0, yi = e > 0 ? -PI / 2 : PI / 2;      // lights in the ends and the inner sides of the long blocks and in the ends of the arms
            stepLight(w, {X(4.25f), Y(55.0f)}, 46.86f, ye); stepLight(w, {X(3.15f), Y(54.1f)}, 46.95f, yi); stepLight(w, {X(3.15f), Y(52.9f)}, 47.10f, yi); for (float d : {1.45f, 2.6f}) stepLight(w, {X(d), Y(52.0f)}, 47.16f, ye); stepLight(w, {X(4.3f), Y(45.25f)}, 47.12f, s > 0 ? 0 : PI); }
        // tables in the bays
        w.put("strap_table", {82.3f, Y(44.05f), ZC}, .3f + s * .1f); w.put("strap_table", {90.2f, Y(44.1f), ZC}, .2f - s * .3f); lamp(w, 96.5f, Y(48.1f)); lamp(w, 96.5f, Y(52.6f));
        // brick faces of the broad steps, of the landings before Avery's doors and of the raised court beside them
        MeshBuilder& m = w.st; m.tint = {150, 118, 118}; const float zs[6] = {46.05f, 46.21f, 46.37f, 46.53f, 46.69f, 46.85f}; for (int k = 0; k < 5; k++) { const float h = k < 2 ? 5.1f : 3.2f, y = Y(57.2f - 1.1f * k); m.frame({86.3f + s * h, y + s * .012f, 0}, s > 0 ? PI : 0); m.quad({0, 0, zs[k] - .03f}, {2 * h, 0, zs[k] - .03f}, {2 * h, 0, zs[k + 1] - .002f}, {0, 0, zs[k + 1] - .002f}, M_BRICK_HALL); } m.frame({0, 0, 0});
        const float ya = std::min(Y(43.0f), Y(44.55f)), yb = std::max(Y(43.0f), Y(44.55f)), yc = std::min(Y(43.0f), Y(46.98f)), yd = std::max(Y(43.0f), Y(46.98f)); m.tint = {150, 118, 118}; m.box({76.08f, yc, 46.0f}, {76.12f, yd, 46.496f}, M_BRICK_HALL, 16); m.tint = CLAY; m.box({76.1f, ya, 46.0f}, {76.4f, yb, 46.87f}, M_STACKBRICK, 16); m.box({72.6f, Y(43.0f) - .015f, 46.4f}, {76.4f, Y(43.0f) + .015f, 46.87f}, M_STACKBRICK, 16); m.tint = {};
        for (float x : {73.3f, 75.95f}) stairRail(w, {x, Y(46.2f), 46.5f}, {x, Y(47.1f), ZL + .05f}); }      // rails on the two steps up to the doors (800, 870)
    w.put("cart_bin", {77.35f, 39.6f, ZC}, PI / 2, 0, 0, {12, 40, 24}); w.put("cart_bin", {77.35f, 40.35f, ZC}, PI / 2, 0, 0, {46, 50, 58}); w.put("cart_bin", {77.35f, 41.1f, ZC}, PI / 2, 0, 0, {12, 32, 90}); w.put("cart_bin", {89.0f, 45.8f, ZC}, 0, 0, 0, {24, 104, 56}, .95f);
    for (float y : {38.35f, 40.3f, 42.25f}) stairRail(w, {91.75f, y, ZC}, {93.6f, y, w.groundZ(93.6f, y)});
    auto G = [&](float x, float y) { return w.groundZ(x, y); };
    skylight(w, 99.7f, 96.53f, 37.72f, 43.80f, ZL - .1f, 49.67f, false); railFence(w, {96.40f, 37.6f}, {96.40f, 43.94f}, G(96.f, 40.7f)); railFence(w, {96.42f, 43.94f}, {99.6f, 43.94f}, G(96.f, 43.9f)); railFence(w, {99.6f, 37.6f}, {96.42f, 37.6f}, G(96.f, 37.6f)); railFence(w, {99.55f, 32.5f}, {99.55f, 37.4f}, G(96.f, 35.f)); railFence(w, {99.55f, 44.1f}, {99.55f, 47.9f}, G(96.f, 46.f));
    for (int k = 0; k < 3; k++) w.put("trash_campus", {98.0f + k * .82f, 43.75f, G(98.f, 43.75f)}, PI); w.put("strap_table", {99.0f, 46.6f, G(99.f, 46.6f)}, .2f); w.put("strap_table", {75.4f, 56.0f, G(75.4f, 56.f)}, .3f);
'''
s=s[:i]+new+s[j:]
a=s.index('    for (vec3 t : {vec3{91.6f, 47.4f, 7}'); b=s.index('\n',a)
s=s[:a]+'''    // eight slim trees, a pair in each corner (804, 806, 820, 826, 844, 870)
    for (vec3 t : {vec3{82.2f, 52.9f, 6}, vec3{90.5f, 52.9f, 6}, vec3{82.2f, 27.9f, 6}, vec3{90.4f, 27.9f, 5}, vec3{80.1f, 45.7f, 3.5f}, vec3{92.3f, 45.6f, 3.5f}, vec3{80.1f, 34.9f, 3.5f}, vec3{92.1f, 34.9f, 4}}) w.trees.push_back({{t.x, t.y, ZW - .1f}, t.z * .0254f, "Yoshino Cherry"});'''+s[b:]
s=s.replace('ZW = 47.43f, ZE = 47.20f, YC = 40.3f;      // walk, raised court, planter tops, axis of symmetry','ZW = 47.30f, ZB = 46.55f, YC = 40.3f;      // walk, raised court, tops of the planters and of the low beds, axis of symmetry')
open(f,'w').write(s)
f='src/b_avery.cpp'; s=open(f).read(); assert s.count('46.88f')==2; s=s.replace('46.88f','46.60f'); s=s.replace('pane(w, f, x, YWIN + .06f, RW, 46.9f, ZS, true)','pane(w, f, x, YWIN + .06f, RW, 46.62f, ZS, true)').replace('const float za = 46.9f + .29f * j','const float za = 46.6f + .305f * j').replace('zb = za + .29f; size_t v0 = b.v.size(); b.tint = {206, 188, 134}','zb = za + .305f; size_t v0 = b.v.size(); b.tint = {206, 188, 134}'); open(f,'w').write(s)
f='src/area_benches.cpp'; s=open(f).read()
for a,b in (('{"cu_strap_long", 84.5f, 31.5f, 180, 46.85f}','{"cu_strap_long", 84.3f, 32.25f, 180, 46.85f}'),('{"cu_strap_long", 88.5f, 32.2f, 180, 46.85f}','{"cu_strap_long", 88.4f, 32.25f, 180, 46.85f}'),('{"cu_strap_long", 84.0f, 49.05f, 0, 46.85f}','{"cu_strap_long", 84.1f, 48.35f, 0, 46.85f}'),('{"cu_strap_long", 88.0f, 49.05f, 0, 46.85f}','{"cu_strap_long", 88.2f, 48.35f, 0, 46.85f}')): assert a in s; s=s.replace(a,b)
open(f,'w').write(s)
