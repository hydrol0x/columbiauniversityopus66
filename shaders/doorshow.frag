in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex; uniform float uShare, uBright;      // the camera of the campus with its exposure held: one of the pictures that are laid together, colour times cover
#include "camera.glsl"
void main() { vec4 c = texelFetch(uTex, ivec2(gl_FragCoord.xy), 0); o = vec4(shown(film(c.rgb / max(c.a, 1e-3) * uBright * uGrade.rgb)) * c.a, c.a) * uShare; }
