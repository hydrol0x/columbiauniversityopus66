in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex;
void main() { vec2 p = 1. / vec2(textureSize(uTex, 0)); vec3 s = vec3(0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) s += texture(uTex, vUV + vec2(x, y) * p).rgb * float((2 - abs(x)) * (2 - abs(y))); o = vec4(s / 16., .6); }
