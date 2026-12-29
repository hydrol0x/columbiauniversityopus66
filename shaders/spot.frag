// The lit picture is multiplied by this: a tight dark line under a foot and a wider, weaker one round it. Only where the picture shows something at the height of the foot, so that nothing falls on what lies lower or stands before it
flat in vec4 vAt, vSize; in vec3 vP; layout(location = 0) out vec4 o; uniform sampler2D uDepth;
void main() {
    float zb = textureLod(uDepth, gl_FragCoord.xy * uRes.zw, 0.).r; vec3 e = vP - uCam.xyz, P = e * (linZ(zb) / linZ(gl_FragCoord.z)) - (vAt.xyz - uCam.xyz); float far = length(e);      // reckoned from the eye: coordinates of the map are too coarse
    if (zb >= 1. || abs(P.z) > .012 + .0012 * far) { o = vec4(1.); return; }
    float c = cos(vAt.w), s = sin(vAt.w), least = min(vSize.x, vSize.y), r = vSize.z > 1.5 ? .06 : mix(min(.006, least), least, vSize.z), wide = clamp(least * 1.2, .032, .10); vec2 q = abs(vec2(P.x * c + P.y * s, P.y * c - P.x * s)) - vSize.xy + r;
    float in_ = length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r, d = max(in_, 0.), px = far * uRes.w; /* a line thinner than a point of the picture is spread over that point */ float line = .010 + .6 * px, k = (.55 * (.010 / line) * exp(-d / line) + .40 * exp(-d / wide)) * smoothstep(-.014, -.003, in_);      // nothing on the upper side of a thin plate
    if (vSize.z > 1.5) k = .20 * exp(-d * d / .02);
    o = vec4(vec3(1. - k * vSize.w * smoothstep(18., 12., far)), 1.); }
