p='shaders/gbuffer.frag'; s=open(p).read()
def r1(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:100]); s=s.replace(a,b)
r1('''#include "facade.glsl"
void main() {
''','''#include "facade.glsl"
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
// wear and dirt of the flat ground, kept faint: multiplies the albedo, a.w scales the roughness
vec4 wear(int mat, vec2 p, float px) {
    vec4 a = vec4(1); float n = vnoise(p * .31 + 3.) * .6 + vnoise(p * 1.13) * .4;
    if (mat == WALKM) {                                      // cast flags of five feet, tooled joints, some renewed; dirt gathers at the joints, gum everywhere
        vec2 q = p / 1.524, id = floor(q), d = min(fract(q), 1. - fract(q)) * 1.524, h = hash22(id + 303.); vec2 cov = clamp((.005 - d) / px + .5, 0., 1.) * min(.010 / px, 1.); float j = max(cov.x, cov.y);
        a.rgb *= (.955 + .11 * h.x) * (h.y > .92 ? 1.10 : 1.) * (1. - .55 * j) * (1. - .10 * exp(-min(d.x, d.y) * 20.)); a.rgb *= 1. - .30 * spots(p, .42, .008, .019, .62, px) - .22 * spots(p + 7.7, .71, .010, .026, .5, px); a.rgb *= mix(vec3(1.05), vec3(.90, .89, .87), smoothstep(.35, .75, n));
    } else if (mat == ASPH) {                                // wheel tracks polished along the traffic, utility cuts filled later, sealed cracks, oil between the tracks
        bool ns = (p.x > -186. && p.x < -146.) || (p.x > 119. && p.x < 148.) || p.x < -330.; vec2 q = ns ? p.yx : p; float tr = .5 + .5 * cos(q.y * 3.93 + .8 * vnoise(vec2(q.x * .03, 7.))); tr *= .4 + .6 * vnoise(vec2(q.x * .05, q.y * .6)); a.rgb *= 1.03 - .10 * tr; a.w = 1. - .20 * tr;
        vec2 cs = vec2(13., 3.4), c = floor(q / cs), h = hash22(c + 401.), g = hash22(c + 433.); if (h.x < .17) { vec2 hs = cs * mix(vec2(.10, .16), vec2(.40, .42), g), d = abs(q - (c + .5) * cs) - hs; float e = max(d.x, d.y), w = .5 * vnoise(q * 3.) * .06; e += w; a.rgb *= mix(1., h.y < .6 ? .80 : 1.13, 1. - smoothstep(-px, px, e)); a.rgb *= 1. - .35 * (1. - smoothstep(.018, .018 + px, abs(e))) * min(1., .036 / px); }
        float ck = abs(vnoise(q * vec2(.21, .45) + 1.6 * vnoise(q * .9)) - .5); a.rgb *= 1. - .30 * (1. - smoothstep(.0, 1., ck / (.004 + px * .35))) * step(.56, vnoise(q * .07 + 9.)) * min(1., .012 / px); a.rgb *= 1. - .22 * spots(q, 1.9, .05, .24, .30, px); a.rgb *= .94 + .12 * n;
    } else if (mat == HERRING || mat == HEXP) { a.rgb *= 1. - .20 * spots(p, .8, .009, .018, .35, px) - .14 * spots(p + 3.3, 2.6, .05, .22, .30, px); a.rgb *= mix(vec3(1.06), vec3(.92, .925, .93), smoothstep(.30, .74, n)); }
    return a;
}
void main() {
''')
r1("vec2 gx = dFdx(st), gy = dFdy(st); float hgt = 1.;\n",'''vec2 gx = dFdx(st), gy = dFdy(st); float hgt = 1.; float pk = 0.; vec2 pr = vec2(.5);
        if (mat == HERRING || mat == HEXP || mat == PAVERM) { bool hexa = mat == HEXP; float PT = hexa ? 1.4245 : 1.5026; st += twin(st * PT, hexa, pr) / PT; pk = 1. - smoothstep(.25, 1., max(length(gx), length(gy)) * PT / (hexa ? .20 : .08)); }
''')
r1("        if ((flags & 1) != 0) {                             // large-scale weathering\n",'''        if (pk > 0.) { alb *= 1. + pk * (mat == HEXP ? .13 : .20) * (pr.x - .5); if (mat == HERRING) alb = mix(alb, alb * vec3(1.20, 1.0, .92), pk * step(pr.y, .55) * smoothstep(.60, .68, vnoise(vP.xy * .23 + 31.))); }      // each paver its own tone; brighter bricks where the walk was mended
        if ((flags & 8) != 0 && gN.z > .9) { vec2 dx1 = dFdx(vP.xy), dy1 = dFdy(vP.xy); vec4 wr = wear(mat, vP.xy, max(length(dx1), length(dy1)) * .7 + 1e-4); alb *= wr.rgb; rough *= wr.w; }
        if ((flags & 1) != 0) {                             // large-scale weathering
''')
r1("(.72 + .28 * sat((v - .35) * 1.6)) * (1. - .85 * SEASON)); } }","(.72 + .28 * sat((v - .35) * 1.6)) * (1. - .85 * SEASON)); float tw = vnoise(vP.xy * .8 + 5.) * .55 + vnoise(vP.xy * 2.9) * .45; alb *= mix(vec3(1.10, 1.09, 1.04), vec3(.90, .91, .96), smoothstep(.3, .7, tw)); alb = mix(alb, vec3(.105, .080, .046) * (.6 + .5 * hgt), .55 * smoothstep(.70, .82, tw * .5 + .5 * vnoise(vP.xy * .17 + 40.)) * (1. - SEASON)); } }      // tufted, with worn spots")
open(p,'w').write(s)
