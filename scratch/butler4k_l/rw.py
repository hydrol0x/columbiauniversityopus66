p='src/b_butler.cpp'; s=open(p).read()
s=s.replace('void pavilion(World& w, const Face& f, float c) {','void pavilion(World& w, const Face& f, float c, bool south = false) {')
old='strip(w, f, 0, f.len, ZG, ZL, {{c, .776f, 43.15f, 45.90f, "butler_shade"}}, L, T, 0, .38f, 3); block(w, f, c - .92f, c + .92f, 43.02f, 43.15f, .06f);'
assert old in s
s=s.replace(old,'''if (south) { strip(w, f, 0, f.len, 36.0f, ZL, {{c - .95f, .575f, 42.60f, 45.85f, "butler_dh"}, {c + .95f, .575f, 42.60f, 45.85f, "butler_dh"}}, L, T, 0, .34f, 3); for (float a : {-.95f, .95f}) block(w, f, c + a - .68f, c + a + .68f, 42.47f, 42.60f, .06f); }
    else { strip(w, f, 0, f.len, ZG, ZL, {{c, .776f, 43.15f, 45.90f, "butler_shade"}}, L, T, 0, .38f, 3); block(w, f, c - .92f, c + .92f, 43.02f, 43.15f, .06f); }
   ''')
