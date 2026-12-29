#!/usr/bin/env python3
# vary.py OWN.so OUT.pkl SEED HOW_MANY pictures...: heads of known shape as varied as people are, and where MediaPipe sees its points on them. For learning the errors of a net, or for testing it.
# Shape and expression as in truth.py (person()); skin and folds, hair, beard and glasses are each drawn by lot from the heads that the maker makes of the pictures (hair on 85 of 100, beards 25, glasses 20 where there are any); turned by up to 50 degrees to each side, nodding 8 degrees (spread), .4 to 2 m away, three kinds of light of any strength and tint, any colour behind, noise on 30 of 100; 640 x 640.
# The model of 26 December 2026 was learnt from two runs: seeds 7001 and 7002, 1500 heads each (1454 and 1423 with a face found), the pictures the 58 of tools/person/own/numbers.txt in their order, seed 7001 those with even numbers and 7002 those with odd ones (a run takes every second picture, from the second or the first on). So the two share neither skin nor hair: learn on one, test on the other. The maker was that of 67e1f744, whose hair is still shells: this script does not draw grown strands.
# In the file, for each head: P 468 x 3 in pixels as the net sees them (depth as it gives it), V the same places on the true head in the model's metres, M the picture's matrix as in noise.py (truth(), split()), size, yaw, pit, dist
import sys, os, pickle, time
LIB, OUT, SEED, NN = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); PICS = sys.argv[5:]; sys.argv = [sys.argv[0], LIB]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from truth import *
r=np.random.default_rng(SEED); BASE=[]; pick=PICS[(SEED%2)::2]
for f in pick:
    o=own.one(f)
    if o is None or not len(o.colr): continue
    BASE.append((o.colr[...,::-1].copy(),cv2.resize(o.fold,(1024,1024))[...,::-1].copy(),[own.Thing(k) for k in range(3)]))
print('people',len(BASE),flush=True); O=[]; t=time.time(); lost=0; ln=lm()
for i in range(NN):
    rest,V=person(r); c,fo,th=BASE[r.integers(len(BASE))]; ha=BASE[r.integers(len(BASE))][2][0]; b=quick(V); h=Head(b,c,fo); X=[]
    if ha.ok and r.random()<.85: X.append(ha)
    for k,q in ((1,.25),(2,.2)):
        x=BASE[r.integers(len(BASE))][2][k]
        if x.ok and r.random()<q: X.append(x)
    dist=float(np.exp(r.uniform(np.log(.4),np.log(2.)))); yaw=r.uniform(-50,50); pit=r.normal()*8; fov=2*np.degrees(np.arctan(.19/dist)); M,e=view(yaw,pit,dist,fov); S=640; bg=tuple(r.uniform(0,1,3)**1.5); a=draw(h,M,e,(S,S),light=('neutral','flat','side')[r.integers(3)],extra=X,ss=1,bg=bg)[...,:3]*r.uniform(.5,1.6)*r.uniform(.8,1.25,3); im=b8(srgb(np.clip(a,0,1))); h.free()
    if r.random()<.3: im=np.clip(im+r.normal(size=im.shape)*r.uniform(2,9),0,255).astype('u1')
    f=own.frame(im); p=own.sure(f[0]) if f else None
    if p is None: lost+=1; continue
    bx=f[1]; s=(bx[2]-bx[0])/S; p=p.copy(); p[:,0]=(p[:,0]-bx[0])/s; p[:,1]=(p[:,1]-bx[1])/s; p[:,2]/=s; O.append(dict(P=p[:468].astype('f4'),V=np.einsum('nkj,nk->nj',V[ln.t],ln.b)[:468].astype('f4'),M=M,size=S,yaw=yaw,pit=pit,dist=dist))
    if len(O)==4: cv2.imwrite(OUT+'.jpg',im[...,::-1])
    if i%100==0: pickle.dump(O,open(OUT,'wb')); print('RES',i,len(O),lost,round(time.time()-t),flush=True)
pickle.dump(O,open(OUT,'wb')); print('done',len(O),lost,flush=True)
