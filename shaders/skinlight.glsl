// The light on skin and eyes of heads of their own near by (ownskin.cpp): main() of light.frag for these two alone, a small program that writes one target of four whole numbers, two halves in each:
// what the surface throws back and how much of all this counts (it fades into the plain picture between 4.8 and 6 m), then the light that has gone into the skin by the root of its colour, and the distance.
// After side A's branch of light.frag ("deep" and who == 7 there), with nothing of the other materials in it.
#include "halves.glsl"
layout(location = 0) out uvec4 oMix; uniform float uFoot, uSkin, uLess /* 1: nothing of this light. It goes softly where the card has no time for it (hold.cpp) */; uniform vec2 uAt; /* the target is only as large as the box round the faces: where its corner lies in the picture */
vec3 through(float d) { return .25 * exp(d * vec3(-1.25, -3.7, -7.4)) + .75 * exp(d * vec3(-.417, -1.23, -2.47)); }      // the same light as in src/ownskin.cpp, seen through d millimetres: a thin ear glows red
vec4 shadeAt(vec3 P, vec3 N, float dist) {      // the shade is worked out at half size: of the four nearest values those count that lie in the plane of this point
    vec2 z = vec2(textureSize(uAO, 0)), q = vUV * z - .5, i = floor(q), f = q - i; vec4 s = vec4(0); float w = 0.;
    for (int k = 0; k < 4; k++) { vec2 o = vec2(k & 1, k >> 1), g = mix(1. - f, f, o), t = (i + o + .5) / z; vec3 D = worldPos(t, textureLod(uDepth, t, 0.).r) - P; float e = g.x * g.y * (exp(-abs(dot(D, N)) / (.16 * length(D) + .0006 * dist)) + 1e-3) + 1e-6; s += textureLod(uAO, t, 0.) * e; w += e; }
    return s / w;
}
// A strand of hair as Marschner and others measured it (2003), in the shape of Karis (2016) and d'Eon (2011): light thrown back at its surface, light that goes through it, and light that turns round inside and comes back coloured, each spread along the strand and shifted by its scales.
float bell(float w, float x) { return exp(-.5 * x * x / (w * w)) / (w * 2.5066); }
vec3 strand(vec3 T, vec3 N, vec3 V, vec3 L, vec3 alb, float r, float back) {
    float sl = dot(T, L), sv = dot(T, V), vl = dot(V, L), cd = cos(.5 * abs(asin(clamp(sv, -1., 1.)) - asin(clamp(sl, -1., 1.)))); vec3 lp = L - sl * T, vp = V - sv * T; float cp = dot(lp, vp) * inversesqrt(dot(lp, lp) * dot(vp, vp) + 1e-4), ch = sqrt(sat(.5 + .5 * cp)); r *= r;
    float s1 = -.07 * 2. * (ch * sqrt(max(0., 1. - sv * sv)) * .9976 - .07 * sv), f = .0465 + .9535 * pow(1. - sqrt(sat(.5 + .5 * vl)), 5.); vec3 s = vec3(bell(max(.03, r * 1.414 * ch), sl + sv - s1) * .25 * ch * f);
    vec3 body = clamp(alb * 1.5, vec3(.003), vec3(.95)); if (back > 0.) { float a = 1. / (1.19 / cd + .36 * cd), h = ch * (1. + a * (.6 - .8 * cp)), q = 1. - (.0465 + .9535 * pow(1. - cd * sqrt(sat(1. - h * h)), 5.)); s += bell(max(.03, r * .5), sl + sv - .035) * exp(-3.65 * cp - 3.98) * q * q * back * pow(body, vec3(mix(1.3, .5, smoothstep(.03, .25, max(body.r, max(body.g, body.b)))) /* black hair lets next to nothing through */ * sqrt(max(0., 1. - h * h * a * a)) / cd)); }
    { float q = .0465 + .9535 * pow(1. - cd * .5, 5.); s += bell(max(.05, r * 2.), sl + sv - .14) * exp(17. * cp - 16.78) * (1. - q) * (1. - q) * q * pow(body, vec3(.8 / cd)) * 1.6; }
    return s;
}
#ifdef CROWD      /* the hair of side A's heads (face.cpp): their sums, light.frag */
float glance(float c) { float q = 1. - sat(c), q2 = q * q; return .0465 + .9535 * q2 * q2 * q; }
vec3 fibre(vec3 T, vec3 L, vec3 V, vec3 c, float b, float back, float gloss) {
    float sl = clamp(dot(T, L), -.999, .999), sv = clamp(dot(T, V), -.999, .999), at = sl + sv, vl = dot(V, L), cd = max(cos(.5 * abs(asin(sv) - asin(sl))), .15); vec3 Lp = L - sl * T, Vp = V - sv * T; float cp = dot(Lp, Vp) * inversesqrt(dot(Lp, Lp) * dot(Vp, Vp) + 1e-4), ch = sqrt(sat(.5 + .5 * cp));
    vec3 s = vec3(bell(b, at + .07) * .25 * ch * glance(sqrt(sat(.5 + .5 * vl))) * gloss);      // gloss: not all of it on a card, where hairs of a lock shade one another unseen
   
    float a = 1. / (1.19 / cd + .36 * cd), h = sat(ch * (1. + a * (.6 - .8 * cp))), f = glance(cd * sqrt(sat(1. - h * h))); s += pow(c, vec3(.5 * sqrt(1. - h * h * a * a) / cd)) * (bell(b * .5, at - .035) * (1. - f) * (1. - f) * exp(-3.65 * cp - 3.98) * back);
    f = glance(cd * .5); s += pow(c, vec3(.8 / cd)) * (bell(b * 2., at - .14) * (1. - f) * (1. - f) * f * exp(17. * cp - 16.78)); return s;
}
#endif
void main() {
    vec4 g2 = texelFetch(uG2, ivec2(gl_FragCoord.xy) + ivec2(uAt), 0); int who = g2.a < 0. && g2.b > 50. ? int(g2.b - 99.5) : 0;
#ifdef CROWD      /* a program of its own for the hair of side A's heads: their skin and eyes are lit by the plain one */
    if (who != 9) discard; const bool hair = true;      // hair in cards: a browser has no single hairs
#else
    bool hair = who == 2 && g2.b > 102.1; if (who != 1 && who != 7 && !hair) discard;
#endif
    float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy) + ivec2(uAt), 0).r; vec3 P = worldPos(vUV, d), V = uCam.xyz - P; float dist = length(V); V /= dist; float deep = (1. - uLess) * smoothstep(uSkin, uSkin * .8, dist); if (deep <= 0.) discard; 
