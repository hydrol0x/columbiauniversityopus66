layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aB; layout(location = 4) in vec4 aW; layout(location = 5) in vec4 aX; layout(location = 6) in float iRow;
// People (src/person.cpp). A row of uBones is a person: 44 matrices of three texels each as they are now, 44 as they were in the last frame, the place, then nine colours; beside the first of them, the skin's, the number of a face of their own.
uniform highp sampler2D uBones; uniform highp sampler2DArray uShape;      // uShape: how far the photograph of a player moves the skin of the head (faces.cpp), two layers each: by how much, and how that turns the normal
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; flat out vec4 vT; out vec4 vR; flat out vec3 vF; flat out vec3 vH; flat out float vS; out vec3 vM; flat out vec4 vE;      // vS: which of the pictures of its cut a piece of clothing has (TopStyle; trousers: 0 denim, 1 plain), of skin 1 on the head; vR: the place on the body as it was made, and how much the joints there are bent; vF: number of the person, depth of the folds (0: the player), on heads the face of their own and one more, 0 for none; vH: the colour of the hair
#endif
out vec4 vUV; flat out vec2 vK;
// the tubes of a long quilted coat, 0 at the seams to 1: across the trunk, on sleeves across the arm (u of tools/person/winter.py says which)
float tubes(vec3 p, float arm) { return abs(sin(3.14159265 * (mix(p.z, p.z * .94 - abs(p.y) * .34, arm) + .0035 * sin(p.y * 23.) * (1. - arm)) / .076)); }
void main() {
    int row = int(iRow + .5); ivec4 b = ivec4(aB + .5) * 3; if (aX.w > 4.5 && aX.w < 5.5 && (int(texelFetch(uBones, ivec2(265, row), 0).w + .5) & 1048576) != 0) b = ivec4(120);      /* the backpack stands beside who sits */ vec4 A = vec4(0), B = vec4(0), C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k], row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 1, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 2, row), 0) * aW[k]; }
    vec3 P = aP; if (aX.y == 10. && (int(texelFetch(uBones, ivec2(265, row), 0).w + .5) & 4096) != 0) { float arm = 0.; for (int k = 0; k < 4; k++) { float q = float(b[k] / 3); if ((q > 6.5 && q < 11.5) || (q > 18.5 && q < 23.5)) arm += aW[k]; } P = mix(P - aN.xyz * mix(.006, .034, smoothstep(.02, -.04, aP.x) * smoothstep(1.47, 1.42, aP.z)), vec3(-.03, sign(aP.y) * .175, 1.36), smoothstep(.35, .6, arm)); }      // a shirt worn under a jacket lies closer, and its sleeves are drawn in to the shoulder: they came through those of the jacket
    if ((aX.y == 9. || aX.y == 1.) && (int(texelFetch(uBones, ivec2(265, row), 0).w + .5) & 2097152) != 0) { float low = 0., high = 0.; for (int k = 0; k < 4; k++) { int q = b[k] / 3; if (q == 9 || q == 10 || q == 21 || q == 22) low += aW[k]; else if ((q > 5 && q < 9) || (q > 17 && q < 21)) high += aW[k]; } P -= aN.xyz * (.011 * smoothstep(.50, .98, low) + .032 * smoothstep(.22, .70, high)); }      // the forearm under a long sleeve is thinner: with the hand bent back it came through above the cuff; the shoulder lies deeper: with the arms up it came through beside the collar
    int cloth = aX.y == 12. || ((aX.y == 5. || aX.y == 10.) && aX.w == 2.) ? int(texelFetch(uBones, ivec2(265, row), 0).w + .5) : 0; bool gilet = (cloth & 262144) != 0 && aX.y != 12.;
    if (aX.y == 12.) P -= aN.xyz * .009 * step(0., aP.x) * smoothstep(.19, .13, abs(aP.y)) * smoothstep(1., 1.06, aP.z) * smoothstep(1.24, 1.16, aP.z);      // the end of a scarf hangs there
    if (aX.y == 12. && (cloth >> 14 & 3) == 3) P += aN.xyz * (.011 * sqrt(tubes(aP, smoothstep(.10, .20, aUV.x))) - mix(.011, .021, step(0., aP.x) * smoothstep(.17, .12, abs(aP.y)) * smoothstep(.90, .98, aP.z))) * smoothstep(.0, .05, 1.47 - aP.z);
    if (aX.y == 12.) { float up = (cloth >> 14 & 3) == 1 ? .30 * fract(texelFetch(uBones, ivec2(265, row), 0).y * 5.7) : (cloth >> 14 & 3) == 2 ? .34 : .16; float low = max(1. - P.z, 0.); P.z += low * low / (low + .06) * up * smoothstep(.18, .12, aUV.x); }      // how long it is: a parka ends high on the thigh, a wool coat between there and the knee
    if (aX.y == 9. || aX.y == 1.) { float up = 0.; for (int k = 0; k < 4; k++) { int q = b[k] / 3; if ((q > 5 && q < 9) || (q > 17 && q < 21) || (q == 3 && (abs(P.y) > .06 || (P.x < -.03 && P.z < 1.42)))) up += aW[k]; } P -= aN.xyz * .016 * smoothstep(.45, .95, up) * smoothstep(5., 8., distance(texelFetch(uBones, ivec2(264, row), 0).xyz, uCam.xyz)); }      // from some metres on shoulder and upper arm are thinner under what is worn: the coarse cloth let small pieces of them through
    if (gilet) { float arm = 0.; for (int k = 0; k < 4; k++) { float q = float(b[k] / 3); if ((q > 6.5 && q < 11.5) || (q > 18.5 && q < 23.5)) arm += aW[k]; } if (aX.y == 10.) P = mix(P, vec3(P.xy * .62, max(P.z, 1.02)), smoothstep(1.24, 1.08, P.z) * (1. - smoothstep(.2, .5, arm))) /* its hem does not look out below */; P = aX.y == 5. ? mix(P, vec3(-.03, sign(aP.y) * .165, 1.37), smoothstep(.55, .80, arm)) : P - aN.xyz * mix(.018, .045, smoothstep(1.46, 1.36, P.z)) * (1. - smoothstep(.45, .85, arm)); }      // a padded jacket without sleeves: they are drawn in to the shoulder, and the pullover under it lies closer
