// Somebody as a pane mirrors them by night (InsideArt::reflect): the slim shape that throws their shadow, in their own colours and the light of the room. A pane gives back a twentieth, stitches and pores are not missed.
// ONLYHEAD: heads of face.vert, which say nothing of what they are; hair is where it grows on most, by the place on the head
#ifndef ONLYHEAD
in vec4 vUV; flat in vec2 vK; uniform highp sampler2DArray uAlb;
#else
uniform highp sampler2D uBones; uniform int uWho;      // the row of uBones
#endif
uniform highp mat4 uBack; uniform highp vec4 uPl; uniform vec3 uWear[9]; /* PersonDraw: skin, hair, top, legs, shoes, bag, cap, what is worn over the shirt, skirt */ uniform highp vec4 uCrown; uniform vec2 uAhead; layout(location = 0) out vec4 o;
#include "gi.glsl"
void main() {
    vec4 q = uBack * vec4(gl_FragCoord.xy * uRes.zw * 4. - 1., gl_FragCoord.z * 2. - 1., 1.); vec3 P = q.xyz / q.w; /* where it seems to stand, behind the pane */ vec3 N = normalize(cross(dFdx(P), dFdy(P))); vec3 V = normalize(uCam.xyz - P); if (dot(N, V) < 0.) N = -N; N = normalize(N + V * .8); /* flat facets: softened */ N -= 2. * dot(N, uPl.xyz) * uPl.xyz; P -= 2. * (dot(P, uPl.xyz) - uPl.w) * uPl.xyz; vec3 c;
#ifdef ONLYHEAD
    vec3 h = P - uCrown.xyz; float back = -dot(h.xy, uAhead); float arm = texelFetch(uBones, ivec2(267, uWho), 0).w; /* how light the arms of this body are */ c = mix(uWear[0] * max(arm, .02) * vec3(1.65, 1., .67) * 1.6, uWear[1], smoothstep(-.085, -.065, h.z + max(back, 0.) * 1.1));
#else
    int kind = int(vK.y + .5); vec4 t = texture(uAlb, vec3(vUV.xy, vK.x)); if (kind == 2 && t.a < .4) discard; float l = dot(t.rgb, vec3(.3, .59, .11)); vec3 w = uCrown.w > 0. ? vec3(l) : t.rgb; /* the player's own clothes have their colour in the picture, those of all others are grey there */
    if (kind == 1 || kind == 9) c = t.rgb * uWear[0] * 2.2; /* a face turned to dark glass has the lit room behind it; a camera set for it shows more of it than this plain light */ else if (kind == 2) c = uWear[1] * (.5 + l); else if (kind == 0) c = t.rgb; else if (kind == 3) c = vec3(.10); else if (kind == 5 || kind == 6) c = w * (P.z > uCrown.z - .21 ? uWear[6] : P.z > uCrown.z - .98 ? uWear[7] : uWear[8]); /* cap, jacket, skirt: one kind of cloth */ else c = w * (kind == 4 ? uWear[3] : kind == 7 ? uWear[5] : kind == 8 ? uWear[4] : uWear[2]);
#endif
    o = vec4(c * giE(giFetch(P + N * .3), N), 1.); }
