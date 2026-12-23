p='src/b_noco.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,('missing',a[:90]); assert n==0 or s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# stone: level joints too, less difference from slab to slab
R("void slabs(Fr& f, const std::vector<vec4>& R, Tint t, float pitch = .95f, float slope = 1.3f) {\n    for (vec4 q : R) { const float x0","void slabs(Fr& f, const std::vector<vec4>& Q, Tint t, float pitch = .95f, float slope = 1.3f) {\n    std::vector<vec4> R; for (vec4 q : Q) for (int k = int(std::floor((q.z - 49.45f) / 1.12f + .01f)); 49.45f + 1.12f * k < q.w - .01f; k++) { const float lo = 49.45f + 1.12f * k, a = std::max(q.z, lo > q.z + .01f ? lo + .004f : q.z), b = lo + 1.12f < q.w - .01f ? lo + 1.116f : q.w; if (b > a + .02f) R.push_back({q.x, q.y, a, b}); }     // cut into courses at the height of the door's head\n    for (vec4 q : Q) f.quad(q.x, q.y, q.z, q.w, .014f, M_PALESTONE, mul(t, .62f));\n    for (vec4 q : R) { const float x0")
R("z1 = q.w; f.quad(x0, x1, z0, z1, .014f, M_PALESTONE, mul(t, .62f)); const int a","z1 = q.w; const int a")
R("Rng g(uint64_t(k + 1000) * 7 + 3); f.on(mul(t, g.range(.90f, 1.06f)));","Rng g(uint64_t(k + 1000) * 7 + uint64_t(z0 * 10) * 131); f.on(mul(t, g.range(.955f, 1.03f)));")
R("GRAN{216, 190, 174}","GRAN{216, 194, 181}")
# colours of the glass
R("SHADE{92, 124, 122}, FRIT{104, 138, 135}","SHADE{98, 132, 137}, FRIT{112, 150, 154}")
R("{180, 202, 195}, false); };","{168, 194, 193}, false); };"); R("0, {180, 202, 195}, false); for (float u","0, {168, 194, 193}, false); for (float u")
# no lamp-lit bays on Broadway and on the return by day
R('"wZwNwwwwo"','"wZwNwwwww"'); R('"oN "','"wN "')
R("const Tint M{206, 207, 208};","const Tint M{226, 229, 232};")
R("MESH{150, 143, 139}","MESH{150, 141, 141}"); R("vec2{106.35f, .02f}","vec2{106.35f, .012f}")
R("{{-100.85f, 140.2f, 109.2f}, {-104.2f, 140.2f, 109.45f}}","{{-100.85f, 140.2f, 109.2f}, {-100.85f, 142.3f, 109.4f}}"); R("{{-100.85f, 140.2f, 108.2f}, {-102.9f, 140.2f, 109.35f}}","{{-100.85f, 140.2f, 108.4f}, {-100.85f, 141.9f, 109.34f}}")
R("mul({84, 100, 92}, q.range(.97f, 1.03f))","mul({102, 114, 106}, q.range(.97f, 1.03f))")
# library: only the tall panes keep their shades, two of the low ones as well
R("const Tint t = mul({122, 150, 150}, q.range(.93f, 1.05f));","const Tint t = mul({130, 146, 143}, q.range(.97f, 1.03f));"); R("const float zb = k == 6 ? 48.9f : k == 3 ? 48.1f : ZF + .34f; r.quad(","const float zb = k == 6 ? 48.9f : ZF + .34f; if (k == 1 || k == 6) r.quad(")
# between Chandler and the foot of the building: a lean-to of glass, the wall of the court behind it
R("    // Pupin: a lower hall to 65.2","""    // foot on Broadway, between this building and Chandler: a glass lean-to with five rafters, a stair behind it, and the stone end of the court under the bridges
    { const float ya = 134.30f, yb = 139.60f, xe = -116.4f, xr = -112.1f, zb = 38.4f, zw = 49.85f, zr = 50.22f, zf = 37.0f; const Tint C{150, 154, 154}; Fr f(w, xe, yb, -PI / 2); const float W = yb - ya, p = W / 5; f.clear(0, W, zb, zw, 0, {176, 188, 184}); MeshBuilder& g = w.gl; g.tint = {176, 190, 188}; g.quad({xe, yb, zw}, {xe, ya, zw}, {xr, ya, zr}, {xr, yb, zr}, M_GLASS); g.tint = {};
      for (int k = 0; k <= 5; k++) { const float u = clampf(p * k, .04f, W - .04f); f.box(u - .035f, u + .035f, -.06f, .05f, zb, zw - .05f, M_SASH, C, 48); vec3 a = f.at(u, -.05f, zw), b = f.at(u, xr - xe, zr); w.st.tint = C; w.st.tube({{a.x, a.y, a.z + .02f}, {b.x, b.y, b.z + .02f}}, .04f, 4, M_SASH); w.st.tint = {}; } for (float z : {zb + .04f, 41.2f, 44.0f, 46.8f, zw - .02f}) f.box(0, W, -.075f, .05f, z - .04f, z + .04f, M_SASH, C, 3); slabs(f, {{0, W, 35.2f, zb}}, GRAN);
      boxW(w, {xr, ya - .3f, zr - .25f}, {-101.6f, yb, zr + .02f}, M_ROOFTAR, {150, 150, 150}); boxW(w, {xe + .05f, ya, zf - .3f}, {-101.6f, yb, zf}, M_SLAB, {150, 148, 144}, 32); boxW(w, {xr - .1f, ya, zf}, {xr, yb, zr - .25f}, M_CONCRETE, {110, 110, 108}, 2 | 48);
      { Fr c(w, 0, 0, 0); for (int h = 0; h < 4; h++) { const float z = zf + 3.0f * h; vec2 a{h & 1 ? xe + .8f : xr - .5f, z}, b{h & 1 ? xr - .5f : xe + .8f, z + 3.0f}; if (z + 3.0f > zw - .4f) break; const float d = h & 1 ? 137.2f : 135.2f; c.bar(a, b, .16f, d, d + 1.5f, M_CONCRETE, {150, 148, 142}, true); c.bar(a + vec2{0, 1.0f}, b + vec2{0, 1.0f}, .025f, d, d + .05f, M_SASH, INK, true); } }
      Fr q(w, -101.55f, yb, -PI / 2); slabs(q, {{0, yb - 134.0f, zr, 58.70f}}, mul(GRAN, .92f), .95f, -1.3f); boxW(w, {-101.5f, 134.0f, 51.24f}, {-101.45f, yb, 58.70f}, M_SASH, {44, 45, 47}, 1); }
    // Pupin: a lower hall to 65.2""")
open(p,'w').write(s)
