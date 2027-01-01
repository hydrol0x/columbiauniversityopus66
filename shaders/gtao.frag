// SL slices of ST steps to either side; the light that comes back from what hides the sky; whether there are smaller copies of the depth to look into (thin.frag)
#if TIER < 1
const int SL = 1, ST = 4;
#define BACK false
#define DEPTHS(q, st, k) texelFetch(uDepth, min((q) * (st) + (st) / 2, ivec2(uRes.xy) - 1), 0).r
#define COPY(st, k) (ivec2(uRes.xy) / (st))
#else
const int SL = 2, ST = 6;
#define BACK (uBounce > 0.)
#define DEPTHS(q, st, k) texelFetch(uThin, q, k).r
#define COPY(st, k) textureSize(uThin, k)
#endif
#ifndef NEARBY
#define NEARBY 2.6
#endif
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uDepth, uThin, uG1, uPrev, uOpen, uGz; uniform vec4 uOpR, uGzR; uniform float uBounce; uniform sampler2D uFloor; uniform vec4 uFloorR;      // share of the open sky over the ground that the crowns leave (canopy.cpp)
#include "gi.glsl"
// horizon-based ambient occlusion integrating the visible cosine lobe per slice (GTAO). Every arc of sky that a nearby surface takes away is given back as
// the light that surface sent out in the last frame, so that brick tints the stone beside it and corners are neither black nor glowing. What an arc takes away is counted by the light that comes from there: pavement at
// the foot of a wall hides no sky, only the dimmer ground that the probes had put in its place. On the ground a baked map of the open sky (bakeOpen) adds what the screen cannot know: the shade under a bench, a table,
// a car. r: share of the probes' light that is left, gba: bounce
vec3 vp(vec2 uv, float d) { float z = linZ(d); vec2 n = uv * 2. - 1.; return vec3((n.x + uJit.x) * z / uProj[0][0], (n.y + uJit.y) * z / uProj[1][1], -z); }
// The baked map knows no trees, the probes do: compared with each other as they are, the ground under a tree would come out more open than the probes say, and brighter.
float leavesLeft(vec3 W) { vec2 q = (W.xy - uFloorR.xy) * uFloorR.zw; return uFloorR.z <= 0. || any(lessThan(q, vec2(0))) || any(greaterThan(q, vec2(1))) ? 1. : textureLod(uFloor, q, 0.).r; }
void main() {
    vec2 at = LOOK_SHADE < 1 && uIn0.w <= 0. ? vUV : (floor(vUV * uRes.xy + .25) + .5) * uRes.zw;      /* the middle of one pixel of the full picture: at half size vUV lies on the corner of four, which of them was read changed in stripes, and level ceilings shaded themselves */ float d0 = textureLod(uDepth, at, 0.).r; if (d0 >= 1.) { o = vec4(1, 0, 0, 0); return; } vec3 P = vp(at, d0); mat3 V3 = mat3(uView); vec3 wN = octDec(textureLod(uG1, at, 0.).xy), N = V3 * wN; P += N * (-P.z) * .0012; vec3 V = normalize(-P); float z = -P.z, R = z < 1.8 ? mix(.22, 1.7, smoothstep(.45, 1.8, z)) : 1.7; /* near the eye the reach is short: the depth has no back side, and an arm a hand above a white plate took half the sky from it */ float rpx = min(R * uProj[1][1] * .5 / -P.z, .22); if (rpx * uRes.y < 2.) { o = vec4(1, 0, 0, 0); return; } float skipped = uFall.z > 0. && (wN.z > .7 || abs(textureLod(uG1, at, 0.).z - .9) < .002) ? .16 * uFall.z : 0.;      // lying snow: joints and seams are filled with it, and prints bring a shade of their own
    bool level = uIn0.w > 0. && wN.z > .97;      // a floor in a room: as on snow, what lies in its plane hides nothing from it. The coarse copies said it did, and every floor was darker in the lowest quarter of the picture, from one hard line on
    GI gi = giNear(worldPos(vUV, d0), wN); const vec3 LM = vec3(.2126, .7152, .0722);
    float Ls = dot(skyMean(gi, wN), LM), Lb = dot(gi.b0, LM), E = Ls * sat(gi.a0 + .667 * dot(gi.a1, wN)) + Lb * max(.12, 1. + .667 * dot(gi.d, wN)), lost = 0., close = 0.; if (uSkyP[4].w > 0.) { float open = sat(gi.a0 + .667 * dot(gi.a1, wN)), b = dot(skyBroad(gi, wN), LM); E += b - Ls * open; Ls = b / max(open, .05); } vec3 sA = V3 * gi.a1, bA = V3 * gi.d, up3 = V3 * vec3(0, 0, 1);      // sky and bounce, seen in view space
    // Near the eye only the finest copies: a point of a coarse one lies beside the line that is searched, on a level table seen at a slant nearer to the eye than the line is, and the table hid the sky from itself in grey blotches
    float most = z < 1.8 ? min(floor(4. * smoothstep(1.2, 1.8, z)), 3.) : 3.;
    float r0 = ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)), r1 = fract(r0 * 7.13 + hash12(gl_FragCoord.xy) + FRAME * .618); vec3 bnc = vec3(0);
    for (int s = 0; s < SL; s++) {
        float ph = (float(s) + r0) * PI / float(SL); vec2 dir = vec2(cos(ph), sin(ph)); vec3 dv = vec3(dir, 0.); vec3 od = dv - dot(dv, V) * V; vec3 ax = cross(dv, V); vec3 pn = N - ax * dot(N, ax) / max(dot(ax, ax), 1e-5); float pl = length(pn); float sg = sign(dot(od, pn)); vec3 T = od / max(length(od), 1e-4); float cn = sat(dot(pn, V) / max(pl, 1e-5)); float n = sg * acos(cn), sn = sin(n);
        for (int e = 0; e < 2; e++) {
            float ch = -1.; float sd = e == 0 ? -1. : 1.; float lo = n + clamp(sd * PI - n, -PI * .5, PI * .5), hp = lo, al = cn + 2. * lo * sn - cos(2. * lo - n);
            for (int i = 0; i < ST; i++) {
                float t = (float(i) + r1) / float(ST); t = t * t; float far = max(t * rpx, 1.3 * uRes.w * float(i + 1)); vec2 uv = vUV + sd * dir * vec2(uRes.y * uRes.z, 1.) * far; if (any(lessThan(uv, vec2(0))) || any(greaterThan(uv, vec2(1)))) break;
                int k = int(clamp(log2(far * uRes.y) - 3.5, 0., most)), st = 2 << k; ivec2 q = min(ivec2(uv * uRes.xy) / st, COPY(st, k) - 1); uv = (vec2(q * st + st / 2) + .5) * uRes.zw;      // the farther away, the smaller the copy: neighbours read near each other, which is what a graphics card likes
                vec3 Q = vp(uv, DEPTHS(q, st, k)), S = Q - P; float l = length(S); if (l < skipped || (skipped > 0. && (dot(S, N) < 0. || dot(S, up3) < .04 * l)) || (level && dot(S, N) < .03 * l)) continue; /* what lies in the plane of the snow hides nothing of its sky; read beside the line of the slice, for the copies are coarse, it did, and a dark band went along four metres before the eye */ float w = sat(1.4 - 1.4 * l / R); float c = mix(-1., dot(S / l, V), w); if (c <= ch) continue; ch = c;
                float h = n + clamp(sd * acos(clamp(ch, -1., 1.)) - n, -PI * .5, PI * .5), a = cn + 2. * h * sn - cos(2. * h - n);
                if (BACK && al > a) { float face = smoothstep(-.05, .15, dot(V3 * octDec(textureLod(uG1, uv, 0.).xy), -S / l)); if (face > 0.) { vec4 pv = uPrevVP * vec4(uCam.xyz + Q * V3, 1.); vec2 pu = pv.xy / pv.w * .5 + .5; if (all(greaterThan(pu, vec2(0))) && all(lessThan(pu, vec2(1)))) bnc += pl * .25 * (al - a) * face * min(textureLod(uPrev, pu, 1.).rgb, vec3(12. * max(1., uIn0.w))); } }
                float th = .5 * (hp + h); vec3 w3 = V * cos(th) + T * sin(th); lost += pl * .25 * max(al - a, 0.) * (Ls * sat(gi.a0 + dot(sA, w3)) * smoothstep(-.25, .15, dot(up3, w3)) /* no sky from below */ + Lb * max(0., 1. + dot(bA, w3)));
                close += pl * .25 * max(al - a, 0.) * smoothstep(.55, .10, l);      // what stands within a hand's or a forearm's breadth
                al = a; hp = h;
            }
        }
    }
    float left = 1. - lost / float(SL) / max(E, 1e-5); vec3 fill = vec3(0);
    // In a room the light was traced past walls and large things, but a cup, the foot of a chair, a lamp on its table are not in it: what is close takes away more
    if (uIn0.w > 0.) { vec3 W = worldPos(vUV, d0); if (all(greaterThan(W, uIn0.xyz)) && all(lessThan(W, uIn1.xyz))) left *= 1. - min(.85, NEARBY * smoothstep(.2, .7, wN.z) /* what stands on something; two walls that meet are in the bake already, and got a black band that grew as one came nearer */ * max(0., close / float(SL) - .14)) /* mouldings keep to the shade they have: their little came out in beads */; }
    if (uOpR.z > 0. && wN.z > .8) {
        vec3 W = worldPos(vUV, d0); bool in_ = uIn0.w > 0. && all(greaterThan(W, uIn0.xyz)) && all(lessThan(W, uIn1.xyz));      /* the floor of a room on the level of the ground has no sky to lose */ vec2 u = (W.xy - uOpR.xy) * uOpR.zw; vec2 e = min(u, 1. - u); float on = in_ ? 0. : smoothstep(0., .02, min(e.x, e.y)) * smoothstep(.8, .92, wN.z) * smoothstep(.17, .08, max(abs(W.z - textureLod(uGz, (W.xy - uGzR.xy) * uGzR.zw, 0.).r) - uFall.w * 1.4, 0.)) /* on top of deep snow too */;
        if (on > 0.) {
            float px = -P.z * 2. / (uProj[1][1] * uRes.y), op = textureLod(uOpen, u, log2(max(px / .1625, 1.))).r * 2.008 * leavesLeft(W), had = sat(gi.a0 + .667 * dot(gi.a1, wN)), k = min(op / max(had, .02), 1.25), up = max(.12, 1. + .667 * dot(gi.d, wN));      // open sky here, and what the probes said
            float lm = (Ls * had * k + Lb * up * mix(1., min(k, 1.), .75)) / max(E, 1e-5), l2 = min(left, lm); fill = gi.b0 * up * max(0., min(left, 1.) - l2) * .25; left = mix(left, k > 1. ? left * lm : l2, on); fill *= on;
        }
    }
    o = vec4(clamp(left, .03, 1.2), bnc / float(SL) * uBounce + fill);
}
