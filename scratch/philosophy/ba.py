import sys,json,numpy as np; sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
YC,HL=-39.75,22.2; XE,XW=117.65,100.05
E='E';W='W'
# (frame, side, u-name, sign, z-name, px, py)
P={'1004':('E',[127.5,-44,50.05,175,32,0],[
 ('C1o',-1,'S2t',323,283.5),('C1i',-1,'S2t',356.5,281.5),('C1o',-1,'S2b',323.5,294),('C1i',-1,'S2b',358.5,292),('C1i',1,'S2t',530.5,270),('C1i',1,'S2b',534.5,280.5),('C1o',1,'S2t',562,268.5),('C1o',1,'S2b',566,279.5),
 ('R1i',-1,'S2t',174.5,288.5),('R1i',-1,'S2b',172,299),('R1o',-1,'S2t',140,289.5),('R1o',-1,'S2b',137,299),('P1i',-1,'S2t',94,291),('P1i',-1,'S2b',91,300),('P1o',-1,'S2t',70,292),('P1o',-1,'S2b',66,300),
 ('T1o',-1,'K',326,160.5),('T1i',-1,'K',344.5,159.5),('T1o',-1,'A1',325,100.5),('T1o',-1,'A0',325,108),('T1i',-1,'A1',342,100),('R1i',-1,'K',205,170),('R1o',-1,'K',178,174),('R1i',-1,'A1',221,111.5),('R1i',-1,'A0',220,119),
 ('T1i',1,'A1',460,93),('T1o',1,'A1',479,91.5)]),
'1158':('E',[141.5,-24,50.05,178,6,-2],[
 ('Q1',1,'*',265.7,150),('Q1',1,'*',261.5,250),('Q1',1,'*',268.5,70),('Q0',1,'*',253,75),('Q0',1,'*',250.5,120),('Q0',1,'*',248.5,165),
 ('P2i',1,'S2t',203.5,187),('P2o',1,'S2t',219,188),('P2i',1,'S2b',203,190.5),('P2o',1,'S2b',218.5,192),('P2i',1,'I1',200,229.3),('P2o',1,'I1',214.5,231),('P2i',1,'I0',199.5,233.5),('P2o',1,'I0',214,235),
 ('P1i',1,'S2t',111,179.7),('P1o',1,'S2t',127.5,181.5),('P1i',1,'S2b',110,184),('P1o',1,'S2b',126.5,185),('P1i',1,'I1',104.5,223.5),('P1o',1,'I1',122.5,224.5),('P1i',1,'I0',104,228),
 ('R1o',1,'S2t',79.5,176.7),('R1o',1,'S2b',78.7,181),('R1o',1,'I1',72.5,222),('R1o',1,'I0',71.7,226.3),('R1i',1,'S2t',58.5,174),('R1i',1,'I1',51.5,219),
 ('T2i',1,'K',122.5,104.5),('T2o',1,'K',137.5,106),('T3i',1,'A1',215.7,62.7),('T3i',1,'A0',215.2,67.5),('T2o',1,'A1',146.5,53.5),('T2o',1,'A0',145,58)]),
'940':('W',[85.5,-14.6,47.55,-14,4,0],[
 ('Q1',1,'*',299,10),('Q1',1,'*',300.5,100),('Q1',1,'*',300,205),('Q0',1,'S2b',331,44.5),('Q0',1,'I1',331.5,106.5),('Q0',1,'I0',332,111.5),('Q0',1,'B',332.5,209.5),
 ('P2o',1,'S2b',375,49),('P2i',1,'S2b',396,53),('P2o',1,'I1',376,108.5),('P2o',1,'I0',376.5,113),('P2i',1,'I1',397.5,110),('P2i',1,'I0',398,115.7),
 ('P1o',1,'S2b',488,65.5),('P1i',1,'S2b',508,70),('P1o',1,'I1',495,119.5),('P1o',1,'I0',495.5,125),('P1i',1,'I1',512,121.5),('P1i',1,'I0',513,127),
 ('R1o',1,'S2b',537,75),('R1i',1,'S2b',557,79),('R1o',1,'I1',540,124),('R1o',1,'I0',541,129),('R1i',1,'I1',561,127.5),('R1i',1,'I0',562,133),
 ('C1o',1,'S2b',616,91),('C1o',1,'I1',624,133.5),('C1o',1,'I0',626,139),('C1o',1,'B',630,210)])}
U0=dict(Q0=20.8,P2o=19.2,P2i=18.1,P1o=14.1,P1i=13,R1o=10.9,R1i=9.2,C1o=4.4,C1i=3.4,T1o=4.3,T1i=3.5,T2o=14,T2i=13.1,T3o=19.1,T3i=18.2)
Z0=dict(S2t=54.8,S2b=54.45,I1=51.95,I0=51.6,K=60.1,A1=64.2,A0=63.8,B=47.5)
if len(sys.argv)>1: exec(open(sys.argv[1]).read())
un=list(U0); zn=list(Z0); fr=list(P); free=sum(1 for f in fr for p in P[f][2] if p[2]=='*')
def world(side,u,s,z,out=.08): return np.array([(XE+out) if side=='E' else (XW-out),YC+s*u,z])
def res(q,full=0):
    i=0; C={}
    for f in fr: C[f]=q[i:i+6]; i+=6
    U=dict(zip(un,q[i:i+len(un)])); i+=len(un); U['Q1']=HL; Z=dict(zip(zn,q[i:i+len(zn)])); i+=len(zn); R=[]; D=[]
    for f in fr:
        side=P[f][0]; X=[]; T=[]
        for (a,s,z,px,py) in P[f][2]:
            if z=='*': zz=q[i]; i+=1
            else: zz=Z[z]
            X.append(world(side,U[a],s,zz,0. if a=='Q1' else .08)); T.append((px,py))
        c=C[f]; p,_=v.project(np.array(X),[*c[:5],55.5,c[5]],v.K1); e=p-np.array(T); R.append(e.ravel()); D+=[(f,)+tuple(P[f][2][k][:3])+tuple(np.round(e[k],1)) for k in range(len(T))]
    R.append(np.array([ (C[f][2]-P[f][1][2])*12 for f in fr])); 
    if full: return C,U,Z,D
    return np.concatenate(R)
q0=np.concatenate([P[f][1] for f in fr]+[list(U0.values()),list(Z0.values()),[55]*free])
r=least_squares(res,q0,loss='soft_l1',x_scale=np.maximum(1,np.abs(q0)*.05)); C,U,Z,D=res(r.x,1)
print('cost',r.cost,'n',len(r.fun)); 
for f in fr: e=np.array([d[4:] for d in D if d[0]==f],float); print(f,np.round(C[f],2),'rms %.2f'%np.sqrt((e**2).mean()))
print({k:round(float(x),2) for k,x in U.items()}); print({k:round(float(x),2) for k,x in Z.items()})
print([d for d in D if max(abs(d[4]),abs(d[5]))>1.5])
json.dump({'C':{f:list(map(float,C[f])) for f in fr},'U':{k:float(x) for k,x in U.items()},'Z':{k:float(x) for k,x in Z.items()}},open('ba.json','w'))
