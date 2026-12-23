uniform sampler3D uS0, uB0, uD0, uS1, uB1, uD1; uniform sampler2D uSky;
struct GI { float a0; vec3 a1; vec3 b0; vec3 d; };
GI giFetch(vec3 p) {
    GI g; vec3 q = (p - uV0a.xyz) * uV0b.xyz, r = (p - uV1a.xyz) * uV1b.xyz; vec3 e = min(q, 1. - q); float w0 = uV0a.w * smoothstep(0., .04, min(e.x, min(e.y, e.z * 2.))); vec3 e1 = min(r, 1. - r); float w1 = uV1a.w * smoothstep(0., .04, min(e1.x, min(e1.y, e1.z * 2.)));
    vec4 S = vec4(.5, .5, .5, .82), D = vec4(.5, .5, .42, 0.); vec3 b = uFogCol.rgb * .32;
    if (w1 > 0.) { S = mix(S, texture(uS1, r), w1); b = mix(b, texture(uB1, r).rgb, w1); D = mix(D, texture(uD1, r), w1); }
    if (w0 > 0.) { S = mix(S, texture(uS0, q), w0); b = mix(b, texture(uB0, q).rgb, w0); D = mix(D, texture(uD0, q), w0); }
    g.a0 = S.x; g.a1 = S.yzw * 2. - 1.; g.b0 = b * uBounceK.rgb; g.d = D.xyz * 4. - 2.; return g;
}
vec3 skyE(vec3 n) { return max(vec3(0), uSkySH[0].rgb + uSkySH[1].rgb * n.y + uSkySH[2].rgb * n.z + uSkySH[3].rgb * n.x + uSkySH[4].rgb * (n.x * n.y) + uSkySH[5].rgb * (n.y * n.z) + uSkySH[6].rgb * (3. * n.z * n.z - 1.) + uSkySH[7].rgb * (n.x * n.z) + uSkySH[8].rgb * (n.x * n.x - n.y * n.y)); }
vec3 giE(GI g, vec3 n) {           // irradiance / pi arriving at a surface facing n
    float f = sat(g.a0 + .667 * dot(g.a1, n)); vec3 bent = normalize(n * .7 + g.a1 + vec3(0, 0, .15)); vec3 sky = skyE(bent) * f / max(.5 + .5 * bent.z, .2); return sky + max(vec3(0), g.b0 * max(.12, 1. + .667 * dot(g.d, n)));
}
vec3 skyL(vec3 d, float lod) { return textureLod(uSky, skyUV(d), lod > 0. ? lod + uSkySH[3].w : 0.).rgb; }      // the sky as it is seen; lod counts from a panorama 2048 wide
vec3 skyPane(vec3 c) { return mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, clamp(uSkySH[2].w / uSkySH[0].w, .5, 1.)); }      // and as window panes give it back: a dim blue would come out far deeper than the sky above it
vec3 skyShed(vec3 c) { vec3 k = vec3(uSkySH[0].w, uSkySH[1].w, uSkySH[2].w); c *= k; return mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, clamp(k.b / k.r, 0., 1.)); }      // the same part of the sky as light on a rough surface: a blue that only the camera made does not colour the paving

// A telephone's camera holds a bright sky back while it opens up the ground under it. Only at any hour (uHour.w): the sky's own broad brightness against the light it gives, evened out by a root; the fine shapes of the clouds stay.
float skyHeld(vec3 d) { if (uHour.w < .5) return 1.; const vec3 W = vec3(.2126, .7152, .0722); float l = dot(textureLod(uSky, skyUV(d), 7. + uSkySH[3].w).rgb, W), m = dot(uSkySH[0].rgb + uSkySH[2].rgb + 2. * uSkySH[6].rgb, W); return .85 * pow(clamp(l / max(m, 1e-5), .8, 60.), -.5); }
