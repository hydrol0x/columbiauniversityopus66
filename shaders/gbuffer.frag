in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE;
#ifndef STAIRLIGHT
#define STAIRLIGHT .34
#endif
#ifdef INST
in vec3 vL; flat in vec4 vI; flat in vec4 vIC;
#if KIND == 3
in vec3 vLN; flat in vec2 vYaw; in vec4 vNow, vWas;
#elif KIND != 2
flat in vec2 vYaw;      // the normal before the copy was turned: worked out here, so that no corner has to carry it
#define vLN vec3(dot(vN.xy, vYaw), vN.y * vYaw.x - vN.x * vYaw.y, vN.z)
#else
#define vLN vL
#define vYaw vec2(1., 0.)
#endif
#else
#define vL vP
#define vLN vN
#define vI vec4(0.)
#define vIC vec4(1.)
#define vYaw vec2(1., 0.)
#endif
uniform float uVeil;      // over 0: twigs thinner than a pixel come later, in veil.frag
const int uKind = KIND == 3 ? 0 : KIND;      // see gbuffer.vert
bool inRoom(vec3 p) { for (int k = 0; k < int(uRoom[0].w); k++) if (all(greaterThan(p, uRoom[2 * k].xyz)) && all(lessThan(p, uRoom[2 * k + 1].xyz))) return true; return false; }
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
// What a telephone, and in part an ordinary computer, leaves out (src/quality.h): corners cut round by following the ray, relief marched into stones and joints, the mixing of two grounds along their border, grain finer than a millimetre
#if TIER < 2 && !defined(NO_CORNERS)
#define NO_CORNERS
#endif
#if TIER < 1
#define NO_RELIEF
#define NO_BORDERS
#define NO_SILT
#define NO_GRAIN
#ifndef NOWEATHER
#define NOWEATHER
#endif
#endif
// parts of the shader that the speed test leaves out one by one (bench.cpp)
#ifdef NO_BORDERS
#define BORDERS false
#else
#define BORDERS true
#endif
#if defined(SHARE) && !defined(INST)
uniform int uFar;      // far squares have no borders to creep over (gbuffer.vert)
#define NEARBY (uFar < 1)
#else
#define NEARBY true
#endif
#ifdef NO_SILT
#define SILT false
#else
#define SILT true
#endif
#ifdef NO_RELIEF
#define RELIEF false
#else
#define RELIEF true
#endif
#ifdef NO_LAYING
#define LAYING false
#else
#define LAYING true
#endif
#ifdef NO_WEAR
#define WEAR false
#else
#define WEAR true
#endif
uniform sampler2DArray uAlb, uNrm, uLeaf; uniform sampler2D uMat, uGz; uniform vec4 uGzR;
#include "rears.glsl"
#include "deckroof.glsl"
#include "facade.glsl"
#include "metal.glsl"
#include "lampglass.glsl"
#include "paving.glsl"
#if KIND == 3
uniform int uCar;
#include "axles.glsl"
#include "auto.glsl"
#include "car.glsl"
#define ONCAR (uCar > 0)
#else
#define ONCAR false
#endif
#include "lawn.glsl"
#include "twig.glsl"
// Paving laid paver by paver (tools/cook_ground.py): which paver holds the point p (metres on the pattern), two random numbers of its own in r, and the
// step to one of its twins elsewhere in the tile, which is shown instead so that the pattern never repeats.
vec2 twin(vec2 p, out vec2 r) {
    const float A = .2035, C = .1780625; float k0 = floor(p.x / C - .5), best = 9.; vec2 id = vec2(0);
    for (int n = 0; n < 2; n++) { float k = k0 + float(n), o = .25 + .5 * mod(k, 2.), q = floor(p.y / A - o + .5); vec2 d = abs(p - vec2((k + .5) * C, (q + o) * A)); float m = max(d.y, d.x * .866 + d.y * .5); if (m < best) { best = m; id = vec2(k, q); } }
    r = hash22(id + 1031.); return floor(hash22(id + 1007.) * vec2(4., 7.)) * vec2(2. * C, A);
}
// round marks (gum, drips, oil): at most one in each cell; r0..r1 radius, px: size of a pixel on the ground
float spots(vec2 p, float cell, float r0, float r1, float dens, float px) {
    vec2 c = floor(p / cell), f = p - c * cell, h = hash22(c + 211.), g = hash22(c * 1.7 + 505.3); if (g.x > dens) return 0.; float r = mix(r0, r1, g.y * g.y), e = max(r * .15, px); vec2 d = f - mix(vec2(r * 1.4), vec2(cell - r * 1.4), h);
    return (1. - smoothstep(r - e, r + e, length(d) + r * .5 * (vnoise(p * (1.6 / r)) - .5))) * min(1., r * r * 3. / (e * e));
}
#include "stone.glsl"
#include "masonry.glsl"
#include "cathedral.glsl"
#include "palestone.glsl"
#include "drift.glsl"
#ifndef INST
in vec4 vEd; vec4 gEd;
#endif
#include "weather.glsl"
#include "detail.glsl"
#ifdef INST
#include "doors.glsl"
#if KIND == 0
#include "aircon.glsl"
#endif
#endif
// wear and dirt of the flat ground, kept faint: multiplies the albedo, a.w scales the roughness
// a line w metres wide, d metres from its middle
float line(float d, float w, float px) { return clamp((w * .5 - abs(d)) / px + .5, 0., 1.) * min(1., w / px); }
// a joint drawn into wet concrete with an iron (sept 1222): a dark groove a finger wide, and on either side the smooth pale margin the sole of the iron has left
// Rubble laid in light mortar (M_SCHIST with aE.y above 0, its strength; un::MORTAR in union_kit.h): the joints are as good as flush and struck proud, so their slopes turn over, and pale lime where the sheet has dark gaps. h: height in the sheet, which holds the joints
void lightMortar(float k, float h, vec3 tint, inout vec3 alb, inout vec2 slope) { float m = k * smoothstep(.33, .17, h), edge = k * smoothstep(.50, .27, h); slope *= 1. - 1.75 * edge; alb = mix(alb, vec3(.52, .465, .375) * dot(tint, vec3(.33)) * (.62 + 3. * h), m); }
float tooled(float d, float px) { return (1. - .74 * line(d, .013, px)) * (1. - .13 * exp(-d * 60.)) * (1. + .055 * smoothstep(.012, .02, d) * smoothstep(.062, .052, d) * clamp(1.6 - px * 60., 0., 1.)); }
// cast covers set in the ground: at most one in each cell, r metres in radius. x darkening of the iron, y ring of newer paving round it
vec2 cover(vec2 p, float cell, float r, float dens, float px) {
    vec2 c = floor(p / cell), h = hash22(c + 77.), g = hash22(c + 919.); if (g.x > dens) return vec2(0); r *= .8 + .4 * g.y; vec2 d = p - (c + mix(vec2(.2), vec2(.8), h)) * cell; float l = length(d); if (l > r * 2.) return vec2(0);
    vec2 w = abs(fract(d * 21.) - .5); float wf = smoothstep(.26, .34, max(w.x, w.y)) * clamp(1.5 - px * 60., 0., 1.); float m = clamp((r - l) / px + .5, 0., 1.); return vec2(m * (.52 + .16 * wf) + line(l - r, .022, px) * .35, clamp((max(abs(d.x), abs(d.y)) < r * 1.45 ? 1. : 0.), 0., 1.) * (1. - m));
}
// The asphalt walks of Morningside Park: laid thin on earth, never cut by a trench, mended by hand. Roots and frost open wandering cracks, some of them run over with tar; where the bed has gone soft the skin breaks into scales as
// broad as a hand and crumbles out down to the stones; patches with a tarred edge lie askew over the worst. p: metres, px: metres in a pixel
void parkWay(vec2 p, float px, inout vec4 a) {
    float far = smoothstep(.12, .02, px), n0 = vnoise(p * .37 + 3.), n1 = vnoise(p * 1.9 + 11.), n2 = vnoise(p * 6.7 + 5.), bad = smoothstep(.66, .84, n0 * .75 + .25 * n1); a.rgb *= 1. - .10 * smoothstep(.45, .75, vnoise(p * .23 + 40.)) + .10 * smoothstep(.55, .8, vnoise(p * .61 + 70.));      // rubbed pale where most feet go, dark where water stands
    if (px < .006) a.rgb *= 1. + (.50 * spots(p, .019, .0022, .0060, .42, px) - .25 * spots(p + 3.3, .023, .002, .006, .34, px)) * smoothstep(.006, .003, px);      // the stones in the worn skin
    vec2 q = p + vec2(.35, .28) * (vec2(vnoise(p * .9 + 21.), vnoise(p.yx * .9 + 57.)) - .5) + .05 * (vec2(n2, vnoise(p.yx * 6.7 + 9.)) - .5);
    for (int i = 0; i < 2; i++) {      // two nets of cracks, one across the walk every few metres, one finer; each side of a stone keeps or loses its crack as a whole
        float c = i == 0 ? 2.7 : .95; vec2 u = q / c + float(i) * 17.3, id = floor(u), f = u - id, m = vec2(0.), mo = vec2(0.), mc = vec2(0.); float d = 9., e = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), v = o + .15 + .7 * hash22(id + o + 91.) - f; float l = dot(v, v); if (l < d) { d = l; m = v; mc = id + o; } }
        for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), v = o + .15 + .7 * hash22(id + o + 91.) - f; if (dot(v - m, v - m) < 1e-4) continue; float l = dot(.5 * (m + v), normalize(v - m)); if (l < e) { e = l; mo = id + o; } }
        float h = hash12(mc + mo + 5.), on = step(h, (i == 0 ? .52 : .16) + .5 * bad), w = (i == 0 ? .011 : .006) * (.4 + 1.2 * n1); e *= c; float tar = i == 0 && h < .17 ? 1. : 0.; a.rgb *= 1. - on * far * (tar > 0. ? .42 * smoothstep(.034 + px, .022 - min(px, .01), e + .020 * (n2 - .5)) : .62 * line(e, 2. * w, px) + .10 * smoothstep(.09, .0, e)); }
    if (bad > .25 && px < .05) {      // scales like a crocodile's, and holes in which the bed shows
        vec2 u = (q + .012 * vec2(vnoise(p * 31.), vnoise(p.yx * 31. + 7.))) / .105, id = floor(u), f = u - id; float d = 9., e = 9.; vec2 mc = vec2(0.); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), v = o + .1 + .8 * hash22(id + o + 13.) - f; float l = length(v); if (l < d) { e = d; d = l; mc = id + o; } else e = min(e, l); }
        float k = smoothstep(.25, .6, bad) * smoothstep(.05, .015, px), o = step(hash12(mc + 3.), .45 * smoothstep(.75, 1., bad + .3 * (n1 - .5))); a.rgb *= 1. - k * .42 * smoothstep(.13, .03, e - d) * (.4 + .6 * smoothstep(.3, .6, n2)) + k * .08 * (hash12(mc) - .5); a.rgb = mix(a.rgb, vec3(1.14, 1.05, .92) * (.72 + .5 * vnoise(p * 61.)), .7 * k * o * smoothstep(.05, .16, e - d)); }
    vec2 cs = vec2(5.3, 4.1), c = floor(p / cs), h = hash22(c + 601.), g = hash22(c + 633.); if (h.x < .27) {      // patches
        float an = 1.2 * (g.x - .5) + (h.y > .5 ? .5 : 0.); vec2 d = p - (c + .5 + .16 * (g - .5)) * cs; d = vec2(cos(an) * d.x + sin(an) * d.y, cos(an) * d.y - sin(an) * d.x); vec2 hs = mix(vec2(.35, .30), vec2(1.45, .95), hash22(c + 7.)), dd = abs(d) - hs; float e = length(max(dd, 0.)) + min(max(dd.x, dd.y), 0.) - .05 + .030 * (n1 - .5) + .012 * (n2 - .5), in_ = clamp(.5 - e / max(px, .003), 0., 1.);
        vec3 fresh = vec3(.99, .99, 1.01) * (h.y < .6 ? .76 : 1.16) * (.92 + .16 * vnoise(p * 23.)) * (1. - .12 * n1); a.rgb = mix(a.rgb, mix(a.rgb, fresh, .72), in_); a.rgb *= 1. - .50 * smoothstep(.040 + px, .012, abs(e + .012)) * (.35 + .65 * smoothstep(.3, .6, vnoise(p * 1.3 + 31.))); }
}
#include "marks.glsl"
#include "river.glsl"
// the slabs of Low Plaza since 2026, also the rings round its fountains
vec3 freshStone(vec2 p, vec2 id, float px) {      // cast stone with a fine grain, washed nearly white: slow clouds, pores and specks of rust, scuffs of shoes
    vec2 h = hash22(id + 11.); float n1 = vnoise(p * .73 + 5.), n2 = vnoise(p * 2.9 + 11.), n3 = mix(.5, vnoise(p * 14.), clamp(1.5 - px * 14., 0., 1.)), gr = clamp(1.4 - px * 330., 0., 1.);
    vec3 c = vec3(.515, .500, .452) * (.965 + .07 * h.x) * mix(vec3(1.012, 1., .975), vec3(.992, 1., 1.02), h.y); c *= 1.035 - .075 * smoothstep(.35, .8, n1 * .6 + n2 * .4) - .035 * smoothstep(.45, .75, n3);
    c *= 1. - .10 * smoothstep(.62, .84, vnoise(p * vec2(.41, .57) + 31.)) * (.5 + n2); c *= 1. - .34 * spots(p, .23, .0015, .006, .50, px) - .30 * spots(p + 2.7, .9, .004, .013, .26, px); c *= mix(vec3(1.), vec3(.93, .87, .76), spots(p + 5.1, 2.7, .04, .20, .22, px));
    if (gr > 0.) c *= 1. + gr * (.10 * (vnoise(p * 260.) - .5) + .09 * (vnoise(p * 610. + 9.) - .5)); return c;
}
#ifndef INST
#include "plaza.glsl"
#endif
// it multiplies the albedo, a.w scales the roughness. px: size of a pixel on the ground
// kerbs and flush strips of old pale stone: greyed and evened out by feet and rain, brown at the foot, moss in the damp corner there, arrises rubbed and chipped (film 300, 330, 712, 1290). h: height above the paving, > .33 for stones set flush
void edgeStone(vec3 p, float h, float px, vec3 gN, vec3 mean, inout vec3 alb, inout float rough, inout float ao, inout vec3 N) {
    vec2 q = p.xy; float a = vnoise(q * 1.3 + 11.), b = vnoise(q * 5.7 + 3.), c = vnoise(q * 23. + 7.), near = clamp(1.5 - px * 120., 0., 1.); alb = mix(alb, mean, .55);
    float st = a * .55 + b * .33 + c * .12; alb *= mix(vec3(.80, .78, .75), vec3(1.12, 1.11, 1.10), smoothstep(.22, .70, st)); alb *= 1. - .16 * spots(q, .37, .006, .022, .4, px) - .10 * spots(q + 4.1, .19, .003, .008, .5, px);
    if (gN.z > .8 && h < .6 && abs(p.y + 104.75) < 10.8 && abs(p.x) > 46.) { float g = vnoise(q * 190.) * .55 + vnoise(q * 83. + 9.) * .45; alb *= mix(1., .62 + .76 * g, near) * (1. - .30 * spots(q + 2.3, .031, .003, .007, .5, px)); }      /* College Walk: sawn pale granite, salt and pepper (April 2026) */
    if (h > 1.5) alb = mix(alb, mean, .35) * vec3(1.86, 1.99, 1.95);      // the near white bands before Avery, in its court and before Havemeyer (area_edging.cpp)
    if (h < .33) {
        float e = h + (b - .5) * .05 + (c - .5) * .02, side = smoothstep(.8, .3, gN.z), foot = smoothstep(.055, -.01, e); alb *= mix(vec3(1.), vec3(1.45, 1.44, 1.42), side); alb *= mix(vec3(1.), vec3(.90, .88, .84), foot);
        float moss = smoothstep(.50, .72, vnoise(q * .47 + 40.) * .62 + b * .25 + c * .13) * smoothstep(.10, .0, e); bool split = vE.y > .7 && vE.y < .9; /* the young kerbs of College Walk, their faces split and left rough: coarse grains, light and dark, no moss yet (April 2026) */ if (split) { vec2 s = vec2(p.x + p.y, p.z); float g = vnoise(s * 160.) * .5 + vnoise(s * 71. + 9.) * .5; moss *= .12; alb *= mix(1., .55 + .90 * g, near) * (.90 + .2 * vnoise(s * vec2(9., 23.))); }
        alb = mix(alb, vec3(.052, .064, .026), moss * .75); ao *= 1. - .15 * foot;
        float ar = smoothstep(.25, .5, gN.z) * smoothstep(.985, .85, gN.z), chip = smoothstep(.60, .74, vnoise(q * 17. + 1.) * .6 + c * .4) * ar * near; alb *= 1. - .28 * chip; N = normalize(N + vec3(c - .5, b - .5, 0.) * chip * .9 + (split ? .0 : near * .30) * vec3(vnoise(q * 37. + 3.) - .5, vnoise(q * 37. + 71.) - .5, vnoise(vec2(p.z, q.x + q.y) * 37.) - .5));
        if (split) { vec2 s = vec2(p.x + p.y, p.z) * 210.; N = normalize(N + .15 * near * vec3(vnoise(s) - .5, vnoise(s + 71.) - .5, vnoise(s.yx + 37.) - .5)); }      // grains of half a centimetre, no broad bumps: a low sun made dark blots of those
    }
    rough = min(1., rough + .06);
}
// a net of cracks: the borders between irregular pieces a hand or two across
float crazed(vec2 p, float px) {
    p += .10 * vec2(vnoise(p * 3.1), vnoise(p * 3.1 + 17.)) + .02 * vec2(vnoise(p * 23.), vnoise(p * 23. + 9.)); vec2 q = p * vec2(2.3, 1.7), c = floor(q), f = q - c; float a = 9., b = 9.;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 o = vec2(i, j), d = o + .1 + .8 * hash22(c + o + 57.) - f; float l = dot(d, d); if (l < a) { b = a; a = l; } else b = min(b, l); }
    return line((sqrt(b) - sqrt(a)) * .30, .009 * (.4 + 1.2 * vnoise(p * 5.)), px);
}
vec4 wear(int mat, vec2 p, float px) {
#if TIER < 1
    // a telephone: the slabs with their tones and joints, a broad unevenness, the tracks of the wheels
    vec4 a = vec4(1); float n = vnoise(p * .31 + 3.);
    if (IS(WALKM)) {
        vec2 q = p / 1.524, id = floor(q), f = fract(q), d = min(f, 1. - f) * 1.524, h, run; float e, wide; Slab sl;
        if (slabHere(p, sl)) { e = sl.d; wide = sl.wide; h = hash22(vec2(sl.n, 303.)); run = hash22(vec2(floor(sl.n * .25), 61.)); } else { vec2 far = step(3.5, mod(id + step(.5, f) + .5, 4.)); e = min(d.x, d.y); wide = d.x < d.y ? far.x : far.y; h = hash22(id + 303.); run = hash22(vec2(floor(id.x * .5 + .5 * mod(floor(id.y / 3.), 2.)), floor(id.y / 3.)) + 61.); }
        if (p.x > 100.) a.rgb *= 1.38; a.rgb *= mix(.68, 1.32, h.x * .28 + run.x * .72) * mix(vec3(1.06, 1., .90), vec3(.96, 1., 1.05), run.y); if (h.y > .93) a.rgb *= 1.18; else if (h.y < .07) a.rgb *= .74; a.rgb = mix(a.rgb, vec3(1.62, 1.63, 1.60) * (p.x > 100. ? 1.15 : 1.), .85 * step(.94, run.x) * step(.5, h.x));
        a.rgb *= (1. - .62 * line(e, mix(.009, .017, wide), px)) * (1. - .16 * exp(-e * 34.)) * (1. - .10 * smoothstep(.35, .75, n)); if (px < .02) a.rgb *= 1. - .5 * spots(p, .47, .011, .030, .60, px);
    } else if (IS(SLABM)) {
        a.rgb *= .955 + .09 * smoothstep(.25, .75, n); Slab sl; if (slabHere(p, sl)) { vec2 h = hash22(vec2(sl.n, 303.)); a.rgb *= (.93 + .13 * h.x) * mix(vec3(1.02, 1., .97), vec3(.985, 1., 1.02), h.y) * (1. - .55 * line(sl.d, .009, px)) * (1. - .12 * exp(-sl.d * 24.)); }
        else if (p.y < 116.) { vec2 q = p / 1.524 + vec2(.31, .47), id = floor(q), f = fract(q), d = min(f, 1. - f) * 1.524, h = hash22(id + 303.); float e = min(d.x, d.y); a.rgb *= (.93 + .13 * h.x) * (1. - .55 * line(e, .009, px)) * (1. - .12 * exp(-e * 24.)); }
    } else if (IS(ASPH)) {
        a.rgb *= .955 + .09 * smoothstep(.2, .8, n); if (p.x > -117. && p.x < 118. && p.y > -262. && p.y < 200.) return a; a.rgb *= mix(.70, 1., smoothstep(-122., -90., p.x)); if (vE.x > .93 && vE.x < .95) return a;
        bool ns = (p.x > -162. && p.x < -122.) || (p.x > 119. && p.x < 148.) || (p.x > -246. && p.x < -227.) || p.x < -297.; vec2 q = ns ? p.yx : p; float tr = (.5 + .5 * cos(q.y * 3.81 + .8 * vnoise(vec2(q.x * .03, 7.)))) * .7; a.rgb *= vec3(.895, .96, 1.045) * (.965 + .09 * tr); a.w = 1. - .12 * tr; a.rgb *= 1. - .22 * line((fract(q.y / 3.35 + .21) - .5) * 3.35, .012, px) - .20 * spots(q, 1.9, .04, .22, .30, px);
    } else if (IS(RPAINT)) { float w = .10 + .62 * smoothstep(.40, .85, vnoise(p * .37 + 9.) * .6 + .2); a.rgb *= mix(vec3(.17, .168, .165), vec3(.80, .79, .76), paintLeft(p, w, textureLod(uAlb, vec3(p / 2.6, 9.), max(0., log2(px * 788.))).a, 0., px));
#ifndef INST
    } else if (IS(AGGR)) { a = plazaSlab(p, px);
#endif
    } else if (IS(HEXP) || IS(HEXPL) || IS(HERRING) || IS(PLAZAB)) a.rgb *= mix(vec3(1.05), vec3(.93, .935, .94), smoothstep(.30, .74, n));
    return a;
#else
    vec4 a = vec4(1); float n = vnoise(p * .31 + 3.) * .6 + vnoise(p * 1.13) * .4;
    if (IS(WALKM)) {                                      // cast flags of five feet, scored joints with a tooled border, many renewed in other mixes; every fourth joint is an open one; gum everywhere
        vec2 q = p / 1.524, id = floor(q), f = fract(q), d = min(f, 1. - f) * 1.524, h, run; float near = clamp(1.6 - px * 90., 0., 1.), e, wide, lip = 1.; Slab sl;
        if (slabHere(p, sl)) { e = sl.d; wide = sl.wide; h = hash22(vec2(sl.n, 303.)); run = hash22(vec2(floor(sl.n * .25), 61.)); gTilt = slabTilt(sl.n) * .6; lip = slabLip(floor(sl.n * .25), floor(sl.nb * .25), sl.d, px); }      // laid by tools/paving.py: neighbours poured together share the upper bits of their number
        else { vec2 far = step(3.5, mod(id + step(.5, f) + .5, 4.)); e = min(d.x, d.y); wide = d.x < d.y ? far.x : far.y; h = hash22(id + 303.); run = hash22(vec2(floor(id.x * .5 + .5 * mod(floor(id.y / 3.), 2.)), floor(id.y / 3.)) + 61.); }
        gJoint = e; float t = run.x * 2. - 1.; t = .26 * t * abs(t) + .07 * (h.x * 2. - 1.);      // one pour, one tone: most are near the middle, few stand out (every flag of its own tone read as a chessboard)
        if (p.x > 100.) a.rgb *= 1.38;      // the flags of Amsterdam Avenue are newer and paler than those of Broadway
        a.rgb *= (1. + t) * mix(vec3(1.05, 1., .92), vec3(.965, 1., 1.04), run.y); if (h.y > .96) a.rgb *= vec3(1.14, 1.15, 1.17); else if (h.y < .05) a.rgb *= .80;
        a.rgb = mix(a.rgb, vec3(1.62, 1.63, 1.60) * (p.x > 100. ? 1.15 : 1.), .85 * step(.94, run.x) * step(.5, h.x));      // cast anew this year, one or a few together, still pale (oct23 640, 2290)
        float jl = line(e, mix(.009, .017, wide), px); a.rgb *= 1. - .62 * jl; a.rgb = mix(a.rgb, vec3(1.25), .8 * step(.45, hash11(floor(sl.n * .25) + floor(sl.nb * .25) + 9.)) * line(e, .0055, px) * step(.2, wide) * smoothstep(.35, .5, vnoise(p * 3.1)));      /* what is left of a pale filling, between two dark edges: as wide as the joint it cancelled the joint, and the tones of two slabs met without a line */ a.rgb *= 1. + near * .07 * smoothstep(.050, .046, e) * step(.35, run.x) - .16 * exp(-e * 34.) - .05 * exp(-e * 7.); a.rgb *= lip;
        float s1 = vnoise(p * vec2(1.9, .55) + 31.), s2 = vnoise(p * 5.3 + 7.); a.rgb *= 1.06 - .17 * smoothstep(.42, .82, s1 * .7 + s2 * .3) - .10 * smoothstep(.35, .75, n);
        if (p.x < -117. || p.x > 118. || p.y < -262. || p.y > 200.) gFlag = vec2(sl.n, sl.nb);      // the streets: marks.glsl
        else if (px < .2) { a.rgb *= 1. - .50 * spots(p, .47, .011, .030, .60, px) - .42 * spots(p + 7.7, .21, .005, .013, .34, px); vec2 cv = cover(p + 3.1, 8.3, .21, .26, px); a.rgb *= (1. - cv.x) * (1. + .10 * cv.y); a.w = 1. - .25 * step(.4, cv.x); }
    } else if (IS(SLABM)) {                               // smooth poured concrete: slow clouds of tone, scored joints outside the engineering plaza, little gum, a run of dirt here and there
        a.rgb *= .955 + .09 * smoothstep(.25, .75, n) - .045 * smoothstep(.60, .85, vnoise(p * vec2(.9, 2.7) + 13.)); a.rgb *= 1. - .30 * spots(p, .9, .008, .020, .30, px) - .09 * spots(p + 5.1, 1.7, .04, .16, .35, px);
        Slab sl; if (p.x > -53.3 && p.x < -43.3 && p.y > 97.9 && p.y < 124.72) a.rgb *= 1. - .10 * smoothstep(.52, .74, vnoise(p * vec2(1.1, .7) + 5.) * .6 + vnoise(p * 4.7) * .4);      // the walk above the gymnasium: broad bays, their joints are drawn in area_northplaza.cpp
        else if (slabHere(p, sl)) { vec2 h = hash22(vec2(sl.n, 303.)); gTilt = slabTilt(sl.n); gJoint = sl.d; a.rgb *= (.93 + .13 * h.x) * mix(vec3(1.02, 1., .97), vec3(.985, 1., 1.02), h.y) * tooled(sl.d, px) * slabLip(sl.n, sl.nb, sl.d, px); }      // laid by tools/paving.py
        else if (p.y < 116.) { bool crt = p.y > 42.9 && p.y < 60.1 && abs(abs(p.x) - 20.4) < 7.2; vec2 s = crt ? vec2(.835, .90) : vec2(1.524);      // before Uris: bluestone, joints in line both ways, one slab in eight of a purplish tan (372, 374)
            vec2 q = crt ? vec2(abs(p.x) - 17.46, p.y - 45.7) / s : p / s + vec2(.31, .47), id = floor(q), f = fract(q), d = min(f, 1. - f) * s, h = hash22(id + 303.); float e = min(d.x, d.y); gJoint = e; if (crt) a.rgb *= h.y > .87 ? vec3(1.12, .97, 1.) : mix(vec3(.90, .93, .92), vec3(1.05, 1.04, 1.03), h.y); a.rgb *= (.93 + .13 * h.x) * tooled(e, px); }
    } else if (IS(ASPH)) {                                // terraces keep only a broad unevenness; streets have wheel tracks along the traffic, paving seams, cuts filled later, tarred cracks, oil and covers
        a.rgb *= .955 + .09 * smoothstep(.2, .8, n); float blot = .17 * (vnoise(p * 3.1 + 17.) - .5) + .13 * (vnoise(p * 1.3 + 41.) - .5); a.rgb *= 1. + blot; if (p.x > -117. && p.x < 118. && p.y > -262. && p.y < 200.) { a.rgb *= 1. - .10 * spots(p, 1.3, .03, .12, .3, px); a.rgb *= 1. + .16 * spots(p + 9.1, .8, .05, .26, .30, px); return a; }
        a.rgb *= mix(.70, 1., smoothstep(-122., -90., p.x)); if (vE.x > .93 && vE.x < .95) { a.rgb *= 1. - .10 * spots(p, 1.3, .03, .12, .3, px); if (p.x > 262. && p.y < 150.) parkWay(p, px, a); return a; }      /* walks of the parks (ex[0] 240) know no lanes, trenches and tar */      // Broadway and Riverside Drive are paved darker than Amsterdam Avenue
        a.rgb *= vec3(.938, .925, .946) * (1. - .5 * blot); if (px < .004) a.rgb *= 1. + .55 * spots(p, .017, .0022, .0055, .34, px) - .22 * spots(p + 3.3, .021, .002, .006, .30, px);      // neutral grey next to the concrete of the gate and the brick in overcast (walking tour, 10 and 18 s: 1 : 2.1 and 1 : 1.2); in the sun a little cooler than the white paint beside it and even over metres (three photographs at 116th Street, 16 June 2024: red to blue .90 of the paint's, here 1.04 to 1.28 before and .97 to 1.20 now, the rest is the warmth of our sunlight; spread over metres .02 to .04 of the mean, here .05); pale and dark chippings in the worn surface
        bool ns = (p.x > -162. && p.x < -122.) || (p.x > 119. && p.x < 148.) || (p.x > -246. && p.x < -227.) || p.x < -297. /* Riverside Drive */; vec2 q = ns ? p.yx : p; float tr = (.5 + .5 * cos(q.y * 3.81 + .8 * vnoise(vec2(q.x * .03, 7.)))) * (.4 + .6 * vnoise(vec2(q.x * .05, q.y * .6))); a.rgb *= .965 + .09 * tr; a.w = 1. - .12 * tr;
        a.rgb *= 1. - .13 * smoothstep(.55, .85, vnoise(vec2(q.x * .055, q.y * 1.7 + 9.))) * (1. - tr);
        float dip = 1. - smoothstep(.06, .30, px); vec2 gr = vec2(0.); if (dip > 0.) { vec2 f = vec2(.27, .41); gr = vec2(vnoise((q + vec2(.3, 0.)) * f + 77.) - vnoise((q - vec2(.3, 0.)) * f + 77.), vnoise((q + vec2(0., .3)) * f + 77.) - vnoise((q - vec2(0., .3)) * f + 77.)) * (.022 / .6); gr.y += .021 * sin(q.y * 3.81 + .8 * vnoise(vec2(q.x * .03, 7.))) * (.3 + .7 * vnoise(vec2(q.x * .05, q.y * .6))); }      // the slope of the surface itself: long waves of a finger's breadth, ruts of 5 mm where the wheels run
        vec2 cs = vec2(13., 3.4), c = floor(q / cs), h = hash22(c + 401.), g = hash22(c + 433.); bool known = p.y < -80. && p.y > -135. && ((p.x > -158. && p.x < -124.) || (p.x > 122. && p.x < 149.)); if (h.x < .20 && !known /* its repairs are in the table of marks */) { vec2 hs = cs * mix(vec2(.06, .14), vec2(.40, .44), g), dd = abs(q - (c + .5) * cs) - hs; float e = max(dd.x, dd.y) + .012 * (vnoise(q * 7.) - .5); a.rgb *= mix(1., h.y < .65 ? .82 : 1.10, clamp(.5 - e / px, 0., 1.)); a.rgb *= 1. - .55 * line(e, .030, px); if (dip > 0. && h.y > .3) gr += (dd.x > dd.y ? vec2(sign(q.x - (c.x + .5) * cs.x), 0.) : vec2(0., sign(q.y - (c.y + .5) * cs.y))) * .055 * (h.y - .2) * smoothstep(-.34, -.10, e) * smoothstep(.03, -.04, e); }      /* a trench that was filled sinks for years */
        gTilt = -(ns ? gr.yx : gr) * dip;
        if (px > .2) return a;                               // too far for seams, cracks, oil and covers
        float sm = (fract(q.y / 3.35 + .21) - .5) * 3.35 + .05 * (vnoise(vec2(q.x * 1.3, 3.)) - .5); float seam = line(sm, .012, px) * smoothstep(.60, .72, vnoise(vec2(q.x * .33, floor(q.y / 3.35 + .21)))), hair = 0.; a.rgb *= 1. - .22 * seam;
        float ck = floor(q.x / 9.3), xc = (ck + .25 + .5 * hash11(ck + 17.)) * 9.3 - q.x + 1.7 * (vnoise(vec2(q.y * .38, ck)) - .5) + .30 * (vnoise(vec2(q.y * 2.3, ck)) - .5) + .05 * (vnoise(vec2(q.y * 13., ck)) - .5), here = smoothstep(.40, .46, vnoise(vec2(q.y * .21 + 5., ck * 3.7)));
        float tar = hash11(ck + 53.) < .55 ? line(xc, .045 * (.4 + vnoise(q * 5.)), px) * here : 0.; a.rgb *= 1. - .62 * tar; a.w *= 1. - .10 * tar; if (hash11(ck + 91.) < .5) hair = line(xc + 2.9 + .5 * vnoise(vec2(q.y * .9, ck + 8.)) + .04 * vnoise(vec2(q.y * 19., ck)), .006, px) * smoothstep(.36, .44, vnoise(vec2(q.y * .33, ck * 5.1))); a.rgb *= 1. - .45 * hair; 
        if (px < .035) { float al = smoothstep(.60, .70, vnoise(p * .13 + 71.) * .65 + vnoise(p * .47 + 7.) * .35); if (al > 0.) { al *= crazed(p, px) * (1. - smoothstep(.02, .035, px)); hair = max(hair, al); a.rgb *= 1. - .50 * al; } }      // tired asphalt breaks up into a net of fine cracks
        gCrack = max(max(tar, hair), seam * .5);      // cracks across the road, some run full of tar
        a.rgb *= 1. - .26 * spots(q, 1.9, .04, .22, .30, px) - .20 * spots(q + 3.7, .55, .008, .022, .25, px);
    } else if (IS(RPAINT)) {                              // rubbed off the stones of the asphalt under it, more where tyres run, and grey with dirt
        float st = textureLod(uAlb, vec3(p / 2.6, 9.), max(0., log2(px * 788.))).a, w = .10 + .62 * smoothstep(.40, .85, vnoise(p * .37 + 9.) * .6 + vnoise(p * 1.7) * .4); a.rgb *= mix(vec3(.17, .168, .165), vec3(.80, .79, .76) * (.86 + .14 * vnoise(p * 2.3 + 5.)), paintLeft(p, w, st, 0., px));
    } else if (IS(HEXP) || IS(HEXPL)) { a.rgb *= 1. - .22 * spots(p, .8, .008, .018, .32, px) - .10 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.045), vec3(.945, .945, .95), smoothstep(.30, .74, n));
    } else if (IS(ABLOCK) || IS(SETT)) { a.rgb *= 1.04 - .09 * smoothstep(.3, .75, n); a.rgb *= 1. - .22 * spots(p, .9, .008, .018, .30, px); a.rgb *= 1. - .12 * spots(p + 3.3, 2.3, .05, .22, .30, px);
#ifndef INST
    } else if (IS(AGGR)) { a = plazaSlab(p, px); pebbles(p, px, a.rgb);
#endif
    } else if (IS(HERRING) || IS(PLAZAB)) { a.rgb *= 1. - .20 * spots(p, .8, .009, .018, .35, px) - .14 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.06), vec3(.92, .925, .93), smoothstep(.30, .74, n)); }
    return a;
