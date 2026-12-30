// The dark under a car, multiplied onto the finished ground (Renderer::carShade): deep between the wheels, gone 40 cm outside the outline, a little round each tyre. It used to be thinned out by chance, pixel by pixel; where bright
// ground lay beneath, the smoothing of pictures (taa.frag holds bright light back) made a grid of black dots of it
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE; in vec3 vL; flat in vec4 vI; flat in vec4 vIC; in vec3 vLN; flat in vec2 vYaw; in vec4 vNow, vWas; layout(location = 0) out vec4 o;
#ifdef ALLOUT
layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;      // as in stain.frag: twice a half
#endif
uniform int uCar;
#include "axles.glsl"
#include "car_kinds.glsl"
void main() {
    int k = uCar; vec3 p = vL, F = CF[k]; bool pair = k == 16 || k == 18, parked = (int(vI.w + .5) & 16) != 0;      // pair: two axles behind, twin tyres
    vec2 q = abs(p.xy - vec2(0., (F.x + F.y) * .5)) - vec2(F.z, (F.y - F.x) * .5); float sd = length(max(q, 0.)) + min(max(q.x, q.y), 0.);
    vec2 w = vec2(abs(abs(p.x) - CX[k] - (pair ? .1 : 0.)), pair && p.y > 0. ? max(0., abs(p.y - CD[k].y) - .65) : min(abs(p.y - CD[k].x), abs(p.y - CD[k].y))) - vec2(.12, .13); float ty = length(max(w, 0.));
    float dk = max(.97 * (1. - (parked ? smoothstep(-.06, .55, sd) : smoothstep(-.26, .42, sd))), .97 * exp(-ty * ty * 38.)); o = vec4(vec3(.5 * sqrt(1. - dk)), 1.);      // the picture keeps the root of a colour
#ifdef ALLOUT
    o1 = o2 = vec4(.5);
#endif
}
