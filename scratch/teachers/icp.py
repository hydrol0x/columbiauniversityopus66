import numpy as np,json,cv2
from scipy.spatial import cKDTree
import sys; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from shell import load
P=np.load('bapts.npy'); X=P[(P[:,3]>=3),:3]; m=(X[:,0]>-115)&(X[:,0]<125)&(X[:,1]>212)&(X[:,1]<262)&(X[:,2]>30)&(X[:,2]<82); X=X[m]; print('points',len(X))
L=np.load('pts.npy')[:,:3]; L=L[(L[:,0]>-125)&(L[:,0]<128)&(L[:,1]>205)&(L[:,1]<292)&(L[:,2]<90)]
# street-facing walls of the survey, sampled every 0.4 m
W=[]
for b,(z0,z1,Sf,n) in load({1088704,1059646,1088703,1083644,1059647,1085355}).items():
    for t,a in Sf:
        if t!='W': continue
        p=a[:, :2]; q=p[np.argmax(np.linalg.norm(p-p[0],axis=1))]; u=q-p[0]; l=np.linalg.norm(u)
        if l<.3: continue
        for s in np.arange(0,l,.4):
            for z in np.arange(a[:,2].min(),min(a[:,2].max(),z1),.4): W.append([*(p[0]+u*s/l),z])
W=np.array(W); A=np.vstack([L,W]); nrm=None
def normals(A,k=10):
    T=cKDTree(A); _,i=T.query(A,k); Q=A[i]-A[i].mean(1,keepdims=True); w,V=np.linalg.eigh(np.einsum('nki,nkj->nij',Q,Q)); return T,V[:,:,0],w[:,0]/w.sum(1)
T,N,fl=normals(A); ok=fl<.03; T=cKDTree(A[ok]); An=A[ok]; N=N[ok]
s,R,t=1.,np.eye(3),np.zeros(3); o=X.mean(0)
def ap(Y): return s*(Y-o)@R.T+o+t
for it in range(60):
    Y=ap(X); d,i=T.query(Y); r=np.einsum('ij,ij->i',Y-An[i],N[i]); th=max(.25,1.5*.9**it); w=(d<th*2)&(np.abs(r)<th); q=Y[w]-o-t; n=N[i][w]
    J=np.hstack([np.cross(q,n),n,np.einsum('ij,ij->i',q,n)[:,None]]); c=1/np.maximum(1,np.abs(r[w])/.1); D=np.diag([1e2,1e2,1e2,1,1,1,4e3]); H=(J*c[:,None]).T@J+D*0; x=np.linalg.solve(H,-(J*c[:,None]).T@r[w])
    R=cv2.Rodrigues(x[:3])[0]@R; t=t+x[3:6]; s*=1+x[6]
    if it%10==9: print(it,'in',w.sum(),'/',len(X),'median |r| %.3f'%np.median(np.abs(r[w])),'s %.4f'%s,'t',t.round(2),'rot',np.degrees(cv2.Rodrigues(R)[0].ravel()).round(2))
B=json.load(open('ba.json')); out={}
def tocam(r,c):
    fw=r[2]; yaw=np.degrees(np.arctan2(fw[1],fw[0])); pit=np.degrees(np.arcsin(fw[2])); b0=v.basis(yaw,pit,0); up=-r[1]; roll=np.degrees(np.arctan2(up@b0[0],up@-b0[1])); q=min((np.abs(v.basis(yaw,pit,k)-r).max(),k) for k in (roll,-roll)); return [*c,yaw,pit,55.5,q[1]]
for k,c in B.items(): r=v.basis(c[3],c[4],c[6])@R.T; out[k]=[round(float(z),4) for z in tocam(r,ap(np.array([c[:3]]))[0])]; print(k,np.round(out[k],2))
json.dump(out,open('cams.json','w')); np.save('ptsal.npy',np.hstack([ap(P[:,:3]),P[:,3:]]))
Y=ap(X); 
for nm,(x0,x1,z0,z1) in dict(russell=(35,66,42,50),tower=(23,29,46,60),main=(8,19,42,54),pav=(-21,-4,42,54),mainW=(-44,-24,42,54),thompson=(-84,-56,40,52),hm=(-115,-90,40,50)).items():
    k=(Y[:,0]>x0)&(Y[:,0]<x1)&(Y[:,2]>z0)&(Y[:,2]<z1)&(Y[:,1]>226)&(Y[:,1]<242); print(nm,k.sum(),'y percentiles',np.percentile(Y[k,1],[5,20,50,80,95]).round(2) if k.sum()>3 else '')
