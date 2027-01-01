from out import *; import time, t_lock
VIEWS=[(0,4),(40,4),(-90,4),(180,8)]
def tile(s,b,o,c,n,P=420):
    h=Head(b,c[...,::-1].copy(),n[...,::-1].copy()[...,::-1]); X=()
    if hasattr(o,'col'): X=(Hair(o),)
    if s.beard is not None: X+=(Hair(s.beard),)
    if s.gl is not None: X+=(Frame(*s.gl),)
    a=s.im; y1,x1=np.nonzero(s.ins>.5); a=a[y1.min():y1.max()+1,x1.min():x1.max()+1]; r=.62/1.; u=s.p[:468,:2]; c0=(u.min(0)+u.max(0))/2; w=(u.max(0)-u.min(0)).max()*1.12; N=len(s.im); x0,y0=max(0,int(c0[0]-w)),max(0,int(c0[1]-w*1.05)); im=s.im.copy(); im[s.ins<.5]=[190,196,201]; im=im[y0:int(c0[1]+w*.95),x0:int(c0[0]+w)]; k=P/max(im.shape); im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); pic=np.full((P,P,3),(190,196,201),np.uint8); pic[:im.shape[0],(P-im.shape[1])//2:(P-im.shape[1])//2+im.shape[1]]=im
    R=[pic]; tris=sum(x.tris for x in X)
    for y,pi in VIEWS: R.append(b8(srgb(np.clip(draw(h,*view(y,pi,1.0,22.5,at=(0,0,1.605)),(P,P),light='neutral',extra=X,ss=3)[...,:3],0,1))))
    # the face from the picture's own camera, for the measure
    u=s.p[:468,:2]; c0=(u.min(0)+u.max(0))/2; r=(u.max(0)-u.min(0)).max()*.95; k=N/(2*r); Z=np.eye(4); Z[0,0]=Z[1,1]=k; Z[0,3]=-(c0[0]/N*2-1)*k; Z[1,3]=-(1-c0[1]/N*2)*k; front=b8(srgb(np.clip(draw(h,Z@s.M,s.eye,(512,512),light='neutral',extra=X,ss=2)[...,:3],0,1))); turn=[b8(srgb(np.clip(draw(h,*view(y,2,.9,16.,at=(0.03,0,1.61)),(512,512),light='neutral',extra=X,ss=2)[...,:3],0,1))) for y in (0,25,-25)]; h.free(); [x.free() for x in X]; return R,[front]+turn,tris
if __name__=='__main__':
    os.makedirs(L+'out/t',exist_ok=True)
    for name in sys.argv[1].split():
        t0=time.time(); s,b,o=t_lock.one(name); f,c,n=write(name,s,b); t1=time.time(); R,F,tr=tile(s,b,o,c,n); cv2.imwrite(L+'out/t/%s_row.png'%name,np.hstack(R)[...,::-1]); [cv2.imwrite(L+'out/t/%s_f%d.png'%(name,k),q[...,::-1]) for k,q in enumerate(F)]; print(name,'files KB',{k:v//1024 for k,v in f.items()},'triangles of hair, beard, glasses',tr,'whole %.0f s'%(t1-t0),flush=True)
