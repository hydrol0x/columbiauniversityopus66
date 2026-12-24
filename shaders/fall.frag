in vec2 vQ; flat in vec4 vC; flat in float vZ; layout(location = 0) out vec4 o; uniform sampler2D uDepth; uniform int uKind; uniform vec2 uOutSize;
void main() {
    float a = uKind == 0 ? (1. - vQ.x * vQ.x) * smoothstep(1., .5, abs(vQ.y)) : uKind == 1 ? smoothstep(1., .35, dot(vQ, vQ)) : (1. - vQ.x * vQ.x) * smoothstep(1., -.6, vQ.y) * (.55 + .45 * abs(vQ.x)); a *= vC.a; if (a < .002) discard;
    float d = textureLod(uDepth, gl_FragCoord.xy / uOutSize, 0.).r; if (d < 1.) a *= smoothstep(-.02, .10, linZ(d) - vZ); o = vec4(vC.rgb * a, a);
}
