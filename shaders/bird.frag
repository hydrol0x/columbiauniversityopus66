uniform highp sampler2DArray uAlb;      // colour; alpha: outline of a feather, or how much a place on the skin glitters
#ifdef SHADOW
in vec2 vUV; flat in vec3 vK;
void main() { if ((vK.y == 1. || vK.y == 4.) && texture(uAlb, vec3(vUV, vK.x)).a < .4) discard; if (vK.y == 4. && hash12(gl_FragCoord.xy) < .55) discard; }      // kind 4, the hair of a tail: half of the sun gets through each layer
#else
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec3 vUV; flat in vec4 vK; flat in vec4 vU; uniform highp sampler2DArray uNrm;      // vUV.z: how open the place is; vK: layer of colour, layer of relief, way of glittering, kind (tools/birds/shape.py)
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
// Colour that is made by thin layers in the barbules and not by a pigment: it changes with the angle between eye, feather and light. way 1: neck of a pigeon, green above and purple below, and each turns into the other; 2: starling; 3: crow
vec3 glitter(int way, vec3 N, vec3 V, float along, float g, float n) {
    vec3 L = normalize(mix(vec3(0., 0., 1.), uSunDir.xyz, .65 * SUNNY)), H = normalize(V + L); float a = sat(dot(N, H)), f = sat(dot(N, V)); vec3 green = vec3(.01, .23, .10), pink = vec3(.27, .03, .22), blue = vec3(.05, .10, .36);
    if (way == 1) { float k = smoothstep(.30, .62, along + (1. - a) * .55 + (n - .5) * .14); vec3 c = mix(green, pink, k); return c * g * (.10 + .78 * a * a * a) * (.35 + 1.3 * n); }
    if (way == 2) { float k = along * 1.5 + (.6 - f) * .7 + (n - .5) * .45; vec3 c = mix(vec3(.105, .035, .15), vec3(.03, .05, .15), smoothstep(.10, .40, k)); c = mix(c, vec3(.03, .115, .075), smoothstep(.45, .80, k)); return c * g * (.03 + .55 * a * a * a * a); }
    return mix(blue, vec3(.07, .075, .24), smoothstep(.45, .9, f)) * g * (.012 + .13 * a * a * a) * (.55 + .9 * n);
}
void main() {
    vec3 px = dFdx(vP), py = dFdy(vP); vec2 ux = dFdx(vUV.xy), uy = dFdy(vUV.xy); /* before anything is discarded: afterwards they are undefined */ int kind = int(vK.w + .5); vec4 c = texture(uAlb, vec3(vUV.xy, vK.x)), t = texture(uNrm, vec3(vUV.xy, vK.y)); bool tail = kind == 4; if (tail) kind = 1; if (kind == 1 && c.a < mix(.35, ign(gl_FragCoord.xy + FRAME * 5.3), .5)) discard;
    vec3 N = normalize(vN); bool back = !gl_FrontFacing; if (back && !tail) N = -N; vec3 V = normalize(uCam.xyz - vP); if (tail) N = normalize(N + V * .45); vec3 a = cross(py, N), b = cross(N, px), T = a * ux.x + b * uy.x, B = -(a * ux.y + b * uy.y); float s = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20));
    vec2 q = vec2(t.a, t.g) * 2. - 1.; if (abs(q.x) < .006) q.x = 0.; if (abs(q.y) < .006) q.y = 0.; N = normalize(N * sqrt(max(.05, 1. - dot(q, q))) + (T * q.x + B * q.y) * s); vec3 alb = c.rgb; float rough = t.r; if (vU.a < .01 && kind < 2) alb *= tail ? mix(.48, .28, smoothstep(.05, .32, dot(alb, vec3(.3, .6, .1)))) : .60;      /* a squirrel (the only one without a colour of undersides): the pictures have the colour of single hairs; a coat is darker, since light is lost between them, most among the silver ends of the tail, which stand apart */
    if (kind == 1 && back && !tail) { alb = mix(alb, vU.rgb, vU.a); rough = max(rough, .72); }
    int way = int(vK.z + .5); if (way > 0 && kind < 2 && !(back && kind == 1)) { float g = kind == 0 ? c.a : way == 1 ? 0. : way == 3 ? .75 : vUV.y < .79 ? .2 : .8; if (g > .02) alb = alb * (way == 1 ? 1. - .5 * g : 1.) + glitter(way, N, V, kind == 0 ? (vUV.x - .16) * 2.4 : vUV.x * 2., g, hash12(floor(vUV.xy * 700.))) * (way == 1 ? 1. : 1. - smoothstep(.02, .12, dot(c.rgb, vec3(.333)))); }
    o0 = vec4(sqrt(sat3(alb)), vUV.z); o1 = vec4(octEnc(N), kind == 3 ? .06 : rough, 0.); o2 = moved(vNow, vWas, 1.); o2.b = kind < 2 ? 103. : 0.;
}
#endif
