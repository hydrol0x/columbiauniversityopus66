# The hair of a photograph by itself: a soft edge found on the photograph, its colour without what shines through and without the light; and the one measure of how dark hair is. A trial in Python (NumPy, OpenCV); what the page needs of it comes into tools/ownhead/src.
#   python3 tools/ownhead/matte.py OUT.png PERSON.pkl...        what the nets saw of a photograph (as own.py takes it) -> photograph, mask of the net, matte, hair on grey, on white, without its light
#   python3 tools/ownhead/matte.py files DIR PERSON.pkl...      -> DIR/NAME_seen.png and NAME_even.png: hair alone, as large as the framed picture, sRGB with the matte as alpha (not multiplied); even: the wide light evened
#   python3 tools/ownhead/matte.py measure WITH.png WITHOUT.png X Y WIDE     the same person drawn with and without hair, the point between the brows and the breadth of the face, in points of the picture
# The mask of the net has 256 points across. What is surely hair (3 mm inside of it) and surely none (7 mm outside, skin and clothes, eyes and brows, beyond the picture) give the colours of both at every place; how much of each a point holds is read between them, four times, each time with what has become sure. Where both have one colour the net's word stays. The mask is the one of the net that the page has (selfie_multiclass, class 1): the older hair_segmenter took ears, a dark wall and a sunlit cheek for hair.
import pickle,sys,cv2,numpy as np
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
G=lambda a,s:cv2.GaussianBlur(a.astype('f4'),(0,0),float(s),borderType=cv2.BORDER_REPLICATE)
EYES=([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7,70,63,105,66,107],[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249,300,293,334,296,336])
def put(q,k,N,W):
    a=cv2.resize(q['m'][0][...,k].astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); x0,y0,x1,y1=[int(v) for v in q['cut']]; B=np.zeros((N,N),'f4'); B[y0:y1,x0:x1]=cv2.resize(q['m'][2][...,k].astype('f4'),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); return a*(1-W)+B*W
def load(n):
    q=pickle.load(open(n,'rb')); q=q.get('q',q); im=q['im'][...,:3].astype('f4')/255; N=len(im); p=np.asarray(q['p']).reshape(-1,3)[:468,:2]; w=np.ptp(p[:,0])
    a=cv2.resize(q['m'][0][...,1].astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); x0,y0,x1,y1=[int(v) for v in q['cut']]; b=cv2.resize(q['m'][2][...,1].astype('f4'),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC); W=np.zeros((N,N),'f4'); r=int((x1-x0)*.08); W[y0+r:y1-r,x0+r:x1-r]=1; W=G(W,r/2.5); B=np.zeros((N,N),'f4'); B[y0:y1,x0:x1]=b; m=np.clip(a*(1-W)+B*W,0,1); S=lambda c:np.clip(sum(put(q,k,N,W) for k in c),0,1); bx=q['box']; ins=np.zeros((N,N),'f4'); ins[max(0,int(np.ceil(bx[1]))+2):int(bx[3])-2,max(0,int(np.ceil(bx[0]))+2):int(bx[2])-2]=1
    no=S((2,3,4,5)); oval=np.zeros((N,N),'u1'); P=np.asarray(q['p']).reshape(-1,3)[:,:2]
    for I in EYES: cv2.fillPoly(oval,[cv2.convexHull(P[I].astype('i4'))],1)
    oval=cv2.dilate(oval,np.ones((2*int(w*.02)+1,)*2,'u1')); return im,m,p,w,no,oval,ins
def push(v,m,ss):      # v where m, spread outward from fine to wide
    out=np.zeros_like(v); have=np.zeros(m.shape,'f4')
    for s in ss:
        k=G(m,s); x=np.dstack([G(v[...,i]*m,s) for i in range(v.shape[2])])/np.maximum(k,1e-6)[...,None]; t=np.clip(k/.06,0,1)*(1-have); out+=x*t[...,None]; have+=t
    return out/np.maximum(have,1e-6)[...,None],have
def kept(m,p,w):      # the hair of this head: the great pieces, not specks elsewhere
    n,l,st,_=cv2.connectedComponentsWithStats((m>.5).astype('u1')); good=np.zeros(n,bool); big=st[1:,4].max(); [good.__setitem__(i,st[i,4]>.06*big) for i in range(1,n)]; return good[l]
