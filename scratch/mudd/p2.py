import sys
p=sys.argv[1]; s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep('for (float z : {SG + .62f, SG + 1.05f, 52.1f}) {','for (float z : {SG + .82f, SG + 1.03f, 52.4f}) {')
rep('m.tint = {196, 208, 220}; m.box({-.19f, -.006f, 0}, {.19f, .004f, 3.9f}, ST, 8);','m.tint = {206, 219, 232}; m.box({-.12f, -.003f, 0}, {.12f, .004f, 3.9f}, ST, 8);')
rep('* .135f * std::sin(z * 7.5f), -.010f, z}; }; const vec3 a = P(k), b = P(k + 1), w{.028f, 0, 0}, h{0, -.026f, 0};','* .075f * std::sin(z * 7.5f), -.005f, z}; }; const vec3 a = P(k), b = P(k + 1), w{.018f, 0, 0}, h{0, -.016f, 0};')
rep('vec3 c{0, -.036f, z}; const float r = .058f; vec3 q[4] = {{-r, -.006f, z}, {0, -.006f, z - r * 1.4f}, {r, -.006f, z}, {0, -.006f, z + r * 1.4f}};','vec3 c{0, -.022f, z}; const float r = .034f; vec3 q[4] = {{-r, -.003f, z}, {0, -.003f, z - r * 1.6f}, {r, -.003f, z}, {0, -.003f, z + r * 1.6f}};')
rep('two strands crossing up a sunk panel, a boss in every loop','two fine strands crossing, a boss in every loop, cut so shallow that only raking light finds it')
open(p,'w').write(s)
