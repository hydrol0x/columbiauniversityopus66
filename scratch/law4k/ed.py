import re
p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# drum
r("const float k = (Zt(p) - z) * .045f / std::max(1.f, length(d));","const float k = (Zt(p) - z) * .155f / std::max(1.f, length(d));")
i=s.index("        std::vector<vec3> rim; for (int k = 0; k < n; k++) {"); j=s.index("        const size_t N1 = rim.size();")
s=s[:i]+'''        std::vector<vec3> rim; const Tint ZN{146, 163, 176}; for (int k = 0; k < n; k++) { const vec2 a = at(P * k / n), d = at(P * (k + 1) / n); rim.push_back({a.x, a.y, Zt(a)}); const float zb = a.y > -79.2f || d.y > -79.2f ? D - .05f : Z - .1f; const vec3 A{a.x, a.y, Zt(a)}, B{d.x, d.y, Zt(d)}, a0 = wide(a, zb), b0 = wide(d, zb); vec2 o = normalize(vec2{(d - a).y, -(d - a).x}), e = normalize(d - a); auto lift = [&](vec3 p, float f, float al) { return vec3{p.x + o.x * f + e.x * al, p.y + o.y * f + e.y * al, p.z}; };
            m.tint = mas_vary(ZN, 900 + k, .035f); m.quad(a0, b0, B, A, M_SASH); m.tint = shade(ZN, .70f); m.quad(lift(a0, .025f, -.011f), lift(a0, .025f, .011f), lift(A, .025f, .011f), lift(A, .025f, -.011f), M_SASH); m.quad(lift(a0, 0, -.011f), lift(a0, .025f, -.011f), lift(A, .025f, -.011f), lift(A, 0, -.011f), M_SASH); m.quad(lift(a0, .025f, .011f), lift(a0, 0, .011f), lift(A, 0, .011f), lift(A, .025f, .011f), M_SASH);
            for (float z = D + (k % 2 ? .55f : 1.0f) + .2f * hashf(k, 41); z < std::min(A.z, B.z) - .45f; z += 1.83f) if (z > zb + .2f) { m.tint = shade(ZN, .66f); m.quad(lift(wide(a, z - .009f), .006f, 0), lift(wide(d, z - .009f), .006f, 0), lift(wide(d, z + .009f), .006f, 0), lift(wide(a, z + .009f), .006f, 0), M_SASH); } }
'''+s[j:]
# lens
r("m.tint = {104, 120, 114}; if (length(e - f) > .01f) m.quad(a, d, f, e, M_CARPAINT); else m.tri(a, d, e, M_CARPAINT);","m.tint = {186, 202, 192}; if (length(e - f) > .01f) m.quad(a, d, f, e, M_PAINT); else m.tri(a, d, e, M_PAINT);")
r("* .025f, up{0, 0, .015f}; m.tint = {92, 104, 104};","* .03f, up{0, 0, .015f}; m.tint = {74, 84, 84};")
# parapet beside the drum
r("granite(m, W, -6.3f, 0, z0, 49.1f, .10f, 14, 2.3f, TANG, M_GRANITE, false);","granite(m, W, -6.3f, 0, z0, 49.2f, .0f, 14, 2.3f, TANG, M_GRANITE, false);")
r("m.box({-6.3f, .10f, 49.02f}, {.3f, .62f, 49.16f}, M_GRANITE, 16); m.quad({0, .6f, D - .3f}, {-6.3f, .6f, D - .3f}, {-6.3f, .6f, 49.1f}, {0, .6f, 49.1f}, M_GRANITE);","m.box({-6.33f, -.03f, 49.18f}, {.3f, .75f, 49.30f}, M_GRANITE); m.box({-6.3f, .02f, D - .3f}, {0, .72f, 49.19f}, M_GRANITE, 1 | 16 | 32 | 4);")
# soffit
r("const Tint wet = mix({150, 114, 80}, {110, 84, 62}, noise2(p.x * 1.1f + 40, p.y * 1.4f)); return mix(mix(wet, {198, 180, 154}, smoothstep(.48f, .64f, n) * (1 - .8f * in)), {62, 52, 44}, .75f * joint);","const Tint wet = mix({132, 94, 62}, {92, 66, 46}, noise2(p.x * 1.1f + 40, p.y * 1.4f)); return mix(mix(wet, {182, 152, 120}, smoothstep(.47f, .62f, n) * (1 - .8f * in)), {54, 42, 32}, .7f * joint);")
r("float n = .42f * noise2(p.x * .62f + 3, p.y * .8f + 9) + .26f * noise2(p.x * 2.1f + 17, p.y * 1.9f) + .20f * noise2(p.x * 5.3f, p.y * 6.1f + 5) + .12f * noise2(p.x * 13.f, p.y * 14.f + 2);","float n = .30f * noise2(p.x * .62f + 3, p.y * .8f + 9) + .24f * noise2(p.x * 2.1f + 17, p.y * 1.9f) + .24f * noise2(p.x * 4.7f, p.y * 6.1f + 5) + .22f * noise2(p.x * 7.1f, p.y * 7.4f + 2);")
# trough: fine wisps instead of broad blobs, a thin joint
r("{{-.14f, .55f}, {-.06f, 1.02f}}","{{-.14f, .55f}, {-.035f, 1.03f}}"); r("{{-.06f, 1.02f}, {-.03f, 1.045f}, {-.021f, 1.19f}","{{-.035f, 1.03f}, {-.03f, 1.045f}, {-.021f, 1.19f}")
r("n = noise2(s * .55f + 5, v.z * 1.2f) * .35f + noise2(s * 2.3f + bend * 3 + v.z * 1.5f, v.z * 2.4f) * .40f + noise2(s * 6.1f + v.z * 3, v.z * 5.f) * .25f,","n = noise2(s * .55f + 5, v.z * 1.2f) * .24f + noise2(s * 1.9f + bend * 3 + v.z * 1.5f, v.z * 3.4f) * .34f + noise2(s * 3.9f + v.z * 3, v.z * 6.5f) * .42f,")
r("shade(C, .86f - .27f * smoothstep(.28f, .66f, n) * smoothstep(49.42f, 49.62f, v.z) + .12f * drip)","shade(C, .84f - .20f * smoothstep(.34f, .66f, n) * smoothstep(49.40f, 49.55f, v.z) + .10f * drip)")
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
r("else if (kind == 1) { if (r > .62) continue; a = step(abs(f), .39) * step(z, 2.5 + .2 * g); q = vec3(.40, .23, .085); }","else if (kind == 1) { if (r > .42) continue; a = step(abs(f), .39) * step(z, 2.3 + .2 * g); q = vec3(.34, .22, .10); }")
open(p,'w').write(s)
