in vec2 vUV; layout(location = 0) out vec4 o; uniform usampler2D uMix; uniform sampler2D uTex, uG0, uG1; uniform vec2 uDir; uniform vec2 uAt, uOff; /* what is added to a pixel of the target for its place in the picture, what is taken from that for its place in the packed box */ uniform vec4 uK[13], uBox;
// Light that has gone into skin comes out again some millimetres away, red the farthest: side A's shaders/scatter.frag (Jimenez and others 2015, Separable Subsurface Scattering) for the packed picture of skinlight.glsl. FIRST: across, out of the packed picture; else down, and all of it over the plain picture.
#include "halves.glsl"
#if TIER < 2
const int TAPS = 8;      // every second of the thirteen
#else
const int TAPS = 13;
#endif
vec4 skinAt(ivec2 p) { uvec4 m = texelFetch(uMix, p - ivec2(uOff), 0); return vec4(unpackHalf2x16(m.z), unpackHalf2x16(m.w)); }
void main() {
    ivec2 at0 = ivec2(gl_FragCoord.xy) + ivec2(uAt);
#ifdef FIRST
    vec4 c = skinAt(at0); if (c.a <= 0.) { o = vec4(0.); return; }
    #define LOOK(p) skinAt(ivec2((p) * uRes.xy))
#else
    uvec4 m = texelFetch(uMix, at0 - ivec2(uOff), 0); vec2 k = unpackHalf2x16(m.y); if (k.y <= 0.) discard; vec3 top = vec3(unpackHalf2x16(m.x), k.x); vec4 c = texelFetch(uTex, at0 - ivec2(uOff), 0); if (c.a <= 0.) { o = vec4(top, k.y); return; }
    #define LOOK(p) textureLod(uTex, ((p) * uRes.xy - vec2(uOff)) / vec2(textureSize(uTex, 0)), 0.)
#endif
    vec2 mm = uDir * vec2(uProj[0][0], uProj[1][1]) * (.0005 / c.a); vec3 s = c.rgb * uK[0].rgb, N = octDec(texelFetch(uG1, at0, 0).xy); float rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.) + 37. * uDir.y);
    for (int i = 1; i < TAPS; i++) for (int q = 0; q < 2; q++) { float g = q == 0 ? -1. : 1., u = 1. + (fract(rnd + .25 * g) - .5) / float(i); vec2 at = vUV + mm * (g * uK[i].w * u * u); vec4 t = LOOK(at); float z = (t.a - c.a) * 1000.; z = z * z; float same = smoothstep(-.45, .25, dot(N, octDec(textureLod(uG1, at, 0.).xy))); bool in_ = all(greaterThan(at, uBox.xy)) && all(lessThan(at, uBox.zw)); s += uK[i].rgb * mix(c.rgb, t.rgb, t.a > 0. && in_ ? exp(-z / vec3(14., 4., 2.)) * same : vec3(0.)); }
#ifdef FIRST
    o = vec4(s, c.a);
#else
    o = vec4(s * pow(max(texelFetch(uG0, at0, 0).rgb, .02), vec3(1.7)) + top, k.y);      // light spreads, the skin's own drawing hardly: with half of its colour in the spreading fine lines had half their strength
#endif
}
