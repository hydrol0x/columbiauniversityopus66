"""nose of the sedan: one smooth corner surface out of which lamp, bumper corner and channel are cut; beam, lower lip, openings with our own bars"""
from car_panels import *
sd=lambda a,b,n=30:np.linspace(a,b,n)
def box(T,B,D,w,k=8):
    """dark box behind an opening: floor, roof, sides and back"""
    b=lambda c,k=k:Cv(c.f[::8]+A([0,w,0]),k); mir=lambda c:Cv(c.f*[-1,1,1],8); o=[]; T0,B0=full(T,k),full(B,k); T1,B1=full(b(T),k),full(b(B),k); D1=b(D,4); q=lambda c,e,n=40:np.stack([c(sd(0,1,n)),e(sd(0,1,n))],1)
    for G in (q(T0,T1),q(B0,B1),q(D,D1),q(mir(D),mir(D1)),q(T1,B1)): o.append(mesh(G))
    return merge(o)
def front_end(o,pat,n,half,arc,aw,LO,C0):
    import car_panels_sedan as Z; q,S,trim,near,lin,GAP,R0=Z.Q,Z.S,Z.trim,Z.near,Z.lin,Z.GAP,Z.R0; BODY,GLASS,DARK,LAMP,BAR=1,2,3,5,6; mir=lambda c:Cv(c.f*[-1,1,1],12); ar=Z.view(arc,1,R0)
    cl=q['chan'].f[-1]; lipo=S.side([q['cornA'].f[-1][1:],[-1.88,.312],[-1.64,.315]],k=2); lipo=Cv(np.r_[[q['cornA'].f[-1]],lipo.f[40:]],3)
    X=S.X; m=(X[:,0]>.42)&(X[:,1]<-1.60)&(X[:,2]>.30)&(X[:,2]<.86); X=X[m]; inp=lambda P,L:Z.signed2(L,P)
    f0=Field([X[:5]],X,(1,1)); poly=lambda *c:np.concatenate([f0.uv(x) for x in c]); pock=poly(q['chan'].f[::8],q['cornA'].f[::8],q['lip'].f[::-8],q['mS2'].f[::-8]); bonn=poly(q['lampT'].f[::8]); u=f0.uv(X); up=np.interp(u[:,0],bonn[:,0],bonn[:,1]); X=X[(inp(u,pock)*np.sign(inp(pock.mean(0)[None],pock))<0)&(u[:,1]<up+.01)&(u[:,1]<.83)]
    L=[(q['lampF'] if k=='lampT' else q[k]).f[::10] for k in ('lampT','lampB','lampI','mS1','chan','cornA')]+[lipo.f[::10],q['bg'],q['Fs'].on(S.side([[-1.76,.80],[-1.66,.76],[-1.62,.70]]).f[::20])]; bg_=q['bg'][np.argsort(q['bg'][:,1])]; yy,zz=[a.ravel() for a in np.meshgrid(sd(-1.93,-1.56,20),sd(.002,.13,8))]; fb=np.stack([np.full(len(yy),.85),yy,np.interp(yy,bg_[:,1],bg_[:,2])-zz],1); fb=fb[np.hypot(yy+1.3885,fb[:,2]-.36)>.375]; fb=q['Fs'].lay(fb); L=L+[q['bg'],q['bg'],fb]; F=Field(L,X,(8,7),reg=1e-10,fair=1e-7); o.info['corner lines, worst cm (lampT lampB lampI mS1 chan cornA lip)']=F.res; q['F']=F
    lt,lb,li,m1,chn,cA=[F.on(c) for c in L[:6]]; lp_=F.on(L[6]); en=F.on(S.side([[-1.62,.45],[-1.62,.70]]).f[::20])
    D=Cv(m1,1); sb=Cv(Z.snap(q['slotB'].f[::8],None,m1[0]),3); mt=Cv(Z.snap(q['mouthT'].f[::8],None,m1[-1]),3); beam=pat('beam',full(sb,6),full(mt,6),mir(D),D,mu=2,mv=1,only=lambda Y:Y[:,2]<.62); beamG=lambda:(lambda G:(G.__setitem__((0,slice(None),0),0),G)[1])(beam.grid(sd(.5,1,n(.6)),sd(0,1,12)))
    def soft(M,L,n2,own,w=.05):
        """no visible seam where two surfaces of one part meet: both take the mean normal at the joint, fading over w"""
        d,i=cKDTree(L).query(M[0]); k=np.clip(1-d/w,0,1); k=(k*k*(3-2*k)*.5)[:,None]; e,j=cKDTree(M[0]).query(L); n1=M[1][j]; return M[0],nm(M[1]+(nm(n2)-n1)[i]*k),M[2]
    LAMPQ=F.uv(np.r_[lt,lb[::-1],li[::-1]]); s0=np.sign(inp(LAMPQ.mean(0)[None],LAMPQ))[0]; M=F.mesh(*(lambda a:(a.min(0)-.02,a.max(0)+.02))(F.uv(np.r_[lt,lb,m1,chn,cA,lp_,en])),d=.009); inL=F.inside(np.r_[lt,lb[::-1],li[::-1]])
    wall=np.r_[li[:1]*0+m1[-1],chn[::1]]; 
    lamp=trim(M,lambda P:inL(P)-.0012-.002); X_,N_,T_=lamp; lamp=(X_-N_*.002,N_,T_); o.add(LAMP,hem(lamp,.002,.02))
    CH=F.uv(np.r_[lb,m1[1:],chn[1:],cA[1:],lp_[1:],[lp_[-1]+[.1,.1,0]],[lb[-1]+[.1,.1,0]]]); s1=np.sign(inp(F.uv(.5*(lb[len(lb)//2]+chn[-1])[None]),CH))[0]; ck=trim(M,F.inside(np.r_[lt[::-1],li[1:],m1[1:],chn[1:],cA[1:],lp_[1:],[lp_[-1]+[.1,.1,0]],[lb[-1]+[.1,.1,0]]],0.),lambda P:-inL(P)-GAP-R0,ar,lambda P:np.where(P[:,1]<-1.4,aw(1)(P),1.),lambda P:-P[:,1]-1.55)
    jn=F.on(np.r_[m1,lp_]); ck=F.lift(ck,q['flare']); G_=beamG(); nb=mesh(G_)[1].reshape(G_.shape)[-1]; nb=nb[cKDTree(G_[-1]).query(m1)[1]]; ck=soft(ck,m1,nb,False); o.add(BODY,hem(ck,R0,.03,lambda P:dist(P,jn)<.004))
    q['bm']=dict(lamp=[lt,lb,li],m1=m1,chn=chn,cA=cA,lipo=lp_)
    # beam between slot and lower opening, whole width
    G=beamG(); bmM=mesh(G); o.add(BODY,hem(soft(bmM,m1,F.nrm(F.uv(m1)),True),.006,.03,lambda P:half(P)|(dist(P,m1)<.004)))
    # lower lip, whole width, from the opening / channel floor down
    cA_=cA[-1]; lpq=Cv(np.r_[Z.snap(q['mouthB'].f[::8])],4); li_=Cv(Z.snap(q['lip'].f[::8],None,cA_),3); top=Cv(np.r_[lpq.f[::8],li_.f[30::8],lp_[1:]],14); ch=np.asarray(Z.L['chin']); lo=Cv(np.r_[[[0,ch[0,1],ch[0,2]]],ch[1:],LO.f[(LO.f[:,1]>-1.93)&(LO.f[:,1]<-1.60)][::4]],6); a,b=Cv(mirror(top),26),Cv(mirror(lo),10)
    lp=Patch(a,b,lin(a.f[0],b.f[0]),lin(a.f[-1],b.f[-1]),None,mu=1,mv=1)
    # channel: set in under its upper edge, runs out into the lip and into the frame of the opening
    tc=top.f; k0=np.argmin(np.linalg.norm(tc-q['mS2'].f[-1],axis=1)); k1=np.argmin(np.linalg.norm(tc-cA_,axis=1)); inn=lambda P,w:P-S.near(P)[1]*w; m2=Cv(Z.snap(q['mS2'].f[::8],m1[-1],tc[k0]),2); pt=Cv(inn(chn,.004+.016*np.linspace(0,1,len(chn))[:,None]),2); pi=m2; po=Cv(inn(cA,.020),3); po=Cv(Z.snap(po.f[::8],pt.f[-1],cA_),3); ua,ub=np.interp([k0,k1],np.arange(len(tc)),.5+.5*top.l); bt=Cv(a(sd(ua,ub,120)),12); pt=Cv(Z.snap(pt.f[::8],m2.f[0]),3)
    pk=Patch(pt,bt,pi,po,None,mu=1,mv=1)
    V=sd(0,1,16); sw=lambda G,u:G+(lambda N:N*np.sign((N*[.3,-1,-.1]).sum())*(.006*np.sin(np.pi*np.clip(V,0,1))[None]*np.clip((u-.5)/.02,1,1)[:,None])[...,None])(gnorm(G))
    lipg=lambda u:sw(lp.grid(u,V),u); u1,u2,u3=sd(.5,ua,n(.62)),sd(ua,ub,44),sd(ub,1,n(.3)); GF=lipg(np.r_[u1,u2[1:],u3[1:]]); GF[0,:,0]=0; i1=len(u1); i2=i1+len(u2)-1; G1,G2,G3=GF[:i1],GF[i1-1:i2],GF[i2-1:]; T=sd(0,1,44); GP=pk.grid(T,sd(0,1,34)); G2=G2.copy(); GP[:,-1]=G2[:,0]; ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); rr=.004+.056*ss(T/.2)*(1-ss((T-.45)/.45))
    sh=np.concatenate([GP,G2[:,1:]],1); s_=np.r_[sd(0,.68,34),sd(.68,1,16)[1:]][None,:,None]; wT=(ss(T/.35)*(1-ss((T-.40)/.55)))[:,None,None]; c_=GP[:,-1:]*1.15-.075*(GP[:,:1]+G2[:,-1:]); foot=sh*(1-wT)+wT*((1-s_)**2*GP[:,:1]+2*s_*(1-s_)*c_+s_**2*G2[:,-1:]); foot=seam(foot[:,:34],foot[:,33:],.006+.012*wT[:,0,0]); foot[0,-16:]=G2[0]; foot[-1,-16:]=G2[-1]
    fx=lambda M:(M[0]+F.nrm(F.uv(M[0]))*q['flare'](M[0])[:,None],M[1],M[2]); low=fx(merge([mesh(G1),mesh(foot),mesh(G3)])); jj=np.r_[G1[-1],G3[0]]; NF=mesh(GF)[1]; dj=np.where(low[0][:,2]<.36,dist(low[0],G1[-1]),9); dj=np.minimum(dj,dist(low[0],G3[0])); wj=(1-ss(dj/.02))[:,None]; low=(low[0],nm(low[1]*(1-wj)+NF[cKDTree(GF.reshape(-1,3)).query(low[0])[1]]*wj),low[2])
    o.add(BODY,hem(trim(low,ar,lambda P:-P[:,1]-1.55),.009,.04,lambda P:half(P)|(dist(P,lp_)<.005)|(dist(P,jj)<.0015)|(dist(P,np.r_[pt.f[::9],po.f[::9]])<.003)))
    # corner lamp in the outer side of the channel
    cB=q['cornB'].f[::16]; t=sd(0,1,len(cB)); cc=Cv(cA,3)(t); w=(np.sin(np.pi*np.clip(t,0,1))**.6)[:,None]; a_=inn(cc,.006); b_=a_+(inn(cB,.012)-a_)*1.0+A([-.020,-.004,0])*w; G=np.stack([a_*(1-s)+b_*s for s in sd(0,1,6)],1); o.add(LAMP,mesh(G))
    # openings
    o.add(DARK,box(mt,Cv(lpq.f[::8]+A([0,.004,-.008]),4),m2,.085),False); bf=Cv(q['bonF'].f[::8]-A([0,0,.012]),3); I=Cv(np.r_[bf.f[-1:],li[li[:,2]<bf.f[-1,2]-.003]],2); o.add(DARK,mesh(np.stack([I.f[::20]+A([.05,.03,0])*k for k in (0,.5,1)],1))); o.add(DARK,box(bf,sb,I,.085),False)
    def bar(T,B,D,t,h,dep,setb,m=80):
        """a bar at height t (0 top, 1 bottom) of an opening, thickness h, going back by dep"""
        P=Patch(T,B,mir(D),D,None); C=P(sd(.03,.97,m),np.full(m,t))+A([0,setb,0]); a=sd(0,2*np.pi,29); sq=lambda v:np.sign(v)*np.abs(v)**.55; sec=np.stack([np.zeros(29),dep/2-dep/2*sq(np.cos(a)),h/2*sq(np.sin(a))*(1-.35*(.5+.5*np.cos(a)))],1); G=C[:,None]+sec[None]; T_=tri(m,29); N=gnorm(G); cen=G.mean(1,keepdims=True); N*=np.sign(((G-cen)*N).sum()); return G.reshape(-1,3),N.reshape(-1,3),T_
    for t in (.21,.49,.77): o.add(BAR,bar(full(mt),full(lpq,8),m2,t,.030,.055,.024),False)
    [o.add(BAR,bar(full(bf),full(sb),I,t,.011,.03,.016),False) for t in (.36,.70)]
    q['E']=dict(bonF=q['bonF'].f,lampT=lt,lampI=li,lampB=lb,slotB=sb.f,mouthT=mt.f,mouthS=np.r_[m1,m2.f],mouthB=lpq.f,cornA=cA,chan=chn,lip=li_.f,bcr=q['bl'].f,bonS=q['bSc'].f); q['LIP']=lp
