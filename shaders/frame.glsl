// TIER: the kind of device (src/quality.h), 0 a telephone, 1 an ordinary computer, 2 a strong one; SMN: texels along each side of a shadow map.
layout(std140) uniform Frame {
    mat4 uVP, uInvVP, uPrevVP, uCurVP, uView, uProj;
    mat4 uShadow[15];      // 0 to 4 the five maps round the eye; 5 to 8 the nearest four once more for another place of the sun, 9 to 13 what moves in each and 14 the crowns in the wind of the second, for the sun as it stands (only while the clock runs: uCascade.y)
    vec4 uCam, uRes, uSunDir, uSunCol;
    vec4 uSkySH[9];
    vec4 uV0a, uV0b, uV1a, uV1b;
    vec4 uFog, uFogCol, uMisc, uMisc2, uCascade, uJit, uGrid, uYear;
    vec4 uMoon, uDisc, uBounceK, uHour;      // moon: direction, brightness; the sun's disc as it is seen, w: how far earth stands in for the sky below the horizon; what the baked bounce light is multiplied by; hour: level the lamps are switched by, light of lit rooms, LODB, 1 = any hour (daylight.cpp)
    vec4 uSunWay;      // a sun under way (sunmaps.cpp): share of the pixels that read map 5, 6, 7, 8 instead of 0, 1, 2, 3
    vec4 uWrap[9], uHeld[9], uMove[5];      // of each shadow map: where the corner of its square lies in its texture, metres a texel, a layer with crowns in the wind (0: none); from where to where in the square it may be read; where what moves lies (corner, share of the side, layer; 0: nothing there). uCascade.x: the share of the square over which a map passes into the next (sunmaps.cpp)
    vec4 uFall, uWind;      // fall.cpp: rain and snowfall in mm of water an hour, lying snow 0..1 and its depth in m; velocity of the wind in m/s, how far it bends things (1: a light breeze), seconds it has blown (runs faster in a storm)
    vec4 uSkyP[5];      // the sky of any hour as light (daylight.cpp): brightness by height a + b z + c z z (w: in use), the bright part round the sun (light on a surface facing it), its direction and how far shadows tell where it is hidden
    vec4 uIn0, uIn1;      // the building the eye is in (inside.cpp), its corners; w of the first: over 0 if it is in one, 1 by day and at night the strength of its lamps in the units of the picture, by which limits against sparks have to grow. Its panes are left out, so that one sees out through them
    vec4 uRoom[6];      // the largest of its rooms in sight, two corners each; w of the first: how many. No bough of a street tree reaches into them
    vec4 uWinLo, uWinHi, uWin[64];      // windows of buildings nearby behind which the true room is drawn (inside.cpp): box round all, w of the first: how many vectors, of the second: Renderer::going; two each: place and half breadth, direction (longer than 1 by how far its panes reach past it) and height, depth. Their dark panes are left out, clear ones are drawn over the lit picture
    vec4 uGone[5];      // what stands between the camera and the player and is not drawn (Renderer::clearWay): the player's chest and one over how deep it lies, 0: nothing goes; then up to four people, where they stand and how far they are gone
};
// A picture may be drawn with fewer pixels than it is shown with; taa.frag then puts it together from the pixels of many frames (render.cpp, resize). Surfaces are given the detail of the picture that is shown:
#define PIXH uJit.z      // its height in pixels
#define LODB uHour.z      // log2 of drawn pixels per shown pixel, 0 at full scale
#ifdef SURFACE
#define dFdx(x) (dFdx(x) * uJit.w)
#define dFdy(x) (dFdy(x) * uJit.w)
#define fwidth(x) (fwidth(x) * uJit.w)
#define texture(s, c) texture(s, c, LODB)
#ifdef NO_ANISO
#define textureGrad(s, c, x, y) textureLod(s, c, .5 * log2(max(max(dot(x, x), dot(y, y)) * float(textureSize(s, 0).x * textureSize(s, 0).x), 1.)))
#endif
#endif
// A program of the still world carries the code of a few materials only (src/matclass.cpp). CM0 to CM3: one bit for each material it can meet; CFA, CFN: the flags (world.cpp) that any and that every one of them
// has; CBOND: 0 none of them is brickwork, 2 all are; CDEEP: some have relief; CCUT: some corner here is cut; CSWAP: borders where one ground creeps over another. What is known not to come is false for the compiler.
#ifdef CM0
#define HAS(X) ((((X) < 32 ? CM0 : (X) < 64 ? CM1 : (X) < 96 ? CM2 : CM3) >> uint((X) & 31) & 1u) != 0u)
#define FLAG(b) ((CFA & (b)) != 0 && ((CFN & (b)) != 0 || (flags & (b)) != 0))
#else
#define HAS(X) true
#define FLAG(b) ((flags & (b)) != 0)
#define CBOND 1
#define CDEEP 1
#define CCUT 1
#define CSWAP 1
#endif
// DMIN: nothing this program draws is nearer than that (renderer: still world in bands from 45 and 90 m). What is only done close by is then struck out while compiling.
#ifndef DMIN
#define DMIN 0
#endif
// Through a long lens (zoom) things are treated as if one stood nearer by as much, so that fine wear shows; 1.664: the 62 degrees one walks with. src/render.cpp chooses the programs by the same measure.
#define NEARER min(1., 1.664 / uProj[1][1])
#if TIER < 1
#define UPTO(d) (dist < d)      // a telephone draws near and far with one program, the one of the farthest band (stillProg in render.cpp): there DMIN only says that there is no relief
#else
#define UPTO(d) (float(DMIN) < d && dist < d)
#endif
#define IS(X) (HAS(X) && mat == (X))      // for the material of the surface itself; what lies beyond a border is asked for with ==
#define ISM(X) (HAS(X) && m == (X))
#define TIME uCam.w
#define RAIN uFall.x
#define SNOWFALL uFall.y
#define SNOW uFall.z
#define SWAY uWind.z
#define WINDT uWind.w
#define FRAME uMisc.x
#define WET uMisc.y
#define LAMPS uMisc.z
#define LITFRAC uMisc.w
#define SUNNY smoothstep(3., 25., uSunCol.g)      // how much of a sun there is: uSunCol.w is 1 even when it only glimmers through the clouds
#define SEASON uYear.y      // leaves: 0 bare, 1 full; x day / 365, z autumn 0 green .. 1 turned .. 2 fallen, w blossom (moment.h)
#define LATE smoothstep(.6575, .734, uYear.x)      // the tired crowns of the end of summer: 0 until the end of August, 1 from 25 September on (film of September)
#define INTERIOR uMisc2.w
#define SWITCH uHour.x
#define ROOMS uHour.y
const float PI = 3.14159265;
float sat(float x) { return clamp(x, 0., 1.); }
vec3 sat3(vec3 x) { return clamp(x, 0., 1.); }
float hash11(float p) { p = fract(p * .1031); p *= p + 33.33; p *= p + p; return fract(p); }
float hash12(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash22(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
vec3 hash33(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
// hash12 of the four corners at once: they share their sums, which is half the arithmetic
#ifdef NO_NOISE
float vnoise(vec2 p) { return .5; }      // NO_...: parts left out by the speed test (bench.cpp), never otherwise
#elif defined(NOISEMAP)
uniform sampler2D uNoise;      // the same noise read from a sheet of 256 x 256 chance numbers: one look instead of thirty sums, and the surface shader asks for it a hundred times
float vnoise(vec2 p) { vec2 i = floor(p), f = p - i; return textureLod(uNoise, (i + f * f * (3. - 2. * f) + .5) * (1. / 256.), 0.).r; }
#else
float vnoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); vec2 a = fract(vec2(i.x, i.x + 1.) * .1031), b = fract(vec2(i.y, i.y + 1.) * .1031); vec4 A = a.xyxy, B = b.xxyy, D = A * (A + 2. * B + 66.66) + B * 33.33; A += D; vec4 h = fract((A + B + D) * A); vec2 g = mix(h.xy, h.zw, f.y); return mix(g.x, g.y, f.x); }
#endif
vec2 octEnc(vec3 n) { n /= abs(n.x) + abs(n.y) + abs(n.z); vec2 e = n.z >= 0. ? n.xy : (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.); return e * .5 + .5; }
vec3 octDec(vec2 e) { e = e * 2. - 1.; vec3 n = vec3(e, 1. - abs(e.x) - abs(e.y)); float t = max(-n.z, 0.); n.xy += vec2(n.x >= 0. ? -t : t, n.y >= 0. ? -t : t); return normalize(n); }
vec3 worldPos(vec2 uv, float d) { vec4 p = uInvVP * vec4(vec3(uv, d) * 2. - 1., 1.); return p.xyz / p.w; }
#ifdef FADES      // bodies and leaves (Renderer::make)
bool goes(float k) { return fract(ign(gl_FragCoord.xy) + mod(FRAME, 64.) * .618034) < k; }      // pixel by pixel
bool leafGoes(vec3 p, float k) { vec3 a = uGone[0].xyz - uCam.xyz, b = p - uCam.xyz; return uGone[0].w > 0. && gl_FragCoord.w > uGone[0].w && goes(smoothstep(.85, .45, length(b - a * clamp(dot(a, b) / dot(a, a), 0., 1.)) * k)); }
bool bodyGoes() { if (uWinHi.w + uGone[1].w <= 0.) return false; vec2 p = worldPos(gl_FragCoord.xy * uRes.zw, gl_FragCoord.z).xy; float own = distance(p, uGone[0].xy); if (own < .75 && goes(uWinHi.w)) return true; for (int k = 1; k < 5; k++) { float d = distance(p, uGone[k].xy); if (d < .6 && d < own && goes(uGone[k].w)) return true; } return false; }
#endif
// Where a point falls in the picture. Reckoned from the eye: with the map's own coordinates, which run to hundreds of metres, the products are rounded so coarsely that depth is wrong by 2 mm at 10 m and 2 cm at
// 100 m, and everything thin on a wall flickers. `lift`: so many places it is drawn before what lies in the same plane (ties.cpp), each two steps of the depth buffer.
vec4 seat(vec3 p, float lift) {
#ifdef OLDSEAT
    return uVP * vec4(p, 1.);
#endif
    vec4 c = uVP * vec4(p - uCam.xyz, 0.); c.z = uProj[3][2] - (uProj[2][2] + 2.4e-7 * lift) * c.w; return c; }
float linZ(float d) { float a = uProj[2][2], b = uProj[3][2]; return b / (d * 2. - 1. + a); }
// sky panorama: azimuth x elevation, with elevation resolution concentrated at the horizon
vec2 skyUV(vec3 d) { return vec2(atan(d.y, d.x) / (2. * PI) + .5, sqrt(max(asin(clamp(d.z, 0., 1.)) / (PI * .5), 0.))); }
// What moves by itself (people, cars) writes this into the third target instead of light of its own: how far it went on the screen since the last frame, where it was given by its clip position with uCurVP and uPrevVP, and how much sun it may take. light.frag and taa.frag know it by the fourth value below zero.
vec4 moved(vec4 now, vec4 was, float sun) { return vec4(now.xy / now.w - was.xy / was.w, 0., -1. - sun); }
