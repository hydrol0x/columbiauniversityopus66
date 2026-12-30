// Interiors (src/inside.cpp): corners in 36 bytes, light that was traced beforehand and lies in them, for the daylight, for the lamps and for six places of the sun. Things that stand about in many copies carry their light with the copy.
layout(location = 0) in vec3 aP; layout(location = 1) in vec2 aM; layout(location = 2) in vec2 aN; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aC; layout(location = 5) in float aDL; layout(location = 6) in vec2 aDC; layout(location = 7) in float aLL; layout(location = 8) in vec2 aLC; layout(location = 9) in vec4 aS0; layout(location = 10) in vec4 aS1;
#ifdef THING
layout(location = 11) in vec4 iP; layout(location = 12) in vec2 iS; layout(location = 13) in vec4 iC; uniform highp sampler2D uPutL;      // place and turn; size, row of its light; colour
#endif
uniform vec3 uAt; uniform float uUnit;
#if defined(SHADOW) || defined(DEEP)
uniform mat4 uLVP; uniform highp vec4 uLid; /* the tops of the room's hulls */ uniform float uLift;
void main() {
    vec3 p = aP * uUnit;
#ifdef THING
    float c = cos(iP.w), s = sin(iP.w); p *= iS.x; p = vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) + iP.xyz;
#endif
#ifdef NOCLEAR
    if (int(aM.x + .5) == NOCLEAR) { gl_Position = vec4(2., 2., 2., 1.); return; }
#endif
#ifdef DEEP
    if (int(aM.x + .5) == F_CLEAR) gl_Position = vec4(2., 2., 2., 1.); else gl_Position = seat(p + uAt, 0.); }      // InsideArt::depths
#else
    p += uAt;
#ifndef THING
    if (octDec(aN * .5 + .5).z < -.7 && any(lessThan(abs(p.z + .4 - uLid), vec4(.5)))) p.z += uLift;      // a ceiling throws its shadow from a hand's breadth higher up: it is a thin sheet, and what hangs just under it (mouldings, the top of a wall) lay within the tolerance of the map and in the sun of the storey above, which has windows and no floor
#endif
    gl_Position = uLVP * vec4(p, 1.); }