#if LOOK_PEOPLE > 0
    if (aX.y == 2. && aX.w > .5 && aX.w < 1.5 && P.z < 1.66) {      // long hair lies over what somebody has on, not in it: over the back of a coat and the seat, and over a scarf (bit 13)
        float off = .008 * (1. - smoothstep(1.36, 1.50, P.z)) + .08 * (1. - smoothstep(.94, 1.24, P.z)); if ((int(texelFetch(uBones, ivec2(265, row), 0).w + .5) & 8192) != 0) off = max(off, .060 * (1. - smoothstep(1.56, 1.66, P.z)) * mix(.15, 1., smoothstep(1.38, 1.52, P.z)) * (1. - .6 * smoothstep(.03, .12, abs(P.y))));
        P.x -= off * (1. - smoothstep(-.10, -.05, P.x));
    }
#endif
    if (aX.y == 6. && aX.w == 5. && aX.x > 10.5 && aX.x < 17.5 && P.x > -.13) {      // the straps of a backpack were laid on the pullover: over a jacket or a coat they lie as much farther out
        int over = int(texelFetch(uBones, ivec2(265, row), 0).w + .5); vec3 out_ = P - vec3(-.012, P.y * .75, min(P.z, 1.36)); P += normalize(out_) * smoothstep(-.13, -.06, P.x) * ((over >> 14 & 3) != 0 ? .010 : (over & 4096) != 0 ? .012 : 0.); }
    if (aX.w > 5.5 && aX.w < 6.5 && P.z < 1.40 && (int(texelFetch(uBones, ivec2(265, row), 0).w + .5) >> 14 & 3) != 0) P.x += .014 * smoothstep(1.40, 1.25, P.z);      // the end of a scarf over a long coat, which moves a little otherwise than the pullover it was laid on
    if (aX.w > 5.5 && aX.w < 6.5) { float ahead = texelFetch(uBones, ivec2(272, row), 0).w; if (ahead != 0.) {      // cap or scarf over a head of face.cpp: skull and neck of those lie elsewhere than the body's own, round which both were made (hatsOf() in person.cpp)
        if (P.z > 1.625) P.x = .012 + (P.x + ahead - .012) * 1.05;
        else { vec2 c = vec2(texelFetch(uBones, ivec2(273, row), 0).w, 0.), d = P.xy - c; float base = texelFetch(uBones, ivec2(274, row), 0).w, r = max(length(d), .001), back = .5 - .5 * d.x / r; P = mix(P, vec3(vec2(-.018, 0.) + d / r * (r - mix(.002, .016, back)), P.z - .022 * back), smoothstep(base - .10, base - .055, P.z)); }      // the ring only, not the end that hangs down
    } }
    if (aX.w > 6.5 && aX.w < 7.5 && b.x == 15) { float ahead = texelFetch(uBones, ivec2(272, row), 0).w; if (ahead != 0.) { P.x += ahead * .9 - .0145; P.y += sign(P.y) * .008 * smoothstep(1.70, 1.66, P.z); } }      // headphones over a head of face.cpp: its ears lie elsewhere than the body's own, for which these were made, and the largest came out through the cups
