// Dogs (src/dogbody.cpp). A row of uBones is a dog: 32 matrices of three texels each as they are now, 32 as they were in the last frame, then place, three colours, collar. The same skin is drawn uDog.y times, each a little further out along the hair.
// ROPE: the lead, with its corners where they are
#ifdef ROPE
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aP0; layout(location = 2) in vec3 aN; layout(location = 3) in vec3 aC;
#ifdef SHADOW
uniform mat4 uLVP; void main() { gl_Position = uLVP * vec4(aP, 1.); LAID(uLVP) }
#else
out vec3 vP; out vec3 vN; out vec3 vC; out vec4 vNow; out vec4 vWas;
void main() { vP = aP; vN = aN; vC = aC; vNow = uCurVP * vec4(aP, 1.); vWas = uPrevVP * vec4(aP0, 1.); gl_Position = seat(aP, 0.); }
#endif
#else
layout(location = 0) in vec3 aP; layout(location = 1) in float aFur; layout(location = 2) in vec4 aN; layout(location = 3) in vec4 aFl; layout(location = 4) in vec4 aMix; layout(location = 5) in vec4 aB; layout(location = 6) in vec4 aW;
uniform highp sampler2D uBones; uniform vec2 uDog;      // row; layers
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vB; out vec4 vMix; out vec3 vFl; out vec2 vH; out float vNose; out float vRidge; out vec3 vFw; flat out vec2 vKind; flat out int vRow;
#endif
void main() {
    int row = int(uDog.x + .5); ivec4 b = ivec4(aB + .5) * 3; vec4 A = vec4(0), B = vec4(0), C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k], row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 1, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 2, row), 0) * aW[k]; }
    vec4 at = texelFetch(uBones, ivec2(192, row), 0); float L = aFur * 2e-5, h = uDog.y < 1.5 ? .52 : 1. - float(gl_InstanceID) / (uDog.y - 1.);      /* the outermost first: what it hides need not be painted */ vec3 n = aN.xyz / 127., f = aFl.xyz / 127., p = aP * 5e-5; vec4 q = vec4(p + n * L * h * (1. - .42 * h) + f * L * h * h * .62, 1.); vec3 fall = vec3(0., 0., -3. * L * L * h * h * at.w), w = at.xyz + vec3(dot(A, q), dot(B, q), dot(C, q)) + fall;
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.); LAID(uLVP)
#else
    vB = p; vMix = aMix; vH = vec2(h, L); vNose = aN.w > .5 && aN.w < 1.5 ? 1. : 0.; vKind = vec2(aN.w > 1.5 ? 2. : 0., uDog.y); vRow = row; vRidge = aFl.w / 127.; vN = vec3(dot(A.xyz, n), dot(B.xyz, n), dot(C.xyz, n)); vFw = vec3(dot(A.xyz, f), dot(B.xyz, f), dot(C.xyz, f)); vFl = f; A = B = C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k] + 96, row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 97, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 98, row), 0) * aW[k]; }
    vP = w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at.xyz + vec3(dot(A, q), dot(B, q), dot(C, q)) + fall, 1.); gl_Position = seat(w, 0.);
#endif
}
#endif