#endif
}
// stones laid by hand or block by block: id of the stone, place in it from -1 to 1, half its size in metres.
// setts: courses of 166 mm, stones 26 to 40 cm long; the deck before Pupin: deck.glsl
void stoneAt(int mat, vec2 p, out vec2 id, out vec2 f, out vec2 b) {
    bool st = IS(SETT); vec2 q = st ? p : p.yx; float L = st ? .33 : .3075, H = st ? .166 : .1295, y = q.y / H, r = floor(y), x = q.x / L + .5 * mod(r, 2.) + (st ? .3 : .04) * hash11(r * 3.1), k = floor(x), j = st ? .28 : .012, e0 = (hash12(vec2(k, r)) - .5) * j, e1 = (hash12(vec2(k + 1., r)) - .5) * j; x -= k;
    if (x < e0) { k -= 1.; x += 1.; e1 = e0; e0 = (hash12(vec2(k, r)) - .5) * j; } else if (x > 1. + e1) { k += 1.; x -= 1.; e0 = e1; e1 = (hash12(vec2(k + 1., r)) - .5) * j; }
    id = vec2(k, r); f = vec2((x - e0) / (1. + e1 - e0), y - r) * 2. - 1.; b = vec2(L * (1. + e1 - e0), H) * .5;
}
// The surface of a lawn. Near by it is the lower storey between the blades (grass.vert): thatch and soil in their shade. Where the blades thin out it takes over their colour, shade and gloss.
// Tufts stand up: seen at a flat angle each still shows, as long in depth as its height is seen, where anything painted on the ground is blurred to a smear. So this pattern is drawn out along the line of sight,
// in cells of half a metre that keep their place, each about its own middle: it turns with whoever walks by, but does not swim. v: level direction to the eye, k: how much shorter a tuft is across than in depth,
// F: fine and coarse tufts to a metre, a: how strong each is
float tufts(vec2 p, vec2 v, float k, vec2 F, vec2 a) {
    float s = 0., m = 0.; for (int i = 0; i < 2; i++) { vec2 g = p * 1.9 + .5 * float(i), c = floor(g), l = (g - c - .5) / 1.9, h = hash22(c + 37. * float(i)) * 61.; float w = (.5 - abs(l.x) * 1.9) * (.5 - abs(l.y) * 1.9) + 1e-4; w *= w; l = vec2(dot(l, vec2(-v.y, v.x)), dot(l, v) * k); s += w * dot(a, vec2(vnoise(l * F.x + h), vnoise(l * F.y + h.yx)) - .5); m += w; }
    return s / m;
}
vec3 lawnSurface(vec4 c, float hgt, float dist, vec3 V, vec3 gN, vec3 tint, inout vec3 N, inout float rough, inout float ao, inout float sunVis) {
    vec2 p = vP.xy, ew = lawnEdge(p); float a1 = dist / (min(uProj[1][1], 1.664) * PIXH * .5);
    // Tufts stand up: seen at a flat angle each hides what lies behind it. Beyond the blades the pattern lay flat like a printed carpet and was drawn out into level streaks, and one saw the line where the blades end. So each point shows the turf where the ray meets a tuft of up to 4 cm; it fades where a pixel takes in more than a tuft.
    float tuft_ = smoothstep(3., 7.5, dist) * (1. - smoothstep(.12, .45, a1 / max(dot(V, gN), .04))); if (tuft_ > 0. && V.z > .02) p += V.xy / max(V.z, .07) * (((vnoise(p * 19. + 3.) - .5) * .6 + (vnoise(p * 41. + 17.) - .5) * .4) * .075 * tuft_);
    Turf T = turf(p, ew); float de = lawnFar(dist), w = uGrass.y * smoothstep(uGrass.z * .80, uGrass.z * .30, de) * (1. - T.bare), L = clamp(c.g / .098, .2, 2.4), old = c.r / max(c.g, 1e-3) - .80, look = sat(dot(V, gN));      // the scan gives each blade's brightness, and by its redness whether it is dead
    float px = dist / (min(uProj[1][1], 1.664) * PIXH * .5) / max(look, .06), g1 = 1. - smoothstep(.05, .30, px), g2 = 1. - smoothstep(.2, 1.2, px); float t1 = (vnoise(p * 7.3) - .5) * g1, t2 = (vnoise(p * vec2(1.9, 2.3) + 40.) - .5) * g2, up = 0.;
    float side = px * max(look, .06); if (w < .97 && side < .09) {      // turf has grain at every size, the finer the stronger: .43 of its mean at 3 cm, .13 at 10, .06 at 40 (July film). So the tufts are drawn as fine as the picture can hold, some two and a half pixels across, from the edge of the blades to 25 m and beyond
        float o = log2(clamp(.54 / side, 5., 90.)), s0 = floor(o), f = o - s0; vec2 F = exp2(vec2(s0 + 1., s0)); up = (1. - w) * tufts(p, normalize(V.xy + 1e-5), look / (look + .80), F, .85 * TUFTY * sqrt(vec2(f, 1. - f)) * pow(min(F / 33., 1.), vec2(.85))); up = exp(up) - 1.; }      // side: how wide a pixel is there, across; near by, where the blades have only just ended, no stronger than they are
    vec3 near = mix(T.live * .80, T.straw * .62, sat(T.dry * .9 + .10 + old * 1.3)) * pow(L, .85) * 1.08;
    vec3 far = mix(T.live * 1.02, T.straw * .84, sat(T.dry * (.86 + .14 * look) + .25 * old * g1)) * pow(L, .45) * (1. + .28 * t1 + .22 * t2 + up);
    float deep = w * (1. - .92 * smoothstep(1.1, 4.6, de)) * (1. - smoothstep(5., 10., de)); vec3 a = mix(far * (1. - .05 * w), near, deep); a = mix(a, SOIL * (.55 + .5 * L) * (1. + .3 * t1), T.bare * .85); a = mix(a, SOIL * .8, .7 * smoothstep(.045, .0, ew.x));
    N = normalize(mix(N, gN, .55 * (1. - w))); rough = mix(.80, .92, w); ao *= mix(mix(.72, .95, w), .62 + .25 * T.dry, deep); sunVis *= mix(mix(.88, .56, w) * canopySun(V, gN), (.34 + .35 * T.dry) * youngSun(V), deep); a *= grazed(V, gN); return a * mix(vec3(dot(tint, vec3(.3, .6, .1))), tint, .6);
}
#ifndef INST
// Grass and low herbs that come up through the litter on the slopes of the parks: the lawn's calendar and colours, without its blades. g: how much of the ground they cover here
void slopeGrass(float g, float hgt, float dist, vec3 V, vec3 gN, inout vec3 alb, inout float ao, inout float sunVis) {
    alb = mix(vec3(dot(alb, vec3(.3, .6, .1))) * vec3(1.10, .97, .80), alb, .42);      // the floor of a real wood is grey-brown, not red
    vec2 p = vP.xy; float tr = lawnEdge(p).y; if (tr > .2) { tr = smoothstep(.45, .85, tr + .40 * (vnoise(p * 3.1) - .5)) * smoothstep(.5, .7, gN.z); g *= 1. - tr; alb = mix(alb, SOIL * (1.25 + .5 * vnoise(p * 7.7)), .88 * tr); }      // a trodden side path
    g *= smoothstep(.48, .70, gN.z); float n = vnoise(p * .83 + 5.) * .40 + vnoise(p * 2.9 + 31.) * .34 + vnoise(p * 11.3) * .26, k = smoothstep(.0, .22, g * mix(.80, 1.15, GRASSY) - .10 - n * .62); if (k < .01) return;
    vec4 c = texture(uAlb, vec3(p * .59, 16.)); Turf T = turf(p, vec2(2., .30)); float L = clamp(c.g / .098, .3, 2.2), old = c.r / max(c.g, 1e-3) - .80;
    vec3 a = mix(T.live * vec3(.96, .90, .94), T.straw * .84, sat(T.dry * .72 + .08 + .22 * old)) * pow(L, .55) * (1. + .34 * (vnoise(p * 7.3) - .5)); a = mix(a, SOIL * (.55 + .5 * L), T.bare * .6) * mix(.45, 1., GRASSY) /* flattened and full of shade in winter, no brighter than the mown grass beside it */; alb = mix(alb, a, k * .94); ao = min(1., ao / mix(1., .45 + .55 * smoothstep(.05, .75, hgt), k * smoothstep(45., 22., dist))) /* the hollows between the leaves are full of grass */; sunVis = mix(sunVis, .88 * canopySun(V, gN), k);
}
// A mason starts every course with a whole brick at the corner; the bond as laid by brickPick would end there in slivers. The last brick of a course runs from the first
// joint at least 5 cm away up to the edge itself, takes the face of a stretcher or a header, whichever fits, and has no mortar on its outer end. Slim piers: whole bricks
// throughout, breaking joint course by course. ed: metres to the edges at +T and -T. Returns the move on the sheet.
vec2 quoin(vec2 st, float inv, vec2 bond, vec2 ed, inout vec2 id, inout float tone) {
    float kd = floor(bond.y * .01), C = bond.y - kd * 100., P = bond.x, r = floor(st.y * C), pm = 1. / (P * inv), W = ed.x + ed.y, s = ed.x < ed.y ? 1. : -1., e = min(ed.x, ed.y), L, t, k = 0., n; bool in0 = false, in1 = true;
    if (W < .52) { n = ceil(W / .235); float off = n > 1.5 ? .5 * mod(r, 2.) : 0., q = clamp(ed.y / W, 0., .9999) * n + off; k = floor(q); float lo = max(0., k - off), hi = min(n, k + 1. - off); L = (hi - lo) / n * W; t = (q - off - lo) / n * W; in0 = lo > 0.; in1 = hi < n; s = 1.; }
    else {
        float ph = .5 * mod(r, 2.), xe = (st.x + s * e * inv) * P - ph, y = xe - s * .05 / pm, c = floor(y), f = y - c, b = kd < 1.5 ? .6667 : kd > 2.5 && mod(r, 6.) > 4.5 ? .5 : 0.;
        float j = s > 0. ? c + (b > 0. && f >= b ? b : 0.) : (b > 0. && f <= b ? c + b : c + 1.), x = st.x * P - ph; if ((x - j) * s < 0.) return vec2(0.);
        L = (xe - j) * s * pm; t = clamp((x - j) * s * pm, 0., L); if (L > .225) { L *= .5; k = step(L, t); t -= k * L; } in0 = true; in1 = k < .5 && abs((xe - j) * s * pm - L) > .001; id = vec2(floor(j) * 2. + 40. * s + k * 2., r);
    }
    if (W < .52) id = vec2(floor(id.x * .02) + k * 2., r);
    bool hdr = L < .15; vec2 h = hash22(id + 31.7); float dr = kd > 2.5 ? floor(h.y * C / 6.) * 6. + (hdr ? 5. : floor(fract(h.y * 57.) * 4.99)) : floor(h.y * C), ul = kd < 1.5 ? (hdr ? .3333 : .6667) : hdr ? .5 : 1., hj = min(.0045 / pm, ul * .2), a = in0 ? 0. : hj, z = in1 ? ul : ul - hj, u = mix(a, z, t / L);
    if (s < 0.) u = ul - u; tone = hash12(id + 7.3) - .5; vec2 to = vec2(floor(h.x * P) + .5 * mod(dr, 2.) + (kd < 1.5 && hdr ? .6667 : 0.) + u, dr + fract(st.y * C)); return vec2(to.x / P, to.y / C) - st;
}
// Outside corners. Near an edge of its face the wall is the overlap of two displaced surfaces, this one and its neighbour round the corner, whose courses run on
// at the same height. The eye's ray is followed into it: through the joints, a small round and chips, and out into the open where nothing is left (false).
// p: depth below the face, e: distance from the edge, both in metres.
struct Cut { vec2 o; vec3 N; float p; float h; float b; };
// Now and then a piece is knocked out of an arris: how deep it is here (metres). al: place along the edge, sd: number of the edge
float biteOf(float al, float sd) { float q = al / 1.3 + sd * .37, i = floor(q); vec2 h = hash22(vec2(i, sd + 3.)); if (h.x > .17) return 0.; float k = h.y * h.y, L = .012 + .050 * k, x = (q - i - .15 - .7 * fract(h.x * 91.)) * 1.3 / L; if (abs(x) > 1.) return 0.; return (.005 + .021 * k) * sqrt(1. - x * x) * (.55 + .8 * vnoise(vec2(al * 95., sd))); }
bool cornerCut(vec2 st, float inv, float layer, float depth, float fe, vec3 T, vec3 B, vec3 N, vec3 vt, vec2 jd, bool ashlar, float jit, float chips, inout Cut c, out bool on) {
    on = false; c.b = 0.; { bool tb = min(gEd.x, gEd.y) > min(gEd.z, gEd.w); vec3 d = tb ? T : B, E = vP + (tb ? B * (gEd.z < gEd.w ? gEd.z : -gEd.w) : T * (gEd.x < gEd.y ? gEd.x : -gEd.y)); d *= dot(d, vec3(.61, .53, .59)) < 0. ? -1. : 1.; float al = dot(E, d); c.b = biteOf(al, dot(floor((E - d * al) * 3. + .013), vec3(1., 7., 13.))) * chips * fe; }
    float D = max(max(depth, .012) * fe, c.b); vec2 sl = -vt.xy / max(vt.z, .07); float e0 = min(min(gEd.x, gEd.y), min(gEd.z, gEd.w)); if (e0 > D * length(sl) + D) return true; on = true;
    float at = dot(vP, B), ax = dot(vP, T), p = 0., pp = 0., r = .003, dA = 0., dB = 0., e = e0; vec2 o = vec2(0.); vec3 O = T; bool hit = false; const int M = 18;
    for (int i = 0; i < M + 4; i++) {
        if (i >= M) { if (!hit) break; p = (p + pp) * .5; } else p = D * (float(i) + jit) / float(M);
        o = sl * p; vec4 d = gEd + vec4(-o.x, o.x, -o.y, o.y); bool tb = min(d.x, d.y) > min(d.z, d.w); float s; if (!tb) { s = d.x < d.y ? 1. : -1.; e = min(d.x, d.y); O = T * s; } else { s = d.z < d.w ? 1. : -1.; e = min(d.z, d.w); O = B * s; } if (e < 0.) return false;
        float al = tb ? ax + o.x : at + o.y; r = (.0025 + .006 * smoothstep(.70, .95, vnoise(vec2(al * 13., ax * .7 + at * .3 * float(tb)))) + .002 * vnoise(vec2(al * 70., 3.))) * fe; r = max(r, c.b); dA = dB = 0.;
        if (depth > 0.) { vec2 q = st + o * inv, w = (tb ? vec2(0., s) : vec2(s, 0.)) * inv; dA = depth * fe * (1. - textureLod(uAlb, vec3(q, layer), 0.).a); dB = depth * fe * (1. - max(textureLod(uAlb, vec3(q + w * (e - .018), layer), 0.).a, textureLod(uAlb, vec3(q + w * (e - (tb ? .030 : .055)), layer), 0.).a)); }
        if (ashlar) dB += .006 * fe * (1. - smoothstep(.0015, .006, abs(tb ? jd.x : jd.y)));
        bool solid = p >= dA && e >= dB && !(p < r && e < r && length(vec2(r - p, r - e)) > r);
        if (i < M) { if (solid) { hit = true; if (i == 0) i = M; else i = M - 1; } else pp = p; } else if (!solid) { pp = p; p = p; }
    }
    c.o = o * inv; c.p = p; c.h = depth > 0. ? 1. - dA / (depth * fe + 1e-6) : 1.; c.N = vec3(0.); if (p < r * 1.1 && e < r * 1.1) c.N = normalize(N * max(r - p, 0.) + O * max(r - e, 0.) + N * 1e-4); else if (p - dA > .0012 && e - dB < .0016) c.N = O; return true;
}
#endif
// burlap: slack folds that run round the roll, small creases between them (height in metres)
float crinkle(vec2 q) {      // relief of the hedge film in metres; q: along it, up from its foot (top about .72), a stake every 2.2 m
    float k = floor(q.x / 2.2 + .5), dx = q.x - k * 2.2, dy = .75 - q.y, r = length(vec2(dx, dy)), a = atan(dx, dy + .04); float h = .016 * exp(-1.5 * r) * pow(1. - abs(2. * vnoise(vec2(a * 4.6 + k * 7.3, r * .8 + k)) - 1.), 3.) * smoothstep(.02, .15, r);
    vec2 w = q + .14 * vec2(vnoise(q * 1.7), vnoise(q * 1.7 + 9.)); h += .015 * pow(1. - abs(2. * vnoise(vec2(w.x * .9, (w.y + .10 * cos(dx * 2.856)) * 6.5) + 3.) - 1.), 3.);
    vec2 c = w * vec2(4.5, 9.); return h + .0038 * pow(1. - abs(2. * vnoise(c) - 1.), 2.) + .0009 * pow(1. - abs(2. * vnoise(c * 3.1 + 4.) - 1.), 2.);
}
float folds(vec2 q) { q += .10 * vec2(vnoise(q * 3.1), vnoise(q * 3.1 + 7.)); return .016 * pow(1. - abs(2. * vnoise(q * vec2(5.5, 1.5)) - 1.), 4.) + .006 * pow(1. - abs(2. * vnoise(q * vec2(13., 4.) + 5.) - 1.), 3.) + .003 * vnoise(q * 31.); }
#include "deck.glsl"
#include "bark.glsl"
#include "edges.glsl"
// The rim of the asphalt walks of Morningside Park (parkWay). On both sides lies a strip of concrete twelve centimetres wide, flush with them, here and there none. Feet and rain have broken the asphalt off in bites, a finger deep at the
// strip and up to a hand where earth follows, and the bed of earth and stones comes out; along it runs a crack, and what lies outside of it has parted into pieces and sunk. Whole stretches are sound. d: metres to what follows
void parkRim(vec2 p, float px, float d, bool strip, inout vec3 alb, inout float rough, inout float ao) {
    float near = smoothstep(.055, .018, px), n0 = vnoise(p * .43 + 61.), n1 = vnoise(p * 2.3 + 17.), n2 = vnoise(p * 7.1 + 3.), n3 = vnoise(p * 23. + 9.), bad = smoothstep(.34, .66, n0 * .6 + n1 * .4), wide = strip ? .55 : 1.;
    float e = d - ((strip ? .003 : .012) + wide * bad * (.030 + .19 * smoothstep(.42, .80, n1 * .55 + n2 * .45)) + wide * .025 * (n2 - .5) + bad * .030 * (n3 - .5) + .022 * wide * (vnoise(p.yx * 47. + 5.) - .5));      // e < 0: broken away
    float crack = .13 + .16 * vnoise(p * .9 + 33.) + .05 * (n2 - .5), k = bad * near, w = max(.004 + .007 * n3, .5 * px);
    alb *= 1. - .16 * k * smoothstep(crack + .02, crack - .02, d);      // sunk and dirty outside of the crack
    alb *= 1. - .62 * k * smoothstep(w + px, w * .4, abs(d - crack)) * smoothstep(.30, .45, vnoise(p * 1.3 + 71.)) * min(1., .012 / px);
    if (d < crack && k > .1) { vec2 u = p / .17 + .5 * vec2(n2, n1), id = floor(u), f = u - id; float a = 9., b = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(x, y), v = o + .15 + .7 * hash22(id + o + 77.) - f; float l = length(v); if (l < a) { b = a; a = l; } else b = min(b, l); } alb *= 1. - .50 * k * smoothstep(.10, .02, b - a) * smoothstep(.02, .012, px); }
    alb *= 1. + .28 * near * smoothstep(.045, .010, e) * smoothstep(.35, .65, n3);      // the stones stand bare next to the break
    float gone = clamp(.5 - e / max(px, .004), 0., 1.) * near; vec3 bed = mix(vec3(.062, .050, .037), vec3(.105, .088, .066), n2) * (.62 + .45 * vnoise(p * 61.)); bed = mix(bed, vec3(.17, .16, .145) * (.6 + .8 * hash12(floor(p * 53.))), crumbs(p * .7, .75, px)); if (strip) bed = mix(bed, vec3(.060, .072, .026) * (.7 + .6 * n3), .7 * smoothstep(.52, .68, vnoise(p * 3.1 + 81.)) * smoothstep(.35, .6, n3));      // moss and small weeds in the joint
    float shade = smoothstep(-.022, -.002, e); alb = mix(alb, bed * (1. - .45 * shade), gone); ao *= 1. - .30 * gone * shade; rough = mix(rough, .95, gone);
}
// The strip itself: chipped along both arrises, cracked across every step or two, and for whole lengths the earth of the slope has crept over it, wholly or in tongues. o: metres to the earth on its outer side
void parkStrip(vec2 p, float px, float o, inout vec3 alb, inout float rough, inout float ao) {
    float near = smoothstep(.055, .018, px), n1 = vnoise(p * 1.7 + 7.), n2 = vnoise(p * 6.3 + 13.), n3 = vnoise(p * 21. + 2.), much = smoothstep(.38, .66, vnoise(p * .31 + 19.) * .65 + .35 * n1); alb *= 1. - .22 * smoothstep(.3, .7, n2) * (.5 + .5 * n1);
    vec2 u = p / .85 + .3 * n1, id = floor(u), f = u - id; float a = 9., b = 9.; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 q = vec2(x, y), v = q + .15 + .7 * hash22(id + q + 43.) - f; float l = length(v); if (l < a) { b = a; a = l; } else b = min(b, l); } alb *= 1. - .55 * near * smoothstep(.012 + px, .003, (b - a) * .42 + .006 * n3) * min(1., .010 / px);
    float e = o - (.17 * much + .055 * (n2 - .5) + .030 * (n3 - .5) - .012), c = clamp(.5 - e / max(px, .006), 0., 1.) * near; c = max(c, .5 * near * much * smoothstep(.05, .0, e) * n3); vec3 earth = mix(vec3(.060, .046, .032), vec3(.098, .078, .055), n2) * (.65 + .5 * vnoise(p * 67.)); earth = mix(earth, vec3(.070, .080, .030), .5 * smoothstep(.55, .72, n1) * smoothstep(.4, .6, n3)); alb = mix(alb, earth, c); rough = mix(rough, .95, c); ao *= 1. - .15 * smoothstep(.03, .0, abs(e)) * near;
}
#include "fountain.glsl"
#ifndef INST
#include "windscreen.glsl"
#endif
#include "schist.glsl"
#ifdef INST
// tables and chairs outdoors (area_tables.cpp). Powder coat: black and smooth, a little dust and the marks of dried drops on the flats, scuffs, splashed feet
void tableCoat(vec3 tint, float dist, vec3 gN, inout vec3 alb, inout vec3 N, inout float rough) {
    vec3 q = vL + vI.z * 17.; float up = smoothstep(.55, .95, vLN.z), n = vnoise(q.xy * 9. + q.z * 5.), n2 = vnoise(q.xy * 2.3 + 11.), near = 1. - smoothstep(.003, .012, dist * .0005), dust = up * smoothstep(.36, .80, n * .55 + n2 * .45), sc = smoothstep(.84, .90, vnoise(vec2(q.x + q.z * .7, q.y - q.z * .7) * 58.) * .5 + vnoise(q.yx * 7. + q.z * 4.) * .5) * near;
    N = gN; alb = vec3(.0115, .0118, .0130) * tint + vec3(.0060, .0056, .0050) * dust; alb = mix(alb, vec3(.075, .064, .050), .30 * smoothstep(.17, .0, vL.z) * (.3 + .7 * n)); alb = mix(alb, vec3(.105, .088, .070), .5 * sc); rough = tint.g < .9 ? .44 : mix(.17 + .05 * n + .16 * sc, .076, up);      // the tops mirror cleanly: under .08 ssr.frag sends one straight ray and does not sparkle
}
// boards gone silver: grain along the piece (local y) on every side, dark checks, darker ends and arrises
void tableBoards(float layer, vec3 tint, float dist, inout vec3 alb, inout vec3 N, vec3 gN, inout float rough) {
    bool flat_ = abs(vLN.z) > .6, end = abs(vLN.y) > .7; vec2 u = vec2(flat_ ? vL.x : vL.z + sign(vLN.x) * .7, vL.y) + vec2(vI.z * 3.7, vI.z * 11.); if (end) u = vec2(vL.x, vL.z * .3); float f = 1. - smoothstep(.002, .010, dist * .0005);
    vec4 c = textureGrad(uAlb, vec3(u, layer), dFdx(u), dFdy(u)); float g = vnoise(vec2(u.x * 150., u.y * 4.)), g2 = vnoise(vec2(u.x * 31., u.y * 1.1)), ck = smoothstep(.24, .08, vnoise(vec2(u.x * 170., u.y * 1.9))) * smoothstep(.35, .7, g2);
    alb = tint * .345 * mix(1., pow(dot(c.rgb, vec3(.3, .59, .11)) / .061, 1.), .55) * mix(vec3(.74, .77, .84), vec3(1.10, 1.06, 1.02), g2) * mix(1., (.86 + .28 * g) * (1. - .5 * ck), f) * (end ? .62 : flat_ ? 1. : .72); N = normalize(mix(N, gN, .5)); rough = .80;
}
#if KIND == 0
#include "pedestal.glsl"
#endif
#endif
#include "litter.glsl"
#include "leaf.glsl"
#include "silt.glsl"
#include "knocks.glsl"
// share of the fallen leaves that is left on paving: people and brooms clear the open walk and the wind heaps the rest up at the foot of kerbs and walls (oct23 2222: a drift of 20 to 40 cm, one leaf to some three square metres in
// the open); under a tree that is shedding the bricks lie half covered even where people walk (John Jay, 3 November 2026)
float swept(vec2 p, float d, float h) {
#ifndef INST
    float drift = h > .04 ? smoothstep(.08 + .40 * vnoise(p * .9), .03, d + .10 * (vnoise(p * 4.3) - .5)) : 0., walk = uSiltR.z > 0. ? min(textureLod(uSilt, (p - uSiltR.xy) * uSiltR.zw, 0.).b / .7, 1.) : 0.; float glued = sat(WET); return mix(mix(mix(.03, mix(.75, .22, smoothstep(.05, .50, lying(p))) * (1. - .5 * walk), glued), mix(.62, .75, glued), smoothstep(.28 - .10 * glued, .70 - .10 * glued, lying(p)) * (1. - .7 * walk)), 3.5, drift);      // in the rain leaves stick where they fall, no broom and no wind takes them (deck before Pupin, 6 November 2026)
#else
    return .03;
#endif
}
// What is cut away is thrown away at the end of main, unless nothing below asks how far neighbouring pixels differ (dFdx, fwidth, texture): after a discard the answer is undefined, and some drivers draw a rim of wrong pixels in blocks of two
bool gone = false;
#ifdef INST
// a dead leaf on its curled sheet: cut to its outline, brown from the edge inwards, the ribs pale with a line of shade beside them, the blade puckered between them
void fallenSheet(vec2 uv, float h, vec3 tint, float dist, inout vec3 alb, inout vec3 N, inout float rough) {
    int kind = int(uv.x / 8. + .5) - 1; vec2 e = vec2(uv.x - 8. * float(kind + 1), uv.y); float w = max(fwidth(e.x) + fwidth(e.y), .002); if (kind > 4) h = fract(h + .381966 * float(kind - 4)); vec3 l = dryLeaf(e, kind, h); /* the relief is measured before anything is cut away: after a discard the differences between pixels are undefined, and the leaves near by came out dark and in blocks */ float fine = smoothstep(.10, .03, w), g = .0011 * (l.y + .7 * vnoise(e * 6. + h * 31.)) * fine; vec3 a = dFdx(vP), b = dFdy(vP), r1 = cross(b, N), r2 = cross(N, a); float k = dot(a, r1); vec3 G = sign(k) * (dFdx(g) * r1 + dFdy(g) * r2); if (l.x > w * (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) - .5) * .7) gone = true;
    float spots = vnoise(e * 8. + h * 90.), old = hash11(h * 53. + 2.); alb = tint * (.80 + .36 * vnoise(e * 2.6 + h * 40.)); alb = mix(alb, alb * vec3(.56, .46, .42), smoothstep(-.24, -.01, l.x) * (.25 + .6 * old)); alb = mix(alb, alb * vec3(.50, .42, .40), smoothstep(.70, .86, spots) * .75 * fine);
    alb *= 1. + fine * (.46 * l.y - .13 * (1. - l.y)); alb *= mix(vec3(1.), mix(vec3(.74, .66, .60), vec3(1.14, 1.10, 1.), vnoise(e * 4.3 + h * 71.)), .6 * fine); if (l.z > .5) alb = mix(alb, vec3(.17, .105, .050), .55); if (!gl_FrontFacing) alb = mix(alb, vec3(dot(alb, vec3(.4, .5, .1))) * vec3(1.08, 1., .90), .30) * 1.10; rough = .74;
    N = normalize(abs(k) * N - G * .8);
}
#endif
void main() {
#ifdef NO_SURFACE
    o0 = vec4(.4, .4, .4, vE.z); o1 = vec4(octEnc(normalize(vN)), .8, 0.); o2 = vec4(0., 0., 0., 1.); return;
#endif
#ifdef SHARE      // a triangle that another program draws goes at once, and all of it, for vMat is flat (it has to stay so: a pixel gone beside one that stays would leave that one's dFdx undefined). Only the program of what creeps over its neighbours has to work out first where that is (below)
    #define OWN(m) (((m < 32 ? CM0 : m < 64 ? CM1 : m < 96 ? CM2 : CM3) >> uint(m & 31) & 1u) != 0u)
    if (!(CSWAP > 0 && HAS(LAWN)) && !OWN(vMat)) discard;
#endif
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); bool back = !gl_FrontFacing && uKind == 0; if (back) N = -N;
#ifndef INST
    bvec4 inner = lessThan(vEd, vec4(0.)); gEd = back ? vec4(1000.) : mix(vEd, vec4(1000.), inner); gIn = back ? vec4(99.) : mix(vec4(99.), -vEd, inner);
