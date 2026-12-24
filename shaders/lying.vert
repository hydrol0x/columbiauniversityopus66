// Snow that lies deep on lawns and beds: a skin of its own over the ground, thick in the middle, thin at the rim, heaped along the walks where the shovels threw it (src/falling.cpp makes the map). Two nets that travel with the eye, 15 cm and 60 cm; rows of a strip, no buffers.
uniform vec4 uNet; uniform sampler2D uThick; uniform vec4 uSiltR;      // uNet: origin, width of a mesh, meshes to a side (negative: the wide net, which leaves out the middle)
out vec3 vN; out float vT; out vec3 vW;
vec2 at(vec2 p) { vec2 t = textureLod(uThick, (p - uSiltR.xy) * uSiltR.zw, 0.).rg; float lump = (vnoise(p * .9 + 5.) - .5) * .55 + (vnoise(p * 2.7) - .5) * .30 + (vnoise(p * 6.1 + 9.) - .5) * .12; float bank = max(t.g - 1., 0.) * (1. - .75 * sat(SNOWFALL)), chunk = 1. + 1.1 * (vnoise(p * 1.9 + 31.) - .5) + .7 * (vnoise(p * 4.3 + 2.) - .5); return vec2(t.r, uFall.w * (min(t.g, 1.) * (1. + lump) + bank * chunk)); }
void main() {
    float s = uNet.z, n = abs(uNet.w); vec2 p = uNet.xy + s * vec2(float(gl_VertexID >> 1) - n * .5, float(gl_InstanceID + (gl_VertexID & 1)) - n * .5); vec2 a = at(p); vN = vec3(0., 0., 1.); vT = a.y; vW = vec3(p, a.x + a.y); gl_Position = uVP * vec4(p, a.x - 4., 1.); vec2 c = abs(p - uNet.xy);      // nothing lies here: under the ground
    if (uNet.w < 0. && max(c.x, c.y) < 18.) return; vec2 r = at(p + vec2(s, 0.)), l = at(p - vec2(s, 0.)), u = at(p + vec2(0., s)), d = at(p - vec2(0., s)); if (max(max(max(r.y, l.y), max(u.y, d.y)), a.y) < .004) return;
    vN = normalize(vec3(l.x + l.y - r.x - r.y, d.x + d.y - u.x - u.y, 2. * s)); if (uNet.w < 0. && max(c.x, c.y) < 19.4) vW.z -= .02; gl_Position = uVP * vec4(vW, 1.);
}
