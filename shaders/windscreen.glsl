// The black windscreen on the chain-link fence of the plant yard (area_yard.cpp, screen()): M_FABRIC of the still world with ex 3 = 242. p: metres from the lower left corner of the panel, S: its size.
// Knitted cloth with a doubled hem, an eyelet and a tie every .45 m, slack between the ties; before it the mesh of the fence, 2 inches from wire to wire, in black vinyl. All lines are averaged over the pixel.
float wsLine(float d, float hw, float px) { return clamp((hw - d) / px + .5, 0., 1.) * min(1., 2. * hw / px); }
float wsSlack(vec2 p, vec2 S, float sd) {      // how far the cloth stands off its plane
    float t = 6.2831853 / .45, a = min(p.y, S.y - p.y), b = min(p.x, S.x - p.x), n = vnoise(vec2(p.x * 2.1 + sd, p.y * .7)), m = vnoise(vec2(p.x * .9 + p.y * .8, p.y * 1.7 - p.x * .5) + sd * 3.);
    return .0030 * (1. - cos(p.x * t)) * exp(-a * 5.) + .0050 * (1. - cos(p.y * t)) * exp(-b * 6.) + .0065 * n * smoothstep(0., .5, a) + .022 * m * smoothstep(0., .35, min(a, b)) + .004 * abs(vnoise(vec2(p.x * 7. - p.y * 5.1, p.y * 1.3 + p.x * 2.) + sd) - .5);
}
void windscreen(vec2 p, vec2 S, vec3 gN, vec3 T, vec3 B, vec3 V, float dist, float pxm, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float nv = max(abs(dot(gN, V)), .15), px = pxm / sqrt(nv) + 1e-5, sd = floor(S.x * 71.) * .37 + floor(vP.x * .25) * 1.7, e = .012 + px * 2.; float h0 = wsSlack(p, S, sd); vec2 dh = vec2(wsSlack(p + vec2(e, 0.), S, sd), wsSlack(p + vec2(0., e), S, sd)) - h0; dh /= e;
    vec3 dye = alb * (.86 + .28 * vnoise(p * vec2(1.7, .8) + sd)), n = normalize(gN - (T * dh.x + B * dh.y) * 1.6); float fine = smoothstep(.0011, .0003, px), a = min(p.y, S.y - p.y), b = min(p.x, S.x - p.x), edge = min(a, b);
    vec2 w = p / vec2(.0021, .0017); float rib = abs(fract(w.x + .5 * floor(mod(w.y, 2.))) - .5) * 2., row = abs(fract(w.y) - .5) * 2.; dye *= mix(1., .55 + .9 * (1. - rib) * (.5 + row), fine);
    float hem = wsLine(abs(edge - .020), .020, px); dye *= 1. - .22 * hem; float st = min(abs(edge - .037), abs(edge - .031)); float along = a < b ? p.x : p.y; dye += vec3(.016) * wsLine(st, .0007, px) * step(.35, fract(along * 220.));
    // dust: thrown up from the boards at the foot, washed into streaks from the ties and the folds
    float run = vnoise(vec2(p.x * 13. + sd, p.y * .45)) * .6 + vnoise(vec2(p.x * 41., p.y * .9)) * .4, foot = exp(-p.y * 4.5) * (.55 + .7 * vnoise(p * vec2(5., 9.))), lay = .10 + .15 * smoothstep(.50, .78, run) * smoothstep(0., .6, S.y - p.y) + .45 * foot + .10 * smoothstep(.5, .8, vnoise(p * 3.1 + 9.)); dye = mix(dye, vec3(.150, .140, .122), .15 * lay);
    float r = .72;
    { float k = along / .45, c = (fract(k) - .5) * .45; vec2 q = vec2(c, edge - .019); float d = length(q), ring = wsLine(abs(d - .0085), .0030, px), hole = clamp((.0055 - d) / px + .5, 0., 1.); dye = mix(dye, vec3(.075, .070, .058), ring * .8); r = mix(r, .42, ring); dye = mix(dye, vec3(.004), hole); float tie = wsLine(abs(q.x), .0022, px) * step(q.y, .003); dye = mix(dye, vec3(.012), tie); r = mix(r, .4, tie); }      // eyelet and cable tie
    // the wires of the mesh and the thin shadow each throws on the cloth
    vec2 g = vec2(p.x + p.y, p.x - p.y) * .70711 / .0508, f = (fract(g) - .5) * .0508, d = abs(f); float hw = .0021, k = max(wsLine(d.x, hw, px), wsLine(d.y, hw, px)), sh = max(wsLine(abs(f.x - .0035), .0032, px + .002), wsLine(abs(f.y - .0035), .0032, px + .002)); dye *= 1. - .45 * sh;
    float round_ = smoothstep(.0030, .0009, px); bool ux = d.x < d.y; float t = clamp((ux ? f.x : f.y) / hw, -1., 1.); vec3 C = (ux ? T + B : T - B) * .70711, wn = normalize(gN * sqrt(max(1. - .9 * t * t, .05)) + C * t * round_);
    alb = mix(dye, vec3(.017, .0175, .018) * (1. + .6 * lay), k); N = normalize(mix(n, wn, k * round_)); rough = mix(mix(r, .80, sat(lay)), .38, k * round_); ao *= mix(1., .80, sh * (1. - k)) * mix(.75, 1., smoothstep(0., .05, edge));
}
