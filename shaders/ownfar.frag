in vec3 vUV; uniform highp sampler2DArray uPics;      // small pictures: colour of the skin of each place, then its hair, then its beard
// Heads of their own from eight metres on (ownfar.vert): what face.frag and strand.frag make of them near by, as much of it as twenty pixels show
#ifdef SHADOW
void main() { if (vUV.z > 39.5 && texture(uPics, vUV).a < .45) discard; }
#else
in vec3 vP; in vec3 vN; in vec4 vNow; in vec4 vWas; in vec3 vE; in vec4 vX; in float vRow; in vec3 vTint; uniform highp usampler2D uFar; uniform float uLift;
layout(location = 0) out vec4 o0; layout(location = 1) out vec4 o1; layout(location = 2) out vec4 o2;
void main() {
    int kind = int(vX.x + .5); vec3 N = normalize(vN); vec4 c = texture(uPics, vUV, LODB); vec3 a = c.rgb * vTint; float ao = vX.y, rough = .58, who = 100.5625 + .875 * .1; o2 = moved(vNow, vWas, 1.);
    if (kind == 0) a *= uLift * mix(vec3(1.), uintBitsToFloat(texelFetch(uFar, ivec2(4007, int(vRow + .5)), 0).xyz), smoothstep(2., 14., uSunCol.y) * smoothstep(-.05, .40, dot(N, uSunDir.xyz)));
    if (kind >= 10) {
        if (!gl_FrontFacing && dot(N, uCam.xyz - vP) < 0.) N = -N;
        if (kind == 12) { vec4 f = uintBitsToFloat(texelFetch(uFar, ivec2(4006, int(vRow + .5)), 0)); a = f.rgb * vTint; rough = .55; who = 105.; }
        else { ivec2 q = ivec2(gl_FragCoord.xy); int k = (q.x & 1) ^ (q.y & 1); if (c.a < .15 + .7 * .25 * (float((k * 2 + (q.y & 1) + int(mod(FRAME, 4.)) + int(vUV.x * 13.)) & 3) + fract(ign(floor(gl_FragCoord.xy * .5)) + floor(mod(FRAME, 4096.) * .25) * .6180340))) discard;      // as in strand.frag, for ownsoft.frag
            bool cloth = texelFetch(uFar, ivec2(4005, int(vRow + .5)), 0).w != 0u && vUV.z < 79.5; rough = cloth ? .82 : .52; who = cloth ? 105. : c.a > .9 ? 102. : 102.375; if (!cloth) a = max(a, vec3(.0045, .0038, .0034)); } }
    else if (kind == 1) { float r = length(vE.yz) * 1000.; vec3 rim = uintBitsToFloat(texelFetch(uFar, ivec2(4002, int(vRow + .5)), 0).xyz); a = mix(mix(vec3(.003), rim * .8, smoothstep(1.8, 2.6, r)), vec3(.34, .29, .25), smoothstep(4.8, 6.4, r)); ao *= .55; rough = .12; who = 107.; }
    else if (kind > 1) { a = vec3(.16, .05, .04); ao *= .4; rough = .4; who = 105.; }
    o0 = vec4(sqrt(sat3(a)), ao); o1 = vec4(octEnc(N), rough, 0.); o2.b = who;
}
#endif
