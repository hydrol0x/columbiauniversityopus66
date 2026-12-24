// The outline of a fallen leaf or petal, the same whether it lies (litter.glsl) or is still on its way down (aloft.frag). e: place on it, tip at x = 1, stalk at -1; bits: 1 1 petal, 1 0 lobed, 0 1 narrow, 0 0 oval. How far outside, in half lengths.
float leafEdge(vec2 e, vec2 bits) {
    float r = length(e), th = atan(e.y, e.x), x1 = clamp(e.x, -1., 1.); if (bits.x * bits.y > .5) return length(e * vec2(1., 1.25)) - .9;
    if (bits.x > .5) return r - (.52 + .48 * pow(abs(cos(th * 2.5)), .8)) * (.84 + .18 * cos(th)); return max((abs(e.y) - (bits.y > .5 ? .26 : .46) * pow(1. - x1 * x1, .75) * (1. - .30 * x1)) * .85, abs(e.x) - 1.);
}
