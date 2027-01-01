// One slice of the volume of bounce light for this moment: the four nearest places of the sun, the sky and the lamps, each baked at strength one, added up in the strengths they have now. The lean of each part counts by its brightness.
in vec2 vUV; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
uniform sampler3D uB0, uB1, uB2, uB3, uD0, uD1, uD2, uD3, uBS, uDS, uBL, uDL, uLeaves /* canopy.cpp: colour that leaves overhead add, share of the bounce that is left under them */; uniform vec4 uShare; uniform vec3 uSunC, uSkyC, uLampC, uFit; uniform vec2 uLampFit /* the lamps may lie in coarser cells, which reach a little farther */; uniform float uSlice; uniform sampler2D uHgt; uniform vec4 uMap /* heights of ground and roofs (mirror.cpp): corner, 1 / size */; uniform vec3 uOrg, uSize, uToSun; uniform float uLit; uniform sampler3D uDeck; uniform vec3 uDeckLo, uDeckInv; /* under the bridge over Amsterdam Avenue: how much more or less sun is thrown back there now than in the four stored places together (underpass.cpp) */
// Share of the crowns round W that stand in the sun and not in the shade of a house: four spots among the leaves, each looked at along the way to the sun.
float crownLit(vec3 W) {
    if (uToSun.z <= 0. || uMap.z <= 0.) return 1.; float h = max(length(uToSun.xy), .05), up = uToSun.z / h, s = 0.; vec2 e = uToSun.xy / h;
    for (int k = 0; k < 4; k++) { vec3 p = W + vec3(float(k & 1) * 8. - 4., float(k >> 1) * 8. - 4., 5. + 2. * float(k)); float open = 1., r = 1.5; for (int i = 0; i < 13; i++) { r *= 1.42; open = min(open, clamp((p.z + up * r - textureLod(uHgt, (p.xy + e * r - uMap.xy) * uMap.zw, 0.).r) / (.6 + .06 * r) + .5, 0., 1.)); } s += open * .25; }
    return s;
}
void main() {
    vec3 q = vec3(vUV, uSlice), p = min(q * uFit, vec3(1)), B = vec3(0), D = vec3(0), b; float L = 0., l; const vec3 W = vec3(.2126, .7152, .0722);
#define ADD(T, U, at, c) b = texture(T, at).rgb * (c); l = dot(b, W); B += b; D += (texture(U, at).rgb * 4. - 2.) * l; L += l;
    // The sun's part lies in layers three metres high: a place close under a roof took a share of the layer over it, ten to twenty times as bright. The lawn and the brick of the deck across Amsterdam Avenue shone green and red through its concrete.
    if (uMap.z > 0.) { vec3 at = uOrg + q * uSize; float h = textureLod(uHgt, (at.xy - uMap.xy) * uMap.zw, 0.).r, n = float(textureSize(uB0, 0).z), top = (max(floor((h - uOrg.z) * uFit.z / uSize.z * n - .5), 0.) + .5) / n; p.z = mix(p.z, min(p.z, top), smoothstep(.6, 1.2, h - at.z)); }
    ADD(uB0, uD0, p, uSunC * uShare.x) ADD(uB1, uD1, p, uSunC * uShare.y) ADD(uB2, uD2, p, uSunC * uShare.z) ADD(uB3, uD3, p, uSunC * uShare.w)
    { vec3 at = (uOrg + q * uSize - uDeckLo) * uDeckInv; if (min(at.x, min(at.y, at.z)) > 0. && max(at.x, max(at.y, at.z)) < 1. && uOrg.z + q.z * uSize.z < 47.7) { float k = textureLod(uDeck, at, 0.).r; B *= k; D *= k; L *= k; } }
    ADD(uBS, uDS, q, uSkyC) ADD(uBL, uDL, vec3(q.xy * uLampFit, q.z), uLampC)
    vec4 c = texture(uLeaves, q); B *= c.a; D *= c.a; L *= c.a; // What the leaves send down of the sun that falls on them, by its height and only where no house shades them: traced on shaded ground under trees it was .4 to .7 of the sun's part where the crowns stood in the sun and next to none in the shade of John Jay; one number for all, .30, was wrong for both.
    b = c.rgb * c.rgb; if (b.r + b.g + b.b > 0.) b *= uSunC * (uLit < 0. ? .30 : mix(.30, uLit * uToSun.z * crownLit(uOrg + q * uSize), smoothstep(0., .06, uToSun.z))) + uSkyC * .35; l = dot(b, W); B += b; D += vec3(0., 0., 1.4) * l; L += l;
    o0 = vec4(B, 1.); o1 = vec4(L > 0. ? clamp(D / L * .25 + .5, 0., 1.) : vec3(.5), 1.);
}
