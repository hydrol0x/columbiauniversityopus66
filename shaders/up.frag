in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex; uniform vec2 uW;   // share of the wider level, share of the level it is added to
#ifdef HAND
// The same nine looks, 1 2 1 each way, in four: two that lie side by side are one look between them
void main() { vec2 n = vec2(textureSize(uTex, 0)), q = vUV * n - .5, i = floor(q), f = q - i, wb = .25 + .5 * f, wa = 1. - wb, a = (i - .5 + (2. - f) / (3. - 2. * f)) / n, b = (i + 1.5 + f / (1. + 2. * f)) / n; vec3 s = (texture(uTex, a).rgb * wa.x + texture(uTex, vec2(b.x, a.y)).rgb * wb.x) * wa.y + (texture(uTex, vec2(a.x, b.y)).rgb * wa.x + texture(uTex, b).rgb * wb.x) * wb.y; o = vec4(s * uW.x, uW.y); }
#else
void main() { vec2 p = 1. / vec2(textureSize(uTex, 0)); vec3 s = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) s += texture(uTex, vUV + vec2(x, y) * p).rgb * float((2 - abs(x)) * (2 - abs(y))); o = vec4(s * uW.x / 16., uW.y); }
#endif
