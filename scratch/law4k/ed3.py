p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r(".945f, 1.09f, 1.22f, 1.35f, 1.48f, 1.62f}) face",".945f, 1.08f, 1.22f, 1.36f, 1.49f, 1.50f, 1.62f}) face")
r("return shade(C, .95f - .06f * noise2(s * .8f, 3) - up * (.07f + .27f * smoothstep(.34f, .66f, n) * (1 - .7f * drip)));","return shade(C, (.95f - .06f * noise2(s * .8f, 3) - up * ((lane ? .07f : .15f) + .27f * smoothstep(.36f, .62f, n) * (1 - .7f * drip))) * (v.z > D + 1.495f ? .88f : 1.f));")
r("m.quad({0, -lean(.929f) - .003f, .929f}, {L, -lean(.929f) - .003f, .929f}, {L, -lean(.941f) - .003f, .941f}, {0, -lean(.941f) - .003f, .941f}, M_CONCRETE);","{ const float e = .092f; m.quad({e, -lean(.931f) - .003f, .931f}, {L - e, -lean(.931f) - .003f, .931f}, {L - e, -lean(.940f) - .003f, .940f}, {e, -lean(.940f) - .003f, .940f}, M_CONCRETE); }")
i=s.index("m.tint = shade(C, .36f); for (size_t k = 0; k + 1 < p.size()"); s=s[:i]+s[i:].replace("shade(C, .36f)","shade(C, .46f)",1)
open(p,'w').write(s)
