p='shaders/gbuffer.frag'; s=open(p).read()
a=s.index("// wear and dirt of the flat ground, kept faint"); b=s.index("// burlap: slack folds that run round the roll")
new='''// a line w metres wide, d metres from its middle; ln: distance and width counted in pixels, for lines that follow a noise
float line(float d, float w, float px) { return clamp((w * .5 - abs(d)) / px + .5, 0., 1.) * min(1., w / px); }
float iso(float n, float w, float px) { return clamp(w * .5 / px + .5 - abs(n - .5) / max(fwidth(n), 1e-5), 0., 1.) * min(1., w / px); }
// cast covers set in the ground: at most one in each cell, r metres in radius. x darkening of the iron, y ring of newer paving round it
vec2 cover(vec2 p, float cell, float r, float dens, float px) {
    vec2 c = floor(p / cell), h = hash22(c + 77.), g = hash22(c + 919.); if (g.x > dens) return vec2(0); r *= .8 + .4 * g.y; vec2 d = p - (c + mix(vec2(.2), vec2(.8), h)) * cell; float l = length(d); if (l > r * 2.) return vec2(0);
    vec2 w = abs(fract(d * 21.) - .5); float wf = smoothstep(.26, .34, max(w.x, w.y)) * clamp(1.5 - px * 60., 0., 1.); float m = clamp((r - l) / px + .5, 0., 1.); return vec2(m * (.52 + .16 * wf) + line(l - r, .022, px) * .35, clamp((max(abs(d.x), abs(d.y)) < r * 1.45 ? 1. : 0.), 0., 1.) * (1. - m));
}
// wear and dirt of the flat ground: multiplies the albedo, a.w scales the roughness. px: size of a pixel on the ground
vec4 wear(int mat, vec2 p, float px) {
    vec4 a = vec4(1); float n = vnoise(p * .31 + 3.) * .6 + vnoise(p * 1.13) * .4;
    if (mat == WALKM) {                                      // cast flags of five feet, scored joints with a tooled border, many renewed in other mixes; every fourth joint is an open one; gum everywhere
        vec2 q = p / 1.524, id = floor(q), f = fract(q), d = min(f, 1. - f) * 1.524, h = hash22(id + 303.), run = hash22(vec2(floor(id.x * .5 + .5 * mod(floor(id.y / 3.), 2.)), floor(id.y / 3.)) + 61.); float t = h.x * .45 + run.x * .55, near = clamp(1.6 - px * 90., 0., 1.);
        a.rgb *= mix(.80, 1.22, t) * mix(vec3(1.06, 1., .90), vec3(.96, 1., 1.05), run.y); if (h.y > .93) a.rgb *= vec3(1.30, 1.31, 1.34); else if (h.y < .07) a.rgb *= .74;
        vec2 far = step(3.5, mod(id + step(.5, f) + .5, 4.)); float jx = line(d.x, mix(.009, .017, far.x), px), jy = line(d.y, mix(.009, .017, far.y), px); a.rgb *= 1. - .62 * max(jx, jy); float e = min(d.x, d.y); a.rgb *= 1. + near * .07 * smoothstep(.050, .046, e) * step(.35, run.x) - .16 * exp(-e * 34.) - .05 * exp(-e * 7.);
        if (h.x * h.y > .62) { float ck = (f.y - mix(h.x, 1. - h.y, f.x)) * 1.3 + .22 * (vnoise(vec2(f.x * 4.1, h.x * 40.)) - .5) + .05 * (vnoise(vec2(f.x * 27., 3.)) - .5); a.rgb *= 1. - .55 * line(ck, .005, px); }
        float s1 = vnoise(p * vec2(1.9, .55) + 31.), s2 = vnoise(p * 5.3 + 7.); a.rgb *= 1.06 - .17 * smoothstep(.42, .82, s1 * .7 + s2 * .3) - .10 * smoothstep(.35, .75, n);
        a.rgb *= 1. - .50 * spots(p, .47, .011, .030, .60, px) - .42 * spots(p + 7.7, .21, .005, .013, .34, px); vec2 cv = cover(p + 3.1, 8.3, .21, .26, px); a.rgb *= (1. - cv.x) * (1. + .10 * cv.y); a.w = 1. - .25 * step(.4, cv.x);
    } else if (mat == SLABM) {                               // smooth poured concrete: slow clouds of tone, scored joints outside the engineering plaza, little gum, a run of dirt here and there
        a.rgb *= .955 + .09 * smoothstep(.25, .75, n) - .045 * smoothstep(.60, .85, vnoise(p * vec2(.9, 2.7) + 13.)); a.rgb *= 1. - .30 * spots(p, .9, .008, .020, .30, px) - .09 * spots(p + 5.1, 1.7, .04, .16, .35, px);
        if (p.y < 116.) { vec2 q = p / 1.524 + vec2(.31, .47), id = floor(q), f = fract(q), d = min(f, 1. - f) * 1.524, h = hash22(id + 303.); float e = min(d.x, d.y); a.rgb *= (.93 + .13 * h.x) * (1. - .55 * line(e, .009, px)) * (1. - .12 * exp(-e * 24.)); }
    } else if (mat == ASPH) {                                // terraces keep only a broad unevenness; streets have wheel tracks along the traffic, paving seams, cuts filled later, tarred cracks, oil and covers
        a.rgb *= .955 + .09 * smoothstep(.2, .8, n); if (p.x > -117. && p.x < 118. && p.y > -262. && p.y < 200.) { a.rgb *= 1. - .10 * spots(p, 1.3, .03, .12, .3, px); a.rgb *= 1. + .16 * spots(p + 9.1, .8, .05, .26, .30, px); return a; }
        bool ns = (p.x > -162. && p.x < -122.) || (p.x > 119. && p.x < 148.) || (p.x > -246. && p.x < -227.); vec2 q = ns ? p.yx : p; float tr = (.5 + .5 * cos(q.y * 3.81 + .8 * vnoise(vec2(q.x * .03, 7.)))) * (.4 + .6 * vnoise(vec2(q.x * .05, q.y * .6))); a.rgb *= .965 + .09 * tr; a.w = 1. - .12 * tr;
        a.rgb *= 1. - .13 * smoothstep(.55, .85, vnoise(vec2(q.x * .055, q.y * 1.7 + 9.))) * (1. - tr);
        vec2 cs = vec2(13., 3.4), c = floor(q / cs), h = hash22(c + 401.), g = hash22(c + 433.); if (h.x < .20) { vec2 hs = cs * mix(vec2(.06, .14), vec2(.40, .44), g), dd = abs(q - (c + .5) * cs) - hs; float e = max(dd.x, dd.y) + .012 * (vnoise(q * 7.) - .5); a.rgb *= mix(1., h.y < .65 ? .74 : 1.17, clamp(.5 - e / px, 0., 1.)); a.rgb *= 1. - .55 * line(e, .030, px); }
        float sm = (fract(q.y / 3.35 + .21) - .5) * 3.35 + .05 * (vnoise(vec2(q.x * 1.3, 3.)) - .5); a.rgb *= 1. - .45 * line(sm, .014, px) * smoothstep(.35, .5, vnoise(vec2(q.x * .33, floor(q.y / 3.35 + .21))));
        float reg = vnoise(q * .061 + 9.), cr = vnoise(q * vec2(.19, .40) + 1.5 * vnoise(q * .83) + .22 * vnoise(q * 4.1)); float tar = iso(cr, .026 * (.5 + vnoise(q * 5.)), px) * smoothstep(.52, .60, reg); a.rgb *= 1. - .66 * tar; a.w *= 1. - .3 * tar; a.rgb *= 1. - .40 * iso(cr + .13, .006, px) * smoothstep(.46, .54, reg);
        a.rgb *= 1. - .26 * spots(q, 1.9, .04, .22, .30, px) - .20 * spots(q + 3.7, .55, .008, .022, .25, px); vec2 cv = cover(q + 5.7, 7.1, .36, .20, px); a.rgb *= (1. - cv.x * .8) * (1. - .16 * cv.y); a.w *= 1. - .3 * step(.4, cv.x);
    } else if (mat == RPAINT) {                              // rubbed through along the grain of the road, dirty where tyres run
        float w = vnoise(p * 11.) * .45 + vnoise(p * 41.) * .35 + n * .30, k = clamp(1.6 - px * 40., 0., 1.); a.rgb *= mix(vec3(1.), vec3(.17, .17, .18), mix(.10, smoothstep(.62, .70, w), k)); a.rgb *= .80 + .20 * vnoise(p * 2.3 + 5.);
    } else if (mat == HEXP || mat == HEXPL) { a.rgb *= 1. - .22 * spots(p, .8, .008, .018, .32, px) - .10 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.045), vec3(.945, .945, .95), smoothstep(.30, .74, n));
    } else if (mat == ABLOCK || mat == SETT) { a.rgb *= 1.04 - .09 * smoothstep(.3, .75, n); a.rgb *= 1. - .22 * spots(p, .9, .008, .018, .30, px); a.rgb *= 1. - .12 * spots(p + 3.3, 2.3, .05, .22, .30, px);
    } else if (mat == HERRING) { a.rgb *= 1. - .20 * spots(p, .8, .009, .018, .35, px) - .14 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.06), vec3(.92, .925, .93), smoothstep(.30, .74, n)); }
    return a;
}
// stones laid by hand or block by block: id of the stone, place in it from -1 to 1, half its size in metres.
// setts: courses of 155 mm, stones 20 to 33 cm long; asphalt blocks: 5 by 12 inches in running bond, courses running uptown
void stoneAt(int mat, vec2 p, out vec2 id, out vec2 f, out vec2 b) {
    bool st = mat == SETT; vec2 q = st ? p : p.yx; float L = st ? .265 : .3075, H = st ? .155 : .1295, y = q.y / H, r = floor(y), x = q.x / L + .5 * mod(r, 2.) + (st ? .3 : .04) * hash11(r * 3.1), k = floor(x), j = st ? .28 : .012, e0 = (hash12(vec2(k, r)) - .5) * j, e1 = (hash12(vec2(k + 1., r)) - .5) * j; x -= k;
    if (x < e0) { k -= 1.; x += 1.; e1 = e0; e0 = (hash12(vec2(k, r)) - .5) * j; } else if (x > 1. + e1) { k += 1.; x -= 1.; e0 = e1; e1 = (hash12(vec2(k + 1., r)) - .5) * j; }
    id = vec2(k, r); f = vec2((x - e0) / (1. + e1 - e0), y - r) * 2. - 1.; b = vec2(L * (1. + e1 - e0), H) * .5;
}
'''
s=s[:a]+new+s[b:]
# paver twins
s=s.replace("if (mat == HERRING || mat == HEXP || mat == PAVERM) { bool hexa = mat == HEXP;","bool hexa = mat == HEXP || mat == HEXPL, laid = (mat == SETT || mat == ABLOCK) && gN.z > .7; vec2 sid, sf, sb; if (laid) { stoneAt(mat, vP.xy, sid, sf, sb); st += hash22(sid + 71.) * 3.; }\n        if (mat == HERRING || hexa || mat == PAVERM) {")
s=s.replace("alb *= 1. + pk * (mat == HEXP ? .08 : .20) * (pr.x - .5);","alb *= 1. + pk * (hexa ? .07 : .20) * (pr.x - .5);")
s=s.replace("if ((flags & 8) != 0 && gN.z > .9) { vec2 dx1","""if (hexa) { float j = 1. - smoothstep(.52, .74, c.a), open = smoothstep(.56, .68, vnoise(vP.xy * .8 + 3.) * .6 + vnoise(vP.xy * 4.7) * .4); vec3 grit = m0.rgb * tint * vec3(.128, .117, .103); alb = mix(alb, mix(grit, alb * .42, open), j); ao = mix(ao, vE.z, j * .7 * (1. - open)); }      // joints packed with grit, washed out in places
        if (laid) {
            vec2 e = abs(sf), fw = vec2(fwidth(vP.x), fwidth(vP.y)) + 1e-4; float h1 = hash12(sid + 5.), h2 = hash12(sid * 1.7 + 31.), seen, j; vec2 g;
            if (mat == SETT) {                              // split granite, tops rounded by wear, dark dirt between
                vec2 e2 = e * e, e4 = e2 * e2; float s = pow(e4.x * e.x + e4.y * e.y, .2), d = (1. - s) * sb.y - .006 - .011 * (vnoise(vP.xy * 23.) - .3) - .004 * vnoise(vP.xy * 61.); g = sign(sf) * vec2(e4.x / sb.x, e4.y / sb.y); g /= length(g) + 1e-4; float px = dot(abs(g), fw); seen = clamp(1.4 - max(fw.x / .26, fw.y / .155) * 1.7, 0., 1.);
                alb *= mix(1., .72 + .56 * h1, seen) * mix(vec3(1), h2 < .5 ? vec3(.93, 1., 1.10) : vec3(1.08, 1., .93), .8 * seen); j = 1. - clamp(d / px + .5, 0., 1.); j = mix(.24, j, seen); float ed = smoothstep(.034, .0, d); alb *= 1. - .22 * ed * seen; alb = mix(alb, vec3(.040, .038, .033) * (.7 + .8 * vnoise(vP.xy * 90.)), j); N = normalize(N + vec3(g * (.85 * ed * ed + .10 * s) * (1. - j) + (vec2(h1, h2) - .5) * .12, 0.) * seen); ao *= 1. - .45 * j - .15 * ed * seen;
            } else {                                        // asphalt blocks: joints of 4 mm, some gritty and pale
                vec2 d = (1. - e) * sb - .0008 - .0022 * vnoise(vP.xy * 37.); d = d.yx; vec2 cv = clamp((.0022 - d) / fw + .5, 0., 1.) * min(.0044 / fw, 1.); seen = clamp(1.4 - max(fw.x / .13, fw.y / .30) * 2., 0., 1.); j = max(cv.x, cv.y); alb *= mix(1., .90 + .20 * h1, seen) * mix(vec3(1), h2 < .5 ? vec3(.97, 1., 1.03) : vec3(1.03, 1., .97), seen); alb = mix(alb, h2 > .86 ? alb * 1.15 : vec3(.036, .033, .030), j * .85);
                g = sign(sf.yx) * smoothstep(.007, .001, d) * step(fw, vec2(.006)); N = normalize(N + vec3(g * .35 + (vec2(h1, h2) - .5) * .030 * seen, 0.)); ao *= 1. - .3 * j;
            }
            rough = min(1., rough + .12 * j);
        }
        if ((flags & 8) != 0 && gN.z > .9) { vec2 dx1""")
