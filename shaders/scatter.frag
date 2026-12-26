in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uG0, uG1; uniform vec2 uDir; uniform vec4 uK[13], uBox; uniform float uLast;
// Light that has gone into skin comes out again some millimetres away, red the farthest (src/skin.cpp). Two passes over the diffuse light alone, across and down (Jimenez and others 2015, Separable Subsurface Scattering); uTex: the light, and in alpha the distance from the eye, 0 where there is no skin near by.
// uK: share of red, green and blue, and the way in millimetres. A sample that lies nearer or farther than this place is as much farther away on the skin: the depth counts like a way across, nothing runs over from the cheek on to the hand behind it; nor between skins that look away from one another: upper and lower lip lie equally far, and the line between them glowed
void main() {
    vec4 c = texelFetch(uTex, ivec2(gl_FragCoord.xy), 0); if (c.a <= 0.) { o = vec4(0.); return; }
    vec2 mm = uDir * vec2(uProj[0][0], uProj[1][1]) * (.0005 / c.a); vec3 s = c.rgb * uK[0].rgb, N = octDec(texelFetch(uG1, ivec2(gl_FragCoord.xy), 0).xy);
    for (int i = 1; i < 13; i++) for (float g = -1.; g < 2.; g += 2.) { vec2 at = vUV + mm * (g * uK[i].w); vec4 t = textureLod(uTex, at, 0.); float z = (t.a - c.a) * 1000.; z = z * z; float same = smoothstep(-.45, .25, dot(N, octDec(textureLod(uG1, at, 0.).xy))); bool in_ = all(greaterThan(at, uBox.xy)) && all(lessThan(at, uBox.zw)); s += uK[i].rgb * mix(c.rgb, t.rgb, t.a > 0. && in_ ? exp(-z / vec3(14., 4., 2.)) * same : vec3(0.)); }
    o = uLast > 0. ? vec4(s * max(texelFetch(uG0, ivec2(gl_FragCoord.xy), 0).rgb, .02), 0.) : vec4(s, c.a);      // the other half of the colour of the skin (light.frag), so that pores and freckles stay sharp
}
