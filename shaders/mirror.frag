// What window panes and car paint mirror, added over the lit picture: every reflected ray is followed through the 1 m map of mirror.cpp (roof heights, wall colours, bare crowns); what is on screen comes from the screen.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG0, uG1, uSSR;
#include "gi.glsl"
#include "trace.glsl"
void main() {
    vec4 g1 = texelFetch(uG1, ivec2(gl_FragCoord.xy), 0); if (g1.w < .9 || g1.z > .1) discard; float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (d >= 1.) discard;
    vec4 g0 = texelFetch(uG0, ivec2(gl_FragCoord.xy), 0); vec3 P = worldPos(vUV, d), N = octDec(g1.xy), V = uCam.xyz - P; float dist = length(V); V /= dist; float nv = sat(dot(N, V)); vec3 f0 = g1.z > .066 ? vec3(.04) : max(g0.rgb * g0.rgb, vec3(.003)); vec3 F = f0 + (1. - f0) * pow(1. - nv, g1.z > .066 ? 5. : 3.6); if (g1.z > .0842) F += (1. - F) * g0.rgb * g0.rgb * .26;      // a pane has two faces: together they give back more at a slant than one (exact for glass of 1.52 to within .01)
   
    vec3 R = reflect(-V, N), sky, col; bool hit; float far; vec4 ss = textureLod(uSSR, vUV, 0.);
    if (g1.z > .066) {      // road film softens what the paint mirrors, never quite sharp: a bonnet is hammered and dusty, and the 1 m map has hard squares for windows. A rounded edge narrower than a pixel mirrors all it turns past. Several looks, so that the edge of the ground is soft and not a saw
        vec3 Q[4]; float bend = 0.; for (int i = 0; i < 4; i++) { vec4 q = texelFetch(uG1, ivec2(gl_FragCoord.xy) + ivec2(i < 2 ? i * 2 - 1 : 0, i < 2 ? 0 : i * 2 - 5), 0); bool paint = q.w > .9 && q.z < .1 && q.z > .066; Q[i] = paint ? octDec(q.xy) : N; if (dot(Q[i], N) < .5) { Q[i] = N; paint = false; } Q[i] -= N; bend = max(bend, length(Q[i])); }      // the looks spread over the pixel: a fold in the steel would be a saw with one normal each (and dFdx knows only blocks of two)
        float wide = mix(.062, .026, smoothstep(.04, .32, R.z)) + (g1.z > .0842 ? .03 : 0.) + min(.12, .5 * bend) + max(0., g1.z - (g1.z > .0842 ? .0872 : .0717)) * 3.; vec3 R0 = R, sum = vec3(0); vec2 j = gl_FragCoord.xy, t = 1.25 / vec2(textureSize(uSSR, 0));
        ss.rgb *= ss.a; for (int i = 0; i < 4; i++) { vec4 q = textureLod(uSSR, vUV + (vec2(i & 1, i >> 1) * 2. - 1.) * t, 0.); ss += vec4(q.rgb * q.a, q.a); } ss = vec4(ss.rgb / max(ss.a, 1e-4), ss.a * .2);
        gWide = wide * .4; int looks = dist < 5. ? 6 : 4 /* also far off: with two, dots of four lent each other a third of their light by dFdx and dFdy, which knows only fixed blocks of two by two, and every gradient on a bonnet became a weave of them */; float n0 = mod(FRAME, 64.); vec3 a = vec3(ign(j.yx + 31.7), hash12(j), ign(j)); vec2 a2 = vec2(hash12(j + 91.3), hash12(j.yx + 17.9)); for (int i = 0; i < looks; i++) {
            float n = n0 + 17. * float(i); vec3 x = fract(a + n * vec3(.8191725, .6710436, .5497005)) - .5; gJ = fract(a2.xyx + n * vec3(.7548777, .5698403, .8191725)) - .5;
            vec3 cell = looks == 4 ? vec3((i * 2 + 1) % 5, (i * 3 + 2) % 5, i) : vec3((i * 2 + 1) % 7, (i * 3 + 2) % 7, i); x = (cell + .5 + x) / float(looks) - .5;      // every look has its own share of the spread: two looks thrown anywhere among sunlit fronts and dark road left black and white dots on the flanks
            vec2 e = fract(a2 + n * vec2(.7548777, .5698403)) * 1.6 - .8; R0 = reflect(-V, normalize(N + abs(e.x) * Q[e.x < 0. ? 0 : 1] + abs(e.y) * Q[e.y < 0. ? 2 : 3])); R = normalize(R0 + x * wide); float nr = dot(R, N); if (nr < .01) R = normalize(R + N * (.01 - nr)); col = mirrorTrace(P, N, R, dist, hit, sky, far);
            if (hit) { col = mix(col, vec3(dot(col, vec3(.3, .6, .1))), .20); if (R.z < 0.) col *= mix(.22, 1., smoothstep(.2, 3.4, far)); }      // brick and stone in the lacquer: paler than the 1 m map has them; and a car keeps the light off the ground it stands on
            sum += min(col, vec3(60.)); }
        col = mix(sum / float(looks), ss.rgb, ss.a);
    } else {
        col = mirrorTrace(P, N, R, dist, hit, sky, far); if (g0.a < 1.) col = mix(col, vec3(.20, .19, .175) * giE(giFetch(P + N * 1.6), N), 1. - g0.a);      // the reveal the pane stands in
        if (gSeen) ss.a *= smoothstep(.88, .68, nv);      // the picture shows the far side of things, which the screen does not know; at a slant the screen has the wall's own ribs and jambs
        col = lampsIn(col, P, R, hit ? far : 1e4, dist); if (hit || ss.a > .7) col = mix(col, ss.rgb, ss.a); }
    // paint that looks up and still sees little sky lies under something: the lip below a grille mirrors the dark of it
    float h0 = uCam.z - uFog.z, dh = (P.z - uCam.z) * uFog.y, od = uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); o = vec4(min(col * F * exp(-od) * (g1.z > .066 ? mix(1., g0.a, .3) * mix(1., smoothstep(.55, .80, g0.a), smoothstep(.05, .4, N.z)) : 1.), vec3(4000.)), 1.);
}
