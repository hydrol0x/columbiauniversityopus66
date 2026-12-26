// How an own head looks at the door: all shading in one place, so that it can be exchanged for side A's (their face.frag, scatter.frag) once those are built for the page. show.js hands over places, pictures and lights and knows nothing else of it.
// The picture is lit like a portrait in a studio: one large soft light from the upper left, a wide weak one from the right, one from behind that draws the outline, and walls that throw a little back. Everything is linear light up to film().
const HEAD = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
`;
const LIGHT = `
uniform vec3 uEye, uAside, uUp, uTo;      // the camera, and its axes laid level: to the right of the picture, up, towards the camera; the studio turns with it, the person stands on the plate that turns
uniform sampler2D uKeyMap, uTopMap; uniform mat4 uKeyM, uTopM; uniform vec2 uSpan; uniform float uFrame, uFine;      // how far the light from the soft box and from above gets; uSpan: metres that the maps hold across and in depth; uFine: 1 many samples, 0 few
const vec3 KEY = vec3(-.50, .52, .69), FILL = vec3(.74, .06, .67), RIM = vec3(.60, .42, -.68), RIM2 = vec3(-.80, .25, -.55);      // to the right, up, towards the camera
const vec3 KEYC = vec3(1.00, .965, .915) * .92, FILLC = vec3(.90, .955, 1.03) * .25, RIMC = vec3(1.0, .985, .96) * .58, RIM2C = vec3(.88, .95, 1.06) * .30, SKY = vec3(.335, .35, .37), FLOOR = vec3(.185, .170, .155);
vec3 world(vec3 d) { return uAside * d.x + uUp * d.y + uTo * d.z; }
vec3 studio(vec3 d) { return vec3(dot(d, uAside), dot(d, uUp), dot(d, uTo)); }
float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
float grain() { return ign(gl_FragCoord.xy + 5.588238 * mod(uFrame, 64.)); }
float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
// The soft box is wide: the farther what stands in the way, the softer its shadow. x: how much light comes, y: how deep (metres) the place lies behind what the light meets first, for hair
vec2 fromKey(vec3 p, vec3 n) {
  vec3 c = (uKeyM * vec4(p + n * .0016, 1.)).xyz * .5 + .5; float a = grain() * 6.2832, near = 0., many = 0.; int N = uFine > .5 ? 20 : 12; float WIDE = uSpan.x, DEEP = uSpan.y;
  for (int i = 0; i < 10; i++) { float r = sqrt((float(i) + .5) / 10.) * .036 / WIDE, b = a + float(i) * 2.39996; float d = (c.z - textureLod(uKeyMap, c.xy + vec2(cos(b), sin(b)) * r, 0.).r) * DEEP; if (d > .0022) near += d, many += 1.; }
  if (many < .5) return vec2(1., 0.); near /= many; float r0 = clamp(near * .30, .0009, .034), s = 0., deep = 0.;
  for (int i = 0; i < N; i++) { float r = sqrt((float(i) + .5) / float(N)) * r0 / WIDE, b = a + float(i) * 2.39996; float d = (c.z - textureLod(uKeyMap, c.xy + vec2(cos(b), sin(b)) * r, 0.).r) * DEEP; s += smoothstep(.0014 + r * WIDE * .9, .0004 + r * WIDE * .35, d); deep += max(d, 0.); }
  return vec2(s / float(N), deep / float(N)); }
// Open to the sky: hair over a forehead, a chin over a neck, a head over a collar
float fromTop(vec3 p, vec3 n) { vec3 c = (uTopM * vec4(p + n * .004, 1.)).xyz * .5 + .5; float a = grain() * 6.2832 + 1., s = 0.; for (int i = 0; i < 10; i++) { float r = sqrt((float(i) + .5) / 10.) * .05 / uSpan.x, b = a + float(i) * 2.39996; float d = (c.z - textureLod(uTopMap, c.xy + vec2(cos(b), sin(b)) * r, 0.).r) * uSpan.y; s += smoothstep(.006 + r * uSpan.x * .5, .002 + r * uSpan.x * .2, d); } return s / 10.; }
float box(vec3 d, vec3 at, vec2 half_, float soft) {      // a bright window in the direction at, seen in a mirror that is as blurred as soft
  vec3 k = normalize(at), a = normalize(cross(vec3(0., 1., 0.), k)), b = cross(k, a); float z = dot(d, k); if (z < .02) return 0.; vec2 q = abs(vec2(dot(d, a), dot(d, b)) / z), e = half_ + soft; vec2 m = smoothstep(e, max(half_ - soft, vec2(0.)) * .98, q); vec2 w = half_ / (half_ + soft * .55); return m.x * m.y * w.x * w.y; }
