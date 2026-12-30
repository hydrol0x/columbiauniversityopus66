// Clear glass within rooms (InsideArt::glass), drawn twice over the lit picture: first what it lets through (multiplied), then what it mirrors and the light its dirt throws back (added). What it mirrors is looked for in the last picture, as ssr.frag
// does it, and where that shows nothing in the picture the room has of itself.
in vec3 vP, vN, vE; in vec2 vUV; flat in vec4 vM; in vec3 vC; in vec4 vX; layout(location = 0) out vec4 o;
uniform sampler2D uDepth, uPrev; uniform highp sampler2DArray uEnv; uniform vec4 uOwn[3], uEye[3] /* box of a room, where its picture was taken and which it is */; uniform int uPass; uniform float uHave, uDim2; uniform float uOne, uFade; /* of small things: the near wall stands for both; from where on it does */ uniform highp vec3 uDay;
#include "roompane.glsl"
vec3 envSpot(vec2 p, float layer) { const float e = .5 / 64., lod = 0.; vec2 c = clamp(p, e, 1. - e), w = .5 * clamp((abs(p - .5) - .5 + e) / e, 0., 1.); vec3 a = textureLod(uEnv, vec3(c, layer), lod).rgb; if (w.x > 0.) a = mix(a, textureLod(uEnv, vec3(c.x, 1. - c.y, layer), lod).rgb, w.x); if (w.y > 0.) { vec3 b = textureLod(uEnv, vec3(1. - c.x, c.y, layer), lod).rgb; if (w.x > 0.) b = mix(b, textureLod(uEnv, vec3(1. - c, layer), lod).rgb, w.x); a = mix(a, b, w.y); } return a; }
// the room's picture is coarse (64 by 64): smoothed by a cubic curve, so that its lamps are round spots and no stars
vec3 clearEnv(vec3 R, float layer) { vec2 q = octEnc(R) * 64. - .5, i = floor(q), f = q - i, g = 1. - f, a = g * g * g / 6., d = f * f * f / 6., b = 2. / 3. - f * f * (1. - .5 * f), c = 1. - a - b - d, s0 = a + b, s1 = c + d, p0 = (i - .5 + b / s0) / 64., p1 = (i + 1.5 + d / s1) / 64.;
    return s0.y * (s0.x * envSpot(p0, layer) + s1.x * envSpot(vec2(p1.x, p0.y), layer)) + s1.y * (s0.x * envSpot(vec2(p0.x, p1.y), layer) + s1.x * envSpot(p1, layer)); }
vec3 roomSeen(vec3 P, vec3 R, vec4 lo, vec4 hi, vec4 at) { vec3 q = max((lo.xyz - P) / (R + 1e-6), (hi.xyz - P) / (R + 1e-6)) + (step(P, lo.xyz - .03) + step(hi.xyz + .03, P)) * 1e4; float t = min(q.x, min(q.y, q.z)); return clearEnv(normalize(P + R * max(t, 0.) - at.xyz), at.w); }
// strokes of the cloth it was wiped with, prints of hands where hands reach, drops that dried: share of the light held back
float smear(vec2 p, float px) {
    float f = sat(1.5 - px * 60.), w = vnoise(vec2(p.x * 1.3 + 3. * vnoise(p * .8), p.y * .7) + 5.), s = mix(.5, vnoise(vec2(dot(p, vec2(.94, .34)) * 5., dot(p, vec2(-.34, .94)) * 70.)), f); float d = .010 + .030 * smoothstep(.45, .85, w) * (.35 + 1.3 * s);
    vec2 g = p / vec2(.23, .19), c = floor(g), h = hash22(c + 3.7); float reach = smoothstep(.55, .95, p.y) * smoothstep(1.65, 1.25, p.y); if (hash12(c + 11.3) < .30 * reach) { vec2 q = (fract(g) - .25 - .5 * h) * vec2(.23, .19); float a = (h.x - .5) * 1.4; q = mat2(cos(a), -sin(a), sin(a), cos(a)) * q; float m = 0.; for (int k = 0; k < 4; k++) { vec2 e = q - vec2(float(k) * .021 - .032, .012 * sin(float(k) * 1.1 + h.y * 2.)); m = max(m, smoothstep(1.15, .75, length(e / vec2(.0075, .011)))); } m = max(m, .5 * smoothstep(1.2, .6, length((q + vec2(0., .06)) / vec2(.034, .026)))); d += .10 * m * f * (.6 + .4 * h.y); }
    return d; }
