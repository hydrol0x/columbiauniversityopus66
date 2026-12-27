// Snow that lies deep on lawns and beds: a skin of its own over the ground, smooth and softly rolling where nobody has been, thin at the rim, heaped along the walks where the shovels threw it (src/falling.cpp makes the map). Two nets that travel with the eye, 15 cm and 60 cm; rows of a strip, no buffers.
// PRINTS: the squares of the near net in which somebody has trodden (src/prints.cpp), on the same corners; lying.frag looks for the bottom of the prints under them.
uniform vec4 uNet; uniform sampler2D uThick; uniform vec4 uSiltR;      // uNet: origin, width of a mesh, meshes to a side (negative: the wide net, which leaves out the middle)
out vec3 vN; out float vT; out vec3 vW;
#ifdef PRINTS
layout(location = 0) in vec2 aSquare;
#endif
// height of the ground, thickness of the snow. The same sum stands in src/prints.cpp, lies(): shoes are set on it
vec2 at(vec2 p) { vec2 u = (p - uSiltR.xy) * uSiltR.zw, o = .27 * uSiltR.zw; vec3 q = .25 * (textureLod(uThick, u + o, 0.).rgb + textureLod(uThick, u - o, 0.).rgb + textureLod(uThick, u + vec2(o.x, -o.y), 0.).rgb + textureLod(uThick, u - vec2(o.x, -o.y), 0.).rgb); vec2 t = vec2(q.r + q.b, q.g); float lump = (vnoise(p * .33 + 5.) - .5) * .34 + (vnoise(p * .83) - .5) * .14; float bank = max(t.g - 1., 0.) * (1. - .75 * sat(SNOWFALL)), chunk = 1. + 1.1 * (vnoise(p * 1.9 + 31.) - .5) + .7 * (vnoise(p * 4.3 + 2.) - .5); return vec2(t.r, uFall.w * (min(t.g, 1.) * (1. + lump) + bank * chunk)); }
void main() {
    float s = uNet.z, n = abs(uNet.w);
#ifdef PRINTS
    int q = gl_VertexID / 6, e = gl_VertexID % 6; ivec2 c0 = ivec2(aSquare) * 4 + ivec2(q & 3, q >> 2) + ivec2(e == 1 || e == 3 || e == 4 ? 1 : 0, e == 2 || e == 4 || e == 5 ? 1 : 0);
#else
    ivec2 c0 = ivec2(round(uNet.xy / s)) + ivec2(gl_VertexID >> 1, gl_InstanceID + (gl_VertexID & 1)) - int(n * .5);
#endif
    vec2 p = s * vec2(c0); vec2 a = at(p); vN = vec3(0., 0., 1.); vT = a.y; vW = vec3(p, a.x + a.y); gl_Position = uVP * vec4(p, a.x - 4., 1.); vec2 c = abs(p - uNet.xy);      // nothing lies here: under the ground
    vec2 m = (p - uSiltR.xy) * uSiltR.zw; if (any(lessThan(m, vec2(.001))) || any(greaterThan(m, vec2(.999)))) { vT = 0.; return; }      // outside the map its last row would be stretched over whatever stands there
    if (uNet.w < 0. && max(c.x, c.y) < 18.) return; vec2 r = at(p + vec2(s, 0.)), l = at(p - vec2(s, 0.)), u = at(p + vec2(0., s)), d = at(p - vec2(0., s)); if (max(max(max(r.y, l.y), max(u.y, d.y)), a.y) < .004) return;
    vN = normalize(vec3(l.x + l.y - r.x - r.y, d.x + d.y - u.x - u.y, 2. * s)); if (uNet.w < 0. && max(c.x, c.y) < 19.4) vW.z -= .02; gl_Position = seat(vW, 0.);
}
