in vec2 vUV;
#ifndef SKIN
layout(location = 0) out vec4 o;
#endif
#ifdef FACE_LIGHT_OUT      /* two pictures: render.cpp asks for it, not in browsers */
layout(location = 1) out vec4 oSkin;
#endif
// PART: 0 does everything (browsers), 1 leaves out people, which are left black, 2 does nothing but them. The sums for skin, eyes and hair made the whole picture a third slower with nobody in it: a graphics chip sets room aside for the longest way through a program, whichever is gone
#ifndef PART
#define PART 0
#endif
#if WEB == 1 && !defined(HEADS)      /* no browser has the heads of face.frag (7, 9, 10) yet: with them Microsoft's compiler needs 32 s for PART 2, without 13. Whoever brings them there defines HEADS */
#define WHO(k) (PART != 1 && k < 7 && who == k)
#else
#define WHO(k) (PART != 1 && who == k)
#endif
uniform float uShine;
#ifndef SKIN
uniform float uSkin;
#endif
 uniform vec4 uSkinBox;      /* how far skin is treated by scatter.frag, metres (0: not at all), and in which part of the picture, pixels; oSkin: its diffuse light by the root of its colour, and the distance; uShine: 1 for a trial that shows only what the surface of skin throws back, -1 only what comes from below it */
