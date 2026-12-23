import numpy as np
D='/tmp/claude-0/s/948675706019/scratchpad/upground/'
a=np.load(D+'up.npy')[:,:3]; b=np.load('/tmp/claude-0/s/948675706019/scratchpad/furnald/gnd.npy'); a=np.vstack([a,b]).astype(float)
def prof(x0,x1,y0,y1,ax,step,z1=47.3,q=50):
    m=(a[:,0]>x0)&(a[:,0]<x1)&(a[:,1]>y0)&(a[:,1]<y1)&(a[:,2]<z1)&(a[:,2]>45.9); p=a[m]; s=p[:,ax]; lo=(x0,y0)[ax]; hi=(x1,y1)[ax]; r=[]
    for t in np.arange(lo,hi,step):
        k=(s>=t)&(s<t+step); r.append((round(t+step/2,2),round(float(np.percentile(p[k,2],q)),2) if k.sum()>2 else None,int(k.sum())))
    return r
print('S steps',prof(83.6,89.2,22,30,1,.25)); print('N steps W',prof(83.4,85.2,51.5,59,1,.25)); print('N steps E',prof(87.8,89.6,51.5,59,1,.25))
print('E steps',prof(90,97,38.3,42.6,0,.2)); print('W landing',prof(72.6,84,37,38.3,0,.3)); print('E walk',prof(94.8,96,22,58,1,1)); print('W walk',prof(76.6,78.3,22,58,1,1)); print('S walk 20-22', prof(74,98,21.2,22.6,0,2))
print('court',prof(85.4,87.2,28,33,1,.5))
print('=====')
for x0,x1 in ((73.2,75.8),(76.4,78.6)): print(x0,'S',prof(x0,x1,34.2,38.4,1,.25)); print(x0,'N',prof(x0,x1,42,46.4,1,.25))
print('#####')
for y0,y1 in ((22.6,24),(27,29),(31,33),(34,35.5),(45.5,47),(49,51),(55,57)): print((y0,y1),[(a,b) for a,b,c in prof(72,79,y0,y1,0,.3)])
for y0,y1 in ((22.6,24),(27,29),(31,33),(34,36),(46,48),(49,51),(55,57)): print('E',(y0,y1),[(a,b) for a,b,c in prof(94,101,y0,y1,0,.3)])
