import sys,json,math,numpy as np
from scipy.optimize import least_squares
sys.path.insert(0,'/tmp/claude-0/s/948675706019/scratchpad'); import film as f; v=f.v; v.W,v.H=3840,2160
C={'W':(-23.55,-71.),'E':(22.6,-71.)}; Z0=43.395
def T(s,x0,y0,pts,**k): return {a:[(None if q is None else (x0+q[0]/s,y0+q[1]/s)) for q in b] for a,b in pts.items()}
V={}
V['tour:206']=('W',T(1.25,750,850,{'L':[(68,800),(1826,770)],'R':[(541,291),(1446,301)],'U':[(564,312),(1422,325)],'C':[(842,392),(1168,397)],'N':[(903,452),(1110,445)],'Sn':[(912,500),(1101,500)],'Sb':[(901,605),(1106,605)],'A':[(899,688),(1106,685)],'D':[(835,745),(1165,742)],'P':[(950,205),(1071,205)],'Q':[(930,128),(1098,130)],'F':[(100,985),(1801,935)]}),{'F':1137,'T':37})
V['tour:208']=('W',T(.98,0,580,{'L':[None,(1811,1040)],'R':[None,(1332,464)],'U':[None,(1300,490)],'C':[(478,578),(956,578)],'N':[(565,655),(868,655)],'Sn':[(581,740),(862,740)],'Sb':[(571,880),(866,880)],'A':[(568,985),(868,965)],'D':[(471,1055),(951,1030)],'P':[(644,330),(822,330)],'Q':[(612,205),(866,215)],'F':[None,(1775,1120)]}),{'T':93,'X':30,'Db':1322})
V['feb21:212']=('W',T(1.9,0,1180,{'R':[None,(1746,560)],'U':[None,(1690,590)],'C':[(537,728),(1195,728)],'N':[(660,835),(1058,850)],'Sn':[(668,900),(1056,900)],'Sb':[(641,1150),None],'A':[(633,1305),None],'D':[(495,1402),None],'P':[(775,380),(1009,380)],'Q':[(728,205),(1080,215)]}),{'T':37})
V['feb21:210']=('W',T(1.1,0,1100,{'R':[(720,370),(1595,365)],'U':[(747,385),(1572,385)],'C':[(1005,465),(1324,465)],'N':[(1064,520),(1262,520)],'Sn':[(1070,560),(1259,560)],'Sb':[(1060,690),(1262,680)],'A':[(1058,755),None],'D':[(993,800),None],'P':[(1113,290),(1232,290)],'Q':[(1098,190),(1263,205)]}),{'T':115,'X':67,'F':1095})
V['drone1:300']=('W',T(1.35,2150,1600,{'R':[(416,365),None],'P':[(769,280),(884,280)],'Pb':[(758,340),(893,340)],'Q':[(741,205),(909,212)],'Sb':[(738,690),(931,690)]}),{'T':120,'X':75})
V['drone2:408']=('W',T(2.3,1050,1180,{'L':[(394,672),(1499,618)],'R':[(637,355),(1229,320)],'C':[None,None],'Sn':[(877,470),(1009,470)],'A':[(880,598),(1015,598)],'D':[(838,625),(1058,615)],'P':[(891,280),(976,280)],'Q':[(880,218),(989,218)]}),{'T':160,'X':122})
V['feb21:1180']=('E',T(1.6,0,1000,{'R':[None,(1114,380)],'U':[None,(1078,415)],'C':[None,(740,515)],'N':[(375,605),(660,590)],'Sn':[(380,650),(655,650)],'Sb':[(378,810),(664,790)],'A':[(382,915),None],'D':[(301,995),None],'P':[(429,280),(598,280)],'Pb':[(407,360),(607,350)],'Q':[(387,170),(636,165)]}),{})
sc={'tour:206':(1.25,850),'tour:208':(.98,580),'feb21:212':(1.9,1180),'feb21:210':(1.1,1100),'drone1:300':(1.35,1600),'drone2:408':(2.3,1180),'feb21:1180':(1.6,1000)}
R0={'F':(2.52,0),'L':(2.6,.55),'D':(.55,.6),'A':(.36,.80),'Sb':(.355,1.),'Sn':(.34,1.45),'N':(.36,1.6),'C':(.55,1.77),'U':(1.40,2.0),'R':(1.47,2.1),'P':(.2,2.4),'Pb':(.23,2.2),'Q':(.29,2.7),'T':(0,2.97),'X':(0,3.10),'Db':(.55,.2)}
K=list(R0); keys=[k for k in V]
P0={k:f.poses(k.split(':')[0])[k.split(':')[1]] for k in V}
th=np.linspace(0,2*np.pi,120,endpoint=False); ct,st=np.cos(th),np.sin(th)
def proj(P,cam): q=(P-np.array(cam[:3]))@v.basis(cam[3],cam[4],cam[6]).T; z=np.maximum(q[...,2:],1e-3); return q[...,:2]/z*v.focal(cam[5])+np.array([1920.,1080.])
def one(i,ri,cam,full=False):
    k=keys[i]; w,pts,h=V[k]; c=C[w]; s,y0=sc[k]; o=[]; lab=[]
    P=np.stack([np.stack([c[0]+r*ct,c[1]+r*st,np.full(120,Z0+z)],1) for r,z in ri]); uv=proj(P,cam); q=proj(np.array([[*c,Z0+.5],[*c,Z0+2.8]]),cam); d=q[1]-q[0]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); n=n if n[0]>0 else -n; an=uv@n
    for a,b in pts.items():
        j=K.index(a); l,r=uv[j,an[j].argmin()],uv[j,an[j].argmax()]
        for ob,pr in zip(b,(l,r)):
            if ob is None: continue
            e=pr-np.array(ob); o+=[e@n/1.5,e@d/(8 if a in 'L R C A D Q U' else 40)]; lab.append((k,a,e@n,e@d))
    for a,y in h.items():
        Y=y0+y/s; j=K.index(a); e=(uv[j,:,1].mean() if a in 'TX' else uv[j,:,1].max())-Y; o.append(e/2); lab.append((k,a+'v',0,e))
    g=np.array(cam)-np.array(P0[k]); o+=list(g[:3]/(.9 if k in('tour:204','tour:208','tour:206') else .5)); o+=[g[3]/1.5,g[4]/2,g[5]/1e-3,g[6]/1.5]
    return lab if full else np.array(o)
