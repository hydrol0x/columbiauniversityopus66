# panes by building: share of covered panes and brightness, film against ours (ours blurred and shifted like the film)
import sys,glob,os,struct,numpy as np,cv2; sys.path.insert(0,'tools'); sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texglass'); import light_fit as F, video_match as v, mir
S=mir.S; b=open('assets/world/buildings.bin','rb').read(); p=0
def g(f):
    global p; r=struct.unpack_from('<'+f,b,p)[0]; p+=struct.calcsize(f); return r
def st(l=None):
    global p; n=g(SF); r=b[p:p+n].decode('latin1'); p+=n; return r
SF='H'; B=[]
def parse():
    global p; p=0; n=g('i'); out=[]
    for _ in range(n):
        bi,yr,lv=g('i'),g('i'),g('i'); z0,z1,cx,cy=g('f'),g('f'),g('f'),g('f'); nm,mt,sy,ty=st(),st(),st(),st(); m=g('i'); lo=np.array([1e9]*3); hi=-lo
        for _ in range(m):
            t=g('B'); k=g('B'); q=np.frombuffer(b,'<i2',k*3,p).reshape(-1,3)*.01+[cx,cy,z0]; p+=k*6
            if k: lo=np.minimum(lo,q.min(0)); hi=np.maximum(hi,q.max(0))
        out.append((bi,nm,lo,hi))
    assert p==len(b),(p,len(b)); return out
for SF in ('H','B','i','I'):
    try: B=parse(); break
    except Exception as e: err=e
assert B,err
D=sys.argv[1] if len(sys.argv)>1 else 'g_n'; rng=np.random.default_rng(1); Y=np.array([.2126,.7152,.0722]); W=[]
names=[x[1] or str(x[0]) for x in B]; LO=np.array([x[2][:2] for x in B])-1.2; HI=np.array([x[3][:2] for x in B])+1.2; AR=((HI-LO).prod(1))
for f in sorted(glob.glob(S+'g_n/al_*.npz')):
    s=int(f[-8:-4]); n=mir.load(D,s); m=mir.load('g_m',s); q=np.load(f); film,seen=q['f'],q['s']; i=n['id'][...,0].astype(int)-1
    def lin(im,lum):
        x,cu=mir.curve(s>=F.NIGHT,float(lum)); L=np.stack([np.interp(im[...,2-k].astype(float),cu[:,k],x) for k in range(3)],-1); gl=cv2.resize(F.glare(n['hdr'].astype(np.float32)).astype(np.float32),(640,360)); yy,xx=np.mgrid[0:360,0:640]; vg=np.maximum(1-F.CAM['vig']*((((xx+.5)/640-.5)*640/360*.8)**2+((yy+.5)/360-.5)**2),.3)[...,None]; return np.maximum(L/vg-gl,1e-4)
    e=cv2.morphologyEx(i.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((3,3)))>0; g_=(i==mir.GL)&~e&(seen>.4)&(n['z']>0)&(n['z']<110)&(film.max(-1)<250)
    if g_.sum()<60: continue
    h=n['hdr'].astype(np.float32); hb=cv2.GaussianBlur(h,(0,0),1.); yy,xx=np.nonzero(g_); oy,ox=rng.normal(0,1,(2,len(yy))).round().astype(int); hb=hb[np.clip(yy+oy,0,359),np.clip(xx+ox,0,639)]
    Lf=lin(film,n['lum'])[g_]; fo=180/np.tan(np.radians(n['cam'][5])/2); Bs=v.basis(n['cam'][3],n['cam'][4],n['cam'][6]) if len(n['cam'])>6 else v.basis(n['cam'][3],n['cam'][4],0); d=np.stack([(xx+.5-320)/fo,(yy+.5-180)/fo,np.ones(len(xx))],1)@Bs; P=n['cam'][:3]+d*n['z'][g_][:,None]
    ins=((P[:,None,:2]>LO)&(P[:,None,:2]<HI)).all(-1); a=np.where(ins,AR,1e18); bi=a.argmin(1); bi[a.min(1)>1e17]=-1
    W.append(np.column_stack([np.full(len(yy),s),bi,Lf@Y,h[g_]@Y,hb@Y,(m['hdr'][g_].astype(float))@Y,n['emit'][g_].astype(float)@Y,P,Lf,h[g_]]))
W=np.concatenate(W); np.save(S+'byb_%s.npy'%D,W); Q=(.1,.25,.5,.75,.9)
for nm,k in (('day',W[:,0]<1020),('evening',W[:,0]>=1020)):
    q=W[k]; r=q[:,5]<.6; print('==',nm); 
    for lab,c in (('film',2),('ours',3),('ours blurred',4)): print('  not mirroring sky %-13s'%lab,np.quantile(q[r,c],Q).round(3),'share >.13: %.2f'%(q[r,c]>.13).mean(),'| mirroring sky',np.quantile(q[~r,c],Q).round(3))
    T=[]
    for b_ in np.unique(q[:,1]):
        j=q[:,1]==b_
        if j.sum()<700: continue
        nf=len(np.unique(q[j,0])); T.append((j.sum(),names[int(b_)] if b_>=0 else '-',nf,*[(q[j&r,c]>.13).mean() if (j&r).sum()>200 else np.nan for c in (2,4)],*[np.median(q[j,c]) for c in (2,4)],*[q[j,c].mean() for c in (2,4)]))
    for t in sorted(T,key=lambda t:-t[0]): print('  %-28s px %6d fr %3d  share bright film %.2f ours %.2f | median %.3f %.3f x%.2f | mean %.3f %.3f x%.2f'%(t[1][:28],t[0],t[2],t[3],t[4],t[5],t[6],t[5]/t[6],t[7],t[8],t[7]/t[8]))
