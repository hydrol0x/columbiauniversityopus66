in vec2 vQ; flat in vec4 vC; flat in float vZ; flat in vec3 vR; layout(location = 0) out vec4 o; uniform sampler2D uDepth; uniform int uKind; uniform vec2 uOutSize;
void main() {
    float a = uKind == 0 ? (1. - vQ.x * vQ.x) * smoothstep(1., .80, abs(vQ.y)) * (1. - vR.z * (.5 + .5 * sin(vQ.y * vR.y * 3.14 + vR.x)))      /* a falling drop trembles, and its streak has beads of light in it */ : uKind == 1 ? smoothstep(1., .35, dot(vQ, vQ)) : (1. - vQ.x * vQ.x) * smoothstep(1., -.6, vQ.y) * (.55 + .45 * abs(vQ.x)); a *= vC.a; if (a < .002) discard;
    float d = textureLod(uDepth, gl_FragCoord.xy / uOutSize, 0.).r; if (d < 1.) a *= smoothstep(-.02, .10, linZ(d) - vZ); o = vec4(vC.rgb * a, a);
}
