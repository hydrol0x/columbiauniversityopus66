import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('''n.slab(-SH, SH, -.40f, .1f, 46.42f, 47.12f, 8); { size_t v0 = m.v.size(); m.frame({n.o.x, n.o.y, 0}, n.yaw); m.tint = PALE; m.tube({{-R, -.42f, 46.72f}, {R, -.42f, 46.72f}}, .43f, 18, ST); n.off(); n.clean(v0); }''','''n.slab(-SH, SH, -.20f, .1f, 46.42f, 47.12f, 8); { size_t v0 = m.v.size(); m.tint = PALE; const float yr = SYN + .20f, xr = R + .69f; m.tube({{SC - xr, 189.6f, 46.72f}, {SC - xr, yr, 46.72f}, {SC + xr, yr, 46.72f}, {SC + xr, 189.6f, 46.72f}}, .43f, 18, ST); m.tint = {}; n.clean(v0); }''')
i=s.index('      for (int s = 0; s < 2; s++) { const float a = s ? xb : -26.7f'); j=s.index('    // copper hip round an open well')
s=s[:i]+'''      for (int s = 0; s < 2; s++) { const float a = s ? xb : SC - R - .46f, c = s ? SC + R + .46f : xa; size_t v0 = m.v.size(); block(w, a, c, 189.6f, SYN, 34.6f, 45.92f, ST, ROSE, 16); block(w, a - (s ? 0 : .05f), c + (s ? .05f : 0), 189.6f, SYN + .05f, 45.90f, 46.5f, ST, PALE, 16); block(w, a - (s ? 0 : .2f), c + (s ? .2f : 0), 189.6f, SYN + .2f, 46.45f, 47.12f, ST, PALE, 16); n.clean(v0); } }
'''+s[j:]
rep('const float u0 = e ? c : 0, u1 = e ? L : a, x = (u0 + u1) / 2; std::vector<Opening> q{{x, 48.3f, 51.75f, .74f}}; r.stone(u0, u1, 41.6f, SZC, q, .34f); baseWin(r, g, x, .74f);','const float u0 = e ? c : 0, u1 = e ? L : a, x = (u0 + u1) / 2, xw = e ? u0 + 1.67f : u1 - 1.67f; std::vector<Opening> q{{xw, 48.3f, 51.75f, .74f}}; r.stone(u0, u1, 41.6f, SZC, q, .34f); baseWin(r, g, xw, .74f);')
# bridge: open underside, two light ribs with short hangers, pale bowed soffit between
rep('return 66.25f + .75f * (1 - t * t); };','return 66.78f + .42f * (1 - t * t); };')
rep('m.quad({x0, .30f, bz(x0)}, {x1, .30f, bz(x1)}, {x1, -.02f, bz(x1)}, {x0, -.02f, bz(x0)}, M_SASH); q.off(); }','m.quad({x0, 1.66f, bz(x0) + .12f}, {x1, 1.66f, bz(x1) + .12f}, {x1, -.02f, bz(x1)}, {x0, -.02f, bz(x0)}, M_SASH); q.off(); }')
open(p,'w').write(s)
