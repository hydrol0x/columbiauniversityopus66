import re
def sub(p,a,b,n=1):
    s=open(p).read(); assert s.count(a)>=1,(p,a[:80]); s=s.replace(a,b) if n==0 else s.replace(a,b,n); open(p,'w').write(s)
# light of the probes: the eight nearest alone answer nearly everywhere
sub('shaders/gi.glsl',"""    GI g = giFetch(P + N * .9); if (uV0a.w <= 0.) return g; vec3 q = (P + N * .6 - uV0a.xyz) * uV0b.xyz, e = min(q, 1. - q); float w0 = uV0a.w * smoothstep(0., .04, min(e.x, min(e.y, e.z * 2.))); if (w0 <= 0.) return g;
""","""    vec3 q = (P + N * .6 - uV0a.xyz) * uV0b.xyz, e = min(q, 1. - q); float w0 = uV0a.w * smoothstep(0., .04, min(e.x, min(e.y, e.z * 2.))); if (w0 <= 0.) return giFetch(P + N * .9);
""")
sub('shaders/gi.glsl',"""    if (sum <= 0.) return g; S /= sum; D /= sum; b /= sum; g.a0 =""","""    if (sum <= 0.) return giFetch(P + N * .9); S /= sum; D /= sum; b /= sum; GI g; if (w0 >= 1.) { g.a0 = S.x; g.a1 = S.yzw * 2. - 1.; g.b0 = b; g.d = D.xyz * 4. - 2.; return g; } g = giFetch(P + N * .9); g.a0 =""")
sub('shaders/gi.glsl',"    if (w1 > 0.) { S = mix","    if (w1 > 0. && w0 < 1.) { S = mix")
# parallax: no more steps than the height has detail at this distance
sub('shaders/gbuffer.frag',"float n = mix(26., 9., vt.z) * mix(.5, 1., fade); vec2 step2","float n = mix(26., 9., vt.z) * mix(.5, 1., fade); n = min(n, 3. + 2. * length(vt.xy) / vt.z * disp * fade / max(length(gx), length(gy))) /* two steps for each pixel's width of the sheet: the heights read there hold nothing finer */; vec2 step2")
# the fountain's water leaves pixels out: it is drawn with the vehicles, whose program does so too, and windows, lamps and railings keep a program without discard
sub('shaders/fountain.glsl',"smoothstep(.08, .55, q.y)))) discard;","smoothstep(.08, .55, q.y)))) LEAVEOUT;")
sub('shaders/fountain.glsl',"void fountainWater(","#if KIND == 3\n#define LEAVEOUT discard\n#else\n#define LEAVEOUT return\n#endif\nvoid fountainWater(")
sub('src/world.h',"leafy = f","veil = false /* its shader leaves pixels out: render.cpp, kindOf */, leafy = f")
sub('src/area_fountain.cpp',"Q.shadow = false; Q.leafy = true;","Q.shadow = false; Q.leafy = true; Q.veil = true;")
sub('src/render.cpp',"P.tree ? 1 : P.vehicle ? 3 : 0;","P.tree ? 1 : P.vehicle || P.veil ? 3 : 0;")
# targets that are drawn over whole need not be read back first
sub('src/render.cpp',"void Renderer::pass(Prog&, GLuint fb, int w, int h) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glViewport(0, 0, w, h);","void Renderer::pass(Prog&, GLuint fb, int w, int h, bool over) { glBindFramebuffer(GL_FRAMEBUFFER, fb); glViewport(0, 0, w, h); if (!over) glClear(GL_COLOR_BUFFER_BIT); /* all of it is drawn: a chip that works tile by tile need not fetch what was there */")
sub('src/render.h',"void pass(Prog& p, GLuint fb, int w, int h);","void pass(Prog& p, GLuint fb, int w, int h, bool over = false /* on top of what is there */);")
sub('src/render.cpp',"glBlendFunc(GL_ONE, GL_ONE); pass(p, fLit, rw, rh);","glBlendFunc(GL_ONE, GL_ONE); pass(p, fLit, rw, rh, true);")
sub('src/render.cpp',"pass(pUp, fBloom[k], bloom[k].w, bloom[k].h);","pass(pUp, fBloom[k], bloom[k].w, bloom[k].h, true);")
# the stains: in the same pass as the surfaces, the other two targets shut
s=open('src/render.cpp').read()
a="glBindFramebuffer(GL_FRAMEBUFFER, fStain); glViewport(0, 0, rw, rh); glDepthMask(GL_FALSE); glEnable(GL_BLEND);"; assert a in s
s=s.replace(a,"""glDepthMask(GL_FALSE);
#ifdef __EMSCRIPTEN__
        glBindFramebuffer(GL_FRAMEBUFFER, fStain); glEnable(GL_BLEND);
#else
        for (int k = 1; k < 3; k++) glColorMaski(k, 0, 0, 0, 0); glEnablei(GL_BLEND, 0);      // still the same targets, two of them shut: another set would mean that a chip with tiles writes everything out and reads it in again
#endif
       """)
a="glDrawElements(GL_TRIANGLES, nStain, GL_UNSIGNED_INT, nullptr); glDisable(GL_POLYGON_OFFSET_FILL); glDisable(GL_BLEND); glDepthMask(GL_TRUE);"; assert a in s
s=s.replace(a,"glDrawElements(GL_TRIANGLES, nStain, GL_UNSIGNED_INT, nullptr); glDisable(GL_POLYGON_OFFSET_FILL); glDisable(GL_BLEND); glColorMask(1, 1, 1, 1); glDepthMask(GL_TRUE);")
open('src/render.cpp','w').write(s)
