import struct,numpy as np
d=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae107356632990aab/assets/world/terrain.bin','rb').read(); o=0; G=[]
for k in range(2):
    x0,y0,st=struct.unpack_from('<3f',d,o); w,h=struct.unpack_from('<2i',d,o+12); o+=20; z=np.frombuffer(d,'<f4',w*h,o).reshape(h,w); o+=w*h*4; G.append((x0,y0,st,w,h,z)); print(x0,y0,st,w,h)
def t(x,y):
    x0,y0,st,w,h,z=G[0]; u=(x-x0)/st; v=(y-y0)/st; i,j=int(u),int(v); a,b=u-i,v-j; return float((z[j,i]*(1-a)+z[j,i+1]*a)*(1-b)+(z[j+1,i]*(1-a)+z[j+1,i+1]*a)*b)
from gz import gz
for x in (62,68,74,80,86,92,98,102,106,110,114):
    print(x,' '.join('%5.1f:%.2f/%s'%(y,t(x,y),(gz(x,y,1) or [('-','')])[0][0]) for y in (20.5,17,15,-14,-16,-18,-21)))
