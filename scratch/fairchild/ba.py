# small bundle adjustment of the passage: cameras and corner points from hand picks (undistorted 3840x2160 pixels)
import os; os.environ['OMP_NUM_THREADS']='1'; os.environ['OPENBLAS_NUM_THREADS']='2'
import sys; S='/tmp/claude-0/s/948675706019/scratchpad/'; sys.path.insert(0,S); import numpy as np,json
import film as F; v=F.v; F.size(3840,2160); from scipy.optimize import least_squares
FOV={'tour':55.5,'kid':58.0,'feb21':37.5}
K={'SO':(47.55,125.57,50.40),'S0':(47.55,132.28,50.4),'S1':(47.55,135.17,50.4),'S2':(47.55,138.98,50.4),'S3':(47.55,141.88,50.4),'S4':(47.55,145.69,50.4),'S5':(47.55,148.58,50.4),'S6':(47.55,152.39,50.4),'S7':(47.55,138.98,53.83)}
O='''W kid1190 1588 901 kid1194 1174 612 feb730 458 420 t702 2490 432
R kid1190 2100 510 kid1194 2052 42
E kid1190 2222 560 kid1194 2214 175
SI kid1190 2243 911 kid1194 2236 709
SO kid1190 2260 908 kid1194 2262 708 feb730 1568 418
FB kid1190 1687 1080 kid1194 1367 970 kid1198 1052 592
FT kid1190 1686 975 kid1194 1365 815 kid1198 1078 312
FG kid1190 1690 922 kid1194 1380 737
Cb kid1190 2262 1047 kid1194 2235 943 kid1198 2768 458 t700 775 395
Ct kid1194 2228 734 kid1198 2728 40 t700 780 62
J1b kid1190 1875 1066 kid1194 1652 958 kid1198 1582 535 t700 75 455
J1t kid1190 1869 925 kid1194 1652 746 kid1198 1590 148 t700 78 148
J2b kid1190 2069 1056 kid1194 1945 950 kid1198 2163 492 t700 410 428
J2t kid1190 2061 913 kid1194 1939 740 kid1198 2140 110 t700 413 112
B0b t700 935 470 kid1198 2690 605 feb730 1720 677
B1b t700 1420 440 kid1198 3393 565 feb730 2113 660
B1t t700 1420 125 kid1198 3330 195 feb730 2108 440
B2b t700 1965 415 feb730 2530 635
B2t t700 1962 82 feb730 2526 390
B3b t700 2558 388 feb730 2968 613
B3t t700 2545 40 feb730 2962 362
P1t t700 2757 222 feb730 3098 563
P1b t700 2768 1612 feb730 3110 1437
P2t t700 3225 200 feb730 3390 550
P2b t700 3250 1612 feb730 3422 1437
CLb kid1194 1415 1195 kid1198 1230 1032
CLt kid1194 1417 1010 kid1198 1232 728
EB t700 683 1312
ES kid1194 1548 1242 kid1198 1562 1190 t700 683 868
EU kid1198 1575 975 t700 683 700
PV kid1194 1040 1910
PU kid1194 1094 525 kid1190 1548 869 feb730 335 382 t702 2275 432
GRt kid1190 1487 885 kid1194 960 545 feb730 228 400 t702 2262 495
GRb kid1190 1485 1525 kid1194 912 1715 feb730 235 1398 t702 2262 1388
GMt kid1190 1255 725 t702 1545 505 t704 3503 450
GMb kid1190 1250 1595 t702 1545 1395
Q3s kid1190 907 380 t702 780 478 t704 2738 585
Q3n kid1190 700 215 t702 605 485 t704 2588 615
S0 t704 2200 308
S1 t706 3420 841
S2 t706 3048 1079
S3 t706 2889 1177
S4 t706 2759 1252
S5 t706 2688 1293
S6 t706 2621 1329
S7 t706 2969 500
Q4s t706 3721 1080
Q5s t706 3261 1251
Q6s t706 3011 1330
Q4b t706 3834 1848'''
obs=[]; pts=[]
for l in O.split('\n'):
    a=l.split(); pts.append(a[0])
    for k in range(1,len(a),3): obs.append((a[0],a[k],float(a[k+1]),float(a[k+2])))
