"""What is seen through the glass and under the car: seats, dashboard, steering wheel, trim, floor, exhaust. Plain shapes from few numbers, for all cars.
cabin(d) and under(d) take a dict of measures (metres; x left, y back, z up) and give (pairs left and right, single parts)"""
import numpy as np; from car_mesh import *; from car_shell import *
SEDAN=dict(seat=(.365,.10,.345),rear=(1.02,.36),screen=(-1.10,1.005),dash=(-.63,.93),half=.70,floor=.235,wheel=(.365,-.36,.925),shelf=(1.42,1.86,1.045),front=-1.3885,back=1.4185,tail=2.30,nose=-2.15)
def shell(C,D,w,t,bol=0.,e=.42,m=44,X=(1,0,0)):
    """cushion along the points C: D direction of its face, w breadth, t thickness, bol: how far the sides stand up"""
    a=np.linspace(0,2*np.pi,m,endpoint=False); x,d=sq(np.cos(a),e),sq(np.sin(a),e); w,t,bol=[np.broadcast_to(np.asarray(v,float),(len(C),))[:,None] for v in (w,t,bol)]; h=.5*t*d+bol*np.abs(x)**3*(d>0)*np.abs(d); return closed(np.asarray(C)[:,None]+(.5*w*x)[...,None]*np.asarray(X,float)+h[...,None]*np.asarray(D)[:,None],np.mean(C,0))
def ends(n,k=9): t=np.linspace(-1,1,n); return np.sin(.5*np.pi*t),np.maximum(1-np.abs(np.sin(.5*np.pi*t))**k,.0)**.5
def seat(x,y,z,tilt=.40,w=.50):
    """front seat: cushion with side rolls, back, head rest on two posts"""
    t,r=ends(24); s=.5*(t+1); C=np.stack([np.full(24,x),y-.27+.53*s,z+.075-.055*s+.02*s*s],1); D=np.repeat(nm(A([[0,-.10,1.]])),24,0); o=[(FABRIC,shell(C,D,w*(.90+.10*np.sin(np.pi*s))*(.80+.20*r),.165*(.25+.75*r),.045))]
    t,r=ends(30); s=.5*(t+1); u=A([0,np.sin(tilt),np.cos(tilt)]); f=A([0,-np.cos(tilt),np.sin(tilt)]); C=A([x,y+.235,z+.06])+.62*s[:,None]*u+f*(.030*np.sin(np.pi*np.clip(s*1.5,0,1))[:,None]); W_=np.interp(s,[0,.25,.65,.85,1],[.46,.51,.52,.46,.36])*w/.50; o.append((FABRIC,shell(C,np.repeat(f[None],30,0),W_*(.86+.14*r),np.interp(s,[0,.5,1],[.17,.13,.085])*(.3+.7*r),np.interp(s,[0,.3,.7,1],[.03,.055,.045,0]))))
    b=A([x,y+.235,z+.06])+.62*u; p=[(STEEL,tube(np.stack([b-u*.03+A([k,0,0]),b+u*.09+A([k,0,0])]),.0055,8)) for k in (-.055,.055)]; t,r=ends(16,5); C=b+u*(.13+.085*t)[:,None]+f*.012; o+=p+[(FABRIC,shell(C,np.repeat(f[None],16,0),.255*(.70+.30*r),.095*(.25+.75*r),.0,.55))]
    o.append((PLASTIC,rbox([x,y,z-.045],[w*.80,.46,.075],.3))); return o
