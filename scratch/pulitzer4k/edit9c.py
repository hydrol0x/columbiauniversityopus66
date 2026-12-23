F='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/b_pulitzer.cpp'
s=open(F).read()
i=s.index('    for (float x : {X0 - .24f, X1 + .24f}) for (float y : {Y0 - .24f, Y1 + .24f}) { b.frame({0, 0, 0}); b.tint = {214, 224, 216};'); j=s.index('    hipRoof(w, base, ZEAVE',i)
s=s[:i]+r'''    for (int c = 0; c < 4; c++) {      // the coping rises over the last .8 m to a point at each corner
        const float sx = c & 1 ? -1.f : 1.f, sy = c & 2 ? -1.f : 1.f, x = sx > 0 ? X0 - .675f : X1 + .675f, y = sy > 0 ? Y0 - .675f : Y1 + .675f, z0 = 68.13f, T = .10f, L = .82f, H1 = .40f; b.frame({0, 0, 0}); b.tint = {214, 222, 214}; for (int k = 0; k < 2; k++) { const vec3 d = k ? vec3{0, sy, 0} : vec3{sx, 0, 0}, n = k ? vec3{sx, 0, 0} : vec3{0, sy, 0}; const bool fl = (k ? -sx * sy : sx * sy) > 0; auto at = [&](float t, float u, float h) { return vec3{x, y, z0} + d * t + n * u + vec3{0, 0, h}; }; auto tri = [&](vec3 p, vec3 q, vec3 r) { if (fl) b.tri(p, q, r, M_COPPER); else b.tri(q, p, r, M_COPPER); }; auto quad = [&](vec3 p, vec3 q, vec3 r, vec3 t) { if (fl) b.quad(p, q, r, t, M_COPPER); else b.quad(q, p, t, r, M_COPPER); };
            tri(at(0, 0, 0), at(L, 0, 0), at(0, 0, H1)); tri(at(L, T, 0), at(T, T, 0), at(T, T, H1 * (1 - T / L))); quad(at(0, 0, H1), at(L, 0, 0), at(L, T, 0), at(T, T, H1 * (1 - T / L))); b.tint = {150, 162, 154}; b.cyl(at(.55f, -.004f, -.24f), at(.55f, .02f, -.24f), .10f, .10f, 9, M_COPPER); b.cyl(at(.55f, -.03f, -.24f), at(.55f, .02f, -.24f), .05f, .05f, 8, M_COPPER); b.tint = {214, 222, 214}; } b.tint = {}; }
'''+s[j:]
s=s.replace('for (float x : {X0 + .95f, X1 - .95f}) { w.put("pz_akro"','for (float x : {X0 + .75f, X1 - .75f}) { w.put("pz_akro"').replace('for (float y : {Y0 + .95f, Y1 - .95f}) { w.put("pz_akro"','for (float y : {Y0 + .75f, Y1 - .75f}) { w.put("pz_akro"')
open(F,'w').write(s)
A='/home/user/columbiauniversityopus66/.claude/worktrees/agent-aa5636a3fb3c10fcb/src/ashlar.h'
t=open(A).read(); a='float f = .60f, int ao = 95)'; assert t.count(a)==1; t=t.replace(a,'float f = .72f, int ao = 135)'); open(A,'w').write(t)
