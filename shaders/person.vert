layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aB; layout(location = 4) in vec4 aW; layout(location = 5) in vec4 aX; layout(location = 6) in float iRow;
// People (src/person.cpp). A row of uBones is a person: 44 matrices of three texels each as they are now, 44 as they were in the last frame, the place, then nine colours.
uniform highp sampler2D uBones;
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; flat out vec4 vT; out vec4 vR; flat out vec2 vF; flat out vec3 vH; flat out vec4 vA; flat out vec4 vB; flat out vec4 vM;      // vR: the place on the body as it was made, and how much the joints there are bent; vF: number of the person, depth of the folds (0: the player); vH: the colour of the hair
#endif
out vec3 vUV; flat out vec2 vK;
// a face of its own on one of nine heads, and its smile: smooth shifts of what is on the head, by where it lies against eye, mouth, nose and chin (tools/person/assemble_cast.py measures them). a: eye x z, corner of the mouth y z; b: its x, tip of the nose x z, chin z; s, t: PersonDraw::face; m: smile
float hump(float x, float w) { x /= w; return exp(-x * x); }
vec3 face(vec3 p, vec4 a, vec4 b, vec4 s, vec4 t, vec4 m) {
    float up = smoothstep(b.w - .045, b.w - .004, p.z), y = abs(p.y), g = sign(p.y), front = smoothstep(a.x - .10, a.x - .035, p.x), d; vec3 q = p; if (up <= 0.) return p;
    q.y *= 1. + up * (.050 * s.x + .11 * s.y * hump(p.z - a.w + .010, .036) * smoothstep(a.x - .12, a.x - .06, p.x)); q.z -= .0075 * s.z * up * sat((a.y - p.z) / (a.y - b.w));
    d = hump(p.y, .021) * hump(p.z - b.z - .008, .022) * smoothstep(b.y - .045, b.y - .012, p.x); q.x += .0045 * s.w * d; q.y *= 1. + .20 * s.w * d; q.z -= .0040 * t.w * hump(p.y, .018) * hump(p.z - b.z, .013) * smoothstep(b.y - .040, b.y - .015, p.x);
    q.z += .0032 * t.x * hump(p.z - a.y - .022, .012) * front; d = hump(p.y, a.z) * hump(p.z - a.w, .012) * smoothstep(b.x - .020, b.x, p.x); q.x += .0022 * t.y * d; q.z += (p.z - a.w) * .24 * t.y * d; q.y += g * .0055 * t.z * hump(y - .042, .022) * hump(p.z - b.z + .014, .030) * front;
    d = hump(y - a.z, .014) * hump(p.z - a.w, .015) * front * (1. + g * (.28 * fract(s.x * 7.3 + .5) - .14)) /* nobody smiles evenly */; q += m.x * d * vec3(-.0022, g * .0046, .0062); d = hump(y - .037, .017) * hump(p.z - b.z - .002, .017) * front; q += m.x * d * vec3(.0026, g * .001, .0028); q.z += m.x * .0011 * hump(p.z - a.y + .011, .005) * front;
    return q;
}
void main() {
    int row = int(iRow + .5); ivec4 b = ivec4(aB + .5) * 3; vec4 A = vec4(0), B = vec4(0), C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k], row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 1, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 2, row), 0) * aW[k]; }
    vec3 at = texelFetch(uBones, ivec2(264, row), 0).xyz; vec4 p = vec4(aP, 1.);
#ifndef SHADOW
    p.z = min(p.z, texelFetch(uBones, ivec2(265, row), 0).x);      // through its own eyes a person sees no collar: it is folded away under the camera
#endif
    vec4 fa = texelFetch(uBones, ivec2(275, row), 0), fb = texelFetch(uBones, ivec2(276, row), 0), fm = texelFetch(uBones, ivec2(279, row), 0); vec3 nrm = aN.xyz;
    if (fa.y > 0. && aP.z > fb.w - .05 && abs(aP.y) < .2) { vec4 fs = texelFetch(uBones, ivec2(277, row), 0), ft = texelFetch(uBones, ivec2(278, row), 0); if (dot(fs, fs) + dot(ft, ft) + fm.x * fm.x > 1e-6) { p.xyz = face(aP, fa, fb, fs, ft, fm);
#ifndef SHADOW
        if (aX.y != 2. && aX.y != 3.) { vec3 u = normalize(cross(nrm, vec3(.31, .22, .92))), v = cross(nrm, u); u = face(aP + u * .002, fa, fb, fs, ft, fm) - p.xyz; v = face(aP + v * .002, fa, fb, fs, ft, fm) - p.xyz; nrm = normalize(cross(u, v)); }
#endif
    } }
    vec3 w = at + vec3(dot(A, p), dot(B, p), dot(C, p)); vK = aX.xy; vUV = vec3(aUV, aX.z / 255.);
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.);
#else
    { vec4 f = texelFetch(uBones, ivec2(265, row), 0), k = texelFetch(uBones, ivec2(264, row), 0); vF = f.yz; float l = dot(A.xyz, A.xyz) + dot(B.xyz, B.xyz) + dot(C.xyz, C.xyz); vR = vec4(aP, clamp((1. - l / (3. * k.w * k.w)) * 5., 0., 1.)); }      // matrices that disagree add up to a shorter one: here something is bent
    vA = fa; vB = fb; vM = fm; vN = vec3(dot(A.xyz, nrm), dot(B.xyz, nrm), dot(C.xyz, nrm)); A = B = C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k] + 132, row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 133, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 134, row), 0) * aW[k]; }
    vH = texelFetch(uBones, ivec2(267, row), 0).rgb; vT = texelFetch(uBones, ivec2(266 + int(aX.w + .5), row), 0); vP = w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at + vec3(dot(A, p), dot(B, p), dot(C, p)), 1.); gl_Position = seat(w, 0.);
#endif
}
