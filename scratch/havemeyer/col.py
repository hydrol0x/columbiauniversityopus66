# col.py SEC... : footage vs render per building part (needs FRAMES, POSES)
import sys,os; sys.path.insert(0,os.getcwd()+'/tools'); import json; from video_match import *; import re
names=[n for n in re.findall(r'M_[A-Z0-9_]+',re.search(r'enum Mat[^{]*\{(.*?)\}',open('src/world.h').read(),re.S).group(1)) if n!='M_LAYERS']
P=json.load(open(os.environ['POSES'])); eng=Engine('/tmp/hvcol',tex=512,frames=8); lin=lambda c:(c/255.)**2.2; g=lambda c:'%3d %3d %3d'%tuple((np.clip(c,0,1)**(1/2.2)*255).round())
BX={'wing':(-78,-54.4,99.5,123.5,43,75),'old':(-118.6,-54,73,99.5,40,76),'chand':(-119,-97,99.5,134,38,80)}
T={}
for s in sys.argv[1:]:
    cam=P[s]; u=undistort(cv2.imread(f"{os.environ['FRAMES']}/f_{int(s)//2+1:04d}.jpg"),FOV,K1); w=eng.shot('s',cam); e=cv2.dilate(outlines(w).astype(np.uint8),np.ones((3,3)))>0; ids=w.id[...,0].astype(int)-1; ids[w.z<=0]=-2
    y,x=np.mgrid[0:H,0:W]; X=unproject(np.stack([x.ravel()+.5,y.ravel()+.5],1).astype(float),w.z.ravel().astype(float),cam).reshape(H,W,3); u2,r2=lin(cv2.GaussianBlur(u,(0,0),1.2).astype(float)),lin(w.rgb.astype(float)); mine=np.zeros((H,W),bool)
    for n,b in BX.items():
        k0=(X[...,0]>b[0])&(X[...,0]<b[1])&(X[...,1]>b[2])&(X[...,1]<b[3])&(X[...,2]>b[4])&(X[...,2]<b[5])&(w.z>0); mine|=k0
        for m in np.unique(ids[k0]):
            k=k0&(ids==m)&~e
            if k.sum()>120: a,c=np.median(u2[k],0)[::-1],np.median(r2[k],0)[::-1]; T.setdefault((n,names[m]),[]).append((s,int(k.sum()),a,c))
    o=~mine&(w.z>0)&(w.z<200)&~e; a,c=np.median(u2[o]/np.maximum(r2[o],1e-4),0)[::-1],0; print('frame',s,'others ratio',np.round(a,2),'sky footage',g(np.median(u2[ids==-2],0)[::-1]) if (ids==-2).sum()>50 else '','render',g(np.median(r2[ids==-2],0)[::-1]) if (ids==-2).sum()>50 else '')
for k,v in sorted(T.items()):
    for s,n,a,c in v: print(f"{k[0]:6}{k[1]:14}{s:>5} {n:6d}px  footage {g(a)}  render {g(c)}  ratio",' '.join('%.2f'%q for q in a/np.maximum(c,1e-4)))
eng.close()
