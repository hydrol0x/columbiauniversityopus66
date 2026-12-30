// What a century of ladders, carts and frost has done to stone and brick: rarely a crack, small knocks, corners gone from single blocks, a corner let in anew in other stone, a brick here and there that is cracked or whose face has come off.
// A crack is a gap and no line drawn on the stone: as fine as a hair, a little wider where it comes out at the edge, gone for some centimetres and there again; it goes round the grains in small sharp steps, one of its lips stands a trace higher, and dust or moss fills parts of it.
// It belongs to its slab: it comes in at an edge and either reaches another or dies out. Where nothing is known of the slab there is none. (Films: the dressed granite steps have none to be seen, tour 1250 to 1254; the poured slabs before Mudd have corners cut off by one, tour 674 and 676.)
float zag(float t, float s) { float i = floor(t); return mix(hash12(vec2(i, s)), hash12(vec2(i + 1., s)), t - i) - .5; }
// x: metres from the straight line it follows, y: metres along it, e: metres to the edge it comes in at, there: 0 where it has died out, S: the way x grows, hard: 1 granite, 0 poured concrete
void crack(float x, float y, float e, float there, float s, vec3 S, float hard, float px, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float far = mix(11., 4.5, hard), fade = smoothstep(far, far * .45, dist) * there; if (abs(x) > .060 || fade <= 0.) return;
    x -= .062 * zag(y * 3.1, s) + .026 * zag(y * 11., s + 1.) + .010 * zag(y * 43., s + 2.) + .0034 * zag(y * 160., s + 3.); float m = abs(x); if (m > .010 + px) return;
    float n = vnoise(vec2(y * 7.3, s + 5.)), w = (mix(.0014, .0005, hard) * (.55 + .9 * vnoise(vec2(y * 37., s + 9.))) + mix(.0016, .0008, hard) * exp(-e * 24.)) * max(smoothstep(.26, .40, n), exp(-e * 30.));      // gone where n is low, never at the edge
    float k = clamp((w * .5 - m) / px + .5, 0., 1.) * min(1., w / px) * fade, f = vnoise(vec2(y * 17., s + 13.)), lip = smoothstep(.0032 + px, .0004, x) * step(0., x) * min(1., .003 / px) * fade * step(.0001, w);
    alb = mix(alb, mix(alb * .16, mix(alb * .62, vec3(.050, .056, .028), .7 * step(.62, fract(s * 3.7)) * (1. - hard)), smoothstep(.45, .72, f)), k * .92); alb *= 1. + .09 * lip * (1. - k); N = normalize(N - S * (.34 * lip * (1. - k))); rough = min(1., rough + .1 * k); ao *= 1. - .30 * k;
}
// Steps and landings, stone by stone (stepStone() in stone.glsl): one in seventy. From the nosing towards the back; half of them die out on the way, and the riser below shows them too. n: number of the stone, s: metres from its left end, v: from the nosing, size: of the stone
void stepCrack(float n, float s, float v, vec2 size, vec3 T, float px, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec2 h = hash22(vec2(n, 411.)); if (h.x > .014) return; float u = fract(h.y * 17.3), end = u < .5 ? size.y * (.35 + .6 * u) : 99.; crack(s - size.x * mix(.24, .76, h.y) - (fract(h.y * 31.7) - .5) * .7 * v, v, abs(v), smoothstep(end, end * .7, v), h.y * 80., T, 1., px, dist, alb, N, rough, ao);
}
// Copings and other long stones end to end: one in sixty, right across. d: signed distance to the nearer end
void copingCrack(float n, float d, vec3 p, vec3 S, float px, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    vec2 h = hash22(vec2(n, 413.)); if (h.x > .016 || (d > 0.) != (h.y > .5)) return; float y = dot(p.xy, vec2(-S.y, S.x)) + p.z; crack(abs(d) - .22 - .5 * fract(h.y * 9.1) - .03 * sin(y * 3.), y, 1., 1., h.y * 80., S, 1., px, dist, alb, N, rough, ao);
}
#ifndef INST
// Poured slabs (slabHere() in paving.glsl): a few in a hundred. A point is drawn in every square of 3.1 m; the slab that lies there has the crack, and all others do not see it. It cuts off a corner on the slant or runs straight across, from joint to joint, and one in three sends a branch to the next joint
void slabCracks(vec3 p, vec3 gN, float px, float dist, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    const float G = 3.1; vec2 c = floor(p.xy / G), h = hash22(c + 523.); if (h.x > .16) return; vec2 h2 = hash22(c * 1.9 + 31.), r = p.xy - (c + .5 + .5 * (h2 - .5)) * G; Slab a, b; if (!slabHere(p.xy - r, a) || !slabHere(p.xy, b) || a.n != b.n) return;
    vec2 f = abs(p.xy / G - c - .5); float t = h.y < .6 ? .60 + .5 * h.y : 1.57 + .3 * (h.y - .8), there = smoothstep(.5, .43, max(f.x, f.y)) * smoothstep(.003, .006, b.d); if (h2.x < .5) t = -t; vec2 d = vec2(a.dir.x * cos(t) - a.dir.y * sin(t), a.dir.x * sin(t) + a.dir.y * cos(t)), e = vec2(-d.y, d.x); float x = dot(r, e), y = dot(r, d), s = h.y * 70. + 3.;
    crack(x, y, b.d, there, s, vec3(e, 0.), 0., px, dist, alb, N, rough, ao); if (h2.y < .33 && x > .0) { vec2 g = normalize(e + d * (h2.x - .5)); crack(dot(r, vec2(-g.y, g.x)) - .1, dot(r, g), b.d, there * smoothstep(.0, .03, x), s + 21., vec3(-g.y, g.x, 0.), 0., px, dist, alb, N, rough, ao); }
}
#endif
// knocks(): few on purpose: most stones have none, but what there is can be seen from the path. p: place in the world, px: size of a pixel in metres, joint: how much of this place is mortar, jd: metres to the nearest upright and level joint of the block, signed towards it (1: no blocks), block: two numbers of its own
void knocks(vec3 p, vec3 gN, vec3 T, vec3 B, float px, float dist, bool brick, vec2 bid, float joint, vec2 jd, vec2 block, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    bool level = abs(gN.z) > .72; vec2 q = level ? p.xy : vec2(dot(p.xy, normalize(vec2(-gN.y, gN.x) + 1e-6)), p.z / sqrt(1. - gN.z * gN.z)); bool bent = abs(gN.z) > .12 && abs(gN.z) < .96;      /* bent: one of the strips a moulding is made of; a knock would end at its edge */ float face = floor(level ? p.z * 2. + .3 : dot(p, gN) * 2. + .3) * 3.7 + dot(floor(gN * 2.5 + .5), vec3(5., 11., 17.)), fade = smoothstep(26., 15., dist);
    if (brick) {      // frost lifts the skin off a brick: a rough hollow, brighter and more orange than the sooty face round it
        vec2 h = hash22(bid + 53.1); if (h.x < .016 && px < .012) { float n = vnoise(q * 31. + face) * .6 + vnoise(q * 83.) * .3 + vnoise(q * 210.) * .1, e = .30 + .30 * h.y, k = smoothstep(e - .02, e + .03, n) * (1. - joint) * fade, rim = smoothstep(.05, .0, abs(n - e)) * k; vec2 g = vec2(vnoise(q * 83. + vec2(.4, 0.)) - vnoise(q * 83. - vec2(.4, 0.)), vnoise(q * 83. + vec2(0., .4)) - vnoise(q * 83. - vec2(0., .4)));
            alb = mix(alb, alb * vec3(1.42, 1.22, 1.08) * (.80 + .45 * vnoise(q * 240.)), k); alb *= 1. - .30 * rim; N = normalize(N - (T * g.x + B * g.y) * .8 * k); rough = mix(rough, .95, k); ao *= 1. - .22 * k; }
        else if (h.x > .993 && px < .010) {      // cracked right through, from bed to bed
            float x = q.x + .010 * (vnoise(vec2(q.y * 60., bid.x)) - .5) + (h.y - .5) * .6 * fract(q.y * 13.), u = fract(x / .105 + h.y) - .5, w = .0011, k = clamp((w - abs(u) * .105) / px + .5, 0., 1.) * min(1., 2. * w / px) * (1. - joint) * fade; alb *= 1. - .70 * k; ao *= 1. - .3 * k; }
        return;
    }
    if (px < .010 && abs(jd.y) < .99 && hash12(block * 57.3 + 3.) < .007) {      // one block in a hundred and forty is cracked through, from bed to bed, a hand's breadth or two from one of its ends
        vec2 h = hash22(block * 23.9 + 7.); float s = h.x < .5 ? -1. : 1.; if (jd.x * s > .0) crack(jd.x * s - .07 - .16 * h.y - .10 * (h.x - .5) * sin(q.y * 5.), q.y, abs(jd.y), 1., h.y * 90., T * s, .6, px, dist, alb, N, rough, ao);
    }
    if (px < .009 && !bent) {      // knocks: shallow bowls a finger nail to a coin wide, the fresh stone in them paler, their upper edge in shade
        const float G = .62; vec2 c = floor(q / G), h = hash22(c + face + 71.), h2 = hash22(c * 2.3 + face); float lot = .05 + .15 * smoothstep(.50, .72, vnoise(q * .31 + face)); if (h.x < lot) {
            float R = .006 + .026 * h.y * h.y * h.y; vec2 r = (q - (c + .2 + .6 * h2) * G) * mix(vec2(1.), vec2(1.45, .8), h2.y); float d = length(r) / R * (.72 + .56 * vnoise(q * 1.3 / R + 3.)); if (d < 1.35) {
                float k = smoothstep(1.02, .92, d) * clamp(R / px * .7, 0., 1.) * fade, rim = smoothstep(.72, .98, d) * smoothstep(1.35, 1., d) * clamp(R / px * .5, 0., 1.) * fade; alb *= 1. + .24 * k * (.7 + .6 * vnoise(q * 330.)) - .26 * rim * (1. - .5 * k); N = normalize(N - (T * r.x + B * r.y) / R * .55 * k); rough = min(1., rough + .12 * k); ao *= 1. - .15 * k; }
        }
    }
    if (px < .012 && !bent && max(abs(jd.x), abs(jd.y)) < .34) {      // corners of the blocks: each of the four has a lot of its own
        vec2 s = sign(jd), a = abs(jd), h = hash22(block * 91.7 + s * vec2(3.1, 7.7) + 11.); if (h.x < (s.y > 0. ? .045 : .016)) {      // knocked off along a rough slope that falls towards the joint; the lower corners are sheltered by the bed, so few go there
            float R = .018 + .080 * h.y * h.y * h.y, d = a.x * mix(1.5, .75, fract(h.y * 7.)) + a.y * mix(.75, 1.5, fract(h.y * 7.)) + R * .75 * (vnoise(q * 1.1 / R + 5.) - .5) + R * .28 * (vnoise(q * 4.7 / R) - .5), k = smoothstep(R * .5 + px, R * .5 - px, d * .5) * fade, rim = smoothstep(.0045 + px, 0., abs(d - R) * .5) * fade; 
            alb *= 1. + k * (.20 + .10 * s.y + .34 * (vnoise(q * 190.) - .5)) - (s.y > 0. ? .30 : .12) * rim * (1. - k * .4); N = normalize(N + ((T * s.x + B * max(s.y, -.25)) * .55 + T * (vnoise(q * 64.) - .5) * .7 + B * (vnoise(q * 64. + 9.) - .5) * .7) * k); rough = min(1., rough + .15 * k); ao *= 1. - .10 * k - .12 * rim;
        } else if (h.x > .985) {      // mended: the corner was cut square and a piece of other stone let in, its joint as fine as a pencil line
            vec2 e = vec2(.09 + .16 * h.y, .06 + .10 * fract(h.y * 13.)) - a; float m = min(e.x, e.y), k = clamp(m / px + .5, 0., 1.) * fade, w = .0012; alb *= mix(vec3(1.), mix(vec3(1.13, 1.12, 1.09), vec3(.84, .85, .88), step(.5, fract(h.y * 29.))), k); alb *= 1. - .50 * clamp((w - abs(m)) / px + .5, 0., 1.) * min(1., 2. * w / px) * step(-w - px, m) * fade; }
    }
}
