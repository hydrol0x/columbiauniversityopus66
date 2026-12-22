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
// Steps, landings and borders built block by block (src/stonework.cpp). uv.x = 8 * number of the block + 1 + metres from its left end, uv.y = metres from the
// nosing (tread above zero, riser below); ex: length / 5.1, depth of the tread / 2.04, -, stains and height of the riser. Stains lie in the world, so that they
// run on over neighbouring blocks and up several steps. e = size of a pixel along u and v, P = the point.
void stepStone(vec2 uv, vec4 ex, vec2 e, vec3 T, vec3 P, inout vec3 alb, inout float rough, inout vec3 N, inout float ao, bool riser, bool pink) {
    float id = floor(uv.x / 8.), s = uv.x - id * 8. - 1., len = ex.x * 5.1, run = ex.y * 2.04, q = floor(ex.w * 255. + .5), hi = floor(q / 16.), lo = q - hi * 16., st = floor(hi * .5) / 7., rise = .10 + .005 * lo, v = uv.y, m = max(e.x, e.y); bool slab = lo > 14.5, cem = mod(hi, 2.) > .5;
    vec2 p = abs(T.x) > abs(T.y) ? P.xy : P.yx; float f1 = clamp(1.6 - m * 45., 0., 1.), f2 = clamp(1.6 - m * 130., 0., 1.), z = riser ? v : 0.;
    float n1 = vnoise(p * vec2(1.7, 2.9) + id * .37), n2 = mix(.5, vnoise(vec2(p.x * 7., (p.y + z) * 9.) + id), f1), n3 = mix(.5, vnoise(vec2(p.x * 26., (p.y + z) * 21.)), f2);
    float big = vnoise(p * vec2(.43, .85) + 3.) * .50 + vnoise(p * vec2(1.15, 2.9) + 17.) * .32 + mix(.5, vnoise(vec2(p.x * 4.3, (p.y + z * 2.) * 5.) + 31.), f1) * .18, rust = st * smoothstep(.49, .67, big);
    alb *= vec3(1.06, .97, .90);
    if (riser) {                                            // rust and soil in patches several steps high, pits and short runs from the nosing down, a paler arris, black dirt in the ragged bed joint at the foot
        float r = mix(.5, vnoise(vec2(p.x * 19., v * 3. + id)), f1), r2 = mix(.5, vnoise(vec2(p.x * 58., v * 24. + id)), f2), d = max(v + rise, 0.), k = hash12(vec2(id, 7.)), h = .002 + .013 * k * mix(.4, vnoise(vec2(p.x * 8. + 5., id)), f1);
        alb *= (pink ? vec3(.93, .86, .93) : vec3(1.02, .965, .915)) * mix(vec3(1.03), vec3(.60, .50, .41), rust); alb *= 1.08 - .24 * smoothstep(.40, .76, r * .34 + r2 * .46 + n2 * .20) * (.6 + .4 * smoothstep(0., -.10, v)) - (pink ? .12 : .20) * smoothstep(.58, .86, n3); alb *= .86 + .28 * n1; alb *= 1. + .28 * exp(v * 60.) * (.3 + n1);
        alb *= 1. - .24 * exp(-d * 42.) * (.4 + n2); alb = mix(alb, vec3(.030, .027, .023), (.20 + .65 * k * k) * smoothstep(h + e.y, h - e.y * .5, d) * min(1., h * 1.6 / e.y)); rough = min(1., rough + .05);
        if (cem) { float u = vnoise(vec2(p.x * 2.7, id)), t = .011 + .014 * r; alb = mix(alb, u > .78 ? vec3(.022, .018, .017) : vec3(.165, .160, .165) * (.7 + .5 * n3), smoothstep(t + e.y, t - e.y, d)); }      // cement under the blocks, fallen out here and there
    } else {
        float b = slab ? 9. : max(run - v, 0.), t = v / max(run, .1), w = slab ? 0. : exp(-max(v, 0.) * 11.) * (.55 + .9 * n1), a = slab ? .5 : .25 + .75 * smoothstep(.05, .75, t), y = smoothstep(.40, .78, vnoise(vec2(p.x * .9 + 5., p.y * 1.7)) * .5 + n1 * .25 + n2 * .25) * (slab ? .6 : smoothstep(.05, .5, t));
        alb *= .90 + .16 * n1 + .16 * (n2 - .5) + .12 * (n3 - .5); alb *= mix(vec3(1.05, 1.045, 1.04), vec3(.87, .79, .66), y * min(.45 + st, 1.2)); alb *= mix(vec3(1), vec3(.62, .52, .43), rust * a); alb *= mix(vec3(1.), pink ? vec3(1.20, 1.18, 1.04) : vec3(1.16, 1.14, 1.05), w); rough *= 1. - .12 * w;      // the front of the tread worn pale, rust and dirt kept at the back
        alb *= 1. - (.14 + .34 * n2) * exp(-b * 20.); alb = mix(alb, vec3(.035, .031, .026), .75 * smoothstep(.011 + e.y, .003 - e.y * .3, b) * min(1., .012 / e.y)); ao *= 1. - .25 * exp(-b * 26.);
        if (slab) { float c = length(vec2((s - len * .5) / (len * .36), (v - run * .52) / (run * .34))) + .9 * (n1 - .5) + .3 * (n2 - .5); alb *= mix(vec3(1), vec3(.80, .64, .47), st * step(.5, run) * smoothstep(1., .15, c) * (.35 + .65 * hash12(vec2(id, 91.)))); }      // puddles dry in the hollow of each slab
        alb *= 1. - .42 * spots(p, .43, .006, .017, .42, m) - .22 * spots(p + 7.7, .9, .012, .05, .45, m) - .20 * f2 * spots(p + 3.1, .11, .002, .005, .55, m);
    }
    // ends of the block: each side paints its own half of the joint, a little crooked, dark or silted up, with a halo of grime; a chipped or worn arris
    float right = step(len * .5, s), h = hash12(vec2(id, right + 40.)), g = hash12(vec2(id, right + 60.)), d = min(s, len - s) + (mix(.5, vnoise(vec2(v * 21. + id * 3.7, right * 9.)), f1) - .5) * .007; if (slab) d = min(d, min(v, run - v) + (n2 - .5) * .005);
    float hw = cem ? .006 : mix(.0020, .0080, h * h) * (riser ? 1.3 : 1.), j = clamp((hw - d) / e.x + .5, 0., 1.) * min(hw * 2. / e.x, 1.); alb *= 1. - (.08 + .22 * g) * exp(-max(d, 0.) * 38.); alb = mix(alb, cem ? vec3(.165, .160, .165) : h > .4 && g > mix(.15, .70, smoothstep(.30, .40, st)) ? vec3(.24, .20, .165) : pink ? vec3(.085, .062, .054) : vec3(.034, .031, .027), .92 * j); rough = min(1., rough + .1 * j); ao *= 1. - .3 * j;
    if (!slab) { float bite = smoothstep(.74, .90, mix(.5, vnoise(vec2(p.x * 24., id)), f1) * .8 + n3 * .2) * smoothstep(.40, .8, n1); alb *= 1. - .30 * bite * smoothstep(.016, .004, abs(v + .003)); }
}
