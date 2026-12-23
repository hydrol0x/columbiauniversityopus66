layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aC; layout(location = 4) in vec4 aE;
// KIND: 0 kit part, 1 tree, 2 foliage cards, 3 vehicle; one program for each, so that none carries the others' code or values
#ifdef INST
layout(location = 5) in vec4 iP; layout(location = 6) in vec4 iS; layout(location = 7) in vec4 iC; layout(location = 8) in vec4 iE;
#endif
#ifdef SPRIG
layout(location = 9) in vec3 cP; layout(location = 10) in vec2 cUV; layout(location = 11) in vec4 cC; layout(location = 12) in vec4 cE;      // the card whose leaves these are, see src/sprigs.cpp
#endif
#if !defined(INST) && !defined(SHADOW)
layout(location = 5) in vec4 aEd; out vec4 vEd;            // metres to the sides of the face: +T, -T, +B, -B (src/edges.cpp): 1000 nothing there, above zero an outside edge, below zero something stands out there (src/weather.cpp)
vec4 edgeOf(vec4 a) { vec4 c = floor(a * 65535. + .5), in_ = step(32767.5, c); c -= in_ * 32768.; return mix(mix(.001 * exp2((c - 2.) / 2000.), vec4(0.), lessThan(c, vec4(1.5))) * (1. - 2. * in_) - in_ * 1e-5, vec4(1000.), lessThan(c, vec4(.5))); }
#endif
const int uKind = KIND == 3 ? 0 : KIND;
#if KIND == 3
uniform int uCar;             // kind of vehicle
#else
const int uCar = 0;
#endif
#if KIND == 2
#include "season.glsl"
#endif
#ifdef SHADOW
uniform mat4 uLVP;
#if KIND == 2
out vec2 vUV; flat out int vMat; out float vCa;
#endif
#else
out vec3 vP; out vec3 vN; out vec2 vUV; out vec4 vC; flat out int vMat; out vec4 vE;      // every value given on costs memory for each corner of each triangle on a tile-based chip: static geometry has no use for the second set, foliage only for half of it
#ifdef INST
out vec3 vL; flat out vec4 vI; flat out vec4 vIC;
#if KIND != 2
flat out vec2 vYaw;
#endif
#if KIND == 3
out vec3 vLN;
#endif
#endif
#endif
void main() {
    int mat = int(aC.a * 255. + .5); vec3 p = aP, n = aN.xyz; vec2 uv = aUV; vec4 col = vec4(aC.rgb, 1.); vec3 L = aP; vec4 I = vec4(0); vec4 IC = vec4(1); vec3 ln = n; vec2 yw = vec2(1, 0); float keep = 1.; bool gone = false;
#ifdef SPRIG
    mat = int(cC.a * 255. + .5); p = cP; uv = cUV; col = vec4(cC.rgb, 1.);
#endif
#ifdef INST
    vec3 spray = vec3(0., 0., -9.); bool close = false; float cy = (aE.x * 255. - 128.) / 127., c = cos(iP.w), s = sin(iP.w); yw = vec2(c, s);
    if (uCar > 0) { p *= iS.z; L = p; p.z += dot(p.xy, iS.xy); n = normalize(vec3(n.xy - iS.xy * n.z, n.z)); int sw = int(iE.x * 255. + .5); if ((sw & 4) != 0 && uMisc2.x < .5 || (sw & 8) != 0 && uMisc2.x > .5) p = vec3(0); }      // stands on the slope of the street; some are on their way only in the evening, others only by day
    else if (uKind == 0) { p = vec3(p.x * iS.z + aUV.x * iS.x, p.y * iS.z, p.z * iS.z + aUV.y * iS.y + cy * iS.x); L = p; }
    else {
  #if KIND == 2
        if (uv.y > 8e6) { vec3 e = uCam.xyz - iP.xyz; turnSpray(p, uv, spray, vec3(e.x * c + e.y * s, e.y * c - e.x * s, e.z), iS.z, close, n); }
  #endif
        p *= vec3(vec2(1. + iS.x), 1. + iS.y) * iS.z; L = p;
        #if KIND == 2
        float wy = CE.y;
#else
        float wy = aE.y;
#endif
        if (uKind == 1 && aE.x > .998) { float k = floor(aE.y * 255. + .5) - 128.; wy = 0.; if (k != 0.) { vec3 q = iP.xyz + vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) - uCam.xyz; p -= n * k * (.045 / 127.) * iS.z * smoothstep(5., 8., length(q)); } }      // near trunks (src/trunk.h): the plates of the bark sink back into the trunk before the coarser mesh takes over, while the parallax of the sheet takes their place
        float wind = wy * (.018 + .05 * wy); vec3 w0 = iP.xyz + p * .35; p.xy += wind * vec2(sin(TIME * 1.3 + w0.x + iS.w * 40.) + .5 * sin(TIME * 2.9 + w0.y * 1.7), cos(TIME * 1.1 + w0.y + iS.w * 17.)) * min(1., p.z * .12); }
    p = vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z) + iP.xyz; n = vec3(n.x * c - n.y * s, n.x * s + n.y * c, n.z);
    I = vec4(iS.x, iS.y, iS.w, dot(floor(iE.xyz * 255. + .5), vec3(1., 256., 65536.))); IC = iC; if ((aE.y > .1 || mat == VERDI) && uKind == 0) col.rgb *= iC.rgb;
    if (uKind > 0) col.rgb *= iC.rgb;
  #if KIND == 2
    if (mat < 3 || mat == 10) { gone = !seasonCard(mat, uv, IC, L, keep);
    #ifdef SPRIG
        gone = gone || !close || mat > 2 || (aE.w > .75 && aE.x > keep); uv = aUV; mat = 39; } if (false) {
    #else
        gone = gone || (close && mat < 3);
    #endif
        if (spray.z > -8.) { spray = vec3(spray.x * c - spray.y * s, spray.x * s + spray.y * c, spray.z); n = normalize(spray * clamp(dot(spray, normalize(uCam.xyz - p)) * 4., -1., 1.) + n * .5); } }      // the leaves of the trees; a spray is lit by the way it hangs, not by the way it is shown
    else if (mat == 11 || mat == 14) {      // shrubs that drop their leaves; 14 is the dark body inside, which only a bush in full leaf has
        IC = vec4(0); if (iE.x > 0.) { int was = mat; vec2 at = uv; gone = !seasonCard(mat, uv, IC, L, keep); if (was == 14) { mat = 14; uv = at; gone = iE.y < .8; if (IC.w > 8. || IC.w < -1.) IC.w = 0.; } } }
  #endif
