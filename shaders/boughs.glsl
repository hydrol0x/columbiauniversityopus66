// A bare crown as a pane mirrors it: straight boughs that fork, and between them the haze of the twigs. b: metres along the wall of crowns and up from the level of the eye, D: how far off, px: metres to the pixel.
// (Lines of equal height in noise were used here before: they close into rings and curls, and every pane seemed to swim.)
float forked(vec2 p, float seed, float px) {      // one tree, p in units of its height, foot at 0: seven forks, folded, each fork at its own angle
    if (abs(p.x) > .52 || p.y < 0. || p.y > 1.02) return 0.; float c = 0., l = .24, w = .0125; p.x += .035 * sin(p.y * 7. + seed) * p.y;
    for (int i = 0; i < 7; i++) {
        float g = sat(p.y / l), bend = (hash12(vec2(seed, float(i) + .5)) - .5) * .42 * l * g * (1. - g) * 2., d = length(vec2(p.x + bend, p.y - clamp(p.y, 0., l))), a = w * (1. - (i == 6 ? .9 : .36) * g); c = max(c, sat((a - d) / px + .5) * min(1., 2. * a / px) * (1. - .07 * float(i))); p.y -= l;      // a limb is slightly bent and hands its thinner end on to the next two
        float s = p.x < 0. ? -1. : 1.; vec2 h = hash22(vec2(seed + float(i) * 3.1, s)); seed += s * 1.7; p.x = abs(p.x); float t = (.34 + .24 * h.x) * exp2(-.36 * float(i)), k = cos(t), n = sin(t); p = vec2(k * p.x - n * p.y, n * p.x + k * p.y); l *= .70 + .16 * h.y; w *= .64;
    }
    return c;
}
float twigs(vec2 b, float ang, float G, float w, float px) {      // thin shoots that lean one way, bent, each running out to nothing
    float k = cos(ang), n = sin(ang); vec2 q = vec2(k * b.x - n * b.y, n * b.x + k * b.y); float i = floor(q.x / G); vec2 h = hash22(vec2(i, ang * 9.)); float y = q.y / (G * 5.) + h.y * 7., on = step(.45, hash12(vec2(i, floor(y))));
    float g = fract(y); w *= 1. - .88 * g; float at = (i + .25 + .5 * h.x) * G + G * ((.5 * h.y - .25) * g + .5 * (h.x - .5) * g * g);
    return on * sat((w - abs(q.x - at)) / px + .5) * min(1., 2. * w / px);
}
float boughs(vec2 b, float D, float px) {
    float c = 0.; for (int k = 0; k < 3; k++) { float W = 11.5, x = b.x / W + float(k) * .37 + D * .13, i = floor(x); vec2 h = hash22(vec2(i, float(k) + D)); float H = 12.5 + 4.5 * h.y; c = max(c, forked(vec2((fract(x) - .5 + (h.x - .5) * .3) * W, b.y + 2.2) / H, h.x * 40. + float(k), px / H)); }
    float near = sat(1.4 - px * 9.), t = 0.; if (near > 0.) for (int k = 0; k < 4; k++) t = max(t, twigs(b + float(k) * 1.7, (float(k) - 1.5) * .48 + .1, .34, .009, px));
    return max(.82 * c, mix(.30, .18 + .42 * t, near));      // twigs too fine to be told apart leave a veil
}
