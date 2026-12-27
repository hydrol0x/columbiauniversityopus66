// Footprints in snow (src/prints.cpp). uPrintAt: the middle of the maps, half their width in texels, 1 if there are any prints at all; uPrintS: one over the width of each layer in metres.
uniform highp sampler2DArray uPrint; uniform vec4 uPrintAt, uPrintS;
#define SNOW_WHITE vec3(.88, .895, .915)
#define PRESS(t) (.75 * min(t, .16))
float printIn(vec2 p, int l) { return textureLod(uPrint, vec3(p * uPrintS[l], float(l)), 0.).r; }
// which layer to read, as a number from 0 to 2: between two of them both are read; -1: out of reach. px: metres a pixel
float printLod(vec2 p, float px) { vec2 c = abs(p - uPrintAt.xy); vec3 e = max(c.x, c.y) * 2. * uPrintS.xyz; if (e.z > .92) return -1.; float f = max(smoothstep(.80, .92, e.x), smoothstep(.004, .012, px)); return f < 1. ? f : 1. + max(smoothstep(.80, .92, e.y), smoothstep(.02, .05, px)); }
float printAt(vec2 p, float lod) { if (lod < 0.) return 0.; int l = int(lod); float f = lod - float(l), a = printIn(p, l); return f > .01 ? mix(a, printIn(p, l + 1), f) : a; }
// the finest layer without corners between its texels (cubic B-spline), for what one sees from close by
float printSoft(vec2 p, float lod) { if (lod >= .5) return printAt(p, lod); float n = float(textureSize(uPrint, 0).x); vec2 c = p * uPrintS.x * n - .5, i = floor(c), f = c - i, f2 = f * f, f3 = f2 * f, w0 = (1. - f) * (1. - f) * (1. - f) / 6., w1 = (4. - 6. * f2 + 3. * f3) / 6., w3 = f3 / 6., w2 = 1. - w0 - w1 - w3, a = w0 + w1, b = w2 + w3, u = (i - .5 + w1 / a) / n, v = (i + 1.5 + w3 / b) / n;
    float s = mix(mix(textureLod(uPrint, vec3(v, 0.), 0.).r, textureLod(uPrint, vec3(u.x, v.y, 0.), 0.).r, a.x), mix(textureLod(uPrint, vec3(v.x, u.y, 0.), 0.).r, textureLod(uPrint, vec3(u, 0.), 0.).r, a.x), a.y); return lod > .01 ? mix(s, printIn(p, 1), lod) : s; }
float printHeight(float f, float t) { return f > 0. ? -min(f, 1.25) * PRESS(t) : max(f, -1.2) * -.15 * min(t, .10); }      // metres over the untouched top of snow t metres thick
