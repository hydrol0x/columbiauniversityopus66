#if KIND == 2
in vec2 vUV; flat in int vMat; in float vCa; uniform sampler2DArray uLeaf;
void main() { bool tw = vMat == 8 || vMat == 9; float a = tw ? texture(uLeaf, vec3(vUV, float(vMat)), 2.).a * (vMat == 8 ? .151 : .138) /* twig.glsl */ : texture(uLeaf, vec3(vUV, float(vMat))).a; bool crown = vMat < 3 || vMat == 10 || (vMat > 26 && vMat < 33); if (a * (tw ? vCa : 1.) < (tw ? ign(gl_FragCoord.xy) : crown ? mix(.42, ign(gl_FragCoord.xy), .6) : .4)) discard; if (crown && vCa < .995 && ign(gl_FragCoord.yx + 9.) > vCa) discard; }
#else
void main() {}
#endif
