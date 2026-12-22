p='src/b_hartley.cpp'; s=open(p).read()
a='    b.tint = {214, 186, 138}; b.cyl({c - r, .40f, GS - 1.78f}, {c + r, .40f, GS - 1.78f}, .018f, .018f, 6, M_BRONZE, false);\n'; assert s.count(a)==1
s=s.replace(a,'''    // ironwork before the light: upright bars, a band of small squares at the head, rosettes, scrolls in the fanlight; a steel push bar on each leaf (4K, 1504 and 1506 s)
    { b.tint = {34, 32, 34}; const float yi = yd - .025f; auto rod = [&](float x0, float z0, float x1, float z1, float q) { b.cyl({c + x0, yi, z0}, {c + x1, yi, z1}, q, q, 4, M_IRON, false); }; const int n = 24; for (int k = 1; k < n; k++) { if (k == n / 2) continue; const float x = -rd + 2 * rd * k / n; rod(x, GS - 1.46f, x, GS - .14f, k % 6 ? .0065f : .010f); if (std::fabs(x) > .20f && std::fabs(x) < .74f) rod(x, GS - 2.56f, x, GS - 1.74f, .0065f); }
      for (float z : {GS - .24f, GS - .34f, GS - .46f}) rod(-rd, z, rd, z, .008f); for (float z : {GS - 1.86f, GS - 2.46f}) for (int e = -1; e <= 1; e += 2) rod(e * .20f, z, e * .80f, z, .008f); for (int e = -1; e <= 1; e += 2) for (float x : {.17f, .47f, .78f}) for (float z : {GS - .40f, GS - .95f}) if (z > GS - .5f || x != .47f) b.box({c + e * x - .028f, yi - .012f, z - .028f}, {c + e * x + .028f, yi + .012f, z + .028f}, M_IRON);
      rod(-.80f, GS + .40f, .80f, GS + .40f, .008f); rod(-rd, GS + .17f, rd, GS + .17f, .008f); for (int k = 0; k < 14; k++) { float x = -.86f + k * 1.72f / 13; if (std::fabs(x) > .1f) rod(x, GS + .10f, x, GS + .17f, .008f); }
      for (int e = -1; e <= 1; e += 2) { const float P[9][3] = {{.20f, .28f, .075f}, {.36f, .28f, .075f}, {.52f, .28f, .075f}, {.68f, .27f, .070f}, {.20f, .50f, .080f}, {.37f, .50f, .080f}, {.54f, .49f, .065f}, {.19f, .69f, .080f}, {.37f, .66f, .060f}}; for (int k = 0; k < 9; k++) { std::vector<vec3> Q; for (int q = 0; q <= 9; q++) { float t = float(q) / 9, a = (k % 2 ? 1 : -1) * (t * 7.4f) + k, R = P[k][2] * (1.12f - .75f * t); Q.push_back({c + e * (P[k][0] + R * std::cos(a)), yi, GS + P[k][1] + R * std::sin(a)}); } b.tube(Q, .0085f, 3, M_IRON); } }
      b.tint = {182, 186, 194}; for (int e = -1; e <= 1; e += 2) b.box({c + e * .55f - .36f, yd - .13f, GS - 1.76f}, {c + e * .55f + .36f, yd - .06f, GS - 1.66f}, M_ALU); }
'''+a)
# wings: whiter, bluer stone with fewer yellow blotches
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep('y = .4f * ss(.45f, .9f, vnoise(x * .5f - seed, z * .6f)) + .25f * stoneTone(x, z, seed, 1);','y = .22f * ss(.45f, .9f, vnoise(x * .5f - seed, z * .6f)) + .12f * stoneTone(x, z, seed, 1);')
rep('const Tint ST{250, 250, 248}','const Tint ST{252, 253, 255}')
rep(' + x * std::sin(yaw) + 191.05f)) * (.45f + .4f * run)',' + x * std::sin(yaw) + 191.05f)) * (.22f + .4f * run)')
open(p,'w').write(s)
