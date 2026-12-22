s=open('src/b_hartley.cpp').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("{SHADES}","{.325f, .192f, .449f, .041f}")
rep("float zb = w.groundZ(96.8f, yc) - .5f; const float top","float zb = w.groundZ(96.8f, yc) - .5f; const float dz = DZ0 - (h.dy < 0 ? .22f : 0); const float top")
i=s.index("void lounge(World& w"); j=s.index("// ---- gateway between the halls")
L=s[i:j]
def r2(a,b,n=1):
    global L
    assert L.count(a)==n,(L.count(a),a[:90]); L=L.replace(a,b)
r2("float s0 = k == 1 ? DZ0 : AZ0;","float s0 = k == 1 ? dz : AZ0;"); r2("float z0 = k == 1 ? DZ0 : AZ0;","float z0 = k == 1 ? dz : AZ0, zp = k == 1 ? DZ0 : AZ0;")
r2("(z0 + AZS + AW) / 2); w.put(","(zp + AZS + AW) / 2); w.put("); r2("(AZS + AW - z0) / 2, {}","(AZS + AW - zp) / 2, {}")
r2("b.box({cx[k] - AW - .02f, -.04f, DZ0 - .12f}, {cx[k] + AW + .02f, .45f, DZ0}, M_GRANITE, 8);","{ b.box({cx[k] - AW - .02f, -.04f, dz - .12f}, {cx[k] + AW + .02f, .45f, dz}, M_GRANITE, 8); if (dz < DZ0) { b.tint = {70, 54, 48}; b.box({cx[k] - AW, .25f, dz}, {cx[k] + AW, .40f, DZ0 + .03f}, M_WOOD); b.tint = ST; } }")
r2("b.box({-.02f, -.045f, zb}, {2 * half + .02f, .02f, PL - .06f}, L, 8); b.box({-.03f, -.07f, PL - .06f}, {2 * half + .03f, .02f, PL}, L, 8);",
   "for (int e = -1; e <= 1; e += 2) { float x0 = e < 0 ? -.02f : half + AW + .47f, x1 = e < 0 ? half - AW - .47f : 2 * half + .02f; b.box({x0, -.05f, zb}, {x1, .02f, PL - .05f}, L, 8); b.box({x0 - .01f, -.075f, PL - .05f}, {x1 + .01f, .02f, PL + .04f}, L, 8); b.box({x0, -.05f, PL + .04f}, {x1, .02f, AZ0}, L, 8); }")
