in vec3 vP; in vec3 vN; in vec2 vUV; in vec4 vC; flat in int vMat; in vec4 vE; in vec3 vL; flat in vec4 vI; flat in vec4 vIC; in vec3 vLN; flat in vec2 vYaw;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
uniform sampler2DArray uAlb, uNrm, uLeaf; uniform sampler2D uMat, uGz; uniform vec4 uGzR; uniform int uKind;
#include "facade.glsl"
#include "metal.glsl"
#ifdef INST
uniform int uCar;
#include "car.glsl"
#define ONCAR (uCar > 0)
#else
#define ONCAR false
#endif
#include "lawn.glsl"
// Fine twigs cover only part of a pixel. They are kept or dropped strand by strand (h, the same along a strand), so a far crown is drawn as fewer whole lines
// instead of dots; a share k of the pixel noise softens them, more with distance.
float strand(float h, float k) { float t = h + k * (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) - .5); t = abs(t); return 1. - abs(1. - t); }
// Paving laid paver by paver (tools/cook_ground.py): which paver holds the point p (metres on the pattern), two random numbers of its own in r, and the
// step to one of its twins elsewhere in the tile, which is shown instead so that the pattern never repeats.
vec2 twin(vec2 p, bool hexa, out vec2 r) {
    if (hexa) {
        const float A = .2035, C = .1780625; float k0 = floor(p.x / C - .5), best = 9.; vec2 id = vec2(0);
        for (int n = 0; n < 2; n++) { float k = k0 + float(n), o = .25 + .5 * mod(k, 2.), q = floor(p.y / A - o + .5); vec2 d = abs(p - vec2((k + .5) * C, (q + o) * A)); float m = max(d.y, d.x * .866 + d.y * .5); if (m < best) { best = m; id = vec2(k, q); } }
        r = hash22(id + 1031.); return floor(hash22(id + 1007.) * vec2(4., 7.)) * vec2(2. * C, A);
    }
    const float W = .0625, L = .2125; float a = (p.x + p.y) * .70710678, b = (p.y - p.x) * .70710678, j0 = floor((a + b) / (2. * L)); vec2 id = vec2(0);
    for (int n = 0; n < 2; n++) { float j = j0 - float(n), i = -floor((b - j * L) / W), q = a - i * W - j * L; if (q >= 0. && q < L) id = vec2(i, j); i = floor((a - j * L - L) / W); q = b + i * W - j * L; if (q >= 0. && q < L) id = vec2(i, j + 5000.); }
    r = hash22(id + 1031.); return floor(hash22(id + 1007.) * vec2(17., 5.)) * vec2(W, L) * 1.41421356;
}
// round marks (gum, drips, oil): at most one in each cell; r0..r1 radius, px: size of a pixel on the ground
float spots(vec2 p, float cell, float r0, float r1, float dens, float px) {
    vec2 c = floor(p / cell), f = p - c * cell, h = hash22(c + 211.), g = hash22(c * 1.7 + 505.3); if (g.x > dens) return 0.; float r = mix(r0, r1, g.y * g.y), e = max(r * .15, px); vec2 d = f - mix(vec2(r * 1.4), vec2(cell - r * 1.4), h);
    return (1. - smoothstep(r - e, r + e, length(d) + r * .5 * (vnoise(p * (1.6 / r)) - .5))) * min(1., r * r * 3. / (e * e));
}
#include "stone.glsl"
// wear and dirt of the flat ground, kept faint: multiplies the albedo, a.w scales the roughness
vec4 wear(int mat, vec2 p, float px) {
    vec4 a = vec4(1); float n = vnoise(p * .31 + 3.) * .6 + vnoise(p * 1.13) * .4;
    if (mat == WALKM) {                                      // cast flags of five feet, tooled joints, some renewed; dirt gathers at the joints, gum everywhere
        vec2 q = p / 1.524, id = floor(q), d = min(fract(q), 1. - fract(q)) * 1.524, h = hash22(id + 303.); vec2 cov = clamp((.005 - d) / px + .5, 0., 1.) * min(.010 / px, 1.); float j = max(cov.x, cov.y);
        a.rgb *= (.955 + .11 * h.x) * (h.y > .92 ? 1.10 : 1.) * (1. - .55 * j) * (1. - .10 * exp(-min(d.x, d.y) * 20.)); a.rgb *= 1. - .30 * spots(p, .42, .008, .019, .62, px) - .22 * spots(p + 7.7, .71, .010, .026, .5, px); a.rgb *= mix(vec3(1.05), vec3(.90, .89, .87), smoothstep(.35, .75, n));
    } else if (mat == ASPH) {                                // wheel tracks polished along the traffic, utility cuts filled later, sealed cracks, oil between the tracks
        bool ns = (p.x > -162. && p.x < -122.) || (p.x > 119. && p.x < 148.) || (p.x > -246. && p.x < -227.); vec2 q = ns ? p.yx : p; float tr = .5 + .5 * cos(q.y * 3.93 + .8 * vnoise(vec2(q.x * .03, 7.))); tr *= .4 + .6 * vnoise(vec2(q.x * .05, q.y * .6)); a.rgb *= 1.03 - .10 * tr; a.w = 1. - .20 * tr;
        vec2 cs = vec2(13., 3.4), c = floor(q / cs), h = hash22(c + 401.), g = hash22(c + 433.); if (h.x < .17) { vec2 hs = cs * mix(vec2(.10, .16), vec2(.40, .42), g), d = abs(q - (c + .5) * cs) - hs; float e = max(d.x, d.y), w = .5 * vnoise(q * 3.) * .06; e += w; a.rgb *= mix(1., h.y < .6 ? .80 : 1.13, 1. - smoothstep(-px, px, e)); a.rgb *= 1. - .35 * (1. - smoothstep(.018, .018 + px, abs(e))) * min(1., .036 / px); }
        float ck = abs(vnoise(q * vec2(.21, .45) + 1.6 * vnoise(q * .9)) - .5); a.rgb *= 1. - .30 * (1. - smoothstep(.0, 1., ck / (.004 + px * .35))) * step(.56, vnoise(q * .07 + 9.)) * min(1., .012 / px); a.rgb *= 1. - .22 * spots(q, 1.9, .05, .24, .30, px); a.rgb *= .94 + .12 * n;
    } else if (mat == HERRING || mat == HEXP) { a.rgb *= 1. - .20 * spots(p, .8, .009, .018, .35, px) - .14 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.06), vec3(.92, .925, .93), smoothstep(.30, .74, n)); }
    return a;
}
// The surface of a lawn. Near by it is the lower storey between the blades (grass.vert): thatch and soil in their shade. Where the blades thin out it takes over their colour, shade and gloss.
vec3 lawnSurface(vec4 c, float hgt, float dist, vec3 V, vec3 gN, vec3 tint, inout vec3 N, inout float rough, inout float ao, inout float sunVis) {
    vec2 p = vP.xy, ew = lawnEdge(p); Turf T = turf(p, ew); float de = dist * uGrass.x, w = uGrass.y * smoothstep(uGrass.z * .92, uGrass.z * .30, de) * (1. - T.bare), L = clamp(c.g / .098, .2, 2.4), old = c.r / max(c.g, 1e-3) - .80, look = sat(dot(V, gN));      // the scan gives each blade's brightness, and by its redness whether it is dead
    float px = dist / (uProj[1][1] * uRes.y * .5) / max(look, .06), g1 = 1. - smoothstep(.05, .30, px), g2 = 1. - smoothstep(.2, 1.2, px); float t1 = (vnoise(p * 7.3) - .5) * g1, t2 = (vnoise(p * vec2(1.9, 2.3) + 40.) - .5) * g2;
    vec3 near = mix(T.live * .80, STRAW * .62, sat(T.dry * .9 + .10 + old * 1.3)) * pow(L, .85) * 1.08;
    vec3 far = mix(T.live * 1.02, STRAW * .84, sat(T.dry * (.86 + .14 * look) + .25 * old * g1)) * pow(L, .45) * (1. + .34 * t1 + .30 * t2);
    float deep = w * (1. - smoothstep(1.5, 9., de)); vec3 a = mix(far * (1. - .10 * w), near, deep); a = mix(a, SOIL * (.55 + .5 * L) * (1. + .3 * t1), T.bare * .85); a = mix(a, SOIL * .8, .7 * smoothstep(.045, .0, ew.x));
    N = normalize(mix(N, gN, .55 * (1. - w))); rough = mix(.80, .92, w); ao *= mix(.72, .80 + .15 * T.dry, deep); sunVis *= mix(.88, .60 + .25 * T.dry, deep); return a * mix(vec3(dot(tint, vec3(.3, .6, .1))), tint, .6);
}
// burlap: slack folds that run round the roll, small creases between them (height in metres)
float crinkle(vec2 q) {      // relief of the hedge film in metres; q: along it, up from its foot (top about .72), a stake every 2.2 m
    float k = floor(q.x / 2.2 + .5), dx = q.x - k * 2.2, dy = .75 - q.y, r = length(vec2(dx, dy)), a = atan(dx, dy + .04); float h = .016 * exp(-1.5 * r) * pow(1. - abs(2. * vnoise(vec2(a * 4.6 + k * 7.3, r * .8 + k)) - 1.), 3.) * smoothstep(.02, .15, r);
    vec2 w = q + .14 * vec2(vnoise(q * 1.7), vnoise(q * 1.7 + 9.)); h += .015 * pow(1. - abs(2. * vnoise(vec2(w.x * .9, (w.y + .10 * cos(dx * 2.856)) * 6.5) + 3.) - 1.), 3.);
    vec2 c = w * vec2(4.5, 9.); return h + .0038 * pow(1. - abs(2. * vnoise(c) - 1.), 2.) + .0009 * pow(1. - abs(2. * vnoise(c * 3.1 + 4.) - 1.), 2.);
}
float folds(vec2 q) { q += .10 * vec2(vnoise(q * 3.1), vnoise(q * 3.1 + 7.)); return .016 * pow(1. - abs(2. * vnoise(q * vec2(5.5, 1.5)) - 1.), 4.) + .006 * pow(1. - abs(2. * vnoise(q * vec2(13., 4.) + 5.) - 1.), 3.) + .003 * vnoise(q * 31.); }
#include "bark.glsl"
void main() {
    vec3 N = normalize(vN), V = normalize(uCam.xyz - vP); float dist = length(uCam.xyz - vP); vec3 gN = N; int mat = vMat; vec3 emit = vec3(0); float ao = vE.z, cls = 0.; vec3 alb; float rough, metal = 0., sunVis = 1.;
    vec3 tint = vC.rgb * vC.rgb * (vC.rgb * .3 + .7);      // approx sRGB to linear
    if (uKind == 1 && vC.a < 1.) { if (strand(hash12(vec2(floor(vE.x * 255. + .5) * 1.31 + 3., vI.z * 97.)), .4) > vC.a) discard; }
    if (uKind == 2) {                                       // leaf cards
        float layer = float(mat); vec4 t = texture(uLeaf, vec3(vUV, layer)); float a = t.a; vec2 ts = vUV * 1024.; float lod = max(0., .5 * log2(max(dot(dFdx(ts), dFdx(ts)), dot(dFdy(ts), dFdy(ts))))); a *= 1. + lod * .22;
        if (mat == 8 || mat == 9) {                         // fine bare twigs: the picture's alpha is how much of the pixel they cover, so far crowns stay an even haze
            float id = floor(vE.x * 255. + .5) + vI.z * 71., du = length(vec2(dFdx(vUV.x), dFdy(vUV.x))), dv = length(vec2(dFdx(vUV.y), dFdy(vUV.y))); vec2 w = lod < 4.3 ? vec2(.125, .2) : vec2(exp2(floor(log2(max(du, .004)) + .4)), max(.36, 15. * dv));      // near: twig by twig of the picture; far, where the picture blurs: streaks a pixel wide
            float c = floor((vUV.x + .06 * sin(vUV.y * 6. + id)) / w.x); if (t.a * vE.w <= strand(hash12(vec2(c + id * 3.7, floor(vUV.y / w.y + hash11(c + id) * 5.))), mix(.4, 1., smoothstep(4.8, 6.6, lod)))) discard;
            o0 = vec4(sqrt(sat3(pow(t.rgb, vec3(2.2)) * tint * 1.9)), ao); o1 = vec4(octEnc(N), .8, 0); o2 = vec4(0, 0, 0, 1); return;
        }
        if (a < mix(.32, .62, ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)))) discard;
        float gloss = .62; if (mat > 13) {                    // twigs modelled leaf by leaf (tools/cook_twigs.py): each leaf turns its own way and shines as it should; far off the sheen of many leaves runs together
            vec3 q = texture(uLeaf, vec3(vUV, layer + 4.)).xyz, dx = dFdx(vP), dy = dFdy(vP), Ng = normalize(cross(dx, dy)); vec2 du = dFdx(vUV), dv = dFdy(vUV); float f = dot(Ng, V) < 0. ? -1. : 1.; Ng *= f;
            vec3 p2 = cross(dy, Ng), p1 = cross(Ng, dx), tx = (p2 * du.x + p1 * dv.x) * f, ty = (p2 * du.y + p1 * dv.y) * -f; float k = inversesqrt(max(max(dot(tx, tx), dot(ty, ty)), 1e-20)); q.xy = (q.xy * 2. - 1.) * (dot(cross(tx, ty), Ng) < 0. ? -1. : 1.); float z = sqrt(max(.04, 1. - dot(q.xy, q.xy))); N = normalize((tx * q.x + ty * q.y) * k * 1.1 + normalize(mix(N, Ng, .35)) * z); gloss = mix(q.z, max(q.z, .55), smoothstep(1.5, 4.5, lod));
        }
        if (mat > 9) { float nv = dot(N, V); if (nv < .15) N = normalize(N + V * (.15 - nv)); } alb = pow(t.rgb, vec3(2.2)) * tint * 1.5; if (mat == 14 || mat == 15) alb *= mix(vec3(1.), vec3(.74, 1.10, .66), SEASON);      // the frost browns the evergreens, by June they are green
        alb *= mat == 7 || mat > 9 ? 1. : .75 + .5 * hash11(floor(vI.z * 91.) + floor(vL.z * 2.)); o0 = vec4(sqrt(sat3(alb)), ao); o1 = vec4(octEnc(N), gloss, 2. / 3.); o2 = vec4(0, 0, 0, 1); return;
    }
    vec4 m0 = texelFetch(uMat, ivec2(0, mat), 0), m1 = texelFetch(uMat, ivec2(1, mat), 0), m2 = texelFetch(uMat, ivec2(2, mat), 0); int flags = int(m2.x + .5);
    vec3 T, B; vec2 uv = vUV;
