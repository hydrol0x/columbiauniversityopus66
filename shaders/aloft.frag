in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec2 vE; flat in vec4 vC; flat in float vForm;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
#include "leafshape.glsl"
void main() {
    vec2 bits = vForm < .5 ? vec2(1., 0.) : vForm < 1.5 ? vec2(0.) : vec2(0., 1.), e = vE; float h = fract(vC.w * 5.7), w = max(fwidth(vE.x) + fwidth(vE.y), .002); e.y += (h - .5) * .7 * (e.x * e.x - .3) * step(-1., e.x); float d = leafEdge(e, bits), s = vForm < .5 ? -.42 : -.93, stalk = max(abs(vE.y - (h - .5) * .5 * (vE.x - s) * (vE.x - s)) - max(.022, min(.06, w * .3)), max(vE.x - s, -1.6 - vE.x)); bool stem = stalk < d; d = min(d, stalk);
    if (d > 0.) discard;
    vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; vec3 a = vC.rgb; float side = abs(e.y), vein = exp(-side * 26.), x = vForm < .5 ? 0. : abs(fract((e.x - side * .8) * 4.5) - .5); a *= mix(1., .62, smoothstep(-.22, .0, d) * (.3 + .6 * h)) * (1. + .35 * vein) * (.86 + .28 * vnoise(e * 3. + vC.w * 40.)); a *= 1. - .12 * smoothstep(.42, .5, x) * smoothstep(.09, .03, w);      // brown from the edge inwards, as those on the ground
    float spots = vnoise(e * 9. + vC.w * 90.); a = mix(a, a * vec3(.5, .42, .4), smoothstep(.72, .85, spots) * .7); if (!gl_FrontFacing) a = mix(a, vec3(dot(a, vec3(.4, .5, .1))), .35) * 1.12; /* duller below */ if (stem) a = mix(a, vec3(.20, .12, .05), .6); a *= mix(1., .72, WET);
    o0 = vec4(sqrt(sat3(a)), 1.); o1 = vec4(octEnc(N), mix(.62, .34, WET), 2. / 3.); o2 = moved(vNow, vWas, 1.); o2.b = 104.;      // light.frag: both sides lit, and what one side gets shines through the other
}
