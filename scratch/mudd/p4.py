import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('void baseWin(Wall& f, Rng& g, float x, float hw) {','void baseWin(Wall& f, Rng& g, float x, float hw, bool panel) {')
rep('f.slab(x - hw, x + hw, .10f, .30f, 50.45f, 51.75f, 8, {210, 220, 230}); f.hline(x - hw, x + hw, 51.71f, .08f, JDEEP, .09f);','if (panel) { f.slab(x - hw, x + hw, .10f, .30f, 50.45f, 51.75f, 8, {210, 220, 230}); f.hline(x - hw, x + hw, 51.71f, .08f, JDEEP, .09f); }')
rep('q{{xb, 48.3f, 51.75f, .95f}}; f.stone(0, W, 45.2f, 53.6f, q, .30f, 0, PALE, 53.6f); baseWin(f, g, xb, .95f);','q{{xb, 48.3f, 50.45f, .95f}}; f.stone(0, W, 45.2f, 53.6f, q, .30f, 0, PALE, 53.6f); baseWin(f, g, xb, .95f, false);')
rep('xw = e ? u0 + 1.67f : u1 - 1.67f; std::vector<Opening> q{{xw, 48.3f, 51.75f, .74f}}; r.stone(u0, u1, 41.6f, SZC, q, .34f); baseWin(r, g, xw, .74f);','xw = e ? u0 + 1.67f : u1 - 1.67f; const bool south = e != s; const float xs = s ? 2.35f : L - 2.35f;      // towards the plaza the return has the same deep slot as the front, towards the street a window\n            std::vector<Opening> q{south ? Opening{xs, 47.7f, 51.3f, .85f} : Opening{xw, 48.3f, 51.75f, .74f}}; r.stone(u0, u1, 41.6f, SZC, q, south ? 1.5f : .34f); if (south) { r.win("mu_tall", xs, 1.2f, 47.7f, 51.3f, 1.7f, {92, 118, 118}, roomSeed(g, 0)); r.quad(xs - .85f, xs + .85f, 47.7f, 51.3f, 1.52f, M_DARK); r.vline(s ? .02f : L - .02f, 48.15f, 51.3f, .035f, JDEEP); } else baseWin(r, g, xw, .74f, true);')
rep('f.vline(s < 0 ? -16.35f : 16.35f, 48.1f, SZC, .02f, JOINT);','f.vline(s < 0 ? -16.35f : 16.35f, 48.1f, SZC, .02f, JOINT); f.vline(s * (SH - .02f), 48.15f, 51.3f, .035f, JDEEP); f.vline(s * 18.55f, 51.3f, SZC, .02f, JOINT);')
open(p,'w').write(s)
