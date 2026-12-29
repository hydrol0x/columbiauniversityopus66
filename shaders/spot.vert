// The shade that a thing throws where it touches what it stands on (InsideArt::spots): one square for each foot, a little larger than the foot itself
layout(location = 0) in vec4 aAt; layout(location = 1) in vec4 aSize; flat out vec4 vAt, vSize; out vec3 vP;      // where and how it is turned; half its two sides, how round, how strong
void main() {
    vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1., e = q * (aSize.xy + .05 + 3. * clamp(1.2 * min(aSize.x, aSize.y), .032, .10)); float c = cos(aAt.w), s = sin(aAt.w);
    vP = aAt.xyz + vec3(e.x * c - e.y * s, e.x * s + e.y * c, .001); vAt = aAt; vSize = aSize; gl_Position = seat(vP, 0.); }
