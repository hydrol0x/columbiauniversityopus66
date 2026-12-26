// The light on skin and eyes of heads of their own near by (ownskin.cpp): main() of light.frag for these two alone, a small program that writes one target of four whole numbers, two halves in each:
// what the surface throws back and how much of all this counts (it fades into the plain picture between 4.8 and 6 m), then the light that has gone into the skin by the root of its colour, and the distance.
// After side A's branch of light.frag ("deep" and who == 7 there), with nothing of the other materials in it.
#include "halves.glsl"
layout(location = 0) out uvec4 oMix; uniform float uSkin;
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
    vec3 body = clamp(alb * 1.5, vec3(.003), vec3(.95)); if (back > 0.) { float a = 1. / (1.19 / cd + .36 * cd), h = ch * (1. + a * (.6 - .8 * cp)), q = 1. - (.0465 + .9535 * pow(1. - cd * sqrt(sat(1. - h * h)), 5.)); s += bell(max(.03, r * .5), sl + sv - .035) * exp(-3.65 * cp - 3.98) * q * q * back * pow(body, vec3(.5 * sqrt(max(0., 1. - h * h * a * a)) / cd)); }
    { float q = .0465 + .9535 * pow(1. - cd * .5, 5.); s += bell(max(.05, r * 2.), sl + sv - .14) * exp(17. * cp - 16.78) * (1. - q) * (1. - q) * q * pow(body, vec3(.8 / cd)) * 1.6; }
    return s;
}
void main() {
    vec4 g2 = texelFetch(uG2, ivec2(gl_FragCoord.xy), 0); int who = g2.a < 0. && g2.b > 50. ? int(g2.b - 99.5) : 0; bool hair = who == 2 && g2.b > 102.1; if (who != 1 && who != 7 && !hair) discard;
    float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; vec3 P = worldPos(vUV, d), V = uCam.xyz - P; float dist = length(V); V /= dist; float deep = smoothstep(uSkin, uSkin * .8, dist); if (deep <= 0.) discard; bool skin = who == 1;
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy), 0), g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy), 0); float thin = skin ? sat((g2.b - 100.5625) / .875) : 0., sun = -1. - g2.a; vec3 alb = g0.rgb * g0.rgb, N = octDec(g1.xy), col = vec3(0.), dif = vec3(0.); float rough = g1.z, a = max(rough * rough, .002);
    vec4 aob = shadeAt(P, N, dist); float ao = aob.r * g0.a; if (skin) { float one = min(aob.r, g0.a); ao = one / (1. - dot(alb, vec3(.35, .45, .2)) * (1. - one)); }      // a head near by knows what its own shape hides (gnm.py): that and the shade found in the picture are one and the same, not two
    float rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)); vec2 two = chance(); if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V)));
    vec3 T = vec3(0.); if (hair) { vec3 a = abs(N.z) < .9 ? normalize(cross(vec3(0., 0., 1.), N)) : normalize(cross(vec3(1., 0., 0.), N)); float t = (g1.z - .36) / .32 * PI; T = a * cos(t) + cross(N, a) * sin(t); rough = .42; }
    GI g = giNear(P, N); float seen = lobeSeen(g); vec3 E = max(giE(g, N, seen), .80 * (skyMean(g, N) * g.a0 + max(vec3(0), g.b0)));
    vec3 bn = aob.gba * g0.a, mb = max(vec3(ao), ((ao * (2.0404 * alb - .3324) + (-4.7951 * alb + .6417)) * ao + (2.7552 * alb + .6903)) * ao), amb0 = haveBounce(aob) ? E * ao + bn : E * mb; vec3 light = amb0 * alb; if (skin) { dif = light; if (thin > .05) dif += giE(g, -N) * sqrt(ao) * alb * through(-3.5 * log(max(thin, .02))) * .8; } else col = light;
    if (hair) {      // each lobe by itself; what light does from strand to strand is in the colour that was asked for
        float deepIn = ao * ao, nl = dot(N, uSunDir.xyz); col = E * alb * ao + bn * alb; vec3 F = normalize(V - T * dot(V, T) + N * .6), R = reflect(-V, normalize(mix(N, F, .35))); vec3 sky = skyShed(skyL(vec3(R.xy, max(R.z, .02)), 5.2)); float open = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35) * smoothstep(-.25, .45, R.z); float along = sqrt(max(0., 1. - pow(dot(T, normalize(R + V)), 2.)));
        col += mix(max(vec3(0.), g.b0 * max(.15, 1. + dot(g.d, R))), sky, open) * deepIn * along * (.012 + .045 * pow(1. - sat(dot(N, V)), 3.));
        if (uSunCol.w > 0.) { float s = sunShadow(P + (N + uSunDir.xyz) * .012 + uSunDir.xyz * .10, normalize(V + uSunDir.xyz), dist, two, MORE) * sun; if (s > 0.) { vec3 w = vec3(.42, .36, .31), f = max((nl + w) / ((1. + w) * (1. + w)), vec3(0.)); col += uSunCol.rgb * s * (alb / PI * f * mix(1., ao, .8) + strand(T, N, V, uSunDir.xyz, alb, rough, deepIn * .8) * sat(nl * 1.4 + .45) * deepIn); } }
        if (LAMPS > 0.) { if (uHour.w > .5) col += alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); col += lampLight(P, N, V, alb, vec3(0.), vec3(.035), .30, 0., 0, false, ao, rnd); }
        col = min(col, vec3(4000.)); oMix = uvec4(packHalf2x16(col.rg), packHalf2x16(vec2(col.b, deep)), 0u, 0u); return; }
    float nv = sat(dot(N, V)); vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a004 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; vec2 ab = vec2(-1.04, 1.04) * a004 + r.zw; float greasy = rough < .47 ? mix(1.15, .60, smoothstep(.42, .47, rough)) : mix(.60, .24, smoothstep(.47, .55, rough)); const float f0 = .028;
    vec3 spec = vec3(f0 * ab.x + (skin ? .34 : 1.) * ab.y), down = skin ? (.004 + .06 * alb) * pow(1. - nv, 5.5) * (1. - smoothstep(.60, .74, rough)) : vec3(0.);
    vec3 R = reflect(-V, N); R = normalize(mix(R, N, rough * rough * .5)); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35), so = sat(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao); vec3 amb = max(vec3(0), g.b0 * max(.15, 1. + dot(g.d, R))), env;
    if (skin) { env = mix(amb, skyShed(skyL(vec3(R.xy, max(abs(R.z), .14 * uHour.w)), log2(1. + 400. * a))), vis * smoothstep(-.60, .60, R.z)) * so; env = mix(env, vec3(1.03, 1., .95) * dot(env, vec3(.2126, .7152, .0722)), .7); col += env * spec * (.46 * greasy) + amb0 * down * PI * .10; }
    else { so = 1.1 * mix(.55, 1.05, sat(ao * 1.6)) * (1. - .92 * smoothstep(.60, .88, R.z)); vec3 sky = skyShed(skyL(vec3(R.xy, max(R.z, .02)), 1.6)); env = mix(amb * .7, mix(sky, vec3(dot(sky, vec3(.2126, .7152, .0722))), .85), smoothstep(-.05, .16, R.z) * sat((g.a0 + dot(g.a1, R)) * 1.7 + .1)); col += env * so * spec; }
    if (uSunCol.w > 0.) {
        float nl = dot(N, uSunDir.xyz); bool ear = skin && thin > .05 && nl < .45; float s = 0.; if (nl > 0. || ear) s = sunShadow(skin ? P + (N + uSunDir.xyz) * (nl < .3 ? .012 : 0.) + uSunDir.xyz * (ear ? .06 : 0.) : P, N, dist, two, MORE) * sun;
        if (skin && s > 0.) s *= mix(contact(P + N * .012 + uSunDir.xyz * .01, uSunDir.xyz, dist, rnd), 1., nl < 0. ? thin : 0.);
        if (skin) { if (ear) dif += uSunCol.rgb * s * alb / PI * (sat(.45 - nl) * through(-3.5 * log(max(thin, .02)))); if (nl > 0.) { col += uSunCol.rgb * s * mix(1., ao, .5) * greasy * mix(brdf(N, V, uSunDir.xyz, vec3(0.), vec3(f0), a, 0., false, vec3(0.)), brdf(N, V, uSunDir.xyz, vec3(0.), vec3(f0), max(.05, a * .42), 0., false, vec3(0.)), mix(.18, .09, smoothstep(.43, .52, rough))); dif += uSunCol.rgb * s * mix(1., ao, .25) * alb / PI * nl; } col += uSunCol.rgb * s * down * sat(nl + .35) * (.15 + 1.6 * sat(-dot(V, uSunDir.xyz))); }
        else { float q = dot(V, uSunDir.xyz) > -.3 ? sunShadow(P + V * .035 + uSunDir.xyz * .03, V, dist, two, EDGE) * sun : 0.; col += uSunCol.rgb * (alb * max(nl, 0.) / PI * s * mix(1., ao, .6) + brdf(N, V, normalize(vec3(uSunDir.xy, min(uSunDir.z, .26 * length(uSunDir.xy)))), vec3(0.), vec3(f0), .026, 0., false, vec3(0.)) * q * smoothstep(.93, .75, uSunDir.z)); }
    }
    if (LAMPS > 0.) { if (uHour.w > .5) light = alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); else light = vec3(0.); vec3 l2 = lampLight(P, N, V, alb, vec3(0.), vec3(0.), 1., 0., 0, false, ao, rnd); if (skin) dif += light + l2; else col += light + l2; col += lampLight(P, N, V, vec3(0.), vec3(0.), vec3(f0), a, 0., 0, false, ao, rnd); }
    dif = skin ? min(dif / max(g0.rgb, .02), vec3(4000.)) : vec3(0.); col = min(col, vec3(4000.)); oMix = uvec4(packHalf2x16(col.rg), packHalf2x16(vec2(col.b, deep)), packHalf2x16(dif.rg), packHalf2x16(vec2(dif.b, skin ? dist : 0.)));
}
