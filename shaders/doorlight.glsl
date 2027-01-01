// The light at the page's door (web/ownhead/look.js): one soft bright day, sun behind thin cloud ahead and to the left, given by a few formulas under the names that skinlight.glsl asks for on the campus (gi.glsl, light.frag), so that its main() stays whole.
// tools/person/own/look.py puts brdf() and contact() of light.frag behind this file. Unit: the light of the whole sky on a level place is 1.
uniform sampler2D uG0, uG1, uG2, uDepth, uAO; uniform highp sampler2D uSM; in vec2 vUV; float gSun = 0.;
#define POROUS .5
#define NEAR 6.
#define MORE 10
#define EDGE 6
struct GI { float a0; vec3 a1; vec3 b0; vec3 d; };
GI giNear(vec3 P, vec3 N) { GI g; g.a0 = .5; g.a1 = vec3(0., 0., .5); g.b0 = vec3(.115, .108, .098); g.d = vec3(0., 0., -.9); return g; }
float lobeSeen(GI g) { return 1.; }
const vec3 WINDOW = vec3(.759, .121, .640);      // where the soft light comes from: a large window in front of the face and above it, so that cheeks and temples fall into shade towards the sides, by about a third; light from all round made faces look wide and puffy
const vec3 FILL = vec3(.933, 0., -.36);      // and what a light wall or a table gives back from the front and a little from below: without it the cheeks stood a tenth to a third under the skin of the file, and redder
vec3 skyMean(GI g, vec3 n) { return vec3(.86, .94, 1.05) * (.60 + .22 * n.z + .12 * dot(n, WINDOW)); }
vec3 giE(GI g, vec3 n, float seen) { return skyMean(g, n) * sat(g.a0 + .5 * n.z) + g.b0 * 2.4 * (1. - .55 * n.z) * .50 + vec3(.38, .36, .33) * max(0., (dot(n, WINDOW) + .55) / 1.55) + vec3(.29, .30, .315) * max(0., (dot(n, FILL) + .6) / 1.6); }
vec3 giE(GI g, vec3 n) { return giE(g, n, 1.); }
vec3 skyL(vec3 d, float lod) { float s = sat(dot(d, uSunDir.xyz)), z = max(d.z, 0.); vec3 c = vec3(.80, .89, 1.02) * (.72 + .42 * z) + vec3(1.5, 1.4, 1.25) * pow(s, 14.) + vec3(.5, .47, .42) * s * s * s; return mix(vec3(.24, .225, .20), c, smoothstep(-.03, .10 + .02 * lod, d.z)); }
vec3 skyShed(vec3 c) { return c; }
bool haveBounce(vec4 a) { return a.g + a.b + a.a > 1e-6 || a.r > .97; }
vec2 chance() { float f = mod(FRAME, 4096.); return fract(vec2(ign(gl_FragCoord.xy) + f * .7648349, hash12(gl_FragCoord.xy + 3.) + f * .1383266)); }
float sunShadow(vec3 P, vec3 N, float z, vec2 rnd, int most) {      // one map round the head or the whole figure; the cloud makes the sun three degrees wide
    vec3 u = (uShadow[0] * vec4(P + uSunDir.xyz * .002 + N * .0015, 1.)).xyz * .5 + .5; if (any(lessThan(u.xy, vec2(.01))) || any(greaterThan(u.xy, vec2(.99)))) return 1.; float s = 0., tx = uCascade.x, range = uMisc2.z;
    float far = 0., k = 0.; for (int i = 0; i < 6; i++) { float a = float(i) * 2.39996 + rnd.x * 6.2832, r = sqrt((float(i) + rnd.y) / 6.) * .014; float g = (u.z - textureLod(uSM, u.xy + vec2(cos(a), sin(a)) * r / (tx * SMN), 0.).r) * range; if (g > .002) far += g, k++; } if (k < .5) return 1.; float w = clamp(far / k * .055, tx * .8, .014);
    for (int i = 0; i < most; i++) { float a = float(i) * 2.39996 + rnd.y * 6.2832, r = sqrt((float(i) + rnd.x) / float(most)) * w; s += step((u.z - textureLod(uSM, u.xy + vec2(cos(a), sin(a)) * r / (tx * SMN), 0.).r) * range, .0015 + r * 1.2); } return s / float(most);
}
vec3 floods(vec3 P, vec3 N) { return vec3(0.); }
vec3 lampsFar(vec3 P, vec3 N) { return vec3(0.); }
vec3 lampLight(vec3 P, vec3 N, vec3 V, vec3 alb, vec3 T, vec3 f0, float a, float metal, int cls, bool crown, float ao, float rnd) { return vec3(0.); }
