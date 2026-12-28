layout(location = 0) in vec4 aP; layout(location = 1) in vec3 aN; layout(location = 2) in vec3 aUp; layout(location = 3) in vec3 aDn; layout(location = 4) in vec4 iP; layout(location = 5) in vec4 iQ; layout(location = 6) in vec4 iP0; layout(location = 7) in vec4 iQ0; layout(location = 8) in vec4 iW;
// Hawk and gulls in the air (src/soar.cpp). aP: x ahead, y left, z up in metres; w: how far out on the wing, minus on the right, 0 the body; iP: place and size, iQ how it is turned, both also as in the last frame; iW: how high arm and hand are held, now and before
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vUp; out vec3 vDn; out float vS;
#endif
vec3 turned(vec3 p, vec4 q) { return p + 2. * cross(q.xyz, cross(q.xyz, p) + q.w * p); }
vec3 bent(vec3 p, float s, vec2 a, inout vec3 n) {      // shoulder .05 m from the middle, wrist .27 m; the ends of the hand curl up under the load
    float o = abs(s), g = sign(s); if (o < .05) return p; float arm = min(o, .27) - .05, hand = max(o - .27, 0.), curl = a.y + hand * .55, t = o > .27 ? curl : a.x; p.y = g * (.05 + cos(a.x) * arm + cos(curl) * hand); p.z += sin(a.x) * arm + sin(curl) * hand; n = vec3(n.x, n.y * cos(t) - g * n.z * sin(t), n.z * cos(t) + g * n.y * sin(t)); return p; }
void main() {
#ifdef SHADOW
    vec3 n = aN; gl_Position = uLVP * vec4(iP.xyz + turned(bent(aP.xyz, aP.w, iW.xy, n) * iP.w, iQ), 1.); LAID(uLVP)
#else
    vec3 n = aN, n0 = aN, p = bent(aP.xyz, aP.w, iW.xy, n), p0 = bent(aP.xyz, aP.w, iW.zw, n0), w = iP.xyz + turned(p * iP.w, iQ); vP = w; vN = turned(n, iQ); vUp = aUp; vDn = aDn; vS = abs(aP.w);
    vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(iP0.xyz + turned(p0 * iP.w, iQ0), 1.); gl_Position = uVP * vec4(w, 1.);
#endif
}