#ifdef CROWD
    const bool skin = false;
#else
    bool skin = who == 1; if (skin && uFoot > 0.) deep *= smoothstep(0., .25, gl_FragCoord.y * 2. * dist / (uProj[1][1] * uRes.y));      // the box round the heads ends across the upper arms: over its lowest 25 cm this light goes over into that of the rest of the arm, or there is a line
#endif
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy) + ivec2(uAt), 0), g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy) + ivec2(uAt), 0); float thin = skin ? sat((g2.b - 100.5625) / .875) : 0., sun = -1. - g2.a; vec3 alb = g0.rgb * g0.rgb, N = octDec(g1.xy), col = vec3(0.), dif = vec3(0.); float rough = g1.z, a = max(rough * rough, .002); float pale = 1.; if (who == 7) { float l = dot(alb, vec3(.2126, .7152, .0722)); pale = smoothstep(.02, .10, l); alb *= mix(mix(.75, 1.08, pale), mix(2.1, 1.22, smoothstep(.12, .36, l)), smoothstep(.078, .108, rough)); } /* skin near by is lifted to what a camera shows, and the ball of the eye with it: the white most where dark skin has taken its light (on photographs of dark faces it is as light as the forehead), light eyes little, or they stare; brown irises stay brown */
    vec4 aob = shadeAt(P, N, dist); float ao = aob.r * g0.a; if (skin) { float one = min(aob.r, g0.a); ao = one / (1. - dot(alb, vec3(.35, .45, .2)) * (1. - one)); }      // a head near by knows what its own shape hides (gnm.py): that and the shade found in the picture are one and the same, not two
    float rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)); vec2 two = chance(); if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V)));
    vec3 T = vec3(0.); if (hair) { vec3 a = abs(N.z) < .9 ? normalize(cross(vec3(0., 0., 1.), N)) : normalize(cross(vec3(1., 0., 0.), N)); float t = (g1.z - .36) / .32 * PI; T = a * cos(t) + cross(N, a) * sin(t); rough = .42; }
