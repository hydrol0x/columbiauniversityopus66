import numpy as np,sys; from curl0 import beam
a=np.load('../uppercampus/pts.npy')[:,:3]; m=(abs(a[:,0]-.5)<4.2)&(abs(a[:,1]-53)<3.6); q=a[m]; L=q[q[:,2]>46.95]; print(len(L),'ground',np.percentile(q[q[:,2]<46.95][:,2],[5,50,95]).round(2)); np.save('curllid.npy',L)
def sdist(K,h,P):   # distance of points to the beam's surface: signed box section along the centre line
    from scipy.interpolate import interp1d
    B=beam(K,h,sub=20); c=B.mean(1); u=(B[:,0]-B[:,1])/2/h; v=(B[:,1]-B[:,2])/2/h; t=np.gradient(c,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); o=np.full(len(P),9.)
    for i in range(len(c)):
        d=P-c[i]; qx=np.stack([abs(d@u[i])-h,abs(d@v[i])-h,abs(d@t[i])-.05],1); s=np.linalg.norm(np.maximum(qx,0),axis=1)+np.minimum(qx.max(1),0); o=np.where(np.abs(s)<0,s,np.minimum(o,s))
    return o
if __name__=='__main__':
    K=np.load('curlK.npy'); h=.575
    def f(d,yaw=0,sc=1): Q=K.copy(); c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,-s,0],[s,c,0],[0,0,1]]); m0=K[:,0].mean(0); Q[:,0]=(Q[:,0]-m0)@R.T+m0+d; Q[:,1]=Q[:,1]@R.T; e=sdist(Q,h,L); return np.minimum(np.abs(e),.3)
    from scipy.optimize import minimize
    best=None
    for y0 in (0,.35,.7):
        r=minimize(lambda x:(f(x[:3],x[3])**2).mean(),[.1,y0,0,0],method='Nelder-Mead',options=dict(maxiter=160,xatol=.005,fatol=1e-6)); print(y0,r.x.round(3),r.fun**.5)
        if best is None or r.fun<best.fun: best=r
    e=f(best.x[:3],best.x[3]); print('median',np.median(e).round(3),'far',(e>.15).sum()); np.save('curlshift.npy',best.x)
