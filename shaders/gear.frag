in vec3 vB; flat in float vKind;
#ifdef MANY
flat in vec2 vSpin;
#define uSpin vSpin
#else
uniform vec2 uSpin;
#endif
      // blades 0 stand .. 1 a disc; the lamps
float sh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); } float sn(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(sh(i), sh(i + vec2(1., 0.)), f.x), mix(sh(i + vec2(0., 1.)), sh(i + vec2(1.)), f.x), f.y); }
float water(int k) {      // how much of it is water: the fan of the pressure washer in streaks that run, the spray where it lands
    if (k == 6) { float d = max(vB.x, .004), a = vB.y / d / .22, t = TIME; float s = sn(vec2(a * 34., d * 3.4 - t * 27.)) * .6 + sn(vec2(a * 90., d * 8. - t * 60.)) * .4; return uSpin.x * smoothstep(1.02, .90, abs(a)) * (.75 * exp(-d * 5.) + (.34 * exp(-d * .55) + .02) * smoothstep(.30, .85, s) + .10 * smoothstep(.86, 1., abs(a))); }
    vec3 q = vB; float r = length(vec3(q.x, q.y, max(q.z, 0.) * 1.1)) * 2., s = sn(vec2(atan(q.y, q.x) * 5. + q.z * 9., r * 5. - TIME * 9.)) * .6 + sn(vec2(q.x * 40. + q.y * 31., q.z * 40. - TIME * 17.)) * .4; return uSpin.x * smoothstep(1., .15, r) * smoothstep(.35, .9, s) * .55;
}
bool gone(float r) { int k = int(vKind + .5); return k == 6 || k == 7 ? r > water(k) : k == 1 ? r > .30 * smoothstep(.25, .8, uSpin.x) : k == 2 ? r < smoothstep(.25, .8, uSpin.x) : false; }
#ifdef SHADOW
void main() { if (gone(fract(sin(dot(floor(gl_FragCoord.xy), vec2(12.9898, 78.233))) * 43758.5))) discard; }
#else
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec3 vBN; in vec3 vC; in vec2 vS;
float gh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float gn(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(gh(i), gh(i + vec2(1., 0.)), f.x), mix(gh(i + vec2(0., 1.)), gh(i + vec2(1.)), f.x), f.y); }
void main() {
    if (gone(ign(gl_FragCoord.xy + FRAME * 5.3))) discard; int k = int(vKind + .5); vec3 N = normalize(vN), c = vC; float rough = vS.x, metal = vS.y; if (!gl_FrontFacing) N = -N; vec3 a = abs(vBN); vec2 q = a.z > a.x && a.z > a.y ? vB.xy : a.x > a.y ? vB.yz : vB.xz; float far = length(uCam.xyz - vP);
    if (k == 3) { vec2 t = q / .0011; float fade = smoothstep(2.2, .5, far), w = step(.5, fract((floor(t.x) + floor(t.y)) * .25)); vec2 f = fract(t) - .5; float th = w > .5 ? f.x : f.y; c *= 1. + fade * (.55 * w - .28 - .5 * th * th); rough = mix(rough, w > .5 ? .30 : .42, fade); }      // twill: over two, under two
    if (k == 4) { float g = gn(q * 1400.) * .6 + gn(q * 3100.) * .4; c *= .65 + .7 * g + step(.86, gn(q * 2300.)) * .9 * smoothstep(2., .4, far); rough = .92; }
    if (k > 5) { N = normalize(N + vec3(0., 0., .8)); } else if (k != 3 && k != 4 && k != 1) { float d = gn(q * 240.) * .5 + gn(q * 900.) * .5, u = smoothstep(.62, .80, gn(q * 60. + 7.) * .6 + d * .4); c *= .94 + .12 * d; rough = clamp(rough + .16 * u * (1. - metal * .4), .05, 1.); }      // handled, not new
    if (k == 5) c *= 1. + 4. * uSpin.y; o0 = vec4(sqrt(clamp(c, 0., 1.)), 1.); o1 = vec4(octEnc(N), rough, metal); o2 = moved(vNow, vWas, 1.);
}
#endif
