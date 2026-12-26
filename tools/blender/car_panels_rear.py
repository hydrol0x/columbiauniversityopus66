"""rear half of the sedan: flank surface behind the front door, roof end, rear glass, boot, lamps, bumper"""
from car_panels import *
sd=lambda a,b,n=30:np.linspace(a,b,n); ss=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); BODY,GLASS,DARK,LAMP,BAR,BLACK=1,2,3,5,6,7
yz=lambda P:np.asarray(P)[...,1:]
class Blend(Field):
    """the front field up to y0, the rear one from y1 on, one passing softly into the other"""
    def __init__(s,F,G,y0,y1): s.F,s.G,s.y=F,G,(y0,y1); s.a,s.v,s.d=F.a,F.v,F.d
    def at(s,q):
        q=np.asarray(q,float); y=(q[...,:1]-.80*s.a[0])/s.a[1]; w=ss((y-s.y[0])/(s.y[1]-s.y[0])); return np.where(w<1,s.F.at(q),0)*(1-w)+np.where(w>0,s.G.at(q),0)*w      # by place along the car: outside their own half the fields run away
def pip(poly,P):
    """points of the plane inside a closed line"""
    a=np.asarray(poly); b=np.roll(a,-1,0); r=np.zeros(len(P),bool)
    for (x0,y0),(x1,y1) in zip(a,b): c=(y0>P[:,1])!=(y1>P[:,1]); r^=c&(P[:,0]<(x1-x0)*(P[:,1]-y0)/(y1-y0+1e-12)+x0)
    return r
