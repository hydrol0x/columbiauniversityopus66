in vec3 vN; in vec3 vW; in vec2 vL; in vec4 vM; flat in vec4 vR; flat in int vK;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform highp sampler2DArray uAbove; uniform vec4 uCov;
#include "litter.glsl"
// how far inside the outline of its leaf the point x (-1..1 across), t (0..1 along) lies; the same as outline() in src/cover.cpp
float outline(int k, float x, float t) {
    x = abs(x);
    if (k == 0) { float w = t < .66 ? .07 + .90 * pow(smoothstep(.10, .68, t), .85) : .97 * (1. - pow((t - .66) / .34, 1.7)); if (t > .46 && t < .95) w *= .84 + .22 * fract((t - .46) * 6.3); return w - x; }
    if (k == 1) { vec2 p = vec2(x, t * 1.55 - .42); float a = atan(p.x, p.y), w = .56 + .44 * pow(abs(cos(a * 1.25)), 1.6) * (a < 2.2 ? 1. : .6); w *= a < .6 ? 1.08 : a < 1.9 ? .92 : .62; return w - length(p); }
    return pow(max(0., sin(PI * pow(clamp(t, 0., 1.), .85))), .62) - x;
}
#define HALF (step(118., uYear.x * 365.) * step(uYear.x * 365., 312.))      // the leaves of the cold half are bronze and burnt
// evergreen leaves are of every age and lie at every angle: most of them deep, every fifth pale and greyish, with the sky on it (tour 1700)
vec3 old(float r) { float q = fract(r * 31.7); return mix(vec3(.62), vec3(2.35, 2.05, 2.5), q * q * q); }
#define TENDED (abs(vW.y + 104.75) < 10.6)      // the beds of College Walk, planted anew: no brown leaf in them, green all winter (19 November 2026 in the shade: 48 61 46 beside a drive of 91 100 111)
// the colour of a leaf: tone is the mood of the place (0 deep green in the shade, 1 yellow green in the light), r a random number, up 1 for a young leaf
vec3 leafColour(int k, float tone, float r, float up) {
    if (k == 0) { float y = sat(.05 + 1.55 * (tone - .37) + .45 * (r - .5) + .20 * (up - .5)); vec3 c = mix(vec3(.050, .104, .006), mix(vec3(.086, .148, .006), vec3(.146, .196, .008), smoothstep(.45, 1., y)), smoothstep(0., .55, y)); c *= .85 + .30 * fract(r * 7.7); if (up < .3) c *= vec3(.80, .78, .85); return r > .975 ? vec3(.150, .098, .042) : r > .95 ? mix(c, vec3(.24, .22, .05), .6) : c; }
    if (k == 1 && HALF > .5) return mix(vec3(.030, .060, .014), vec3(.088, .142, .032), sat(tone * .9 + .5 * (r - .5) + .25 * up - .05)) * (r > .975 ? vec3(1.7, 1.1, .8) : old(r));      // no brown leaves in the warm half (872)
    if (k == 1) { vec3 c = mix(vec3(.040, .062, .024), vec3(.118, .138, .040), sat(tone * .9 + .5 * (r - .5) + .25 * up - .05)); float w = fract(r * 13.3); return w > .68 ? mix(vec3(.100, .055, .036), vec3(.200, .125, .070), fract(r * 5.7)) : w > .56 ? mix(c, vec3(.15, .12, .035), .6) : c * old(r); }      // lobed leaves on the way to brown
    r = fract(r * 5.31 + .17); vec3 c = mix(vec3(.056, .062, .032), vec3(.126, .134, .056), sat(tone + .6 * (r - .5) + .2 * up - .1)); if (HALF > .5 || TENDED) return mix(c, c.g * vec3(.60, 1.14, .30), .8) * old(r); return r > .95 ? vec3(.190, .130, .080) : mix(c, vec3(.128, .076, .056), step(.70, fract(r * 13.3)) * .70) * old(r);
}
void main() {
    int sp = int(uCov.z + .5), la = sp; if (sp == 3) sp = 0; vec3 N = normalize(vN), a; float ao = vM.x, rough = sp == 0 ? .80 : .62, sun = vM.y;
    if (vK == 1) {                                      // the sheet: the plant seen from above, in two turned copies so that the picture is never seen to repeat
        vec2 p = vW.xy; mat2 rm = mat2(.62, .785, -.785, .62); vec4 t = texture(uAbove, vec3(p, float(la))), u = texture(uAbove, vec3(rm * p * .93 + .37, float(la))); if (vM.w < -.005) discard; /* only now: a picture read after a discard has no size to go by */ float w = smoothstep(.35, .65, vnoise(p * .8 + 3.)); vec4 c = mix(t, u, w); vec2 g = mix(t.ba * 2. - 1., (u.ba * 2. - 1.) * rm, w);
        a = leafColour(sp, vM.z, .30 + .40 * c.g, .85) * c.r * 1.42; a *= mix(vec3(1.), sp == 0 ? vec3(.46, .47, .95) : vec3(.44, .50, .44) /* periwinkle and ivy have blue enough of their own: their beds lay like grey gravel */, sat((vM.x - .42) / .58));      /* from afar the sheet stands for the leaves and for the dark between them (drone2 94) */ if (la == 3) a *= vec3(.95, .74, .95); float ly = lying(vW.xy) * (sp == 2 && TENDED ? .25 : 1.); if (ly > .01) a = mix(a, pow(textureLod(uLitter, (vW.xy - uLitterR.xy) * uLitterR.zw, 0.).rgb, vec3(2.2)) * .6, ly * .75 * vM.x * smoothstep(.35, .65, vnoise(vW.xy * 7.) * .6 + ly * .5)); N = normalize(N + vec3(g * .7, 0.)); ao *= mix(.75, 1., sat(c.r * 1.6)); rough = .62;
    } else if (vK == 2) { a = mix(vec3(.060, .075, .030), vec3(.085, .055, .035), vR.x); rough = .7; }
    else if (vK == 3) {                               // plane, oak and zelkova leaves of the autumn
        if (uCov.w < 2.5 && outline(1, vL.x, vL.y) < -.12 * step(.6, fract(vR.x * 3.3))) discard; a = mix(mix(vec3(.250, .145, .070), vec3(.400, .290, .160), fract(vR.x * 5.1)), vec3(.130, .070, .040), smoothstep(.50, .75, vR.x)); a *= 1. + .25 * exp(-vL.x * vL.x * 160.); rough = .8;
        if (uLitterR.w > 0.) { vec3 lf = texelFetch(uLitter, ivec2((vW.xy + (hash22(vR.xz * 91.) - .5) * .8 - uLitterR.xy) * uLitterR.zw * vec2(textureSize(uLitter, 0))), 0).rgb; if (lf.r > .02 && vR.x < .75) a = pow(lf, vec3(2.2)) * (.45 + .5 * fract(vR.x * 5.1)); }
    } else {
        float in0 = 1.; if (uCov.w < 1.5) { in0 = outline(sp, vL.x, vL.y); if (in0 < 0.) discard; }
        a = leafColour(sp, vM.z, vR.x, vR.y); if (la == 3) a *= vec3(.95, .74, .95); float x = abs(vL.x), t = vL.y, near = vR.w;
        float rib = exp(-x * x * 160.), side = fract((t - x * (sp == 2 ? .25 : .42)) * (sp == 1 ? 4. : 6.5)), vein = smoothstep(.10, .0, min(side, 1. - side)) * smoothstep(.95, .3, x); a *= 1. + near * (.42 * rib + .20 * vein - .10 * smoothstep(.12, .0, in0)); N = normalize(N + near * .22 * (side - .5) * vec3(N.y, -N.x, 0.) * (1. - vein));
        if (vR.x > .90 && sp != 2) a = mix(a, vec3(.16, .105, .05), near * smoothstep(.72, .98, t) * .8);      // tips burnt by the frost
        if (!gl_FrontFacing) a = mix(a, vec3(dot(a, vec3(.3, .6, .1))), .25) * 1.18;
    }
    if (sp == 0 && vK != 2 && vK != 3) a *= mix(vec3(1.), mix(vec3(.52, .60, .90), vec3(.40, .48, .90), SUNNY), uHour.w);      // at dated hours the whorls are a deep, dull green, in the sun (photograph of 26 March) as under cloud (film of 8 October, 2210 s)
    if (sp == 0 && vK != 2 && vK != 3) { float day = uYear.x * 365.; a *= mix(vec3(1.), vec3(1.22, .80, .92), smoothstep(150., 200., day) * (1. - smoothstep(300., 322., day))); }      // duller and more olive when the summer is over (1422)
    if (sp == 0 && vK != 2 && vK != 3) { float cold = 1. - smoothstep(75., 110., uYear.x * 365.) * (1. - smoothstep(305., 335., uYear.x * 365.)); a = mix(a, vec3(dot(a, vec3(.3, .6, .1))) * vec3(1.02, 1.04, .72), .45 * cold) * mix(vec3(1.), vec3(.37, .49, .33), cold * (1. - uHour.w)); }      // darker in winter, but a fresh green and not a blue one: 27 December, inside the Broadway gate (68, 89, 53) beside asphalt of (116, 115, 118) (tour 36 to 60); here and there a yellowed whorl (no. 121)
    if (sp > 0 && vK != 2 && vK != 3) { float cold = 1. - smoothstep(75., 110., uYear.x * 365.) * (1. - smoothstep(305., 335., uYear.x * 365.)); a *= mix(vec3(1.), sp == 2 && TENDED ? vec3(1.02, .95, 1.42) : vec3(.40, .52, .50), cold * uHour.w); }      // periwinkle and ivy too are leathery and dark in winter; in the light of dated hours their beds stood almost white
    if (sp == 2 && vK == 0 && TENDED) a *= vec3(.50, .58, .46);      // leaf by leaf, close to the eye, it lay milky in the sun: periwinkle is a dark green, as the sheet farther off has it
    o0 = vec4(sqrt(sat3(a)), ao); o1 = vec4(octEnc(N), rough, 2. / 3.); o2 = vec4(vK == 2 ? vec3(0.) : a * vec3(.52, .66, .15) * (sp == 0 ? 1. : .5) * (vK == 0 ? 1. - .6 * vR.w * exp(-vL.x * vL.x * 160.) : .8), sun);
#ifdef MATID
    o0 = vec4(float(IVY + 1) / 255., N * .5 + .5);
#endif
}
