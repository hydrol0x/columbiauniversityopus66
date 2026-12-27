// One stroke on one picture of src/washed.cpp. r: washed, g: wet, b: chalk, a: its colour.
layout(location = 0) out vec4 o0; uniform vec4 uLine; /* from, to: metres in the picture */ uniform vec4 uHow; /* half width, metres of a pixel, where the picture lies in the world */ uniform vec4 uWhat; uniform float uSwap;
float vn(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(hash12(i), hash12(i + vec2(1., 0.)), f.x), mix(hash12(i + vec2(0., 1.)), hash12(i + vec2(1.)), f.x), f.y); }
void main() {
    if (uSwap > 2.5) { o0 = uWhat; return; } vec2 p = gl_FragCoord.xy * uHow.y, d = uLine.zw - uLine.xy, q = p + uHow.zw; float t = clamp(dot(p - uLine.xy, d) / max(dot(d, d), 1e-8), 0., 1.), l = length(p - uLine.xy - d * t);
    float e = (vn(q * 55.) - .5) * .5 + (vn(q * 170.) - .5) * .4, k = l / uHow.x + e * .35;      // an edge that follows the grain of the stone
    if (uSwap > .5 && uSwap < 1.5) { if (l > uHow.x) discard; o0 = uWhat; return; }      // the colour of the chalk
    if (uSwap > 1.5) { o0 = vec4(1. - uWhat.x * smoothstep(1., .55, k)); return; }      // chalk goes away
    if (uWhat.z > 0.) { o0 = vec4(0., 0., uWhat.z * smoothstep(1., .72, l / uHow.x + e * .5), 0.); return; }
    o0 = vec4(uWhat.x * smoothstep(1., .55, k), uWhat.y * smoothstep(1.35, .8, k), 0., 0.);
}
