"""The compact SUV: its finished shape (car_suv_shape.npz; our own drawing, metres), what is pressed into the skin, and which panels lie between the curves.
python3 car_shell_suv.py out.pkl builds it; python3 car_check.py out.pkl suv builds and checks it. car_near.py makes the versions for the game"""
from car_body import *; from shapely.geometry import LineString
HUB=(-1.365,1.355); HANDLES=((.105,.975),(.955,.990)); TRACK=(.8000,.8000); RIMS='five'; SHAPE=shape_of('car_suv_shape.npz'); WHEEL=(.362,1.127,1.06)      # height of the axle, wheel against the sedan's: radius, breadth
MIDY=1.3      # middle of the round views from the front and from the rear
def polar(S,aa,sg=-1):
    """points of the front skin (sg -1) or the rear skin (1) by angle (degrees from straight ahead, seen from above) and height"""
    aa=A(aa,float); X=S.G.reshape(-1,3); X=X[(X[:,1]*sg>MIDY+.1)&(X[:,2]>.2)&(X[:,0]>=0)&(X[:,2]<1.2)]; f=lambda P:np.stack([np.degrees(np.arctan2(P[:,0],P[:,1]*sg-MIDY)),P[:,2]*100],1); w=aa*[1,100]; q=S.find(X[cKDTree(f(X)).query(w)[1]])
    for _ in range(14):
        e=1e-3; r=w-f(S.at(q)); a,b=[(f(S.at(q+d))-f(S.at(q-d)))/(2*e) for d in (A([e,0]),A([0,e]))]; d=a[:,0]*b[:,1]-a[:,1]*b[:,0]; d=np.where(np.abs(d)<1e-9,1e-9,d); q=q+np.clip(np.stack([(r[:,0]*b[:,1]-r[:,1]*b[:,0])/d,(a[:,0]*r[:,1]-a[:,1]*r[:,0])/d],1),-3,3); q[:,1]=np.where(aa[:,0]==0,0,np.maximum(q[:,1],0))
    m=np.abs(w-f(S.at(q))).max(); m>.05 and print('polar off by',m); return S.at(q)
