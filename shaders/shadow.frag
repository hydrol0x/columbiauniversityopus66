#if KIND == 2
in vec2 vUV; flat in int vMat; in float vCa; uniform sampler2DArray uLeaf;
// Bare twigs (twig.glsl) are thinner than a texel. The half of the shoots that carries the others (green: rank) throws the shade of all: whole, and as much wider as the rest would add.
// Before, a twenty-fifth of all texels was filled, in rows or strewn, and stood as dark dots on a wall near the tree (the pedestal of the statue before Journalism); now there are faint lines, as twigs throw them.
float shoots(vec3 u) { vec4 t = textureLod(uLeaf, u, 0.); return t.g > .5 ? -1. : mix(4., 1.2, t.g * 2.) * vCa - (1. - (u.z < 8.5 ? t.a : t.b)) * 24.; }
void main() { bool tw = vMat == 8 || vMat == 9; if (tw) { if (shoots(vec3(vUV, float(vMat))) < 0.) discard; return; } float a = texture(uLeaf, vec3(vUV, float(vMat))).a; bool crown = vMat < 3 || vMat == 10 || (vMat > 26 && vMat < 33); if (a < (crown ? mix(.42, ign(gl_FragCoord.xy), .6) : .4)) discard; if (crown && vCa < .995 && ign(gl_FragCoord.yx + 9.) > vCa) discard; }
#else
void main() {}
#endif
