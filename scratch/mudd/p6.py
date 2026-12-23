import sys
p=sys.argv[1]; s=open(p).read()
i=s.index('    // the glazed bridge to the next building, on a shallow arched truss\n'); j=s.index('    { const float a = east ? xo : -34.9f',i); k=s.index('\n}\n',j)
new='''    // the glazed bridge to the next building: a narrow glass box hung between two light arched trusses (seconds 536, 588, 590)
    { const float a = east ? xo : -34.9f, c = east ? 37.05f : xo, y0 = 185.85f, y1 = 189.15f, dg = .6f, zf = 67.95f, zt = 71.72f, SW = c - a; const Tint FR{188, 196, 192}, FD{96, 116, 118}, BAND{118, 150, 156}; const int n = 7; const float p = SW / n;
      block(w, a, c, y0 + dg, y1 - dg, 67.74f, zf, M_SASH, {150, 134, 134}, 0); block(w, a, c, y0 + dg - .08f, y1 - dg + .08f, zt, 71.96f, M_SASH, FR, 0);
      for (int e = 0; e < 2; e++) { Wall q(w, e ? c : a, e ? y1 : y0, e ? PI : 0); auto zb = [&](float x) { const float t = 2 * x / SW - 1; return 66.52f + .92f * (1 - t * t); };
          for (int i = 0; i < 16; i++) { const float x0 = SW * i / 16, x1 = SW * (i + 1) / 16, h = .13f, d = .12f; const float b0 = zb(x0), b1 = zb(x1); q.on(FR); m.quad({x0, 0, b0}, {x1, 0, b1}, {x1, 0, b1 + h}, {x0, 0, b0 + h}, M_SASH); m.quad({x0, d, b0}, {x1, d, b1}, {x1, 0, b1}, {x0, 0, b0}, M_SASH); m.quad({x1, d, b1}, {x0, d, b0}, {x0, d, b0 + h}, {x1, d, b1 + h}, M_SASH); m.quad({x0, 0, b0 + h}, {x1, 0, b1 + h}, {x1, d, b1 + h}, {x0, d, b0 + h}, M_SASH); q.off(); }
          for (float z : {67.86f, 72.42f}) q.box(0, SW, .02f, .10f, z, z + (z < 70 ? .10f : .06f), M_SASH, FR, 0); for (int i = 1; i < n; i++) { const float x = i * p; q.box(x - .055f, x + .055f, .0f, .13f, zb(x), 72.42f, M_SASH, FR, 16 | 32); for (float z : {67.86f, 71.78f}) q.box(x - .03f, x + .03f, .13f, dg, z, z + .10f, M_SASH, FR, 8); }
          for (int i = 0; i < n; i++) { const float x0 = i * p, x1 = x0 + p; for (int b = 0; b < 2; b++) { const float z0 = b ? 70.86f : zf, z1 = b ? zt : 68.92f; q.box(x0 + .03f, x1 - .03f, dg - .02f, dg + .03f, z0, z1, M_SASH, BAND, 0); } q.box(x0 - .03f, x0 + .03f, dg - .05f, dg + .05f, zf, zt, M_SASH, FD, 8 | 16 | 32); for (float z : {68.92f, 70.80f}) q.box(x0, x1, dg - .04f, dg + .04f, z, z + .06f, M_SASH, FD, 8); }
          q.pane(0, SW, 68.98f, 70.80f, dg, {196, 222, 218}); }
      Wall q(w, a, y0, 0); Room r2(q); r2.gain = .9f; r2.day = .10f; const float ya = dg + .06f, yb2 = 3.3f - ya; for (int i = 0; i < 4; i++) r2.lamp((i + .5f) * SW / 4, 1.65f, 71.5f); r2.quad({0, ya, 67.96f}, {SW, ya, 67.96f}, {SW, yb2, 67.96f}, {0, yb2, 67.96f}, {110, 118, 122}); r2.quad({0, yb2, 71.70f}, {SW, yb2, 71.70f}, {SW, ya, 71.70f}, {0, ya, 71.70f}, {200, 212, 222}); for (int i = 1; i < n - 1; i++) r2.tube((i + .5f) * p - .42f, (i + .5f) * p + .42f, 1.5f, 1.8f, 71.58f); }'''
s=s[:i]+new+s[k:]
open(p,'w').write(s)
