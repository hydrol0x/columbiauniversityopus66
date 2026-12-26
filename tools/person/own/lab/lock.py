# the picture on the shell, its pieces sewn over what was not seen, locks over it, and how they are drawn
from hair import *
TW,TH=1024,640
def lay(o,s):
    """where each pixel of the shell's picture lies; seen how squarely"""
    nr=o.P.shape[0]; mx=(np.arange(TW)+.5)/TW*NA; my=(np.arange(TH)+.5)/TH*(nr-1); gx,gy=np.meshgrid(mx.astype('f4'),my.astype('f4')); P=np.stack([cv2.remap(o.P[...,k].astype('f4'),gx,gy,cv2.INTER_LINEAR) for k in range(3)],-1); n=grid_normals(o.P); n=np.stack([cv2.remap(n[...,k].astype('f4'),gx,gy,cv2.INTER_LINEAR) for k in range(3)],-1); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); return P,n
def scalp_of(P3):
    """1 where side A's painted hair grows, for places near the head"""
    global _sc
    if '_sc' not in globals():
        a0,t,p,nrm,th=make(1024); g=G(); sk=g.on('skin_exterior'); U=A.warp(g.U); v=np.zeros(len(g.V)); v[g.T[sk].ravel()]=nrm[(U[sk][...,1].ravel()*1023).astype(int).clip(0,1023),(U[sk][...,0].ravel()*1023).astype(int).clip(0,1023),0]>175; v[(g.G['ears']>.5)]=0; v[(g.V0[:,2]>.112)|((g.V0[:,2]>.045)&(g.V0[:,1]<.330))|((g.V0[:,1]<.262)&(g.V0[:,2]>.0))]=0; _sc=v
    return _sc
