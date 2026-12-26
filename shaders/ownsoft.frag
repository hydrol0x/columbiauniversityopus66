in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uG2; uniform vec2 uOff;
// Hair whose strands cover a pixel only in part (own mark 102.375 of strand.frag and ownfar.frag): of four neighbours as many are drawn as a quarter of the pixel is covered, and here a tent over nine pixels, in which each of the four phases weighs the same,
// makes coverage out of it: no net of dots is left. What is covered in full stays sharp.
vec3 low(vec3 c) { return c / (1. + dot(c, vec3(.3, .59, .11))); }      // glints do not outweigh the rest
void main() {
    ivec2 at = ivec2(gl_FragCoord.xy); vec3 s = vec3(0.); float part = 0., bare = 0.; vec2 own = texelFetch(uG2, at, 0).ba;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { ivec2 q = clamp(at + ivec2(x, y), ivec2(0), ivec2(uRes.xy) - 1); vec2 g = texelFetch(uG2, q, 0).ba; float w = float((2 - abs(x)) * (2 - abs(y))) / 16.; bool hair = g.y < 0. && g.x > 101.9 && g.x < 102.45; if (hair && g.x > 102.3) part += w; if (!hair) bare += w; s += low(texelFetch(uTex, max(q - ivec2(uOff), ivec2(0)), 0).rgb) * w; }
    bool full = own.y < 0. && own.x > 101.9 && own.x < 102.3; float k = part <= 0. ? 0. : full ? smoothstep(.2, .6, part) * .6 : own.y < 0. && own.x > 102.3 && own.x < 102.45 ? (bare > 0. ? 1. : .5) : smoothstep(.14, .42, part) /* a gap between strands has them on several sides; the cheek beside a lock stays sharp */; if (k <= 0.) discard; o = vec4(s / max(1e-3, 1. - dot(s, vec3(.3, .59, .11))), k);
}
