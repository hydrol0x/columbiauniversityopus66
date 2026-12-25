in vec2 vUV; in vec4 vC; layout(location = 0) out vec4 o; uniform sampler2D uFont; void main() { float a = vUV.x < 0. ? 1. : texture(uFont, vUV).r; o = vec4(vC.rgb, vC.a * a); }
