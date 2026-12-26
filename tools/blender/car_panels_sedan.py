"""the sedan's front half out of panels"""
import os; from car_panels import *
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'car_lines.json')))['car_sedan']; E,TOP,L=[{k:np.array(v) for k,v in D[n].items()} for n in ('front','top','side')]; S=Sheet('car_sedan')
YB=.68      # rail and quarter panel meet here
B={k:np.array(v) for k,v in D['back'].items()}; B['rgB']=(1.900,1.100); _i=np.argsort(B['dB'][:,2])
def snap(P,a=None,b=None):
    """move the ends of a line onto given points, fading over its length"""
    P=np.array(P,float); t=np.linspace(0,1,len(P))[:,None]
    if a is not None: P+=(A(a)-P[0])*(1-t)**2
    if b is not None: P+=(A(b)-P[-1])*t**2
    return P
def lines():
    q={}; e={k:v.copy() for k,v in E.items()}
    ci=(e['bonF'][-1]+e['lampT'][0]+e['lampI'][0])/3; cb=(e['lampI'][-1]+e['lampB'][0]+e['slotB'][-1]+e['mouthS'][0])/4; tip=(e['lampT'][-1]+e['lampB'][-1])/2; tip=S.on(tip[None])[0]
    i=np.linalg.norm(e['mouthS']-e['mouthT'][-1],axis=1).argmin(); mt=(e['mouthS'][i]+e['mouthT'][-1]+e['chan'][-1])/3; mb=(e['mouthS'][-1]+e['mouthB'][-1])/2; cl=(e['chan'][0]+e['cornA'][0]+e['cornB'][0])/3; cf=(e['cornA'][-1]+e['cornB'][-1])/2; cf[2]=(cf[2]+e['lip'][0][2])/2
    for k in ('bonF','slotB','mouthT','mouthB'): e[k][0,0]=0
    q['bonF']=Cv(snap(e['bonF'],None,ci),3); q['lampT']=Cv(snap(e['lampT'],ci,tip),4); q['lampI']=Cv(snap(e['lampI'],ci,cb),2); q['lampB']=Cv(snap(e['lampB'],cb,tip),6); q['slotB']=Cv(snap(e['slotB'],None,cb),3); q['mouthT']=Cv(snap(e['mouthT'],None,mt),3)
    q['mS1']=Cv(snap(e['mouthS'][:i+1],cb,mt),1); q['mS2']=Cv(snap(e['mouthS'][i:],mt,mb),2); q['mouthB']=Cv(snap(e['mouthB'],None,mb),4); q['chan']=Cv(snap(e['chan'][::-1],mt,cl),2); q['cornA']=Cv(snap(e['cornA'],cl,cf),3); q['cornB']=Cv(snap(e['cornB'],cl,cf),3); q['lip']=Cv(snap(e['lip'][::-1],None,cf),3)
    # bonnet and wing
    cow=TOP['cowl']; cow=cow[cow[:,0]>=0]; cow=np.r_[[[0,cow[0,1],cow[0,2]]],cow]; cor=cow[-1]; q['cowl']=Cv(cow,2); b=e['bonS']; b=b[np.argsort(b[:,1])]; T0=q['lampT']; j=T0.at(lambda P:P[:,1]-b[0,1]); p0=T0(np.array([j]))[0]; q['jb']=j
    q['bonS']=Cv(np.r_[snap(b,p0),b[-1]+(cor-b[-1])*np.linspace(0,1,14)[1:-1,None],[cor]],14); c=e['bcr']; c=c[np.argsort(c[:,1])]; ce=np.array([.700,-1.151,1.030]); ce[1:]=q['cowl'](np.array([.700/cor[0]]))[0,1:]
    f0=q['bonF']; xf=.34; fp=f0(np.array([f0.at(lambda P:P[:,0]-xf)]))[0]; q['jf']=f0.at(lambda P:P[:,0]-xf); q['bcr']=Cv(np.r_[fp+(c[3]-fp)*np.linspace(0,1,12)[:-1,None],c[3:],c[-1]+(ce-c[-1])*np.linspace(0,1,12)[1:,None]],5)
    # greenhouse
    w=TOP['wsS']; w=snap(w[::-1],None,[.590,-.295,1.391]); q['wsS']=Cv(w,3); wt=w[-1]; x=np.linspace(0,wt[0],60); hd=np.stack([x,-.375+(wt[1]+.375)*(x/wt[0])**2,1.400+(wt[2]-1.400)*(x/wt[0])**2.4],1); q['head']=Cv(hd,2); q['gbot']=Cv(np.stack([x*w[0,0]/wt[0],-1.125+(w[0,1]+1.125)*(x/wt[0])**2.2,1.030+(w[0,2]-1.030)*(x/wt[0])**2.2],1),3)
    R=np.array([wt,[.592,-.16,1.4125],[.586,.10,1.4285],[.578,.45,1.431],[.567,.80,1.419],[.545,.98,1.4055],[.512,1.066,1.3985]]); q['R']=Cv(CubicSpline(R[:,1],R)(np.linspace(R[0,1],R[-1,1],80)),4)
    sm=A(D['seam']); dc=np.array([.818,-.966,.957]); q['seam']=Cv(np.r_[[dc],sm],5); wi=A(D['win']); wc=np.array([.822,-.915,.972]); q['win']=Cv(np.r_[[wc],wi],5)
    be=np.asarray(L['belt'])[::-1]; q['belt']=Cv(np.r_[[dc],be[be[:,1]>-.9]],3); q['cr']=Cv(np.asarray(L['cr']),3); q['tip'],q['dc']=tip,dc; return q
