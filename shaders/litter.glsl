// What the trees have dropped: autumn leaves, and petals in spring. Renderer::layLitter (src/seasons.cpp) keeps a map of the campus for the day that is shown: the colour of a leaf that lies there (lowest bits of red and
// green: its shape) and how much of the ground is covered. Near by single leaves are drawn, farther away only what they add to the colour.
uniform sampler2D uLitter; uniform vec4 uLitterR;      // corner of the map, 1 / its size; w 0: nothing lies about
float lying(vec2 p) { if (uLitterR.w <= 0.) return 0.; vec2 u = (p - uLitterR.xy) * uLitterR.zw; return any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.))) ? 0. : textureLod(uLitter, u, 0.).a; }
float drift(vec2 p, float d) { return 1. - pow(1. - min(d, .97), .30 + 1.4 * (.6 * vnoise(p * .55 + 3.) + .4 * vnoise(p * 2.3))); }      // the wind sweeps them together
float heaps(vec2 p, float px) { return mix(1.9 * smoothstep(.38, .70, .6 * vnoise(p * 6.7 + 11.) + .4 * vnoise(p * 2.9)), .90, smoothstep(.10, .35, px)); }      // leaves too far off to be drawn singly still lie in handfuls, not as a coat of paint; mean .9
// share: how many stay on this ground; seen: how many of them one sees (on a lawn most are sunk between the blades)
void fallen(vec3 P, vec3 gN, float px, float share, float seen, inout vec3 alb, inout vec3 N, inout float rough, inout float ao) {
    float d = lying(P.xy) * share; if (d < .004) return; vec2 u = (P.xy - uLitterR.xy) * uLitterR.zw; vec3 mean = pow(textureLod(uLitter, u, 0.).rgb, vec3(2.2));
    d = drift(P.xy, d) * seen;
    float far = smoothstep(.012, .040, px); if (far > 0.) { vec2 b2 = mod(floor(texelFetch(uLitter, ivec2(u * vec2(textureSize(uLitter, 0))), 0).rg * 255. + .5), 2.); float k = min(.92, d * far * .82 * heaps(P.xy, px)) * (1. - .55 * b2.x * b2.y); /* petals soon wither and leave the ground to be seen */ alb = mix(alb, mix(mean * .46 + vec3(.028, .015, .007), mean * .56, b2.x * b2.y), k); N = normalize(mix(N, gN, k)); rough = mix(rough, .75, k); } if (far >= 1.) return;
    const float S = .135; float p = (1. - pow(1. - d, .3333)) / .24; vec2 siz = vec2(textureSize(uLitter, 0));
    for (int k = 0; k < 3; k++) {
        float a = float(k) * 1.13 + .4, ca = cos(a), sa = sin(a); vec2 q = mat2(ca, sa, -sa, ca) * P.xy / S + float(k) * vec2(17.3, 5.9), c = floor(q); vec2 h = hash22(c + float(k) * 61.); if (hash12(c + 7.7 + float(k) * 13.) > p) continue;
        vec4 t = texelFetch(uLitter, ivec2(clamp((u + (h - .5) * 2.4 * uLitterR.zw) * siz, vec2(0.), siz - 1.)), 0); if (t.a < .004) t = vec4(sqrt(sqrt(mean)), 1.); vec2 bits = mod(floor(t.rg * 255. + .5), 2.); float h3 = hash12(c + 31. + float(k) * 5.);
        float petal = bits.x * bits.y, L = (petal > .5 ? .16 : bits.y > .5 ? .27 : .36) * (.72 + .5 * h3); vec2 e = q - c - .5 - (h - .5) * (1. - 2. * L) * .9; a = h.x * 40.; e = mat2(cos(a), sin(a), -sin(a), cos(a)) * e / L;      // half a leaf long is 1
        e.y += (h3 - .5) * .7 * (e.x * e.x - .3); float r = length(e), th = atan(e.y, e.x), x1 = clamp(e.x, -1., 1.), out1;      // bent a little to one side; out1: how far outside the outline, in half lengths
        if (petal > .5) out1 = length(e * vec2(1., 1.25)) - .9; else if (bits.x > .5) out1 = r - (.52 + .48 * pow(abs(cos(th * 2.5)), .8)) * (.84 + .18 * cos(th)); else out1 = max((abs(e.y) - (bits.y > .5 ? .26 : .46) * pow(1. - x1 * x1, .75) * (1. - .30 * x1)) * .85, abs(e.x) - 1.);
        float aa = px / (S * L) * .7 + .02, in1 = smoothstep(aa, -aa, out1) * (1. - far), shade = smoothstep(.32, .0, out1) * (1. - in1) * (1. - far); alb *= 1. - .45 * shade; if (in1 <= 0.) continue;
        vec3 col = pow(t.rgb, vec3(2.2)) * (.34 + .50 * hash12(c + 11.)); if (petal < .5) { float old = hash12(c + 91.); col = mix(col, vec3(.13, .070, .034) * (.6 + h3), smoothstep(.55, .95, old) * .85); col *= mix(1., .62, smoothstep(-.22, .0, out1) * (.4 + .6 * h.y)) * (1. + .35 * exp(-abs(e.y) * 26.)) * (.88 + .24 * vnoise(e * 3. + h * 40.)); }
        vec2 tl = (hash22(c + 47.) - .5) * .9 - vec2(e.x * (.2 + .7 * h.y), sign(e.y) * .34 + e.y * .4) * (petal > .5 ? .3 : 1.); a = -float(k) * 1.13 - .4 - h.x * 40.; tl = mat2(cos(a), sin(a), -sin(a), cos(a)) * tl; alb = mix(alb, col, in1); N = normalize(mix(N, normalize(gN + vec3(tl, 0.)), in1)); rough = mix(rough, mix(.62, .30, WET), in1); ao = mix(ao, 1., in1 * .5);
    }
}
