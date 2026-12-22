// Cut stone laid in long slabs: steps, copings, kerbs.
// Slabs end to end along u (metres), about Lm long, their ends wandering: number of the slab, signed distance to its nearer end.
vec2 slabAt(float u, float row, float Lm) {
    float x = u / Lm + 7.3 * hash11(row * 1.7 + .5), i = floor(x), a = i + .44 * (hash12(vec2(i, row)) - .5), b = i + 1. + .44 * (hash12(vec2(i + 1., row)) - .5);
    if (x < a) { b = a; i -= 1.; a = i + .44 * (hash12(vec2(i, row)) - .5); } else if (x > b) { a = b; i += 1.; b = i + 1. + .44 * (hash12(vec2(i + 1., row)) - .5); }
    return vec2(i, (x - a < b - x ? x - a : x - b) * Lm);
}
// a joint w metres wide at the slab's end, k = how open and dirty it is: grime in it and a halo beside it, arrises rounded off; e = size of a pixel along u
float slabJoint(float d, float w, float e, float k, vec3 T, inout vec3 alb, inout vec3 N) {
    float a = abs(d), j = clamp((w * .5 - a) / e + .5, 0., 1.) * min(w / e, 1.); alb *= 1. - .15 * k * exp(-a * 34.); alb = mix(alb, vec3(.074, .068, .058), .85 * k * j); N = normalize(N + T * (sign(d) * -.5 * smoothstep(.012, .003, a) * step(e, .010))); return j;
}
// Steps of Low Library and the other flights. uv: metres along the step, and across it (0 at the nosing, tread above, riser below); vE: step number, run in metres.
void stepStone(vec2 uv, vec2 sl, float row, float run, vec2 e, vec3 T, inout vec3 alb, inout float rough, inout vec3 N, inout float ao, bool riser) {
    vec2 id = vec2(sl.x, row), h = hash22(id + 71.), g = hash22(id * 1.3 + 9.); float v = uv.y, m = max(e.x, e.y), fine = clamp(1.6 - m * 45., 0., 1.);
    float n1 = vnoise(vec2(uv.x * 1.7 + row * 3.1, v * 2.6 + row)), n2 = mix(.5, vnoise(vec2(uv.x * 7. + row, v * 9.)), fine), n3 = mix(.5, vnoise(vec2(uv.x * 23., v * 17. + row)), clamp(1.6 - m * 120., 0., 1.));
    float soil = vnoise(vec2(uv.x * .42 + 3., row * .37)) * .6 + vnoise(vec2(uv.x * 1.3 + 9., row * .8)) * .4;       // stains run on over neighbouring steps
    alb *= mix(vec3(.90, .895, .885), vec3(1.08, 1.085, 1.095), h.x) * mix(vec3(1), g.x < .3 ? vec3(1.05, .99, .92) : vec3(.98, 1., 1.02), g.y);        // no two slabs alike
    if (riser) {                                            // soiled in long smears, ochre where the water stands behind the stone, black at the foot
        float s = mix(.5, vnoise(vec2(uv.x * 1.3 + row * 5., v * 24.)), fine), r = mix(.5, vnoise(vec2(uv.x * 13., v * 1.6 + row)), fine), o = smoothstep(.40, .70, soil * .55 + vnoise(vec2(uv.x * .83 + row * 2.3, v * 5. + 3.)) * .25 + s * .20);
        alb *= mix(vec3(.90, .90, .90), vec3(.76, .725, .645), o); alb *= .87 + .26 * (s * .45 + r * .30 + n1 * .25); alb *= 1. + .13 * exp(v * 70.) - .18 * smoothstep(.5, .85, r * .6 + n2 * .4); rough = min(1., rough + .04);
    } else {                                                // the front of the tread worn pale and smooth by feet, dirt kept at the back
        float s = v / max(run, .1), w = exp(-max(v, 0.) * 9.) * (.7 + .6 * n1); alb *= vec3(1.10, 1.12, 1.15) + .12 * w + .05 * exp(-v * 60.); alb *= mix(vec3(1.05), vec3(.87, .855, .82), smoothstep(.32, .70, soil * .4 + n1 * .30 + n2 * .20 + n3 * .10)); alb *= mix(vec3(1), vec3(.86, .85, .82), smoothstep(.52, 1.05, s + .5 * (n1 - .5) + .2 * (n2 - .5))); rough *= 1. - .10 * w;
        float b = max(run - v, 0.); alb *= 1. - (.20 + .30 * n2) * exp(-b * 48.); ao *= 1. - .22 * exp(-b * 28.);
        alb *= 1. - .34 * spots(uv + row * 3.7, .47, .007, .017, .5, m) - .20 * spots(uv + row * 5.1 + 7.7, .9, .012, .05, .45, m);
    }
    float bite = smoothstep(.77, .90, vnoise(vec2(uv.x * 26., row * 7.3)) * .8 + n3 * .2) * smoothstep(.45, .8, n1); alb *= 1. - fine * (.30 * bite * smoothstep(.013, .004, abs(v + .004)) + .10 * exp(-abs(v) * 90.) * n3);       // chipped arris
    float j = slabJoint(sl.y, .007, e.x, mix(.35, 1., hash12(vec2(sl.y > 0. ? sl.x : sl.x + 1., row + 40.))), T, alb, N); rough = min(1., rough + .1 * j); ao *= 1. - .3 * j; N = normalize(N + T * (g.x - .5) * .012);
}
