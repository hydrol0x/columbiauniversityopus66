import sys,numpy as np,cv2
from cma4 import *
def prev(q,out):
    rows=[]
    S,P,Tn,V=model(q,8); s4=S.reshape(-1,3)
    for s in M:
        x0,y0,x1,y1=BB[s]; k=5; im=cv2.copyMakeBorder(cv2.imread(f'../all/f_{s//2+1:04d}.jpg'),40,40,40,40,0)[y0+40:y1+40,x0+40:x1+40]; im=(255*(cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)/255.)**.55).astype(np.uint8); r=np.full_like(im,200)
        uv=v.project(s4,C[s],v.K1)[0].reshape(-1,4,2); cam=np.array(C[s][:3]); L=[]
        for i in range(len(S)-1):
            for f in range(4): Q=S[[i,i,i+1,i+1],[f,(f+1)%4,(f+1)%4,f]]; L.append((np.linalg.norm(Q.mean(0)-cam),Q,uv[[i,i,i+1,i+1],[f,(f+1)%4,(f+1)%4,f]]))
        for e in (0,-1): L.append((np.linalg.norm(S[e].mean(0)-cam),S[e],uv[e]))
        for d,Q,p in sorted(L,key=lambda a:-a[0]):
            n=np.cross(Q[2]-Q[0],Q[3]-Q[1]); n/=np.linalg.norm(n)+1e-9; n*=np.sign(n@(cam-Q.mean(0))); sh=max(0,.5+.5*n[2]); c=np.array([90,60,55])*(.35+1.3*sh**1.5); cv2.fillConvexPoly(r,np.round((p-[x0,y0])*k*16).astype(np.int32),c.tolist(),cv2.LINE_AA,4)
        h=np.hstack([im,r]); rows.append(cv2.resize(h,(1100,int(1100*h.shape[0]/h.shape[1]))))
    cv2.imwrite(out,np.vstack(rows))
if __name__=='__main__': prev(np.load(sys.argv[1]) if sys.argv[1]!='0' else np.zeros(6*n),sys.argv[2])
