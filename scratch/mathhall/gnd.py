import struct,numpy as np,pickle
b=open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d68a25ee73d9825/assets/world/ground.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,b,p); p+=struct.calcsize('<'+f); return r
G={}
n,=g('i')
for k in range(n):
    l,=g('B')
    if l==0: pass
    nm=b[p:p+l].decode(); p+=l; t,=g('i'); a=np.frombuffer(b,np.float32,t*9,p).reshape(-1,3,3); p+=t*36; G[nm]=a
pickle.dump(G,open('gnd.pkl','wb'))
for x0,x1,y0,y1 in ((-124,-117.4,14,66),):
    for nm,a in G.items():
        c=a.mean(1); lo=a.min(1); hi=a.max(1); m=(hi[:,0]>x0)&(lo[:,0]<x1)&(hi[:,1]>y0)&(lo[:,1]<y1)
        if m.sum(): v=a[m].reshape(-1,3); print(nm,m.sum(),'x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(v[:,0].min(),v[:,0].max(),v[:,1].min(),v[:,1].max(),v[:,2].min(),v[:,2].max()))
import cv2
S=24; W=(-98+128)*S; H=(70-8)*S; im=np.zeros((H,W,3),np.uint8)+30; rng=np.random.RandomState(1)
for nm,a in G.items():
    col=tuple(int(v) for v in rng.randint(60,255,3))
    for t in a:
        if t[:,0].max()<-128 or t[:,0].min()>-98 or t[:,1].max()<8 or t[:,1].min()>70: continue
        q=np.stack([(t[:,0]+128)*S,(70-t[:,1])*S],1).astype(np.int32); cv2.fillPoly(im,[q],col); cv2.polylines(im,[q],True,(0,0,0),1); c=q.mean(0).astype(int); 
        if abs(cv2.contourArea(q.astype(np.float32)))>900: cv2.putText(im,'%s %.1f'%(nm[:5],t[:,2].mean()),(c[0]-20,c[1]),0,.35,(255,255,255),1)
cv2.rectangle(im,(int((-117.36+128)*S),int((70-63.35)*S)),(int((-100.2+128)*S),int((70-17.81)*S)),(0,0,255),2)
cv2.imwrite('gnd.jpg',cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE))
