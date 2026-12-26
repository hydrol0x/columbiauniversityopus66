// Rear and party walls of the old houses, and their flat roofs. Measured in the drone films: rear brick is brown and nearly without colour (a* 3 to 8), the top courses, laid anew, are redder;
// roofs are coated silver or white over black felt, in rolls a metre wide, worn through where water stands.
float rfBox(vec2 q, vec2 h, vec2 e) { vec2 a = clamp((h - abs(q)) / e + .5, 0., 1.); return a.x * a.y; }
// one hash for a wall: the distance of its plane from the origin
float wallSeed(vec3 n) { return hash11(floor(dot(vP.xy, n.xy) * .37 + n.x * 91. + .25) + 17.); }
// st: 0 plain, 1 patched with other brick, 2 painted pale and peeling, 3 washed with cement, 4 an old painted sign, 5 painted cream
void rearWall(int st, bool party, vec2 m, vec2 cellM, vec2 uv, vec3 gN, vec3 T, float dist, inout vec3 alb, inout vec3 N, inout float rough) {
    float s = wallSeed(gN), px = dist * .0011 + .002; vec2 w = vec2(m.x + s * 71., m.y);
    float big = vnoise(w * vec2(.11, .16)), mid = vnoise(w * vec2(.47, .71) + 9.), fin = vnoise(w * vec2(3.1, 4.3)), run = vnoise(vec2(w.x * 1.7, w.y * .13)) * .6 + vnoise(vec2(w.x * 7.1, w.y * .37 + 4.)) * .4; float grey = dot(alb, vec3(.3, .55, .15));
    alb = mix(alb * vec3(1.02, 1., .95), vec3(grey) * vec3(1.06, .985, .93), .30 + .45 * smoothstep(.35, .75, big));      // some stretches washed grey, some still warm
    if (st == 1 || st == 0) {      // squares broken out and laid again with whatever brick there was
        vec2 g = vec2(5.3, 6.1), c = floor(w / g), h = hash22(c + s * 31.), k = hash22(c + 7.7); if (h.x < (st == 1 ? .55 : .16)) { vec2 q = w - (c + .5 + (k - .5) * .5) * g, z = vec2(.5 + 1.9 * h.y, .4 + 2.1 * k.x); q.x += (step(.5, fract(w.y * 6.6)) - .5) * .11; float a = rfBox(q, z, vec2(px + .02)); alb = mix(alb, k.y < .4 ? alb * vec3(1.42, 1.26, 1.18) : k.y < .7 ? alb * vec3(.72, .76, .80) : mix(vec3(.19, .172, .15), alb, .45), a * .8); }
    }
    float peel = smoothstep(.40, .62, mid * .5 + big * .25 + fin * .25 + (run - .5) * .3);
    if (st == 2) { vec3 p = vec3(.50, .485, .45) * (.82 + .3 * run) * (.9 + .2 * fin); alb = mix(alb, p, .90 - .62 * peel); rough = .85; }
    else if (st == 5) { vec3 p = vec3(.40, .355, .275) * (.80 + .34 * run); alb = mix(alb, p, .93 - .40 * peel * mid); rough = .8; }
    else if (st == 3) { vec3 p = vec3(.315, .295, .262) * (.75 + .5 * mid) * (.86 + .28 * fin); alb = mix(alb, p, .88 - .35 * smoothstep(.62, .75, mid * .6 + fin * .4)); N = normalize(mix(N, gN, .7)); rough = .9; }
    if (party && st == 4 && dist < 420.) {      // a painter's sign of long ago: a light field with a dark border and two lines of letters nobody can read any more
        vec2 h = hash22(vec2(s * 97., 3.)); vec2 g = vec2(14., 60.), q = vec2(mod(w.x, g.x) - 7., mod(m.y + h.y * 9., 24.) - 12.); float f = rfBox(q, vec2(5.2, 4.1), vec2(px + .03)), in1 = rfBox(q, vec2(4.95, 3.85), vec2(px + .03)); vec3 field = h.x < .5 ? vec3(.40, .37, .30) : vec3(.085, .10, .13), ink = h.x < .5 ? vec3(.07, .075, .09) : vec3(.44, .41, .34); float row = floor((q.y + 3.) / 2.), l = (q.x + 4.4) / .92, li = floor(l), a = hash12(vec2(li, row) + s * 50.); vec2 b = vec2(fract(l), fract((q.y + 3.) / 2.));
        float o = rfBox(b - vec2(.45, .5), vec2(.34, .36), vec2(px + .02)), hole = a < .3 ? rfBox(b - vec2(.45, .5), vec2(.14, .22), vec2(px + .03)) : a < .55 ? rfBox(b - vec2(.62, .5), vec2(.32, .20), vec2(px + .03)) : a < .75 ? rfBox(b - vec2(.45, .30), vec2(.13, .24), vec2(px + .03)) : max(rfBox(b - vec2(.17, .36), vec2(.09, .26), vec2(px + .03)), rfBox(b - vec2(.73, .36), vec2(.09, .26), vec2(px + .03)));
        float let = o * (1. - hole) * step(0., l) * step(l, 9.5) * step(0., row) * step(row, 2.) * step(.12, a); vec3 sg = mix(mix(ink, field, in1), ink, let); alb = mix(alb, sg * (.7 + .5 * fin), f * (.62 - .50 * peel) * (.6 + .4 * run)); }
    if (party) {            // windows walled up when the neighbour came or the lift went in: flush brick, a sill left standing
        vec2 c = floor(uv), f = (fract(uv) - vec2(.5, .53)) * cellM; float col = hash12(vec2(c.x, floor(s * 63.))); if (col < .42 && hash12(c + s * 9.) < .8 && st != 4) { vec2 z = vec2(.52, .86); float a = rfBox(f, z, vec2(px + .01)), r = a - rfBox(f, z - .05, vec2(px + .01)); alb = mix(alb, st > 1 ? alb * .90 : alb * mix(vec3(1.25, 1.16, 1.12), vec3(.74, .77, .80), step(.5, hash12(c + 3.3))), a * .75); alb *= 1. - .45 * r * sat(.07 / px); float sill = rfBox(f + vec2(0., .95), vec2(.62, .08), vec2(px + .01)); alb = mix(alb, vec3(.33, .31, .28), sill * .8); alb *= 1. - .3 * rfBox(f + vec2(0., 1.09), vec2(.60, .05), vec2(px + .02)); }
    }
    float x = mod(w.x, 8.7) - 1.3 - 5. * hash11(floor(w.x / 8.7) + s * 40.); x = (uv.x - floor(uv.x - x / cellM.x + .5)) * cellM.x;      // on the pier next to that place, never across the windows
    float pw = .065, cov = clamp((pw - abs(x)) / px + .5, 0., 1.) * min(2. * pw / px, 1.);      // rain and soil pipes, stained brick beside them
    if (hash11(floor(w.x / 8.7) + s * 77.) < (party ? .22 : .62)) { alb *= 1. - .30 * smoothstep(.75, .05, abs(x)) * smoothstep(.35, .7, run) - .35 * smoothstep(.10, .0, abs(x - .11)); float jn = smoothstep(.03 + px, .0, abs(mod(m.y, 1.83) - .1)); alb = mix(alb, mix(vec3(.095, .085, .078), vec3(.22, .21, .195), step(.5, s)) * (.7 + .5 * fin) * (1. - .4 * jn), cov); N = normalize(mix(N, normalize(gN + T * x / pw * 1.2), cov)); rough = mix(rough, .55, cov); }
    alb *= mix(.88, 1.06, smoothstep(.30, .72, run * .45 + mid * .30 + fin * .25));      /* long even runs from roof to street read as boards, not as brick */ alb *= 1. - .22 * smoothstep(.55, .85, big * .5 + run * .5);
}
// a flat roof; tint: colour of the coat as it was laid. h: the seed of the house
void flatRoof(vec3 tint, vec3 gN, float dist, inout vec3 alb, inout vec3 N, inout float rough) {
    vec2 p = vP.xy; float s = hash12(tint.xy * 713. + tint.z * 91.), L = dot(tint, vec3(.3, .59, .11)), px = dist * .0011 + .002, a = .012 * (s - .5); p = vec2(p.x - a * p.y, p.y + a * p.x); if (s > .5) p = p.yx;
    float n0 = vnoise(p * .13 + s * 40.), n1 = vnoise(p * .47 + 7.), n2 = vnoise(p * 1.9 + 3.), n3 = mix(.5, vnoise(p * 11.), sat(1.4 - px * 9.)), n4 = mix(.5, vnoise(p * 47.), sat(1.4 - px * 34.)); vec3 felt = vec3(.052, .050, .049) * (.75 + .5 * n2) * (.8 + .4 * n3);
    float r = p.x / .92, ri = floor(r), rh = hash11(ri + s * 300.), sx = (fract(r) - .5) * .92, e = mod(p.y + rh * 9., 9.4) - 4.7;      // rolls, lapped, the joints at their ends staggered
    float seam = max(clamp((.035 - abs(abs(sx) - .44)) / px + .5, 0., 1.) * min(.07 / px, 1.), clamp((.04 - abs(e)) / px + .5, 0., 1.) * min(.08 / px, 1.)); vec3 c = tint * (1. + .16 * (rh - .5)) * (.84 + .22 * n0 + .10 * n2); 
    bool coat = L > .115; float low = n0 * .55 + n1 * .30 + n2 * .15;                                        // where water stands: a ring of dust, inside it silt
    float ring = smoothstep(.035, .0, abs(low - .555)) , pool = smoothstep(.555, .66, low); c = mix(c, c * vec3(.62, .60, .56), pool * .85); c = mix(c, coat ? vec3(.17, .16, .145) : vec3(.20, .19, .175), ring * .75 * (.5 + n2));
    if (coat) { float wear = smoothstep(.55, .68, n0 * .22 + n1 * .30 + n2 * .28 + n3 * .20 + .16 * (s - .5) + seam * .10); c = mix(c, felt * 1.5, wear * (.40 + .5 * fract(s * 7.))); c *= (.66 + .52 * vnoise(p * vec2(.9, .21) + 60.)) * mix(.74, 1.06, smoothstep(.30, .62, vnoise(p * .27 + 21.) * .7 + n2 * .3)); c *= 1. - .34 * seam; } else { c *= .85 + .4 * n3 * n4 * 2.; c = mix(c, felt * .8, seam * .6); }
    vec2 g = vec2(6.5, 5.2), q = p + s * 90., k = floor(q / g), h = hash22(k), t = hash22(k + 9.1); if (h.x < .46) { vec2 d = q - (k + .5 + (t - .5) * .4) * g, z = vec2(.35 + 1.5 * h.y * h.y, .3 + 1.3 * t.x); float b = rfBox(d + .10 * (vec2(n2, n3) - .5), z, vec2(px + .03)); vec3 pc = t.y < .55 ? felt : t.y < .85 ? tint * 1.12 : vec3(.33, .33, .33); c = mix(c, pc, b * .85); c = mix(c, felt, (rfBox(d, z + .09, vec2(px + .04)) - b) * .55 * step(.3, t.y)); }      // mends
    vec2 j = floor(q / 3.7), u = q - (j + .5 + (hash22(j + 4.) - .5) * .6) * 3.7; float rr = length(u + (vec2(n2, n3) - .5) * .5); if (hash12(j + 21.) < .33) c = mix(c, felt, smoothstep(.34, .20, rr) * .8);      // mastic round pipes and nail heads
    c *= .92 + .16 * n4; alb = c; rough = mix(coat ? .62 : .90, .45, pool * .5); N = normalize(mix(N, gN, .8) + vec3(n3 - .5, n2 - .5, 0.) * .05);
}
