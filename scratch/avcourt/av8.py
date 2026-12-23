exec(open('/tmp/claude-0/s/948675706019/scratchpad/avcourt/av5.py').read().split("ed('src/b_avery.cpp'")[0])
ed('src/b_fayerweather.cpp', [
 ('b.box({c - .095f, -.13f, .24f}, {c, -.105f, 3.54f}, L, 8 | 16 | 32);',
  'b.box({c - .095f, -.13f, .24f}, {c, -.105f, 3.54f}, L, 8 | 16 | 32); { const float g0 = a + .095f, g1 = c - .095f; const int nx = 6, nz = 9; for (int i = 0; i < nx; i++) for (int j = 0; j < nz; j++) b.quad({mixf(g0, g1, i / float(nx)), -.1065f, mixf(.36f, 3.36f, j / float(nz))}, {mixf(g0, g1, (i + 1) / float(nx)), -.1065f, mixf(.36f, 3.36f, j / float(nz))}, {mixf(g0, g1, (i + 1) / float(nx)), -.1065f, mixf(.36f, 3.36f, (j + 1) / float(nz))}, {mixf(g0, g1, i / float(nx)), -.1065f, mixf(.36f, 3.36f, (j + 1) / float(nz))}, L); } /* olive-brown runs in the sunk panel (drone2 448 s) */'),
 ('ck::dye(b, v0, [](vec3 p) { return blend({255, 252, 246}, {240, 226, 202}, p.z / 3.4f); });',
  'ck::dye(b, v0, [](vec3 p) { const Tint t = blend({255, 252, 246}, {240, 226, 202}, p.z / 3.4f); if (p.y > -.108f && p.y < -.106f) return blend(t, {176, 158, 122}, clampf(1.5f * ck::cloud(p.x * 7 + 2, p.z * .55f, 17) - .22f, 0, 1) * clampf(.35f + p.z / 3.6f, 0, 1)); return t; });'),
])
ed('src/b_schermerhorn.cpp', [
 ('ck::dye(b, v0, [](vec3 p) { return ck::blend({250, 251, 250}, {232, 220, 200}, (p.z - 1.2f) / 2.6f); });', 'ck::dye(b, v0, [W](vec3 p) { const float d = std::max(std::fabs(p.x) - W[0], p.z - HT[0]), t = clampf((p.z - .8f) / 2.6f, 0, 1); return d < .10f ? ck::blend({240, 230, 212}, {208, 186, 150}, t) : d < .22f ? ck::blend({250, 246, 238}, {226, 210, 184}, t) : ck::blend({250, 251, 250}, {238, 230, 216}, t); });'),
])
