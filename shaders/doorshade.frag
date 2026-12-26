in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uG1;      // at the door: how much of the sky things in the picture itself hide within some centimetres; another handful of looks in every one of the pictures that are laid together
void main() {
    float d = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (d >= 1.) { o = vec4(1., 0., 0., 0.); return; } vec3 P = worldPos(vUV, d), N = octDec(texelFetch(uG1, ivec2(gl_FragCoord.xy), 0).xy); float rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)), s = 0., z = linZ(d);
    for (int i = 0; i < 8; i++) { float a = float(i) * 2.39996 + rnd * 6.2832, r = .075 * (float(i) + fract(rnd * 7.)) / 8. + .002; vec2 q = vUV + vec2(cos(a) * uProj[0][0], sin(a) * uProj[1][1]) * r * .5 / z; float e = textureLod(uDepth, q, 0.).r; vec3 D = worldPos(q, e) - P; float l = length(D); s += max(0., dot(D, N) / (l + 1e-4) - .12) * smoothstep(.13, .03, l) * step(e, .99999); }
    o = vec4(pow(clamp(1. - s * .22, 0., 1.), 1.2), 0., 0., 0.);
}
