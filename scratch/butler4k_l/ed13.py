p='tools/blender/b_butler_carved.py'; s=open(p).read(); a=s.index('    rs = (9, 5)[l]; t = np.linspace(0, 1, rs)\n'); e=s.index('    for s in (-1, 1):',a)
s=s[:a]+'''    rs = (9, 5)[l]; t = np.linspace(0, 1, rs)
    us = A((0, .12, .28, .45, .62, .76, .86, .94, .985, 1.) if l == 0 else (0, .3, .62, .84, .95, 1.), float); fine = np.linspace(0, 1, 60); C, Dn = [], []      # nine hollow lobes that bend outwards and close into a rounded shell with sharp rims
    for i in range(-5, 6):
        r = i / 4; ph = np.radians(26 * r + 100 * r * fine ** .75); ln = .485 - .235 * min(1.2, abs(r)) ** 1.25; X = ln * np.concatenate([[0], np.cumsum((np.sin(ph[1:]) + np.sin(ph[:-1])) / 2) / 59]); Z = ln * np.concatenate([[0], np.cumsum((np.cos(ph[1:]) + np.cos(ph[:-1])) / 2) / 59])
        C.append(np.stack([np.interp(us, fine, X), np.interp(us, fine, Z)], 1)); g = np.interp(us, fine, ph); Dn.append(np.stack([np.sin(g), np.cos(g)], 1))
    for i in sorted(range(1, 10), key=lambda i: -abs(i - 5)):
        rows = []
        for k, u in enumerate(us):
            e = min(.056, .27 * (np.linalg.norm(C[i][k] - C[i - 1][k]) + np.linalg.norm(C[i + 1][k] - C[i][k])) + .010); v = max(0, (u - .76) / .243); e = max(.004, e * (math.sqrt(max(0, 1 - v * v)) if i != 5 else max(0, 1 - v) ** .75)); d = Dn[i][k]; q = V(d[1], 0, -d[0]); P = V(C[i][k][0], -.105 - .075 * math.sin(PI * min(1, u * .86)) - .006 * (i % 2), .165 + C[i][k][1]); h = .032 * min(1, u * 4) * min(1, e / .03)
            rows.append([P - q * e, P - q * e * .80 + V(0, .004, 0), P - q * e * .42 + V(0, h * .8, 0), P + V(0, h, 0), P + q * e * .42 + V(0, h * .8, 0), P + q * e * .80 + V(0, .004, 0), P + q * e] if l == 0 else [P - q * e, P + V(0, h, 0), P + q * e])
        b.grid(A(rows))
'''+s[e:]
a='b.mat(mat("VERDIGRIS", (92, 108, 104)))'; assert s.count(a)==1; s=s.replace(a,'b.mat(mat("VERDIGRIS", (98, 134, 126)))')
open(p,'w').write(s)
