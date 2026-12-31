// Four samples to one pixel. Each counts less the brighter it will be shown: averaged as light, the edge of a dark wall before a bright sky would be all sky and as jagged as with one sample
layout(location = 0) out vec4 o; uniform highp sampler2DMS uMany; uniform sampler2D uLum;
void main() {
    float k = exp2(-texelFetch(uLum, ivec2(0), 0).r) * .7; ivec2 at = ivec2(gl_FragCoord.xy); vec4 s = vec4(0.); for (int i = 0; i < 4; i++) { vec3 c = texelFetch(uMany, at, i).rgb; float w = 1. / (1. + k * max(c.r, max(c.g, c.b))); s += vec4(c * w, w); } o = vec4(s.rgb / s.w, 1.);
}
