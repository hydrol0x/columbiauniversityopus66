#ifdef VEIL
uniform highp sampler2DArray uSM;
float veilSun(vec3 q) {      // the first shadow map, from the second on, that reaches here: read once
    for (int c = 1; c < 5; c++) { vec4 h = uHeld[c]; vec3 u = (uShadow[c] * vec4(q, 1.)).xyz * .5 + .5; if (u.x < h.x + .01 || u.y < h.y + .01 || u.x > h.z - .01 || u.y > h.w - .01 || u.z > 1.) continue; return smoothstep(.0, .6, (textureLod(uSM, vec3(u.xy + uWrap[c].xy, float(c)), 0.).r - u.z) * abs(uMisc2.z) + 1.); }
    return 1.;
}
#endif
uniform float uVeilV;      // over 0: veil.frag draws the twigs that are thinner than a pixel
// The corners of a cooked world lie packed on the card (src/slabs.h); corner() takes them apart, and from there on they are the same numbers as in the full world
#if defined(GROUND) || defined(CLOSE)
vec4 slopeOf(uint q) { ivec4 n = ivec4(int(q) << 22, int(q) << 12, int(q) << 2, int(q)) >> ivec4(22, 22, 22, 30); return vec4(max(vec3(n.xyz) / 511., -1.), max(float(n.w), -1.)); }
#endif
#if defined(GROUND) && GROUND > 2
// Far squares as they throw shadows: places alone, six bits of the last number say which tile along x, six along y, four how high
layout(location = 0) in uvec4 aF; vec3 aP; const vec4 aN = vec4(0., 0., 1., 0.), aC = vec4(0.), aE = vec4(0.); const vec2 aUV = vec2(0.);
void corner() { aP = vec3(vec2(ivec2(aF.w & 63u, aF.w >> 6u & 63u) - ivec2(32, 16)) * 256. + vec2(aF.xy) / 256., float(int(aF.w >> 12u) - 4) * 128. + float(aF.z) / 512.); }
#elif defined(GROUND)
// Squares of the still world: 1 near by, tiles of 32 m in steps of half a millimetre, 2 the far squares (src/distant.cpp), tiles of 256 m, 128 m high, in steps of 4 and 2 mm. What five corners share stands in a table: colour, spare bytes, slope, tile and how wide the steps of the picture are; the metres to the sides of the face stand in a second one
layout(location = 0) in uvec4 aF; layout(location = 1) in uvec2 aT; uniform usampler2D uTable, uSides; uniform int uFar; /* 1: far squares, in the small programs for Windows, which draw both (shares.cpp) */ vec3 aP; vec4 aN, aC, aE; vec2 aUV;
void corner() {
    uvec4 q = texelFetch(uTable, ivec2(aF.w & 511u, aF.w >> 9u), 0); ivec3 tile = ivec3(q.w & 1023u, q.w >> 10u & 1023u, q.w >> 20u & 1023u) - 512; 
#ifdef SHARE
    vec3 S = uFar < 1 ? vec3(1. / 2048.) : vec3(1. / 256., 1. / 256., 1. / 512.);
#else
    const vec3 S = GROUND == 1 ? vec3(1. / 2048.) : vec3(1. / 256., 1. / 256., 1. / 512.);
#endif
   
    aP = vec3(tile) * (65536. * S) + vec3(aF.xyz) * S; uint w = q.w >> 30u; aUV = w == 2u ? vec2(aT & 0xffffffu) / 128. : vec2(ivec2(aT << 8u) >> 8) * (w == 0u ? 1. / 4096. : w == 1u ? 1. / 256. : 1. / 16.); aC = vec4(uvec4(q.x, q.x >> 8u, q.x >> 16u, q.x >> 24u) & 255u) / 255.; aE = vec4(uvec4(q.y, q.y >> 8u, q.y >> 16u, q.y >> 24u) & 255u) / 255.;
    aN = slopeOf(q.z); }
#elif defined(CLOSE)
// Things: steps of 1 / 4096 m from a corner of the mesh (at.yzw), as many times wider as the highest four bits of at.x say; pictures' places in 24 bits
layout(location = 0) in uvec4 aF; layout(location = 1) in uint aS; layout(location = 2) in uvec2 aT; layout(location = 3) in vec4 aM; layout(location = 4) in vec4 aE; vec3 aP; vec4 aN, aC; vec2 aUV;
void corner(ivec4 at) {
    aP = vec3(ivec3(aF.xyz) * ((at.x >> 28 & 15) + 1) + at.yzw) / 4096.; int m = int(aM.a * 255. + .5); uvec2 t = aT | uvec2(aF.w & 255u, aF.w >> 8u) << 16u; aUV = m > 127 ? vec2(t) : vec2(ivec2(t << 8u) >> 8) / 4096.; aC = vec4(aM.rgb, float(m & 127) / 255.); aN = slopeOf(aS); }
