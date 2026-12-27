// Hair by hair (tools/person/strands.py, src/face.cpp): ribbons a wisp of hairs wide that always face the eye. Never narrower than a pixel or so, or they would fall between the pixels: hairs.frag covers them in part instead. With CARDS the cards of hair.py, lit in the same way
#ifdef CARDS
layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aT; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aB; layout(location = 5) in vec4 aW; layout(location = 6) in vec4 aX;
#else
uniform highp usampler2D uPlaces; uniform vec3 uGroup; uniform vec3 uLo, uSpan;      // four numbers a place, 2048 in a row: where in the box, then ribbon's width (1e-5 m) x 256 + 16 x how high it lies among its neighbours + light from the sky, 0 to 15 both; uGroup: first place, places a line, first line
#endif
uniform highp sampler2D uBones; uniform int uRow;
uniform highp sampler3D uCrossed; uniform vec4 uNet;      // how many hairs a line crosses from here outwards: log(1 + n), mean and slope along x, y, z; where the grid begins, one over its size below
uniform float uCapped; uniform vec3 uNetBy, uShow;      // ribbons: y: the sides are cropped (lines of four places); cards: z: the same
out vec3 vN, vT; out vec4 vNow, vWas; out vec2 vUV; out vec4 vX; flat out float vSeed; out float vLock;      // vUV: hairs: metres from the middle of the ribbon, how far along; vX: light from the sky, log(1 + hairs) towards the sun, half the ribbon, a pixel (both metres); cards: as in face.vert
void main() {
    vec3 at = texelFetch(uBones, ivec2(264, uRow), 0).xyz; vec4 A = vec4(0.), B = A, C = A, a = A, b = A, c = A;
#ifdef CARDS
    vec3 p = aP, t = aT.xyz; vec3 w = aW.xyz; ivec3 id = ivec3(aB.xyz + .5);
#else
    int j = gl_VertexID / 2, m = int(uGroup.y), k = j % m, line = j / m; j += int(uGroup.x); ivec4 q = ivec4(texelFetch(uPlaces, ivec2(j & 2047, j >> 11), 0)); int j0 = j - int(k > 0), j1 = j + int(k < m - 1);
    vec3 p = uLo + uSpan * vec3(q.xyz) / 65535., t = uSpan * (vec3(texelFetch(uPlaces, ivec2(j1 & 2047, j1 >> 11), 0).xyz) - vec3(texelFetch(uPlaces, ivec2(j0 & 2047, j0 >> 11), 0).xyz)) + 1e-7;
    float f = smoothstep(1.535, 1.43, p.z) * .55; vec3 w = vec3(1. - f, f * .45, f * .55); ivec3 id = ivec3(5, 4, 3);      // head, neck, chest
#endif
    for (int e = 0; e < 3; e++) if (w[e] > 0.) { int o = id[e] * 3; A += texelFetch(uBones, ivec2(o, uRow), 0) * w[e]; B += texelFetch(uBones, ivec2(o + 1, uRow), 0) * w[e]; C += texelFetch(uBones, ivec2(o + 2, uRow), 0) * w[e]; a += texelFetch(uBones, ivec2(o + 132, uRow), 0) * w[e]; b += texelFetch(uBones, ivec2(o + 133, uRow), 0) * w[e]; c += texelFetch(uBones, ivec2(o + 134, uRow), 0) * w[e]; }
    vec4 o = vec4(p, 1.); mat3 R = transpose(mat3(A.xyz, B.xyz, C.xyz)); vec3 P = at + vec3(dot(A, o), dot(B, o), dot(C, o)), P0 = at + vec3(dot(a, o), dot(b, o), dot(c, o)); vT = normalize(R * t); vNow = uCurVP * vec4(P, 1.); vWas = uPrevVP * vec4(P0, 1.);
    vec4 g = textureLod(uCrossed, (p - uNet.xyz) * uNetBy, 0.); vec3 open = (g.yzw - .5) * 8.4; vN = R * normalize(-open + 1e-5); float n = max(0., g.x * 4.2 + dot(open, transpose(R) * uSunDir.xyz));      // the way out is where the fewest hairs are
#ifdef CARDS
    vN = normalize(R * aN.xyz); vUV = aUV; if (uShow.z > 0.) n = max(n, .9 + 2.2 * smoothstep(.25, -.40, dot(vN, uSunDir.xyz))); vX = vec4(aX.y / 255., n, uCapped > 0. ? p.z - (1.700 + .27 * p.x) : -1. /* what is under a cap */, 0.); vSeed = aX.w; vLock = 1.;
#else
    vec3 V = uCam.xyz - P; float dist = length(V), px = 2. * dist / (uProj[1][1] * uRes.y), wide = float(q.w >> 8) * .5e-5, half_ = wide + .75 * px, s = (gl_VertexID & 1) == 0 ? -half_ : half_; P += normalize(cross(vT, V) + 1e-9) * s; vUV = vec2(s, float(k) / float(m - 1)); float low = float(q.w >> 4 & 15) / 15.; vX = vec4(float(q.w & 15) / 15. * low, n + 1.7 * (1. - low), wide, px); vSeed = float((line + int(uGroup.z)) % 65521); j0 = int(uGroup.x) + line * m; vec3 r = uSpan * vec3(texelFetch(uPlaces, ivec2(j0 & 2047, j0 >> 11), 0).xyz) / 65535. * 95.; bool crop = uShow.y > 0. && uGroup.y < 4.5; if (crop) vX.y = .75 + 2.4 * smoothstep(.25, -.40, dot(vN, uSunDir.xyz)); else vX.y += .22 * uShow.y;      // cropped hair has no locks and no depth of its own: shaded by the way the head turns there, the grid drew patches on it
    vLock = mix(.5, 1., low) * (crop ? 1. : uShow.y > 0. ? .90 + .20 * vnoise(r.xy + r.z * vec2(.83, -.61) + 7.) : .80 + .40 * vnoise(r.xy + r.z * vec2(.83, -.61) + 7.)); if (uGroup.y > 20.) vX.x *= .67, vLock *= 1.45; else if (uGroup.y == 14.) vX.x *= .22 + .28 * low, vX.y += 1.5, vLock *= 1.1; /* twists: a hair wound round another shows the eye little of its gleam, and the hanging ends, which the open sky lights from every side, were as white as frost */      /* curls: the same colour under the sky, a third less of its gleam, which lay on them in white crumbs */ if (!crop) vT = normalize(vT + vN * (.09 * (vnoise(r.yx * .8 + r.z * vec2(-.47, .71) + 31.) - .5)));      /* a lock has one slope: its hairs gleam together, the next lock a little higher or lower */      // low: how deep it lies between the ridges of the locks. Neighbours grow into one lock: no two locks are quite as dark
#endif
    gl_Position = seat(P, 0.);
}
