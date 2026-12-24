in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uCur, uHist, uDepth, uG2; uniform float uAccum; uniform vec2 uSwing;
vec3 yc(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), dot(c, vec3(.5, 0, -.5)), dot(c, vec3(-.25, .5, -.25))); } vec3 rg(vec3 c) { return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
vec3 tm(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b))); } vec3 itm(vec3 c) { return c / max(1e-4, 1. - max(c.r, max(c.g, c.b))); }
vec4 catmull(sampler2D t, vec2 uv) { vec2 sz = vec2(textureSize(t, 0)), p = uv * sz, c = floor(p - .5) + .5, f = p - c; float C = uSwing.y; vec2 w0 = -C * f * (1. - f) * (1. - f), w3 = -C * f * f * (1. - f), w1 = 1. + f * f * (C - 3. + (2. - C) * f), w2 = 1. - w0 - w1 - w3, w12 = w1 + w2; vec2 t0 = (c - 1.) / sz, t3 = (c + 2.) / sz, t12 = (c + w2 / w12) / sz; vec4 r = texture(t, vec2(t12.x, t0.y)) * w12.x * w0.y + texture(t, vec2(t0.x, t12.y)) * w0.x * w12.y + texture(t, t12) * w12.x * w12.y + texture(t, vec2(t3.x, t12.y)) * w3.x * w12.y + texture(t, vec2(t12.x, t3.y)) * w12.x * w3.y; float w = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y; return max(r / w, vec4(0)); }
// Detail finer than a pixel (gratings, louvres, chains, far window bars) is hit by one frame and missed by the next. The box of the nine pixels round a point then throws away what the frames before found there, and it glitters
// or crawls in bands. Such a point gives itself away: what is drawn there lies above the kept picture, then below it, and above again, while a real change stays on one side. s: how surely it does so (0 to 1), its sign the side of
// the last frame; kept in the fourth channel. Where the picture runs past quickly (more than two pixels in a frame of a thousand rows) it counts for less and less: nobody sees a glitter there, but one would see a trail. The surer it is, the less the box may take away and the longer the old frames count. Things that move by themselves have no part in it, so they leave no trail.
float swings(float s, float d, float y) { if (abs(d) < .010 + .04 * y) return s * .95; float f = abs(s); f = d * s < 0. ? f + .22 * (1. - f) : f * .86; return d < 0. ? -max(f, .07) : max(f, .07); }
// The weight of what has come together in a pixel (0 to 21; both ways below write it, so that one can take over from the other when the number of drawn pixels changes) and what swings() keeps (sixteen steps) share the fourth channel: the half float holds just that much; what does not fit in is rounded up or down by chance
float laidIn(float W, float s) { float r = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)), n = min(7., floor(abs(s) * 7. + r)); return n + (s < 0. ? 8. : 0.) + min(floor(clamp(W, 0., 21.) / 21. * 127. + fract(r * 57.)), 126.) / 128.; }
void takenOut(float a, out float W, out float s) { if (a < 0.) { W = min(-a, 21.); s = 0.; return; } float n = floor(a); W = (a - n) * 128. / 127. * 21.; s = (n > 7.5 ? 8. - n : n) / 7.; }
// Beside a post or a leaf that slides over what lies behind it, the kept picture holds the post itself and what swings() kept is the restlessness of its rim: there it would draw a trail of specks. 1: nothing nearer within a few pixels moves otherwise than this point does
const vec2 BESIDE[4] = vec2[](vec2(5., 1.), vec2(-1., 5.), vec2(-5., -1.), vec2(1., -5.));
float bare(vec2 duv, float dm, vec2 vel, vec2 full) {
    float n = dm; vec2 u = duv; for (int k = 0; k < 4; k++) { vec2 t = clamp(vUV + BESIDE[k] * uRes.zw, vec2(0.), vec2(1.)); float d = textureLod(uDepth, t, 0.).r; if (d < n) { n = d; u = t; } } if (n >= dm) return 1.;
    vec4 g = texelFetch(uG2, min(ivec2(u * uRes.xy), ivec2(uRes.xy) - 1), 0); vec2 v = g.xy; if (g.a >= 0.) { vec4 wp = vec4(worldPos(u, n), 1.), q = uPrevVP * wp, q0 = uCurVP * wp; v = q0.xy / q0.w - q.xy / q.w; } return sat(1.5 - 2. * length((v - vel) * full));
}
#ifdef UP
// Fewer pixels are drawn than shown. Every frame's pixels lie elsewhere (uJit); each shown pixel gathers those that fall near its middle and adds them to what the frames before left there, by their weight.
// a: the weight that has come together. A pixel that was just uncovered has none and starts with what is drawn there; one at rest ends as sharp as if all pixels had been drawn.
uniform vec4 uOut, uKeep; uniform vec2 uWide;
void gather() {
    vec2 px = uRes.zw, at = (vUV - uJit.xy * .5) * uRes.xy, c0 = floor(at), r = uOut.xy * px; vec3 m1 = vec3(0), m2 = vec3(0), c = vec3(0), cm = vec3(0); float dm = 1., w = 0., wm = 0.; vec2 duv = vUV; ivec2 hi_ = ivec2(uRes.xy) - 1;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        vec2 t = c0 + vec2(x, y) + .5; ivec2 i = clamp(ivec2(t), ivec2(0), hi_); vec3 s = yc(tm(texelFetch(uCur, i, 0).rgb)); vec2 e = (t - at) * r; vec2 k = exp(-uWide * dot(e, e)); c += s * k.x; w += k.x; cm += s * k.y; wm += k.y; m1 += s; m2 += s * s;
        float d = texelFetch(uDepth, i, 0).r; if (d < dm) { dm = d; duv = t * px; } }
    c /= max(w, 1e-4); w = clamp(w, .02, 1.); cm /= max(wm, 1e-4); wm = clamp(wm, .02, 1.); m1 /= 9.; m2 /= 9.;
    if (uAccum >= 0.) { vec4 h = texelFetch(uHist, ivec2(gl_FragCoord.xy), 0); h.a = abs(h.a); /* below zero: the weight alone */ if (uAccum < .5) h = vec4(0); vec3 k = mix(yc(tm(h.rgb)), c, w / (h.a + w)); o = vec4(itm(max(vec3(0), rg(k))), -(h.a + w)); return; }
    vec3 wp = worldPos(duv, dm); vec4 q = uPrevVP * vec4(wp, 1.), q0 = uCurVP * vec4(wp, 1.); vec2 vel = q0.xy / q0.w - q.xy / q.w; bool water, goes; { vec4 g = texelFetch(uG2, ivec2(duv * uRes.xy), 0); goes = g.a < 0.; if (goes) vel = g.xy; water = g.a < -2.5; } vec2 pu = vUV - vel * .5; if (any(lessThan(pu, vec2(0))) || any(greaterThan(pu, vec2(1)))) { o = vec4(itm(max(vec3(0), rg(c))), laidIn(w, 0.)); return; }
    float mv = length(vel * uOut.xy) * .5, go = sat(mv * .6); c = mix(c, cm, go); w = mix(w, wm, go); vec4 hs = mv < .01 ? texelFetch(uHist, ivec2(gl_FragCoord.xy), 0) : catmull(uHist, pu); float was, st; takenOut(texelFetch(uHist, ivec2(pu * uOut.xy), 0).a, was, st); vec3 h = yc(tm(hs.rgb)); st = goes ? 0. : swings(st, c.x - h.x, h.x); if (abs(st) > .1) st *= bare(duv, dm, vel, uOut.xy); float f2 = st * st * uSwing.x * sat(1.5 - mv * 250. * uOut.w); vec3 sd = sqrt(max(vec3(0), m2 - m1 * m1)), ex = sd * mix(uKeep.z, uKeep.w, sat(mv * .6)) + 1e-4 + f2 * vec3(.35, .06, .06), dl = h - m1; float k = max(abs(dl.x / ex.x), max(abs(dl.y / ex.y), abs(dl.z / ex.z))), W = min(was, water ? 1.6 : mix(mix(uKeep.x, uKeep.y, sat(mv * .3)), uKeep.x * .5, f2 * sat(mv)));
    if (k > 1.) { h = m1 + dl / k; W *= mix(1., .5, sat((k - 1.) * .5)); }
    o = vec4(itm(max(vec3(0), rg(mix(h, c, w / (W + w))))), laidIn(W + w, st));
}
#else
void gather() {
    vec2 px = uRes.zw; vec3 c = texture(uCur, vUV).rgb; if (uAccum >= 0.) { vec3 h = texture(uHist, vUV).rgb; o = vec4(uAccum < .5 ? c : itm(mix(tm(h), tm(c), 1. / (uAccum + 1.))), -(uAccum + 1.)); return; }
    vec3 m1 = vec3(0), m2 = vec3(0); float dm = 1.; vec2 duv = vUV; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 u = vUV + vec2(x, y) * px; vec3 s = yc(tm(texture(uCur, u).rgb)); m1 += s; m2 += s * s; float d = texture(uDepth, u).r; if (d < dm) { dm = d; duv = u; } }
    m1 /= 9.; m2 /= 9.; vec3 sd = sqrt(max(vec3(0), m2 - m1 * m1)); vec3 wp = worldPos(duv, dm); vec4 q = uPrevVP * vec4(wp, 1.), q0 = uCurVP * vec4(wp, 1.); vec2 vel = q0.xy / q0.w - q.xy / q.w; bool water, goes; { vec4 g = texelFetch(uG2, ivec2(duv * uRes.xy), 0); goes = g.a < 0.; if (goes) vel = g.xy; water = g.a < -2.5; } vec2 pu = vUV - vel * .5; if (any(lessThan(pu, vec2(0))) || any(greaterThan(pu, vec2(1)))) { o = vec4(c, laidIn(1., 0.)); return; }
    vec3 h = yc(tm(catmull(uHist, pu).rgb)); float mv = length(vel * uRes.xy); float g = mix(1.6, 1., sat(mv * .3)); vec3 cc = yc(tm(c)); float was, st; takenOut(texelFetch(uHist, ivec2(pu * uRes.xy), 0).a, was, st); st = goes ? 0. : swings(st, cc.x - h.x, h.x); if (abs(st) > .1) st *= bare(duv, dm, vel, uRes.xy); float f2 = st * st * uSwing.x * sat(1.5 - mv * 125. * uRes.w); vec3 ce = m1, ex = sd * g + 1e-4 + f2 * vec3(.35, .06, .06), dl = h - ce; float k = max(abs(dl.x / ex.x), max(abs(dl.y / ex.y), abs(dl.z / ex.z))); if (k > 1.) h = ce + dl / k;
    float al = water ? .34 : mix(mix(.06, .14, sat(mv * .15)), .06, f2);      // waves glitter: what they were a moment ago is of no use
    o = vec4(itm(max(vec3(0), rg(mix(h, cc, al)))), laidIn(1. / al, st));
}
#endif
// Everything after this, and every frame to come, is made from this picture: one pixel that is no number would spread through glare and exposure and leave the screen black for good. It is left out here, whichever pass it came from.
void main() { gather(); if (any(equal(floatBitsToUint(o) & uvec4(0x7f800000u), uvec4(0x7f800000u)))) o = vec4(0.); }