#ifdef INST
    if (uKind == 0) { vec3 a = abs(vLN); if (a.z > .72) uv = vL.xy; else { vec2 q = normalize(vLN.xy + vec2(0., 1e-6)); uv = vec2(dot(vL.xy, vec2(-q.y, q.x)) + atan(q.x, -q.y) * floor(dot(vL.xy, q) * 5. + .5) * .2, vL.z); } uv += hash22(floor(vP.xy * .02) + floor(vI.z * 37.)) * 3.; }
#endif
#ifdef INST
    if (uKind == 1 && mat >= BARKP && mat <= BARKS) uv += hash22(vec2(floor(vE.x * 255. + .5), floor(vI.z * 997.)));      // every limb takes its bark from another place of the sheet
#endif
    bool step1 = mat == STEPM || mat == STEPPINK; if (uKind == 1 || step1) { vec3 dpx = dFdx(vP), dpy = dFdy(vP); vec2 du = dFdx(uv), dv = dFdy(uv); vec3 p2 = cross(dpy, N), p1 = cross(N, dpx); T = p2 * du.x + p1 * dv.x; B = p2 * du.y + p1 * dv.y; float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); T *= s; B *= s; }
    else if (abs(N.z) > .72) { T = normalize(vec3(1, 0, 0) - N * N.x); B = cross(N, T); if (N.z < 0.) B = -B; }
    else { T = normalize(vec3(-N.y, N.x, 0)); B = cross(N, T); }
