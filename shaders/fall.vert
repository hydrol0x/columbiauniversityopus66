// Falling drops and flakes, and the splashes of drops on the ground. There are no meshes and no lists: each is worked out from its number. They fill boxes of three sizes that travel with the eye and repeat, so that one meets the same drop again only
// after it has fallen through. Rain: a streak as long as the drop falls while the shutter is open, as wide as the drop (1 to 5 mm; never thinner than a pixel, but then paler by as much). Snow: flakes of 2 to 10 mm that swing as they sink.
// uKind 0 rain, 1 snow, 2 splashes
uniform int uKind; uniform vec4 uBox;      // size of the box in metres; how much each stands for; shutter in seconds; -
uniform vec3 uOff[4], uVel[4]; uniform sampler2D uLights; uniform highp usampler2D uLG; uniform mat4 uRainI;
#include "rainmap.glsl"
out vec2 vQ; flat out vec4 vC; flat out float vZ;
vec3 hash3(float n) { vec3 p = fract(vec3(n) * vec3(.1031, .1030, .0973) + vec3(.11, .37, .73)); p += dot(p, p.yzx + 33.33); return fract((p.xxy + p.yzz) * p.zyx); }
vec3 lampsAt(vec3 P) {
    vec3 c = vec3(0.); if (LAMPS <= 0.) return c; ivec2 cell = ivec2((P.xy - uGrid.xy) * uGrid.z), n = textureSize(uLG, 0); if (cell.x < 0 || cell.y < 0 || cell.x >= n.x / 2 || cell.y >= n.y) return c; uvec4 A = texelFetch(uLG, cell, 0);
    for (int i = 0; i < 4; i++) { uint id = A[i]; if (id == 0u) break; vec4 l0 = texelFetch(uLights, ivec2(0, int(id) - 1), 0), l1 = texelFetch(uLights, ivec2(1, int(id) - 1), 0); vec3 L = l0.xyz - P; float d2 = dot(L, L), w = d2 / (l0.w * l0.w); w = sat(1. - w * w); if (w <= 0. || l1.w > SWITCH) continue; float mu = dot(normalize(uCam.xyz - P), -L / sqrt(d2)); c += l1.rgb * w * w / max(d2, .25) * (uKind == 1 ? .09 : .05 + .5 * pow(sat(mu), 6.)); }      // rain throws the light of a lamp mostly onwards, snow to all sides
    return c * LAMPS;
}
void main() {
    float id = float(gl_InstanceID); vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); vQ = q * 2. - 1.; gl_Position = vec4(2., 2., 2., 1.); vC = vec4(0.); vZ = 0.; vec3 h = hash3(id + uBox.x * 17.), k = hash3(id * 1.37 + 91.); float pxm = 2. / (uProj[1][1] * uRes.y);      // a pixel in metres, a metre away
    vec3 sky = uSkySH[0].rgb * .95 + uSkySH[2].rgb * .25;
    if (uKind == 2) {
        float t = TIME * 5. + h.x * 31., n = floor(t), f = t - n; vec3 r = hash3(id * 3.1 + mod(n, 512.) * 7.7); if (f > .55) return; f /= .55; vec2 at = uCam.xy + (r.xy - .5) * uBox.x; vec4 s = uRainM * vec4(at, uCam.z - 1.6, 1.); vec2 u = s.xy * .5 + .5; float z = textureLod(uRain, u, 0.).r; if (z >= 1. || any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return; vec3 P = (uRainI * vec4(vec3(u, z) * 2. - 1., 1.)).xyz;
        vec3 E = uCam.xyz - P; float D = length(E); if (D > uBox.x * .5 || D < .4) return; float w = (.006 + .016 * f) * (.6 + .8 * r.z), tall = (.010 + .022 * r.z) * sin(3.14 * min(1., f + .15)); w = max(w, pxm * D * .6); vec3 side = normalize(vec3(E.y, -E.x, 0.)); P += side * vQ.x * w + vec3(0., 0., q.y * max(tall, pxm * D) + .002); gl_Position = uVP * vec4(P, 1.); vZ = D - .06; vC = vec4(sky * .9 + lampsAt(P), .34 * (1. - f) * smoothstep(uBox.x * .5, uBox.x * .25, D)); return; }
    int c = gl_InstanceID & 3; float S = uBox.x; vec3 p = uCam.xyz + (fract(h + (uOff[c] - uCam.xyz) / S) - .5) * S; if (uKind == 1) p += vec3(sin(TIME * (1.1 + k.x) + 6.28 * h.y), cos(TIME * (1.3 + k.y) + 6.28 * h.z), 0.) * (.05 + .12 * k.z);
    vec3 E = p - uCam.xyz; float D = length(E), vz = -(uView * vec4(p, 1.)).z; if (vz < .30 || D > S * .5) return; vec4 c0 = uVP * vec4(p, 1.); if (abs(c0.x) > c0.w * 1.15 || abs(c0.y) > c0.w * 1.3) return; if (openTo(p, 0., 0., 1) < .5) return;
    float edge = smoothstep(S * .5, S * .38, D) * smoothstep(.5, uKind == 0 ? 2.6 : 1.4, vz), pm = pxm * vz;
    if (uKind == 0) {
        float mm = (1.1 + .9 * float(c) + .5 * k.x) * .001, w = max(mm * uBox.y, pm * 1.15), a = min(1., mm * uBox.y / w), len = length(uVel[c]) * uBox.z; vec3 dir = normalize(uVel[c]), side = normalize(cross(dir, E)); p += dir * (q.y - .5) * len + side * vQ.x * w * .5; gl_Position = uVP * vec4(p, 1.); vZ = vz;
        vC = vec4(sky * .92 + lampsAt(p), a * edge * .20 * (.6 + .8 * k.y)); }
    else {
        float mm = mix(.003, .012, k.x * k.x) * uBox.y, w = max(mm, pm * 1.3), a = min(1., 2. * mm * mm / (w * w)); vec4 v = uView * vec4(p, 1.); v.xy += vQ * w * .5 * vec2(1., .8 + .4 * k.y); gl_Position = uVP * vec4(p + (transpose(mat3(uView)) * vec3(vQ * w * .5 * vec2(1., .8 + .4 * k.y), 0.)), 1.); vZ = vz; vC = vec4(sky * .92 + lampsAt(p), a * edge * .92); }
}
