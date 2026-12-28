// What the small camera of the drone makes of the finished picture (src/drone.cpp, Renderer::Air): a shutter that stays open while the view rushes by, rows that are read one after the other, a very wide lens with soft
// and coloured corners, light that spreads in it, a sensor that hisses in the dark, a radio link that breaks up. Only while one looks through it; the walker's eye never comes here. KIND 0 action camera, 1 analog goggles, 2 film.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uDepth, uBloom, uWide, uLum; uniform vec4 uAir /* time the shutter is open and a row takes to be read, both as shares of a frame; how it shakes, how weak the radio is */, uAir2 /* kind, clock, sun on the picture */;
#define KIND int(uAir2.x + .5)
#ifdef HDR
vec3 lin(vec3 c) { return pow(max(c, vec3(0.)), vec3(2.2)); }
vec3 back(vec3 c) { return pow(max(c, vec3(0.)), vec3(1. / 2.2)); }
#else
vec3 lin(vec3 c) { c = pow(max(c, vec3(0.)), vec3(2.2)); return c / (1.08 - max(c.r, max(c.g, c.b))); }      // white was brighter than white: so that it draws lines and does not turn grey
vec3 back(vec3 c) { c = c * 1.08 / (1. + max(c.r, max(c.g, c.b))); return pow(max(c, vec3(0.)), vec3(1. / 2.2)); }
#endif
float hashy(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float lumi(vec3 c) { return dot(c, vec3(.2126, .7152, .0722)); }
vec2 bulge(vec2 u, float k) { vec2 p = u - .5; float a = uRes.x / uRes.y; p.x *= a; p *= (1. + k * dot(p, p)) / (1. + k * .25 * (1. + a * a)); p.x /= a; return p + .5; }
vec2 flow(vec2 u) {      // how far this place of the picture has come since the last frame
    float d = textureLod(uDepth, u, 0.).r; vec4 w = uInvVP * vec4(u * 2. - 1., d * 2. - 1., 1.), a = uPrevVP * w, b = uCurVP * w; vec2 v = (b.xy / b.w - a.xy / a.w) * .5; float l = length(v); return l > .35 ? v * .35 / l : v;
}
void main() {
    int kind = KIND; float t = uAir2.y, aspect = uRes.x / uRes.y; vec2 px = 1. / vec2(textureSize(uTex, 0)), at = vUV; float weak = uAir.w;
    if (kind == 1) { float row = floor(at.y * 480.); at.x += (hashy(vec2(row, floor(t * 60.))) - .5) * (.0006 + .030 * weak * weak) + weak * .05 * step(.93, hashy(vec2(floor(at.y * 14. + t * 3.), floor(t * 11.)))) * (hashy(vec2(floor(t * 30.), 3.)) - .5); }      // rows out of step
    else if (weak > .3) { vec2 b = floor(at * vec2(aspect, 1.) * 34.); if (hashy(b + floor(t * 9.) * 7.) < (weak - .3) * .75) at = (b + .5) / 34. / vec2(aspect, 1.) + (at - (b + .5) / 34. / vec2(aspect, 1.)) * .12; }      // blocks that did not arrive
    vec2 uv = bulge(at, kind == 0 ? .42 : kind == 1 ? .34 : .10);
    float shake = uAir.z; uv += shake * vec2(sin(at.y * 23. + t * 171.) + .5 * sin(at.y * 51. - t * 263.), .7 * sin(at.y * 19. - t * 197.)) * .0011;      // the frame trembles while the rows are read: everything wobbles
    vec2 v = flow(uv); uv += v * (at.y - .5) * uAir.y; vec2 away = (at - .5) * vec2(aspect, 1.); float edge = dot(away, away), jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))) + fract(t * 7.) * 5.588238); jit = fract(jit + .5 * hashy(gl_FragCoord.xy + fract(t * 3.) * 311.));
    vec2 path = v * uAir.x, colour = (at - .5) * edge * (kind == 0 ? .0042 : kind == 1 ? .0075 : .0030); float soft = (kind == 0 ? 1.3 : kind == 1 ? 2.2 : 1.6) * smoothstep(.12, .95, edge) * uRes.y / 1080. + (kind == 1 ? .55 * uRes.y / 1080. : 0.);
    float rush = smoothstep(3., 12., length(path * uRes.xy));      // in a rush no fringe of colour is left to see, and with few looks it came out as speckles
    int N = int(clamp(length(path * uRes.xy) * .30, 12., 36.)) /* more looks along a longer way */; vec3 c = vec3(0.), sum = vec3(0.); for (int i = 0; i < N; i++) {
        float s = (float(i) + jit) / float(N) - .5, q = fract((float(i) + .5) * .6180340) * 2. - 1., a = float(i) * 2.399963; vec2 u = uv + path * s + colour * q * (1. - rush) + vec2(cos(a), sin(a)) * sqrt((float(i) + .5) / float(N)) * soft * px;
        vec3 w = vec3(smoothstep(-.35, .9, q), 1. - abs(q) * .8, smoothstep(.35, -.9, q)) + .02; w = mix(w, vec3(.5), rush); c += lin(textureLod(uTex, clamp(u, px, 1. - px), 0.).rgb) * w; sum += w; }
    c /= sum;
    float lm = texelFetch(uLum, ivec2(0), 0).r, ev = exp2(-lm) * .27, dark = smoothstep(.2, -4.2, lm);
    vec3 near = textureLod(uBloom, uv, 0.).rgb * ev, wide = textureLod(uWide, uv, 0.).rgb * ev;
    {   // light inside the lens: a veil round what burns out, ghosts on the other side of the middle, and smears of a thumb that light up in it
        c += max(wide - 1.2, vec3(0.)) * vec3(1., .97, .92) * (kind == 2 ? .030 : .030) + (kind == 2 ? vec3(1., .30, .10) * max(lumi(near) - 1.1, 0.) * .10 : vec3(0.));
        vec2 m = .5 - uv; vec3 g = max(textureLod(uWide, .5 + m * .62, 0.).rgb * ev - 5., vec3(0.)) * vec3(.30, .62, 1.) + max(textureLod(uWide, .5 + m * 1.35, 0.).rgb * ev - 5., vec3(0.)) * vec3(1., .55, .28) * .6 + max(textureLod(uWide, .5 - m * .45, 0.).rgb * ev - 5., vec3(0.)) * vec3(.45, 1., .62) * .5; c += min(g * .010, vec3(.22));
        vec2 p = at * vec2(aspect, 1.); float smear = vnoise(p * vec2(3., 9.) + 7.) * vnoise(p * 2.3 + 31.) + .35 * smoothstep(.76, .9, vnoise(p * 21. + 3.)); c += wide * smear * smoothstep(.8, 3.5, lumi(wide)) * .045; }
    c *= 1. / pow(1. + edge * (kind == 0 ? .30 : kind == 1 ? .42 : .22), 2.);      // less light reaches the corners
    c = back(c); float l = lumi(c);
    if (kind == 0) { c = mix(vec3(l), c, 1.07); c += vec3(-.008, .004, .012) * (1. - smoothstep(.0, .55, l)); }
    else if (kind == 1) { c = mix(vec3(l), c, .74) * vec3(.97, 1.03, .96) * .94 + .035; }
    else { c = mix(vec3(l), c, .92); c += mix(vec3(-.012, .006, .022), vec3(.030, .010, -.030), smoothstep(.12, .78, l)); c = c * .955 + .022; }
    {   // the sensor: grain that belongs to the pixels of the camera and not of the screen, stronger in the shade and at night, with blotches of colour
        float size = max(1., uRes.y / (kind == 1 ? 520. : 1100.)); vec2 g = floor(gl_FragCoord.xy / size), f = vec2(fract(t * 13.7) * 311., fract(t * 9.1) * 173.); float n = hashy(g + f) + hashy(g + f + 91.7) - 1.; vec2 h = floor(gl_FragCoord.xy / (size * 3.)); vec3 k = vec3(hashy(h + f), hashy(h + f + 37.), hashy(h + f + 71.)) - .5; k -= lumi(k);
        float shade = mix(1., .30, smoothstep(.05, .85, l)), much = (kind == 0 ? .020 : kind == 1 ? .050 : .034) + dark * (kind == 2 ? .055 : .075); c += (n * much + k * much * (kind == 2 ? .35 : .55 + dark)) * shade; }
    if (kind == 1) { float r = at.y * 480.; c *= .955 + .045 * cos(r * 6.2831853); c = mix(c, vec3(hashy(floor(gl_FragCoord.xy / vec2(max(2., uRes.y / 260.), max(1., uRes.y / 480.))) + fract(t * 5.3) * 997.)), min(.012 + weak * weak * .75, .8)); c += .018 * smoothstep(.985, 1., sin(at.y * 5. - t * 1.7)); }
#ifdef HDR
    o = vec4(max(c, vec3(0.)), 1.);
#else
    o = vec4(clamp(c, 0., 1.), 1.);
#endif
}
