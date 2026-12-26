// The outline of a fallen leaf or petal, the same whether it lies (litter.glsl) or is still on its way down (aloft.frag). e: place on it, tip at x = 1, stalk at -1; bits: 1 1 petal, 1 0 lobed, 0 1 narrow, 0 0 oval. How far outside, in half lengths.
// one pointed lobe from the origin along a, L long, w half as wide; its margin runs out in a few teeth that point to the tip
float lobeEdge(vec2 p, float a, float L, float w) { float c = cos(a), s = sin(a), x = (p.x * c + p.y * s) / L, y = abs(p.y * c - p.x * s), t = clamp(x, 0., 1.), k = fract(t * 2.6 + .25); return max(y - w * L * min(t * 2.4 + .35, 1.) * pow(1. - t, .72) - .075 * L * (k - .35) * smoothstep(.0, .3, t) * (1. - t * .8), max(-x, x - 1.) * L); }
// plane tree or maple: five lobes from the head of the stalk, the middle one the longest
float planeEdge(vec2 e, float h) { vec2 p = vec2(e.x + .40, abs(e.y) * (1. + .10 * (h - .5) * sign(e.y))); return min(min(lobeEdge(p, 0., 1.36, .34), lobeEdge(p, .86, 1.10 - .12 * h, .33)), min(lobeEdge(p, 1.75, .66 + .1 * h, .42), length(p - vec2(.16, 0.)) - .34)); }
// leaves that lie as curled sheets (leafSheet() in src/borders.cpp). kind 0 plane tree, 1 red oak, 2 toothed oval of elm, cherry or linden, 3 leaflet, 4 and up torn pieces, several to a number; h: a number of its own. x: how far outside the outline, y: 1 on a rib, z: 1 on the stalk
vec3 dryLeaf(vec2 e, int kind, float h) {
    e.y += (h - .5) * .34 * (e.x * e.x - .3); float y = abs(e.y), x = clamp(e.x, -1., 1.), d, v = 0., foot = kind == 0 ? -.40 : -.97;
    if (kind == 0) { d = planeEdge(e, h); vec2 p = vec2(e.x + .40, y); for (int k = 0; k < 3; k++) { float a = float(k) * .87, c = cos(a), s = sin(a), u = p.x * c + p.y * s, w = p.y * c - p.x * s, g = abs(fract((u - abs(w) * .9) * 4.6 + .3) - .5); if (u > 0.) { v = max(v, smoothstep(.024, .005, abs(w))); v = max(v, .45 * smoothstep(.020, .004, g * .217) * smoothstep(.34, .10, abs(w))); } } }
    else if (kind == 1) { float t = (e.x - .55 * y + 1.) * 2.1 + h * .6, f = fract(t) - .5, lobe = mix(pow(clamp(1. - abs(f + .10) * 1.75, 0., 1.), .60), .55, max(smoothstep(.62, .84, x), smoothstep(-.55, -.85, x))); d = max((y - (.19 + .42 * lobe) * pow(clamp(1. - x * x, 0., 1.), .42) * (1. + .22 * x)) * .72, abs(e.x) - 1.); v = max(smoothstep(.022, .004, y), .5 * smoothstep(.055, .01, abs(f + .10))); }
    else if (kind > 3) {      // some of the margin is still that of the leaf, the rest is torn along two ragged lines; a rib with its side ribs runs through most pieces
        float a = h * 6.2832, q = fract(h * 7.31), z = fract(h * 13.7), w = fract(h * 23.9); vec2 A = vec2(cos(a), sin(a)), n1 = vec2(cos(a + 1.3 + 1.6 * q), sin(a + 1.3 + 1.6 * q)), n2 = vec2(cos(a - 1.1 - 1.9 * z), sin(a - 1.1 - 1.9 * z)); float u = dot(e, vec2(-n1.y, n1.x)), t = dot(e, vec2(-n2.y, n2.x));
        #define TORN(u, k) (.11 * sin((u) * 5.3 + k) + .060 * sin((u) * 12.7 + k * 2.3) + .034 * sin((u) * 29. + k * 5.1) + .012 * sin((u) * 61. + k))
        d = max(length(e * vec2(1., 1.22)) - .92 + .05 * sin(atan(e.y, e.x) * 9. + a), max(dot(e, n1) - .06 - .46 * z + TORN(u, a), dot(e, n2) - .10 - .50 * w + TORN(t, a + 2.)));
        float g = dot(e, vec2(-A.y, A.x)) - .5 * (w - .5), l = dot(e, A), f = abs(fract((l - abs(g) * .8) * 2.6 + q) - .5); v = max(smoothstep(.050, .012, abs(g)), .55 * smoothstep(.13, .03, f) * smoothstep(.0, .06, abs(g))) * step(.25, z); return vec3(d, v, 0.);
    }
    else { float w = kind == 2 ? .50 : .34, f = fract((e.x - .7 * y) * 4.2 + h), tooth = kind == 2 ? .030 * (fract(x * 9. + h) - .5) : 0.; d = max((y - w * pow(1. - x * x, .70) * (1. - .30 * x) - tooth) * .85, abs(e.x) - 1.); v = max(smoothstep(.040, .012, y) * smoothstep(1.02, .5, x), kind == 2 ? .55 * smoothstep(.13, .04, abs(f - .5)) * smoothstep(w, w * .5, y) : 0.); }
    float st = kind == 3 ? 9. : max(abs(e.y - (h - .5) * .5 * (e.x - foot) * (e.x - foot)) - (kind == 0 ? .024 : .034), max(e.x - foot - .06, -1.40 - e.x)); return vec3(min(d, st), v, st < d ? 1. : 0.);
}
float leafEdge(vec2 e, vec2 bits) {
    float r = length(e), th = atan(e.y, e.x), x1 = clamp(e.x, -1., 1.); if (bits.x * bits.y > .5) return length(e * vec2(1., 1.25)) - .9;
    if (bits.x > .5) return planeEdge(e * .94, .5); return max((abs(e.y) - (bits.y > .5 ? .26 : .46) * pow(1. - x1 * x1, .75) * (1. - .30 * x1)) * .85, abs(e.x) - 1.);
}
