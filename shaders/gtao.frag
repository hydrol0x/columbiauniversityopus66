in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG1, uPrev; uniform float uBounce;
// horizon-based ambient occlusion integrating the visible cosine lobe per slice (GTAO). Every arc of sky that a nearby surface takes away is given back as
// the light that surface sent out in the last frame, so that brick tints the stone beside it and corners are neither black nor glowing. r: visibility, gba: bounce
vec3 vp(vec2 uv) { float d = textureLod(uDepth, uv, 0.).r; float z = linZ(d); vec2 n = uv * 2. - 1.; return vec3((n.x + uJit.x) * z / uProj[0][0], (n.y + uJit.y) * z / uProj[1][1], -z); }
void main() {
    float d0 = textureLod(uDepth, vUV, 0.).r; if (d0 >= 1.) { o = vec4(1, 0, 0, 0); return; } vec3 P = vp(vUV); mat3 V3 = mat3(uView); vec3 N = V3 * octDec(textureLod(uG1, vUV, 0.).xy); P += N * (-P.z) * .0012; vec3 V = normalize(-P); float R = 1.7; float rpx = min(R * uProj[1][1] * .5 / -P.z, .22); if (rpx * uRes.y < 2.) { o = vec4(1, 0, 0, 0); return; }
    float r0 = ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)), r1 = fract(r0 * 7.13 + hash12(gl_FragCoord.xy) + FRAME * .618); float vis = 0.; vec3 bnc = vec3(0); const int SL = 2, ST = 6;
    for (int s = 0; s < SL; s++) {
        float ph = (float(s) + r0) * PI / float(SL); vec2 dir = vec2(cos(ph), sin(ph)); vec3 dv = vec3(dir, 0.); vec3 od = dv - dot(dv, V) * V; vec3 ax = cross(dv, V); vec3 pn = N - ax * dot(N, ax) / max(dot(ax, ax), 1e-5); float pl = length(pn); float sg = sign(dot(od, pn)); float cn = sat(dot(pn, V) / max(pl, 1e-5)); float n = sg * acos(cn), sn = sin(n);
        for (int e = 0; e < 2; e++) {
            float ch = -1.; float sd = e == 0 ? -1. : 1.; float lo = n + clamp(sd * PI - n, -PI * .5, PI * .5), al = cn + 2. * lo * sn - cos(2. * lo - n);
            for (int i = 0; i < ST; i++) {
                float t = (float(i) + r1) / float(ST); t = t * t; vec2 uv = vUV + sd * dir * vec2(uRes.y * uRes.z, 1.) * max(t * rpx, 1.3 * uRes.w * float(i + 1)); if (any(lessThan(uv, vec2(0))) || any(greaterThan(uv, vec2(1)))) break;
                vec3 Q = vp(uv), S = Q - P; float l = length(S); float w = sat(1.4 - 1.4 * l / R); float c = mix(-1., dot(S / l, V), w); if (c <= ch) continue; ch = c;
                float h = n + clamp(sd * acos(clamp(ch, -1., 1.)) - n, -PI * .5, PI * .5), a = cn + 2. * h * sn - cos(2. * h - n);
                if (uBounce > 0.) { vec4 pv = uPrevVP * vec4(worldPos(uv, textureLod(uDepth, uv, 0.).r), 1.); vec2 pu = pv.xy / pv.w * .5 + .5; float face = dot(V3 * octDec(textureLod(uG1, uv, 0.).xy), -S / l); if (all(greaterThan(pu, vec2(0))) && all(lessThan(pu, vec2(1)))) bnc += pl * .25 * max(al - a, 0.) * smoothstep(-.05, .15, face) * min(textureLod(uPrev, pu, 1.).rgb, vec3(12.)); }
                al = a;
            }
            vis += pl * .25 * al;
        }
    }
    o = vec4(clamp(vis / float(SL), .03, 1.), bnc / float(SL) * uBounce);
}
