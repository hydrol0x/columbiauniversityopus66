// The camera: glare of the lens, exposure, vignette, white balance, tone curve, sharpening, grain. The numbers are fitted to the film of the walk (tools/light_fit.py, README "The camera").
in vec2 vUV; layout(location = 0) out vec4 o; uniform sampler2D uTex, uBloom;
uniform vec2 uFilmCam;
#include "camera.glsl"
// The small wide lens of a camera worn on the body (camfeel.h): straight lines bow outwards, the corners stay where they are. 0: none.
uniform float uLens; vec2 gUV; vec2 bulge() { if (uLens <= 0.) return vUV; vec2 p = vUV - .5; float a = uRes.x / uRes.y, k = .22 * uLens; p.x *= a; p *= (1. + k * dot(p, p)) / (1. + k * .25 * (1. + a * a)); p.x /= a; return p + .5; }
#define vUV gUV
void main() {
    gUV = bulge(); vec2 px = 1. / vec2(textureSize(uTex, 0)); vec3 c = texture(uTex, vUV).rgb; float ev = exposure(c, vUV); c *= ev;
    {   // sharpen in a bounded range, less where the contrast is high already
        vec3 n = texture(uTex, vUV + vec2(0, px.y)).rgb * ev, s = texture(uTex, vUV - vec2(0, px.y)).rgb * ev, e = texture(uTex, vUV + vec2(px.x, 0)).rgb * ev, w = texture(uTex, vUV - vec2(px.x, 0)).rgb * ev; c /= 1. + c; n /= 1. + n; s /= 1. + s; e /= 1. + e; w /= 1. + w;
        vec3 mn = min(c, min(min(n, s), min(e, w))), mx = max(c, max(max(n, s), max(e, w))), amt = sqrt(sat3(min(mn, 1. - mx) / max(mx, 1e-3))) * -uGrade.w * mix(1., .4, sat(uHalf.x * 4.)) /* in a room less, coming on as its light does: dark edges had pale rims */; c = sat3((c + (n + s + e + w) * amt) / (1. + 4. * amt)); c /= max(1. - c, 1e-3);
    }
    c += texture(uBloom, vUV).rgb * ev; c *= through(vUV);
    // FILMCAM=1, for comparing with the film of the walk only, never for walking: its phone turns red towards purple. Measured on 264 patches of red brick, stone and paving against the colour four other
    // films give the same things: green is a seventh lower in the walk, for a dull red paver as for the reddest brick; pale stone (red over green = y) stays. It scatters by a tenth from frame to frame.
    if (uFilmCam.x > 0.) c.g *= 1. - uFilmCam.x * clamp(4. - 4. * uFilmCam.y * c.g / max(c.r, 1e-5), 0., 1.);
    c = film(c);
    c += (hash12(gl_FragCoord.xy + mod(FRAME, 61.) * 7.) - .5) * uPost.w;
    o = vec4(shown(c), 1.);
}
