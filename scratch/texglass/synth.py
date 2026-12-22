import sys,math,numpy as np,cv2; sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad/texglass'); import shade as sh
from shade import *
def scene(cam,yaw,pitch,wins,W=1280,H=720,fov=55.,interior=2.4,lamps=.013,litf=.34,refl=.11,N=(0,-1,0)):
    """wins: list of (x,z centre, hw, hh, seed, code, mat, inst) on the wall y=0 facing -y"""
    a,b=math.radians(yaw),math.radians(pitch); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); s=np.cross(f,[0,0,1.]); s/=np.linalg.norm(s); u=np.cross(s,f); fl=H/2/math.tan(math.radians(fov)/2)
    yy,xx=np.mgrid[0:H,0:W]; d=f+((xx+.5-W/2)/fl)[...,None]*s+((yy+.5-H/2)/fl)[...,None]*u    # rows bottom up
    c=np.array(cam,float); t=-c[1]/np.where(d[...,1]>1e-4,d[...,1],np.nan); Q=c+d*t[...,None]; X,Z=Q[...,0],Q[...,2]
    P=[np.zeros((H,W,4),'f4') for _ in range(5)]
    for (x,z,hw,hh,seed,code,mat,inst) in wins:
        m=(abs(X-x)<hw)&(abs(Z-z)<hh); P[0][m]=np.concatenate([Q[m],np.full((m.sum(),1),M['M_'+mat]+(1000 if inst else 0))],1); P[1][m]=(0,-1,0,0); P[2][m]=np.stack([np.full(m.sum(),hw),np.full(m.sum(),hh),np.full(m.sum(),seed),X[m]-x],1); P[3][m]=np.stack([0*X[m]+code,Z[m]-z,np.full(m.sum(),.5),np.full(m.sum(),0.)],1); P[4][m]=(0,1,0,0); CODE[(x,z)]=code
    ubo=np.zeros(256,'f4'); ubo[160:164]=[*cam,0]; ubo[164:168]=[W,H,1/W,1/H]; ubo[236:240]=[0,.3,lamps,litf]; ubo[240:244]=[0,1,1500,interior]
    fr=Frame(); fr.h,fr.w=H,W; fr.t=[tx(p) for p in P]; fr.code=np.zeros((H,W),'f4')
    for (x,z,hw,hh,seed,code,mat,inst) in wins: fr.code[(abs(X-x)<hw)&(abs(Z-z)<hh)]=code
    fr.ubo=ctx.buffer(ubo.tobytes()); fr.win=P[0][...,3]>.5; fr.d=d/np.linalg.norm(d,axis=-1,keepdims=True); return fr
CODE={}
def render(fr,refl=True,ev=.9):
    global PS
    if sh.P is None: progs()
    fr.ubo.bind_to_uniform_block(0); sz=(fr.w,fr.h); g=[ctx.texture(sz,4,dtype='f4') for _ in range(3)]; fb=ctx.framebuffer(g); fb.clear(); pp={f'P{k}':fr.t[k] for k in range(5)}
    for k in 'si': draw(sh.P[k],fb,pp)
    e=np.frombuffer(g[2].read(),'f4').reshape(fr.h,fr.w,4)[...,:3].copy(); a=np.frombuffer(g[0].read(),'f4').reshape(fr.h,fr.w,4)[...,:3]**2; d=fr.d; nv=np.clip(d[...,1],0,1)
    R=d*[1,-1,1]; el=R[...,2]/np.maximum(np.hypot(R[...,0],R[...,1]),1e-3); az=np.arctan2(R[...,0],-R[...,1]); sky=np.where((el>.28+.06*np.sign(np.sin(az*7)))[...,None],np.array([5.,5.6,6.2]),np.array([.7,.65,.6])); sky=np.where((el<0)[...,None],.9,sky)
    F=a+(1-a)*((1-nv)**5)[...,None]; o=e+(F*sky if refl else 0); o=np.where(fr.win[...,None],o,np.array([1.0,.9,.75])); x=o*ev*.27; 
    for t in g+[fb]: t.release()
    return tone(x)
def tone(v):
    A=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]); I=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]])
    v=v@A.T; v=np.clip((np.log2(np.maximum(v,1e-10))+12.47393)/(4.026069+12.47393),0,1); x2=v*v; x4=x2*x2; v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; l=v@np.array([.2126,.7152,.0722]); v=np.maximum(v,0)**1.3*1.03; l=l[...,None]; v=l+(v-l)*1.2; v=v@I.T
    return (np.clip(v,0,1)*255).astype(np.uint8)[::-1,:,::-1]
if __name__=='__main__':
    r=np.random.default_rng(int(sys.argv[2]) if len(sys.argv)>2 else 3); w=[]
    for j in range(3):
        for i in range(-7,8): w.append((i*2.4,5.2+3.9*j,.62,1.05,float(r.random()),0,'GLASS',1))
    for i in range(-5,6): w.append((i*3.6,1.9,1.78,1.3,float(r.random()),0,'GLASS',1))
    fr=scene((0,-9,1.6),90,13,w); cv2.imwrite(sys.argv[1],render(fr))
