import re
f='src/area_northplaza.cpp'; s=open(f).read()
i=s.index('// rain-streaked board-marked concrete on the right of a -> b'); j=s.index('// raking black rail on brackets along a wall')
new='''// rain-streaked concrete on the right of a -> b: one smooth sheet, stains in soft vertical runs of three widths, dark under the rim and thinning downwards, brown at the foot (496, 500)
void stained(World& w, vec2 a, vec2 b, float z0a, float z0b, float z1a, float z1b, Tint base, float stain, uint64_t seed) {
    auto& m = w.st; const vec2 d = (b - a) * (1 / length(b - a)); const float L = length(b - a); const vec2 o{d.y * .004f, -d.x * .004f}; m.frame({0, 0, 0});
    auto rnd = [&](int k, int s) { Rng g(seed * 977 + uint64_t(k + 64) * 131 + uint64_t(s) * 7919); g.f(); return g.f(); }; auto noise = [&](float x, float p, int s) { x /= p; const int k = int(std::floor(x)); float t = x - k; t = t * t * (3 - 2 * t); return mixf(rnd(k, s), rnd(k + 1, s), t); };
    const float V[] = {0, .09f, .24f, .45f, .72f, 1}; const int n = std::max(1, int(L / .085f + .5f));
    auto col = [&](float x, float v) { const float wide = clampf(noise(x, .95f, 1) * 2.1f - .75f, 0, 1), mid = clampf(noise(x, .30f, 2) * 2.4f - 1.1f, 0, 1), fine = noise(x, .10f, 3), reach = .30f + .75f * noise(x, .42f, 4), run = clampf(1 - v / reach, 0, 1);
        const float dk = stain * ((.75f * wide + .55f * mid) * (.18f + .95f * run) + .22f * (fine - .4f) + .30f * (noise(x + v * 1.7f, .23f, 5) - .5f)), br = stain * .5f * clampf(v * 1.6f - .7f, 0, 1) * noise(x, .37f, 6), k = clampf(1.02f - dk, .30f, 1.12f); return Tint{uint8_t(clampf(base.r * k, 0, 255)), uint8_t(clampf(base.g * k * (1 - .10f * br), 0, 255)), uint8_t(clampf(base.b * k * (1 - .32f * br), 0, 255))}; };
    for (int i = 0; i < n; i++) { const float t0 = float(i) / n, t1 = float(i + 1) / n; const vec2 p = a + d * (L * t0) + o, q = a + d * (L * t1) + o; const float la = mixf(z0a, z0b, t0), lb = mixf(z0a, z0b, t1), ha = mixf(z1a, z1b, t0), hb = mixf(z1a, z1b, t1);
        for (int r = 0; r < 5; r++) { const float u = V[r], v = V[r + 1]; const size_t at = m.v.size(); m.quad({p.x, p.y, mixf(ha, la, v)}, {q.x, q.y, mixf(hb, lb, v)}, {q.x, q.y, mixf(hb, lb, u)}, {p.x, p.y, mixf(ha, la, u)}, M_CONCRETE); const Tint c[4] = {col(L * t0, v), col(L * t1, v), col(L * t1, u), col(L * t0, u)}; for (int k = 0; k < 4; k++) { auto& z = m.v[at + size_t(k)]; z.c[0] = c[k].r; z.c[1] = c[k].g; z.c[2] = c[k].b; } } }
}
'''
s=s[:i]+new+s[j:]
a='{{xb, 125.0f}, {xa, 124.3f}, 48.05f}}, false, 46.0f, 37.0f, M_PAINT, G, C, {250, 250, 244}); stained(w, {xb, y1 + .62f}, {xb, 125.0f}, 46.85f, 46.95f, 48.03f, 48.03f, G, .45f, 41);'
assert s.count(a)==1
s=s.replace(a,'{{xb, 124.02f}, {xa, 124.02f}, 48.05f}}, false, 46.0f, 37.0f, M_PAINT, G, C, {250, 250, 244}); stained(w, {xb, y1 + .62f}, {xb, 124.02f}, 46.85f, 46.94f, 48.03f, 48.03f, G, .45f, 41);')
a='rim(w, {{{xb, 125.0f}, {xa, 124.3f}, 48.05f}, {{-77.2f, 125.0f}, {-77.2f, 124.3f}, 48.10f}}, false, 46.0f, 37.0f, M_PAINT, G, C, {250, 250, 244});'
assert s.count(a)==1
s=s.replace(a,'const float xe = xb - .06f; rim(w, {{{-77.2f, 124.03f}, {-77.2f, 124.40f}, 48.14f}, {{xe, 124.03f}, {xe, 124.40f}, 48.14f}}, false, 37.0f, 46.0f, M_BRICK_RED, DARKB, M_GRANITE, KTOP, .010f, .06f, .02f);      // brick with a brown coping behind the bed (500)\n     ')
a='bin(0, -52.35f, 125.45f, 205); bin(1, -51.5f, 125.55f, 185); bin(2, -50.65f, 125.65f, 170);'
assert s.count(a)==1
s=s.replace(a,'bin(0, -52.34f, 124.36f, 82); bin(1, -52.33f, 125.18f, 97); bin(2, -52.32f, 126.04f, 88);')

def one(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
one('const float xa = -53.62f, xb = -53.02f; const Tint G = WEATH;','const float xa = -53.50f, xb = -52.88f; const Tint G = WEATH;')
one('{{-68.95f, 125.0f}, {-68.5f, 125.0f}, z}}, q{{{-52.68f, 125.0f}, {-53.1f, 125.0f}, z}','{{-68.95f, 124.4f}, {-68.5f, 124.4f}, z}}, q{{{-52.68f, 124.03f}, {-53.1f, 124.03f}, z}')
one('{119.65f, 121.05f, 122.5f, 123.9f}) w.put("bike_post", {-52.4f,','{119.65f, 121.05f, 122.5f}) w.put("bike_post", {-52.2f,')
one('K[4] = {{-53.3f, 125.4f}','K[4] = {{-53.3f, 124.7f}')
open(f,'w').write(s)
