"""bed.py MAT,MAT FILM:SEC ...: colour of soft ground kinds straight from the picture (mask of the material, 5 px inside, nearer than 40 m): film with and without the phone shift against ours, albedo wanted relative to the pale stone / paving of the frame"""
import sys,os,json; os.environ['MEASURE']='2'; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path[:0]=['tools',S+'colour']
import cv2,numpy as np,video_match as v,light_fit as F; from an import invert,unphone,LUM,lch,N
v.R=os.getcwd(); REF=S+'refvid/'; L=json.load(open(REF+'lens.json')); PC=json.load(open(S+'colour/cams.json')); mats=[N.index(m) for m in sys.argv[1].split(',')]; W,H=1280,720; e=None
for q in sys.argv[2:]:
    film,s=q.split(':'); os.environ['FILMCAM']='1' if film=='tour' else '0'; fov,k1,k2=L[film]; v.FOV,v.K1,v.K2=fov,k1,k2; v.W,v.H=W,H
    if e is None or e.f!=film: e and e.close(); e=v.Engine('/tmp/bed%d'%os.getpid(),tex=1024,frames=12); e.f=film
    P=json.load(open(REF+film+'.poses.json')).get(s)
    if P is None: print('no pose',q); continue
    w=e.shot('s',P,v.light(s) if film=='tour' else 'overcast'); r=np.fromfile(e.out+'/s.lin','<f4'); p=r[1:].reshape(H,W,12)[::-1]
    i=cv2.imread(f'{REF}{film}/f_{int(s)//2+1:04d}.jpg'); i=cv2.imread(f'{S}all/f_{int(s)//2+1:04d}.jpg') if i is None else i; v.W,v.H=1920,1080; f=v.undistort(cv2.resize(i,(1920,1080),interpolation=cv2.INTER_AREA),fov,k1); v.W,v.H=W,H; f=cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA)
    cam=dict(F.CAM) if film=='tour' else dict(PC[film]); idm=w.id[...,0].astype(int)-1; X=dict(film=np.array([film]*1),s=np.array([int(s)]))
    def un(px):
        c=invert(px,cam); n=len(c); return unphone(c,dict(film=np.array([film]*n),s=np.full(n,int(s)))),c
    def med(k): u,raw=un(f[k].reshape(-1,3)); o,_=un(w.rgb[k].reshape(-1,3)); return u,raw,o,p[...,3:6][k] if ALB is None else ALB[k]
    ALB=None
    near=w.z<40; st=np.isin(idm,[N.index(m) for m in ('LIMESTONE','PALESTONE','JURA','HERRINGBONE','GRANITE')]); st=cv2.erode(st.astype(np.uint8),np.ones((7,7)))>0; us,_,os_,_=med(st) if st.sum()>500 else (np.ones((1,3)),)*4; ee=np.median(us,0)/np.median(os_,0)
    print('==',q,'stone and paving film/ours',ee.round(2),st.sum())
    print('  seen:',[(N[a],int((idm==a).sum())) for a in np.argsort(-np.bincount(idm[(idm>=0)&near],minlength=len(N)))[:14]]); cv2.imwrite(S+'colour/bed_%s_%s.jpg'%(film,s),np.hstack([f,w.rgb]),[1,90])
    for m in mats:
        k=cv2.erode(((idm==m)&near).astype(np.uint8),np.ones((3,3)))>0
        if k.sum()<300: continue
        u,raw,o,a=med(k); t=np.median(u,0)/np.median(o,0)/ee; sp=lambda c:np.array([lch(c)[:,0].std(),*(np.std((np.stack([lch(c)[:,1]*np.cos(np.radians(lch(c)[:,2])),lch(c)[:,1]*np.sin(np.radians(lch(c)[:,2]))],1)),axis=0))])
        A=p[...,3:6][k]; AY=A@LUM; print('  ',N[m],'albedo at p15/50/85 of its brightness',[np.median(A[(AY>np.percentile(AY,x-8))&(AY<np.percentile(AY,x+8))],0).round(3).tolist() for x in (15,50,85)],'G/R p10 50 90',np.percentile(A[:,1]/np.maximum(A[:,0],1e-4),[10,50,90]).round(2),'B/G',np.percentile(A[:,2]/np.maximum(A[:,1],1e-4),[10,50,90]).round(2))
        g=lambda c:(np.median(c,0)/np.median(c,0)[0]).round(2)[1:]
        print('  %-10s %6d px  film G/R B/R shifted back %s, as filmed %s | ours %s | factor R G B %s | spread L a b film %s ours %s | p10 p50 p90 of G/R film %s ours %s'%(N[m],k.sum(),g(u),g(raw),g(o),t.round(2),sp(u).round(3),sp(o).round(3),np.percentile(u[:,1]/u[:,0],[10,50,90]).round(2),np.percentile(o[:,1]/o[:,0],[10,50,90]).round(2)))
e.close()
