// One rectangle of print: see src/print.h
layout(location = 0) in vec3 iO; layout(location = 1) in vec3 iR; layout(location = 2) in vec3 iU; layout(location = 3) in vec4 aUV; layout(location = 4) in vec4 aC; layout(location = 5) in vec4 aK; layout(location = 6) in float aF;
uniform vec4 uTurn;      // on the leaf of an open door: round which place it is turned, cosine and sine
uniform vec4 uGl; out vec3 vP; out vec2 vS; flat out vec3 vT; flat out vec3 vB; flat out vec2 vD; flat out vec4 vR; flat out vec4 vC; flat out vec4 vK;
vec3 turned(vec3 v) { return vec3(v.x * uTurn.z - v.y * uTurn.w, v.x * uTurn.w + v.y * uTurn.z, v.z); }
void main() {
    vec3 at = vec3(uTurn.xy, 0.), aO = turned(iO - at) + at, aR = turned(iR), aU = turned(iU);
    vec2 s = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)); vec3 p = aO + aR * s.x + aU * s.y, e = uCam.xyz - p, m = uCam.xyz - (aO + .5 * (aR + aU)); float w = length(aR), h = length(aU), d = length(m);
    vP = p; vS = s; vD = vec2(w, h); vT = aR / max(w, 1e-6); vB = aU / max(h, 1e-6); vK = floor(aK + .5); vR = aUV / (vK.x < 2.5 ? uGl.xyxy : vec4(vK.x < 3.5 || abs(vK.x - 17.) < .5 || abs(vK.x - 19.) < .5 ? 2048. : 65535.)); vC = aC; vC.a *= clamp((aF - d) / (aF * .3), 0., 1.);
    float l = length(e); p += e / l * min(.0012 * l, .05);      // a little nearer to the eye than what it lies on
    gl_Position = seat(p, 8.); if (vC.a <= 0. || dot(cross(aR, aU), m) <= 0.) gl_Position = vec4(2., 2., 2., 1.);
}
