// The water in a fountain's bowl: a flat ring (src/fountains.cpp).
uniform vec4 uFoot, uPool; out vec3 vW; out vec4 vNow, vWas;
void main() { int k = gl_VertexID / 2; float a = float(k) / 80. * 6.2831853, r = (gl_VertexID & 1) == 1 ? uPool.y / cos(3.14159265 / 80.) : uPool.x; vW = uFoot.xyz + vec3(r * cos(a), r * sin(a), uPool.z); vNow = uCurVP * vec4(vW, 1.); vWas = uPrevVP * vec4(vW, 1.); gl_Position = uVP * vec4(vW, 1.); }
