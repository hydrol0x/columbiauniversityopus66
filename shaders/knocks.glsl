// What a century of ladders, carts and frost has done to stone and brick: a crack in one stretch of wall in six, small knocks, corners gone from single blocks, a corner let in anew in other stone, a brick here and there that is cracked or whose face has come off.
// Few on purpose: most stones have none, but what there is can be seen from the path. p: place in the world, px: size of a pixel in metres, joint: how much of this place is mortar, jd: metres to the nearest upright and level joint of the block, signed towards it (1: no blocks), block: two numbers of its own
void knocks(vec3 p, vec3 gN, vec3 T, vec3 B, float px, float dist, bool brick, vec2 bid, float joint, vec2 jd, vec2 block, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    bool level = abs(gN.z) > .72; vec2 q = level ? p.xy : vec2(dot(p.xy, normalize(vec2(-gN.y, gN.x) + 1e-6)), p.z / sqrt(1. - gN.z * gN.z)); bool bent = abs(gN.z) > .12 && abs(gN.z) < .96;      /* bent: one of the strips a moulding is made of; a knock would end at its edge */ float face = floor(level ? p.z * 2. + .3 : dot(p, gN) * 2. + .3) * 3.7 + dot(floor(gN * 2.5 + .5), vec3(5., 11., 17.)), fade = smoothstep(26., 15., dist);
    if (brick) {      // frost lifts the skin off a brick: a rough hollow, brighter and more orange than the sooty face round it
        vec2 h = hash22(bid + 53.1); if (h.x < .016 && px < .012) { float n = vnoise(q * 31. + face) * .6 + vnoise(q * 83.) * .3 + vnoise(q * 210.) * .1, e = .30 + .30 * h.y, k = smoothstep(e - .02, e + .03, n) * (1. - joint) * fade, rim = smoothstep(.05, .0, abs(n - e)) * k; vec2 g = vec2(vnoise(q * 83. + vec2(.4, 0.)) - vnoise(q * 83. - vec2(.4, 0.)), vnoise(q * 83. + vec2(0., .4)) - vnoise(q * 83. - vec2(0., .4)));
            alb = mix(alb, alb * vec3(1.42, 1.22, 1.08) * (.80 + .45 * vnoise(q * 240.)), k); alb *= 1. - .30 * rim; N = normalize(N - (T * g.x + B * g.y) * .8 * k); rough = mix(rough, .95, k); ao *= 1. - .22 * k; }
        else if (h.x > .986 && px < .010) {      // cracked right through, from bed to bed
            float x = q.x + .010 * (vnoise(vec2(q.y * 60., bid.x)) - .5) + (h.y - .5) * .6 * fract(q.y * 13.), u = fract(x / .105 + h.y) - .5, w = .0011, k = clamp((w - abs(u) * .105) / px + .5, 0., 1.) * min(1., 2. * w / px) * (1. - joint) * fade; alb *= 1. - .70 * k; ao *= 1. - .3 * k; }
        return;
    }
    for (int k9 = 0; k9 < (level ? 2 : 1); k9++) if (px < .014) {      // second round, on paving only: a few long ones that run on from slab to slab (sept 266: some five metres of it before Butler's door). Cracks: mostly upright on walls, any way on the ground; they wander, thin out towards both ends and now and then fork
        float lng = float(k9), G = mix(2.3, 7.5, lng); vec2 c = floor(q / G), h = hash22(c + face + 37. * lng), h2 = hash22(c * 1.7 + face + 9.); if (h.x < .17) {
            float a = level ? h2.x * 6.28 : (h2.x - .5) * 1.5, L = mix(.22 + .95 * h.y * h.y, 1.2 + 1.9 * h.y, lng); vec2 o = (c + .5 + .35 * (h2 - .5)) * G, d = vec2(sin(a), cos(a)), r = q - o, s = vec2(dot(r, vec2(d.y, -d.x)), dot(r, d)); float y = s.y, t = 1. - abs(y) / L;
            if (t > 0. && abs(s.x) < .16 + .30 * lng) {
                #define WAY(y, k) (lng * .62 * (vnoise(vec2((y) * .9 + k, 7.)) - .5) + .055 * (vnoise(vec2((y) * 5. + k, 1.)) - .5) + .020 * (vnoise(vec2((y) * 19. + k, 3.)) - .5) + .007 * (vnoise(vec2((y) * 71. + k, 5.)) - .5))
                float hw = (.0007 + .0019 * h2.y * h2.y) * smoothstep(0., .5, t), x = s.x - WAY(y, h.y * 60.), m = abs(x), w = hw; if (h.x < .07) { float y2 = y - L * (h2.y - .6), x2 = x - y2 * .45 - WAY(y, h.y * 90. + 7.) * smoothstep(0., .1, y2); if (y2 > 0. && y2 < L * .45 && abs(x2) < m) { m = abs(x2); w = hw * .6 * smoothstep(L * .45, L * .2, y2); } }
                float k = clamp((w - m) / px + .5, 0., 1.) * min(1., 2. * w / px) * fade, lip = smoothstep(.005, .001, m) * (1. - k) * smoothstep(0., .4, t) * clamp(.0025 / px, 0., 1.) * fade * step(.0001, w); alb *= 1. - .72 * k - .13 * lip; ao *= 1. - .35 * k; alb *= 1. - .10 * smoothstep(.030, .0, m) * smoothstep(0., .5, t) * fade * step(.0001, w);      // damp and dirt keep a hand's breadth of stone beside it darker
            }
        }
    }
    if (px < .009 && !bent) {      // knocks: shallow bowls a finger nail to a coin wide, the fresh stone in them paler, their upper edge in shade
        const float G = .62; vec2 c = floor(q / G), h = hash22(c + face + 71.), h2 = hash22(c * 2.3 + face); float lot = .05 + .15 * smoothstep(.50, .72, vnoise(q * .31 + face)); if (h.x < lot) {
            float R = .006 + .026 * h.y * h.y * h.y; vec2 r = (q - (c + .2 + .6 * h2) * G) * mix(vec2(1.), vec2(1.45, .8), h2.y); float d = length(r) / R * (.72 + .56 * vnoise(q * 1.3 / R + 3.)); if (d < 1.35) {
                float k = smoothstep(1.02, .92, d) * clamp(R / px * .7, 0., 1.) * fade, rim = smoothstep(.72, .98, d) * smoothstep(1.35, 1., d) * clamp(R / px * .5, 0., 1.) * fade; alb *= 1. + .24 * k * (.7 + .6 * vnoise(q * 330.)) - .26 * rim * (1. - .5 * k); N = normalize(N - (T * r.x + B * r.y) / R * .55 * k); rough = min(1., rough + .12 * k); ao *= 1. - .15 * k; }
        }
    }
    if (px < .012 && !bent && max(abs(jd.x), abs(jd.y)) < .34) {      // corners of the blocks: each of the four has a lot of its own
        vec2 s = sign(jd), a = abs(jd), h = hash22(block * 91.7 + s * vec2(3.1, 7.7) + 11.); if (h.x < .06) {      // knocked off along a rough slope that falls towards the joint
            float R = .024 + .095 * h.y * h.y, d = a.x * mix(1.5, .75, fract(h.y * 7.)) + a.y * mix(.75, 1.5, fract(h.y * 7.)) + R * .75 * (vnoise(q * 1.1 / R + 5.) - .5) + R * .28 * (vnoise(q * 4.7 / R) - .5), k = smoothstep(R * .5 + px, R * .5 - px, d * .5) * fade, rim = smoothstep(.0045 + px, 0., abs(d - R) * .5) * fade; 
            alb *= 1. + k * (.10 + .20 * s.y + .34 * (vnoise(q * 190.) - .5)) - .30 * rim * (1. - k * .4); N = normalize(N + ((T * s.x + B * s.y) * .55 + T * (vnoise(q * 64.) - .5) * .7 + B * (vnoise(q * 64. + 9.) - .5) * .7) * k); rough = min(1., rough + .15 * k); ao *= 1. - .12 * k - .20 * rim;
        } else if (h.x > .985) {      // mended: the corner was cut square and a piece of other stone let in, its joint as fine as a pencil line
            vec2 e = vec2(.09 + .16 * h.y, .06 + .10 * fract(h.y * 13.)) - a; float m = min(e.x, e.y), k = clamp(m / px + .5, 0., 1.) * fade, w = .0012; alb *= mix(vec3(1.), mix(vec3(1.13, 1.12, 1.09), vec3(.84, .85, .88), step(.5, fract(h.y * 29.))), k); alb *= 1. - .50 * clamp((w - abs(m)) / px + .5, 0., 1.) * min(1., 2. * w / px) * step(-w - px, m) * fade; }
    }
}