#if DMIN < 34 && CCUT && !defined(NO_CORNERS)
    if (back) {      // seen through the strip that cornerCut took off the edge of its neighbour, the inside of this face would draw a black line along every arris: there it is taken off too
        vec4 q = mix(vEd, vec4(1000.), inner); float e = min(min(q.x, q.y), min(q.z, q.w)); if (e < .07 && gl_FragCoord.w > 1. / 34.) {
            vec3 n0 = normalize(vN), T = abs(n0.z) > .72 ? normalize(vec3(1, 0, 0) - n0 * n0.x) : normalize(vec3(-n0.y, n0.x, 0.)), B = cross(n0, T); if (n0.z < -.72) B = -B; bool tb = min(q.x, q.y) > min(q.z, q.w); vec3 d = tb ? T : B, E = vP + (tb ? B * (q.z < q.w ? q.z : -q.w) : T * (q.x < q.y ? q.x : -q.y)); d *= dot(d, vec3(.61, .53, .59)) < 0. ? -1. : 1.; float al = dot(E, d); if (e < max(.015, vMat == STEPM || vMat == STEPPINK ? 0. : 1.1 * biteOf(al, dot(floor((E - d * al) * 3. + .013), vec3(1., 7., 13.))))) gone = true; }
    }
#endif
#endif
#if KIND == 1 && defined(INST)
    if (uKind == 1 && vMat == PLASTIC) {      // snow on a hedge near by (snowOn in area_hedges.cpp). It ends in a ragged rim
        float dist0 = length(uCam.xyz - vP); if (vE.y < -.040 + .020 * vnoise(vP.xy * 23. + vP.z * 11.)) discard;      // vE.y: what is left of it (gbuffer.vert)
        vec2 q = vP.xy * 9. + vP.z * 5., e = vec2(.4, 0.); vec3 n = normalize(normalize(vN) + .16 * vec3(vnoise(q) - vnoise(q + e.xy), vnoise(q) - vnoise(q + e.yx), 0.) + .22 * smoothstep(14., 5., dist0) * vec3(vnoise(q * 6.) - vnoise(q * 6. + e.xy), vnoise(q * 6.) - vnoise(q * 6. + e.yx), 0.)); o0 = vec4(sqrt(vec3(.82, .84, .87)), 1.); o1 = vec4(octEnc(n), .8, 0.); o2 = vec4(0., 0., 0., 1.); return; }
#endif
    float dist = length(uCam.xyz - vP) * NEARER; vec3 gN = N; int mat = vMat; vec3 emit = vec3(0); float ao = vE.z, cls = 0.; vec3 alb; float rough, metal = 0., sunVis = 1.;
    vec3 tint = vC.rgb * vC.rgb * (vC.rgb * .3 + .7);      // approx sRGB to linear
#ifndef INST
    Rim rim; Foot foot; foot.d = 9.; foot.h = 0.; vec3 ex = dFdx(vP), ey = dFdy(vP); float epx = max(length(ex), length(ey)) * .7 + 1e-4; vec2 euv = vUV; bool level = gN.z > .8, edgy = BORDERS && DMIN < 90 && NEARBY && (level || abs(gN.z) < .4) && epx < .06 && UPTO(90.); if (edgy) { edgesAt(vP, mat, level, rim, foot); if (CSWAP > 0 && level) edgeSwap(mat, tint, euv, vP.xy, rim); edgy = min(rim.d, foot.d) < 1.; }      // edges.glsl
#endif
#ifdef SHARE      // one of several programs that draw the same thing: what the others know is theirs (matclass.cpp, shares)
    if (CSWAP > 0 && !OWN(mat)) discard;
#endif
    if (uKind == 1 && inRoom(vP)) gone = true;
    // Wood thinner than a pixel is drawn a pixel wide (gbuffer.vert) and has to give back what is too much. Shoots do so by going one after the other, whole, by their rank. But trunks and limbs (the two lowest swings of trees.cpp, and 255: what goes on
    // above a modelled fork) bear others and have a rank of their own, so one of them went while what grows on it stayed, and that hung in the air. They fade instead, each along its whole length, and none goes: in a headset by samples of the pixel, at least one
    bool limb = uKind == 1 && vC.a < 1. && (mat >= BARKP && mat <= BARKS || mat == BARKSH) && (vE.x > .998 || vE.y < .4 && abs(vE.x * 255. - 128.) > .5);
#if KIND == 1
#if defined(DIRECT) && defined(COVERS)
    if (limb) { if (vC.a < .9) /* 1 comes here as a hair less */ { gCov = max(vC.a, .25); gRank = fract(floor(vE.x * 255. + .5) * .618 + .5) * .998; } } else
#endif
    if (uKind == 1 && vC.a < 1.) { float e = floor(vE.x * 255. + .5); if ((limb ? fract(strand(.5, 1.) + e * .618) /* each its own pixels, or those behind one another would all fall into the same gaps */ : e == 128. || (e == 127. && mat == LEAFM) ? strand(.5, 1.) /* bulbs, stalks and the like have no rank: they fade */ : strand(clamp((e + .5) / 256., .004, .98), mix(.25, .85, smoothstep(.75, .25, vC.a)) /* a shoot fades towards its tip: kept whole or not at all it ended as a blunt black rod */)) > vC.a) discard; }
