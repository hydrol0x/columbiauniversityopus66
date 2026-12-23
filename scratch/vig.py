import cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
S='/tmp/claude-0/s/948675706019/scratchpad/'
r={int(l.split()[0]):tuple(map(float,l.split()[1:])) for l in open(S+'full2/scores.txt')}
def one(k):
    i=cv2.imread(S+f'full2/{k:04d}.jpg'); w=i.shape[1]//2; d=np.load(S+f'full2/{k:04d}.npz')['id']; m=d[...,0].astype(int)-1; nz=d[...,3]/127.5-1
    a,b=[cv2.GaussianBlur((x[...,::-1]/255.)**2.2@np.array([.2126,.7152,.0722]),(0,0),4) for x in (i[:,:w],i[:,w:])]
    ok=(a>.012)&(b>.012)&(a<.8)&(b<.8)&(m>=0)&(cv2.erode((m*3+(nz>.7)).astype(np.uint8),np.ones((7,7)))==cv2.dilate((m*3+(nz>.7)).astype(np.uint8),np.ones((7,7))))
    q=np.log2(np.where(ok,b/np.maximum(a,1e-6),1)); y,x=np.mgrid[:360,:640]; R=np.hypot((x-320)/320,(y-180)/320); s=slice(None,None,4)
    ground=np.isin(m,[7,8,9,10,46,51,53,64,69,70,73,74,76]) ; return [np.stack([np.full(t.sum(),k),q[t],R[t],y[t],x[t]]) for t in ((ok&(nz>.7)&ground),(ok&(np.abs(nz)<.3)))], [t.sum() for t in (ok&(nz>.7),)]
K=[k for k in r if r[k][1]<.66]
with ThreadPoolExecutor(3) as ex: O=list(ex.map(one,K))
G=np.hstack([o[0][0][:,::7] for o in O]); V=np.hstack([o[0][1][:,::7] for o in O])
print('stops ours/film; ground %.2f, walls %.2f'%(np.median(G[1]),np.median(V[1])))
for lo in np.arange(0,1.15,.15):
    g=G[1][(G[2]>=lo)&(G[2]<lo+.15)]; v=V[1][(V[2]>=lo)&(V[2]<lo+.15)]; print('radius %.2f ground %6d %5.2f   walls %6d %5.2f'%(lo,len(g),np.median(g) if len(g) else 0,len(v),np.median(v) if len(v) else 0))
for y0 in range(0,360,60):
    v=V[1][(V[3]>=y0)&(V[3]<y0+60)]; g=G[1][(G[3]>=y0)&(G[3]<y0+60)]; print('row %3d walls %5.2f ground %5.2f'%(y0,np.median(v),np.median(g) if len(g)>50 else 9))
d=[(np.median(o[0][0][1])-np.median(o[0][1][1])) for o in O if o[0][0].shape[1]>3000 and o[0][1].shape[1]>3000]; print('per frame ground-walls: median %.2f, quartiles %s, n %d'%(np.median(d),np.percentile(d,[25,75]).round(2),len(d)))
