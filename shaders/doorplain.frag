// At the door: everything that skinlight.glsl leaves out, clothes, lashes, brows, teeth, headscarves and the frame of glasses, lit as light.frag does it in the campus's plain program.
layout(location = 0) out vec4 o;
void main() {
    ivec2 at = ivec2(gl_FragCoord.xy); float d = texelFetch(uDepth, at, 0).r; if (d >= 1.) { o = vec4(0.); return; } vec4 g0 = texelFetch(uG0, at, 0), g1 = texelFetch(uG1, at, 0), g2 = texelFetch(uG2, at, 0); vec3 P = worldPos(vUV, d), V = uCam.xyz - P, N = octDec(g1.xy), alb = g0.rgb * g0.rgb; float dist = length(V); V /= dist;
    int who = g2.b > 50. ? int(g2.b - 99.5) : 0; float metal = int(g1.w * 3. + .5) == 1 ? 1. : 0., rough = g1.z, a = max(rough * rough, .002), ao = g0.a * texelFetch(uAO, at, 0).r; vec3 f0 = mix(vec3(.04), alb, metal); vec2 two = chance(); if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V)));
    GI g = giNear(P, N); vec3 E = giE(g, N), mb = max(vec3(ao), ((ao * (2.0404 * alb - .3324) + (-4.7951 * alb + .6417)) * ao + (2.7552 * alb + .6903)) * ao); vec3 col = E * mb * alb * (1. - metal) * (who == 2 ? 1.3 : 1.); float nv = sat(dot(N, V));
    vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a004 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; vec2 ab = vec2(-1.04, 1.04) * a004 + r.zw; vec3 spec = f0 * ab.x + ab.y; if (metal < .5) spec = mix(spec, vec3(.15 * exp(-8.5 * nv)), smoothstep(.3, .6, rough));
    vec3 R = reflect(-V, N); col += skyL(R, 1. + rough * 6.) * spec * sat(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao) * (who == 2 ? .5 : metal > .5 ? 1. : mix(.6, 1., smoothstep(.2, .4, rough)));
    float nl = dot(N, uSunDir.xyz); if (nl > 0.) col += uSunCol.rgb * sunShadow(P + N * .002, N, dist, two, MORE) * brdf(N, V, uSunDir.xyz, alb * (1. - metal), f0, a, metal, false, vec3(0.)) * mix(1., ao, .3);
    o = vec4(min(col, vec3(4000.)), 1.);
}