uniform sampler2D uG0, uG1, uG2, uDepth, uAO, uSSR, uLights; uniform highp sampler2DArray uSM; uniform highp usampler2D uLG;
// What this hour cannot need, known when the program is made (Renderer::lightFor)
#ifdef OUTDOORS
#define uIn0 vec4(0.)
#endif
#ifdef LAMPLESS
#undef LAMPS
#define LAMPS 0.
#define uGrid vec4(0.)
#endif
#ifdef SUNLESS
#define uSunCol vec4(0.)
#endif
#include "gi.glsl"
// how many looks into the shadow maps: for what stands close before the sun and for what stands far away, for the edge of its shadow (and as many as that again on people), within crowns; steps of the short ray for near shadows. taa.frag evens out what fewer leave rough
#if TIER < 1
const int CLOSE = 1, FAR = 3, EDGE = 5, MORE = 5, LEAFY = 5; const float NEAR = 0.;
#define NOSUNNEAR
#elif TIER < 2
const int CLOSE = 3, FAR = 5, EDGE = 8, MORE = 20, LEAFY = 8; const float NEAR = 6.;
#else
const int CLOSE = 4, FAR = 7, EDGE = 14, MORE = 28, LEAFY = 12; const float NEAR = 10.;
#endif
// The i-th of n places in a disc, a sunflower: turned by r.x and moved by r.y within the ring that belongs to it. Two numbers of chance for each pixel, which go on from frame to frame by steps of their own, so that the frames together
// fill the disc. With the turning alone all of them looked along the same few rings, and in the shade of leaves, where the sun is ten times brighter than what it is mixed with, every pixel kept an error of its own: a lattice of dots
// on faces, coats and steps. An error stays in any case, a hundredth of the sun, for older frames count less; what matters is that nobody sees an order in it. The steps are those which leave least of it (a sunflower has 2, 3, 5, 8 and 13 arms:
// eight times the .7549 of the evenest row is nearly a whole number, and eight arms came round to the same place in every frame), and the second number is plain noise: with ign() for both, stripes and crosses lay on white cloth.
vec2 chance() { float f = mod(FRAME, 4096.); return fract(vec2(ign(gl_FragCoord.xy) + f * .7648349, hash12(gl_FragCoord.xy + 3.) + f * .1383266)); }
vec2 vogel(int i, int n, vec2 r) { float a = float(i) * 2.39996 + r.x * 6.2832; return sqrt((float(i) + r.y) / float(n)) * vec2(cos(a), sin(a)); }
vec2 vogel(int i, int n, float r) { return vogel(i, n, vec2(r, .5)); }
#ifdef SUNWAY
// While the clock runs the sun never stands still, and each of the four nearest maps is there for two places of it a little apart. A pixel reads one of the two, by a chance that is drawn once for all it asks (main); the next pictures put them together. What moves and the crowns in the wind are drawn for the sun as it is now: gMoves, gCrowns are the way from the map that is read into theirs
float gPick = 1.; vec3 gMoves = vec3(0.), gCrowns = vec3(0.);
int sunOf(int k) { return k < 4 && gPick < uSunWay[k] ? k + 5 : k; }
void underWay(vec3 P, int k, vec3 u) { if (uCascade.y > 0.) { gMoves = (uShadow[k + 9] * vec4(P, 1.)).xyz * .5 + .5 - u; if (k == 1) gCrowns = (uShadow[14] * vec4(P, 1.)).xyz * .5 + .5 - u; } }
float shadowDepth(vec2 u, int c) { float h = .5 / float(textureSize(uSM, 0).x); u = clamp(u, h, 1. - h); int k = c < 5 ? c : c - 5; float d = texture(uSM, vec3(u + uWrap[c].xy, float(c < 5 ? c : c + 4))).r; if (uMove[k].w > 0.) d = min(d, texture(uSM, vec3(clamp(u + gMoves.xy, h, 1. - h) * uMove[k].z + uMove[k].xy, uMove[k].w)).r - gMoves.z); if (uWrap[c].w > 0.) d = min(d, texture(uSM, vec3(clamp(u + gCrowns.xy, h, 1. - h), uWrap[c].w)).r - gCrowns.z); return d; }      // what stands, what moves before it, and crowns in the wind
#else
#define sunOf(k) (k)
#define underWay(P, k, u)
float shadowDepth(vec2 u, int c) { float h = .5 / float(textureSize(uSM, 0).x); u = clamp(u, h, 1. - h); float d = texture(uSM, vec3(u + uWrap[c].xy, float(c))).r; if (uMove[c].w > 0.) d = min(d, texture(uSM, vec3(u * uMove[c].z + uMove[c].xy, uMove[c].w)).r); if (uWrap[c].w > 0.) d = min(d, texture(uSM, vec3(u, uWrap[c].w)).r); return d; }      // what stands, what moves before it, and crowns in the wind
#endif
// is the map read there? Over the last of it every pixel ends at another place, so that no line shows where the next one takes over; m: what is wanted beside
// How many metres along the light the depths 0 to 1 of a map span: the near ones have a shorter ruler than the far ones (sunmaps.cpp), so that 16 bits are enough for all
#ifdef HALFMAPS
float rangeOf(int c) { return 2. / length(vec3(uShadow[c][0][2], uShadow[c][1][2], uShadow[c][2][2])); }
#define NEAREND(u, c) (rangeOf(c) < 2000. && u.z * rangeOf(c) < 200.)      // too near the end on the side of the sun, where a map no longer knows how far off a thing is that shades the place
#else
#define rangeOf(c) abs(uMisc2.z)
#define NEAREND(u, c) false
#endif
bool mapEnds(vec3 u, int c, float m, float rnd) { vec4 h = uHeld[c]; h += vec4(1., 1., -1., -1.) * (h.z - h.x) * uCascade.x * fract(rnd * 7.13); return any(lessThan(u.xy, max(h.xy, vec2(m)))) || any(greaterThan(u.xy, min(h.zw, vec2(1. - m)))) || u.z > 1. || NEAREND(u, c); }
// What hides a part of the sun's disc lies within a cone round the ray to its middle: a leaf 100 m off half a metre aside, the arm of a lamp overhead two centimetres. So the looks reach out as far as the farthest things can count, and
// each thing counts only within its own cone. What is near and what is far away are kept apart, each with the edge that belongs to its distance, and the two shares multiply: a bench under a tree throws a sharp shadow into soft spots.
#if LOOK_SHADE > 0
#define sunSoft sunShadow
#endif
float sunSoft(vec3 P, vec3 N, float z, vec2 rnd, int most) {
    const float WIDE = .9; float w = max(uSunDir.w, 1e-4);
    for (int m = 0; m < 5; m++) {
        int c = sunOf(m); float tx = uWrap[c].z; float slope = 1. - sat(dot(N, uSunDir.xyz)); vec3 q = P + N * tx * (1.2 + 2.5 * slope); vec4 s = uShadow[c] * vec4(q, 1.); vec3 u = s.xyz * .5 + .5; if (mapEnds(u, c, 0., rnd.x)) continue; underWay(q, m, u);
        float range = rangeOf(c); float bias = tx * .6 / range; u.z -= bias; float sizeM = tx * SMN, rn = max(.087, tx), gs = rn / w, reach = log2(max(WIDE / rn, 2.)); vec2 an = vec2(0.), af = vec2(0.);
        float over = 0.; for (int i = 0; i < CLOSE; i++) { float a = float(i) * 2.39996 + rnd.x * 6.2832, r = tx * .7 * pow(rn / tx * 1.43, (float(i) + rnd.y) / max(float(CLOSE), 2.)), g = (u.z - shadowDepth(u.xy + vec2(cos(a), sin(a)) * r / sizeM, c)) * range; if (g > gs) af += vec2(g, 1.), over += 1.; else if (g > max(0., 3. * (r - tx)) /* steeper than the surface itself may lie */) an += vec2(g, 1.); }
        for (int i = 0; i < FAR; i++) { float a = float(i) * 2.39996 + rnd.x * 6.2832 + 1.2, r = rn * exp2(reach * (float(i) + rnd.y) / float(FAR)), g = (u.z - shadowDepth(u.xy + vec2(cos(a), sin(a)) * r / sizeM, c)) * range; if (g > gs && g * w > r) af += vec2(g, 1.); }
        if (an.y + af.y < .5) return 1.; float graze = smoothstep(.45, .90, slope), least = tx * mix(c > 0 ? 1.4 : .9, 1.9, graze) /* a wall that the sun only grazes stretches every texel to a hand or an arm: the edge of the shadow under a ledge stood there in teeth */; int k = an.y < .5 ? 0 : af.y < .5 ? most : most / 2; float rN = clamp(an.x / max(an.y, 1.) * w, least, max(rn, least)), rF = clamp(af.x / max(af.y, 1.) * w, tx * mix(1.6, 1.9, graze) /* what hangs a metre off or more throws no edge as sharp as a texel: the umbrellas on a wall had teeth */, 1.6); vec2 hit = vec2(0.); float lost = 0., kept = 0.;
        for (int i = 0; i < most; i++) { bool n = i < k; vec2 o = n ? vogel(i, k, rnd) * rN : vogel(i - k, most - k, rnd.yx) * rF; float g = (u.z - shadowDepth(u.xy + o / sizeM, c)) * range; if (g > gs) { if (n) lost += 1.; else hit.y += 1.; } else if (n && g > 0.) hit.x += 1.; else if (g > max(0., 3. * (length(o) - tx))) kept += 1.; }      // lost: a leaf above hides what is below it from the map; kept: a near wall stands there and says nothing about what is far. Without it bright lines ran along where the one takes over from the other: in rooms, and on columns in the shade of their own house
        return (k > 0 ? 1. - (lost < float(k) - .5 ? hit.x / (float(k) - lost) : an.y / (float(CLOSE) - over)) : 1.) * (k < most ? 1. - hit.y / max(float(most - k) - kept, 1.) : 1.);
    }
    return 1.;
}
#if LOOK_SHADE < 1
// As the program for the desktop has it (LOOK_SHADE, src/looks.h): one lot of looks out to where the shadow of something 1.2 m away can begin, one edge of one width for all that it finds
float sunPlain(vec3 P, vec3 N, float z, vec2 rnd) {      // turned and moved within the ring, as in bodyShadow: turned alone, the shade of leaves on a pale wall looked like woven cloth
    for (int c = 0; c < 5; c++) {
        float tx = uWrap[c].z; float slope = 1. - sat(dot(N, uSunDir.xyz)); vec3 q = P + N * tx * (1.2 + 2.5 * slope); vec4 s = uShadow[c] * vec4(q, 1.); vec3 u = s.xyz * .5 + .5; if (mapEnds(u, c, 0., rnd.x)) continue;
        float range = rangeOf(c); float bias = tx * .6 / range; u.z -= bias; float sizeM = tx * SMN; float search = clamp(uSunDir.w * 14., tx, 1.2) / sizeM; float b = 0., bn = 0.;
        for (int i = 0; i < 8; i++) { float d = shadowDepth(u.xy + vogel(i, 8, rnd) * search, c); if (d < u.z) { b += d; bn += 1.; } }
        if (bn < .5) return 1.; float gap = (u.z - b / bn) * range; float rad = clamp(gap * uSunDir.w, tx * max(mix(c > 0 ? 1.4 : .9, c > 1 ? 1.9 : 2.8, smoothstep(.3, 1.2, gap)), 1.9 * smoothstep(.45, .90, slope)) /* a wall that the sun only grazes stretches every texel to a hand or an arm: the edge of the shadow under a ledge stood there in teeth; and what hangs a metre off throws no edge as sharp as a texel: the steps of a slanting edge are three to five texels long, and only a ring as wide as that smooths them (umbrellas before a wall) */, 1.6) / sizeM; float s2 = 0.; for (int i = 0; i < 12; i++) s2 += step(u.z, shadowDepth(u.xy + vogel(i, 12, rnd + vec2(.37, 0.)) * rad, c)); return s2 / 12.;
    }
    return 1.;
}
float sunShadow(vec3 P, vec3 N, float z, vec2 rnd, int most) { return uIn0.w > 0. ? sunSoft(P, N, z, rnd, most) : sunPlain(P, N, z, rnd); }      // rooms are new and have the new one
#endif
// Is the sun seen hereabouts? Four looks at the coarser maps, some metres round P along its surface: a wide, soft answer, for the bright part of the sky round the sun
float sunNear(vec3 P, vec3 N, vec2 rnd) {
    vec3 T = normalize(abs(N.z) < .9 ? cross(N, vec3(0, 0, 1)) : vec3(1, 0, 0)), B = cross(N, T); for (int m0 = 1; m0 < 5; m0++) {
        int c = sunOf(m0); vec3 a = (uShadow[c] * vec4(P, 1.)).xyz * .5 + .5; float tx = uWrap[c].z, m = 4. / (tx * SMN) + .003; if (mapEnds(a, c, m, rnd.x)) continue; underWay(P, m0, a);
        float s = 0., low = tx / rangeOf(c); for (int i = 0; i < 4; i++) { vec2 o = vogel(i, 4, rnd) * 2.4; vec3 u = (uShadow[c] * vec4(P + N * (.4 + tx) + T * o.x + B * o.y, 1.)).xyz * .5 + .5; s += step(u.z - low, shadowDepth(u.xy, c)); } return s * .25;
    }
    return 1.;
}
// Sunlight inside a leafy crown: x is what comes through its gaps, y what the leaves in between let pass, less with every arm's length of foliage it crosses
vec2 crownSun(vec3 P, vec2 rnd) {
    for (int m = 0; m < 5; m++) {
        int c = sunOf(m); float tx = uWrap[c].z; vec4 s = uShadow[c] * vec4(P + uSunDir.xyz * (tx * 1.5 + .03), 1.); vec3 u = s.xyz * .5 + .5; if (mapEnds(u, c, 0., rnd.x)) continue; underWay(P + uSunDir.xyz * (tx * 1.5 + .03), m, u);
        float range = rangeOf(c), rad = clamp(.04, tx, .4) / (tx * SMN), open = 0., thr = 0.; for (int i = 0; i < LEAFY; i++) { float d = shadowDepth(u.xy + vogel(i, LEAFY, rnd) * rad, c); if (d >= u.z) open += 1.; else thr += exp(min(0., (d - u.z) * range + tx * 1.5 + .2) * .55); } return vec2(open, thr) / float(LEAFY);
    }
    return vec2(1., 0.);
}
float contact(vec3 P, vec3 L, float z, float rnd) {
#if TIER < 1
    return 1.;
#endif
    float len = min(.5, .02 * z + .08); vec4 a = uVP * vec4(P, 1.), b = uVP * vec4(P + L * len, 1.); vec3 p0 = a.xyz / a.w * .5 + .5, p1 = b.xyz / b.w * .5 + .5; float o = 1., deep = .05 + .004 * z + .15 * abs(linZ(p1.z) - linZ(p0.z));      // how far behind a surface the ray may be and still count as inside the thing: one step and a little. More, and the leg of a bench threw a shade as broad as a hand on the ground far behind it
    for (int i = 1; i <= int(NEAR); i++) { float t = (float(i) - 1. + rnd) / max(NEAR, 1.); vec3 p = mix(p0, p1, t); if (any(lessThan(p.xy, vec2(0))) || any(greaterThan(p.xy, vec2(1)))) break; float d = textureLod(uDepth, p.xy, 0.).r; float zs = linZ(d), zr = linZ(p.z); float dz = zr - zs; if (dz > .004 * z + .004 && dz < deep) { float who = texelFetch(uG2, ivec2(p.xy * uRes.xy), 0).b; if (who > 102.1 && who < 102.5) { o *= .86; continue; } /* a single hair near by (strand.frag) is no wall: it takes a little and the ray goes on, or cloth under long hair is speckled; the locks as a whole throw their shade through sunShadow() */ o *= smoothstep(.6, 1., t); break; } }
    return o;
}
// Bodies have the shade with two lots of looks always (PART)
#define bodyShadow sunSoft
// light of the strings wound into a row of trees along College Walk, taken as one long lamp from x0 to x1 at the height z0 to z1
float strung(vec3 P, vec3 N, float y, float x0, float x1, float z0, float z1) { vec2 d = vec2(y - P.y, mix(z0, z1, sat((P.x - x0) / (x1 - x0))) - P.z); float q = dot(d, d), D = sqrt(q + 2.), a = (x1 - P.x) / D, b = (x0 - P.x) / D; return sat(dot(N.yz, d) / sqrt(q + .01) * .8 + .2) / D * (a / sqrt(1. + a * a) - b / sqrt(1. + b * b)); }
// all four rows of strung trees along the kerbs. Their crowns are some four metres deep and wide: among the shoots the light comes from everywhere, further off from the side of the row
float crownRow(vec3 P, vec3 N, float y, float x0, float x1, float z0, float z1) { vec2 d = vec2(y - P.y, mix(z0, z1, sat((P.x - x0) / (x1 - x0))) - P.z); float q = dot(d, d), D = sqrt(q + 1.7), a = (x1 - P.x) / D, b = (x0 - P.x) / D; return mix(.5, sat(dot(N.yz, d) / sqrt(q + .01) * .85 + .15), smoothstep(.3, 7., q)) / D * (a / sqrt(1. + a * a) - b / sqrt(1. + b * b)); }
float strings(vec3 P, vec3 N) { return P.x < 0. ? crownRow(P, N, -109.7, -113., -51., 43.3, 44.6) + crownRow(P, N, -99.1, -113., -49., 43.3, 44.6) : crownRow(P, N, -109.7, 49., 112., 45.4, 46.) + crownRow(P, N, -99.1, 51., 113., 45.4, 46.); }
// the front of a great building lit from below: a row of lamps at the height z from x0 to x1, before a wall that looks north (dir 1) or south (-1); behind the lamps only
float flood(vec3 P, vec3 N, float dir, float y, float z, float x0, float x1) { float q = (y - P.y) * dir; return q < 0. || q > 24. || P.x < x0 - 1.5 || P.x > x1 + 1.5 || P.z < z ? 0. : smoothstep(z, z + .6, P.z) * strung(P, N, y, x0, x1, z, z) * sat(N.y * dir * 1.4 + .25) * smoothstep(0., 2., q); }
// how much of a pane is cloth in daylight (facade.glsl writes it as a roughness of .02 to .06, the g-buffer keeps no less than .03): by night that rest of a quarter dyed every lit room with the lamplight of the street
float shadeShare(float rough) { float k = sat((rough - .02) / .04), n = uHour.w > .5 ? .27 * smoothstep(.001, .02, LAMPS) : 0.; return max(0., k - n) / (1. - n); }
// From some 3 m on the blades of a lawn carry the slope of the ground (grass.vert), and together they threw the sun back like one smooth sheet: a pale grey veil towards the sun, plainest over the dark clumps. Real blades stand every way.
// sheet(): how far the gleam of the sun is spread over all directions there, in the sunny weeks of spring only. TRYDEFS=OLDGLEAM: as it was
#ifdef OLDGLEAM
#define sheet(n) 0.
#else
float sheet(vec3 n) { float d = uYear.x * 365.; return uHour.w * smoothstep(84., 104., d) * (1. - smoothstep(128., 160., d)) * smoothstep(.80, .96, n.z); }
#endif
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
#include "lamps.glsl"
#include "streaks.glsl"
bool haveBounce(vec4 a) { return a.g + a.b + a.a > 1e-6 || a.r > .97; }
// No edge in the real world has a radius of zero. A point nearer than RB to a hard outside edge takes over part of the normal beyond it, as a round of that radius would
// have; far away, where the round is smaller than a pixel, the same is done one pixel wide with less strength.
vec3 rounded(vec3 N, vec3 P, float d, float dist) {
    const float RB = .009; float px = dist / (uProj[1][1] * uRes.y * .5), r = RB / px; if (r < .22) return N; float k = min(1., r), rp = clamp(r, 1., 7.); ivec2 c = ivec2(gl_FragCoord.xy), hi = textureSize(uG1, 0) - 1; vec3 s = vec3(0); float a0 = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)) * .785;
    for (int i = 0; i < 8; i++) {
        float a = float(i) * .7854 + a0, q = i % 2 == 0 ? 1. : .55; ivec2 t = clamp(c + ivec2(round(vec2(cos(a), sin(a)) * rp * q)), ivec2(0), hi); vec4 g = texelFetch(uG1, t, 0); vec3 M = octDec(g.xy); float nm = dot(N, M); if (nm > .9) { s += N; continue; }
        if (int(g.w * 3. + .5) > 1) { s += N; continue; } float dn = texelFetch(uDepth, t, 0).r; vec3 D = worldPos((vec2(t) + .5) / vec2(textureSize(uG1, 0)), dn) - P; float l = length(D), m = max(RB, px) * 3.; if (l > m || dot(D, N) > .1 * l || dot(D, M) < -.1 * l) { s += N; continue; } s += M;
    }
    return normalize(mix(N, s * .125 + N * .02, k));
}
#include "dust.glsl"
// The overcast sky low over the horizon, as the drone films show it from above the roofs: brighter and without blue, most to the south where the sun stands behind it. Not in the street, where the tour film is the measure.
vec3 lowSky(vec3 d, float south) { float g = smoothstep(.45, 1., -normalize(d.xy + 1e-5).y) * south; return mix(vec3(1), mix(vec3(1.32, 1.13, .97), vec3(2.62, 1.98, 1.30), g), smoothstep(.34, .03, d.z) * uFogCol.w); }
// light in the crowns: share of the sky straight above, how much light is left deep inside, light through a leaf from the sky, sun that the shadow maps hide from far leaves, sun that comes through other leaves, sun through the leaf itself, how far the light in the shade has taken the colour of the green leaves it came through (it grows no brighter by that), what is left of the sun on the side of a far crown that is turned away from it, and what is left of the blue of the sky once green leaves have passed it on to one another (July film, middle tones 46 59 27; ours had 47 56 40)
#define LEAF_UP .45
// The crowns of autumn (docs/TREES.md), from 4 m on and in full from 10 m: less of the sun, more of the sky and of what comes green through leaf behind leaf, so that a crown has no black holes beside its bright leaves. x: share of the sun, y: of the sky,
// z: how far the shade between the leaves is lifted, w: sun by way of several leaves. Nearer than 18 m, where single sprays leave darker gaps than whole boughs, some more, or a row grew darker as one came to it. It ends with the leaves: evergreens in winter are as they were. Only for leaves still green, as those of the film are
#define FALL_NEAR vec4(.55, 1.62, .55, .031)
#define FALL_FAR vec4(.58, 1.45, .40, .022)
#define FALL (LATE * (1. - smoothstep(.888, .920, uYear.x)) * smoothstep(4., 10., dist))
#define LEAF_IN .70
#define LEAF_THRU .95
#define LEAF_FAR .60
#define LEAF_BETWEEN 1.2
#define LEAF_SUN 1.2
#define LEAF_HUE .8
#define LEAF_BACK .65
#define LEAF_BLUE .45
// the tired green leaves of late September: only what the sun strikes itself still glows, the rest of a crown stands dark before the sky (film: 1376, 1450, 1488). Shares of the numbers above: light of the sky through a leaf, sun by way of other leaves, sun through the leaf, light in the shade; and how light and how grey thick green leaves and all far ones are in the sun ; sun through leaves deep in a crown and at its edge; far crowns of July in the sun
#define TIRED_THRU .35
#define TIRED_BETWEEN .35
#define TIRED_SUN .72
#ifndef EVE
#define EVE 1.
#endif
#define EVE_LIT 2.3
#define TIRED_SHADE .80
#define TIRED_LIT .52
#define TIRED_GREY .35
#define FRESH_DEEP .35
#define FRESH_SHADE .75
#define FRESH_GREY .45
#define FRESH_TONE vec3(1.02, 1., .66)
#define FRESH_DULL .55
#define FRESH_RED .86
#define FRESH_SUN .29
#define TIRED_AIRY .85
#define AIRY_BETWEEN 1.0
#define AIRY_GOLD 0.0
#define FRESH_EDGE .60
#define TIRED_DEEP .30
#define TIRED_EDGE 1.35
#define FAR_LIT .60
#ifdef SKIN
#include "skinlight.glsl"
#else
// what comes through a thin place, by the way in millimetres
// Light on a hair, T from root to tip. Marschner, Jensen, Cammarano, Worley and Hanrahan, "Light Scattering from Human Hair Fibers" (2003): what the surface throws back, white and moved towards the tip; what goes through, bright against the light; what is thrown back inside, in the colour of the hair, wider and moved
// towards the root (5 to 10 degrees wide the first, half that and twice that the others). Their sums in the short form of Karis, "Physically Based Hair Shading in Unreal" (2016). c: colour, b: how wide, back: how much hair light gets through behind this one
float bell(float b, float x) { return exp(-.5 * x * x / (b * b)) / (2.5066 * b); }
float glance(float c) { float q = 1. - sat(c), q2 = q * q; return .0465 + .9535 * q2 * q2 * q; }
vec3 fibre(vec3 T, vec3 L, vec3 V, vec3 c, float b, float back, float gloss) {
    float sl = clamp(dot(T, L), -.999, .999), sv = clamp(dot(T, V), -.999, .999), at = sl + sv, vl = dot(V, L), cd = max(cos(.5 * abs(asin(sv) - asin(sl))), .15); vec3 Lp = L - sl * T, Vp = V - sv * T; float cp = dot(Lp, Vp) * inversesqrt(dot(Lp, Lp) * dot(Vp, Vp) + 1e-4), ch = sqrt(sat(.5 + .5 * cp));
    vec3 s = vec3(bell(b, at + .07) * .25 * ch * glance(sqrt(sat(.5 + .5 * vl))) * gloss);      // gloss: not all of it on a card, where hairs of a lock shade one another unseen
   
    float a = 1. / (1.19 / cd + .36 * cd), h = sat(ch * (1. + a * (.6 - .8 * cp))), f = glance(cd * sqrt(sat(1. - h * h))); s += pow(c, vec3(.5 * sqrt(1. - h * h * a * a) / cd)) * (bell(b * .5, at - .035) * (1. - f) * (1. - f) * exp(-3.65 * cp - 3.98) * back);
    f = glance(cd * .5); s += pow(c, vec3(.8 / cd)) * (bell(b * 2., at - .14) * (1. - f) * (1. - f) * f * exp(17. * cp - 16.78)); return s;
}
vec3 fibre(vec3 T, vec3 L, vec3 V, vec3 c, float b, float back) { return fibre(T, L, V, c, b, back, .45); }
vec3 through(float d) { return .25 * exp(d * vec3(-1.25, -3.7, -7.4)) + .75 * exp(d * vec3(-.417, -1.23, -2.47)); }      // the same light as in src/skin.cpp, seen through d millimetres: a thin ear glows red
// what is seen of it. The whole of it made a red lamp of every ear that stood before the sun: weaker, and with some of the skin's own colour, from light that goes in and comes out beside the thin place
vec3 glows(float d) { vec3 t = through(d); return mix(vec3(dot(t, vec3(.6, .3, .1))), t, .40) * .26; }
// A hairline between two pieces of one wall is a fault of the model, and through it one would see the sky, a bright speck that flickers: what stands behind it is left out (sight.cpp). Such a pixel is lit as the wall beside it.
// A hairline: the sky, one pixel wide, and on both sides at least two pixels of one plane, one kind and one direction. No leaves and no twigs
vec2 shut(vec2 u, inout float d) {
    ivec2 i = ivec2(gl_FragCoord.xy); for (int k = 0; k < 2; k++) {
        ivec2 s = ivec2(1 - k, k); float a = texelFetch(uDepth, i - s, 0).r, b = texelFetch(uDepth, i + s, 0).r; if (max(a, b) >= 1. || min(a, b) <= 0.) continue;
        float a2 = texelFetch(uDepth, i - s * 2, 0).r, b2 = texelFetch(uDepth, i + s * 2, 0).r; if (max(a2, b2) >= 1. || min(a2, b2) <= 0.) continue; float A = 1. / linZ(a), B = 1. / linZ(b), A2 = 1. / linZ(a2), B2 = 1. / linZ(b2);      // straight on along a plane
        if (max(abs(B - A - 2. * (A - A2)), abs(B - A - 2. * (B2 - B))) > .004 * A) continue; vec4 n = texelFetch(uG1, i - s, 0), m = texelFetch(uG1, i + s, 0); if (abs(n.a - m.a) > .01 || length(n.xy - m.xy) > .2 || int(n.a * 3. + .5) > 1) continue; vec2 t = vec2(texelFetch(uG2, i - s, 0).a, texelFetch(uG2, i + s, 0).a); if (min(abs(t.x - .35), abs(t.y - .35)) < .01) continue;
        d = a; return u - vec2(s) * uRes.zw; }
    return u;
}
// The shade is worked out at half size: of the four nearest values those count that lie in the plane of this point.
vec4 shadeAt(vec3 P, vec3 N, float dist) {
    vec2 z = vec2(textureSize(uAO, 0)), q = vUV * z - .5, i = floor(q), f = q - i; vec4 s = vec4(0); float w = 0.;
    for (int k = 0; k < 4; k++) { vec2 o = vec2(k & 1, k >> 1), g = mix(1. - f, f, o), t = (i + o + .5) / z; vec3 D = worldPos(t, textureLod(uDepth, t, 0.).r) - P; float e = g.x * g.y * (exp(-abs(dot(D, N)) / (.16 * length(D) + .0006 * dist)) + 1e-3) + 1e-6; s += textureLod(uAO, t, 0.) * e; w += e; }
    return s / w;
}
void main() {
#if PART == 2
    { vec4 q = texelFetch(uG2, ivec2(gl_FragCoord.xy), 0); float b = q.b - 100.; if (!(q.a < 0. && q.a > -2.5 && b >= .5) || (b >= 2.5 && b < 4.5)) discard; }
#endif
#ifdef FACE_LIGHT_OUT
    oSkin = vec4(0.);
#endif
    vec3 dif = vec3(0.); float d = texture(uDepth, vUV).r; vec2 at = d < 1. ? vUV : shut(vUV, d); vec3 P = worldPos(at, d); vec3 V = uCam.xyz - P; float dist = length(V); V /= dist; vec3 col;
    if (d >= 1.) { vec4 sk = textureLod(uSky, skyUV(-V), 0.); col = sk.rgb; vec3 D = -V; float mu = dot(D, uSunDir.xyz); float disc = smoothstep(cos(.0052), cos(.0042), mu); disc *= exp(-max(0., uFog.x - .0004) * exp(-max(uCam.z - uFog.z, -20.) * uFog.y) / (max(uFog.y, 1e-4) * max(uSunDir.z, .04)));      /* no sharp sun through dense fog */ if (uMoon.w > 0.) col += moonSky(D, sk.a); col = (col + uDisc.rgb * (disc * sk.a)) * skyHeld(D) * lowSky(D, 1.); float net = smoothstep(.07, .14, -D.z) * uDisc.w; if (net > 0.) col = mix(col, vec3(.046, .042, .037) * giE(giFetch(uCam.xyz), vec3(0., 0., 1.)), net);      /* a gap in the ground shows dark earth in the shade, never sky (holes.cpp finds and counts them) */ o = vec4(col, 1.); return; }
    vec4 g0 = texture(uG0, at), g1 = texture(uG1, at), g2 = texture(uG2, at); bool room = g2.a > 12.; float glass_ = room ? sat(g2.a - 16.) : 0.; if (room) g2.a = 1.;      /* a room (inside.frag): its light is there already; glass_: the share of it that is mirrored */ bool moves = g2.a < 0.; /* moved() in frame.glsl */ bool water = g2.a < -2.5; float glint = 0.; if (water) { glint = g2.b; g2.b = 0.; g2.a += 2.; } int who = g2.a < 0. && g2.b > 50. ? int(g2.b - 99.5) : 0;
#if WEB == 1 && !defined(HEADS)      /* near by skinlight.glsl lights such eyes and such hair (ownskin.cpp); farther off, and until its programs are there, they are the eyes and the hair of person.frag */
    if (who == 7) who = 6; else if (who == 9) who = 2, g2.b = 102., g1.z = .5;
#endif
    if (PART == 1 && who > 0 && who != 3 && who != 4) { o = vec4(0.); return; } float thin = WHO(1) ? sat((g2.b - 100.5625) / .875) : who == 3 ? sat((g2.b - 103.) / .4375) : WHO(9) ? sat((g2.b - 108.5625) / .875) : WHO(10) ? sat((g2.b - 109.5625) / .875) : 0.; if (WHO(7) && dist >= uSkin) who = 6; /* where skin gets no light from below the simpler eye goes with it */ if (who > 0) g2.b = 0.; vec3 strand = vec3(0.); /* of a person (person.frag): 101 skin, from 100.6 where it is thick to 101.4 at the rim of an ear, 102 hair, 103 loose feathers, to 103.44 the sleek coat of a dog, 104 a single leaf (aloft.frag), 105 clothes, 106 an eye, 107 the eye of a head of face.frag, 108.6 to 109.4 its hair in cards, 109.6 to 110.4 its hair one by one (hairs.frag), the more hairs before it the higher; else the lamps of a car */ float deep = WHO(1) && uSkin > 0. && all(greaterThanEqual(gl_FragCoord.xy, uSkinBox.xy)) && all(lessThan(gl_FragCoord.xy, uSkinBox.zw)) ? smoothstep(uSkin, uSkin * .8, dist) : 0.; if (g2.a < 0.) g2 = vec4(g2.z < 0. ? vec3(-g2.z, -g2.z * vec2(.022, .016)) : vec3(g2.z), -1. - g2.a); vec3 T = vec3(0.); vec3 alb = g0.rgb * g0.rgb, N = octDec(g1.xy); float rough = g1.z; if (WHO(9) || WHO(10)) { vec3 X = normalize(abs(N.z) < .95 ? cross(vec3(0., 0., 1.), N) : cross(vec3(1., 0., 0.), N)); float an = (rough * 2. - 1.) * PI; strand = X * cos(an) + cross(N, X) * sin(an); rough = .5; } int cls = PART == 2 ? 0 : int(g1.w * 3. + .5); if (cls == 2) { T = g2.rgb; g2.rgb = vec3(0.); } else if (SNOW > 0. && cls == 0 && who == 0 && rough > .9995) { g2.rgb = vec3(0.); rough = .8; } /* a leaf under snow (soak.frag): what it would let through was taken for a glow of its own, and lawns shone green at night */      /* what a leaf lets through (leaf.glsl) */ if (who == 4) { T = min(alb * vec3(1.35, 1.08, .62), .8 - alb * .8); who = 0; } bool pane = cls == 3 && rough < .1, coat = pane && rough > .066; float metal = cls == 1 || (pane && !coat) ? 1. : 0.; vec3 f0 = mix(vec3(who == 3 ? .014 + .045 * thin : water ? .02 : deep > 0. || WHO(7) ? .028 : .04), alb, metal); vec4 aob = shadeAt(P, N, dist); float ao = aob.r * g0.a; if (WHO(1)) { ao = mix(ao, 1., .18 - .10 * deep); float one = min(aob.r, g0.a); ao = mix(ao, one / (1. - dot(alb, vec3(.35, .45, .2)) * (1. - one)), deep); } /* a head near by knows what its own shape hides (gnm.py): that and the shade found in the picture are one and the same, not two; and light goes to and fro between brow and lid */ if (cls == 2 && g2.a > 1.5) ao = mix(1., aob.r, .5) * g0.a; float rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.)); vec2 two = chance(), one2 = LOOK_SHADE > 0 || uIn0.w > 0. ? two : vec2(rnd, .5);
