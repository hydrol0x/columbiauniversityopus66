in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uDepth, uG1;
// A neighbour counts as far as it lies in the plane of this point. Compared by depth alone, the lit side of a planter ran over into the shade on the ground at its foot: a bright line round everything that stands.
void main() {
    float d = texture(uDepth, vUV).r; if (d >= 1. || d <= 0.) { o = texture(uTex, vUV); return; } vec3 P = worldPos(vUV, d), N = octDec(textureLod(uG1, vUV, 0.).xy); float c = linZ(d); vec2 px = 1. / vec2(textureSize(uTex, 0)); vec4 s = vec4(0); float w = 0.; const int R = TIER < 1 ? 1 : 2; 
    for (int y = -R; y <= R; y++) for (int x = -R; x <= R; x++) { vec2 q = vUV + vec2(x, y) * px; vec4 t = texture(uTex, q); float e = textureLod(uDepth, q, 0.).r; vec3 D = worldPos(q, e) - P; float k = exp(-abs(linZ(e) - c) / (.03 * c + .02) - abs(dot(D, N)) / (.16 * length(D) + .0006 * c) - float(x * x + y * y) * .16); s += t * k; w += k; }
    o = s / w; }
