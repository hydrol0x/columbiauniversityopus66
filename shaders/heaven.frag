// The sky behind everything, for the pictures that are drawn in one pass (direct.glsl): the same as in light.frag, where nothing stands
layout(location = 0) out vec4 o;
#include "gi.glsl"
uniform sampler2D uLights; uniform highp usampler2D uLG; uniform highp sampler2DArray uSM;
vec2 vogel(int i, int n, vec2 r) { float a = float(i) * 2.39996 + r.x * 6.2832; return sqrt((float(i) + r.y) / float(n)) * vec2(cos(a), sin(a)); }
vec2 vogel(int i, int n, float r) { return vogel(i, n, vec2(r, .5)); }
#include "strings.glsl"
#include "brdf.glsl"
#include "lamps.glsl"
#include "lowsky.glsl"
void main() {
    vec2 at = gl_FragCoord.xy * uRes.zw * 2. - 1.; vec3 D = normalize(vec3((at + uProj[2].xy) / vec2(uProj[0][0], uProj[1][1]), -1.) * mat3(uView)); vec4 sk = textureLod(uSky, skyUV(D), 0.); vec3 col = sk.rgb; float disc = smoothstep(cos(.0052), cos(.0042), dot(D, uSunDir.xyz));
    disc *= exp(-max(0., uFog.x - .0004) * exp(-max(uCam.z - uFog.z, -20.) * uFog.y) / (max(uFog.y, 1e-4) * max(uSunDir.z, .04))); if (uMoon.w > 0.) col += moonSky(D, sk.a); col = (col + uDisc.rgb * (disc * sk.a)) * skyHeld(D) * lowSky(D, 1.);
    float net = smoothstep(.07, .14, -D.z) * uDisc.w; if (net > 0.) col = mix(col, vec3(.046, .042, .037) * giE(giFetch(uCam.xyz), vec3(0., 0., 1.)), net); o = vec4(col, 1.);
}
