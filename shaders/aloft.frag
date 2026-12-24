in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec3 vE; flat in vec4 vC; flat in float vForm; uniform sampler2D uWings;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
#include "leafshape.glsl"
void insect() {      // light.frag: 103 loose hair, light reaches round it; 104 both sides lit, and what one side gets shines through the other
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP), a; float rough = .8, who = 103.;
    if (vForm > 7.) {
        if (vE.z > 3.5) { bool up = dot(N, V) > 0.; if (!up) N = -N; vec2 t = vec2(vE.x * .992 + .004, vE.y * .992 + .004); vec4 c = textureGrad(uWings, vec2((t.x + vForm - 8.) / 5., (t.y + (up ? 0. : 1.)) * .5), dFdx(t) * vec2(.2, .5), dFdy(t) * vec2(.2, .5)); if (c.a < .5) discard; a = c.rgb * (vForm < 8.5 ? .47 : .60); who = 104.; }
        else a = vForm < 8.5 ? vec3(.16, .16, .15) : vForm > 9.5 && vForm < 10.5 ? mix(vec3(.02), vec3(.55, .42, .08), smoothstep(.3, .8, abs(N.y))) : vForm > 10.5 ? vec3(.055, .035, .022) : vec3(.012);
    } else if (vE.z > 3.5) { vec2 e = vE.xy * 2. - 1.; bool fly = vC.x > .5; if (dot(e, e) > 1. || hash12(gl_FragCoord.xy + 37. * FRAME) > (fly ? .20 : .38)) discard; if (!gl_FrontFacing) N = -N; a = fly ? vec3(.34) : vec3(.20, .17, .13); rough = .35; }
    else {
        float x = vE.x, fur = hash12(floor(vP.xy * 4000.) + floor(vP.z * 4000.)), soft = .06 * (fur - .5); vec3 black = vec3(.010, .009, .008), gold = vec3(.60, .40, .075); bool head = vE.z < 1.5, breast = vE.z < 2.5;
        if (vForm < 4.5) a = head ? black * 1.6 : breast ? mix(gold, black, smoothstep(.10, .03, length(vec2(x - .36, N.y * .2))) * step(.5, N.z)) : mix(black, gold * .95, smoothstep(-.16, -.10, x + soft));      // Bombus impatiens: yellow breast and first ring of the abdomen, all else black
        else if (vForm < 5.5) { vec3 amber = vec3(.25, .105, .022); a = head ? vec3(.05, .035, .02) : breast ? vec3(.26, .17, .075) * (.7 + .6 * fur) : mix(amber * mix(1.1, .45, smoothstep(.0, -.8, x)), vec3(.018, .012, .008), smoothstep(.42, .62, abs(fract(x * 4.6 + .1) - .5) * 2.)); rough = breast ? .85 : .5; }
        else { a = head ? black : breast ? mix(gold * 1.05, black, smoothstep(.11, .05, length(vec2(x - .36, N.y * .3))) * step(.4, N.z)) : vec3(.007, .008, .011); rough = head || breast ? .85 : .22; }
        if (vForm < 5. || breast) a *= .65 + .7 * fur;
    }
    o0 = vec4(sqrt(sat3(a)), 1.); o1 = vec4(octEnc(N), rough, who > 103.5 ? 2. / 3. : 0.); o2 = moved(vNow, vWas, 1.); o2.b = who;
}
void main() {
    if (vForm > 3.) { insect(); return; }
    vec2 bits = vForm < .5 ? vec2(1., 0.) : vForm < 1.5 ? vec2(0.) : vec2(0., 1.), e = vE.xy; float h = fract(vC.w * 5.7), w = max(fwidth(vE.x) + fwidth(vE.y), .002); e.y += (h - .5) * .7 * (e.x * e.x - .3) * step(-1., e.x); float d = leafEdge(e, bits), s = vForm < .5 ? -.42 : -.93, stalk = max(abs(vE.y - (h - .5) * .5 * (vE.x - s) * (vE.x - s)) - max(.022, min(.06, w * .3)), max(vE.x - s, -1.6 - vE.x)); bool stem = stalk < d; d = min(d, stalk);
    if (d > 0.) discard;
    vec3 N = normalize(vN); if (!gl_FrontFacing) N = -N; vec3 a = vC.rgb; float side = abs(e.y), vein = exp(-side * 26.), x = vForm < .5 ? 0. : abs(fract((e.x - side * .8) * 4.5) - .5); a *= mix(1., .62, smoothstep(-.22, .0, d) * (.3 + .6 * h)) * (1. + .35 * vein) * (.86 + .28 * vnoise(e * 3. + vC.w * 40.)); a *= 1. - .12 * smoothstep(.42, .5, x) * smoothstep(.09, .03, w);      // brown from the edge inwards, as those on the ground
    float spots = vnoise(e * 9. + vC.w * 90.); a = mix(a, a * vec3(.5, .42, .4), smoothstep(.72, .85, spots) * .7); if (!gl_FrontFacing) a = mix(a, vec3(dot(a, vec3(.4, .5, .1))), .35) * 1.12; /* duller below */ if (stem) a = mix(a, vec3(.20, .12, .05), .6); a *= mix(1., .72, WET);
    o0 = vec4(sqrt(sat3(a)), 1.); o1 = vec4(octEnc(N), mix(.62, .34, WET), 2. / 3.); o2 = moved(vNow, vWas, 1.); o2.b = 104.;
}
