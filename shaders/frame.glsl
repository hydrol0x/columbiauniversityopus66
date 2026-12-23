layout(std140) uniform Frame {
    mat4 uVP, uInvVP, uPrevVP, uCurVP, uView, uProj;
    mat4 uShadow[4];
    vec4 uCam, uRes, uSunDir, uSunCol;
    vec4 uSkySH[9];
    vec4 uV0a, uV0b, uV1a, uV1b;
    vec4 uFog, uFogCol, uMisc, uMisc2, uCascade, uJit, uGrid, uYear;
    vec4 uMoon, uDisc, uBounceK, uHour;      // moon: direction, brightness; the sun's disc as it is seen; what the baked bounce light is multiplied by; hour: level the lamps are switched by, light of lit rooms, free, 1 = any hour (daylight.cpp)
    vec4 uWrap[4];      // xy: where the corner of each shadow map's square lies in its texture
};
#define TIME uCam.w
#define FRAME uMisc.x
#define WET uMisc.y
#define LAMPS uMisc.z
#define LITFRAC uMisc.w
#define SEASON uYear.y      // leaves: 0 bare, 1 full; x day / 365, z autumn 0 green .. 1 turned .. 2 fallen, w blossom (moment.h)
#define INTERIOR uMisc2.w
#define SWITCH uHour.x
#define ROOMS uHour.y
const float PI = 3.14159265;
float sat(float x) { return clamp(x, 0., 1.); }
vec3 sat3(vec3 x) { return clamp(x, 0., 1.); }
float hash11(float p) { p = fract(p * .1031); p *= p + 33.33; p *= p + p; return fract(p); }
float hash12(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash22(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float vnoise(vec2 p) {      // between hash12() of the four corners, taken all at once: neighbours share half of the work
    vec2 i = floor(p), f = p - i; vec4 q = fract(vec4(i, i + 1.) * .1031), r = q + 33.33, x = q.xzxz, d = vec4(dot(q.xyx, r.yxx), dot(q.zyz, r.yzz), dot(q.xwx, r.wxx), dot(q.zwz, r.wzz)), u = x + d, h = fract((u + (q.yyww + d)) * u);
    f = f * f * (3. - 2. * f); vec2 g = mix(h.xz, h.yw, f.x); return mix(g.x, g.y, f.y);
}
vec2 octEnc(vec3 n) { n /= abs(n.x) + abs(n.y) + abs(n.z); vec2 e = n.z >= 0. ? n.xy : (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.); return e * .5 + .5; }
vec3 octDec(vec2 e) { e = e * 2. - 1.; vec3 n = vec3(e, 1. - abs(e.x) - abs(e.y)); float t = max(-n.z, 0.); n.xy += vec2(n.x >= 0. ? -t : t, n.y >= 0. ? -t : t); return normalize(n); }
vec3 worldPos(vec2 uv, float d) { vec4 p = uInvVP * vec4(vec3(uv, d) * 2. - 1., 1.); return p.xyz / p.w; }
float linZ(float d) { float a = uProj[2][2], b = uProj[3][2]; return b / (d * 2. - 1. + a); }
// sky panorama: azimuth x elevation, with elevation resolution concentrated at the horizon
vec2 skyUV(vec3 d) { return vec2(atan(d.y, d.x) / (2. * PI) + .5, sqrt(max(asin(clamp(d.z, 0., 1.)) / (PI * .5), 0.))); }