def cabin(d=SEDAN,wheel=True):
    x,y,z=d['seat']; H=d['half']; P=[];O=[]; P+=seat(x,y,z)
    # rear bench: one piece over the whole breadth, two head rests on each side of the middle
    yr,zr=d['rear']; t,r=ends(20); s=.5*(t+1); C=np.stack([0*s,yr-.30+.52*s,zr+.09-.05*s],1); O.append((FABRIC,shell(C,np.repeat(nm(A([[0,-.12,1.]])),20,0),2*H*.93*(.93+.07*r),.17*(.25+.75*r),.02,.30,72))); tl=.46; u=A([0,np.sin(tl),np.cos(tl)]); f=A([0,-np.cos(tl),np.sin(tl)]); C=A([0,yr+.20,zr+.06])+.60*s[:,None]*u; O.append((FABRIC,shell(C,np.repeat(f[None],20,0),2*H*.90*(.90+.10*r)*np.interp(s,[0,.6,1],[1,1,.90]),np.interp(s,[0,1],[.18,.11])*(.3+.7*r),.015,.30,72)))
    b=C[-1]; t,r=ends(14,5); P.append((FABRIC,shell(b+A([.36,0,0])+u*(.055+.075*t)[:,None],np.repeat(f[None],14,0),.26*(.7+.3*r),.10*(.25+.75*r),0,.55)))
    # dashboard: profile from the foot of the screen over the hood down to the knees, breadth to the doors
    (ys,zs),(yd,zd)=d['screen'],d['dash']; q=A([[ys,zs-.02],[ys+.10,zs+.002],[yd-.16,zd+.045],[yd-.05,zd+.035],[yd,zd-.005],[yd+.012,zd-.05],[yd-.015,zd-.12],[yd-.035,zd-.20],[yd-.09,zd-.30],[yd-.20,zd-.40]]); from scipy.interpolate import CubicSpline; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; g=CubicSpline(l,q)(np.linspace(0,l[-1],50)); xs=np.linspace(-H,H,61); G=np.stack([np.stack([np.full(61,0)+xs,np.full(61,a)+.10*(np.abs(xs)/H)**3*0-.03*np.exp(-((xs-x)/.17)**2)*0,b+.040*np.exp(-((xs-x)/.165)**4)*np.exp(-((a-yd+.09)/.10)**2)],1) for a,b in g]); N=gnorm(G); N*=np.sign((N[...,2]).mean()); from car_mesh import tri; O.append((PLASTIC,wind(G,N,tri(50,61))))
    sc=lambda c,w,h,t_,tag:(tag,moved(rbox([0,0,0],[w,t_,h],.12,10,28),[[1,0,0],[0,np.cos(.22),-np.sin(.22)],[0,np.sin(.22),np.cos(.22)]],c)); O+=[sc([0,yd-.045,zd+.055],.235,.135,.018,PLASTIC),sc([0,yd-.0365,zd+.057],.215,.115,.006,BLACK),sc([x,yd-.075,zd+.012],.270,.095,.02,BLACK)]; O+=[(BAR,tube(np.stack([np.linspace(-H*.95,H*.95,30),np.full(30,yd+.013),np.full(30,zd-.062)],1),.006,10))]
    for k in (-H+.09,-.155,.155,H-.09): O.append((BLACK,rbox([k,yd+.006,zd-.028],[.10,.03,.050],.25,10,24)))
    # steering wheel, column, middle console with lever, mirror, shelf, floor
    if wheel:
        wx,wy,wz=d['wheel']; n=nm(A([0,np.cos(.42),np.sin(.42)])); e1=A([1.,0,0]); e2=np.cross(n,e1); a=np.linspace(0,2*np.pi,64,endpoint=False); c=A([wx,wy,wz]); R_=.185; O.append((BLACK,loop(c+R_*(np.cos(a)[:,None]*e1+np.sin(a)[:,None]*e2),.0155,14,n))); O.append((PLASTIC,moved(rbox([0,0,0],[.165,.115,.045],.5),np.stack([e1,e2,n],1),c-n*.018)))
        for b in (0,np.pi,-np.pi/2 if e2[2]>0 else np.pi/2): v=np.cos(b)*e1+np.sin(b)*e2; O.append((PLASTIC,tube(np.stack([c-n*.022+v*r for r in (.05,.10,.15,R_-.004)]),A([.022,.018,.014,.012]),12,up=n,flat=.45)))
        O.append((PLASTIC,tube(np.stack([c-n*.03,c-n*.10,c-n*.30]),A([.045,.055,.050]),16)))
        for sg in (-1,1): O.append((PLASTIC,tube(np.stack([c-n*.075+sg*e1*k+e2*.0 for k in (.04,.10,.15)]),A([.009,.008,.0095]),10)))
    O+=[(PLASTIC,rbox([0,-.10,d['floor']+.165],[.215,1.02,.30],.16,14,36)),(FABRIC,rbox([0,.24,d['floor']+.345],[.185,.32,.085],.3)),(BLACK,rbox([0,-.33,d['floor']+.335],[.13,.17,.03],.3)),(STEEL,tube(A([[0,-.31,d['floor']+.33],[0,-.305,d['floor']+.42]]),.008,10)),(BLACK,rbox([0,-.302,d['floor']+.435],[.045,.055,.065],.7))]
    y0,y1,zz=d['shelf']; O.append((FABRIC,rbox([0,.5*(y0+y1),zz-.03],[2*H*.92,y1-y0+.10,.05],.12,8,40)))
    F=d['floor']; ys_=np.linspace(-1.05,1.62,40); xs=np.linspace(-H-.13,H+.13,41); Gx,Gy=np.meshgrid(xs,ys_,indexing='ij'); Gz=F+.12*np.exp(-(Gx/.11)**4)+.22*np.clip((-.72-Gy)/.33,0,1)**1.5*1.6+.10*np.clip((Gy-.72)/.10,0,1); G=np.stack([Gx,Gy,Gz],-1); N=gnorm(G); N*=np.sign(N[...,2].mean()); O.append((PLASTIC,wind(G,N,tri(41,40)))); return P,O