// rain on the outer panes of windows: beads that come and go, some that run down; xy: where in the bead, z: how much
vec3 beads(vec2 p, float px) {
    vec3 b = vec3(0.); float f = sat(2.2 - px * 110.) * smoothstep(.05, 2.5, uFall.x); if (f <= 0.) return b; float T = uCam.w;
    for (int k = 0; k < 2; k++) { float s = k == 0 ? .021 : .0095; vec2 g = p / s, c = floor(g), h = hash22(c + float(k) * 31.); float life = fract(T * (.03 + .05 * h.x) + h.y), r = (.16 + .22 * hash12(c + 7.)) * smoothstep(0., .1, life) * smoothstep(1., .8, life); vec2 q = (fract(g) - .3 - .4 * h) / max(r, .02); float m = (k == 0 ? 1. : sat(2. - px * 330.)) * step(hash12(c + 19.), .55) * smoothstep(1.1, .75, length(q * vec2(1., .85))); if (m > b.z) b = vec3(q, m); }
    float w = .085, x = p.x / w, c = floor(x); vec2 h = hash22(vec2(c, 5.)); float head = 3.4 * (1. - fract(T * (.05 + .07 * h.x) + h.y)), dx = (fract(x) - .3 - .4 * h.x + .10 * sin(p.y * 9. + h.y * 40.)) * w, up = p.y - head; vec2 q = vec2(dx / .0042, up / .007); float m = max(smoothstep(1.1, .75, length(q)), .55 * smoothstep(1., .5, abs(dx) / .0019) * step(0., up) * smoothstep(.55, .0, up)); if (m > b.z) b = vec3(clamp(q, -1., 1.), m);
    return vec3(b.xy, b.z * f); }
#ifdef ONLYCLEAR
// a flat pane is a mirror: between the 64 points of the room's picture its lamps were bursts of rays. Four looks along a cubic curve; what is round needs none
vec3 flatEnv(vec2 p, float layer) { vec2 q = p * 64. - .5, i = floor(q), f = q - i, g = 1. - f, a = g * g * g / 6., d = f * f * f / 6., s0 = a + 2. / 3. - f * f * (1. - .5 * f), s1 = 1. - s0, p0 = clamp((i + .5 - a / s0) / 64., .5 / 64., 1. - .5 / 64.), p1 = clamp((i + 1.5 + d / s1) / 64., .5 / 64., 1. - .5 / 64.);
    return s0.y * (s0.x * textureLod(uEnv, vec3(p0, layer), 0.).rgb + s1.x * textureLod(uEnv, vec3(p1.x, p0.y, layer), 0.).rgb) + s1.y * (s0.x * textureLod(uEnv, vec3(p0.x, p1.y, layer), 0.).rgb + s1.x * textureLod(uEnv, vec3(p1, layer), 0.).rgb); }
