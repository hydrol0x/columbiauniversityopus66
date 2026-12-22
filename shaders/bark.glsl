// Bark of standing trees: what a sheet cannot hold, because it depends on the height above ground, the thickness of the limb and the side it faces.
float wn(float s) { return vnoise(vec2(dot(vL.xy, vec2(.83, .56)) * 2.4, vL.z * .55) * s + vI.z * 91.); }      // noise on the wood, stretched upwards, without a seam round the trunk
// folds the bark of an old plane is pushed into over its flared foot: heavy lips with a crease under them. a: angle round the trunk, returns height in metres
float lips(float a, float z) {
    z += .07 * sin(a * 2. + vI.z * 40.) + .035 * sin(a * 5. + z * 5. + vI.z * 17.) + .012 * sin(a * 13. + z * 9.); float k = floor(z / .19), t = z / .19 - k; vec2 h = hash22(vec2(k, floor(vI.z * 997.))) * 6.283;
    float m = smoothstep(.36, .80, .5 + .28 * sin(a * 2. + h.x) + .25 * sin(a * 3. + h.y)), c = .10 + .6 * hash11(k + vI.z * 31.); t = fract(t - c); return m * smoothstep(.0, .34, t) * (1. - smoothstep(.3, 1., t)) * (.006 + .010 * hash11(k * 1.7 + vI.z * 53.));
}
void bark(int mat, vec2 st, vec4 m0, vec2 gx, vec2 gy, inout vec4 c, vec3 tint, vec3 T, vec3 B, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float r = vE.w * vE.w * .6, z = vL.z, n1 = wn(1.9), n2 = wn(5.3);
    if (mat == BARKP) {
        vec2 s2 = st + vec2(.37, .53); vec4 c2 = textureGrad(uAlb, vec3(s2, m0.w), gx, gy), n4 = nrmG(vec3(s2, m0.w), gx, gy); float w = smoothstep(.47, .53, wn(3.1) + .15 * (c.a - c2.a)); c = mix(c, c2, w); vec2 nb = n4.xy * 2. - 1.; N = normalize(mix(N, normalize(gN + T * nb.x + B * nb.y), w));
        float own = hash11(floor(vI.z * 997.) * .71), keep = smoothstep(1., -.1, dot(gN.xy, vec2(.707, -.707)) + own - .5);      // on the side away from the sun the old bark stays right up into the crown, on the south-east it is shed from two metres up
        float limb = smoothstep(.2, .1, r) * smoothstep(2., 3.5, z), old = max(1.85 - z * mix(.60, .08, keep), .14 + .22 * limb - .5 * gN.z) + (n1 - .5) * 1.7 + (n2 - .5) * .55, f = smoothstep(-.07, .07, old - 1. + c.a) * (.2 + .8 * smoothstep(.02, .06, r)); vec2 e = normalize(vL.xy + 1e-4);      // the freshest plates are the last to grow old
        vec3 o = mix(mix(vec3(.205, .188, .178), vec3(.172, .138, .114), keep), vec3(.220, .195, .138) * (1. - .06 * keep), smoothstep(.5, 2.2, z)) * (.86 + .28 * n2) * (1. - .25 * limb); o = mix(o, vec3(.23, .23, .225), .5 * smoothstep(.13, .03, z + .12 * (n2 - .5)));      // grey low down, ashen where rain splashes the foot
        c.rgb *= mix(vec3(1.12, 1.12, 1.12), vec3(1.22, 1.33, 1.34), hash11(own * 57.)) * mix(vec3(1.), vec3(1.05, 1.02, .80), smoothstep(.60, .76, wn(4.1)));      // skins from cream to grey-green, the newest yellow
        if (f > .01) { vec4 c3 = textureGrad(uAlb, vec3(st * 3. + .21, m0.w), gx * 3., gy * 3.), n3 = nrmG(vec3(st * 3. + .21, m0.w), gx * 3., gy * 3.); o *= pow(max(c3.g, .02) / max(textureLod(uAlb, vec3(st * 3. + .21, m0.w), 7.).g, .02), mix(.85, .55, smoothstep(.8, 2.2, z))) * pow(max(c.g, .02) / .30, .12); nb = n3.xy * 2. - 1.; N = normalize(N + (T * nb.x + B * nb.y) * 1.5 * f); }      // small scales
        alb = mix(c.rgb, o, f) * m0.rgb * tint; rough = mix(rough, .92, f);
        alb *= mix(vec3(1.), vec3(.88, .95, .74), .35 * smoothstep(.45, .8, n2 * .4 + n1 * .3 + .3 * gN.y + .05) * smoothstep(.2, 1.2, z));      // algae, mostly on the north side
        float run = vnoise(e * 3.1 + vec2(z * .21, -z * .17) + vI.z * 9.) * .65 + .35 * vnoise(e * 9. - z * .3); alb *= 1. - .24 * smoothstep(.52, .74, run) * smoothstep(1., 2.4, z) * smoothstep(5., 3., z) * step(.12, r);      // where the crown drains
        if (r > .17 && z < mix(2.4, 5.5, keep) && dist < 40.) {
            float a = atan(vL.y, vL.x), d = .010 + dist * .0015, da = d / max(length(vL.xy), .1), k = max(smoothstep(2.4, 1.2, z), .8 * keep * smoothstep(5.5, 4.2, z)) * smoothstep(.17, .24, r) * smoothstep(.16, .40, n2); vec2 g = vec2(lips(a + da, z) - lips(a - da, z), lips(a, z + d) - lips(a, z - d)) / (2. * d) * k; vec3 S = vec3(-e.y, e.x, 0.); S = vec3(S.x * vYaw.x - S.y * vYaw.y, S.x * vYaw.y + S.y * vYaw.x, 0.);
            N = normalize(N - S * g.x - vec3(0., 0., 1.) * g.y * 1.2); float under = smoothstep(.0, 1.1, g.y); ao *= 1. - .45 * under; alb *= 1. - .36 * under; }
    } else {
        vec3 g = vec3(.95, 1.02, .78); if (mat == BARKR) { alb *= vec3(.86, .79, .69); float near = .65 * smoothstep(9., 4., dist); if (near > 0.) alb *= mix(vec3(1.), textureLod(uAlb, vec3(st, m0.w), 3.5).rgb / max(c.rgb, .01), near); }      // the scan's bright specks melt into the ridge
        float lv = mat == BARKR ? mix(1., .62, smoothstep(.13, .26, r)) * mix(.75, 1.5, hash11(floor(vI.z * 997.) * .37)) : mix(1.1, 1.85, smoothstep(.06, .20, r));      // no two rough trunks are equally dark; thick smooth ones are pale
        alb *= lv * (.82 + .36 * n1) * mix(vec3(1.), g, .7 * smoothstep(.42, .75, n2 * .45 + n1 * .25 + .3 * gN.y + .1));      // green on the side away from the sun
    }
}
