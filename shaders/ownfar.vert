layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aBn; layout(location = 5) in vec4 aW; layout(location = 6) in vec4 aXn;
#define aB (aBn * 255.)
#define aX floor(aXn * 255. + .5)
// Heads of their own from eight metres on, all of them in two draws (src/ownhead.cpp): the skin, whose triangles they share, and what stands free, whose corners are read one by one. uFar: a row for each place: corners of the skin from 0 on, of hair, beard and frame from 512 on (two texels each), numbers of the head from 4000 on
uniform highp sampler2D uBones; uniform highp usampler2D uFar; uniform vec4 uWho[20]; /* two in each: row of uBones, place */ uniform int uFree, uBase;
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vE; out vec4 vX; out vec3 vTint; out float vRow;      // vX: what it is (0 skin, 1 eye, 5 the mouth inside; 10 shell, 11 card, 12 frame), openness, thickness, layer; vE: from the middle of the eye
#endif
out vec3 vUV;
vec3 un(uint n) { ivec3 v = ivec3(n & 1023u, n >> 10 & 1023u, n >> 20 & 1023u); v -= ivec3(greaterThan(v, ivec3(511))) * 1024; return vec3(v) / 511.; }
void main() {
    vec4 two = uWho[gl_InstanceID >> 1]; ivec2 who = ivec2(((gl_InstanceID & 1) == 0 ? two.xy : two.zw) + .5); vec3 tint = vec3(1.); int row = who.x; vec4 b = aB, w = aW, x = aX; vec2 uv = aUV; uvec4 a; vec3 e = vec3(0.); float layer = float(who.y); bool eye = false;
    if (uFree == 0) { a = texelFetch(uFar, ivec2(gl_VertexID - uBase, who.y), 0); eye = x.x > .5 && x.x < 1.5; }
    else {
        if (uint(gl_VertexID) >= texelFetch(uFar, ivec2(4000, who.y), 0).w) { gl_Position = vec4(0., 0., 2., 1.); vUV = vec3(0.);
#ifndef SHADOW
            vP = vN = vE = vec3(0.); vNow = vWas = vX = vec4(0.); vRow = float(who.y); vTint = vec3(1.);
#endif
            return; }
        a = texelFetch(uFar, ivec2(512 + gl_VertexID * 2, who.y), 0); uvec4 q = texelFetch(uFar, ivec2(513 + gl_VertexID * 2, who.y), 0); uv = vec2(q.x & 65535u, q.x >> 16) / 65535.; b = vec4(5., 4., 3., 0.); w = vec4(q.y & 255u, q.y >> 8 & 255u, q.y >> 16 & 255u, 0u) / 255.; x = vec4(10. + float(q.y >> 24), float(q.z & 255u), 255., 0.); tint = vec3(q.w & 255u, q.w >> 8 & 255u, q.w >> 16 & 255u) / 128.; if (q.w >> 24 != 0u) tint *= tint * (3.1 * 128. * 128. / (255. * 255.)); /* as in strand.vert */ layer += 40. * (1. + float(q.z >> 8 & 255u)); }
    vec4 p = vec4(uintBitsToFloat(a.xyz), 1.); vec3 n = un(a.w), at = texelFetch(uBones, ivec2(264, row), 0).xyz; ivec4 k = ivec4(b + .5) * 3; if (eye) k = ivec4(15); vec4 A = vec4(0.), B = A, C = A; for (int i = 0; i < 4; i++) if (w[i] > 0.) { A += texelFetch(uBones, ivec2(k[i], row), 0) * w[i]; B += texelFetch(uBones, ivec2(k[i] + 1, row), 0) * w[i]; C += texelFetch(uBones, ivec2(k[i] + 2, row), 0) * w[i]; }
    vec3 P = at + vec3(dot(A, p), dot(B, p), dot(C, p)); vUV = vec3(uv, layer);
#ifdef SHADOW
    gl_Position = uLVP * vec4(P, 1.);
#else
    if (eye) e = p.xyz - uintBitsToFloat(texelFetch(uFar, ivec2(p.y > 0. ? 4000 : 4001, who.y), 0).xyz); vN = vec3(dot(A.xyz, n), dot(B.xyz, n), dot(C.xyz, n)); vP = P; vE = e; vX = vec4(x.x, x.yzw / 255.); vRow = float(who.y); vTint = tint; vNow = uCurVP * vec4(P, 1.);
    A = B = C = vec4(0.); for (int i = 0; i < 4; i++) if (w[i] > 0.) { A += texelFetch(uBones, ivec2(k[i] + 132, row), 0) * w[i]; B += texelFetch(uBones, ivec2(k[i] + 133, row), 0) * w[i]; C += texelFetch(uBones, ivec2(k[i] + 134, row), 0) * w[i]; }
    vWas = uPrevVP * vec4(at + vec3(dot(A, p), dot(B, p), dot(C, p)), 1.); if (x.x < .5) { vec3 v = P - uCam.xyz; P += v / length(v) * (.012 * smoothstep(1.525, 1.490, p.z)); } gl_Position = seat(P, 0.);
#endif
}
