// Ground cover: sets the shoots modelled in src/cover.cpp on their bed. A patch is half a metre square; what differs from patch to patch (height, lean, colour, gaps) is worked out
// here from the place of each shoot in the world.
layout(location = 0) in vec4 aR;      // root in the patch 0..1, rank (the last ones are left out first), a random number of the shoot
layout(location = 1) in vec4 aO;      // place on the shoot seen from its root (x .4 m), a random number of the leaf
layout(location = 2) in vec4 aN;      // normal; 1 for young leaves at the top, 0 for the old ones below
layout(location = 3) in vec4 aL;      // across the leaf, along it, kind (0 leaf, 1/3 stem, 2/3 a fallen leaf caught in the plants, 1 the closed sheet under far plants)
layout(location = 4) in vec3 iP;      // middle of the patch
layout(location = 5) in vec4 iZ;      // height of the ground at its four corners (x .5 m)
layout(location = 6) in vec4 iD;      // metres to the edge of the bed at the corners, -.5 to 2, negative outside
layout(location = 7) in vec4 iT;      // a random number of the patch, how much yellower than usual it is, how many fallen leaves lie in it
uniform vec4 uCov;                    // factor on distances, height of the plant, plant, level of detail
#include "litter.glsl"
out vec3 vN; out vec3 vW; out vec2 vL; out vec4 vM; flat out vec4 vR; flat out int vK;
float bil(vec4 v, vec2 q) { return mix(mix(v.x, v.y, q.x), mix(v.z, v.w, q.x), q.y); }
void main() {
    gl_Position = vec4(2., 2., 2., 1.); vN = vec3(0, 0, 1); vW = vec3(0); vL = vec2(0); vM = vec4(1); vR = vec4(0); vK = 0; const float S = .5; bool low = uCov.z > 2.5; float sd = iT.x * 255., H = uCov.y; bool sheet = aL.z > .9;
    vec2 h0 = hash22(vec2(sd, sd * 1.7 + 3.)), q = aR.xy; if (!sheet) { q = fract(q + h0); if (h0.x > .5) q = q.yx; } vec2 root = iP.xy + (q - .5) * S; float d = bil(iD, q) * 2.5 - .5; vec3 P0 = vec3(root, iP.z + .5 * bil(iZ, q)), V = uCam.xyz - P0; float de = length(V) * uCov.x; V = normalize(V);
    float n1 = vnoise(root * 1.15 + 13.), n2 = vnoise(root * 4.1 + 9.), n3 = vnoise(root * .31 + 4.), far = smoothstep(9., 34., de), tone = n3 * .55 + n1 * .30 + n2 * .15 + iT.y;
    float edge = smoothstep(-.03, .20, d), tall = H * mix(.82, 1.12, n1) * mix(.90, 1.08, n2) * mix(.74, 1., edge);
    if (abs(root.y + 122.7) < 2.4 && abs(abs(root.x) - 32.) < 11. && abs(uYear.x * 365. - 218.) < 100.) return;      // the two borders below Low Plaza are cleared to the bare earth for their summer planting (482)
    if (root.y > -212.4 && root.y < -207. && abs(abs(root.x) - 33.) < 11. && (root.y > -207.95 || abs(uYear.x * 365. - 218.) < 100.)) return;      // the granite kerbs of Butler's ramps stay bare, in summer the beds too have their own planting (224)
    if (sheet) {
        float up = mix(.30, .88, far) * smoothstep(.04, .24, d); vec2 e = vec2(.06, 0.); float b0 = vnoise(root * 9.), bx = vnoise((root + e.xy) * 9.), by = vnoise((root + e.yx) * 9.); vec3 P = P0 + vec3(0, 0, tall * up * mix(.82, 1.12, b0) - .02);
        vN = normalize(vec3((b0 - bx) * .8, (b0 - by) * .8, 1.)); vW = P; vK = 1; vM = vec4(mix(.74, 1., far), mix(.62, .95, far), tone, d); vR = vec4(.5, 1., 0., 0.); gl_Position = seat(P, 0.); return;
    }
    vec4 r = fract(vec4(aR.w, aR.w * 7.31, aR.w * 23.7, aR.w * 61.3) + iT.x * vec4(7.13, 11.7, 5.3, 3.9)); float f = min(1.3, 1.3 * pow(max(de, 11.) / 11., -1.30)), grow = clamp((f - aR.z) / .3, 0., 1.);
    float bare = smoothstep(.36, .62, vnoise(root * 1.35 + 77.)) * (low ? .5 : 1.), gap = smoothstep(.72, .88, vnoise(root * 2.3 + 41.) * .7 + n2 * .3 + (low ? .10 : 0.)) * (low ? .9 : .75) + (1. - smoothstep(.10, .15 + .27 * bare, d)) * .95 * bare;      // thin places, more of them along the kerb
    { float day = uYear.x * 365., lush = smoothstep(118., 140., day) * (1. - smoothstep(296., 322., day)); gap *= 1. - .85 * lush; tall *= 1. + .22 * lush; }      // in the warm half the carpet closes and stands higher (1422, 1534)
    bool walk = abs(root.y + 104.75) < 10.6 && abs(root.x) > 46. && uCov.z > 1.5 && uCov.z < 2.5; if (walk) { gap = max(gap, smoothstep(.50, .62, vnoise(root * 1.1 + 23.) * .7 + n2 * .3) * .97); gap = max(gap, .9 * smoothstep(.55, .28, d)); }      /* young periwinkle in loose mats, mulch between them and along the kerb (16 April 2026) */
    if (aL.z > .5) {                    // fallen leaves: a few on top, more on the soil where the plants leave the kerb free
        float down = 1. - aN.w, share = iT.z * mix(.30 * smoothstep(.45, .75, n1), .95 * smoothstep(.34, .08, d) + .5 * gap, down); if (uLitterR.w > 0.) share = max(share * .3, lying(root) * mix(.75, 1., down)); if (r.y > share || d < .05) return; float an = 6.28318 * r.z, c = cos(an), s = sin(an); vec3 o = aO.xyz * .4; o.xy = vec2(o.x * c - o.y * s, o.x * s + o.y * c); o.z *= mix(tall / H, 1., down); vec3 n = vec3(aN.x * c - aN.y * s, aN.x * s + aN.y * c, aN.z), P = P0 + o; if (dot(n, V) < 0.) n = -n;
        vN = n; vW = P; vL = vec2(aL.x * 2. - 1., aL.y); vM = vec4(mix(1., .7, down), mix(1., .6, down), tone, d); vR = vec4(fract(aO.w * 3.7 + r.x), aN.w, r.y, 1.); vK = 3; gl_Position = seat(P, 0.); return;
    }
    if (d < .085 + .05 * r.w || r.y < gap || grow <= 0.) return;
    float k = tall / H * mix(.84, 1.14, r.x) * mix(.4, 1., grow), an = 6.28318 * r.z, c = cos(an), s = sin(an), wide = pow(max(f, .05) / 1.3, -.22); vec3 o = aO.xyz * .4; o.xy = vec2(o.x * c - o.y * s, o.x * s + o.y * c) * wide; o *= k; vec3 n = vec3(aN.x * c - aN.y * s, aN.x * s + aN.y * c, aN.z);
    float la = 6.28318 * r.w, gust = vnoise(root * .4 - vec2(.9, .55) * WINDT) * step(1e-4, WINDT) * min(SWAY, 2.5); vec2 lean = vec2(cos(la), sin(la)) * .22 * r.y + vec2(.85, .52) * .05 * gust * gust * sin(WINDT * 3.7 + 6.28 * r.x); o.xy += lean * o.z; vec3 P = P0 + o;
    if (dot(n, V) < 0.) n = -n; vN = normalize(mix(n, vec3(0, 0, 1), mix(.10, .55, far))); vW = P; vL = vec2(aL.x * 2. - 1., aL.y); float hz = clamp(aO.z * .4 / H, 0., 1.);
    vM = vec4(mix(.78, 1., smoothstep(.05, .60, hz)), mix(.58, 1., smoothstep(.15, .75, hz)), tone, d); vR = vec4(fract(aO.w * 3.7 + r.x), aN.w, r.y, 1. - smoothstep(3., 9., de)); vK = aL.z > .2 ? 2 : 0; gl_Position = seat(P, 0.);
}
