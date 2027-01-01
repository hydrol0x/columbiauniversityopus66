// Clear glass, drawn twice over the lit picture: first what it lets through (multiplied), then what it reflects (added).
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; in vec4 vE; layout(location = 0) out vec4 o;
#ifdef PANES      // the compiler of Direct3D (matclass.cpp, shares) needs minutes for all this: 0 what every kind lets through; then what they reflect, 1 hung units, 2 doors, 3 plain panes, 4 wire cloth, nets and films
const int uPass = PANES > 0 ? 1 : 0;
#define KNOWN(k) (PANES == 0 || PANES == (k))
#else
uniform int uPass;
#define KNOWN(k) true
#endif
uniform int uTrees; uniform vec4 uTree[8];
#if !defined(PANES) || PANES == 3
#include "roompane.glsl"      // the room one stands in, mirrored
#define ROOMPANE
#endif
#include "gi.glsl"
#include "trace.glsl"
// a bare tree seen edge on: folded branches, seven forks, stirred by noise so that the halves differ. p in units of the tree's height, px = size of a pixel
float bareTree(vec2 p, float seed, float px) {
    if (abs(p.x) > .75 || p.y < 0. || p.y > 1.15) return 0.;
    float c = 0., l = .30, w = .016, k = 1.; p.x += (vnoise(p * 5. + seed) - .5) * .10 * p.y; p.y += (vnoise(p * 6. + seed + 9.) - .5) * .06;
    for (int i = 0; i < 8; i++) { float d = length(vec2(p.x, p.y - clamp(p.y, 0., l))); float a = w * (1. - .35 * sat(p.y / l)); c = max(c, sat((a - d) * k / px + .5) * sat(a * k / px * 2.5)); p.y -= l; float s = sign(p.x); p.x = abs(p.x); float t = .42 + .22 * hash12(vec2(seed + 3., float(i) * 2. + s)); float cs = cos(t), sn = sin(t); p = vec2(cs * p.x - sn * p.y, sn * p.x + cs * p.y); l *= .76; w *= .62; }
    return c;
}
#include "grime.glsl"
// Dirt on the pane (grime.glsl) and the daylight it throws back. un: a hung unit, whose vUV runs from -1 to 1
vec3 gRain = vec3(0);
float dirtOn(vec3 N, float nv, float dist, bool un, float old) {
    if (dist > 70. || abs(N.z) > .5) return 0.; vec3 T = normalize(vec3(-N.y, N.x, 0.)); float px = dist * 1.1 / PIXH / max(nv, .15), id = 0., sill = 9.; vec2 p, S = vec2(0.);
    if (un) { vec2 a = dFdx(vUV), b = dFdy(vUV); vec3 A = dFdx(vP), B = dFdy(vP); float D = a.x * b.y - a.y * b.x; if (abs(D) > 1e-12) S = 2. * vec2(length(A * b.y - B * a.y), length(B * a.x - A * b.x)) / abs(D); p = (vUV * .5 + .5) * S; id = dot(floor(vE.xyz * 255. + .5), vec3(1., 3.7, 7.1)); }
    else if (vE.w > .005) { S = paneSize(vE.xy); p = vUV; sill = vE.z * 10.2; id = floor(vP.z - p.y + .213) + dot(floor(vP.xy - T.xy * p.x + .5), vec2(3.1, 7.7)); }
    else p = vec2(dot(vP.xy, T.xy), vP.z);
    if (RAIN > 0. && dist < (uPass == 0 ? 10. : 25.)) gRain = rainOn(p, S.y > 0. ? S.y - p.y : 1., id, RAIN, TIME, px);
    gGrubby.x = smoothstep(68., 46., dist);
    if (uPass == 0) px = max(px, .0199);      // what it takes from the light that comes through: the film alone, its marks show by the light they throw back
    return 1. - pow(1. - (1. - .7 * sat(RAIN)) * (1. - gRain.z) * grime(p, S, .010, sill, id, old, px), 1. / max(nv, .3));
}
vec3 dirtLit(float c, vec3 N, float dist) { if (c < .0001) return vec3(0); vec3 E = giE(giFetch(vP + N * .9), N); float nl = dot(N, uSunDir.xyz); if (nl > 0. && uSunCol.w > 0. && sunny(vP + N * .1, N)) E += uSunCol.rgb * nl / PI; return vec3(.36, .34, .30) * c * E; }
// A hung unit of coated double glass (vE.w = 1): vE.xy how it leans, vE.z how it bulges (two sheets with a sealed space between them follow the weather), vUV -1..1 across it.
// Reflectance: measured on the Northwest Corner's wall in the film of December 2021, panes that mirror the sky against neighbours of the same kind that mirror Pupin.
const vec3 UNIT_F = vec3(.024, .084, .120);
void unitPane(vec3 V, vec3 N0) {
    vec3 T = normalize(vec3(-N0.y, N0.x, 0.)), B = cross(N0, T); vec2 lean = (vE.xy * 255. - 128.) / 127. * .0125, q = vUV; float bow = (vE.z * 255. - 128.) / 127. * .0070; vec2 id = floor(vE.xy * 255. + .5); float dist = length(uCam.xyz - vP);
    lean += q * bow + (vec2(vnoise(q * 2.1 + id), vnoise(q * 2.1 + id.yx + 31.)) - .5) * .0014; vec3 N = normalize(N0 + T * lean.x + B * lean.y); float c = pow(1. - sat(dot(N0, V)), 3.6); float over = smoothstep(-.03, .12, V.z); vec3 f0 = mix(UNIT_F, vec3(.034, .086, .070), over), F = f0 + (1. - f0) * c;      // seen from above, where it mirrors street and roofs, the wall is sea green, not blue (drone1 178, drone2 262, 304, 324)
    float dirt = dirtOn(N0, sat(dot(N0, V)), dist, true, .55); F *= 1. - dirt; N = normalize(N + T * gRain.x + B * gRain.y); if (uPass == 0) { o = vec4(vC.rgb * vC.rgb * mix(vec3(1.), vec3(1.12, 1.02, .82), over) * (1. - F) * (1. - dirt) * (1. - .55 * gRain.z), 1.); return; }
    vec3 R = reflect(-V, N), sky; bool hit; float far; vec3 col = mirrorTrace(vP, N0, R, dist, hit, sky, far); col = lampsIn(col, vP, R, hit ? far : 1e4, dist); o = vec4(min(col * F + skyE(vec3(0, 0, 1)) * mix(vec3(.004, .017, .023), vec3(.007, .018, .013), over) * step(59.3, vP.z) + dirtLit(dirt, N0, dist), vec3(4000.)), 1.);      // and a film of blue-green from the coating, which shows where nothing bright stands behind the glass or before it
}
// Wire cloth in a railing (vE.w = 2, vUV in metres): square, a wire every 8.2 mm as the film's own moire gives it (sept 800, 1010), 1.3 mm thick. Every wire is averaged exactly over the pixel, so that from
// afar an even veil is left and nothing shimmers; seen aslant the round wires close up as real ones do.
float wires(float x, float w, float f) { const float P = .0082; vec2 q = (vec2(x) + vec2(.5, -.5) * f) / P, i = floor(q) * w + min(fract(q) * P, vec2(w)); return (i.x - i.y) / f; }
void wireCloth(vec3 V, vec3 N) {
    float nv = max(abs(dot(N, V)), .02); vec3 Z = vec3(0, 0, 1), T = normalize(cross(Z, N)); vec2 f = max(fwidth(vUV), vec2(1e-4)), c = nv / vec2(length(V - Z * V.z), length(V - T * dot(V, T))), w = min(vec2(.0013) / max(c, vec2(.05)), vec2(.0082));
    vec2 a = vec2(wires(vUV.x, w.x, f.x), wires(vUV.y, w.y, f.y)); float k = 1. - (1. - a.x) * (1. - a.y); if (uPass == 0) { o = vec4(vec3(1. - k), 1.); return; }
    vec3 E = giE(giFetch(vP + N * .5), N); float nl = dot(N, uSunDir.xyz); if (uSunCol.w > 0. && sunny(vP + N * .1, N)) E += uSunCol.rgb * (max(nl, 0.) * .7 + .18) / PI; o = vec4(vC.rgb * vC.rgb * E * k, 1.);
}
// White film behind the pane of the computer scientists' windows (vE.w = 4, vUV in metres from its lower left corner): rows of small 0 and 1 are cut out of it, 61 mm from row to row (feb21 726, kid 1178). What stands
// behind is seen clear through the figures and dimly through the film. From afar a figure turns into its own mean, then a row into the mean of all, so that nothing flickers.
// vC: how white the film is, vE.xy: size, vE.z: light of a lamplit room that shines through it
const float ROW = .061, CAP = .041, ADV = .0268;      // height of a row and of a figure, and from one figure to the next
float figure(vec2 p, bool one) {      // distance to the edge of a stroke, p from the middle of the figure
    if (one) { float s = max(abs(p.x - .0022) - .0029, abs(p.y) - CAP * .5); vec2 a = vec2(.0010, .0185), b = vec2(-.0068, .0118), d = b - a; float t = sat(dot(p - a, d) / dot(d, d)); return min(s, length(p - a - d * t) - .0026); }
    vec2 q = abs(p); const float R = .0102, H = CAP * .5; float o = length(vec2(q.x, max(q.y - (H - R), 0.))) - R; return abs(o + .0027) - .0027;
}
float cutOut(vec2 p, vec2 S, float seed, vec2 f) {
    float n = floor(S.y / ROW), y = (p.y - .5 * (S.y - n * ROW)) / ROW, row = floor(y); vec2 lo = vec2(y - .5 * f.y / ROW, y + .5 * f.y / ROW), w = floor(lo) * (CAP / ROW) + clamp(fract(lo) - .5 + .5 * CAP / ROW, 0., CAP / ROW); float band = (w.y - w.x) / max(lo.y - lo.x, 1e-4), in1 = step(0., row) * step(row, n - 1.);      // share of the pixel that lies in a row, worked out exactly
    float x = (p.x + hash11(row * 1.7 + seed) * .4) / ADV, id = floor(x); bool one = hash12(vec2(id + 7., row * 3.1 + seed)) > .5; float px = max(f.x, f.y), own = one ? .30 : .44, mean = mix(own, .37, smoothstep(.0045, .015, f.x)), far = smoothstep(.0028, .0062, px); float d = 1.; if (far < 1.) d = figure(vec2((x - id - .5) * ADV, (y - row - .5) * ROW), one);
    return in1 * mix(sat(.5 - d / max(px, 1e-5)) * step(d, .5), mean * band, far);
}
void numberFilm(vec3 V, vec3 N) {
    vec2 S = paneSize(vE.xy), p = vUV, f = max(fwidth(vUV), vec2(1e-5)); vec3 T = normalize(vec3(-N.y, N.x, 0.)); float seed = fract(floor(dot(vP.xy, T.xy) - p.x + .5) * .173) * 57., px = max(f.x, f.y); vec2 e2 = min(p, S - p); float e = min(e2.x, e2.y);
    float open = cutOut(p, S, seed, f), rim = smoothstep(.0012, .0042 + px, e + .0014 * vnoise(p * 210.)); if (px < .003) {      // here and there a bubble under it, a scratch
        vec2 c = p / .31 + seed, i = floor(c), h = hash22(i), g = hash22(i + 31.), q = (c - i - .15 - .7 * h) * .31; float k = sat(1.6 - px * 500.), r = .0018 + .0052 * g.x * g.x, d = length(q * vec2(1., .8 + .4 * g.y)); if (g.y < .42) rim *= 1. + k * (.30 * smoothstep(.0011, .0, abs(d - r)) - .16 * smoothstep(r, r * .5, d));
        if (h.x > .72) { float a = h.y * 6.283, v = q.x * cos(a) + q.y * sin(a), u = q.y * cos(a) - q.x * sin(a) + .003 * sin(v * 40.); open = max(open, k * .8 * sat((.0003 + .5 * px - abs(u)) / px) * min(1., .0006 / px) * smoothstep(.045, .02, abs(v)) * step(.42, vnoise(vec2(v * 160., h.x * 90.)))); } }
    float film = sat(1. - open) * rim, tone = .95 + .10 * vnoise(p * 1.4 + seed) + .05 * (vnoise(vec2(p.x * 9., p.y * .7) + seed) - .5); vec3 white = vC.rgb * vC.rgb * tone; float hold = .16 + .62 * dot(white, vec3(.33));      // a thin film scatters little and lets most of it pass
    if (uPass == 0) { o = vec4(mix(vec3(.17, .29, .60) * rim + vec3(.80, .83, .82) * (1. - rim), vec3(1. - hold) * .82, sat(film)), 1.); return; }
    vec3 E = giE(giFetch(vP + N * .5), N); float nl = dot(N, uSunDir.xyz); if (nl > 0. && uSunCol.w > 0. && sunny(vP + N * .1, N)) E += uSunCol.rgb * nl / PI;
    vec3 blue = vec3(.022, .062, .185) * (.55 + 1.3 * dot(white, vec3(.33))) * sat(open) * rim;      // the figures are printed in a clear blue (the owner), the sheet between them is white: from afar a grey veil with a breath of blue
    o = vec4((white * film + blue) * (E + vec3(1., .82, .58) * vE.z * vE.z * (2.6 + LAMPS * 680.)), 1.);
}
#include "netting.glsl"
uniform float uLeaf;      // 1: the pane of a door that stands open (InsideArt::windows)
void paneOf() {
    gStill = uLeaf > .5;
    if (abs(vE.w * 255. - 4.) < .5) { if (!KNOWN(4)) discard; vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (KNOWN(4)) numberFilm(V, dot(N, V) < 0. ? -N : N); return; }
    if (abs(vE.w * 255. - 5.) < .5) { if (!KNOWN(4)) discard; vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (KNOWN(4)) netCloth(V, dot(N, V) < 0. ? -N : N); return; }
    if (abs(vE.w * 255. - 6.) < .5) { if (!KNOWN(2)) discard; vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (KNOWN(2)) doorGlass(V, dot(N, V) < 0. ? -N : N); return; }
    if (abs(vE.w * 255. - 2.) < .5) { if (!KNOWN(4)) discard; vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (KNOWN(4)) wireCloth(V, dot(N, V) < 0. ? -N : N); return; }
    if (abs(vE.w * 255. - 1.) < .5) { if (!KNOWN(1)) discard; vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (KNOWN(1)) unitPane(V, dot(N, V) < 0. ? -N : N); return; }
    if (!KNOWN(3)) discard; if (KNOWN(3)) {
    vec3 V = normalize(uCam.xyz - vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V)); bool coat = vC.g > vC.b, rail = vC.r > vC.g && vC.b > vC.g && vC.r < vC.g + .01; float teal = smoothstep(.10, .12, vC.b - vC.r), F = coat ? .056 : .046 + teal * .42 * (vC.b - vC.r - .10); F += (1. - F) * pow(1. - nv, mix(3.6, 5., teal)) * (1. - .7 * teal); if (rail) F = min(F, .30);     // the hall's glass is coated and green, other panes are plain
    float dist = length(uCam.xyz - vP), dirt = dirtOn(N, nv, dist * NEARER, false, rail ? 1.5 : coat ? .6 : .55 + 1.1 * teal); if (rail && dist < 40.) { vec2 p = vE.w > .005 ? vUV : vec2(dot(vP.xy, normalize(vec2(-N.y, N.x) + 1e-5)), vP.z); dirt = min(.6, dirt + scratches(p, floor(vP.z * .2 + 3.), dist * 1.1 / PIXH / max(nv, .15))); } F *= 1. - dirt; if (uPass == 0) { o = vec4(vC.rgb * vC.rgb * (1. - F) * (1. - dirt) * (1. - .55 * gRain.z), 1.); return; }
    if (rail) { o = vec4(skyE(vec3(0, 0, 1)) * F * vec3(.045, .050, .041) + dirtLit(dirt, N, dist * NEARER), 1.); return; }      // panels in a railing: scratched, only a dull shine
#ifdef ROOMPANE
    if (inPane(vP, N)) { vec4 m = roomPane(gl_FragCoord.xy * uRes.zw); if (m.a > .99) { o = vec4(m.rgb * F + dirtLit(dirt, N, dist * NEARER), 1.); return; } }
#endif
    vec2 pane = floor(vec2(dot(vP.xy, vec2(-N.y, N.x)) / 1.738, vP.z / 2.72));
    if (teal > 0.) {      // the reading room's panes: each hangs a little out of line and bulges, and none is quite flat, so that what they mirror breaks at the bars and swims (kid 1106, feb21 664)
        vec3 T = vec3(-N.y, N.x, 0.); bool sized = vE.w > .005; vec2 S = sized ? paneSize(vE.xy) : vec2(2.), p = sized ? vUV : vec2(dot(vP.xy, T.xy), vP.z), id = floor(vP.xy - T.xy * p.x + .5) + floor(vP.z - p.y + .213) * vec2(3.1, 7.7), h = hash22(id * .37 + 4.) - .5, q = p / S - .5; float px = dist * 1.1 / PIXH / max(nv, .15);
        N = normalize(N + teal * (T * (h.x * .034 + q.x * (.010 + .016 * h.y)) + vec3(0., 0., 1.) * (h.y * .022 + q.y * .012 * h.x))); vec2 w = waves(p, fract(h.x * 9.7) + .1, 1.6, px) + (vec2(vnoise(p * 1.3 + id), vnoise(p * 1.3 + id.yx + 17.)) - .5) * .010; N = normalize(N + teal * (T * w.x + vec3(0., 0., w.y)));
    }
    else if (vE.w > .005 && !coat && dist < 60.) { vec3 T = vec3(-N.y, N.x, 0.); vec2 S = paneSize(vE.xy); float id = floor(vP.z - vUV.y + .213) + dot(floor(vP.xy - T.xy * vUV.x + .5), vec2(3.1, 7.7)); vec2 w = bedded(vUV / max(S, vec2(.05)), id, .0042, .012) + waves(vUV * .5, fract(id * .173), .05, dist * .0006 / max(nv, .15)); N = normalize(N + T * w.x + vec3(0., 0., w.y)); }      // doors and shop fronts: no pane quite in line with the next
    vec3 R = normalize(reflect(-V, normalize(N + (coat ? 0. : .010) * (vec3(hash22(pane), hash12(pane + 7.)) - .5) + .004 * (vnoise(vP.xz * 1.7 + vP.yy) - .5) + vec3(-N.y, N.x, 0.) * gRain.x + vec3(0., 0., gRain.y)))); bool hit; float far; gPlain = teal > 0.; vec3 sky, col = mirrorTrace(vP, N, R, dist, hit, sky, far);
    if (vC.r > vC.g + .01 && vC.b > vC.g) col = mix(col, skyE(vec3(0, 0, 1)) * .05, smoothstep(.22, .40, R.z));      // a pinkish tint marks a pane below a ceiling: it gives back the ceiling
    if (vP.y > 175.9 && vP.y < 180.7 && vP.x > -67.6 && vP.x < -51.9 && vP.z < 50.) dirt *= .60, col *= dot(N.xy, vP.xy - vec2(-60., 178.)) < 0. ? .03 : hit ? .40 : .22;      // Pupin's porch, smoked panes: from within they give back the dark room, from outside the shaded fronts that stand close on all sides (kid 950, 1060)
    if (teal > 0.) { float k = .16 * dot(skyE(vec3(0, 0, 1)), vec3(.3, .6, .1)), l = dot(col, vec3(.3, .6, .1)); col = mix(col, (col * min(1., (hit ? 1.35 : .44) * k / max(l, 1e-4)) + k * (.30 + .16 * vnoise(vP.xz * .9 + vP.y))) * vec3(.93, 1.08, 1.03), teal); }      // grey-green panes (Uris reading room): far, bright things stand muted in them, dark ones under a grey bloom
    float rh = max(length(R.xy), 1e-3), tr = 0.;      // the trees of the lawn in front stand in it branch by branch
#if TIER > 0
    for (int i = 0; i < 8; i++) { if (i >= uTrees || gLeafy) break; vec2 d = uTree[i].xy - vP.xy, e = R.xy / rh; float t = dot(d, e); if (t < .5) continue; float h = uTree[i].w; vec2 q = vec2(d.x * e.y - d.y * e.x, vP.z + R.z * t / rh - uTree[i].z) / h; float px = (dist + t) * .0014 / h; tr = max(tr, max(bareTree(q, float(i) * 7.3, px), bareTree(vec2(q.x * -1.35, q.y * 1.12), float(i) * 7.3 + 31., px))); }
#endif
    if (coat) col = mix(vec3(dot(col, vec3(.2126, .7152, .0722))), col, .80);      // the hall's front gives a slightly greyed picture back (sept 176); near by the trees in it are green (sept 186)
    col = mix(col, skyE(vec3(0, 0, 1)) * .035, tr * .85) * mix(coat ? (vC.g - vC.b < .008 ? vec3(.57, .93, .96) : vec3(.68, .99, .94)) : vec3(1), vec3(1), pow(1. - nv, 5.));
    if (coat) col += skyE(vec3(0, 0, 1)) * vec3(.62, 1., .94) * (.0018 + .0066 * pow(1. - nv, 1.5)) / F;      // dust and the second face: no part of the front is black
    col = lampsIn(col, vP, R, hit ? far : 1e4, dist);
    o = vec4(min(col * F + dirtLit(dirt, N, dist * NEARER), vec3(4000.)), 1.);
    }
}
void main() {      // the fog before a pane is neither tinted by it nor hides what it mirrors any less than other things (as in mirror.frag)
    paneOf(); vec3 D = vP - uCam.xyz; float h0 = uCam.z - uFog.z, dh = D.z * uFog.y, T = exp(-uFog.x * length(D) * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.));
    o.rgb = uPass == 0 ? mix(vec3(1), o.rgb, T) : o.rgb * T;
}
