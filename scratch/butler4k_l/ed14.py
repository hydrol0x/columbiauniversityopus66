p='src/b_butler.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index('\n          q.m.frame({g.o.x, g.o.y, 0}, g.yaw); if (std::abs(k) > 1) { grime('); j=s.index('}); } }',i)+len('}); } }')
s=s[:i]+' }'+s[j:]
R('    if (const int c = w.proto("butler_col"); c >= 0) for','''    { Face g{fp(f, xd - XP, YF - YB, 0), PI, 2 * XP}; for (int k = -7; k <= 7; k++) if (std::abs(k) > 1) { const float x = XP - BX(k), a = std::max(0.f, x - 1.32f), b = std::min(2 * XP, x + 1.32f); grime(w, g, a, b, 50.115f, 50.88f, -.002f, 48, 6, T, [&](float u, float z) {      // stains that run down from the sills over the names
          const float t = clampf((50.88f - z) / .765f, 0, 1), c = nz1(u * 3.1f + k * 7.f, 41), e = clampf((std::fabs(u - x) - .75f) / .4f, 0, 1), q = clampf((1.25f * c * c + .55f * nz1(u * 11 + k * 3.f, 42) - .35f) * (1 - .55f * t) + .45f * e * nz2(u * 2.2f, z * 3, 43), 0, 1) * clampf((1 - t) * 4, 0, 1) * clampf(std::min(u - a, b - u) * 6, 0, 1); return vec3{1 - .36f * q, 1 - .39f * q, 1 - .38f * q}; }); } }
    if (const int c = w.proto("butler_col"); c >= 0) for''')
open(p,'w').write(s)
p='tools/blender/b_butler_carved.py'; s=open(p).read()
R('(0, .12, .28, .45, .62, .76, .86, .94, .985, 1.) if l == 0 else (0, .3, .62, .84, .95, 1.)','(0, .12, .28, .45, .62, .77, .87, .93, .97, .992, 1.) if l == 0 else (0, .3, .62, .86, .96, 1.)')
R('e = min(.056, .27 *','e = min(.066, .30 *'); R('v = max(0, (u - .76) / .243)','v = max(0, (u - (.70 if i == 5 else .87)) / (.303 if i == 5 else .1303))')
open(p,'w').write(s)
