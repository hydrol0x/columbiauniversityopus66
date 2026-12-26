// The city beyond the detailed blocks (src/skyline.cpp).
#ifdef PACKED      // of a cooked world: as the squares of the still world lie on the card (gbuffer.vert, src/slabs.h), in steps of 1 / 64 m
layout(location = 0) in uvec4 aF; layout(location = 1) in uvec2 aT; uniform usampler2D uTable; vec3 aP; vec4 aN, aC, aE; vec2 aUV;
vec4 bytes(uint x) { return vec4(uvec4(x, x >> 8u, x >> 16u, x >> 24u) & 255u); }
void corner() { uvec4 q = texelFetch(uTable, ivec2(aF.w & 511u, aF.w >> 9u), 0); aP = vec3(ivec3(q.w & 1023u, q.w >> 10u & 1023u, q.w >> 20u & 1023u) - 512) * 1024. + vec3(aF.xyz) / 64.; vec4 n = bytes(q.z); aN = max((n - step(128., n) * 256.) / 127., -1.); aC = bytes(q.x) / 255.; aE = bytes(q.y) / 255.; aUV = vec2(aT & 0xffffffu); }
#else
layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aC; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aE;
void corner() {}
#endif
#ifdef TREES
out vec3 vP; out vec2 vUV; flat out vec4 vC; flat out vec2 vE;      // a card that turns to the eye: single crowns, or a row of them farther off
void main() { corner(); float s = aE.z * 63.75, h = s < 16. ? s * 1.05 + 2. : 14. + s * .08; vec2 d = normalize(aP.xy - uCam.xy); vUV = vec2(aN.x, aN.y); vC = aC; vE = vec2(s, h); vP = aP + vec3(vec2(d.y, -d.x) * aN.x * s * .5, aN.y * h - .5); gl_Position = seat(vP, 0.); }
#else
out vec3 vP; flat out vec3 vN; out vec2 vUV; flat out vec4 vC; out float vA; flat out vec3 vE;
void main() { corner(); vP = aP; vN = aN.xyz; vUV = aUV / 256.; vC = aC; vA = aE.x; vE = vec3(aE.y, aE.zw * 255. / 40.); gl_Position = seat(aP, 0.); }
#endif
