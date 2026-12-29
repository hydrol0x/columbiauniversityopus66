// What the small camera of the drone makes of the finished picture (src/drone.cpp, Renderer::Air): a shutter that stays open while the view rushes by, rows that are read one after the other, a very wide lens with soft
// and coloured corners, light that spreads in it, a sensor that hisses in the dark, a radio link that breaks up as the real ones do. Only while one looks through it; the walker's eye never comes here. KIND 0 action camera, 1 analog goggles, 2 film.
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uDepth, uBloom, uWide, uLum, uOsd /* what the flight controller writes into it (src/osd.h) */; uniform vec4 uAir /* time the shutter is open and a row takes to be read, both as shares of a frame; how it shakes, how weak the radio is */, uAir2 /* kind, clock, 1: the last picture stands still, 1: there is something written */;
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
    // The radio. An analog link hides the picture little by little under snow and loses its hold on the rows; the picture beneath goes on moving to the end. A digital one never shows snow: it is given fewer and fewer bits,
    // so that all fine and faint things melt into flat blocks, first at the rim, while strong edges stay; strips that did not arrive stand still while the rest moves on, and then the whole picture stands (drone.cpp). (docs/TECHNICAL.md)
    float band = 0., snow = 0., K = 0.; vec3 blk = vec3(0.); float lens = kind == 0 ? .42 : kind == 1 ? .34 : .10;
    float row = floor(at.y * 480.), fld = floor(t * 60.) * 7.13, torn = 0.;
    if (kind == 1) {      // the receiver looks for the beginning of every row in the noise and misses it: single rows, then whole bands of them, stand too far left or right (recordings of 28 December: ends of a fence drawn out into teeth)
        band = vnoise(vec2(at.y * 5. - t * 1.3, t * 11.)) * .65 + vnoise(vec2(at.y * 23., t * 19.)) * .35; snow = smoothstep(.86, 1., weak) * sat(.25 + 1.1 * band); torn = smoothstep(.62 - .22 * weak, .80, vnoise(vec2(at.y * 4.2 + 11., t * 3.1))) * smoothstep(.25, .85, weak);
        float hold = smoothstep(.80, 1., weak); at.x += (hashy(vec2(row, fld)) - .5) * (.0008 + .0012 * weak + .010 * torn * weak + .012 * snow * snow) + (hashy(vec2(floor(row / 4. + hashy(vec2(fld, 3.))), fld + 5.)) - .5) * .030 * torn * weak + torn * weak * (vnoise(vec2(at.y * 60., t * 13.)) - .5) * .045 + hold * (vnoise(vec2(at.y * 7., t * 9.)) - .5) * .05 * snow + (.004 + .05 * hold) * exp(-(1. - at.y) * 30.) * (vnoise(vec2(t * 5., 3.)) - .3);
        float slip = smoothstep(.90, .985, weak) * step(.70, vnoise(vec2(t * 1.7, 9.))); at.y = fract(at.y + slip * fract(t * .9)); }      // and at the very end the picture rolls
    vec2 stale = vec2(0.); if (kind != 1 && weak > .06) {
        vec2 A = vec2(aspect, 1.) * 1080.; float outer = smoothstep(.02, .55, dot((at - .5) * vec2(aspect, 1.), (at - .5) * vec2(aspect, 1.))), tick = floor(t * 9.); vec2 mb = floor(at * A / 64.); float len = 3. + floor(9. * hashy(vec2(mb.y, tick))), run = floor(mb.x / len);
        if (uAir2.z < .5 && hashy(vec2(mb.y * 7.3 + run, tick)) < smoothstep(.30, 1., weak) * .30) { stale = flow(bulge((mb + .5) * 64. / A, lens)) * (1. + 4. * hashy(vec2(mb.y + run * 3., tick + 5.))) * weak; stale *= min(1., .035 / max(length(stale), 1e-5)); }      // what stood here some pictures ago is now where it has moved to since
        vec2 soft_ = (vec2(hashy(gl_FragCoord.xy + 3.), hashy(gl_FragCoord.yx + 59.)) - .5) * 3.2 / A;      // the edges of the blocks are smoothed over by the decoder
        float tol = .010 + .17 * weak * weak * (1. + 1.6 * outer); for (int k = 0; k < 4; k++) {
            float S = 64. / float(1 << k); vec2 cell = floor((at + soft_) * A / S), f = fract((at + soft_) * A / S); vec3 q[4]; float lo = 9., hi = 0.; for (int i = 0; i < 4; i++) { q[i] = min(textureLod(uTex, clamp(bulge((cell + .25 + .5 * vec2(float(i & 1), float(i >> 1))) * S / A, lens) + stale, px, 1. - px), 0.).rgb, vec3(4.)); float y = lumi(q[i]); lo = min(lo, y); hi = max(hi, y); }
            bool last = k == 3; if (!last && hi - lo > tol * (1. + .9 * float(k))) continue;
            vec2 g = clamp(f * 2. - .5, vec2(0.), vec2(1.)); g = mix(g, vec2(.5), step(.72, hashy(cell + 17.)) * smoothstep(.4, .9, weak)); blk = mix(mix(q[0], q[1], g.x), mix(q[2], q[3], g.x), g.y); K = last ? smoothstep(.12, .50, weak * (1. + .5 * outer)) : 1.;
            float y = lumi(blk), st = .012 + .040 * weak * weak; vec2 cb = (blk.rb - y); cb = mix(cb, floor(cb / (st * 1.6) + .5 + (hashy(cell + float(k) * 31. + tick) - .5) * .5) * st * 1.6, smoothstep(.15, .5, weak)); y = floor(y / (st * .5) + .5) * st * .5; blk = max(vec3(y + cb.x, y - (cb.x * .2126 + cb.y * .0722) / .7152, y + cb.y), vec3(0.)); break; } }      // few steps of light and fewer of colour are left
    vec2 uv = bulge(at, lens) + stale;
    float shake = uAir.z; uv += shake * vec2(sin(at.y * 23. + t * 171.) + .5 * sin(at.y * 51. - t * 263.), .7 * sin(at.y * 19. - t * 197.)) * .0011;      // the frame trembles while the rows are read: everything wobbles
    vec2 v = uAir2.z > .5 ? vec2(0.) : flow(uv); uv += v * (at.y - .5) * uAir.y; vec2 away = (at - .5) * vec2(aspect, 1.); float edge = dot(away, away), jit = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))) + fract(t * 7.) * 5.588238); jit = fract(jit + .5 * hashy(gl_FragCoord.xy + fract(t * 3.) * 311.));
    vec2 path = v * uAir.x, colour = (at - .5) * edge * (kind == 0 ? .0042 : kind == 1 ? .0075 : .0030); float soft = (kind == 0 ? 1.3 : kind == 1 ? 2.2 : 1.6) * smoothstep(.12, .95, edge) * uRes.y / 1080. + (kind == 1 ? .55 * uRes.y / 1080. : 0.);
    float rush = smoothstep(3., 12., length(path * uRes.xy));      // in a rush no fringe of colour is left to see, and with few looks it came out as speckles
    int N = int(clamp(length(path * uRes.xy) * .30, 12., 36.)) /* more looks along a longer way */; vec3 c = vec3(0.), sum = vec3(0.); for (int i = 0; i < N; i++) {
        float s = (float(i) + jit) / float(N) - .5, q = fract((float(i) + .5) * .6180340) * 2. - 1., a = float(i) * 2.399963; vec2 u = uv + path * s + vec2(kind == 1 ? (fract((float(i) + .5) * .7548777 + jit) + fract((float(i) + .5) * .5698403) - 1.) * (.0046 + .0050 * weak) : 0., kind == 1 ? (fract((float(i) + .5) * .3819660 + jit) - .5) * (.0034 + .0034 * weak) : 0.) + colour * q * (1. - rush) + vec2(cos(a), sin(a)) * sqrt((float(i) + .5) / float(N)) * soft * px;
        vec3 w = vec3(smoothstep(-.35, .9, q), 1. - abs(q) * .8, smoothstep(.35, -.9, q)) + .02; w = mix(w, vec3(.5), rush); c += lin(textureLod(uTex, clamp(u, px, 1. - px), 0.).rgb) * w; sum += w; }
    c /= sum; if (K > 0.) c = mix(c, lin(blk), K);
    if (kind == 1 && weak > .1) c = mix(c, c + lin(textureLod(uTex, clamp(uv - vec2(.021, 0.), px, 1. - px), 0.).rgb) * .30, smoothstep(.25, .7, weak) * smoothstep(.42, .75, vnoise(vec2(t * 2.3, 31.))));      // the same picture once more, by way of a wall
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
        float shade = mix(1., .30, smoothstep(.05, .85, l)), much = (kind == 0 ? .020 : kind == 1 ? .022 : .034) + dark * (kind == 2 ? .055 : .075); much *= 1. - .85 * K; c += (n * much + k * much * (kind == 2 ? .35 : .55 + dark)) * shade; }
    if (kind == 1) {      // One wire for light and colour. The light has some 450 dots to a row, the colour rides on a fine wave upon it and has about 80; the receiver tells them apart badly and drops the colour first.
        vec2 q = vec2(at.x, 1. - at.y); float cols = 720., x = at.x * cols, y = lumi(c); vec3 cw = vec3(0.); for (int i = 0; i < 9; i++) cw += textureLod(uTex, clamp(uv + vec2((float(i) - 5.2) * .0030, (float(i & 1) - .5) * .003), px, 1. - px), 0.).rgb; cw /= 9.; vec2 hue = vec2(cw.r - lumi(cw), cw.b - lumi(cw)) * 1.02;
        if (uAir2.w > .5) {      // its letters were written in before it was sent: strokes that are too short for a bad link are not there any more
            vec2 d = vec2(.0013, 0.); vec3 w = vec3(textureLod(uOsd, q - d, 0.).r, textureLod(uOsd, q, 0.).r, textureLod(uOsd, q + d, 0.).r); vec3 on = smoothstep(vec3(.10), vec3(.42), w), lit = smoothstep(vec3(.55), vec3(.92), w); float a = dot(on, vec3(.25, .5, .25)), l1 = dot(lit, vec3(.25, .5, .25));
            float lost = smoothstep(.30, .85, weak) * smoothstep(.30, .62, vnoise(vec2(x * .11 + fld, row * .35 + fld * 3.)) + .25 * hashy(vec2(row, fld + 9.)) * weak); a *= 1. - .92 * lost; y = mix(y, .03 + .93 * l1, a); float steep = (lit.z - lit.x) * (1. - lost); hue *= 1. - a; hue += steep * .34 * vec2(cos(at.x * 1130. + row * 3.14159 + fld * 2.1), sin(at.x * 1130. + row * 3.14159 + fld * 2.1)); }      // steep edges are taken for colour: they get coloured rims
        // of the colour only what is strong gets through: a lawn stays green, a red car red, all the rest is grey
        float deep = length(hue), gate = smoothstep(.02, .50, weak) * .44 * (.50 + 1.0 * vnoise(vec2(at.x * 2.1 + t * .3, at.y * 3.4 - t * .5))); hue *= max(0., deep - gate * .42) / max(deep, 1e-4) * mix(.80, 1.10, smoothstep(.1, .4, weak)) * (1. - smoothstep(.80, 1., weak) * .8);
        hue += (vec2(vnoise(vec2(at.x * 3. + t * .7, at.y * 2.)), vnoise(vec2(at.x * 2. + 40., at.y * 3. - t * .6))) - vec2(.50, .46)) * vec2(-.05, .05) * smoothstep(.15, .7, weak);
        // noise in the colour: short dashes of blue, green and violet along the rows, denser in some bands, and now and then a whole row full of them
        for (int j = 0; j < 2; j++) { float two = floor(row / (j == 0 ? 2. : 3.)), w = mix(14., 40., hashy(vec2(two, fld + 5. + float(j) * 31.))), ph = at.x * w + 60. * hashy(vec2(two, fld + 6. + float(j) * 17.)), id = floor(ph), f = fract(ph); vec2 key = vec2(id, two + fld + float(j) * 91.); float full = step(1. - .045 * smoothstep(.1, .6, weak), hashy(vec2(two, fld + 77.))), much = .003 + .10 * pow(weak, 1.25) * (.1 + 2.2 * band * band) + .50 * full;
            if (hashy(key) < much) { float a = hashy(key + 13.) * 6.2831853, s = smoothstep(0., .25, f) * smoothstep(1., .55, f); vec2 k = vec2(cos(a) * .7 - .22, sin(a) * .75 + .30); hue += k * s * (.10 + .30 * weak + .22 * full * weak) * (.4 + .8 * hashy(key + 29.)); y += (hashy(key + 41.) - .5) * .06 * weak * s; } }
        // where an echo swallows the wave for some rows, a flat strip of one colour stands, mostly at the sides
        { float g = floor(row / 9.), g2 = floor(t * 14.); float h = hashy(vec2(g, g2 + 3.)); if (h < .11 * smoothstep(.48, .85, weak)) { float len = .06 + .30 * hashy(vec2(g, g2 + 8.)), thin = 1.5 + 8. * hashy(vec2(g, g2 + 21.)) * hashy(vec2(g, g2 + 22.)), e = hashy(vec2(g, g2 + 12.)) < .6 ? at.x : 1. - at.x, in_ = smoothstep(len, len * .55, e) * step(mod(row, 9.), thin); float c3 = hashy(vec2(g, g2 + 30.)); vec2 k = c3 < .72 ? vec2(-.10 + .25 * e / len, .72 - .35 * e / len) : vec2(-.42, -.30); hue = mix(hue, k, in_); y = mix(y, c3 < .72 ? .24 : .55, in_ * .85); } }
        // sparks: the noise breaks through for the length of a dot, hard white or black, many of them in the same row
        { float hard = step(1. - .055 * weak * (.4 + band), hashy(vec2(floor(row / 2.), fld + 44.))), n = 95. + 70. * hashy(vec2(row, fld + 45.)), ph = at.x * n + 9. * hashy(vec2(floor(row / 2.), fld + 46.)); vec2 key = vec2(floor(ph), floor(row / 2.) + fld + 200.); float s = step(hashy(key), .0001 + .0045 * weak * weak * (.1 + 2.4 * band * band) + hard * (.03 + .14 * weak)) * smoothstep(0., .2, fract(ph)) * smoothstep(1., .6, fract(ph)); float kind_ = hashy(key + 7.); y = mix(y, kind_ < .62 ? .98 : kind_ < .84 ? .03 : .6, s * .92); hue += s * step(.80, kind_) * (vec2(hashy(key + 8.), hashy(key + 9.)) - .5) * 1.1; }
        float grain = hashy(vec2(floor(x * .5), row + fld)) + hashy(vec2(floor(x * .5 + 2.), row + fld + 7.)) - 1.; y += grain * (.012 + .030 * weak) * (1. - .4 * y) * mix(.45, 1., smoothstep(.02, .30, y)); y = mix(y, .40, .30 * smoothstep(.35, .9, weak)); y *= .992 + .008 * cos(at.y * 480. * 6.2831853);
        c = vec3(y + hue.x, y - (hue.x * .2126 + hue.y * .0722) / .7152, y + hue.y);
        // the end: nothing but snow, for the receiver takes noise for a picture
        if (snow > 0.) { float w0 = 90. + 190. * hashy(vec2(row, fld + 1.)), xs = at.x * w0 + 40. * hashy(vec2(row, fld + 2.)); vec2 id = vec2(floor(xs), row + fld); float put = step(1. - .97 * pow(snow, 1.35), hashy(id)), v0 = hashy(id + 41.); vec2 cid = vec2(floor(at.x * 120. + 9. * hashy(vec2(floor(row * .5), fld))), floor(row * .5) + fld); vec3 tint = vec3(hashy(cid + 3.), hashy(cid + 57.), hashy(cid + 113.)); tint -= lumi(tint); c = mix(c, max(vec3(mix(v0, step(.5, v0), .30)) * .85 + tint * .50, vec3(0.)), put * (.45 + .5 * snow)); }
        c *= smoothstep(0., .006, at.y) * smoothstep(1., .994, at.y) * smoothstep(0., .003, vUV.x) * smoothstep(1., .997, vUV.x); }
    else if (uAir2.w > .5) { float w = textureLod(uOsd, vec2(vUV.x, 1. - vUV.y), 0.).r; c = mix(c, vec3(.96) * smoothstep(.55, .85, w), smoothstep(.12, .45, w) * mix(.72, 1., smoothstep(.55, .85, w))); }      // a digital link draws its letters in the goggles: they stay sharp whatever happens to the picture
#ifdef HDR
    o = vec4(max(c, vec3(0.)), 1.);
#else
    o = vec4(clamp(c, 0., 1.), 1.);
#endif
}
