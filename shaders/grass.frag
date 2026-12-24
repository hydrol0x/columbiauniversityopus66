in vec3 vN; in vec3 vCol; in vec4 vM; in vec2 vS;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    float x = abs(vS.x), rib = 1. - vS.y * (.20 * exp(-x * x * 40.) - .10 * exp(-(x - .55) * (x - .55) * 30.));      // the fold along the middle and the paler ribs beside it
    vec3 a = vCol * rib; o0 = vec4(sqrt(sat3(a)), vM.x); o1 = vec4(octEnc(normalize(vN)), clamp(vM.z, .03, 1.), 2. / 3.); o2 = vec4(a * vec3(.48, .72, .12) * (1. - .55 * exp(-x * x * 60.)), vM.y);      // what passes through a blade, less at its rib
#ifdef MATID
    o0 = vec4(float(LAWN + 1) / 255., normalize(vN) * .5 + .5);
#endif
}
