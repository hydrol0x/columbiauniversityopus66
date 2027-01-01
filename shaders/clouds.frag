// The sky as it is seen, for any hour and weather: clear air, high veils, and two layers of cloud marched through noise, lit by the sun from wherever it stands, below the horizon too. Drawn into a panorama (skyUV).
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uAir; uniform highp sampler3D uNoise;
#include "air.glsl"
uniform vec4 uLay[8];      // two layers of four: foot (m), thickness, extinction per m, cover | size of a cell (m), 0 sheet .. 1 heaps, how ragged, how uneven the cover | shift x y, direction and stretch of the rolls | x: torn and shaded, for the small clouds of fair weather, y z: cover that grows this way, per metre, w: the bow
uniform vec4 uVeil[2];     // height, amount, threshold, direction | shift x y, length and breadth of a strand
uniform vec4 uSee;        // seed of the dither; w > 0: rows above w look past the sun
uniform vec3 uGlow;        // the haze round a high sun: white in dry air, broad and strong in humid
uniform float uMuggy;      // a clear day of the humid months: blue, not turquoise, deepest away from the sun (the photograph of 27 July; the July film is a clipped telephone picture, taken half way)
uniform vec3 uBlue;        // the clear sky as a telephone draws it: deeper than it is
uniform float uMurk;       // fog, falling rain or snow: under a closed deck nobody sees the clear air over the horizon
uniform float uClear;      // what the veil above leaves of the sun for the clouds under it
uniform float uGround;     // share of the low sun that reaches the ground, whose light then comes back to the foot of the clouds
uniform float uHole;       // fair weather keeps the clouds away from the sun
uniform vec3 uTint;        // a closed deck as the camera draws it
uniform vec3 uCity;        // light of the city on the clouds from below
uniform vec2 uEve;         // on trial (switch "evening"): x the warm part of a clear sky about sunset keeps its own colour, y the measured glow of the city by night
uniform vec4 uStar[48]; uniform int uStarN;      // the few stars that show over a city: direction, light
uniform vec4 uPick;        // x -2: nothing is worked out, uAir is a finished sky that is laid over; y: size of a pixel (radians)
const float RE = 6.36e6;
float shell(float dz, float h) { float b = RE * dz; return -b + sqrt(b * b + 2. * RE * h + h * h); }
float altOf(vec3 p) { return p.z + dot(p.xy, p.xy) / (2. * RE); }
vec3 sunAtCloud(vec3 p, float alt) { vec3 up = normalize(vec3(p.xy, p.z + RE)); return airTrans(R0 + alt * .001, dot(up, uSun.xyz)) * uE0; }
vec4 nz(vec3 p, float lod) { return textureLod(uNoise, p, lod); }
// Clouds do not only sail, they grow and dissolve: the noise they are cut from has a third side, and time goes along it, slowly for the shapes (TURN); what frays an edge rises through it, faster (FRAY). All steps come round together at 3
#define TURN uLay[7].y
#define FRAY uLay[7].z
// gMix: 1 while a layer is drawn that is one of high, broken fields. One size of heap at one distance from the next looked like popcorn. Such a field has lumps of two sizes, lies in lines across the wind here and in loose flocks there, closes to a sheet over some kilometres and leaves others free.
// gWide, gLines: how closed it is and how much in lines; both change over many kilometres and are asked once for a ray (fieldOf)
float gMix = 0., gWide = 0., gLines = 0., gEdge = .13; bool gFew = false;      // gFew: the far looks towards the sun do without the small lumps
vec2 along(vec2 q, vec4 C) { float c = cos(C.z), s = sin(C.z); vec2 w = q + C.xy; return vec2(w.x * c + w.y * s, (w.y * c - w.x * s) * C.w); }
void fieldOf(vec2 q, vec4 B, vec4 C) { vec2 w = along(q, C); float S = B.x * 4.; gWide = nz(vec3(w / (S * 6.3) + .13, .67 + TURN / 3.), 0.).a - .5; gLines = smoothstep(.45, .55, nz(vec3(w / (S * 3.7) + .55, .91 + TURN / 3.), 0.).a); }
float planOf(vec2 q, vec4 A, vec4 B, vec4 C, float px) {      // thickness of the cloud over a point of the plan, below 0: none
    vec2 w = along(q, C); float S = B.x * 4.; vec4 far = nz(vec3(w / (S * 5.3), .21 + TURN / 3.), 0.);
    w += (vec2(far.a, nz(vec3(w / (S * 2.1), .77 + TURN / 1.5), 0.).a) - .5) * B.x * 1.1; float lod = max(0., log2(px / (S / 128.))), fine = mix(.38, .22, B.y), n = nz(vec3(w / S, .13 + TURN), lod).r, m = n; if (gMix < 1.) n = n * (1. - fine) + nz(vec3(w.yx / (S * .43) + .37, .59 + TURN), lod + 1.2).r * fine;
    if (gMix <= 0.) return n - (1. - A.w - clamp(dot(q, uLay[3].yz), -.42, .42)) + (far.a - .5) * B.w + (n - .5) * .35;
    float a = m, b = m, small = 0.; if (!gFew) {      // small: the lumps of the flocks, or the cells of the rows, a wave across the wind that is cut up by a slower one along it
        if (gLines < 1.) { float l = nz(vec3(w.x / (S * .62), w.y / (S * .30), .37 + TURN), lod + 1.4).r; a = m * .70 + l * .30; small = l - .5; } if (gLines > 0.) b = m * .50 + nz(vec3(w.x / (S * 1.9), w.y / (S * .42), .83 + TURN), lod + .6).r * .50;
        float len = B.x * .62, ph = w.y / len * 6.283 + (far.a - .5) * 9., wave = .5 + .5 * sin(ph), cut = .5 + .5 * sin(w.x / (len * 1.6) * 6.283 + ph * .3 + (far.a - .5) * 13.); small = mix(small, (wave * (.55 + .45 * cut) - .38) * .30 * smoothstep(.5, .15, px / len), gLines); }
    n = mix(n, mix(a, b, gLines), gMix) + gMix * (1.15 * gWide + .05); float v = n - (1. - A.w - clamp(dot(q, uLay[3].yz), -.42, .42)) + (far.a - .5) * B.w + (n - .5) * .35, in_ = gMix * smoothstep(.10, .26, v);
    return v + in_ * (max(.12, .16 + (v - .16) * .5 + small * .75) - v);      // a closed part is no slab: well inside its edge it is thicker and thinner by its cells
}
float shape(float P, float h, vec4 B) { return mix(P * 1.9 + .10 - abs(h - .34) * (h < .34 ? 1.5 : 1.05), min(P * 3.2, (1. - h / max(.03, min(1., 1.9 * sqrt(max(P, 0.))))) * min(1., P * 9.)), B.y); }
float dens(vec3 p, float P, vec4 A, vec4 B, vec4 C, float px, bool fine, float soft) {
    float h = (altOf(p) - A.x) / A.y; if (h < 0. || h > 1.) return 0.; float e = shape(P, h, B), k = B.z; if (e < -.55 * k) return 0.; float flat_ = max(0., soft - 1.); soft = min(soft, 1.); vec3 q = vec3(p.xy + C.xy, p.z * (1.1 + 1.1 * flat_)); if (flat_ > 0.) { vec2 l = vec2(cos(C.z), sin(C.z)); q.xy -= l * dot(q.xy, l) * .48 * flat_; } float a = min(620., A.y * .8) * 4.;
    float rag = nz(q / a - vec3(0., 0., FRAY), max(0., log2(px * 128. / a))).g - .52; if (rag > 0.) rag *= mix(1., sat(P * 9.), B.y);      // the edge of a heap frays, but no scraps float beside it
    e += k * rag * .95 * smoothstep(-.05, .16, h + .1 * (1. - B.y)); float body = 1.; if (fine) { float f = nz(q / (a * .37) + vec3(.3, .3, .3 - 2. * FRAY), max(0., log2(px * 128. / (a * .37)))).b - .52; if (soft > 0.) { body = mix(1., .22 + 1.5 * smoothstep(-.17, .17, f), soft); e += soft * k * .38 * (nz(q / (a * .13) + vec3(.7, .7, .7 - 4. * FRAY), max(0., log2(px * 128. / (a * .13)))).b - .52); } if (f > 0.) f *= mix(1., sat(P * 9.), B.y); e += k * f * .52; } return body * sat(e * mix(2.2, 3.6, B.y) * (1. - .2 * soft - .45 * flat_) * (1. - .52 * gMix) - .04) * mix(1., smoothstep(-.05, gEdge, P), gMix) * smoothstep(0., mix(.10, .045, B.y), h);
}
vec4 layer(vec3 d, vec4 A, vec4 B, vec4 C, float soft, float rnd, float cone, vec3 up, vec3 dn, out float dist) {      // light added and what is let through
    dist = 0.; B.yz *= vec2(1. - .65 * gMix, 1. + .25 * gMix); float s0 = shell(d.z, A.x), s1 = shell(d.z, A.x + A.y); if (gMix > 0.) { fieldOf(d.xy * (s0 + s1) * .5, B, C); float sharp = smoothstep(.35, .97, dot(d, uSun.xyz)); gEdge = mix(.16, .10, sharp); } /* against the sun the edges are crisp, away from it they dissolve */ vec3 L = vec3(0); float T = 1., w = 0.; if (A.w <= .001 || s0 > 140000.) return vec4(0, 0, 0, 1); s1 = min(s1, s0 + 16000.); int N = int(40. - min(soft, 1.) * (10. + 16. * smoothstep(.12, .55, d.z))); float ds = (s1 - s0) / float(N), flat_ = max(0., soft - 1.); vec3 S = uSun.xyz; float mu = dot(d, S), hole = uHole * smoothstep(.93, .992, mu) * smoothstep(.02, .15, S.z);
    vec3 at = d * mix(s0, s1, .3), E = sunAtCloud(at, A.x + A.y * .4); { float lift = dot(normalize(vec3(at.xy, at.z + RE)), S), low = max(.012, abs(lift)), way = max(0., A.y * .5 / low - 3500.), below = smoothstep(.060, .018, lift) * (1. - smoothstep(.50, .75, A.w)); way *= 1. - below; /* from under the horizon of the clouds the sun reaches their feet along a free way */ E *= exp(-min(way, 60000.) * smoothstep(.10, .75, A.w + clamp(dot(S.xy, uLay[3].yz) * 9000., -.42, .42)) * 1.5 / B.x) * mix(uClear, 1., below); }      // a low sun shines through the whole field from the side: the neighbours that the march below does not reach
    bool sun = max(E.r, E.g) > 1e-6; float t = s0 + rnd * ds;
    for (int i = 0; i < N; i++, t += ds) {
        if (T < .015) break; vec3 p = d * t; float px = t * cone, P = planOf(p.xy, A, B, C, px) - hole; if (P < -.30) { if (P < -.50 && (soft > 0. || gMix > 0.)) { i++; t += ds; } continue; } float r = dens(p, P, A, B, C, px, true, soft); if (r <= 0.) continue; float h = (altOf(p) - A.x) / A.y, od = 0., sl = A.y * .055 + 18.;
        if (sun) { vec3 q = p + S * sl * .5; for (int m = 0; m < 6; m++) { gFew = m > 0; od += dens(q, planOf(q.xy, A, B, C, px + sl * .3), A, B, C, px + sl * .3, m < 2, soft) * sl; q += S * sl * 1.4; sl *= 1.8; } od *= A.z; gFew = false; }
        float I = 0., a = 1., b = 1., c = 1.; for (int k = 0; k < 5; k++) { I += b * exp(-od * a) * (hg(mu, .80 * c) * .62 + hg(mu, -.25 * c) * .38); a *= .30 + .12 * min(soft, 1.); b *= .54 - .08 * min(soft, 1.); c *= .5; }
        float top = mix(.34 + P * 1.8, min(1., 1.9 * sqrt(max(P, 0.))), B.y), ta = A.z * A.y * max(0., min(top, 1.) - h) * .8, tb = A.z * A.y * h * .8;
        vec3 Ls = E * I * mix(1.9, 1.35, smoothstep(.20, .50, S.z)) * (1. - .20 * min(soft, 1.)) * (1. + gMix * (.12 + .55 * (exp(-1.3 * od) - .30) - .22 * (1. - smoothstep(.05, .60, h)))) * (1. - flat_ * (.20 + .46 * (1. - smoothstep(.05, .70, h)))) + (up + E * max(0., S.z) / PI * .8) * (.92 / (1. + (.20 + .10 * gMix) * ta)) + dn * (.75 / (1. + .30 * tb)); float st = exp(-r * A.z * ds), q = T * (1. - st); L += Ls * q; dist += t * q; w += q; T *= st;
    }
    if (w > 0.) dist /= w; return vec4(L, T);
}
float veil(vec3 d, float cone, out float dist) {      // optical depth of long strands combed by the wind
    float t = shell(d.z, uVeil[0].x); dist = t; float c = cos(uVeil[0].w), s = sin(uVeil[0].w); vec2 p = d.xy * t + uVeil[1].xy, x = vec2(p.x * c + p.y * s, p.y * c - p.x * s), S = uVeil[1].zw; float px = t * cone / max(d.z, .05); vec2 lod = vec2(max(0., log2(px * 128. / S.x)));
    float big = nz(vec3(x / (S * vec2(4.3, 6.1)), .11), 0.).a, w1 = nz(vec3(x / (S.x * 3.1), .43), 0.).a - .5, w2 = nz(vec3(x / (S.x * 1.1), .83), 0.).a - .5; x.y += S.x * (.26 * w1 + .07 * w2); x.x += S.x * .10 * w2; float f = 0., a = .5; vec2 q = x / S;
    for (int k = 0; k < 4; k++) { f += a * (nz(vec3(q, .17 + .21 * float(k) + TURN / 3.), max(0., log2(px * 128. / (S.y * exp2(-1.1 * float(k)))))).a - .5) * 2.; q = q * vec2(1.7, 2.15) + .31; a *= .60; }
    return uVeil[0].y * pow(max(0., (big - .5) * 1.7 + .42 + .62 * f - uVeil[0].z), 1.45);
}
#ifdef LAY      // a program of its own (Daylight::lay): the shared course goes from one finished sky to the next
vec4 sail(sampler2D sky, vec3 d, vec2 by) { if (d.z < .004) return textureLod(sky, vUV, 0.); vec3 p = d * (shell(d.z, 1400.) / 1400.); return textureLod(sky, skyUV(normalize(vec3(p.xy - by, p.z))), 0.); }      // where the clouds of a sky are now that have gone so far since (in heights)
void main() {
    if (uPick.x < -3.5) { vec3 e = skyDirOf(vUV) - uStar[0].xyz; o = vec4(vec3(uStar[0].w * exp(-dot(e, e) / (1.28 * uPick.y * uPick.y))), 0.); return; }      // a star, laid over the finished sky
    vec3 d = skyDirOf(vUV); o = mix(sail(uAir, d, uSee.xy), sail(uTr, d, -uSee.zw), uPick.y);      // the shared course: from one sky to the next (Daylight::lay)
}
#else
void main() {
    if (uPick.x < -1.5) { o = texelFetch(uAir, ivec2(gl_FragCoord.xy), 0); return; }
    float rnd = fract(ign(gl_FragCoord.xy) + uSee.x * .61803); vec3 d = skyDirOf(vUV); bool look = uSee.w > 0. && gl_FragCoord.y > uSee.w; if (look) { float a = gl_FragCoord.x * 2.39996, r = sqrt(gl_FragCoord.x / 64.) * .035; vec3 S = normalize(vec3(uSun.xy, max(uSun.z, .004))), X = normalize(vec3(-S.y, S.x, 0)), Y = cross(S, X); d = normalize(S + X * (cos(a) * r) + Y * (sin(a) * r)); d.z = max(d.z, .002); }
    else if (uMurk > 0.) { float z = min(sqrt(d.z * d.z + .0784 * uMurk * uMurk), 1.); d = vec3(normalize(d.xy + 1e-6) * sqrt(1. - z * z), z); }      // low down it is as grey as the clouds a hand's breadth higher: the clear air behind them put the yellow and green of a low sun into the fog over the lawns
    float night = smoothstep(-.06, -.15, uSun.z), deck = smoothstep(.5, .85, max(uLay[0].w, uLay[4].w)); vec3 city = uCity * mix(vec3(1.), mix(vec3(.80, .97, 1.30), mix(vec3(.97, 1., .95), vec3(1., .955, 1.03), uEve.y) /* a pinkish grey: 4 December, 67 64 71 low over College Walk */, deck), night);      // lamps of all kinds together: under clouds nearly neutral (photographs of 9 September, 4 and 5 December: b* -5 to 1), not brown; a closed deck is a warm grey
    vec3 air = textureLod(uAir, skyUV(d), 0.).rgb, bg = air; float T = 1., mu = dot(d, uSun.xyz); bg = air * mix(mix(uBlue, vec3(1.), uEve.x * smoothstep(.85, 1.4, air.r / max(air.g, 1e-6))), vec3(.52, .82, 1.08), clamp((1. - uBlue.r) * 1.45, 0., 1.) * exp(-max(0., d.z) * 10.) * smoothstep(.15, .35, uSun.z)) /* the long way through the haze is paler: a light band over the roofs */ * mix(vec3(1.), vec3(1., .88, .91), smoothstep(.15, .5, d.z) * clamp((1. - uBlue.r) * 1.45, 0., 1.)) * mix(vec3(1), mix(vec3(1., .82, 1.), vec3(.55, .93, 1.04), smoothstep(.12, .45, d.z)), uMuggy * (1. - smoothstep(-.05, .50, mu)) * smoothstep(.25, .5, uSun.z)) * (1. + uGlow * exp(-length(vec2(acos(clamp(mu, -1., 1.)) * 57.3, 15.)) / 18.) * clamp((1. - uBlue.r) * 1.45, 0., 1.) * smoothstep(.25, .5, uSun.z)) + city * (vec3(.12, .13, .14) * night * (1. - deck) + mix(vec3(.55, .84, 1.62), vec3(.80, .84, .98), night) * (.10 + .08 * uLow) + mix(mix(vec3(.55, .84, 1.62), vec3(.48, .82, 1.75), uLow), vec3(.80, .84, .98), night) * .55 * (1. + .25 * uLow) * exp(-d.z * 5.)); { float q = bg.r / max(.74 * bg.g, 1e-6); q *= q; bg.r *= mix(1., pow(1. + q * q, -.25), uMuggy * smoothstep(.25, .5, uSun.z)); } /* haze is white at most, never lilac */ { float l = dot(bg, vec3(.2126, .7152, .0722)), g = max(bg.g, 1.02 * sqrt(max(bg.r * bg.b, 0.))); vec3 c = vec3(bg.r, g, bg.b); bg = mix(bg, c * (l / max(dot(c, vec3(.2126, .7152, .0722)), 1e-6)), smoothstep(.12, .28, uSun.z) * clamp((1. - uBlue.r) * 1.45, 0., 1.)); }      // nor is the glow round the sun of an autumn afternoon: warm light under the blue filter went violet
    vec3 clear = bg;       // the glow of the haze around a high sun is white: the blue of the air must not colour it (films kid and sept, 20 to 60 degrees from the sun)
    for (int k = 0; k < uStarN; k++) { vec3 e = d - uStar[k].xyz; float q = dot(e, e) / (1.28 * uPick.y * uPick.y); if (q < 9.) bg += uStar[k].w * exp(-q); }      // over New York the night air itself glows, most over the roofs
   
    // light from the whole sky on top of the clouds, from the ground and the low sky underneath
    vec3 zen = textureLod(uAir, vec2(.5, .80), 5.).rgb, hz = (textureLod(uAir, vec2(.125, .30), 6.).rgb + textureLod(uAir, vec2(.375, .30), 6.).rgb + textureLod(uAir, vec2(.625, .30), 6.).rgb + textureLod(uAir, vec2(.875, .30), 6.).rgb) * .25; hz = mix(hz, zen * (dot(hz, vec3(.2126, .7152, .0722)) / max(dot(zen, vec3(.2126, .7152, .0722)), 1e-6)), uLow * .9 * smoothstep(.15, .5, max(uLay[0].w, uLay[4].w))); { float k = uLow * smoothstep(.3, .6, max(uLay[0].w, uLay[4].w)); zen.g = max(zen.g, mix(zen.g, sqrt(zen.r * zen.b), k)); hz.g = max(hz.g, mix(hz.g, sqrt(hz.r * hz.b), k)); }      // what the clouds mix and throw back is a smooth spectrum: from white to blue without violet; under many clouds the red rim of the sky is hidden from each by the others: they are lit from above, blue
    vec3 up = mix(zen * .62 + hz * .38, zen * .88 + hz * .12, uLow), Eg = airTrans(R0 + .05, uSun.z) * uE0 * (uGround * max(uSun.z, 0.) / PI), dn = (Eg + up) * .16 + hz * mix(.10, .05, uLow) + city * mix(1., mix(.62, 1.25, deck), night);      // the glow of dusk lies in the last few degrees, from which a flat sheet of cloud gets next to nothing
    float haze = .010 + .055 * uHaze, m;
    if (uVeil[0].y > 0.) { float t = veil(d, uPick.y, m) / max(.22, sqrt(d.z)) * smoothstep(0., .08, d.z); if (t > .002) {
            vec3 E = sunAtCloud(d * m, uVeil[0].x); float low = max(.03, abs(dot(normalize(vec3(d.xy * m, d.z * m + RE)), uSun.xyz))); E /= 1. + mix(.22, .75, smoothstep(.03, .22, low)) * t * sqrt(d.z) / low;      // the same light, spread along a sheet that it only grazes
            vec3 L = E * (.060 + .60 * hg(mu, .75) + .12 * hg(mu, -.2)) + up * .75 + dn * .5; float a = 1. - exp(-t); bg = mix(bg, mix(clear, L, exp(-m * .001 * haze * .4)), a); T *= 1. - a; } }
    if (d.z > .004) for (int k = 1; k >= 0; k--) { vec4 A = uLay[k * 4]; if (A.w <= .001) continue; if (A.w > .5) A.w = max(A.w, mix(A.w, 1.3, uMurk)); /* no hole in the deck shows through fog or snow: pale spots by day, a dark smudge by night */ gMix = float(k) * uLay[7].w; vec4 c = layer(d, A, uLay[k * 4 + 1], uLay[k * 4 + 2], uLay[k * 4 + 3].x, fract(rnd + .37 * float(k)), uPick.y * mix(1., 26., max(night, uMurk * smoothstep(.6, .3, d.z))) /* by night their edges are soft: lit from below by a whole city, and the photographs show no rags */, up, dn, m); if (c.a < 1.) { float f = exp(-m * .001 * haze) * smoothstep(.004, .05, d.z); bg = bg * c.a + mix(clear * (1. - c.a), c.rgb * uTint, f); T *= c.a; } }
    if (uLay[3].y > 0.) {      // the shower that went by: its grey curtain under the bank in the east, and in it the bow, 42 degrees round the point opposite the sun
        float e = smoothstep(.15, .85, dot(normalize(d.xy + 1e-5), normalize(uLay[3].yz))), a = acos(clamp(-mu, -1., 1.)) * 57.3; bg *= mix(vec3(1), vec3(.22, .27, .35), e * smoothstep(.80, .10, d.z));
        vec3 q = (a - vec3(42.1, 41.3, 40.5)) / vec3(.62, .55, .60), w = (a - vec3(50.7, 51.9, 53.1)) / vec3(.95, .85, .95), b = exp(-q * q) + .28 * exp(-w * w) + .10 * smoothstep(41., 39., a); bg += b * vec3(1., .82, 1.05) * airTrans(R0 + .05, uSun.z) * uE0 * (.022 * uLay[3].w * e);
    }
    bg *= mix(1., (1. + .35 * exp(-max(d.z, 0.) * 4.)) * (1. + (.35 + .45 * uEve.y) * smoothstep(-.2, 1., -d.y / max(length(d.xy), 1e-4)) * exp(-max(d.z, 0.) * 1.6)), night);      // midtown lies in the south, and low over the roofs one looks through the longest way of lit air
    o = vec4(min(bg, vec3(3e4)), T);
}
#endif
