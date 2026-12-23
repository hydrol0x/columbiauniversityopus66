p='src/b_law.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert a in s,a[:90]; s=s.replace(a,b)
# a fascia stepped
R('const vec2 sec[6] = {{o + .60f, ztop - .10f}, {o + .60f, ztop}, {o + .52f, ztop}, {o + .30f, z1}, {o + .27f, z1 - .012f}, {o, z2}};','const vec2 sec[6] = {{o + .60f, ztop - .10f}, {o + .60f, ztop}, {o + .46f, ztop}, {o + .42f, z1 + .008f}, {o + .22f, z1 - .012f}, {o + .17f, z2}};')
s=s.replace('clampf((.52f + o - y) / .52f, 0, 1)','clampf((.46f + o - y) / .46f, 0, 1)')
R('{e ? b.x1 : b.x0, o + .52f, ztop}, {e ? b.x1 : b.x0, o + .30f, z1}, {e ? b.x1 : b.x0, o, z2}','{e ? b.x1 : b.x0, o + .46f, ztop}, {e ? b.x1 : b.x0, o + .42f, z1}, {e ? b.x1 : b.x0, o + .22f, z1 - .012f}, {e ? b.x1 : b.x0, o + .17f, z2}')
R('m.tint = k == 2 || k == 4 ? ZINC : shade(ZINC, k == 3 ? .5f : 1.10f);','m.tint = shade(ZINC, k == 2 ? 1.06f : k == 4 ? .94f : 1.22f);')
R('m.tint = shade(ZINC, .55f); for (int k = 1; k < n; k++) { const float x = b.x0 + k * p; for (int f = 0; f < 2; f++) { vec2 A = sec[f ? 4 : 2], B = sec[f ? 5 : 3]; m.quad({x - .008f','for (int k = 1; k < n; k++) { const float x = b.x0 + k * p; for (int f = 0; f < 4; f++) { vec2 A = sec[f & 1 ? 4 : 2], B = sec[f & 1 ? 5 : 3]; if (f < 2) { m.tint = shade(ZINC, .84f); m.quad({x - .07f, B.x - .002f, B.y}, {x + .07f, B.x - .002f, B.y}, {x + .05f, A.x - .002f, A.y}, {x - .05f, A.x - .002f, A.y}, M_SASH); continue; } m.tint = shade(ZINC, .55f); m.quad({x - .008f')
R('m.tint = {96, 93, 89}; m.quad({b.x0 - L0, o + .58f','m.tint = {60, 58, 56}; m.quad({b.x0 - L0, o + .58f')
# b glass
i=s.index('        for (int f = 0; f < nb; f++) { const float za = zfoot'); j=s.index('        for (int k = 0; k <= nb; k++) { const float z = zfoot',i)
s=s[:i]+'''        off(m); for (int f = 0; f < nb; f++) { const float za = zfoot + .6f + f * dz, zb = za + dz, zm = za + dz * .62f; for (int k = 0; k < n; k++) { const float a = b.x0 + k * p, c = a + p, t = .92f + .14f * hashf(k * 13 + int(b.x0 * 5), 7) - .06f * f / nb; w.put("law_shade", F.at((a + c) / 2, yg, (za + zm) / 2), F.yaw, p / 2, (zm - za) / 2, shade({62, 80, 71}, t)); F.on(m); const Tint lo = shade({66, 80, 73}, t), hi = shade({30, 37, 36}, t); const size_t v0 = m.v.size(); m.quad({a, yg, zm}, {c, yg, zm}, {c, yg, zb}, {a, yg, zb}, M_CARPAINT); paint(m, v0, [&](vec3 v) { return v.z > (zm + zb) / 2 ? hi : lo; }); off(m); } } F.on(m);
        for (int k = 0; k <= n; k++) { const float x = b.x0 + k * p; const bool post = zfoot < 47 && bays.size() < 5 && (k == 0 || k == n); const float h = post ? .055f : .018f; m.tint = post ? Tint{92, 98, 112} : Tint{104, 114, 112}; m.box({x - h, yg - (post ? .12f : .03f), zfoot + .6f}, {x + h, yg + .01f, z2}, M_SASH, 8 | 16 | 32); }
'''+s[j:]
R('m.tint = {176, 182, 184}; const float a = b.x0 - (L0','m.tint = {158, 161, 162}; const float a = b.x0 - (L0')
R('int((x1 - x0) / 5.5f) + 1','int((x1 - x0) / 9.f) + 1'); R('g.range(.10f, .34f), .09f, shade({226, 206, 128}, g.range(.7f, 1.f))','g.range(.08f, .24f), .06f, shade({196, 178, 112}, g.range(.7f, 1.f))')
# d drum
R('{118, 142, 160}','{146, 163, 176}'); R('m.tint = {158, 182, 172}; if (length(e - f)','m.tint = {104, 120, 114}; if (length(e - f)')
# e shaft
R('mix({62, 74, 74}, {108, 126, 122}','mix({42, 48, 47}, {82, 94, 88}')
# f fins
R('FIN{130, 124, 113}','FIN{146, 138, 127}'); R('1.f - .10f * hashf(q * 7 + std::min(k, 6), 3)','1.f - .06f * hashf(q * 7 + std::min(k, 6), 3)'); R('f.tint = shade(FIN, .46f); const float e = .003f','f.tint = shade(FIN, .62f); const float e = .003f')
R('PIER{64, 70, 78}','PIER{80, 88, 104}')
# h gallery tray
R('front(a - .12f, b + .12f, t0','front(a + .03f, b - .03f, t0')
R('{a - .12f, -t1, z0 + 1.15f}, {b + .12f, -t1, z0 + 1.15f}, {b + .12f, -t1 + .17f, z0 + 1.15f}, {a - .12f, -t1 + .17f, z0 + 1.15f}','{a + .03f, -t1, z0 + 1.15f}, {b - .03f, -t1, z0 + 1.15f}, {b - .03f, -t1 + .17f, z0 + 1.15f}, {a + .03f, -t1 + .17f, z0 + 1.15f}')
R('const float x = e ? b + .12f : a - .12f, in = e ? b - .01f : a + .01f;','const float x = e ? b - .03f : a + .03f, out = e ? b : a;')
i=s.index('Q({x, -h0 + .1f, z0 + .42f}, {x, -t0'); j=s.index('// cheek, a slab',i)
s=s[:i]+'''Q({x, -h0 + .4f, z0 + .42f}, {x, -t0 - (t1 - t0) * .36f, z0 + .42f}, {x, -t1, z0 + 1.15f}, {x, -h0 + .4f, z0 + 1.15f}); m.tint = shade(BX, .4f); { vec3 p{out, .4f, z0 + .40f}, q{out, -h0 + .14f, z0 + .40f}, r{x, -h0 + .14f, z0 + .40f}, t{x, .4f, z0 + .40f}; if (e) m.quad(p, q, r, t, M_CONCRETE); else m.quad(q, p, t, r, M_CONCRETE); }
        '''+s[j:]