def bank(src,ok,ang,coh,rng,B,want=90,turn=True):
    """pieces of src, B x B, each turned until its strands run down the page (where they run together at all)"""
    H,W=ok.shape; r=B*.72; d=cv2.distanceTransform(np.pad(ok,1).astype(np.uint8),cv2.DIST_L2,5)[1:-1,1:-1]; f=1. 
    yy,xx=np.nonzero(d>r)
    if len(yy)<80: yy,xx=np.nonzero(d>r*.6); f=.85
    if len(yy)<40: return None
    k=rng.choice(len(yy),min(want,len(yy)),replace=False); out=[]
    for y,x in zip(yy[k],xx[k]):
        a=ang[y,x]*min(1.,max(0,(coh[y,x]-.25)/.2)) if turn else 0.; a+=rng.normal()*.14; ca,sa=np.cos(a),np.sin(a); M=np.array([[ca,-sa,x-(ca*B/2-sa*B/2)],[sa,ca,y-(sa*B/2+ca*B/2)]]); p=cv2.warpAffine(src,M,(B,B),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT); w=cv2.warpAffine(ok.astype('f4'),M,(B,B),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        if w.mean()>.93: q_=cv2.GaussianBlur(p,(0,0),B*.16); out.append((p-.75*(q_-q_.mean((0,1))*.5),y))
    return out if len(out)>=8 else None
def quilt(src,ok,need,ang,coh,rng,turn=True):
    """pieces of src (where ok) sewn over need, each chosen to fit what lies there already; from both seen edges to the back"""
    H,W=ok.shape; 
    for B in (112,88,64,44): 
        bk=bank(src,ok,ang,coh,rng,B,turn=turn)
        if bk: break
    if not bk: return None
    O=B*3//8; out=np.where(ok[...,None],src,0).astype('f4'); have=ok.copy(); Q=np.array([p for p,_ in bk]); Q=np.concatenate([Q,Q[:,:,::-1]]); Y=np.array([y for _,y in bk]*2); used=np.zeros(len(Q)); S=B-O; tx=list(range(0,W-B+1,S))+[W-B]; Bl=np.array([cv2.blur(q,(5,5)) for q in Q]); sc_=max(.3,Bl.std()*4)
    for x in sorted(tx,key=lambda x:min(x,W-B-x)):
        off=int(rng.integers(0,S))
        for y in sorted({min(H-B,max(0,y_-off)) for y_ in range(0,H+S,S)}):
            h=have[y:y+B,x:x+B]; nd=need[y:y+B,x:x+B]&~h
            if not nd.any(): continue
            T_=out[y:y+B,x:x+B]; e=.06*np.abs(Y-y-B/2)/H+used*.06*sc_
            if h.any(): t=cv2.blur(T_,(5,5)); e=e+(((Bl-t)**2).mean(3)*h).sum((1,2))/h.sum()
            k=int(np.argmin(e+rng.random(len(e))*.08*sc_)); used[k]+=1; q=Q[k]; err=np.abs(Bl[k]-cv2.blur(T_,(5,5))).mean(2); ins=cv2.distanceTransform(h.astype(np.uint8),cv2.DIST_L2,3); a=np.where(h,np.clip(1-ins/(O*.6)-err*1.2,0,1),1).astype('f4'); a=np.where(h,cv2.blur(a,(3,3)),1.)[...,None]; out[y:y+B,x:x+B]=T_*(1-a)+q*a; have[y:y+B,x:x+B]=True
    return out
def kind_of(L_,ok,px):
    """how much strands run together: near 1 straight, small curly"""
    gx,gy=cv2.Sobel(L_,cv2.CV_32F,1,0),cv2.Sobel(L_,cv2.CV_32F,0,1); s_=max(1.5,.004/px); J=[cv2.GaussianBlur(q,(0,0),s_) for q in (gx*gx,gy*gy,gx*gy)]; c=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/np.maximum(J[0]+J[1],1e-9); w=(J[0]+J[1])*ok; return float((c*w).sum()/max(w.sum(),1e-9)),J
def NT_px(o): return int(NT/(o.P.shape[0]-1)*TH)
def dress(s,o,rng=None,log=print):
    rng=rng or np.random.default_rng(3); N=len(s.im); In=(lin(s.im/255.)*np.exp(s.hgain)).astype('f4'); P,n=lay(o,s); u=project(s.M,P,N); v=s.eye-P; cs=(v*n).sum(-1)/np.linalg.norm(v,axis=-1); cs=cs.astype('f4'); az=((np.arange(TW)+.5)/TW*2-1)*np.pi; nr=o.P.shape[0]; row=(np.arange(TH)+.5)/TH*(nr-1)
    hp=samp(o.H.astype('f4'),u[...,0],u[...,1])*samp(s.ins,u[...,0],u[...,1]); outside=samp(s.ins,u[...,0],u[...,1])<.5; col=np.stack([samp(In[...,j],u[...,0],u[...,1],cv2.INTER_LINEAR) for j in range(3)],-1); wv=A.smooth(.16,.40,cs)*(cs>0)
    # what of it is hair where the picture did not look
    from scipy.spatial import cKDTree
    g=G(); ext=np.nonzero((g.G['skin_exterior']>.5)&~(g.G['ears']>.5)&~(g.G['eye_sockets']>.5))[0]; d,j=cKDTree(s.P[ext]).query(P[::8,::8].reshape(-1,3),k=4); w=1/(d+1e-3); sc=(scalp_of(None)[ext][j]*w).sum(1)/w.sum(1); sc=cv2.resize(sc.reshape(P[::8,::8].shape[:2]).astype('f4'),(TW,TH),interpolation=cv2.INTER_LINEAR); sc=A.smooth(.3,.7,sc+.12*cv2.resize(rng.normal(size=(20,TW//4)).astype('f4'),(TW,TH)))
    ragged=cv2.GaussianBlur(rng.normal(size=(1,TW)).astype('f4'),(0,0),6)*8+cv2.GaussianBlur(rng.normal(size=(1,TW)).astype('f4'),(0,0),1.5)*2
    if o.long: tip=np.interp(np.abs(az),[0,np.pi/2,np.pi],[0,0,0])+np.where(az>0,o.end[0],o.end[1]); f=.5-.5*np.cos(np.clip((np.abs(az)-np.pi*.5)/(np.pi*.5),0,1)*np.pi); tip=tip*(1-f)+np.mean(o.end)*f; back=A.smooth(-.004,.012,P[...,2]-(tip+.006*ragged[0]+.004)[None]); front=A.smooth(np.radians(42),np.radians(62),np.abs(az))[None]; dflt=back*np.maximum(front,(row<NT*.75)[:,None]*1.)
    else: dflt=sc
    if o.what=='cloth': dflt=np.maximum(dflt,(np.abs(az)>1.2)[None]*1.)
    air=samp((s.mask[...,0]+(s.mask[...,4] if o.what!='cloth' else 0)).astype('f4'),u[...,0],u[...,1]); full=(dflt if not o.long else np.where((P[...,2]>(np.where(az>0,o.end[0],o.end[1])+.01+.004*ragged[0])[None])&((row<NT*.8)[:,None]|(np.abs(az)>1.05)[None]),1.,dflt)); hp=np.maximum(hp,np.clip(air*1.3,0,1)*full*(1-A.smooth(.42,.68,cs)))
    top_=slice(0,NT_px(o)); sk2=samp((s.mask[...,2]+s.mask[...,3]).astype('f4'),u[...,0],u[...,1])*samp(s.ins,u[...,0],u[...,1]); hp[top_]=np.maximum(hp[top_],np.maximum.accumulate(hp[top_][::-1],0)[::-1]*(1-A.smooth(.80,.95,cs[top_]))*(1-A.smooth(.1,.4,sk2[top_]))); up_=np.zeros_like(hp); ins_=~outside; first=np.where(ins_.any(0),ins_.argmax(0),TH); rr_=np.arange(TH)[:,None]; above=outside&(rr_<first[None])&(np.abs(az)<np.radians(100))[None]; v_=hp[np.clip(first+3,0,TH-1),np.arange(TW)]; gapmm=(first[None]-rr_)*float(np.linalg.norm(np.diff(P[:,TW//2],axis=0),axis=1)[:TH//2].mean())*1000; ext_=np.maximum(np.where(v_>.3,1.,0)[None],A.smooth(2,12,gapmm)) if o.kind=='hair' or o.what=='cloth' else np.zeros_like(hp); dflt=np.where(above,np.maximum(dflt,ext_),dflt); wv=np.where(above,0,wv); hp=np.where(outside,dflt,hp); al=hp*wv+dflt*(1-wv); al=al.astype('f4')
    if not o.long and o.what!='cloth' and max(o.ear)<.7:      # beside bare ears hair grows only where it grows
        sd=cv2.dilate(sc.astype('f4'),np.ones((25,25))); lowr=A.smooth(CZ-.004,CZ-.020,P[...,2]); al=al*(1-lowr*(1-A.smooth(.2,.6,cv2.GaussianBlur(sd,(0,0),4))))
    if o.what=='cloth': below=outside&(np.arange(TH)[:,None]>TH*.6); al=np.where(below,1.,al).astype('f4')
    # colours of what is surely hair
    sure=(hp>.93)&(cs>.30)&~outside; sure=cv2.erode(sure.astype(np.uint8),np.ones((5,5)))>0
    if sure.sum()<1500: sure=(hp>.8)&(cs>.18)&~outside
    if sure.sum()<300: return None
    l=np.log(np.maximum(col,3e-4)); Lb=lambda m,sg:cv2.GaussianBlur(l*m[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(m,(0,0),sg),1e-3)[...,None]; m=sure.astype('f4'); mean=np.median(l[sure],0); roll=lambda x:np.roll(x,TW//2,1)
    lowf=push(np.concatenate([Lb(m,28)]*2,1).astype('f4'),np.concatenate([m]*2,1))[:,TW//2:TW//2+TW]; lowf=np.roll(lowf,TW//2,1); far=cv2.GaussianBlur(np.concatenate([m]*3,1),(0,0),70)[:,TW:2*TW,None]; far=A.smooth(0,.12,far); lowf=lowf*far+mean*(1-far); lowf=np.concatenate([lowf]*3,1); lowf=cv2.GaussianBlur(lowf,(0,0),10)[:,TW:2*TW]
    big=push(np.concatenate([Lb(m,60)]*3,1).astype('f4'),np.concatenate([m]*3,1))[:,TW:2*TW]; ev=(big-mean)*.40*np.clip(far,0,1); l=l-ev; lowf=lowf-ev
    hi=l-Lb(m,28); need=np.ones_like(sure); lum=l.mean(2).astype('f4'); px=float(np.median(np.linalg.norm(P[:,1:]-P[:,:-1],axis=2)[TH//3:])); o.coh,J=kind_of(np.where(sure,hi.mean(2),0).astype('f4'),sure,px); ang=.5*np.arctan2(2*J[2],J[0]-J[1]); ang=np.where(ang>np.pi/2,ang-np.pi,ang); co=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/np.maximum(J[0]+J[1],1e-9); q=quilt(roll(hi),roll(sure),roll(need),roll(ang),roll(co),rng,turn=o.what!='cloth'); 
    if q is None: q=roll(np.zeros_like(hi))
    q=np.concatenate([q]*3,1); q=(q-.95*cv2.GaussianBlur(q,(0,0),13))[:,TW:2*TW]; syn=roll(q)+lowf; a=cv2.GaussianBlur(cv2.erode(sure.astype('f4'),np.ones((7,7))),(0,0),3)[...,None]; o.col=np.exp(l*a+syn*(1-a)); o.alpha=al; o.sure=sure; o.mean=np.exp(mean); lum=np.log(np.maximum(o.col.mean(2),1e-4)).astype('f4'); px=np.linalg.norm(np.diff(P,axis=1),axis=2).mean(); px=float(np.median(np.linalg.norm(P[:,1:]-P[:,:-1],axis=2)[TH//3:])); _,o.J=kind_of(lum,sure,px); o.lum=lum; o.px=px; o.TP=P; o.Tn=n; o.sc=sc; s.hairtone=np.stack([o.mean,o.mean]); log(s.name,'strands run together %.2f'%o.coh,'mean colour',b8(srgb(o.mean)).tolist()); return o
def strands(kind,rng,W=64,H=512,n=8):
    """n locks side by side, roots above: how opaque, and the tone of each strand"""
    S=4; out=np.zeros((H,W*n,2),'f4'); 
    for k in range(n):
        a=np.zeros((H,W*S),np.uint8); b=np.full((H,W*S),128,np.uint8); m={'straight':(46,.035,1.6),'wavy':(42,.10,2.2),'curly':(30,.24,4.5)}[kind]; ph=rng.random()*6.28; amp=m[1]*rng.uniform(.6,1.3)
        for _ in range(m[0]):
            x0=np.clip(rng.normal()*.2,-.42,.42)+.5; x1=.5+(x0-.5)*rng.uniform(.4,1.3)+rng.normal()*.05; t=np.linspace(rng.uniform(0,.15),rng.uniform(.60,1.),48); p=ph+rng.normal()*.30; x=x0+(x1-x0)*t+amp*np.sin(t*6.28*m[2]+p)*(.3+.7*t); q=np.stack([x*W*S,t*H],1); tone=int(np.clip(128+rng.normal()*34,40,230)); w0=rng.uniform(2.2,4.6) if kind!='curly' else rng.uniform(3,5.5)
            for a_,b_,tt in zip(q[:-1],q[1:],t): p0,p1=tuple(np.round(a_*16).astype(int).tolist()),tuple(np.round(b_*16).astype(int).tolist()); w_=max(1,int(round(w0*(1-.6*tt)))); cv2.line(a,p0,p1,255,w_,cv2.LINE_AA,4); cv2.line(b,p0,p1,tone,w_+1,cv2.LINE_8,4)
        out[:,k*W:k*W+W,0]=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)/255.; out[:,k*W:k*W+W,1]=cv2.resize(b,(W,H),interpolation=cv2.INTER_AREA)/255.
    return out
def samp_cs(s,o): v=s.eye-o.TP; return ((v*o.Tn).sum(-1)/np.linalg.norm(v,axis=-1))[::4,::4]
def locks(s,o,rng=None,count=900,seg=7,Lmax=None,wmul=1.,every=False):
    """ribbons over the shell, each along the strands of its picture there. -> places, slopes, place in the shell's picture, place in the picture of strands, triangles"""
    rng=rng or np.random.default_rng(5); kind='curly' if o.coh<(.50 if o.top>.034 else .40) else 'wavy' if o.coh<.66 and o.long else 'straight'; o.lockkind=kind; o.strands=strands(kind,rng); P,n=o.TP,o.Tn; dx=np.gradient(P,axis=1); dy=np.gradient(P,axis=0); sx,sy=np.linalg.norm(dx,axis=2),np.linalg.norm(dy,axis=2); area=(sx*sy)[::4,::4]
    J=[q[::1,::1] for q in o.J]; th=.5*np.arctan2(2*J[2],J[0]-J[1])+np.pi/2; tx,ty=np.cos(th),np.sin(th); f=np.where(ty<0,-1,1); tx,ty=tx*f,ty*f; c=np.sqrt((J[0]-J[1])**2+4*J[2]**2)/np.maximum(J[0]+J[1],1e-9); k_=A.smooth(.25,.6,c); ty=ty*k_+1.*(1-k_); tx=tx*k_; tx=cv2.GaussianBlur(tx.astype('f4'),(0,0),4); ty=cv2.GaussianBlur(ty.astype('f4'),(0,0),4)
    al=o.alpha[::4,::4]; tk=np.linalg.norm(P-o.TPin,axis=2)[::4,::4]; sq=samp_cs(s,o); w=area*(al>.6)*(1. if every else np.clip(tk/.006,.1,1)*(1-.88*A.smooth(.35,.62,sq))); w=w.ravel()/w.sum(); idx=rng.choice(len(w),count,p=w); yy,xx=np.unravel_index(idx,al.shape); yy=yy*4+rng.integers(0,4,count); xx=xx*4+rng.integers(0,4,count)
    VP,VN,U0,U1,Tr=[],[],[],[],[]; Lb=dict(straight=.085,wavy=.075,curly=.045)[kind]; Lb=Lb if o.long else min(Lb,.018+1.3*o.top) ; wid=dict(straight=.011,wavy=.013,curly=.016)[kind]*(1 if o.long else .85); Lb=Lb if Lmax is None else Lmax; wid*=wmul; lift=(.0055 if o.long else min(.006,.002+.2*o.top))
    for x,y in zip(xx.astype(float),yy.astype(float)):
        L_=Lb*rng.uniform(.6,1.3); h=L_/seg; up=rng.uniform(-.15,1.)*lift; ln=rng.integers(0,o.strands.shape[1]//64); pts=[]; q=[]; spin=rng.normal()*(.9 if kind=='curly' else .10); wd=wid*rng.uniform(.7,1.3)
        x_,y_=x,y; ok=True
        for k in range(seg+1):
            i,j=int(np.clip(y_,0,TH-1)),int(x_)%TW; pts.append((x_,y_)); d=np.array([tx[i,j]*sx[i,j],ty[i,j]*sy[i,j]]); 
            if spin: ca,sa=np.cos(spin),np.sin(spin); d=np.array([d[0]*ca-d[1]*sa,d[0]*sa+d[1]*ca])
            d/=max(np.linalg.norm(d),1e-9); x_+=d[0]*h/max(sx[i,j],2e-5); y_+=d[1]*h/max(sy[i,j],2e-5)
            if y_<1 or abs(d[0]*h/max(sx[i,j],2e-5))>60: ok=False; break
        if not ok or len(pts)<seg+1: continue
        pts=np.array(pts); ii=np.clip(pts[:,1],0,TH-1).astype(int); jj=pts[:,0].astype(int)%TW; p=P[ii,jj].copy(); nn=n[ii,jj]; over=np.maximum(pts[:,1]-(TH-1),0)[:,None]*sy[ii,jj][:,None]; p[:,2]-=over[:,0]
        if (o.alpha[ii,jj][:3]<.4).any(): continue
        t=np.linspace(0,1,seg+1); e=(up*np.sin(np.pi*np.minimum(t*1.0,1)**.8)+.0008+t**2*lift*rng.uniform(-.3,.9))[:,None]; e=e-(t[:,None]<.02)*.0015; p=p+nn*e; tg=np.gradient(p,axis=0); tg/=np.maximum(np.linalg.norm(tg,axis=1,keepdims=True),1e-9); b_=np.cross(nn,tg); b_/=np.maximum(np.linalg.norm(b_,axis=1,keepdims=True),1e-9); roll_=rng.normal()*.35; b2=b_*np.cos(roll_)+nn*np.sin(roll_); m=len(VP)*(2*(seg+1)); a_=p-b2*wd/2; c_=p+b2*wd/2; VP.append(np.stack([a_,c_],1).reshape(-1,3)); VN.append(np.repeat(nn,2,0)); U0.append(np.repeat(np.stack([(pts[:,0]+.5)/TW,(np.clip(pts[:,1],0,TH-1)+.5)/TH],1),2,0)); U1.append(np.stack([np.tile([(ln*64+2)/o.strands.shape[1],(ln*64+62)/o.strands.shape[1]],seg+1),np.repeat(t,2)],1)); Tr.append(np.concatenate([[[m+2*k,m+2*k+1,m+2*k+2],[m+2*k+1,m+2*k+3,m+2*k+2]] for k in range(seg)]))
    if not VP: return None
    return [np.concatenate(q) for q in (VP,VN,U0,U1,Tr)]
VH='''#version 330
in vec3 p,n; in vec2 u0,u1; uniform mat4 M; out vec3 P,N; out vec2 U0,U1; void main(){ P=p; N=n; U0=u0; U1=u1; gl_Position=M*vec4(p,1.); }'''
FH='''#version 330
in vec3 P,N; in vec2 U0,U1; uniform int mode; uniform sampler2D C,A2,SH; uniform vec3 eye,Ld,Lc,sky,ground,fill,Fd; uniform mat4 LM; uniform float cloth; out vec4 o;
float ign(vec2 p){ return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715)))); }
float shadow(vec3 p){ vec4 q=LM*vec4(p,1.); vec3 c=q.xyz*.5+.5; float s=0.; float a=ign(gl_FragCoord.yx)*6.283; for(int i=0;i<16;i++){ float r=sqrt((float(i)+.5)/16.)*.03,b=a+float(i)*2.39996; float z=texture(SH,c.xy+vec2(cos(b),sin(b))*r).r; s+=smoothstep(-.05,-.012,z-c.z); } return s/16.; }
void main(){ vec4 c=texture(C,U0); float a=mode==1?c.a:min(1.,c.a*1.4)*texture(A2,U1).r*1.2; if(mode==0) c.rgb=textureLod(C,U0,3.5).rgb; if(mode==2) a=c.a; float cut=.12+.76*ign(gl_FragCoord.xy); if(a<(mode==0||mode==1?cut:.5)) discard; if(mode==2){ o=vec4(1); return; }
 vec3 n=normalize(N),v=normalize(eye-P); bool behind=dot(n,v)<-.05&&!gl_FrontFacing&&mode==1; float in_=dot(n,v)<-.12?.30:1.; if(dot(n,v)<0.) n=normalize(n-1.6*dot(n,v)*v); vec3 alb=pow(c.rgb,vec3(2.2)); if(mode==0) alb*=exp((texture(A2,U1).g-.5)*2.6); float h=n.z*.5+.5; vec3 amb=mix(ground,sky,h)+fill*max(dot(n,Fd)*.6+.4,0.); float nl=clamp((dot(n,Ld)+.35)/1.35,0.,1.); vec3 r=alb*(amb+Lc*nl*mix(.45,1.,shadow(P+n*.004)))*in_; r+=(1.-cloth)*in_*.018*(Lc*pow(max(1.-abs(dot(normalize(cross(n,vec3(0,1,0))),normalize(v+Ld))),0.),12.))*.5; o=vec4(r,1.); }'''
_ph=None
class Hair:
    def __init__(s,o,cards=True):
        global _ph
        c=ctx(); 
        if _ph is None: _ph=c.program(vertex_shader=VH,fragment_shader=FH)
        nr,na=o.P.shape[:2]; n=grid_normals(o.P); uu=np.arange(na)/NA; vv=np.arange(nr)/(nr-1); g0=np.stack(np.meshgrid(uu,vv),-1); d=np.concatenate([o.P,n,g0,g0*0],-1).reshape(-1,10).astype('f4'); i=np.arange(nr*na).reshape(nr,na); t=np.concatenate([np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,3)])
        a=cv2.remap(cv2.dilate(o.alpha,np.ones((15,15))),(g0[...,0]*TW).astype('f4').clip(0,TW-1),(g0[...,1]*TH).astype('f4').clip(0,TH-1),cv2.INTER_LINEAR).ravel(); t=t[(a[t]>.02).any(1)]; s.tris=len(t); s.cloth=float(o.what=='cloth'); s.o=o
        rgba=np.dstack([b8(srgb(o.col)),b8(o.alpha)]); s.C=tex(rgba); s.C.repeat_x=True; s.parts=[(c.buffer(d.tobytes()),c.buffer(t.astype('u4').tobytes()),1)]; s.data=[(d,t)]
        if cards and o.what!='cloth' and o.cards is not None: VP,VN,U0,U1,Tr=o.cards; d=np.concatenate([VP,VN,U0,U1],1).astype('f4'); s.parts.append((c.buffer(d.tobytes()),c.buffer(Tr.astype('u4').tobytes()),0)); s.tris+=len(Tr); s.A2=tex((o.strands*255).astype(np.uint8)); s.data.append((d,Tr))
        else: s.A2=tex(np.full((4,4,2),255,np.uint8))
        s.vas=[(c.vertex_array(_ph,[(v,'3f 3f 2f 2f','p','n','u0','u1')],i_,skip_errors=True),m) for v,i_,m in s.parts]
    def shadow(s,lm):
        setu(_ph,'LM',lm.T); setu(_ph,'M',lm.T); s.C.use(8); setu(_ph,'C',8); setu(_ph,'mode',2); s.vas[0][0].render()
    def draw(s,M,eye,l,Ld,lm,tt):
        p=_ph; s.C.use(8); s.A2.use(9); tt.use(5)
        for k,v in dict(M=M.T,LM=lm.T,eye=eye,Ld=Ld,Lc=np.array(l['Lc']),sky=np.array(l['sky']),ground=np.array(l['ground']),fill=np.array(l['fill']),Fd=np.array(l['Fd'],float)/np.linalg.norm(l['Fd']),C=8,A2=9,SH=5,cloth=s.cloth).items(): setu(p,k,v)
        for va,m in s.vas: setu(p,'mode',m); va.render()
    def free(s):
        for va,_ in s.vas: va.release()
        for v,i,_ in s.parts: v.release(); i.release()
        s.C.release(); s.A2.release()
def settle(s,o):
    """hair begins at the skin: the shell comes down to it along the hairline"""
    N=len(s.im); u=project(s.M,o.P,N); n=grid_normals(o.P); v=s.eye-o.P; cs=(v*n).sum(-1)/np.linalg.norm(v,axis=-1); h=samp(o.H.astype('f4'),u[...,0],u[...,1]); ins=samp(s.ins,u[...,0],u[...,1]); sk_=samp((s.mask[...,2]+s.mask[...,3]).astype('f4'),u[...,0],u[...,1]); no=(sk_>.55)&(h<.4)&(cs>.2)&(ins>.5); nr=no.shape[0]; no[int(NT*1.0):]&=(not o.long); up=np.zeros_like(no); 
    if not o.long: 
        from scipy.spatial import cKDTree
        g=G(); ext=np.nonzero((g.G['skin_exterior']>.5)&~(g.G['ears']>.5)&~(g.G['eye_sockets']>.5))[0]; d,j=cKDTree(s.P[ext]).query(o.P.reshape(-1,3)); no|=((scalp_of(None)[ext][j].reshape(no.shape)<.4)&(cs<.2))
    from scipy.spatial import cKDTree
    if not no.any(): return
    d=cKDTree(o.P[no]).query(o.P.reshape(-1,3))[0].reshape(no.shape); reach=.016+.25*max(0,o.top-.01) if not o.long else .022; k=.12+.88*A.smooth(0,reach,d); k=np.maximum(k,A.smooth(.0,-.25,cs)*0); r=o.Rin+(o.r-o.Rin)*k; from scipy.ndimage import gaussian_filter as gf; r=gf(r,(.7,.7),mode=('nearest','wrap')); r=np.maximum(r,o.Rin+.0012); r[:,-1]=r[:,0]; o.r=r; o.P=at(r,o.cx,o.az,o.pol,o.z)
def roots(s,o):
    """the skin under and between the hair has its colour"""
    size=s.l.shape[0]; 
    if hasattr(o,'mean') and o.what!='cloth':
        sc=region(scalp_of(None),size); V_=G().V0; may=region(np.clip(np.maximum(A.smooth(.300,.318,V_[:,1])*(V_[:,2]>-.2),A.smooth(.3,.7,scalp_of(None))),0,1),size); h=np.where(s.csU>.3,A.smooth(.5,.9,s.hU),A.smooth(.3,.8,sc)); h=h*may; h=np.maximum(h,A.smooth(.3,.8,sc)*(s.csU<.45)); h=cv2.GaussianBlur(h.astype('f4'),(0,0),2)[...,None]*.9; n=cv2.GaussianBlur(np.random.default_rng(1).normal(size=(size,size)).astype('f4'),(0,0),1.2)[...,None]; t=np.log(o.mean)-.15+n*.5; s.l=s.l*(1-h)+t*h; s.scalp=h[...,0]
        hb=cv2.GaussianBlur((s.hU*s.seenU).astype('f4'),(0,0),size*.006); front=region(A.smooth(.02,.05,G().V0[:,2]),size); wh=(A.smooth(.05,.30,hb)*A.smooth(.30,.50,s.csU)*s.seenU*front*may).astype('f4'); wh=cv2.GaussianBlur(wh,(0,0),1.5)[...,None]; s.l=s.l*(1-wh)+np.minimum(s.lraw,s.t+.25)*wh      # the line of the hair as the picture has it, soft
def shorn(s,o):
    """little hair: what was seen of it lies on the skull; the rest of the skull gets the same"""
    size=s.l.shape[0]; sc=region(scalp_of(None),size); h=s.hU*(s.csU>.35); m=(h>.6)&(s.w>.25); rng=np.random.default_rng(2)
    print(s.name,'shorn: seen hair',int(m.sum()),s.what)
    if m.sum()<400 or s.what=='bald' and s.crown[0]<.1 and m.sum()<3000: return
    t=np.median(s.l[m],0); k=np.clip(m.sum()/8000.,0,1); hi=s.l-cv2.GaussianBlur(s.l,(0,0),4); amp=hi[m].std(); n=cv2.GaussianBlur(rng.normal(size=(size,size)).astype('f4'),(0,0),.9); n=n/n.std()*amp; g=G(); P,on=places(g.V0,size)
    if s.what=='bald': sc=sc*A.smooth(.385,.350,P[...,1])      # a crown of hair round the sides only
    a=A.smooth(.3,.75,sc)*(1-A.smooth(.2,.7,s.w)); a=cv2.GaussianBlur(a.astype('f4'),(0,0),3)[...,None]; s.l=s.l*(1-a)+(t+n[...,None])*a; s.hairtone=np.stack([np.exp(t)]*2)
def hair(s,log=print):
    o=shell(s,log); 
    if o.kind in ('bald','shaved'): shorn(s,o); return o
    settle(s,o)
    Pin=at(np.minimum(o.r,o.Rin+.0005),o.cx,o.az,o.pol,o.z); keep=o.P; o.P=Pin; o.TPin=lay(o,s)[0]; o.P=keep
    if dress(s,o,log=log) is None: o.kind='bald'; return o
    o.cards=locks(s,o) if o.what!='cloth' else None; roots(s,o); return o
