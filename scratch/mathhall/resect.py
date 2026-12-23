import numpy as np
from scipy.optimize import least_squares
# observations on the East front: (vertical name, level name, px x or None, px y or None). s = metres from the N corner going south. plane offset d (out of the main pavilion face; negative = recessed)
O=[]
def P(v,l,x,y,pl='pav'): O.append((v,l,x,y,pl))
g1=lambda X,Y:(3000+X/1.6,2350+Y/1.6); g2=lambda X,Y:(3000+X/1.6,1750+Y/1.6); g3=lambda X,Y:(3000+X/1.6,900+Y/1.6); g4=lambda X,Y:(1880+X/1.6,2350+Y/1.6); g5=lambda X,Y:(1880+X/1.6,1750+Y/1.6); g6=lambda X,Y:(1880+X/1.6,1150+Y/1.6); g7=lambda X,Y:(850+X/1.6,2350+Y/1.6)
A=[ # pavilion
('NE','q1',g1(1500,100)[0],None),('NE','base',g1(1510,650)[0],None),('NE','q9',g2(1497,50)[0],None),
('w9b','f1b',*g1(910,677)),('w9b','f1t',*g1(910,180)),('w9a','f1b',*g1(1148,677)),('w9a','f1t',*g1(1148,174)),
('w8b','f1b',*g1(340,678)),('w8b','f1t',*g1(340,201)),('w8a','f1b',*g1(562,677)),('w8a','f1t',*g1(562,193)),
('w9b','f2b',*g2(912,826)),('w9b','f2t',*g2(912,371)),('w9a','f2b',*g2(1135,812)),('w9a','f2t',*g2(1135,350)),
('w8b','f2b',*g2(345,858)),('w8b','f2t',*g2(345,420)),('w8a','f2b',*g2(549,846)),('w8a','f2t',*g2(549,403)),
('w9b','f3b',*g2(915,77)),('w9b','f3t',*g3(913,1038)),('w9a','f3b',*g2(1122,53)),('w9a','f3t',*g3(1121,1010)),
('w8b','f3b',*g2(348,138)),('w8b','f3t',*g3(346,1113)),('w8a','f3b',*g2(539,116)),('w8a','f3t',*g3(537,1087)),
('w9b','f4b',*g3(930,748)),('w9b','f4t',*g3(930,471)),('w9a','f4b',*g3(1113,722)),('w9a','f4t',*g3(1113,436)),
('w8b','f4b',*g3(364,834)),('w8b','f4t',*g3(362,570)),('w8a','f4b',*g3(530,810)),('w8a','f4t',*g3(530,541)),
('pa','q1',g1(1347,250)[0],None),('pa','q9',g2(1345,300)[0],None),('pa','q14',g3(1338,1100)[0],None),
('pb','q1',g1(160,250)[0],None),('pb','q9',g2(157,300)[0],None),('pc','q1',g1(42,250)[0],None),('pc','q9',g2(37,300)[0],None),
('SE','base',g7(208,600)[0],None),
('w1','f1b',*g7(861,686)),('w1','f1t',*g7(861,306))]
for a in A:
    v,l,x,y=a
    if v[0]=='w' and l[0]=='f' and v!='w1': v=v+l[1]
    P(v,l,x,y)
P('NW','f1b',4150,2767.5,'N'); P('NW','q9',4146,None,'N');
for q,(ya,yb) in dict(j1=(560,573),j2=(488,506),j3=(415,440),j4=(343,374),j5=(271,307),j6=(200,241),j7=(128,177),j8=(57,109)).items():
    P('NE',q,None,g1(0,ya)[1]); P('pbm',q,3063,g1(0,yb)[1])
B=[('t1b','f1b',*g4(996,679)),('t1b','f1t',*g4(996,243)),('t1a','f1t',*g4(1109,239)),('t1a','f1b',*g4(1109,678)),
('t2b','f1b',*g4(1255,679)),('t2b','f1t',*g4(1255,236)),('t2a','f1t',*g4(1443,230)),('t2a','f1b',*g4(1443,678)),
('t3b','f1b',*g4(1598,678)),('t3b','f1t',*g4(1598,224)),('t3a','f1t',*g4(1721,219)),('t3a','f1b',*g4(1721,677)),
('t1b','f2t',*g5(993,522)),('t1a','f2t',*g5(1106,515)),('t1b','f2b',*g5(993,921)),('t2b','f2t',*g5(1255,502)),('t2a','f2t',*g5(1437,486)),('t2b','f2b',*g5(1255,908)),('t2a','f2b',*g5(1437,898)),
('t3b','f2t',*g5(1592,474)),('t3a','f2t',*g5(1717,461)),('t3b','f2b',*g5(1592,888)),('t3a','f2b',*g5(1717,882)),
('t1b','f3t',*g6(990,870)),('t1a','f3t',*g6(1102,855)),('t2b','f3t',*g6(1255,842)),('t2a','f3t',*g6(1432,817)),('t3b','f3t',*g6(1590,795)),('t3a','f3t',*g6(1713,778)),
('t1b','f3b',*g5(993,261)),('t1a','f3b',*g5(1103,250)),('t2b','f3b',*g5(1255,235)),('t2a','f3b',*g5(1433,220)),('t3b','f3b',*g5(1592,205)),('t3a','f3b',*g5(1713,190)),
('t1b','f4t',*g6(994,375)),('t1a','f4t',*g6(1106,359)),('t3b','f4t',*g6(1592,282)),('t3a','f4t',*g6(1708,262)),('t1b','f4b',*g6(994,622)),('t1a','f4b',*g6(1106,606)),
('T1b','f1b',*g7(1655,682)),('T1a','f1b',*g7(1749,682)),('T1b','f1t',*g7(1655,283)),('T1a','f1t',*g7(1749,276)),
('T3b','f1b',*g7(1178,684)),('T3a','f1b',*g7(1264,684)),('T3b','f1t',*g7(1178,298)),('T3a','f1t',*g7(1264,293)),
('T2b','f1b',*g7(1380,683)),('T2a','f1b',*g7(1529,682)),
]
for a in B: P(*a,'main')
C=[('ca','q9',g6(910,900)[0],None),('ca','q5',g5(908,600)[0],None),('cb','q9',g6(163,1000)[0],None),('cb','q5',g5(168,500)[0],None),
('cc','q9',g6(805,900)[0],None),('cd','q9',g6(258,1000)[0],None)]
for a in C: P(*a,'cen')
L=63.35-17.81
# symmetric pairs about L/2
sym=dict(SE=('NE',),w1=('w8b1',),T1a=('t1b',),T1b=('t1a',),T3b=('t3a',),T3a=('t3b',),T2b=('t2a',),T2a=('t2b',),cb=('ca',),cd=('cc',))
V=[];Z=[]
for v,l,x,y,p in O:
    if v not in V and v!='NE' and v!='pbm' and v!='NW' and v not in sym: V.append(v)
    if l not in Z and l!='f1b': Z.append(l)
