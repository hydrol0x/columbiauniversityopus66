"""The sedan: which curves there are, where they meet, and which panels lie between them."""
import sys,os,pickle,numpy as np; from car_shell import *; from car_skin import Skin, nm, ss; import car_panels_sedan as Z; from car_panels import merge
Q,B,L=Z.Q,Z.B,{k:np.asarray(v,float) for k,v in Z.L.items()}; A=np.array; YZ=(1,2)
def tie(P,a=None,b=None): return Z.snap(np.asarray(P,float),a,b)
def through(*ps): return np.concatenate([np.atleast_2d(np.asarray(p,float)) for p in ps])
def curves(S):
    c={}; on=lambda p,ax=None:S.at(S.find(np.atleast_2d(p),ax))[0]; bon,mm=.004,.00175
    def C(n,P,gap=.004,a=None,b=None,axes=None,k=None,**kw): c[n]=Curve(S,n,tie(P,a,b),gap,axes,k,**kw); return c[n]
    mid=lambda P:np.r_[[[0,P[0][1],P[0][2]]],P[1:]]
    # ---- junctions: given once, every curve ends in them
    JF=on((Q['cowl'].f[-1]+Q['wsS'].f[0])/2); ci=on(Q['bonF'].f[-1]); cb=on(Q['slotB'].f[-1]); tip=on(Q['tip']); dc=on(Q['dc']); wt=on(Q['wsS'].f[-1]); Re=on(Q['R'].f[-1]); J11=on(B['rgS'][-1])
    # front edge of the bonnet and upper edge of the lamp are one line, the lamp's inner end stands on it
    bf,lt=Q['bonF'].f[::20],Q['lampT'].f[::20]; jo=Curve(S,'join',mid(through(bf[bf[:,0]<.35],lt[lt[:,0]>.63],tip)),0,k=9); tc=jo.where(ci+A([0,0,.004])); ci=jo.p(tc)
    C('cowl',mid(Q['cowl'].f[::20]),.008,None,JF,k=3); C('head',mid(Q['head'].f[::20]),.003,None,wt,k=3); C('bonF',jo.p(np.linspace(0,tc,200)),0,None,ci,flange=.03); C('lampT',jo.p(np.linspace(tc,jo.len,200)),mm,ci,tip); C('lampI',Q['lampI'].f[::20],0,ci,cb,k=2,flange=.03); C('lampB',Q['lampB'].f[::20],mm,cb,tip,k=5); C('slotB',mid(Q['slotB'].f[::20]),0,None,cb,k=3,flange=.03)
    t1=c['lampT'].where(Q['bonS'].f[0]); J1=c['lampT'].p(t1); C('bonS',Q['bonS'].f[::20],bon,J1,JF,k=3); C('wsS',Q['wsS'].f[::20],.003,JF,wt,k=3); C('roofS',Q['R'].f[::20],.003,wt,Re,k=3); hh=Z.Q['R'].f[-1]; C('hedR',through([0,1.106,1.411],[.17,1.1025,1.4105],[.34,1.092,1.408],[.45,1.079,1.4035],Re),.003,None,Re,k=2)
    C('rgS',B['rgS'],.003,Re,J11,k=3); x=np.linspace(0,1,30); r=J11; C('glB',np.stack([x*r[0],B['rgB'][0]+(r[1]-B['rgB'][0])*x**2.2,B['rgB'][1]+(r[2]-B['rgB'][1])*x**2],1),.004,None,J11,k=3); tw=c['wsS'].len*.20; JW=c['wsS'].p(tw); C('foot',np.array([JW*(1-t)+dc*t+A([.010,0,.006])*4*t*(1-t) for t in np.linspace(0,1,30)]),.004,JW,dc)
    # ---- the door line: front edge, sill, rear edge in one; belt and window opening in one each
    dF=L['doorF'][:,1:]; ed=B['edge']; e2=ed[ed[:,2]>.42][::-1]; low=[[-.872,.330],[-.862,.306],[-.842,.291],[-.81,.2845],[-.76,.283],[-.40,.283],[0,.283],[.40,.283],[.66,.2835],[.77,.288],[.84,.300],[.882,.322],[.912,.358]]; yz_=np.r_[dF[(dF[:,1]>.40)],low,e2[:,1:]]; lay=lambda yz:np.c_[np.full(len(yz),.85),yz]
    P=S.at(S.find(S_side(S,yz_),YZ)); C('door',P,.004,dc,None,YZ,k=26); sf=Q['seam'].f[40::20]; so=through(dc,sf[sf[:,1]<.16],B['seam'][B['seam'][:,1]>.24],B['qwO'][2:]); C('dlo',so,.003,dc,None,k=9); be=through(dc,Q['belt'].f[40::20],B['beltR'][B['beltR'][:,1]>Q['belt'].f[-1,1]+.02]) if Q['belt'].f[-1,1]<1.2 else through(dc,Q['belt'].f[40::20]); JQ=on(c['dlo'].p(c['dlo'].len)); C('belt',be,.003,dc,JQ,k=5)
    def meet(a,b,near):      # place where two curves cross
        ta,tb=np.linspace(0,a.len,4000),np.linspace(0,b.len,4000); Pa,Pb=a.p(ta),b.p(tb); d,i=cKDTree(Pb).query(Pa); d=d+(np.linalg.norm(Pa-near,axis=1)>.12)*9; k=d.argmin(); x,y=ta[k],tb[i[k]]
        for h in (2e-3,2e-4,2e-5):
            u,v=np.clip(x+h*np.arange(-12,13),0,a.len),np.clip(y+h*np.arange(-12,13),0,b.len); D=np.linalg.norm(a.p(u)[:,None]-b.p(v)[None],axis=2); i_,j_=np.unravel_index(D.argmin(),D.shape); x,y=u[i_],v[j_]
        return x,y,a.p(x)
    td9,to9,J9=meet(c['door'],c['dlo'],B['edge'][0]); 
    if td9<c['door'].len*.98: P=c['door'].p(np.linspace(0,td9,900)); c['door']=Curve(S,'door',P,.004)
    else: P=c['door'].p(c['door'].at_); C('door',P,.004,dc,c['dlo'].p(to9))
    to9=c['dlo'].where(c['door'].p(c['door'].len)); td8,tb8,J8=meet(c['door'],c['belt'],A([.80,1.36,1.05])); zB=np.linspace(1.42,.283,60); dB=B['dB'][np.argsort(B['dB'][:,2])]; yB=np.interp(zB,np.r_[.283,.40,dB[:,2]],np.r_[.2545,.236,dB[:,1]]); pB=S.at(S.find(S_side(S,np.stack([yB,zB],1)),YZ)); pre=Curve(S,'pre',pB,.004,k=5); tt,to7,JT=meet(pre,c['dlo'],pB[2]); tl,td7,J7=meet(pre,c['door'],pB[-1]); C('pilB',pre.p(np.linspace(tt,tl,300)),.004,c['dlo'].p(to7),c['door'].p(td7)); to7=c['dlo'].where(c['pilB'].p(0.)); td7=c['door'].where(c['pilB'].p(c['pilB'].len)); tpb,tbb,JB=meet(c['pilB'],c['belt'],A([.80,.27,1.01]))
    # ---- wing, front bumper
    tl2=c['lampB'].where(L['bumF'][-1]); bg=L['bumF'][:,1:]; J2=c['lampB'].p(tl2); aF=L['archF'][np.argsort(L['archF'][:,1])]; aF=aF[(aF[:,2]>.30)]; aF=through([.86,aF[0,1]-.002,.205],aF,[.88,aF[-1,1]+.002,.205]); C('archF',S.at(S.find(aF,YZ)),0,axes=YZ,k=9,flange=.022); C('bumF',S.at(S.find(through(J2,S_side(S,np.r_[bg[::-1][6:-4],[[-1.68,.625]]])),YZ)),mm,J2,None,k=2); ta1,tb1,JA=meet(c['archF'],c['bumF'],A([.88,-1.72,.64])); c['bumF']=Curve(S,'bumF',c['bumF'].p(np.linspace(0,tb1,200)),mm)
    yF0,yF1=c['archF'].p(0)[1],c['archF'].p(c['archF'].len)[1]; C('lowF',mid(through([[0,-2.337,.236],[.16,-2.324,.2355],[.32,-2.295,.233],[.46,-2.257,.228],[.58,-2.205,.221],[.68,-2.123,.213],[.755,-2.018,.207],[.80,-1.93,.204]],c['archF'].p(0))),0,k=6,flange=.02); td5=c['door'].where(S.at(S.find(A([[.88,-.866,.312]]),YZ))[0]); J5=c['door'].p(td5); C('sillJ',S.at(S.find(S_side(S,A([[J5[1],J5[2]],[-.93,.318],[-.985,.326],[-1.05,.334]])),YZ)),mm,J5,None,k=1); ta6,ts6,J6=meet(c['archF'],c['sillJ'],A([.88,-1.01,.33])); c['sillJ']=Curve(S,'sillJ',c['sillJ'].p(np.linspace(0,ts6,100)),mm)
    # ---- rear: boot, lamps, bumper
    T0=(B['lampT'][0]+B['lampB'][0])/2; J13=on(T0); I1,I2=on(B['lampT'][-1]),on(B['lampB'][-1]); C('tailT',B['lampT'],mm,J13,I1,k=5); C('tailB',B['lampB'],mm,J13,I2,k=5); C('tailI',B['lampI'],mm,I1,I2,k=2); gp=through(J11,B['bootS'][3:],B['gap'][1:]); JL=on(B['gap'][-1]); C('boot',gp,.004,J11,None,k=8); tg1,tt1,J12=meet(c['boot'],c['tailT'],B['gap'][0]); tg2,tt2,J15=meet(c['boot'],c['tailB'],B['gap'][len(B['gap'])//2]); C('lidB',mid(B['lidB']),.004,None,on(c['boot'].p(c['boot'].len)),k=3)
    ts1=c['tailI'].where(B['strT'][-1]); ts2=c['tailI'].where(B['strB'][-1]); C('strT',mid(B['strT']),mm,None,c['tailI'].p(ts1),k=2); C('strB',mid(B['strB']),mm,None,c['tailI'].p(ts2),k=2)
    t14=c['tailB'].where(B['bump'][-1]); J14=c['tailB'].p(t14); aR=B['arch'][np.argsort(B['arch'][:,1])]; aR=aR[aR[:,2]>.30]; aR=through([.87,aR[0,1]+.004,.205],aR,[.87,aR[-1,1]+.002,.243]); C('archR',S.at(S.find(aR,YZ)),0,axes=YZ,k=9,flange=.022); bu=B['bump']; C('bump',S.at(S.find(through(bu[0]+(bu[0]-bu[3])*1.2,bu),YZ)),mm,None,J14,k=4); ta3,tb3,J16=meet(c['archR'],c['bump'],bu[0]); c['bump']=Curve(S,'bump',c['bump'].p(np.linspace(tb3,c['bump'].len,300)),mm)
    C('val',mid(through(B['val'],B['low'][::-1][4:],c['archR'].p(c['archR'].len))),0,None,c['archR'].p(c['archR'].len),k=4,flange=.025); tv=c['val'].where(B['low'][int(len(B['low'])*.72)]); JV=c['val'].p(tv); x=np.linspace(0,JV[0],40); y0=S.at(np.array([[S.nu-6,0.]]))[0]; C('valB',np.stack([x,np.interp(x,c['val'].p(np.linspace(0,tv,99))[:,0],c['val'].p(np.linspace(0,tv,99))[:,1]),.250+(JV[2]-.262)*(x/JV[0])**4],1),0,None,None,axes=(0,2),k=3,flange=.02); C('valE',np.linspace(JV,c['valB'].p(c['valB'].len),20),0,JV,c['valB'].p(c['valB'].len),axes=(0,2)); ya,yb=c['archF'].p(c['archF'].len),c['archR'].p(0); t=np.linspace(0,1,40); C('sill',S.at(S.find(S_side(S,np.stack([ya[1]+(yb[1]-ya[1])*t,ya[2]+(yb[2]-ya[2])*t],1)),YZ)),0,ya,yb,flange=.02)
    fl=B['flap'][:-1]; C('flap',through(S.at(S.find(fl)),S.at(S.find(fl))[:1]),.003)
    # ---- openings of the front: own shapes, corners rounded
    mb=on(Q['mouthB'].f[-1]); mt=on(Q['mouthT'].f[-1]); C('mouthT',mid(Q['mouthT'].f[::20]),0,None,mt,k=3,flange=.03); C('mouthS',Q['mS2'].f[::20],0,mt,mb,k=2,flange=.03); C('mouthB',mid(Q['mouthB'].f[::20]),0,None,mb,k=4,flange=.03)
    co=Q['cornA'].f[::16]; t=np.linspace(0,1,len(co)); e0,e1=on(co[0]),on(co[-1]); C('cornO',co,0,e0,e1,k=3,flange=.03); C('cornI',co+A([-.062,-.01,-.018])*(np.sin(np.pi*t)**.75)[:,None],0,e0,e1,k=3,flange=.03)
    for n,(a,b) in dict(m_bon=('bonF','cowl'),m_scr=('cowl','head'),m_roof=('head','hedR'),m_rg=('hedR','glB'),m_up=('glB','strT'),m_str=('strT','strB'),m_lo=('strB','lidB'),m_bump=('lidB','val'),m_val=('val','valB'),m_beam=('slotB','mouthT'),m_lip=('mouthB','lowF')).items():
        u0,u1=c[a].q(0.)[0],c[b].q(0.)[0]; u=np.linspace(u0,u1,max(8,int(abs(u1-u0)*3))); c[n]=Curve(S,n,S.at(np.stack([u,0*u],1)),0,mid=True)
    g=dict(tw=tw,t1=t1,tl2=tl2,td5=td5,td7=td7,td8=td8,td9=c['door'].len,to7=to7,to9=to9,tb8=tb8,tbb=tbb,tpb=tpb,ta1=ta1,ta6=ta6,tt1=tt1,tt2=tt2,tg1=tg1,tg2=tg2,ts1=ts1,ts2=ts2,t14=t14,ta3=ta3,tv=tv); return c,g
def S_side(S,yz):
    """points on the left flank with these y,z (start for the search)"""
    yz=np.asarray(yz,float); X=S.G.reshape(-1,3); k=X[:,0]>.45; X=X[k]; return np.c_[X[cKDTree(X[:,1:]).query(yz)[1]][:,0],yz]
def forms(S):
    """what is pressed into the skin: flared wheel arches, the shoulder line through the doors, the line above the sill. All parts take it from the skin, so nothing gets out of line"""
    from car_panels import ridge; step=lambda x,a,b:ss((x-a)/(b-a)); fade=lambda y,a,b,c_,d:step(y,a,b)*(1-step(y,c_,d))
    # smooth curves z(y), so that the height above them has no jumps anywhere
    f1,f2=[np.polynomial.Polynomial.fit(np.asarray(L[k])[:,1],np.asarray(L[k])[:,2],n) for k,n in (('cr',3),('cr2',5))]; f2_=lambda y:f2(np.clip(y,-.95,1.05))
    def h(X):
        Y=X.reshape(-1,3); y,z=Y[:,1],Y[:,2]; side=step(np.abs(Y[:,0]),.55,.70); o=np.zeros(len(Y))
        for k in (-1.3885,1.3885): r=np.maximum(np.hypot(y-k,z-.367)-.372,0); o+=(.008 if k<0 else .006)*np.exp(-(r/.085)**2)*step(z,.22,.40)*(1-step(z,.74,.90))*side
        o+=side*(ridge(z-f1(y),.004,.030,.035,.11)*fade(y,-1.45,-.70,1.00,1.70)*(1-step(z,1.02,1.10))+ridge(z-f2_(y),.0045,.022,.08,.05)*fade(y,-.88,-.25,.45,.98)*step(z,.22,.32))
        return o.reshape(X.shape[:-1])
    return h
def panels(S,c,g):
    s=lambda n,a=None,b=None:Seg(c[n],a,b); r=rev; P=[]; G=type('G',(),g); big={('archF','lowF'):.012,('archF','sill'):.012,('archR','sill'):.012,('archR','val'):.012,('mouthT','mouthS'):.014,('mouthS','mouthB'):.014,('door','belt'):.0065}
    def pan(n,tag,segs,**k): P.append(Panel(S,n,tag,segs,rho=big,**k))
    pan('bonnet',BODY,[s('bonF'),s('lampT',0,G.t1),s('bonS'),r(c['cowl']),r(c['m_bon'])]); pan('lamp',LAMP,[s('lampT'),r(c['lampB']),r(c['lampI'])],h=.009)
    pan('wing',BODY,[s('bonS'),s('wsS',0,G.tw),s('foot'),s('door',0,G.td5),s('sillJ'),r(c['archF'],G.ta6,G.ta1),r(c['bumF']),s('lampB',G.tl2),r(c['lampT'],None,G.t1)])
    pan('bumper front',BODY,[s('slotB'),s('lampB',0,G.tl2),s('bumF'),r(c['archF'],G.ta1,0),r(c['lowF']),r(c['m_lip']),s('mouthB'),r(c['mouthS']),r(c['mouthT']),r(c['m_beam'])],holes=[[s('cornO'),r(c['cornI'])]])
    pan('door front',BODY,[s('door',0,G.td7),r(c['pilB'],None,G.tpb),r(c['belt'],G.tbb,0)]); pan('door rear',BODY,[s('door',G.td7,G.td8),r(c['belt'],G.tb8,G.tbb),s('pilB',G.tpb)])
    pan('side',BODY,[r(c['foot']),s('wsS',G.tw),s('roofS'),s('rgS'),s('boot',0,G.tg1),r(c['tailT'],G.tt1,0),s('tailB',0,G.t14),r(c['bump']),r(c['archR'],G.ta3,0),r(c['sill']),r(c['archF'],None,G.ta6),r(c['sillJ']),s('door',G.td5,G.td8),s('belt',G.tb8),r(c['dlo'])],holes=[c['flap']]); pan('flap',BODY,[c['flap']],h=.012)
    pan('roof',BODY,[s('head'),s('roofS'),r(c['hedR']),r(c['m_roof'])],h=.014); pan('screen',GLASS,[s('cowl'),s('wsS'),r(c['head']),r(c['m_scr'])],h=.016,sink=.002); pan('rear glass',GLASS,[s('hedR'),s('rgS'),r(c['glB']),r(c['m_rg'])],h=.016,sink=.002)
    pan('boot upper',BODY,[s('glB'),s('boot',0,G.tg1),s('tailT',G.tt1),s('tailI',0,G.ts1),r(c['strT']),r(c['m_up'])]); pan('boot lower',BODY,[s('strB'),s('tailI',G.ts2),r(c['tailB'],None,G.tt2),s('boot',G.tg2),r(c['lidB']),r(c['m_lo'])]); pan('strip',BAR,[s('strT'),s('tailI',G.ts1,G.ts2),r(c['strB']),r(c['m_str'])],h=.008)
    pan('tail outer',LAMP,[r(c['tailT'],G.tt1,0),s('tailB',0,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009); pan('tail inner',LAMP,[s('tailT',G.tt1),s('tailI'),r(c['tailB'],None,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009)
    pan('bumper rear',BODY,[s('lidB'),r(c['boot'],None,G.tg2),r(c['tailB'],G.tt2,G.t14),r(c['bump']),s('archR',G.ta3),r(c['val']),r(c['m_bump'])])
    pan('valance',DARK,[s('val',0,G.tv),s('valE'),r(c['valB']),r(c['m_val'])],sink=.012,flange=.006); k1,k2=[Curve(S,n+'+',c[n].p(np.linspace(0,c[n].len,120)),.002,flange=.010) for n in ('cornO','cornI')]; pan('corner lamp',LAMP,[Seg(k1),r(k2)],sink=.014,h=.009)
    # ---- windows: frame with glass set in, all from the same belt, pillar and opening curves
    def pane(n,parts):
        K=[Curve(S,x.c.name+'+',x.c.p(np.linspace(x.a,x.b,max(8,int(abs(x.b-x.a)/.01)))),2*(w-R)) for x,w in parts]; o=Panel.__new__(Panel); o.S,o.name,o.rho,o.warn=S,n,{},[]; j=o.outline.__func__; q=j(o,[Seg(x) for x in K],False)['q']; W=o.warn; q=S.at(np.r_[q,q[:1]]); e=Curve(S,n,q,.0006,flange=.006); return e
    div=S.at(S.find(B['div'][::4],YZ)); dv=Curve(S,'div',np.r_[div[:1]+(div[:1]-div[4:5])*.3,div,div[-1:]+(div[-1:]-div[-5:-4])*.3],0.); 
    def cross(a,b): ta,tb=np.linspace(0,a.len,3000),np.linspace(0,b.len,3000); d,i=cKDTree(b.p(tb)).query(a.p(ta)); k=d.argmin(); return ta[k],tb[i[k]]
    d0,b0=cross(dv,c['belt']); d1,o1=cross(dv,c['door']); w1,w2,w3=.024,.052,.016
    p1=pane('glass front',[(s('belt',0,G.tbb),w3),(r(c['pilB'],G.tpb,0),w2),(r(c['dlo'],G.to7,0),w1)]); p2=pane('glass rear',[(s('belt',G.tbb,b0),w3),(Seg(dv,d0,d1),.010),(s('door',o1),w1),(r(c['dlo'],G.to9,G.to7),w1),(s('pilB',0,G.tpb),w2)]); p3=pane('glass small',[(s('belt',b0,G.tb8),w3),(s('door',G.td8,o1),w1),(Seg(dv,d1,d0),.010)])
    pan('frame front',DARK,[s('belt',0,G.tbb),r(c['pilB'],G.tpb,0),r(c['dlo'],G.to7,0)],holes=[p1],sink=.0015); pan('frame rear',DARK,[s('belt',G.tbb,G.tb8),s('door',G.td8),r(c['dlo'],G.to9,G.to7),s('pilB',0,G.tpb)],holes=[p2,p3],sink=.0015)
    for x in (p1,p2,p3): pan(x.name,GLASS,[x],sink=.003,h=.012)
    pan('pane rear',DARK,[s('belt',G.tb8),r(c['dlo'],None,G.to9),r(c['door'],None,G.td8)],sink=.0015); return P
def flat(S,pts,h=.02,sink=0.):
    """mesh inside a closed line on the skin"""
    e=Curve(S,'x',through(pts,pts[:1]),0); p=Panel(S,'x',BLACK,[e],h=h); return p
def behind(S,c,g):
    """dark boxes behind the openings, arch liners, floor, the valance"""
    o=[]; line=lambda n,a,b,k=60:c[n].p(np.linspace(a,b,k))
    def rim(n,a,b,k,mid_,deep=.026,out=.003):
        """edge of an opening, set back behind the turned edge and a little outwards"""
        P,T_,N,B_=c[n].frame(np.linspace(a,b,k)); sg=np.sign(((P-mid_)*B_).sum(1)); X=P-N*deep+B_*(sg*out)[:,None]; return X
    def box(U,D,back,mirror=True):
        """U, D: rows of rims from the middle (or one end) outwards"""
        W=np.stack([U,U+back,.5*(U+D)+back*1.02,D+back,D],1)
        if mirror: W[0,:,0]=0
        o.append((BLACK,grid_(W,inward=.5*(U+D)+A(back)*.5)))
    def pair(up,side_,lo,back=0,k=60):
        m=.5*(c[up].p(c[up].len*.6)+c[lo].p(c[lo].len*.6)); l=c[side_].len; U=np.r_[rim(up,0,c[up].len,k,m),rim(side_,0,l*.5,16,m)[1:]]; D=np.r_[rim(lo,0,c[lo].len,k,m),rim(side_,l,l*.5,16,m)[1:]]; box(U,D,A([0,.11,0]))
    pair('bonF','lampI','slotB',0); pair('mouthT','mouthS','mouthB',0)
    m=.5*(c['cornO'].p(c['cornO'].len/2)+c['cornI'].p(c['cornI'].len/2)); box(rim('cornO',0,c['cornO'].len,50,m),rim('cornI',0,c['cornI'].len,50,m),A([-.02,.06,0]),False)
    def bar(up,side_,lo,t,h,deep,thick,k=110):
        """a bar from wall to wall of an opening, t of the way down, its face deep under the skin; it ends on the turned edge"""
        x=np.linspace(0,1,k); x=1-(1-x)**1.4; a,b,e=c[up],c[lo],c[side_]; M=(1-t)*a.p(x*a.len)+t*b.p(x*b.len); M=M+(x**6)[:,None]*(e.p(t*e.len)-M[-1]); q=S.find(M); q[0,1]=0; P,N=S.at(q),S.nrm(q); C=P-N*(deep+thick/2); T_=nm(np.gradient(C,axis=0)); T_[0]=[1,0,0]; Up=nm(np.cross(T_,N)); Up*=np.sign(Up[:,2:]); a_=np.linspace(0,2*np.pi,29); f=lambda v:np.sign(v)*np.abs(v)**.55; G=C[:,None]+N[:,None]*(thick/2*f(np.cos(a_)))[None,:,None]+Up[:,None]*(h/2*f(np.sin(a_)))[None,:,None]; G[0,:,0]=0; X,n,T2=grid_(G,inward=C); w=lambda v:v.reshape(G.shape); n=-n; T2=T2[:,::-1]; n=n.reshape(G.shape); n[0,:,0]=0; m_=nm(n[:,0]+n[:,-1]); n[:,0]=n[:,-1]=m_; o.append((BAR,(X,nm(n).reshape(-1,3),T2)))
    for t in (.24,.52,.80): bar('mouthT','mouthS','mouthB',t,.026,.008,.018)
    for t in (.36,.70): bar('bonF','lampI','slotB',t,.011,.006,.014)
    for n,y in (('archF',-1.3885),('archR',1.3885)):
        P=line(n,0,c[n].len,90); r=P-A([0,y,.36]); r[:,0]=0; r=nm(r); r[P[:,2]<.36]*=A([0,1,0]); r=nm(r); q=P+r*.010; q[:,2]=np.maximum(q[:,2],P[:,2].min()+.03); xs=np.linspace(0,1,8); W=np.stack([np.c_[(P[:,0]-.016)*(1-t)+.52*t,q[:,1:]] for t in xs],1); o.append((BLACK,grid_(W,inward=A([.7,y,.36])))); cap=np.stack([W[:,-1],np.c_[np.full(90,.52),np.full(90,y),np.full(90,.30)]],1); o.append((BLACK,grid_(cap,inward=A([.7,y,.36]))))
    return o
def grid_(W,inward):
    """grid as a mesh whose normals look at a point or a line of points"""
    from car_panels import gnorm,tri; W=np.asarray(W,float); N=nm(gnorm(W)); I=np.broadcast_to(np.asarray(inward)[...,None,:] if np.ndim(inward)==2 else inward,W.shape); f=np.sign(((I-W)*N).sum(-1).sum()); N=N*f; X=W.reshape(-1,3); n=N.reshape(-1,3); T=tri(*W.shape[:2]).copy(); g=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); b=(g*n[T].mean(1)).sum(1)<0; T[b]=T[b][:,::-1]; return X,n,T.astype(np.int32)
def main(npz,out=None):
    import time; t=time.time(); z=np.load(npz); S=Skin(z['X'].copy(),int(z['nu']),int(z['nv'])); S.press=forms(S)
    c,g=curves(S); P=panels(S,c,g); [print('!',w) for p in P for w in p.warn]; m=[]
    for p in P:
        a=merge(p.mesh()); m+=[(p.tag,a),(p.tag,(a[0]*[-1,1,1],a[1]*[-1,1,1],a[2][:,::-1]))]
    for n,x in c.items():
        if x.gap>0 and not x.mid: a=channel(x); m+=[(BLACK,a),(BLACK,(a[0]*[-1,1,1],a[1]*[-1,1,1],a[2][:,::-1]))]
    for t_,a in behind(S,c,g): m+=[(t_,a),(t_,(a[0]*[-1,1,1],a[1]*[-1,1,1],a[2][:,::-1]))]
    print('panels',len(P),'triangles',sum(len(x[1][2]) for x in m),'%.0f s'%(time.time()-t)); out and pickle.dump((m,{}),open(out,'wb')); return S,c,g,P,m
if __name__=='__main__': main(*sys.argv[1:])
