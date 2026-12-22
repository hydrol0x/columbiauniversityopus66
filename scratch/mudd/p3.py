import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('if (k == 3) q.push_back({u, 46.24f, 50.2f, .80f}); else q.push_back({u, 46.85f, 50.2f, k < 3 ? .86f : .60f}); }','if (k == 3) q.push_back({u, 46.24f, 50.2f, .64f}); else q.push_back({u, 46.5f, 50.2f, k < 3 ? .72f : .59f}); }')
rep('if (o.hw == .80f) f.win("mu_door", o.x, .20f, o.z0, 49.45f, 1.6f, DK, roomSeed(g, 0)); else {','if (o.hw == .64f) { f.win("mu_one", o.x, .20f, o.z0, 48.42f, 1.28f, DK, roomSeed(g, 2)); f.win("mu_one", o.x, .20f, 48.42f, 49.45f, 1.28f, DK, roomSeed(g, 0)); f.box(o.x - .55f, o.x + .55f, .16f, .24f, 46.26f, 46.52f, M_SASH, DK, 8); f.box(o.x - .5f, o.x + .5f, .12f, .16f, 47.22f, 47.28f, M_SASH, {186, 188, 188}, 0); } else {')
rep('f.box(u - .11f, u + .11f, -.24f, 0, 49.72f, 49.90f, M_GLOBE','f.box(u - .11f, u + .11f, -.24f, 0, 49.70f, 49.90f, M_GLOBE')
rep('const float u = MX1 - 45.0f; f.box(u - .06f, u + .06f, -.40f, 0, 49.28f, 49.36f, M_IRON); f.box(u - .22f, u - .06f, -.46f, -.20f, 49.12f, 49.30f, M_IRON);','const float u = MX1 - 44.8f; f.box(u - .05f, u + .05f, -.42f, 0, 48.92f, 49.00f, M_IRON); f.box(u - .10f, u + .34f, -.56f, -.36f, 48.74f, 48.94f, M_IRON);')
rep('118.08f, 118.52f, 173.0f, 198.42f, zc, 47.0f','118.08f, 118.52f, 173.0f, 198.62f, zc, 47.0f'); rep('117.98f, 118.64f, 173.0f, 198.36f, 47.0f, 47.16f','117.98f, 118.64f, 173.0f, 198.55f, 47.0f, 47.16f')
rep('{{118.0f, 198.2f, 47.26f}, {117.86f, 198.0f, 47.26f}','{{118.0f, 198.5f, 47.26f}, {117.86f, 198.3f, 47.26f}')
rep('b = mixf(173.2f, 195.3f, (k + 1) / 7.f); v.push_back({{112.2f, a, z}, {118.0f, a, z}, {118.0f, b, z}}); v.push_back({{112.2f, a, z}, {118.0f, b, z}, {112.2f, b, z}}); }','b = mixf(173.2f, 195.3f, (k + 1) / 7.f); v.push_back({{112.2f, a, z}, {118.0f, a, z}, {118.0f, b, z}}); v.push_back({{112.2f, a, z}, {118.0f, b, z}, {112.2f, b, z}}); }\n    auto& q = w.ground["pinkgranite"]; for (int k = 0; k < 22; k++) { const float a = 30.6f + 3.98f * k, b = a + 3.98f; q.push_back({{a, 198.38f, z}, {b, 198.38f, z}, {b, 198.64f, z}}); q.push_back({{a, 198.38f, z}, {b, 198.64f, z}, {a, 198.64f, z}}); }       // and stopped short of the parapet')
open(p,'w').write(s)
