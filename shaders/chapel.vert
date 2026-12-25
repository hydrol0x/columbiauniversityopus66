// The inside of St Paul's Chapel (src/b_chapel_inside.cpp): its light was traced beforehand and lies in the corners, as roots: d from the windows (a: from the open door, which looks up at the sky: more for floors than for walls), l from the lamps.
layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aC; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aD; layout(location = 5) in vec4 aL;
#ifdef SEAT
layout(location = 6) in vec4 aI;      // place and turn of a chair
#endif
#ifdef DOORS
out vec4 vD, vM;      // what chapeldoor.glsl wants to know of a board: the leaves carry it in place of baked light
#endif
uniform vec3 uAt, uDay, uDoor; uniform vec2 uLamp; out vec3 vP, vN, vE; out vec2 vUV; flat out vec4 vC;
void main() {
    vec3 p = aP, n = aN.xyz; float k = 1.;
#ifdef SEAT
    float c = cos(aI.w), s = sin(aI.w); p = vec3(aP.x * c - aP.y * s, aP.x * s + aP.y * c, aP.z) + aI.xyz; n = vec3(aN.x * c - aN.y * s, aN.x * s + aN.y * c, aN.z); k = (.30 + .70 * smoothstep(.05, .85, aP.z)) * (.62 + .38 * n.z);
#endif
#ifdef DOORS
    vD = aD; vM = aL;
#endif
    vP = p; vN = n; vUV = aUV; vC = vec4(aC.rgb, floor(aC.a * 255. + .5)); vE = (uDay * aD.rgb * aD.rgb + uDoor * mix(vec3(1.05, .70, .42) * mix(.16, .8, smoothstep(4., -11., aP.x)), vec3(1.), max(n.z, 0.)) * (aD.a * aD.a * (.32 + 1.1 * max(n.z, 0.))) + uLamp.x * aL.rgb * aL.rgb) * k; gl_Position = uVP * vec4(p + uAt, 1.);
}
