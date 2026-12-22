from unwrap import *
import os
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
FL=dict(A=(-50,-89,49,-84.2,41.63,43.15,10),B=(-20.8,-61.7,19.8,-56.82,43.5,45.24,11),C=(-20.8,-54.35,19.8,-48.23,45.24,46.52,8),D=(-15.8,-43,15,-32.6,46.52,50.35,25),W=(-23.2,-123.4,21.4,-120.3,40.88,42.09,8))
i=cv2.imread(S+'full/0256.png'); print(i.shape)
for s in (168,188,204,208,210,216,236,254,256,264):
    p=S+f'full/{s:04d}.png'
    if not os.path.exists(p): continue
    i=cv2.imread(p); h,w=i.shape[:2]; sc=h/360.; print(s,i.shape) if s==168 else 0
    film,ours=[cv2.resize(x,(640,360),interpolation=cv2.INTER_AREA) for x in (i[:,:w//2],i[:,w//2:])]
    for n,(x0,y0,x1,y1,z0,z1,N) in FL.items():
        for kind in 'TR':
            P=[]
            for k in range(N):
                r=(z1-z0)/N; run=(y1-y0)/N
                for x in np.arange(x0+.3,x1,.25):
                    for t in (.25,.45,.65): P.append((x,y0+k*run+t*run,z0+(k+1)*r) if kind=='T' else (x,y0+k*run,z0+(k+t+.05)*r))
            q=v.project(np.array(P,float),K[str(s)]); 
            if isinstance(q,tuple): uv,dep=q[0],q[1]
            else: uv,dep=q,np.ones(len(q))
            ok=(dep>1)&(uv[:,0]>4)&(uv[:,0]<635)&(uv[:,1]>4)&(uv[:,1]<355)
            if ok.sum()<200: continue
            u=uv[ok].astype(int); f=lin(film[u[:,1],u[:,0],::-1]/255.); o=lin(ours[u[:,1],u[:,0],::-1]/255.); print(s,n,kind,ok.sum(),(np.median(film[u[:,1],u[:,0],::-1],0)),(np.median(ours[u[:,1],u[:,0],::-1],0)),(np.median(f,0)/np.median(o,0)).round(2), 'spread',np.log(f.mean(1)+.01).std().round(2),np.log(o.mean(1)+.01).std().round(2))
