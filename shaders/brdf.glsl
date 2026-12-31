// how much of a pane is cloth in daylight (facade.glsl writes it as a roughness of .02 to .06, the g-buffer keeps no less than .03): by night that rest of a quarter dyed every lit room with the lamplight of the street
float shadeShare(float rough) { float k = sat((rough - .02) / .04), n = uHour.w > .5 ? .27 * smoothstep(.001, .02, LAMPS) : 0.; return max(0., k - n) / (1. - n); }
float gSun = 0.;      // 1 while the sun is being added, 0 for the lamps
#ifndef POROUS
#define POROUS .75
#define JOINT .60
#endif
vec3 brdf(vec3 N, vec3 V, vec3 L, vec3 alb, vec3 f0, float a, float metal, bool leaf, vec3 T) {
    vec3 H = normalize(V + L); float nl = sat(dot(N, L)), nv = max(dot(N, V), 1e-3), nh = sat(dot(N, H)), vh = sat(dot(V, H)); float a2 = a * a; float d = nh * nh * (a2 - 1.) + 1.; float D = a2 / (PI * d * d); float G = .5 / (nl * sqrt(nv * nv * (1. - a2) + a2) + nv * sqrt(nl * nl * (1. - a2) + a2) + 1e-5); float lum = dot(alb, vec3(.3, .6, .1)), pale = leaf ? 1. : smoothstep(.12, .24, lum), po = gSun * mix(smoothstep(.05, .20, a), smoothstep(.09, .36, a), pale) * (1. - metal) * (leaf ? smoothstep(.02, .09, lum) : max(smoothstep(.02, .04, lum), smoothstep(.15, .25, a))) * mix(.97, POROUS, pale); vec3 F = (f0 + (1. - f0) * pow(1. - vh, 5.)) * (1. - po);      // porous stone and brick: their pores swallow most of the sun's gleam, dark paint keeps its own (path-traced paving in the July sun was a quarter darker); dark rough paving shows none at all, even against the sun (September film, 16, 36 and 46 s)
    if (alb.g < alb.r * 1.08) { float q = dot(V, L); alb *= 1. + po * (1. - pale) * q * (q < 0. ? .5 : .14); }      // its grains hide their shadows when the sun is behind the viewer and show them against it
    vec3 r = (alb * (1. - metal) / PI * (1. - F) + min(D * G, 64.) * F * (leaf ? .25 - .20 * uHour.w : 1.)) * nl; if (leaf) r += T / PI * sat(-dot(N, L) * .8 + .2); return r;
}
