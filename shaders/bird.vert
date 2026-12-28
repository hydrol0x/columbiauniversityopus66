layout(location = 0) in vec4 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aB; layout(location = 4) in vec4 aW; layout(location = 5) in float iRow;
// Birds (src/birdbody.cpp). A row of uBones is a bird: 23 matrices of three texels each as they are now, 23 as they were in the last frame, the place and size, the pictures, the colour of the undersides.
uniform highp sampler2D uBones;
#ifdef SHADOW
uniform mat4 uLVP; out vec2 vUV; flat out vec3 vK;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vUV; flat out vec4 vK; flat out vec4 vU;
#endif
void main() {
    int row = int(iRow + .5); ivec4 b = ivec4(aB + .5) * 3; vec4 A = vec4(0), B = vec4(0), C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k], row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 1, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 2, row), 0) * aW[k]; }
    vec3 at = texelFetch(uBones, ivec2(138, row), 0).xyz; vec4 p = vec4(aP.xyz * 2e-5, 1.), pic = texelFetch(uBones, ivec2(139, row), 0); float kind = floor(aP.w / 256. + .001), open = (aP.w - kind * 256.) / 255.; vec3 w = at + vec3(dot(A, p), dot(B, p), dot(C, p));
#ifdef SHADOW
    vUV = aUV; vK = vec3(pic.x, kind, 0.); gl_Position = uLVP * vec4(w, 1.); LAID(uLVP)
#else
    vK = vec4(pic.xyz, kind); vUV = vec3(aUV, open); vU = texelFetch(uBones, ivec2(140, row), 0); vN = vec3(dot(A.xyz, aN.xyz), dot(B.xyz, aN.xyz), dot(C.xyz, aN.xyz)); A = B = C = vec4(0);
    for (int k = 0; k < 4; k++) if (aW[k] > 0.) { A += texelFetch(uBones, ivec2(b[k] + 69, row), 0) * aW[k]; B += texelFetch(uBones, ivec2(b[k] + 70, row), 0) * aW[k]; C += texelFetch(uBones, ivec2(b[k] + 71, row), 0) * aW[k]; }
    vP = w; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at + vec3(dot(A, p), dot(B, p), dot(C, p)), 1.); gl_Position = seat(w, 0.);
#endif
}
