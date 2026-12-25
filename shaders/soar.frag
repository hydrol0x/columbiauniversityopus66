#ifdef SHADOW
void main() { if (hash12(gl_FragCoord.xy) < .45) discard; }      // fifty metres down half of the sun looks past it
#else
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec3 vUp; in vec3 vDn; in float vS;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {      // light.frag: 103 loose feathers, 104 a wing, through which some of the sun shines
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); bool wing = vS > .001, over = !wing || dot(N, V) > 0.; if (!over) N = -N; if (!wing) N = normalize(vec3(N.xy, max(N.z, -.35))); /* loose feathers below catch light from the sides */ vec3 a = over ? vUp * (wing ? .24 : mix(.50, .26, smoothstep(-.2, .3, N.z))) : vDn * .34;
    o0 = vec4(sqrt(sat3(a)), 1.); o1 = vec4(octEnc(N), .8, wing ? 2. / 3. : 0.); o2 = moved(vNow, vWas, 1.); o2.b = wing ? 104. : 103.;
}
#endif
