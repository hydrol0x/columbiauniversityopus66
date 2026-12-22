import sys,numpy as np,cv2
from view import *
from scipy.ndimage import map_coordinates
# inverse of post() by table: log2 radiance -8..5
g=np.linspace(-7,6,53); G=np.stack(np.meshgrid(g,g,g,indexing='ij'),-1).reshape(-1,3); D=post(2.**G,1/.27*1.); 
from scipy.spatial import cKDTree
keep=(np.ptp(G,axis=1)<4); T=cKDTree(D[keep]); Gk=G[keep]
def inv(rgb,ev):  # linear radiance c with post(c,ev)=rgb
    dd,i=T.query(rgb,k=6); w=1/(dd+.3); return 2.**((Gk[i]*w[...,None]).sum(1)/w.sum(1)[:,None])/(ev*.27*1.)/1.
def frame(s): 
    im=cv2.imread(S+f'full/{int(s):04d}.png')[:,:640,::-1].astype(float); z=np.load(S+f'full/{int(s):04d}.npz')['z']; m=cv2.erode((z==0).astype(np.uint8),np.ones((9,9)))>0; m[:34,560:]=False; L=im.mean(-1); m&=(L>110)&(L>cv2.medianBlur(L.astype(np.uint8),21)-12.); return im,m
if __name__=='__main__':
    px=oldsky('overcast')
    print('check',post(inv(np.array([[150,196,236.],[240,245,247],[185,195,213]]),1.),1.).round())
    for s in map(int,sys.argv[1:]):
        cam=K[str(s)]; r,e=expo(px,s,cam); im,m=frame(s); d,uv=dirs(cam); el=np.degrees(np.arcsin(d[...,2]))
        c=cv2.GaussianBlur(im,(0,0),2)[m]; b=c[:,2]-c[:,0]; L=c.mean(1); old=oldview(px,s,d)[m]
        o=[]
        for nm,q in (('bluest',b>=np.percentile(b,92)),('whitest',L>=np.percentile(L,95)),('darkest',L<=np.percentile(L,8)),('greyest',b<=np.percentile(b,8)),('median',np.abs(L-np.median(L))<3)):
            t=np.median(c[q],0); o.append(f"{nm} {t.round().astype(int).tolist()} -> {inv(t[None],2.**e)[0].round(2).tolist()} el {np.median(el[m][q]):.0f}")
        print(s,'d%.2f'%day(s),'ev %.2f'%e,' | '.join(o),'| ours',old.mean(0).round(2).tolist())
