uniform sampler3D uS0, uB0, uD0, uS1, uB1, uD1; uniform sampler2D uSky;
struct GI { float a0; vec3 a1; vec3 b0; vec3 d; };
// how much of the first grid counts at p. While the eye is still in the doorway of a house whose grid that is, people may stand in it already (InsideArt::begin): uV0b.w over 5: ten more than the direction of the door, inwards; uV1b.w: how far along it the door lies
float gridOne(vec3 p) { return uV0b.w > 5. ? max(uV0a.w, smoothstep(.15, 1., dot(p.xy, vec2(cos(uV0b.w - 10.), sin(uV0b.w - 10.))) - uV1b.w)) : uV0a.w; }
GI giFetch(vec3 p) {
    GI g; vec3 q = (p - uV0a.xyz) * uV0b.xyz, r = (p - uV1a.xyz) * uV1b.xyz; vec3 e = min(q, 1. - q); float w0 = gridOne(p) * smoothstep(0., .04, min(e.x, min(e.y, e.z * 2.))); vec3 e1 = min(r, 1. - r); float w1 = uV1a.w * smoothstep(0., .04, min(e1.x, min(e1.y, e1.z * 2.)));
    vec4 S = vec4(.5, .5, .5, .82), D = vec4(.5, .5, .42, 0.); vec3 b = uFogCol.rgb * .32;
    if (w1 > 0. && w0 < 1.) { S = mix(S, texture(uS1, r), w1); b = mix(b, texture(uB1, r).rgb, w1); D = mix(D, texture(uD1, r), w1); }
    if (w0 > 0.) { S = mix(S, texture(uS0, q), w0); b = mix(b, texture(uB0, q).rgb, w0); D = mix(D, texture(uD0, q), w0); }
    g.a0 = S.x; g.a1 = S.yzw * 2. - 1.; g.b0 = b * uBounceK.rgb; g.d = D.xyz * 4. - 2.; return g;
}
vec3 skyE(vec3 n) { return max(vec3(0), uSkySH[0].rgb + uSkySH[1].rgb * n.y + uSkySH[2].rgb * n.z + uSkySH[3].rgb * n.x + uSkySH[4].rgb * (n.x * n.y) + uSkySH[5].rgb * (n.y * n.z) + uSkySH[6].rgb * (3. * n.z * n.z - 1.) + uSkySH[7].rgb * (n.x * n.z) + uSkySH[8].rgb * (n.x * n.x - n.y * n.y)); }
// The same for a surface at P facing N, looking up the eight nearest probes by hand: one that stands behind the surface does not count. Plain interpolation lets the sky above a roof shine through the ceiling under it,
// up to six times too bright in the chapel's porch against a traced picture.
// leaf: a leaf takes the plain table.
GI giNear(vec3 P, vec3 N, bool leaf) {      // giFetch() once, at the end: Microsoft's compiler writes a function out anew for each place that calls it
    vec3 q = (P + N * .6 - uV0a.xyz) * uV0b.xyz, e = min(q, 1. - q); float w0 = leaf ? 0. : gridOne(P) * smoothstep(0., .04, min(e.x, min(e.y, e.z * 2.))), sum = 0.; vec4 S = vec4(0), D = vec4(0); vec3 b = vec3(0);
    if (w0 > 0.) { ivec3 n = textureSize(uS0, 0); vec3 cell = 1. / (uV0b.xyz * vec3(n)), f = q * vec3(n) - .5; ivec3 i0 = ivec3(floor(f)); vec3 a = f - vec3(i0);
    for (int c = 0; c < 8; c++) {
        ivec3 o = ivec3(c & 1, c >> 1 & 1, c >> 2); vec3 t = mix(1. - a, a, vec3(o)); vec3 x = uV0a.xyz + (vec3(i0 + o) + .5) * cell; float w = t.x * t.y * t.z * max(.004, smoothstep(-.1, .3, dot(x - P, N))); if (w < .0004) continue;
        ivec3 k = clamp(i0 + o, ivec3(0), n - 1); S += w * texelFetch(uS0, k, 0); D += w * texelFetch(uD0, k, 0); b += w * texelFetch(uB0, k, 0).rgb; sum += w;
    } }
    GI g; if (sum <= 0. || w0 < 1.) g = giFetch(P + N * (leaf ? .35 : .9)); if (sum <= 0.) return g; S /= sum; D /= sum; b /= sum; if (w0 >= 1.) { g.a0 = S.x; g.a1 = S.yzw * 2. - 1.; g.b0 = b; g.d = D.xyz * 4. - 2.; return g; } g.a0 = mix(g.a0, S.x, w0); g.a1 = mix(g.a1, S.yzw * 2. - 1., w0); g.b0 = mix(g.b0, b, w0); g.d = mix(g.d, D.xyz * 4. - 2., w0); return g;
}
GI giNear(vec3 P, vec3 N) { return giNear(P, N, false); }
// mean brightness of the part of the sky that lights a surface facing n. How high that part stands follows from the probes: a wall in the open is lit from low down (an overcast sky is three times
// dimmer there than overhead), one in a narrow court from high up.
vec3 skyBand(float m) { return max(uSkyP[0].rgb + uSkyP[1].rgb * m + uSkyP[2].rgb * (m * m + .05 * pow((1. - m) * 1.736, .4)), uSkyP[2].rgb * .02); }      // sky seen at heights round m
vec3 skyLobe(vec3 n, float seen) { return uSkyP[3].rgb * max(0., (dot(n, uSkyP[4].xyz) + .4) / 1.4) * seen; }      // the bright part round the sun
float lobeSeen(GI g) { return sat(g.a0 + dot(g.a1, uSkyP[4].xyz)); }      // as far as the probes know
vec3 skyMean(GI g, vec3 n) {
    float zb = clamp(g.a1.z / max(3. * g.a0, .03), .1, 1.), up = sat(n.z), dn = sat(-n.z), mz = zb + (1. - zb) * (-.15 + .48 * up - .48 * dn), bz = clamp((mz - .424) / .243, -.25, 1.); vec2 h = n.xy * .7 + g.a1.xy; float l = length(h);
    if (uSkyP[0].w > .5) return skyBand(mz);
    vec3 b = vec3(h / max(l, 1e-3) * sqrt(max(0., 1. - bz * bz)) * min(1., l * 3.), bz); return skyE(b) / (.5 + .5 * bz);      // shorter than 1 where no side is favoured: straight down there would be no sky to divide by
}
// The side of a clear sky away from the sun is darker, the other brighter: this much for each unit that the visible sky, as a surface facing n counts it, leans to the sun
vec3 skySide(GI g, vec3 n) { vec2 h = uSkyP[4].xy / max(length(uSkyP[4].xy), 1e-3); return vec3(uSkyP[1].w, uSkyP[2].w, uSkyP[3].w) * dot(h, .667 * g.a0 * n.xy + .5 * g.a1.xy); }
vec3 skyBroad(GI g, vec3 n) { vec3 e = skyMean(g, n) * sat(g.a0 + .667 * dot(g.a1, n)); return uSkyP[4].w > 0. ? max(e + skySide(g, n), e * .15) : e; }
vec3 giE(GI g, vec3 n, float seen) {           // irradiance / pi arriving at a surface facing n; seen: how much of the sky round the sun is not hidden
    return skyBroad(g, n) + (uSkyP[0].w > .5 ? skyLobe(n, seen) : vec3(0)) + max(vec3(0), g.b0 * max(.12, 1. + .667 * dot(g.d, n)));
}
vec3 giE(GI g, vec3 n) { return giE(g, n, lobeSeen(g)); }
vec3 skyL(vec3 d, float lod) { return textureLod(uSky, skyUV(d), lod > 0. ? lod + uSkySH[3].w : 0.).rgb; }      // the sky as it is seen; lod counts from a panorama 2048 wide
vec3 skyPane(vec3 c) { return mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, clamp(uSkySH[2].w / uSkySH[0].w, .5, 1.)); }      // and as window panes give it back: a dim blue would come out far deeper than the sky above it
vec3 skyShed(vec3 c) { vec3 k = vec3(uSkySH[0].w, uSkySH[1].w, uSkySH[2].w); c *= k; return mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, clamp(k.b / k.r, 0., 1.)); }      // the same part of the sky as light on a rough surface: a blue that only the camera made does not colour the paving

