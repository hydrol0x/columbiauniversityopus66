// The gap between a shoe and the ground (src/soles.cpp): a box round each sole, from a hand below it to just over its edge
layout(location = 0) in vec4 aA; layout(location = 1) in vec4 aB; flat out vec4 vA, vB; flat out float vFar; out vec3 vE;      // from the eye: the heel and the ball of the sole; w: the size of the shoe, how high it is over the ground
void main() {
    int k = gl_VertexID, f = k / 6, c = int[6](0, 1, 2, 2, 1, 3)[k % 6]; if ((f == 0 || f == 3 || f == 4) && c != 0 && c != 3) c = 3 - c; vec3 q = f < 2 ? vec3(c & 1, c >> 1, f) : f < 4 ? vec3(c & 1, f - 2, c >> 1) : vec3(f - 4, c & 1, c >> 1); vec2 a = aB.xy - aA.xy; float l = max(length(a), 1e-3); a /= l;
    float x = mix(-.17, l + .22, q.x), y = mix(-.17, .17, q.y), low = min(aA.z, aB.z), top = max(aA.z, aB.z); vE = vec3(aA.xy + a * x + vec2(-a.y, a.x) * y, mix(low - .16, top + .05, q.z)); vA = aA; vB = aB; vFar = length(aA.xyz); gl_Position = seat(vE + uCam.xyz, 0.); }