#ifndef INST
    if (slopeFrame(mat, N, T, B)) uv = vec2(dot(vP.xy, T.xy), dot(vP, B));
#endif
    if (mat == GLASS || mat == CURTAIN || mat == LITROOM) { shadeGlass(mat, N, V, dist, alb, rough, emit, ao); cls = 1.;
#ifdef INST
        vec2 tl = hash22(vec2(floor(vI.z * 4093.), step(vL.z, 0.) + 2. * step(vL.x, 0.) * step(1.1, vI.x))) - .5; if (dist < 40.) tl += (vec2(vnoise(vec2(vL.x, vL.z) * 2.3 + vI.z * 40.), vnoise(vec2(vL.x, vL.z) * 2.3 + 60.)) - .5) * .5 * (1. - dist / 40.); N = normalize(N + (T * tl.x + B * tl.y) * .022);      // no two sashes hang quite in line, and old panes are not quite flat
#endif
    }
    else if (mat == CITYWALL) { shadeCityWall(N, V, T, B, uv, dist, tint, alb, rough, emit, ao, cls); }
    else if (mat == PLASTIC) {                              // black film drawn round the hedges: taut folds from stake to stake, a crumpled skin, two printed red lines
        float e = .004 + dist * .0011, f0 = crinkle(vUV), px = fwidth(vUV.y) + 1e-4; vec2 dh = vec2(crinkle(vUV + vec2(e, 0.)), crinkle(vUV + vec2(0., e))) - f0; N = normalize(gN - (T * dh.x + B * dh.y) / e); metal = 0.;
        float l = min(abs(vUV.y - .59 - .012 * vnoise(vUV * vec2(1.3, 0.))), abs(vUV.y - .16 - .02 * vnoise(vUV * vec2(1.1, 0.) + 4.))), k = clamp((.0022 - l) / px + .5, 0., 1.) * min(1., .0044 / px), dirt = smoothstep(.16, .0, vUV.y) * vnoise(vUV * vec2(3., 9.));
        alb = mix(m0.rgb * tint * (.75 + .5 * vnoise(vUV * vec2(1.7, 3.))), vec3(.13, .013, .042), .8 * k); alb = mix(alb, vec3(.05, .042, .035), .45 * dirt); rough = mix(.20, .40, vnoise(vUV * vec2(2.3, 4.1) + 7.)) + .25 * dirt;
    }
   else if (isMetal(mat) && !ONCAR) metalwork(mat, gN, T, B, dist, tint, m0.rgb, vec2(abs(m1.y), m1.z), N, ao, alb, rough, metal);
    else if ((flags & 16) != 0) { alb = m0.rgb * tint; rough = abs(m1.y); metal = m1.z;
        if (mat == GLOBE) { float glow = LAMPS * (vI.w > 8.5 && vI.w < 10.5 ? step(vI.w, 9.5) * step(.0135, LAMPS) : 1.);      // 9: switched on only when the light has gone, 10: burnt out
            emit = vec3(1., .74, .46) * glow * 2500. * (.75 + .25 * pow(sat(dot(N, V)), .5)); }
        else if (mat == LAMPGLOW) emit = vec3(1., .72, .42) * LAMPS * 330.;
        else if (mat == HEADLT) emit = vec3(1., .95, .85) * LAMPS * 40.; else if (mat == TAILLT) emit = vec3(1., .05, .03) * LAMPS * 14.;
        else if (mat == SIGNM) { emit = alb * (LAMPS * 60. + .002); }
        else if (mat == CARPAINT || mat == CARGLASS) { cls = 1.; if (mat == CARPAINT && !ONCAR) roadDust(gN, dist, alb, rough); } else if (mat == LEAFM) { cls = 2. / 3.; if (tint.g > tint.r * .6) { float h = dot(tint, vec3(4.)); alb = mix(alb, vec3(.150, .124, .046) * clamp(h, .5, 1.5), .86 * (1. - SEASON)); } }
        else if (mat == WATERM) { cls = 1.; vec2 q = vP.xy * .35 + TIME * .05, q2 = vP.xy * .061 - TIME * .02; float fd = 1. / (1. + dist * .004); vec2 g = vec2(vnoise(q) - vnoise(q + vec2(.1, 0)), vnoise(q) - vnoise(q + vec2(0, .1))) * fd + .6 * vec2(vnoise(q2) - vnoise(q2 + vec2(.1, 0)), vnoise(q2) - vnoise(q2 + vec2(0, .1))); N = normalize(vec3(g, .9)); rough = mix(.10, .34, 1. - fd); }
    }
    else {
        float inv = m1.x; vec2 st = uv * inv; float disp = m2.y * inv; vec2 gx = dFdx(st), gy = dFdy(st); float hgt = 1.; float pk = 0.; vec2 pr = vec2(.5);
        if (mat == HERRING || mat == HEXP || mat == PAVERM) { bool hexa = mat == HEXP; float PT = hexa ? 1.4245 : 1.5026; st += twin(st * PT, hexa, pr) / PT; pk = 1. - smoothstep(.25, 1., max(length(gx), length(gy)) * PT / (hexa ? .20 : .08)); }
        vec2 bo = vec2(0.); float tone = 0.; vec2 jd = vec2(1.); bool ashlar = false;
        vec2 slab = vec2(0.); vec3 slT = T; float row = floor(vE.x * 255. + .5); bool laid = false;
        if (m2.z > 0.) bo = brickPick(st, gx, gy, m2.zw, tone); else if (m0.w == 21.) bo = rubblePick(st);
#ifndef INST
        else if ((step1 || mat == GRANITEM || mat == PINKGRAN) && vE.w == 0. && vE.y > 0. && (step1 || vE.y < .999)) {      // steps, copings, kerbs: slabs end to end (stone.glsl, longStones() in world.cpp)
            laid = true; float u = uv.x; if (!step1) { float q = (vE.y * 255. - 1.) / 253. * 3.14159265 - .78539816; slT = abs(gN.z) > .72 ? vec3(cos(q), sin(q), 0.) : T.x + T.y < 0. ? -T : T; u = dot(vP.xy, slT.xy); row = 3.; } slab = slabAt(u, row, step1 ? 3.0 : 1.95); bo = hash22(vec2(slab.x, row) + 5.);
        }
        else if (vE.w > .02 && abs(gN.z) < .5) {            // ashlar: running-bond joints; each block is cut from its own place of the sheet
            ashlar = true; vec2 q = vec2(dot(vP.xy, T.xy), vP.z); float ch = vE.w * 2.55, y = q.y / ch - vE.y, row = floor(y), L = ch * mix(1.7, 2.5, hash11(row * 1.7 + 3.)), x = q.x / L + .5 * mod(row, 2.) + .13 * hash11(row * 3.1); vec2 id = vec2(floor(x), row); tone = hash12(id + 17.); bo = hash22(id + 5.); jd = vec2((fract(x) - .5) * L, (fract(y) - .5) * ch); jd = vec2((.5 * L - abs(jd.x)) * (jd.x < 0. ? -1. : 1.), (.5 * ch - abs(jd.y)) * (jd.y < 0. ? -1. : 1.));
        }
#endif
        st += bo;
        if (disp > 0. && dist < 45.) {                      // displacement: march the height field, refine by secant, then self-shadow toward the sun
            float fade = smoothstep(45., 22., dist) * smoothstep(.0, .25, dot(N, V)); vec3 vt = vec3(dot(V, T), dot(V, B), max(dot(V, N), .18)); float lod = .5 * log2(max(max(dot(gx, gx), dot(gy, gy)) * 4194304., 1.)); float jit = ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.));
            float n = mix(26., 9., vt.z) * mix(.5, 1., fade); vec2 step2 = -vt.xy / vt.z * disp * fade / n; float layer = 1. / n, z = 1. - layer * jit, hp = 1., zp = 1.; vec2 q = st + step2 * jit; float h = textureLod(uAlb, vec3(q, m0.w), lod).a;
            for (int i = 0; i < 28; i++) { if (h >= z || z <= 0.) break; hp = h; zp = z; q += step2; z -= layer; h = textureLod(uAlb, vec3(q, m0.w), lod).a; }
            float a0 = h - z, a1 = zp - hp; float w = clamp(a0 / max(a0 + a1, 1e-4), 0., 1.); st = q - step2 * w; hgt = mix(h, hp, w); ao *= mix(1., .45 + .55 * smoothstep(.05, .75, hgt), fade);
            if (uSunCol.w > 0.) { vec3 lt = vec3(dot(uSunDir.xyz, T), dot(uSunDir.xyz, B), dot(uSunDir.xyz, N)); if (lt.z > .03) { vec2 ls = lt.xy / max(lt.z, .12) * disp * fade; float occ = 0.; for (int i = 1; i <= 7; i++) { float t = (float(i) - jit * .8) / 7.; occ = max(occ, (textureLod(uAlb, vec3(st + ls * t * (1. - hgt), m0.w), lod).a - mix(hgt, 1., t)) * (1.2 - t)); } sunVis = 1. - sat(occ * 7.) * fade; } }
        }
        if (m2.z > 0.) { float fine = fract(m2.w * .01) * 100. * max(length(gx), length(gy)); fine = 1. + 5. * smoothstep(.45, 1.4, fine); gx *= fine; gy *= fine; }      // bricks smaller than a pixel: each takes its own place of the sheet, so only the average may show, or far walls sparkle
        vec4 c = textureGrad(uAlb, vec3(st, m0.w), gx, gy); vec4 nt = nrmG(vec3(st, m0.w), gx, gy); if (mat == PALEBR) { c.rgb = mix(c.rgb, textureLod(uAlb, vec3(st, m0.w), 9.).rgb, .5); tone *= .6; }
        if ((flags & 2) != 0) {                             // blend in a rotated, rescaled copy to break visible tiling
            mat2 rm = mat2(.62, .785, -.785, .62) * .83; vec2 s2 = rm * st + 3.7; float w = smoothstep(.35, .65, vnoise(vP.xy * .55) * .7 + vnoise(vP.xy * 2.3) * .3); c = mix(c, textureGrad(uAlb, vec3(s2, m0.w), rm * gx, rm * gy), w); nt = mix(nt, nrmG(vec3(s2, m0.w), rm * gx, rm * gy), w * .8);
        }
        alb = c.rgb * m0.rgb * tint; vec3 nn; nn.xy = (nt.xy * 2. - 1.) * m1.w; nn.z = sqrt(max(.05, 1. - dot(nn.xy, nn.xy))); N = normalize(T * nn.x + B * nn.y + N * nn.z);
        rough = m1.y < 0. ? sat(-m1.y * (.8 + .4 * nt.b)) : sat(nt.b * m1.y); metal = m1.z;
