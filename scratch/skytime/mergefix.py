# resolve conflicts by taking main's side of every hunk, then putting my small textual changes back in
import re,sys
def theirs(p):
    s=open(p).read(); n=s.count('<<<<<<<'); s=re.sub(r'<<<<<<< [^\n]*\n.*?=======\n(.*?)>>>>>>> [^\n]*\n',r'\1',s,flags=re.S); open(p,'w').write(s); return n
def put(p,L):
    s=open(p).read()
    for a,b in L:
        if b in s: continue
        if a not in s: print(p,'NOT FOUND:',a[:90]); continue
        s=s.replace(a,b)
    open(p,'w').write(s)
for p in sys.argv[1:]: print(p,theirs(p))
put('src/gl.h',[("X(BLITFRAMEBUFFER,BlitFramebuffer)","X(BLITFRAMEBUFFER,BlitFramebuffer) X(BLENDCOLOR,BlendColor) X(MAPBUFFERRANGE,MapBufferRange) X(UNMAPBUFFER,UnmapBuffer)")])
s=open('shaders/facade.glsl').read(); s=s.replace("(1. + LAMPS * 1100.)","ROOMS").replace("1. + LAMPS * 1100.","ROOMS").replace("(.0134 - LAMPS)","(.0134 - SWITCH)"); open('shaders/facade.glsl','w').write(s)
put('src/render.cpp',[
 ("int season = kPresets[preset].season;","int season = look.season;"),("(P.eve && preset != 3)","(P.eve && !eveNow())"),
 ("const Preset& P = kPresets[preset]; vec3 L = sunDirOf(P);","const Preset& P = look; vec3 L = sunDirOf(P);"),
 ("const Preset& P = kPresets[preset]; const int skip","day.step(*this, dt); const Preset& P = look; const int skip"),
 ("F.year = yearAt(P.season ? 172.f : 361.f);","F.year = yearAt(day.on ? day.m.day : P.season ? 172.f : 361.f); F.moon = {0, 0, 1, 0}; F.disc = day.on ? vec4{day.disc.x, day.disc.y, day.disc.z, 1} : vec4{P.sun.x * 900 * P.disc, P.sun.y * 900 * P.disc, P.sun.z * 900 * P.disc, 0}; F.bounce = day.on ? vec4{day.bounce.x, day.bounce.y, day.bounce.z, 0} : vec4{1, 1, 1, 0}; F.hour = {day.on ? P.lamps > 0 ? 1.f : 0.f : P.lamps, day.on ? day.rooms : 1 + P.lamps * 1100, 0, day.on ? 1.f : 0.f};"),
 ('GL_TEXTURE_2D, texSky, p, "uSky"','GL_TEXTURE_2D, day.on ? day.tex() : texSky, p, "uSky"'),
 ("if (P.sun.x > 0) { L.shoulder = 5e-5f;","if (P.sun.x > 0 || !strcmp(P.id, \"free\")) { L.shoulder = 5e-5f;"),
 ("""glUniform4f(p.u("uGrade"),""","""glUniform1f(p.u("uDim"), day.on ? day.dim() : 0.f); glUniform4f(p.u("uGrade"),""")])
put('shaders/light.frag',[
 ("col = skyL(-V, 0.); vec3 D = -V;","vec4 sk = textureLod(uSky, skyUV(-V), 0.); col = sk.rgb; vec3 D = -V;"),("col += uSunCol.rgb * disc * 900. * uFog.w;","col = (col + uDisc.rgb * (disc * sk.a)) * skyHeld(D);"),
 ("l1.w > LAMPS","l1.w > SWITCH"),("skyShed(skyL(vec3(R.xy, abs(R.z)),","skyShed(skyL(vec3(R.xy, max(abs(R.z), .14 * uHour.w)),"),("vis * smoothstep(-.12, .06, R.z)","vis * smoothstep(-.12, .06, R.z - .16 * uHour.w)"),(", 6.), .45); col = mix(col, fc, f);",", 6.), .45) * skyHeld(D); col = mix(col, fc, f);")])