#endif
#if KIND == 2
    if (uKind == 2) {                                       // leaf cards
        float layer = float(mat); vec2 ts = vUV * 1024., du = dFdx(vUV), dv = dFdy(vUV); float layer0 = layer; bool twigs = mat == 8 || mat == 9, few = false; float px = 1.; if (twigs) { px = twigStep(dFdx(ts), dFdy(ts)); few = twigFar(layer, px, ign(floor(gl_FragCoord.xy * .5) + 5.588 * mod(FRAME, 64.))); if (few) layer = 9.; } vec4 t = textureGrad(uLeaf, vec3(vUV, layer), du * (twigs ? .25 : 1.), dv * (twigs ? .25 : 1.)); float a = t.a; vec3 dx = dFdx(vP), dy = dFdy(vP);      // taken before anything is discarded: afterwards they are undefined, and some drivers then draw leaves in blocks of two pixels
        float lod = max(0., .5 * log2(max(dot(dFdx(ts), dFdx(ts)), dot(dFdy(ts), dFdy(ts))))); bool crown = mat < 3 || mat == 10 || (mat > 26 && mat < 33); a *= 1. + lod * .22; if (mat == 33 && vUV.y < .5) { t = textureGrad(uLeaf, vec3(vUV, layer), du * .5, dv * .5); a = t.a * (1. - .05 * min(lod, 4.)); }      // single shoots of yew keep their needles apart as long as a needle is as wide as a pixel
        if (twigs) {                                     // the finest bare twigs: twig.glsl
            float d = twigDist(t, layer, few); vec4 q = twigOf(t, layer, few, d, px, twigAcross(d, dFdx(d), dFdy(d), dFdx(ts), dFdy(ts))); vec2 slope = vec2(dFdx(q.z), dFdy(q.z)); if (inRoom(vP)) discard;
            if (uVeil > 0.) q.x *= 1. - twigVeil(layer0, px); else if (few) { vec4 c0 = uPrevVP * vec4(vP, 1.), c1 = uCurVP * vec4(vP, 1.); q.x *= twigCards(layer, px, vE.x, length((c1.xy / c1.w - c0.xy / c0.w) * uRes.xy) * .5); }
            if (!twigStands(q, vE.w * smoothstep(.04, .22, abs(dot(normalize(cross(dx, dy)), V))), fract(ign(gl_FragCoord.xy) + .618034 * mod(FRAME, 64.)))) discard;      // the noise runs through evenly at every pixel, or pale tips show it as a net; a card seen from its edge would be one dark line
            N = twigRound(N, V, dx * slope.x + dy * slope.y, q); t.rgb = twigTone(q.y);
            o0 = vec4(sqrt(sat3(pow(t.rgb, vec3(2.2)) * tint * 1.45)), ao); o1 = vec4(octEnc(N), .8, 0); o2 = vec4(0, 0, 0, .35); return;      // round shoots: most of what the eye sees of each lies in its own shade
        }
        if (inRoom(vP)) discard; float far = smoothstep(1.4, 3.4, lod); vec2 cell = floor(ts / exp2(floor(lod + .5))) + floor(vE.x * 255. + .5) * 3.7 + vI.z * 71.;       // crowns: a grain as large as the pixel and fixed to the spray decides where the picture blurs, so an outline breaks up into single leaves and keeps its density at every distance
        if (mat == 10) t.a *= 1. + .35 * far;      // far boughs cover more than their picture does: a quarter fewer cards for the same crown
        if (crown ? t.a <= mix(.45, strand(hash12(cell), .45), far) : a < mix(.32, .62, ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)))) discard;
        if (crown || mat == 5) { if (abs(dot(normalize(cross(dx, dy)), V)) < (crown ? mix(.05, .16, far) + mix(.12, .20, far) * (lod > 1.5 ? strand(hash12(cell + 5.7), .6) : ign(gl_FragCoord.yx + 5.588 * mod(FRAME, 64.) + 17.)) : .04 + .34 * ign(gl_FragCoord.yx + 5.588 * mod(FRAME, 64.) + 17.))) discard;      // a card seen from its edge shows leaves drawn out to needles: it fades
        }
        float gloss = .62, own = 0., lets = 1.; if (mat > 14 || crown) {                    // twigs modelled leaf by leaf (tools/cook_shrub_twigs.py): each leaf turns its own way and shines as it should; far off the sheen of many leaves runs together
            vec4 q4 = textureGrad(uLeaf, vec3(vUV, crown ? mat == 10 ? 26. : mat > 26 ? layer + 3. : layer + 23. : mat == 41 ? 42. : mat > 32 ? layer + 3. : layer + 4.), du, dv); if (crown) { own = q4.a; if (vC.a < .995 && mix(own, hash12(cell + 1.3), far) > vC.a) discard; }      // single leaves fall
            lets = q4.a; vec3 q = q4.xyz, Ng = normalize(cross(dx, dy)); float f = dot(Ng, V) < 0. ? -1. : 1.; Ng *= f;
            vec3 p2 = cross(dy, Ng), p1 = cross(Ng, dx), tx = (p2 * du.x + p1 * dv.x) * f, ty = (p2 * du.y + p1 * dv.y) * -f; float k = inversesqrt(max(max(dot(tx, tx), dot(ty, ty)), 1e-20)); q.xy = (q.xy * 2. - 1.) * (dot(cross(tx, ty), Ng) < 0. ? -1. : 1.); float z = sqrt(max(.04, 1. - dot(q.xy, q.xy))); N = normalize((tx * q.x + ty * q.y) * k * (crown ? mix(1.1, .45, far * (1. - LATE)) : 1.1) + normalize(mix(N, Ng, crown ? mix(.25, .12, far * (1. - LATE)) : .35)) * z); if (crown) N = normalize(N + (vec3(hash12(cell + 7.1), hash12(cell + 3.3), hash12(cell + 11.9)) - .5) * mix(1.25, .55, LATE) * far) /* where a leaf is a pixel wide each takes its own light: a bough that has one light all over looks like a single leaf a metre wide */; gloss = mix(q.z, max(q.z, .55), smoothstep(1.5, 4.5, lod));
        }
        if (mat > 10 || crown) { float nv = dot(N, V); if (nv < .15) N = normalize(N + V * (.15 - nv)); }
        if (mat == 4) t.rgb = mix(vec3(dot(t.rgb, vec3(.35, .5, .15))) * 1.15, t.rgb, .35);      // withered leaves: the hue is the tree's, not the picture's
        if (mat == 15 || mat == 16) { bool shorn = mat == 15 && vUV.x > .5 && vUV.y < .5; float leafy = shorn ? .028 : mat == 16 ? .024 : .050;      // a clipped skin farther off, balls of box and the broad-leaved evergreens too: its pictures blurred into smooth cushions with a dark rim, like cobbles. There they melt into one another, and a grain of shoots that is fixed in the world and no finer than the picture can hold runs over all of them
            float melt = smoothstep(.5, 1.9, lod) * (shorn ? 1. : .80), px = max(length(dx), length(dy)) /* taken before anything was discarded */, o = max(log2(px * 1.5 / leafy), 0.), k = floor(o), w = o - k; vec4 mean = textureLod(uLeaf, vec3(floor(vUV * 2.) * .5 + .25, layer), 6.); vec3 p = mat3(.36, .48, -.80, -.80, .60, 0., .48, .64, .60) * vP; p += .012 * sin(p.yzx * 61. + p.zxy * 23.) /* slanting and bent, or the grain stands in squares along the walls */; vec3 c0 = floor(p / (leafy * exp2(k))), c1 = floor(p / (2. * leafy * exp2(k)));
            float g0 = hash12(c0.xy + c0.z * 37.3), g1 = hash12(c1.xy + c1.z * 37.3), g = mix(g0, g1, w * w * (3. - 2. * w)) * .65 + hash12(floor(p.xy / .11) + floor(p.z / .11) * 17.7) * .35; float deep = 1. - smoothstep(.06, .25, px);
            t.rgb = mix(t.rgb, mean.rgb / max(mean.a, .3) * mix(1., .50 + .75 * g * g + .52 * g, deep), melt); N = normalize(N + (vec3(g0, g1, hash12(c0.zx + c0.y * 21.1)) - .5) * .9 * melt * deep);
        }
        vec3 pic = t.rgb; if (crown) t.rgb = mix(t.rgb, vec3(dot(t.rgb, vec3(.35, .5, .15))), smoothstep(1.2, 1.6, tint.r / tint.g));      // purple plums and red maples
        alb = pow(t.rgb, vec3(2.2)) * tint * (crown ? vec3(2.22, 1.93, 2.7) : vec3(1.5)); if (mat == 15 || mat == 16 || mat == 34 || (mat == 33 && (vUV.x < .5 || vUV.y < .5))) alb *= mix(vec3(1.), mat == 33 ? vec3(.90, 1.20, .86) : mat == 16 ? vec3(.78, 1.06, .66) : mix(vec3(.95, .98, .80), vec3(1.05, .97, .74), smoothstep(.52, .72, uYear.x)), SEASON) * mix(vec3(1.), vec3(.64, .62, .74), uHour.w * SUNNY);
        if (mat == 15 || mat == 16 || mat == 33 || mat == 34) { bool box = mat == 16 || (mat == 33 && vUV.x < .5 && vUV.y > .5); alb = mix(alb, vec3(mix(alb.r, alb.g * (box ? .56 : .76), .80), alb.g * (box ? .78 : .96), mix(alb.b, alb.g * (box ? .28 : .38), .7)), SEASON * smoothstep(.52, .66, uYear.x) * step(.66 * vIC.g, vIC.b)); }      // from August yew and box are one dull olive, without the gold of the young shoots, only the golden sorts keep theirs (300, 454, 472 and 1486 of the walk of early autumn)
        float dusk = smoothstep(.60, .70, uYear.x) * uHour.w * mix(.36 * SEASON, 1., SUNNY) /* under the clouds of October it was black too */; bool boxy = mat == 16 || (mat == 33 && vUV.x < .5 && vUV.y > .5); if ((mat == 15 || mat == 33 || mat == 34) && !boxy && min(vUV.x, vUV.y) < .5) { ao = mix(ao, 1., .92 * dusk); alb *= mix(vec3(1.), vec3(2.81, 2.90, 2.43), dusk); }      // clipped yew in the sun of autumn is dark green on its shaded side, not black: 2 per cent of sunlit brick (sept 458). In July the film has it black, and on grey days nothing was missing
        if (mat == 15 && min(vUV.x, vUV.y) > .5) alb *= 1.5;      // holly: its picture is half as light as the others of its sheet (sept 118, 142)
        // the frost browns the evergreens, by June they are green
        if ((mat == 15 && vUV.x > .5 && vUV.y < .5) || (mat == 33 && vUV.y < .5 && vIC.w == 0. /* set so by area_hedges.cpp */)) { bool skin = mat == 15; alb *= mix(skin ? vec3(.72, .98, 1.08) : vec3(1.), mix(skin ? vec3(.105, .180, .120) : vec3(.45, .46, .42), skin ? vec3(.40, .37, .42) : vec3(.54, .50, .56), smoothstep(.52, .70, uYear.x)), SEASON) * mix(1., (.30 + .70 * smoothstep(.45, .95, t.a)) * mix(1.25, 1., SEASON), sat(lod * .4 - .6)); /* at every season: the pale rims of the shoots made rosettes of them, row by row */ alb *= mix(vec3(1.), vec3(.44, .38, .52), SUNNY * uHour.w * smoothstep(.775, .85, uYear.x)); /* in the low sun of November the shorn yew is a dull olive, a third as light as the lawn before it (17 November 2026) */ float hot = SEASON * (1. - smoothstep(.52, .70, uYear.x)) * uHour.w; alb *= mix(vec3(1.), skin ? vec3(3.95, 4.4, 1.5) : vec3(2.7, 2.8, 1.05), hot); ao *= mix(1., skin ? .25 : .36, hot); /* in the sun of July three times as light as in the shade, and yellower green (2318): they shut the sky out of themselves, not the sun */ }      // clipped yew: deep green in July, greyed and paler by September (both films, 2318 and 1486); the picture of many shoots is redder than the single ones
        else if (mat == 16 || ((mat == 15 || mat == 33) && vUV.x < .5 && vUV.y > .5)) alb *= mix(1., .60, SEASON * max(1. - smoothstep(.52, .66, uYear.x), uHour.w * (1. - SUNNY)) /* and under cloud in autumn too: single balls glowed */);      // balls of box in July: a full middle green (2216)
        if ((mat == 16 || mat == 17) && SEASON < 1.) alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(3.0, 2.55, 2.35), .82 * (1. - SEASON) * smoothstep(1.5, 2.2, alb.r / max(alb.g, 1e-4)));      // the red leaves of leucothoe are dull and dark in December (tour 1720)
        if (vIC.w != 0. && (crown || mat == 11 || mat == 14)) {      // the seasons (season.glsl): every leaf goes its own way from green through the first colour to the full one, and browns at last
            alb = leafYear(alb, pic, pow(dot(pic, vec3(.35, .5, .15)), 2.2) * (mat > 26 ? 6.6 : mat == 11 ? 3.2 : mat == 14 ? 5. : 14.), mix(own, hash12(cell + 2.9), far), mix(fract(own * 7.31 + .17), hash12(cell + 6.7), far), vIC, vL, mat > 26 ? .55 : 1.);
            if (crown && vIC.w <= 0.) { float may = clamp(vL.r, 0., 1.) * smoothstep(.307, .356, uYear.x) * (1. - smoothstep(.375, .455, uYear.x)) * smoothstep(1.15, .95, alb.r / max(alb.g, 1e-4)) * (1. - smoothstep(.10, .22, alb.g)); alb *= mix(vec3(1.), vec3(5.4, 4.3, 2.9), may); ao = mix(ao, 1., .45 * may); }      // the leaves of May are thin and light, a yellow green; by the middle of June they have the depth of summer (15 May 2026)
        }
        if (crown) alb *= leafOwn(mix(own, hash12(cell + 4.1), far), mix(fract(own * 13.7), hash12(cell + 8.3), far), vIC.w, smoothstep(12., 45., dist)) * mix(.62, 1.06, smoothstep(.10, .85, vE.z));      // no two leaves are alike, and those inside the crown see little but other leaves
        // Evergreens in winter stood nearly black under a grey sky, a clipped block with a quarter of the film's value on top (court between Avery and Fayerweather, 872 s). Leaves pass light on to one another, so their depth is never that dark, and the tops of the broad-leaved ones
        // are yellow-green, three times as light as the sides. Not the clipped hedges of area_hedges.cpp (vIC.w 0), which agree with the films, nor red-leaved shrubs
        bool broad = mat == 16 || mat == 18; if (broad || ((mat == 15 || mat == 33 || mat == 34) && vIC.w != 0.)) { float on = (1. - SEASON) * smoothstep(1.05, .80, alb.r / max(alb.g, 1e-4)), top = broad ? smoothstep(.45, .90, vE.z) * smoothstep(.30, .95, vN.z) : 0.; alb *= mix(vec3(1.), vec3(1.35, 1.15, 1.10) * mix(vec3(1.), mix(vec3(3.9, 3.7, 2.1), vec3(3.5, 3.6, 2.9), smoothstep(.0, .25, uSunDir.z)) /* by day less yellow than at dusk */, top), on); ao = mix(ao, 1., .75 * on); }
        alb *= mat == 7 || mat > 10 ? 1. : .80 + .4 * hash11(floor(vI.z * 91.) + (mat == 3 || mat == 6 ? floor(vL.z * 2.) : 0.)); o0 = vec4(sqrt(sat3(alb)), ao); o1 = vec4(octEnc(N), mat == 5 ? .86 : gloss, 2. / 3.); 
        if (mat == 41) { bool petal = vUV.y > .5; if (petal) alb /= 1. + 1.9 * max(alb.r, max(alb.g, alb.b)); else if (vIC.w > 1.5) {      // the inside of a bush: no lump but old wood and shade, with gaps
                float a = vnoise(vL.xy * 41. + vL.z * vec2(23., 37.)), b = vnoise(vL.zx * vec2(17., 90.) + vL.y * 60.), c = vnoise(vL.zy * vec2(15., 84.) + 9.); if (a * .5 + b * .25 + c * .25 > .56) discard; alb = mix(vec3(.010, .010, .006), vec3(.060, .042, .026), smoothstep(.60, .85, max(b, c))); ao *= .45; rough = .95; N = normalize(N + .9 * (vec3(a, b, c) - .5)); lets = 0.;
            } else { alb = mix(vec3(dot(alb, vec3(.35, .5, .15))), alb, .84) * .93;
                if (vIC.w > 0.) {      // a leaf turns from its rim and between the ribs, unevenly; at last it goes brown at the rim
                    vec2 l = fract(vUV * 4.); float e = clamp(max(abs(l.x - .5) * 2.15, (.34 - l.y) * 2.6), 0., 1.), rib = smoothstep(.72, .42, lets), n1 = vnoise(l * 4.3 + own * 91. + vE.x * 613.), n2 = vnoise(l * 13. + vE.x * 307.); float k = vIC.w * 1.85 - .55 * (1. - e) - .34 * rib - .26 * n1 - .08 * n2, y = smoothstep(0., .42, k), br = smoothstep(.0, .16, vIC.w * 1.05 - 1.04 + .80 * e * e * e + .30 * (n1 - .5) + .22 * (n2 - .5)); br *= smoothstep(.29, .37, vIC.r);      // leaves that turn a dark red stay so to the last (17 November 2026)
                    vec3 to = vIC.rgb * vIC.rgb * (vIC.rgb * .3 + .7) / max(tint, vec3(.01)); alb *= mix(vec3(1.), to * (1. - .34 * rib) * (.80 + .34 * n1), y); alb = mix(alb, vec3(.135, .075, .034) * (.55 + .9 * n2) * (1. + .5 * rib), br); lets *= mix(1., .25, br); rough = mix(rough, .85, br); } } o0 = vec4(sqrt(sat3(alb)), mix(ao, 1., petal ? .50 : .75)); o2 = vec4(petal ? alb * .35 * lets : through(alb, .52 * lets), petal ? .30 : .47); return; }      // of the sun each keeps about half: its neighbours stand before it closer than the shadow map can tell, and what they take comes back between them as light all round (measured on 82, 88, 482 and 490)      // beds: petals let their own colour through, leaves a yellower green, ribs little (tools/cook_garden_leaves.py)
        float thin = mat == 33 && min(vUV.x, vUV.y) > .5 ? 0. : crown ? mix(smoothstep(.02, .07, own), 1., far) : mat == 14 || mat == 15 || mat == 33 || mat == 34 || mat == 3 || mat == 6 ? .20 : mat == 16 || mat == 18 || mat == 7 ? .34 : mat == 17 ? .5 : .85; if (!crown && UPTO(5.)) thin *= 1. - .6 * sat(1.6 * (dot(pic, vec3(.33)) / max(.02, dot(textureLod(uLeaf, vec3(vUV, layer), lod + 3.).rgb, vec3(.33))) - 1.05));      // the ribs of the pictures are lighter than their blades: they let less through
        // By late September oaks, pears, maples, hornbeams and the late elms have thick dark leaves that let little light through; elms, planes and most others stand yellow-green and glow against the sun (film: 352, 384, 1424 against 1488, 1536, 1376).
        int kind = int(mod(vI.w, 256.)); /* its row in kKinds (seasons.cpp) */ float airy = kind > 0 && (kind > 31 || (0x7117ec0u >> uint(kind) & 1u) == 0u) ? kind < 3 ? .65 * smoothstep(45., 12., dist) /* a far plane is seen through many of them */ : kind == 3 ? .55 * smoothstep(30., 8., dist) /* an elm is a dark roof against the light (25 September, south-west of Low) */ : 1. : 0.;
        if (crown && kind == 18 && uHour.w > .5) { alb *= mix(vec3(1.), vec3(1.00, 1.06, 1.75), smoothstep(.36, .44, uYear.x) * (1. - smoothstep(.62, .68, uYear.x))); o0 = vec4(sqrt(sat3(alb)), ao); }      // College Walk in July: one dull green on both sides, no olive (kid 100, 124)
        if (crown && uHour.w > .5) {      // one spray in the sun among others in the shade stood out as a pale star, for all its leaves had one light: each has its own share now (some lie under the next, some are turned away), and turned and quite young ones do not shine
            float lone = fract(own * 57.31 + vE.x * 7.7), k = 1. - .55 * far, turned = smoothstep(.95, 1.10, alb.r / max(alb.g, 1e-4)); vec3 c = alb * mix(1., .50 + .90 * lone * lone + .28 * step(.80, lone), k * .85); alb = max(vec3(0.), mix(vec3(dot(c, vec3(.3, .6, .1))), c, 1. - .10 * turned) * (1. - .20 * turned) /* without the sheen its colour is stronger than it was */); o0 = vec4(sqrt(sat3(alb)), ao);
            float neon = smoothstep(3.5, 6.5, alb.r / max(alb.g, 1e-4)) * (1. - SUNNY); alb *= mix(vec3(1.), vec3(.50, .72, .66), neon); o0 = vec4(sqrt(sat3(alb)), ao);      // under a grey sky the reddest maples burned like a signal
            o1.y = mix(o1.y, .97, max(turned, 1. - smoothstep(.36, .42, uYear.x))); }
        if (crown && (kind == 22 || kind == 18 || kind == 3)) o1.y = .97;      // the lindens of College Walk and the elms too: leaves that faced the sun were white specks; a dogwood's leaf is dull above: with the gloss of the others a dark one looked dusted with ash
        if (crown && kind == 22) { alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(1.60, .40, .46) * mix(.52, .68, SUNNY), .85 * smoothstep(.755, .80, uYear.x)); o0 = vec4(sqrt(sat3(alb)), ao); }      // by the middle of October a dogwood is wine red all through; the tan of its first colour among the red made it salmon
        if (crown && uHour.w > .5 && airy > 0. && kind > 15 && kind != 18 && kind != 22 && uYear.x > .38 && uYear.x < .66) { alb *= mix(vec3(1.), vec3(1.55, 1.50, 1.30), smoothstep(.40, .46, uYear.x) * (1. - smoothstep(.60, .66, uYear.x))); o0 = vec4(sqrt(sat3(alb)), ao); }      // small trees in the open stand pale in the sun of July beside the dark old ones (kid 2300)
        if (crown && uHour.w > .5 && uYear.x > .60 && uYear.x < .83) {      // late in September, by kind, after the film of the 25th
            float w = smoothstep(.66, .72, uYear.x) * (1. - smoothstep(.79, .83, uYear.x)); bool small = airy > 0. && kind > 3 && kind != 18;
            alb *= mix(vec3(1.), kind == 18 ? vec3(.46, .56, .62) /* College Walk: green and dull still, half as light as they were (66, 72) */ : kind == 22 ? vec3(.50, .435, .76) : small ? vec3(.52, .56, .74) /* thin leaves, tired, with a first brown; they glowed like lemons (1140, 738, 150) */ : kind == 10 ? vec3(.48, .84, .96) /* October maples: not yellow yet (150) */ : vec3(1.), w); ao *= mix(1., kind == 18 ? .62 : small ? .80 : 1., w);
            if (kind == 14) alb = mix(alb, vec3(dot(alb, vec3(.35, .5, .15))) * vec3(2.05, 1.60, 1.05), .85 * smoothstep(.62, .70, uYear.x) * (1. - smoothstep(.79, .82, uYear.x)));      // a red Japanese maple is brown by then, warm in the sun, grey-green in the shade (150, 166)
            o0 = vec4(sqrt(sat3(kind > 0 && kind < 3 ? alb * (1. + .7 * w * SUNNY * smoothstep(12., 45., dist)) : alb)), ao); }      // planes across the plaza: closed since 30 December, they had half the light the film measures against the stone of Low (.12 to .21). Only what the leaves throw back, not what shines through them
        o2 = vec4(vIC.w > 8. ? alb * .85 : through(alb, crown ? thin * glow(dist) * mix(mix(1., .55, LATE), 1., airy) : thin), crown && vE.y > .5 ? 2. + .5 * airy + (kind == 18 ? .25 : 0.) /* a tree of College Walk (seasons.cpp): light.frag */ : 1.); return;
    }
#endif
    int skin = uKind == 1 && IS(BARKP) ? BARKSC : mat;      // planes: the old bark first, bark() sheds it here and there
    vec4 m0 = texelFetch(uMat, ivec2(0, skin), 0), m1 = texelFetch(uMat, ivec2(1, skin), 0), m2 = texelFetch(uMat, ivec2(2, skin), 0); int flags = int(m2.x + .5);
    vec3 T, B; vec2 uv = vUV;