// A telephone's camera holds a bright sky back while it opens up the ground under it. Only at any hour (uHour.w): the sky's own broad brightness against the light it gives, evened out by a root; the fine shapes of the clouds stay.
float skyHeld(vec3 d) { if (uHour.w < .5) return 1.; const vec3 W = vec3(.2126, .7152, .0722); float l = dot(textureLod(uSky, skyUV(d), 7. + uSkySH[3].w).rgb, W); if (d.z > .72) { float q = 0.; for (int i = 0; i < 6; i++) q += dot(textureLod(uSky, vec2((float(i) + .5) / 6., .87), 7. + uSkySH[3].w).rgb, W) / 6.; l = mix(l, q, smoothstep(.72, .95, d.z)); }      // towards the zenith the blurred panorama shrinks to thin wedges: every cloud drew a dark ray from there
    float m = dot(uSkySH[0].rgb + uSkySH[2].rgb + 2. * uSkySH[6].rgb, W); float f = uSkySH[4].w; if (f > 0.) { float k = .5 + .5 * dot(d.xy / max(length(d.xy), .4), vec2(uSkySH[5].w, uSkySH[6].w)); f *= .4 + 1.6 * k * k * k * k; } return .85 * pow(clamp(l * (1. + uSkySH[4].w) / max(m, 1e-5), .8, 60.), -.5) * (1. + f); }
