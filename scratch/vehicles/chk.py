import re,subprocess,sys,os
W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a8603a64798d56e99/shaders/'; V=os.path.dirname(os.path.abspath(__file__))
def src(f):
    o=''
    for l in open(W+f):
        m=re.match(r'#include "(.*)"',l); o+=src(m.group(1)) if m else l
    return o
names="GLASS CURTAIN CITYWALL GLOBE LAMPGLOW HEADLT TAILLT SIGNM CARPAINT CARGLASS WATERM LAWN IVY LEAFM DECKBRICK SETT TANPAVER LITROOM HERRING HEXP PAVERM ASPH WALKM BURLAP RUBBERM GRANITEM PINKGRAN STEPM STEPPINK".split()
ids="const int "+",".join(f"{n}={i+30}" for i,n in enumerate(names))+";\n"
for f,d in (("gbuffer.vert","#define INST\n"),("gbuffer.frag","#define INST\n"),("gbuffer.frag",""),("gbuffer.frag","#define INST\n#define MATID\n"),("light.frag",""),("mirror.frag","")):
    for h in ("#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler3D; precision highp usampler2D;\n","#version 410 core\n"):
        p=V+"/t."+("vert" if f.endswith("vert") else "frag"); open(p,"w").write(h+d+ids+src("frame.glsl")+src(f)); r=subprocess.run([V+"/deb/x/usr/bin/glslang",p],capture_output=True,text=True); e=[l for l in r.stdout.split("\n") if "ERROR" in l]
        print(f,d.replace("\n"," "),h[9:12],"ok" if not e else "\n".join(e[:6]))
