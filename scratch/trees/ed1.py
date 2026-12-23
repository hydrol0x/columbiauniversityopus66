import re
def ed(p,L):
    s=open(p).read()
    for a,b in L: assert s.count(a)==1,(p,s.count(a),a[:110])
    for a,b in L: s=s.replace(a,b)
    open(p,'w').write(s)
ed('src/render.cpp',[('"leaf22_one_n"})','"leaf22_one_n", "leaf23_plane_n", "leaf24_elm_n", "leaf25_locust_n", "leaf26_bough_n"})'),
 ('P.name.rfind("wire_", 0) == 0)) ||','P.name.rfind("wire_", 0) == 0 || P.name.rfind("dry_", 0) == 0)) ||')])
ed('src/trees.cpp',[('.30f, .30f, 2, {}, normalize(vec3{g.gauss() * .3f, -.6f, .7f}), .85f, .1f);','.30f, .30f, 2, {}, normalize(vec3{g.gauss() * .3f, -.6f, .7f}), .85f, .1f, k & 1);')])
H={'oak':(1,4),'ginkgo':(1,6),'pear':(1,3),'column':(1,3),'jmaple':(1,7),'crab':(1,3),'dmaple':(1,7),'young':(1,3)}
s=open('src/treegrow.h').read()
for k,(a,b) in H.items():
    n=len(re.findall(r'\{"%s", (\w+), %d, '%(k,a),s)); assert n==1,(k,n); s=re.sub(r'\{"%s", (\w+), %d, '%(k,a),r'{"%s", \1, %d, '%(k,b),s)
for a,b in (('{235, 150, 120}','{245, 122, 112}'),('{235, 190, 150}','{235, 220, 185}'),('{215, 120, 110}','{235, 110, 105}')): assert s.count(a)==1; s=s.replace(a,b)
open('src/treegrow.h','w').write(s)
ed('shaders/gbuffer.frag',[
('a *= 1. + lod * (mat == 10 ? .06 : .22);','bool crown = mat < 3 || mat == 10; a *= 1. + lod * .22;'),
('''        if (a < mix(.32, .62, ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)))) discard;
        if (mat < 3 || mat == 5 || mat == 10) { if''','''        float far = smoothstep(1.4, 3.4, lod); vec2 cell = floor(ts / exp2(floor(lod + .5))) + floor(vE.x * 255. + .5) * 3.7 + vI.z * 71.;       // crowns: a grain as large as the pixel and fixed to the spray decides where the picture blurs, so an outline breaks up into single leaves and keeps its density at every distance
        if (crown ? t.a <= mix(.45, strand(hash12(cell), .45), far) : a < mix(.32, .62, ign(gl_FragCoord.xy + 5.588 * mod(FRAME, 64.)))) discard;
        if (crown || mat == 5) { if'''),
('''            vec2 q = vUV * (mat == 10 ? 11. : 5.) + vI.z * 57. + vE.x * 31.; float gx = vnoise(q) - .5, gy = vnoise(q + 19.7) - .5; N = normalize(N + vec3(gx, gy, (gx - gy) * .7) * 1.3); }      // tufts within a spray face different ways
        float gloss = .62; if (mat > 14) {''','''        }
        float gloss = .62; if (mat > 14 || crown) {'''),
('texture(uLeaf, vec3(vUV, layer + 4.)).xyz','texture(uLeaf, vec3(vUV, crown ? mat == 10 ? 26. : layer + 23. : layer + 4.)).xyz'),
('normalize(mix(N, Ng, .35)) * z);','(crown ? normalize(Ng + N * (.35 + .35 * far)) : normalize(mix(N, Ng, .35))) * z); if (crown) N = normalize(N + (vec3(hash12(cell + 7.1), hash12(cell + 3.3), hash12(cell + 11.9)) - .5) * .9 * far);'),
('if (mat > 10) { float nv','if (mat > 10 || crown) { float nv'),
('''        alb = pow(t.rgb, vec3(2.2)) * tint * 1.5; if''','''        if (crown) t.rgb = mix(t.rgb, vec3(dot(t.rgb, vec3(.35, .5, .15))) * 1.2, smoothstep(1.2, 1.6, tint.r / tint.g));      // purple plums and red maples
        alb = pow(t.rgb, vec3(2.2)) * tint * 1.5; if'''),
('mat < 3 || mat == 5 || mat == 10 ? .86 : gloss, 2. / 3.); o2 = vec4(0, 0, 0, 1); return;','mat == 5 ? .86 : gloss, 2. / 3.); o2 = vec4(0, 0, 0, crown && vE.y > .5 ? 2. : 1.); return;'),
])
ed('shaders/shadow.frag',[('(tw ? ign(gl_FragCoord.xy) : .4)','(tw ? ign(gl_FragCoord.xy) : vMat < 3 || vMat == 10 ? mix(.42, ign(gl_FragCoord.xy), .6) : .4)')])
ed('shaders/light.frag',[
('float contact(vec3 P,','''// Sunlight inside a leafy crown: x is what comes through its gaps, y what the leaves in between let pass, less with every arm's length of foliage it crosses
vec2 crownSun(vec3 P, float rnd) {
    for (int c = 0; c < 4; c++) {
        float tx = uCascade[c]; vec4 s = uShadow[c] * vec4(P + uSunDir.xyz * (tx * 1.5 + .03), 1.); vec3 u = s.xyz * .5 + .5; float m = 6. / 2048.; if (any(lessThan(u.xy, vec2(m))) || any(greaterThan(u.xy, vec2(1. - m))) || u.z > 1.) continue;
        float range = abs(uMisc2.z), rad = clamp(.05, tx * 1.2, .8) / (tx * 2048.), open = 0., thr = 0.; for (int i = 0; i < 12; i++) { float d = texture(uSM, vec3(u.xy + vogel(i, 12, rnd) * rad, float(c))).r; if (d >= u.z) open += 1.; else thr += exp((d - u.z) * range * .95); } return vec2(open, thr) / 12.;
    }
    return vec2(1., 0.);
}
float contact(vec3 P,'''),
('vec3 E = giE(g, N); if (cls == 2) E = mix(E,','bool crown = cls == 2 && g2.a > 1.5; vec3 E = giE(g, N); if (crown) E = mix(E, giE(g, -N) * vec3(1.05, 1.15, .5), .42); else if (cls == 2) E = mix(E,'),
('(cls == 2 ? .22 : 1.);      // panes','(crown ? .7 : cls == 2 ? .22 : 1.);      // panes'),
('if (uSunCol.w > 0.) { float nl = dot(N, uSunDir.xyz); if (nl > 0.','''if (uSunCol.w > 0. && crown) {      // a leaf gives back a third of its light on the far side, yellower
        float nl = dot(N, uSunDir.xyz); vec2 s = crownSun(P, rnd); vec3 lit = vec3(s.x) + s.y * vec3(.40, .58, .12), H = normalize(V + uSunDir.xyz); float nh = sat(dot(N, H)), a2 = max(a * a, .01), D = nh * nh * (a2 - 1.) + 1.; D = a2 / (PI * D * D);
        col += uSunCol.rgb * mix(1., ao, .25) * (lit * alb / PI * (sat(nl * .9 + .1) + vec3(1.15, 1.2, .45) * .85 * sat(.1 - nl * .9)) + s.x * D * .25 * (.04 + .96 * pow(1. - sat(dot(V, H)), 5.)) * sat(nl));
    } else if (uSunCol.w > 0.) { float nl = dot(N, uSunDir.xyz); if (nl > 0.'''),
])