// What a mirror of that roughness shows of the studio; key, rim: how much of these lights gets there
vec3 mirror(vec3 dir, float rough, float key, float rim) { vec3 d = studio(dir); float s = .008 + 1.25 * rough * rough + .10 * rough; vec3 wall = mix(FLOOR, SKY, smoothstep(-.45 - rough, .75 + rough * .5, d.y)) * mix(.55, 1.15, smoothstep(-.8, .9, d.z));
  return wall * .85 + KEYC * 5.2 * key * box(d, KEY, vec2(.36, .48), s) + FILLC * 2.6 * box(d, FILL, vec2(.42, .62), s) + (RIMC * 5. * box(d, RIM, vec2(.22, .60), s) + RIM2C * 5. * box(d, RIM2, vec2(.20, .55), s)) * rim; }
vec2 fresnel(float rough, float nv) { vec4 r = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; return vec2(-1.04, 1.04) * a + r.zw; }      // how much a surface throws back, by Karis: times f0, and added
vec3 around(vec3 n, float open) { vec3 d = studio(n); return mix(FLOOR, SKY, smoothstep(-1., 1., d.y)) * mix(.80, 1.12, d.z * .5 + .5) * open; }
// The curve of the film: colours stay what they are up to three quarters of white, brighter ones run gently into it without changing their hue
vec3 film(vec3 c) { c *= 1.06; float p = max(c.r, max(c.g, c.b)), x = min(c.r, min(c.g, c.b)), off = x < .08 ? x - 6.25 * x * x : .04; c -= off * .55; p -= off * .55; const float S = .70, D = 1. - S; if (p > S) { float q = 1. - D * D / (p + D - S); c *= q / p; float g = 1. - 1. / (.15 * (p - q) + 1.); c = mix(c, vec3(q), g); } return max(c, 0.); }
out vec4 o;
void give(vec3 c, float a) { o = vec4(film(c), a); }
`;

// ---- the head: skin, eyes, lashes, brows, teeth, the mouth inside. x of a corner as in side A's face.vert
export const HEAD_VERT = HEAD + `
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aN; layout(location = 2) in vec3 aT; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aX; layout(location = 5) in vec3 aShut; layout(location = 6) in vec3 aShutN;
uniform mat4 uM; uniform vec2 uShut, uGaze; uniform vec3 uPivot[2];
out vec3 vP, vN, vT, vE, vS; out vec2 vUV; out vec4 vX; flat out mat3 vQ;
void main() {
  float kind = floor(aX.x * 255. + .5); bool left = aP.y > 0.; float shut = left ? uShut.x : uShut.y; vec3 p = aP + aShut * shut, n = normalize(aN + aShutN * shut); vE = vec3(0.); vQ = mat3(1.);
  if (kind == 1.) { vec3 m = uPivot[left ? 0 : 1]; float y = uGaze.x + (left ? -.012 : .012), q = uGaze.y; mat3 g = mat3(cos(y), sin(y), 0., -sin(y), cos(y), 0., 0., 0., 1.) * mat3(cos(q), 0., sin(q), 0., 1., 0., -sin(q), 0., cos(q)); vE = p - m; p = m + g * vE; n = g * n; vQ = g; }
  if (kind == 0.) { float low = smoothstep(1.505, 1.470, p.z + .30 * max(p.x + .02, 0.) + .1 * min(p.x + .02, 0.)); p.xy -= normalize(p.xy - vec2(-.045, 0.)) * .010 * low; }      // under a collar cloth lies in front
  vP = p; vN = n; vT = aT; vUV = aUV; vX = vec4(aX.x * 255., aX.yzw); vS = aP; if (vX.x > 3.5) vX.y = mix(.04, .75, smoothstep(.048, .092, aP.x)); gl_Position = uM * vec4(p, 1.);
}`;
export const HEAD_FRAG = HEAD + LIGHT + `
in vec3 vP, vN, vT, vE, vS; in vec2 vUV; in vec4 vX; flat in mat3 vQ; uniform sampler2D uC, uFold, uPore, uEyeP, uHairP; uniform vec3 uHair, uBrow, uIris[2]; uniform vec2 uShut; uniform float uPupil, uBare;      // uBare: no hair over it
vec3 plain(vec3 n, vec3 v, vec3 alb, float open, float rough, float f0, vec2 key) {      // teeth, gums, lashes
  float nv = max(dot(n, v), .03); vec2 f = fresnel(rough, nv); return alb * (around(n, open) + KEYC * key.x * max(dot(n, world(KEY)), 0.) * 1.25 + FILLC * max(dot(n, world(FILL)) * .6 + .4, 0.) * open) + mirror(reflect(-v, n), rough, key.x, open) * (f0 * f.x + f.y) * open; }