def under(d=SEDAN):
    """dark floor with tunnel, tray under the engine, exhaust pipe with silencer, axle parts"""
    P=[];O=[]; F,B=d['front'],d['back']; H=d['half']
    wd=lambda y:np.where(np.minimum(np.abs(y-F),np.abs(y-B))<.40,.50,H+.05-.30*np.clip((-1.78-y)/.40,0,1)**1.2-.12*np.clip((y-1.80)/.40,0,1)); ys=np.unique(np.r_[np.linspace(d['nose'],d['tail']-.12,56),*[[k-.401,k-.399,k+.399,k+.401] for k in (F,B)]]); t=np.linspace(-1,1,31); G=np.stack([np.stack([t*wd(y),np.full(31,y),.195+.10*np.exp(-(t*wd(y)/.12)**4)*(y>-.9)*(y<B-.2)+.17*np.clip((y-1.62)/.35,0,1)+.06*np.clip((-1.8-y)/.35,0,1)],1) for y in ys]); N=gnorm(G); N*=-np.sign(N[...,2].mean()); O.append((BLACK,wind(G,N,tri(len(ys),31))))
    pipe=A([[.02,-.95,.225],[.02,0,.225],[.03,.75,.222],[.12,1.02,.225],[.30,1.30,.235],[.36,1.72,.355]]); from scipy.interpolate import CubicSpline; pt=CubicSpline(np.arange(6),pipe)(np.linspace(0,5,60)); O+=[(STEEL,tube(pt,.026,12)),(STEEL,moved(rbox([0,0,0],[.50,.24,.115],.5),None,[.28,1.90,.368]))]; tip=np.stack([[.46,k,.338] for k in np.linspace(2.0,d['tail']-.075,8)]); X,N_,T=turned([[0,.0270],[.10,.0270],[.10,.0248],[.0,.0248]],36); O+=[(STEEL,tube(tip,.024,14)),(CHROME,moved((X,N_,T),[[0,1,0],[1,0,0],[0,0,1]],[.46,d['tail']-.145,.338]))]
    for y,s in ((F,1),(B,-1)): P+=[(DARK,tube(A([[.30,y+s*.18,.235],[.50,y+s*.06,.215],[.66,y,.215]]),A([.030,.024,.026]),10,flat=.6)),(DARK,tube(A([[.62,y+.02,.24],[.56,y+.02,.42],[.53,y+.02,.62]]),A([.030,.034,.050]),12)),(DARK,tube(A([[.12,y,.325],[.70,y,.325]]),.016,10))]
    O.append((DARK,tube(A([[-.52,B+.12,.25],[-.3,B+.17,.25],[.3,B+.17,.25],[.52,B+.12,.25]]),.035,12))); return P,O
if __name__=='__main__': a,b=cabin(); c,d=under(); print('cabin',2*count(a)+count(b),'under',2*count(c)+count(d))
