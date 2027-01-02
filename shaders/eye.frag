// Broad brightness of the picture with sharp edges (guided filter, He et al. 2010), for the camera at any hour: a telephone's camera evens out sun and shade over wide parts of a picture and leaves the fine contrasts alone.
// First pass: how brightness goes with its surroundings (a, b in base = a * log2 brightness + b); second pass: the same, spread.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex; uniform float uPart;
void main() {
    vec2 px = 1. / vec2(textureSize(uTex, 0)); float m = 0., v = 0.; vec2 s = vec2(0);
    if (uPart > 2.5) {      // telephones (HAND, render.cpp): the same sum of 15 x 15, first along the rows, then along the columns: 30 looks for a point instead of 225. Of a row its mean and how it scatters round it, or a half float would lose the small scatter of an even wall
        for (int j = 0; j < 15; j++) { vec2 q = textureLod(uTex, vUV + vec2(0, j - 7) / vec2(96., 54.), 0.).rg; m += q.x; v += q.y + q.x * q.x; }
        m /= 15.; v = max(v / 15. - m * m, 0.); float a = v / (v + .35); o = vec4(a, (1. - a) * m, 0, 1);
    } else if (uPart > 1.5) {
        for (int i = 0; i < 15; i++) { float l = log2(max(dot(textureLod(uTex, vUV + vec2(i - 7, 0) / vec2(96., 54.), 0.).rgb, vec3(.2126, .7152, .0722)), 1e-5)); m += l; v += l * l; }
        m /= 15.; o = vec4(m, max(v / 15. - m * m, 0.), 0, 1);
    } else if (uPart < .5) {
        for (int j = 0; j < 15; j++) for (int i = 0; i < 15; i++) { float l = log2(max(dot(textureLod(uTex, vUV + vec2(i - 7, j - 7) / vec2(96., 54.), 0.).rgb, vec3(.2126, .7152, .0722)), 1e-5)); m += l; v += l * l; }
        m /= 225.; v = max(v / 225. - m * m, 0.); float a = v / (v + .35); o = vec4(a, (1. - a) * m, 0, 1);
    } else { for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) { vec2 w = vec2(i < 7 ? 2. : 1., j < 7 ? 2. : 1.); s += textureLod(uTex, vUV + (vec2(i, j) * 2. - 7. + .5 * (w - 1.)) * px, 0.).rg * (w.x * w.y); } o = vec4(s / 225., 0, 1); }
}