#ifdef CROWD
    float deepAt = 0.; { vec3 M = octDec(g1.xy) /* not turned towards the eye */, X = normalize(abs(M.z) < .95 ? cross(vec3(0., 0., 1.), M) : cross(vec3(1., 0., 0.), M)); float an = (g1.z * 2. - 1.) * PI; deepAt = sat((g2.b - 108.5625) / .875); T = X * cos(an) + cross(M, X) * sin(an); }
#endif
    GI g = giNear(P, N); float seen = lobeSeen(g); vec3 E = max(giE(g, N, seen), .80 * (skyMean(g, N) * g.a0 + max(vec3(0), g.b0)));
    vec3 bn = aob.gba * g0.a, mb = max(vec3(ao), ((ao * (2.0404 * alb - .3324) + (-4.7951 * alb + .6417)) * ao + (2.7552 * alb + .6903)) * ao), amb0 = haveBounce(aob) ? E * ao + bn : E * mb; vec3 light = amb0 * alb; if (skin) { dif = light * mix(vec3(1.), vec3(.82, 1.02, 1.22), smoothstep(.15, .75, thin)) /* from fold to fold of an ear light grows redder than photographs show it: 1.9 times against the cheek where the skin itself has 1.2 to 1.3 */; if (thin > .05) dif += giE(g, -N) * sqrt(ao) * alb * through(-3.5 * log(max(thin, .02))) * .13; } else col = light;
    vec3 lampD = vec3(0.), lampS = vec3(0.); if (LAMPS > 0.) for (int q = hair ? 1 : 0; q < 2; q++) { bool d = q == 0; vec3 l = lampLight(P, N, V, d || hair ? alb : vec3(0.), vec3(0.), vec3(d ? 0. : hair ? .035 : .028), d ? 1. : hair ? .30 : a, 0., 0, false, ao, rnd); if (d) lampD = l; else lampS = l; }      // what goes in and what is thrown back (of hair both at once), by one call in a loop: Microsoft's compiler lays every call of it out by itself, some three seconds each
    vec3 OUT = (N + uSunDir.xyz) * .012 + uSunDir.xyz * .10;
#ifdef CROWD
    OUT = uSunDir.xyz * .022;
#define LOOK bodyShadow
#else
#define LOOK sunShadow
#endif
    vec2 lit = vec2(0.); { float nl = dot(N, uSunDir.xyz); bool ear = skin && thin > .05 && nl < .10; if (uSunCol.w > 0.) for (int q = 0; q < (skin || hair ? 1 : 2); q++) if (q == 0 ? hair || nl > 0. || ear : dot(V, uSunDir.xyz) > -.3)
        lit[q] = sun * LOOK(P + (q == 1 ? V * .035 + uSunDir.xyz * .03 : hair ? OUT : skin ? (N + uSunDir.xyz) * (nl < .3 ? .012 : 0.) + uSunDir.xyz * (ear ? .06 : 0.) : vec3(0.)), q == 1 ? V : hair ? normalize(V + uSunDir.xyz) : N, dist, two, q == 0 ? MORE : EDGE); }      // the sun on hair, skin or eye, and what the eye mirrors of it: one call for all, as with the lamps
