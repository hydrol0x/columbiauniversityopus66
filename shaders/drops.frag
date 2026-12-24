// Light through a drop: the world stands in it upside down, bright sky below and dark ground above, with a rim that mirrors and one burning point where it gathers the sun. Too small for that it is one mean tone.
in vec2 vQ; flat in vec4 vSeg; flat in vec4 vForm; flat in vec3 vSky, vLow, vSun; flat in vec4 vGlint; in float vZ; layout(location = 0) out vec4 o; uniform sampler2D uDepth; uniform vec2 uSize;
void main() {
    float R = max(vForm.x, .5), l = vSeg.z; vec2 q = vQ; bool bub = vForm.z > 1.5 && vForm.z < 2.5; if (bub) q.y /= vForm.w; float t = clamp(dot(q, vSeg.xy), -l, l); vec2 d = q - vSeg.xy * t; float a = sat(R + .5 - length(d)); if (a <= 0.) discard;
    float dn = texelFetch(uDepth, ivec2(gl_FragCoord.xy / uSize * vec2(textureSize(uDepth, 0))), 0).r; if (vZ > linZ(dn) + (bub ? .03 : .004)) discard;
    float thin = vForm.x / R; a *= vForm.y * thin * (vForm.x + l) / (R + l); vec2 n = d / R; float big = smoothstep(1.2, 3., vForm.x), rr = dot(n, n); vec3 c = mix(vSky, vLow, .42) * .92 + vSun;
    if (bub) {      // a thin skin: hardly there in the middle, bright round the rim and in two small points
        float rim = smoothstep(.45, .95, sqrt(rr)); vec2 g = n - vec2(-.35, .45), g2 = n - vec2(.40, -.45); c = vSky * (.30 + .75 * rim) + vSun * .8 + vSky * 1.6 * big * (exp(-dot(g, g) * 28.) + .5 * exp(-dot(g2, g2) * 28.)); a *= mix(.55, mix(.16, .80, rim), big); o = vec4(c * a, a); return; }
    if (big > 0.) {
        vec3 f = mix(vSky, vLow * .8, smoothstep(-.35, .55, n.y)); float edge = smoothstep(.62, 1., rr); f = mix(f, vLow * .35, .65 * edge * smoothstep(.5, -.4, n.y)); f += vSky * .55 * edge * smoothstep(-.1, .8, n.y);
        vec2 g = n - vGlint.xy, g2 = n + vGlint.xy * .9; float k = 7.; f += vSun * (.35 + k * exp(-dot(g, g) * 22.) + .5 * k * exp(-dot(g2, g2) * 30.)); c = mix(c, f, big); a *= mix(1., .55 + .45 * edge + .45 * exp(-dot(g, g) * 14.), big); a = min(a, 1.); }
    o = vec4(min(c, vec3(4000.)) * a, a);
}