#ifdef SUNWAY
    if (uCascade.y > 0.) gPick = fract(ign(gl_FragCoord.yx + 41.) + mod(FRAME, 4096.) * .6180340);
#endif
    float a = max(rough * rough, .002);
    float dirt = 0.; if (pane && !coat) { dirt = g2.a; g2.a = 1.; if (dirt > 0.) { float e = min(.4, puttyDust(P, N, dist, rnd) * min(.26, .06 + dirt * 5.)); dirt = 1. - (1. - dirt) * (1. - e); g2.rgb *= 1. - e; } }
    if (cls < 2 && !water && who == 0) N = rounded(N, P, d, dist);
    bool within = false; /* what stands in the room itself: people, what they hold. The grid of the room knows its light there */ within = uIn0.w > 0. && moves && all(greaterThan(P, uIn0.xyz)) && all(lessThan(P, uIn1.xyz));
    bool shell = uIn0.w > 0. && !room && cls != 2 && who == 0 && all(greaterThan(P, uIn0.xyz)) && all(lessThan(P, uIn1.xyz)); if (shell && dot(N, V) < 0.) { N = -N; aob = vec4(.85, 0., 0., 0.); ao = .85; }      // a door of the shell seen from the room behind it: it shows its back, and the shade of near things was reckoned for its front
    if (dot(N, V) < .02) N = normalize(N + V * (.02 - dot(N, V)));
    GI g = giNear(P, N, cls == 2); if (shell) { /* it hangs in the thickness of the wall, where the grid of the room is dark: its light comes from where the eye is */ vec3 way = normalize(N + V * 2.); for (int k = 1; k < 7; k++) { GI h = giFetch(P + way * min(.8 * float(k), dist * .95)); if (dot(skyMean(h, N) * h.a0 + max(vec3(0), h.b0), vec3(1.)) > dot(skyMean(g, N) * g.a0 + max(vec3(0), g.b0), vec3(1.))) g = h; /* all its light, the sky too: walls of a court between the wings of the same building turned black */ } } bool crown = cls == 2 && g2.a > 1.5; float walk = crown ? step(2.6, g2.a) : 0.; if (crown) { float fr = (1. - LATE) * smoothstep(1.15, .85, alb.r / max(alb.g, .001)) * smoothstep(.95, .75, alb.b / max(alb.g, .001)) * smoothstep(28., 8., dist); const vec3 Y = vec3(.2126, .7152, .0722); alb = mix(alb, vec3(dot(alb, Y)) * mix(FRESH_TONE, vec3(1.03, 1., .50), walk), FRESH_GREY * fr); T = mix(T, vec3(dot(T, Y)) * mix(vec3(FRESH_RED, 1., .70), vec3(.90, 1., .42), walk), FRESH_DULL * fr); }      /* close by the crowns of July have half the colour their single leaves would give: a grey-green gloss lies on them (film 1260); purple ones and blossom keep theirs */ float seen = lobeSeen(g); 