qset=[z for z in Z if z in('q1','q5','q9','q14','base')]
approx=dict(q1=4,q5=9,q9=11,q14=16,base=.5)
Z=[z for z in Z if z not in qset]
def unpack(p):
    cam=p[:10]; sv=dict(zip(V,p[10:10+len(V)])); zv=dict(zip(Z,p[10+len(V):])); sv['NE']=0.; sv['NW']=0.; zv['f1b']=0.; zv.update(approx)
    for k,(m,) in sym.items(): sv[k]=L-sv[m]
    return cam,sv,zv
def proj(cam,s,off,z):
    X,D,H,yaw,roll,f,cy,rec,CX,co=cam   # camera at distance D in front of the E face, X metres (s) along (negative = north of the NE corner), height H above f1b
    # axes: s along the wall (south), n into the building, z up. optical axis at angle yaw from the wall normal toward south
    ds=s-X; dn=D-off; c,sn=np.cos(yaw),np.sin(yaw); depth=dn*c+ds*sn; lat=ds*c-dn*sn   # lat positive to the south = image LEFT
    u=-lat/depth*f; w=-(z-H)/depth*f; cr,sr=np.cos(roll),np.sin(roll); return CX+u*cr-w*sr, cy+u*sr+w*cr

SN=list(dict.fromkeys([v for v,*_ in O])); ZN=list(dict.fromkeys([l for _,l,*_ in O])); iv=np.array([SN.index(v) for v,*_ in O]); il=np.array([ZN.index(l) for _,l,*_ in O]); pk=np.array([dict(pav=0,main=1,cen=2,N=3)[o[4]] for o in O])
mx=np.array([o[2] is not None and o[0]!='pbm' for o in O]); my=np.array([o[3] is not None for o in O]); ox=np.array([o[2] or 0. for o in O]); oy=np.array([o[3] or 0. for o in O])
def res(p):
    cam,sv,zv=unpack(p); sv['pbm']=(sv['pb']+sv['pc'])/2; S=np.array([sv[k] for k in SN])[iv]; zz=np.array([zv[k] for k in ZN])[il]; off=np.array([0,-cam[7],-cam[9],-17.15])[pk]
    a,b=proj(cam,S,off,zz); return np.concatenate([(a-ox)[mx],(b-oy)[my],[(cam[7]-.15)*20,(cam[8]-2564)/200,(cam[9]-.15)*10]])
p0=[-12,30,0.3,.6,0,5500,2770,.15,2564,.1]+[1.]*len(V)+[2.]*len(Z)
best=None
for y0 in (.3,.5):
  for f0 in (4500,):
    q=list(p0); q[3]=y0; q[5]=f0
    q[10:10+len(V)]=[{'w9a':3.5,'w9b':5,'w8a':8,'w8b':10,'pa':1.5,'pb':11,'pc':12.5}.get(v if v[0]!='w' else v[:3],16.) for v in V]
    q[10+len(V):]=[{'f1t':3.5,'f2b':5.5,'f2t':8.3,'f3b':10,'f3t':12.8,'f4b':15,'f4t':17}.get(z,2.) for z in Z]
    r=least_squares(res,q,loss='soft_l1',f_scale=2,max_nfev=400)
    if best is None or r.cost<best.cost: best=r
    print(y0,f0,r.cost)
cam,sv,zv=unpack(best.x); print('cam',dict(zip('X D H yaw roll f cy rec cx co'.split(),np.round(cam,3))))
print({k:round(float(v),2) for k,v in sv.items()}); print({k:round(float(v),2) for k,v in zv.items()}); e=res(best.x); print('rms px',np.sqrt((e**2).mean()),'max',abs(e).max())
import pickle; pickle.dump((cam,sv,zv),open('resect.pkl','wb'))

n=0
for i in np.where(mx)[0]:
    if abs(e[n])>4: print(O[i][:2],'x',round(e[n],1))
    n+=1
for i in np.where(my)[0]:
    if abs(e[n])>4: print(O[i][:2],'y',round(e[n],1))
    n+=1