#ifndef INST
    uv = euv;
#endif
#ifdef INST
    if (uKind == 0) { vec3 a = abs(vLN); if (a.z > .72) uv = vL.xy; else { vec2 q = normalize(vLN.xy + vec2(0., 1e-6)); uv = vec2(dot(vL.xy, vec2(-q.y, q.x)) + atan(q.x, -q.y) * floor(dot(vL.xy, q) * 5. + .5) * .2, vL.z); } if (IS(WOOD) && vE.w > .01 && abs(vE.w - .941) > .002 /* a member that stands: doors.glsl */) uv = uv.yx; uv += hash22(floor(vP.xy * .02) + floor(vI.z * 37.)) * 3.; }
#endif
    bool wood = uKind == 1 && (mat >= BARKP && mat <= BARKS || IS(BARKSH)), body = wood && vE.x > .998;      // body: a trunk whose mesh carries the large relief itself
#ifdef INST
    if (wood && !body) uv += hash22(vec2(floor(vE.x * 255. + .5), floor(vI.z * 997.)));      // every limb takes its bark from another place of the sheet
#endif
    if (IS(FOUNT)) uv = vUV + vI.z * 9.;
    bool step1 = IS(STEPM) || IS(STEPPINK); if (uKind == 1 || step1 || IS(FOUNT) || IS(WOOD) || (IS(HERRING) && vE.y > 0.)) { vec3 dpx = dFdx(vP), dpy = dFdy(vP); vec2 du = dFdx(uv), dv = dFdy(uv); vec3 p2 = cross(dpy, N), p1 = cross(N, dpx); T = p2 * du.x + p1 * dv.x; B = p2 * du.y + p1 * dv.y; float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); T *= s; B *= s; }
    else if (abs(N.z) > .72) { T = normalize(vec3(1, 0, 0) - N * N.x); B = cross(N, T); if (N.z < 0.) B = -B; }
    else { T = normalize(vec3(-N.y, N.x, 0)); B = cross(N, T); }
#ifndef INST
    if (slopeFrame(mat, N, T, B)) uv = vec2(dot(vP.xy, T.xy), dot(vP, B));
    if ((IS(GRANITEM) || IS(PALEGR)) && abs(N.z) <= .72) { vec2 a = dFdx(vP.xy), b = dFdy(vP.xy); if (max(abs(dFdx(uv.x) - dot(a, T.xy)), abs(dFdy(uv.x) - dot(b, T.xy))) > .15 * (length(a) + length(b))) uv = vec2(abs(N.x) > abs(N.y) ? vP.y : vP.x, vP.z); }      // round walls: measured along the turning normal the grain was squeezed into upright stripes
#endif
    if (IS(GLASS) || IS(CURTAIN) || IS(LITROOM)) { shadeGlass(mat, N, V, dist, alb, rough, emit, ao); cls = 1.; sunVis = gDirt; N = normalize(N + T * gWave.x + B * gWave.y);
#ifdef INST
        vec2 pn = vec2(1.1 < vI.x ? 2. : 1., 2.), q = vL.xz / max(vI.xy * 2., vec2(.1)) + .5; if (abs(vC.b * 255. - 77.) < .5) pn = max(floor(vC.rg * 255. + .5), pn); if (vI.x < .06) { pn = vec2(1.); q = vec2(.5); } vec2 id = floor(q * pn), tl = hash22(id * 7.3 + floor(vI.z * 4093.)) - .5; if (UPTO(90.)) tl += (q * pn - id - .5) * (hash22(id + floor(vI.z * 977.)) - .5) * .8 * (1. - dist / 90.);
        if (UPTO(40.)) tl += (vec2(vnoise(vL.xz * 2.3 + vI.z * 40.), vnoise(vL.xz * 2.3 + 60.)) - .5) * .5 * (1. - dist / 40.); N = normalize(N + (T * tl.x + B * tl.y) * (pn.x * pn.y > 2.5 ? .030 : .022) * sat(dot(N, V) * 10.));      // no two panes hang quite in line, and old glass is not quite flat
#endif
    }
    else if (IS(CITYWALL)) { shadeCityWall(N, V, T, B, uv, dist, tint, alb, rough, emit, ao, cls); }
    else if (IS(PLASTIC)) {                              // black film drawn round the hedges: taut folds from stake to stake, a crumpled skin, two printed red lines
        float e = .004 + dist * .0011, f0 = crinkle(vUV), px = fwidth(vUV.y) + 1e-4; vec2 dh = vec2(crinkle(vUV + vec2(e, 0.)), crinkle(vUV + vec2(0., e))) - f0; N = normalize(gN - (T * dh.x + B * dh.y) / e); metal = 0.;
        float l = min(abs(vUV.y - .59 - .012 * vnoise(vUV * vec2(1.3, 0.))), abs(vUV.y - .16 - .02 * vnoise(vUV * vec2(1.1, 0.) + 4.))), k = clamp((.0022 - l) / px + .5, 0., 1.) * min(1., .0044 / px), dirt = smoothstep(.16, .0, vUV.y) * vnoise(vUV * vec2(3., 9.));
        alb = mix(m0.rgb * tint * (.75 + .5 * vnoise(vUV * vec2(1.7, 3.))), vec3(.13, .013, .042), .8 * k); alb = mix(alb, vec3(.05, .042, .035), .45 * dirt); rough = mix(.20, .40, vnoise(vUV * vec2(2.3, 4.1) + 7.)) + .25 * dirt;
    }
#ifdef INST
    else if (vE.w > .003 && vE.w < .005 && IS(IRONM)) { tableCoat(tint, dist, gN, alb, N, rough); metal = 0.; }
#if KIND == 0
    else if (IS(PAINTM) && airPart()) airSkin(V, gN, dist, N, alb, rough, metal, ao);
#endif
#endif
   else if (isMetal(mat) && !ONCAR) { metalwork(mat, gN, T, B, dist, tint, m0.rgb, vec2(abs(m1.y), m1.z), N, ao, alb, rough, metal); closeMetal(mat, alb, N, rough);
        if (IS(SASHM) && abs(vE.y * 255. - 112.) < .6 && vE.z > .01) { vec2 dx1 = dFdx(vUV), dy1 = dFdy(vUV); treadPlate(vUV, vP.xy, dFdx(vP.xy), dFdy(vP.xy), vE.x * 61., max(length(dx1), length(dy1)) * .7 + 1e-4, alb, rough, N, ao); }
#ifdef INST
        if (IS(PAINTM) && doorPart()) doorPaint(doorAt(vL), vLN, gN, tint, dist, alb, rough, N, ao); if (IS(PAINTM) && metalPart()) doorMetal(doorAt(vL), vLN, gN, tint, dist, alb, rough, metal, N, ao); if (IS(ALUM) && abs(vE.w - .953) < .001) { doorSteel(vL, vLN, dist, alb, rough); metal = .40; }
#endif
#ifndef INST
        if (IS(SASHM) && vE.y > .3 && vE.y < .4 && vE.z > .01 && vE.w > .01) {      // bars (MeshBuilder::bars): gratings, louvres. How much of the pixel they cover is worked out, so they turn into an even tone with the distance; as geometry they flashed in black bands while one walked
            float x = vUV.y / (vE.w * .51), w = clamp(fwidth(x), .02, 60.), a = x - .5 * w, b = x + .5 * w, k = (floor(b) * vE.z + min(fract(b), vE.z) - floor(a) * vE.z - min(fract(a), vE.z)) / w; bool slat = vE.y > .35;
            if (slat) { N = normalize(gN * .8 + vec3(0., 0., .6)); alb *= mix(.09, 1., k); ao *= mix(.6, 1., k); } else { alb = mix(vec3(.012), alb, k); ao *= mix(.35, 1., k); rough = mix(.9, rough, k); } }
#endif
#ifdef INST
        if (IS(SASHM) && uHour.w > .5 && LAMPS > 0. && vL.z > 3.10 && tint.g > 1.4 * tint.b && tint.g > 2. * tint.r) emit = mix(vec3(1., 1., .70) * 700., vec3(.08, 1., .06) * 140., smoothstep(.0, .55, N.z)) * LAMPS * (.4 + .6 * sat(dot(N, V)));      // the upper half of the subway's globes is green glass, deep at the crown, paler towards the milky half (tour 2196 to 2200)
#endif
    }
    else if (FLAG(16)) { alb = m0.rgb * tint; rough = abs(m1.y); metal = m1.z;
        if (IS(GLOBE)) { float glow = LAMPS * (vI.w > 8.5 && vI.w < 10.5 ? step(vI.w, 9.5) * step(.0135, SWITCH) : 1.);      // 9: switched on only when the light has gone, 10: burnt out
#ifdef INST
            if (vC.b < .985 && vC.b > .90 && vC.r > .99) {      // the glass of the black campus lamps: tools/blender/b_posts.py
                vec3 v = vec3(dot(V.xy, vYaw), V.y * vYaw.x - V.x * vYaw.y, V.z), d; bool big = vC.b < .94; float k = lampGlass(big ? (vL.z - 3.7548) / 1.06 : vL.z - 3.78, vL, vLN, v, vI.z, dist / (min(uProj[1][1], 1.664) * PIXH * .5), smoothstep(11., 4., dist), alb, rough, d); N = normalize(N + vec3(d.x * vYaw.x - d.y * vYaw.y, d.x * vYaw.y + d.y * vYaw.x, d.z));
                emit = mix(vec3(1., .64, .12), mix(lampTone(vI.z) * vec3(.8, .67, .50), lampTone(vI.z), sat(k * 1.3 + .7 * smoothstep(11., 4., dist))) * mix(vec3(1.), vec3(1.5, 1.30, .90), smoothstep(.05, .004, LAMPS)) /* before the last light has gone the camera is still set to the sky: lamps burn yellow (3 November 2026, 16:41) */, uHour.w) * glow * 2300. * settled(dist, .008, 5.) * k + alb * alb * dot(uFogCol.rgb, vec3(.33)) * mix(.42, 3.2, SUNNY * uHour.w); alb *= mix(1., .22, SUNNY * uHour.w);      /* pressed glass before a bright sky: it passes the light on, and in the sun and in the shade of Butler it is the same light grey (17 November 2026) */ alb *= 1. - .95 * sat(glow * 1.2e4) * smoothstep(11., 4., dist);      /* the lamp stands inside its glass and would light it a second time */ } else      // by day the sky shines through it
            if (vC.b < .74 && vC.r > .99) {      // panes under the box lamps north of Uris: 185 one head, 175 two
                vec3 v = vec3(dot(V.xy, vYaw), V.y * vYaw.x - V.x * vYaw.y, V.z); bool one = vC.b > .70; float c = sat(dot(N, V)), k = boxLens(one ? vec2(vL.x + .485, vL.y) : vec2(abs(vL.x) - .535, vL.y), one ? vec2(.236, .216) : vec2(.285, .240), v, vI.z, alb, rough);
                emit = mix(vec3(1., .64, .12), mix(vec3(1., .70, .36) * .8, vec3(1., .84, .58), c), uHour.w) * glow * 2300. * mix(.07, 1., c * c * c) * k; } else
            if (vC.b < .82 && vC.r > .99) {      // flat panes: 205 in blue Butler's two door lanterns (milk glass, dark by day), 195 the bracket lanterns of the halls (thin frosting, they burn all day)
                vec3 v = vec3(dot(V.xy, vYaw), V.y * vYaw.x - V.x * vYaw.y, V.z); bool big = vC.b > .785; float dust = smoothstep(.12, 0., vL.z - (big ? 1.905 : .462)) * (.5 + .5 * vnoise(vL.xz * 60. + vI.z * 9.));
                alb = (big ? vec3(.68, .71, .73) : vI.w > 8.5 ? vec3(.055, .053, .048) : vec3(.27, .245, .185)) * (1. - .28 * dust); rough = .16 + .4 * dust; float k = big ? paneGlass(vL - vec3(0., -.98, 2.215), vLN, v, .251, .12, 1.) : paneGlass(vL - vec3(0., -.50, .65), vLN, v, .180, .03, 0.);
                emit = (big ? vec3(1., .92, .78) * step(.5, uHour.w) * glow * 450. : vec3(1., .74, .40) * .18 * (vI.w > 9.5 ? 0. : vI.w > 8.5 ? step(.0135, SWITCH) * LAMPS * 680. : .5 + LAMPS * 680.)) * k * (1. - .3 * dust) + alb * alb * dot(uFogCol.rgb, vec3(.33)) * .16; } else
            if (vC.b < .90 && vC.r > .99) { float k = sat(dot(N, V)), g = globeGlass(vLN.z, vLN, vI.z, k, alb, rough); alb *= mix(1., .72, SUNNY * uHour.w); emit = mix(vec3(1., .64, .12), mix(vec3(1., .70, .36) * .9, vec3(1., .84, .58), k), uHour.w) * glow * 2300. * settled(dist, .022, 2.6) * mix(g, g * 2.6 * (.26 + .74 * k * k), smoothstep(11., 4., dist)) + alb * alb * dot(uFogCol.rgb, vec3(.33)) * .22; } else      // round globes of the green lamps (225 in blue)
#endif
            if (abs(vC.r * 255. - 112.) < 1.5 && abs(vC.b * 255. - 104.) < 1.5) { float k = sat(dot(N, V)), z = (vL.z - .66) / .21, q = k * k * exp(-z * z); alb = vec3(.13, .12, .10); rough = .34; emit = mix(vec3(1., .50, .16) * .11, vec3(1., .80, .46), q) * glow * step(vI.w, 10.5) * 2300. * settled(dist, .05, 5.); } else      // the great lanterns of Miller Theatre: frosted panes, white where the lamp stands and amber to the rims (tour 2208)
            {float k = sat(dot(N, V)); emit = mix(vec3(1., .64, .12), mix(vec3(1., .70, .36) * .8, vec3(1., .84, .58), k), uHour.w) * glow * 2300. * mix(.07, 1., k * k * k); } }      // the lamp burns in the middle: white there, yellow at the rim
        else if (IS(LAMPGLOW) && tint.b < .45 * tint.r && uKind != 1) { float k = sat(dot(N, V)); float t = 1.;
#ifdef INST
            t = smoothstep(4.30, 4.56, vL.z);
#endif
            emit = mix(vec3(1., .80, .27) * .62, vec3(1., .94, .62), k * k * k) * mix(.50, 1.05, t) * LAMPS * 80.; }      // the frosted panes of the gate's lanterns: cream where one looks straight in, yellow to the sides and at the foot (tour 0, 4)
        else if (IS(LAMPGLOW) && vC.g < .002 && vC.r > .004 && uKind != 1) { alb = vec3(.62, .60, .55); rough = .28; emit = mix(vec3(1., .62, .30), vec3(1., .80, .54), vC.r) * LAMPS * 60. * vC.r; }      // opal glass of the wall lamps (walllamp.cpp): red carries the light
        else if (IS(LAMPGLOW)) { if (uKind == 1) { alb = tint * .55; emit = vec3(1., .74, .42) * LAMPS * (uGrid.w > 0. ? 160. * vE.z : 0.); } else { emit = vec3(1., .72, .42) * LAMPS * 330.;
#ifdef INST
            if (vL.z > 5. && uHour.w > .5) emit = vec3(1., .88, .72) * LAMPS * 800.;      // heads of the street lamps: LED of about 3500 K
#endif
            } }      // of the strings in the trees: a glass bulb a few millimetres thick; its light itself is drawn by treelamps.cpp
        else if (IS(HEADLT)) emit = vec3(1., .95, .85) * LAMPS * 40.; else if (IS(TAILLT)) emit = vec3(1., .05, .03) * LAMPS * 14.;
        else if (IS(SIGNM) && vE.w > .92 && vE.w < .96) { bool on = vE.x > .5; emit = on ? alb * (dot(uFogCol.rgb, vec3(.33)) * 2.4 + .02 + LAMPS * 260.) : vec3(0.); if (uHour.w > .5) { if (on) emit += (alb * 1.4 + .16) * LAMPS * 420.; else alb = alb * .055 + .006; } }      // lens of a traffic light: white-hot in the middle of its colour at dusk, a dead one next to black (25 Sep 2026)
        else if (IS(SIGNM)) { emit = alb * (vE.y > .9 ? vec3(.92, .97, 1.) : vE.y > .4 ? vec3(.17, .125, .075) : vec3(1., .82, .56)) * (LAMPS * 52. + .002); }      // vE.y: screen, poster (subwayPanel)
        else if (IS(CARPAINT) || IS(CARGLASS)) { cls = 1.; if (IS(CARPAINT) && !ONCAR) roadDust(gN, dist, alb, rough); }
#ifdef INST
        else if (IS(LEAFM) && vUV.x > 6.) { cls = 0.; fallenSheet(vUV, fract(vI.z * 7.31), tint, dist, alb, N, rough); }
#endif
        else if (IS(LEAFM) && vE.x > .504) cls = 0.; else if (IS(LEAFM)) { cls = 2. / 3.; if (abs(vE.x * 255. - 127.) > .5 /* ivy stays green all winter (b_planting.cpp): its olive leaves passed for summer green and five of six turned to straw */ && tint.g > tint.r * .6 && tint.b < tint.r * 1.05) { float h = dot(tint, vec3(4.)); alb = mix(alb, vec3(.150, .124, .046) * clamp(h, .5, 1.5), .86 * (1. - SEASON)); }
#ifndef OLDIVY
            if (abs(vE.x * 255. - 127.) < .5) alb *= vec3(1.9, 1.7, 1.);      // leaves of ivy give back 5, 7 and 3 per cent; with half of that only the sky's grey sheen was left on them under clouds
#endif
        }
        else if (IS(FWATER)) { fountainWater(vL, int(vE.x * 255. + .5) / 16, uv, dist / (min(uProj[1][1], 1.664) * PIXH * .5), alb, N, rough); }
        else if (IS(WATERM)) { cls = 1.; vec2 q = vP.xy * .35 + TIME * .05, q2 = vP.xy * .061 - TIME * .02; float fd = 1. / (1. + dist * .004); vec2 g = vec2(vnoise(q) - vnoise(q + vec2(.1, 0)), vnoise(q) - vnoise(q + vec2(0, .1))) * fd + .6 * vec2(vnoise(q2) - vnoise(q2 + vec2(.1, 0)), vnoise(q2) - vnoise(q2 + vec2(0, .1))); N = normalize(vec3(g, .9)); rough = mix(.10, .34, 1. - fd);
            if (vE.y < .5) hudson(vP.xy, V, dist, dist / (min(uProj[1][1], 1.664) * PIXH * .5) / sqrt(max(sat(V.z), .004)), alb, N, rough);
            if (vE.y > .5) { cls = 0.; rough = .05; float s = vnoise(vP.xy * .23 + 3.) * .6 + vnoise(vP.xy * 1.7) * .25 + vnoise(vP.xy * 9.) * .15; N = normalize(vec3(g * .16, 1.)); alb = mix(vec3(.0050, .0055, .0032), vec3(.0056, .0068, .0032), GRASSY * smoothstep(.30, .80, s)); } }
        if (IS(LAMPGLOW) && uHour.w < .5 && vP.z > 77. && uKind != 1) emit = vec3(0.);      // the panes in St Paul's lantern stay dark in the fixed evening
        if (IS(GLOBE) && uHour.w > .5 && vI.w > 9.5 && vI.w < 10.5 && (vC.b < .74 || vC.b > .82)) { float k = sat(dot(N, V)); emit += mix(vec3(1., .70, .36) * .8, vec3(1., .84, .58), k) * LAMPS * 2300. * mix(.07, 1., k * k * k); }      // door and wall lamps that no night picture shows: taken to burn (area_nightlights.cpp)
    }
    else {
        float inv = m1.x; vec2 st = uv * inv; float disp = m2.y * inv * (body ? mix(.35, 1., smoothstep(5., 8., dist)) : 1.); vec2 gx = dFdx(st), gy = dFdy(st); float hgt = 1.; float pk = 0.; vec2 pr = vec2(.5);
        float lime = 0.;
#ifndef INST
        if (IS(SCHISTM)) lime = vE.y; disp *= 1. - .7 * lime;
#endif
        bool hexa = IS(HEXP) || IS(HEXPL), units = (IS(SETT) || IS(ABLOCK)) && gN.z > .7; vec2 sid, sf, sb; int dk = int(vE.y * 255. + .5); if (units) { if (IS(ABLOCK)) deckAt(vP.xy, dk, sid, sf, sb); else stoneAt(mat, vP.xy, sid, sf, sb); st += hash22(sid + 71.) * 3.; }
        if (hexa) { st += twin(st * 1.4245, pr) / 1.4245; pk = 1. - smoothstep(.25, 1., max(length(gx), length(gy)) * 1.4245 / .20); }
        bool brk = IS(HERRING) || IS(PLAZAB) || IS(PAVERM) || IS(DECKBRICK) || IS(TANPAVER); mat2 PM = mat2(1.); float gap = 9.;      // bricks: each is fetched from the sheet and turned into place
        bool own = IS(HERRING) && vE.y > 0.; if (own) pk = 0.; else if (brk) {
            Brick b; if (!LAYING) { b.at = vP.xy; b.M = mat2(1.); b.r = vec2(.5); b.gap = 9.; } else
#ifndef INST
            if (IS(PLAZAB) && gN.z > .7) b = plazaBrick(vP.xy); else
            if (IS(DECKBRICK) && vE.y > 0.) b = band(vP.xy, int(vE.y * 255. + .5)); else
#endif
            b = pave(gN.z > .7 ? vP.xy : uv, IS(DECKBRICK) ? 1 : IS(TANPAVER) ? 2 : 0); st = b.at / PT; PM = b.M; pr = b.r; gap = b.gap; gx = PM * gx; gy = PM * gy; pk = 1. - smoothstep(.25, 1., max(length(gx), length(gy)) * PT / .07); }
        vec2 bo = vec2(0.), bid = vec2(0.); float tone = 0.; vec2 jd = vec2(1.); bool ashlar = false, bond = CBOND > 0 && (CBOND > 1 || m2.z > 0.), pale = paleMat(mat); Stone stn; stn.jd = vec2(1.); stn.h = stn.bo = vec2(.5); stn.open = 0.;
        vec2 slab = vec2(0.); vec3 slT = T; float row = floor(vE.x * 255. + .5); bool laid = false;
        Cath cb; float cpx = 0.; if (IS(CATHST)) { cpx = max(length(dFdx(vP)), length(dFdy(vP))) * .7 + 1e-4; cathBlock(vP, T, vUV, cpx, cb); bo = hash22(cb.id + 5.); }
        if (bond) st.y += courseWave(vP) * inv;      // laid by eye and settled since: no course is quite level
        if (bond) bo = brickPick(st, gx, gy, m2.zw, tone, bid); else if ((IS(SCHISTM) || IS(RUBBLE)) && m0.w == 21.) bo = rubblePick(st);
#ifndef INST
        else if (vE.y > 0. && (step1 || ((IS(GRANITEM) || IS(PINKGRAN) || IS(PALEGR)) && vE.w == 0. && vE.y < .999))) {      // steps, copings, kerbs: slabs end to end (stone.glsl, longStones() in world.cpp)
            laid = true; if (step1) { slab.x = floor(uv.x / 8.); row = 0.; } else { float q = (vE.y * 255. - 1.) / 253. * 3.14159265 - .78539816; slT = abs(gN.z) > .72 ? vec3(cos(q), sin(q), 0.) : T.x + T.y < 0. ? -T : T; row = 3.; slab = slabAt(dot(vP.xy, slT.xy), row, 1.95); } bo = hash22(vec2(slab.x, row) + 5.);
        }
        else if (IS(CATHST)) { ashlar = cb.m == 1 || cb.m == 6; jd = cb.d; }
        else if (LAYING && pale && vE.w > 0. && abs(gN.z) < .5) { if (!IS(ASHLARM)) { ashlar = true; bool cl = vE.w < .02; stn = layStone(mat, vec2(dot(vP.xy, T.xy), vP.z), cl ? .76 : vE.w * 2.55, cl ? 0. : vE.y, gEd.xy); jd = stn.jd; bo = stn.bo; } }      // palestone.glsl
        else if (LAYING && vE.w > .02 && abs(gN.z) < .5 && !IS(ECBRICK)) {            // ashlar: running-bond joints; each block is cut from its own place of the sheet
            ashlar = true; vec2 q = vec2(dot(vP.xy, T.xy), vP.z); float ch = vE.w * 2.55, y = q.y / ch - vE.y, row = floor(y), L = ch * mix(1.7, 2.5, hash11(row * 1.7 + 3.)), x = q.x / L + .5 * mod(row, 2.) + .13 * hash11(row * 3.1); vec2 id = vec2(floor(x), row); jd = vec2((fract(x) - .5) * L, (fract(y) - .5) * ch); jd = vec2((.5 * L - abs(jd.x)) * (jd.x < 0. ? -1. : 1.), (.5 * ch - abs(jd.y)) * (jd.y < 0. ? -1. : 1.));
#ifndef INST
            if (min(gEd.x, gEd.y) < L * 1.3 && gEd.x + gEd.y > L * .6) {      // no slivers at the end of a wall: a last piece shorter than a third is one with the block before it
                float s = gEd.x < gEd.y ? 1. : -1., xe = x + s * min(gEd.x, gEd.y) / L, je = s > 0. ? ceil(xe) - 1. : floor(xe) + 1., rest = (xe - je) * s; if (rest < .34) { float at = (x - je) * s; if (at > -1.) { id.x = je - (s > 0. ? 1. : 0.); jd.x = at < -.5 || rest > .0 ? -s * (at + 1.) * L : jd.x; } }
            }
#endif
            tone = hash12(id + 17.); bo = hash22(id + 5.);
        }
        if (LAYING && bond && (vE.y > 0. || vE.w > .02)) layBricks(floor(vE.yw * 255. + .5), m2, inv, gN, uv, st, gx, gy, bo, tone, bid, T, B);      // patterned brickwork, corners and jambs (masonry.glsl)
#endif
#ifndef INST
        if (LAYING && bond && min(gEd.x, gEd.y) < .3) { float t0 = tone; vec2 b0 = quoin(st, inv, m2.zw, gEd.xy, bid, t0); if (b0 != vec2(0.)) { bo = b0; tone = t0 * smoothstep(1.2, 3., 1. / ((m2.w - floor(m2.w * .01) * 100.) * max(length(gx), length(gy)) + 1e-6)); } }
#endif
        st += bo;
        vec3 cutN = vec3(0.); bool cut = false; float broken = 0.;      // broken: inside a chip
#if !defined(INST) && DMIN < 34 && CCUT && !defined(NO_CORNERS)
        float fe = smoothstep(34., 17., dist); if (!brk && fe > .02 && min(min(gEd.x, gEd.y), min(gEd.z, gEd.w)) < .25) {
            Cut c; c.o = vec2(0.); if (!cornerCut(st, inv, m0.w, laid ? 0. : m2.y, fe, T, B, gN, vec3(dot(V, T), dot(V, B), dot(V, gN)), jd, ashlar, ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)), bond ? .55 : IS(CITYROOF) ? 0. : 1., c, cut)) gone = true;
            else if (cut) { st += c.o; hgt = c.h; cutN = c.N; if (c.b > .004 && dot(cutN, cutN) > .1) { broken = 1.; cutN = normalize(cutN + (vec3(vnoise(vP.yz * 170.), vnoise(vP.zx * 170. + 5.), vnoise(vP.xy * 170. + 9.)) - .5) * .7); } ao *= mix(1., .55, smoothstep(.001, .008, c.p)); }
        }
