in vec2 vUV; flat in int vMat; in vec4 vC; in float vSeed; uniform sampler2DArray uLeaf; uniform int uKind;
void main() { if (uKind == 2) { float a = texture(uLeaf, vec3(vUV, float(vMat))).a; if (a * (vMat >= 8 ? vC.a : 1.) < (vMat >= 8 ? ign(gl_FragCoord.xy) : .4)) discard; } }
