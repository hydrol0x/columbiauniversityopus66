layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aT; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aB; layout(location = 5) in vec4 aW; layout(location = 6) in vec4 aX;
// Heads out of tools/person/gnm.py (src/face.cpp): bound to the bones of person.vert (a row of uBones is a person), with expressions laid over them close by. aX: what it is (0 skin, 1 eye, 2 lash, 3 brow, 4 teeth, 5 the mouth inside, 6 a card of hair, tools/person/hair.py: then how much light comes in from all round, how much from outside, and a number of its own), how open to the sky, how thick the flesh is there (of 25 mm), how coarse the pores
uniform highp sampler2D uBones; uniform highp isampler2D uShapes; uniform int uRow, uBase, uCount; uniform vec4 uMien[8]; /* number of an expression, how much of it */ uniform vec3 uPivot[2]; uniform vec2 uGaze;      // uShapes: two texels a corner, way and change of the normal, one expression after the other
#ifdef SHADOW
uniform mat4 uLVP;
#ifdef HAIR
out vec2 vUV; flat out float vLock;
#endif
#else
out vec3 vP; out vec3 vN; out vec4 vT; out vec2 vUV; out vec4 vX; out vec4 vNow; out vec4 vWas; out vec3 vE; out vec3 vV; flat out mat3 vQ;      // for the eyes: vE the place in the eye's own space, vV the way to the camera there, vQ from there into the world
#endif
ivec4 shapeAt(int k, int half_) { int i = (k * uCount + gl_VertexID - uBase) * 2 + half_; return texelFetch(uShapes, ivec2(i & 2047, i >> 11), 0); }
void bone(ivec4 b, int from, out vec4 A, out vec4 B, out vec4 C) { A = B = C = vec4(0.); for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k] + from, uRow), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + from + 1, uRow), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + from + 2, uRow), 0) * aW[k]; } }
const int HEAD = 15;      // where the matrix of the head begins
vec3 put(vec4 A, vec4 B, vec4 C, vec4 p) { return vec3(dot(A, p), dot(B, p), dot(C, p)); }
void main() {
    vec3 p = aP, n = aN.xyz; for (int k = 0; k < 8; k++) if (uMien[k].y != 0.) { int s = int(uMien[k].x + .5); p += vec3(shapeAt(s, 0).xyz) * (uMien[k].y * 2e-6); n += vec3(shapeAt(s, 1).xyz) * (uMien[k].y / 16383.); }
    ivec4 b = ivec4(aB + .5) * 3; bool eye = aX.x > .5 && aX.x < 1.5; vec4 A, B, C, a, c, d; bone(b, 0, A, B, C); vec3 at = texelFetch(uBones, ivec2(264, uRow), 0).xyz, e = vec3(0.), pv = vec3(0.); mat3 G = mat3(1.);
    if (eye) {      // the balls turn about their own middles, which are not those of the old head: only the turn of their bones counts, the middle goes with the head
        pv = uPivot[aP.y > 0. ? 0 : 1]; float y = uGaze.x, q = uGaze.y; G = mat3(cos(y), sin(y), 0., -sin(y), cos(y), 0., 0., 0., 1.) * mat3(cos(q), 0., sin(q), 0., 1., 0., -sin(q), 0., cos(q)); e = p - pv; p = G * e; n = G * n;
        A.w = B.w = C.w = 0.; for (int k = 0; k < 3; k++) { float m = dot(texelFetch(uBones, ivec2(HEAD + k, uRow), 0), vec4(pv, 1.)); if (k == 0) A.w = m; else if (k == 1) B.w = m; else C.w = m; } }
    vec3 w = at + put(A, B, C, vec4(p, 1.));
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.);
#ifdef HAIR
    vUV = aUV; vLock = aX.w;
#endif
#else
    vec4 o = vec4(p, 1.); bone(b, 132, a, c, d); if (eye) { a.w = dot(texelFetch(uBones, ivec2(HEAD + 132, uRow), 0), vec4(pv, 1.)); c.w = dot(texelFetch(uBones, ivec2(HEAD + 133, uRow), 0), vec4(pv, 1.)); d.w = dot(texelFetch(uBones, ivec2(HEAD + 134, uRow), 0), vec4(pv, 1.)); }
    mat3 R = transpose(mat3(A.xyz, B.xyz, C.xyz)); vN = R * n; vT = vec4(R * aT.xyz, aW.w > 0. ? 0. : aB.w / 255.); /* .w: hair grows here (scalpUnderCards) */ vUV = aUV; vX = vec4(aX.x, aX.yzw / 255.); if (aX.x > 3.5 && aX.x < 5.5) vX.y = mix(.04, .75, smoothstep(.048, .092, aP.x)); /* the farther back in the mouth the darker, however wide it stands open */ vP = w; vE = e; vV = transpose(R * G) * (uCam.xyz - w); vQ = R * G;
    vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at + put(a, c, d, o), 1.); if (aX.x < .5) { vec3 v = w - uCam.xyz; w += v / length(v) * (.012 * smoothstep(1.525, 1.490, aP.z + .30 * max(aP.x + .02, 0.) + .1 * min(aP.x + .02, 0.))); } gl_Position = seat(w, 0.);      // under a collar cloth lies in front, whatever the two shapes do there
#endif
}