#endif
        float thin = bond ? 1. - smoothstep(.0015, .0042, max(length(gx), length(gy)) / inv) : 1.;      // brick joints are 6 to 10 mm wide and 3 deep: once a pixel is half as wide, shifting them only frays their edges
        float sky = 1., skyN = 0.; vec4 bw = vec4(bond ? m2.zw : vec2(0.), bo); if (bond) disp *= BK_DEPTH;
#if DMIN < 45
        if (RELIEF && CDEEP > 0 && !cut && disp > 0. && dist < (brk ? 14. : 45.) && thin > 0.) {         // displacement: march the height field, refine by secant, then self-shadow toward the sun
            float fade = (brk ? smoothstep(14., 5., dist) : smoothstep(45., 22., dist)) * smoothstep(.0, .25, dot(N, V)) * thin; vec3 vt = vec3(PM * vec2(dot(V, T), dot(V, B)), max(dot(V, N), .18)); float lod = .5 * log2(max(max(dot(gx, gx), dot(gy, gy)) * 4194304., 1.)); float jit = ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.));
            const int LOOKS = TIER < 2 ? 14 : 28, SUNS = TIER < 2 ? 4 : 7; float n = mix(26., 9., vt.z) * mix(.5, 1., fade) * (TIER < 2 ? .55 : 1.); n = min(n, 3. + 2. * length(vt.xy) / vt.z * disp * fade / max(length(gx), length(gy))) /* two steps for each pixel's width of the sheet: the heights read there hold nothing finer */; vec2 step2 = -vt.xy / vt.z * disp * fade / n; float layer = 1. / n, z = 1. - layer * jit, hp = 1., zp = 1.; vec2 q = st + step2 * jit; float h = relief(q, m0.w, lod, bw);
            for (int i = 0; i < LOOKS; i++) { if (h >= z || z <= 0.) break; hp = h; zp = z; q += step2; z -= layer; h = relief(q, m0.w, lod, bw); }
            float a0 = h - z, a1 = zp - hp; float w = clamp(a0 / max(a0 + a1, 1e-4), 0., 1.); st = q - step2 * w; hgt = mix(h, hp, w); ao *= mix(1., bond ? 1. : lime > 0. ? mix(.45 + .55 * smoothstep(.05, .75, hgt), 1., lime) : wood ? (skin == BARKSC ? .78 + .22 * smoothstep(.02, .30, hgt) : .62 + .38 * smoothstep(.05, .75, hgt)) : .45 + .55 * smoothstep(.05, .75, hgt), fade);
            if (bond && BK_SKY > 0.) { sky = jointSky(st, hgt, m0.w, lod, bw, disp / inv, inv); skyN = fade; }
            if (uSunCol.w > 0.) { vec3 lt = vec3(PM * vec2(dot(uSunDir.xyz, T), dot(uSunDir.xyz, B)), dot(uSunDir.xyz, N)); if (lt.z > .03) { vec2 ls = lt.xy / max(lt.z, .12) * disp * fade; float occ = 0.; for (int i = 1; i <= SUNS; i++) { float t = (float(i) - jit * .8) / float(SUNS); occ = max(occ, (relief(st + ls * t * (1. - hgt), m0.w, lod, bw) - mix(hgt, 1., t)) * (1.2 - t)); } sunVis = 1. - sat(occ * 7.) * fade; } }
        }
#endif
        if (bond) { float fine = fract(m2.w * .01) * 100. * max(length(gx), length(gy)); fine = 1. + 5. * smoothstep(.45, 1.4, fine); gx *= fine; gy *= fine; }      // bricks smaller than a pixel: each takes its own place of the sheet, so only the average may show, or far walls sparkle
        float sl = bond ? seamLod(bid, gx, gy) : -1.; vec4 c, nt; if (brk) { brickTex(vec3(st, m0.w), gx, gy, c, nt); if (gap < .10) { float px = max(length(gx), length(gy)) * PT * .7 + 1e-4, j = sat((.0036 - gap) / px + .5) * min(1., .0072 / px); c = mix(c, vec4(textureLod(uAlb, vec3(st, m0.w), 9.).rgb * .09, .10), j); nt.xy = mix(nt.xy, vec2(.5), j); } /* where two bonds meet the bricks are cut: a joint like all the others, with the same sand or dirt in it */ } else { c = sl < 0. ? textureGrad(uAlb, vec3(st, m0.w), gx, gy) : textureLod(uAlb, vec3(st, m0.w), sl); nt = sl < 0. ? nrmG(vec3(st, m0.w), gx, gy) : nrmL(vec3(st, m0.w), sl); }
        if (bond && vE.w > 0. && vE.w < .02) sky = mix(1., sky, .25);      // paint fills the joints
        if (bond) ao *= BK_SKY > 0. ? mix(1. - .34 * sat(.83 - c.a), sky, skyN) : .84 + .16 * smoothstep(.2, .8, c.a);      // too far for the relief: the same shade from the height alone
        float mort = bond ? sat((.80 - c.a) * 2.8) : 0.;      // the share of mortar in this pixel: runs with the height, so it stays true in the coarser levels of the sheet
        if (IS(PRESSB)) { c.rgb = mix(c.rgb, mix(vec3(.100, .036, .032), vec3(.52, .35, .31), mort), .82); if (tone > -3.) tone *= .5; }      // pressed brick of 1999 (Lerner): one even crimson, narrow light joints (feb21 1586)
        if (mort > 0. && uSunCol.w > 0. && skyN < 1.) {      // and the sun: the arrises above and beside shade part of every joint, at any distance (a third of it: with more, pale mortar in the sun sinks to the tone of the brick and the bond is gone from 20 m on, which no photograph shows)
            vec3 lt = vec3(dot(uSunDir.xyz, T), dot(uSunDir.xyz, B), dot(uSunDir.xyz, gN)); vec2 s = min(abs(lt.xy) / max(lt.z, .05) * m2.y * 83., vec2(1.)); sunVis *= 1. - (1. - skyN) * mort * (1. - (1. - s.y * .35) * (1. - s.x * .15)); }
        if (bond && floor(vE.y * 255. + .5) == 124. && vE.w < .02) { c.rgb = mix(c.rgb, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * .82, .55 * smoothstep(.55, .72, c.a)); if (tone > -3.) tone *= .5; }      // the even brick between glazed headers
        if (IS(PALEBR)) { vec3 q = textureLod(uAlb, vec3(st, m0.w), 9.).rgb; const vec3 L = vec3(.3, .59, .11); if (bond && dist < 25.) { float z = exp2(clamp(3.5 - log2(max(length(gx), length(gy)) * 2048. + 1e-6), 0., 6.)); if (z > 1.01) { float l = dot(c.rgb, L), m = dot(textureGrad(uAlb, vec3(st, m0.w), gx * z, gy * z).rgb, L), e = l - m; if (e > 0.) c.rgb *= mix((m + .07 * m * tanh(e / (.07 * m + 1e-4))) / max(l, 1e-4), 1., mort); } }      /* the scan's bricks are full of pale sand, which this tint turns into equal white crumbs: grains keep a sixteenth above the tone of their brick */
            c.rgb = mix(c.rgb, q * dot(c.rgb, L) / dot(q, L), mix(.6, .94, mort)); c.rgb = mix(c.rgb, q, .15) * (1. - .12 * mort); tone *= .6; }      // one cream for all bricks, but as light and dark as they are: with the joints drawn half as strong such a house read as plaster from across the street
        if (FLAG(2)) {                             // blend in a rotated, rescaled copy to break visible tiling
            mat2 rm = mat2(.62, .785, -.785, .62) * .83; vec2 s2 = rm * st + 3.7; float w = smoothstep(.35, .65, vnoise(vP.xy * .55) * .7 + vnoise(vP.xy * 2.3) * .3); c = mix(c, textureGrad(uAlb, vec3(s2, m0.w), rm * gx, rm * gy), w); nt = mix(nt, nrmG(vec3(s2, m0.w), rm * gx, rm * gy), w * .8);
        }
        alb = c.rgb * m0.rgb * (vE.w > 0. && vE.w < .02 ? tint : mix(tint, vec3(sqrt(dot(tint, vec3(.25, .6, .15)))), .7 * mort)); if (IS(HALLB) && bond) { if (vP.y > 179.5 && vP.y < 199.6 && vP.x < -34.5 && vP.x > -91.2) {      /* Pupin: broad pale joints that keep their light in the sun, faces of a dusty red, one brick in sixteen nearly black (kid 950 at 80 pixels to the metre) */ float dk = step(hash12(bid + 7.7), .06) * smoothstep(75., 40., dist); alb *= mix(.80 - .34 * dk, 1.72, mort); } else if (vP.y > 124.5 && vP.y < 135.1 && vP.x < -27.5 && vP.x > -33.3) alb *= mix(1.24, .44, mort) * (vP.x < -33.1 ? .60 : 1.55) * pow(max(dot(alb, vec3(.333)), .01) / .07, -.45 * (1. - mort));      /* the plant room on the north plaza: joints as dark as its bricks (kid 912, tour 532) */
            else alb *= .94 + .36 * mort; }
        if (abs(vP.x - .35) < 29. && vP.y > 159.9 && vP.y < 195.5 && vP.z > 46.9 && gN.z < .6) {      // the Schapiro Center: pale even stone without clouds, red brick with light joints (kid 908 and 912, tour 512)
            if (IS(E_JURA)) alb = mix(alb, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint, .86) * vec3(1.37, 1.62, 2.05);      /* an even, neutral grey (27 April 2026) */ else if (bond) alb *= mix(vec3(1.35, 1.40, 1.75), vec3(2.75, 3.1, 3.8), mort); }
        if (IS(WOOD)) { oak(c.rgb, tint, alb); oldDeck(c.rgb, tint, alb); } if (lime > 0.) { vec2 sl2 = nt.xy * 2. - 1.; lightMortar(lime, c.a, tint, alb, sl2); nt.xy = sl2 * .5 + .5; } vec3 nn; nn.xy = (nt.xy * 2. - 1.) * PM * m1.w * calm(mat, gx / inv, gy / inv); nn.z = sqrt(max(.05, 1. - dot(nn.xy, nn.xy))); N = normalize(T * nn.x + B * nn.y + N * nn.z); if (dot(cutN, cutN) > .1) N = normalize(cutN + .3 * (N - gN)); else if (bond && BK_TILT > 0.) { vec3 bs = brickSet(bid); N = normalize(N + (T * bs.y + B * bs.z) * BK_TILT); }
        rough = m1.y < 0. ? sat(-m1.y * (.8 + .4 * nt.b)) : sat(nt.b * m1.y); metal = m1.z;
#ifdef INST
        if (IS(WOOD) && doorPart()) doorVarnish(doorAt(vL), vLN, dist, alb, rough, N, gN, ao);
        if (vE.w > .003 && vE.w < .005) tableBoards(m0.w, tint, dist, alb, N, gN, rough);
#endif
        if (brk) {                                          // bricks: +-3 % one to the next, a blue-grey one here and there; mauve and red drift into each other over a few metres; pale sand or moss in some of the joints; dark joints where the bond changes and along kerbs
            float drift = vnoise(vP.xy * .42 + 31.) * .48 + vnoise(vP.xy * 1.3 + 7.) * .37 + vnoise(vP.xy * 3.7 + 3.) * .3 - .575; alb *= mix(vec3(1.), vec3(.68, .76, .90), pk * step(.988, pr.y)) * (1. + pk * (.15 * (pr.x - .5) - .13 * smoothstep(.86, .90, fract(pr.x * 5.3 + pr.y * 2.9)) + .02)) * (1. + drift * vec3(.24, .17, .07)); if (IS(PLAZAB)) alb = mix(alb, vec3(dot(alb, vec3(.4, .5, .1))) * vec3(1.22, 1., 1.04), .05 + .20 * smoothstep(.45, .75, vnoise(vP.xy * .55 + 3.) * .6 + .4 * pr.y)) * vec3(.95, .80, .75); float fill = vnoise(vP.xy * .8 + 17.) * .42 + vnoise(vP.xy * 8.3 + 9.) * .58, open = smoothstep(.62, .25, c.a); alb *= mix(vec3(1.), IS(DECKBRICK) ? vec3(3.4, 3., 3.) : IS(PLAZAB) ? vec3(1.15, .95, .92) /* joints of Low Plaza are dark (sept 1806, kid 182 and 188) */ : vec3(2.1, 1.75, 1.7), open); alb = mix(alb, vec3(.24, .18, .15), open * (IS(PLAZAB) ? .10 : .6) * smoothstep(.74, .84, fill)); alb = mix(alb, vec3(.085, .105, .040), open * (IS(PLAZAB) ? 0. : .8) * smoothstep(.31, .22, fill)); float px = max(length(dFdx(vP.xy)), length(dFdy(vP.xy))) * .7 + 1e-4; if (IS(PLAZAB)) alb = mix(alb, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint * vec3(.84, .71, .66), .45 * (1. - open)); if (IS(HERRING) || IS(DECKBRICK)) brickArea(vP.xy, IS(DECKBRICK), textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint, open, alb); if (IS(HERRING)) oldBrick(vP.xy, pr, open, px, pk, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint, alb, rough, ao);
            N = normalize(N + (gN.z > .9 ? vec3(brickTilt(pr) * pk - bedSlope(vP.xy), 0.) : vec3(vnoise(vP.xy * 1.2 + 11.) - .5, vnoise(vP.xy * 1.2 + 53.) - .5, 0.) * .026));      // the bed has settled in hollows and humps; they show in the sheen
            if (IS(TANPAVER)) { float h = fract(pr.x * 5.93 + pr.y * 2.31); alb *= vec3(.94, .88, .885); alb *= 1. + pk * (.36 * (pr.x - .5) - .26 * smoothstep(.88, .97, fract(pr.x * 7.31 + pr.y * 3.7)) - .10 * streak(pr) /* a stripe through every face cut the squares in two: they read as planks (photograph of 30 November 2026) */ + (pr.y - .5) * vec3(.13, .03, -.03) + (h < .16 ? vec3(.10, .07, -.05) : h > .87 ? vec3(-.12, -.13, -.09) : vec3(0.)) + .42 * smoothstep(.972, .984, fract(pr.y * 9.17 + pr.x))); vec2 q = vec2(.5 * PL) - abs(gBrk); float o = max(length(dFdx(vP.xy)), length(dFdy(vP.xy))) * .35 + .0012, w = .0036 + .0040 * fract(pr.y * 4.7); alb *= 1. - .80 * pk * min(1., 2. * w / o) * max(smoothstep(w + o, w - o, q.y), .90 * smoothstep(w * .8 + o, w * .8 - o, q.x)); } if (IS(TANPAVER)) alb = mix(alb, dot(alb, vec3(.3, .6, .1)) * vec3(.66, .78, .90), .70 * pk * step(.984, fract(pr.x * 3.17 + pr.y * 8.9)));      /* slate-blue units put in for lost ones (autumn film, 950) */ if (IS(TANPAVER)) clinker(PM * vP.xy, pr, length(fwidth(vP.xy)) * .7, pk * .30, alb);                            // buff, pinkish and grey units mixed
            if (IS(DECKBRICK) && vP.y > 173.3 && vP.y < 176.7 && vP.x < -58.1 && vP.x > -67.25) alb = vec3(.089, .035, .030) * (.80 + .40 * pr.x) * (1. + drift * .5) * mix(1., .62, open);      // the mat of new red bricks before Pupin's doors (drone1 186, 188, drone2 330)
#if TIER > 0
            if (IS(DECKBRICK) && vP.x > 72. && vP.x < 101. && vP.y > 12. && vP.y < 70.) { vec3 e = textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint; alb = mix(alb, e * pow(max(dot(alb, vec3(.3, .6, .1)) / max(dot(e, vec3(.3, .6, .1)), 1e-4), .02), .72), .72) * vec3(1.05, 1.12, 1.34); }      // the court before Avery: one even rose red, hardly a brick apart from the next (tour 826 to 842, against the slabs beside it)
            if (IS(DECKBRICK) && vP.x > 125. && vP.x < 145. && vP.y > -69.6 && vP.y < -59.6 && vP.z > 48. && UPTO(45.)) deckLime(vP.xy, textureLod(uAlb, vec3(st, m0.w), 3.6).a - textureLod(uAlb, vec3(st, m0.w), 9.).a, pr, alb, rough);
            if (IS(TANPAVER) && vP.x > 178. && vP.x < 202. && vP.y > 13. && UPTO(45.)) sipaFoot(vP.xy, textureLod(uAlb, vec3(st, m0.w), 3.6).a - textureLod(uAlb, vec3(st, m0.w), 9.).a, pr, max(length(dFdx(vP.xy)), length(dFdy(vP.xy))) + 1e-4, alb, rough);
#endif
            if (IS(DECKBRICK) && vP.x > 110. && vP.z > 47.5 /* on the deck only, not in the lane under it */ && (vP.x < 138. || vP.y > -21. || vP.x > 145.) /* none on the walk east of the lawn (tour 1170, sept 776) */ && UPTO(60.)) { float rs = resin(vP.xy) * smoothstep(60., 45., dist); alb = mix(alb, dot(alb, vec3(.3, .6, .1)) * vec3(.60, .56, .55), .80 * rs); rough = mix(rough, .72, rs); N = normalize(mix(N, gN, .7 * rs)); }      // lost bricks filled with resin (1010)
        }
#ifdef INST
        if (wood) bark(mat, st, m0, gx, gy, c, tint, T, B, gN, dist, alb, N, rough, ao);
        if (IS(SUNDIALM)) { N = gN; sundial(m0, inv, tint, gN, dist, alb, N, rough, ao); }
#if KIND == 0
        if (IS(ALMAST)) { N = gN; almaStone(vL, normalize(vLN), dist / (min(uProj[1][1], 1.664) * PIXH * .5) / max(sqrt(abs(dot(gN, V))), .3), int(vE.x * 255. + .5) / 16, vUV, vE.y * .05, alb, N, rough, ao); }
#endif
#endif
        if (IS(IVY) || IS(LEAFBED)) { float t = vnoise(vP.xy * 6.3) * .55 + vnoise(vP.xy * 2.3 + 4.) * .45; t = smoothstep(.25, .75, t); alb *= IS(IVY) ? mix(vec3(.80, .82, .88), vec3(1.16, 1.14, 1.10), t) : vec3(.80 + .36 * t) * vec3(.56, .41, .37) * mix(1.40, .68, smoothstep(.40, .10, V.z)); }      // clumps of whorls stand taller and catch the light; a leaf bed is russet, seen flat no paler than from above (tour 304, 348)
#ifndef INST
        if (IS(LEAFBED)) { vec3 h = drift3(vP.xy * 9., 0.) * .36; alb *= 1. + h.x * vec3(.05, .28, .42) + h.y * .34; float g = smoothstep(.60, .74, vnoise(vP.xy * .83 + 9.) * .62 + vnoise(vP.xy * 5.7) * .38); alb = mix(alb, vec3(.062, .082, .030) * (.5 + c.a), .18 * g); }      // tan, brown and pink leaves side by side, tufts of green between them