// The ball of the eye in millimetres, x ahead: white of radius 15, the clear front a ball of 7.8 set into it, the iris a disc behind that, seen through it bent. After side A's
void eye(vec3 v, vec2 key, float top) {
  const float LIMB = 5.9, C = 8.69, DISC = 13.; vec3 p = vE * 1000., w = transpose(vQ) * v, L = transpose(vQ) * world(KEY); float r = length(p.yz), front = smoothstep(6.5, 5.5, r); vec3 n = normalize(mix(normalize(p), normalize(p - vec3(C, 0., 0.)), front));
  vec3 d = refract(-w, n, 1. / 1.336); vec2 q = p.yz + d.yz * clamp((DISC - p.x) / min(d.x, -.15), 0., 9.); float s = length(q); vec2 e = s > 1e-4 ? q / s : vec2(1., 0.);
  float t = clamp((s - uPupil) / (LIMB - uPupil), 0., 1.); vec3 f = texture(uEyeP, e * (1.6 + t * (LIMB - 1.6)) / 28. + .5, -.5).rgb; float fib = f.r, veins = texture(uEyeP, p.yz / 28. + .5).b;
  vec3 iris = mix(uIris[0], uIris[1], clamp(.50 * f.g + .50 * (1. - t) * (1. - t), 0., 1.)) * (fib * fib * 1.25 + .18); iris *= 1. + 1.1 * clamp(dot(e, -L.yz), 0., 1.) * t * clamp(L.x + .3, 0., 1.); iris *= mix(1., .42, smoothstep(.70, 1., t)); iris *= smoothstep(uPupil - .12, uPupil + .25, s); iris += .0022;
  float out_ = abs(p.y), nose = vP.y > 0. ? -p.y : p.y; vec3 white = mix(vec3(.47, .425, .385), vec3(.40, .265, .225), smoothstep(6.0, 12.5, out_) * .8); white = mix(white, vec3(.55, .20, .16), min(1., veins * 1.4) * mix(.12, .5, smoothstep(6., 11.5, out_))); white = mix(white, vec3(.45, .175, .145) * (.8 + .4 * fib), smoothstep(7.8, 9.6, nose + .5 * veins)); white = mix(white, vec3(.27, .255, .25), smoothstep(7.9, 5.8, r) * .5);
  vec3 a = mix(iris, white, smoothstep(5.05, 6.55, r + .35 * (fib - .5)));
  float lid = mix(.16, 1., smoothstep(.06, .80, vX.y)), shut = vP.y > 0. ? uShut.x : uShut.y, over = smoothstep(5.6 - 9. * shut, -.8 - 9. * shut, p.z) * mix(1., .75, smoothstep(6.5, 11., out_)); float open = lid * mix(.30, 1., over);      // the upper lid and its lashes shade the ball below them
  vec3 N = normalize(vQ * n), M = normalize(vQ * normalize(p)); float nl = max(dot(mix(M, N, .4), world(KEY)) * .85 + .15, 0.); vec3 c = a * (around(M, open) * 1.05 + KEYC * nl * mix(.35, 1., key.x) * open + FILLC * open * max(dot(M, world(FILL)) * .6 + .4, 0.));
  c += a * vec3(.10, .03, .02) * (1. - open) * around(M, 1.);
  vec3 R = reflect(-v, N); float nv = max(dot(N, v), .02), wet = .02 + .98 * pow(1. - nv, 5.), seen = smoothstep(.02, .55, lid) * mix(.25, 1., over); vec3 glint = mirror(R, mix(.15, .02, front), mix(.55, 1., key.x), 0.); c += glint * wet * seen * 2.1;
  c += KEYC * .10 * smoothstep(.30, .12, vX.y) * smoothstep(1.5, -3.5, p.z) * (1. - shut);      // the tear along the lower lid
  give(c, 1.); }