#ifdef INST
        if (uKind == 1 && mat >= BARKP && mat <= BARKS) bark(mat, st, m0, gx, gy, c, tint, T, B, gN, dist, alb, N, rough, ao);
#endif
        if (mat == IVY || mat == LEAFBED) { float t = vnoise(vP.xy * 6.3) * .55 + vnoise(vP.xy * 2.3 + 4.) * .45; t = smoothstep(.25, .75, t); alb *= mat == IVY ? mix(vec3(.80, .82, .88), vec3(1.16, 1.14, 1.10), t) : vec3(.84 + .32 * t) * mix(.90, 1.40, smoothstep(.34, .10, V.z)); }      // clumps of whorls stand taller and catch the light; seen flat, a leaf bed shows its upturned rims
        if (pk > 0.) { alb *= 1. + pk * (mat == HEXP ? .08 : .20) * (pr.x - .5); if (mat == HERRING) alb = mix(alb, alb * vec3(1.20, 1.0, .92), pk * step(pr.y, .55) * smoothstep(.60, .68, vnoise(vP.xy * .23 + 31.))); }      // each paver its own tone; brighter bricks where the walk was mended
        if ((flags & 8) != 0 && gN.z > .9) { vec2 dx1 = dFdx(vP.xy), dy1 = dFdy(vP.xy); vec4 wr = wear(mat, vP.xy, max(length(dx1), length(dy1)) * .7 + 1e-4); alb *= wr.rgb; rough *= wr.w; }
        if (laid && step1) { vec3 q = textureLod(uAlb, vec3(st, m0.w), 8.).rgb * m0.rgb * tint; float d = dot(alb, vec3(.3, .59, .11)) / dot(q, vec3(.3, .59, .11)); alb = mix(alb, q, .15 + .62 * smoothstep(.86, .45, d)); }      // feet and grime even out the grain, the black mica most of all
        if (laid && step1) stepStone(uv, slab, row, vE.y, vec2(length(vec2(dFdx(uv.x), dFdy(uv.x))), length(vec2(dFdx(uv.y), dFdy(uv.y)))) * .7 + 1e-4, T, alb, rough, N, ao, gN.z < .5);
        else if (laid) { float u = dot(vP.xy, slT.xy); alb *= mix(vec3(.90, .89, .87), vec3(1.08, 1.08, 1.09), hash12(vec2(slab.x, 77.))); slabJoint(slab.y, .008, length(vec2(dFdx(u), dFdy(u))) * .7 + 1e-4, .8, slT, alb, N); }
        if (mat >= DECKBRICK && mat <= TANPAVER && gN.z > .7) {  // unit pavers in running bond: block tone, joints and arrises
            vec2 q = mat == DECKBRICK ? vP.yx : vP.xy, bs = mat == DECKBRICK ? vec2(.203, .069) : mat == SETT ? vec2(.235, .135) : vec2(.305, .102); float jw = mat == SETT ? .013 : .005; float row = floor(q.y / bs.y), x = q.x / bs.x + .5 * mod(row, 2.) + (mat == SETT ? .16 * hash11(row * 3.1) : 0.); vec2 id = vec2(floor(x), row); float h1 = hash12(id + 5.), h2 = hash12(id * 1.7 + 31.);
            vec2 fr = vec2(fract(x), fract(q.y / bs.y)), d = min(fr, 1. - fr) * bs, fw = vec2(fwidth(q.x), fwidth(q.y)) + 1e-4; vec2 cov = clamp((jw * .5 - d) / fw + .5, 0., 1.) * min(jw / fw, 1.); float j = max(cov.x, cov.y); float seen = clamp(1.3 - max(fw.x / bs.x, fw.y / bs.y) * 2., 0., 1.);
            alb *= mix(1., .80 + .40 * h1, seen); if (mat == DECKBRICK) alb = mix(alb, alb * vec3(.72, .80, 1.02), step(.86, h2) * seen); if (mat == SETT) alb = mix(alb, alb * vec3(1.18, 1.1, .98), h2 * .6 * seen);
            alb = mix(alb, mat == SETT ? vec3(.115, .112, .105) : mat == DECKBRICK ? vec3(.035, .026, .025) : vec3(.05, .046, .042), j); rough = min(1., rough + .15 * j); vec2 rr = vec2(mat == SETT ? .030 : .008); vec2 nd = vec2(sign(fr.x - .5), sign(fr.y - .5)) * smoothstep(rr, vec2(0.), d) * clamp(rr / fw, 0., 1.); if (mat == DECKBRICK) nd = nd.yx; N = normalize(N + vec3(nd, 0.) * (mat == SETT ? .55 : .30)); vec2 tl = (vec2(h1, h2) - .5) * (mat == SETT ? .10 : .035) * seen; N = normalize(N + vec3(tl, 0.)); ao *= 1. - .35 * j;
        }
        if ((flags & 1) != 0) {                             // large-scale weathering
            bool wall = abs(gN.z) < .5, brick = m2.z > 0.; vec2 q = abs(gN.z) > .72 ? vP.xy : uv; float a = texture(uAlb, vec3(q * .043, 23.)).g + texture(uAlb, vec3(q * .0117 + .37, 23.)).g; alb *= clamp(1. + (a / .53 - 1.) * .45, .82, 1.15);
            if (brick) alb *= 1. + tone * .26;
            if (wall) {                                     // rain: long runs, stronger under the cornice; soot and splash at the foot
                float r1 = vnoise(vec2(q.x * 1.7, q.y * .06)), r2 = vnoise(vec2(q.x * 5.3, q.y * .13 + 7.)), r3 = vnoise(vec2(q.x * 15., q.y * .21 + 3.)), runs = r1 * .5 + r2 * .3 + r3 * .2, lay = vnoise(vec2(q.x * .11 + 9., q.y * .55)); bool clean = vE.w > 0. && vE.w < .02; if (clean) alb = mix(alb, vec3(.41, .337, .25) * m0.rgb * tint, .72); alb *= mix((.86 + .20 * runs) * (.95 + .10 * lay), 1., clean ? .7 : 0.);      // cleaned stone (Butler): mostly the mean of the scan
#ifndef INST
                float dl = vE.x * 255. / 127. * 8.; if (dl < 7.9) { float under = exp(-dl * 1.1), drip = smoothstep(.46, .80, r2 * .6 + r3 * .4 + .25 * exp(-dl * .5)) * exp(-dl * .42); alb *= 1. - (brick ? .30 : .36) * max(under * .7, drip); }
                vec2 gu = (vP.xy + gN.xy * .7 - uGzR.xy) * uGzR.zw; if (dist < 160. && all(greaterThan(gu, vec2(0.))) && all(lessThan(gu, vec2(1.)))) { float hz = vP.z - textureLod(uGz, gu, 0.).r, e = hz + (runs - .5) * .7 + (r3 - .5) * .15; float foot = smoothstep(1.0, .05, e) * step(-1.5, hz); alb *= mix(vec3(1.), brick ? vec3(.74, .76, .76) : vec3(.70, .70, .66), foot * .75) * (1. - .22 * smoothstep(.12, .0, hz) * step(-1.5, hz)); rough = min(1., rough + .06 * foot); }
#endif
            } else if (flags == 1 && abs(gN.z) > .5 && !brick) alb *= gN.z > 0. ? mix(vec3(.80, .80, .77), vec3(.62, .62, .57), sat(a * 1.9 - .5)) : vec3(.90, .89, .87);   // soot settles on ledges and keeps under them
            if (ashlar) { vec2 fw = vec2(fwidth(q.x), fwidth(q.y)) + 1e-4, d = abs(jd), jw = vec2(mat == GRANITEM || mat == PINKGRAN ? .005 : .0026), cov = clamp((jw - d) / fw + .5, 0., 1.) * min(jw * 2. / fw, 1.); float j = max(cov.x, cov.y); alb *= mix(vec3(.93, .92, .90), vec3(1.065, 1.07, 1.08), tone); alb *= 1. - .42 * j; if (jw.x > .003) alb *= .93 + .14 * hash11(tone * 91.); rough = min(1., rough + .1 * j); vec2 nd = sign(jd) * smoothstep(.009, .003, d) * step(fw, vec2(.010)); N = normalize(N + (T * nd.x + B * nd.y) * .35); }
        }
        if ((flags & 4) != 0) { cls = 2. / 3.; if (mat == LAWN) alb = lawnSurface(c, hgt, dist, V, gN, tint, N, rough, ao, sunVis); }
        if ((flags & 8) != 0 && gN.z > .7) {                // damp patches and puddles
            float pud = smoothstep(.52, .72, vnoise(vP.xy * .33) * .65 + vnoise(vP.xy * 1.4) * .25 + (1. - nt.b) * .1); float w = WET * mix(.55, 1., pud); alb *= mix(1., .55, w); rough = mix(rough, mix(.35, .05, pud), w); if (pud * WET > .5) N = normalize(mix(N, gN, .85));
        }
        if (mat == BURLAP) { float f0 = folds(uv), e = .006 + dist * .0012; vec2 dh = vec2(folds(uv + vec2(e, 0)), folds(uv + vec2(0, e))) - f0; N = normalize(gN - (T * dh.x + B * dh.y) / e); vec2 w = abs(fract(uv * 210.) - .5); alb *= (.80 + 22. * f0) * (1. - .35 * smoothstep(3., .8, dist) * smoothstep(.25, .5, max(w.x, w.y))) * (.9 + .2 * vnoise(uv * 1.7)); }
        if (mat == LEAFM) cls = 2. / 3.;
    }
