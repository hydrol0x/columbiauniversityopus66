// The dark inside of the houses (src/cores.cpp): as dim as a room behind a gap.
flat in int vS; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    vec3 N = vS == 0 ? vec3(1., 0., 0.) : vS == 1 ? vec3(-1., 0., 0.) : vS == 2 ? vec3(0., 1., 0.) : vec3(0., -1., 0.);
    o0 = vec4(sqrt(vec3(.045, .040, .036)), .3); o1 = vec4(octEnc(N), 1., 0.); o2 = vec4(0.);
#ifdef RED
    o2 = vec4(4., 0., 4., 0.);
#endif
#ifdef MATID
    o0 = vec4(34. / 255., N * .5 + .5);
#endif
}
