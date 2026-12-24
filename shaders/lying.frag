in vec3 vN; in float vT; in vec3 vW; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() { if (vT < .012 + .030 * vnoise(vW.xy * 13.) + .015 * vnoise(vW.xy * 47.)) discard; o0 = vec4(sqrt(vec3(.82, .84, .87)), 1.); o1 = vec4(octEnc(normalize(vN)), .80, 0.); o2 = vec4(0., 0., 0., 1.); }
