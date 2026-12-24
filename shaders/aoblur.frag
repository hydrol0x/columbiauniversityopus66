layout(location = 0) out vec4 o; uniform sampler2D uTex, uThin;      // uThin: the depth at the same points as uTex (thin.frag), a quarter of the size of the full one
void main() {
    ivec2 at = ivec2(gl_FragCoord.xy), hi = textureSize(uTex, 0) - 1; float d = texelFetch(uThin, at, 0).r; if (d >= 1.) { o = vec4(1, 0, 0, 0); return; } float c = linZ(d), sharp = 1. / (.02 * c + .02); vec4 s = vec4(0); float w = 0.;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { ivec2 q = clamp(at + ivec2(x, y), ivec2(0), hi); float k = exp(-abs(linZ(texelFetch(uThin, q, 0).r) - c) * sharp - float(x * x + y * y) * .16); s += texelFetch(uTex, q, 0) * k; w += k; } o = s / w;
}
