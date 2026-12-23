p='src/b_law.cpp'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
r("m.tint = {186, 202, 192}; if (length(e - f)","m.tint = {150, 164, 156}; if (length(e - f)")
r("const Tint ZN{146, 163, 176};","const Tint ZN{172, 194, 212};")
i=s.index("    // the ivy trough: a leaning"); s=s[:i]+s[i:].replace("black with damp above its joint and washed clean below, over the ribbon of basement windows","dark with damp under the ivy and washed clean below, over the ribbon of basement windows; on the plaza side cast in two lifts with a thin joint",1)
r("/ .24f)); for (int i = 0; i < n; i++) q.push_back(p[k] + (p[k + 1] - p[k]) * (float(i) / n));","/ .18f)); for (int i = 0; i < n; i++) q.push_back(p[k] + (p[k + 1] - p[k]) * (float(i) / n));")
i=s.index("        v0 = m.v.size(); m.sweep(q, false, {{-.14f, .55f}, {-.035f, 1.03f}}"); j=s.index("    trough({{te, LY1 - 1.6f}")
s=s[:i]+'''        auto lean = [](float h) { return -.14f + (h - .55f) * .131f; }; std::vector<vec2> face; for (float h : {.55f, .74f, .925f, .945f, 1.09f, 1.22f, 1.35f, 1.48f, 1.62f}) face.push_back({lean(h), h});
        v0 = m.v.size(); m.sweep(q, false, face, D, M_CONCRETE); paint(m, v0, [&](vec3 v) { const bool lane = v.y > LY1 + .2f; const float s = v.x + v.y, bend = .5f * noise2(s * .8f, v.z * 1.1f + 7), n = noise2(s * .55f + 5, v.z * 1.2f) * .22f + noise2(s * 1.9f + bend * 3 + v.z * 1.5f, v.z * 2.2f) * .34f + noise2(s * 4.3f + v.z * 2, v.z * 2.6f) * .44f, up = lane ? smoothstep(49.05f, 49.85f, v.z) : smoothstep(D + .93f, D + .945f, v.z) * (.75f + .25f * smoothstep(49.3f, 49.9f, v.z)), drip = smoothstep(.70f, .86f, noise2(s * 2.7f + 40, 2)); return shade(C, .95f - .06f * noise2(s * .8f, 3) - up * (.07f + .27f * smoothstep(.34f, .66f, n) * (1 - .7f * drip))); });
        v0 = m.v.size(); m.sweep(q, false, {{0, 1.62f}, {-.2f, 1.62f}, {-.22f, 1.4f}}, D, M_CONCRETE); paint(m, v0, [&](vec3) { return shade(C, .6f); });
        m.tint = shade(C, .36f); for (size_t k = 0; k + 1 < p.size(); k++) { vec2 d = normalize(p[k + 1] - p[k]); const float L = length(p[k + 1] - p[k]), f0 = -lean(.55f) - .003f, f1 = -.003f; m.frame({p[k].x, p[k].y, D}, std::atan2(d.y, d.x)); const int n = std::max(1, int(L / 2.46f + .5f)); for (int i = 1; i < n; i++) { const float x = L * i / n; m.quad({x - .005f, f0, .55f}, {x + .005f, f0, .55f}, {x + .005f, f1, 1.62f}, {x - .005f, f1, 1.62f}, M_CONCRETE); } if (std::fabs(d.y) > .5f && p[k].x < 170) m.quad({0, -lean(.929f) - .003f, .929f}, {L, -lean(.929f) - .003f, .929f}, {L, -lean(.941f) - .003f, .941f}, {0, -lean(.941f) - .003f, .941f}, M_CONCRETE); } off(m); };
'''+s[j:]
open(p,'w').write(s)