def matte(im,m,w,p,no,oval,ins):
    px=w/145; e=lambda a,r:cv2.erode(a.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*max(1,round(r))+1,)*2)); d=lambda a,r:cv2.dilate(a.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*max(1,round(r))+1,)*2))
    inn=e(m>.85,3.0*px).astype('f4'); core=kept(m,p,w); near=d(core,9*px); m=m*near*ins; skin=G(no,1.0*px); out=((d((m>.12)&(near>0),7*px)==0)|((no>.75)&(m<.30)&(d(core,1.2*px)==0))|(oval>0)|(ins<1)).astype('f4'); inn=inn*core*(1-out); g=np.sqrt(np.maximum(im,0)); g=srgb(lin(im)).astype('f4'); ss=[s*px for s in (2.5,5,10,20,40)]
    F,_=push(g,inn,ss); B,_=push(g,out,ss); 
    # several goes: what is surely one or the other after a go tells its neighbours
    a=m.copy()
    for it in range(4):
        D=F-B; n2=(D**2).sum(2); t=((g-B)*D).sum(2)/np.maximum(n2,1e-4); off=np.sqrt(((g-B-D*np.clip(t,0,1)[...,None])**2).sum(2)); sure=np.clip((np.sqrt(n2)-.06)/.14,0,1)*np.clip(1.4-off/np.maximum(np.sqrt(n2),.05)*1.6,0,1)
        a=np.clip(t*1.12-.06,0,1); lid=np.clip(1.25*m+.75*(1-no),0,1); a=np.minimum(a,np.maximum(lid,0))*sure+m*(1-sure); a=np.where(inn>0,1,np.where(out>0,0,a)); f=(a>.93)&(d(inn,(2+3*it)*px)>0); b=(a<.05); F,_=push(g,np.maximum(inn,f).astype('f4'),ss); B,_=push(g,np.maximum(out,b).astype('f4'),ss)
    skin=np.clip(G(no,4*px)*1.6-.2,0,1); a=a*(1-skin)+np.clip((a-.30)/.65,0,1)*skin      # over skin rather a little too little than a haze
    open_=(inn+out<.5)&(near>0); trust=float((sure[open_].mean() if open_.sum()>50 else 0)*np.clip(1.25-((m>.15)&(m<.85)&(near>0)).sum()/max(1,(m>.5).sum()),.3,1)); matte.trust=trust      # how far to trust it, 0 to 1: how much of the edge was told by its colours, and how undecided the net was
    return a.astype('f4'),F,B,inn,out
def alone(im,a,F,B):      # the hair's own colour where something shines through
    g=im; c=(g-B*(1-a)[...,None])/np.maximum(a,.15)[...,None]; k=np.clip((a-.25)/.5,0,1)[...,None]; c=lin(np.clip(c*k+F*(1-k),0,1)); Y=np.array([.2126,.7152,.0722]); l=np.maximum(c@Y,2e-4)[...,None]; f=lin(np.clip(F,0,1)); f=f/np.maximum(f@Y,2e-4)[...,None]
    own=(c*(a>.97)[...,None]).sum((0,1)); own=own/(own@Y); dark=np.median(l[a>.97]); e=np.clip((a-.80)/.19,0,1)[...,None]; h=c/l*e+f*(1-e); q=np.clip((l/dark-.2)/.55,0,1); q=q*q*(3-2*q); h=h*q+own/(own@Y)*(1-q)      # at the edge the hue of the sure hair beside it: no skin, no leaves
    warm=np.array([np.exp(.24),1,np.exp(-.2)]); warm/=warm@Y; rg=np.log(max(own[0],1e-4)/max(own[1],1e-4)); b=np.clip((.045-dark)/.03,0,1)*np.clip((.45-rg)/.1,0,1); h=h*(1-.85*b)+warm*.85*b      # black hair mirrors the sky: its own colour is a very dark brown
    return np.clip(srgb(h*l),0,1)
def unlit(c,a,w,part=.65):
    L=lin(c); l=np.log(np.maximum(L@np.array([.2126,.7152,.0722]),3e-4)); px=w/145; k=G(a,12*px); big=G(l*a,12*px)/np.maximum(k,1e-4); mid=(l*a).sum()/a.sum(); return np.clip(srgb(L*np.exp(-part*(big-mid))[...,None]),0,1)
