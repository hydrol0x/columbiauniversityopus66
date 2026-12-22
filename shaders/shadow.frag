in vec2 vUV; flat in int vMat; in vec4 vC; in float vSeed; uniform sampler2DArray uLeaf; uniform int uKind;
void main() { if (uKind == 2) { float a = texture(uLeaf, vec3(vUV, float(vMat))).a; bool tw = vMat == 8 || vMat == 9; if (a * (tw ? vC.a : 1.) < (tw ? ign(gl_FragCoord.xy) : vMat < 3 || vMat == 10 ? mix(.42, ign(gl_FragCoord.xy), .6) : .4)) discard; } }
