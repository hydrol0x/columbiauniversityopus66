// One lamp of the strings in the trees of College Walk: a point as wide as its glass, and never narrower than the pixels can show without flicker (src/treelamps.cpp).
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aD; layout(location = 2) in float aW; uniform vec4 uAt, uTurn; uniform vec2 uThin; flat out vec4 vC;
const float LUMENS = 1.2;      // of one lamp, in the measure of lamps.glsl
void main() {
    float rank = float(gl_VertexID), keep = clamp((uThin.y - rank) / max(uThin.y - uThin.x, 1.), 0., 1.); vec3 p = aP * uAt.w; vec2 r = uTurn.xy;
    float wind = aW * (.018 + .05 * aW) * SWAY; vec3 w0 = uAt.xyz + p * .35; p.xy += wind * vec2(sin(WINDT * 1.3 + w0.x + uTurn.z * 40.) + .5 * sin(WINDT * 2.9 + w0.y * 1.7), cos(WINDT * 1.1 + w0.y + uTurn.z * 17.)) * min(1., p.z * .12);      // with its twig: the same words as in gbuffer.vert
    p = vec3(p.x * r.x - p.y * r.y, p.x * r.y + p.y * r.x, p.z) + uAt.xyz; vec3 d = vec3(aD.x * r.x - aD.y * r.y, aD.x * r.y + aD.y * r.x, aD.z), v = uCam.xyz - p; float dist = length(v); v /= dist; p += v * min(.016, dist * .2);
    gl_Position = uVP * vec4(p, 1.); float z = max(gl_Position.w, .05), px = uProj[1][1] * uRes.y * .5 / z, see = mix(.55, 1.45, clamp(dot(d, v) * .5 + .5, 0., 1.));      // a metre there is px pixels; brightest towards its tip
    float R = sqrt(1.55 * 1.55 + px * px * .0032 * .0032), I = LUMENS * uTurn.w * keep * see * LAMPS * px * px, top = 3. * I / (3.1416 * R * R); gl_PointSize = 2. * R + 1.; vC = vec4(vec3(1., .82, .54) * min(top, 1400. * LAMPS), R);
    if (keep <= 0.) gl_Position = vec4(2., 2., 2., 1.);
}
