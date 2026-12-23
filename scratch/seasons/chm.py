# chm.py x0 y0 x1 y1 out.jpg: canopy height from the lidar with our trees on it; plus side views
import sys,json,numpy as np,cv2
S='/tmp/claude-0/s/948675706019/scratchpad/'; P=np.load(S+'seasons/canopy.npy',mmap_mode='r'); x0,y0,x1,y1=map(float,sys.argv[1:5]); k=(P[:,0]>x0)&(P[:,0]<x1)&(P[:,1]>y0)&(P[:,1]<y1)&(P[:,4]!=7); P=np.array(P[k])
G=np.median(P[P[:,4]==2,2]); s=float(sys.argv[6]) if len(sys.argv)>6 else 14; W,H=int((x1-x0)*s),int((y1-y0)*s); r=.25; nx,ny=int((x1-x0)/r)+1,int((y1-y0)/r)+1; A=np.zeros((ny,nx),np.float32)
i=((P[:,0]-x0)/r).astype(int); j=((P[:,1]-y0)/r).astype(int); np.maximum.at(A,(j,i),P[:,2]-G); m=cv2.applyColorMap(np.clip(A*12,0,255).astype(np.uint8),cv2.COLORMAP_TURBO); m[A<1]=(40,40,40); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)[::-1].copy()
F=json.load(open('/home/user/columbiauniversityopus66/.claude/worktrees/agent-ae0b6a7369368ad07/assets/world/features.json')); T=F['trees']
for t in T:
    x,y=t[0],t[1]
    if x0<x<x1 and y0<y<y1: q=(int((x-x0)*s),int((y1-y)*s)); cv2.circle(m,q,4,(255,255,255),-1); cv2.circle(m,q,5,(0,0,0),1); cv2.putText(m,'%.0f,%.0f %s'%(x,y,str(t[-1] if isinstance(t[-1],str) else t[3])[:14]),(q[0]+6,q[1]),0,.4,(255,255,255),1)
for g in np.arange(np.ceil(x0/5)*5,x1,5): cv2.putText(m,'%d'%g,(int((g-x0)*s),H-4),0,.4,(255,255,0),1); cv2.line(m,(int((g-x0)*s),0),(int((g-x0)*s),H),(90,90,90),1)
for g in np.arange(np.ceil(y0/5)*5,y1,5): cv2.putText(m,'%d'%g,(2,int((y1-g)*s)),0,.4,(255,255,0),1); cv2.line(m,(0,int((y1-g)*s)),(W,int((y1-g)*s)),(90,90,90),1)
print('ground',G); cv2.imwrite(sys.argv[5],m,[1,88])
