in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uBloom, uLum; uniform vec4 uGrade; uniform vec4 uPost;   // exposure bias, bloom, vignette, saturation
vec3 agx(vec3 v) {
    const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104); v = M * v; v = clamp((log2(max(v, vec3(1e-10))) + 12.47393) / (4.026069 + 12.47393), 0., 1.);
    vec3 x2 = v * v, x4 = x2 * x2; v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + .4298 * x2 + .1191 * v - .00232; float l = dot(v, vec3(.2126, .7152, .0722)); v = pow(max(v, vec3(0)), vec3(1.30)) * 1.03; v = l + (v - l) * uPost.w;
    const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); return I * v;
}
void main() {
    vec2 px = 1. / vec2(textureSize(uTex, 0)); vec3 c = texture(uTex, vUV).rgb; vec3 n = texture(uTex, vUV + vec2(0, px.y)).rgb, s = texture(uTex, vUV - vec2(0, px.y)).rgb, e = texture(uTex, vUV + vec2(px.x, 0)).rgb, w = texture(uTex, vUV - vec2(px.x, 0)).rgb; float ev = exp2(-texelFetch(uLum, ivec2(0), 0).r + uPost.x) * .27;
    vec3 k = vec3(1. / 1.); vec3 lc = c * ev / (1. + c * ev), ln = n * ev / (1. + n * ev), ls = s * ev / (1. + s * ev), le = e * ev / (1. + e * ev), lw = w * ev / (1. + w * ev); vec3 mn = min(lc, min(min(ln, ls), min(le, lw))), mx = max(lc, max(max(ln, ls), max(le, lw))); vec3 amt = sqrt(sat3(min(mn, 1. - mx) / max(mx, 1e-3))) * -.12; vec3 sh = sat3((lc + (ln + ls + le + lw) * amt) / (1. + 4. * amt)); c = sh / max(1. - sh, 1e-3);
    c += texture(uBloom, vUV).rgb * ev * uPost.y; vec2 q = vUV - .5; q.x *= uRes.x / uRes.y * .8; c *= 1. - uPost.z * dot(q, q); c *= uGrade.rgb; c = agx(c); { float l = max(c.r, max(c.g, c.b)); float k = 1. + uGrade.a * smoothstep(.56, .88, l) * (1. - l) / max(l, .1); c = mix(c * k, vec3(l * k), .35 * uGrade.a * smoothstep(.60, .95, l)); } float gr = hash12(gl_FragCoord.xy + mod(FRAME, 61.) * 7.); c += (gr - .5) * .012; o = vec4(pow(sat3(c), vec3(1.)), 1.);
}