Q=lines()

sd=lambda a,b,n=30:np.linspace(a,b,n)
class Out:
    def __init__(s): s.m=[]; s.info={}
    def add(s,tag,ms,both=True):
        ms=merge(ms if isinstance(ms,list) else [ms]); s.m.append((tag,ms)); 
        if both: s.m.append((tag,(ms[0]*[-1,1,1],ms[1]*[-1,1,1],ms[2][:,::-1])))
BODY,GLASS,DARK,LAMP,BAR=1,2,3,5,6
lin=lambda a,b:Cv(np.linspace(A(a,float),A(b,float),20),1)
def trim(M,*g):
    for f in g:
        v=f(M[0]); M=cut(M,v)
    return M
def near(c,w):      # keep what is further than w from a line
    P=c if isinstance(c,np.ndarray) else c.f[::4]; return lambda X:dist(X,P)-w
def view(yz,keep,w=0.):
    """side view line; keep=+1 keeps what is left of its way (y to the right, z up)"""
    l=CS.Line(np.asarray(yz,float)); return lambda X:keep*l(X[:,1:])[0]-w
GAP=.0022; R0=.0028      # half a gap of 4.4 mm; radius of the turned edge
def grids(u,v,p): return p.grid(u,v)
def build(verbose=1,d=.012):
    o=Out(); q=Q; info=o.info; half=lambda P:P[:,0]<.0006
    def pat(name,*a,**k): p=Patch(*a,S,**k); info[name]=(p.gap*1000,)+p.res; return p
    n=lambda l:max(8,int(l/d))
    n=lambda l:max(8,int(l/d)); jf,jb=q['jf'],q['jb']; w=q['wsS']; j0=.215; dc=q['dc']; dF=np.asarray(L['doorF']); dB=np.asarray(L['doorB']); y1=.32; bc=Cv(q['bcr'].f,5)
    pm=(w(np.array([j0]))[0]+q['seam'](np.array([.03]))[0])/2+[.006,0,0]; ps0=Cv(CubicSpline([0,.5,1],[w(np.array([j0]))[0],pm,q['seam'](np.array([.03]))[0]])(sd(0,1)),2)
    # ---- the side is ONE surface from the bonnet crease to the sill, from the lamp to behind the front door; bonnet edge, wing, door and sill are cut out of it
    X=S.X; X=X[(X[:,0]>.33)&(X[:,1]>-2.24)&(X[:,1]<y1+.12)&(X[:,2]>.20)]; bx=np.interp(X[:,1],bc.f[:,1],bc.f[:,0]); bz=np.interp(X[:,1],bc.f[:,1],bc.f[:,2]); be0=q['belt']; zb=np.interp(X[:,1],be0.f[:,1],be0.f[:,2]); ok=np.where(X[:,1]<-1.13,X[:,0]>bx-.01,np.where(X[:,1]<-.98,(X[:,0]>.735)&(X[:,2]<1.05),X[:,2]<zb+.004)); ok&=~((np.hypot(X[:,1]+1.3885,X[:,2]-.36)<.375)|((np.abs(X[:,1]+1.3885)<.375)&(X[:,2]<.36))); ok&=~((X[:,1]<-1.72)&(X[:,2]<.60)); ok&=~((X[:,1]<-1.9)&(X[:,2]<.735)); X=X[ok]
    lt=q['lampT'](sd(0,1,60)); ls=[q['bonS'].f[::10],lt,ps0.f[::10],w(sd(0,j0,30)),be0(sd(0,be0.at(lambda P:P[:,1]-y1)))]; F=Field(ls,X,(11,10),d=(.86,-.10,.46),reg=3e-8,wp=1.5); info['side lines, worst cm (bonS lampT pillarfoot screen belt)']=F.res; r=np.abs(((F.on(X)-X)*F.d).sum(1)); info['side sheet']=(np.median(r)*100,np.quantile(r,.95)*100); q['Fs']=F
    import car_panels_sedan as Zm; Fb,info['rear sheet']=flank(Zm,F); info['rear lines, worst cm (edge qwO belt bump arch seam bootS rgS lampT lampB R)']=Fb.res; F0=F; F=Blend(F0,Fb,-.15,.22); q['Fa']=F
    bS=F.on(q['bonS'].f[::6]); tp=F.on(lt); q['lampF']=lF=Cv(tp,4); ps=F.on(ps0.f); q['pseam']=Cv(np.r_[ps0.f[:1],ps[60:-60:20],ps0.f[-1:]],2); ps=F.on(q['pseam'].f[::10]); be=Cv(np.r_[[dc],F.on(be0(sd(.01,be0.at(lambda P:P[:,1]-y1))))],3)
    bg=np.asarray(L['bumF']); bg=S.side(np.r_[[[-1.45,.50]],bg[:,1:],[[-1.955,.775]]]).f[::12]; bg=Cv(F.on(bg),2).f[::12]; lbl=q['lampB'](sd(1,.5,60)); 
    k=np.argmin(np.linalg.norm(lbl[:,None]-bg[None],axis=2)); ib,ig=divmod(k,len(bg)); dl=np.r_[[[-.72,.283],[-.80,.2835],[-.840,.290],[-.868,.310],[-.887,.345]],[p for p in dF[:,1:][::-1] if p[1]>.385],[[dc[1],dc[2]]]]; dl=S.side(dl).f[::10]; 
    sj=S.side([[-.868,.312],[-.96,.322],[-1.10,.334]]).f[::20]; WING=np.r_[bS,F.on(w(sd(.0,j0,12))[1:]),ps,dl[dl[:,2]>.312][::-1],sj,[[.88,-1.45,.33]],bg[:ig+1],lbl[ib::-1],tp[::-1][:int((1-jb)*59)]]
    LO=S.side([(y,float(LOW(y))) for y in np.linspace(-2.02,1.0,50)],k=4); C0=None
    q0,q1=F.uv(np.r_[F.on(bc.f[bc.f[:,1]>-2.0]),LO.f[::40],[[.62,-1.13,1.04]],B['rgS'],B['bump'],B['bootS'],B['lampT'][:18]]),None; M=F.mesh(q0.min(0)-.01,q0.max(0)+[.02,.03],d=.0095); M=cut(M,.935-M[0][:,0]); X_=M[0]
    flare=lambda X:.009*np.exp(-(np.maximum(np.hypot(X[...,1]+1.3885,X[...,2]-.367)-.372,0)/.05)**2)*np.clip((X[...,2]-.25)/.1,0,1)*np.clip((.86-X[...,2])/.10,0,1); q['flare']=flare; hemF=lambda M,*a:hem(F.lift(M,flare),*a)
    ar=view(q['arch'],1,R0); arc=q['arch']; low_=lambda X:X[:,2]-LOW(X[:,1])-R0; aw=lambda k:view(np.r_[[[-1.50,.50]],np.asarray(L['bumF'])[:,1:],[[-2.02,.79]]],k,GAP+R0); q['bg']=bg
    o.add(BODY,hemF(trim(M,F.inside(WING,GAP+R0),ar,low_),R0,.02))
    zs=.283; SILL=np.r_[sj[::-1],dl[dl[:,2]<.312][::-1],F.on([[.88,.60,.283],[.88,.72,.285],[.88,.81,.293],[.88,.87,.312],[.88,.905,.335]]),[[.88,1.10,.335],[.88,1.10,.05],[.88,-1.10,.05]]]; rgt=S.side(np.r_[[[.255,.10]],dB[:,1:][::-1]]).f[::20]; dbl=np.r_[[[.255,.10]],dB[:,1:][::-1],[[dB[0,1]+.03,1.2]]]; rgt=F.lay(rgt); k=be.at(lambda P:P[:,1]-rgt[-1,1]); DOOR=np.r_[dl,be(sd(0,k,60))[1:],rgt[::-1][:-1],[[.88,.255,.283]]]; o.add(BODY,hem(trim(M,F.inside(DOOR,GAP+R0)),R0,.02))
    o.add(BODY,hemF(trim(M,F.inside(SILL,GAP+R0),ar,view(np.r_[[[1.0,.10]],B['arch'][:,1:],[[1.765,.10]]],1,R0),low_),R0,.02))
    B['dBf']=rgt[rgt[:,2]>.283]
    # ---- bonnet: middle field across the whole width, its flanks lie on the side surface; crease rounded
    fi=Cv(q['bonF'](sd(0,jf)),2); bcf=q['bcr'].f.copy(); Y_,N_=S.near(bcf); ex=((bcf-Y_)*N_).sum(1); bcf-=N_*(ex*np.clip((bcf[:,1]+2.27)/.12,0,1)*np.clip((-1.2-bcf[:,1])/.1,0,1)*np.interp(bcf[:,1],[-2.27,-1.9,-1.6],[1.,.85,.6]))[:,None]; bl=Cv(bcf,5); bSc=Cv(snap(F.on(q['bonS'].f[::8]),lF(np.array([jb]))[0],q['bonS'].f[-1]),14); mir=lambda c:Cv(c.f*[-1,1,1],12); xr=bl.f[-1,0]/q['cowl'].f[-1,0]; ri=Cv(q['cowl'](sd(0,xr)),1); ro=Cv(q['cowl'](sd(xr,1)),1); fo=Cv(np.r_[q['bonF'](sd(jf,1)),lF(sd(0,jb))[1:]],9)
    bi=pat('bonnet middle',mir(bl),bl,full(fi,3),full(ri,2),mu=4,mv=3); bo=Patch(bl,bSc,fo,ro,F,mu=4,mv=2); info['bonnet flank']=bo.res; u=sd(0,1,n(1.2)); G=bi.grid(u,sd(.5,1,n(.6))); V=sd(0,1,n(.3)); H=bo.grid(u,V); G[:,0,0]=0; q['bl']=bl; q['bSc']=bSc
    Mb=mesh(seam(G,H,.080+.10*np.exp(-u*7),n=16)); Mb=trim(Mb,near(np.r_[fi.f,fo.f],GAP+R0),near(bSc,GAP+R0),near(q['cowl'],.004)); o.add(BODY,hem(Mb,R0,.022,half))
    th=sd(-.15*np.pi,1.15*np.pi,60); rl=.375; G=np.stack([np.stack([np.full(60,x),-1.3885+rl*np.cos(th),.367+rl*np.sin(th)],1) for x in sd(.55,.885,8)],1); G2=G*[1,-1,1]; xs=np.array([F.on(np.array([[.88,p[1],max(p[2],.25)]]))[0,0] for p in G[:,0]]); G[...,0]=np.minimum(G[...,0],xs[:,None]-.012); G2[...,0]=G[...,0]; [o.add(DARK,[mesh(g_),mesh(np.stack([g_[:,0],g_[:,0]*[1,0,0]+[0,y_,.30]],1))]) for g_,y_ in ((G,-1.3885),(G2,1.3885))]
    # ---- roof, rails, screen, side glass
    Rl=q['R']; rr=sd(0,1,n(1.4)); e=Rl(rr); sil=np.array([[-.375,1.400],[-.27,1.4195],[-.16,1.4345],[-.054,1.4455],[.056,1.454],[.229,1.4625],[.45,1.4655],[.573,1.4645],[.743,1.457],[.913,1.444],[1.10,1.4215]]); cz=Cv(np.c_[np.zeros(len(sil)),sil],4); f=sd(0,1,34)
    hd=q['head']; Gr=[]
    for a,t in zip(e,sd(0,1,len(e))):      # rows across; the first is the header of the screen
        yy=hd(f)[:,1]*(1-t)**2+a[1]*(1-(1-t)**2)+.030*(1-f**2)*t**4; zc=np.interp(yy,cz.f[:,1],cz.f[:,2]); zz=a[2]+(zc-a[2])*(1-f**2.3); w0=(1-t)**8; zz=zz*(1-w0)+hd(f)[:,2]*w0; Gr.append(np.stack([f*a[0],yy,zz],1))
    Gr=np.array(Gr); q['Gr']=Gr
    sm=q['seam']; y1=.32; ee=e[e[:,1]<.86]; wsR=Cv(np.r_[w(sd(j0,1,40)),ee[2:]],7); s3=np.r_[sm.f[sm.f[:,1]<.15],B['seam'][B['seam'][:,1]>.24]]; smL=Cv(s3,7); a1=smL.at(lambda P:P[:,1]-.86); a0=sm.at(lambda P:P[:,1]-y1); sms=Cv(smL(sd(.03,a1)),7); rail=Patch(wsR,sms,q['pseam'],lin(wsR.f[-1],sms.f[-1]),None,mu=4,mv=2); 
    def railg(u,v):
        G=rail.grid(u,v); N=gnorm(G); N*=np.sign((N*[1,0,.6]).sum()); G=G+N*(.011*4*v*(1-v))[None,:,None]; w=np.clip((G[...,1:2]-.25)/.38,0,1); w=w*w*(3-2*w); H=F.on(G); return np.where(w>0,G+(H-G)*w,G)
    Ga=railg(sd(0,1,n(1.4)),sd(0,1,12)); P=mesh(Ga,out=(0,-.2,.9)); o.add(BODY,hem(trim(P,near(np.r_[w.f,hd.f],.003+R0),near(sms,GAP+R0),near(q['pseam'],.0012),lambda P:YB+.04-P[:,1]),R0*.8,.016,lambda P:np.abs(P[:,1]-YB-.04)<.002)); info['rail']=rail.gap*1000
    Rm=mesh(Gr,out=(0,0,.5)); o.add(BODY,hem(trim(Rm,near(hd,.003+R0),near(np.r_[wsR.f],.0025)),.0025,.016,half))
    gl=Patch(mir(w),w,full(q['gbot'],4),full(hd,4),None,mu=2,mv=2); 
    def screen(u,v): G=gl.grid(u,v); N=gnorm(G); N*=np.sign((N*[0,-1,1]).sum()); b=4*u*(1-u); return G+N*(.012*b[:,None]*(4*v*(1-v))[None])[...,None]-N*.003
    Gg=screen(sd(0,1,50),sd(.5,1,40)); Gg[:,0,0]=0; g=mesh(Gg,out=(0,0,.5)); o.add(GLASS,hem(trim(g,near(np.r_[w.f,hd.f],.0035),near(q['gbot'],.004)),.0015,.01,half))
    wi=q['win']; wd=Cv(wi(sd(0,wi.at(lambda P:P[:,1]-y1))),5); s2=Cv(smL(sd(0,smL.at(lambda P:P[:,1]-y1))),6); fr=Patch(s2,wd,lin(s2.f[0],wd.f[0]),lin(s2.f[-1],wd.f[-1]),None,mu=2,mv=2); Gf=fr.grid(sd(0,1,n(1.5)),sd(0,1,5)); o.add(BAR,hem(trim(mesh(Gf,out=(0,-.2,.9)),near(s2,GAP+.001),near(be,.001),lambda P:np.interp(P[:,2],B['dB'][_i,2],B['dB'][_i,1])-GAP-P[:,1]),.002,.014))
    bw=Cv(be(sd(.04,1)),2); q['be']=be; sg=Patch(wd,bw,lin(wd.f[0],bw.f[0]),lin(wd.f[-1],bw.f[-1]),None,mu=2,mv=2)
    def sglass(u,v): G=sg.grid(u,v); N=gnorm(G); N*=np.sign((N*[1,0,.2]).sum()); return G+N*(.016*4*v*(1-v)*np.minimum(1,8*u)[:,None])[...,None]-N*.005
    o.add(GLASS,hem(trim(mesh(sglass(sd(0,1,n(1.2)),sd(0,1,16)),out=(0,-.2,.9)),near(wd,.002),near(bw,.002),lambda P:np.interp(P[:,2],B['dB'][_i,2],B['dB'][_i,1])-.034-P[:,1]),.001,.01))
    front_end(o,pat,n,half,arc,aw,LO,C0); rear_end(o,n,half,M,F); return o
