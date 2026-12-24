// Rain and snow on every surface (drawn only while something is wet or white): changes colour, slope and gloss before the light is worked out.
//   wet     what is rough and porous turns darker and deeper in colour, for light that has entered it is thrown back by the film and passes the pigment again; what is smooth only gets its film of water.
//           Walls are wet where the wind drives the rain against them and at the foot, where drops spring up from the paving; under roofs all stays dry.
//   puddles in the true hollows of the ground (src/silt.cpp), rings of the drops on them; thin water in the joints.
//   snow    on what faces up and has nothing over it; it comes in patches, first on grass and cold metal, lies on branches, sills, hedges and cars; trodden to grey where people walk, dark slush in the street.
in vec2 vUV; layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1;
uniform sampler2D uG0, uG1, uG2, uDepth, uGz, uSilt, uGround; uniform vec4 uGzR, uSiltR;
#include "rainmap.glsl"
float fb(vec2 p) { return vnoise(p) * .5 + vnoise(p * 2.13 + 7.) * .3 + vnoise(p * 4.7 + 3.) * .2; }
// rings: in each cell of a grid a drop falls now and then, its ring runs outwards and dies
vec2 rings(vec2 p, float px, float often) { vec2 g = vec2(0.); for (int l = 0; l < 2; l++) { float cell = l == 0 ? .16 : .27; vec2 q = p + float(l) * 3.7, c0 = floor(q / cell - .5); for (int k = 0; k < 4; k++) { vec2 c = c0 + vec2(k & 1, k >> 1); float t = TIME * 1.7 + hash12(c * 1.7 + 3.) * 9., n = floor(t); if (hash12(c + 7.1 * mod(n, 97.)) > often) continue; t = fract(t); vec2 d = q - (c + .5 + .5 * (hash22(c + 13. * mod(n, 61.)) - .5)) * cell; float r = length(d), w = r - t * .20; g += d / max(r, 1e-3) * cos(w * 520.) * exp(-w * w * 9000.) * (1. - t) * (1. - t); } } return g * smoothstep(.012, .003, px); }
void main() {
    vec4 g0 = texture(uG0, vUV), g1 = texture(uG1, vUV); o0 = g0; o1 = g1; float d = texture(uDepth, vUV).r; if (d >= 1.) return; int cls = int(g1.w * 3. + .5); float rough = g1.z; if (cls == 3 && rough < .1) return;      // panes: glass.glsl
    float g2a = texture(uG2, vUV).a; vec3 P = worldPos(vUV, d), N = octDec(g1.xy), V = uCam.xyz - P; float dist = length(V), px = dist / (uProj[1][1] * uRes.y * .5), rnd = ign(gl_FragCoord.xy + 5.588238 * mod(FRAME, 64.));
    // the slope of the surface itself, from the depth of its neighbours on the nearer side
    vec3 gN = N; if (dist < 90.) { vec2 e = uRes.zw; vec3 a = worldPos(vUV + vec2(e.x, 0.), textureLod(uDepth, vUV + vec2(e.x, 0.), 0.).r) - P, b = P - worldPos(vUV - vec2(e.x, 0.), textureLod(uDepth, vUV - vec2(e.x, 0.), 0.).r), c = worldPos(vUV + vec2(0., e.y), textureLod(uDepth, vUV + vec2(0., e.y), 0.).r) - P, f = P - worldPos(vUV - vec2(0., e.y), textureLod(uDepth, vUV - vec2(0., e.y), 0.).r);
        vec3 t = dot(a, a) < dot(b, b) ? a : b, s = dot(c, c) < dot(f, f) ? c : f; vec3 q = normalize(cross(t, s)); if (dot(q, N) > .5) gN = normalize(mix(q, N, smoothstep(50., 90., dist))); }
    vec3 alb = g0.rgb * g0.rgb; float ao = g0.a, up = gN.z, gz = -99., L = dot(alb, vec3(.3, .6, .1)); vec2 gu = (P.xy - uGzR.xy) * uGzR.zw; bool onMap = all(greaterThan(gu, vec2(0.))) && all(lessThan(gu, vec2(1.))); if (onMap) gz = textureLod(uGz, gu, 0.).r; float h = onMap ? P.z - gz : 9.;
    vec4 silt = vec4(0.); float kind = 0., pool = 0.; vec2 su = (P.xy - uSiltR.xy) * uSiltR.zw; bool ground = abs(h) < .9 && up > .8; if (ground && all(greaterThan(su, vec2(0.))) && all(lessThan(su, vec2(1.)))) { silt = textureLod(uSilt, su, 0.); vec2 jt = (hash22(floor(P.xy * 40.)) - .5) * .4; vec2 gd = textureLod(uGround, (P.xy + jt - uSiltR.xy) * uSiltR.zw, 0.).rg; kind = floor(gd.r * 255. + .5); pool = textureLod(uGround, su, 0.).g; }      // kind of ground: 0 not known, 1 lawn and soil, 2 street, 3 steps and kerbs, 4 paving
    float n1 = fb(P.xy * .9 + P.z * .7), n2 = vnoise(vec2(P.x + P.y, P.z * .35) * 5.), level = smoothstep(.955, .990, up);
    if (WET > 0.) {
        float into = smoothstep(-.02, .30, dot(gN, -uDown.xyz)), open = into > 0. || h < .8 ? openTo(P + gN * .05 - uDown.xyz * .10, .10 + .02 * min(dist, 20.), rnd, 6) : 0., w = open * into;
        if (up < .6) { float run = smoothstep(.35, .75, vnoise(vec2((P.x + P.y) * 3.1, P.z * .22)) + .5 * (vnoise(vec2((P.x + P.y) * 13., P.z * .6)) - .5)); w = max(w * mix(.45 + .55 * into, 1., run), .85 * smoothstep(.50 + .35 * n1, .04, h) * openTo(P + gN * .35 + vec3(0., 0., .1), .3, rnd, 3) * step(-.4, h)); }      // runs down in broad streaks; and the foot of the wall
        float left = WET >= 1. ? 1. : smoothstep(.95 - WET, 1.08 - WET, clamp(.10 + .40 * smoothstep(.2, .6, silt.r) + .5 * n1 + .12 * (n2 - .5), .04, .94)); w *= left;      // it dries in patches, the hollows last
        if (w > .003) {
            float por = cls == 0 ? smoothstep(.26, .72, rough) : cls == 2 ? .35 : 0., k = w * por; alb = pow(max(alb, vec3(1e-4)), vec3(1. + .24 * k)) * mix(1., .80, k);
            float film = cls == 2 ? .45 : up > .6 ? mix(.34, .17, level) + .10 * (n1 - .5) : .40; rough = mix(rough, min(rough, film), w * (cls == 2 ? .6 : 1.)); if (up > .6 && cls == 0) N = normalize(mix(N, gN, .50 * w * level));
            if (level > 0. && ground && kind != 1.) {
                float joint = smoothstep(.80, .55, ao) * smoothstep(.02, .006, px), deep = pool * .9 + silt.r * .62 + .30 * (fb(P.xy * .55 + 3.) - .5) + .14 * (vnoise(P.xy * 3.7) - .5), th = mix(.50, .33, sat(RAIN / 18.)), pud = max(smoothstep(th, th + .10, deep) * smoothstep(.985, .995, mix(up, 1., smoothstep(25., 70., dist))), joint * .6) * w * level;
                vec2 r = RAIN > 0. && pud > .02 ? rings(P.xy, px, sat(.10 + RAIN * .045)) * .10 * open : vec2(0.); alb *= mix(1., .72, pud); rough = mix(rough, .035 + sat(RAIN / 30.) * .10 * smoothstep(.004, .02, px), pud); N = normalize(mix(N, normalize(vec3(r, 1.)), pud * .96)); ao = mix(ao, 1., pud * .8); }
        }
    }
    if (SNOW > 0. && g2a > -.5) {
        float face = max(up, cls == 2 || dist > 60. ? N.z : up * .8 + .2 * N.z), open = face > .2 ? openTo(P + gN * .06 - uDown.xyz * .14, .35, rnd, 6) : 0.;
        // patches while there is little of it: paving is warm and wet, turf and metal are cold
        float need = 1. - SNOW, lies = fb(P.xy * 2.3 + P.z) * .55 + vnoise(P.xy * 17. + P.z * 9.) * .25 + .30 * ao, warm = kind >= 2. ? .22 : 0., s = smoothstep(need * 1.15 + warm * need * 3., need * 1.15 + warm * need * 3. + .30, lies + .12 * SNOW) * smoothstep(cls == 2 ? .10 : .42, cls == 2 ? .62 : .72, face + .16 * (lies - .5)) * open * mix(1., .80, cls == 2 ? 1. : 0.);
        float grey = 0., slush = 0., tr = 0.; if (kind >= 2. && ground) { float feet = min(silt.b / .7, 1.), rag = fb(P.xy * 1.6 + 11.) - .5, fine = fb(P.xy * 6.3) - .5; tr = kind == 2. ? .92 : smoothstep(.30, .62, feet + .55 * rag + .25 * fine); if (kind == 3.) tr *= .8; slush = tr; s *= 1. - tr * smoothstep(-.30, .22, rag * .8 + fine * .9 + .20); grey = tr; }      // shovelled and trodden: bare wet ground with grey remains
        if (slush > 0.) { float w = slush * SNOW * open * level; alb = mix(alb, pow(max(alb, vec3(1e-4)), vec3(1.2)) * .82, w * .9); rough = mix(rough, .30, w * .8); }
        if (s > 0.) { float bump = px < .02 ? 1. : 0.; vec2 e = vec2(.012, 0.); vec2 q = P.xy + P.z * .3; vec2 dn = bump > 0. ? vec2(vnoise(q * 9.) - vnoise((q + e.xy) * 9.), vnoise(q * 9.) - vnoise((q + e.yx) * 9.)) * 1.4 + vec2(vnoise(q * 61.) - vnoise((q + e.xy * .2) * 61.), vnoise(q * 61.) - vnoise((q + e.yx * .2) * 61.)) * .5 : vec2(0.);
            vec3 white = mix(vec3(.80, .82, .85), vec3(.36, .34, .32), grey * .8) * (.94 + .10 * vnoise(q * 23.)); alb = mix(alb, white, s); rough = mix(rough, mix(.80, .45, grey), s); vec3 sn = normalize(mix(gN, vec3(0., 0., 1.), .35) + vec3(dn, 0.)); N = normalize(mix(N, sn, s * .85)); ao = mix(ao, mix(ao, 1., .7), s); }
    }
    o0 = vec4(sqrt(sat3(alb)), ao); o1 = vec4(octEnc(N), clamp(rough, .03, 1.), g1.w);
}
