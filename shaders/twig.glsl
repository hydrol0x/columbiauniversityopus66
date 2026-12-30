// The finest twigs of bare crowns and shrubs: layers 8 and 9 of the leaf pictures hold no picture but the way to draw one (tools/cook_twigs.py). Alpha of layer 8 and blue of layer 9: distance to the middle of the nearest shoot, 1 on it, 0 at 24
// texels; alpha of layer 9: distance to the nearest of the main shoots, 0 at 60 texels; red: half the width of the nearest shoot, as a root, 6 texels at 1; green: its rank, the share of all shoots by length that come before it, bearers always first.
// No shoot is drawn thinner than a pixel. What that would add is taken away again: of the shoots only so many are drawn, by rank, that the card covers what it covers close by, so nothing hangs in the air and no crown grows darker or
// paler with distance. Where a pixel is wider still only the main shoots are left, and they turn pale. One read of the sheet a pixel. Whoever has no derivatives calls twigLook with the size of a pixel, in texels of the 1024 of the sheet.
// Fine twigs cover only part of a pixel. They are kept or dropped strand by strand (h, the same along a strand), so a far crown is drawn as fewer whole lines
// instead of dots; a share k of the pixel noise softens them, more with distance.
float strand(float h, float k) { float t = h + k * (ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)) - .5); t = abs(t); return 1. - abs(1. - t); }
float twigStep(vec2 dx, vec2 dy) { float a = length(dx), b = length(dy), m = max(a, b), c = sqrt(max(abs(dx.x * dy.y - dx.y * dy.x), 1e-9)); return max(1e-3, sqrt(m * min(m, max(c, m * .25)))); }      // texels to a pixel; on a card seen aslant rather those of the longer side
float twigWide(float layer) { return layer < 8.5 ? 1.13 : .65; }      // mean of half the widths, texels
// Texels to a pixel at right angles to a shoot. d: distance from its middle here, dx, dy: its derivatives, jx, jy: those of the place on the sheet. The distance has no sign, so a neighbour may lie on the other side of the shoot; of the
// four ways the one is right in which distance grows by one texel to a texel.
float twigAcross(float d, float dx, float dy, vec2 jx, vec2 jy) {
    vec2 o = 1. - 2. * mod(floor(gl_FragCoord.xy), 2.), e = vec2(d) + o * vec2(dx, dy); vec4 x = vec4(e.x, e.x, -e.x, -e.x) - d, y = vec4(e.y, -e.y, e.y, -e.y) - d; x *= o.x; y *= o.y; float k = jx.x * jy.y - jx.y * jy.x; k = 1. / (abs(k) < 1e-5 ? 1e-5 : k);
    vec4 u = (jy.y * x - jx.y * y) * k, v = (jx.x * y - jy.x * x) * k, q = abs(u * u + v * v - 1.), l = sqrt(x * x + y * y); vec2 a = q.x <= q.y ? vec2(q.x, l.x) : vec2(q.y, l.y), b = q.z <= q.w ? vec2(q.z, l.z) : vec2(q.w, l.w); return a.x <= b.x ? a.y : b.y; }
// Is there room for the main shoots only? They are read from layer 9 whatever the card has: layer = far ? 9 : layer. n: noise, the same for the four pixels of a quad, or the derivatives of what is read are wrong
bool twigFar(float layer, float px, float n) { return twigWide(layer) / (.62 * px) < .22 * mix(.8, 1.25, n); }
float twigDist(vec4 t, float layer, bool far) { return far ? (1. - t.a) * 60. : (1. - (layer < 8.5 ? t.a : t.b)) * 24.; }
// t: the sheet, read a quarter as coarse as the pixel; d: twigDist; across: texels to a pixel at right angles to the shoot. On a card seen aslant that is more than px for some of them: they are drawn wider, so that they do not break into dashes, and paler by as much.
// x: does a shoot of rank y lie here (1, or how much of one), z: distance from its middle in half widths as drawn, w: half the true width in pixels
vec4 twigOf(vec4 t, float layer, bool far, float d, float px, float across) {
    float least = .62 * px, wide = .62 * clamp(across, px, 4. * px);
    if (far) { wide = min(wide, 44.); return vec4(d > min(wide, 58.) ? .0075 * t.b : min(1., 1.3 * (t.r * t.r * 6. + .08) / wide), 0., d / wide, .1); }      // each line as dark as the shoot is thick there, so that it dies away towards the tip; between the lines the tone of the small shoots that are not drawn
    float f = min(1., twigWide(layer) / least), w = t.r * t.r * 6. + .08; wide = min(max(w, wide), 23.); float e = smoothstep(.22, .45, f), s = f / mix(f, 1., e);      // where twigFar() soon takes over, more shoots are drawn and each as pale as it is there: together they cover the same. With all of them dark up to that line, the tip of a bough hung as black dashes before the sky and its stem was gone
    return vec4(d > wide ? 0. : (1. - smoothstep(s * .90, s * 1.10 + .002, t.g)) * mix(min(1., 1.3 * w / wide), max(w, least) / max(wide, least), e), t.g, d / wide, w / px); }
vec4 twigLook(vec3 uv, float px, float n, out vec4 t) { bool far = twigFar(uv.z, px, n); if (far) uv.z = 9.; t = textureLod(uLeaf, uv, max(0., log2(px) - 2.)); return twigOf(t, uv.z, far, twigDist(t, uv.z, far), px, px); }
// Far off pale lines on every card would stand like frost before the black wood. So some of the cards are left out, evenly over the crown (id: a number of the card, 0 to 1), and the others are drawn darker: together they cover the same.
// Pale lines are dots that come together over the frames. Where the picture runs past (speed: pixels a frame) they have no time to, and more cards make room for firm lines.
float twigCards(float layer, float px, float id, float speed) { float p = pow(min(1., twigWide(layer) / (.22 * .62 * px)), mix(.25, .85, smoothstep(.2, 1.4, speed))); return (1. - smoothstep(p - .06, p + .06, id * .88 + .06)) / p; }
// The share of a twig that veil.frag draws: none while it is as wide as a pixel, all of it once it is thinner than half of one
float twigVeil(float layer, float px) { return smoothstep(.7, 1.2, px / (2. * twigWide(layer))); }
bool twigStands(vec4 q, float open, float n) { return q.x * open > n; }      // open: share of the card that is there at all
vec3 twigRound(vec3 N, vec3 V, vec3 side, vec4 q) { float l = dot(side, side), s = min(q.z, .95); return l < 1e-12 ? N : normalize(mix(N, normalize(side * inversesqrt(l) * s + V * sqrt(1. - s * s)), smoothstep(.3, .9, q.w))); }      // near by a twig is round; side: the way in which q.z grows
vec3 twigTone(float rank) { return .35 * (.78 + .44 * fract(rank * 37.3)) * vec3(1., .909, .872); }
