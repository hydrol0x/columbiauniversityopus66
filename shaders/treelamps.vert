// One lamp of the strings in the trees of College Walk: a point as wide as its glass, and never narrower than the pixels can show without flicker (src/treelamps.cpp).
// POOL: the light that it throws on what lies within a hand's breadth of it, for trees close by.
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aD; layout(location = 2) in float aK; uniform vec4 uAt, uTurn /* turn, seed, lumens */; uniform vec2 uThin; flat out vec4 vC; flat out vec3 vAt;
const float REACH = .085; const vec3 LAMPCOL = vec3(1., .84, .50);      // warm white, as a telephone shows it at night
uniform float uBend;
#include "bent.glsl"
void main() {
    float rank = float(gl_VertexID), keep = clamp((uThin.y - rank) / max(uThin.y - uThin.x, 1.), 0., 1.); vec3 p = aP * uAt.w; vec2 r = uTurn.xy; float k = floor(aK * 255. + .5), lv = mod(k, 4.), aW = lv < .5 ? 0. : lv < 1.5 ? .07 : lv < 2.5 ? .28 : .5, lit = floor(k * .25) / 63. * uTurn.w;
    float wind = aW * (.018 + .05 * aW) * SWAY; vec3 w0 = uAt.xyz + p * .35; p.xy += wind * vec2(sin(WINDT * 1.3 + w0.x + uTurn.z * 40.) + .5 * sin(WINDT * 2.9 + w0.y * 1.7), cos(WINDT * 1.1 + w0.y + uTurn.z * 17.)) * min(1., p.z * .12);      // with its twig: the same words as in gbuffer.vert
    p = vec3(p.x * r.x - p.y * r.y, p.x * r.y + p.y * r.x, p.z); if (uBend < -1.5) p.xy = bent(p.xy, uBend); p += uAt.xyz; vec3 d = vec3(aD.x * r.x - aD.y * r.y, aD.x * r.y + aD.y * r.x, aD.z), v = uCam.xyz - p; float dist = length(v); v /= dist; vAt = p;
#ifdef POOL
    gl_Position = seat(p, 0.); float z = max(gl_Position.w, .05), px = uProj[1][1] * uRes.y * .5 / z, far = 1. - smoothstep(2.5, 4.5, dist); vec2 e = abs(gl_Position.xy) / z;
    gl_PointSize = min(2. * REACH * px + 2., 400.); vC = vec4(LAMPCOL * (lit * LAMPS * far * smoothstep(1., .92, max(e.x, e.y))), 1.); if (far <= 0. || dot(d, v) < -.6 || lit <= 0.) gl_Position = vec4(2., 2., 2., 1.);
#else
    p += v * min(.016, dist * .2); gl_Position = seat(p, 0.); float z = max(gl_Position.w, .05), px = uProj[1][1] * uRes.y * .5 / z, see = mix(.55, 1.45, clamp(dot(d, v) * .5 + .5, 0., 1.));      // a metre there is px pixels; brightest towards its tip
    // Farther off the spots, never narrower than the pixels, run together and the light of a whole row adds up in each: it was one white patch (docs/interact/strings_afar.jpg). So the fewer pixels a metre has, the more is held back; the light on the ground is reckoned elsewhere (stringLight)
    float R = sqrt(1.55 * 1.55 + px * px * .0032 * .0032), I = lit * keep * see * LAMPS * px * px * mix(.02, .30, smoothstep(0., 1., clamp(log2(px * .25) * .20, 0., 1.))), top = 3. * I / (3.1416 * R * R); gl_PointSize = 2. * R + 1.; vC = vec4(LAMPCOL * min(top, 1400. * LAMPS), R);
    if (keep <= 0. || lit <= 0.) gl_Position = vec4(2., 2., 2., 1.);
#endif
}
