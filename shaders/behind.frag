// The farthest of 64 pixels, as the near plane over its distance, in three times eight bits rounded down: farther, never nearer (src/behind.cpp)
layout(location = 0) out vec4 o; uniform highp sampler2D uDepth; uniform highp float uEnd;
void main() {
    ivec2 a = ivec2(gl_FragCoord.xy) * 8, b = textureSize(uDepth, 0) - 1; highp float d = 0.; for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) d = max(d, texelFetch(uDepth, min(a + ivec2(x, y), b), 0).r);
    highp float v = max(0., 1. - d * (1. - uEnd)) * 255.99; highp float h = floor(v), m = floor((v - h) * 256.), l = floor(((v - h) * 256. - m) * 256.); o = vec4(h, m, l, 255.) / 255.; }
