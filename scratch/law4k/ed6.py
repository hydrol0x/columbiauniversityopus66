p='src/b_law.cpp'; s=open(p).read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:90]; s=s.replace(a,b)
R('2, 25, 1.4f);\n}','2, 90, 1.4f);\n}')
R('length(p[k + 1] - p[k]) / .62f)','length(p[k + 1] - p[k]) / .24f)')
R('{{-.06f, 1.02f}, {-.03f, 1.045f}, {-.015f, 1.33f}, {0, 1.62f}}','{{-.06f, 1.02f}, {-.03f, 1.045f}, {-.021f, 1.19f}, {-.014f, 1.33f}, {-.007f, 1.48f}, {0, 1.62f}}')
R('float s = v.x + v.y, n = noise2(s * .9f + 5, v.z * 1.4f) * .6f + noise2(s * 2.9f, v.z * .8f) * .4f; return shade(C, .80f - .46f * smoothstep(.22f, .66f, n) * smoothstep(49.4f, 49.75f, v.z));','const float s = v.x + v.y, bend = .5f * noise2(s * .8f, v.z * 1.1f + 7), n = noise2(s * .55f + 5, v.z * 1.2f) * .35f + noise2(s * 2.3f + bend * 3 + v.z * 1.5f, v.z * 2.4f) * .40f + noise2(s * 6.1f + v.z * 3, v.z * 5.f) * .25f, drip = smoothstep(.74f, .88f, noise2(s * 2.7f + 40, 2)) * smoothstep(50.1f, 49.7f, v.z); return shade(C, .80f - .36f * smoothstep(.28f, .66f, n) * smoothstep(49.42f, 49.62f, v.z) + .12f * drip);')
# gallery cheeks: mould
R('const Tone tn = cast(BX, zt, .5f, .7f);','const Tone tn = [=](vec3 v) { const float q = v.x + v.y, n = .45f * noise2(q * .9f + 3, v.z * .8f) + .35f * noise2(q * 2.2f + 9, v.z * 1.3f) + .20f * noise2(q * 5.f, v.z * 3.1f), top = smoothstep(zt - 2.6f, zt, v.z); return shade(BX, .96f - .40f * smoothstep(.36f, .70f, n) * (.35f + .65f * top) - .14f * smoothstep(zt - .4f, zt, v.z)); };')
R('{x0, rear, zt}; const Tone tn','{x0, rear, zt}; const Tone tn'); R('veil(m, q, p, t, r, .7f, .7f, M_CONCRETE, tn); else veil(m, p, q, r, t, .7f, .7f, M_CONCRETE, tn);','veil(m, q, p, t, r, .28f, .28f, M_CONCRETE, tn); else veil(m, p, q, r, t, .28f, .28f, M_CONCRETE, tn);')
# wing roof: black moss outside the screen
R('.8f, .8f, M_CONCRETE, soot({208, 211, 203}, {170, 172, 164}, .50f)','.55f, .55f, M_CONCRETE, moss')
R('    m.tint = {}; veil(m, {X0 + .5f, Y0 + .5f, Z - .02f}','    const Tone base = soot({208, 211, 203}, {170, 172, 164}, .50f), moss = [=](vec3 v) { const bool rim = v.x < 149.75f || v.y < -88.45f; const float n = .6f * noise2(v.x * 1.1f + 70, v.y * 1.1f) + .4f * noise2(v.x * 3.4f, v.y * 3.4f + 8); return mix(base(v), {74, 74, 70}, (rim ? .75f : .25f) * smoothstep(rim ? .46f : .62f, rim ? .64f : .80f, n)); };\n    m.tint = {}; veil(m, {X0 + .5f, Y0 + .5f, Z - .02f}')
open(p,'w').write(s)
