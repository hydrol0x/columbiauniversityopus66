"""plane.py OUT.jpg DIR VIEW  ox,oy,oz  ax,ay,az  bx,by,bz  A0 A1 B0 B1 MM   any plane seen square on: point o + a*A + b*B (a to the right, b up), film over ours"""
import sys,os; S='/tmp/claude-0/s/948675706019/scratchpad'; sys.path[:0]=[S,S+'/pz4k_tools']
import film,cv2,numpy as np
import sys as _s; _s.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/pz4k_tools'); import pzfix
out,d,q=sys.argv[1:4]; o,a,b=[np.array([float(x) for x in t.split(',')]) for t in sys.argv[4:7]]; A0,A1,B0,B1,mm=map(float,sys.argv[7:12]); a=a/np.linalg.norm(a); b=b/np.linalg.norm(b)
f,s=film.view(q); u=film.film(f,s); c=film.cam(f,s); W,H=int((A1-A0)*1000/mm),int((B1-B0)*1000/mm); X,Y=np.meshgrid(A0+(np.arange(W)+.5)*mm/1000,B1-(np.arange(H)+.5)*mm/1000)
P=o+X[...,None]*a+Y[...,None]*b; uv,dd=film.v.project(P.reshape(-1,3),c); m=uv.reshape(H,W,2).astype(np.float32); r=cv2.imread(f'{d}/{f}_{s}.jpg'); R=[]
for i in (u,r):
    if i is None: continue
    g=cv2.remap(i,m[...,0],m[...,1],cv2.INTER_CUBIC)
    for v in np.arange(np.ceil(A0),A1): x=int((v-A0)*1000/mm); cv2.line(g,(x,0),(x,12),(0,255,255),2); cv2.putText(g,'%g'%v,(x+2,22),0,.45,(0,255,255),1)
    for v in np.arange(np.ceil(B0),B1): y=int((B1-v)*1000/mm); cv2.line(g,(0,y),(12,y),(0,255,255),2); cv2.putText(g,'%g'%v,(14,y+4),0,.45,(0,255,255),1)
    R.append(g); R.append(np.zeros((6,W,3),np.uint8))
o=np.vstack(R[:-1]) if W>H*1.4 else np.hstack([np.hstack([x,np.zeros((x.shape[0],6,3),np.uint8)]) for x in R[::2]]); k=min(1,1900/max(o.shape[:2])); cv2.imwrite(out,cv2.resize(o,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),[1,92])