#ifndef NOSUNNEAR
#ifdef NOLOBESKIP
    const bool lobe = true;
#else
    bool lobe = uSkyP[4].w > 0.;      // through thick haze and just above the horizon the sky has no bright part round the sun: the looks for it would count for nothing
#endif
    if (lobe && uSunCol.w > 0. && uSkyP[0].w > .5 && cls != 2 && !within) seen = mix(seen, mix(.45 * seen, 1., sunNear(P, N, one2)), uSkyP[4].w);
#endif
    vec3 E = giE(g, water ? vec3(0, 0, 1) : WHO(6) ? normalize(N + 2. * V) /* the ball of an eye lies behind the bulge that mirrors */ : N, seen); vec3 Eb = vec3(0.); if (cls == 2) { Eb = giE(g, -N); if (!crown) { E = mix(E, .5 * (Eb + giE(g, vec3(0, 0, 1))), .35); Eb = max(Eb, E * .8 * smoothstep(.5, .85, N.z)); /* the blades of a lawn stand upright, light falls on them from both sides (1614) */ } else E = mix(E, giE(g, vec3(0, 0, 1)), LEAF_UP * aob.r); }      // the leaves at the outside of a crown lie flat and look up, whatever way their card stands
    if ((who > 0 && who != 3) || shell || (within && who == 0)) E = max(E, .80 * (skyMean(g, N) * (g.a0 * (who == 4 || shell ? 1. : max(deep, mix(.30, 1., smoothstep(-.95, .25, N.z))))) + max(vec3(0), g.b0))); if (uIn0.w > 0. && !room && !within && cls != 2) E = max(E, .08 * skyMean(g, N)); /* seen out of a window (not who sits in the room: by day they had three to ten times the light of their chairs): at the shaded walls of a deep court the grid holds no sky at all; outdoors the camera lifts what little is left, in a room it does not and they stood black */      // the grid keeps one direction a point: beside a bright opening it leaves nothing for the far side, 17 times less at the edge of the trees on College Walk where about 4 is right. On walls this passes for shade, a face turned black. What looks down sees little sky all the same: without that a chin glowed from below
    // what near surfaces hide of the sky comes back as their own light (aob.gba); the wide probes know nothing of a recess a hand deep, so the bounce stands in there
    float sheen = crown ? mix(1., .30, (1. - LATE) * smoothstep(6., 30., dist)) : 1.;      /* leaves farther off shade each other, their gleam as well as their colour: left whole it lay over the summer crowns as pale grey patches */ float gold = crown ? max(1. - LATE, smoothstep(.70, 1.05, alb.r / max(alb.g, .001))) : 0.;      /* a green leaf has mostly dark leaves behind it, not open sky: under a grey sky such a crown is dark olive with black gaps (film of October 2023); yellow and red ones glow */ vec3 bn = aob.gba * g0.a; float ua = sat(1. - (1. - g0.a) * 1.); vec3 mb = max(vec3(ao), ((ao * (2.0404 * alb - .3324) + (-4.7951 * alb + .6417)) * ao + (2.7552 * alb + .6903)) * ao); float fall = crown ? FALL * smoothstep(1.25, .95, alb.r / max(alb.g, .001)) /* yellow and red leaves glow as they did: with this light a maple in full sun became one even orange */ : 0.; vec4 way = mix(FALL_NEAR, FALL_FAR, smoothstep(10., 18., dist)); if (crown) { ao *= mix(mix(LEAF_IN, LEAF_IN + .05, gold), 1., ao); ao *= mix(1., mix(.40, 1., smoothstep(.15, .65, ao)), 1. - LATE); /* a tenth of a crown of July is nearly black (kid 2300) */ if (fall > 0.) ao = mix(ao, sqrt(ao), way.z * fall); } vec3 amb0 = haveBounce(aob) ? E * ao + bn : E * mb; float tired = crown ? LATE * smoothstep(1.30, .95, alb.r / max(alb.g, .001)) * (1. - TIRED_AIRY * sat(g2.a * 2. - 4.)) : 0.; if (crown) { float young = (1. - LATE) * smoothstep(1.05, .80, alb.r / max(alb.g, .001)); /* green crowns of summer: under a grey sky the leaf's colour was counted twice, red against green .36 where photographs have .5 to .8 */ vec3 w = min(alb + T * mix(.58, .75, gold), .86); w = mix(w, vec3(dot(w, vec3(.2126, .7152, .0722))), .55 * young); amb0 = max(amb0, E * ((ao * (2.0404 * w - .3324) + (-4.7951 * w + .6417)) * ao + (2.7552 * w + .6903)) * ao); amb0 *= mix(vec3(1.), T / max(dot(T, vec3(.2126, .7152, .0722)), 1e-4), LEAF_HUE * mix(1., .15, young) * smoothstep(1.25, .90, alb.r / max(alb.g, .001)) * (1. - .5 * tired)) * mix(1., TIRED_SHADE, tired) * mix(1., FRESH_SHADE, (1. - LATE) * smoothstep(1.15, .85, alb.r / max(alb.g, .001)) * smoothstep(.95, .75, alb.b / max(alb.g, .001))); }      /* against the light the green crowns of July stand nearly black before the halls (film: 2298, 2304, 1740) */      // leaves let through as much light as they throw back: what one takes from the next comes out again in its own colour, so the inside of a yellow crown glows where a wall would be dark (photographs of 2 and 3 November)
    if (WHO(1)) amb0 *= mix(mix(vec3(1.10, .985, .96), vec3(1.), ao), vec3(1.), deep);      // light wanders some millimetres through skin, red the farthest: it fills the creases
    bool flake = coat && rough > .0842; if (flake) { vec3 f = normalize(N * .7 + reflect(-V, N)); amb0 = max(amb0 * .25, amb0 + (giE(g, f, seen) - E) * ao) * mix(.82, 1.14, smoothstep(-.3, .75, f.z)); } if (coat) { float nv = sat(dot(N, V)); amb0 *= (flake ? .76 : 1.) * (1. - (.04 + .96 * pow(1. - nv, 5.))); }      // flakes of aluminium under the lacquer lie flat like little mirrors: the colour shines where the paint looks at the sky and is deep where it looks at the road
    if (fall > 0.) amb0 *= mix(1., way.y, fall);
    col = amb0 * alb * (WHO(2) ? 1.3 : WHO(9) ? 2. : WHO(10) ? 1.6 : 1.) /* light goes from hair to hair */ * (1. - metal) + Eb * T * (crown ? mix(LEAF_THRU, max(LEAF_THRU, .70), gold) * mix(1., TIRED_THRU, tired) * amb0 / max(E, vec3(1e-4)) : vec3(ao * .8)); if (deep > 0.) { dif = col, col = vec3(0.); if (thin > .05) dif += giE(g, -N) * sqrt(ao) * alb * glows(-3.5 * log(max(thin, .02))) * (.8 * deep); /* a bright sky behind it shines through an ear too, faintly */ }
