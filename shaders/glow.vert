// Light in the air between the drops. uKind 0: the halo of a lamp in fog, mist and rain, one square for each lamp; 1: a stroke of lightning, 64 pieces of the stem and five forks of 24.
uniform int uKind; uniform sampler2D uLights; uniform vec4 uBolt;      // foot of the stroke (xy from the eye), its light, a number of its own
out vec2 vQ; flat out vec4 vC; flat out vec2 vD;
vec2 wander(float t, float s) { vec2 a = vec2(0.); float f = 3., k = 95.; for (int i = 0; i < 5; i++) { a += k * (vec2(vnoise(vec2(t * f, s + float(i) * 7.1)), vnoise(vec2(t * f, s + 50. + float(i) * 3.3))) - .5); f *= 2.3; k *= .5; } return a; }
vec3 stem(float t) { return vec3(wander(t, uBolt.w), (1. - t) * 560.); }
void main() {
    vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); gl_Position = vec4(2., 2., 2., 1.); vQ = q * 2. - 1.; vC = vec4(0.); vD = vec2(0.);
    if (uKind == 0) {
        vec4 l0 = texelFetch(uLights, ivec2(0, gl_InstanceID), 0), l1 = texelFetch(uLights, ivec2(1, gl_InstanceID), 0); if (l1.w > SWITCH) return; vec3 E = l0.xyz - uCam.xyz; float d = length(E), R = 5.; vec4 v = uView * vec4(l0.xyz, 1.); if (d > 260. || d < 1. || v.z > -.5) return;
        gl_Position = uProj * vec4(v.xy + vQ * R, v.z, 1.); vQ *= R; vD = vec2(d, -v.z); vC = vec4(l1.rgb * LAMPS * uFog.x * .25 * exp(-uFog.x * d) * smoothstep(260., 160., d), R);
    } else {
        int i = gl_InstanceID; float t, s; vec3 a, b; float w = 1.; if (i < 64) { t = float(i) / 64.; a = stem(t); b = stem(t + 1. / 64.); } else {
            i -= 64; int f = i / 24; float k = float(i % 24) / 24., sd = uBolt.w * 1.7 + float(f) * 13.; vec2 h = hash22(vec2(sd, 3.)); t = .08 + .62 * h.x; vec3 o = stem(t); vec2 dir = (hash22(vec2(sd, 9.)) - .5) * 2.; float len = .16 + .22 * h.y; vec2 w0 = wander(0., sd);
            a = o + vec3(dir * 190. * len * k * 2. + (wander(k * len, sd) - w0) * .8, -k * len * 560.); k += 1. / 24.; b = o + vec3(dir * 190. * len * k * 2. + (wander(k * len, sd) - w0) * .8, -k * len * 560.); w = .5 * (1.1 - k); }
        vec3 base = vec3(uCam.xy + uBolt.xy, 0.); vec4 A = uVP * vec4(base + a, 1.), B = uVP * vec4(base + b, 1.); if (A.w < 1. || B.w < 1.) return; vec2 e = (B.xy / B.w - A.xy / A.w) * vec2(uRes.x / uRes.y, 1.), n = normalize(vec2(-e.y, e.x) + 1e-6); vec4 c = q.x < .5 ? A : B; float px = max(1.6 / uRes.y, .9 / (A.w * .6)) * (w < 1. ? .7 : 1.); c.xy += n * vec2(uRes.y / uRes.x, 1.) * vQ.y * px * 2. * c.w; gl_Position = c; vD = vec2(length(uBolt.xy)); vC = vec4(vec3(.78, .86, 1.) * uBolt.z * w * exp(-uFog.x * .5 * vD.x), 0.); }
}
