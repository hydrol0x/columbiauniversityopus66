// The finest twigs of bare crowns and shrubs: layers 8 and 9 of the leaf pictures hold no picture but the way to draw one (tools/cook_twigs.py). Alpha: distance to the middle of the nearest shoot, 1 on it, 0 at 24 texels; red: half its
// width, as a root, 6 texels at 1; green: its rank; blue: its tone. A shoot is never drawn thinner than a pixel. What it lacks in width is made up by leaving out whole shoots, the ends first: none goes before those that it carries.
float twigStep(vec2 dx, vec2 dy) { float a = length(dx), b = length(dy), m = max(a, b), c = sqrt(max(abs(dx.x * dy.y - dx.y * dy.x), 1e-9)); return max(1e-3, sqrt(m * min(m, max(c, m * .25)))); }      // texels to a pixel; on a card seen aslant rather those of the longer side
float twigDense(float layer) { return layer < 8.5 ? .151 : .138; }      // share of a card that is covered where the mean of alpha is 1
// x: share of the shoots of this rank and width that may stand here, y: its rank, z: distance from its middle in half widths as drawn, w: half its width in pixels. What lies between the shoots gets x = 0.
vec4 twigAt(vec3 uv, float px, out float tone) {
    vec4 t = textureLod(uLeaf, uv, max(0., log2(px) - 2.)); tone = t.b; float d = (1. - t.a) * 24., w = t.r * t.r * 6. + .08, dense = textureLod(uLeaf, uv, max(3., log2(px) + 1.5)).a, wide = max(w, .62 * px);
    float cell = max(w, 5.2 / max(dense, .08)); /* half the room between two shoots: where a pixel is wider than that, more of them have to stand for all */
    return vec4(t.a < .02 || d > wide ? 0. : min(1., w / min(wide, cell)), t.g, d / wide, w / px); }
