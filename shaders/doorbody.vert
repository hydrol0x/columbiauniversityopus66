layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; uniform vec3 uSize; uniform vec2 uTurn;      // a body as web/bodies has it (tools/person/web_bodies.py): standing, tenths of a millimetre
#ifdef SHADOW
uniform mat4 uLVP;
#else
out vec3 vP, vN, vR; out float vOpen;
#endif
out vec2 vUV;
vec3 turn(vec3 v) { return vec3(v.x * uTurn.x - v.y * uTurn.y, v.x * uTurn.y + v.y * uTurn.x, v.z); }
void main() { vec3 w = turn(aP * uSize); vUV = aUV;
#ifdef SHADOW
    gl_Position = uLVP * vec4(w, 1.);
#else
    vR = aP * 1e-4; vP = w; vN = turn(aN.xyz / uSize); vOpen = aN.w < 0. ? aN.w + 256. / 127. : aN.w; vOpen *= 127. / 255.; gl_Position = seat(w, 0.);
#endif
}
