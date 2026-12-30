in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex;
// the haze of the far crowns, drawn with half the lines, over the picture (Renderer::drawVeil)
void main() { o = textureLod(uTex, vUV, 0.); if (o.a < .003) discard; }
