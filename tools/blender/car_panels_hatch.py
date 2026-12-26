"""the hatchback out of panels: one flank surface for the whole side, one across the car for bonnet, front bumper, tailgate and rear bumper each"""
import os; from car_panels import *
B={k:np.array(v) for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'car_lines.json')))['car_hatch'].items()}; S=Sheet('car_hatch'); HY=1.31; HZ=.316; YE=.60; g=GAP+R0
SY=lambda L,w=.25:np.r_[L[(L[:,0]<w)&(L[:,0]>1e-4)][::-1]*[-1,1,1],L]      # carry a line a little over the middle
round_hub=lambda a,y:a[np.argsort(-((np.arctan2(a[:,2]-.325,a[:,1]-y)+np.pi/2)%(2*np.pi)))]      # by angle: by y the upright ends get mixed up
arcs=[np.r_[[[a[0,1]-e0,.08]],a[:,1:],[[a[-1,1]+e1,.08]]] for a,e0,e1 in ((round_hub(B['archF'],-HY),.01,.005),(round_hub(B['archR'],HY),.005,.01))]
LOW=lambda y:np.interp(y,[-2.1,-1.66,-.94,.93,1.68],[.205,.200,.215,.232,.250])
flare=lambda X:sum(.009*np.exp(-(np.maximum(np.hypot(X[...,1]-y,X[...,2]-.325)-.375,0)/.05)**2) for y in (-HY,HY))*np.clip((X[...,2]-.25)/.1,0,1)*np.clip((.86-X[...,2])/.10,0,1)
half=lambda P:P[:,0]<.0006
_c1,_c2=[view(yz(B[k][np.argsort(B[k][:,1])]),1) for k in ('cr','cr2')]; fade=lambda y,a,b,c,d:ss((y-a)/(b-a))*(1-ss((y-c)/(d-c)))
def form(X):
    """what is pressed into the flank: wheel arches, the shoulder line, the line above the sill"""
    Y=X.reshape(-1,3); y=Y[:,1]; h=ridge(_c1(Y),.0075,.004,.045,.075)*fade(y,-1.40,-.95,1.15,1.58)+ridge(_c2(Y),.0060,.005,.060,.035)*fade(y,-.90,-.55,.50,.92); return flare(X)+h.reshape(X.shape[:-1])
CR=(-.02,-.010,-.005,-.002,0,.002,.005,.010,.02); crisp=lambda M:split(split(M,_c1,CR),_c2,CR)
def pull(X,P,s=.16):
    """sheet points moved along their normals to agree with measured lines near them"""
    Y,N=S.near(P); d=((P-Y)*N).sum(1); w=np.exp(-(np.linalg.norm(X[:,None]-P[None],axis=2)/s)**2); return X+S.near(X)[1]*((w*d).sum(1)/(w.sum(1)+.6))[:,None]
