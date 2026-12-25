in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uCur, uHist, uDepth, uG2; uniform float uAccum;
vec3 yc(vec3 c) { return vec3(dot(c, vec3(.25, .5, .25)), dot(c, vec3(.5, 0, -.5)), dot(c, vec3(-.25, .5, -.25))); } vec3 rg(vec3 c) { return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
// Bright light is held back before pixels are put together, so that one glint does not flicker. Held at 1 it also darkens every pixel that is half twig, half sky to a quarter of what a camera would add up, and bare crowns stood navy before a blue sky; by day it sets in at uHold.
uniform float uHold, uThin; vec3 tm(vec3 c) { return c / (1. + max(c.r, max(c.g, c.b)) / uHold); } vec3 itm(vec3 c) { return c / max(1e-4, 1. - max(c.r, max(c.g, c.b)) / uHold); }
// Twigs, railings and wires before a bright sky: every frame hits them elsewhere, so the nine pixels round a point lie far apart. While one walks such a point may keep more of what the frames before found, or it sparkles (uThin, 0 to 1; by day, as uHold)
float thin(float mean, float sd) { return uThin * smoothstep(.25, .7, sd / max(mean, 1e-3)); }
vec4 catmull(sampler2D t, vec2 uv) { vec2 sz = vec2(textureSize(t, 0)), p = uv * sz, c = floor(p - .5) + .5, f = p - c; vec2 w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2; vec2 t0 = (c - 1.) / sz, t3 = (c + 2.) / sz, t12 = (c + w2 / w12) / sz; vec4 r = texture(t, vec2(t12.x, t0.y)) * w12.x * w0.y + texture(t, vec2(t0.x, t12.y)) * w0.x * w12.y + texture(t, t12) * w12.x * w12.y + texture(t, vec2(t3.x, t12.y)) * w3.x * w12.y + texture(t, vec2(t12.x, t3.y)) * w12.x * w3.y; float w = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y; return max(r / w, vec4(0)); }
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
    if (uAccum >= 0.) { vec4 h = texelFetch(uHist, ivec2(gl_FragCoord.xy), 0); if (uAccum < .5) h = vec4(0); vec3 k = mix(yc(tm(h.rgb)), c, w / (h.a + w)); o = vec4(itm(max(vec3(0), rg(k))), h.a + w); return; }
    vec3 wp = worldPos(duv, dm); vec4 q = uPrevVP * vec4(wp, 1.), q0 = uCurVP * vec4(wp, 1.); vec2 vel = q0.xy / q0.w - q.xy / q.w; bool water, moves; { vec4 g = texelFetch(uG2, ivec2(duv * uRes.xy), 0); moves = g.a < 0.; if (moves) vel = g.xy; water = g.a < -2.5; } vec2 pu = vUV - vel * .5; if (any(lessThan(pu, vec2(0))) || any(greaterThan(pu, vec2(1)))) { o = vec4(itm(max(vec3(0), rg(c))), w); return; }
    float mv = length(vel * uOut.xy) * .5, go = sat(mv * .6); c = mix(c, cm, go); w = mix(w, wm, go); vec4 hs = mv < .01 ? texelFetch(uHist, ivec2(gl_FragCoord.xy), 0) : catmull(uHist, pu); vec3 h = yc(tm(hs.rgb)), sd = sqrt(max(vec3(0), m2 - m1 * m1)); float th = water || moves ? 0. : thin(m1.x, sd.x) * smoothstep(2., 5., hs.a); vec3 ex = sd * mix(uKeep.z, mix(uKeep.w, 2., th), sat(mv * .6)) + 1e-4, dl = h - m1; float k = max(abs(dl.x / ex.x), max(abs(dl.y / ex.y), abs(dl.z / ex.z))), W = min(hs.a, water ? 1.6 : mix(uKeep.x, uKeep.y * (1. + 1.5 * th), sat(mv * .3)));
    if (k > 1.) { h = m1 + dl / k; W *= mix(1., .5, sat((k - 1.) * .5)); }
    o = vec4(itm(max(vec3(0), rg(mix(h, c, w / (W + w))))), moves && !water && uThin > 0. ? min(1., W + w) : W + w);
}
#else
void gather() {
    vec2 px = uRes.zw; vec3 c = texture(uCur, vUV).rgb; if (uAccum >= 0.) { vec3 h = texture(uHist, vUV).rgb; o = vec4(uAccum < .5 ? c : itm(mix(tm(h), tm(c), 1. / (uAccum + 1.))), uAccum + 1.); return; }      // the fourth number: how many frames this pixel stands for, for the way above, should fewer pixels be drawn from the next frame on
    vec3 m1 = vec3(0), m2 = vec3(0); float dm = 1.; vec2 duv = vUV; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 u = vUV + vec2(x, y) * px; vec3 s = yc(tm(texture(uCur, u).rgb)); m1 += s; m2 += s * s; float d = texture(uDepth, u).r; if (d < dm) { dm = d; duv = u; } }
    m1 /= 9.; m2 /= 9.; vec3 sd = sqrt(max(vec3(0), m2 - m1 * m1)); vec3 wp = worldPos(duv, dm); vec4 q = uPrevVP * vec4(wp, 1.), q0 = uCurVP * vec4(wp, 1.); vec2 vel = q0.xy / q0.w - q.xy / q.w; bool water, moves; { vec4 g = texelFetch(uG2, ivec2(duv * uRes.xy), 0); moves = g.a < 0.; if (moves) vel = g.xy; water = g.a < -2.5; } vec2 pu = vUV - vel * .5; if (any(lessThan(pu, vec2(0))) || any(greaterThan(pu, vec2(1)))) { o = vec4(c, 1); return; }
    vec4 hs = catmull(uHist, pu); vec3 h = yc(tm(hs.rgb)); float age = uThin > 0. ? hs.a : 99., mv = length(vel * uRes.xy), th = water || moves ? 0. : thin(m1.x, sd.x) * smoothstep(2., 5., age); float g = mix(1.6, mix(1., 2., th), sat(mv * .3)); vec3 lo = m1 - sd * g, hi = m1 + sd * g; vec3 ce = (lo + hi) * .5, ex = (hi - lo) * .5 + 1e-4, dl = h - ce; float k = max(abs(dl.x / ex.x), max(abs(dl.y / ex.y), abs(dl.z / ex.z))); if (k > 1.) h = ce + dl / k;
    vec3 cc = yc(tm(c)); float al = water ? .34 : mix(.06, .14 * (1. - .5 * th), sat(mv * .15));      // waves glitter: what they were a moment ago is of no use
    float kept = min(1. / al, age + 1.);      // what a walker or a car has just laid open starts anew (they leave a one there): kept long, it would carry their trail
    if (!water && !moves) al = max(al, 1. / (age + 1.));
    o = vec4(itm(max(vec3(0), rg(mix(h, cc, al)))), moves && !water && uThin > 0. ? 1. : kept);
}
#endif
// Everything after this, and every frame to come, is made from this picture: one pixel that is no number would spread through glare and exposure and leave the screen black for good. It is left out here, whichever pass it came from.
void main() { gather(); if (any(equal(floatBitsToUint(o) & uvec4(0x7f800000u), uvec4(0x7f800000u)))) o = vec4(0.); }