def forms(S):
    """what is pressed into the skin; own lines, given as a few points each"""
    step=lambda x,a,b:ss((x-a)/(b-a)); flank=lambda yz:S.ev(S.find(S_side(S,np.asarray(yz,float)),YZ)); mir=lambda P:np.r_[P[::-1][:-1]*[-1,1,1],P]; near=lambda P:S.ev(S.find(np.asarray(P,float))); S.press=None
    smooth=lambda P,n=200:(lambda t,u:CubicSpline(t,P)(u))(np.linspace(0,1,len(P)),np.linspace(0,1,n))
    def across(P,k=8): e=Cv(mir(A(P)),k).f; e=e[e[:,0]>=0]; return Line(S,np.r_[[[0,*e[0,1:]]],e])
    def flare(Y):
        y,z=Y[:,1],Y[:,2]; side=step(np.abs(Y[:,0]),.55,.70); o=np.zeros(len(Y))
        for k in HUB: r=np.maximum((np.abs(y-k)**2.6+np.abs(z-.358)**2.6)**(1/2.6)-.45,0); o+=.012*np.exp(-(r/.085)**2)*step(z,.22,.40)*(1-step(z,.80,.98))*side
        return o
    def hollow(Y):      # a long shallow hollow above the sill, between the wheels
        y,z=Y[:,1],Y[:,2]; return -.009*np.exp(-((z-.62-.05*(y+.1))/.115)**2)*step(y,-.98,-.45)*(1-step(y,.45,.98))*step(np.abs(Y[:,0]),.55,.70)
    F=[flare,hollow]
    # shoulder: out of the head lamp, rising to the tail lamp
    y=np.linspace(-1.74,1.98,180); z=1.052+.0235*y-.0020*y*y; HP=[(-1.70,.0),(-1.58,.0120),(-1.30,.0290),(-.80,.0360),(1.20,.0370),(1.60,.0330),(1.84,.0200),(1.95,0)]; X=flank(np.stack([y,z],1)); z=z-PchipInterpolator(*np.transpose([(-1.8,0),*HP,(2.05,0)]))(y)*S.nrm0(S.find(X))[:,2]; l=Line(S,flank(np.stack([y,z],1))); F.append(Crease(l,course(l,HP),.080,.30,.0045,p=2.))
    # low on the doors, climbing towards the rear wheel
    y=np.linspace(-.76,.80,120); z=PchipInterpolator([-.76,-.40,.10,.45,.80],[.478,.462,.470,.500,.565])(y); l=Line(S,Cv(flank(np.stack([y,z],1)),7).f); F.append(Crease(l,course(l,[(-.74,0),(-.35,.0145),(.25,.0180),(.55,.0125),(.78,0)]),.19,.085,.006))
    # spoiler: the roof runs out in an edge over the glass
    l=across(near([[0,2.055,1.597],[.221,2.046,1.597],[.42,2.011,1.590],[.552,1.967,1.564],[.616,1.929,1.530]]),6); F.append(Crease(l,course(l,[(0,.024),(.38,.023),(.52,.015),(.60,0)],0),.12,.050,.006))
    # bonnet: a ridge from the lamp's inner end to the foot of the windscreen pillar
    top=lambda xy:(lambda X:S.ev(S.find(np.c_[A(xy),X[cKDTree(X[:,:2]).query(A(xy))[1]][:,2]],(0,1))))((lambda X:X[X[:,2]>.8])(S.G.reshape(-1,3))); l=Line(S,top(smooth(A([[.440,-2.13],[.490,-1.95],[.545,-1.70],[.585,-1.45],[.612,-1.24]]),80)),up=(-1,0,0),k=4); F.append(Crease(l,course(l,[(-2.12,0),(-1.95,.0075),(-1.6,.0090),(-1.38,.0060),(-1.25,0)]),.24,.085,.007))
    # face: an edge below the lamps from the grille to the wheel arch, a plane above it and one below
    l=Line(S,polar(S,smooth(A([[20.5,.745],[27,.757],[35,.770],[44,.780],[52,.786],[60,.789],[70,.790]]),90)),k=5); F.append(Crease(l,course(l,[(-2.27,0),(-2.23,.0085),(-2.08,.0145),(-1.90,.0140),(-1.76,.0080),(-1.64,0)]),.075,.13,.0045))
    # tailgate: one edge from lamp to lamp, above the plate
    l=across(polar(S,[[0,1.065],[4,1.065],[8,1.064],[12,1.062],[16,1.058],[19,1.053]],1)); F.append(Crease(l,course(l,[(0,.013),(.10,.0115),(.20,.0060),(.29,0)],0),.085,.17,.006))
    # rear bumper: a ledge under the tailgate, out of the wheel arch
    l=across(polar(S,smooth(A([[0,.640],[8,.640],[16,.641],[25,.643],[35,.645],[46,.646],[57,.645],[69,.642]])),1),12); F.append(Crease(l,course(l,[(1.68,.0050),(1.80,.0080),(1.95,.0140),(2.15,.0210),(2.32,.0220)]),course(l,[(1.70,.040),(2.0,.055),(2.28,.056),(2.32,.050)]),.22,.004))
    # number plate: a flat pocket in the tailgate
    p=rounded([[-.225,.785],[.225,.785],[.242,.942],[-.242,.942]],.018); p=np.asarray(LineString(np.r_[p,p[:1]]).segmentize(.003).coords)[:-1]; p=p[p[:,0]>=0]; p=p[np.argsort(np.arctan2(p[:,1]-.863,p[:,0]))]; p=np.r_[[[0,p[0,1]]],p[1:-1] if p[0,0]<1e-6 else p,[[0,p[-1,1]]]]; X=S.ev(S.find(np.c_[p[:,0],np.full(len(p),2.30),p[:,1]],(0,2))); F.append(Pocket(Line(S,X,close=S.ev(S.find([[0,2.30,.863]],(0,2)))[0],knot=.004),.009,.012,.30))
    # hollows behind the door handles
    for y0,z0 in HANDLES: a=np.linspace(0,2*np.pi,90); p=np.stack([y0+.074*np.sign(np.cos(a))*np.abs(np.cos(a))**.8,z0-.002+.034*np.sin(a)],1); F.append(Pocket(Line(S,flank(p),close=flank([[y0,z0]])[0]),.017,.030,.10,cup=True))
    return press(S,F)