#ifdef CROWD
    {      // as in light.frag for 9
        E = max(giE(g, N, seen), .80 * (skyMean(g, N) * g.a0 * mix(.30, 1., smoothstep(-.95, .25, N.z)) + max(vec3(0), g.b0))); amb0 = haveBounce(aob) ? E * ao + bn : E * mb;
        col = amb0 * alb * 2.; vec3 M = normalize(V - T * dot(V, T)), L = uSunDir.xyz, to[2], by[2]; vec4 how[2]; float s = lit.x;      // each light on a strand: whence, how much; how wide, how much goes through, how much gleams. One call of fibre() in a loop: Microsoft's compiler lays out every call by itself
        vec3 e = max(giE(g, M, seen), .5 * giE(g, normalize(M + vec3(0., 0., 1.)), seen)); e = mix(e, vec3(dot(e, vec3(.2126, .7152, .0722))), .5); float in_ = mix(.22, 1., deepAt) * mix(1., ao, .5); to[0] = M; to[1] = L; how[0] = vec4(.30, 0., .45, 0.); how[1] = vec4(.070, 1.4 * deepAt, .45, 0.); by[0] = e * (PI * 1.3 * ao); by[1] = uSunCol.rgb * s * mix(vec3(1.), alb / max(max(alb.r, max(alb.g, alb.b)), 1e-3), .60) * .30 * in_; if (s > 0.) col += uSunCol.rgb * s * alb * (sat(.75 * dot(N, L) + .25) * 1.15 * in_ / PI);
        for (int k = 0; k < 2; k++) if (dot(by[k], vec3(1.)) > 0.) col += by[k] * fibre(T, to[k], V, alb, how[k].x, how[k].y, how[k].z);
        if (LAMPS > 0.) { if (uHour.w > .5) col += alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); col += lampD + lampS; }
        col = min(col, vec3(4000.)); oMix = uvec4(packHalf2x16(col.rg), packHalf2x16(vec2(col.b, deep)), 0u, 0u); }
