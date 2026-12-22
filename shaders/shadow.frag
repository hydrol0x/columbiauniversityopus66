in vec2 vUV; flat in int vMat; in vec4 vC; in float vSeed; uniform sampler2DArray uLeaf; uniform int uKind;
void main() { if (uKind == 2) { float a = texture(uLeaf, vec3(vUV, floor(vC.r * 0. + .5) + float(vMat >= 128 ? vMat - 128 : 0))).a; if (a < .4) discard; } }