R('m.tint = shade(BX, .5f); const float n = std::round((x1 - x0) / 2.38f)','m.tint = shade(BX, .74f); const float n = std::round((x1 - x0) / 2.38f)')
R('m.tint = shade(BX, .5f); const float ex','m.tint = shade(BX, .74f); const float ex')
# i soffit
i=s.index('    veil(m, {a - .12f, .75f, z0}'); j=s.index('    const float zr = zt - .06f; if (G.side == 3)',i)
s=s[:i]+'''    veil(m, {a + .03f, .75f, z0}, {b - .03f, .75f, z0}, {b - .03f, -t0, z0}, {a + .03f, -t0, z0}, .13f, .13f, M_PAINT, [=](vec3 p) { float n = .42f * noise2(p.x * .62f + 3, p.y * .8f + 9) + .26f * noise2(p.x * 2.1f + 17, p.y * 1.9f) + .20f * noise2(p.x * 5.3f, p.y * 6.1f + 5) + .12f * noise2(p.x * 13.f, p.y * 14.f + 2); const float q = (p.x - a) / (b - a) * 5, joint = std::exp(-std::fabs(q - std::round(q)) * (b - a) / 5 * 5.5f), in = smoothstep(-1.6f, -.2f, p.y); const Tint wet = mix({122, 96, 70}, {84, 66, 52}, noise2(p.x * 1.1f + 40, p.y * 1.4f)); return mix(mix(wet, {208, 192, 168}, smoothstep(.50f, .60f, n) * (1 - .8f * in)), {62, 52, 44}, .75f * joint); }); m.tint = {58, 48, 42}; for (int k = 1; k < 5; k++) { float x = a + (b - a) * k / 5; m.quad({x - .006f, .4f, z0 - .003f}, {x + .006f, .4f, z0 - .003f}, {x + .006f, -t0 + .02f, z0 - .003f}, {x - .006f, -t0 + .02f, z0 - .003f}, M_PAINT); }
    if (G.side == 3) { m.tint = {66, 58, 52}; for (int k = 0; k < s.n; k++) { const float x = s.first + k * s.pitch; if (x > a + .2f && x < b - .2f) m.box({x - .104f, -.004f, FOOT - .003f}, {x + .104f, GLS, z0}, M_PAINT, 32); } }      // feet of the fins in the dark under the tray
'''+s[j:]
# k curtains, mullions
R('p1 - p0 > 4 ? std::vector<float>{.36f, .70f} : std::vector<float>{.5f}','e == 0 ? std::vector<float>{.70f} : std::vector<float>{.5f}')
R('const float cw = q ? .34f : .52f, x0','const float cw = q ? 1.15f : .38f, x0'); R('if (q && (k & 1)) continue;','if (q && k % 3 == 1) continue;'); R('shade({92, 108, 112}, .82f','shade({120, 138, 131}, .82f')
# l spandrels
R('m.quad({-a, 0, h}, {a, 0, h}, {a, 0, STOREY}, {-a, 0, STOREY}, M_CARPAINT);','m.quad({-a, 0, h}, {a, 0, h}, {a, 0, STOREY}, {-a, 0, STOREY}, M_SASH);')
R('s.f.on(m, {38, 68, 74}); const float yb','s.f.on(m, {34, 66, 72}); const float yb'); R('{b, yb, BAND}, {a, yb, BAND}, M_CARPAINT);','{b, yb, BAND}, {a, yb, BAND}, M_SASH);')
R('BLIND[5] = {','BLIND[6] = {{118, 116, 84}, '); R('BLIND[g.i(5)]','BLIND[g.i(6)]')
# o trough
R('.88f - .56f * smoothstep(.30f, .74f, n)','.80f - .46f * smoothstep(.22f, .66f, n)')
# r,s,t
R('m.tint = {168, 168, 178}; m.quad({-a, 0, .06f}','m.tint = {192, 193, 197}; m.quad({-a, 0, .06f}')
s=s.replace('1.5f, 1.5f, M_CONCRETE, soot({184, 180, 174}, {150, 144, 138}, .3f)','.8f, .8f, M_CONCRETE, soot({232, 223, 209}, {164, 154, 142}, .42f)')
R('    // box with the blue parapet','    m.tint = {30, 29, 30}; m.quad({161.0f, -81.05f, Z - .012f}, {189.3f, -81.05f, Z - .012f}, {189.3f, LY0 + .7f, Z - .012f}, {161.0f, LY0 + .7f, Z - .012f}, M_PAINT);      // black gutter at the foot of the tower\n    // box with the blue parapet')
open(p,'w').write(s)