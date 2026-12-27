"""The hatchback: its finished shape (car_hatch_shape.npz; our own drawing, metres), what is pressed into the skin, and which panels lie between the curves.
python3 car_shell_hatch.py out.pkl builds it; python3 car_check.py out.pkl hatch builds and checks it"""
from car_body import *; from shapely.geometry import LineString
HUB=(-1.31,1.34); HANDLES=((.085,.803),(1.030,.832)); TRACK=(.7700,.7650); RIMS='nine'; SHAPE=shape_of('car_hatch_shape.npz')
def forms(S):
    """what is pressed into the skin; own lines, given as a few points each"""
    step=lambda x,a,b:ss((x-a)/(b-a)); flank=lambda yz:S.ev(S.find(S_side(S,np.asarray(yz,float)),YZ)); mir=lambda P:np.r_[P[::-1][:-1]*[-1,1,1],P]; smooth=lambda P,n=200:(lambda t,u:CubicSpline(t,P)(u))(np.linspace(0,1,len(P)),np.linspace(0,1,n)); near=lambda P:S.ev(S.find(np.asarray(P,float)))
    def flare(Y):
        y,z=Y[:,1],Y[:,2]; side=step(np.abs(Y[:,0]),.55,.70); o=np.zeros(len(Y))
        for k in HUB: r=np.maximum(np.hypot(y-k,z-.367)-.372,0); o+=.009*np.exp(-(r/.075)**2)*step(z,.22,.40)*(1-step(z,.70,.86))*side
        return o
    F=[flare]; across=lambda pts,k=12:(lambda e:Line(S,np.r_[[[0,*e[0,1:]]],e]))((lambda e:e[e[:,0]>=0])(Cv(mir(smooth(A(pts,float))),k).f))
    # shoulder: out of the head lamp, rising to the tail lamp
    y=np.linspace(-1.52,1.62,160); z=np.polyval(np.polyfit([-1.52,-1.2,-.8,0,.8,1.3,1.62],[.806,.829,.848,.875,.905,.927,.940],3),y); HP=[(-1.50,0),(-1.25,.0055),(-.70,.0090),(1.05,.0100),(1.40,.0060),(1.58,0)]; X=flank(np.stack([y,z],1)); z=z-PchipInterpolator(*np.transpose([(-1.6,0),*HP,(1.7,0)]))(y)*S.nrm0(S.find(X))[:,2]; l=Line(S,flank(np.stack([y,z],1))); F.append(Crease(l,course(l,HP),.100,.19,.006))
    # low on the doors, climbing towards the rear wheel
    y=np.linspace(-.76,.90,120); z=PchipInterpolator([-.76,-.40,.10,.50,.90],[.372,.360,.372,.405,.475])(y); l=Line(S,Cv(flank(np.stack([y,z],1)),7).f); F.append(Crease(l,course(l,[(-.74,0),(-.35,.0100),(.30,.0130),(.62,.0085),(.88,0)]),.19,.085,.006))
    # spoiler: the roof runs out in an edge over the glass
    p=Cv(mir(near([[0,1.717,1.346],[.20,1.709,1.346],[.38,1.677,1.342],[.50,1.640,1.325],[.56,1.612,1.300]])),6).f; p=p[p[:,0]>=0]; l=Line(S,np.r_[[[0,*p[0,1:]]],p]); F.append(Crease(l,course(l,[(0,.022),(.35,.021),(.48,.014),(.545,0)],0),.11,.045,.006))
    # tailgate: one edge from lamp to lamp, above the plate
    l=across([[0,2.02,.888],[.10,2.02,.888],[.20,2.012,.886],[.30,2.00,.882],[.38,1.985,.876]],8); F.append(Crease(l,course(l,[(0,.010),(.18,.0095),(.30,.004),(.36,0)],0),.09,.150,.006))
    # rear bumper: a ledge under the tailgate, out of the wheel arch
    e=smooth(A([[0,2.130,.590],[.28,2.118,.591],[.50,2.075,.595],[.64,2.00,.601],[.745,1.89,.607],[.81,1.78,.609],[.85,1.66,.605],[.87,1.56,.598]])); l=Line(S,Cv(np.r_[e[::-1][:-1]*[-1,1,1],e],12).f[400:]); l=Line(S,np.r_[[[0,l.f(0.)[1],l.f(0.)[2]]],l.f(np.linspace(.02,l.len,150))]); F.append(Crease(l,course(l,[(1.58,.0085),(1.75,.0135),(1.95,.0185),(2.12,.0190)]),course(l,[(1.58,.045),(1.75,.050),(1.95,.062),(2.08,.062),(2.125,.050)]),.24,.004))
    # front bumper: the edge of the chin
    l=across([[0,-2.190,.238],[.20,-2.183,.2385],[.38,-2.155,.240],[.52,-2.090,.245],[.63,-1.995,.253],[.71,-1.89,.262],[.77,-1.79,.272]]); F.append(Crease(l,course(l,[(-2.19,.0085),(-2.08,.0085),(-1.9,.0060),(-1.80,.0040)]),course(l,[(-2.19,.024),(-2.12,.030),(-2.05,.055),(-1.80,.070)]),.060,.003,p=2.4)); F[-1].wide=[-.012,-.022,-.034,.0115]
    # nose: a crease from lamp to lamp; it runs into the lamps above their lower corner
    p=A([[0,-2.05,.622],[.13,-2.04,.623],[.26,-2.01,.632],[.36,-1.97,.653],[.43,-1.93,.683],[.49,-1.89,.708],[.54,-1.85,.724]]); X=smooth(p); X=S.ev(S.find(X,(0,2))); e=Cv(mir(X),8).f; e=e[e[:,0]>=0]; l=Line(S,np.r_[[[0,*e[0,1:]]],e]); F.append(Crease(l,course(l,[(0,.0170),(.24,.0165),(.36,.0135),(.42,.0100),(.47,.0045),(.53,0)],0),.080,course(l,[(0,.044),(.3,.046),(.45,.040)],0),.0028))
    # mouth: a firm frame along its sides
    p=near([[.330,-2.13,.588],[.367,-2.14,.541],[.417,-2.14,.472],[.460,-2.13,.395],[.492,-2.12,.318],[.510,-2.11,.272]]); l=Line(S,p,k=5); F.append(Crease(l,course(l,[(.274,0),(.31,.0050),(.37,.0085),(.49,.0085),(.545,.0050),(.585,0)],2),.060,.021,.0035))
    # corner: an edge from the slanted opening to the wheel arch, a plane above it and one below
    p=near([[.738,-1.918,.517],[.762,-1.87,.530],[.803,-1.78,.547],[.845,-1.67,.560],[.872,-1.60,.566]]); l=Line(S,p,k=5); F.append(Crease(l,course(l,[(-1.918,.0035),(-1.885,.0070),(-1.80,.0115),(-1.68,.0080),(-1.60,.0050)]),.080,.075,.0045))
    # rear corner below the ledge: the rear face and the flank meet in an edge
    p=near([[.732,1.957,.580],[.735,1.955,.555],[.738,1.952,.50],[.738,1.948,.43],[.737,1.946,.38],[.735,1.943,.33],[.734,1.94,.295]]); l=Line(S,p,up=(-.7,.7,0),k=4); F.append(Crease(l,course(l,[(.295,.0080),(.38,.0095),(.45,.0095),(.51,.0055),(.575,0)],2),.120,.120,.006))
    # number plate: a flat pocket in the tailgate
    p=rounded([[-.215,.690],[.215,.690],[.232,.832],[-.232,.832]],.018); p=np.asarray(LineString(np.r_[p,p[:1]]).segmentize(.003).coords)[:-1]; p=p[p[:,0]>=0]; p=p[np.argsort(np.arctan2(p[:,1]-.761,p[:,0]))]; p=np.r_[[[0,p[0,1]]],p[1:-1] if p[0,0]<1e-6 else p,[[0,p[-1,1]]]]; X=S.ev(S.find(np.c_[p[:,0],np.full(len(p),2.06),p[:,1]],(0,2))); F.append(Pocket(Line(S,X,close=S.ev(S.find([[0,2.06,.761]],(0,2)))[0],knot=.004),.008,.012,.30))
    # hollows behind the door handles
    for y0,z0 in HANDLES: a=np.linspace(0,2*np.pi,90); p=np.stack([y0+.074*np.sign(np.cos(a))*np.abs(np.cos(a))**.8,z0-.002+.034*np.sin(a)],1); F.append(Pocket(Line(S,flank(p),close=flank([[y0,z0]])[0]),.017,.030,.10,cup=True))
    y=np.linspace(-.88,.96,90); l=Line(S,Cv(flank(np.stack([y,.250+.010*(y-.9)/2],1)),5).f); F.append(Crease(l,course(l,[(-.88,.0035),(-.5,.0055),(.6,.0055),(.92,.0035)]),.030,.05,.004))
    return press(S,F)
