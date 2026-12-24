flat in vec4 vC; layout(location = 0) out vec4 o;
void main() { float q = length(gl_PointCoord - .5) * (2. * vC.w + 1.) / vC.w; q = max(0., 1. - q * q); if (q <= 0.) discard; o = vec4(vC.rgb * (q * q), 0.); }
