// What a century of ladders, carts and frost has done to stone and brick: a hairline crack in one stretch of wall in seven, a few small knocks, a brick here and there whose face has come off.
// Few on purpose: most stones have none. p: place in the world, px: size of a pixel in metres, joint: how much of this place is mortar
void knocks(vec3 p, vec3 gN, vec3 T, vec3 B, float px, float dist, bool brick, vec2 bid, float joint, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    bool level = abs(gN.z) > .72; vec2 q = level ? p.xy : vec2(dot(p.xy, normalize(vec2(-gN.y, gN.x) + 1e-6)), p.z); float face = floor(level ? p.z * 2. + .3 : dot(p, gN) * 2. + .3) * 3.7 + dot(floor(gN * 2.5 + .5), vec3(5., 11., 17.)), fade = smoothstep(26., 15., dist);
    if (brick) {      // frost lifts the skin off a brick: a rough hollow, brighter and more orange than the sooty face round it
        vec2 h = hash22(bid + 53.1); if (h.x < .0075 && px < .008) { float n = vnoise(q * 31. + face) * .6 + vnoise(q * 83.) * .3 + vnoise(q * 210.) * .1, e = .30 + .30 * h.y, k = smoothstep(e - .02, e + .03, n) * (1. - joint) * fade, rim = smoothstep(.05, .0, abs(n - e)) * k; vec2 g = vec2(vnoise(q * 83. + vec2(.4, 0.)) - vnoise(q * 83. - vec2(.4, 0.)), vnoise(q * 83. + vec2(0., .4)) - vnoise(q * 83. - vec2(0., .4)));
            alb = mix(alb, alb * vec3(1.42, 1.22, 1.08) * (.80 + .45 * vnoise(q * 240.)), k); alb *= 1. - .30 * rim; N = normalize(N - (T * g.x + B * g.y) * .8 * k); rough = mix(rough, .95, k); ao *= 1. - .22 * k; }
        return;
    }
    if (px < .006) {      // cracks: mostly upright on walls, any way on the ground; they wander, thin out towards both ends and now and then fork
        const float G = 2.3; vec2 c = floor(q / G), h = hash22(c + face), h2 = hash22(c * 1.7 + face + 9.); if (h.x < .14) {
            float a = level ? h2.x * 6.28 : (h2.x - .5) * 1.5, L = .16 + .55 * h.y * h.y; vec2 o = (c + .5 + .35 * (h2 - .5)) * G, d = vec2(sin(a), cos(a)), r = q - o, s = vec2(dot(r, vec2(d.y, -d.x)), dot(r, d)); float y = s.y, t = 1. - abs(y) / L;
            if (t > 0. && abs(s.x) < .16) {
                #define WAY(y, k) (.055 * (vnoise(vec2((y) * 5. + k, 1.)) - .5) + .020 * (vnoise(vec2((y) * 19. + k, 3.)) - .5) + .007 * (vnoise(vec2((y) * 71. + k, 5.)) - .5))
                float hw = (.0004 + .0009 * h2.y) * smoothstep(0., .5, t), x = s.x - WAY(y, h.y * 60.), m = abs(x), w = hw; if (h.x < .05) { float y2 = y - L * (h2.y - .6), x2 = x - y2 * .45 - WAY(y, h.y * 90. + 7.) * smoothstep(0., .1, y2); if (y2 > 0. && y2 < L * .45 && abs(x2) < m) { m = abs(x2); w = hw * .6 * smoothstep(L * .45, L * .2, y2); } }
                float k = clamp((w - m) / px + .5, 0., 1.) * min(1., 2. * w / px) * fade, lip = smoothstep(.005, .001, m) * (1. - k) * smoothstep(0., .4, t) * clamp(.0025 / px, 0., 1.) * fade * step(.0001, w); alb *= 1. - .72 * k - .13 * lip; ao *= 1. - .35 * k;
            }
        }
    }
    if (px < .005) {      // knocks: shallow bowls a finger nail to a coin wide, the fresh stone in them paler, their upper edge in shade
        const float G = .62; vec2 c = floor(q / G), h = hash22(c + face + 71.), h2 = hash22(c * 2.3 + face); float lot = .035 + .13 * smoothstep(.50, .72, vnoise(q * .31 + face)); if (h.x < lot) {
            float R = .004 + .016 * h.y * h.y * h.y; vec2 r = (q - (c + .2 + .6 * h2) * G) * mix(vec2(1.), vec2(1.45, .8), h2.y); float d = length(r) / R * (.72 + .56 * vnoise(q * 1.3 / R + 3.)); if (d < 1.35) {
                float k = smoothstep(1.02, .92, d) * clamp(R / px * .7, 0., 1.) * fade, rim = smoothstep(.72, .98, d) * smoothstep(1.35, 1., d) * clamp(R / px * .5, 0., 1.) * fade; alb *= 1. + .24 * k * (.7 + .6 * vnoise(q * 330.)) - .26 * rim * (1. - .5 * k); N = normalize(N - (T * r.x + B * r.y) / R * .55 * k); rough = min(1., rough + .12 * k); ao *= 1. - .15 * k; }
        }
    }
}
