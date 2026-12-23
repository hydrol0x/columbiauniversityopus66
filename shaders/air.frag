// The three tables behind the sky: 0 what the air lets through, 1 light scattered more than once, 2 the clear sky as a panorama; and 3 one slice of the noise the clouds are made of.
in vec2 vUV; layout(location = 0) out vec4 o; uniform int uPart; uniform float uSlice;
#include "air.glsl"
uint h3(ivec3 q) { uvec3 p = uvec3(q); uint h = p.x * 374761393u ^ p.y * 668265263u ^ p.z * 2147483647u; h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; h *= 2246822519u; return h ^ (h >> 13); }
ivec3 wrap(ivec3 q, int n) { return ((q % n) + n) % n; }
float grad(ivec3 q, vec3 f, int n, int s) { uint h = h3(wrap(q, n) + s * 131) & 15u; float U = h < 8u ? f.x : f.y, V = h < 4u ? f.y : h == 12u || h == 14u ? f.x : f.z; return ((h & 1u) != 0u ? -U : U) + ((h & 2u) != 0u ? -V : V); }
float perlin(vec3 p, int n, int s) {      // about -1..1, repeats every n
    ivec3 i = ivec3(floor(p)); vec3 f = fract(p), w = f * f * f * (f * (f * 6. - 15.) + 10.); vec4 a, b; for (int k = 0; k < 4; k++) { ivec3 c = ivec3(k & 1, k >> 1, 0); a[k] = grad(i + c, f - vec3(c), n, s); c.z = 1; b[k] = grad(i + c, f - vec3(c), n, s); }
    a = mix(a, b, w.z); vec2 r = mix(a.xy, a.zw, w.y); return mix(r.x, r.y, w.x);
}
float puffs(vec3 p, int n, int s) { ivec3 i = ivec3(floor(p)); float d = 9.; for (int c = -1; c <= 1; c++) for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) { ivec3 q = i + ivec3(a, b, c); uint h = h3(wrap(q, n) + s * 71); vec3 e = vec3(q) + vec3(h & 1023u, h >> 10 & 1023u, h >> 20 & 1023u) / 1023. - p; d = min(d, dot(e, e)); } return 1. - min(1., sqrt(d)); }      // rounded lobes with creases between them
void main() {
    if (uPart == 0) { float h = vUV.x * 64. - .5, u = (vUV.y * 256. - .5) / 255.; h = max(h, 0.) / 63.; h = h * h * (R1 - R0); float r = R0 + max(h, .001), mu = u * 1.3 - .3, b = r * mu, d = -b + sqrt(max(0., b * b - r * r + R1 * R1)); vec3 od = vec3(0); for (int k = 0; k < 64; k++) { float t = (float(k) + .5) / 64., s = t * t * d, sm; vec3 sr; od += airExt(max(0., sqrt(r * r + s * s + 2. * r * s * mu) - R0), sr, sm) * (d * 2. * t / 64.); } o = vec4(exp(-od), 1); return; }
    if (uPart == 1) { vec2 q = clamp((vUV * 32. - .5) / 31., 0., 1.); float r = R0 + .01 + (R1 - R0 - .02) * q.x, m = q.y * 2. - 1.; vec3 L2 = vec3(0), f = vec3(0), s = vec3(sqrt(max(0., 1. - m * m)), 0, m); for (int k = 0; k < 64; k++) { float z = 1. - 2. * (float(k) + .5) / 64., a = float(k) * 2.39996, w = sqrt(1. - z * z); vec3 F; L2 += airMarch(r, vec3(w * cos(a), w * sin(a), z), s, 20, true, F) / 64.; f += F / 64.; } o = vec4(L2 / (1. - f), 1); return; }
    if (uPart == 2) { vec3 F; o = vec4(min(airMarch(R0 + .06, skyDirOf(vUV), uSun.xyz, 48, false, F) * uE0, vec3(3e4)), 1); return; }
    // r: lobes broken up by smoother waves, g: puffs, b: finer puffs, a: smooth waves; all repeat at the edges of the block
    vec3 p = vec3(vUV, uSlice); float w = (perlin(p * 4., 4, 1) + .5 * perlin(p * 8., 8, 2) + .25 * perlin(p * 16., 16, 3)) / 1.3, c1 = puffs(p * 4., 4, 4), c2 = puffs(p * 9., 9, 5), c3 = puffs(p * 19., 19, 6), c4 = puffs(p * 38., 38, 7); float lobes = c1 * .60 + c2 * .28 + c3 * .12;
    o = vec4(sat(.5 + .42 * w + .62 * (lobes - .50)), sat((c1 * .625 + c2 * .25 + c3 * .125 - .18) * 1.55), sat((c2 * .55 + c3 * .30 + c4 * .15 - .18) * 1.55), sat(.5 + .62 * w));
}