#else
layout(location = 0) in vec3 aP; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aC; layout(location = 4) in vec4 aE;
#ifdef LIFTED      // in a browser: gl.h
layout(location = 1) in vec4 aNup;
#define aN max((floor(aNup * vec4(1023., 1023., 1023., 3.) + .5) - vec4(512., 512., 512., 2.)) / vec4(511., 511., 511., 1.), -1.)
#else
layout(location = 1) in vec4 aN;
#endif
#endif
// KIND: 0 kit part, 1 tree, 2 foliage cards, 3 vehicle; one program for each, so that none carries the others' code or values
#ifdef INSTMAP
// In a browser every call costs, and WebGL cannot begin with the nth copy: so the copies lie in a picture, three texels each (uStock), a second one says which of them are drawn, four numbers to a texel (Renderer::send), and one call draws all things of a kind. uFirst: where the first number stands, or with STRAIGHT the first copy itself; with MULTI where in the picture the first numbers of all its draws are listed
uniform usampler2D uInst, uStock; uniform int uFirst; vec4 iP, iS, iC, iE;
#if defined(CLOSE) && !defined(MULTI)
uniform ivec4 uSeat;      // for corner(), and below its highest four bits the first copy, as the table has it that MULTI reads
#endif
const int ASTRAY = 1 << 30, STRAIGHT = 1 << 27;      // as in lists.cpp
ivec2 slim(int i) { return ivec2(i & 255, i >> 8); }
void copyOf(int first) {
    int i = first + gl_InstanceID, n = (first & STRAIGHT) != 0 ? i ^ STRAIGHT : int(texelFetch(uInst, slim(i >> 2), 0)[i & 3]); uvec4 a, b, c;
    if (n < ASTRAY) { ivec2 at = ivec2((n & 255) * 3, n >> 8); a = texelFetch(uStock, at, 0); b = texelFetch(uStock, at + ivec2(1, 0), 0); c = texelFetch(uStock, at + ivec2(2, 0), 0); }
    else { ivec2 at = slim((n - ASTRAY) * 4); a = texelFetch(uInst, at, 0); b = texelFetch(uInst, at + ivec2(1, 0), 0); c = texelFetch(uInst, at + ivec2(2, 0), 0); }      // one that has moved since they were laid there
    iP = uintBitsToFloat(a); iS = uintBitsToFloat(b); iC = vec4(uvec4(c.x, c.x >> 8, c.x >> 16, c.x >> 24) & 255u) / 255.; iE = vec4(uvec4(c.y, c.y >> 8, c.y >> 16, c.y >> 24) & 255u) / 255.; }
#elif defined(INST)
layout(location = 5) in vec4 iP; layout(location = 6) in vec4 iS; layout(location = 7) in vec4 iC; layout(location = 8) in vec4 iE;
#endif
#ifdef SPRIG
layout(location = 9) in vec3 cP; layout(location = 10) in vec2 cUV; layout(location = 11) in vec4 cC; layout(location = 12) in vec4 cE;      // the card whose leaves these are, see src/sprigs.cpp
#endif
#if !defined(INST) && !defined(SHADOW)
#ifndef GROUND
layout(location = 5) in vec4 aEd;
#elif TIER < 1
const vec4 aEd = vec4(0.);
#else
vec4 aEd;
#endif
out vec4 vEd;            // metres to the sides of the face: +T, -T, +B, -B (src/edges.cpp): 1000 nothing there, above zero an outside edge, below zero something stands out there (src/weather.cpp)
vec4 edgeOf(vec4 a) { vec4 c = floor(a * 65535. + .5), in_ = step(32767.5, c); c -= in_ * 32768.; return mix(mix(.001 * exp2((c - 2.) / 2000.), vec4(0.), lessThan(c, vec4(1.5))) * (1. - 2. * in_) - in_ * 1e-5, vec4(1000.), lessThan(c, vec4(.5))); }
#endif
const int uKind = KIND == 3 ? 0 : KIND;
#if KIND == 3
uniform int uCar;             // kind of vehicle
#include "axles.glsl"
#ifdef CARSHADE
#include "car_kinds.glsl"
#endif
#else
const int uCar = 0;
#endif
#if KIND == 2
#include "season.glsl"
#endif
#ifdef SHADOW
uniform mat4 uLVP;
#if KIND == 2
out vec2 vUV; flat out int vMat; out float vCa;
#endif
#else
out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vC; flat out int vMat; out vec4 vE;      // every value given on costs memory for each corner of each triangle on a tile-based chip: static geometry has no use for the second set, foliage only for half of it
#ifdef INST
out vec3 vL; flat out vec4 vI; flat out vec4 vIC;
#if KIND != 2
flat out vec2 vYaw;
#endif
#if KIND == 3
out vec3 vLN; out vec4 vNow, vWas;      // place in the picture, now and one picture ago (uCurVP, uPrevVP): of vehicles that drive, else 0
#endif
#endif
#endif
#ifndef SHADOW
float place(vec3 p, vec3 n, int mat) {      // of surfaces in one plane: 0, 1, 2 for the still world, and before it what is fixed to it (a frame round a window, a sign)
    float k = aN.w > .6 ? 1. : aN.w < -.6 ? 2. : 0.;
  #ifndef INST
    if (dot(n, uCam.xyz - p) < 0.) k -= 3.;      // the still world is drawn from both sides: the back of a wall never covers what is let into its other face
  #elif KIND == 0
    k += mat == FABRICM ? 5. : 3.5;      // blinds are hung a few mm before their panes, which are not seen through
  #endif
    return k; }
