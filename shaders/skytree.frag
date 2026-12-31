// Trees of the parks and streets farther off: a crown is a share of the pixels it covers, bare or in leaf.
in vec3 vP; in vec2 vUV; flat in vec4 vC; flat in vec2 vE; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    float dist = length(uCam.xyz - vP), px = dist / (uProj[1][1] * PIXH * .5), seed = vC.r * 61. + vC.g * 17.; bool many = vE.x > 16.; float n = many ? floor(vE.x / 9.) : 1., x = vUV.x * .5 + .5, y = vUV.y, i = floor(x * n), r0 = hash11(i + seed), r1 = hash11(i * 3.7 + seed + 2.);
    vec2 q = many ? vec2((fract(x * n) - .5) * 2., y) : vec2(vUV.x, y); float top = many ? .72 + .28 * r0 : 1., foot = many ? .1 : .22; vec2 e = vec2(q.x * (many ? .84 : 1.), (y - mix(foot, top, .52)) / (.5 * (top - foot))); float rr = length(e);
    vec2 g = vec2(vUV.x * vE.x * .5, y * vE.y) + seed * 9.; float ns = vnoise(g * .55) * .55 + vnoise(g * 1.5) * .3 + (px < .5 ? vnoise(g * 5.) : .5) * .15, leaf = SEASON, dens = mix(.62, 1.5, leaf); float a = sat((1.02 - rr + (ns - .5) * .9) * 2.2) * dens * mix(.55 + .75 * ns, 1., leaf);
    if (many) a = max(a, 1.1 * sat((mix(.80, .72, leaf) * top - y + (ns - .5) * .3) * 5.)) * (1. - smoothstep(.62, 1., abs(vUV.x) + (ns - .5) * .7)) * smoothstep(-.05, .16, y + (ns - .5) * .25); a = max(a, step(abs(g.x - seed * 9.), max(.22, px * .5)) * step(y, .5) * (many ? 0. : .85));
#ifdef DIRECT
    gCov = a; gRank = hash12(floor(g / exp2(floor(log2(max(px, .01)) + 1.))) + seed) * .998; if (a * 4. + gRank < 1.) discard;
#else
    if (a < ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) + .02) discard;
#endif
    vec3 bare = mix(vec3(.034, .028, .025), vec3(.068, .057, .049), r1 * .6 + ns * .4), full = mix(vec3(.020, .031, .011), vec3(.034, .049, .017), mix(vC.b, r1, .5)), turn = mix(vec3(.17, .11, .02), vec3(.15, .055, .015), vC.b); float au = uYear.z;
    vec3 col = mix(bare, mix(full, turn, sat(au * 1.4 - .2 * r0)), leaf); vec2 d = normalize(vP.xy - uCam.xy); vec3 N = normalize(vec3(vec2(d.y, -d.x) * e.x * .8 - d * .55, .35 + e.y * .7)); float ao = mix(.45, 1., sat(y * 1.1)) * (.75 + .5 * (ns - .3));
    if (vP.x < -1500.) col *= mix(vec3(1.), vec3(.50, .54, .64), (1. - smoothstep(.00004, .00012, uFog.x)) * smoothstep(600., 2000., dist));      // the Jersey woods of the overcast drone films
    o0 = vec4(sqrt(sat3(col)), sat(ao)); o1 = vec4(octEnc(N), .9, 2. / 3.); bool street = vC.a > .5 / 255.; if (street) ao *= .7;
    vec3 C = normalize(vec3(vec2(d.y, -d.x) * e.x * .8 - d * sqrt(max(0., 1. - min(1., rr * rr))) * .8, e.y + .15)); float own = mix(.10, 1., smoothstep(-.35, .75, dot(C, uSunDir.xyz))) * mix(.35, 1., smoothstep(.3, .68, ns)) * (street ? mix(.35, .9, sat(y * 1.3)) : 1.);      // a crown stands in its own shade: only its sunward side is lit, and that in tufts
    o2 = vec4(vec3(0), own);
#ifdef MATID
    o0 = vec4(1. / 255., N * .5 + .5);
#endif
}
