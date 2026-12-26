// The finest twigs of bare crowns and shrubs: layers 8 and 9 of the leaf pictures hold no picture but the way to draw one (tools/cook_twigs.py). Alpha: distance to the middle of the nearest shoot, 1 on it, 0 at 24 texels; red: half its
// width, as a root, 6 texels at 1; green: its rank; blue: its tone. A shoot is never drawn thinner than a pixel. What it lacks in width is made up by leaving out whole shoots, the ends first: none goes before those that it carries.
// One read of the sheet a pixel. Whoever has no derivatives calls twigLook with the size of a pixel, in texels of the 1024 of the whole sheet.
// Fine twigs cover only part of a pixel. They are kept or dropped strand by strand (h, the same along a strand), so a far crown is drawn as fewer whole lines
// instead of dots; a share k of the pixel noise softens them, more with distance.
float strand(float h, float k) { float t = h + k * (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) - .5); t = abs(t); return 1. - abs(1. - t); }
float twigStep(vec2 dx, vec2 dy) { float a = length(dx), b = length(dy), m = max(a, b), c = sqrt(max(abs(dx.x * dy.y - dx.y * dy.x), 1e-9)); return max(1e-3, sqrt(m * min(m, max(c, m * .25)))); }      // texels to a pixel; on a card seen aslant rather those of the longer side
float twigDense(float layer) { return layer < 8.5 ? .151 : .138; }      // share of a card that is covered where the mean of alpha is 1
// t: the sheet, read a quarter as coarse as the pixel. x: share of the shoots of this width that may stand here (0 between the shoots), y: rank, z: distance from the middle in half widths as drawn, w: half the true width in pixels
vec4 twigOf(vec4 t, float layer, float px) {
    float d = (1. - t.a) * 24., w = t.r * t.r * 6. + .08, wide = max(w, .62 * px), cell = max(w, layer < 8.5 ? 20. : 15.);      // cell: half the room between two shoots; where a pixel is wider than that, more of them have to stand for all
    return vec4(t.a < .02 || d > wide ? 0. : min(1., w / min(wide, cell)), t.g, d / wide, w / px); }
vec4 twigLook(vec3 uv, float px, out vec4 t) { t = textureLod(uLeaf, uv, max(0., log2(px) - 2.)); return twigOf(t, uv.z, px); }
// does it stand here? wuv: size of a pixel in uv, along each; id: a number of the card's own; open: share of the card that is there at all
bool twigStands(vec4 q, float mean, float layer, float px, vec2 uv, vec2 wuv, float id, float open) {
    if (px < 26.) { open *= 1. + 1.1 * smoothstep(2., 7., px) - .5 * smoothstep(8., 18., px);      // what is lost where thin shoots go with those that carry them
        return q.x * open > strand(clamp(mix(q.y, fract(floor(q.y * 63. + .5) * .61803 + hash11(id * 1.7)), smoothstep(6., 16., px)), .004, .98) /* where no fork can be seen any more each stands or goes for itself */, mix(.12, .40, smoothstep(2., 20., px))); }
    vec2 w = vec2(exp2(floor(log2(max(wuv.x, .004)) + .4)), max(.36, 15. * wuv.y)); float c = floor((uv.x + .06 * sin(uv.y * 6. + id)) / w.x);      // far, where a pixel holds many: streaks a pixel wide
    return mean * twigDense(layer) * 1.6 * open > strand(hash12(vec2(c + id * 3.7, floor(uv.y / w.y + hash11(c + id) * 5.))), 1.); }
vec3 twigRound(vec3 N, vec3 V, vec3 side, vec4 q) { float l = dot(side, side), s = min(q.z, .95); return l < 1e-12 ? N : normalize(mix(N, normalize(side * inversesqrt(l) * s + V * sqrt(1. - s * s)), smoothstep(.3, .9, q.w))); }      // near by a twig is round; side: the way in which q.z grows
vec3 twigTone(float tone) { return .35 * (.70 + .60 * tone) * vec3(1., .909, .872); }