#endif
#if defined(INST) && KIND == 0
// A flag (src/area_flags.cpp): q metres along the fly and down the hoist. Two broad folds, none at the free corner (which lies at about one radian in every flag): the cloth ends in a point (feb21 1274, 1278). In calm air the cloth hangs from its upper corner as a narrow bundle of folds, wind opens it like a fan, and waves run out along it.
vec3 flagAt(vec2 q, float sd) {
    float v = length(uWind.xy) * (.5 + vnoise(vec2(WINDT * .35, sd))), k = .10 + .86 * smoothstep(.6, 7.5, v), r = length(q), f = atan(q.x, q.y + 1e-4), g = f * k;
    float side = min(.26, .085 * r) * sqrt(1. - k) * (fract(sd * .5) < .5 ? -1. : 1.) * sin((f - 1.) * (7.4 + 2.2 * fract(sd * .37) + .5 * sin(WINDT * .9 + sd))) + r * .05 * (1. - .6 * k) * sin(WINDT * .8 + sd) + min(.17, .09 * q.x) * k * 1.3 * (sin(q.x * 3.4 - WINDT * 6.5 + q.y * .9 + sd) + .3 * sin(q.x * 6.1 - WINDT * 9.7 - q.y * 1.6));
    return vec3(r * sin(g), side, .03 * k * q.x * sin(q.x * 2. - WINDT * 5.) - r * cos(g));
}
// Banners and umbrellas (src/area_cloth.cpp): how far the cloth at place p of the world gives way along a, in metres, where it is quite loose. The wind bellies it out and runs over it in waves
float stirred(vec3 p, vec3 a, float v) {
    float k = smoothstep(.4, 9., v), up = step(.5, a.z), s = mix(dot(p.xy, vec2(-a.y, a.x)), dot(p.xy, vec2(.7)), up), z = mix(p.z, dot(p.xy, vec2(-.7, .7)), up);
    return .09 * k * mix(dot(uWind.xy, a.xy) / max(length(uWind.xy), .01), .25, up) + (.006 + .05 * k) * mix(1., .4, up) * (.65 * sin(s * 2.1 + z * 2.7 - WINDT * 4.1) + .35 * sin(s * 4.3 - z * 3.1 - WINDT * 7.3)); }
#endif
// The underside of a building over open ground carries its own light like a lit set, but it is no set: it stays when the rooms of the house come (Fairchild's walk: ex[3] 64; CEPSR's porch: no lamp, 148, 3)
bool underside(vec4 e) { return abs(e.w * 255. - 64.) < .5 || (e.x < .002 && abs(e.y * 255. - 148.) < .5 && abs(e.w * 255. - 3.) < .5); }
// what lies in the opening of a window behind which the true room stands (inside.cpp): its dark pane, and what was behind it
// (a bar of the window itself stays to the depth of its frame: without its sashes a window was one bare sheet as soon as its room was shown)
bool trueRoom(vec3 p, int mat) { bool pane = mat == GLASS || mat == CURTAIN || mat == LITROOM, bar = mat == SASHM || mat == ALUM || mat == BRONZE || mat == IRONM || mat == WOOD; int n = int(uWinLo.w + .5); if (n == 0 || any(lessThan(p, uWinLo.xyz)) || any(greaterThan(p, uWinHi.xyz))) return false; for (int k = 0; k < 64; k += 2) { if (k >= n) break; vec3 d = p - uWin[k].xyz; vec4 e = uWin[k + 1]; float l = length(e.xy); e.xy /= l; float y = d.y * e.x - d.x * e.y; float m = pane ? l - 1. : -.004 /* the reveals stay */; if (abs(d.x * e.x + d.y * e.y) < uWin[k].w + m && y < e.w + .01 && y > (pane ? -.16 : bar ? .34 : .019) && d.z > -m && d.z < e.z + m) return true; } return false; }
#if defined(INST) && KIND == 1
// How thick the snow lies at the place q on a hedge where an even one would have the thickness t: humps and hollows of half a metre to a metre, bites where some has slid off. Once the snowfall is over it sinks, soonest in some places, until the shoots stand through it
float capLeft(vec2 q, float t) {
    float w = smoothstep(0., .072, t), a = vnoise(q * 1.45), b = vnoise(q * 3.3 + 7.), c = vnoise(q * 7.9 + 3.), old = 1. - sat(SNOWFALL * 2.);
    return t + mix(.055 * (b - .5) + .030 * (c - .5), .150 * (a - .5) + .050 * (b - .5) + .014 * (c - .5), w) - .10 * smoothstep(.60, .82, vnoise(q * 1.15 + 23.) + .16 * (b - .5) + .07 * (c - .5)) - old * (.012 + .075 * smoothstep(.40, .74, vnoise(q * 1.9 + 3.) * .7 + .3 * c)) - .12 * smoothstep(.10, .045, uFall.w); }
