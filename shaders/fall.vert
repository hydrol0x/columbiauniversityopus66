// Falling drops and flakes, and the splashes of drops on the ground. There are no meshes and no lists: each is worked out from its number. They fill boxes of three sizes that travel with the eye and repeat, so that one meets the same drop again only
// after it has fallen through. Rain: a streak as long as the drop goes past the eye while the shutter is open, as wide as the drop (1 to 4 mm; never thinner than a pixel, but then paler by as much), and wide and faint where it
// passes close before the eye, which looks into the distance. Most drops are small and slow; they come in veils that drift with the wind. Snow: flakes of 2 to 10 mm that swing as they sink.
// uKind 0 rain, 1 snow, 2 splashes
uniform int uKind; uniform vec4 uBox; uniform vec3 uGo;      // size of the box in metres; how much each stands for; shutter in seconds; mm of rain an hour; uGo: how the eye moves, m/s
uniform vec3 uOff[4], uVel[4]; uniform sampler2D uLights; uniform highp usampler2D uLG; uniform mat4 uRainI; uniform sampler2D uSky;
#include "rainmap.glsl"
out vec2 vQ; flat out vec4 vC; flat out float vZ; flat out vec3 vR;
vec3 hash3(float n) { vec3 p = fract(vec3(n) * vec3(.1031, .1030, .0973) + vec3(.11, .37, .73)); p += dot(p, p.yzx + 33.33); return fract((p.xxy + p.yzz) * p.zyx); }
vec3 lampsAt(vec3 P) {
    vec3 c = vec3(0.); if (LAMPS <= 0.) return c; ivec2 cell = ivec2((P.xy - uGrid.xy) * uGrid.z), n = textureSize(uLG, 0); if (cell.x < 0 || cell.y < 0 || cell.x >= n.x / 7 || cell.y >= n.y) return c; uvec4 A = texelFetch(uLG, cell, 0); bool night = uHour.w > .5; int most = uKind == 1 && night ? 8 : 4;
    for (int i = 0; i < most; i++) { if (i == 4) A = texelFetch(uLG, cell + ivec2(n.x / 7, 0), 0); uint id = A[i & 3]; if (id == 0u) break; vec4 l0 = texelFetch(uLights, ivec2(0, int(id) - 1), 0), l1 = texelFetch(uLights, ivec2(1, int(id) - 1), 0); if (night) l0.w = texelFetch(uLights, ivec2(2, int(id) - 1), 0).w; vec3 L = l0.xyz - P; float d2 = dot(L, L), w = d2 / (l0.w * l0.w); w = sat(1. - w * w); if (w <= 0. || l1.w > SWITCH) continue; float mu = dot(normalize(uCam.xyz - P), -L / sqrt(d2)); c += l1.rgb * w * w / max(d2, .25) * (uKind == 1 ? .14 : .05 + .5 * pow(sat(mu), 6.)); }      // rain throws the light of a lamp mostly onwards, snow to all sides
    // and all the lamps farther off, as lamps.glsl lays them on the ground: without them flakes fell as black specks before snow that these lamps had lit
    if (night) { vec4 t = vec4(texelFetch(uLG, cell + ivec2(n.x / 7 * 2, 0), 0)); float H = t.y / 1024., h = P.z - (t.w / 128. - 100.); c += vec3(1., .92, .76) * (H * (1. + 3.2 * exp(-H / 12.)) * mix(1., .35, sat((h - 2.) / 12.)) * 2.4 * (uKind == 1 ? .21 : .05)); }
    return c * LAMPS;
}
void main() {
    float id = float(gl_InstanceID); vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); vQ = q * 2. - 1.; gl_Position = vec4(2., 2., 2., 1.); vC = vec4(0.); vZ = 0.; vR = vec3(0.); vec3 h = hash3(id + uBox.x * 17.), k = hash3(id * 1.37 + 91.); float pxm = 2. / (uProj[1][1] * uRes.y);      // a pixel in metres, a metre away
    vec3 sky = uSkySH[0].rgb * .95 + uSkySH[2].rgb * .25;
    if (uKind == 2) {
        float t = TIME * 5. + h.x * 31., n = floor(t), f = t - n; vec3 r = hash3(id * 3.1 + mod(n, 512.) * 7.7); if (f > .55) return; f /= .55; vec2 at = uCam.xy + (r.xy - .5) * uBox.x; vec4 s = uRainM * vec4(at, uCam.z - 1.6, 1.); vec2 u = s.xy * .5 + .5; float z = textureLod(uRain, u, 0.).r; if (z >= 1. || any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return; vec3 P = (uRainI * vec4(vec3(u, z) * 2. - 1., 1.)).xyz;
        vec3 E = uCam.xyz - P; float D = length(E); if (D > uBox.x * .5 || D < .4) return; float w = (.006 + .016 * f) * (.6 + .8 * r.z), tall = (.010 + .022 * r.z) * sin(3.14 * min(1., f + .15)); w = max(w, pxm * D * .6); vec3 side = normalize(vec3(E.y, -E.x, 0.)); P += side * vQ.x * w + vec3(0., 0., q.y * max(tall, pxm * D) + .002); gl_Position = uVP * vec4(P, 1.); vZ = D - .06; vC = vec4(sky * .9 + lampsAt(P), .34 * (1. - f) * smoothstep(uBox.x * .5, uBox.x * .25, D)); return; }
    int c = gl_InstanceID & 7; c = uKind == 1 ? c & 3 : c < 3 ? 0 : c < 6 ? 1 : c - 4; float S = uBox.x; vec3 p = uCam.xyz + (fract(h + (uOff[c] - uCam.xyz) / S) - .5) * S; if (uKind == 1) p += vec3(sin(TIME * (1.1 + k.x) + 6.28 * h.y), cos(TIME * (1.3 + k.y) + 6.28 * h.z), 0.) * (.05 + .12 * k.z);
    vec3 E = p - uCam.xyz; float D = length(E), vz = -(uView * vec4(p, 1.)).z; if (vz < .30 || D > S * .5) return; vec4 c0 = uVP * vec4(p, 1.); if (abs(c0.x) > c0.w * 1.15 || abs(c0.y) > c0.w * 1.3) return; if (openTo(p, 0., 0., 1) < .5) return; if (uIn0.w > 0. && all(greaterThan(p, uIn0.xyz)) && all(lessThan(p, uIn1.xyz))) return;      // in the room where the eye is nothing falls, also when it is drawn without its building
    float edge = smoothstep(S * .5, S * .38, D) * smoothstep(.4, uKind == 0 ? 1.6 : 1.4, vz), pm = pxm * vz;
    if (uKind == 0) {
        float mm = (c == 0 ? .8 : c == 1 ? 1.4 : c == 2 ? 2.2 : 3.2) * (.8 + .4 * k.x) * .001 * uBox.y, blur = .0045 * abs(1. - vz / 12.) * step(vz, 12.), w = sqrt(mm * mm + blur * blur), a = mm / w; float w1 = max(w, pm * 1.1); a *= min(1., w / w1); w = w1;
        vec3 v = uVel[c] * (.92 + .16 * k.z) + (hash3(id * 2.3 + 5.) - .5) * vec3(.9, .9, 0.) - uGo; float len = length(v) * uBox.z; vec3 dir = v / max(length(v), .1), side = normalize(cross(dir, E)); p += dir * (q.y - .5) * (len + w) + side * vQ.x * w * .5; gl_Position = uVP * vec4(p, 1.); vZ = vz;
        vec2 dr = p.xy - uVel[1].xy * TIME; float veil = mix(1., .25 + 1.5 * smoothstep(.25, .75, vnoise(dr * .11) * .65 + vnoise(dr * .37 + 9.) * .35), smoothstep(3., 12., vz) * smoothstep(1., 12., uBox.w));      // gusts drive it past in sheets
        vR = vec3(6.28 * k.z, 1.5 + 5. * k.x, .55 * k.y * smoothstep(9., 3., vz)); vC = vec4(sky * (.62 + .35 * k.y) + lampsAt(p), a * edge * veil * mix(.095, .15, smoothstep(2., 10., vz))); }
    else {
        float mm = mix(.003, .012, k.x * k.x) * uBox.y, w = max(mm, pm * 1.3), a = min(1., 3. * mm * mm / (w * w)); vec4 v = uView * vec4(p, 1.); v.xy += vQ * w * .5 * vec2(1., .8 + .4 * k.y); gl_Position = uVP * vec4(p + (transpose(mat3(uView)) * vec3(vQ * w * .5 * vec2(1., .8 + .4 * k.y), 0.)), 1.); vZ = vz; vec3 to = normalize(E); vec3 behind = textureLod(uSky, skyUV(normalize(vec3(to.xy, max(to.z, .04)))), 6. + uSkySH[3].w).rgb * mix(1., 1.6, uFogCol.w) * .80;      // ice lets the light through that comes from behind it: before a glowing night sky flakes stood as black dots
        vC = vec4(mix(sky * .92, max(sky * .92, behind), .75) + lampsAt(p), a * edge * .92); }
}
