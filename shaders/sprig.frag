in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE; in vec3 vL; flat in vec4 vI; flat in vec4 vIC;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform sampler2DArray uLeaf;
#include "leaf.glsl"
// Leaves near the eye, one by one (src/sprigs.cpp). vI.rgb: the leaf's own tone, vE: its number, light it gets, 0 for the wood
void main() {
    vec2 du = dFdx(vUV), dv = dFdy(vUV); vec3 dx = dFdx(vP), dy = dFdy(vP); vec4 t = texture(uLeaf, vec3(vUV, 39.)); bool wood = vE.w < .75; if (!wood && t.a < .5) discard;
    vec4 q = textureGrad(uLeaf, vec3(vUV, 40.), du, dv); vec3 V = normalize(uCam.xyz - vP), N = normalize(vN), Ng = cross(dx, dy); float f = dot(Ng, V) < 0. ? -1. : 1.; Ng *= f; bool under = !gl_FrontFacing; vec3 tint = pow(vC.rgb, vec3(2.2)) * vec3(2.22, 1.93, 2.7), pic = t.rgb * t.rgb * 2.;
    if (wood) { if (dot(N, V) < 0.) N = -N; vec3 a = vI.rgb * (vE.w > .3 ? tint * .9 * vec3(dot(pic, vec3(.33))) * vec3(.92, 1.10, .80) : vec3(1.5) * pic);      /* leaf stalks are green with a little brown, twigs bark */ o0 = vec4(sqrt(sat3(a)), vE.z); o1 = vec4(octEnc(N), .8, 2. / 3.); o2 = vec4(0., 0., 0., 2.);
#ifdef MATID
        o0 = vec4(float(LEAFM + 1) / 255., N * .5 + .5);
#endif
        return; }
    if (dot(N, Ng) < 0.) N = -N; vec3 p2 = cross(dy, Ng), p1 = cross(Ng, dx), tx = (p2 * du.x + p1 * dv.x) * f, ty = -(p2 * du.y + p1 * dv.y) * f; float k = inversesqrt(max(max(dot(tx, tx), dot(ty, ty)), 1e-20)); vec2 n = (q.xy * 2. - 1.) * (under ? -1. : 1.); N = normalize(normalize(N) + (tx * n.x + ty * n.y) * k * 1.4); float nv = dot(N, V); if (nv < .08) N = normalize(N + V * (.08 - nv));
    float own = vE.x, hu = fract(own * 7.31 + .17), l = pow(dot(pow(vI.rgb, vec3(.4545)), vec3(.35, .5, .15)), 2.2) * 14. * dot(pic, vec3(.33)); vec3 alb = vI.rgb * pic * tint; if (vIC.w != 0.) alb = leafYear(alb, t.rgb, l, own, hu, vIC, vL, 1.);
    alb *= leafOwn(own, fract(own * 13.7), vIC.w, 0.) * mix(.62, 1.06, smoothstep(.10, .85, vE.z)); float rib = (1. - smoothstep(.42, .70, q.a)) * smoothstep(.68, .76, t.g), away = length(uCam.xyz - vP), thin = max(q.a * 1.25, mix(.42, .85, smoothstep(1.5, 5., away))); vec3 tr = through(alb, thin * glow(away)); alb *= mix(vec3(1.), vec3(1.30, 1.24, 1.18), rib);      /* the ribs are paler than the blade, from either side; brown tips are not ribs. Against the sun they are dark lines: they let little through */ if (under) alb = mix(alb, vec3(dot(alb, vec3(.3, .6, .1))) * vec3(1., 1.05, .80), .35) * 1.25;      // the lower face is paler and dull
    o0 = vec4(sqrt(sat3(alb)), vE.z); o1 = vec4(octEnc(N), clamp(q.z * mix(.85, 1.25, fract(own * 5.3)) + (under ? .25 : 0.), .2, 1.), 2. / 3.); o2 = vec4(tr, 2.);
#ifdef MATID
    o0 = vec4(float(LEAFM + 1) / 255., N * .5 + .5);
#endif
}
