#ifdef SHADOW
void main() {}
#else
in vec3 vP; in vec3 vN; in vec4 vT; in vec2 vUV; in vec4 vX; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec3 vV; flat in vec3 vL;
uniform int uPlain;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    int kind = int(vX.x + .5); vec3 N = normalize(vN);
    if (kind == 2 || kind == 3) discard;
    o0 = vec4(vec3(sqrt(.42)), vX.y); o1 = vec4(octEnc(N), .75, 0.); o2 = moved(vNow, vWas, 1.);
}
#endif