#ifdef DBGE
    o = vec4(E, 1.); return;
#endif
#ifdef DBGS
    o = vec4(alb.g * 3., rough * .8, sat(N.z) * .8, 1.) * 1500.; return;
#endif
#ifdef DBGA
    o = vec4(aob.r, g.b0.g, bn.g, 1.); return;
#endif

    float nv = sat(dot(N, V)); if (crown) nv = mix(max(nv, .45), nv, LATE); /* leaves of a spray are never all seen from their edge */ vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a004 = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; vec2 ab = vec2(-1.04, 1.04) * a004 + r.zw; vec3 spec = f0 * ab.x + ab.y; if (cls == 0 && who != 1) { float po = smoothstep(.3, .6, rough); spec = mix(spec, vec3((rough > .985 ? .10 : .15) * exp(-8.5 * nv)), po); if (abs(g2.a - .35) < .01) spec *= .06; else if (abs(g2.a - .965) < .002) spec *= mix(1., .12, smoothstep(.40, .50, rough)); }      // .965: boards of wood and plastic, dead matt at every angle (deck.glsl), unless water stands on them (soak.frag)
              // bare shoots (gbuffer.frag) are round and stand every way: they have no flat angle to gleam at; rough porous stone and brick: no gleam from above, more at flat angles than the smooth-surface approximation has it (red paving in the walk and in the drone film, seen from 1 to 60 degrees; less than half of what they gave at first: the owner's film has brick and hexagons dark against a bright sky)
    // Skin near by. Brow, nose and lips are greasier than cheeks and neck; cropped hair, the roughest, hardly gleams. Seen along the surface skin does not turn into a mirror as smooth things do: its own relief hides the flat angles from each other. With the full rise there a milky veil lay on temples, cheeks and flanks of the nose, and faces looked like rubber
    float greasy = rough < .47 ? mix(1.15, .60, smoothstep(.42, .47, rough)) : mix(.60, .24, smoothstep(.47, .55, rough)); vec3 down = vec3(0.); if (deep > 0.) { spec = mix(spec, f0 * ab.x + .34 * ab.y, deep); down = (.004 + .06 * alb) * deep * pow(1. - nv, 5.5) * (1. - smoothstep(.60, .74, rough)); }      // down: the fine hairs of the cheek, a narrow edge of light, and only against the sun
    vec3 R = reflect(-V, N); R = normalize(mix(R, N, rough * rough * .5)); float vis = sat((g.a0 + dot(g.a1, R)) * 1.7 - .35); if (WHO(1)) vis = mix(sat(g.a0 + .7 * dot(g.a1, R)), vis, deep); if (metal > .5 && !room && R.z > .15) { GI u = giNear(P + vec3(0, 0, .5), R); vis = max(vis, smoothstep(.15, .6, R.z) * sat((u.a0 + max(u.a1.z, dot(u.a1, R))) * 2.8 - .25)); } /* a rail over a flight of steps: of the probes its side looks at half lie in the ground and know no sky; those the mirrored ray goes to do */ bool river = cls == 3 && P.z < 2. && (P.x < -530. || dist > 700.); if (river) vis = 1.; /* the Hudson: the light grid ends at its bank */ vec3 amb = max(vec3(0), g.b0 * max(.15, 1. + dot(g.d, R))); vec3 env = mix(amb, skyShed(skyL(vec3(R.xy, max(abs(R.z), .14 * uHour.w)), mix(1. + rough * 6.5, log2(1. + 400. * a), WHO(1) ? 1. : cls == 1 ? smoothstep(.2, .34, rough) : cls == 0 ? WET * smoothstep(.12, .26, rough) : 0.))), vis * (WHO(1) ? smoothstep(-.55 - .05 * deep, .60, R.z) /* the sheen of skin is wide: it gathers sky and ground at once, a sharp horizon drew patches on the cheeks */ : smoothstep(-.12, .06, R.z - .16 * uHour.w)));      // rough metal gathers some 20 degrees of sky: a single gap in the cloud must not show in it; nor in skin, where clouds were white curls on the cheeks
    if (river) env = skyPane(skyL(normalize(vec3(R.xy, max(R.z, .02))), 1. + rough * 6.5));      // water shows the sky in the sky's own colour
    float so = sat(pow(nv + ao, exp2(-16. * rough - 1.)) - 1. + ao);
#if TIER > 0
    vec4 ssr = texture(uSSR, at);
#else
    vec4 ssr;
#define NOSSR
#endif
#ifdef NOSSR
    ssr = vec4(0.);
#endif
#ifdef DBGAMB
    o = vec4(amb, 1.); return;
#endif
#ifndef NOSSR
    if ((WET > 0. || room) && !pane && who == 0 && rough < .42 && cls < 2) {      // on wet ground every point asks for one ray of a wide lobe: what its neighbours in the same plane found is put together, very bright finds count less, or single rays stand there as white specks
        vec2 z = vec2(textureSize(uSSR, 0)); float r = mix(1.2, 4.5, sat(rough * 3.6 - .15)), W = 0.; vec4 s = vec4(0.);
        for (int i = 0; i < 9; i++) { vec2 t = vUV + (i == 0 ? vec2(0.) : vogel(i, 9, rnd) * r) / z; if (any(lessThan(t, vec2(0.))) || any(greaterThan(t, vec2(1.)))) continue; vec3 D = worldPos(t, textureLod(uDepth, t, 0.).r) - P; vec4 q = textureLod(uSSR, t, 0.); float w = exp(-abs(dot(D, N)) / (.02 + .15 * length(D) + .001 * dist)) / (1. + max(q.r, max(q.g, q.b)) * q.a); s += vec4(q.rgb * q.a, q.a) * w; W += w; }
        ssr = W > 0. && s.a > 1e-4 ? vec4(s.rgb / s.a, s.a / W) : vec4(0.);
    }
