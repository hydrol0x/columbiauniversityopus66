// A surface that lights itself (Renderer::direct): one pass into a picture with four samples a pixel, as headsets need it. The passes for the screen lean on many frames being laid over one another: their numbers of chance change
// from frame to frame, and the picture moves by parts of a pixel. A head never holds still, so of that only the chance is left, and everything flickers. Here nothing changes unless something moves.
// The same sums as light.frag, less what needs the finished picture (shade between near things, mirrored neighbours, light under the skin) and with one look for the sun instead of forty.
// render.cpp (direct()) puts this in the place of a shader's three outputs and calls litHere() wherever it returns.
#define DIRECT
layout(location = 0) out vec4 oAll; vec4 o0 = vec4(0.), o1 = vec4(0.), o2 = vec4(0.);
float gCov = 1., gRank = .5;      // how much of the pixel it covers (leaves, twigs, limbs), and a number of the card or limb between 0 and 1
#ifdef COVERS      // which of the four samples it gets. Not by GL_SAMPLE_ALPHA_TO_COVERAGE: cards lay a net of dots over the screen for that, and it stands still while the head turns. The number of the card decides on fractions, so thin twigs keep their share together
void covers() { int n = int(gCov * 4. + gRank), k = int(gRank * 3.99); gl_SampleMask[0] = (n > 3 ? 15 : n == 3 ? 15 ^ (1 << k) : n == 2 ? ((k & 1) == 0 ? 9 : 6) : n == 1 ? 1 << k : 0) * 0x11111111; }      // times: where one sum serves several pixels (rim.cpp) the mask holds the samples of all of them
#endif
#include "gi.glsl"
uniform highp sampler2DArray uSM; uniform sampler2D uLights; uniform highp usampler2D uLG;
vec2 vogel(int i, int n, vec2 r) { float a = float(i) * 2.39996 + r.x * 6.2832; return sqrt((float(i) + r.y) / float(n)) * vec2(cos(a), sin(a)); }
vec2 vogel(int i, int n, float r) { return vogel(i, n, vec2(r, .5)); }
#include "strings.glsl"
#include "brdf.glsl"
#include "lamps.glsl"
#include "lowsky.glsl"
#include "crowns.glsl"
// four by four texels of a shadow map with weights that go over into one another: no step, no grain
float sunLay(vec2 u, float z, float layer) {
    vec2 p = u * SMN - .5, i = floor(p), f = p - i; vec4 s = vec4(0.); i = (i + 1.) / SMN; const float t = 1. / SMN; vec4 zz = vec4(z);
    vec4 a = step(zz, textureGather(uSM, vec3(i + vec2(-t, -t), layer))), b = step(zz, textureGather(uSM, vec3(i + vec2(t, -t), layer))), c = step(zz, textureGather(uSM, vec3(i + vec2(-t, t), layer))), d = step(zz, textureGather(uSM, vec3(i + vec2(t, t), layer)));
    vec4 wx = vec4(1. - f.x, 1., 1., f.x), wy = vec4(1. - f.y, 1., 1., f.y);      // gather gives: lower row left and right in w z, upper in x y
    return (dot(a, vec4(wx.x * wy.y, wx.y * wy.y, wx.y * wy.x, wx.x * wy.x)) + dot(b, vec4(wx.z * wy.y, wx.w * wy.y, wx.w * wy.x, wx.z * wy.x)) + dot(c, vec4(wx.x * wy.w, wx.y * wy.w, wx.y * wy.z, wx.x * wy.z)) + dot(d, vec4(wx.z * wy.w, wx.w * wy.w, wx.w * wy.z, wx.z * wy.z))) / 9.;
}
bool sunEnds(vec3 u, int c) { vec4 h = uHeld[c]; return any(lessThan(u.xy, h.xy + 3. / SMN)) || any(greaterThan(u.xy, h.zw - 3. / SMN)) || u.z > 1.; }
float sunHere(vec3 P, vec3 N) {
    for (int c = 0; c < 5; c++) {
        float tx = uWrap[c].z, slope = 1. - sat(dot(N, uSunDir.xyz)); vec3 q = P + N * tx * (1.6 + 3. * slope); vec3 u = (uShadow[c] * vec4(q, 1.)).xyz * .5 + .5; if (sunEnds(u, c)) continue; u.z -= tx * .8 / abs(uMisc2.z);
        float s = sunLay(u.xy + uWrap[c].xy, u.z, float(c)); if (s > 0. && uMove[c].w > 0.) s = min(s, sunLay(u.xy * uMove[c].z + uMove[c].xy, u.z, uMove[c].w)); if (s > 0. && uWrap[c].w > 0.) s = min(s, sunLay(u.xy, u.z, uWrap[c].w)); return s;
    }
    return 1.;
}
// within a crown: x what comes through its gaps, y what the leaves between let pass (crownSun in light.frag), from the four texels round it
vec2 sunLeaf(vec3 P) {
    for (int c = 0; c < 5; c++) {
        float tx = uWrap[c].z; vec3 u = (uShadow[c] * vec4(P + uSunDir.xyz * (tx * 1.5 + .03), 1.)).xyz * .5 + .5; if (sunEnds(u, c)) continue; vec4 d = textureGather(uSM, vec3(u.xy + uWrap[c].xy, float(c))); if (uWrap[c].w > 0.) d = min(d, textureGather(uSM, vec3(u.xy, uWrap[c].w)));
        vec2 f = fract(u.xy * SMN - .5); vec4 w = vec4((1. - f.x) * f.y, f.x * f.y, f.x * (1. - f.y), (1. - f.x) * (1. - f.y)), o = step(u.zzzz, d); return vec2(dot(w, o), dot(w * (1. - o), exp(min(vec4(0.), (d - u.z) * abs(uMisc2.z) + tx * 1.5 + .2) * .55)));
    }
    return vec2(1., 0.);
}
vec3 litHere(vec4 g0, vec4 g1, vec4 g2) {
    vec2 at = gl_FragCoord.xy * uRes.zw * 2. - 1.; vec3 way = vec3((at + uProj[2].xy) / vec2(uProj[0][0], uProj[1][1]), -1.) * mat3(uView) / gl_FragCoord.w, P = uCam.xyz + way; float dist = length(way); vec3 V = -way / dist;
    bool room = g2.a > 12.; if (room) g2.a = 1.; bool moves = g2.a < 0., water = g2.a < -2.5; float glint = 0.; if (water) { glint = g2.b; g2.b = 0.; g2.a += 2.; } int who = moves && g2.b > 50. ? int(g2.b - 99.5) : 0; if (who > 0) g2.b = 0.;
    if (g2.a < 0.) g2 = vec4(g2.z < 0. ? vec3(-g2.z, -g2.z * vec2(.022, .016)) : vec3(g2.z), -1. - g2.a);
    vec3 alb = clamp(g0.rgb, 0., 1.), N = octDec(g1.xy), T = vec3(0.); alb *= alb; float rough = clamp(g1.z, 0., 1.), ao = clamp(g0.a, 0., 1.); int cls = int(clamp(g1.w, 0., 1.) * 3. + .5); if (who == 9 || who == 10) { rough = .55; N = normalize(N + V * .4); }
    if (cls == 2) { T = g2.rgb; g2.rgb = vec3(0.); } if (who == 4) { T = min(alb * vec3(1.35, 1.08, .62), .8 - alb * .8); who = 0; } bool person = who > 0 && who != 3, flesh = who == 1;
    bool pane = cls == 3 && rough < .1, coat = pane && rough > .066, clear_ = pane && !coat; float metal = cls == 1 || clear_ ? 1. : 0.; vec3 f0 = mix(vec3(water ? .02 : who == 3 ? .02 : flesh ? .028 : .04), alb, metal); if (clear_) { f0 = max(alb, vec3(.003)); g2.a = 1.; }
    float a = max(rough * rough, .002); if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V))); bool within = uIn0.w > 0. && moves && all(greaterThan(P, uIn0.xyz)) && all(lessThan(P, uIn1.xyz));
    GI g = giFetch(P + N * (cls == 2 ? .35 : .9)); bool crown = cls == 2 && g2.a > 1.5; float walk = crown ? step(2.6, g2.a) : 0., green = smoothstep(1.15, .85, alb.r / max(alb.g, .001)) * smoothstep(.95, .75, alb.b / max(alb.g, .001)); const vec3 Y = vec3(.2126, .7152, .0722);
    if (crown) { float fr = (1. - LATE) * green * smoothstep(28., 8., dist); alb = mix(alb, vec3(dot(alb, Y)) * mix(FRESH_TONE, vec3(1.03, 1., .50), walk), FRESH_GREY * fr); T = mix(T, vec3(dot(T, Y)) * mix(vec3(FRESH_RED, 1., .70), vec3(.90, 1., .42), walk), FRESH_DULL * fr); }
    float seen = lobeSeen(g); vec3 up = vec3(0., 0., 1.), E = giE(g, water ? up : N, seen), Eb = vec3(0.); if (cls == 2) { Eb = giE(g, -N); if (crown) E = mix(E, giE(g, up), LEAF_UP); else { E = mix(E, .5 * (Eb + giE(g, up)), .35); Eb = max(Eb, E * .8 * smoothstep(.5, .85, N.z)); } }
    if (person || within) E = max(E, .80 * (skyMean(g, N) * (g.a0 * mix(.30, 1., smoothstep(-.95, .25, N.z))) + max(vec3(0.), g.b0)));
    float late = crown ? smoothstep(1.30, .95, alb.r / max(alb.g, .001)) * LATE : 0., gold = crown ? max(1. - LATE, smoothstep(.70, 1.05, alb.r / max(alb.g, .001))) : 0., fall = crown ? FALL * smoothstep(1.25, .95, alb.r / max(alb.g, .001)) : 0., tired = late * (1. - TIRED_AIRY * sat(g2.a * 2. - 4.)); vec4 wide = mix(FALL_NEAR, FALL_FAR, smoothstep(10., 18., dist));
    if (crown) { ao *= mix(mix(LEAF_IN, LEAF_IN + .05, gold), 1., ao); ao *= mix(1., mix(.40, 1., smoothstep(.15, .65, ao)), 1. - LATE); if (fall > 0.) ao = mix(ao, sqrt(ao), wide.z * fall); }
    vec3 lift = crown ? min(alb + T * mix(.58, .75, gold), .86) : alb, mb = max(vec3(ao), ((ao * (2.0404 * lift - .3324) + (-4.7951 * lift + .6417)) * ao + (2.7552 * lift + .6903)) * ao), amb0 = E * mb;      // light thrown to and fro in a hollow
    if (crown) amb0 *= mix(vec3(1.), T / max(dot(T, Y), 1e-4), LEAF_HUE * mix(1., .15, (1. - LATE) * smoothstep(1.05, .80, alb.r / max(alb.g, .001))) * smoothstep(1.25, .90, alb.r / max(alb.g, .001)) * (1. - .5 * tired)) * mix(1., TIRED_SHADE, tired) * mix(1., FRESH_SHADE, (1. - LATE) * green) * mix(1., wide.y, fall);
    if (flesh) amb0 *= mix(vec3(1.10, .985, .96), vec3(1.), ao); float nv = sat(dot(N, V)); if (coat) amb0 *= .96 - .96 * pow(1. - nv, 5.);
    vec3 col = amb0 * alb * (who == 2 ? 1.3 : who == 9 ? 2. : who == 10 ? 1.6 : 1.) * (1. - metal) + Eb * T * (crown ? mix(LEAF_THRU, max(LEAF_THRU, .70), gold) * mix(1., TIRED_THRU, tired) * amb0 / max(E, vec3(1e-4)) : vec3(ao * .8));
    // what it mirrors: the sky as far as the probes see it, else the light thrown from round about
    vec3 R = reflect(-V, N); if (pane) {
        float open = max(sat((g.a0 + dot(g.a1, R)) * 1.7 - .35), smoothstep(.25, .6, R.z) * sat(g.a0 * 2.2)) * smoothstep(-.02, .10, R.z); vec3 sky = open > 0. ? skyL(vec3(R.xy, max(R.z, .02)), coat ? 3. : .5) : vec3(0.), rest = max(vec3(0.), g.b0 * max(.25, 1. + dot(g.d, R))) * .8; sky = coat ? skyShed(sky) : skyPane(sky);
        vec3 F = f0 + (1. - f0) * pow(1. - nv, coat ? 5. : 3.6); if (rough > .0842) F += (1. - F) * alb * .26; col += mix(rest, sky, open) * F * (coat ? mix(1., ao, .5) : mix(.35, 1., ao));
    } else if (!room) {
        float nw = crown ? mix(max(nv, .45), nv, LATE) : nv; vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); vec2 ab = vec2(-1.04, 1.04) * (min(r.x * r.x, exp2(-9.28 * nw)) * r.x + r.y) + r.zw; vec3 spec = f0 * ab.x + ab.y;
        if (cls == 0 && !flesh) { spec = mix(spec, vec3((rough > .985 ? .10 : .15) * exp(-8.5 * nv)), smoothstep(.3, .6, rough)); if (abs(g2.a - .35) < .01) spec *= .06; else if (abs(g2.a - .965) < .002) spec *= mix(1., .12, smoothstep(.40, .50, rough)); }
        spec *= crown ? mix(.50, .32, gold) * mix(1., .30, (1. - LATE) * smoothstep(6., 30., dist)) : cls == 2 ? .22 - .15 * uHour.w : who == 2 || who == 9 || who == 10 ? .5 : flesh ? .42 : 1.;
        if (max(spec.r, max(spec.g, spec.b)) > .004) { R = normalize(mix(R, N, rough * rough * .5)); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35); if (metal > .5 && R.z > .15) vis = max(vis, smoothstep(.15, .6, R.z) * sat(g.a0 * 2.8 - .25));
            vec3 near = max(vec3(0.), g.b0 * max(.15, 1. + dot(g.d, R))), env = mix(near, vis > 0. ? skyShed(skyL(vec3(R.xy, max(abs(R.z), .14 * uHour.w)), 1. + rough * 6.5)) : vec3(0.), vis * smoothstep(-.12, .06, R.z - .16 * uHour.w)); col += env * spec * sat(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao); }
    }
    if (crown) col.b *= mix(1., LEAF_BLUE, smoothstep(1.05, .80, alb.r / max(alb.g, .001)) * (1. - .6 * LATE));
    if (uSunCol.w > 0.) {
        float nl = dot(N, uSunDir.xyz);
        if (crown) {      // light.frag, "a leaf gives back a third of its light on the far side": the same sums without the low evening sun's own
            vec2 s = sunLeaf(P); s.x *= mix(1., mix(LEAF_FAR, .64, LATE), smoothstep(12., 60., dist)); s *= mix(1., mix(LEAF_BACK, 1., smoothstep(-.35, .45, nl)), smoothstep(12., 60., dist)); float gold0 = smoothstep(.95, 1.25, alb.r / max(alb.g, .001)), g1s = sat(-dot(V, uSunDir.xyz)); g1s = LEAF_SUN * (1. + 1.1 * g1s * g1s * g1s) * mix(1., TIRED_SUN, tired) * mix(1., mix(FRESH_SUN, .315, walk), (1. - LATE) * (1. - gold0));
            float airy = LATE * sat(g2.a * 2. - 4.), far = tired * smoothstep(12., 45., dist), dull = max(far, tired * smoothstep(.95, .75, alb.r / max(alb.g, .001))), haze = (1. - LATE) * smoothstep(25., 55., dist) * smoothstep(.80, .55, alb.b / max(alb.g, .001)); vec3 lit = vec3(s.x) + s.y * T * (LEAF_BETWEEN * mix(1., TIRED_BETWEEN, tired) * mix(1., AIRY_BETWEEN, airy));
            vec3 as = mix(alb, vec3(dot(alb, Y)), TIRED_GREY * dull + .12 * haze) * mix(1., TIRED_LIT, dull) * mix(1., FAR_LIT, haze), ts = mix(T, vec3(dot(T, Y)), TIRED_GREY * far + .12 * haze) * mix(mix(mix(FRESH_DEEP, FRESH_EDGE, smoothstep(.45, .90, g0.a)), 1., LATE), mix(TIRED_DEEP, TIRED_EDGE, smoothstep(.45, .90, g0.a)), tired) * mix(1., TIRED_LIT, far) * mix(1., FAR_LIT, haze);
            if (fall > 0.) col += uSunCol.rgb * T * vec3(.88, 1., .56) * (wide.w * fall * mix(.5, 1., g0.a) * pow(sat(s.x + s.y), .35)); col += uSunCol.rgb * mix(1., wide.x, fall) * mix(1., ao, .5) * (lit / PI * (as * sat(nl) + ts * sat(-nl) * g1s));
        } else if (cls == 0 && abs(g2.a - .35) < .01) { float s = sunHere(P, nl < 0. ? -N : N); col += uSunCol.rgb * alb * (2. * s * (.02 + .60 * pow(.5 + .5 * dot(V, uSunDir.xyz), 1.6)) / PI);      // bare twigs
        } else if (g2.a > 0. && (nl > 0. || cls == 2 || person)) {
            float s = sunHere(person ? P + uSunDir.xyz * (flesh ? .012 : .05) : P, person ? normalize(V + uSunDir.xyz) : cls == 2 && nl < 0. ? -N : N) * g2.a; if (s > 0.) { vec3 l;
                if (person) { vec3 w = flesh ? vec3(.100, .072, .060) : vec3(.36, .31, .27) * (who == 2 || who > 7 ? 1. : 0.) + 1e-4; l = alb / PI * max((nl + w) / ((1. + w) * (1. + w)), vec3(0.)); if (flesh && nl > 0.) l += brdf(N, V, uSunDir.xyz, vec3(0.), vec3(.028), a, 0., false, vec3(0.)) * .6; }
                else if (cls == 0 && abs(g2.a - .965) < .002) l = alb * nl * mix(.42, .88, nl) / PI; else { gSun = 1.; l = brdf(N, V, uSunDir.xyz, alb, f0, max(max(a, .004), glint), metal, cls == 2, T); gSun = 0.; }
                if (water) l += alb * (uSunDir.z - nl) / PI; col += l * uSunCol.rgb * s * (cls == 0 && !person ? mix(1., room ? 1. : g0.a, JOINT * smoothstep(.4, .8, abs(N.z))) : mix(1., ao, .25)); }
        }
    }
    if (LAMPS > 0. && !room && (!clear_)) {
        vec3 n = water ? up : N; if (uGrid.w > 0. && abs(P.y + 104.7) < 26. && abs(P.x) < 140.) col += alb * vec3(1., .82, .54) * (uGrid.w * LAMPS * mix(ao, 1., .2) / PI * smoothstep(26., 17., abs(P.y + 104.7)) * strings(P, n) * mix(1., .5, sat(length(N.xy) * 1.4 - .4) * float(cls != 2))) * (cls == 2 ? lampLeaf(alb) : vec3(1.));
        if (uHour.w > .5 && metal < .5) col += (cls == 2 ? alb * lampLeaf(alb) : alb) * (floods(P, n) + lampsFar(P, n) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI);
        col += lampLight(P, n, V, alb, T, water ? vec3(0.) : f0, max(a, glint), metal, cls, crown, ao, .5);
    }
    if (clear_) g2.rgb *= mix(vec3(1.), E * .80 / (uMisc2.w * mix(vec3(.58, .86, 1.32), vec3(.95, 1., 1.05), smoothstep(1.1, 1.6, uMisc2.w)) * .32), shadeShare(rough));
    col += g2.rgb;
    float h0 = uCam.z - uFog.z, dh = (P.z - uCam.z) * uFog.y, od = uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); if (g0.a < .002) od = uFog.w < 0. ? 0. : max(0., od - .02);
    if (od > .003) { float f = 1. - exp(-od); vec3 D = -V, fc = mix(skyL(normalize(vec3(D.xy, max(D.z, .02 - .02 * f) + .06 * (1. - f))), 6. - 4. * f), skyL(normalize(vec3(D.xy * .35, .8)), 6.), .45 * (1. - f)) * skyHeld(D) * lowSky(vec3(D.xy, 0.), .25); if (uHour.w > .5) fc *= mix(sat(g.a0 * 2.2), 1., smoothstep(15., 150., dist)); if (uHour.w > .5 && uSunCol.w > 0.) fc *= mix(vec3(1.), vec3(.60, .38, .26), smoothstep(.05, .25, uSunDir.z) * (1. - smoothstep(.0003, .0008, uFog.x)) * (1. - smoothstep(250., 900., dist))); col = mix(col, fc, f); }
    return clamp(col, vec3(0.), vec3(6e4));      // no number that is none
}
void light_() {
#ifdef COVERS
    covers();
#endif
    oAll = vec4(litHere(o0, o1, o2), 1.);
}
