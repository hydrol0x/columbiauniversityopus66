from up import *
c=json.load(open('up.json')); K=lambda x,y:(1140+x/4.5,815+y/4.5)
G=46.95
# round things on the ground first: drum rim, stone rim, foot
def circ(P,z,cx=None):
    X=np.array([oz(c,K(*p),z)[:2] for p in P]); A=np.c_[2*X,np.ones(len(X))]; s=np.linalg.lstsq(A,(X**2).sum(1),rcond=None)[0]; r=np.sqrt(s[2]+s[0]**2+s[1]**2); return s[:2].round(3),round(float(r),3),np.abs(np.hypot(*(X-s[:2]).T)-r).max().round(3)
drum=[(155,1190),(200,1145),(300,1095),(420,1060),(1250,1085),(1400,1130),(1520,1200),(1548,1262),(1500,1340)]
for z in (47.20,47.24,47.28,47.32): print('drum',z,circ(drum,z))
stf=[(470,1190),(560,1250),(700,1292),(850,1305),(1000,1300),(1130,1275),(1220,1230)]
for z in (47.24,47.28): print('stone foot',z,circ(stf,z))
stt=[(455,1030),(480,975),(560,935),(1100,945),(1190,985),(1225,1040),(1180,1080),(1000,1090),(820,1090),(600,1070)]
for z in (47.40,47.44,47.48): print('stone top',z,circ(stt,z))
fl=[(632,985),(660,1020),(740,1038),(850,1043),(960,1035),(1025,1010),(1040,985)]
for z in (47.44,47.48,47.52): print('flange',z,circ(fl,z))
E3=lambda az,al:(np.array([np.cos(al)*np.cos(az),np.cos(al)*np.sin(az),np.sin(al)]),)
def frame(az,al):
    A=np.array([np.cos(al)*np.cos(az),np.cos(al)*np.sin(az),np.sin(al)]); E=np.array([np.sin(az),-np.cos(az),0.]); D=np.cross(A,E); return A,E,(D if D[2]<0 else -D)
# corners: lower/upper ends of both plate edges (inner face), lower rim, gnomon rod and arm
rim=[(300,660),(480,775),(620,850),(760,888),(860,888),(930,850),(948,775),(935,705)]
cor=[(-1,-1,(168,468)),(-1,1,(445,95)),(1,-1,(905,618)),(1,1,(1165,180))]
def res(x):
    C=x[:3]; A,E,D=frame(x[3],x[4]); R,w,pm=x[5:8]; r=[]
    P=lambda ph,s: C+R*(np.cos(ph)*D+np.sin(ph)*E)+s*w/2*A
    for se,sa,p in cor: r.append(pj(c,P(se*pm,sa))[0]-K(*p))
    for ph,p in zip(x[8:],rim): r.append(pj(c,P(ph,-1))[0]-K(*p))
    r.append((pj(c,C)[0]-K(633,315))*.7); d=pj(c,C+.2*A)[0]-pj(c,C)[0]; n=np.array([392,255.])/np.hypot(392,255); r.append([d@n*1.5]); foot=C+R*D; d=pj(c,foot+0*A)[0]-K(870,665); r.append(d*.5)
    Q=C+R*D; r.append((Q-np.array([-33.35,153.21,47.56]))*np.array([40,40,8.])); r.append([(x[4]-np.radians(40.8))*20,(x[3]-np.radians(119))*15,(pm-np.pi/2)*3]); return np.concatenate(r)
best=None
for sgn in (1,-1):
  x0=[-33.35,153.21,48.05,np.radians(119),np.radians(40.8),.4,.4,1.57]+list(np.linspace(-1.2,1.3,8)*sgn)
  s=least_squares(res,x0,bounds=([-35,152,47,1,.4,.15,.1,1.]+[-3.2]*8,[-32,155,49,3,1.,.9,.9,2.2]+[3.2]*8),x_scale=[.1]*3+[.1]*2+[.1]*2+[.2]*9); 
  if best is None or s.cost<best.cost: best=s
x=best.x; print('cost',best.cost); print('C',x[:3].round(3),'az,al',np.degrees(x[3:5]).round(1),'R,w,phimax',x[5:7].round(3),np.degrees(x[7]).round(1),'phis',np.degrees(x[8:]).round(0)); print(best.fun.round(1)); A,E,D=frame(*x[3:5]); print('lowest band point',(x[:3]+x[5]*D-x[6]/2*A).round(3), 'A',A.round(3),'E',E.round(3),'D',D.round(3))
