import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/ed.py').read())
ed('src/trees.cpp',[
("q0 = mixf(.55f, .95f, t), e = tw * (1 - t)","q0 = t < .3f ? .74f : mixf(.55f, .95f, t), e = tw * (1 - t)"),
("(t == 0 ? root * 1.25f : t < .3f ? root * .30f : 0.f)","(t == 0 ? root * .80f : t < .3f ? root * .26f : 0.f)"),
("clampf(r0 * .36f, .014f, .04f)","clampf(r0 * .48f, .018f, .05f)"),
])
ed('src/trunk.h',[("? 2.4f : 1.f; }      // the slender maples","? 4.f : 1.f; }      // the slender maples")])
ed('shaders/bark.glsl',[("alb = mix(alb, vec3(.075, .056, .041), .62 * dirt);","alb *= mix(vec3(1.), vec3(.66, .58, .50), dirt);")])
s=open('src/treegrow.h').read(); s=s.replace("{122, 108, 98}, {128, 112, 114}","{104, 90, 90}, {128, 112, 114}").replace("{122, 108, 98}, {112, 94, 96}","{104, 90, 90}, {112, 94, 96}"); open('src/treegrow.h','w').write(s)
