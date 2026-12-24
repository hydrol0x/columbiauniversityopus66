// Clear water a hand and a half deep over wet granite, into the G-buffer. The light pass lights the stone that is seen through it and lays the reflection over that (src/fountains.cpp makes the waves).
in vec3 vW; in vec4 vNow, vWas; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform sampler2D uWave; uniform vec4 uFoot, uPool; uniform vec2 uCell;      // foot, 0 basin 1 bowl; radius of what stands in the middle, of the water, its height, mean square of the slopes; cells per metre / size, size of a cell
float bedZ(float r) {      // the stone under the water (area_fountain.cpp)
    if (uFoot.w > .5) return r < .65 ? 1.962 : r < .85 ? mix(1.964, 1.977, (r - .65) / .20) : r < 1. ? mix(1.977, 1.995, (r - .85) / .15) : r < 1.12 ? mix(1.995, 2.018, (r - 1.) / .12) : r < 1.27 ? mix(2.018, 2.057, (r - 1.12) / .15) : mix(2.057, 2.0675, (r - 1.27) / .05);
    return r < 1.57 ? .112 : r < 1.65 ? mix(.118, .134, (r - 1.57) / .08) : r < 1.74 ? mix(.134, .168, (r - 1.65) / .09) : r < 1.82 ? mix(.168, .216, (r - 1.74) / .08) : mix(.216, .2665, (r - 1.82) / .065);
}
vec3 waveAt(vec2 p, float lod) { vec3 c = textureLod(uWave, p * uCell.x + .5, lod).xyz; return (c * 1023. - 512.) / vec3(716., 716., 11.37); }
vec2 ringsOf(vec2 p, float cell, float rate, float px) { vec2 g = vec2(0.), c0 = floor(p / cell); for (int k = 0; k < 9; k++) { vec2 c = c0 + vec2(k % 3 - 1, k / 3 - 1); float t = TIME * rate + hash12(c * 1.7) * 7.; vec2 o = (c + .2 + .6 * hash22(c + 13. * floor(t))) * cell, d = p - o; t = fract(t); float r = length(d), w = r - t * cell * 1.2; g += d / max(r, 1e-3) * cos(w * 370.) * exp(-w * w * 9000.) * (1. - t) * smoothstep(.010, .003, px); } return g; }
void main() {
    vec2 p = vW.xy - uFoot.xy; float r = length(p); bool bowl = uFoot.w > .5; if (r > uPool.y || r < uPool.x) discard; vec3 I = vW - uCam.xyz; float dist = length(I); I /= dist;
    float px = dist / (uProj[1][1] * PIXH * .5), foot = px / max(sqrt(abs(I.z)), .25), lod = clamp(log2(foot / uCell.y), 0., 3.); float lift = bowl ? 2.1 : 1.7; vec3 w = waveAt(p, lod); w *= lift; vec2 g = w.xy;      // the grid keeps the waves lower than the films show them: the whole basin glitters against the sun there
    // ripples too short for the grid ride on the waves; and the drops of a rain
    float fine = smoothstep(.016, .005, foot), rip = bowl ? .34 : .46; { vec2 a = p * 47. + w.xy * 4. + vec2(TIME * 3.1, -TIME * 2.3), b = p * 83. - w.yx * 4. + vec2(-TIME * 4.3, TIME * 3.7); const vec2 e = vec2(.35, 0.); if (fine > 0.) g += fine * rip * (.62 * vec2(vnoise(a + e) - vnoise(a - e), vnoise(a + e.yx) - vnoise(a - e.yx)) + .50 * vec2(vnoise(b + e) - vnoise(b - e), vnoise(b + e.yx) - vnoise(b - e.yx))); }
    if (RAIN > 0.) g += .30 * min(1., RAIN * .3) * (ringsOf(p, .13, 2.6, foot) + ringsOf(p + 5.3, .09, 3.4, foot));
    float rim = uPool.y - r; if (bowl) g *= smoothstep(-.02, .10, rim); g += p / max(r, .01) * (bowl ? -.40 * exp(-rim / .014) : 1.1 * exp(-rim / .0035) * smoothstep(.010, .002, foot)); { float h = r - uPool.x; if (h < .03) g -= p / max(r, .01) * 1.1 * exp(-h / .0035) * smoothstep(.010, .002, foot); }      // it climbs a few millimetres up the stone, and in the bowl it swells over the edge
    vec3 N = normalize(vec3(-g, 1.)); if (dot(N, -I) < .03) N = normalize(N - I * (.03 - dot(N, -I)));
    // the ray goes on, bent, to the stone below or to what stands in the middle
    vec3 T = refract(I, N, .75); vec2 s = T.xy / max(-T.z, .2); float zf = bedZ(r); vec2 b = p + s * (uPool.z - zf); zf = bedZ(length(b)); b = p + s * (uPool.z - zf); zf = bedZ(length(b)); b = p + s * (uPool.z - zf); float br = length(b), depth = uPool.z - zf, way = length(vec3(b - p, depth));
    float t = -dot(p, b - p) / max(dot(b - p, b - p), 1e-6); bool post = t > 0. && t < 1. && length(mix(p, b, t)) < uPool.x;      // the ray meets the pedestal under water
    float m = vnoise(b * 5.3 + 3.) * .5 + vnoise(b * 17.) * .3 + vnoise(b * 61.) * .2; vec3 bed = bowl ? mix(vec3(.215, .160, .118), vec3(.165, .098, .068), smoothstep(.6, 1.2, br + .3 * m)) : vec3(.135, .098, .070);
    bed *= .62 + .76 * m; if (!bowl) { bed *= mix(vec3(.60, .60, .62), vec3(1.), smoothstep(.55, 1.45, br + .35 * m)); bed = mix(bed, vec3(.050, .052, .026), .55 * smoothstep(.42, .78, vnoise(b * 2.7 + 9.) * .7 + .3 * m)); bed = mix(bed, vec3(.125, .076, .050), smoothstep(1.62, 1.80, br)); bed *= 1. - .40 * (1. - smoothstep(.006, .006 + max(.006, foot), abs(br - 1.57))); }
    if (!bowl) {      // a few coins, and in the fall some leaves
        vec2 c = floor(b / .17), o = b / .17 - c - .25 - .5 * hash22(c + 3.); float h = hash12(c + 8.); if (h < .10 && br < 1.75) bed = mix(bed, hash12(c + 21.) < .6 ? vec3(.33, .15, .07) : vec3(.42, .41, .39), smoothstep(.062, .050, length(o)) * smoothstep(.02, .004, foot));
        if (uYear.z > .02) { c = floor(b / .31 + 7.); o = (b / .31 + 7. - c - .3 - .4 * hash22(c + 5.)); float an = hash12(c + 2.) * 6.3; o = vec2(o.x * cos(an) + o.y * sin(an), o.y * cos(an) - o.x * sin(an)); float lf = length(o * vec2(1., 1.9)) - .13 - .02 * sin(atan(o.y, o.x) * 7.); bed = mix(bed, mix(vec3(.33, .22, .05), vec3(.16, .08, .035), hash12(c + 4.)), step(hash12(c + 31.), .22) * smoothstep(.02, 0., lf)); }
    }
    if (post) bed = bowl ? vec3(.16, .055, .035) : vec3(.105, .070, .048);
    // the waves gather the sun's light on the stone into a net of bright lines
    if (uSunCol.w > 0.) { vec2 sd = uSunDir.xy / max(uSunDir.z, .15); sd *= .75 / sqrt(1. + .44 * dot(sd, sd)); vec3 q = waveAt(b + sd * depth, max(0., log2(foot / uCell.y))) * lift; float k = 1. + .17 * depth * q.z; bed *= mix(1., clamp(1. / max(k, .22), .72, 2.1), SUNNY); }
    vec3 alb = bed * exp(-way * vec3(.60, .25, .40)) * (1. - .02 - .98 * pow(1. - max(dot(N, -I), 0.), 5.)); alb = mix(alb, vec3(.20, .22, .20), .05 * (1. - exp(-way * 3.)));      // a little milk of lime
    float still = uPool.w * lift * lift, lost = still * (1. - exp2(-1.4 * lod)) + rip * rip * .045 * (1. - fine * fine), turn = 5. * foot * sqrt(still * 8.), rough = sqrt(sqrt(.0000065 + min(lost, .012)));      // what is smaller than a pixel makes it duller, and the sun is spread over all the slopes within one
    o0 = vec4(sqrt(sat3(alb)), 1.); o1 = vec4(octEnc(N), clamp(rough, .05, .113), 0.); o2 = moved(vNow, vWas, 1.); o2.a -= 2.; o2.b = min(sqrt(2. * lost + turn * turn), .45);      // below -2.5: water, which taa.frag forgets quickly and which gives back 2 %; b: how far the sun is spread (light.frag)
}
