// The three pictures of the surfaces out of the one in which a program that draws into a single target has put them (Renderer::make, SINGLE)
uniform usampler2D uP; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    uvec4 p = texelFetch(uP, ivec2(gl_FragCoord.xy), 0); o0 = vec4(p.x & 255u, p.x >> 8 & 255u, p.x >> 16 & 255u, p.x >> 24) / 255.; o1 = vec4(p.y & 1023u, p.y >> 10 & 1023u, p.y >> 20 & 1023u, p.y >> 30) / vec4(1023., 1023., 1023., 3.); o2 = vec4(unpackHalf2x16(p.z), unpackHalf2x16(p.w));
}