#endif
#ifdef SHADOW
  #ifdef INST
    if (uKind == 1) p += n * max(0., .012 - aE.w * aE.w * .6);
  #endif
  #if KIND == 2
    vUV = uv; vMat = mat; vCa = mat < 3 || mat == 10 || (mat > 26 && mat < 33) ? keep : aE.w;
  #endif
    gl_Position = uLVP * vec4(p, 1.);
#else
    float cov = 1.;
  #ifdef INST
    bool bulb = uKind == 1 && mat == LAMPGLOW && aE.x > .9; float glare = 0.;
    if (bulb) { float r = aE.w * .1 * iS.z, z = max(.1, dot(p - uCam.xyz, vec3(-uView[0][2], -uView[1][2], -uView[2][2]))), ps = z / (uProj[1][1] * PIXH * .5) * 1.05, px = ps * min(PIXH / uRes.y, 1.1), w = max(r, ps) / max(r, px); if (r < px) p += n * (px - r); glare = aE.z * min(1., r / ps) * w * w; }      // a bulb of the strings in the trees is never less than two pixels wide, and as bright as with every pixel drawn
    if (uKind == 1 && !bulb) {   // keep thin twigs at least about a pixel wide and fade their coverage instead of letting them alias
        float r = aE.w * aE.w * .6 * iS.z, z = max(.1, dot(p - uCam.xyz, vec3(-uView[0][2], -uView[1][2], -uView[2][2]))); float px = z / (uProj[1][1] * uRes.y * .5) * .62;
        if (r < px) { p += n * (px - r); cov = max(.12, r / px); }
    }
  #endif
  #ifndef INST
    vEd = edgeOf(aEd);
  #endif
    vP = p; vN = n; vUV = uv; vC = vec4(col.rgb, cov); vMat = mat; vE = aE; gl_Position = uVP * vec4(p, 1.);
  #ifdef INST
    if (bulb) vE.y = glare;
    vL = L; vI = I; vIC = IC;
  #ifdef SPRIG
    vI.rgb = pow(aC.rgb, vec3(2.2)); vE = vec4(aE.x, cE.y, cE.z, aE.w);
  #endif
  #if KIND == 2
    vC.a = keep;
  #else
    vYaw = yw;
  #endif
  #if KIND == 3
    vLN = ln;
  #endif
  #endif
#endif
#ifdef INST
    if (gone) gl_Position = vec4(2., 2., 2., 1.);      // a card without leaves: no surface
#endif
}
