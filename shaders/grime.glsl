// What lies on a window pane: a film of dust, thicker along the frame, dried trails and drops of rain, on doors and shop fronts the arcs of a cloth and the marks of hands.
// All of it is given as cover: the share of the light that the dirt stops and scatters. It hides the room, dims the mirror and shines in the daylight itself (light.frag, glass.frag), so it
// stands out before dark rooms and in the sun and is lost against a bright sky. Lengths in metres; px: size of a pixel on the pane, everything finer than that turns into its mean.
float lineAt(float d, float w, float px) { return sat((w - d) / px + .5) * min(1., 2. * w / px); }
// Trails: in every strip W wide perhaps one, from the head or from somewhere on the pane. Water carries the dust to its edges and leaves the rest where it stops.
float trails(vec2 p, float drop, float seed, float W, float many, float px) {
    float i = floor(p.x / W); vec2 r = hash22(vec2(i + 3., seed)); if (r.x > many) return 0.; vec2 q = hash22(vec2(i + 57., seed * 1.7 + 5.)); float L = .10 + 1.5 * q.y * q.y, t = drop - (q.x < .55 ? 0. : (q.x - .55) * 2.6); if (t < 0. || t > L + .01) return 0.;
    float w = mix(.0010, .0036, fract(r.x * 97.)) * (1.15 - .4 * t / L), d = abs(p.x - (i + .3 + .4 * r.y) * W - (vnoise(vec2(drop * 6., i * 3.1 + seed)) - .5) * W * .30 * r.y - (vnoise(vec2(drop * 47., i * 5.3 + seed)) - .5) * .0032);
    float b = lineAt(d, w, px), rim = lineAt(abs(d - w), .0007, px), e = length(vec2(d, (t - L) * .55)), bead = lineAt(e, w * 1.5, px); return (b * .30 + rim * .55) * mix(.55, 1., t / L) * step(t, L) + bead * .8;
}
// Dried drops: rings, in patches
float spots(vec2 p, float seed, float G, float px) {
    float near = sat(1.6 - px * 16. / G); if (near <= 0.) return 0.; float m = smoothstep(.42, .74, vnoise(p * 3.1 + seed)); if (m <= 0.) return 0.; vec2 c = p / G; c.y += hash11(floor(c.x) + seed) * 3.; c += (vnoise(p * 9. + seed) - .5) * 3.; vec2 i = floor(c), r = hash22(i + seed), f = (c - i - .5 - (r - .5) * .72) * G; float s = fract(r.x * 53. + r.y * 31.), a = G * mix(.035, .15, s * s * s), d = length(f * vec2(1., .72 + .3 * r.y));
    return m * near * step(fract(r.y * 71.), .62) * (lineAt(abs(d - a * .85), a * .16, px) * .8 + lineAt(d, a, px) * .35);
}
// Hands on doors and shop fronts, h: height above the ground. Most are smears, here and there one can still count the fingers
float hands(vec2 p, float h, float seed, float px) {
    if (h < .7 || h > 1.8 || px > .012) return 0.; vec2 c = vec2(p.x, h) / .30, i = floor(c), r = hash22(i + seed * 3.1); if (r.x > .17) return 0.; vec2 r2 = hash22(i + 19. + seed), f = (c - i - .5 - (r2 - .5) * .35) * .30; float a = (r.y - .5) * 2.2, co = cos(a), si = sin(a), blur = px + .004, o = 0.; f = vec2(co * f.x - si * f.y, si * f.x + co * f.y); if (r.y > .5) f.x = -f.x; float g = vnoise(f * vec2(230., 60.) + seed), m = vnoise(f * 45. + seed);
    if (r.x > .035) { vec2 t = f / vec2(mix(.018, .05, r2.x), mix(.03, .085, r2.y)); float d = length(t) + (m - .5) * .9; return smoothstep(1., .2, d) * (.25 + .75 * g) * mix(.35, .8, r2.x); }
    for (int k = 0; k < 4; k++) { float x = float(k); vec2 t = f - vec2(-.030 + .021 * x, .040 + .012 * sin(x * 1.25 + .4)); if (t.y < 0.) t.y *= mix(.35, 1., r2.x); o = max(o, sat((1. - length(t / vec2(.0065, .0115))) * .0065 / blur + .4) * (.5 + .5 * hash11(x + r2.y * 9.))); }
    vec2 t = f - vec2(.004, -.022); o = max(o, .4 * sat((1. - length(t / vec2(.034, .028))) * 2.) * smoothstep(.35, .7, m)); return o * (.35 + .8 * g);
}
vec2 paneSize(vec2 e) { return e * 10.2 + step(vec2(.998), e) * 1e3; }      // as src/panes.cpp writes it; panes longer than ten metres have no far end
// p: place on the pane from its lower left corner, S: its size (0: not known), rim: how much of its edge the frame covers, sill: height of its lower edge above the ground, old: 1 for a front that is seldom cleaned
float grime(vec2 p, vec2 S, float rim, float sill, float seed, float old, float px) {
#if TIER < 1
    return 0.;      // clean panes: their dirt is seen from a few metres only
#endif
#ifdef NOGRIME
    return 0.;
#endif
    seed = fract(seed * .0173) * 61.; float h1 = hash11(seed + 2.3), k = mix(.45, 1.5, h1 * h1) * old, away = smoothstep(.020, .028, px), mean = .012 * k; if (away >= 1.) return mean;      // from some 25 m on only the mean of it
    float drop = S.y > 0. ? S.y - rim - p.y : 3. - fract(p.y / 2.72) * 2.72; bool low = sill < .95; px = max(px, 1e-4);
    float n = vnoise(p * 1.9 + seed), v = vnoise(vec2(p.x * 7. + seed + .5 * vnoise(p * 1.7), p.y * .75)) * .6 + vnoise(vec2(p.x * 31., p.y * .9 + seed)) * .4 * sat(1.5 - px * 30.) + .2 * (1. - sat(1.5 - px * 30.)); float c = .002 + .010 * n * n + .011 * smoothstep(.40, .95, v);      // the film, washed into streaks
    if (S.x > 0.) { vec2 e = vec2(min(p.x, S.x - p.x), p.y) - rim; e = max(e, vec2(0.)); float q = vnoise(p * 13. + seed), hd = max(drop, 0.); c += (.08 * exp(-e.y * 38.) + .04 * exp(-e.x * 55.) + .04 * exp(-hd * 50.)) * (.35 + 1.1 * q) + .016 * exp(-e.y * 6.) * (.5 + n) + .06 * exp(-(e.x + e.y) * 16.) * (.4 + q); c += .010 * smoothstep(.0, .05, .11 + .10 * q - hd); }      // where cloth and rain do not reach
    c *= k; float near = sat(2.2 - px * 110.); if (near > 0.) c += near * k * ((trails(p, drop, seed + 11., .115, .62, px) + .75 * trails(p + .031, drop, seed + 29., .047, .40, px)) * .115);
    if (px < .006) c += k * .085 * (spots(p, seed, .013, px) + spots(p + .4, seed + 7., .031, px));
    if (low && px < .012) { vec2 w = p - vec2(min(S.x, 4.) * (h1 * 1.6 - .3), -.2 - 1.3 * fract(h1 * 7.)); float r = length(w) + .03 * vnoise(p * 2.3), th = atan(w.x, w.y), arc = .6 * vnoise(vec2(r * 17., th * 1.1 + seed)) + .4 * vnoise(vec2(r * 74., th * 2. + seed)); c += .007 * smoothstep(.40, .85, arc) * smoothstep(.45, .8, vnoise(p * 1.7 + 40. + seed)) + .034 * hands(p, sill + p.y, seed, px); }
    return mix(min(c, .6), mean, away);
}
// Plastic and glass in railings: fine scratches in all directions, some deep, a milky rim along the frame (tour 954)
float scratches(vec2 p, float seed, float px) {
    if (px > .004) return .02; float o = .03 * vnoise(vec2(p.x * 90. + p.y * 40., p.y * 9. - p.x * 14.) + seed); for (int l = 0; l < 3; l++) { float G = l == 0 ? .11 : l == 1 ? .19 : .43; vec2 c = p / G + float(l) * 3.7, i = floor(c), r = hash22(i + seed), f = (c - i - .5) * G; float a = r.x * 6.283 + (vnoise(p * 6.) - .5) * .8, u = f.x * cos(a) + f.y * sin(a), v = f.y * cos(a) - f.x * sin(a) + (r.y - .5) * G * .3; o += lineAt(abs(v), .0004 + .0005 * r.y, px) * smoothstep(G * .48, G * .2, abs(u)) * step(.35, r.y) * .34; } return min(o, .5);
}
// How far old drawn glass is from flat: slopes along its two sides. It was pulled up out of the melt, so its waves are long one way and short the other; float glass hardly has any.
vec2 waves(vec2 p, float seed, float old, float px) {
#if TIER < 1
    return vec2(0.);
#endif
    vec2 q = fract(seed * 7.31) > .5 ? p : p.yx; q += seed; float a = (vnoise(vec2(q.x * 9., q.y * 1.3)) - .5) * .0085 * sat(1.5 - px * 18.) + (vnoise(vec2(q.x * 27., q.y * 3.1)) - .5) * .0032 * sat(1.5 - px * 54.), b = (vnoise(vec2(q.x * 3., q.y * 2.2) + 9.) - .5) * .0040; vec2 s = vec2(a, b) * old; return fract(seed * 7.31) > .5 ? s : s.yx; }