def thin(X,n): return X[::max(1,len(X)//n)]
def build(verbose=1):
    o=Out(); info=o.info; X=S.xy; q=o.q={}; R=Cv(B['roofR'],4); wsS=Cv(B['wsS'],3); dlo=B['dlo']; belt=B['belt']; bonS=B['bonS']; foot=wsS.f[0]; c0=dlo[0]; bonS=Cv(np.r_[bonS[:-1],[foot]],5).f[::12]; ps=np.linspace(foot,c0,14)
    # ---- flank
    k=(X[:,1]>-2.02)&(X[:,1]<1.98)&(X[:,2]>.2)&(X[:,0]>.38); P=thin(X[k],14000); it=lambda L,j=0:np.interp(P[:,1],L[np.argsort(L[:,1])][:,1],L[np.argsort(L[:,1])][:,j]); win=np.r_[yz(belt)+[0,.004],yz(dlo)[::-1]]
    bad=pip(win,yz(P))|((P[:,1]<-.95)&(P[:,0]<it(bonS)))|((P[:,1]<.0)&(P[:,2]>it(belt,2)+.0)&(P[:,1]>-.95))|((P[:,1]<-1.55)&(P[:,2]<.70))|((P[:,1]<-1.86))|((P[:,1]>1.74)&(P[:,2]<.80))|((P[:,1]>1.47)&(P[:,0]<it(B['gateS'])))|((P[:,1]>=0)&(P[:,1]<1.47)&(P[:,2]>1.3)&(P[:,0]<it(R.f)))
    for a in arcs: bad|=(np.hypot(P[:,1]-a[1:-1,0].mean(),P[:,2]-.325)<.39)|((np.abs(P[:,1]-a[1:-1,0].mean())<.38)&(P[:,2]<.34))
    P=P[~bad]; up=dlo[dlo[:,1]>.0]; Rr=R.f[R.f[:,1]>.0][::12]; gS=B['gateS']; lt=B['lampT'][B['lampT'][:,1]>-1.9]; tO=B['tO']
    L=[bonS,lt,ps,belt,up,Rr,gS,tO,B['bumF'],B['bumR']]; P=pull(P,np.concatenate(L)); F=Field(L,P,(19,12),d=(.88,0,.47),reg=1e-11,wp=.5,fair=3e-6); info['flank lines, worst cm (bonnet lamp foot belt window roof gate tail bumF bumR)']=F.res; r=np.abs(((F.on(P)-P)*F.d).sum(1)); info['flank sheet']=(np.median(r)*100,np.quantile(r,.95)*100); q['F']=F
    lift=lambda K,M:K.lift(M,flare); press=lambda M:hem(F.lift(crisp(M),form),R0,.02); lay=F.lay; bonS=F.on(bonS); ar=[view(a,1,R0) for a in arcs]; low=lambda X:X[:,2]-LOW(X[:,1])-R0; M=F.mesh((-2.0,.0),(2.0,1.62),d=.0095) if 0 else None
    be=lay(belt); up_=lay(dlo[dlo[:,1]>.35]); dF=lay(B['doorF']); dB=lay(B['doorB']); dS=lay(B['doorS']); bF=lay(B['bumF']); bR=lay(B['bumR']); gS_=F.on(gS); tO_=lay(tO); lt_=lay(lt); bS=F.on(bonS); R_=F.on(Rr)
    a_=np.r_[F.uv(np.r_[bS,be,up_,gS_,R_,tO_,ps]),F.uv([[.88,-1.7,.18],[.88,1.7,.18]])]; M=F.mesh(a_.min(0)-.01,a_.max(0)+.01,d=.0095); M=cut(M,.93-M[0][:,0]); M=cut(M,M[0][:,0]-.36)
    dS=dS[np.argsort(np.arange(len(dS)))]; ib=np.argmin(np.linalg.norm(dS-dB[-1],axis=1)); i3=np.argmax((dS[:,1]>.5)&(dS[:,2]>.335)); jF=[[.88,-.93,.300]]
    kb=np.argmin(np.linalg.norm(be-dB[0],axis=1)); k0=np.argmin(np.abs(be[:,1]-dF[0,1]))
    # wing: bonnet edge, pillar foot, door, sill joint, arch, bumper joint, lamp
    WING=np.r_[bS,F.on(ps),be[1:k0],dF,F.on([[.88,-.86,.297],[.88,-.98,.297],[.88,-1.28,.40]]),bF[::-1],lt_[::-1]]; fl=lt_[lt_[:,1]>=bS[0,1]-.002]; WING=np.r_[bS,F.on(ps),be[1:k0],dF,F.on([[.88,-.98,.284],[.88,-1.28,.40]]),bF[::-1],fl[::-1]]
    o.add(BODY,press(trim(M,F.inside(WING,g),*ar)))
    o.add(BODY,press(trim(M,F.inside(np.r_[dF,dS[1:ib],dB[::-1],be[k0+1:kb][::-1]],g)))); o.add(BODY,press(trim(M,F.inside(np.r_[dB[::-1],be[kb+1:],dS[ib+1:][::-1]],g))))
    o.add(BODY,hem(F.lift(crisp(trim(M,F.inside(np.r_[F.on([[.88,-.98,.284]]),dF[-1:],dS[1:i3+1],F.on([[.88,1.10,.335],[.88,1.10,.05],[.88,-1.10,.05]])],g),low,*ar)),form),R0,.02))
    # quarter with the pillar behind the window
    ue=up_[::-1]; QU=np.r_[dS[i3:],ue[1:],R_[R_[:,1]>.36],gS_,tO_[1:],bR,F.on([[.88,1.31,.45],[.88,1.0,.40],[.88,1.0,.335]])]
    o.add(BODY,hem(F.lift(crisp(trim(M,F.inside(QU,0.),away(R_,.0035),away(dS[i3:],g),away(gS_,g),away(np.r_[tO_,bR],g),away(ue,.003),lambda X:X[:,1]-YE,ar[1],lambda X:X[:,2]-.335-GAP-R0)),form),R0,.02,lambda P:np.abs(P[:,1]-YE)<.002))
    # rail from the pillar foot along the roof
    sR=Cv(np.r_[wsS.f[::20],R.f[(R.f[:,1]>-.25)&(R.f[:,1]<.75)][::20]],8); dl=Cv(dlo[dlo[:,1]<.75],8); rail=Patch(sR,dl,lin(sR.f[0],dl.f[0]),lin(sR.f[-1],dl.f[-1]),None); u,v=sd(0,1,170),sd(0,1,12); G=rail.grid(u,v); N=gnorm(G); N*=np.sign((N*[1,0,.6]).sum()); G=G+N*(.010*4*v*(1-v))[None,:,None]; w=ss((G[...,1:2]-.05)/.45); G=np.where(w>0,G*(1-w)+np.nan_to_num(F.on(G))*w,G)
    o.add(BODY,hem(trim(mesh(G,out=(0,0,.9)),away(sR,.0035),away(dl,.003),away(ps,.0012),lambda P:YE-P[:,1]),R0*.8,.016,lambda P:np.abs(P[:,1]-YE)<.002))
    # ---- bonnet: symmetric field
    bf=np.r_[B['bonF'],B['lampT'][B['lampT'][:,1]<bonS[0,1]][1:],bonS[:1]]; cow=B['wsB'].copy(); cow=snap(cow,None,foot); cow[0,0]=0; P=X[(X[:,1]<-.95)&(X[:,1]>-2.10)&(X[:,2]>.64)]; P=thin(P,9000); P=P[(P[:,0]<np.interp(P[:,1],bonS[:,1],bonS[:,0],left=.72)-.01)&(P[:,1]>np.interp(P[:,0],bf[:,0],bf[:,1])+.015)&(P[:,1]<np.interp(P[:,0],cow[:,0],cow[:,1])-.02)]
    P=pull(P,np.r_[bf,bonS,cow]); mm=lambda Q:np.r_[Q,Q*[-1,1,1]]; H=Field([mm(bf),mm(bonS),mm(bonS),mm(cow),mm(bonS),mm(bonS),mm(bf)],mm(P),(10,9),d=(0,-.32,.95),reg=1e-11,wp=.7,fair=4e-7); info['bonnet, worst cm (front side cowl)']=[H.res[i] for i in (0,1,3)]; BO=np.r_[bf*[-1,1,1],bonS[1:]*[-1,1,1],cow[::-1][1:]*[-1,1,1],cow[1:],bonS[::-1][1:],bf[::-1][1:-1]]; bf[0,0]=0
    lo,hi=H.uv(BO).min(0)-.01,H.uv(BO).max(0)+.01; n=int(.86/.0105); us=np.r_[0,np.arange(1,n+1)*.0105]*H.a[0]; us=np.sort(us); vs=np.arange(lo[1],hi[1],.0105); Mb=mesh(H.at(np.stack(np.meshgrid(us,vs,indexing='ij'),-1)),out=(0,-1.4,0)); BE=np.r_[bf,bonS[1:],cow[::-1][1:]]; o.add(BODY,hem(trim(Mb,H.inside(np.r_[BE,[[-.05,cow[0,1],cow[0,2]],[-.05,bf[0,1],bf[0,2]]]],.0),away(np.r_[bf,bonS],g),away(cow,.004)),R0,.022,half)); q['H']=H
    # ---- front bumper with the lamp surface
    P=X[(X[:,1]<-1.40)&(X[:,2]>.24)&(X[:,2]<.70)&(X[:,0]>-.01)]; P=P[(np.hypot(P[:,1]+HY,P[:,2]-.325)>.40)]; P=thin(P,6000); guide=np.r_[B['skinF'],B['slotB'],B['lampB'],B['bot']]; P=pull(P,guide); P=np.r_[P,P[P[:,0]<.2]*[-1,1,1]]; bl_=bF[np.argsort(bF[:,1])]
    yy,zz=[a.ravel() for a in np.meshgrid(sd(-1.56,-1.42,10),sd(.004,.10,6))]; fb=np.stack([np.full(len(yy),.86),yy,np.interp(yy,bl_[:,1],bl_[:,2])-zz],1); fb=fb[np.hypot(fb[:,1]+HY,fb[:,2]-.325)>.375]; fb=lay(fb)
    N_=symfield([SY(B['slotB']),B['lampT'],B['lampB'],bF,bF,B['skinF'],SY(B['bot']),fb],P,(12,10),d=(.5,-.87,0),reg=1e-11,wp=1.,fair=2e-7,zs=(.24,.62),y0=-2.2); info['front bumper, worst cm (slot lampT lampB joint joint mouth bottom flank)']=N_.res; q['N']=N_; ly=lambda Q:N_.lay(Q,ax=1)
    sb,lb,li,ltt=ly(B['slotB']),np.r_[ly(B['lampB'][:-6]),N_.on(B['lampB'][-6:])],ly(B['lampI']),N_.on(B['lampT']); bot=np.r_[ly(B['bot'][B['bot'][:,0]<.70]),N_.lay(B['bot'][B['bot'][:,0]>=.70])]; tip=ltt[-1]; bfb=N_.on(bF); BM=np.r_[[sb[0]-[.05,0,0]],sb,lb[1:],bfb,N_.on([[.87,-1.30,.6],[.87,-1.30,.2]]),bot[::-1],[bot[0]-[.05,0,0]]]
    lo,hi=N_.uv(np.r_[BM,ltt]).min(0)-.01,N_.uv(np.r_[BM,ltt]).max(0)+.01; MN=N_.mesh(lo,hi,d=.0095); mo=ly(B['mouth']); mo=np.r_[[mo[0]-[.05,0,0]],mo,[mo[-1]-[.05,0,0]]]; fg=N_.on(B['fog'])[:-1]; inM,inF=N_.inside(mo),N_.inside(fg); LP=np.r_[ltt,lb[::-1][1:],li[::-1][1:-1]]; inL=N_.inside(LP); mid=lambda P:P[:,0]-1e-5; back=lambda P:-1.35-P[:,1]
    o.add(BODY,hem(lift(N_,trim(MN,N_.inside(BM,.0),mid,back,lambda P:.93-P[:,0],away(np.r_[lb,bfb],g),away(sb,.003),lambda P:-inM(P)-.004,lambda P:-inF(P)-.003,ar[0])),.004,.032,half))
    Ml=trim(MN,lambda P:inL(P)-.0035,lambda P:-1.45-P[:,1]); o.add(LAMP,hem(sink(Ml,.002),.002,.02))
    for d_,wd,tg,cl in ((.055,-.012,BLACK,0),): o.add(tg,sink(trim(MN,lambda P:inM(P)-wd,mid),d_)); o.add(tg,sink(trim(MN,lambda P:inF(P)-wd,mid),.03))
    for z,h in ((.413,.010),(.370,.010),(.327,.010)): o.add(BAR,hem(sink(trim(MN,lambda P:inM(P)+.004,mid,lambda P:h-np.abs(P[:,2]-z)),.016),.004,.022,half))
    o.add(LAMP,hem(sink(trim(MN,lambda P:inF(P)-.006,mid),.012),.002,.012))
    # narrow opening between bonnet and bumper
    bfc=bf[bf[:,0]<=B['bonF'][-1,0]]; bfN=ly(bfc); SL=np.r_[[bfN[0]-[.05,0,0]],bfN,li[1:],sb[::-1][1:],[sb[0]-[.05,0,0]]]; inS=N_.inside(SL); MS=trim(MN,mid,lambda P:inS(P)+.012); o.add(BLACK,sink(MS,.045)); zc=lambda P:.5*(np.interp(P[:,0],bfN[:,0],bfN[:,2])+np.interp(P[:,0],sb[:,0],sb[:,2])); o.add(BAR,hem(sink(trim(MN,mid,lambda P:inS(P)-.002,lambda P:.0075-np.abs(P[:,2]-zc(P)),lambda P:li[:,0].min()-.012-P[:,0]),.012),.003,.018,half))
    # ---- screen and roof
    hd=Cv(np.r_[[[0,B['wsT'][0,1],B['wsT'][0,2]]],B['wsT'][1:-1],[wsS.f[-1]]],2); gb=Cv(cow+[0,.0,-.004],3); full3=lambda c,k=4:full(c,k); gl=Patch(full3(gb),full3(hd),mirc(wsS),wsS,None); us,v=sd(.5,1,40),sd(0,1,40)
    def bulge(G,h,s_,U=None): N=gnorm(G); N*=np.sign((N*s_).sum()); a,b=np.meshgrid(us,sd(0,1,G.shape[1]),indexing='ij'); G=G+N*(h*16*a*(1-a)*b*(1-b))[...,None]; G[0,:,0]=0; return G
    G=bulge(gl.grid(us,v),.012,(0,-1,1)); o.add(GLASS,hem(trim(sink(mesh(G,out=(0,0,.5)),.003),away(np.r_[wsS.f,hd.f],.0035),away(gb,.004)),.0015,.01,half))
    cz=Cv(np.r_[[[0,hd.f[0,1],hd.f[0,2]]],B['roofC'][B['roofC'][:,1]>-.25]],4); yS=1.43; e=np.r_[wsS.f[-1:],R.f[(R.f[:,1]>-.30)&(R.f[:,1]<yS)][::14]]; f=sd(0,1,38); rows=[]; hf=hd(f)
    y9=e[-1,1]
    for a in e:
        t=(a[1]-e[0,1])/(y9-e[0,1]); yy=hf[:,1]*(1-t)**2+a[1]*(1-(1-t)**2)+.04*(1-f**2)*t**4; zc_=np.interp(yy,cz.f[:,1],cz.f[:,2]); zz=a[2]+(zc_-a[2])*(1-f**2.3); w0=(1-t)**8; rows.append(np.stack([f*a[0],yy,zz*(1-w0)+hf[:,2]*w0],1))
    Gr=np.array(rows); o.add(BODY,hem(trim(mesh(Gr,out=(0,0,.5)),away(hd,.006),away(e,.0025),away(Gr[-1],GAP+.002)),.0025,.016,half))
    # spoiler: carries the roof on over the glass
    rgT=B['rgT'].copy(); rgT[0,0]=0; gT=Cv(rgT,3); rr=Cv(Gr[-1],4); sL=Cv(np.r_[rr.f[-1:],gS[(gS[:,2]>rgT[-1,2]+.012)],[rgT[-1]]],2); Sp=Patch(full3(rr),full3(gT),mirc(sL),sL,None); G=bulge(Sp.grid(us,sd(0,1,26)),.006,(0,.3,1)); Ms=mesh(G,out=(0,1.4,.9)); o.add(BODY,hem(trim(Ms,away(rr,GAP+.002),away(sL,g)),.006,.03,half))
    # rear glass, a little under the spoiler, black field at its sides up to the gap
    rgB=B['rgB'].copy(); rgB[0,0]=0; gB=Cv(rgB,3); gsl=Cv(np.r_[rgT[-1:],B['rgS'][1:-1],rgB[-1:]],3); Gg=Patch(full3(gT),full3(gB),mirc(gsl),gsl,None); G=bulge(Gg.grid(us,sd(0,1,44)),.010,(0,1,.4)); o.add(GLASS,hem(trim(sink(mesh(G,out=(0,1,.9)),.006),away(gB,.003)),.0015,.012,half))
    g2=gS[gS[:,2]<rgT[-1,2]+.012]; g2=g2[g2[:,2]>rgB[-1,2]-.004]; sd2=Cv(np.r_[g2],3); sp=Patch(gsl,sd2,lin(gsl.f[0],sd2.f[0]),lin(gsl.f[-1],sd2.f[-1]),None); G=sp.grid(sd(0,1,50),sd(0,1,8)); o.add(DARK,hem(trim(sink(mesh(G,out=(0,1,.9)),.004),away(sd2,g)),.0015,.012))
    # ---- tailgate face and lamps
    tT,tB,tI,lid=B['tT'],B['tB'],B['tI'],B['lid']; ge=gS[gS[:,2]<rgB[-1,2]]; out_=np.r_[gB.f[::20],sd2.f[-1:],ge]; P=X[(X[:,1]>1.60)&(X[:,2]>.64)&(X[:,2]<1.03)]; P=P[P[:,0]<np.interp(P[:,2],[.6,.8,1.05],[.62,.80,.72])]; P=thin(P,6000); P=pull(P,np.r_[B['skinR'],gB.f[::20],tO]); P=np.r_[P,P[P[:,0]<.2]*[-1,1,1]]
    pts=np.r_[tO_,F.on(ge)]; K=symfield([SY(gB.f[::16]),tO_,tO_,F.on(ge),B['skinR'][:36] if 0 else SY(lid[:40]),tT,tB],P,(12,10),d=(.5,.87,0),reg=1e-11,wp=1.5,fair=1e-7,zs=(.68,1.02),y0=2.05); info['tailgate, worst cm (glass flank flank gap lid lampT lampB)']=K.res; q['K']=K; kl=lambda Q:K.lay(Q,ax=1)
    T_=np.r_[K.on(tT[:3]),kl(tT[3:])]; B_=np.r_[K.on(tB[:3]),kl(tB[3:])]; I_=kl(tI); O_=K.on(tO); LT=np.r_[O_[::-1],T_[1:],I_[1:],B_[::-1][1:-1]]; inT=K.inside(LT); ld=kl(lid); gB_=kl(gB.f[::16]); GA=np.r_[[gB_[0]-[.05,0,0]],gB_,K.on(np.r_[sd2.f[-1:],ge,tT[1:2]*0+tT[:1]]),K.on([[.70,1.87,.90]]),ld[::-1],[ld[0]-[.05,0,0]]]; gp=np.r_[ld[-1:],kl([[.6215,1.9,.89],[.624,1.9,.93],[.628,1.9,.985]])]
    GA=np.r_[[gB_[0]-[.05,0,0]],gB_,K.on(np.r_[sd2.f[-1:],ge]),T_[:1],T_[1:3],gp[::-1],ld[::-1][1:],[ld[0]-[.05,0,0]]]
    lo,hi=K.uv(np.r_[GA,LT]).min(0)-.01,K.uv(np.r_[GA,LT]).max(0)+.01; MK=K.mesh(lo,hi,d=.0085); o.add(BODY,hem(trim(MK,K.inside(GA,0.),mid,lambda P:-inT(P)-.0016-R0,away(gB_,.003),away(np.r_[K.on(np.r_[sd2.f[-1:],ge])],g),away(ld,g),lambda P:P[:,1]-1.5),R0,.018,half))
    o.add(LAMP,hem(sink(trim(MK,lambda P:inT(P)-.002,away(gp,GAP+.001),lambda P:P[:,1]-1.5),.0015),.002,.02))
    # ---- rear bumper
    val=B['val']; P=X[(X[:,1]>1.50)&(X[:,2]>.27)&(X[:,2]<.84)&(X[:,0]>-.01)]; P=P[np.hypot(P[:,1]-HY,P[:,2]-.325)>.40]; P=thin(P,6000); P=pull(P,np.r_[B['skinR'],val]); P=np.r_[P,P[P[:,0]<.2]*[-1,1,1]]; br=bR[np.argsort(bR[:,2])]
    zz,yy=[a.ravel() for a in np.meshgrid(sd(.63,.82,10),sd(.004,.09,6))]; fb=lay(np.stack([np.full(len(zz),.86),np.interp(zz,br[:,2],br[:,1])+yy,zz],1)); top=np.r_[ld+[0,.006,-.002],B_[::-1][(B_[::-1][:,0]>.63)]]; bsk=B['skinR'][(B['skinR'][:,2]<.70)&(B['skinR'][:,2]>.5)]
    J=symfield([SY(top),bR,bR,bsk,SY(val),fb],P,(12,11),d=(.5,.87,0),reg=1e-11,wp=1.5,fair=1e-7,zs=(.40,.64),y0=2.1); info['rear bumper, worst cm (top joint joint face valance flank)']=J.res; q['J']=J; jl=lambda Q:J.lay(Q,ax=1); tp=np.r_[jl(top[:60]),J.on(top[60:])]; vl=np.r_[jl(val[val[:,0]<.70]),J.on(val[val[:,0]>=.70])]; e_=J.on([[.85,1.72,.246]]); JB=np.r_[[tp[0]-[.05,0,0]],tp,J.on(bR),J.on([[.87,1.33,.6],[.87,1.33,.20]]),e_,vl[::-1],[vl[0]-[.05,0,0]]]
    lo,hi=J.uv(JB).min(0)-.01,J.uv(JB).max(0)+.01; MJ=J.mesh(lo,hi,d=.0100); rf=J.on(B['refl'])[:-1]; inR=J.inside(rf); o.add(BODY,hem(lift(J,trim(MJ,J.inside(JB,0.),mid,lambda P:.93-P[:,0],away(tp,g),away(J.on(bR),g),lambda P:-inR(P)-.003,ar[1],lambda P:P[:,1]-1.35)),R0,.03,half)); o.add(LAMP,hem(sink(trim(MJ,lambda P:inR(P)-.001,mid),.003),.002,.012))
    a=Cv(vl+[0,-.012,.012],5); b=Cv(np.stack([a.f[::20,0]*.97,a.f[::20,1]-.03-.05*sd(0,1,40)**2,.250-.012*sd(0,1,40)],1),3); en=lin(a.f[-1],b.f[-1]); G=Patch(full(a,5),full(b,3),mirc(en),en,None,mu=1,mv=2).grid(sd(.5,1,50),sd(0,1,10)); G[0,:,0]=0; o.add(DARK,mesh(G,out=(0,1.3,.6)))
    # ---- side windows
    dt=Cv(dlo,16); dd=dt.f[::8]; W=Field([belt,dd],np.r_[belt,dd],(9,5),d=(.9,0,.43),reg=1e-10,wp=.2,fair=1e-6); info['window field']=W.res; be_,dw=W.on(belt),W.on(dd); DL=np.r_[be_,dw[::-1][1:-1]]; inD=W.inside(DL,.0012); MW=W.mesh(W.uv(DL).min(0),W.uv(DL).max(0),d=.008); bz=lambda P:P[:,2]-np.interp(P[:,1],be_[:,1],be_[:,2]); dbl=B['bpM'][np.argsort(B['bpM'][:,2])]; Y=lambda P:P[:,1]-np.interp(P[:,2],dbl[:,2],dbl[:,1]); fr=away(dw,.034); qd=B['qd'][np.argsort(B['qd'][:,2])]; dv=lambda P:P[:,1]-np.interp(P[:,2],qd[:,2],qd[:,1])
    o.add(BAR,hem(trim(MW,inD,lambda P:.012-bz(P)),.0015,.010))
    for s_ in (-1,1): o.add(DARK,hem(sink(trim(MW,inD,lambda P:s_*Y(P)-GAP,lambda P:bz(P)-.013,lambda P:-np.minimum.reduce([fr(P),np.abs(Y(P))-.055,np.maximum(-dv(P),dv(P))-.011])),.0015),.0012,.010)); o.add(GLASS,sink(trim(MW,inD,lambda P:s_*Y(P)-.050,lambda P:bz(P)-.010,lambda P:fr(P)+.004),.006))
    # ---- wheel houses
    th=sd(-.07*np.pi,1.07*np.pi,60)
    for y in (-HY,HY): G=np.stack([np.stack([np.full(60,x),y+.378*np.cos(th),.325+.378*np.sin(th)],1) for x in sd(.55,.885,8)],1); xs=np.array([lay(np.array([[.87,p[1],max(p[2],.30)]]))[0,0] for p in G[:,0]]); G[...,0]=np.minimum(G[...,0],xs[:,None]-.012); o.add(DARK,[mesh(G),mesh(np.stack([G[:,0],G[:,0]*[1,0,0]+[0,y,.28]],1))])
    return o
def main(out=None):
    o=build(); print({k:tuple(float(np.round(a,2)) for a in v) for k,v in o.info.items()}); print('triangles',sum(len(m[1][2]) for m in o.m)); out and pickle.dump((o.m,{}),open(out,'wb')); return o
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else None)
