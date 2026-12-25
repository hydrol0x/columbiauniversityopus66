in vec3 vUV; flat in vec2 vK; uniform highp sampler2DArray uAlb;      // vUV.z: how open the place is, made with the mesh; vK: layer, kind (tools/person/pack.py)
#ifdef SHADOW
void main() { if (vK.y == 2. && texture(uAlb, vec3(vUV.xy, vK.x)).a < .4) discard; }
#else
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; flat in vec4 vT; in vec4 vR; flat in vec3 vF; flat in vec3 vH; flat in float vS; uniform highp sampler2DArray uNrm, uFace;
// folds of cloth, metres of height, by the place on the body as it was made: rings that slant round elbows, wrists, knees and ankles, long ones from the armpits down, tucks over the waist. Deeper where a joint is bent
float crease(vec2 q) { float n = 2. * vnoise(q) - 1.; n = 1.1 * (sqrt(n * n + .035) - .187); return n * (2. - n); }      // round backs with narrower valleys between them, none of them sharp: lines look drawn
float wave(vec2 q) { float n = 2. * vnoise(q) - 1.; return 1.25 * (sqrt(n * n + .09) - .3); }      // the same without an edge in the valley: thick soft cloth on the chest has no creases that look drawn on it
float folds(vec3 p, float bend, float own) {
    float s = p.y < 0. ? 7.3 : 0., y = abs(p.y); vec2 o = vec2(own * 31.7, s + own * 13.1); float arm = smoothstep(.0, .025, y - .19 + .10 * max(0., 1.12 - p.z) - .22 * max(0., p.z - 1.24)) * step(.80, p.z), leg = 1. - smoothstep(.80, .90, p.z), x = p.x + .03;
    float a = crease(vec2(p.z * 25. + x * 11. + sin(p.z * 9. + own * 20.) * .8, x * 7. + p.y * 5.) + o), b = crease(vec2(p.z * 44. - x * 16., x * 9. + p.y * 8.) + o.yx);
    float el = exp(-pow((p.z - 1.12) / .075, 2.)), wr = smoothstep(1.02, .90, p.z), sleeve = (a * .55 + b * .22) * (.6 + .8 * vnoise(p.zy * 11. + o)) * (.14 + .9 * el * (.4 + bend) + .6 * wr + .5 * bend);
    float kn = exp(-pow((p.z - .50) / .085, 2.)), an = smoothstep(.27, .12, p.z), cr = exp(-pow((p.z - .84) / .07, 2.)), wl = vnoise(vec2(p.z * 6., p.y * 9. + x * 9.) + o) * 3., al = crease(vec2(p.z * 13. + x * 9. * (own - .5) + wl, x * 9. + p.y * 9. + p.z * 3.) + o), trouser = (al * .9 + b * .10) * (.06 + .20 * smoothstep(.45, .8, vnoise(vec2(p.z * 9., x * 14.) + o)) + .8 * kn * (.45 + bend) + .75 * an + .5 * bend) + .7 * cr * crease(vec2(p.z * 36. + y * 30., y * 6.) + o);
    vec2 v = vec2(own * 23.1, own * 7.7); float wa = vnoise(p.yz * vec2(7., 6.) + v), some = smoothstep(.25, .75, vnoise(p.yz * vec2(8., 5.) + v.yx + x * 6.));      // the chest and the belly in one piece from side to side, nowhere the same as on the other half
    float t = wave(vec2(p.y * 13. - (p.z - 1.3) * 9. * clamp(p.y * 14. + own - .5, -1., 1.) + wa * 2.2, p.z * 3.5 + p.y * 6.) + v), u = wave(vec2(p.z * 13. + wa * 3.5 + y * 5., p.y * 5. + x * 6.) + v.yx), body = t * (.08 + .72 * smoothstep(.03, .15, y)) * smoothstep(1.42, 1.28, p.z) * (.55 + .45 * some) + .6 * u * some * smoothstep(1.16, .98, p.z) + .35 * u * bend;
    return mix(mix(body * .55, trouser * .55, leg), sleeve * .62, arm);      // (the big ones are in the mesh)
}
// what hangs free: long folds that begin at the hips and widen towards the hem
float hung(vec3 p, float own) { return crease(vec2(atan(p.y, p.x + .02) * 5. + p.z * .8 + own * 9., p.z * 1.6 + own * 5.)) * smoothstep(1.02, .62, p.z) * .8; }
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
// a player's own face (faces.cpp) over the picture of the head: a window in its middle, gone before its rim
float faceHere(vec2 uv, out vec2 q) { q = (uv - FACE_AT.xy) / FACE_AT.z; vec2 m = abs(q * 2. - 1.); m *= m; return smoothstep(.98, .84, sqrt(sqrt(m.x * m.x + m.y * m.y))); }
void main() {
    int kind = int(vK.y + .5); bool sewn = kind > 3 && kind < 7 || kind > 9, flesh = kind == 9 /* skin whose alpha tells how thick the place is */; vec3 at = vec3(vUV.xy, vK.x); vec4 c = texture(uAlb, at), t = texture(uNrm, at); float wild = 1.; if (kind == 2 && vK.x == 3. && vUV.y < .5) { c.rgb = vec3(.20 + .20 * vnoise(vUV.xy * 700.)); c.a *= .86; }      // brows have the colour of the hair, their picture is black
    if (kind == 2) {      // hair ends in single strands: it thins out where it is seen from the side, and no two locks are equally bright
        float g = vnoise(vec2(vUV.x * 520., vUV.y * 26.)), h = vnoise(vec2(vUV.x * 90. + 3., vUV.y * 9.)); wild = (.62 + .55 * g) * (.72 + .5 * h); vec3 V = normalize(uCam.xyz - vP); float e = abs(dot(normalize(vN), V)); c.a *= smoothstep(-.02, .34, e - .30 * g * g + .10); float st = vnoise(vec2(vUV.x * 1700., vUV.y * 34.)); if (c.a < .985) c.a *= .55 + .85 * st * st * (3. - 2. * st); wild *= .82 + .36 * st; wild *= pow(max(c.g, .02) * 6.2, -.40 * smoothstep(.12, .45, vT.g)); }      // the picture's own range is eight to one, too much for grey hair      // and every lock ends in some hairs that reach farther than the others
    if (kind == 2 && c.a < mix(.35, ign(gl_FragCoord.xy + FRAME * 5.3), .5)) discard;
    vec3 N = normalize(vN); if (!gl_FrontFacing && kind != 2) N = -N; /* a lock seen from behind still lies on the head with the same side out: turned round it was black among lit ones */ vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV.xy), uy = dFdy(vUV.xy); vec3 a = cross(py, N), b = cross(N, px), T = a * ux.x + b * uy.x, B = -(a * ux.y + b * uy.y); float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)) * step(3e-6, max(max(abs(ux.x), abs(ux.y)), max(abs(uy.x), abs(uy.y))));      // a piece in one plain colour has no direction of its own: rounding would make stripes of it
    vec2 q = vec2(t.a, t.g) * 2. - 1.; if (abs(q.x) < .006) q.x = 0.; if (abs(q.y) < .006) q.y = 0.; if (kind == 1) q *= 1.4; if (flesh) q *= .52; N = normalize(N * sqrt(max(.05, 1. - dot(q, q))) + (T * q.x + B * q.y) * s); float rough = kind == 2 ? .30 + .70 * t.r : kind == 1 ? min(1., t.r + .02) : flesh ? min(1., t.r + .07) : t.r; vec3 alb = c.rgb * vT.rgb * wild; float dent = 1.;
    if (flesh) { float own = smoothstep(.70, .97, t.r); if (own > 0.) alb = mix(alb, vH * (.16 + .30 * vnoise(vUV.xy * 900.)), own * .93), rough = mix(rough, .75, own); }
    if (vF.z > .5) {
        float slot = vF.z - 1.; vec2 q;
        if (flesh) { float k = faceHere(vUV.xy, q); if (k > 0.) alb = mix(alb, textureGrad(uFace, vec3(q, slot), ux / FACE_AT.z, uy / FACE_AT.z).rgb, k); }
        else if (kind == 3) { float r = min(distance(vUV.xy, vec2(.3535, .1484)), distance(vUV.xy, vec2(.1465, .3535))), l = dot(c.rgb, vec3(.3, .59, .11)); alb = mix(alb, textureLod(uFace, vec3(.02, .02, slot), 0.).rgb * min(l * 97., 3.) * vT.rgb, smoothstep(.0600, .0545, r) * smoothstep(.0165, .0205, r)); }      // the iris in the colour that the corner of the picture holds
        else if (kind == 2 && vK.x == 3. && vUV.y < .5) discard;      // the brows are in the picture
    }
    if (kind == 1) {      // skin: blotches of some millimetres, redder and paler, small unevenness that breaks the sheen; where hair grows out of it (told by the roughness, skin.py) it has the colour of the hair
        float n = vnoise(vR.yz * 210. + vR.x * 160.), m = vnoise(vR.zy * 75. + vR.x * 60. + vF.x * 9.), own = smoothstep(.70, .97, t.r); alb *= vec3(1. + .12 * (m - .5)) - vec3(.02, .13, .12) * max(n - .35, 0.) - vec3(0., .08, .07) * m; rough = mix(rough + .16 * (n - .5), .75, own); alb = mix(alb, vH * (.10 + .22 * vnoise(vUV.xy * 900.)), own * .93); }
    if ((kind == 4 || kind > 9) && vF.y > 0.) {      // cloth is grey in its picture; what is yellowish there is print, stitches or metal and has a colour of its own (tools/person/wear.py)
        float m = clamp((c.r - c.b) * 1.47, 0., 1.), pale = dot(vT.rgb, vec3(.3, .59, .11)); bool sewnOn = kind == 4 || kind == 11 || vS == 3.; alb = mix(c.rrr * vT.rgb, sewnOn ? vec3(.36, .25, .14) * (.35 + .65 * smoothstep(.0, .2, pale)) : pale > .16 ? vec3(.035, .045, .09) : vec3(.44, .43, .40), m); }
    if (kind == 4 && vS == 0.) {      // denim: warp threads of uneven thickness down the leg, the weft across them, fine twill close by
        float l = max(length(px), length(py)), th = atan(abs(vR.y) - .095, vR.x + .02) * .085, a1 = smoothstep(.0060, .0020, l), a2 = smoothstep(.0020, .0006, l);
        if (a1 > 0.) alb *= 1. + a1 * .26 * (vnoise(vec2(th * 420., vR.z * 16.)) - .5) + a2 * (.38 * (vnoise(vec2(th * 1300., vR.z * 55.)) - .5) + .20 * (vnoise(vec2(th * 90., vR.z * 1200.)) - .5));
        float a3 = smoothstep(.00045, .0002, l); if (a3 > 0.) alb *= 1. + a3 * .22 * sin((th * 1.2 + vR.z) * 5200.); }
    if (sewn && vF.y > 0.) {
        float l = max(length(px), length(py)), k = vF.y * (kind == 5 ? .4 : 1.) * smoothstep(.018, .005, l), h = kind == 6 ? hung(vR.xyz, vF.x) : folds(vR.xyz, vR.w, vF.x), hx = dFdx(h), hy = dFdy(h), det = dot(px, a); vec3 g = (a * hx + b * hy) * (det < 0. ? -1. : 1.) / max(abs(det), 1e-9) * .017 * k; float m = length(g); if (m > 1.1) g *= 1.1 / m; N = normalize(N - g);
        dent = min(mix(1., .72 + .9 * h, .55 * k), 1.); }      // cloth is dyed evenly: a fold shows by the light on it, and a little by the sky it does not see
    if (kind == 8 && vF.y > 0. && vR.z < .026 && vF.x < .72) alb = mix(alb, vec3(.42, .41, .38), smoothstep(.026, .023, vR.z));      // most have pale soles whatever the colour of the shoe
    o0 = vec4(sqrt(sat3(alb)), vUV.z * dent * (kind == 2 || flesh ? 1. : c.a)); o1 = vec4(octEnc(N), rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = flesh ? 100.5625 + .875 * (1. - c.a) : kind == 1 ? 100.6875 : kind == 2 ? 102. : 105.;
}
#endif
