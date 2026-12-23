// One tile of a picture for the glass fronts (src/pictures.cpp): colour, slope of the surface in one byte (0: a window pane), distance
layout(location = 0) out vec4 o; layout(location = 1) out float oD; uniform sampler2D uG0, uG1, uG2, uDepth; uniform vec4 uAng; uniform vec2 uAt; uniform int uWood;
vec3 dirAt(vec2 p) { float a = uAng.x + p.x * uAng.z, e = uAng.y + p.y * uAng.w; return vec3(cos(e) * cos(a), cos(e) * sin(a), sin(e)); }
ivec2 texelOf(vec3 d) { vec4 c = uVP * vec4(uCam.xyz + d * 10., 1.); return clamp(ivec2((c.xy / c.w * .5 + .5) * uRes.xy), ivec2(0), ivec2(uRes.xy) - 1); }
void main() {
    vec2 q = gl_FragCoord.xy - uAt; vec3 d = dirAt(q); ivec2 t = texelOf(d); float z = texelFetch(uDepth, t, 0).r; vec3 f = -vec3(uView[0][2], uView[1][2], uView[2][2]);
    if (z >= 1.) { o = vec4(0., 0., 0., uWood > 0 ? 0. : 1.); oD = 30000.; return; } vec4 g1 = texelFetch(uG1, t, 0); bool pane = g1.w > .9 && g1.z < .1; float r = linZ(z) / dot(d, f); vec4 s = vec4(0);
    for (int i = 0; i < 4; i++) { ivec2 u = texelOf(dirAt(q + vec2(i & 1, i >> 1) * .5 - .25)); float y = texelFetch(uDepth, u, 0).r; if (y >= 1.) continue; vec4 g = texelFetch(uG0, u, 0); g.rgb *= g.rgb; if (g.a <= 0.) g.rgb = min(g.rgb * .1 + texelFetch(uG2, u, 0).rgb * .5, vec3(.5)); else g.rgb *= .35 + .65 * g.a; s += vec4(g.rgb, 1.); }
    if (uWood > 0) { o = vec4(sqrt(s.rgb / max(s.a, 1.)), 1.) * s.a * .25; oD = r; return; }      // trees: how much of the texel they cover
    vec2 e = floor(g1.xy * vec2(14., 16.) + .5); o = vec4(sqrt(s.rgb / max(s.a, 1.)), pane ? 0. : (1. + e.x * 17. + e.y) / 255.); oD = r;
}
