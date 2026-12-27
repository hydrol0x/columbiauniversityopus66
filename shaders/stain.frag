// Leaks and runs drawn over the finished surfaces (src/weather.cpp, stain()): each multiplies the colour that is there. vUV: metres across from the source and below it.
// vMat: 1 a leak from an open joint or a bracket, 2 many fine drips from a line (letters, the lip of a bronze), 3 a wash of the tint, 4 a run of the tint under metal. vE: strength, seed, half width / 2, length / 4
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE; layout(location = 0) out vec4 o;
#ifdef ALLOUT
layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;      // slope and light of its own stay what they are: twice a half (render.cpp)
#endif
uniform sampler2DArray uAlb;
float drips(vec2 p, float cell, float w, float len, float dens, float seed, float px) {
    float c = p.x / cell, i = floor(c), r = 0.; for (float k = -1.; k < 1.5; k++) { vec2 h = hash22(vec2(i + k, seed)), g = hash22(vec2(i + k, seed + 41.)); if (h.x > dens) continue; float l = len * (.15 + g.x * g.x * 1.6), d = abs(p.x - (i + k + .15 + .7 * h.y) * cell - .10 * w * sin(p.y * 40. + h.y * 9.)), hw = w * (.35 + .9 * g.y) * (1. - .45 * p.y / l);
        r = max(r, clamp((hw - d) / px + .5, 0., 1.) * min(1., 2. * hw / px) * smoothstep(1., .35, p.y / l) * (.35 + .65 * g.y)); }
    return p.y < 0. ? 0. : r;
}
void main() {
    float dist = length(uCam.xyz - vP), px = max(dist / (uProj[1][1] * PIXH * .5), 1e-4), k = vE.x * smoothstep(75., 45., dist), seed = floor(vE.y * 255. + .5) * 3.7, hw = vE.z * 2., len = vE.w * 4.; if (k < .004) discard; vec2 p = vUV; vec3 m = vec3(1.), tint = vC.rgb * vC.rgb;
    vec4 a = texture(uAlb, vec3(p * .61 + vec2(seed * .137, 0.), 11.)); float mot = sqrt(a.r), end = smoothstep(1., .55, p.y / len + .5 * (mot - .5));
    if (vMat == 1) {
        float n = vnoise(vec2(p.y * 11., seed)), x = p.x - hw * (.30 * (vnoise(vec2(p.y * 2.6, seed + 5.)) - .5) + .10 * (n - .5)) * smoothstep(0., .1, p.y), w = hw * .13 * (.55 + .9 * n) * (1. - .5 * p.y / len), x2 = x - hw * (.16 + .20 * vnoise(vec2(p.y * 3.1, seed + 9.))), w2 = hw * .07 * (.4 + vnoise(vec2(p.y * 7., seed + 3.)));
        float c = clamp((w - abs(x)) / px + .5, 0., 1.) * min(1., 2. * w / px), d = clamp((w2 - abs(x2)) / px + .5, 0., 1.) * min(1., 2. * w2 / px) * smoothstep(.02, .12, p.y) * smoothstep(.35, .6, vnoise(vec2(p.y * 5., seed + 21.))), halo = exp(-abs(x + hw * .06) / (hw * .26)) * (.35 + .9 * mot);
        m = mix(vec3(1.), tint, .62 * halo * end); m *= mix(vec3(1.), vec3(.20, .20, .185), (max(c * (.55 + .5 * mot), .75 * d)) * end); m = mix(vec3(1.), m, k * smoothstep(hw, hw * .7, abs(p.x)));
    } else if (vMat == 2) {
        float g = smoothstep(.30, .62, vnoise(vec2(p.x * 9., seed))), r = max(drips(p, .019, .0036, len * .45, .75, seed, px), drips(p, .047, .0060, len, .5, seed + 13., px)), haze = exp(-p.y / (len * .4)) * smoothstep(0., .01, p.y) * (.25 + .7 * sqrt(a.g) + .3 * (mot - .5)) * .55; m = mix(vec3(1.), tint, sat(max(r * (.35 + .65 * g), haze * g)) * k) ; m = mix(vec3(1.), m, smoothstep(hw, hw - .03, abs(p.x)));
    } else if (vMat == 3) {
        float r = sqrt(a.g), f = smoothstep(.22, .80, mot * .75 + r * .55 - .25 * p.y / len) * smoothstep(hw, hw * .6, abs(p.x) + hw * .5 * (vnoise(vec2(p.y * 9., seed)) - .5)); m = mix(vec3(1.), tint, f * k * end);
    } else { float x = p.x - hw * .2 * (vnoise(vec2(p.y * 2., seed)) - .5), f = exp(-x * x / (hw * hw * .16)) * (.55 + .8 * sqrt(a.g) + .3 * (mot - .5)); m = mix(vec3(1.), tint, sat(f * end) * k); }
    o = vec4(.5 * sqrt(clamp(m, 0., 4.)), 1.);
#ifdef ALLOUT
    o1 = o2 = vec4(.5);
#endif
}
