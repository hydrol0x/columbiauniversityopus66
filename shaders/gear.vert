// Small things in hand or in the air (src/gear.cpp). uM: three rows for every part as it is now, then as it was in the last picture.
layout(location = 0) in vec3 aP; layout(location = 1) in vec3 aN; layout(location = 2) in vec3 aC; layout(location = 3) in vec4 aS;
#ifdef MANY      // things with no part that turns, all of a kind at once
layout(location = 4) in vec4 aM0; layout(location = 5) in vec4 aM1; layout(location = 6) in vec4 aM2; layout(location = 7) in vec4 aM3; layout(location = 8) in vec4 aM4; layout(location = 9) in vec4 aM5; layout(location = 10) in vec2 aSpin; flat out vec2 vSpin;
#else
uniform vec4 uM[60];
#endif
#ifdef SHADOW
uniform mat4 uLVP; out vec3 vB; flat out float vKind;
#else
out vec3 vP; out vec3 vN; out vec4 vNow; out vec4 vWas; out vec3 vB; out vec3 vBN; out vec3 vC; out vec2 vS; flat out float vKind;
#endif
void main() {
#ifdef MANY
    vec4 uM[36]; uM[0] = aM0; uM[1] = aM1; uM[2] = aM2; uM[30] = aM3; uM[31] = aM4; uM[32] = aM5; vSpin = aSpin; const int k = 0;
#else
    int k = int(aS.w + .5) * 3;
#endif
    vec4 q = vec4(aP, 1.); vec3 w = vec3(dot(uM[k], q), dot(uM[k + 1], q), dot(uM[k + 2], q)); vB = aP; vKind = aS.z;
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.);
#else
    vP = w; vN = vec3(dot(uM[k].xyz, aN), dot(uM[k + 1].xyz, aN), dot(uM[k + 2].xyz, aN)); vBN = aN; vC = aC; vS = aS.xy; vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(dot(uM[k + 30], q), dot(uM[k + 31], q), dot(uM[k + 32], q), 1.); gl_Position = seat(w, 0.);
#endif
}