#endif
        if (hexa && pk > 0.) alb *= 1. + pk * .045 * (pr.x - .5);      // each paver its own tone
        if (hexa) { float old = smoothstep(.56, .70, vnoise(vP.xy * .21 + 3.) * .7 + vnoise(vP.xy * 1.1) * .3), j = 1. - smoothstep(mix(.28, .50, old), mix(.44, .74, old), c.a), dust = (1. - old) * .85 * smoothstep(.58, .40, vnoise(vP.xy * 5.3 + 21.) * .6 + vnoise(vP.xy * .9) * .4), jw = 1. - smoothstep(.36, .56, c.a);
            alb = mix(alb, m0.rgb * tint * vec3(.036, .034, .032), j * mix(.62, .90, old)); alb = mix(alb, m0.rgb * tint * vec3(.082, .078, .074), jw * dust); ao = mix(ao, vE.z, jw * max(dust, .35)); }      // blocks laid tight: thin dark joints that fade where dust fills them; older patches have worn wide open
        if (units) {
            vec2 e = abs(sf), fw = vec2(fwidth(vP.x), fwidth(vP.y)) + 1e-4; float h1 = hash12(sid + 5.), h2 = hash12(sid * 1.7 + 31.), seen, j = 0.; vec2 g;
            if (IS(SETT)) {                              // split granite, tops rounded by wear, dark dirt between
                vec2 e2 = e * e, e4 = e2 * e2; float s = pow(e4.x * e.x + e4.y * e.y, .2), d = (1. - s) * sb.y - .002 - .009 * (vnoise(vP.xy * 17.) - .3) - .006 * (vnoise(vP.xy * 43. + 9.) - .4); g = sign(sf) * vec2(e4.x / sb.x, e4.y / sb.y); g /= length(g) + 1e-4; float px = dot(abs(g), fw); seen = clamp(1.4 - max(fw.x / .33, fw.y / .166) * 1.7, 0., 1.);
                alb *= mix(1., .82 + .36 * h1, seen) * mix(vec3(1), mix(vec3(.95, 1., 1.06), vec3(1.06, 1., .94), h2), .8 * seen); j = 1. - clamp(d / px + .5, 0., 1.); j = mix(.22, j, seen); float ed = smoothstep(.046, -.004, d), gr = vnoise(vP.xy * 140.), pk2 = vnoise(vP.xy * 5.1); alb *= 1. - (.18 + .26 * pk2) * ed * seen; alb = mix(alb, mix(vec3(.026, .025, .023), vec3(.054, .051, .045), pk2) * (.55 + .9 * gr), j * .9); N = normalize(N + vec3(g * (.60 * ed * ed + .12 * s) * (1. - j) + (vec2(h1, h2) - .5) * .12, 0.) * seen); ao *= 1. - .25 * j - .10 * ed * seen;
                rough = min(1., rough + .12 * j);
            } else deckSkin(vP.xy, dk, sid, sf, sb, gN, alb, N, rough, ao);
        }
        if (WEAR && FLAG(8) && gN.z > .9) { vec2 dx1 = dFdx(vP.xy), dy1 = dFdy(vP.xy); vec4 wr = wear(mat, vP.xy, max(length(dx1), length(dy1)) * .7 + 1e-4); alb *= wr.rgb; rough *= wr.w;
#ifndef INST
            if (IS(AGGR) && gFresh.w > 0.) { alb = gFresh.rgb; hgt = .5; }
            if (IS(PLAZAB)) { alb *= vec3(.240, .110, .087) / max(textureLod(uAlb, vec3(.5, .5, m0.w), 9.).rgb * m0.rgb * tint * vec3(.90, .76, .70), vec3(.01));      /* the bricks of 2026: an even warm red */ vec2 w = vec2(max(length(dx1), length(dy1)) * .7 + 1e-4, 0.); float c = cornerStone(vP.xy), in0 = smoothstep(-w.x, w.x, c); if (in0 > 0.) { alb = mix(alb, freshStone(vP.xy, vec2(3., 9.), w.x) * (1. - .40 * line(c, .004, w.x)), in0); N = normalize(mix(N, vec3(0., 0., 1.), in0)); rough = mix(rough, .82, in0); ao = mix(ao, 1., in0); } }
#endif
            if (gTilt != vec2(0.)) N = normalize(N + vec3(gTilt, 0.));
#ifndef INST
            if (IS(ASPH) || IS(WALKM)) streetMarks(vP.xy, dx1, dy1, hgt, gN, IS(WALKM), alb / max(wr.rgb, vec3(.05)), alb, rough, N, ao);
#endif
        }
#ifndef INST
        if (IS(KERB)) edgeStone(vP, vE.x > .998 ? 1. : vE.x > .995 ? 2. : vE.x * .5 - .16, max(length(dFdx(vP)), length(dFdy(vP))) * .7 + 1e-4, gN, textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint, alb, rough, ao, N);
        if (IS(KERB) && vE.w > .02) steelEdge(vP, vE.w, gN, max(length(dFdx(vP)), length(dFdy(vP))) * .7 + 1e-4, alb, rough, ao);
#endif
        if (IS(CATHST)) { cathStone(cb, vP, gN, T, B, c.rgb / max(textureLod(uAlb, vec3(st, m0.w), 9.).rgb, vec3(.05)), cpx, tint, alb, N, rough, ao); if (cb.m == 7) emit = cathGlow(cb, vP, cpx) * LAMPS * 5.5 * step(alb.r + alb.g, .5); }
        if (step1 || IS(PALEGR)) { vec3 q = textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint; float d = dot(alb, vec3(.3, .59, .11)) / dot(q, vec3(.3, .59, .11)); alb = mix(alb, q, laid || IS(PALEGR) ? .15 + .62 * smoothstep(.86, .45, d) : .52 + .30 * smoothstep(.86, .45, d)); }      // feet and grime even out the grain, the black mica most of all
        if (laid && step1) stepStone(uv, vE, vec2(length(vec2(dFdx(uv.x), dFdy(uv.x))), length(vec2(dFdx(uv.y), dFdy(uv.y)))) * .7 + 1e-4, T, vP, alb, rough, N, ao, uv.y < 0., IS(STEPPINK));
        else if (laid) { float u = dot(vP.xy, slT.xy); alb *= mix(vec3(.90, .89, .87), vec3(1.08, 1.08, 1.09), hash12(vec2(slab.x, 77.))); slabJoint(slab.y, .008, length(vec2(dFdx(u), dFdy(u))) * .7 + 1e-4, .8, slT, alb, N); }
#ifndef INST
        if ((step1 && !laid) || ((IS(GRANITEM) || IS(PALEGR)))) agedGranite(vP, gN, T, dist, .85 - .45 * zoneOf(vP.xy, vec4(-46., 46., -106., -38.)), alb, rough, N);
#endif
#if TIER > 0
        if (vP.x > 110. && vP.x < 200. && vP.z > 48.35 && vP.z < 49.65 && UPTO(45.)) { float rx = max(length(dFdx(vP)), length(dFdy(vP))) * .7 + 1e-4; if ((IS(STEPM) || IS(PALEGR)) && vP.x > 180. && vP.y > 17.) sipaSteps(vP, gN, rx, alb, N, rough, ao); else if (IS(GRANITEM) && vP.x < 168. && vP.y > -73. && vP.y < -12.) buffGranite(vP, gN, rx, alb, rough); }      // Revson Plaza (deck.glsl)
#endif
        if (IS(STACKB) && gN.z > .5) { float x = uv.x / .1067, f = fract(x), d = min(f, 1. - f) * .1067, w = fwidth(uv.x) + 1e-4, j = clamp((.003 - d) / w + .5, 0., 1.) * min(.006 / w, 1.); alb *= mix(1., .86 + .28 * hash11(floor(x) + 31.), clamp(1.4 - w * 18., 0., 1.)); alb = mix(alb, vec3(.150, .128, .122), j * .7); ao *= 1. - .2 * j; }      // the course that closes a planter's wall, laid flat
        if (IS(STACKB) && abs(gN.z) < .5) {              // plaza walls: smooth clay units of 4 by 8 inches set upright, joint over joint
            const vec2 bs = vec2(.1016, .2134); vec2 q = vec2(uv.x, uv.y + vE.y * bs.y), id = floor(q / bs), fr = fract(q / bs), d = min(fr, 1. - fr) * bs, fw = vec2(fwidth(q.x), fwidth(q.y)) + 1e-4, h = hash22(id + 71.), cov = clamp((vec2(.0025) - d) / fw + .5, 0., 1.) * min(.0050 / fw, 1.); float j = max(cov.x * .45, cov.y), seen = clamp(1.4 - max(fw.x / bs.x, fw.y / bs.y) * 2., 0., 1.);
            alb *= mix(vec3(1.), mix(vec3(.91, .90, .94), vec3(1.09, 1.08, 1.05), h.x), seen); alb = mix(alb, vec3(.190, .150, .142) * (.40 + 1.2 * vnoise(uv * vec2(2.3, 5.1))), j * (h.y > .25 ? .80 : .50)); rough = min(1., rough + .35 * j); vec2 nd = vec2(sign(fr.x - .5), sign(fr.y - .5)) * smoothstep(vec2(.0085), vec2(.0032), d) * clamp(.006 / fw, 0., 1.); N = normalize(N + (T * (nd.x * .28 + (h.x - .5) * .03) + B * (nd.y * .28 + (h.y - .5) * .02)) * (1. - j)); ao *= 1. - .2 * j;
        }
        if (IS(QUARRY) && abs(gN.z) < .5) {              // Fairchild's screens: ram-pressed tiles of 5 by 10 inches, joint over joint, pointed in pinkish grey; here and there a patch pointed again in a dark mortar
            alb = mix(alb * vec3(1.6, 1.25, 1.1), vec3(.300, .068, .046) * tint, .92);      // one even vermilion in all five films, hardly a tile darker than the next (feb21 698, 706, kid 1174, tour 680, drone2 350)
            const vec2 bs = vec2(.127, .254); vec2 id = floor(uv / bs), fr = fract(uv / bs), d = min(fr, 1. - fr) * bs, fw = vec2(fwidth(uv.x), fwidth(uv.y)) + 1e-4, h = hash22(id + 13.), jw = vec2(.0085) + .003 * (vec2(vnoise(uv * vec2(3.1, 17.)), vnoise(uv * vec2(17., 3.1) + 5.)) - .5), cov = clamp((jw * .5 - d) / fw + .5, 0., 1.) * min(jw / fw, 1.); float j = max(cov.x, cov.y), seen = clamp(1.4 - max(fw.x / bs.x, fw.y / bs.y) * 2., 0., 1.);
            vec2 e = floor(uv / bs + .5), nd = vec2(sign(fr.x - .5), sign(fr.y - .5)) * smoothstep(vec2(.0095), vec2(.0036), d) * clamp(.006 / fw, 0., 1.); float drag = vnoise(vec2(uv.x * 330., uv.y * 5. + h.y * 40.)), patch2 = step(.97, hash12(floor((e + vec2(3., 2.) * h.xy * .6) / vec2(6., 5.)) + 41.));
            alb *= mix(vec3(1.), mix(vec3(.965, .94, .94), vec3(1.035, 1.06, 1.06), h.x), seen) * (1. + (drag - .5) * .16 * clamp(.0022 / fw.x, 0., 1.)); patch2 *= step(.24, hash12(floor(uv / bs * 2. + .5) + 91.));      /* scraps of the first pointing are left in it */ vec3 mortar = mix(vec3(.43, .325, .255), vec3(.075, .034, .030), patch2) * (.80 + .4 * vnoise(uv * vec2(5.3, 9.1)));
            mort = max(mort, j); alb = mix(alb, mortar, j * .92); rough = mix(rough * (.88 + .24 * h.y), .92, j); N = normalize(N + (T * (nd.x * .34 + (h.x - .5) * .05 * seen) + B * (nd.y * .34 + (h.y - .5) * .05 * seen)) * (1. - j)); ao *= 1. - .18 * j;
        }
        if (IS(ECBRICK) && abs(gN.z) < .5) {             // East Campus: smooth face brick of 4 by 8 inches in running bond, courses set on end (vE.w > 0); the tint is the brick, its mortar follows from it: pinkish with the red, umber with the white, violet grey with the plum
            bool end = vE.w > 0.; vec2 bs = end ? vec2(vE.y * .51, vE.w * .255) : vec2(.2032, .1016), q = end ? uv : uv / bs, fw = vec2(fwidth(q.x), fwidth(q.y)) * bs + 1e-4; if (!end) q.x += .5 * mod(floor(q.y), 2.); vec2 id = floor(q), fr = q - id, d = min(fr, 1. - fr) * bs, h = hash22(id + 29.), h2 = hash22(id * 1.3 + 7.);
            vec2 jw = vec2(.0098) + .0030 * (vec2(vnoise(uv * vec2(3.7, 19.)), vnoise(uv * vec2(19., 3.7) + 5.)) - .5), cov = clamp((jw * .5 - d) / fw + .5, 0., 1.) * min(jw / fw, 1.); float j = max(cov.x, cov.y), seen = clamp(1.4 - max(fw.x / bs.x, fw.y / bs.y) * 2., 0., 1.), pale = smoothstep(.13, .21, tint.g), dark = smoothstep(.085, .065, tint.r), red = (1. - pale) * (1. - dark);
            alb = mix(alb, vec3(.487, .437, .333) * m0.rgb * tint, mix(.62, .84, pale)); vec3 v = mix(vec3(.80, .77, .82), vec3(1.20, 1.23, 1.17), h.x); if (h.y > .97) v *= vec3(1.08, 1.12, 1.06); if (h.y < .07) v *= vec3(.80, .84, .92); v = v * red + mix(vec3(.945, .945, .94), vec3(1.05, 1.05, 1.045), h.x) * pale + mix(vec3(.74), vec3(1.26, 1.22, 1.28), h.x) * dark; alb *= mix(vec3(1.), v, seen);
            float bloom = vnoise(fr * vec2(3., 1.6) + h2 * 50.) * vnoise(uv * vec2(1.9, 3.3)); alb += (dark * .030 + red * .010) * smoothstep(.22, .6, bloom) * vec3(.9, .92, 1.1);      // lime bloom on the dark units
            vec3 mortar = (vE.w > .7 ? .26 : 1.) * (vec3(.40, .285, .262) * mix(.36, 1., smoothstep(.080, .128, tint.r)) * red + vec3(.108, .096, .088) * pale + vec3(.104, .084, .076) * dark) * (.78 + .44 * vnoise(uv * vec2(4.3, 8.1))); if (abs(tint.r - .0723) < .0006) mortar = vec3(.088, .058, .054);      /* the tall red panels of the low block are laid in mortar of their own colour (sept 900, 904) */ mort = max(mort, j); alb = mix(alb, mortar, j * .94); rough = mix(rough * (.84 + .32 * h2.x), .92, j);
            vec2 nd = vec2(sign(fr.x - .5), sign(fr.y - .5)) * smoothstep(vec2(.0115), vec2(.0042), d) * clamp(.006 / fw, 0., 1.), tw = (h2 - .5) * vec2(.045, .040) * seen, e = (vec2(nd.x, nd.y) * .36 + tw) * (1. - j); if (end) e = e.yx; N = normalize(N + T * e.x + B * e.y); ao *= 1. - .18 * j;
        }
#ifndef INST
        bool sunk = IS(LIMEST) && vE.w == 0. && abs(vE.y * 255. - 251.) < .5;      // the groove between two courses of channelled stone (SUNK in world.h): one even dark line. Soot, clouds and the tone of single stones broke it into dashes; under a pixel and a half it goes softer
        if (sunk) alb = mix(alb, vec3(.41, .337, .25) * m0.rgb * tint, .7) * mix(gN.z > .7 ? .56 : .44, .74, smoothstep(1.5, .5, .025 * min(uProj[1][1], 1.664) * PIXH * .5 / dist));
#else
        const bool sunk = false;
#endif
        if (sunk) {} else if (FLAG(1) && pale) { float hz = 99.;
#ifndef INST
            vec2 gu = (vP.xy + gN.xy * .7 - uGzR.xy) * uGzR.zw; if (dist < 160. && all(greaterThan(gu, vec2(0.))) && all(lessThan(gu, vec2(1.)))) hz = vP.z - textureLod(uGz, gu, 0.).r;
#endif
            paleFace(mat, ashlar, flags == 1, stn, ashlar ? vec2(dot(vP.xy, T.xy), vP.z) : abs(gN.z) > .72 ? vP.xy : uv, gN, T, B, vec3(.41, .337, .25) * m0.rgb * tint, hz, alb, N, rough, ao);
        } else if (FLAG(1)) {                      // large-scale weathering
            bool wall = abs(gN.z) < .5, brick = bond || IS(STACKB) || IS(QUARRY) || IS(ECBRICK); vec2 q = abs(gN.z) > .72 ? vP.xy : uv; float a = texture(uAlb, vec3(q * .043, 23.)).g + texture(uAlb, vec3(q * .0117 + .37, 23.)).g; alb *= clamp(1. + (a / .53 - 1.) * (IS(ECBRICK) ? .20 : .45), .82, 1.15);
            if (IS(SLATEM)) { if (dist < 90.) slateWear(st, m2.zw, bid, max(length(gx), length(gy)) * (m2.w - floor(m2.w * .01) * 100.), alb, rough); alb *= 1. + tone * .10; }
            else if (bond) { bool glazed = tone < -3.; if (glazed) tone = 0.; brickWear(q, bid, tone, nt.b, IS(HALLB) || IS(CHAPELB) ? 1. : .5, dist, alb); if (glazed) { float j = smoothstep(.64, .48, c.a); alb = mix(vec3(.009, .020, .025) * (.7 + .8 * dot(c.rgb, vec3(2.6, 4., 1.))), alb, j); rough = mix(.38, rough, j); } }
            if (IS(WINGB)) {                             // Havemeyer extension: an even dark brick; from 47.55 up every second header of every second course is glazed bottle green; lime runs down from the sills of its ground floor
                float face = 1. - smoothstep(.82, .92, nt.b), c = floor(bid.x * .5); bool hall = vP.y < 99.5;
                if (hall) {                                  // the old hall: red stretchers, headers from purple to nearly black, sorted by nobody
                    float h = hash12(bid * vec2(1.7, 3.1) + 5.), z = vnoise(bid * vec2(.09, .05) + 3.); vec3 mean = textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint; alb = mix(alb, mean * mix(vec3(.60, .54, .55), vec3(.52, .49, .57), z) * (.80 + .40 * hash12(bid + 3.)), .78 * face); alb = mix(vec3(.33, .285, .245) * (.76 + .36 * vnoise(uv * 5.)), alb, 1. - smoothstep(.76, .90, nt.b));      // broad pale mortar (sept 1364)
                    if (bid.x < 900. && mod(bid.x, 2.) > .5) { float k = face * (h < .24 ? .70 : h < .52 ? .48 : h < .78 ? .28 : .08); alb = mix(alb, vec3(.020, .012, .015), k); rough = mix(rough, .5, k * .5); }
                } else alb = mix(alb, textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint * (mod(bid.x, 2.) > .5 ? vec3(.84, .72, .62) : vec3(.95, .80, .67)) * (.84 + .32 * hash12(bid + 3.)), .86 * face); if (!hall) alb = mix(vec3(.52, .43, .34) * (.86 + .24 * vnoise(uv * 5.)), alb, 1. - smoothstep(.80, .91, nt.b));      // pale mortar
                if (hall) {} else if (vP.z > 47.56 && bid.x < 900. && mod(bid.x, 2.) > .5 && mod(bid.y, 2.) < .5 && mod(c + bid.y * .5, 2.) < .5) { float k = face * (.44 + .22 * hash12(bid)) * mix(1., .30, smoothstep(9., 26., dist)); alb = mix(alb, vec3(.028, .044, .040), k); rough = mix(rough, .34, k * .8 * smoothstep(34., 9., dist)); }
                else if (vP.z < 47.40 && vP.z > 45.6 && gN.z < .5) { float s = abs(gN.x) > .5 ? vP.y - 105.55 : -59.9 - vP.x, x = abs(mod(s + 3.05, 6.1) - 3.05), d = 47.42 - vP.z, n = vnoise(vec2(s * 5.3, 3.)) * .45 + vnoise(vec2(s * 17., vP.z * .7 + 8.)) * .35 + vnoise(vec2(s * 43., vP.z * 1.6)) * .20, len = .25 + 1.5 * vnoise(vec2(s * 2.3, 21.));
                    alb = mix(alb, vec3(.27, .24, .27), .5 * smoothstep(2.2, 1.7, x) * step(-2.4, s) * step(s, 14.6) * smoothstep(1.7, .1, d) * smoothstep(.15, .6, vnoise(vec2(s * 2.1, vP.z * .9)))); alb = mix(alb, vec3(.40, .385, .44), smoothstep(.47, .78, n) * smoothstep(2.25, 1.95, x) * step(-2.4, s) * step(s, 14.6) * smoothstep(len, len * .15, d) * (.38 + .55 * vnoise(vec2(s * 60., vP.z * 11.)))); }
            }
            if (wall) {                                     // rain: long runs, stronger under the cornice; soot and splash at the foot
                float r1 = vnoise(vec2(q.x * 1.7, q.y * .06)), r2 = vnoise(vec2(q.x * 5.3, q.y * .13 + 7.)), r3 = vnoise(vec2(q.x * 15., q.y * .21 + 3.)), runs = r1 * .5 + r2 * .3 + r3 * .2, lay = vnoise(vec2(q.x * .11 + 9., q.y * .55)); if (IS(GRANITEM) || IS(PALEGR) || IS(PINKGRAN)) { r1 = vnoise(q * vec2(1.7, 1.1)); r2 = vnoise(q * vec2(4.3, 2.9) + 7.); r3 = vnoise(q * vec2(9.7, 7.1) + 3.); runs = r1 * .5 + r2 * .3 + r3 * .2; } /* granite takes damp in clouds; stripes made low walls and benches look like boards */ bool clean = vE.w > 0. && vE.w < .02; if (clean && !bond) alb = mix(alb, vec3(.41, .337, .25) * m0.rgb * tint, .72); if (clean && bond) paintedBrick(q, bid, textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint, tint, smoothstep(.74, .56, c.a), max(length(gx), length(gy)) / inv, gN.y > .5, alb);
                alb *= mix((.86 + .20 * runs) * (.95 + .10 * lay), 1., clean ? .7 : abs(vE.x * 255. - 127.) < .3 ? .85 : 0.);      // 127: a stone that stands free, with no wall above it to send dirt down
                     // cleaned stone (Butler): mostly the mean of the scan
#ifndef INST
                float dl = vE.x * 255. / 127. * 8.; if (dl < 7.9) { float under = exp(-dl * 1.1), drip = smoothstep(.46, .80, r2 * .6 + r3 * .4 + .25 * exp(-dl * .5)) * exp(-dl * .42); if (IS(CONCR)) { vec3 bare = alb; castWall(q, dl, textureLod(uAlb, vec3(uv, m0.w), 8.).rgb * m0.rgb * tint, alb); alb = mix(alb, bare, smoothstep(6., 7.9, dl)); } else alb *= 1. - (brick ? clean ? .12 : .30 : .36) * max(under * .7, drip); }
                float hz = heightAbove(gN, dist); if (hz < 1.4) { float e = hz + (runs - .5) * .7 + (r3 - .5) * .15; float foot = smoothstep(1.0, .05, e); alb *= mix(vec3(1.), brick ? vec3(.74, .76, .76) : vec3(.70, .70, .66), foot * .75) * (1. - .22 * smoothstep(.12, .0, hz)); rough = min(1., rough + .06 * foot); }
#endif
            } else if (flags == 1 && abs(gN.z) > .5 && !brick) alb *= gN.z > 0. ? mix(vec3(.80, .80, .77), vec3(.62, .62, .57), sat(a * 1.9 - .5)) : vec3(.90, .89, .87);   // soot settles on ledges and keeps under them
            if (ashlar) { vec2 fw = vec2(fwidth(q.x), fwidth(q.y)) + 1e-4, d = abs(jd), jw = vec2(IS(PALEGR) ? .008 : IS(GRANITEM) || IS(PINKGRAN) ? .005 : .0026), cov = clamp((jw - d) / fw + .5, 0., 1.) * min(jw * 2. / fw, 1.); float j = max(cov.x, cov.y); mort = max(mort, j); alb *= mix(vec3(.93, .92, .90), vec3(1.065, 1.07, 1.08), tone); if (IS(BLUEST)) alb *= (.87 + .22 * tone) * (1. - .14 * step(.9, fract(tone * 7.3))); alb *= 1. - (IS(PALEGR) ? .74 : .42) * j; if (jw.x > .003) alb *= .93 + .14 * hash11(tone * 91.); rough = min(1., rough + .1 * j); vec2 nd = sign(jd) * smoothstep(.009, .003, d) * step(fw, vec2(.010)); N = normalize(N + (T * nd.x + B * nd.y) * .35); }
        }
        if (IS(E_SOIL)) alb = mix(alb, textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint, .85);      // no chips of wood in it
        if (IS(E_SOIL)) { float n = vnoise(vP.xy * 43.) * .55 + vnoise(vP.yx * 97. + 5.) * .45, f = smoothstep(18., 6., dist); alb *= mix(1., .50 + 1.0 * n, f); float grey = smoothstep(.42, .74, tint.g); alb *= mix(vec3(1.30, 1.02, .78), vec3(1.), grey); alb = mix(alb, mix(alb * 1.7, vec3(.26, .24, .22), grey), (.25 + .45 * grey) * f * smoothstep(mix(.70, .64, grey), .78, n)); }      // dry grey crumbs, a pale chip among them
        closeUp(mat, st / inv, gx / inv, gy / inv, PM, T, B, mort, alb, N, rough);      // detail.glsl