#endif
#ifdef INST
#include "bent.glsl"
#endif
void main() {
#ifdef INSTMAP
  #ifdef MULTI
    int nth = uFirst + gl_DrawID; ivec4 at = ivec4(texelFetch(uInst, slim(nth), 0)); copyOf(at.x & 0xfffffff);
  #elif defined(CLOSE)
    copyOf(uSeat.x & 0xfffffff);
  #else
    copyOf(uFirst);
  #endif
  #if defined(CLOSE) && defined(MULTI)
    corner(at);
  #elif defined(CLOSE)
    corner(uSeat);
  #endif
#endif
#ifdef GROUND
    corner();
#endif
    vec3 platePlace = vec3(0); bool crooked = false;
    int mat = int(aC.a * 255. + .5); vec3 p = aP, n = aN.xyz; vec2 uv = aUV; vec4 col = vec4(aC.rgb, 1.); vec3 L = aP; vec4 I = vec4(0); vec4 IC = vec4(1); vec3 ln = n; vec2 yw = vec2(1, 0); float keep = 1., lens = -1.; bool gone = false;
#ifdef SPRIG
    mat = int(cC.a * 255. + .5); p = cP; uv = cUV; col = vec4(cC.rgb, 1.);
#endif
#ifdef INST
    vec3 spray = vec3(0., 0., -9.); bool close = false; float cy = (aE.x * 255. - 128.) / 127., c = cos(iP.w), s = sin(iP.w); yw = vec2(c, s);
  #if KIND == 3
    vec4 ax = CD[uCar]; float steer = (floor(iC.w * 255. + .5) - 128.) * .6 / 127., gone_ = dot(floor(iE.yz * 255. + .5), vec2(1., 256.)) * 8. / 65535.;
  #ifdef CARSHADE      // no corners of its own: a square on the ground under each copy, half a metre wider than the vehicle (carshade.frag)
    { int e = gl_VertexID % 6; vec3 F = CF[uCar]; p = vec3((e == 1 || e == 2 || e == 4 ? 1. : -1.) * (F.z + .45), (F.x + F.y) * .5 + (e == 2 || e == 4 || e == 5 ? 1. : -1.) * ((F.y - F.x) * .5 + .45), .03); n = ln = vec3(0., 0., 1.); mat = RUBBERM; L = p; }
  #else
    if (uCar > 0 && aE.x > .985 && aE.x < .995) {      // a wheel (models.cpp marks it): it rolls, the front ones steer, and the tyre stands flat on the road
        bool fr = abs(p.y - ax.x) < abs(p.y - ax.y); float t = floor(iE.w * 255. + .5) * 6.2831853 / 256., tc = 1., ts = 0.; if (aE.x < .991) { tc = cos(t); ts = sin(t); } /* 253: disc and caliper steer, but do not turn */ vec2 q = p.yz - vec2(fr ? ax.x : ax.y, ax.w); q = vec2(q.x * tc - q.y * ts, q.x * ts + q.y * tc); n.yz = vec2(n.y * tc - n.z * ts, n.y * ts + n.z * tc);
        float low = max(0., (uCar < 4 ? ax.w * -.98915 : ax.w * -.965) - q.y); q.y += low; p.x += sign(p.x) * low * .5 * step(.5, abs(n.x)); if (fr) { float xc = sign(p.x) * CX[uCar], sc = cos(steer), ss = sin(steer), x = p.x - xc; p.x = xc + x * sc - q.x * ss; q.x = x * ss + q.x * sc; n.xy = vec2(n.x * sc - n.y * ss, n.x * ss + n.y * sc); } p.yz = q + vec2(fr ? ax.x : ax.y, ax.w); ln = n; }
  #endif
  #endif
  #if KIND == 3 && !defined(CARSHADE)
    if (mat == SIGNM && uCar > 0 && aE.w < .002) { bool fr = p.y < 0.; vec2 c = fr ? vec2(0., PN[uCar].x) : vec2(PN[uCar].z, PN[uCar].y), q = p.xz - c; if (c.y < 3. && abs(q.x) < .165 && abs(q.y) < .085) { L = p; float h = fract(iS.w * (fr ? 71.37 : 53.91)), g = fract(iS.w * (fr ? 913.7 : 641.3)) * 2. - 1., a = g * (h < .10 ? .11 : h < .35 ? .035 : .010); if (h < .10) q += vec2(.13, .06); q = vec2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a)); if (h < .10) q -= vec2(.13, .06); p.xz = c + q; p.y += (fr ? -1. : 1.) * .010 * step(h, .10) * (q.y < 0. ? 1. : 0.); platePlace = L; crooked = true; } }      // few plates hang quite level; one in ten has lost a screw
  #endif
  #ifdef CARPANE
    gone = aE.w < .1156;      // carglass.frag draws the panes and covers alone (parts 30 and more), every other picture leaves them out
  #elif KIND == 3 && !defined(CARSHADE)
    gone = uCar > 0 && (uCar < 4 && aE.w > .1156 && aE.w < .14 || mat == RUBBERM && aN.z > .9 && aP.z > .02 && aP.z < .04);      // and the flat square under it: carshade.frag lays its shade on the ground
  #endif
    if (uCar > 0) { L = crooked ? platePlace : p; p *= iS.z; p.z += dot(p.xy, iS.xy); n = normalize(vec3(n.xy - iS.xy * n.z, n.z)); int sw = int(iE.x * 255. + .5); if ((sw & 4) != 0 && uMisc2.x < .5 || (sw & 8) != 0 && uMisc2.x > .5) p = vec3(0); }      // stands on the slope of the street; some are on their way only in the evening, others only by day
    else if (uKind == 0) { bool lies = iS.x > 50.; vec2 st = lies ? vec2(0.) : iS.xy; p = vec3(p.x * iS.z + aUV.x * st.x, p.y * iS.z, p.z * iS.z + aUV.y * st.y + cy * st.x); L = p; if (mat == GLASS && abs(aE.x * 255. - 128.) < .5 && abs(aE.y * 255. - 20.) < .5) L.xz = aUV; /* a pane in the leaf of a door that swings (inside.cpp) */ if (lies) { st = vec2(iS.x - 100., iS.y); p.z += dot(p.xy, st); n = normalize(vec3(n.xy - st * n.z, n.z)); }      // a bench or a row of bins on sloping ground: moves.txt, settle.cpp
  #if KIND == 0
        if (iE.w > 0.) { int e = int(iE.w * 255. + .5); float d = float(e & 15) * .39269908, t = float(e >> 4) * .0034907; vec2 l = t * vec2(cos(d), sin(d)); p.xy += l * p.z; n = normalize(vec3(n.xy, n.z - dot(n.xy, l))); }      // out of plumb: src/lean.cpp
        if (mat == FABRICM && aE.w < .5 && aUV.y < -.5 && iS.x > .1 && iS.x < 50.) { vec2 h = fract(iS.w * vec2(73.17, 419.3) + iP.z * vec2(.37, .71) + dot(iP.xy, vec2(.113, .217))); p.z += p.x * (h.x < .35 ? (h.y - .5) * .044 : (h.y - .5) * .008); }      // the lower edge of a shade: one in three hangs crooked, by up to 1.3 degrees
        if (mat == FABRICM && aE.w > .92 && aE.w < .94) {      // iS.x: from the middle of the pole to the cloth
            vec2 q = vec2(p.x - iS.x, -p.z), d = normalize(uWind.xy + vec2(1e-4, 0.)); float sd = iS.w * 40.; vec3 a = flagAt(q, sd), m = normalize(cross(flagAt(q + vec2(.03, 0.), sd) - a, flagAt(q + vec2(0., .03), sd) - a)); a += m * p.y; a.x += iS.x; m *= sign(n.y);
            p = vec3(d * a.x + vec2(-d.y, d.x) * a.y, a.z); n = vec3(d * m.x + vec2(-d.y, d.x) * m.y, m.z); }
  #endif
        }
    else {
  #if KIND == 2
        if (uv.y > 8e6) { vec3 e = uCam.xyz - iP.xyz; turnSpray(sprayCorner(mat, uv), p, uv, spray, vec3(e.x * c + e.y * s, e.y * c - e.x * s, e.z), iS.z, close, n); }
  #endif
        bool leans = iS.x > 1.5; p *= vec3(vec2(leans ? 1. : 1. + iS.x), iS.y < -1.5 ? 1. : 1. + iS.y) * iS.z; if (leans) p.x += (iS.x - 2.) * p.z * max(.3, 1. - p.z * .03); L = p;      // a tree by the river leans along its own x (area_cherrywalk.cpp)
        #if KIND == 2
        float wy = CE.y;
#else
        float wy = mat == ROCKM ? 0. : aE.y;      // of a rock it is the height above the earth (schist.glsl)
#endif
        if (uKind == 1 && aE.x > .998) { float k = floor(aE.y * 255. + .5) - 128.; wy = 0.; if (k != 0.) { vec3 q = iP.xyz + vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) - uCam.xyz; p -= n * k * (.045 / 127.) * iS.z * smoothstep(5., 8., length(q)); } }      // near trunks (src/trunk.h): the plates of the bark sink back into the trunk before the coarser mesh takes over, while the parallax of the sheet takes their place
        float wind = wy * (.018 + .05 * wy) * SWAY; vec3 w0 = iP.xyz + p * .35; p.xy += wind * vec2(sin(WINDT * 1.3 + w0.x + iS.w * 40.) + .5 * sin(WINDT * 2.9 + w0.y * 1.7), cos(WINDT * 1.1 + w0.y + iS.w * 17.)) * min(1., p.z * .12); }
    p = vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z);
  #if KIND == 1 || KIND == 2
    if (iS.y < -1.5) p.xy = bent(p.xy, iS.y);
  #endif
  #if KIND == 1
    if (iE.z > 0. && p.z < 1.2) p.z += dot(p.xy, floor(iE.zw * 255. - 127.5) / 100.) * (1. - smoothstep(.05, 1.2, p.z));      // the roots of a tree on a slope lie on the slope (putTree)
  #endif
    p += iP.xyz; n = vec3(n.x * c - n.y * s, n.x * s + n.y * c, n.z);
  #if KIND == 1
    float left = 0.; if (mat == PLASTIC) {      // snow on a hedge near by (area_hedges.cpp; aE.x: how thick an even snow would lie)
        float t = aE.x * .1275, k = (1. + mix(iS.x, iS.y, abs(n.z))) * iS.z; vec2 q = p.xy + p.z * vec2(.37, .29), e = vec2(.05, 0.); left = capLeft(q, t); vec2 g = vec2(capLeft(q + e.xy, t), capLeft(q + e.yx, t)) - left; p += n * (max(left - t, -t - .045) * k); n = normalize(n - vec3(g / e.x * k * max(n.z, 0.), 0.)); }
  #endif
  #if KIND == 0
    if (mat == FABRICM && aE.w > .861 && aE.w < .916) {      // aE.x: how loose; the valance of an awning, whose aE.x is taken, is quite loose
        vec3 n0 = n;
        int way = int(aE.w * 255. + .5) - 221; bool print = way < 8; float loose = aE.x; if (way < 0) { way = 5; loose = 1.; print = false; } else if (!print) way -= 8; vec2 o = normalize(p.xy - iP.xy + 1e-4); vec3 a = way == 0 ? vec3(c, s, 0.) : way == 1 ? vec3(-s, c, 0.) : way > 3 ? vec3(s, -c, 0.) : way == 2 ? vec3(0., 0., 1.) : vec3(o, 0.); if (way < 2 && a.x + .6 * a.y < 0.) a = -a;      // the two faces of a cloth may be two copies
        float v = length(uWind.xy) * (.55 + .9 * vnoise(vec2(WINDT * .4, dot(iP.xy, vec2(.31, .77))))), h = stirred(p, a, v); vec3 t = way == 2 ? vec3(1., 0., 0.) : vec3(-a.y, a.x, 0.), r = way == 2 ? vec3(0., 1., 0.) : vec3(0., 0., 1.);
        n = normalize(n - dot(n, a) * loose * ((stirred(p + t * .05, a, v) - h) * t + (stirred(p + r * .05, a, v) - h) * r) * 20.); if (print) p += n0 * loose * .010; if (way == 4) h = .5 * (h + sqrt(h * h + .0009)); p += (way == 2 ? a + .4 * vec3(o, 0.) : way == 3 ? a * .35 : a) * h * loose;
    #ifdef SHADOW
        if (uSunCol.w > 0.) p -= uSunDir.xyz * (way > 3 ? .06 : .20);      // cloth throws its shadow from a little behind itself, seen from the sun: the shadow lies where it lay, but a coarser copy, or the cloth as it hung some frames ago, does not darken the cloth itself in patches
    #endif
    }
  #endif
    if (uKind == 0 && mat == SIGNM && aE.w > .92 && aE.w < .96) {      // a lens of a traffic light (models.cpp): 1 green, 2 amber, 3 red, 4 the hand, 5 the walker. Which is lit area_traffic.cpp writes into the copy
        int e = int(aE.x * 255. + .5), sv = int(iE.x * 255. + .5), sp = int(iE.y * 255. + .5); bool on = e < 4 ? e == (sv > 0 ? sv : 3) : e == 4 ? sp < 2 : sp == 3; lens = on ? 1. : 0.; gone = !on && e > 3; }
    I = vec4(iS.x > 50. ? vec2(0.) : iS.xy, iS.w, dot(floor(iE.xyz * 255. + .5), vec3(1., 256., 65536.))); IC = iC; if ((aE.y > .1 || mat == VERDI) && uKind == 0) col.rgb *= iC.rgb;
    if (uKind > 0) col.rgb *= iC.rgb;
  #if KIND == 2
    if (mat == 41) {      // plants of the beds (src/flora.cpp); iC: the colour their leaves turn, and how light this one is; iE: how far its flowers have aged, -, how far the leaves have turned, share of the flowers that are open
        float id = aE.x, t = clamp(iE.z * 1.55 - id * .55, 0., 1.); IC = vec4(0); col.rgb = aC.rgb;
        if (max(uv.x, uv.y) < .25 && id < .998) p.z -= (p.z - iP.z) * .66 * smoothstep(.30, 1., iE.z) * (.55 + .45 * fract(id * 7.7));      // the stalks of a hosta go limp while its leaves turn
        if (uv.y > .5) { gone = id >= iE.w; col.rgb *= mix(vec3(1.), vec3(.84, .72, .62), clamp(iE.x * 1.8 - id * .8, 0., 1.)); } else { col.rgb = aC.rgb * (.76 + .48 * iC.w); if (id > .998) IC.w = 2.; /* the dark inside of a bush */ else IC = vec4(iC.rgb * (.66 + .30 * fract(id * 5.3)), t); } }      // how each leaf turns, from its rim: gbuffer.frag
    else if (mat < 3 || mat == 10) { gone = !seasonCard(mat, uv, IC, L, keep);
    #ifdef SPRIG
        gone = gone || !close || mat > 2 || (aE.w > .75 && aE.x > keep); uv = aUV; mat = 39; } if (false) {
    #else
        gone = gone || (close && mat < 3);
    #endif
        if (spray.z > -8.) { spray = vec3(spray.x * c - spray.y * s, spray.x * s + spray.y * c, spray.z); n = normalize(spray * clamp(dot(spray, normalize(uCam.xyz - p)) * 4., -1., 1.) + n * .5); } }      // the leaves of the trees; a spray is lit by the way it hangs, not by the way it is shown
    else if (mat == 11 || mat == 14) {      // shrubs that drop their leaves; 14 is the dark body inside, which only a bush in full leaf has
        IC = vec4(0); if (iE.x > 0.) { int was = mat; vec2 at = uv; gone = !seasonCard(mat, uv, IC, L, keep); if (was == 14) { mat = 14; uv = at; gone = iE.y < .8; if (IC.w > 8. || IC.w < -1.) IC.w = 0.; } } }
  #endif