#endif
    if (room) ssr.rgb *= min(1., (6. * dot(g2.rgb, vec3(.33)) + .02 * dot(E, vec3(.33))) / max(dot(ssr.rgb, vec3(.33)), 1e-6));      /* single rays that meet a lamp are sparks; the lamp's mirror image is in the room's own */ if (who > 0) ssr.a = 0.; /* skin is no mirror: the picture's own reflection drew white curls on faces */ if (WHO(7)) { so = 1.1 * mix(.04, 1.05, smoothstep(.09, .36, ao)) /* lashes and lid stand before the sky for what lies close under them */ * (1. - .92 * smoothstep(.60, .88, R.z)); vec3 sky = skyShed(skyL(vec3(R.xy, max(R.z, .02)), 1.6)); env = mix(amb * .7, mix(sky, vec3(dot(sky, vec3(.2126, .7152, .0722))), .85), smoothstep(-.05, .40, R.z) /* with an edge at the skyline: that window in it makes an eye look alive on a grey day */ * sat((g.a0 + dot(g.a1, R)) * 1.7 + .1)); } /* the front of the eye is wet and mirrors the sky down to the skyline, what stands steeply above is hidden by brow and lid */ if (WHO(6)) env *= .60 * smoothstep(.12, .34, R.z) * smoothstep(.72, .50, R.z); /* lid and brow stand before the upper sky: what an eye mirrors is a window of it over the horizon, two hundredths as bright: with more, brown eyes were grey at three metres under a dull sky */ env = mix(env * so, ssr.rgb, ssr.a); if (WHO(1) && deep > 0. || WHO(2)) env = mix(env, vec3(1.03, 1., .95) * dot(env, vec3(.2126, .7152, .0722)), .7);      // the wide sheen of skin and hair gathers pavement, walls and clothes round about as well as sky: with the blue of the sky alone dark skin turned violet and black brows blue
#ifndef NOSPEC
    if (!pane) col += env * spec * (crown ? mix(.50, .32, gold) * sheen : cls == 2 ? .22 - .15 * uHour.w : WHO(9) || WHO(10) ? 0. : WHO(2) ? .7 : WHO(1) ? mix(.42, .46 * greasy, deep) : 1.); if (deep > 0.) col += amb0 * down * PI * .10;      // panes: mirror.frag
#endif
    if (WHO(2)) col += giE(g, normalize(N + vec3(0., 0., 1.)), seen) * (ao * .032 * smoothstep(-.25, .75, N.z) * clamp(alb.g * 34., .3, 1.7));      // dark hair is not black under a sky: strands that lie on the crown give it back all together, as a dull sheen
    if (WHO(9)) { vec3 M = normalize(V - strand * dot(V, strand)); vec3 e = max(giE(g, M, seen), .5 * giE(g, normalize(M + vec3(0., 0., 1.)), seen)); e = mix(e, vec3(dot(e, vec3(.2126, .7152, .0722))), .5); col += e * fibre(strand, M, V, alb, .30, 0.) * (PI * 1.3 * ao); }      // the gleam of the sky on hair: as from a wide light straight over the strand
    if (WHO(10)) { vec3 M = normalize(V - strand * dot(V, strand)), U = normalize(vec3(0., 0., 1.) - strand * strand.z + 1e-4); col += (giE(g, M, seen) * fibre(strand, M, V, alb, .30, .3, .70) + giE(g, U, seen) * fibre(strand, U, V, alb, .22, .6, 1.3)) * (PI * .8 * ao); }      // the sky as two wide lights, over the strand towards the eye and from above
    if (crown) col.b *= mix(1., LEAF_BLUE, smoothstep(1.05, .80, alb.r / max(alb.g, .001)) * (1. - .6 * LATE));
#ifdef SHARES      // the compiler of Direct3D puts the function in as often as it is called and takes twice as long for each loop more: so all who ask below are answered at once
    float shade = 0.; if (uSunCol.w > 0. && !crown) {
        float nl = dot(N, uSunDir.xyz); bool body = who > 0 && who < 3, ask = true; vec3 from = P, n = N; int most = EDGE;
        if (body || who == 3) { ask = nl > (who == 1 ? -mix(.13, .48, thin) : -.42); from = P + (N + uSunDir.xyz) * (nl < .3 ? .012 : 0.) + uSunDir.xyz * (who == 2 ? .15 : .012 * thin * step(nl, 0.)); n = who == 3 ? N : normalize(V + uSunDir.xyz); most = MORE; }
        else if (cls == 0 && abs(g2.a - .35) < .01) n = nl < 0. ? -N : N;
        else { ask = (nl > 0. || cls == 2) && g2.a > 0.; n = who > 0 && who != 4 ? normalize(V + uSunDir.xyz) : cls == 2 && nl < 0. ? -N : N; }
        if (ask) shade = sunShadow(from, n, dist, two, most);
    }