#ifndef INST
    if (vE.z < .002 && mat != CITYWALL) { emit = alb * (vec3(1., .77, .43) * (vE.x * vE.x * (1. + 7. * step(.99, vE.w)) * (2.6 + LAMPS * 680.)) + INTERIOR * vE.y * vE.y * .9 * vec3(.95, 1., 1.05)); ao = 0.; }   // rooms behind clear glass carry their own light
#endif
    bool coat = false;
#ifdef INST
    if (uCar > 0) { coat = shadeCar(mat, uCar, V, dist, N, alb, rough, emit); if (mat == CARPAINT || coat) cls = coat ? 1. : 0.; }
#endif
    if (metal > .5) cls = 1. / 3.;
    // specular antialiasing from normal variance (Tokuyoshi and Kaplanyan)
    vec3 dx = dFdx(N), dy = dFdy(N); float var = .25 * (dot(dx, dx) + dot(dy, dy)); rough = sqrt(sqrt(sat(rough * rough * rough * rough + min(var, .18)))); 
    if (cls > .99) { if (coat) rough = rough < .25 ? .085 : rough; else if (rough < .1) rough = .05; }      // light.frag tells a pane (.05) from a clear coat (.085) by its roughness
#ifdef INST
    if (uCar > 0 && mat == CARGLASS && rough < .22) rough = .05;
#endif
    float cl = cls > .99 ? 1. : cls;
    o0 = vec4(sqrt(sat3(alb)), ao); o1 = vec4(octEnc(N), clamp(rough, .03, 1.), cl); o2 = vec4(emit, sunVis);
#ifdef MATID
    o0 = vec4(float(mat + 1) / 255., N * .5 + .5);      // measurement pass: material number and normal
#endif
}