def split(p): return p[:2*len(K)].reshape(-1,2),[p[2*len(K)+7*i:2*len(K)+7*i+7] for i in range(len(keys))]
def glob(ri): o=[]; [o.extend([(ri[j][0]-R0[a][0])/.15,(ri[j][1]-R0[a][1])/.15]) for j,a in enumerate(K)]; r=dict(zip(K,ri)); return np.array(o+[(r['L'][0]-2.6)/.004,r['F'][1]/.001,(r['X'][0])/.001,r['T'][0]/.001])
def res(p,full=False):
    ri,cs=split(p)
    if full: return sum([one(i,ri,c,True) for i,c in enumerate(cs)],[])
    return np.concatenate([one(i,ri,c) for i,c in enumerate(cs)]+[glob(ri)])
def jac(p):
    ri,cs=split(p); base=[one(i,ri,c) for i,c in enumerate(cs)]; off=np.cumsum([0]+[len(b) for b in base]); G=glob(ri); J=np.zeros((off[-1]+len(G),len(p))); h=1e-5
    for m in range(2*len(K)):
        q=p[:2*len(K)].copy(); q[m]+=h; q=q.reshape(-1,2)
        for i,c in enumerate(cs): J[off[i]:off[i+1],m]=(one(i,q,c)-base[i])/h
        J[off[-1]:,m]=(glob(q)-G)/h
    for i,c in enumerate(cs):
        for m in range(7): d=c.copy(); d[m]+=h; J[off[i]:off[i+1],2*len(K)+7*i+m]=(one(i,ri,d)-base[i])/h
    return J
if __name__=='__main__':
    p0=np.concatenate([np.array([R0[k] for k in K]).ravel()]+[np.array(P0[k],float) for k in keys])
    r=least_squares(res,p0,jac=jac,max_nfev=60,loss='soft_l1',x_scale=np.concatenate([np.full(2*len(K),.05)]+[[.5,.5,.5,1,1,1,1]]*len(keys))); p=r.x
    print('cost',r.cost)
    for k,(a,b) in zip(K,p[:2*len(K)].reshape(-1,2)): print(f'{k:3} r {a:.3f} z {b:.3f}')
    out={}
    for i,k in enumerate(keys): c=p[2*len(K)+7*i:2*len(K)+7*i+7]; out[k]=[round(float(t),3) for t in c]; print(k,np.round(c-np.array(P0[k]),2),'dist',round(float(np.hypot(c[0]-C[V[k][0]][0],c[1]-C[V[k][0]][1])),2))
    json.dump(out,open('/tmp/claude-0/s/948675706019/scratchpad/fountain/cams.json','w'))
    for t in res(p,True): 
        if abs(t[2])>3 or abs(t[3])>14: print(t[0],t[1],round(t[2],1),round(t[3],1))
