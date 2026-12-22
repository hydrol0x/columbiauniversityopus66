"""rows.py MAT SEC,.. : spacing of the courses in world axes: sums the rectified frame along x (or y) and prints peaks of the autocorrelation"""
import sys; sys.path.insert(0,sys.path[0]); from gsr import *
for s in map(int,sys.argv[2].split(',')):
    K=P[str(s)]; p=O+f'st_{s:04d}.png'; k=3; im=cv2.imread(p) if os.path.exists(p) else cv2.resize(und(cv2.imread(S+f'all/f_{s//2+1:04d}.jpg')),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    n=np.load(S+f'full/{s:04d}.npz'); ids=(n['id'][...,0] if n['id'].ndim==3 else n['id']).astype(int)-1; z=n['z']/50.; m=np.isin(ids,[M.index(q) for q in sys.argv[1].split(',')])&(z>1.5)&(z<5.5)
    if m.sum()<1500: print(s,'little'); continue
    yy,xx=np.where(m); Q=v.unproject(np.stack([xx+.5,yy+.5],1).astype(float),z[yy,xx].astype(float),K); g=np.median(Q[:,2]); x0,y0=np.percentile(Q[:,0],3),np.percentile(Q[:,1],3); x1,y1=np.percentile(Q[:,0],97),np.percentile(Q[:,1],97); ppm=200
    Xg,Yg=np.meshgrid(np.arange(x0,x1,1/ppm),np.arange(y0,y1,1/ppm)); G=np.stack([Xg.ravel(),Yg.ravel(),np.full(Xg.size,g)],1); uv,zz=v.project(G,K); uv=(uv.reshape(Xg.shape+(2,))).astype(np.float32); mm=cv2.remap(cv2.erode(m.astype(np.uint8),np.ones((5,5))).astype(np.float32),uv[...,0]-.5,uv[...,1]-.5,cv2.INTER_LINEAR)>.9; mm&=(zz.reshape(Xg.shape)<4.6); u=(uv*k-.5).astype(np.float32); t=cv2.cvtColor(cv2.remap(im,u[...,0],u[...,1],cv2.INTER_CUBIC),cv2.COLOR_BGR2GRAY).astype(float); t=np.log(t+4); w=mm.astype(float); lo=cv2.GaussianBlur(t*w,(0,0),16)/np.maximum(cv2.GaussianBlur(w,(0,0),16),1e-3); d=(t-lo)*w
    cv2.imwrite(O+f'rw_{s:04d}.png',np.clip(128+d*500,0,255).astype(np.uint8)[::-1])
    for name,ax in (('courses along x',1),('courses along y',0)):
        # short strips, so that a small error of the pose does not smear the courses
        D=d if ax else d.T; W=w if ax else w.T; n=60; ac=0; c=0; NN=100
        for a in range(0,D.shape[1]-n,n):
            q=D[:,a:a+n].sum(1)/np.maximum(W[:,a:a+n].sum(1),1); ok=W[:,a:a+n].mean(1)>.8
            if ok.sum()<120: continue
            q=q*ok; q=q-cv2.GaussianBlur(q[:,None],(0,0),12)[:,0]; r=np.array([(q[:len(q)-j]*q[j:]).sum()/max((ok[:len(q)-j]&ok[j:]).sum(),1) for j in range(NN)]); ac=ac+r/max(r[0],1e-9); c+=1
        if not c: continue
        ac=ac/c; pk=[(j/ppm*100,round(ac[j],2)) for j in range(6,NN-1) if ac[j]>ac[j-1] and ac[j]>=ac[j+1] and ac[j]>.06]; print(s,name,'strips',c,'peaks cm',pk[:7])