// Goblets, jars, bottles, panes of cases: the same glass without what only a window needs (rain, hands, frost, the search on the screen), for it covers half the picture when one stands before a case
void main() {
    vec3 bend = fwidth(vN); float zb = texelFetch(uDepth, ivec2(gl_FragCoord.xy), 0).r; if (gl_FragCoord.z > zb) discard; vec3 V = uCam.xyz - vP; float dist = length(V); V /= dist; vec3 N = normalize(vN); float nv = abs(dot(N, V)), g = 1. - nv, g2 = g * g, F = .043 + .957 * g2 * g2 * g, R2 = 2. * F / (1. + F), dirt = min(.5, min(vM.y, 100.) * .0006 / max(nv, .30));
vec3 t = vC * vC * (1. + .25 * g * (vC * vC - 1.)); if (uOne > .5) t *= t; float thru = max(t.r, max(t.g, t.b)); if (uPass == 0) { o = vec4(t / thru, 1.); return; }      // its colour alone; how much it lets through goes with what it mirrors, in one blending
    thru *= (uOne > .5 ? (1. - R2) * (1. - R2) : 1. - R2) * (1. - dirt * .7);
    vec3 R = reflect(-V, N), q = max((uOwn[0].xyz - vP) / (R + 1e-6), (uOwn[1].xyz - vP) / (R + 1e-6)); vec2 at = octEnc(normalize(vP + R * max(min(q.x, min(q.y, q.z)), 0.) - uOwn[2].xyz)); vec3 c; if (bend.x + bend.y + bend.z < 1e-4) c = flatEnv(at, uOwn[2].w); else c = textureLod(uEnv, vec3(clamp(at, .5 / 64., 1. - .5 / 64.), uOwn[2].w), 0.).rgb; c *= uDim2 * .72 /* small and round: part of what its far wall gives back is lost in the near one */;
    if (!gl_FrontFacing) c *= 1. - smoothstep(uFade - 1.8, uFade - .3, dist);
    o = vec4(c * R2 * (1. - dirt) + vE * uDim2 * dirt * .55, thru);
}
#else
void main() {
    bool silver = vM.y > 240.; if (silver && uPass == 0) { o = vec4(1.); return; }      // a mirror has a black back of its own: nothing to dim
    vec2 fw = fwidth(vUV);      // before the discard: after it undefined
    vec2 at = gl_FragCoord.xy * uRes.zw; float zb = textureLod(uDepth, at, 0.).r; if (gl_FragCoord.z > zb) discard;
    // a mirror (Kit::mirror): nothing comes through, and it shows the room drawn for it, a little greener with every step into the glass
    if (silver && inPane(vP, vec3(uPl.xyz)) && abs(dot(normalize(vN), uPl.xyz)) > .9995) { vec4 m = roomPane(at); if (m.a > .97) { o = vec4(m.rgb * uDim2 * .90 * mix(vec3(1.), vC * vC, .6) + vE * uDim2 * .004, 1.); return; } }
    vec3 V = uCam.xyz - vP; float dist = length(V); V /= dist; vec3 N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V));
    // two faces: each gives back F, and light goes to and fro between them; the way through the sheet is longer aslant
    float F = .043 + .957 * pow(1. - nv, 5.), R2 = 2. * F / (1. + F), way = 1. / sqrt(1. - (1. - nv * nv) * .433); vec3 tint = pow(vC * vC, vec3(way)); float dirt = min(.5, smear(vUV, max(fw.x, fw.y)) * min(vM.y, 100.) * .04 / max(nv, .30)), frost = sat((vM.y - 100.) * .01) * (.88 + .24 * vnoise(vUV * vec2(2.3, 1.1)));      // cloudy glass: what comes from outside is spread, and the pane shines with the day
    if (silver) { frost = 0.; dirt *= .4; R2 = .90; } vec3 wet = vM.z > .5 && vM.z < 1.5 ? beads(vUV, max(fw.x, fw.y)) : vec3(0.); if (uPass == 0) { o = vec4(tint * (1. - R2) * (1. - dirt * .7) * (1. - .80 * frost) * (1. - .85 * wet.z), 1.); return; }
    vec3 R = reflect(-V, N), T = normalize(vec3(-N.y, N.x, 1e-4)); R = normalize(R + T * (vnoise(vUV * 1.1 + 3.) - .5) * .006 + vec3(0., 0., 1.) * (vnoise(vUV * 1.3 + 9.) - .5) * .004);
    vec3 near = vP + N * .12; bool own = all(greaterThan(near, uOwn[0].xyz)) && all(lessThan(near, uOwn[1].xyz)); vec3 c = own ? roomSeen(vP, R, uOwn[0], uOwn[1], uOwn[2]) : roomSeen(vP, R, uEye[0], uEye[1], uEye[2]);
    c *= uDim2; if (inPane(vP, N)) { vec4 m = roomPane(at); c = mix(c, m.rgb * uDim2, m.a); } else if (uHave > .5) {      // the last picture, where the ray meets something in it
        float rnd = ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)), len = 30.; vec4 a = uVP * vec4(vP + N * .02, 1.), d = uVP * vec4(R, 0.); if (a.w + d.w * len < .3) len = (.3 - a.w) / d.w; float t = 0., tp = 0.; bool hit = false;
        for (int i = 0; i < 28; i++) { tp = t; float u = (float(i) + rnd) / 28.; t = len * u * u; vec4 q = a + d * t; vec3 s = q.xyz / q.w * .5 + .5; if (any(lessThan(s.xy, vec2(0))) || any(greaterThan(s.xy, vec2(1)))) break; float dz = linZ(s.z) - linZ(textureLod(uDepth, s.xy, 0.).r); if (dz > 0. && dz < max(.20, (t - tp) * 1.4)) { hit = true; break; } }
        if (hit) { for (int i = 0; i < 5; i++) { float m = (t + tp) * .5; vec4 q = a + d * m; vec3 s = q.xyz / q.w * .5 + .5; if (linZ(s.z) > linZ(textureLod(uDepth, s.xy, 0.).r)) t = m; else tp = m; }
            vec4 q = a + d * t; vec2 uv = q.xy / q.w * .5 + .5; float dh = textureLod(uDepth, uv, 0.).r; if (dh < 1.) { vec4 pv = uPrevVP * vec4(worldPos(uv, dh), 1.); vec2 e = min(uv, 1. - uv); c = mix(c, min(textureLod(uPrev, pv.xy / pv.w * .5 + .5, 0.).rgb, vec3(60. * max(1., uIn0.w))), smoothstep(0., .06, min(e.x, e.y))); } } }
    o = vec4(c * R2 * (1. - dirt) * mix(vec3(1.), tint, .4) + vE * uDim2 * (dirt * .55 + frost * .05) + uDay * uDim2 * tint * frost * .20 + (wet.z > 0. && uHave > .5 ? textureLod(uPrev, clamp(at - wet.xy * vec2(.05, .09), .002, .998), 2.).rgb * wet.z * .8 : vec3(0.)) /* each bead shows the view upside down */, 1.);
}
#endif