a=s.index('    // ground floor: large windows near the front'); b=s.index('    { float x = X(yd); Fr q(w, f, T);')
g='''    // ground floor. East: large windows near the front, the side door between barred windows, then two rows of small ones. West (drone1 at 12 s, a second of blur): six large windows, a hooded door
    auto G = [&](float y0, float y1, std::vector<float> c, float hw, float z0, float z1, const char* pn, float rev, int seed) { sp(y0, y1, a, b); std::vector<Win> v; for (float q : c) v.push_back({X(q), hw, z0, z1, pn}); strip(w, f, a, b, ZG, ZL + .1f, v, L, T, 0, rev, seed); if (z0 > 42) for (float q : c) block(w, f, X(q) - hw - .10f, X(q) + hw + .10f, z0 - .14f, z0, .07f); };
    auto small = [&](float y0, float y1, const std::vector<float>& c, int seed) { sp(y0, y1, a, b); std::vector<Win> lo, up; for (float q : c) { lo.push_back({X(q), .575f, 42.67f, 44.13f, "butler_slide"}); up.push_back({X(q), .575f, 45.07f, 46.47f, "butler_slide"}); } strip(w, f, a, b, ZG, 44.60f, lo, L, T, 0, .22f, seed); strip(w, f, a, b, 44.60f, ZL + .1f, up, L, T, 0, .22f, seed + 1);
        Fr q(w, f, {214, 210, 205}); for (float y : c) { q.m.box({X(y) - .575f, -.004f, 44.13f}, {X(y) + .575f, .05f, 44.62f}, L, 8 | 16 | 32); q.m.box({X(y) - .60f, -.03f, 44.62f}, {X(y) + .60f, .05f, 44.72f}, L, 8); q.m.box({X(y) - .59f, -.015f, 44.72f}, {X(y) + .59f, .05f, 44.86f}, L, 8 | 16); q.m.box({X(y) - .60f, -.035f, 44.98f}, {X(y) + .60f, .05f, 45.07f}, L, 8); q.m.box({X(y) - .67f, -.05f, 42.55f}, {X(y) + .67f, .05f, 42.67f}, L, 8); } };
    const float yd = east ? -225.78f : -235.5f;
    if (east) { G(-221.2f, YW, {-213.95f, -216.8f, -219.6f}, .67f, 43.15f, 45.75f, "butler_shade", .30f, 31); for (float y : {-222.65f, -228.90f}) { G(y - (y > -225 ? .95f : 1.6f), y + (y > -225 ? 1.45f : .95f), {y}, .46f, 43.33f, 45.33f, "butler_dh", .30f, 33); w.put("butler_spears", fp(f, X(y), .14f, 43.33f), f.yaw, 0, 0, {}); }
        G(-227.95f, -223.60f, {yd}, 1.05f, 41.25f, 45.27f, "butler_sidedoor", .55f, 35); std::vector<float> c; for (float m : {-234.8f, -243.76f, -252.7f}) for (float d : {-2.87f, 0.f, 2.87f}) c.push_back(m + d); small(YS, -230.5f, c, 37); }
    else { G(-231.0f, YW, {-213.95f, -216.8f, -219.6f, -223.2f, -226.3f, -229.3f}, .67f, 43.15f, 45.75f, "butler_shade", .30f, 31); G(-233.5f, -231.0f, {-232.4f}, .46f, 43.33f, 45.33f, "butler_dh", .30f, 33); G(-238.0f, -233.5f, {yd}, 1.05f, 41.25f, 45.27f, "butler_sidedoor", .55f, 35); G(-247.5f, -238.0f, {-241.7f, -244.6f}, .67f, 43.15f, 45.75f, "butler_dh", .30f, 36); small(YS, -247.5f, {-250.2f, -253.2f, -256.2f}, 37); }
'''
s=s[:a]+g+s[b:]
a=s.index('    { float x = X(yd); Fr q(w, f, T);'); b=s.index('    // steps between cheek blocks')
d='''    // shouldered door case of the film at 1606: three fasciae, a frieze with two rosettes, dentils, a cornice on long consoles; the wall above it is streaked
    { const float x = X(yd), hd = 45.27f; Fr q(w, f, T); auto lr = [&](float u0, float u1, float z0, float z1, float pr) { for (int s = -1; s <= 1; s += 2) q.m.box({x + (s > 0 ? u0 : -u1), -pr, z0}, {x + (s > 0 ? u1 : -u0), .03f, z1}, L, 8 | 16); }; auto hb = [&](float hw, float z0, float z1, float pr) { q.m.box({x - hw, -pr, z0}, {x + hw, .03f, z1}, L, 8); };
      lr(1.05f, 1.20f, ZT - .1f, hd, .04f); lr(1.20f, 1.38f, ZT - .1f, hd + .15f, .07f); lr(1.38f, 1.50f, ZT - .1f, hd + .33f, .11f); hb(1.20f, hd, hd + .15f, .04f); hb(1.38f, hd + .15f, hd + .33f, .07f); hb(1.62f, hd + .33f, hd + .46f, .11f); lr(1.50f, 1.62f, hd - .10f, hd + .33f, .11f); lr(1.62f, 1.90f, ZT - .1f, 46.62f, .02f); hb(1.90f, hd + .46f, 46.62f, .03f);
      hb(1.92f, 46.62f, 46.68f, .08f); hb(1.92f, 46.68f, 46.84f, .06f); for (int k = 0; k < 26; k++) { const float u = x - 1.86f + 3.72f * k / 25; q.m.box({u - .038f, -.13f, 46.69f}, {u + .038f, -.05f, 46.81f}, L, 8 | 32); } hb(2.06f, 46.84f, 46.90f, .20f); hb(2.24f, 46.90f, 47.04f, .44f); q.m.tint = {176, 170, 158}; hb(2.30f, 47.04f, 47.12f, .50f); hb(2.34f, 47.12f, 47.20f, .54f); }
    for (float s : {-1.f, 1.f}) { w.put("butler_console", fp(f, X(yd) + s * 1.76f, -.02f, 45.42f), f.yaw, 0, 0, T, 1.34f); w.put("butler_boss", fp(f, X(yd) + s * 1.36f, -.03f, 46.18f), f.yaw, 0, 0, T, 1.15f); }
    grime(w, f, X(yd) - 3.4f, X(yd) + 3.4f, 47.2f, 47.53f, -.004f, 60, 4, T, [&](float u, float z) { const float t = (47.53f - z) / .4f, g = clampf((nz1(u * 5.5f, 3) * .9f + nz1(u * 14, 4) * .4f) * 1.5f - t * 1.1f, 0, 1); return vec3{1 - .40f * g, 1 - .41f * g, 1 - .43f * g}; });
'''
s=s[:a]+d+s[b:]
a=s.index('    // steps between cheek blocks'); b=s.index('void front(World& w')
st='''    // steps between rounded cheek blocks that carry the bronze lamp standards; the two lowest run round their feet
    { const float x = X(yd), zs = 41.25f, zg = w.groundZ(fp(f, x, -4.2f, 0).x, fp(f, x, -4.2f, 0).y), tr = .34f; const int n = std::max(3, int((zs - zg) / .155f + .5f)); const float r = (zs - zg) / n, yb = -1.35f - (n - 3) * tr; Fr q(w, f, {232, 221, 213}); q.m.box({x - 1.76f, -1.35f, ZG}, {x + 1.76f, .02f, zs}, L, 8 | 16);
      for (int k = 1; k < n - 2; k++) q.m.box({x - 1.76f, -1.35f - k * tr, ZG}, {x + 1.76f, -1.3f - (k - 1) * tr, zs - k * r}, L, 8 | 16);
      auto pill = [&](float hw, float y0, float rd, float z0, float z1, float cx) { std::vector<vec2> o; const float by = .02f; for (int s = -1; s <= 1; s += 2) for (int k = 0; k <= 10; k++) { const float t = PI / 2 * (s < 0 ? 10 - k : k) / 10; o.push_back({cx + s * (hw - rd + rd * std::sin(t)), y0 + rd - rd * std::cos(t)}); } o.push_back({cx + hw, by}); o.insert(o.begin(), {cx - hw, by});      // plan with rounded front corners
          for (size_t k = 0; k + 1 < o.size(); k++) q.m.quad({o[k].x, o[k].y, z0}, {o[k + 1].x, o[k + 1].y, z0}, {o[k + 1].x, o[k + 1].y, z1}, {o[k].x, o[k].y, z1}, L); std::vector<vec3> c; for (auto& u : o) c.push_back({u.x, u.y, z1}); q.m.poly(c, L); };
      for (int s = -1; s <= 1; s += 2) { const float u = x + s * 2.72f; pill(.96f, yb - .02f, .80f, ZG, zs - .16f, u); pill(1.0f, yb - .06f, .84f, zs - .16f, zs - .02f, u); } pill(4.0f, yb - .36f, 1.2f, ZG, zg + 2 * r, x); pill(4.35f, yb - .72f, 1.5f, ZG, zg + r, x);
      if (east) for (int s = -1; s <= 1; s += 2) w.put(w.proto("butler_eaglelamp") >= 0 ? "butler_eaglelamp" : "campus_lamp_bronze", fp(f, x + s * 2.76f, yb + .78f, zs - .02f), 0, 0, 0, {}, 1, -1, 10); }
}
'''
s=s[:a]+st+s[b:]
a=s.index('    // ---- second tier behind the wings'); b=s.index('    pavilion(w, {{XE, YW, ZG}, PI, XE - X1}, XE - 34.5f);'); c=s.index('    // ---- 114th Street front'); e=s.index('    butlerTerrace(w);')
par=s[a:b]; i=par.index('    for (int s = 0; s < 2; s++) { const std::vector<vec2> q = s ?'); parapet=par[i:par.index('\n',i)+1]
s=s[:a]+parapet+s[b:c]+'    south(w); roofs(w);\n'+s[e:]
i=s.index('    dress(w, *b,'); s=s[:i]+'    // every wall and roof is drawn below, from the films\n'+s[s.index('\n',i)+1:]
new=open('/tmp/claude-0/s/948675706019/scratchpad/butler4k_l/roofs.inc').read()
i=s.index('void build(World& w) {'); s=s[:i]+new+s[i:]
open(p,'w').write(s)