r2("b.box({xa + (e > 0 ? .02f : 0), -.07f, PL - .02f}","b.box({xa + (e > 0 ? .02f : 0), -.07f, PL + .02f}"); r2("b.box({xa + (e > 0 ? .0f : -.03f), -.11f, zb}, {xb + (e > 0 ? .03f : 0), .02f, PL}, L, 8);","b.box({xa + (e > 0 ? .0f : -.03f), -.11f, zb}, {xb + (e > 0 ? .03f : 0), .02f, PL + .05f}, L, 8);")
r2("{half - 5.55f, half - 1.875f, half + 1.875f, half + 5.55f}","{half - 5.60f, half - 1.90f, half + 1.90f, half + 5.60f}"); r2("roundel(b, x, 45.42f, .30f); vec3 q = fp(f, x, 0, 43.02f);","roundel(b, x, 45.62f, .25f); vec3 q = fp(f, x, 0, 43.21f);"); r2("-.64f, 43.95f)","-.64f, 43.91f)"); r2("-.004f, 42.74f)","-.004f, 42.56f)")
a=L.index("    // steps between two cheek blocks"); z=L.index("    b.tint = {}; { float x = X0 - e * (sw - .18f);"); 
L=L[:a]+'''    // granite steps between two cheek blocks; a long low ledge on either side, behind one of them a ramp with an iron rail along the wall
    b.frame({f.o.x, f.o.y, 0}, f.yaw); float gz = w.groundZ(95.9f, yc), rise = dz - gz; const int ns = std::clamp(int(rise / .19f + .5f), 3, 5), e = h.ramp; const float rs = rise / ns, tw = .33f, sw = 1.36f, X0 = half, X1 = sw + 1.36f, X2 = 7.40f; b.tint = {214, 206, 198};
    for (int k = 0; k < ns; k++) b.box({X0 - sw, -2.0f + k * tw - (k ? 0 : .06f), gz - .4f}, {X0 + sw, .02f, gz + rs * (k + 1)}, M_GRANITE, 8 | 16);
    b.tint = ST; for (int q = -1; q <= 1; q += 2) { float x0 = q < 0 ? X0 - X1 : X0 + sw, x1 = q < 0 ? X0 - sw : X0 + X1, y1 = q == e ? -.98f : 0; b.box({x0, -1.95f, gz - .4f}, {x1, y1, dz - .10f}, L, 8 | 16); b.box({x0 + .07f, -1.87f, dz - .10f}, {x1 - .07f, y1 - (q == e ? .06f : 0), dz + .08f}, L, 8 | 16); b.box({x0 - .05f, -2.0f, gz - .4f}, {x1 + .05f, y1, gz + .09f}, L, 8 | 16); }
    const float lt = h.dy < 0 ? 40.43f : 40.73f; for (int q = -1; q <= 1; q += 2) { float a = X0 + q * X1, c = X0 + q * X2, x0 = std::min(a, c), x1 = std::max(a, c), y1 = q == e ? -1.0f : 0; b.box({x0, -1.40f, gz - .6f}, {x1, y1, lt - .09f}, L, 8 | 16); b.box({x0 - (q < 0 ? .04f : 0), -1.45f, lt - .09f}, {x1 + (q > 0 ? .04f : 0), y1, lt - .02f}, L, 8 | 16); b.box({x0 - (q < 0 ? .02f : 0), -1.43f, lt - .02f}, {x1 + (q > 0 ? .02f : 0), y1, lt}, L, 8 | 16); }
    { float xa = X0 + e * sw, xb = X0 + e * 8.3f, y0 = -1.0f, y1 = 0, za = dz, zc = w.groundZ(fp(f, xb, -.6f, 0).x, fp(f, xb, -.6f, 0).y) + .02f; auto Z = [&](float x) { return mixf(za, zc, clampf((x - xa) / (xb - xa), 0, 1)); }; int N = 10; b.tint = {206, 200, 194};
        for (int k = 0; k < N; k++) { float p = mixf(xa, xb, float(k) / N), q = mixf(xa, xb, float(k + 1) / N), zp = Z(p), zq = Z(q); if (e < 0) { std::swap(p, q); std::swap(zp, zq); } b.quad({p, y0, zp}, {q, y0, zq}, {q, y1, zq}, {p, y1, zp}, M_CONCRETE); b.quad({p, y0, zp - 1}, {q, y0, zq - 1}, {q, y0, zq}, {p, y0, zp}, M_CONCRETE); }
        b.tint = IR; float ya = -.92f; vec3 A{X0 + e * (sw + .10f), ya, 0}, B{xb, ya, 0}, U{0, 0, .87f}, V{0, 0, .09f}; A.z = Z(A.x); B.z = Z(B.x); b.cyl(A + U, B + U, .024f, .024f, 8, M_IRON); b.cyl(A + V, B + V, .012f, .012f, 6, M_IRON); int n = int(std::fabs(xb - A.x) / .128f);
        for (int k = 0; k <= n; k++) { vec3 q = mix(A, B, float(k) / n); bool post = k == 0 || k == n || k % 14 == 0; b.cyl(q + (post ? vec3{0, 0, -.05f} : V), q + U, post ? .024f : .010f, post ? .024f : .010f, post ? 6 : 4, M_IRON, false); } }
'''+L[z:]
r2("float x = X0 - e * (sw - .18f); vec3 q{x, -1.05f, DZ0};","float x = X0 - e * (sw - .55f); vec3 q{x, -.75f, dz};")
L=L.replace("b.tint = ST; roundel","roundel")
s=s[:i]+L+s[j:]
# weathered lounge: a little darker than the wings
s=s.replace("void lounge(World& w, const Hall& h) {","const Tint LG{226, 219, 208};                                                                // lounge and gateway are more weathered than the wings\nvoid lounge(World& w, const Hall& h) {",1)
i=s.index("void lounge(World& w"); j=s.index("void build(World& w)"); G=s[i:j]; G=G.replace("R(L, ST,","R(L, LG,").replace("b.tint = ST;","b.tint = LG;").replace("R(L, ST)","R(L, LG)"); s=s[:i]+G+s[j:]
# gateway passage
rep("const float c = side == 3 ? y1 - YG : YG - y0, m = r + .35f, bot","const float c = side == 3 ? y1 - YG : YG - y0, m = r + .35f; bot",0) if False else None
rep("for (int e = -1; e <= 1; e += 2) { float a = c + e * (r - .04f), q = c + e * 2.0f;","for (int e = -1; e <= 1; e += 2) { float a = c + e * (r - .04f), q = e < 0 ? 0 : f.len;")
i=s.index("    // vaulted passage; panelled inner doors"); j=s.index("    b.tint = {}; b.frame({0, 0, 0}); boxW(w, {XG + .3f, y0, 45.9f}")
s=s[:i]+'''    // vaulted passage, dark inside; glazed doors under a full fanlight close it at the avenue, a brass rod crosses it behind the court arch
    Face f = faceOf(3, y0, y1, XG); b.frame({f.o.x, f.o.y, 0}, f.yaw); const float c = y1 - YG, R0 = 1.45f, y2 = XE - XG - .5f, yd = y2 - .16f, ge = w.groundZ(118.5f, YG) + .1f; const Tint DW{98, 82, 72}, DV{78, 72, 68};
    auto Zf = [&](float y) { return mixf(fl, ge, clampf((y - 1) / (y2 - 2), 0, 1)); }; for (int k = 0; k < 6; k++) { float a = .4f + (y2 - .4f) * k / 6, q = .4f + (y2 - .4f) * (k + 1) / 6; b.tint = {168, 138, 128}; b.quad({c - R0, a, Zf(a)}, {c + R0, a, Zf(a)}, {c + R0, q, Zf(q)}, {c - R0, q, Zf(q)}, M_HERRINGBONE); b.tint = DW; b.quad({c - R0, a, fl - 3}, {c - R0, q, fl - 3}, {c - R0, q, AZS}, {c - R0, a, AZS}, M_BRICK_HALL); b.quad({c + R0, q, fl - 3}, {c + R0, a, fl - 3}, {c + R0, a, AZS}, {c + R0, q, AZS}, M_BRICK_HALL);
        b.tint = DV; for (int s = 0; s < 12; s++) { float t = PI * s / 12, u = PI * (s + 1) / 12; b.quad({c + R0 * std::cos(t), q, AZS + R0 * std::sin(t)}, {c + R0 * std::cos(t), a, AZS + R0 * std::sin(t)}, {c + R0 * std::cos(u), a, AZS + R0 * std::sin(u)}, {c + R0 * std::cos(u), q, AZS + R0 * std::sin(u)}, M_CONCRETE); } }
    b.tint = DW; for (float y : {.46f, y2 - .02f}) { bool bk = y > 1; for (int e = -1; e <= 1; e += 2) { float a = c + e * r, q = c + e * (R0 + .01f), x0 = std::min(a, q), x1 = std::max(a, q); if (bk) b.quad({x0, y, fl - 1.5f}, {x1, y, fl - 1.5f}, {x1, y, AZS}, {x0, y, AZS}, L); else b.quad({x1, y, fl - 1.5f}, {x0, y, fl - 1.5f}, {x0, y, AZS}, {x1, y, AZS}, L); } for (int s = 0; s < 16; s++) { float t = PI * s / 16, u = PI * (s + 1) / 16; vec3 A{c + r * std::cos(t), y, AZS + r * std::sin(t)}, B{c + R0 * std::cos(t), y, AZS + R0 * std::sin(t)}, C{c + R0 * std::cos(u), y, AZS + R0 * std::sin(u)}, D{c + r * std::cos(u), y, AZS + r * std::sin(u)}; if (bk) b.quad(A, B, C, D, L); else b.quad(D, C, B, A, L); } }
    float zd = Zf(yd) - .02f; b.tint = {44, 38, 36}; Mat M = M_WOOD; auto bx = [&](float x0, float x1, float z0, float z1, float d = .05f) { b.box({c + x0, yd - d, z0}, {c + x1, yd + d, z1}, M); }; const float R1 = r + .04f; archMould(b, c, zd, AZS, R1, {{0, -yd - .05f}, {0, -yd + .05f}, {-.10f, -yd + .05f}, {-.10f, -yd - .05f}}, M, 16);
    bx(-R1, R1, AZS - .06f, AZS + .08f, .07f); bx(-R1, R1, 43.12f, 43.30f, .07f); bx(-.045f, .045f, 43.12f, AZS + r); for (float x : {-.56f, .56f}) bx(x - .02f, x + .02f, 43.30f, AZS);
    for (int s = -1; s <= 1; s += 2) { float a = s < 0 ? -R1 : .01f, q = s < 0 ? -.01f : R1; bx(a, a + .20f, zd, 43.12f, .035f); bx(q - .20f, q, zd, 43.12f, .035f); bx(a, q, zd, 41.55f, .035f); bx(a, q, 42.98f, 43.12f, .035f); }
    b.tint = {214, 186, 138}; b.cyl({c - r, .40f, 42.64f}, {c + r, .40f, 42.64f}, .018f, .018f, 6, M_BRONZE, false);
    b.tint = {255, 244, 226}; for (float y : {1.5f, 10.5f}) { b.cyl({c, y, AZS + R0 - .16f}, {c, y, AZS + R0 - .02f}, .17f, .15f, 12, M_LAMPGLOW); light(w, fp(f, c, y, AZS + R0 - .5f), {1.f, .80f, .56f}, 90, 5); }
'''+s[j:]
# planting
rep("shrub(w, \"ha_holly\", holly, 1.22f, .38f, 3.05f, 1500, .44f, {150, 178, 146});","shrub(w, \"ha_holly\", holly, 1.24f, .34f, 3.40f, 1650, .44f, {158, 184, 150});")
rep('shrubAt(w, "ha_holly", holly, 97.15f, -188.45f, 1.22f, .38f, 3.05f, .98f);','shrubAt(w, "ha_holly", holly, 97.15f, -188.62f, 1.24f, .34f, 3.40f, 1.02f);'); rep('shrubAt(w, "ha_holly", holly, 97.10f, -193.75f, 1.22f, .38f, 3.05f, 1.06f);','shrubAt(w, "ha_holly", holly, 97.12f, -193.58f, 1.24f, .34f, 3.40f, 1.04f);')
rep('shrubAt(w, "ha_yew", cone, 97.35f, -224.0f, .62f, .10f, 2.15f, 1.08f);','shrubAt(w, "ha_yew", cone, 97.30f, -223.55f, .62f, .10f, 2.15f, 1.14f);')
open('src/b_hartley.cpp','w').write(s)