def flank(Z,F):
    """rear flank field through the measured lines; the old sheet, moved out to the lines, only fills in between"""
    B,q,S=Z.B,Z.Q,Z.S; X=S.xy; R=q['R'].f[::16]; R=R[R[:,1]>.0]; L=[B['edge'],B['qwO'],B['beltR'],B['bump'],B['arch'],B['seam'],B['bootS'],B['rgS'],B['lampT'][:16],B['lampB'][:14],R]
    k=(X[:,1]>-.45)&(X[:,1]<2.2)&(X[:,2]>.20)&(X[:,0]>.4); X=X[k]; win=np.r_[yz(B['beltR'])+[0,.004],yz(B['qwO'])[::-1],yz(B['seam'])[::-1],[[-.95,.96]]]; k=~pip(win,yz(X)); k&=~((np.hypot(X[:,1]-1.3885,X[:,2]-.34)<.40)|((np.abs(X[:,1]-1.3885)<.39)&(X[:,2]<.36)))
    k&=~((X[:,1]>1.8)&(X[:,0]<np.interp(X[:,1],B['bootS'][:,1],B['bootS'][:,0])+.01)); k&=~((X[:,1]>1.06)&(X[:,1]<1.82)&(X[:,0]<np.interp(X[:,1],B['rgS'][:,1],B['rgS'][:,0])+.01)); k&=~((X[:,1]<=1.06)&(X[:,2]>1.02)&(X[:,0]<np.interp(X[:,1],q['R'].f[:,1],q['R'].f[:,0])+.005)); k&=~((X[:,1]>2.05)&(X[:,2]<.80)); k&=~((X[:,1]<.25)&(X[:,2]>.985)); X=X[k]; X=X[::max(1,len(X)//9000)]
    P=np.concatenate([l for i,l in enumerate(L) if i!=4]); Y,N=S.near(P); d=((P-Y)*N).sum(1); D=np.linalg.norm(X[:,None]-P[None],axis=2); w=np.exp(-(D/.16)**2); h=(w*d).sum(1)/(w.sum(1)+.6); X=X+S.near(X)[1]*h[:,None]; front=F.on(X); t=X[:,1]<.1; X[t]=front[t]
    G=Field(L,X,(14,12),d=F.d,reg=1e-11,wp=Z.WP,fair=Z.FAIR); r=np.abs(((G.on(X)-X)*G.d).sum(1)); return G,(np.median(r)*100,np.quantile(r,.95)*100)
def rear_end(o,n,half,M,F):
    """o: list of parts, M: raw flank mesh on the blended field F"""
    import car_panels_sedan as Z; B,q,S,trim,near,GAP,R0,LOW=Z.B,Z.Q,Z.S,Z.trim,Z.near,Z.GAP,Z.R0,Z.LOW; mir=lambda c:Cv(c.f*[-1,1,1],12); g=GAP+R0; YE=.72; flare=lambda X:q['flare'](X*[1,-1,1]); lift=lambda K,M_:K.lift(M_,flare)
    edge=F.lay(B['edge']); dBf=B['dBf']; bel=B['beltR'].copy(); b0=q['be'].f[-1]; bel[:,2]+=(b0[2]-np.interp(b0[1],bel[:,1],bel[:,2]))*np.exp(-np.maximum(bel[:,1]-b0[1],0)/.25); bel=F.lay(bel); qO=F.lay(B['qwO']); bump=F.lay(B['bump']); BT,BB=B['lampT'].copy(),B['lampB'].copy(); BT[:16]=Z.snap(F.lay(BT[:16]),None,BT[15]); BB[:14]=Z.snap(F.lay(BB[:14]),None,BB[13]); lt,lb=BT[:18],BB[:18]; gs=Cv(np.r_[B['bootS'][B['bootS'][:,2]>.978],B['gap'][1:]],8); q['gs']=gs; arc=np.r_[[[1.0,.10]],yz(B['arch']),[[1.765,.10]]]; ar=Z.view(arc,1,R0); yl=.335
    ye=edge[edge[:,2]>yl]; bot=S.side([[.23,.283],[.60,.283],[.72,.285],[.81,.293],[.87,.312],[ye[-1,1],ye[-1,2]]]).f[::20]; q['bot']=bot
    # rear door
    ib=np.argmin(np.linalg.norm(ye[:,None]-bel[None],axis=2).min(1)); jb=np.argmin(np.linalg.norm(bel-ye[ib],axis=1)); DOOR=np.r_[dBf,bel[:jb+1][bel[:jb+1,1]>dBf[-1,1]+.01],ye[ib+1:],bot[::-1][1:-1]]; o.add(BODY,hem(trim(M,F.inside(DOOR,g)),R0,.02))
    # quarter panel with the pillar behind the window
    jq=np.argmin(np.linalg.norm(qO-ye[ib],axis=1)); lu=lt[::-1]; k=np.argmin(np.linalg.norm(gs.f[:,None]-BT[None],axis=2)); ig,il=divmod(k,len(BT)); gu=gs.f[:ig:12]; lT=F.on(BT[:il+1]); lB=F.on(BB); ibm=np.argmin(np.linalg.norm(lB-bump[-1],axis=1)); bump=Z.snap(bump,None,lB[ibm]); bp=F.on(bump)
    rs=q['R'](sd(0,1,80)); rs=rs[rs[:,1]>.45]; se=B['seam']; se=se[se[:,1]>.45]; glass=B['rgS']
    QU=np.r_[ye[ib:],[[.9,1.02,yl]],[[.9,1.02,.40]],[[.9,1.50,.42]],bp[:-1],lB[:ibm+1][::-1],lT[1:],F.on(gu)[::-1],F.on(glass)[::-1][1:],F.on(rs)[::-1][1:],se,qO[1:jq+1]]
    inF=F.inside(F.lay(B['flap'])[:-1]); Mq=trim(M,F.inside(QU,0.),near(F.on(np.r_[rs,glass]),.0035),near(F.on(ye[ib:]),g),near(F.on(bp),g),near(np.r_[lB[:ibm+3],lT],g),near(F.on(gu),g),near(np.r_[qO,F.on(se)],.0032),lambda X:X[:,1]-YE,ar,lambda X:X[:,2]-yl-GAP-R0,lambda X:-inF(X)-.0018-R0); fl_=trim(M,lambda X:inF(X)-.0018-R0); o.add(BODY,hem(fl_,R0,.015)); o.add(BODY,hem(lift(F,Mq),R0,.02,lambda P:np.abs(P[:,1]-YE)<.002))
    # rear glass
    bL=B['rgB']; hd=q['Gr'][-1]; hh=Cv(hd,3); gsd=Cv(np.r_[hd[-1:],glass[2:]],3); gb=Cv(Z.snap(np.stack([np.linspace(0,1,40)*glass[-1,0],bL[0]+(glass[-1,1]-bL[0])*np.linspace(0,1,40)**2.2,bL[1]+(glass[-1,2]-bL[1])*np.linspace(0,1,40)**2],1),None,glass[-1]),3); gl=Patch(full(hh,4),full(gb,4),mir(gsd),gsd,None,mu=2,mv=2); G=gl.grid(sd(.5,1,40),sd(0,1,50)); N=gnorm(G); N*=np.sign((N*[0,1,1]).sum()); U,V=np.meshgrid(sd(.5,1,40),sd(0,1,50),indexing='ij'); G=G+N*(.016*4*U*(1-U)*4*V*(1-V))[...,None]-N*.003; G[0,:,0]=0; q['glB']=gb
    o.add(GLASS,hem(trim(mesh(G,out=(0,0,.5)),near(np.r_[hd,gsd.f],.0035),near(gb,.004)),.0015,.01,half))
    # boot: deck and face, rounded over the lip
    lip=B['lip'].copy(); lip[0,0]=0; ie=np.argmin(np.abs(gs.f[:,2]-1.008)); pe=gs.f[ie]; lip=lip[lip[:,0]<pe[0]-.05]; lip=np.r_[lip,[pe]]; lp=Cv(CubicSpline(lip[:,0],lip)(sd(0,pe[0],60)),4); st=Cv(np.r_[gb.f[-1:]+[0,.004,-.002],gs.f[:ie+1:8],[pe]],4); sb=Cv(gs.f[ie:],6); lid=Cv(Z.snap(B['lidB'],None,gs.f[-1]),3)
    dk=Patch(full(gb,4),full(lp,4),mir(st),st,S,mu=2,mv=3); fc=Patch(full(lp,4),full(lid,4),mir(sb),sb,S,mu=3,mv=4); o.info['boot deck'],o.info['boot face']=dk.res,fc.res; u=sd(.5,1,n(.66)); G=dk.grid(u,sd(0,1,n(.42))); H=fc.grid(u,sd(0,1,n(.38))); G[0,:,0]=0; H[0,:,0]=0; q['fc'],q['dk']=fc,dk
    fl=F.mesh(F.uv(np.r_[BT[:14],BB[:12]]).min(0),F.uv(np.r_[BT[:14],BB[:12]]).max(0),d=.02)[0]; fl=fl[pip(np.r_[yz(BT[:14]),yz(BB[:12])[::-1]],yz(fl))]; sy=lambda L_:np.r_[L_[L_[:,0]<.25][::-1]*[-1,1,1],L_]; K=symfield([sy(lp.f[::20]),sy(lid.f[::20]),sb.f[::20],BT,BB,fl],np.r_[H.reshape(-1,3)[::3],H[:12].reshape(-1,3)*[-1,1,1],S.near(.5*(BT[16:]+BB[16:]))[0]],(10,9),d=(.5,.87,0),reg=1e-11,wp=2.,fair=2e-7,zs=(.66,1.0)); o.info['lamp field, worst cm (lip lid gap lampT lampB flank)']=K.res; q['K']=K; H=K.on(H); H[0,:,0]=0; G=G+(H[:,:1]-G[:,-1:])*(sd(0,1,G.shape[1])**3)[None,:,None]
    T,Bo,I=K.on(BT),K.on(BB),K.on(Z.snap(B['lampI'],BT[-1],BB[-1])); LP=np.r_[T,I[1:],Bo[::-1][1:-1]]; st_,sb_=K.on(B['strT']),K.on(B['strB']); sT,sB=st_[st_[:,0]<.378],sb_[sb_[:,0]<.386]; SP=np.r_[sT*[-1,1,1]*0+[-.05,0,0]+sT[:1],sT,sB[::-1],sB[:1]-[.05,0,0]]; SP=np.r_[[sT[0]-[.05,0,0]],sT,sB[::-1],[sB[0]-[.05,0,0]]]
    inL=K.inside(LP); inS=K.inside(SP); face=lambda P:P[:,2]<.985
    L=mesh(seam(G,H,.016,n=9),out=(0,1.6,.5)); L=trim(L,lambda P:np.where(face(P),-inL(P)-.0016-R0,1.),lambda P:np.where(face(P),-inS(P)-.0016,1.),near(np.r_[st.f,sb.f],g),near(gb,.004),near(lid,GAP)); o.add(BODY,hem(L,R0,.018,half))
    lo,hi=K.uv(LP).min(0)-.01,K.uv(LP).max(0)+.01; ML=K.mesh(lo,hi,d=.008); ML=trim(ML,lambda P:inL(P)-.002,near(K.on(gs.f[::6]),GAP+.001)); ML=(ML[0]-ML[1]*.0015,)+ML[1:]; o.add(LAMP,hem(ML,.002,.02))
    lo,hi=K.uv(SP).min(0)-.01,K.uv(SP).max(0)+.01; MS=K.mesh(lo,hi,d=.006); MS=trim(MS,lambda P:inS(P)-.0004,lambda P:P[:,0]-1e-5); o.add(BAR,hem((MS[0]+MS[1]*.001,)+MS[1:],.002,.012,half))
    # bumper
    val=Cv(B['val'],5); low=Cv(np.r_[B['low'][::-1],[[.845,1.755,.245]]],3); lbo=K.on(BB); m=(lbo[:,0]>gs.at(lambda P:0*P[:,0]+1) if 0 else lbo[:,0]>.0); k=np.argmin(np.linalg.norm(gs.f[:,None]-lbo[None],axis=2)); ih,il=divmod(k,len(lbo)); lbo=lbo[:il+1]; io=np.argmin(np.linalg.norm(lbo-bump[-1],axis=1)); top=np.r_[lid.f[::20]+[0,.012,-.004],gs.f[ih:][::-1][::12]+[.004,.008,0],lbo[io:][::-1]]
    X=S.xy; X=X[(X[:,1]>1.60)&(X[:,2]>.27)&(X[:,2]<.80)&(X[:,0]>-.01)]; X=X[~((np.hypot(X[:,1]-1.3885,X[:,2]-.34)<.40))]; X=X[::max(1,len(X)//6000)]; P=np.r_[bp,B['low'],B['arch'][-22:]]; Y,N=S.near(P); d=((P-Y)*N).sum(1); D=np.linalg.norm(X[:,None]-P[None],axis=2); w=np.exp(-(D/.16)**2); X=X+S.near(X)[1]*((w*d).sum(1)/(w.sum(1)+.6))[:,None]; X=np.r_[X,X[X[:,0]<.2]*[-1,1,1]]; yy,zz=[a.ravel() for a in np.meshgrid(sd(1.60,2.12,28),sd(0,.16,8))]; fb=F.lay(np.stack([np.full(len(yy),.85),yy,np.interp(yy,bp[:,1],bp[:,2])-zz],1)); ab=B['arch'][-22:]
    J=symfield([sy(top),top[:20],bump,bump,sy(val.f[::20]),low.f[::20],ab,fb],X,(12,10),d=(.5,.87,0),reg=1e-11,wp=2.,fair=2e-7,zs=(.42,.65)); o.info['bumper field, worst cm (top bump val low arch flank)']=J.res; q['J']=J; vl=J.on(val.f[::10]); lw=J.on(low.f[::20]); tp=J.on(top); BM=np.r_[[tp[0]-[.05,0,0]],tp,J.on(bump)[::-1],[[.9,1.50,.60]],[[.9,1.50,.24]],lw[::-1][:-1],vl[::-1],[vl[0]-[.05,0,0]]]
    lo,hi=J.uv(BM).min(0)-.01,J.uv(BM).max(0)+.01; MB=J.mesh(lo,hi,d=.0105); MB=trim(MB,J.inside(BM,.0),near(J.on(bump),g),near(tp,GAP+R0),lambda P:P[:,0]-1e-5,ar,lambda P:P[:,1]-1.5,lambda P:.93-P[:,0]); o.add(BODY,hem(lift(J,MB),R0,.03,half)); q['BM']=BM
    # valance, own plain shape, set in under the bumper
    a=Cv(vl+[0,-.014,.012],5); b=Cv(np.stack([a.f[::20,0]*.97,a.f[::20,1]-.035-.05*np.linspace(0,1,40)**2,.262-.012*np.linspace(0,1,40)],1),3); VP=Patch(full(a,5),full(b,3),mir(Cv(np.linspace(a.f[-1],b.f[-1],20),1)),Cv(np.linspace(a.f[-1],b.f[-1],20),1),None,mu=1,mv=2); o.add(DARK,mesh((lambda G:(G.__setitem__((0,slice(None),0),0),G)[1])(VP.grid(sd(.5,1,50),sd(0,1,10))),out=(0,1.5,.6)))
    # window side: one surface set in a little; pillar cover, frame, glass, chrome cut out of it
    be=q['be'].f[::10]; be=be[be[:,1]<.2]; bl=Cv(np.r_[be,bel[bel[:,1]>.26]],9).f[::6]; s_=q['smL'].f[::12]; s_=np.r_[s_,se[se[:,1]>s_[-1,1]+.01]]; W=Field([bl,s_,qO],np.r_[bl,s_,qO],(9,5),d=(.9,0,.43),reg=1e-10,wp=.2,fair=1e-6); o.info['side window field']=W.res; w_=lambda k:W.on(B[k]); dbw=W.on(np.c_[np.full(40,.7),np.interp(sd(.99,1.405,40),B['dB'][::-1,2],B['dB'][::-1,1]),sd(.99,1.405,40)])
    DLO=np.r_[W.on(bl),W.on(qO)[::-1][1:],W.on(s_)[::-1][1:]]; inD=W.inside(DLO,.0012); lo,hi=W.uv(DLO).min(0),W.uv(DLO).max(0); MW=W.mesh(lo,hi,d=.008); sh=lambda M_,h:(M_[0]-M_[1]*h,)+M_[1:]; Y=lambda P:P[:,1]-np.interp(P[:,2],dbw[:,2],dbw[:,1]); w0=.0; bz=lambda P,up:P[:,2]-np.interp(P[:,1],bl[:,1],bl[:,2])-up
    o.add(DARK,hem(sh(trim(MW,inD,lambda P:Y(P)+.056,lambda P:-Y(P)-GAP,lambda P:bz(P,.013)),.002),.0015,.012))      # cover on the front door's side
    wl=W.on(q['win'].f[::12]); ug=lambda P:np.interp(P[:,1],wl[:,1],wl[:,2])-P[:,2]; o.add(BAR,hem(trim(MW,inD,lambda P:-Y(P)-GAP,lambda P:.012-bz(P,0)),.0015,.010)); o.add(DARK,hem(sh(trim(MW,inD,lambda P:-Y(P)-GAP,lambda P:-ug(P),lambda P:bz(P,.013),lambda P:-.056-Y(P)),.001),.0015,.010)); o.add(GLASS,sh(trim(MW,inD,lambda P:ug(P)+.004,lambda P:-.052-Y(P),lambda P:bz(P,.010)),.005))
    chr_=trim(MW,inD,lambda P:Y(P)-GAP,lambda P:.012-bz(P,0),lambda P:np.interp(P[:,2],[0,9],[1,1])*1.); o.add(BAR,hem(sh(chr_,.0),.0015,.010))
    ew=W.on(B['edge'][B['edge'][:,2]>1.06]); eg=np.r_[ew,[ew[-1]+[0,.02,-.03]]]; sg=Z.view(yz(np.r_[W.on(se)[:-1],eg]),1)      # >0 behind the door edge
    s0=np.sign(sg(W.on(np.array([[.68,1.28,1.20]]))))[0]; be_=lambda P:s0*sg(P); qI=W.on(B['qwI']); nqo=np.r_[W.on(qO)]
    ch=trim(MW,inD,lambda P:be_(P)-GAP,lambda P:.0135-dist(P,nqo),lambda P:bz(P,-.004)); o.add(BAR,hem(sh(ch,.0),.0015,.010)); pn=trim(MW,inD,lambda P:be_(P)-GAP,near(nqo,.0145),lambda P:bz(P,.013)); o.add(GLASS,hem(sh(pn,.003),.0015,.010))
    gT,gQ,dv=W.on(B['glT']),W.on(B['glQ']),W.on(B['div']); yb=lambda P:bz(P,.013); topg=np.r_[gT,gQ[1:]]; topg=topg[np.argsort(topg[:,1])]; under=lambda P:np.interp(P[:,1],topg[:,1],topg[:,2])-P[:,2]; dvy=lambda P:P[:,1]-np.interp(P[:,2],dv[::-1,2],dv[::-1,1]); fw=lambda P:Y(P)-np.interp(P[:,2],[1.02,1.39],[.084,.055])
    fr=lambda P:-np.minimum.reduce([under(P),fw(P),np.maximum(-dvy(P)-.011,dvy(P)-.011)]); o.add(DARK,hem(sh(trim(MW,inD,lambda P:Y(P)-GAP,lambda P:-be_(P)-GAP,yb,fr),.0015),.0012,.010))
    for side in (-1,1): o.add(GLASS,mesh_(sh(trim(MW,inD,lambda P:under(P)+.004,lambda P:fw(P)+.004,yb,lambda P:side*dvy(P)-.007,lambda P:-be_(P)-GAP),.006)))
def mesh_(M): return M
