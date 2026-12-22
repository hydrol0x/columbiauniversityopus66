p='src/b_low.cpp'; s=open(p).read()
def R(a,b):
    global s
    assert s.count(a)==1,(a[:90],s.count(a)); s=s.replace(a,b)
R('return .20f + .62f * smoothstep(.40f, .78f, runs(x, v) * .62f + .52f * noise2(x * .6f, 2) - .10f * v) + .06f * noise2(x * 21, v * 3); });',
  'float wet = .10f + .90f * smoothstep(.36f, .70f, noise2(x * .23f + 5, 2)), k = .62f * v * v + .60f * smoothstep(.42f, .80f, runs(x, v)) * (.35f + .65f * v); return .97f - .62f * std::min(1.f, k) * wet + .05f * noise2(x * 21, v * 3); });   // black along the upper edge, thin tongues below it; whole lengths are nearly clean')
R('ZF + 8.29f}, 0, 0, 0, {118, 112, 110});','ZF + 8.29f}, 0, 0, 0, {150, 145, 140});')
open(p,'w').write(s)
p='src/b_low_walls.h'; s=open(p).read()
R('const Tint T{230, 232, 238}, TB{232, 246, 255};','const Tint T{232, 232, 234}, TB{236, 246, 252};')
R('k = edge * (.35f + .65f * up) * (.35f + .9f * noise2((x + u) * 5.f + 7, 3)), ink = edge * (.10f + .5f * noise2((x + u) * 9.f, 8)) * up * up; Tint t = mul(TB, 1 - .20f * ink - .06f * k, .34f * k);',
  'q1 = noise2((x + u) * 5.f + 7, 3), k = edge * (.12f + .88f * up * up) * smoothstep(.25f, .85f, q1 * .7f + .3f * noise2((x + u) * 17.f, 5)), ink = edge * (.10f + .5f * noise2((x + u) * 9.f, 8)) * up * up; Tint t = mul(TB, 1 - .22f * ink - .06f * k, .24f * k);')
open(p,'w').write(s)
p='shaders/facade.glsl'; s=open(p).read()
R('if (coat == 14 || coat == 15) c = vIC.rgb * vIC.rgb * INTERIOR * .75;','if (coat == 14 || coat == 15) c = vIC.rgb * vIC.rgb * INTERIOR * (coat == 15 && hash11(seed * 5.3) < .6 ? .62 + .20 * sin(vP.z * 157.) * smoothstep(40., 8., dist) : .75);')
open(p,'w').write(s)
