in vec2 vQ; flat in vec4 vC; flat in vec2 vD; layout(location = 0) out vec4 o; uniform sampler2D uDepth; uniform int uKind; uniform vec2 uOutSize;
void main() {
    float d = textureLod(uDepth, gl_FragCoord.xy / uOutSize, 0.).r, z = d < 1. ? linZ(d) : 1e5; if (uKind == 1) { if (z < vD.x * .7) discard; o = vec4(vC.rgb * smoothstep(1., .2, abs(vQ.y)), 0.); return; }
    float b = length(vQ), c = max(b, .22); if (b > vC.w) discard; float front = atan((z - vD.y) / c) / 3.1416 + .5; o = vec4(vC.rgb * (1. / c - 1. / vC.w) * front * smoothstep(vC.w, vC.w * .5, b), 0.);
}