def panels(S,c,g,only=None):
    s=lambda n,a=None,b=None:Seg(c[n],a,b); r=rev; P=[]; G=type('G',(),g); big={('archF','lowF'):.012,('archF','sill'):.012,('archR','sill'):.012,('door','belt'):.0045,('bonF','lampI'):.006,('lampI','lampB'):.012,('mouthT','mouthS'):.018,('mouthS','mouthB'):.018,('grT','grS'):.030,('grS','grB'):.035}
    def pan(n,tag,segs,**k): (only is None or n in only) and P.append(Panel(S,n,tag,segs,rho={**big,**k.pop('tight',{})},**k))
    both=lambda *n:(lambda X:np.r_[X,X*[-1,1,1]])(np.concatenate([c[k].p(np.linspace(0,c[k].len,150)) for k in n]))
    pan('bonnet',BODY,[s('bonF'),s('lampT',0,G.t1),s('bonS',0,G.tk),r(c['cowF']),r(c['m_bon'])]); pan('cowl panel',DARK,[s('cowF'),s('bonS',G.tk),r(c['cowl']),r(c['m_cow'])],sink=.004); pan('lamp',LAMP,[s('lampT'),r(c['lampB']),r(c['lampI'])],h=.009,flange=.005)
    pan('wing',BODY,[s('bonS'),s('wsS',0,G.tw),s('foot'),s('door',0,G.td5),s('sillJ'),r(c['archF'],G.ta6,G.ta1),r(c['bumF']),s('lampB',G.tl2),r(c['lampT'],None,G.t1)])
    pan('bumper front',BODY,[s('bonF'),s('lampI'),s('lampB',0,G.tl2),s('bumF'),r(c['archF'],G.ta1,G.tc1),r(c['lowS']),r(c['m_l1']),s('mouthB'),r(c['mouthS']),r(c['mouthT']),r(c['m_mid']),s('grB'),r(c['grS']),r(c['grT']),r(c['m_beam'])],holes=[[s('cornO'),r(c['cornI'])]])
    pan('chin',DARK,[s('lowS'),r(c['archF'],G.tc1,0),r(c['lowF'],None,G.tsk),r(c['skid']),r(c['m_l2'])]); pan('skid',STEEL,[s('skid'),r(c['lowF'],G.tsk,0),r(c['m_sk'])])
    pan('door front',BODY,[s('door',0,G.td7),r(c['pilB'],None,G.tpb),r(c['belt'],G.tbb,0)]); pan('door rear',BODY,[s('door',G.td7,G.td8),r(c['belt'],G.tb8,G.tbb),s('pilB',G.tpb)])
    pan('side',BODY,[r(c['foot']),s('wsS',G.tw),s('roofS'),s('boot',0,G.tg1),r(c['tailT'],G.tt1,0),s('tailB',0,G.t14),r(c['bump']),r(c['archR'],G.ta3,G.ts2),r(c['cladS']),r(c['archF'],G.ts1,G.ta6),r(c['sillJ']),s('door',G.td5,G.td8),r(c['dlo'])],holes=[c['flap']],tight={('bump','archR'):.012}); pan('flap',BODY,[c['flap']],h=.012)
    pan('roof',BODY,[s('head'),s('roofS'),r(c['hedR']),r(c['m_roof'])],h=.014); pan('screen',GLASS,[s('cowl'),s('wsS'),r(c['head']),r(c['m_scr'])],h=.016,sink=.0055,glass=Glass(both('cowl','wsS','head'),'mid',bow=.018))
    pan('spoiler',BODY,[s('hedR'),s('boot',0,G.tgL),r(c['lipS']),r(c['m_sp'])]); pan('spoiler lip',DARK,[s('lipS'),s('boot',G.tgL,G.tgS),r(c['glT']),r(c['m_li'])],h=.009); bt=c['boot'].p(np.linspace(G.tgS,G.tgB,120)); pan('rear glass',GLASS,[s('glT'),s('boot',G.tgS,G.tgB),r(c['glB']),r(c['m_rg'])],h=.016,sink=.006,glass=Glass(np.r_[both('glT','glB'),bt,bt*[-1,1,1]],'mid',bow=.016))
    pan('tailgate',BODY,[s('glB'),s('boot',G.tgB,G.tg1),s('tailT',G.tt1),s('tailI'),r(c['tailB'],None,G.tt2),s('boot',G.tg2),r(c['lidB']),r(c['m_lo'])])
    pan('tail outer',RED,[r(c['tailT'],G.tt1,0),s('tailB',0,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009,flange=.005); pan('tail inner',RED,[s('tailT',G.tt1),s('tailI'),r(c['tailB'],None,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009,flange=.005)
    pan('bumper rear',BODY,[s('lidB'),r(c['boot'],None,G.tg2),r(c['tailB'],G.tt2,G.t14),r(c['bump']),s('archR',G.ta3,G.tv),r(c['val']),r(c['m_bump'])],tight={('bump','archR'):.0022}); pan('valance',DARK,[s('val'),s('archR',G.tv),r(c['valB']),r(c['m_val'])],holes=[c['refl']]); pan('reflector',RED,[c['refl']],h=.009,flange=.005)
    # cladding: one dark ring round each wheel, a strip along the sill between them; they stand a little proud
    pr=-.0035; ring=lambda n,a,o:pan(n,DARK,[s(a),s(o+'1'),r(c[o]),s(o+'0')],sink=pr,h=.009); ring('clad front','archF','openF'); ring('clad rear','archR','openR'); pan('clad sill',DARK,[s('cladS'),r(c['archR'],G.ts2,0),r(c['sill']),r(c['archF'],None,G.ts1)],sink=.0)
    side_glass(S,c,g,pan); return P
def side_glass(S,c,g,pan,sail=((-.60,1.45),(-.585,1.25),(-.570,1.00))):
    """front door, rear door, and a third window behind it; dark frames, all from the same belt, pillar and opening curves"""
    s=lambda n,a=None,b=None:Seg(c[n],a,b); r=rev; G=type('G',(),g)
    def pane(n,parts):
        K=[Curve(S,x.c.name+'+',x.c.p(np.linspace(x.a,x.b,max(8,int(abs(x.b-x.a)/.01)))),2*(w-R)) for x,w in parts]; o=Panel.__new__(Panel); o.S,o.name,o.rho,o.warn=S,n,{},[]; q=Panel.outline(o,[Seg(x) for x in K],False)['q']; q=S.at(np.r_[q,q[:1]]); return Curve(S,n,q,.0006,flange=.006)
    def cross(a,b): ta,tb=np.linspace(0,a.len,3000),np.linspace(0,b.len,3000); d,i=cKDTree(b.p(tb)).query(a.p(ta)); k=d.argmin(); return ta[k],tb[i[k]]
    w1,w2,w3=.024,.052,.016; sv=Curve(S,'corner',S.ev(S.find(S_side(S,A(sail)),YZ)),0.,k=1); a0,b1=cross(sv,c['dlo']); a1,b2=cross(sv,c['belt'])
    p1=pane('glass front',[(s('belt',b2,G.tbb),w3),(r(c['pilB'],G.tpb,0),w2),(r(c['dlo'],G.to7,b1),w1),(Seg(sv,a0,a1),.010)]); p2=pane('glass rear',[(s('belt',G.tbb,G.tb8),w3),(s('door',G.td8),.030),(r(c['dlo'],G.to9,G.to7),w1),(s('pilB',0,G.tpb),w2)]); p3=pane('glass quarter',[(r(c['dlo'],None,G.to9),.020),(r(c['door'],None,G.td8),.026)])
    pan('frame front',DARK,[s('belt',0,G.tbb),r(c['pilB'],G.tpb,0),r(c['dlo'],G.to7,0)],holes=[p1],sink=.0015); pan('frame rear',DARK,[s('belt',G.tbb,G.tb8),s('door',G.td8),r(c['dlo'],G.to9,G.to7),s('pilB',0,G.tpb)],holes=[p2],sink=.0015); pan('frame quarter',DARK,[r(c['dlo'],None,G.to9),r(c['door'],None,G.td8)],holes=[p3],sink=.0015)
    [pan(x.name,GLASS,[x],sink=.0045,h=.012,glass=Glass(x.p(np.linspace(0,x.len,300)),'side')) for x in (p1,p2,p3)]
def lamps(S,c,P):
    """what lies behind the lamp covers"""
    from car_lamp import Room; from shapely.geometry import Polygon,box; D={p.name:p for p in P}; o=[]; near=lambda X,n:cKDTree(c[n].p(np.linspace(0,c[n].len,300))).query(X)[0]; soft=lambda g,r=.004:(lambda q:max(getattr(q,'geoms',[q]),key=lambda t:t.area))(g.buffer(-r).buffer(r)); ang=lambda X:np.degrees(np.arctan2(X[:,0],-(X[:,1]+MIDY)))
    if 'lamp' in D:      # two projectors side by side, the turn light in the outer end, a bright line along the lower edge that climbs the inner end
        R=Room(S,D['lamp']); G=S.G.reshape(-1,3); G=G[(G[:,1]<-1.3)&(G[:,0]>.05)]; a=ang(G); at=lambda u,z:G[np.hypot((a-u)*.013,G[:,2]-z).argmin()][[0,2]]; h1,m1=R.projector(*at(30.2,.9395),r=.0185,rim=.0060,depth=.036,back=.026); h2,m2=R.projector(*at(37.8,.9480),r=.0170,rim=.0055,depth=.036,back=.026)
        q=np.asarray(R.poly.buffer(-.0215).exterior.segmentize(.002).coords); u=ang(R.at(q,0.)); t=soft(Polygon(q[(u>45.5)&(u<57)]).buffer(0),.004); W_=((0,.0040),(.0010,.0110),(.0024,.0125),(.0070,.0135),(.0084,.0165),(.0150,.0325),(.0165,.0340))
        o+=m1+m2+R.reflector(t,depth=.036,deep=.034,shrink=.62,flute=.010,tag=STEEL,bulb=AMBER)+[R.housing([h1,h2,t],W_),R.guide(.0080,.0140,lambda X:(near(X,'lampB')<near(X,'lampT'))|(near(X,'lampI')<.014),r=.0036)]
    if 'tail outer' in D:
        R=Room(S,D['tail outer']); t=soft(R.poly.buffer(-.033),.008); o+=R.reflector(t,depth=.034,deep=.042,shrink=.60,tag=STEEL,bulb=GLOWRED)+[R.housing([t],((0,.0040),(.0015,.0110),(.0030,.0125),(.0090,.0135),(.0105,.0165),(.0220,.0330),(.0250,.0340))),R.guide(.0145,.0150,lambda X:near(X,'boot')>.018,tag=GLOWRED,r=.0052)]
    if 'tail inner' in D:      # outer part red, inner end the white reversing light
        R=Room(S,D['tail inner']); g=soft(R.poly.buffer(-.024),.006); b=np.asarray(g.exterior.coords); x=np.abs(R.at(b,0.)[:,0]); ax=1 if np.ptp(b[:,1])>np.ptp(b[:,0]) else 0; k=np.polyfit(b[:,ax],x,1); v=(.435-k[1])/k[0]; cut=lambda s_:g.intersection(box(-9,-9,9,v-s_) if ax and s_>0 else box(-9,v-s_,9,9) if ax else box(-9,-9,v-s_,9) if s_>0 else box(v-s_,-9,9,9)); two=[soft(cut(.005),.003),soft(cut(-.005),.003)]; two.sort(key=lambda q:np.abs(R.at(np.asarray(q.exterior.coords),0.)[:,0]).mean())
        o+=R.reflector(two[1],depth=.034,deep=.034,shrink=.62,tag=STEEL,bulb=GLOWRED)+R.reflector(two[0],depth=.034,deep=.028,shrink=.70,tag=STEEL,bulb=GUIDE)+[R.housing(two,((0,.0040),(.0015,.0110),(.0030,.0125),(.0080,.0135),(.0095,.0165),(.0190,.0330),(.0220,.0340))),R.guide(.0125,.0150,lambda X:near(X,'boot')>.016,tag=GLOWRED,r=.0045)]
    if 'reflector' in D: R=Room(S,D['reflector']); o.append(R.sheet(R.poly,lambda p:.0045+.0008*np.abs(np.sin(np.pi*p[:,0]/.004))+.0008*np.abs(np.sin(np.pi*p[:,1]/.004)),GLOWRED,h=.0012,step=.002))
    return o
BORDER={'screen':dict(low=.080,top=.045,side=.032,patch=(.105,.135)),'rear glass':dict(low=.045,top=.055,side=.050)}      # black border of the glass
SUV=dict(seat=(.365,.12,.490),rear=(1.00,.500),screen=(-1.085,1.165),dash=(-.61,1.085),half=.705,floor=.300,wheel=(.365,-.35,1.070),shelf=(1.52,2.02,1.165),front=HUB[0],back=HUB[1],tail=2.26,nose=-2.15)
FEW=dict(shell=dict(tol=.0030,etol=.0014),parts=dict(outside=(7600,.02),inside=(3900,.05),under=(560,.05)))      # near version: a little coarser than the smaller cars, or it would have more triangles than they
def nets(c):
    """the openings with a net behind their bars: (border, measures)"""
    mouth=lambda a,s,l:np.r_[c[a].p(np.linspace(0,c[a].len,80)),c[s].p(np.linspace(0,c[s].len,30)),c[l].p(np.linspace(c[l].len,0,80))][:,[0,2]]
    return [(mouth('grT','grS','grB'),dict(back=.055,cell=.0300,wall=.0046,grow=.006)),(mouth('mouthT','mouthS','mouthB'),dict(back=.045,cell=.0300,wall=.0046,grow=.006))]
def fitted(S,c,g,P):
    """glass borders, wipers, nets, trim, plates, roof rails, cabin and underside, by groups: {name: (pairs, single parts)}"""
    from car_fit import Pane,wiper,honey,lining,plate_us,fin,seals,door_card; import car_inside as I; D={p.name:p for p in P}; K={}; o=[]
    for n,b in BORDER.items(): q=Pane(S,D[n]); o+=[q.border(**b),q.dots(**b)]
    K['border']=(o,[]); K['inner glass']=([Pane(S,D[n]).inner() for n in ('screen','rear glass','glass front','glass rear','glass quarter')],[]); K['small border']=([Pane(S,D['glass quarter']).border(.018,.018,.018,r=.010)],[])
    class Turned:      # the rear glass runs downwards in its drawing: the same pane, seen the other way up
        def __init__(s,p): s.p=p; s.m0=p.m0
        def at(s,p,d,normal=False): return s.p.at(np.asarray(p,float)*[-1,1],d,normal)
    def lower(W,sg): X=np.asarray(W.half.exterior.segmentize(.004).coords)*[sg,1]; b=np.linspace(W.m0,X[:,1].max(),60); lo=np.array([X[np.abs(X[:,1]-v)<.008][:,0].min() for v in b]); return lambda x:np.interp(x+W.m0,b,lo)
    W=Pane(S,D['screen']); Q=Pane(S,D['rear glass']); down=Q.at([[Q.half.bounds[0]+.01,Q.m0]],0)[0,2]>Q.at([[Q.half.bounds[2]-.01,Q.m0]],0)[0,2]; w=Turned(Q) if down else Q
    K['wipers']=([],wiper(W,.640,.000,(.020,.048),(.560,.012),lower(W,1))+wiper(W,-.050,-.600,(.048,.022),(.020,.012),lower(W,1))+wiper(w,.055,-.310,(.030,.045),(.030,.010),lower(Q,-1 if down else 1))); K['nets']=([honey(S,l,**k) for l,k in nets(c)],[])
    zb=c['belt'].p(np.linspace(0,c['belt'].len,200)); belt=lambda y:np.interp(y,zb[:,1],zb[:,2]); K['trim']=(seals(S,c)+door_card(S,-.56,.20,belt)+door_card(S,.31,.95,belt)+[(PLASTIC,rbox([.775,.13,.372],[.15,1.72,.085],.25,12,48))]+lining(S,[D[n] for n in ('roof','side','door front','door rear','frame front','frame rear','frame quarter')],lambda X:.022+.045*ss((np.interp(X[:,1],zb[:,1],zb[:,2])-.012-X[:,2])/.10)*(np.abs(X[:,1]-.17)<1.12)),[])
    q=S.find([[0,2.30,.863]],(0,2)); m,n=S.at(q)[0],S.nrm(q)[0]; f=S.at(S.find([[x,-2.30,z] for x in (0,.07,.145) for z in np.linspace(.525,.67,9)],(0,2)))[:,1].min()
    K['plates']=(rail(S),plate_us(m+n*.0145,n)+plate_us(A([0,f-.012,.598]),[0,-1,.0])+[(DARK,rbox([0,f+.014,.598],[.26,.048,.11],.2)),fin(S,1.60),(GLOWRED,rbox([0,2.064,1.487],[.27,.020,.020],.3))]); K['cabin']=I.cabin(SUV); up=lambda o:[(t,(X+A([0,0,.045]),N,T)) for t,(X,N,T) in o]; K['under']=tuple(up(o) for o in I.under(SUV)); return K
def fittings(S,c,g,P): K=fitted(S,c,g,P); return sum([a for a,_ in K.values()],[]),sum([b for _,b in K.values()],[])
def rail(S,y0=-.20,y1=1.72,h=.032):
    """roof rail: a flat bar that stands on its two ends, which run down into the roof"""
    y=np.linspace(y0,y1,90); X=S.G.reshape(-1,3); X=X[X[:,2]>1.45]; ro=lambda x,y:(lambda P:S.at(S.find(P,(0,1))))(np.c_[x,y,X[cKDTree(X[:,:2]).query(np.c_[x,y])[1]][:,2]]); x=np.interp(y,[y0,.6,y1],[.545,.558,.540]); u=(y-y0)/(y1-y0); u=np.minimum(u,1-u)*(y1-y0); C=ro(x,y)+A([0,0,1.])*(h*(1-np.maximum(1-u/.17,0)**2.2)-.004)[:,None]; w=.0145*(.80+.20*ss(u/.2)); o=[(BAR,tube(C,w,16,flat=.62))]
    return o
def liner(O,n,y,z=.358):
    """the wheel house behind an arch"""
    c=O.c; P=c[n].p(np.linspace(0,c[n].len,90)); r=P-A([0,y,z]); r[:,0]=0; r=nm(r); r[P[:,2]<z]*=A([0,1,0]); r=nm(r); q=P+r*.010; q[:,2]=np.maximum(q[:,2],P[:,2].min()+.03); xs=np.linspace(0,1,8); W=np.stack([np.c_[(P[:,0]-.016)*(1-t)+.52*t,q[:,1:]] for t in xs],1); O.o.append((BLACK,grid_(W,inward=A([.7,y,z])))); cap=np.stack([W[:,-1],np.c_[np.full(90,.52),np.full(90,y),np.full(90,.32)]],1); O.o.append((BLACK,grid_(cap,inward=A([.7,y,z]))))
def behind(S,c,g):
    from car_parts import handle,mirror; O=Openings(S,c); O.pair('grT','grS','grB'); O.pair('mouthT','mouthS','mouthB'); O.lens('cornO','cornI',[-.02,.06,0])
    [O.bar('grT','grS','grB',t,.020,.010,.018) for t in (.20,.47,.74)]; O.bar('mouthT','mouthS','mouthB',.5,.014,.018,.014)
    liner(O,'openF',HUB[0]); liner(O,'openR',HUB[1]); h,one=handle(S,*HANDLES[0],lock=True); return O.o+h+handle(S,*HANDLES[1])+mirror(S,[.84,-.715,1.118],size=(.245,.140,.120),at=(1.005,-.640,1.225),wedge=True),one
if __name__=='__main__': build(sys.modules[__name__],*sys.argv[1:])
