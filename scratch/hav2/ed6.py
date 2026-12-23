def F(p):
    s=open(p).read()
    def R(a,b,n=1):
        nonlocal s
        c=s.count(a); assert c==n or (n==0 and c>0),(p,c,a[:90]); s=s.replace(a,b)
    def W(): open(p,'w').write(s)
    return R,W
R,W=F('src/b_chandler.cpp')
R("const Tint cu{216, 214, 206};","const Tint cu{128, 168, 156};")
R("q.welt = {160, 190, 174}; q.wm = CP;","q.welt = {206, 226, 212}; q.wm = CP;"); R("q.ww = .055f;","q.ww = .075f;")
W()
R,W=F('src/b_havemeyer.cpp')
R(" vec3 A = P(tip + .1f, -.5f, .05f), C = P(0, -.5f, .05f), D = P(0, back, .05f), G = P(tip + .1f, .6f, .05f); if (e < 0) b.quad(A, G, D, C, M_COPPER); else b.quad(A, C, D, G, M_COPPER); }"," }      // the little roof behind it: b_havemeyer_roof.cpp")
R("const float back = 7.6f; for","for")
W()
R,W=F('src/b_havemeyer_roof.cpp')
R("CU{246, 254, 238}","CU{255, 253, 243}"); R("CKB{170, 150, 134}","CKB{240, 232, 206}")
R("q.welt = {186, 206, 194};","q.welt = {228, 236, 226}; q.vary = .022f; q.ww = .02f;")
R("if (h > .955f) k = std::max(k, .7f);","if (h > .97f) k = std::max(k, .28f);")
R("b.tint = {104, 106, 108}; b.quad(f[0]","b.tint = {156, 142, 130}; b.quad(f[0]")
R("    hip(b, {W, S, z0}, pw); hip","""    {   // roof over the pediment: two slopes from its raking rims back into the main one, cut off along the valleys
        const float cx = (VW + VE) / 2, yf = 75.60f, zp = 71.244f, sl = .4954f, xt = 7.45f, xv = (zp - z0) / sl, yr = MS + (zp - z0) / ((vw.z - z0) / (vw.y - MS)); const vec3 C0{cx, yf, zp}, D0{cx, yr, zp};
        for (int e = -1; e <= 1; e += 2) { const vec3 A{cx + e * xt, yf, zp - sl * xt}, B{cx + e * xt, MS, zp - sl * xt}, V{cx + e * xv, MS, z0}; sheets(b, std::vector<vec3>{C0, A, B, V, D0}, {0, 1, 0}, laid(12 + e)); bead(b, V + vec3{0, 0, .01f}, D0, .022f); } bead(b, C0, D0, .035f); }
    hip(b, {W, S, z0}, pw); hip""")
W()
R,W=F('src/b_havemeyer_wing.cpp')
R("b.tint = {120, 132, 117}; b.box({a, d, 68.25f}, {c, e, z1}, M_PAINT, 16 | 32);","b.tint = {86, 112, 94}; b.box({a, d, 68.25f}, {c, e, z1}, M_PAINT, 16 | 32); b.tint = {104, 128, 112}; b.box({a - .008f, d - .008f, 72.40f}, {c + .008f, e + .008f, z1 - .02f}, M_PAINT, 16 | 32);")
R("mas::vary({150, 151, 158}, hash2(i, p + 41), .10f)","mas::vary({112, 114, 122}, hash2(i, p + 41), .14f)")
W()
