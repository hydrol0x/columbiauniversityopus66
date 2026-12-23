// Bark of standing trees: what a sheet cannot hold, because it depends on the height above ground, the thickness of the limb and the side it faces.
float wn(float s) { return vnoise(vec2(dot(vL.xy, vec2(.83, .56)) * 2.4, vL.z * .55) * s + vI.z * 91.); }      // noise on the wood, stretched upwards, without a seam round the trunk
void bark(int mat, vec2 st, vec4 m0, vec2 gx, vec2 gy, inout vec4 c, vec3 tint, vec3 T, vec3 B, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float r = vE.w * vE.w * .6, z = vL.z, n1 = wn(1.9), n2 = wn(5.3);
    if (mat == BARKP) {      // c, alb and N come in as the old bark; the skins under it lie in the sheet of BARK_PLANE, whose height channel holds the age of every plate
        vec4 mp = texelFetch(uMat, ivec2(0, BARKP), 0); vec2 s2 = st + vec2(.37, .53); vec4 y = textureGrad(uAlb, vec3(st, mp.w), gx, gy), y2 = textureGrad(uAlb, vec3(s2, mp.w), gx, gy); float w = smoothstep(.47, .53, wn(3.1) + .15 * (y.a - y2.a)); vec2 nb = mix(nrmG(vec3(st, mp.w), gx, gy).xy, nrmG(vec3(s2, mp.w), gx, gy).xy, w) * 2. - 1.; y = mix(y, y2, w);
        float own = hash11(floor(vI.z * 997.) * .71), keep = smoothstep(.9, -.5, dot(gN.xy, vec2(.707, -.707)) + own - .5);      // on the side away from the sun the old bark stays right up into the crown, on the south-east it is shed from two metres up
        float limb = smoothstep(.2, .1, r) * smoothstep(2., 3.5, z), old = max(1.75 - z * mix(.50, .10, keep), .14 + .30 * limb - .5 * gN.z) + (n1 - .5) * 1.9 + (n2 - .5) * 1.1 - .10, f = smoothstep(-.05, .05, old - 1. + y.a) * (.2 + .8 * smoothstep(.02, .06, r));      // the freshest plates are the last to grow old
        float hue = smoothstep(.34, .66, wn(.8) * .7 + .3 * n2 + .22 * gN.x), foot = smoothstep(.55, .05, z + .5 * (n2 - .5)); vec3 o = alb * mix(vec3(.97, 1.01, .90), vec3(1.04, .98, .93), hue) * (.84 + .32 * n1) * (1. - .30 * limb); o = mix(o, vec3(dot(o, vec3(.36, .5, .14))) * vec3(1.02, .95, .86), .35 * foot);      // olive and brown drift into each other; ashen where rain splashes the foot
        o *= mix(vec3(1.), vec3(.84, .93, .66), .35 * smoothstep(.45, .8, n2 * .4 + n1 * .3 + .3 * gN.y + .05) * smoothstep(.2, 1.2, z));      // algae, mostly on the north side
        y.rgb *= mix(vec3(1.14, 1.10, .92), vec3(1.12, 1.24, 1.12), hash11(own * 57.)) * mix(vec3(1.), vec3(1.10, 1., .68), smoothstep(.46, .64, wn(4.1)));      // skins from cream to grey-green, the newest yellow
        float rim = f * (1. - f) * 4. * smoothstep(16., 6., dist); alb = mix(y.rgb * mp.rgb * tint, o, f) * (1. - .30 * rim); N = normalize(mix(normalize(gN + T * nb.x + B * nb.y), N, f)); ao = mix(max(ao, .9 * vE.z), ao, f); rough = mix(.80, .92, f);
        vec2 e = normalize(vL.xy + 1e-4); float run = vnoise(e * 3.1 + vec2(z * .21, -z * .17) + vI.z * 9.) * .65 + .35 * vnoise(e * 9. - z * .3); alb *= 1. - .22 * smoothstep(.52, .74, run) * smoothstep(1., 2.4, z) * smoothstep(5., 3., z) * step(.12, r);      // where the crown drains
    } else {
        vec3 g = vec3(.95, 1.02, .78); bool ridged = mat != BARKS; float own = hash11(floor(vI.z * 997.) * .37);
        float lv = ridged ? mix(1., .78, smoothstep(.13, .26, r)) * mix(.80, 1.35, own) : mix(1.15, 1.45, smoothstep(.03, .22, r));      // no two rough trunks are equally dark; thick smooth ones are pale
        alb *= lv * (.82 + .36 * n1); float side = .3 * gN.y + .12 * gN.x + .1, wet = n2 * .45 + n1 * .25;
        alb *= mix(vec3(1.), g, (mat == BARKSH ? .3 : .7) * smoothstep(.42, .75, wet + side));      // green on the side away from the sun
        if (!ridged && r > .10) {      // smooth bark that has grown old: corky lenticels in bands round the trunk, the skin cracked and rolled up between them
            float k = smoothstep(.10, .26, r) * smoothstep(26., 9., dist), y = z + .03 * n1 + .012 * vnoise(vec2(st.x * 14., z * 3.)); vec2 q = vec2(st.x * 15., y * 62.), e = vec2(0., .4); float b0 = vnoise(q) * .65 + .35 * vnoise(q * vec2(3.1, 2.3) + 7.), b1 = vnoise(q + e) * .65 + .35 * vnoise((q + e) * vec2(3.1, 2.3) + 7.);
            float dark = smoothstep(.50, .74, b0), old = .45 + .55 * smoothstep(.35, .65, n2); alb *= 1. - k * old * (.34 * dark - .14 * smoothstep(.42, .26, b0)); N = normalize(N + B * (b1 - b0) * .9 * k * old); ao *= 1. - .25 * k * dark; rough = mix(rough, .95, k * dark);
        }
        if (ridged) { alb *= mix(1., .82, smoothstep(.55, .25, c.a)); if (mat == BARKSH) alb *= mix(.78, 1.55, smoothstep(.45, .95, c.a)) * mix(1., 1.45, smoothstep(.50, .66, wn(1.3)) * smoothstep(3.2, 1.8, z)); if (mat == BARKR) { float al = smoothstep(.40, .78, wet + side + .22 * smoothstep(1.4, .0, z)) * smoothstep(.45, .85, c.a) * step(.05, r) * own; alb = mix(alb, vec3(.105, .122, .066), .36 * al); } }      // algae on the backs of the plates; the furrows stay damp and dark
    }
}
