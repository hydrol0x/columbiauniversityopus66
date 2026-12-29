# the fair test: the head made from the front picture alone, seen from the side, against a picture of the same made-up person from the side (EG3D's sheet) that the head has never seen
from t_all import *; from same import feat
names=['e01','e02','e03','e04']; R=[]; F,S={},{}
for n in names:
    s,b,o=t_lock.one(n); f,c,nn=write(n,s,b); X=()
    if hasattr(o,'col'): X=(Hair(o),)
    if s.beard is not None: X+=(Hair(s.beard),)
    h=Head(b,c[...,::-1].copy(),nn.copy()); row=[cv2.resize(cv2.cvtColor(cv2.imread(L+'pics/%s_front.png'%n),cv2.COLOR_BGR2RGB),(420,420),interpolation=cv2.INTER_AREA)]; F[n]=feat(cv2.imread(L+'pics/%s_front.png'%n)); S[n]=[]
    g=G()
    for side in 'AB':
        a=cv2.cvtColor(cv2.imread(L+'pics/%s_side%s.png'%(n,side)),cv2.COLOR_BGR2RGB); up=cv2.resize(a,(768,768),interpolation=cv2.INTER_CUBIC); q=see.points(up)[0]; fo=solve(q,(768,768),fixf=None); 
        # the same pose for our head: camera of the side picture in the space of the model -> engine
        t=Person(); t.fit=fo; t.im=up; t.nod=s.nod; M,e=cam_e(t,0); u=q[:468,:2]; c0=(u.min(0)+u.max(0))/2; r=(u.max(0)-u.min(0)).max()*.95; k=768/(2*r); Z=np.eye(4); Z[0,0]=Z[1,1]=k; Z[0,3]=-(c0[0]/768*2-1)*k; Z[1,3]=-(1-c0[1]/768*2)*k; im=b8(srgb(np.clip(draw(h,Z@M,e,(420,420),light='neutral',extra=X,ss=3)[...,:3],0,1))); x0,y0=(c0-r).astype(int); pad=cv2.copyMakeBorder(up,400,400,400,400,cv2.BORDER_REPLICATE)[y0+400:y0+400+int(2*r),x0+400:x0+400+int(2*r)]; row+=[cv2.resize(pad,(420,420),interpolation=cv2.INTER_AREA),im]; S[n].append((feat(a[...,::-1]),feat(im[...,::-1]))); print(n,side,'turned %.0f degrees'%np.degrees(np.arctan2(e[1],e[0])),flush=True)
    R.append(np.hstack(row)); h.free(); [x.free() for x in X]
cv2.imwrite(L+'out/other_view.png',np.vstack(R)[...,::-1])
import glob; T=[feat(cv2.imread(f)) for f in sorted(glob.glob(L+'../test/t*.jpg'))]
for n in names:
    for k,(p,m) in enumerate(S[n]): others=np.array([p@S[j][i][0] for j in names if j!=n for i in (0,1)]+[m@x for x in T]); rank=1+sum(m@S[j][k2][0]>m@p for j in names if j!=n for k2 in (0,1)); print(n,'AB'[k],'our head from the side ~ side picture %.2f (first: %s) | the two pictures of the person among themselves %.2f | our side view ~ other people highest %.2f'%(m@p,rank==1,F[n]@p,max(m@x for x in T)))