#ifdef SHADOW
    if (aX.y == 9. || aX.y == 1.) P -= aN.xyz * .0025; else if (aX.y == 4. || aX.y == 5. || aX.y > 9.5) P -= aN.xyz * .005;      // who throws the shadow is a little slimmer than who is seen: the coarser mesh would shade the finer one's own skin and shirt in torn patches
#endif
    vec3 at = texelFetch(uBones, ivec2(264, row), 0).xyz; vec4 p = vec4(P, 1.); float tint = gilet && aX.y == 10. ? 8. : aX.w, face = 0.; vec3 lean = vec3(0.), nrm = aN.xyz; float deep = 0., bare = 0., open = 0.;
    if (tint > 15.5) {      // head, eyes, brows
        vec4 life = texelFetch(uBones, ivec2(275, row), 0); vec2 look = texelFetch(uBones, ivec2(277, row), 0).xy;      // lids left and right, jaw, lips made round; where the eyes look, to the left and up (src/life.h)
        if (aW.y == 0. && (life != vec4(0.) || look != vec2(0.))) {
            vec4 mid = texelFetch(uBones, ivec2(276, row), 0); vec3 c = mid.xyz; c.y *= sign(aP.y);
            if (aX.y == 3.) { p.xyz -= c; float l = cos(look.x), m = sin(look.x); mat3 q = mat3(l, m, 0., -m, l, 0., 0., 0., 1.); l = cos(look.y); m = sin(look.y); q = q * mat3(l, 0., m, 0., 1., 0., -m, 0., l); p.xyz = q * p.xyz + c; nrm = q * nrm; }
            else {
                float a = (aB.y - 128.) * (.8 / 127.) * (aP.y > 0. ? life.x : life.y), l = cos(a), m = sin(a); vec2 v = p.xz - c.xz; p.xz = c.xz + vec2(v.x * l - v.y * m, v.x * m + v.y * l); nrm.xz = vec2(nrm.x * l - nrm.z * m, nrm.x * m + nrm.z * l);
                bare = min(1., abs(a) * 3.) * smoothstep(.3, .6, aP.y > 0. ? life.x : life.y) /* only of a lid that is shutting: when it follows the look the fold and the lashes stay as dark as they are painted, that line is what one sees of an eye from three metres */; if (bare > 0.) nrm = normalize(mix(normalize(nrm), normalize(p.xyz - c), .85 * bare));      // the skin of a shut lid lies in the open on the ball, and not in the fold any more
                float d = (P.z - mid.w) / .020, near_ = exp(-d * d) * smoothstep(-.035, .0, P.x - c.x) * (1. - smoothstep(.026, .044, abs(P.y))) * life.w; p.y *= 1. - .30 * near_; p.x += .005 * near_ * (1. - smoothstep(.010, .030, abs(P.y)));      // o and u: narrower, and a little ahead
                open = life.z; deep = aB.w / 255. * min(1., life.z * 4.); p.x -= .014 * step(250., aB.w) * min(1., life.z * 2.5); a = -aB.z / 255. * life.z * .16; l = cos(a); m = sin(a); vec2 h = c.xz + vec2(-.078, -.040); v = p.xz - h; p.xz = h + vec2(v.x * l - v.y * m, v.x * m + v.y * l); nrm.xz = vec2(nrm.x * l - nrm.z * m, nrm.x * m + nrm.z * l);
            }
        }
        float brow = texelFetch(uBones, ivec2(277, row), 0).w; if (brow > 0. && aX.y != 3.) {      // who speaks or greets lifts the brows and a little the cheeks; 0 for all others, and nothing of them moves
            vec4 mid = texelFetch(uBones, ivec2(276, row), 0); vec3 d = vec3(P.x - mid.x, abs(P.y) - mid.y, P.z - mid.z); float ahead = smoothstep(-.005, .012, d.x);
            p.z += brow * ahead * (.0027 * (aX.y == 2. ? step(abs(aB.y - 128.), 1.5) * step(0., d.z) : smoothstep(.0035, .0095, d.z)) * smoothstep(.060, .034, d.z) * smoothstep(.040, .022, d.y) + .0020 * exp(-dot(d.yz - vec2(.010, -.030), d.yz - vec2(.010, -.030)) / .00022)); p.x += brow * ahead * .0010 * exp(-dot(d.yz - vec2(.010, -.030), d.yz - vec2(.010, -.030)) / .00022);
        }
        tint -= 16.; face = texelFetch(uBones, ivec2(266, row), 0).w;
        if (face > .5 && aX.y > 8.5) { vec2 q = (aUV - FACE_AT.xy) / FACE_AT.z; p.xyz += textureLod(uShape, vec3(q, face * 2. - 2.), 0.).xyz * .03; lean = textureLod(uShape, vec3(q, face * 2. - 1.), 0.).xyz * 2.; }
    }