void main() {
  int kind = int(vX.x + .5); if (abs(vX.x - float(kind)) > 1e-3) kind = vX.x < 3.5 ? 0 : 5; vec3 v = normalize(uEye - vP), N = normalize(vN);
  if (kind == 2 || kind == 3) { vec3 h = texture(uHairP, vUV, -.6).rgb; float a = h.g; if (kind == 2) a *= 1. + .20 * max(0., log2(max(fwidth(vUV.x), fwidth(vUV.y)) * 1024.)); else a *= .92; a = clamp((a - .18) * 1.65 + (grain() - .5) * .25, 0., 1.); if (a < .03) discard; vec3 n = dot(N, v) < 0. ? -N : N; n = normalize(n + v * .4); vec2 key = fromKey(vP, n); give(plain(n, v, kind == 2 ? uHair * .5 : uBrow * (.35 + 1.5 * h.b), kind == 2 ? .8 : vX.y * .9, .55, kind == 2 ? .02 : .03, key), a); return; }
  if (!gl_FrontFacing && kind == 0) N = -N; vec2 key = fromKey(vP, N); float top = mix(1., fromTop(vP, N), .85);
  if (kind == 1) { eye(v, key, top); return; }
  if (kind == 4) { float z = vX.z * sqrt(vX.z); N = normalize(N * .6 + vec3(.4, 0., 0.)); give(plain(N, v, vec3(.70, .60, .47) * mix(vec3(.16, .10, .08), vec3(1.), z), mix(.35, 1., vX.y) * (.25 + .75 * z), .22, .045, vec2(key.x * vX.y, 0.)), 1.); return; }
  if (kind == 5) { give(plain(N, v, vec3(.34, .105, .085) * (.4 + .6 * vX.z), vX.y * vX.z, .28, .035, vec2(key.x * vX.y, 0.)), 1.); return; }
  // ---- skin
  vec3 alb = texture(uC, vUV, -.4).rgb, m = texture(uPore, vUV, -.6).rgb, w = texture(uFold, vUV, -.3).rgb; vec3 T = normalize(vT - N * dot(vT, N)), B = cross(N, T); vec2 g = m.rg * 2. - 1., fo = w.rg * 2. - 1.; float rough = clamp(m.b + (w.b - .5) * .6, .16, .9);
  vec2 fw = fwidth(vUV); float far = smoothstep(.3, 4.7, log2(max(1., .5 * (fw.x + fw.y) * 4096.)) - 1.);      // pores between the pixels count as gloss
  vec2 all = g * 1.05 + fo * 1.15; vec3 F = normalize(T * all.x + B * all.y + N * sqrt(max(.04, 1. - dot(all, all)))); rough = sqrt(sqrt(rough * rough * rough * rough + .006 * vX.w * vX.w * far)); vec2 so = g * .3 + fo * .8; vec3 S = normalize(T * so.x + B * so.y + N);
  // light that goes under the skin comes out a little farther on: red the farthest. So red sees a smoother skin, runs round into the shade and into the edge of a shadow, green and blue hardly do
  vec3 nr = normalize(mix(N, S, .35)), ng = normalize(mix(N, F, .55)), nb = normalize(mix(N, F, .80)); vec3 K = world(KEY), L2 = world(FILL), L3 = world(RIM), L4 = world(RIM2); float mm = vX.z * 25., thin = exp(-mm / 3.2); vec3 wrap = vec3(.30, .125, .075) * (1. + .8 * thin);
  #define ROUND(l) max(vec3((dot(nr, l) + wrap.r) / (1. + wrap.r), (dot(ng, l) + wrap.g) / (1. + wrap.g), (dot(nb, l) + wrap.b) / (1. + wrap.b)), 0.)
  float open = vX.y * mix(1., top, .75); vec3 sh = vec3(pow(key.x, .62), pow(key.x, 1.0), pow(key.x, 1.12)); vec3 ao = pow(vec3(max(open, .002)), 1. - .62 * alb * vec3(1., .85, .8));      // light thrown about in folds takes the colour of the skin
  vec3 e = around(normalize(mix(N, S, .6)), 1.) * ao; { vec3 d = ROUND(K); e += KEYC * d * mix(d, vec3(1.), .35) * 1.18 * sh * mix(vec3(1.), ao, .35); } e += FILLC * ROUND(L2) * ao * 1.2; float back = smoothstep(.35, .9, open); e += (RIMC * ROUND(L3) + RIM2C * ROUND(L4)) * back;
  e += vec3(1., .16, .05) * thin * (RIMC * max(dot(-N, L3) * .7 + .3, 0.) + KEYC * .5 * max(dot(-N, K), 0.)) * .55;      // an ear with the light behind it
  vec3 c = alb * e; float nv = max(dot(F, v), .02), nv0 = max(dot(N, v), .02);
  // gloss: a film of oil over the coarser gloss of the pores
  float so_ = clamp(pow(nv + open, exp2(-16. * rough - 1.)) - 1. + open, 0., 1.) * smoothstep(.0, .55, open); vec3 R = reflect(-v, F); vec2 f1 = fresnel(rough, nv), f2 = fresnel(rough * .62, nv); vec3 gl = mirror(R, rough, key.x, back) * (.028 * f1.x + f1.y * .75) * .82 + mirror(R, rough * .62, key.x, back) * (.028 * f2.x + f2.y * .6) * .24; c += gl * so_ * 1.12;
  c += alb * (KEYC * sh * .25 + RIMC * back * .7 + around(N, open) * .5) * pow(1. - nv0, 4.) * .30;      // the down on it
  give(c, 1.);
}`;

// ---- hair, beard, frames: free corners with colour and coverage of their own. piece: 0 shell, 1 lock, 2 solid, 3 lens
export const FORM_VERT = HEAD + `
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aN; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aTint; uniform mat4 uM; out vec3 vP, vN, vTint; out vec2 vUV; flat out int vPiece;
void main() { vP = aP; vN = aN; vUV = aUV; vTint = aTint.rgb * (255. / 128.); vPiece = int(aTint.a * 255. + .5); gl_Position = uM * vec4(aP, 1.); }`;
export const HAIR_FRAG = HEAD + LIGHT + `
in vec3 vP, vN, vTint; in vec2 vUV; flat in int vPiece; uniform sampler2D uC, uWay; uniform vec3 uTone; uniform float uCloth, uCurl;      // uWay: which way the strands run in the picture (twice the angle, as far as they agree) and in alpha the coverage; uTone: the colour of this hair
float bell(float b, float x) { return exp(-.5 * x * x / (b * b)) / (2.5066 * b); }
// One strand: light thrown back from its surface, through it, and through it and back (Marschner and others 2003; the short form of Karis 2016)
vec3 strand(vec3 T, vec3 V, vec3 L, vec3 C, float r, float through) {
  float sl = clamp(dot(T, L), -1., 1.), sv = clamp(dot(T, V), -1., 1.), cd = cos(.5 * abs(asin(sv) - asin(sl))); vec3 lp = L - sl * T, vp = V - sv * T; float cp = dot(lp, vp) * inversesqrt(dot(lp, lp) * dot(vp, vp) + 1e-4), ch = sqrt(clamp(.5 + .5 * cp, 0., 1.)), n = 1.19 / cd + .36 * cd; vec3 b = vec3(1., .5, 2.) * r * r + .035; const float S = .035;
  #define SCHLICK(x) (.0465 + .9535 * pow(1. - clamp(x, 0., 1.), 5.))
  float sa = sin(-2. * S), shift = 2. * sa * (cos(2. * S) * ch * sqrt(max(1. - sv * sv, 0.)) + sa * sv); vec3 s = vec3(bell(b.x * 1.414 * ch + .01, sl + sv - shift) * .25 * ch * SCHLICK(sqrt(clamp(.5 + .5 * dot(V, L), 0., 1.))));
  { float a = 1. / n, h = ch * (1. + a * (.6 - .8 * cp)), f = SCHLICK(cd * sqrt(clamp(1. - h * h, 0., 1.))); s += bell(b.y, sl + sv - S) * (1. - f) * (1. - f) * pow(C, vec3(.5 * sqrt(max(1. - h * h * a * a, 0.)) / cd)) * exp(-3.65 * cp - 3.98) * through; }
  { float f = SCHLICK(cd * .5); s += bell(b.z, sl + sv - 4. * S) * (1. - f) * (1. - f) * f * pow(C, vec3(.8 / cd)) * exp(17. * cp - 16.78); } return max(s, 0.); }