#if KIND == 0 && !defined(NOWEATHER)
        if (!sunk && weathered(mat) && !(vE.z < .002 && (abs(vE.w - .5) < .1 || IS(MARBLEM)))) {      // not in the rooms behind clear glass
            float hz = 99.;
#ifndef INST
            hz = heightAbove(gN, dist);
#else
            vec2 gu = (vP.xy - uGzR.xy) * uGzR.zw; if (dist < 160. && all(greaterThan(gu, vec2(0.))) && all(lessThan(gu, vec2(1.)))) hz = vP.z - textureLod(uGz, gu, 0.).r;
#endif
            weather(mat, bond || IS(STACKB) || IS(QUARRY) || IS(ECBRICK), pale, gN, dist, hz, laid ? abs(slab.y) : ashlar ? abs(pale ? stn.jd.x : jd.x) : 9., vE.z, alb, rough);
#ifndef INST
            if (IS(PRECAST) && vP.x > 158. && vP.x < 222. && vP.y > 17. && vP.y < 48. && vP.z > 48. && vP.z < 61. && UPTO(90.)) sipaCast(vP, gN, alb, rough);      // deck.glsl
#endif
        }
#endif
        if (FLAG(4)) { cls = 2. / 3.; if (IS(LAWN)) alb = lawnSurface(c, hgt, dist, V, gN, tint, N, rough, ao, sunVis); }
        if (IS(ROCKM) && vE.x > .93 && vE.x < .95) schist(vP, gN, dist / (min(uProj[1][1], 1.664) * PIXH * .5), alb, N, rough, ao);
#ifndef INST
        if (IS(BANKM)) slopeGrass(vE.y, hgt, dist, V, gN, alb, ao, sunVis);
        if (IS(ROOFPALE) && gN.z > .96 && tint.g > .74 && hallRoof(vP)) { alb = lowFelt(vP) ? vec3(.064, .058, .056) : tint * .36; deckRoof(tint, alb, gN, dist, alb, N, rough); } else if (IS(CITYROOF) && gN.z > .96 && vP.z > 60. && vP.z < 61. && abs(vP.x) < 36. && vP.y > 60. && vP.y < 116.) deckRoof(tint, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint, gN, dist, alb, N, rough); else if ((IS(CITYROOF) || IS(ROOFPALE)) && gN.z > .9) flatRoof(IS(ROOFPALE) ? tint * .72 : tint, gN, dist, alb, N, rough); else if (IS(ROOFTAR) && gN.z > .96 && vP.z > 47. && hallRoof(vP)) deckRoof(tint, textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint, gN, dist, alb, N, rough); else
        hueDrift(mat, bond, brk, gN, T, ashlar && pale ? stn.h : ashlar || laid ? fract(abs(bo) * 7.) : brk ? pr : vec2(-1.), pk, dist, alb);
#ifndef NOWEATHER
        if (brk && level && !IS(TANPAVER)) trodden(vP.xy, pr, pk, epx, dist, alb); if (IS(HERRING) && level && !own) wornField(vP.xy, pr, alb); if ((IS(HERRING) || IS(PLAZAB)) && level) alb *= mix(vec3(1.), vec3(.97, 1.42, 1.12), smoothstep(.01, .09, LAMPS) * smoothstep(1.25, 1.75, alb.r / max(alb.g, .002)) /* not the grey stones and pale joints among them */);      /* under the lamps the bricks are orange brown, not crimson (evenings of 5 October and 3 and 4 December 2026) */
        if (IS(LIMEST)) draggedShaft(gN, dist, alb, N);
#endif
#if KIND == 0 && !defined(NOWEATHER)
        if (!sunk && (pale || bond || FLAG(1) || IS(KERB) || laid || step1)) { if (broken > 0. && !bond) { alb *= 1.22; rough = min(1., rough + .1); } if (UPTO(26.) && !(SOFT && creep(mat) != 0)) knocks(vP, gN, T, B, epx, dist, bond, bid, bond ? smoothstep(.62, .30, c.a) : mort, ashlar && !IS(CATHST) ? jd : vec2(1.), bo, alb, N, rough, ao); }
        if (laid && UPTO(5.) && epx < .008) { if (step1) stepCrack(slab.x, uv.x - slab.x * 8. - 1., uv.y, vec2(vE.x * 5.1, vE.y * 2.04), T, epx, dist, alb, N, rough, ao); else copingCrack(slab.x, slab.y, vP, slT, epx, dist, alb, N, rough, ao); }
#ifndef INST
        if ((IS(WALKM) || IS(SLABM) || IS(AGGR)) && LAYING && gN.z > .9 && UPTO(11.) && epx < .012) slabCracks(vP, gN, epx, dist, alb, N, rough, ao);
#endif
#endif
        if (edgy) edgeWear(mat, vP, epx, hgt, level, rim, foot, alb, rough, N, ao);
        if (edgy && level && vP.x > 262. && vP.y < 150. && rim.o >= 0 && abs(rim.dz) < .05) {      // walks of Morningside Park
            if (IS(ASPH) && vE.x > .93 && vE.x < .95 && (creep(rim.o) > 0 || rim.o == CONCR)) parkRim(vP.xy, epx, rim.d, rim.o == CONCR, alb, rough, ao);
            if (IS(CONCR) && (creep(rim.o) > 0 || rim.o == ASPH) && rim.d < .13) parkStrip(vP.xy, epx, rim.o == ASPH ? max(0., .12 - rim.d) : rim.d, alb, rough, ao); }
        if (SILT && !IS(WATERM) && level && !(IS(ABLOCK) && gN.z > .7) /* boards let the sand fall through */ && dist < 260. && !(SOFT && creep(mat) != 0) && cls < .1 && abs(vP.z - textureLod(uGz, (vP.xy - uGzR.xy) * uGzR.zw, 0.).r) < .75) { float jt = brk ? smoothstep(.62, .25, c.a) : hexa ? 1. - smoothstep(.46, .74, c.a) : 0.; siltOn(mat, vP.xy, epx, jt, brk || hexa || units, jt > 0. ? textureLod(uAlb, vec3(st, m0.w), 9.).rgb * m0.rgb * tint : vec3(0.), foot, alb, rough, N, ao); if (hexa || brk) rough = max(rough, IS(TANPAVER) ? .505 : .52); if (hexa) { alb = mix(alb, vec3(dot(alb, vec3(.3, .6, .1))), .6); if (IS(HEXP)) { alb *= vec3(.985, 1.01, 1.012) * mix(1.02, .76, smoothstep(-119.5, -117.5, vP.y) * step(vP.y, -84.)); if (uSunCol.w > 0. && hexa) { /* coarse grains and open joints hide their shade from an eye that has the sun behind it and turn it to one that looks against it: beside the steps the field is .55 as bright looking north, beside Butler's attic two thirds of a matt sheet's looking south (September film, 528 and 1838) */ vec3 e = normalize(uCam.xyz - vP); float q = dot(e.xy, uSunDir.xy); alb *= 1. + .55 * q * SUNNY * (1. - WET); rough = mix(max(rough, .988), rough, sat(WET * 3.)); } float l = dot(alb, vec3(.3, .6, .1)), l0 = dot(textureLod(uAlb, vec3(st, m0.w), 4.5).rgb * m0.rgb * tint, vec3(.3, .6, .1)); alb *= mix(1., clamp(l0 / max(l, 1e-4), .62, 1.7), .42); }      /* a neutral grey of fine grain: the sheet alone was warm and speckled (sept 44, 528, 1838) */ hexRim(st * 1.4245, vP.xy, gN, epx, alb, N, ao, sunVis); float nv = dot(N, V), n0 = .75 * dot(gN, V); if (nv < n0) N = normalize(N + V * (n0 - nv)); /* arrises that lean away are hidden from a flat eye; they gleamed like white wire round every block (before Butler) */ } else if (brk) openJoint(sat((.76 - c.a) * (IS(DECKBRICK) ? .9 : IS(HERRING) ? .6 : 1.) * .85), gN, N, ao, sunVis); }      // silt.glsl, detail.glsl
        if ((SILT || TIER < 1) && !IS(WATERM) && uLitterR.w > 0. && gN.z > .8 && dist < 260. && cls < .99) {      // swept walks carry fewer leaves than lawns, beds keep them
            vec2 gu = (vP.xy - uGzR.xy) * uGzR.zw; float lies = smoothstep(.74, .45, abs(vP.z - textureLod(uGz, gu, 0.).r)); if (lies > 0.) fallen(vP, gN, epx, lies * (IS(LAWN) ? 1. : IS(BANKM) || IS(LEAFBED) || IS(LITTERM) || IS(IVY) || IS(E_SOIL) ? 1.25 : IS(E_MULCH) ? .5 : swept(vP.xy, foot.d, foot.h)), IS(LAWN) ? mix(1., .62, smoothstep(3., 14., dist)) : 1., IS(LAWN) ? LAWN_VEIL : 1., alb, N, rough, ao);
        }
#endif
        if (IS(BURLAP)) { float f0 = folds(uv), e = .006 + dist * .0012; vec2 dh = vec2(folds(uv + vec2(e, 0)), folds(uv + vec2(0, e))) - f0; N = normalize(gN - (T * dh.x + B * dh.y) / e); vec2 w = abs(fract(uv * 210.) - .5); alb *= (.80 + 22. * f0) * (1. - .35 * smoothstep(3., .8, dist) * smoothstep(.25, .5, max(w.x, w.y))) * (.9 + .2 * vnoise(uv * 1.7)); }
        if (IS(LEAFM)) cls = 2. / 3.;
        if (IS(FOUNT)) fountainStone(vL, int(vE.x * 255. + .5) / 16, dist / (min(uProj[1][1], 1.664) * PIXH * .5) / max(sqrt(abs(dot(gN, V))), .3), tint, alb, N, rough, ao);
    }
#ifndef INST
    if (IS(FABRICM) && abs(vP.x) < 8. && abs(vP.y - 53.) < 7. && vE.w == 0.) { float d = vnoise(vP.xy * 2.3 + vP.z * 1.7) * .6 + vnoise(vP.xz * 9. + vP.y * 7.) * .4; alb = vec3(.0070, .0074, .0088) * (.85 + .3 * d) + vec3(.006, .0057, .005) * smoothstep(.35, 1., gN.z) * d; ao *= .72; rough = .17 + .06 * d + .06 * smoothstep(.4, 1., gN.z); N = normalize(gN + (N - gN) * .3); }      // Meadmore's Curl before Uris Hall: black gloss paint, a small bright shine where it turns to the light (kid 1280 to 1284)
#endif
#if defined(INST) && KIND == 0
    if (IS(FABRICM) && abs(vE.w * 255. - 4.) < .5) { alb *= .64 * (1. + .05 * sin(vP.x * 5.3 + vP.z * .4) + .04 * sin(vP.x * 12.1 - vP.z * .3)); rough = .24; alb = mix(alb, dot(alb, vec3(.2126, .7152, .0722)) * vec3(1., 1., .86), .6 * (1. - SUNNY)) /* the cloth is mint in the sun; under a grey sky a third of what one sees is that sky in the pane before it, and it is nearly grey (23 November 2026, beside the limestone: red to green .76, ours had .58) */; alb = mix(alb, vec3(dot(alb, vec3(.3, .55, .15))) * vec3(.70, .66, .60), .9 * smoothstep(.01, .09, LAMPS)); }      // a roller shade before which a pane of glass stands (pane in b_kent.cpp): twice through the glass, and the glass still shines a little; after dark nothing of the green of its cloth (4 December 2026)
    if (IS(FABRICM) && abs(vE.w * 255. - 3.) < .5) drawnShade(vL.xz + vI.xy, vI.xy * 2., vI.w, dot(vP.xy, T.xy), vP.z, dist * 1.1 / PIXH, alb);
    if (IS(GLOBE) && abs(vI.w - 116.) < .5) { float k = sat(dot(N, V)); emit = max(emit, mix(vec3(1., .60, .20), vec3(1., .80, .42), k * k) * INTERIOR * 2.2 * (.45 + .55 * k)); }      // the globes over a stair burn day and night (film: warm yellow under a grey sky)
    if (abs(vI.w - 116.) < .5 && vL.z < -.02 && abs(vL.x) < .95) emit += alb * (1. - .8 * metal) * INTERIOR * vec3(1., 1.02, 1.04) * (STAIRLIGHT * (.7 + .3 * N.z) * sat(-vL.z * .7) * (.55 + .45 * smoothstep(-2.6, 2.4, vL.y)));      // the shaft of a subway stair: what of the sky, its white walls and the lit hall below comes down there; the wide probes of light know nothing of a hole two metres wide, and it was black in the sun
#endif
#ifndef INST
    if (IS(SASHM) && vE.z < .002 && vE.w < .014 && vE.x > .002 && dist < 45.) indoors(gN, dist, dist / (min(uProj[1][1], 1.664) * PIXH * .5) / max(sqrt(abs(dot(gN, V))), .3), vE.w > .008, alb, rough);
    if (IS(SASHM) && abs(vE.y * 255. - 78.5) < 1. && vP.x > 148. && vP.x < 199. && vP.y < -24. && vP.y > -92.) {      // blinds of thin level slats in the Law School (15 May 2026): vE.x: how far they stand open; between them the dim green room
        float w = dist * 1.1 / PIXH, u = dot(vP.xy, vec2(1.)), t = clamp(.08 + .62 * vE.x * vE.x + .30 * (vnoise(vec2(u * .8, vP.z * 1.1)) - .5) * vE.x, .05, .75), f = fract((vP.z + .010 * vE.x * vnoise(vec2(u * 1.7, 3.))) / .052) - .5, near = sat(1.7 - w * 26.);
        float gap = mix(t, clamp((.5 * t - abs(f)) * .052 / max(w, .0005) + .5, 0., 1.), near); alb = mix(alb * mix(vec3(1.), vec3(.86 + .28 * (f < 0. ? 1. + f : f)), near), vec3(.028, .044, .040), gap * .88);
    }
    if (IS(FABRICM) && abs(vE.y * 255. - 61.) < .5) { rough = .52; if (uSunCol.w > 0.) alb *= 1. + 4.6 * smoothstep(.84, .985, dot(N, normalize(V + uSunDir.xyz))) * SUNNY; }      // the slates of Buell Hall: split stone, blue black from the side, silver where it throws the low sun towards us (17 November 2026)
    if (IS(FABRICM) && abs(vE.w * 255. - 242.) < .5) windscreen(vUV, vE.xy * 4., gN, T, B, V, dist, dist / (min(uProj[1][1], 1.664) * PIXH * .5), alb, N, rough, ao);
    if (vE.z < .002 && !IS(CITYWALL) && abs(vE.w - .25) < .01) { emit = alb * vE.y * vE.y * INTERIOR * .6 * vec3(1.22, .98, .80); ao = 0.; }      // the underside of a building over open ground: lit from below by the paving, in the sun as well as under cloud
    else if (IS(SASHM) && abs(vE.y * 255. - 77.5) < 1. && vP.x > 148. && vP.x < 199. && vP.y < -24. && vP.y > -92.) {      // etched glass of the Law School: after dark the lit rooms show in it, by day it glows for whoever stands behind it
        if (dot(vN, V) < 0.) emit = alb * .34 * (uSunCol.rgb * max(dot(uSunDir.xyz, normalize(vN)), 0.) * .318 + max(uSkySH[0].rgb, vec3(0.)) * .5); else emit = alb * vec3(1., .84, .62) * (LAMPS > 0. ? ROOMS : 0.) * .042 * (.12 + .88 * smoothstep(46.7, 47.3, vP.z)) * (1. - .45 * smoothstep(49., 52.2, vP.z)) * (.35 + 1.1 * vnoise(vP.xy * .16 + 3.)) * (.75 + .5 * vnoise(vec2(vP.x * .9 + vP.y, vP.z * .8)));      /* the rooms begin above the lowest panes, their lamps hang behind the upper ones' ceiling */
    }
    else if (vE.z < .002 && !IS(CITYWALL)) { bool dim = abs(vE.w - .5) < .1; emit = alb * (vec3(1., dim ? .77 : .82, dim ? .46 : .58) * (vE.x * vE.x * (1. + 7. * step(.99, vE.w)) * (dim ? .05 + 1900. * min(ROOMS / 1417., LAMPS * 6.5) : 2.6 + LAMPS * 680.)) + min(INTERIOR, .445 * dot(uSkySH[0].rgb + uSkySH[2].rgb + 2. * uSkySH[6].rgb, vec3(.2126, .7152, .0722)) + .008 * uSunCol.g) * vE.y * vE.y * .9 * vec3(.95, 1., 1.05)); if (IS(PAINTM) && abs(vE.x * 255. - 80.) < .5 && abs(vE.y * 255. - 60.) < .5) emit = mix(emit, dot(emit, vec3(.2126, .7152, .0722)) * vec3(1.17, 1., .76) * 2.4, .9 * smoothstep(-.03, .12, uSunDir.z)); /* a shade drawn before a lit office (Uris Hall, west terrace): beside the light of the day its tubes make it a warm white, not mustard; from dusk on as before */ ao = 0.; if (uSunCol.w > 0. && vP.y > 175.9 && vP.y < 181.2 && vP.x > -67.6 && vP.x < -51.9 && vP.z < 50.5) { emit *= .10; sunVis *= .1; } }      /* Pupin's lobby behind smoked glass: black beside a sunny wall (kid 950), lit on a dull day (tour 522) */   // rooms behind clear glass carry their own light, and by day what falls in from the sky and the sunny ground (INTERIOR counts the sun itself too, which seldom reaches the back of a room)
    if ((IS(MARBLEM) || IS(PINKGRAN) || IS(SASHM) || IS(BRONZE)) && vE.z < .002) tombHall(mat, alb, N, V, min(INTERIOR, .445 * dot(uSkySH[0].rgb + uSkySH[2].rgb + 2. * uSkySH[6].rgb, vec3(.2126, .7152, .0722)) + .008 * uSunCol.g), emit);
#endif
    bool coat = false;
#if KIND == 3
    if (uCar > 0) { coat = shadeCar(mat, uCar, V, dist, N, alb, rough, emit); if (IS(CARPAINT) || coat) cls = coat ? 1. : 0.; }
#endif
#if KIND == 0 && !defined(INST)
    if ((IS(PAINTM) || IS(ALUM)) && gN.z > .97 && vP.z > 58. && hallRoof(vP)) dullLid(alb, rough);
#endif
    if (metal > .5) cls = 1. / 3.;
    // specular antialiasing from normal variance (Tokuyoshi and Kaplanyan); not for panes, whose roughness tells light.frag how much of the picture is cloth in daylight
    float was = rough;
    vec3 dx = dFdx(N), dy = dFdy(N); float var = IS(GLASS) || IS(CURTAIN) || IS(LITROOM) ? 0. : .25 * (dot(dx, dx) + dot(dy, dy)); rough = sqrt(sqrt(sat(rough * rough * rough * rough + min(var, .18)))); 
    if (gWave != vec2(0) && was < .1) rough = was;      // drops and waves on a pane bend what it mirrors, they do not make it dull
#if KIND == 3
    bool fold = uCar > 0 && uCar < 4 && int(vE.w * 255. + .5) == 1;      // dFdx knows only blocks of two by two: along every crease of the steel some blocks went over .25, lost their coat and stood there as a row of pale teeth. mirror.frag spreads its looks over a fold by itself
#else
    const bool fold = false;
#endif
    if (cls > .99) { if (coat) rough = rough < .25 || fold ? (was > .084 ? clamp(rough, .0855, .0995) : clamp(rough, .07, .0830)) : rough; else if (rough < .1) rough = IS(GLASS) || IS(CURTAIN) || IS(LITROOM) ? min(rough, .06) : .02; }      // light.frag tells a pane (.02, up to .06 with a shade drawn) from a clear coat (.085) by its roughness
#if KIND == 3
    if (uCar > 0 && IS(CARGLASS) && rough < .22) rough = .05;
    bool goes = uCar > 0 && vNow.w > 0. && !(emit.g > emit.b * 6. && emit.g > emit.r * .2);      // it drives, and this is no amber lamp
#endif
    if (cls > .99 && rough < .07 && mat != GLASS && mat != CURTAIN && mat != LITROOM) sunVis = 0.;      // for a pane this is its dirt (grime.glsl)
#if KIND == 0
    bool flag = IS(FABRICM) && vE.w > .92 && vE.w < .94; if (flag) cls = 2. / 3.;      // sun shines through the cloth
#endif
    float cl = cls > .99 ? 1. : cls;
#if KIND == 1 && defined(INST)
    if (wood && mod(floor(vI.w / 256. + .002), 2.) > .5 /* above it stands how the ground slopes: trees on a slope wore no lamps and shone all the same */ && uGrid.w > 0.) emit += alb * vec3(1., .78, .48) * (LAMPS * mix(65., 140., smoothstep(2.5, 4.5, dist)) * ao * smoothstep(.02, .45, vL.z) * smoothstep(11.5, 9., vL.z));      // wood that wears a string of lamps (treelamps.cpp): some 90 of them to a square metre of bark, 4 cm off. Close by half of it comes as a pool of light round each lamp
#endif
#if KIND == 0
    if (cls > .6 && cls < .7) emit = alb * (flag ? vec3(.5) : vec3(.38, .56, .13));      // turf and what else is painted as leaves: what passes through its blades (leaf.glsl)
    if (IS(PAINTM) && uHour.w > .5 && LAMPS > 0. && vL.y < -.6 && vL.z > 1.85 && abs(vC.b * 255. - 250.) < 1.5 && abs(vC.r * 255. - 236.) < 1.5) emit = vec3(1., .92, .78) * LAMPS * 1500. * (.35 + .65 * smoothstep(1.85, 2.25, vL.z) * smoothstep(2.65, 2.3, vL.z));      // panes of the two lanterns beside Butler's door (area_nightlights.cpp)
#endif
    if (IS(ABLOCK) && gN.z > .7) sunVis = .965;      // dead matt: no gleam of sky or sun (light.frag). On boards this dark the sun's gleam was half as strong as their own colour and lay over the gaps too
#if KIND == 1 && defined(INST)
    if (wood && WET + SNOW > 0.) sunVis = .985;      // a mark for soak.frag, only while something is wet or white: this is a limb
#endif
    // Only where something can go: a program with a 'discard' in it that the driver cannot rule out makes Apple's chips shade what is hidden too (ANGLE's writeHelperSampleMask does the same to all of them, in Chrome 159 for one)
#ifdef INST
    if ((KIND == 1 || HAS(LEAFM)) && gone) discard;
#elif DMIN < 34 && CCUT && !defined(NO_CORNERS)
    if (gone) discard;
#endif
    vec2 on = octEnc(N); if (IS(CARPAINT)) on += (vec2(hash12(gl_FragCoord.xy + FRAME * 7.13), hash12(gl_FragCoord.yx + FRAME * 3.77 + 91.)) - .5) / 1023.;      // ten bits are steps of a tenth of a degree, which drew fine ribs on dark doors under a street lamp
    o0 = vec4(sqrt(sat3(alb)), ao); o1 = vec4(on, clamp(rough, .03, 1.), cl); o2 = vec4(emit, sunVis);
    if (gWave != vec2(0)) { vec2 j = gl_FragCoord.xy + 5.588 * mod(FRAME, 64.); o1.xy += (vec2(ign(j + 11.3), ign(j + 47.9)) - .5) / 1023.; }      // ten bits are too few for what a wavy pane mirrors: steps of a hand's breadth at thirty metres
#if KIND == 3
    if (goes) { o2 = moved(vNow, vWas, max(sunVis, 0.)); o2.z = emit.r > emit.b * 4. ? -emit.r : dot(emit, vec3(.3, .5, .2)); }
#endif
#ifdef MATID
#if defined(PLANTID) && KIND == 2
    o0 = vec4(float(mat + 121) / 255., N * .5 + .5);
    return;
#endif
    o0 = vec4(float(mat + 1) / 255., N * .5 + .5);      // measurement pass: material number and normal
#endif
}