T=json.load(open(S+'refvid/tour.poses.json')); KD=json.load(open(S+'refvid/kid.poses.json')); FB=json.load(open(S+'refvid/feb21.poses.json'))
print('kid1182',KD.get('1182')); print('feb726',FB.get('726'),FB.get('724'))
cams={'t700':(T['700'],1),'t704':(T['704'],1),'t706':(T['706'],1),'t702':([44.5,130.5,47.9,0,0,55.5,0],0),'kid1190':([50.0,138.5,47.9,-95,3,58.,0],0),'kid1194':([49.8,134.,47.9,-88,3,58.,0],0),'kid1198':([49.8,130.5,47.9,-88,3,58.,0],0),'feb730':([46.5,141.,47.9,-85,1,37.5,0],0)}
cn=list(cams); pn=[p for p in pts if p not in K]
init={'W':(52,126,50.3),'R':(49,126,52.7),'E':(47.9,126,52),'SI':(47.9,125.6,50.4)}
def P0(p): return init[p] if p in init else ({'F':(51,125.6,50),'C':(47.6,125.6,50),'J':(49.5,125.6,50),'B':(45,122,50),'P':(41,122,48),'E':(52,120.5,48.5),'G':(52.4,130,48),'Q':(52,133.6+6.7*max(0,int(p[1])-3) if p[1:2].isdigit() else 133.6,50)}[p[0]] if p not in('PV','PU') else (52,128,48))
ST={'t700': [43.49, 129.75, 47.9, -81.29, -0.94, 55.5, 0.59], 't704': [43.53, 127.46, 48.05, 54.95, 1.47, 55.5, -0.32], 't702': [44.33, 128.16, 48.12, 3.35, 1.08, 55.5, 0.18], 'kid1190': [48.29, 136.59, 47.96, -83.59, 7.76, 58.0, 1.51], 'kid1194': [49.01, 132.54, 47.97, -91.29, 8.6, 58.0, 1.45], 'kid1198': [48.83, 128.27, 47.78, -84.19, 10.92, 58.0, 0.52], 'feb730': [44.3, 136.34, 47.64, -79.18, 1.94, 37.5, 1.52]}
def unpack(x):
    C={c:np.array([*x[i*6:i*6+5],cams[c][0][5],x[i*6+5]]) for i,c in enumerate(cn)}; o=6*len(cn); X={p:x[o+3*i:o+3*i+3] for i,p in enumerate(pn)}; X.update({k:np.array(q) for k,q in K.items()}); return C,X
VERT=[('FB','FT'),('J1b','J1t'),('J2b','J2t'),('Cb','Ct'),('B1b','B1t'),('B2b','B2t'),('B3b','B3t'),('P1b','P1t'),('P2b','P2t'),('CLb','CLt'),('EB','ES'),('ES','EU'),('PV','PU'),('GRt','GRb'),('GMt','GMb'),('Q4s','Q4b')]
SX=[('FB','CLb','EB','PV','Q3s','Q3n','W','Q4s','Q5s','Q6s'),('GRt','GMt'),('B0b',)]   # same x: wall plane, glazing plane
SY=[('FB','J1b','J2b','Cb'),('B0b','B1b','B2b','B3b'),('P1t','P2t'),('W','R','E')]
SZ=[('FB','J1b','J2b','Cb','B0b','B1b','B2b','B3b','EU'),('J1t','J2t','Ct'),('B1t','B2t','B3t'),('P1b','P2b'),('W','GRt','GMt','Q3s','Q3n','Q4s','Q5s','Q6s'),('GRb','GMb'),('P1t','P2t')]
byc={c:([o[0] for o in obs if o[1]==c],np.array([o[2:] for o in obs if o[1]==c])) for c in cn}
def res(x):
    C,X=unpack(x); r=[]
    for c,(ps,uvs) in byc.items():
        uv,d=v.project(np.array([X[p] for p in ps]),C[c]); e=(uv-uvs)/6; b=d<.3; e[b]=50+(.3-d[b])[:,None]*100
        r+=e.ravel().tolist()
    for a,b in VERT: r+=[*((X[a]-X[b])[:2]/.01)]
    for G,k,s in ((SX,0,.02),(SY,1,.02),(SZ,2,.02)):
        for g in G:
            m=np.mean([X[p][k] for p in g]); r+=[(X[p][k]-m)/s for p in g]
    for a,b in (('Q3n','PU'),('Q4s','Q3s'),('Q5s','Q4s'),('Q6s','Q5s')): r.append((X[a][1]-X[b][1]-6.706)/.02)
    for c in cn:
        q,w=cams[c]; d=C[c]-np.array(q)
        r+=[*(d[:3]/(.5 if w else 6)),*(d[3:5]/(3 if w else 30)),d[6]/(1 if w else 1.5)]
    return np.array(r)
x0=np.concatenate([np.concatenate([[*ST.get(c,cams[c][0])[:5],ST.get(c,cams[c][0])[6]] for c in cn]),*[np.array(P0(p),float) for p in pn]])
s=least_squares(res,x0,loss='soft_l1',x_scale='jac',max_nfev=60,ftol=1e-5,verbose=0); print('first',s.cost,s.nfev,flush=True); s=least_squares(res,s.x,loss='soft_l1',max_nfev=40,ftol=1e-5)
C,X=unpack(s.x); print('cost',s.cost)
for c in cn: print(c,np.round(C[c],2).tolist())
for p in pts: print(f'{p:4}',np.round(X[p],2).tolist(),' '.join(f'{c}:{np.hypot(*(v.project(X[p][None],C[c])[0][0]-[u,w])):.0f}' for q,c,u,w in obs if q==p))
json.dump({p:X[p].tolist() for p in pts},open(S+'fairchild/pts0.json','w'))
json.dump({c:C[c].tolist() for c in cn},open(S+'fairchild/cams.json','w'))
