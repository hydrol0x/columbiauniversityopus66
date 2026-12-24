layout(location = 0) in vec3 aP; layout(location = 1) in vec4 iP; layout(location = 2) in vec4 iQ; layout(location = 3) in vec4 iP0; layout(location = 4) in vec4 iQ0; layout(location = 5) in vec4 iC;
// Leaves on their way down, bees and butterflies (src/aloft.cpp). iP: place, half its length or span; iQ: how it is turned; iP0, iQ0: the same in the last frame, w of the place: 0 lobed 1 oval 2 narrow leaf, 4 bumblebee 5 honeybee
// 6 carpenter bee, 8 .. 12 butterflies; iC: colour of a leaf or how high the wings are held now and before, a random number. aP: place on a sheet, which part. Insects look along x, y is their left.
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vE; flat out vec4 vC; flat out float vForm;
vec3 turned(vec3 p, vec4 q) { return p + 2. * cross(q.xyz, cross(q.xyz, p) + q.w * p); }
vec3 ball(vec2 u) { float a = u.x * 6.2831853, b = u.y * 3.14159265; return vec3(cos(b), sin(b) * cos(a), sin(b) * sin(a)); }
vec3 wing(vec2 u, float a, float side) { float o = u.x * 1.06; a += .12 * o; return vec3(.10 - (u.y * 1.6 - .47), -side * o * cos(a), .03 + o * sin(a)); }      // side: 1 right
void main() {
    float s1 = fract(iC.w * 7.3), s2 = fract(iC.w * 17.9), s3 = fract(iC.w * 31.7); vec3 p, p0, n; vE = vec3(aP.xy, aP.z);
    if (iP0.w < 3.) {
        vec2 e = vec2(mix(-1.62, 1.05, aP.x), mix(-1., 1., aP.y) * (iP0.w < .5 ? 1.02 : iP0.w < 1.5 ? .52 : .32)); vE.xy = e;
        float bend = mix(-.10, .34, s1), fold = mix(.05, .40, s2), wave = .07 * s3, ph = iC.w * 40.; p = p0 = vec3(e, bend * e.x * e.x + fold * abs(e.y) + wave * sin(e.x * 4. + ph) * e.y); n = normalize(vec3(-2. * bend * e.x - wave * 4. * cos(e.x * 4. + ph) * e.y, -fold * sign(e.y) * smoothstep(0., .1, abs(e.y)) - wave * sin(e.x * 4. + ph), 1.));      // dry leaves are hollow like boats
    } else if (aP.z < 3.5) {      // the round parts
        vec3 b = ball(aP.xy); if (iP0.w > 7.) { float t = b.x * .5 + .5; vec3 r = vec3(.30, .040 + .030 * smoothstep(.45, .75, t) - .012 * smoothstep(.85, 1., t), 0.); p = vec3(b.x * r.x - .02, b.yz * r.y + vec2(0., .01)); n = normalize(vec3(b.x * .3, b.yz)); vE.x = p.x; }
        else { bool fine = abs(iP0.w - 5.) < .5; vec3 r, c; if (aP.z < 1.5) r = vec3(.17, .25, .23), c = vec3(.80, 0., -.06); else if (aP.z < 2.5) r = vec3(.34, .36, .35) * (fine ? .88 : 1.06), c = vec3(.34, 0., .04); else r = vec3(.62, .37, .35) * (fine ? vec3(1.02, .84, .84) : vec3(1.)), c = vec3(-.44, 0., -.05); p = c + b * r; if (aP.z > 2.5) p.z -= .16 * (.2 - p.x) * (.2 - p.x); n = normalize(b / r); vE.x = p.x; }
        p0 = p;
    } else if (iP0.w > 7.) { float side = aP.z < 4.5 ? 1. : -1.; p = wing(aP.xy, iC.x, side); p0 = wing(aP.xy, iC.y, side); float a = iC.x + .24 * aP.x; n = vec3(0., side * sin(a), cos(a)); }
    else {      // wings of a bee: a haze while they beat, else laid back over the abdomen
        float side = mod(aP.z, 2.) < .5 ? 1. : -1., back = aP.z > 5.5 ? 1. : 0.; vec2 e = aP.xy * 2. - 1.; float L = mix(.62, .44, back), W = mix(.36, .28, back) * (iC.x > .5 ? 1.25 : .55), o = (e.x + 1.) * L, sw = iC.x > .5 ? .10 + .45 * back : 1.18 + .12 * back; p = p0 = vec3(.40 - .12 * back, side * -.16, .30) + vec3(-sin(sw) * o + cos(sw) * e.y * W, -side * (cos(sw) * o + sin(sw) * e.y * W), (iC.x > .5 ? .18 : .10) * o); n = vec3(0., 0., 1.); }
    vec3 w = iP.xyz + turned(p * iP.w, iQ); vP = w; vN = turned(n, iQ); vC = iC; vForm = iP0.w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(iP0.xyz + turned(p0 * iP.w, iQ0), 1.); gl_Position = uVP * vec4(w, 1.);
}
