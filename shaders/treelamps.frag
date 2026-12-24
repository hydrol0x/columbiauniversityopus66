flat in vec4 vC; flat in vec3 vAt; layout(location = 0) out vec4 o;
#ifdef POOL
uniform sampler2D uDepth, uG0, uG1; const float REACH = .085;
void main() {
    ivec2 c = ivec2(gl_FragCoord.xy); vec3 D = vAt - worldPos(gl_FragCoord.xy * uRes.zw, texelFetch(uDepth, c, 0).r); float q = dot(D, D), w = 1. - q / (REACH * REACH); if (w <= 0.) discard;
    vec4 g = texelFetch(uG0, c, 0); o = vec4(vC.rgb * g.rgb * g.rgb * (sat(dot(octDec(texelFetch(uG1, c, 0).xy), D) / sqrt(q + 1e-6) * .85 + .15) * w * w / (3.1416 * (q + .0004)) * mix(1., g.a, .5)), 0.);
}
#else
void main() { float q = length(gl_PointCoord - .5) * (2. * vC.w + 1.) / vC.w; q = max(0., 1. - q * q); if (q <= 0.) discard; o = vec4(vC.rgb * (q * q), 0.); }
#endif