#define SUNSHADE(p, n, most) shade
#define BODYSHADE(p, n) shade
#define BODYSHADE2(p, n) shade
#else
#define SUNSHADE(p, n, most) sunShadow(p, n, dist, two, most)
#define BODYSHADE(p, n) (PART == 1 || who == 3 ? sunShadow(p, N, dist, two, EDGE) : bodyShadow(p, n, dist, two, MORE))
#define BODYSHADE2(p, n) bodyShadow(p, n, dist, two, EDGE)
#endif
    if (uSunCol.w > 0. && crown) {      // a leaf gives back a third of its light on the far side, yellower
        float nl = dot(N, uSunDir.xyz), eve = EVE * smoothstep(.36, .16, uSunDir.z) * smoothstep(-.15, .55, dot(V, uSunDir.xyz)); vec2 s = crownSun(P, one2); s.x *= mix(1., mix(mix(LEAF_FAR, .64, LATE), 1., eve), smoothstep(12., 60., dist));      /* eve: a low sun behind the eye strikes a whole crown full on, and no leaf shows its shade (5 October 2026, 17:45) */      /* the shade leaves throw on their neighbours is finer than the farther shadow maps */ s *= mix(1., mix(LEAF_BACK, 1., smoothstep(-.35, .45, nl)), smoothstep(12., 60., dist));      /* and what comes through the whole crown to its far side is little (July film: 138, 2148) */ vec3 H = normalize(V + uSunDir.xyz); float nh = sat(dot(N, H)), a2 = max(a * a, mix(mix(.02, .40, smoothstep(1.5, 12., dist)), .01, LATE)) /* near by each leaf has its own gleam; farther off a point of a card stands for many leaves that lie every way, and only few of them mirror the sun: a wide faint sheen, or whole sprays go white */, D = nh * nh * (a2 - 1.) + 1.; D = a2 / (PI * D * D); float gold0 = smoothstep(.95, 1.25, alb.r / max(alb.g, .001)), g1s = sat(-dot(V, uSunDir.xyz)); g1s = LEAF_SUN * (1. + 1.1 * g1s * g1s * g1s) * mix(1., TIRED_SUN, tired) * mix(1., mix(FRESH_SUN, .315, walk), (1. - LATE) * (1. - gold0));      // against the sun a leaf glows a little more
        float airy = LATE * sat(g2.a * 2. - 4.); T *= mix(vec3(1.), vec3(1.10, 1.02, .45), AIRY_GOLD * airy); if (eve * tired > 0.) s.x = mix(s.x, sqrt(s.x), eve * tired); vec3 lit = vec3(s.x) + s.y * T * (LEAF_BETWEEN * mix(1., TIRED_BETWEEN, tired) * mix(1., AIRY_BETWEEN, airy));      /* elms and near planes of late September: the sun comes yellow-green through leaf behind leaf (352, 364, 368) */      // in the shade of other leaves only what those let through
        float up = eve * tired * smoothstep(12., 60., dist); vec3 lift = 1. + (EVE_LIT * vec3(1.15, 1., .30) - vec3(0., 0., .3)) * up; tired *= 1. - eve; float wide = tired * smoothstep(12., 45., dist), dull = max(wide, tired * smoothstep(.95, .75, alb.r / max(alb.g, .001))), haze = (1. - LATE) * smoothstep(25., 55., dist) * smoothstep(.80, .55, alb.b / max(alb.g, .001)) /* no blossom */; /* far crowns in July are a tenth of the scale darker in the sun than single leaves would make them: 138, 190, 2148 */ const vec3 LW = vec3(.2126, .7152, .0722); vec3 as = mix(alb, vec3(dot(alb, LW)), TIRED_GREY * dull + .12 * haze) * lift * mix(1., TIRED_LIT, dull) * mix(1., FAR_LIT, haze), ts = mix(T, vec3(dot(T, LW)), TIRED_GREY * wide + .12 * haze) * mix(mix(mix(FRESH_DEEP, FRESH_EDGE, smoothstep(.45, .90, g0.a)), 1., LATE) /* golden autumn leaves glow as before */, mix(TIRED_DEEP, TIRED_EDGE, smoothstep(.45, .90, g0.a)), tired) * lift * mix(1., TIRED_LIT, wide) * mix(1., FAR_LIT, haze);      // the more leaves lie between a leaf and the sun, the less it glows: a crown lights up along its edges and stays dark inside
        if (fall > 0.) col += uSunCol.rgb * T * vec3(.88, 1., .56) * (way.w * fall * mix(.5, 1., g0.a) * pow(sat(s.x + s.y), .35));
        col += uSunCol.rgb * mix(1., way.x, fall) * mix(1., ao, .5) * (lit / PI * (as * sat(nl) + ts * sat(-nl) * g1s) + s.x * D * .25 * sheen * (.04 + mix(.45, .96, LATE) * pow(1. - sat(dot(V, H)), 5.)) * sat(nl));
    } else if (uSunCol.w > 0. && who > 0 && who < 4) {      // and it reaches round the edge between light and shade, where only red is left; hair lets some of it through as well
        float nl = dot(N, uSunDir.xyz); vec3 w = WHO(1) ? mix(vec3(.100, .072, .060), vec3(.34, .17, .11), thin) * (1. - deep) + 1e-4 : vec3(.42, .36, .31); bool ear = deep > 0. && thin > .05 && nl < .45; if (nl > -w.r || ear) { vec3 Pb = P + (N + uSunDir.xyz) * (nl < .3 ? .012 : 0.) + uSunDir.xyz * (WHO(2) ? .15 : ear ? .06 /* what glows is not shaded by itself, only by what lies farther off than an ear is wide */ : .012 * thin * step(nl, 0.)) /* nothing of a head shades its own hair here, that made black and white flakes of the locks: how deep each lies is in ao */; float s = BODYSHADE(Pb, deep > 0. ? N : normalize(V + uSunDir.xyz)) * g2.a; if (s > 0. && dist < 60. && who != 2) s *= mix(contact(P + N * .012 + uSunDir.xyz * .01, uSunDir.xyz, dist, rnd), 1., WHO(1) && nl < 0. ? thin : 0.); if (s > 0.) { vec3 f = max((nl + w) / ((1. + w) * (1. + w)), vec3(0.)); vec3 ss = WHO(1) ? vec3(mix(s, sqrt(s), .22), mix(s, sqrt(s), .06), s) : vec3(s); /* at the edge of a shadow red reaches the farthest */ if (ear) dif += uSunCol.rgb * s * alb / PI * (deep * sat(.45 - nl) * glows(-3.5 * log(max(thin, .02)))); ss = mix(ss, vec3(s), deep); if (deep > 0. && nl > 0.) col += uSunCol.rgb * s * mix(1., ao, .5) * greasy * mix(brdf(N, V, uSunDir.xyz, vec3(0.), vec3(.028), a, 0., false, vec3(0.)), brdf(N, V, uSunDir.xyz, vec3(0.), vec3(.028), max(.05, a * .42), 0., false, vec3(0.)), mix(.18, .09, smoothstep(.43, .52, rough))); /* two lobes, as measured skin has them: a broad sheen and a narrower one of the grease on it */ if (deep > 0.) col += uSunCol.rgb * s * down * sat(nl + .35) * (.15 + 1.6 * sat(-dot(V, uSunDir.xyz))); /* fine down catches the sun along the edge */ else if (WHO(1) && nl > 0.) { col += uSunCol.rgb * s * ao * .028 * brdf(N, V, uSunDir.xyz, vec3(0.), vec3(.028), a * .55, 0., false, vec3(0.)); } /* a thin greasy film over the broad sheen */ col += uSunCol.rgb * ss * mix(1., ao, WHO(2) ? .8 : .25) * ((deep > 0. ? vec3(0.) : alb / PI * f) + (nl > 0. && deep <= 0. ? brdf(N, V, uSunDir.xyz, vec3(0.), WHO(1) ? vec3(.017) : who == 3 ? vec3(.014) : vec3(.020, .015, .011), a, 0., false, vec3(0.)) * (WHO(2) ? vec3(.15, .13, .115) /* three times that and browner lay as a veil on dark crowns, which seemed thin on top at noon */ : vec3(1.)) : vec3(0.))); if (deep > 0.) dif += uSunCol.rgb * ss * mix(1., ao, .25) * alb / PI * f; } }
    } else if (WHO(9) && uSunCol.w > 0.) {      // hair in the sun: the sums for a fibre, and what goes from strand to strand, wide round the lock (Scheuermann, 2004: three quarters by the angle, one quarter everywhere). How deep it lies takes from both
        vec3 L = uSunDir.xyz; float s = bodyShadow(P + L * .022, normalize(V + L), dist, two, MORE) * g2.a, in_ = mix(.22, 1., thin); if (s > 0.) col += uSunCol.rgb * s * (fibre(strand, L, V, alb, .070, 1.4 * thin) * mix(vec3(1.), alb / max(max(alb.r, max(alb.g, alb.b)), 1e-3), .60) * .30 /* seen on a whole head the white gleam has passed other hairs and carries their colour */ * in_ * mix(1., ao, .5) + alb * (sat(.75 * dot(N, L) + .25) * 1.15 * in_ * mix(1., ao, .5) / PI));
    } else if (WHO(10) && uSunCol.w > 0.) {      // hair by hair in the sun. n others lie before it: what still comes straight, and what those let through, dyed by each and spread wider by each (after Zinke, Yuksel, Weber and Keyser, "Dual Scattering Approximation for Fast Multiple Scattering in Hair", 2008: forward .7 of it, as told in arXiv 2405.10565; what one hair passes on from the colours that melanin takes away, .42 : .70 : 1.37); then what comes back from the hairs behind
        vec3 L = uSunDir.xyz; float s = bodyShadow(P + L * .32 /* the head's own shade is in n */, normalize(V + L), dist, two, MORE) * g2.a, n = exp(thin * 4.2) - 1., straight = exp(-.55 * n); vec3 pass = exp(.53 * log(max(alb.g, .004)) * vec3(.42, .70, 1.37)), hue = alb / max(dot(alb, vec3(.2126, .7152, .0722)), 1e-4), dye = min(hue * hue * pow(pass.g, 4.2), 1.) /* its strength by the fibre, its hue that of the hair as seen: by the sums alone dark hair glowed like copper */, by = .7 * (1. - straight) * pow(mix(pass, pass.ggg, .7), vec3(min(n, 30.)));
        if (s > 0.) { float w = .16 * sqrt(1. + min(n, 8.)); vec3 back = alb * (1.1 / PI * sat(.65 * dot(N, L) + .35)); col += uSunCol.rgb * s * (straight * (.75 * fibre(strand, L, V, dye, .105, .16, 1.) + .25 * fibre(strand, L, V, dye, .22, .16, 1.) /* a soft band, as on hair that is well kept */) + by * fibre(strand, L, V, dye, .105 + w, .16, .45) + (straight + by) * back); }
    } else if (WHO(7) && uSunCol.w > 0.) {      // the sun as a point on the clear front, seen past the lid by its own ray: the maps of the shade are too coarse for that; a high sun is taken lower, or the lid would hide its spark; the white and the iris lie in the shade as they say
        float nl = dot(N, uSunDir.xyz), s = nl > 0. ? bodyShadow(P, N, dist, two, MORE) * g2.a : 0., q = dot(V, uSunDir.xyz) > -.3 ? bodyShadow(P + V * .035 + uSunDir.xyz * .03, V, dist, two, MORE) * g2.a : 0.; col += uSunCol.rgb * (alb * max(nl, 0.) / PI * s * mix(1., ao, .6) + brdf(N, V, normalize(vec3(uSunDir.xy, min(uSunDir.z, .26 * length(uSunDir.xy)))), vec3(0.), vec3(.028), .026, 0., false, vec3(0.)) * q * smoothstep(.93, .75, uSunDir.z) * smoothstep(.108, .080, rough) /* one light in an eye: on its clear front (rougher is the white) */);
    } else if (cls == 0 && abs(g2.a - .35) < .01 && uSunCol.w > 0.) {      // bare twigs: round shoots that point every way, so the sun reaches them by its angle to the eye, not to the card they are painted on: .62 with the sun behind the eye, a fifth across, nothing against it. Card and own shade together left a tenth. Twice that, because the pictures of the twigs are painted half as light as dry bark in the sun is: on 11 April the crowns are six tenths as bright as the sky behind them
        float s = SUNSHADE(P, dot(N, uSunDir.xyz) < 0. ? -N : N, EDGE); col += uSunCol.rgb * alb * (2. * s * (.02 + .60 * pow(.5 + .5 * dot(V, uSunDir.xyz), 1.6)) / PI);
    } else if (uSunCol.w > 0.) { float nl = dot(N, uSunDir.xyz); if (nl > 0. || cls == 2) { bool body = PART != 1 && who > 0 && who != 3 && who != 4; vec3 Ns = body ? normalize(V + uSunDir.xyz) : cls == 2 && nl < 0. ? -N : N;      /* what lies close on a body, a strap or a scarf, is thinner than the step off the surface that the maps need: along the normal, which cloth turns this way and that from pixel to pixel, one pixel came out over the strap and the next under it. Between eye and sun is outside, too, and the same for neighbours */
        float own = SNOW > 0. && cls == 0 && who == 0 && !water && g0.a > .996 && N.z > .5 ? 1. : g2.a /* deep snow has closed the relief that kept some of the sun from the stone (soak.frag) */; float s = own > 0. ? (body ? BODYSHADE2(P, Ns) : SUNSHADE(P, Ns, EDGE)) * own : 0.; if (WHO(6)) s *= mix(1., smoothstep(.30, .70, g0.a), .85); if (room && P.z > 50. && P.z < 82. && max(abs(P.x), abs(P.y)) < 19.) s *= .20; /* Low's rotunda: the sun comes through the old double glass and close leads of the half-round windows, dust in both; at full strength its patch stood on the stone as a white hole */ if (s > 0. && dist < 60. && !water && !(cls == 0 && rough < .115)) /* not on water: falling drops would cast blades */ s *= mix(contact(P + Ns * .01, uSunDir.xyz, dist, rnd), 1., cls == 2 && N.z > .8 ? smoothstep(1.5, 7., dist * 720. * uRes.w) : 0.); if (s > 0.) gSun = 1., col += ((cls == 0 && abs(g2.a - .965) < .002 ? alb * nl * mix(.42, .88, nl) / PI /* embossed boards shade themselves, most under a low sun */ : brdf(N, V, uSunDir.xyz, alb, f0, cls == 2 && !crown ? mix(max(a, .004), 1., sheet(N)) : max(max(a, .004), glint), metal, cls == 2, T)) + DUST * dirt * nl / PI) * uSunCol.rgb * s * (cls == 0 ? mix(1., aob.r, .25) * mix(1., room ? 1. : g0.a, JOINT * smoothstep(.4, .8, abs(N.z))) : mix(1., ao, .25)), gSun = 0.; if (flake && s > 0. && nl > 0. && dist < 9.) {      /* the sun in single flakes. Each is a mirror tilted a few degrees from the skin; of those within a pixel only the few that point halfway to the sun light up, so the paint glitters and the glitter wanders with every step. The size of a cell follows the pixel, the light stays that of the broad lobe */
        vec3 Hh = normalize(V + uSunDir.xyz); float size = exp2(ceil(log2(max(dist * .7 * uRes.w, .00022)))), sum = 0., near = smoothstep(.0011, .0004, dist * .7 * uRes.w); for (int o = 0; o < 3; o++) { vec3 h = hash33(floor(P / size + float(o) * 17.3) + 5.); vec3 f = normalize(N + (h - .5) * .40); float c = dot(f, Hh); sum += smoothstep(.9992, .99992, c) * (.35 + 1.3 * h.x); size *= 1.31; }
        col += (alb * mix(.45, .70, near) + mix(.004, .030, near)) * uSunCol.rgb * s * min(sum, 1.2) * smoothstep(9., 1.5, dist); }
    if (coat && s > 0. && nl > 0. && dist < 7.) {      /* fine scratches of the brushes of car washes run every way; only those lying across the way to the sun's image flash, so they stand round it in rings */
        vec3 Hh = normalize(V + uSunDir.xyz), dH = Hh - N * dot(Hh, N); float m = length(dH), px = dist * 1.1 * uRes.w, ring = 0.; if (m > .004 && m < .34) { vec2 dp = N.z > .55 ? dH.xy : vec2(dot(dH, normalize(vec3(-N.y, N.x, 0.))), dH.z), at = N.z > .55 ? P.xy : vec2(dot(P, normalize(vec3(-N.y, N.x, 0.))), P.z); dp /= max(length(dp), 1e-4);
            for (int o = 0; o < 5; o++) { float cs = .021 + .006 * float(o); vec2 u = at / cs + float(o) * 7.31, c = floor(u); vec3 h = hash33(vec3(c, float(o))); vec2 q = (fract(u) - .5) * cs, t = vec2(cos(h.x * PI), sin(h.x * PI)); float off = dot(q, vec2(-t.y, t.x)) - (h.y - .5) * cs * .6, w = .00010 + .00010 * h.z; ring += smoothstep(.17, .03, abs(dot(t, dp))) * smoothstep(w + px * .6, max(0., w - px * .4), abs(off)) * min(1., 2. * w / px) * smoothstep(.5, .3, abs(dot(q, t)) / cs); }
            col += uSunCol.rgb * s * ring * .11 * exp(-m * m * 55.) * smoothstep(7., 2.5, dist); } }
    if (flake && s > 0. && nl > 0.) col += max(vec3(-.3 * alb * nl / PI), brdf(N, V, uSunDir.xyz, vec3(0.), alb, .11, 1., false, vec3(0.)) * .6 - alb * nl * .4 / PI) * uSunCol.rgb * s; if (water) col += alb * uSunCol.rgb * (s * (uSunDir.z - nl) / PI);      /* its colour is that of the level stone under it, only the mirror goes up and down */
        } }      // in paving the joints and pits (g0.a) lie half in the shade of their own edges; on walls gbuffer.frag has shaded the mortar already
    if (uGrid.w > 0. && !pane && !room && abs(P.y + 104.7) < 26. && abs(P.x) < 140.) col += alb * vec3(1., .82, .54) * (uGrid.w * LAMPS * mix(ao, 1., .2) / PI * smoothstep(26., 17., abs(P.y + 104.7)) * strings(P, N) * mix(1., .5, sat(length(N.xy) * 1.4 - .4) * float(cls != 2))) * (cls == 2 ? lampLeaf(alb) : vec3(1.));      // the crowns stand between most of the lamps and the walls (photograph of 4 December: stone 115 to 130 of 255)
    if (deep > 0. && LAMPS > 0.) { if (uHour.w > .5) dif += alb * (floods(P, N) + lampsFar(P, N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI); dif += lampLight(P, N, V, alb, T, vec3(0.), 1., 0., cls, false, ao, rnd); alb = vec3(0.); }      // below only their gleam is added
    bool lacquer = coat && uHour.w > .5;      // the paint of a car: under lamps it was left out with the panes, and a dark car was a hole in the street
    if (LAMPS > 0. && !room && uHour.w > .5 && (!pane || lacquer) && metal < .5) col += (cls == 2 ? alb * lampLeaf(alb) : alb) * (floods(P, water ? vec3(0, 0, 1) : N) + lampsFar(P, water ? vec3(0, 0, 1) : N) * sat((g.a0 + dot(g.a1, normalize(vec3(N.xy, max(N.z, .3))))) * 1.6)) * (LAMPS * ao / PI);
#ifdef ONCE
    // The lamps are asked for up to three times, in one loop, because Microsoft's compiler writes a function out anew for each place that calls it (this one took it ten seconds each): 0 the stone under water, which lies level while only the mirror goes up and down, 1 what is seen,
    // 2 what the paint of a car mirrors of the lit street: the road where the ray comes down, by its lamps and head lamps, or a front across the way
    bool mir = TIER > 0 && LAMPS > 0. && lacquer; const vec3 up = vec3(0., 0., 1.); vec3 M = up, Q = P, q = vec3(0.); float far = 14.;
    if (mir) { M = normalize(R + (vec3(rnd, fract(rnd * 17.3), fract(rnd * 31.7)) - .5) * .05); if (M.z < -.02) far = min(.75 / -M.z, 14.); Q = P + M * far; q = lampsFar(Q, M.z < -.02 ? up : normalize(vec3(-M.xy, .2))) * (LAMPS * (M.z < -.02 ? .12 : .25) / PI); }
    for (int n = LAMPS > 0. && !room && (!pane || lacquer) ? water ? 0 : 1 : 2; n < (mir && M.z < -.02 ? 3 : 2); n++) {
        vec3 p = P, m = N, v = V, al = alb, t = T, f = f0, sum = col; float r1 = max(a, glint), r2 = a, me = metal, o = ao; int c = cls; bool cr = crown;
        if (n != 1) { m = up; f = vec3(0.); r1 = r2 = 1.; me = 0.; cr = false; } if (n > 1) { p = Q; v = up; al = vec3(.12); t = vec3(0.); o = 1.; c = 0; sum = q; }
        sum += lampLight(p, m, v, al, t, f, r1, me, c, cr, o, rnd); if (n == 0) alb = vec3(0.); else if (uBeams > 0) { sum += carLight(p, m, v, al, t, f, r2, me, c, o); if (TIER > 0 && n == 1 && cls == 0 && a < .40 && N.z > .7) sum += carStreaks(P, N, V, f0, a); }
        if (n < 2) col = sum; else q = sum * mix(.3, 1., smoothstep(.3, 2.5, far));
    }
    if (mir) col += q * (.045 + .955 * pow(1. - nv, 5.)) * smoothstep(.75, .35, M.z) * ao;
#else
    if (LAMPS > 0. && !room && (!pane || lacquer)) { if (water) col += lampLight(P, vec3(0, 0, 1), V, alb, T, vec3(0), 1., 0., cls, false, ao, rnd), alb = vec3(0); col += lampLight(P, N, V, alb, T, f0, max(a, glint), metal, cls, crown, ao, rnd); if (uBeams > 0) { col += carLight(P, N, V, alb, T, f0, a, metal, cls, ao); if (TIER > 0 && cls == 0 && a < .40 && N.z > .7) col += carStreaks(P, N, V, f0, a); } }      // the stone under water lies level, only the mirror goes up and down
    if (TIER > 0 && LAMPS > 0. && lacquer) {      // and what it mirrors of the lit street: the road where the ray comes down, by its lamps and head lamps, or a front across the way
        vec3 M = normalize(R + (vec3(rnd, fract(rnd * 17.3), fract(rnd * 31.7)) - .5) * .05); const vec3 up = vec3(0., 0., 1.);
        float hgt = .75, far = M.z < -.02 ? min(hgt / -M.z, 14.) : 14.; vec3 Q = P + M * far, n = M.z < -.02 ? up : normalize(vec3(-M.xy, .2)); vec3 q = lampsFar(Q, n) * (LAMPS * (M.z < -.02 ? .12 : .25) / PI);
        if (M.z < -.02) { q += lampLight(Q, up, up, vec3(.12), vec3(0.), vec3(0.), 1., 0., 0, false, 1., rnd); if (uBeams > 0) q += carLight(Q, up, up, vec3(.12), vec3(0.), vec3(0.), 1., 0., 0, 1.); q *= mix(.3, 1., smoothstep(.3, 2.5, far)); }
        col += q * (.045 + .955 * pow(1. - nv, 5.)) * smoothstep(.75, .35, M.z) * ao;
    }
#endif
    if (pane && !coat) g2.rgb *= mix(vec3(1), E * aob.r * .80 / (uMisc2.w * mix(vec3(.58, .86, 1.32), vec3(.95, 1., 1.05), smoothstep(1.1, 1.6, uMisc2.w)) * .32), shadeShare(rough));      // a drawn shade is as bright as the daylight on its own wall (facade.glsl)
    if (room) g2.rgb *= (1. - glass_) * mix(1., aob.r, .72) + glass_ * (1. - ssr.a) * mix(1., aob.r, .5 + .4 * rough);      // things near by shade it; where the picture itself shows what is mirrored, that counts
    col += g2.rgb + DUST * dirt * E * aob.r;
    // aerial perspective: exponential height fog lit by the horizon sky and the sun's forward glow
    float h0 = uCam.z - uFog.z, h1 = P.z - uFog.z; float k = uFog.y; float dh = (h1 - h0) * k; float od = uFog.x * dist * exp(-max(h0, -20.) * k) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.); if (uFog.w > 0. && P.x < -537.) { float t0 = sat((uCam.x + 537.) / (uCam.x - P.x)), za = max(0., mix(uCam.z, P.z, t0)) / 13., dz = max(0., P.z) / 13. - za; od += uFog.w * (.2 + 1.6 * vnoise(P.xy * vec2(.006, .0017) + TIME * .004)) * dist * (1. - t0) * exp(-za) * (abs(dz) > 1e-3 ? (1. - exp(-dz)) / dz : 1.); }      // cool clear mornings: mist on the river, a dozen metres deep
    if (g0.a < .002) od = uFog.w < 0. ? 0. : max(0., od - .02); /* a dim room: the few metres of day outside its door lay violet on its far walls */ float f = 1. - exp(-od); vec3 D = -V; float mu = sat(dot(D, uSunDir.xyz)); vec3 fc = mix(skyL(normalize(vec3(D.xy, max(D.z, .02 - .02 * f) + .06 * (1. - f))), 6. - 4. * f), skyL(normalize(vec3(D.xy * .35, .8)), 6.), .45 * (1. - f)) * skyHeld(D) * lowSky(vec3(D.xy, 0.), .25); if (uHour.w > .5) fc *= mix(sat(g.a0 * 2.2), 1., smoothstep(15., 150., dist)); if (uHour.w > .5 && uSunCol.w > 0.) fc *= mix(vec3(1.), vec3(.60, .38, .26), smoothstep(.05, .25, uSunDir.z) * (1. - smoothstep(.0003, .0008, uFog.x)) * (1. - smoothstep(250., 900., dist)));      // a short stretch of clear air is thin dust and not blue: halls in shade at 90 to 300 m stood at b* -8, in the film of September at -2
         // near by, the air glows only as far as the sky reaches it: a covered passage stood in blue mist
#ifndef NOSPEC
    col = mix(col, fc, f);
#endif
    if (deep > 0. && uShine < 0.) col = vec3(0.);
#ifdef FACE_LIGHT_OUT
    if (deep > 0.) oSkin = vec4((1. - max(uShine, 0.)) * min(dif * (1. - f) / max(g0.rgb, .02), vec3(4000.)), dist);
#endif
    o = vec4(min(col, vec3(4000.)), 1.);
}
#endif