#else
    if (hair) {      // each lobe by itself; what light does from strand to strand is in the colour that was asked for
        float matt = g2.b < 102.22 ? g2.b < 102.15 ? .5 : .25 : 1., deepIn = ao * mix(ao, 1., .55), nl = dot(N, uSunDir.xyz); col = E * alb * mix(ao, 1., .30) + bn * alb; /* strands hand light on to those below them: what lies deep is dimmer, never a hole */ vec3 F = normalize(V - T * dot(V, T) + N * .6), R = reflect(-V, normalize(mix(N, F, .35))); vec3 sky = skyShed(skyL(vec3(R.xy, max(R.z, .02)), 5.2)); float open = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35) * smoothstep(-.25, .45, R.z); float lie = dot(T, normalize(vec3(0., 0., 1.) + V)), along = exp(-lie * lie * 5.);
        vec3 own = alb / max(max(alb.r, alb.g), max(alb.b, .004)); own = mix(vec3(1.), own, .55 + .35 * smoothstep(.01, .08, alb.r)); own *= .40 * mix(.30, 1., smoothstep(.006, .11, dot(alb, vec3(.2126, .7152, .0722)))) /* black hair stays black under a white sky */;      /* what comes back out of a strand has its colour: only black hair mirrors the grey of the sky as it is */
        vec3 sheen = own * (mix(max(vec3(0.), g.b0 * max(.15, 1. + dot(g.d, R))), sky, open) * deepIn * (.16 + 2.5 * along) * (.030 + .055 * pow(1. - sat(dot(N, V)), 3.)) + giE(g, normalize(N + vec3(0., 0., 1.)), seen) * (sqrt(ao) * .040 * smoothstep(-.45, .75, N.z) * (.2 + 1.3 * along))); sheen *= matt; { vec3 M = normalize(V - T * dot(V, T) + 1e-4), U = normalize(vec3(0., 0., 1.) - T * T.z + 1e-4), dye = clamp(alb, vec3(.002), vec3(.9)); vec3 a = vec3(0.); for (int q = 0; q < 2; q++) { vec3 D = q == 0 ? M : U; a += giE(g, normalize(D + N * .25), seen) * strand(T, N, V, D, dye, q == 0 ? .55 : .47, q == 0 ? .3 : .6) * (q == 0 ? .7 : 1.3); } float most = max(alb.r, max(alb.g, alb.b)), dyed = smoothstep(.55, .82, 1. - min(alb.r, min(alb.g, alb.b)) / max(most, .004)) * smoothstep(.03, .10, most); sheen = mix(a * (PI * .64) * deepIn * matt, sheen, dyed * .85); } { float most = max(alb.r, max(alb.g, alb.b)), dark = smoothstep(.060, .014, dot(alb, vec3(.2126, .7152, .0722))) * smoothstep(.90, .70, 1. - min(alb.r, min(alb.g, alb.b)) / max(most, .004)); sheen *= mix(1., (.28 + .85 * exp(-lie * lie * 18.)) * mix(ao, 1., .35), dark); } /* taken away one by one, it was the sky's sheen that laid a grey veil over black hair: eight times its own light. It is a narrow band there, and dies on the way in */ float fair = smoothstep(.16, .42, alb.g); sheen *= 1. - .32 * fair; col *= 1. - .16 * fair; /* the sky does not reach into a head of hair from all sides at once: fair hair in the shade was as light as a white shirt */      /* the sky as two wide lights, over the strand towards the eye and from above, through the sums of a fibre: what comes back out of it has its colour, and no strand mirrors the grey of the sky alone */ col += mix(sheen, vec3(dot(sheen, vec3(.2126, .7152, .0722))) * own / max(dot(own, vec3(.2126, .7152, .0722)), .05), .75);      /* the sky's blue does not stay in it: grey hair is grey */      // the band of sheen lies where the strands stand across the line between eye and sky; dark hair is never black under a sky
        if (uSunCol.w > 0.) { float s = lit.x; if (s > 0.) { vec3 w = vec3(.42, .36, .31), f = max((nl + w) / ((1. + w) * (1. + w)), vec3(0.)); col += uSunCol.rgb * s * (alb / PI * f * mix(1., ao, .8) * mix(mix(.30, .62, smoothstep(.015, .055, alb.g)) /* what goes into black hair is lost there: lit like brown it stood in a low sun as light brown hair */, .50, smoothstep(.25, .55, alb.g)) /* strands stand high on the curve of the open day, as skin does */ + matt * matt * mix(mix(.55, 1.1, smoothstep(.02, .25, alb.r)), .40, smoothstep(.30, .60, alb.r)) /* fair hair is light already: with the whole gleam on it the sun burnt it out */ * strand(T, N, V, uSunDir.xyz, alb, mix(mix(.20, .34, smoothstep(1., 3., dist)) /* farther off a pixel holds many strands that lie not quite alike: there the narrow band was a torn white line */, rough, smoothstep(.02, .15, alb.r)) /* a narrow gleam on black */, deepIn * .8) * sat(nl * 1.4 + .45) * deepIn); } }
        if (LAMPS > 0.) { if (uHour.w > .5) col += alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); col += lampS; }
        col = min(col, vec3(4000.)); oMix = uvec4(packHalf2x16(col.rg), packHalf2x16(vec2(col.b, deep)), 0u, 0u); return; }
    float nv = sat(dot(N, V)); vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a004 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; vec2 ab = vec2(-1.04, 1.04) * a004 + r.zw; float greasy = rough < .47 ? mix(1.15, .60, smoothstep(.42, .47, rough)) : mix(.60, .24, smoothstep(.47, .55, rough)); const float f0 = .028;
    vec3 spec = vec3(f0 * ab.x + (skin ? .34 : 1.) * ab.y), down = skin ? (.004 + .06 * alb) * pow(1. - nv, 5.5) * (1. - smoothstep(.60, .74, rough)) : vec3(0.);
    vec3 R = reflect(-V, N); R = normalize(mix(R, N, rough * rough * .5)); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35), so = sat(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao); vec3 amb = max(vec3(0), g.b0 * max(.15, 1. + dot(g.d, R))), env;
    if (skin) { env = mix(amb, skyShed(skyL(vec3(R.xy, max(abs(R.z), .14 * uHour.w)), log2(1. + 400. * a))), vis * smoothstep(-.60, .60, R.z)) * so; env = mix(env, vec3(1.03, 1., .95) * dot(env, vec3(.2126, .7152, .0722)), .7); col += env * spec * (.46 * greasy) + amb0 * down * PI * .10; }
    else { so = 1.1 * mix(.04, 1.05, smoothstep(.09, .36, ao)) /* lashes and lid stand before the sky for what lies close under them */ * (1. - .92 * smoothstep(.60, .88, R.z)); vec3 sky = skyShed(skyL(vec3(R.xy, max(R.z, .02)), 1.6)); env = mix(amb * .7, mix(sky, vec3(dot(sky, vec3(.2126, .7152, .0722))), .85), smoothstep(-.05, .40, R.z) * sat((g.a0 + dot(g.a1, R)) * 1.7 + .1)); col += env * so * spec * mix(.25, .55, pale); }      // as in side A's light.frag, but for the last factor: in full the sky lay over brown irises like milk
    if (uSunCol.w > 0.) {
        float nl = dot(N, uSunDir.xyz); bool ear = skin && thin > .05 && nl < .10; float s = lit.x;
        if (skin && s > 0.) s *= mix(contact(P + N * .012 + uSunDir.xyz * .01, uSunDir.xyz, dist, rnd), 1., nl < 0. ? thin : 0.);
        if (skin) { if (ear) dif += uSunCol.rgb * s * alb / PI * (.33 * sat(.10 - nl) * through(-3.5 * log(max(thin, .02)))); if (nl > 0.) { col += uSunCol.rgb * s * mix(1., ao, .5) * greasy * mix(brdf(N, V, uSunDir.xyz, vec3(0.), vec3(f0), a, 0., false, vec3(0.)), brdf(N, V, uSunDir.xyz, vec3(0.), vec3(f0), max(.05, a * .42), 0., false, vec3(0.)), mix(.18, .09, smoothstep(.43, .52, rough))); dif += uSunCol.rgb * s * mix(1., ao, .25) * alb / PI * nl; } col += uSunCol.rgb * s * down * sat(nl + .35) * (.15 + 1.6 * sat(-dot(V, uSunDir.xyz))); }
        else { float q = lit.y; col += uSunCol.rgb * (alb * max(nl, 0.) / PI * s * mix(1., ao, .6) + brdf(N, V, normalize(vec3(uSunDir.xy, min(uSunDir.z, .26 * length(uSunDir.xy)))), vec3(0.), vec3(f0), .026, 0., false, vec3(0.)) * q * smoothstep(.93, .75, uSunDir.z) * smoothstep(.108, .080, rough) /* one light in the eye: the sun stands in the clear front, not beside it in the white too */); }
    }
    if (LAMPS > 0.) { if (uHour.w > .5) light = alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); else light = vec3(0.); if (skin) dif += light + lampD; else col += light + lampD; col += lampS; }
    dif = skin ? min(dif / pow(max(g0.rgb, .02), vec3(1.7)) /* seventeen twentieths of its colour (g0 is the root of it) stay out of the spreading: ownscatter.frag */, vec3(4000.)) : vec3(0.); col = min(col, vec3(4000.)); oMix = uvec4(packHalf2x16(col.rg), packHalf2x16(vec2(col.b, deep)), packHalf2x16(dif.rg), packHalf2x16(vec2(dif.b, skin ? dist : 0.)));
#endif
}
