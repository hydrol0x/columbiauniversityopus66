// Blades of grass. A patch of turf half a metre square holds a few thousand blades in the order in which they may be left out: every beginning of the list is spread evenly
// over the patch. Each blade is a quadratic Bezier strip built here from a handful of numbers, after "Procedural Grass in Ghost of Tsushima" (Wohllaib, GDC 2021) and
// "Responsive Real-Time Grass Rendering for General 3D Scenes" (Jahrmann and Wimmer, 2017): clumps share a lean and a colour, far blades are fewer and wider, turn towards the
// eye and take the normal of the ground.
layout(location = 0) in vec4 aA;      // root in the patch 0..1, rank, a random number
layout(location = 1) in vec4 aB;      // t along the blade, side (0, .5 at the point, 1), two random numbers
layout(location = 2) in vec3 iP;      // middle of the patch
layout(location = 3) in vec2 iG;      // slope of the ground along x and y (halved)
layout(location = 4) in vec4 iT;      // tint of the ground, a random number
layout(location = 5) in uvec2 iR;     // where a blade may root: 8 x 8 cells
#include "lawn.glsl"
#include "litter.glsl"
out vec3 vN; out vec3 vCol; out vec4 vM; out vec2 vS;
#if defined(TIER) && TIER > 1
#define TUFT(p) (1.05 * vnoise(p * 70.) + .55 * vnoise(p * 31. + 5.) - .80)
#else
#define TUFT(p) (1.30 * vnoise(p * 58.) - .65)      // one noise does where every blade counts
#endif
void main() {
    gl_Position = vec4(2., 2., 2., 1.); vN = vec3(0, 0, 1); vCol = vec3(0); vM = vec4(0); vS = vec2(0); const float S = .5;
    float sd = iT.a * 255.; vec2 h0 = hash22(vec2(sd, sd * 1.7 + 3.)), q = fract(aA.xy + h0); if (h0.x > .5) q = q.yx; vec2 o = (q - .5) * S, sl = iG * 2., root = iP.xy + o; ivec2 rc = ivec2(clamp((o / S + .5) * 8., 0., 7.)); int rb = rc.y * 8 + rc.x; if ((((rb < 32 ? iR.x : iR.y) >> uint(rb & 31)) & 1u) == 0u) return; vec3 P0 = vec3(root, iP.z + dot(sl, o)), V = uCam.xyz - P0; float d = length(V), de = lawnFar(d); V /= d;
    float f = stand(de) * smoothstep(uGrass.z, uGrass.z * .72, de * (.90 + .50 * vnoise(root * 1.9 + 3.))) /* they do not end on a line */, grow = clamp((f - aA.z) / max(.35 * f, 1e-5), 0., 1.); if (grow <= 0.) return; vec2 ew = lawnEdge(root); if (ew.x < .006) return; Turf T = turf(root, ew);
    vec3 r = fract(vec3(aA.w, aB.zw) + iT.a * vec3(7.13, 11.7, 5.3)); float r4 = fract(r.x * 17. + r.y * 5.), r5 = fract(r.y * 23. + r.z * 3.); if (r4 < T.bare * 1.15) return;
    // farther off a blade stands for many: it takes their mean colour, light and shade, or the turf speckles
    float avg = smoothstep(1.1, 4.6, de);
    // clumps: the nearest of some scattered centres
    vec2 cp = root / .075, ci = floor(cp - .5), hc = vec2(0), cc = vec2(0); float bd = 9.; for (int k = 0; k < 4; k++) { vec2 g = ci + vec2(k & 1, k >> 1), h = hash22(g + 71.), c = g + .5 + .8 * (h - .5); float e = dot(cp - c, cp - c); if (e < bd) { bd = e; hc = h; cc = c; } }
    float far = smoothstep(1.2, 9., de), dead = step(r5 + .22 * (hc.y - .5) * (1. - far), T.dry), mow = mix(.036, .046, GRASSY);      // height of the mower
    float tuft = step(.93, hash12(floor(root / .34) + 5.)) * smoothstep(.17, .10, length(fract(root / .34) - .5) * .34) * (1. - far);                      // now and then a tussock of coarse grass
    float h = mow * mix(.60, 1.12, sqrt(r.x)) * mix(.78, 1.08, hc.x) * mix(.62, 1.12, T.vig) * mix(1., .85, dead); float rim = smoothstep(.13, .02, ew.x) * (1. - .6 * far), wild = smoothstep(.38, .66, vnoise(root * .83 + 60.) * .6 + vnoise(root * 3.7) * .4); float cut = smoothstep(mow * .92, mow * 1.06, h) * (1. - dead); h = min(h, mow * 1.08) * (1. + (.20 + (.5 + 1.5 * wild) * r.y) * rim + .55 * tuft) * mix(.35, 1., grow) * (1. - .6 * T.bare);
    float an = 6.28318 * fract(r.y * 3. + r.z), th = mix(.18, 1.02, r.z * r.z * .6 + .4 * fract(r.z * 9.)); if (dead > .5) th = mix(.75, 1.48, r4); vec2 dir = vec2(cos(an), sin(an)) + (cp - cc) * 1.5 + .7 * (hash22(cc * 3.1 + 9.) - .5); if (rim > .01) { vec2 e = vec2(.28, 0.); vec2 away = vec2(lawnEdge(root - e.xy).x - lawnEdge(root + e.xy).x, lawnEdge(root - e.yx).x - lawnEdge(root + e.yx).x); dir += away * 5. * rim * (.3 + wild) * (.4 + r4); th = min(1.35, th + .35 * rim * wild); } dir = normalize(dir + 1e-4);
    float gust = vnoise(root * .33 - vec2(.9, .55) * WINDT), sway = (.05 + .34 * gust * gust) * (.55 + .45 * sin(WINDT * (4.6 + 2.4 * r4) + 6.28 * r.x + root.x * 1.9)) * (1. - .6 * dead) * (1. - .7 * far) * step(1e-4, WINDT) * min(SWAY, 2.2);
    vec3 U = normalize(vec3(-sl, 1.)), D = vec3(dir, dot(dir, sl)), tip = (D * sin(th) + U * cos(th) + vec3(.85, .52, 0.) * sway) * h, mid = U * h * mix(.54, .12, th / 1.5) + D * h * .30 * sin(th); float t = aB.x, u = 1. - t;
    vec3 P = P0 + 2. * u * t * mid + t * t * tip - U * .003, tg = normalize(u * mid + t * (tip - mid) + U * 1e-5);
    // the strip: its own plane near the eye, turned to face it farther off; never thinner than a pixel
    vec3 c = normalize(cross(tg, V) + 1e-5), s0 = normalize(cross(tg, D + vec3(0, 0, .02)) + vec3(1e-5, 0, 0)); if (dot(c, s0) < 0.) c = -c; vec3 s = normalize(mix(s0, c, mix(.30, 1., smoothstep(1., 4., de)))); float px = d / (uProj[1][1] * uRes.y * .5);
    float hw = mix(.00075, .00165, r.y) * (1. + .5 * tuft) * mix(1., .8, dead) * pow(max(f, 1e-4), -.34); hw = max(hw, .52 * px) * mix(.4, 1., grow); float x = aB.y * 2. - 1., tri = uGrass.w; hw *= mix(mix(.78, 1., smoothstep(0., .35, t)) * (1. - mix(.82, .45, cut) * smoothstep(mix(.45, .72, cut), 1., t)), 1.35, tri); P += s * (x * hw);
    vec3 n = cross(s, tg); if (dot(n, V) < 0.) n = -n; n = normalize(n + s * x * .55); vN = normalize(mix(n, U, mix(.50, .96, smoothstep(.6, 4., de))));
    // colour: pale sheath at the foot, the clump's own green, withered tips, dead leaves of last summer between them
    vec3 live = T.live * mix(1., mix(.78, 1.26, hc.y), 1. - .5 * far) * mix(vec3(.82, .96, 1.10), vec3(1.18, 1.05, .88), mix(r.y, .5, .75 * avg)) * mix(mix(.85, 1.15, mix(r4, .5, .85 * avg)), mix(.60, 1.32, mix(r4, .5, .45 * avg + .35 * far)) + .55 * smoothstep(.88, .98, r4) * (1. - far), step(.5, uHour.w)); vec3 st = T.straw * mix(mix(.42, 1.02, r4), .70, avg * .85) * mix(vec3(1.), vec3(.86, .80, .74), r.x); vec3 g = mix(live, st, mix(dead, T.dry, .8 * avg)); g = mix(g, st, (1. - dead) * smoothstep(.62, 1., t) * step(r.z, mix(.38, .06, GRASSY)) * (.85 - .6 * far)); g = mix(g, mix(T.straw, live, .55) * .75, (1. - dead) * smoothstep(.34, .0, t) * .6 * (1. - avg));
    g = mix(g, mix(T.live, T.straw * .74, T.dry), .6 * far);
    g *= exp(TUFTY * TUFT(root) * smoothstep(.8, 3.5, de));      // tufts of one to four centimetres, light and dark: where single blades cannot be told apart any more the turf had one tone (film: .43 of the mean at 3 cm, .13 at 10). lawnSurface() goes on with it where the blades end
    // light: the sun falls off down through the blades (Beer's law, quicker when it is low) and shines yellow-green through them against the eye
    float up = max(dot(uSunDir.xyz, U), .06), fw = smoothstep(.1, -.85, dot(V, uSunDir.xyz)) * min(uSunCol.w, 1.) * smoothstep(.02, .15, uSunDir.z); g *= 1. + fw * vec3(.17, .20, -.08) * mix(smoothstep(.2, .9, t), .5, avg);      // a far blade stands for many
    float under = lying(root); if (under > .01) { vec2 lc = floor(root / .05); if (hash12(lc + 17.) < drift(root, under) * mix(.29, .80, smoothstep(.22, .50, under)) /* where many have come down they lie on the blades, not between them (4 November 2026) */ * heaps(root, 0.)) { vec3 lf = texelFetch(uLitter, ivec2((root + (hash22(lc) - .5) * 1.2 - uLitterR.xy) * uLitterR.zw * vec2(textureSize(uLitter, 0))), 0).rgb; bool few = isPetal(lf.rg) && hash12(floor(root / .018) + 29.) > LAWN_PETALS; lf = pow(lf, vec3(2.2)); if (lf.r > .001 && !few) g = mix(g, lf * .75, .95 * smoothstep(3., 9., de)); } }      // leaves lie on the blades
    vec3 tint = iT.rgb * iT.rgb * (iT.rgb * .3 + .7); vCol = g * mix(1., grazed(V, U), avg) * mix(1.12, .88, avg) * mix(vec3(dot(tint, vec3(.3, .6, .1))), tint, .6); float open = max(T.bare, T.dry * .35);      // light reaches the foot of a thin stand
    float hgt = t * mix(1., .55, th / 1.5), k = mix(hgt, .78, far * .8); vM = vec4(mix(mix(.48 + .35 * open, 1., k), .93, avg), min(mix(exp(-.85 * (1. - open) * (1. - smoothstep(0., .9, hgt)) / max(up, .35)) * youngSun(V), canopySun(V, U) * mix(.78 + .44 * r4, .60 + .80 * mix(r4, .5, .5 * far), step(.5, uHour.w)), avg), YOUNG > 0. ? 1.48 : 9.) /* over 1.5 light.frag takes it for a leaf of a crown */, mix(.42, .72, smoothstep(.5, 8., de)) + .15 * dead, dead); vS = vec2(x, (1. - smoothstep(1., 2.5, de)) * (1. - tri)); gl_Position = seat(P, 0.);
}
