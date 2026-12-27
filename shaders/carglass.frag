// Panes and lamp covers of cars, drawn twice over the lit picture as in glass.frag: first what they let through (multiplied), then what they mirror and the light their dust throws back (added)
in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE; in vec3 vL; flat in vec4 vI; flat in vec4 vIC; in vec3 vLN; flat in vec2 vYaw; in vec4 vNow, vWas; layout(location = 0) out vec4 o;
uniform int uPass, uCar; uniform sampler2D uCarN;
#include "gi.glsl"
#include "trace.glsl"
void main() {
    int part = int(vE.w * 255. + .5); vec3 D = vP - uCam.xyz; float dist = length(D); vec3 V = -D / dist, N = normalize(vN), p = vL;
    if (vUV.x > 0.) { vec2 q = texture(uCarN, vec2(vUV.x, (vUV.y + (uCar == 3 ? 1. : 0.)) * .5)).rg; vec3 n = vec3(1. - abs(q.x) - abs(q.y), q); if (n.x < 0.) n.yz = (1. - abs(n.zy)) * vec2(n.y < 0. ? -1. : 1., n.z < 0. ? -1. : 1.); n = normalize(n); n.x *= p.x < 0. ? -1. : 1.; n.xy -= vI.xy * n.z; n = normalize(vec3(n.x * vYaw.x - n.y * vYaw.y, n.x * vYaw.y + n.y * vYaw.x, n.z)); if (dot(n, N) > .8) N = n; }      // the outer faces: as fine as the body round them
    if (dot(N, V) < 0.) N = -N; float nv = sat(dot(N, V)), seed = vI.z;
    bool win = part == 30; vec3 tint = win ? vec3(.64, .70, .685) : part == 32 ? vec3(.60, .012, .010) : part == 33 ? vec3(.88, .92, .95) : vec3(.94, .95, .955); float F = .042 + .958 * pow(1. - nv, 5.), c = 0.;
    if (part != 33) {      // a breath of dust, thinner where the wipers go
        float w = vnoise(p.xy * 3.1 + p.z * 2. + seed * 31.) * .6 + vnoise(vec2(p.x * 29. + p.y * 23., p.z * 27.) + seed * 7.) * .4, old = mix(.35, 1.2, hash11(seed * 41.7)); c = (.0015 + .006 * smoothstep(.35, .75, w)) * old;
        if (win && p.y < -.1 && vLN.z > .3) { vec3 w0 = uCar == 3 ? vec3(.49, -.02, .96) : vec3(.52, -.03, 1.02); vec2 a = vec2(p.x - w0.x, (p.y + w0.z) * 1.13), b = vec2(p.x - w0.y, a.y); float px = dist * 1.4 / PIXH + .004, ra = length(a), rb = length(b), sw = max(smoothstep(.62 + px, .62 - px, ra) * smoothstep(.19, .21, ra), smoothstep(.56 + px, .56 - px, rb) * smoothstep(.17, .19, rb)); c = mix(c * (.6 + 1.6 * smoothstep(.25, .8, w)) + .004 * old, c * .35, sw); }
        c = min(.3, c / max(nv, .25)); }
    F *= 1. - c; if (uPass == 0) o = vec4(tint * (1. - F) * (1. - c), 1.);
    else {
        vec3 R = reflect(-V, N); bool hit = false; float far = 1e4; vec3 sky, col; if (part == 33) col = skyE(R) / PI; else { col = mirrorTrace(vP, N, R, dist, hit, sky, far); if (hit && R.z < 0.) col *= mix(.22, 1., smoothstep(.2, 3.4, far)); }
        col = lampsIn(col, vP, R, hit ? far : 1e4, dist); vec3 E = giE(giFetch(vP + N * .5), N); float nl = dot(N, uSunDir.xyz); if (nl > 0. && uSunCol.w > 0. && sunny(vP + N * .1, N)) E += uSunCol.rgb * nl / PI;
        vec3 beam = vec3(0.); if (part == 33 && (int(vI.w + .5) & 1) != 0) { float a = sat((-V.x * vYaw.y + V.y * vYaw.x) * sign(p.y)); a *= a * a; beam = vec3(1., .95, .87) * (dot(uFogCol.rgb, vec3(.33)) * 3. + LAMPS * (uHour.w > .5 ? 110. + 3800. * a * a : 80.)) * (.25 + .75 * nv * nv); }      // the lens of a lit head lamp: as in car.glsl it dazzles whoever stands before the car
        o = vec4(min(col * F + vec3(.55, .54, .51) * c * E + beam, vec3(4000.)), 1.);
    }
    float h0 = uCam.z - uFog.z, dh = D.z * uFog.y, T = exp(-uFog.x * dist * exp(-max(h0, -20.) * uFog.y) * (abs(dh) > 1e-3 ? (1. - exp(-dh)) / dh : 1.)); o.rgb = uPass == 0 ? mix(vec3(1), o.rgb, T) : o.rgb * T;
}
