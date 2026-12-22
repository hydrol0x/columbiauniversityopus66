from toloc import *
import cv2
z=np.load('lion_pts_raw.npz'); P=w2l(lev2world(z['P'])); N=w2l(dir2world(z['N']),True); W=z['W']; print(len(P)); 
g=(np.abs(P[:,0])<.95)&(np.abs(P[:,1])<1.9)&(P[:,2]>-.1)&(P[:,2]<3.1); P,N,W=P[g],N[g],W[g]; print(len(P),np.percentile(P,[1,50,99],0).round(2))
np.savez('lion_l.npz',P=P,N=N,W=W)
def ortho(P,N,a,b,sg,dep,rng,s=200):
    (a0,a1),(b0,b1)=rng; im=np.zeros((int((b1-b0)*s),int((a1-a0)*s)),np.float32)-99; u=((sg*P[:,a]-a0)*s).astype(int); v=((b1-P[:,b])*s).astype(int); g=(u>=0)&(v>=0)&(u<im.shape[1])&(v<im.shape[0]); d=dep(P)
    np.maximum.at(im,(v[g],u[g]),d[g]); m=im>-90; lo,hi=np.percentile(im[m],[1,99]); c=cv2.applyColorMap((np.clip((im-lo)/(hi-lo),0,1)*255).astype(np.uint8),cv2.COLORMAP_TURBO); c[~m]=0
    for q in np.arange(np.ceil(a0*2)/2,a1,.5): cv2.line(c,(int((q-a0)*s),0),(int((q-a0)*s),8),(255,255,255),1); cv2.putText(c,'%.1f'%(sg*q),(int((q-a0)*s)+2,18),0,.4,(255,255,255),1)
    for q in np.arange(np.ceil(b0*2)/2,b1,.5): cv2.line(c,(0,int((b1-q)*s)),(8,int((b1-q)*s)),(255,255,255),1); cv2.putText(c,'%.1f'%q,(10,int((b1-q)*s)+4),0,.4,(255,255,255),1)
    return c
g=W>=3; L=P[g]; 
side=ortho(L[L[:,0]>-.05],None,1,2,1,lambda p:p[:,0],((-1.7,1.7),(-.1,3.0))); right=ortho(L[L[:,0]<.05],None,1,2,-1,lambda p:-p[:,0],((-1.7,1.7),(-.1,3.0)))
front=ortho(L,None,0,2,1,lambda p:-p[:,1],((-.9,.9),(-.1,3.0))); top=ortho(L,None,1,0,1,lambda p:p[:,2],((-1.7,1.7),(-.9,.9)))
a=np.hstack([side,front]); b=np.hstack([right,cv2.copyMakeBorder(top[:, :360*1],0,620-360 if False else side.shape[0]-top.shape[0],0,0,cv2.BORDER_CONSTANT)]) ; w=max(a.shape[1],b.shape[1]); pad=lambda q: cv2.copyMakeBorder(q,0,0,0,w-q.shape[1],cv2.BORDER_CONSTANT)
cv2.imwrite('cloud.jpg',np.vstack([pad(a),pad(b)])); cv2.imwrite('cloudtop.jpg',top)
