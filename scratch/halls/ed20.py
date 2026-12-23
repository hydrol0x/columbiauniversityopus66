p='src/b_hartley.cpp'; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep('void lounge(World& w, const Hall& h) {','''// Flat roof between the halls: buff coated membrane in sheets (colour from the sunlit corner in the 2024 ortho, the rest lies in shadow there), turned up at the walls under a metal strip, with drains and vents.
// up: which edges run against a wall (1 west, 2 south, 4 east, 8 north)
void flat(World& w, float x0, float x1, float y0, float y1, float z, int up, const std::vector<vec2>& drains, const std::vector<vec3>& vents, const std::function<bool(float, float)>& keep = {}, std::vector<float> bx = {}, std::vector<float> by = {}) {
    MeshBuilder& b = w.st; b.frame({0, 0, 0}); const Tint t{148, 141, 127}, M{150, 152, 152}; auto Z = [&](float x, float y) { float d = 9; for (vec2 q : drains) d = std::min(d, length(vec2{x, y} - q)); return z - .035f * ss(1.6f, .2f, d); };
    halls::sheets(b, x0, x1, y0, y1, Z, t, x1 - x0 > y1 - y0, 1.85f, keep, bx, by); b.tint = halls::dim(t, .93f); const float H = .20f, T = .045f;
    if (up & 1) b.box({x0, y0, z - .05f}, {x0 + T, y1, z + H}, M_PAINT); if (up & 4) b.box({x1 - T, y0, z - .05f}, {x1, y1, z + H}, M_PAINT); if (up & 2) b.box({x0, y0, z - .05f}, {x1, y0 + T, z + H}, M_PAINT); if (up & 8) b.box({x0, y1 - T, z - .05f}, {x1, y1, z + H}, M_PAINT);
    b.tint = M; const float a = H - .03f, c = H + .035f; if (up & 1) b.box({x0, y0, z + a}, {x0 + T + .02f, y1, z + c}, M_SASH); if (up & 4) b.box({x1 - T - .02f, y0, z + a}, {x1, y1, z + c}, M_SASH); if (up & 2) b.box({x0, y0, z + a}, {x1, y0 + T + .02f, z + c}, M_SASH); if (up & 8) b.box({x0, y1 - T - .02f, z + a}, {x1, y1, z + c}, M_SASH);
    for (vec2 q : drains) halls::drain(b, {q.x, q.y, Z(q.x, q.y)}); int k = 0; for (vec3 q : vents) { if (q.z > .3f) halls::hatch(b, {q.x, q.y, z}, q.z, q.z, .42f, {128, 130, 130}, {168, 172, 174}); else if (k++ % 2) halls::goose(b, {q.x, q.y, z}, q.z, .5f, 1.2f * k, {168, 170, 170}); else halls::stack(b, {q.x, q.y, z}, q.z, .55f, {136, 138, 138}); } b.tint = {}; b.frame({0, 0, 0});
}
void lounge(World& w, const Hall& h) {''')
rep('boxW(w, {XB + .3f, h.ySi, 46.0f}, {XM, h.yNi, 46.34f}, M_ROOFTAR, W0, 16); lobby','flat(w, XB + .22f, XM + .02f, h.ySi - .02f, h.yNi + .02f, 46.34f, 14, {{99.7f, yc + 6.4f}, {99.7f, yc - 6.4f}}, {{103.6f, yc + 5.2f, .11f}, {102.9f, yc - 6.6f, .09f}, {103.2f, yc + .6f, .95f}}); lobby')
i=s.index('    boxW(w, {XG + .3f, y0, 46.1f}, {wa, y1, 46.5f}, M_ROOFTAR'); j=s.index('\n',i)
s=s[:i]+'''    flat(w, XG + .10f, XF - .12f, y0 - .02f, y1 + .02f, 46.5f, 10, {{102.6f, YG + 1.9f}, {102.6f, YG - 1.9f}, {113.6f, YG + 1.9f}, {113.6f, YG - 1.9f}}, {{104.6f, YG - 2.6f, .10f}, {111.6f, YG + 2.5f, .08f}, {111.9f, YG - 2.2f, .80f}}, [&](float x, float y) { return !(x > wa && x < wb && (y > wn || y < ws)); }, {wa, wb}, {ws, wn});'''+s[j:]
# wells: real floors with a drain, stone curb kept
rep('b.tint = W0; b.quad({wa, a, 42.7f}, {wa + 1, a, 42.7f}, {wa + 1, e, 42.7f}, {wa, e, 42.7f}, M_ROOFTAR); b.quad({wa, a, 40.1f}, {wb, a, 40.1f}, {wb, e, 40.1f}, {wa, e, 40.1f}, M_CONCRETE);','b.tint = {148, 141, 127}; b.quad({wa, a, 42.7f}, {wa + 1, a, 42.7f}, {wa + 1, e, 42.7f}, {wa, e, 42.7f}, M_PAINT); const float zw = 41.1f; b.tint = {168, 164, 156}; b.quad({wa + 1, a, zw}, {wb, a, zw}, {wb, e, zw}, {wa + 1, e, zw}, M_CONCRETE); halls::drain(b, {wa + 2.2f, (a + e) / 2, zw}); b.tint = STD; for (float y : {a, e}) b.box({wa, y - .02f, 46.5f}, {wb, y + .02f, 46.5f}, M_CONCRETE, 16);')
rep(' b.tint = STD; for (float y : {a, e}) b.box({wa, y - .02f, 46.5f}, {wb, y + .02f, 46.5f}, M_CONCRETE, 16);','')
open(p,'w').write(s)
