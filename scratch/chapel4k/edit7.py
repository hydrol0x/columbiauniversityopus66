import re
def rep(t,a,b,n=1):
    assert t.count(a)>=1,(t.count(a),a[:90]); return t.replace(a,b) if n==0 else t.replace(a,b,n)
p='src/stpauls.h'; t=open(p).read(); t=rep(t,"BLK{112, 96, 98}","BLK{138, 122, 120}"); open(p,'w').write(t)
p='src/b_stpauls.cpp'; t=open(p).read()
# bench wall: longer middle, nearer the church
t=rep(t,"y0 = -1.62f, h = .15f, X = 3.66f, C = 1.56f;","y0 = -1.46f, h = .15f, X = 3.66f, C = 2.22f;")
t=rep(t,"y0 - .12f, y0 + .12f, 9, true)","y0 - .12f, y0 + .12f, 5, true)")
t=rep(t,"x0 = m - 1.50f, x1 = m + 1.50f; b.quad({x0, yf + r, zs}","x0 = m - 1.95f, x1 = m + 1.95f; b.quad({x0, yf + r, zs}")
t=rep(t,"bx(m - 1.46f, m + 1.46f, yb - .03f, yb, zs, zs + .03f, 32);","bx(m - 1.90f, m + 1.90f, yb - .03f, yb, zs, zs + .03f, 32);")
t=rep(t,"for (float x : {-1.03f, -.73f, .73f, 1.03f})","for (float x : {-1.50f, -1.16f, 1.16f, 1.50f})")
# glass: smaller, darker panes, bars that follow the bend
t=rep(t,"const int NX = 8, NZ = 24;","const int NX = 11, NZ = 34;")
t=rep(t,"b.tint = {uint8_t(q.r * l), uint8_t(q.g * l), uint8_t(q.b * l)}; std::vector<vec3> v;","const float gy = (q.r + q.g + q.b) / 3.f; auto dim = [&](uint8_t c) { return uint8_t((c * .82f + gy * .18f) * l * .80f); }; b.tint = {dim(q.r), dim(q.g), dim(q.b)}; std::vector<vec3> v;")
t=rep(t,"- .0035f); }","- .0022f); }")
a=t.index("            for (float z : {50.76f, 52.0f, 53.28f})"); e=t.index("\n",a)
t=t[:a]+"            for (float z : {50.76f, 52.0f, 53.28f}) A.ledge(x - r1, x + r1, z, z + .050f, yg, .05f, LEAD, M_IRON); A.ledge(x - r1, x + r1, 50.39f, 50.405f, yg, .012f, {104, 100, 108}, M_PAINT); }"+t[e:]
open(p,'w').write(t)
p='src/b_buell.cpp'; t=open(p).read()
t=rep(t,"TRIM{166, 156, 151}","TRIM{142, 133, 129}"); t=rep(t,"CU{200, 206, 196}","CU{250, 234, 222}"); t=rep(t,"SL{88, 96, 107}","SL{82, 91, 100}")
t=rep(t,"Tint t = SL, float am = .11f)","Tint t = SL, float am = .06f)")
t=rep(t,"const float y0 = -p[1] * .92f, y1 = -p[1] * .60f;","const float y0 = -p[1] * .80f, y1 = -p[1] * .60f;")
# a thin white metal edge that hides the ends of the slates
t=rep(t,"        b.tint = TRIM; q(E(0, -pr), A(0, -pr), A(0, -pr + .09f), E(0, -pr + .09f), T);","        b.tint = {200, 194, 190}; q(E(0, -pr), A(0, -pr), A(-.055f, -pr), E(-.055f, -pr), T); q(E(-.055f, -pr), A(-.055f, -pr), A(-.055f, -pr + .028f), E(-.055f, -pr + .028f), T); q(E(-.055f, -pr + .028f), A(-.055f, -pr + .028f), A(0, -pr + .028f), E(0, -pr + .028f), T);\n        b.tint = TRIM; q(E(0, -pr), A(0, -pr), A(0, -pr + .09f), E(0, -pr + .09f), T);")
t=rep(t,"rake(w, f, m, hw + .10f, zr + .03f, .58f, .36f);","rake(w, f, m, hw + .10f, zr - .015f, .58f, .36f);")
# smaller roof vents, brown slats close in tone to the dark behind them
t=rep(t,"d1 = .86f, d0 = .48f, hw = .42f;","d1 = .80f, d0 = .46f, hw = .35f;"); t=rep(t,"m.tint = {70, 77, 88}; if (e > 0) { m.tri(q2, R, A2, S);","m.tint = {58, 63, 70}; if (e > 0) { m.tri(q2, R, A2, S);")
t=rep(t,"m.tint = {74, 66, 66}; m.quad(p + g - t * h","m.tint = {48, 43, 43}; m.quad(p + g - t * h")
# gable: sill flush with the frame, plain wall a little deeper than below
t=rep(t,"bx(w, f, m - u - .06f, m + u + .06f, -.07f, .05f, z0 - .12f, z0, T, ns ? SILL : TRIM, 8);","bx(w, f, m - u - (ns ? .0f : .06f), m + u + (ns ? .0f : .06f), ns ? -.025f : -.07f, .05f, z0 - (ns ? .08f : .12f), z0, T, ns ? SILL : TRIM, 8);")
t=rep(t,"b.tint = ns ? RED : SLB; Mat q = ns ? K : S;","b.tint = ns ? Tint{154, 80, 85} : SLB; Mat q = ns ? K : S;")
t=rep(t,"b.tint = {196, 194, 190}; b.box({x - wd / 2, y0, z}","b.tint = {158, 156, 153}; b.box({x - wd / 2, y0, z}")
# chimneys
t=rep(t,"const Tint q{206, 142, 136};","const Tint q{190, 128, 122};"); t=rep(t,"{132, 162, 146}, M_COPPER); skirt(.36f","{226, 216, 206}, M_COPPER); skirt(.36f"); t=rep(t,"{118, 146, 132}, M_COPPER); }","{190, 200, 188}, M_COPPER); }")
t=rep(t,".045f, {122, 66, 66})",".045f, {96, 58, 60})"); t=rep(t,".045f, {150, 86, 86})",".045f, {120, 74, 76})")
# porch lamp and rooms
t=rep(t,"49.45f), WARM, 80, 5)","49.45f), WARM, 22, 5)"); t=rep(t,"const Tint W1{250, 208, 190};","const Tint W1{250, 200, 144};")
open(p,'w').write(t)