#ifndef RAIN
#define RAIN 0.
#endif
// Rain on the pane: drops that sit and grow, drops that run and leave a wet track with beads in it, in a downpour a sheet of water that ripples down. xy: slope of the water along the two sides of the pane,
// z: how much of the pixel is a drop. drop: distance below the head, which keeps the uppermost strip dry; t: seconds, rate: mm an hour
vec3 bead(vec2 p, float G, float many, float seed, float t, float px) {
    float fine = sat(1.7 - px * 9. / G); if (fine <= 0.) return vec3(0); vec2 c = p / G; c.y += hash11(floor(c.x) + seed) * 7.; c += (vec2(vnoise(c * .37 + seed), vnoise(c * .37 + seed + 40.)) - .5) * .9; vec2 i = floor(c), r = hash22(i + seed); float life = fract(t / (7. + 20. * r.y) + r.x * 13.), on = step(fract(r.x * 41. + r.y * 17. + floor(t / (7. + 20. * r.y) + r.x * 13.) * .37), many), a = G * mix(.16, .34, fract(r.y * 29.)) * sqrt(min(1., .25 + life * 1.2)) * smoothstep(1., .97, life);
    vec2 f = (c - i - .5 - (r - .5) * .3) * G; f.x *= 1. + .25 * r.x; f.y *= mix(1., .82, step(f.y, 0.)); float d = length(f), in_ = on * sat((a - d) / px + .5) * step(.0002, a) * fine; return vec3(f / max(a, 1e-4) * 1.15 * in_, in_);
}
vec3 rainOn(vec2 p, float drop, float seed, float rate, float t, float px) {
    seed = fract(seed * .0173) * 61.; px = max(px, 2e-4); float wet = sat(rate / 2.) * smoothstep(.02, .22, drop + .1 * vnoise(vec2(p.x * 9., seed))); if (wet <= 0.) return vec3(0); vec3 w = bead(p, .0085, .55 * wet * (1. - .5 * sat(rate / 30.)), seed, t, px), b = bead(p + .37, .017, .30 * wet, seed + 5., t, px); if (b.z > w.z) w = b;
    if (px < .006) {      // the ones that run: they stop, wait and go on
        float W = .052, x = p.x + (vnoise(vec2(p.y * 11., seed)) - .5) * .022, i = floor(x / W); vec2 r = hash22(vec2(i, seed + 3.)); float T = mix(5., 13., r.y) / (.5 + sat(rate / 12.) * 1.6), s = t / T + r.x * 7., k = floor(s), ph = s - k; vec2 q = hash22(vec2(i + k * 31., seed + 9.)); if (q.x < .25 + .75 * wet) {
            float go = ph + .055 * sin(ph * 25.1 + r.x * 6.) , y = go * 3.2 - .2, cx = (i + .25 + .5 * q.y) * W, a = mix(.0022, .0042, q.x), dx = x - cx, dy = y - drop;      // dy: metres above the head of the drop
            float head = sat((a - length(vec2(dx, dy * (dy > 0. ? .5 : 1.)))) / px + .5), track = step(0., dy) * sat((a * .62 - abs(dx)) / px + .5) * smoothstep(.9, .05, dy) * min(1., a * 1.2 / px); if (track > .02) { w = mix(w, vec3(dx / a * .55, 0., .35), track); vec2 g = vec2(dx, (fract(drop / .011) - .5) * .011); float h = hash12(vec2(floor(drop / .011), i + k)); float e = a * mix(.2, .55, h), m = sat((e - length(g)) / px + .5) * step(.5, h) * step(.02, dy); w = mix(w, vec3(g.x / e, -g.y / e, 1.), m); }
            w = mix(w, vec3(dx / a, -dy / a * (dy > 0. ? .5 : 1.), 1.), head); }
    }
    float s = sat((rate - 3.) / 20.); if (s > 0.) { vec2 u = vec2(p.x * 16., p.y * 2.6 + t * 1.9 + .7 * vnoise(vec2(p.x * 5., p.y + t * .4))); float e = .25, h = vnoise(u + seed); w.xy += vec2(vnoise(u + vec2(e, 0.) + seed) - h, (vnoise(u + vec2(0., e) + seed) - h) * .4) * .16 * s * sat(1.6 - px * 40.) * (1. - w.z); }
    return w;
}