#endif
#ifdef SHADOW
  #ifdef INST
    if (uKind == 1) p += n * max(0., .012 - aE.w * aE.w * .6);
  #endif
  #if KIND == 2
    vUV = uv; vMat = mat; vCa = mat < 3 || mat == 10 || (mat > 26 && mat < 33) ? keep : aE.w;
  #endif
    gl_Position = uLVP * vec4(p, 1.);
  #ifdef PRESS
    if (uLVP[0][3] == 0. && uLVP[1][3] == 0. && uLVP[2][3] == 0.) gl_Position.z = max(gl_Position.z, -1.);      // what stands nearer to the sun than a map reaches still throws its shadow (sunmaps.cpp); where the card can do that by itself it does
  #endif
  #if KIND == 0
    if (trueRoom(p, mat == PAINTM && aE.y > .99 ? SASHM : mat /* a sash in the colour of its copy */)) gl_Position = vec4(2., 2., 2., 1.);
  #endif
  #ifndef INST
    if ((uIn0.w > 0. || uIn1.w > 1.5) && aE.z < .002 && abs(aE.w * 255. - 254.) > .5 && mat != CITYWALL && !underside(aE) && all(greaterThan(p, uIn0.xyz)) && all(lessThan(p, uIn1.xyz))) gl_Position = vec4(2., 2., 2., 1.);      // nor does a lit set shade the true rooms while they are shown
  #endif
  #if defined(INST) && KIND == 3
    if (uCar > 0 && mat == RUBBERM && ln.z > .9 && L.z < .06) gl_Position = vec4(2., 2., 2., 1.);      // the dark patch painted on the road under a car (car.glsl) is no thing that could throw a shadow: it made a box of it
  #endif
