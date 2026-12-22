import numpy as np,sys
from scipy.optimize import least_squares
sys.path.insert(0,'/home/user/columbiauniversityopus66/.claude/worktrees/agent-a2d57a06d48bf86c0/tools')
import video_match as v
F=v.focal(55.5)*4; print('f',F)
# order of names: pt -> function of dims
D0=dict(bh=.823,mw=.91,ms=.13,mh=.315,pw=.87,ps=.166,ph=.07,sw=1.408,sf=.266,sh=.45,j=.69,lx0=-.62,lx1=.62,g0=-.05,g1=.07,lz=.43,lh=.13); K=list(D0)
W=.981
def pts(d):
    r=dict(bTL=(-W,0,0),bTR=(W,0,0),bBL=(-W,0,-d['bh']),bBR=(W,0,-d['bh']))
    m,s,h=d['mw'],d['ms'],d['mh']; r.update(mBL=(-m,s,0),mBR=(m,s,0),mTL=(-m,s,h),mTR=(m,s,h)); p,q=d['pw'],d['ps']; r.update(pBL=(-p,q,h),pBR=(p,q,h),pTL=(-p,q,h+d['ph']),pTR=(p,q,h+d['ph']))
    a,f=d['sw'],-d['sf']; z=-d['bh']; r.update(sTL=(-a,f,z),sTR=(a,f,z),sBL=(-a,f,z-d['sh']),sBR=(a,f,z-d['sh'])); j=d['j']; r.update(jLT=(-j,0,0),jLB=(-j,0,z),jRT=(j,0,0),jRB=(j,0,z))
    b=-d['lz']-d['lh']/2; r.update(l0=(d['lx0'],0,b),l1=(d['lx1'],0,b),g0=(d['g0'],0,b),g1=(d['g1'],0,b),lt=(d['g1']+.01,0,b+d['lh'])); return r
V=[(1.2,300,640,dict(pTL=(527,33),pTR=(1535,64),pBL=(527,70),pBR=(1535,97),mTL=(506,72),mTR=(1550,101),mBL=(503,250),mBR=(1550,271),bTL=(427,263),bTR=(1610,283),bBL=(418,777),bBR=(1611,765),sTL=(48,882),sTR=(1935,856),jLT=(628,268),jLB=(615,775),jRT=(1433,277),jRB=(1432,768),l0=(646,549),l1=(1408,548),g0=(985,547),g1=(1056,546),lt=(1062,468))),
 (1.5,580,740,dict(pBL=(445,13),pBR=(1342,22),mTL=(429,16),mTR=(1357,25),mBL=(426,177),mBR=(1357,182),bTL=(362,186),bTR=(1411,188),bBL=(354,635),bBR=(1418,627),sTL=(62,700),sTR=(1698,682),sBL=(48,955),sBR=(1702,915),jLT=(536,184),jLB=(523,633),jRT=(1249,188),jRB=(1256,627),l0=(557,430),l1=(1226,429),g0=(849,430),g1=(911,429),lt=(916,360)))]
def proj(X,c):
    x,y,z,yaw,pit,rol=c; X=np.asarray(X)-(x,y,z); a,b,r=np.radians((yaw,pit,rol)); f=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); R=np.array([np.sin(a),-np.cos(a),0]); U=np.cross(R,f); cr,sr=np.cos(r),np.sin(r); R,U=R*cr+U*sr,U*cr-R*sr
    q=X@f; return 1280+F*(X@R)/q,720-F*(X@U)/q
def res(p,full=0):
    d=dict(zip(K,p[12:])); P=pts(d); o=[]
    for i,(k,ox,oy,m) in enumerate(V):
        for n,(u,w) in m.items(): x,y=proj(P[n],p[6*i:6*i+6]); o+=[x-(u/k+ox),y-(w/k+oy)]
    ang=np.r_[p[3:6]-(85.15,2.67,1.475),p[9:12]-(85.9,5.2,.1)]*12
    return np.array(o) if full else np.r_[np.array(o),(p[12:]-np.array(list(D0.values())))*20,ang]
if __name__=='__main__':
    p0=np.r_[(0,-4,.5,88,2,-1),(0,-4.8,.5,88,8,0),list(D0.values())]; r=least_squares(res,p0,loss='soft_l1',x_scale='jac'); e=res(r.x,1); print('rms px',np.sqrt((e**2).mean()),np.abs(e).max()); print(np.round(r.x[:12].reshape(2,6),3)); [print(k,round(D0[k],3),'->',round(a,3)) for k,a in zip(K,r.x[12:])]; np.save('/tmp/claude-0/s/948675706019/scratchpad/st/ped.npy',r.x)
