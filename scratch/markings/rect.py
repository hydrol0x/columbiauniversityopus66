"""rect.py OUT.jpg x0 y0 x1 y1 ppm VIEW... : the street seen from straight above, put together from film frames (best view of each spot), beside the aerial. NOAIR=1 film only; SEP=1 every view on its own"""
# runs on the rented machine: video_match
import sys,os,json,struct,cv2,numpy as np
S='/tmp/claude-0/s/948675706019/scratchpad/'; W='/home/user/columbiauniversityopus66/.claude/worktrees/agent-a5ce55c6640d42116'
os.chdir(W); sys.path.insert(0,S); import film as F; v=F.v
d=open(W+'/assets/world/terrain.bin','rb').read(); p=0; G=[]
for k in range(2): x,y,st,w,h=struct.unpack_from('<fffii',d,p); p+=20; G.append((x,y,st,w,h,np.frombuffer(d,np.float32,w*h,p).reshape(h,w))); p+=w*h*4
def H(x,y):
    a,b,st,w,h,z=G[0]; return cv2.remap(z,((x-a)/st).astype(np.float32),((y-b)/st).astype(np.float32),cv2.INTER_LINEAR)
def grid(I,x0,y0,x1,y1,ppm,st=5):
    I=I.copy()
    for g in np.arange(np.ceil(x0/st)*st,x1,st): u=int((g-x0)*ppm); cv2.line(I,(u,0),(u,I.shape[0]),(0,255,255),1); cv2.putText(I,f'{g:g}',(u+2,14),0,.5,(0,0,255),1)
    for g in np.arange(np.ceil(y0/st)*st,y1,st): q=int((y1-g)*ppm); cv2.line(I,(0,q),(I.shape[1],q),(255,255,0),1); cv2.putText(I,f'{g:g}',(2,q-3),0,.5,(0,0,255),1)
    return I
def air(x0,y0,x1,y1,ppm):
    c=os.getcwd(); os.chdir(S); import crop as C; r=C.crop(x0,y0,x1,y1,ppm); os.chdir(c); return r
idx=None; NOOCC='-noocc' in sys.argv or sys.argv[1]=='multi'
def one(q,x0,y0,x1,y1,ppm):
    global idx
    if idx is None: idx=np.load(F.REF+'index.npz')
    f,s=F.view(q); c=F.cam(f,s); u=cv2.imread(f'{F.REF}{f}/f_{int(s)//2+1:04d}.jpg'); w,h=int((x1-x0)*ppm),int((y1-y0)*ppm); gx,gy=np.meshgrid(x0+(np.arange(w)+.5)/ppm,y1-(np.arange(h)+.5)/ppm); z=H(gx,gy); X=np.stack([gx,gy,z],-1).reshape(-1,3).astype(float)
    F.size(3840,2160); uv,dep=v.project(X,c); uv=uv.reshape(h,w,2); dep=np.asarray(dep).reshape(h,w); fo=v.focal(v.FOV); m=(v.distort((uv-[1920,1080])/fo,v.K1)*fo+[1920,1080]-.5).astype(np.float32); m[(np.abs(uv-[1920,1080])>4000).any(-1)]=-9; im=cv2.remap(u,m[...,0],m[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); ok=(dep>.5)&(uv[...,0]>4)&(uv[...,0]<3836)&(uv[...,1]>4)&(uv[...,1]<2156)
    r=np.linalg.norm(X-np.array(c[:3]),axis=1).reshape(h,w); sc=v.focal(c[5])/r*np.clip((c[2]-z)/r,.0,1)       # pixels per metre along the line of sight
    if f+'_s' in idx and int(s) in list(idx[f+'_s']) and True and not NOOCC:
        P=idx[f+'_x'][list(idx[f+'_s']).index(int(s))]; P=np.nan_to_num(P,nan=1e4); q_=cv2.remap(np.linalg.norm(P-np.array(c[:3],np.float32),axis=2).astype(np.float32),(uv[...,0]/24-.5).astype(np.float32),(uv[...,1]/24-.5).astype(np.float32),cv2.INTER_NEAREST); ok&=q_>r*.93-.4
    if im is None or im.ndim!=3: print('bad picture',q,None if u is None else u.shape); return np.zeros((h,w,3),np.uint8),np.zeros((h,w))
    im[~ok]=0; return im,np.where(ok,sc,0)
if __name__=='__main__' and sys.argv[1]=='multi':
    # rect.py multi OUT.jpg H 'x0 y0 x1 y1 ppm VIEW' ... : several close pictures in rows of about 2400 pixels, each H high
    H0=int(sys.argv[3]); R=[]; row=[]; wd=0
    for a in sys.argv[4:]:
        t=a.split(); b=[float(q) for q in t[:5]]; im,_=one(t[5],*b); im=grid(im,*b,st=1 if b[2]-b[0]<9 else 5); im=cv2.resize(im,None,fx=H0/im.shape[0],fy=H0/im.shape[0]); cv2.putText(im,t[5],(6,H0-8),0,.6,(0,255,0),2)
        if wd+im.shape[1]>2450 and row: R.append(row); row=[]; wd=0
        row.append(im); wd+=im.shape[1]
    R.append(row); w=max(sum(i.shape[1] for i in r) for r in R); cv2.imwrite(sys.argv[2],np.vstack([cv2.copyMakeBorder(np.hstack(r),0,4,0,w-sum(i.shape[1] for i in r),cv2.BORDER_CONSTANT) for r in R]),[1,93]); sys.exit()
if __name__=='__main__':
    FL=[a for a in sys.argv if a in('-air','-sep','-noocc')]; sys.argv=[a for a in sys.argv if a not in FL]
    o=sys.argv[1]; b=[float(t) for t in sys.argv[2:7]]; x0,y0,x1,y1,ppm=b; R=[one(q,*b) for q in sys.argv[7:]]; L=[]
    if '-sep' in FL: L=[r[0] for r in R]
    elif R:
        best=np.argmax(np.stack([r[1] for r in R]),0); out=np.zeros_like(R[0][0])
        for k,r in enumerate(R): out[best==k]=r[0][best==k]
        L=[out]
    if '-air' in FL: L.append(air(*b))
    L=[grid(i,*b) for i in L]; cv2.imwrite(o,np.hstack(L) if L[0].shape[0]>=L[0].shape[1]*.8 or len(L)==1 else np.vstack(L),[1,92]); print(o,L[0].shape,len(L))
