# inside.py X Y Z...: from a point inside the building, which horizontal directions see out (as gaps.cpp does)
import numpy as np,sys
d=np.fromfile('/tmp/claude-0/s/948675706019/scratchpad/butler4k/o/dump.bin','<f4').reshape(-1,10); T=d[:,:9].reshape(-1,3,3); a=T[:,0]; e1=T[:,1]-a; e2=T[:,2]-a; names=open('/tmp/claude-0/s/948675706019/scratchpad/butler4k/o/dump.bin.txt').read().split('\n')
def hit(o,v):
    p=np.cross(v,e2); det=(e1*p).sum(1); ok=np.abs(det)>1e-9; inv=np.where(ok,1/np.where(ok,det,1),0); s=o-a; u=(s*p).sum(1)*inv; q=np.cross(s,e1); w=(q@v)*inv; t=(e2*q).sum(1)*inv; m=ok&(u>=0)&(w>=0)&(u+w<=1)&(t>1e-3); 
    if not m.any(): return 1e9,-1
    i=np.where(m)[0][np.argmin(t[m])]; return t[i],i
X,Y=map(float,sys.argv[1:3])
up,i=hit(np.array([X,Y,43.]),np.array([0,0,1.])); print('first above the ground',43+up,d[i,9] if i>=0 else '')
for Z in map(float,sys.argv[3:]):
    o=np.array([X,Y,Z]); r=[]
    for k in range(24):
        g=(k+.37)*2*np.pi/24; v=np.array([np.cos(g),np.sin(g),.004]); t,i=hit(o,v)
        if t>14: r.append(f'{np.degrees(g):.0f}deg {t:.1f}')
    print(Z,'open:',r)
print('--- both tests')
for Z in map(float,sys.argv[3:]):
    o=np.array([X,Y,Z]); r=[]
    for k in range(24):
        g=(k+.37)*2*np.pi/24; v=np.array([np.cos(g),np.sin(g),.004]); t,i=hit(o,v)
        if t>14:
            p=o+v*14; t2,j=hit(p,np.array([.003,.002,1.])); 
            if t2>90: r.append((round(np.degrees(g)),p.round(2).tolist()))
    print(Z,r)