#ifndef SHADOW
    p.z = min(p.z, texelFetch(uBones, ivec2(265, row), 0).x);      // through its own eyes a person sees no collar: it is folded away under the camera
#endif
    vec3 w = at + vec3(dot(A, p), dot(B, p), dot(C, p)); vK = aX.xy; float worn = 0.; if (aX.y == 4. || aX.y > 9.5) { int s = int(texelFetch(uBones, ivec2(265, row), 0).w + .5); worn = float(aX.y == 4. ? s >> 8 & 1 : aX.y == 10. ? s & 15 : aX.y == 12. ? s >> 14 & 3 : s >> 4 & 15); if (aX.y < 11.5) vK.x += worn; if (aX.y == 10. && (s >> 19 & 1) == 1) worn = 9.; /* a striped T-shirt */ } if (aX.y == 5. && aX.w == 2.) worn = float(cloth >> 16 & 3); vUV = vec4(aUV, mix(aX.z / 255., 2., bare), aX.y == 10. && aW.w == 0. && aB.w > 54.5 ? (255. - aB.w) * .0006 : .12) /* w: how far from the opening for the neck, metres (neckBand in capmesh.h) */; if (deep > 0.) vUV.z -= deep * (1. + vUV.z);      // over 1: a shut lid, under 0: inside a mouth (person.frag)
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.);
#else
    { vec4 f = texelFetch(uBones, ivec2(265, row), 0), k = texelFetch(uBones, ivec2(264, row), 0); vF = vec3(f.yz, face); vS = aX.y > 8.5 && aX.y < 9.5 && aX.w > 15.5 ? 1. : worn; float l = dot(A.xyz, A.xyz) + dot(B.xyz, B.xyz) + dot(C.xyz, C.xyz); vR = vec4(aP, clamp((1. - l / (3. * k.w * k.w)) * 5., 0., 1.)); }      // matrices that disagree add up to a shorter one: here something is bent
    vM = vec3(0.); vE = vec4(0.); if (aX.y == 3. && tint >= 0.) { vec4 c = texelFetch(uBones, ivec2(276, row), 0); vec2 g = texelFetch(uBones, ivec2(277, row), 0).xy; c.y *= sign(aP.y); vec3 o = normalize(p.xyz - c.xyz), ahead = vec3(cos(g.x) * cos(g.y), sin(g.x) * cos(g.y), sin(g.y)); float th = acos(clamp(dot(o, ahead), -1., 1.)); o = normalize(o + normalize(o - ahead * dot(o, ahead) + 1e-5) * tan(.5 * th * (1. - smoothstep(.36, .58, th)))); vM = vec3(dot(A.xyz, o), dot(B.xyz, o), dot(C.xyz, o)); }      // how the clear front of an eye stands: its mesh has the hollow iris behind it, and the front bulges out of the ball
    if (aX.y == 2.) open = texelFetch(uBones, ivec2(275, row), 0).z;      // hair too: long hair hangs behind the open mouth
    if (open > 0.) { int h = 15 /* the head, PB_HEAD, three texels each */; vec4 a = texelFetch(uBones, ivec2(h, row), 0), b = texelFetch(uBones, ivec2(h + 1, row), 0), c = texelFetch(uBones, ivec2(h + 2, row), 0); vec3 t = at + vec3(a.w, b.w, c.w), v = uCam.xyz - t, e = (a.xyz * v.x + b.xyz * v.y + c.xyz * v.z) / dot(a.xyz, a.xyz); v = w - uCam.xyz; vM = (a.xyz * v.x + b.xyz * v.y + c.xyz * v.z) / dot(a.xyz, a.xyz); vE = vec4(e - vec3(texelFetch(uBones, ivec2(277, row), 0).z - .004, 0., texelFetch(uBones, ivec2(276, row), 0).w), open); }      // seen from the head: the eye of the camera, against the upper teeth, and the way from it to here. person.frag looks for the teeth between them
    vec3 n = nrm + lean; vN = vec3(dot(A.xyz, n), dot(B.xyz, n), dot(C.xyz, n)); A = B = C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k] + 132, row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 133, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 134, row), 0) * aW[k]; }
    vH = texelFetch(uBones, ivec2(267, row), 0).rgb; vT = texelFetch(uBones, ivec2(266 + int(tint + .5), row), 0); if (int(tint + .5) == 0) vT.w = texelFetch(uBones, ivec2(267, row), 0).w; vP = w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at + vec3(dot(A, p), dot(B, p), dot(C, p)), 1.); gl_Position = seat(w, 0.);
#endif
}
