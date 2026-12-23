import cv2,numpy as np,glob,os
S='/tmp/claude-0/s/948675706019/scratchpad/full/'; T=[]
sc={int(l.split()[0]):(float(l.split()[1]),float(l.split()[2])) for l in open(S+'scores.txt')}
for f in sorted(glob.glob(S+'[0-9]*.png')):
    s=int(os.path.basename(f)[:-4]); i=cv2.imread(f); n=np.load(f[:-4]+'.npz'); u,r=i[:,:640],i[:,640:]; z=n['z']; lin=lambda c:(c/255.)**2.2
    u2,r2=lin(cv2.GaussianBlur(u,(0,0),2).astype(float))[...,::-1],lin(cv2.GaussianBlur(r,(0,0),2).astype(float))[...,::-1]
    sky=(z==0)&(r.min(-1)>150)&(u.min(-1)>90); ob=(z>0)&(z<60*50)&(u.max(-1)>12)&(r.max(-1)>12)
    a=np.median(u2[sky],0) if sky.sum()>1500 else np.full(3,np.nan); b=np.median(r2[sky],0) if sky.sum()>1500 else np.full(3,np.nan)
    q=np.exp(np.median(np.log(u2[ob]+1e-4)-np.log(r2[ob]+1e-4),0)) if ob.sum()>5000 else np.full(3,np.nan)
    T.append([s,*q,*a,*b,*sc.get(s,(0,0))])
T=np.array(T); np.save(S+'trend.npy',T); np.set_printoptions(precision=2,suppress=True,linewidth=160)
print('   s0-s1    objects film/render RGB    film sky RGB   our sky RGB   colour struct')
for a in range(0,2400,120):
    k=(T[:,0]>=a)&(T[:,0]<a+120)
    if k.sum(): print(a,int(k.sum()),np.nanmedian(T[k,1:],0))
