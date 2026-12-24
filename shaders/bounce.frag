// One slice of the volume of bounce light for this moment: the four nearest places of the sun, the sky and the lamps, each baked at strength one, added up in the strengths they have now. The lean of each part counts by its brightness.
in vec2 vUV; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
uniform sampler3D uB0, uB1, uB2, uB3, uD0, uD1, uD2, uD3, uBS, uDS, uBL, uDL, uLeaves /* canopy.cpp: colour that leaves overhead add, share of the bounce that is left under them */; uniform vec4 uShare; uniform vec3 uSunC, uSkyC, uLampC, uFit; uniform float uSlice;
void main() {
    vec3 q = vec3(vUV, uSlice), p = min(q * uFit, vec3(1)), B = vec3(0), D = vec3(0), b; float L = 0., l; const vec3 W = vec3(.2126, .7152, .0722);
#define ADD(T, U, at, c) b = texture(T, at).rgb * (c); l = dot(b, W); B += b; D += (texture(U, at).rgb * 4. - 2.) * l; L += l;
    ADD(uB0, uD0, p, uSunC * uShare.x) ADD(uB1, uD1, p, uSunC * uShare.y) ADD(uB2, uD2, p, uSunC * uShare.z) ADD(uB3, uD3, p, uSunC * uShare.w) ADD(uBS, uDS, q, uSkyC) ADD(uBL, uDL, q, uLampC)
    vec4 c = texture(uLeaves, q); B *= c.a; D *= c.a; L *= c.a; b = c.rgb * c.rgb * (uSunC * .30 + uSkyC * .35); l = dot(b, W); B += b; D += vec3(0., 0., 1.4) * l; L += l;
    o0 = vec4(B, 1.); o1 = vec4(L > 0. ? clamp(D / L * .25 + .5, 0., 1.) : vec3(.5), 1.);
}