#else
    float cov = 1.;
  #ifdef INST
    if (uKind == 1) {   // keep thin twigs at least about a pixel wide and fade their coverage instead of letting them alias
        float r = aE.w * aE.w * .6 * iS.z, z = max(.1, dot(p - uCam.xyz, vec3(-uView[0][2], -uView[1][2], -uView[2][2]))); float px = z / (uProj[1][1] * uRes.y * .5) * .62;
        if (r < px) { p += n * (px - r); cov = max(.12, r / px); }
    }
  #endif
  #ifndef INST
  #if defined(GROUND) && TIER > 0
    { uint e = aT.x >> 24u | aT.y >> 24u << 8u; uvec2 q = texelFetch(uSides, ivec2(e & 511u, e >> 9u), 0).xy; aEd = vec4(uvec4(q.x, q.x >> 16u, q.y, q.y >> 16u) & 65535u) / 65535.; }
  #endif
    vEd = edgeOf(aEd);
  #endif
    vP = p; vN = n; vUV = uv; vC = vec4(col.rgb, cov); vMat = mat; vE = aE;
#if defined(INST) && KIND == 1
    if (mat == PLASTIC) vE.y = left;
#endif
    if (lens >= 0.) vE.x = lens; float pl = place(p, n, mat);
  #if defined(FARV) || (defined(SHARE) && defined(GROUND))
    #ifdef SHARE
    if (uFar > 0)
    #endif
    { vec3 e = p - uCam.xyz; float l = length(e); p += e / l * min(.0002 * l, .05); }      // a little farther from the eye, but at the same place in the picture: what is fixed to the walls stays before them although a far wall may stand a hair farther out (src/distant.cpp)
  #endif
    gl_Position = seat(p + n * (dot(n, uCam.xyz - p) < 0. ? -4e-5 : 4e-5) * pl, pl);      // a place is .04 mm thick as well: within 5 m of the eye two steps of depth are less than what the map's coordinates are rounded by; stains lie .8 mm before their walls
  #ifdef INST
    vL = L; vI = I; vIC = IC;
  #if KIND == 2 && !defined(SPRIG)
    #ifdef VEIL
    vIC = iE;
    #endif
    if (uVeilV != 0. && (mat == 8 || mat == 9)) { float wide = (length(uCam.xyz - iP.xyz) - 10. * iS.z) * 2. / (uProj[1][1] * uRes.y * iS.z); bool all = wide > .0153, far = wide > .30;      // all: so far off that veil.frag draws all twigs of this tree: twigVeil() is 1 on the largest of its cards. far: a pixel there is wider than a hand, half the lines do
        if (uVeilV > 0. ? all : far == (uVeilV > -1.5)) gl_Position = vec4(2., 2., 2., 1.); }      // 1: the surfaces, -1: the haze but for the far trees, -2: the far ones
    #ifdef VEIL
    {   // Under a grey sky a warm grey brown on planes, no darker than the boughs they grow on; in the sun and over snow a pale grey tan, lighter on the side of the crown that the sun shines on
        int kind = int(iE.x * 255. + .5); vec3 tint = vC.rgb * vC.rgb * (vC.rgb * .3 + .7), up = vP - uCam.xyz; float dist = length(up), side = .5 + .5 * dot(normalize(vec3(p.xy - iP.xy, 2. * iS.z)), uSunDir.xyz), s = SUNNY; bool plane = kind == 1 || kind == 2;
        float bright = max(s, uFall.z); vec3 c = tint * (plane ? vec3(.275, .243, .222) : vec3(.158, .119, .100)); vec3 grey = plane ? dot(tint, vec3(.3, .6, .1)) * vec3(.60, .53, .45) /* the pale bark of the kind */ : c; c = mix(grey, mix(c, vec3(dot(c, vec3(.3, .6, .1))) * vec3(1.12, 1., .86) * (plane ? 1.25 : 1.9), .7), bright); c = mix(c, vec3(.72), .05 * uFall.z) /* a little snow: most falls through, the boughs carry it */;
        float lit = 1.; if (uSunCol.w > 0.) lit = .5 * (veilSun(p + uSunDir.xyz * 1.5) + veilSun(iP.xyz + vec3(0., 0., 5. * iS.z) + (p - iP.xyz) * .25 + uSunDir.xyz * 3. * iS.z));      // does the sun come here at all: once at this corner, once for the tree as a whole, both a little towards the sun, clear of its own twigs. In the shade of the houses the haze shone sandy yellow
        c *= vE.z * (uSkySH[0].rgb * .8 + uSunCol.rgb * (uSunCol.w * lit * mix(.32, mix(.12, .62, side * side), s)));      // light from all sides; of the sun a good part, its neighbours stand before it
        c = max(c, uFogCol.rgb * vec3(1., .90, .80) * (.032 * smoothstep(65., 25., dist) * smoothstep(.12, .45, up.z / dist)));      // where several crowns lie behind each other close by, their sum comes to this and not to black
        float dh = (vP.z - uCam.z) * uFog.y, f = 1. - exp(-uFog.x * dist * exp(-max(uCam.z - uFog.z, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.)); vC.rgb = c * (1. - f); vN = uFogCol.rgb * f; }      // worked out for the corners: a haze changes slowly
    #endif
  #endif
  #ifdef SPRIG
    vI.rgb = pow(aC.rgb, vec3(2.2)); vE = vec4(aE.x, cE.y, cE.z, aE.w);
  #endif
  #if KIND == 2
    vC.a = keep;
  #else
    vYaw = yw;
  #endif
  #if KIND == 3
    vLN = ln; vNow = vWas = vec4(0.);
    if (uCar > 0 && gone_ > 0.) { vec2 f = vec2(yw.y, -yw.x); float back = gone_, turn = gone_ * tan(steer) / max(ax.y - ax.x, 1.); vec2 r = p.xy - iP.xy; vec3 was = vec3(iP.xy - f * back + vec2(r.x + r.y * turn, r.y - r.x * turn), p.z); vNow = uCurVP * vec4(p, 1.); vWas = uPrevVP * vec4(was, 1.); }
  #endif
  #endif
#endif
#ifndef SHADOW
  #ifndef CLEARPANES      // the clear panes that take the place of the dark ones stay
    if (trueRoom(p, mat == PAINTM && aE.y > .99 ? SASHM : mat /* a sash in the colour of its copy */)) gl_Position = vec4(2., 2., 2., 1.);
  #endif
    bool within = uIn0.w > 0. && all(greaterThan(p, uIn0.xyz)) && all(lessThan(p, uIn1.xyz)); if (within && (mat == GLASS || mat == CURTAIN || mat == LITROOM)) gl_Position = vec4(2., 2., 2., 1.);
  #ifndef INST
    bool shown = uIn1.w > 1.5 && all(greaterThan(p, uIn0.xyz)) && all(lessThan(p, uIn1.xyz)); if ((within || shown) && aE.z < .002 && abs(aE.w * 255. - 254.) > .5 && mat != CITYWALL && !underside(aE)) gl_Position = vec4(2., 2., 2., 1.);      // what stands lit behind glass for those outside (it carries its own light, see gbuffer.frag): within, the interior stands in its place; 254 what is seen beside a true room and stays (the bays beside Pupin's doors)
  #endif
#endif
#ifdef INST
    if (gone) gl_Position = vec4(2., 2., 2., 1.);      // a card without leaves: no surface
#endif
}