void main() {
  vec4 way = texture(uWay, vUV); vec4 c0 = texture(uC, vUV, -.5); float a = c0.a; bool lock_ = vPiece == 1; if (vPiece == 2) a = 1.;
  a *= 1. + .16 * max(0., log2(max(fwidth(vUV.x), fwidth(vUV.y)) * float(textureSize(uC, 0).x)));      // strands thinner than a pixel must not vanish
  a = clamp((a - (lock_ ? .16 : .12)) * (lock_ ? 1.55 : 1.45) + (grain() - .5) * .30, 0., 1.); if (a < .04) discard;
  vec3 V = normalize(uEye - vP), N = normalize(vN), px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); float det = ux.x * uy.y - ux.y * uy.x; vec3 Pu = (px * uy.y - py * ux.y) * sign(det), Pv = (py * ux.x - px * uy.x) * sign(det); Pu /= max(length(Pu), 1e-9); Pv /= max(length(Pv), 1e-9);
  vec2 d = way.xy * 2. - 1.; float sure = clamp(length(d) * 1.6, 0., 1.), an = .5 * atan(d.y, d.x + 1e-5); vec2 q = vec2(cos(an), sin(an)); if (q.y < 0.) q = -q; if (lock_) q = vec2(q.x * .35 * sure, 1.); q = mix(vec2(0., 1.), q, sure); vec3 T = Pu * q.x + Pv * q.y; T = normalize(T - N * dot(T, N) + 1e-5);
  bool in_ = dot(N, V) < -.10 && !lock_; if (dot(N, V) < 0.) N = normalize(N - 1.5 * dot(N, V) * V);
  float wob = noise(vUV * vec2(620., 22.)) - .5; T = normalize(T + N * wob * .30 + cross(N, T) * (noise(vUV * vec2(410., 14.) + 7.) - .5) * mix(.25, .8, uCurl));      // no two strands lie alike
  vec3 alb = c0.rgb * vTint; float lum = max(dot(alb, vec3(.3, .59, .11)), 1e-3); vec3 K = world(KEY), F = world(FILL), R1 = world(RIM), R2 = world(RIM2); vec2 key = fromKey(vP, N); float top = fromTop(vP, N);
  if (uCloth > .5) { float nv = max(dot(N, V), .03); vec3 e = around(N, top * .5 + .5) + KEYC * key.x * max(dot(N, K) * .9 + .1, 0.) * 1.2 + FILLC * max(dot(N, F) * .7 + .3, 0.) + RIMC * max(dot(N, R1), 0.) + RIM2C * max(dot(N, R2), 0.); vec3 c = alb * e; c += (alb * .5 + .02) * (KEYC * key.x + RIMC) * pow(1. - nv, 4.) * .5; give(c * (in_ ? .35 : 1.), a); return; }
  float deep = exp(-key.y * 95.), lit = mix(key.x, 1., .15) * mix(.25, 1., deep), up = mix(.42, 1., top) * (in_ ? .30 : 1.);      // a head of hair is a cloud: light dies in it by and by, there is no hard edge
  vec3 fake = normalize(V - T * dot(V, T)), M = normalize(mix(N, fake, .35)); vec3 body_ = around(M, up); body_ += KEYC * lit * clamp((dot(M, K) + .38) / 1.38, 0., 1.) * 1.22 * up; body_ += FILLC * clamp((dot(M, F) + .5) / 1.5, 0., 1.) * up; body_ += (RIMC * clamp((dot(M, R1) + .25) / 1.25, 0., 1.) + RIM2C * clamp((dot(M, R2) + .25) / 1.25, 0., 1.)) * up;
  vec3 c = alb * body_; vec3 C = clamp(pow(alb / max(lum, .02), vec3(1.1)) * pow(lum, .55), vec3(.004), vec3(.95)); float r = mix(.30, .42, uCurl);
  vec3 gl = strand(T, V, K, C, r, deep) * KEYC * lit * 2.6 + strand(T, V, F, C, r * 1.4, 0.) * FILLC * 2.2 + strand(T, V, R1, C, r, .8) * RIMC * 2.0 * up + strand(T, V, R2, C, r, .8) * RIM2C * 2.0 * up; gl += strand(T, V, normalize(uUp + uTo * .35), C, .5, 0.) * SKY * 2.4 * up; c += gl * (in_ ? .15 : 1.) * mix(.30, .20, uCurl) * mix(.35, 1., smoothstep(-.12, .20, wob + .5 * (c0.a - .5)));
  give(c, a);
}`;
export const GLASS_FRAG = HEAD + LIGHT + `
in vec3 vP, vN, vTint; in vec2 vUV; flat in int vPiece; uniform sampler2D uC; uniform float uMetal, uPass; uniform vec4 uLens;      // uPass 0: what stands, 1: lenses
void main() {
  if ((vPiece == 3) != (uPass > .5)) discard; vec3 V = normalize(uEye - vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N; float nv = max(dot(N, V), .02);
  if (uPass > .5) { float f = .035 + .965 * pow(1. - nv, 5.), dark = uLens.a; vec3 c = mirror(reflect(-V, N), .03, .55, .5) * f * 1.1, body_ = uLens.rgb * dark * .25; float a = clamp(dark + f * .8, 0., .97); o = vec4(film(c + body_), a); return; }
  vec4 c0 = texture(uC, vUV); float a = vPiece == 2 ? 1. : clamp((c0.a - .5) / max(fwidth(c0.a), .06) + .5, 0., 1.); if (a < .04) discard; vec3 alb = c0.rgb * vTint; vec2 key = fromKey(vP, N); float rough = mix(.20, .26, uMetal); vec2 f = fresnel(rough, nv); vec3 f0 = mix(vec3(.045), alb * .8 + .12, uMetal);
  vec3 c = alb * (1. - uMetal * .85) * (around(N, .9) + KEYC * key.x * max(dot(N, world(KEY)), 0.) * 1.15 + FILLC * max(dot(N, world(FILL)) * .6 + .4, 0.) + RIMC * max(dot(N, world(RIM)), 0.)) + mirror(reflect(-V, N), rough, key.x, .8) * (f0 * f.x + f.y); give(c, a);
}`;
// ---- what the body wears, and its hands: corners and pictures of web/bodies
export const BODY_VERT = HEAD + `
layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; uniform mat4 uM; uniform vec3 uOff; out vec3 vP, vN; out vec2 vUV; out float vOpen;
void main() { vP = aP * 1e-4 - uOff; vN = aN.xyz; vUV = aUV; vOpen = (aN.w < 0. ? aN.w + 256. / 127. : aN.w) * 127. / 255.; gl_Position = uM * vec4(vP, 1.); }`;
export const BODY_FRAG = HEAD + LIGHT + `
in vec3 vP, vN; in vec2 vUV; in float vOpen; uniform sampler2D uC, uN; uniform vec3 uTint; uniform int uSkin, uSewn;
void main() {
  vec4 c = texture(uC, vUV, -.4), t = texture(uN, vUV, -.4); vec3 N = normalize(vN), V = normalize(uEye - vP), alb = c.rgb * uTint; if (!gl_FrontFacing) N = -N; if (c.a < .4) discard;
  if (uSewn > 0) { float m = clamp((c.r - c.b) * 1.47, 0., 1.), pale = dot(uTint, vec3(.3, .59, .11)); alb = mix(c.rrr * uTint, uSewn == 1 ? vec3(.36, .25, .14) * (.35 + .65 * smoothstep(.0, .2, pale)) : pale > .16 ? vec3(.035, .045, .09) : vec3(.44, .43, .40), m); }
  vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV), uy = dFdy(vUV); vec3 a = cross(py, N), b = cross(N, px), T = a * ux.x + b * uy.x, B = -(a * ux.y + b * uy.y); float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); vec2 q = t.rg * 2. - 1.; N = normalize(N * sqrt(max(.05, 1. - dot(q, q))) + (T * q.x + B * q.y) * s);
  vec2 key = fromKey(vP, N); float open = mix(1., pow(vOpen, 1.5), .8) * mix(.30, 1., fromTop(vP, N)), nv = max(dot(N, V), .03); vec3 w = uSkin > 0 ? vec3(.30, .13, .08) : vec3(.04);
  #define SIDE(l) max((dot(N, l) + w) / (1. + w), 0.)
  vec3 e = around(N, open) + (KEYC * SIDE(world(KEY)) * key.x * 1.18 + FILLC * SIDE(world(FILL)) * open + (RIMC * SIDE(world(RIM)) + RIM2C * SIDE(world(RIM2))) * open); vec3 r = alb * e; float rough = clamp(t.b, .3, 1.); vec2 f = fresnel(rough, nv);
  if (uSkin > 0) r += mirror(reflect(-V, N), rough, key.x, open) * (.028 * f.x + f.y * .7) * open * .8; else r += (alb * .55 + .012) * (KEYC * key.x * .8 + RIMC + SKY * .6) * open * pow(1. - nv, 3.5) * .55;      // the fibres of cloth stand up at its edge
  give(r, 1.);
}`;
// ---- shadows: how far the light gets. Hair lets some through
export const DARK_FRAG = HEAD + `
in vec2 vUV; uniform sampler2D uC; uniform float uCut, uFrame; void main() { if (uCut > 0.) { float g = fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * mod(uFrame, 64.), vec2(.06711056, .00583715)))); if (texture(uC, vUV).a < uCut * (.6 + .8 * g)) discard; } }`;
export const HEAD_DARK = HEAD_VERT;
// ---- the wall behind, and the last step: many pixels to one, the grain of a camera
export const FULL_VERT = HEAD + `out vec2 vAt; void main() { vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2.; vAt = p; gl_Position = vec4(p * 2. - 1., .99999, 1.); }`;
export const WALL_FRAG = HEAD + `in vec2 vAt; uniform float uWide; out vec4 o; void main() { vec2 p = (vAt - vec2(.46, .56)) * vec2(uWide, 1.); float d = length(p * vec2(.85, .8)); o = vec4(mix(vec3(.150, .185, .212), vec3(.028, .040, .052), smoothstep(.0, 1.0, d)), 1.); }`;
export const SUM_FRAG = HEAD + `in vec2 vAt; uniform sampler2D uTex; uniform vec2 uBy, uPart; uniform float uGrain; out vec4 o;      // uTex linear; uBy: how many of its pixels are one of ours; uPart: how much of it is used
float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
void main() { vec2 px = 1. / vec2(textureSize(uTex, 0)), at = vAt * uPart; vec3 s = vec3(0.); float w = 0.; if (uBy.x > 1.01) { for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec2 q = vec2(x, y) * .5; float k = exp(-1.6 * dot(q, q)); s += sqrt(textureLod(uTex, clamp(at + q * uBy * px, px, uPart - px), 0.).rgb) * k; w += k; } s /= w; s *= s; } else s = textureLod(uTex, at, 0.).rgb;
  s = mix(12.92 * s, 1.055 * pow(max(s, 1e-6), vec3(1. / 2.4)) - .055, step(.0031308, s)); float g = h(gl_FragCoord.xy) + h(gl_FragCoord.xy + 71.) - 1.; s += g * uGrain * (.4 + s * (1. - s) * 2.4); o = vec4(s, 1.); }`;
