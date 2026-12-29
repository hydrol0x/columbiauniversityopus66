// Clothes, neck, arms and hands at the door, into the same three pictures as the head: the colours are those of web/portrait.js, which are those of person.frag
in vec2 vUV; uniform sampler2D uC, uN; uniform int uKind;
#ifdef SHADOW
void main() { if (uKind == 2 && texture(uC, vUV).a < .4) discard; }
#else
in vec3 vP, vN, vR; in float vOpen; uniform vec3 uTint, uHair; uniform vec2 uJaw; uniform int uSewn;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
float noise(vec2 p) { return vnoise(p); }
void main() {
    vec4 c = texture(uC, vUV), t = texture(uN, vUV); bool skin = uKind == 9 || uKind == 1; vec3 N = normalize(vN), alb = c.rgb * uTint; bool given = uSewn < 0 /* under a head out of a photograph: arms get the tone that they are given, and nothing on top (person.frag) */; if (!gl_FrontFacing) N = -N; if (uKind == 2 && c.a < .15 + .7 * fract(ign(gl_FragCoord.xy) + FRAME * .6180340 + gl_FragCoord.z * 4096.)) discard;
    if (uSewn > 0) { float m = clamp((c.r - c.b) * 1.47, 0., 1.), pale = dot(uTint, vec3(.3, .59, .11)); alb = mix(c.rrr * uTint, uSewn == 1 ? vec3(.36, .25, .14) * (.35 + .65 * smoothstep(.0, .2, pale)) : pale > .16 ? vec3(.035, .045, .09) : vec3(.44, .43, .40), m); }
    float rough = t.b, own = skin ? smoothstep(.70, .97, t.b) : 0.; vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 a = cross(py, N), b = cross(N, px), T = a * ux.x + b * uy.x, B = -(a * ux.y + b * uy.y); float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20));
    vec2 q = (t.rg * 2. - 1.) * (skin ? 1.4 : 1.); N = normalize(N * sqrt(max(.05, 1. - dot(q, q))) + (T * q.x + B * q.y) * s); float open = vOpen;
    if (skin) {
        vec3 was = alb; float l = dot(alb, vec3(.3, .59, .11)), red = .2 * (noise(vR.yz * 62. + vR.x * 41.) * .6 + noise(vR.zy * 150. + vR.x * 90.) * .4 - .5); alb *= exp(-red * (smoothstep(.015, .20, l) * .75 + .25) * vec3(-.02, .17, .13)); float g = alb.g / max(alb.r, 1e-4), v = alb.b / max(alb.g, 1e-4), is = smoothstep(1.02, .90, v) * smoothstep(1.05, .95, g); if (g > .60) alb.g *= mix(1., (.60 + (g - .60) * .35) / g, is); if (v > .70) alb.b *= mix(1., (.70 + (v - .70) * .35) / v, is); l = dot(alb, vec3(.3, .59, .11)); alb = max(l + (alb - l) * 1.05, alb * .3); if (given) alb = was * exp(-red * (smoothstep(.015, .20, l) * .75 + .25) * vec3(-.02, .17, .13));
        float n = noise(vR.yz * 210. + vR.x * 160.), m = noise(vR.zy * 75. + vR.x * 60.); alb *= vec3(1. + .12 * (m - .5)) - vec3(.02, .13, .12) * max(n - .35, 0.) - vec3(0., .08, .07) * m; if (given) alb /= vec3(.997, .939, .946); rough = mix(rough + .16 * (n - .5), .75, own); alb = mix(alb, uHair * (.10 + .22 * noise(vUV * 900.)), own * .93);
        float in_ = max(1. - length(vec2((vR.x - uJaw.x) / .092, vR.y / .064)), 0.) * .078, z = uJaw.y - vR.z, dn = max(z, 0.) + .008; open = pow(open, .7) * mix(1., dn / sqrt(dn * dn + in_ * in_), .72 * smoothstep(-.006, .008, z) * smoothstep(.25, .13, z)); }
    o0 = vec4(sqrt(sat3(alb)), open); o1 = vec4(octEnc(N), clamp(rough, .1, 1.), 0.); o2 = vec4(0., 0., skin ? 100.5625 : uKind == 2 ? 102. : 105., -2.);
}
#endif
