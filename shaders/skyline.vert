// The city beyond the detailed blocks (src/skyline.cpp).
layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aC; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aE;
#ifdef TREES
out vec3 vP; out vec2 vUV; flat out vec4 vC; flat out vec2 vE;      // a card that turns to the eye: single crowns, or a row of them farther off
void main() { float s = aE.z * 63.75, h = s < 16. ? s * 1.05 + 2. : 14. + s * .08; vec2 d = normalize(aP.xy - uCam.xy); vUV = vec2(aN.x, aN.y); vC = aC; vE = vec2(s, h); vP = aP + vec3(vec2(d.y, -d.x) * aN.x * s * .5, aN.y * h - .5); gl_Position = uVP * vec4(vP, 1.); }
#else
out vec3 vP; flat out vec3 vN; out vec2 vUV; flat out vec4 vC; out float vA; flat out vec3 vE;
void main() { vP = aP; vN = aN.xyz; vUV = aUV / 256.; vC = aC; vA = aE.x; vE = vec3(aE.y, aE.zw * 255. / 40.); gl_Position = uVP * vec4(aP, 1.); }
#endif
