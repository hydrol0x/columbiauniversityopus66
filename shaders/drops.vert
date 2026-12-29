// A drop, a piece of a thread or a bubble: a strip a little wider than itself, turned to the eye (src/fountains.cpp). What it is lit by is reckoned here, once for each.
layout(location = 0) in vec4 iP; layout(location = 1) in vec4 iA; uniform mat4 uTo; uniform vec2 uSize;
#include "gi.glsl"
uniform highp sampler2DArray uSM; uniform sampler2D uLights; uniform highp usampler2D uLG;
out vec2 vQ; flat out vec4 vSeg; flat out vec4 vForm; flat out vec3 vSky, vLow, vSun; flat out vec4 vGlint; out float vZ;      // place in pixels; half length and direction; radius, share, kind, how flat a bubble looks; light from above, from below and beside, of the sun and the lamps; where in the drop that stands and how strongly it is gathered there
#ifdef HALFMAPS      // each map with a depth range of its own (light.frag); 18 cm
#define NEARLY(c) (.09 * length(vec3(uShadow[c][0][2], uShadow[c][1][2], uShadow[c][2][2])))
#define BEFORE(u) u.z < 0.
#else
#define NEARLY(c) (.00012 * (1500. / abs(uMisc2.z)))
#define BEFORE(u) false
#endif
float lit(vec3 P) { if (uSunCol.w <= 0.) return 0.; for (int c = 0; c < 5; c++) { vec3 u = (uShadow[c] * vec4(P, 1.)).xyz * .5 + .5; if (any(lessThan(u.xy, vec2(.003))) || any(greaterThan(u.xy, vec2(.997))) || u.z > 1. || BEFORE(u) || uHeld[c].x > uHeld[c].z || (uCascade.x > 0. && (any(lessThan(u.xy, uHeld[c].xy)) || any(greaterThan(u.xy, uHeld[c].zw))))) continue; float d = textureLod(uSM, vec3(u.xy + uWrap[c].xy, float(c)), 0.).r; if (uMove[c].w > 0.) d = min(d, textureLod(uSM, vec3(u.xy * uMove[c].z + uMove[c].xy, uMove[c].w), 0.).r); if (uWrap[c].w > 0.) d = min(d, textureLod(uSM, vec3(u.xy, uWrap[c].w), 0.).r); return d < u.z - NEARLY(c) ? 0. : 1.; } return 1.; }
float throwOn(float mu) { float a = acos(clamp(mu, -1., 1.)); return 1.7 * exp(-a * a * 11.) + .34 * exp(-a * 1.9) + .050 + .05 * exp(-(a - 2.42) * (a - 2.42) * 90.); }      // how a ball of water spreads what falls on it: most goes on, bent by less than 40 degrees; a little comes back
void main() {
    vec3 P = iP.xyz, A = iA.xyz; float kind = floor(iA.w), share = fract(iA.w), r = iP.w; vec4 c0 = uTo * vec4(P - A, 1.), c1 = uTo * vec4(P + A, 1.); vQ = vec2(0); vSeg = vec4(0, 1, 0, 0); vForm = vec4(0); vSky = vLow = vSun = vec3(0); vGlint = vec4(0); vZ = 0.; if (min(c0.w, c1.w) < .15) { gl_Position = vec4(0, 0, -9, 1); return; }
    vec2 s0 = c0.xy / c0.w * .5 * uSize, s1 = c1.xy / c1.w * .5 * uSize, m = .5 * (s0 + s1), d = s1 - s0; float w = .5 * (c0.w + c1.w), l = length(d) * .5, R = r * uProj[1][1] * .5 * uSize.y / w; d = l > .01 ? d / (2. * l) : vec2(0, 1); if (l > 4000.) { gl_Position = vec4(0, 0, -9, 1); return; }
    float e = max(R, .5) + 1.; vec2 q = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)) * 2. - 1.; vQ = d * q.y * (l + e) + vec2(-d.y, d.x) * q.x * e; vZ = w; gl_Position = vec4((m + vQ) / (.5 * uSize) * w, 0., w); vec3 V = normalize(uCam.xyz - P);
    vSeg = vec4(d, l, 0.); vForm = vec4(R, share, kind, max(.25, abs(V.z)));
    GI g = giFetch(P); vec3 up = vec3(0, 0, 1); vec3 back = normalize(vec3(-V.xy, .35)); vSky = skyMean(g, normalize(back + up * .6)) * sat(g.a0 * 2. + .1); vLow = g.b0 * 1.15 + vSky * .10; vec3 E = uSunCol.rgb * lit(P) * mix(1., .5, 0.);
    vSun = E * throwOn(dot(-uSunDir.xyz, V)); vec3 rt = normalize(vec3(-V.y, V.x, 1e-4)), h = uSunDir.xyz - V * dot(uSunDir.xyz, V); vec3 vu = cross(V, rt); if (vu.z < 0.) vu = -vu; float hl = max(length(h), 1e-3); vGlint = vec4(vec2(dot(h, rt), dot(h, vu)) / hl * (dot(uSunDir.xyz, V) > 0. ? .55 : .80) * min(1., hl * 1.5), 1., 0.); if (dot(uSunDir.xyz, V) < 0.) vGlint.xy = -vGlint.xy;
    { float h = hash12(P.xy * 971. + P.z * 613.); vSun *= .22 + 1.35 * h * h; vSky *= .55 + .4 * h; if (kind < .5) vSun *= .62; }      // each one trembles and flashes in its own time
    if (LAMPS > 0.) {      // the lamps about, each with the same law
        ivec2 S = ivec2(textureSize(uLG, 0).x / 7, textureSize(uLG, 0).y), cell = ivec2((P.xy - uGrid.xy) * uGrid.z); bool old = uHour.w < .5; if (all(greaterThanEqual(cell, ivec2(0))) && all(lessThan(cell, S))) { if (old) cell.x += S.x * 3; uvec4 a = texelFetch(uLG, cell, 0); for (int i = 0; i < 4; i++) { if (a[i] == 0u) break; int k = int(a[i]) - 1; vec4 l0 = texelFetch(uLights, ivec2(0, k), 0), l1 = texelFetch(uLights, ivec2(1, k), 0), l2 = texelFetch(uLights, ivec2(2, k), 0); if (!old) l0.w = l2.w; if (l1.w > SWITCH) continue; vec3 L = l0.xyz - P; float d2 = dot(L, L), f = d2 / (l0.w * l0.w); f = sat(1. - f * f); f *= f * (old ? 1. : .6); if (!old && l2.z > 2.5 && l2.z < 3.5) { f *= 2.6 * smoothstep(.05, .5, -L.z / sqrt(d2)); d2 += .45; } if (f > 0.) vSun += l1.rgb * LAMPS * f / max(d2, .06) * throwOn(-dot(L, V) / sqrt(d2)); } }
    }
}