def panels(S,c,g,only=None):
    s=lambda n,a=None,b=None:Seg(c[n],a,b); r=rev; P=[]; G=type('G',(),g); big={('archF','lowF'):.012,('archF','sill'):.012,('archR','sill'):.012,('archR','val'):.012,('mouthT','mouthS'):.030,('mouthS','mouthB'):.030,('door','belt'):.0045,('bonF','lampI'):.006,('lampI','lampB'):.012}
    def pan(n,tag,segs,**k): (only is None or n in only) and P.append(Panel(S,n,tag,segs,rho={**big,**k.pop('tight',{})},**k))
    both=lambda *n:(lambda X:np.r_[X,X*[-1,1,1]])(np.concatenate([c[k].p(np.linspace(0,c[k].len,150)) for k in n]))
    pan('bonnet',BODY,[s('bonF'),s('lampT',0,G.t1),s('bonS',0,G.tk),r(c['cowF']),r(c['m_bon'])]); pan('cowl panel',DARK,[s('cowF'),s('bonS',G.tk),r(c['cowl']),r(c['m_cow'])],sink=.004); pan('lamp',LAMP,[s('lampT'),r(c['lampB']),r(c['lampI'])],h=.009,flange=.005)
    pan('wing',BODY,[s('bonS'),s('wsS',0,G.tw),s('foot'),s('door',0,G.td5),s('sillJ'),r(c['archF'],G.ta6,G.ta1),r(c['bumF']),s('lampB',G.tl2),r(c['lampT'],None,G.t1)])
    pan('bumper front',BODY,[s('bonF'),s('lampI'),s('lampB',0,G.tl2),s('bumF'),r(c['archF'],G.ta1,0),r(c['lowF']),r(c['m_lip']),s('mouthB'),r(c['mouthS']),r(c['mouthT']),r(c['m_beam'])],holes=[[s('cornO'),r(c['cornI'])]])
    pan('door front',BODY,[s('door',0,G.td7),r(c['pilB'],None,G.tpb),r(c['belt'],G.tbb,0)]); pan('door rear',BODY,[s('door',G.td7,G.td8),r(c['belt'],G.tb8,G.tbb),s('pilB',G.tpb)])
    pan('side',BODY,[r(c['foot']),s('wsS',G.tw),s('roofS'),s('boot',0,G.tg1),r(c['tailT'],G.tt1,0),s('tailB',0,G.t14),r(c['bump']),r(c['archR'],G.ta3,0),r(c['sill']),r(c['archF'],None,G.ta6),r(c['sillJ']),s('door',G.td5,G.td8),r(c['dlo'])],holes=[c['flap']],tight={('bump','archR'):.012}); pan('flap',BODY,[c['flap']],h=.012)
    pan('roof',BODY,[s('head'),s('roofS'),r(c['hedR']),r(c['m_roof'])],h=.014); pan('screen',GLASS,[s('cowl'),s('wsS'),r(c['head']),r(c['m_scr'])],h=.016,sink=.0055,glass=Glass(both('cowl','wsS','head'),'mid',bow=.018))
    pan('spoiler',BODY,[s('hedR'),s('boot',0,G.tgS),r(c['glT']),r(c['m_sp'])]); bt=c['boot'].p(np.linspace(G.tgS,G.tgB,120)); pan('rear glass',GLASS,[s('glT'),s('boot',G.tgS,G.tgB),r(c['glB']),r(c['m_rg'])],h=.016,sink=.006,glass=Glass(np.r_[both('glT','glB'),bt,bt*[-1,1,1]],'mid',bow=.016))
    pan('tailgate',BODY,[s('glB'),s('boot',G.tgB,G.tg1),s('tailT',G.tt1),s('tailI'),r(c['tailB'],None,G.tt2),s('boot',G.tg2),r(c['lidB']),r(c['m_lo'])])
    pan('tail outer',RED,[r(c['tailT'],G.tt1,0),s('tailB',0,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009,flange=.005); pan('tail inner',LAMP,[s('tailT',G.tt1),s('tailI'),r(c['tailB'],None,G.tt2),r(c['boot'],G.tg2,G.tg1)],h=.009,flange=.005)
    pan('bumper rear',BODY,[s('lidB'),r(c['boot'],None,G.tg2),r(c['tailB'],G.tt2,G.t14),r(c['bump']),s('archR',G.ta3),r(c['val']),r(c['m_bump'])],holes=[c['refl']],tight={('bump','archR'):.0022}); pan('reflector',RED,[c['refl']],h=.009,flange=.005)
    pan('valance',DARK,[s('val',0,G.tv),s('valE'),r(c['valB']),r(c['m_val'])],sink=.012,flange=.006); k1,k2=[Curve(S,n+'+',c[n].p(np.linspace(0,c[n].len,120)),.002,flange=.010) for n in ('cornO','cornI')]; pan('corner lamp',LAMP,[Seg(k1),r(k2)],sink=.014,h=.009,flange=.005)
    windows(S,c,g,pan,[[-.575,1.20],[-.560,1.06],[-.548,.90]]); return P
def lamps(S,c,P):
    """what lies behind the lamp covers"""
    from car_lamp import Room; from shapely.geometry import Polygon,box; from shapely.affinity import scale; D={p.name:p for p in P}; o=[]; near=lambda X,n:cKDTree(c[n].p(np.linspace(0,c[n].len,300))).query(X)[0]; soft=lambda g,r=.004:(lambda q:max(getattr(q,'geoms',[q]),key=lambda t:t.area))(g.buffer(-r).buffer(r))
    if 'lamp' in D:      # blade: a bright line along the upper edge and down the inner end, two small projectors under it, the turn light in the thin end
        R=Room(S,D['lamp']); G=S.G.reshape(-1,3); G=G[(G[:,1]<-1.3)&(G[:,0]>.05)]; a=np.degrees(np.arctan2(G[:,0],-(G[:,1]+1.2))); at=lambda u,z:G[np.hypot((a-u)*.013,G[:,2]-z).argmin()][[0,2]]; h1,m1=R.projector(*at(30.6,.6985),r=.0150,rim=.0032,depth=.030,back=.026); h2,m2=R.projector(*at(37.4,.7165),r=.0138,rim=.0030,depth=.030,back=.026)
        X=R.at(np.asarray(R.poly.buffer(-.0135).exterior.segmentize(.002).coords),0.); u=np.degrees(np.arctan2(X[:,0],-(X[:,1]+1.2))); q=np.asarray(R.poly.buffer(-.0135).exterior.segmentize(.002).coords)[(u>42.5)&(u<60)]; t=soft(Polygon(q).buffer(0),.003); W_=((0,.0040),(.0010,.0100),(.0020,.0112),(.0055,.0122),(.0066,.0150),(.0118,.0295),(.0132,.0300))
        o+=m1+m2+R.reflector(t,depth=.030,deep=.016,shrink=.86,flute=.008,bulb=None)+[R.housing([h1,h2,t],W_),R.guide(.0068,.0125,lambda X:(near(X,'lampT')<near(X,'lampB'))|(near(X,'lampI')<.012),r=.0030)]
    if 'tail outer' in D:
        R=Room(S,D['tail outer']); t=soft(R.poly.buffer(-.027),.008); o+=R.reflector(t,depth=.034,deep=.026)+[R.housing([t],((0,.0040),(.0015,.0110),(.0030,.0125),(.0090,.0135),(.0105,.0165),(.0220,.0330),(.0250,.0340))),R.guide(.0140,.0150,lambda X:near(X,'boot')>.018,tag=GLOWRED,r=.0050)]
    if 'tail inner' in D:      # outer part red, inner end the white reversing light
        R=Room(S,D['tail inner']); g=soft(R.poly.buffer(-.024),.006); b=np.asarray(g.exterior.coords); x=np.abs(R.at(b,0.)[:,0]); k=np.polyfit(b[:,1],x,1) if np.ptp(b[:,1])>np.ptp(b[:,0]) else np.polyfit(b[:,0],x,1); ax=1 if np.ptp(b[:,1])>np.ptp(b[:,0]) else 0; v=(.455-k[1])/k[0]; cut=lambda s_:g.intersection(box(-9,-9,9,v-s_) if ax and s_>0 else box(-9,v-s_,9,9) if ax else box(-9,-9,v-s_,9) if s_>0 else box(v-s_,-9,9,9)); two=[soft(cut(.005),.003),soft(cut(-.005),.003)]; mid_=lambda q:np.abs(R.at(np.asarray(q.exterior.coords),0.)[:,0]).mean(); two.sort(key=mid_)
        o+=R.reflector(two[1],depth=.034,deep=.020,tag=GLOWRED)+R.reflector(two[0],depth=.034,deep=.024,bulb=GUIDE)+[R.housing(two,((0,.0040),(.0015,.0110),(.0030,.0125),(.0080,.0135),(.0095,.0165),(.0190,.0330),(.0220,.0340))),R.guide(.0125,.0150,lambda X:near(X,'boot')>.016,tag=GLOWRED,r=.0045)]
    if 'reflector' in D: R=Room(S,D['reflector']); o.append(R.sheet(R.poly,lambda p:.0045+.0008*np.abs(np.sin(np.pi*p[:,0]/.004))+.0008*np.abs(np.sin(np.pi*p[:,1]/.004)),GLOWRED,h=.0012,step=.002))
    if 'corner lamp' in D: R=Room(S,D['corner lamp']); o+=[R.housing([],((0,.0180),(.0015,.0230),(.0040,.0250),(.0120,.0340),(.0200,.0360))),R.guide(.0125,.0215,lambda X:(near(X,'cornI')<near(X,'cornO'))&(X[:,2]>.325),r=.0038)]
    return o
BORDER={'screen':dict(low=.075,top=.040,side=.030,patch=(.100,.130)),'rear glass':dict(low=.045,top=.050,side=.045)}      # black border of the glass
HATCH=dict(seat=(.355,.09,.335),rear=(.93,.35),screen=(-1.045,.965),dash=(-.60,.905),half=.685,floor=.235,wheel=(.355,-.34,.905),shelf=(1.36,1.78,1.010),front=HUB[0],back=HUB[1],tail=2.09,nose=-1.99)
def nets(c):
    """the opening with a net: (border, measures)"""
    mouth=lambda a,s,l:np.r_[c[a].p(np.linspace(0,c[a].len,80)),c[s].p(np.linspace(0,c[s].len,30)),c[l].p(np.linspace(c[l].len,0,80))][:,[0,2]]
    return [(mouth('mouthT','mouthS','mouthB'),dict(back=.040,cell=.0330,wall=.0048,grow=.006))]
def fitted(S,c,g,P):
    """glass borders, wipers, net, trim, plates, cabin and underside, by groups: {name: (pairs, single parts)}"""
    from car_fit import Pane,wiper,honey,lining,plate_us,fin,seals,door_card; import car_inside as I; D={p.name:p for p in P}; K={}; o=[]
    for n,b in BORDER.items(): q=Pane(S,D[n]); o+=[q.border(**b),q.dots(**b)]
    K['border']=(o,[]); K['inner glass']=([Pane(S,D[n]).inner() for n in ('screen','rear glass','glass front','glass rear','glass small')],[]); K['small border']=([Pane(S,D['glass small']).border(.016,.016,.016,r=.008)],[])
    class Turned:      # the rear glass runs downwards in its drawing: the same pane, seen the other way up
        def __init__(s,p): s.p=p; s.m0=p.m0
        def at(s,p,d,normal=False): return s.p.at(np.asarray(p,float)*[-1,1],d,normal)
    def lower(W,sg): X=np.asarray(W.half.exterior.segmentize(.004).coords)*[sg,1]; b=np.linspace(W.m0,X[:,1].max(),60); lo=np.array([X[np.abs(X[:,1]-v)<.008][:,0].min() for v in b]); return lambda x:np.interp(x+W.m0,b,lo)
    W=Pane(S,D['screen']); Q=Pane(S,D['rear glass']); down=Q.at([[Q.half.bounds[0]+.01,Q.m0]],0)[0,2]>Q.at([[Q.half.bounds[2]-.01,Q.m0]],0)[0,2]; w=Turned(Q) if down else Q
    K['wipers']=([],wiper(W,.610,.000,(.020,.048),(.535,.012),lower(W,1))+wiper(W,-.050,-.570,(.048,.022),(.020,.012),lower(W,1))+wiper(w,.055,-.300,(.030,.045),(.030,.010),lower(Q,-1 if down else 1))); K['nets']=([honey(S,l,**k) for l,k in nets(c)],[])
    zb=c['belt'].p(np.linspace(0,c['belt'].len,200)); belt=lambda y:np.interp(y,zb[:,1],zb[:,2]); K['trim']=(seals(S,c)+door_card(S,-.56,.20,belt)+door_card(S,.30,.92,belt)+[(PLASTIC,rbox([.755,.13,.318],[.15,1.72,.085],.25,12,48))]+lining(S,[D[n] for n in ('roof','side','door front','door rear','frame front','frame rear','pane rear')],lambda X:.022+.045*ss((np.interp(X[:,1],zb[:,1],zb[:,2])-.012-X[:,2])/.10)*(np.abs(X[:,1]-.17)<1.12)),[])
    q=S.find([[0,2.06,.761]],(0,2)); m,n=S.at(q)[0],S.nrm(q)[0]; f=S.at(S.find([[x,-2.17,z] for x in (0,.07,.145) for z in np.linspace(.36,.51,9)],(0,2)))[:,1].min()
    K['plates']=([],plate_us(m+n*.0145,n)+plate_us(A([0,f-.012,.435]),[0,-1,.0])+[(DARK,rbox([0,f+.014,.435],[.26,.048,.11],.2)),fin(S,1.31),(GLOWRED,rbox([0,1.742,1.262],[.27,.020,.020],.3))]); K['cabin']=I.cabin(HATCH); K['under']=I.under(HATCH); return K
def fittings(S,c,g,P): K=fitted(S,c,g,P); return sum([a for a,_ in K.values()],[]),sum([b for _,b in K.values()],[])
def behind(S,c,g):
    from car_parts import handle,mirror; O=Openings(S,c); O.pair('mouthT','mouthS','mouthB'); O.lens('cornO','cornI',[-.02,.06,0])
    O.arch('archF',HUB[0]); O.arch('archR',HUB[1]); h,one=handle(S,*HANDLES[0],lock=True); return O.o+h+handle(S,*HANDLES[1])+mirror(S,[.80,-.725,.957]),one
if __name__=='__main__': build(sys.modules[__name__],*sys.argv[1:])
