// Print and wear on signs (src/print.h). Colour, normal, roughness and glow are laid over what is there by a share a; the fourth channels (shade, class) stay as they are.
in vec3 vP; in vec2 vS; flat in vec3 vT; flat in vec3 vB; flat in vec2 vD; flat in vec4 vR; flat in vec4 vC; flat in vec4 vK;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform sampler2D uGlyph; uniform highp sampler2DArray uArt; uniform vec4 uGl;      // uGl: size of the picture of letters, texels round each letter, texels to a capital
#define GLYPH 0
#define CAST 1
#define CUT 2
#define ART 3
#define PLATE 4
#define OUTLINE 5
#define DISC 6
#define SHEET 7
#define BOARD 8
#define BRONZE 9
#define ENAMEL 10
#define BRUSHED 11
#define GRIME 12
#define DROPS 13
#define GHOST 14
#define SHADE 15
#define STAIN 16
#define BILL 17
#define PAPER 18
#define PRINT 19
#define WORN 20
#define STEEL 21
#define SOFT 22
#define SCRAP 23
float round4(vec2 p, vec2 h, float r) { vec2 q = abs(p) - h + r; return min(max(q.x, q.y), 0.) + length(max(q, 0.)) - r; }      // distance to a rectangle with round corners
float grain(vec2 p) { return vnoise(p) * .5 + vnoise(mat2(.80, .60, -.60, .80) * p * 2.03 + 17.) * .3 + vnoise(mat2(.28, .96, -.96, .28) * p * 4.1 + 41.) * .2; }      // three layers turned against each other, so that no grid shows
void main() {
    int k = int(vK.x + .5); float gloss = floor(vK.y * .5) / 127., lit = mod(vK.y, 2.), seed = vK.z, wear = vK.w / 255., dist = length(uCam.xyz - vP); vec2 q = vS * vD, dq = fwidth(q); float px = max(max(dq.x, dq.y), 1e-5);
    vec3 N = normalize(cross(vT, vB)), c = vC.rgb; float a = vC.a, near = clamp(1.6 - px * 900., 0., 1.);      // near: details of a millimetre can be seen
    vec2 w2 = vec2(dot(vP, vT), dot(vP, vB)); float rough = gloss, tilt = 0., an = 1.;
    if (k <= CUT) {
        vec2 uv = mix(vR.xy, vR.zw, vS), tx = uv * uGl.xy; vec2 dx = dFdx(tx), dy = dFdy(tx); float f = max(length(dx), length(dy)) + 1e-4; vec2 t = texture(uGlyph, uv).rg; float sd = (t.r - .5) * 2. * uGl.z;      // texels inside the edge
        float cov = mix(clamp(sd / max(f * .9, .35) + .5, 0., 1.), t.g, smoothstep(1.4, 2.6, f));
        if (k == GLYPH) { if (near > 0. && wear > 0.) cov *= 1. - near * smoothstep(1. - .30 * wear, 1.02 - .22 * wear, vnoise(w2 * 420.) * .55 + vnoise(w2 * 61.) * .45); c *= 1. + .05 * (vnoise(w2 * 7.) - .5); a *= cov; }
        else {
            vec2 e = 1. / uGl.xy; float g = clamp(2.2 - f * .8, 0., 1.); vec2 d = vec2(0.); if (g > 0.) d = vec2(texture(uGlyph, uv + vec2(e.x, 0.)).r - texture(uGlyph, uv - vec2(e.x, 0.)).r, texture(uGlyph, uv + vec2(0., e.y)).r - texture(uGlyph, uv - vec2(0., e.y)).r) * uGl.z;      // unit vector towards the middle of the stroke
            if (k == CAST) { float side = exp(-sd * sd * .55), halo = smoothstep(-4.5, -.5, sd) * (1. - cov) * g; N = normalize(N - (vT * d.x + vB * d.y) * side * 1.5 * g); vec3 rub = c * (.80 + .35 * vnoise(w2 * 90.) * near); c = mix(rub * .42, rub, smoothstep(-.6, .9, sd)); c *= 1. + .30 * exp(-(sd - 1.6) * (sd - 1.6) * .7) * g; a *= max(cov, max(side * g * .8, .45 * halo)); rough = mix(.60, gloss, cov); }
            else { float in1 = clamp(sd / 3.2, 0., 1.); N = normalize(N + (vT * d.x + vB * d.y) * cov * (1. - .8 * in1) * .95 * g); c *= mix(1., .62, in1); a *= cov; }
        }
    } else if (k == ART) { vec3 uv = vec3(mix(vR.xy, vR.zw, vS), seed); vec3 t = texture(uArt, uv).rgb; c = sqrt(t); }
    else if (k == BILL) {      // a sheet that hangs in a case: long shallow waves, the inks a little faded, in the shadow of the frame along its edges
        vec3 t = texture(uArt, vec3(mix(vR.xy, vR.zw, vS), seed)).rgb; t = mix(vec3(dot(t, vec3(.25, .65, .10))), t, .90) * .78 + vec3(.0105, .0100, .0092); float s = fract(vP.y * .137) * 40.; vec2 e = vec2(.012, 0.), u = q * vec2(6.5, 1.1) + s, v = q * vec2(1.3, 3.1) + s + 9.;
        float hx = vnoise(u + e.xy * 6.5) - vnoise(u - e.xy * 6.5) + .8 * (vnoise(v + e.xy) - vnoise(v - e.xy)), hy = vnoise(v + e.yx * 3.) - vnoise(v - e.yx * 3.); N = normalize(N - vT * hx * .42 - vB * hy * .42);
        vec2 b = min(q, vD - q); t *= 1. - .50 * exp(-(vD.y - q.y) / .020) - .24 * exp(-b.x / .012) - .10 * exp(-q.y / .010); c = sqrt(max(t, 0.) * (1. + 1.5 * (hx * .6 + hy))); }      // light comes from above and before it: what leans back is a little brighter
    else if (k > BILL && k != STEEL && k != SOFT) {      // papers (flyers.cpp). A sheet that curls is laid in pieces: vR is the piece's place on the sheet (of a picture: in the drawing), lit says that it is flat and may set the surface's direction, else that stays the curved one below it
        vec2 uv = mix(vR.xy, vR.zw, vS); an = lit; lit = 0.; rough = max(gloss, .3);
        if (k == PRINT) { vec3 t = texture(uArt, vec3(uv, seed)).rgb; float red = clamp((t.r - max(t.g, t.b)) * 2.2, 0., 1.); t = mix(t, vec3(.66, .66, .62), wear * (.30 + .55 * red)); c = mix(vec3(dot(sqrt(t), vec3(.33))), sqrt(t), .90) * .84 * c; }      // red goes first in the sun, then yellow
        else {
            vec2 sz = vD / max(abs(vR.zw - vR.xy), vec2(1e-3)), p = uv * sz, e2 = min(p, sz - p); float e = min(e2.x, e2.y), m = grain(p * 41. + seed), big = grain(p * 9. + seed * 1.7);
            if (k == PAPER) { c *= 1. + (.05 * (m - .5) + .07 * (big - .5)) * (.4 + wear) + .030 * (vnoise(p * 1500.) - .5) * near; c = mix(c, c * vec3(.90, .80, .60), wear * clamp(.75 * exp(-e / (.004 + .030 * big)) + .35 * smoothstep(.55, .9, big), 0., 1.)); }
            else if (k == WORN) {      // what happened to it since: folds with the ink gone from their ridge, dents of handling, the brown rim a drop of rain leaves, dirt along the edges
                vec2 h = hash22(vec2(seed, 3.)), h2 = hash22(vec2(seed, 9.)); float ridge = 0., dark = 0., W = max(px, .00035); vec3 T = vec3(.88, .87, .84) * clamp(dot(c, vec3(.45)), .35, 1.);
                float n = max(floor(h.x * 6.4) - 3., 0.); if (n > 0.) { float y = n < 2. ? abs(p.y - sz.y * .5) : min(abs(p.y - sz.y / 3.), abs(p.y - sz.y * .667)); float o = (n < 2. ? p.y - sz.y * .5 : p.y - sz.y * (p.y > sz.y * .5 ? .667 : .3333)) + .0006 * (vnoise(p * 40.) - .5); ridge = clamp(1.3 - abs(o) / W, 0., 1.) * (.12 + .55 * vnoise(p * vec2(160., 3.) + seed) * vnoise(p * vec2(37., 3.) + seed)) * min(1., .0005 / px); dark = .20 * exp(-abs(o) / .004) * step(o, 0.); if (n > 2.) { o = p.x - sz.x * .5; ridge = max(ridge, clamp(1.2 - abs(o) / W, 0., 1.) * .25 * min(1., .0005 / px)); dark = max(dark, .16 * exp(-abs(o) / .003) * step(o, 0.)); } }
                for (float j = 0.; j < 4.; j++) { vec2 q = hash22(vec2(seed + j, 21.)); float an2 = q.x * 6.28 + j, u = dot(p - sz * hash22(vec2(j, seed)), vec2(cos(an2), sin(an2))) + .006 * (vnoise(p * 34. + j * 9.) - .5), v = dot(p - sz * hash22(vec2(j, seed)), vec2(-sin(an2), cos(an2))); float l = smoothstep(.030 + .05 * q.y, 0., abs(v)) * step(q.y, .25 + wear); ridge = max(ridge, .45 * l * clamp(1. - abs(u) / W, 0., 1.) * min(1., .0005 / px)); dark = max(dark, .22 * l * exp(-abs(u) / .0022) * step(u, 0.)); }
                float dr = grain(p * 11. + seed * 3.1), rim = wear > .35 ? exp(-abs(dr - .62) / .012) * smoothstep(.35, .8, wear) : 0., wet = wear > .35 ? smoothstep(.62, .66, dr) * .10 * wear : 0., dirt = wear * .30 * exp(-e / .006) * (.4 + m);
                a = max(ridge, max(dark, max(rim * .34, max(wet, dirt)))); c = ridge > max(dark, rim * .34) ? T : dark > rim * .34 ? vec3(.30, .29, .27) : dirt > max(rim * .34, wet) ? vec3(.34, .31, .27) : vec3(.62, .52, .36); an = 0.; }
            else {      // SCRAP: what stayed under the tape when a sheet was pulled off; its torn edge shows the white inside of the paper
                float t = min(e2.x / (.18 * sz.x), e2.y / (.18 * sz.y)) + (vnoise(p * 60. + seed) - .5) * 1.1 + (vnoise(p * 210. + seed) - .5) * .5 - .25 - .5 * wear * smoothstep(.3, .7, big); a *= clamp(t / max(fwidth(t), .02), 0., 1.); c = mix(vec3(.80, .79, .75), c * (.93 + .12 * m), smoothstep(.08, .22, t)); }
            if (k != WORN) rough = mix(rough, .9, .5); }
    }
    else if (k == SOFT) { float m = max(vR.x, .001), d = round4(q - vD * .5, vD * .5 - m, .006); a *= pow(1. - smoothstep(-.35 * m, m, d), 1.6); c = vec3(0.); an = 0.; }      // the shadow of a sheet that stands off the wall
    else if (k == DISC) { float r = length((vS - .5) * vD), R = .5 * min(vD.x, vD.y); a *= clamp((R - r) / px + .5, 0., 1.); if (vR.x > 0.) a *= clamp((r - R + vR.x) / px + .5, 0., 1.); }
    else if (k == GRIME) {      // vR.x how far in from the edges, vR.y how strong the runs from the top are
        vec2 e = min(q, vD - q); float w = max(vR.x, .001), n = vnoise(w2 * 31. + seed) * .6 + vnoise(w2 * 137. + seed) * .4, ed = exp(-min(e.x, e.y) / (w * (.35 + 1.1 * n))) * (.35 + .9 * n), foot = exp(-q.y / (w * 2.2)) * n;
        float col = vnoise(vec2(w2.x * 38. + seed, 3.)) * .6 + vnoise(vec2(w2.x * 170. + seed, w2.y * 1.5)) * .4, run = smoothstep(.52, .80, col) * smoothstep(0., .02, vD.y - q.y) * exp(-(vD.y - q.y) / (vD.y * (.15 + .5 * vnoise(vec2(w2.x * 23., seed)))));
        a *= clamp(max(max(ed, foot * .8), run * vR.y), 0., 1.); rough = .75;
    } else if (k == DROPS) {
        float cell = .040, i = floor(w2.x / cell), g = 0.; for (float j = -1.; j < 1.5; j++) {      // a splash near the top and a thin run that ends in a bead
            vec2 h = hash22(vec2(i + j, seed)), h2 = hash22(vec2(i + j, seed + 7.)); if (h.x > .08 + .55 * wear) continue; float x = w2.x - (i + j + .2 + .6 * h.y) * cell, y = vD.y - q.y, l = min(vD.y * (.15 + .95 * h2.x * h2.x), .16), r = .0022 + .0042 * h2.y; x += .0022 * sin(y * 70. + h.y * 9.) + .0012 * (vnoise(w2 * 330.) - .5);
            float d = min(length(vec2(x, max(y - .3 * r, 0.) * .55)) - r * 1.35, max(abs(x) - r * mix(.62, .34, y / l), y - l)); d = min(d, length(vec2(x, (y - l) * .7)) - r * .60); g = max(g, clamp(.5 - d / max(px, .0004), 0., 1.)); }
        a *= g * (.7 + .3 * vnoise(w2 * 300.)); c *= .92 + .14 * vnoise(w2 * 170.); rough = .85;
    } else if (k == GHOST) { float d = round4(q - vD * .5, vD * .5, .004), n = vnoise(w2 * 55. + seed) * .55 + vnoise(w2 * 240. + seed) * .45; a *= smoothstep(.0, -.0015, d) * smoothstep(.30, .75, n + .35 * exp(d * 260.)); rough = .8; }
    else if (k == SHADE) { vec2 e = min(q, vD - q); float t = vD.y - q.y, w = max(vR.x, .001); a *= max(exp(-e.x / w), max(exp(-t / (w * 1.6)), .6 * exp(-q.y / w))); c = vec3(0.); rough = 1.; }
    else if (k == STAIN) {      // something that ran out or dried on the ground: vR.x how soft its edge is, vR.y how much it is broken up into grains
        float r = length(vS * 2. - 1.), n = vnoise(w2 * 4.7 + seed) * .45 + vnoise(w2 * 13. + seed) * .32 + vnoise(w2 * 37. + seed) * .23, v = 1. - r + (n - .5) * 1.5, g = vnoise(w2 * 29. + seed) * .5 + vnoise(w2 * 83. + seed) * .3 + vnoise(w2 * 7. - seed) * .2;
        a *= smoothstep(.30, .33 + .5 * vR.x + px * 4., v) * smoothstep(1., .82, r) * mix(1., smoothstep(.36, .62, g), vR.y) * (.85 + .3 * (g - .5)); rough = gloss; }
    else {      // a plate, whole or as an outline: vR.x corner radius, vR.y width of the outline
        float d = round4(q - vD * .5, vD * .5, vR.x), in1 = clamp(.5 - d / px, 0., 1.); if (k == OUTLINE) in1 *= clamp((d + vR.y) / px + .5, 0., 1.) * min(1., vR.y / px); a *= in1;
        float n = vnoise(w2 * 3.1 + seed) * .6 + vnoise(w2 * 11. + seed) * .4, fine = vnoise(w2 * 190. + seed) - .5;
        if (k == SHEET) {      // glass beads or prisms under a clear skin: a net of cells a few millimetres wide, seams of the film, duller where it is weathered
            vec2 h = w2 * vec2(260., 260.); h = vec2(h.x + h.y * .577, h.y * 1.155); vec2 g = abs(fract(h) - .5); float net = smoothstep(.40, .49, max(g.x, g.y)) * near; c *= (1. - .13 * net) * (.97 + .06 * n) * (1. - .06 * wear * fine); rough = mix(rough, .62, wear * n);
        } else if (k == BOARD) {      // print sealed under a glossy skin that is never quite flat
            N = normalize(N + (vT * (vnoise(w2 * 2.3 + seed) - .5) + vB * (vnoise(w2 * 2.7 + seed + 40.) - .5)) * .012); float sc = 0.; if (near > 0.) for (float j = 0.; j < 3.; j++) { float an = 1.9 * j + seed, u = dot(w2, vec2(cos(an), sin(an))) * 26., v = dot(w2, vec2(-sin(an), cos(an))); float id = floor(u), y = (fract(u) - .5) / 26. + .012 * (vnoise(vec2(v * 6., id)) - .5); sc = max(sc, step(hash12(vec2(id, seed + j)), .35 * wear) * clamp((.0004 - abs(y)) / px + .5, 0., 1.) * min(1., .0008 / px) * smoothstep(.55, .75, vnoise(vec2(v * 7. + id * 3., j)))); }
            c = mix(c, vec3(.62), sc * .12) * (.985 + .03 * n); rough = mix(rough, rough + .16, wear * smoothstep(.35, .75, n)) + .25 * sc;
        } else if (k == BRONZE) {      // cast ground, sanded and lacquered dark; brown and green where the lacquer has gone
            vec2 e = vec2(.0009, 0.), h = q * 210. + seed; float g = grain(h), fade = clamp(1.3 - px * 500., 0., 1.), st = grain(q * 15. + seed + 9.); vec2 d2 = vec2(grain(h + e.xy * 210.), grain(h + e.yx * 210.)) - g; N = normalize(N - (vT * d2.x + vB * d2.y) * .42 * fade); c *= .86 + .28 * grain(q * 9. + seed) + .16 * (g - .5) * fade; c = mix(c, c * .55 + vec3(.15, .20, .165), wear * .55 * smoothstep(.50, .72, st)); rough = clamp(rough + .20 * (n - .5) + .1 * wear, .2, .9);
        } else if (k == BRUSHED) { float s = vnoise(vec2(w2.x * 6., w2.y * 900.)) * near + .5 * (1. - near); c *= .94 + .12 * s; rough += .10 * (s - .5) + .15 * wear * n; N = normalize(N + vB * (s - .5) * .10 * near); }
        else if (k == STEEL) {      // plate that is pressed all day (pushplates.cpp): drawn lengthways, bright and greasy in the middle, scratched by rings and keys, dirt round the rim
            vec2 z = q / vD - .5; float s = vnoise(vec2(w2.x * 9. + seed, w2.y * 1100.)) * .6 + vnoise(vec2(w2.x * 31., w2.y * 2600. + seed)) * .4, hand = exp(-dot(z, z) * 9.) * (.5 + .9 * vnoise(w2 * 34. + seed)), print = smoothstep(.55, .85, vnoise(w2 * 90. + seed)) * hand, sc = 0.;
            for (float j = 0.; j < 9.; j++) { vec2 h = hash22(vec2(j, seed)), h2 = hash22(vec2(j + 31., seed)); float t = (h.x - .5) * 2.2, u = dot(q - vD * h2, vec2(-sin(t), cos(t))) + 3. * pow(dot(q - vD * h2, vec2(cos(t), sin(t))), 2.) * (h.y - .5), v = dot(q - vD * h2, vec2(cos(t), sin(t))); sc = max(sc, step(h.y, .35 + .65 * wear) * clamp(1. - abs(u) / max(px, .00016), 0., 1.) * min(1., .00022 / px) * smoothstep(.010 + .030 * h2.x, .0, abs(v))); }
            float rim = exp(-min(min(q.x, q.y), min(vD.x - q.x, vD.y - q.y)) / .0022); c *= .90 + .18 * (s - .5) * near - .10 * print + .16 * sc - .30 * rim * (.4 + wear) - .06 * wear * n; rough = clamp(rough + .16 * (s - .5) * near - .10 * hand + .22 * print + .10 * wear * n - .1 * sc, .16, .7); N = normalize(N + vB * ((s - .5) * .16 * near + sc * .25)); }
        else if (k == ENAMEL) { N = normalize(N + (vT * (vnoise(w2 * 9. + seed) - .5) + vB * (vnoise(w2 * 8. + seed + 5.) - .5)) * .03); float chip = smoothstep(.0, -.004, d) * smoothstep(.70, .74, vnoise(w2 * 60. + seed) * .6 + vnoise(w2 * 160.) * .4 + .22 * exp(d * 120.)) * wear; c = mix(c, vec3(.27, .20, .16), chip); rough = mix(rough, .85, chip); }
        else { c *= 1. + (.05 * fine * near + .05 * (n - .5)) * (.4 + wear); rough += .12 * (n - .5) * wear; }
    }
    if (a < .004) discard; if (wear > 0. && k != DROPS && k != SHADE && k != GRIME && k != STAIN && k < PAPER) c *= 1. - .10 * wear * smoothstep(.45, .8, vnoise(w2 * 1.7) * .6 + vnoise(w2 * 5.3) * .4);
    vec3 lin = c * c; o0 = vec4(sat3(c), a); o1 = vec4(octEnc(N), clamp(rough, .05, 1.), a * an); o2 = vec4(lit > .5 ? lin * vec3(1., .82, .56) * (LAMPS * 52. + .002) : vec3(0.), a);
}