def measure(im,a,p,w):      # THE ONE MEASURE of how dark hair is: light undone, hair above the brows and 3 mm inside its edge, against the forehead between the brows (a disc of .04 of the face's breadth round the middle of points 9 and 151): 25, 50, 75 %
    Y=lin(im)@np.array([.2126,.7152,.0722]); N=len(im); y,x=np.mgrid[:N,:N]; c=(p[9]+p[151])/2; f=np.median(Y[(x-c[0])**2+(y-c[1])**2<(.04*w)**2]); r=max(1,round(3*w/145)); m=cv2.erode((a>.97).astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2))>0; m&=y<min(p[105][1],p[334][1]); return np.percentile(Y[m],[25,50,75])/f if m.sum()>50 else [np.nan]*3
def drawn(w,o,c,wide):      # the same measure on a picture that was drawn: hair is what differs from the one without it, after the camera of the campus, which sets itself anew without the hair, has been evened by the background at the upper corners
    V=np.array([.2126,.7152,.0722]); A,B=lin(w),lin(o); h,W=A.shape[:2]; k=np.zeros((h,W),bool); k[:max(2,h//6),:max(2,W//8)]=k[:max(2,h//6),-max(2,W//8):]=True; B=B*np.median((A[k]@V)/np.maximum(B[k]@V,1e-4)); a,b=[G(srgb(np.clip(x,0,1)),1) for x in (A,B)]; Y=A@V; y,x=np.mgrid[:h,:W]
    f=np.median(Y[(x-c[0])**2+(y-c[1])**2<(.04*wide)**2]); m=((np.abs(a-b).max(2)>.05)&(np.abs(x-c[0])<wide)).astype('u1'); n,l,st,_=cv2.connectedComponentsWithStats(m); big=np.zeros(n,bool); big[1:]=st[1:,4]>.016*wide**2; r=max(1,round(3*wide/145)); m=cv2.erode(big[l].astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2))>0; m&=y<c[1]-.04*wide; return np.percentile(Y[m],[25,50,75])/f
def on(c,a,bg): return srgb(lin(c)*a[...,None]+lin(np.float32(bg))*(1-a[...,None]))
if __name__=='__main__':
    if sys.argv[1]=='measure': rd=lambda f:cv2.imread(f)[...,2::-1].astype('f4')/255; X=[float(v) for v in sys.argv[4:7]]; print('hair / forehead, 25 50 75 %:',np.round(drawn(rd(sys.argv[2]),rd(sys.argv[3]),X[:2],X[2]),3)); sys.exit()
    put_=sys.argv[1]=='files'; R=[]
    for n in sys.argv[3 if put_ else 2:]:
        im,m,p,w,no,oval,ins=load(n); a,F,B,inn,out=matte(im,m,w,p,no,oval,ins); print(n,'photograph, hair / forehead',np.round(measure(im,a,p,w),3),'trust %.2f'%matte.trust); c=alone(im,a,F,B); u=unlit(c,a,w); N=len(im)
        if put_: name=n.split('/')[-1].split('.')[0]; [cv2.imwrite(f'{sys.argv[2]}/{name}_{k}.png',(np.dstack([v[...,::-1],a])*255+.5).astype('u1')) for k,v in (('seen',c),('even',u))]; continue
        ce=(p.min(0)+p.max(0))/2; h=w*1.05; x0=int(max(0,ce[0]-h)); y0=int(max(0,ce[1]-h*1.15)); s=slice(y0,int(min(N,y0+2.1*h))),slice(x0,int(min(N,x0+2*h))); t=lambda x:np.dstack([x]*3) if x.ndim==2 else x
        R.append(np.hstack([cv2.resize(np.clip(t(x)[s],0,1).astype('f4'),(460,483),interpolation=cv2.INTER_AREA) for x in (im,m,a,on(c,a,[.5]*3),on(c,a,[1,1,1]),on(u,a,[.5]*3))]))
    if R: cv2.imwrite(sys.argv[1],(np.vstack(R)[...,::-1]*255).astype('u1'))