s=s.replace("if (mat >= DECKBRICK && mat <= TANPAVER && gN.z > .7) {","if ((mat == DECKBRICK || mat == TANPAVER) && gN.z > .7) {")
s=s.replace("+ (1. - nt.b) * .1); float w = WET","+ (1. - nt.b) * .1); if ((flags & 32) != 0) pud *= .15; float w = WET")
open(p,'w').write(s)
p='src/world.cpp'; s=open(p).read()
s=s.replace("//       ","//       ")
for o,n in (("{M_HEX, 1.4245f, 1, 0, 1.f, .76f, .80f, .79f, 9}","{M_HEX, 1.4245f, 1, 0, 1.f, .82f, .80f, .755f, 40}"),("{M_ASPHALT, 2.6f, 1, 0, 1, 1.05f, .97f, .90f, 9}","{M_ASPHALT, 2.6f, 1, 0, 1, 1.05f, .99f, .93f, 40}"),("{M_SIDEWALK, 1.8f, 1, 0, 1, .60f, .585f, .585f, 9}","{M_SIDEWALK, 1.8f, 1, 0, 1, .60f, .585f, .585f, 40}"),
 ("/* SETT */ {M_GRANITE, 1.6f, 1, 0, 1, .170f, .200f, .240f, 9}","/* SETT */ {M_GRANITE, 1.6f, 1, 0, 1, .225f, .262f, .312f, 40}"),("{M_HEX, 1.4245f, 1, 0, .9f, 2.6f, 2.5f, 2.42f, 9}","{M_HEX, 1.4245f, 1, 0, .9f, 2.6f, 2.5f, 2.42f, 40}"),("{Mat(L_SLAB), 2.4f, 1, 0, 1, 1.0f, 1.0f, 1.0f, 9}","{Mat(L_SLAB), 2.4f, 1, 0, 1, 1.0f, 1.0f, 1.0f, 40}"),("{M_ASPHALT, 2.6f, .95f, 0, .8f, 1.16f, 1.10f, 1.06f, 9}","{M_ASPHALT, 2.6f, .95f, 0, .8f, 1.16f, 1.02f, .97f, 40}"),("/* ROADPAINT */ {M_PAINT, 2.f, -.6f, 0, .6f, .68f, .68f, .66f, 8}","/* ROADPAINT */ {M_PAINT, 2.f, -.6f, 0, .6f, .68f, .68f, .66f, 40}"),
 ("16 no texture (constant albedo)","16 no texture (constant albedo)  32 sheds water: no puddles")):
    assert o in s,o; s=s.replace(o,n)
open(p,'w').write(s)
