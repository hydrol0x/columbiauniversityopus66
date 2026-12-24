layout(location = 0) in vec3 aP; layout(location = 1) in vec4 iP; layout(location = 2) in vec4 iQ; layout(location = 3) in vec4 iP0; layout(location = 4) in vec4 iQ0; layout(location = 5) in vec4 iC;
// Leaves on their way down (src/aloft.cpp). iP: place, half its length; iQ: how it is turned; iP0, iQ0: the same in the last frame, w of the place: 0 lobed 1 oval 2 narrow; iC: colour, a random number.
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec2 vE; flat out vec4 vC; flat out float vForm;
vec3 turned(vec3 p, vec4 q) { return p + 2. * cross(q.xyz, cross(q.xyz, p) + q.w * p); }
void main() {
    float s1 = fract(iC.w * 7.3), s2 = fract(iC.w * 17.9), s3 = fract(iC.w * 31.7); vec2 e = vec2(mix(-1.62, 1.05, aP.x), mix(-1., 1., aP.y) * (iP0.w < .5 ? 1.02 : iP0.w < 1.5 ? .52 : .32));
    float bend = mix(-.10, .34, s1), fold = mix(.05, .40, s2), wave = .07 * s3, ph = iC.w * 40.; vec3 p = vec3(e, bend * e.x * e.x + fold * abs(e.y) + wave * sin(e.x * 4. + ph) * e.y); vec3 n = normalize(vec3(-2. * bend * e.x - wave * 4. * cos(e.x * 4. + ph) * e.y, -fold * sign(e.y) * smoothstep(0., .1, abs(e.y)) - wave * sin(e.x * 4. + ph), 1.));      // dry leaves are hollow like boats
    vec3 w = iP.xyz + turned(p * iP.w, iQ); vP = w; vN = turned(n, iQ); vE = e; vC = iC; vForm = iP0.w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(iP0.xyz + turned(p * iP.w, iQ0), 1.); gl_Position = uVP * vec4(w, 1.);
}
