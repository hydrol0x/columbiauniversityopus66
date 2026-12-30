// The room mirrored in the plane of its windows (InsideArt::reflect), half the size of the picture. Read through a cubic curve, so that small lamps are round spots and no blocks, and thin cables no rows of dashes. a: how much of the room was drawn there
uniform sampler2D uPane; uniform highp vec4 uPl; uniform float uMir;
bool inPane(vec3 p, vec3 n) { return uMir > .5 && abs(dot(n, uPl.xyz)) > .9995 && abs(dot(p, uPl.xyz) - uPl.w) < .45; }      // also a second pane before the first
vec4 roomPane(vec2 at) {
    vec2 z = vec2(textureSize(uPane, 0)), q = at * z - .5, i = floor(q), f = q - i, g = 1. - f, a = g * g * g / 6., d = f * f * f / 6., b = 2. / 3. - f * f * (1. - .5 * f), c = 1. - a - b - d, s0 = a + b, s1 = c + d, p0 = (i - .5 + b / s0) / z, p1 = (i + 1.5 + d / s1) / z;
    return s0.y * (s0.x * textureLod(uPane, p0, 0.) + s1.x * textureLod(uPane, vec2(p1.x, p0.y), 0.)) + s1.y * (s0.x * textureLod(uPane, vec2(p0.x, p1.y), 0.) + s1.x * textureLod(uPane, p1, 0.));
}
