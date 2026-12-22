import re,json
R='/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae3cacda2dfa55618/'
def src(f):
    s=open(R+'shaders/'+f).read(); return re.sub(r'^\s*#include\s+"([^"]+)".*$',lambda m:src(m.group(1)),s,flags=re.M)
names='GLASS,CURTAIN,CITYWALL,GLOBE,LAMPGLOW,HEADLT,TAILLT,SIGNM,CARPAINT,CARGLASS,WATERM,LAWN,IVY,LEAFM,DECKBRICK,SETT,TANPAVER,LITROOM,HERRING,HEXP,PAVERM,ASPH,WALKM,BURLAP'.split(',')
ids='const int '+','.join(f'{n}={i}' for i,n in enumerate(names))+';\n'
h=re.search(r'GLSL_HEADER "(#version 300 es.*?)"\n',open(R+'src/gl.h').read()).group(1).replace('\\n','\n')
P=[]
for v,f,d in (('grass.vert','grass.frag',''),('gbuffer.vert','gbuffer.frag',''),('gbuffer.vert','gbuffer.frag','#define INST\n')): P.append([v+' '+d,h+d+ids+src('frame.glsl')+src(v),h+d+ids+src('frame.glsl')+src(f)])
json.dump(P,open('/tmp/claude-0/s/948675706019/scratchpad/grass/gl/p.json','w'))
