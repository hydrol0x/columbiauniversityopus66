// The skin of deep snow. Its gloss, .9, tells soak.frag that this is it; the fourth value of the third target is how much of the sun gets there.
#include "prints.glsl"
in vec3 vN; in float vT; in vec3 vW; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2; uniform vec4 uNet; uniform sampler2D uMask;
void write(vec3 N, float ao, float deep, float sun) { sun = sun > .975 ? 1. : min(sun, .955); if (abs(sun - .35) < .015) sun = sun < .35 ? .334 : .366; /* .35 and .965 mean twigs and boards in light.frag */ o0 = vec4(sqrt(SNOW_WHITE * mix(vec3(1.), vec3(.90, .945, .985), deep)), ao); o1 = vec4(octEnc(N), .90, 0.); o2 = vec4(0., 0., 0., sun); }
#ifdef PRINTS
// A print is looked for along the line of sight, from the height of its rim down to its bottom: walls, floor and what the near edge hides are all where they belong, for shoes and shadows too
void main() {
    if (vT < .012 + .030 * vnoise(vW.xy * 13.) + .015 * vnoise(vW.xy * 47.)) discard; vec3 n = normalize(vN), r = vW - uCam.xyz; float dist = length(r), px = dist / (uProj[1][1] * uRes.y * .5); r /= dist; vec2 g = -n.xy / n.z; float k = max(dot(r.xy, g) - r.z, .05), lod = printLod(vW.xy, px);
    float t0 = max(-.018 / k, -.30), t1 = min(1.25 * PRESS(vT) / k, .75), t = t0, was = t0; bool hit = false; int N = 24; float jog = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.));
    for (int i = 0; i < N; i++) { was = t; t = mix(t0, t1, (float(i) + .5 + .5 * jog) / float(N)); if (-t * k <= printHeight(printAt(vW.xy + r.xy * t, lod), vT)) { hit = true; break; } }
    if (hit) for (int i = 0; i < 6; i++) { float m = .5 * (was + t); if (-m * k <= printHeight(printAt(vW.xy + r.xy * m, lod), vT)) t = m; else was = m; }
    vec3 q = vW + r * t; float h = printHeight(printSoft(q.xy, lod), vT), e = mix(.004, .016, sat(lod)); vec2 dh = vec2(printHeight(printSoft(q.xy + vec2(e, 0.), lod), vT) - printHeight(printSoft(q.xy - vec2(e, 0.), lod), vT), printHeight(printSoft(q.xy + vec2(0., e), lod), vT) - printHeight(printSoft(q.xy - vec2(0., e), lod), vT)) / (2. * e); vec3 N2 = normalize(vec3(-g - dh, 1.));
    // how much of the sky is left between the walls, and whether the sun comes over the edge
    float open = 0., wide = max(lod, .6); for (int i = 0; i < 6; i++) { float a = (float(i) + jog) * 1.0472, s = 0.; vec2 d = vec2(cos(a), sin(a)); for (int j = 0; j < 3; j++) { float R = j == 0 ? .018 : j == 1 ? .045 : .095; s = max(s, (printHeight(printAt(q.xy + d * R, wide), vT) - h) / R); } open += 1. / (6. * (1. + s * s)); }
    float sun = 1.; vec3 L = uSunDir.xyz; if (uSunCol.w > 0.) { float up = L.z - dot(g, L.xy), far = min((.016 - h) / max(up, .02), .9); if (up <= 0.) sun = 0.; else for (int i = 0; i < 14; i++) { float u = (float(i) + .3 + .7 * jog) / 14.; u = far * u * sqrt(u) + .003; sun = min(sun, sat(.5 + (h + .0015 + u * up - printHeight(printAt(q.xy + L.xy * u, lod), vT)) / (.0025 + .03 * u))); } }
    vec4 c = seat(q, 0.); gl_FragDepth = clamp(.5 * c.z / c.w + .5, 0., 1.); bool shine = uSunCol.w > 0.; open = shine ? .50 + .50 * open : .18 + .82 * open; sun = max(sun, .28); /* light goes some centimetres through snow: in the sun a print is never black */ write(N2, open, sat(-h / .07), sun);
}
#else
void main() {
    if (vT < .012 + .030 * vnoise(vW.xy * 13.) + .015 * vnoise(vW.xy * 47.)) discard; vec3 N = normalize(vN); float ao = 1., deep = 0.;
    if (uPrintAt.w > 0.) {
        if (uNet.w > 0.) { vec2 s = vW.xy / .6, f = fract(s); if (texelFetch(uMask, ivec2(floor(s)) & 63, 0).r > .5 && (min(min(f.x, f.y), min(1. - f.x, 1. - f.y)) > .002 || abs(printAt(vW.xy, 1.)) > .004)) discard; }      // drawn by itself, see above
        else { float lod = printLod(vW.xy, .02); if (lod >= 0.) { float e = mix(.03, .08, lod - 1.), h = printHeight(printAt(vW.xy, lod), vT); vec2 dh = vec2(printHeight(printAt(vW.xy + vec2(e, 0.), lod), vT) - printHeight(printAt(vW.xy - vec2(e, 0.), lod), vT), printHeight(printAt(vW.xy + vec2(0., e), lod), vT) - printHeight(printAt(vW.xy - vec2(0., e), lod), vT)) / (2. * e); N = normalize(vec3(N.xy / N.z - dh, 1.)); deep = sat(-h / .07); ao = 1. - .45 * deep; } }
    }
    write(N, ao, deep, 1.);
}
#endif
