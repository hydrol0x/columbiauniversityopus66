layout(location = 0) in vec3 aP; layout(location = 1) in vec4 aN; layout(location = 2) in vec4 aT; layout(location = 3) in vec2 aUV; layout(location = 4) in vec4 aW; layout(location = 5) in vec4 aX; layout(location = 6) in vec4 aTint;
// Hair, beard, headscarf and glasses of a head of somebody's own (src/ownhead.cpp, struct Free in headmath.h). aW: how much head, neck and chest move the corner (of 255), and what it is: 0 a shell, 1 a card of strands, 2 solid, 4 a single hair; aX: how open to the sky, how loosely it hangs (both of 255), of a single hair which side of it and how thick, which layer of the picture; aTint: a factor on the picture's colour, or, with a in its last number, the root of the hair's own colour (src/headgrow.cpp)
uniform highp sampler2D uBones; uniform int uRow; uniform vec3 uSwing;      // uSwing: how far the loose ends lag behind the head, metres in the world, now and in the last frame
#ifdef SHADOW
uniform mat4 uLVP;
#else
uniform vec3 uSwingWas; out vec3 vP; out vec3 vN; out vec3 vT; out vec4 vNow; out vec4 vWas; out float vOpen; out vec3 vTint; out float vGrown;
#endif
out vec3 vUV; out float vWhich; out float vThin;
vec3 turned(int k, int off, vec3 v, float w) { return vec3(dot(texelFetch(uBones, ivec2(k * 3 + off, uRow), 0).xyz, v), dot(texelFetch(uBones, ivec2(k * 3 + off + 1, uRow), 0).xyz, v), dot(texelFetch(uBones, ivec2(k * 3 + off + 2, uRow), 0).xyz, v)) * w; }
vec3 put(int off, vec4 p) { vec3 s = vec3(0.); for (int k = 0; k < 3; k++) if (aW[k] > 0.) { int b = (5 - k) * 3 + off; s += vec3(dot(texelFetch(uBones, ivec2(b, uRow), 0), p), dot(texelFetch(uBones, ivec2(b + 1, uRow), 0), p), dot(texelFetch(uBones, ivec2(b + 2, uRow), 0), p)) * aW[k]; } return s; }
void main() {
    vec3 at = texelFetch(uBones, ivec2(264, uRow), 0).xyz; float loose = aX.y; loose *= loose; vec3 w = at + put(0, vec4(aP, 1.)) + uSwing * loose; vUV = vec3(aUV, floor(aX.w * 255. + .5)); vWhich = floor(aW.w * 255. + .5);
#ifdef SHADOW
    vThin = 1.; gl_Position = aW.w * 255. > 3.5 ? vec4(2., 2., 2., 1.) : uLVP * vec4(w, 1.);
#else
    vN = vT = vec3(0.); for (int k = 0; k < 3; k++) if (aW[k] > 0.) { vN += turned(5 - k, 0, aN.xyz, aW[k]); vT += turned(5 - k, 0, aT.xyz, aW[k]); } vThin = aX.z; if (abs(aW.w * 255. - 2.) < .5) { float want = .55 * 2. * max(dot(w - uCam.xyz, vec3(uCurVP[0][3], uCurVP[1][3], uCurVP[2][3])), .05) / (uRes.y * length(vec3(uCurVP[0][1], uCurVP[1][1], uCurVP[2][1]))), half_ = aX.z * .0051; vThin = 1.; if (half_ > 0. && half_ < want) w += normalize(vN) * (want - half_), vThin = half_ / want; }      /* a frame thinner than a pixel is drawn as wide as one: it fell apart into dots (covering it in part, at random, made more of them) */ if (aW.w * 255. > 3.5) { vec3 e = w - uCam.xyz, side = normalize(cross(vT, e) + 1e-6); float pix = 2.6 * max(dot(e, vec3(uCurVP[0][3], uCurVP[1][3], uCurVP[2][3])), .05) / (uRes.y * length(vec3(uCurVP[0][1], uCurVP[1][1], uCurVP[2][1]))), half_ = (aX.z - .5) * 2.; float wide = max(pix, .0010 * abs(half_)), near = smoothstep(2.4, 1.9, length(e)); w += side * sign(half_) * wide * .5; vThin = min(1., .0010 * abs(half_) / wide) * near; }      /* a little over a pixel wide, and covered as far as a few hairs that cling together would; by 2.4 m, where the cards take over, they are gone */ vP = w; vOpen = aX.x; vGrown = aTint.w > .5 ? aTint.w < .57 ? .75 /* short hair */ : 1. + sat((1. - aTint.w) * 2.55) /* how far it is long hair that lies side by side */ : 0.; vTint = vGrown > .5 ? aTint.rgb * aTint.rgb * 3.1 : aTint.rgb * (255. / 128.); vNow = uCurVP * vec4(w, 1.); vWas = uPrevVP * vec4(at + put(132, vec4(aP, 1.)) + uSwingWas * loose, 1.); gl_Position = seat(w, 0.);
#endif
}