def signed2(p,x): return CS.signed(np.asarray(p,float),np.asarray(x,float))
LOW=lambda y:np.interp(y,[-2.6,-2.0,-1.8,-1.0,.5],[.212,.198,.205,.213,.211])
Q['arch']=np.asarray(CS.Car('car_sedan',60,40).L['archF'])[:,1:]
if Q['arch'][0,0]>Q['arch'][-1,0]: Q['arch']=Q['arch'][::-1]
LAMPYZ=np.r_[Q['lampT'](sd(.35,1,40)),Q['lampB'](sd(1,.45,40))][:,1:]
outlamp=lambda X:np.where(dist(X,np.r_[Q['lampT'].f[::6],Q['lampB'].f[::6]])<.25,signed2(LAMPYZ,X[:,1:])-GAP-R0,1.)
from car_panels_front import front_end; from car_panels_rear import *

def main(out=None):
    for k,c in Q.items():
        if isinstance(c,Cv): print('%-7s fit %.1f mm  len %.2f  %s %s'%(k,1000*c.err,c.len,(c.f[0]*100).round(1),(c.f[-1]*100).round(1)))
    o=build(); print({k:tuple(np.round(v,2)) if isinstance(v,tuple) else v for k,v in o.info.items()}); print('triangles',sum(len(m[1][2]) for m in o.m)); out and pickle.dump((o.m,Q['E']),open(out,'wb')); return o

if __name__=='__main__':
    import car_panels_sedan as m; m.main(sys.argv[1] if len(sys.argv)>1 else None)
