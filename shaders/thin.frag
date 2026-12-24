// Copies of the depth for gtao.frag, each side 2, 4, 8, 16 times smaller. Every texel is one of the full picture, not a mean of several, so that its place is known exactly.
layout(location = 0) out float o; uniform sampler2D uDepth; uniform int uK;
void main() { if (uK < 0) { o = texelFetch(uDepth, min(ivec2(gl_FragCoord.xy) * 2, textureSize(uDepth, 0) - 1), 0).r; return; } /* the points gtao.frag stands on, for aoblur.frag */ int s = 2 << uK; o = texelFetch(uDepth, min(ivec2(gl_FragCoord.xy) * s + s / 2, textureSize(uDepth, 0) - 1), 0).r; }