#endif
#else
uniform vec3 uDay, uLamp, uSunB; uniform vec4 uSunW0; uniform vec2 uSunW1; uniform float uSunP; uniform float uUp, uRest /* how much of a thing's light is gone, in a room that does not burn at this hour (src/burning.inl) */; uniform highp sampler2D uDim; uniform vec4 uDimA /* the endless stacks (stacks.inl): how bright the lamps of each place burn; z 0: not here */; out vec3 vP, vN, vE; out vec2 vUV; flat out vec4 vM; out vec3 vC; out vec4 vX;      // uUp: light that lying snow throws up through the windows; vM: material, its two numbers, how loose; vX: place in the thing itself, shade of its own parts
vec3 lightOf(float l, vec2 q) { return l < .5 ? vec3(0.) : exp2(l / 64. - 17.) * vec3(q.x, max(0., 1. - q.x - q.y), q.y); }
#ifdef MIRRORED
uniform vec4 uPl;
#endif
#ifdef ONLYCLEAR
uniform float uHue;
#endif
#ifdef RSHARE
uniform float uThing;      // one program for both here: every program costs Microsoft's compiler its time
#endif
void main() {
#ifdef ONLYCLEAR
    if (int(aM.x + .5) != ONLYCLEAR || (uHue > .5 && max(aC.r, max(aC.g, aC.b)) - min(aC.r, min(aC.g, aC.b)) < .075) /* the colour of a glass is a pass of its own, and most have none */) { gl_Position = vec4(2., 2., 2., 1.); vP = vN = vE = vC = vec3(0.); vUV = vec2(0.); vM = vX = vec4(0.); return; }
#endif
#if defined(F_CLEAR) && !defined(MIRRORED)
    if (int(aM.x + .5) == F_CLEAR) { gl_Position = vec4(2., 2., 2., 1.); vP = vN = vE = vC = vec3(0.); vUV = vec2(0.); vM = vX = vec4(0.); return; }      // clear glass is clear.frag's. Not by a discard: with one in the program every hidden pixel would be reckoned before it is thrown away
#endif
#ifdef RSHARE
    { int k = int(aM.x + .5) - F_PLASTER; if (((k < 32 ? RM0 : RM1) >> uint(k & 31) & 1u) == 0u) { gl_Position = vec4(2., 2., 2., 1.); vP = vN = vE = vC = vec3(0.); vUV = vec2(0.); vM = vX = vec4(0.); return; } }      // another share's: all three corners of a triangle have the same finish (Pack), so it falls together outside the picture
#endif
    vec3 p = aP * uUnit, n = octDec(aN * .5 + .5), tint = aC.rgb; vX = vec4(p, aS1.z);
#ifdef RSHARE
    if (uThing > .5) {
#endif
#ifdef THING
    float c = cos(iP.w), s = sin(iP.w), h = clamp(p.z / max(iC.a * 5.1, .05), 0., 1.); p *= iS.x; p = vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) + iP.xyz; n = vec3(n.x * c - n.y * s, n.x * s + n.y * c, n.z); if (aC.a > .99) tint *= iC.rgb; else tint = tint;
    vec3 q = n * n, lo = vec3(0.), hi = vec3(0.); ivec3 k = ivec3(n.x < 0. ? 1 : 0, n.y < 0. ? 3 : 2, n.z < 0. ? 5 : 4); int row = int(iS.y + .5); for (int e = 0; e < 3; e++) { lo += q[e] * texelFetch(uPutL, ivec2(k[e], row), 0).rgb; hi += q[e] * texelFetch(uPutL, ivec2(k[e] + 6, row), 0).rgb; }      // light from six sides, near its foot and near its top
    vE = mix(lo, hi, smoothstep(.15, .85, h)) * (.05 + .95 * aS1.z) * (1. - uRest);
#endif
#ifdef RSHARE
    } else {
#endif
#if !defined(THING) || defined(RSHARE)
    vec3 d = lightOf(aDL, aDC); vec4 s0 = aS0 * aS0; vec2 s1 = aS1.xy * aS1.xy; if (uSunP > .5) s0 *= s0, s1 *= s1; float sb = dot(s0, uSunW0) + dot(s1, uSunW1); d *= 1. + uUp * max(0., -n.z); vE = uDay * d + uLamp * lightOf(aLL, aLC) + uSunB * sb * d / max(dot(d, vec3(.2126, .7152, .0722)), 1e-6);
#endif
#ifdef RSHARE
    }
#endif
    vP = p + uAt;
#ifdef MIRRORED
    vP -= 2. * (dot(vP, uPl.xyz) - uPl.w) * uPl.xyz;      // behind the pane (InsideArt::reflect)
#endif
    if (uDimA.z > 0.) { float b = textureLod(uDim, (vP.xy - uDimA.xy) * uDimA.zw, 0.).r; vE *= b;
#ifdef F_GLOW
        if (int(aM.x + .5) == F_GLOW) tint *= sqrt(b);
#endif
    } vN = n; vUV = aUV / 512.;
#if defined(THING) && defined(F_WOOD)
#ifdef RSHARE
    if (uThing > .5)
#endif
    if (int(aM.x + .5) == F_WOOD) vUV += 1.25 * fract(vec2(dot(iP.xy, vec2(1.37, .73)), dot(iP.xy, vec2(.59, 1.91))));      // every copy is cut from another place of the board: a hundred seats had one and the same figure
#endif
    vC = tint; vM = vec4(aM, floor(aC.a * 255. + .5), floor(aS1.w * 255. + .5)); gl_Position = seat(vP, 0.);
}
#endif
