import sys,json,math,numpy as np,cv2
from scipy.optimize import least_squares
REF='/tmp/claude-0/s/948675706019/scratchpad/refvid/'
P0={}
for f in ['tour','kid']:
    d=json.load(open(REF+f+'.poses.json'))
    for k,v in d.items(): P0[f+':'+k]=v
def basis(yaw,pitch,roll):
    a,b,r=(math.radians(q) for q in (yaw,pitch,roll)); f=np.array([math.cos(b)*math.cos(a),math.cos(b)*math.sin(a),math.sin(b)]); u0=np.array([0,0,1.])*math.cos(r)+np.array([math.sin(a),-math.cos(a),0])*math.sin(r); s=np.cross(f,u0); s/=np.linalg.norm(s); return np.stack([s,-np.cross(s,f),f])
def proj(c,X): q=basis(c[3],c[4],c[6])@(np.asarray(X,float)-c[:3]); F=1080/math.tan(math.radians(c[5])/2); return np.array([q[0]/q[2]*F+1920,q[1]/q[2]*F+1080]) if q[2]>.1 else np.array([9e3,9e3])
def ray(c,u,v): F=1080/math.tan(math.radians(c[5])/2); d=np.array([(u-1920)/F,(v-1080)/F,1])@basis(c[3],c[4],c[6]); return d/np.linalg.norm(d)
# building parameters
N=['xw','xs0','xs1','xs2','xs3','xe','yw','ys','yc','xw1','xe1','h','L1','dz','zb','S0']      # xw1/xe1: ends of the ledges; xw/xe: ends of the deep beam
B0=dict(xw=159.9,xs0=177.08,xs1=180.56,xs2=198.53,xs3=201.88,xe=219.6,yw=27.0,ys=21.32,yc=22.5,xw1=160.3,xe1=219.2,h=.95,L1=55.6,dz=3.69,zb=52.65,S0=54.75)
fixed={'L1':55.6,'dz':3.69,'xs0':0,'xs1':0,'xs2':0,'xs3':0,'ys':0}
def lev(b,s):
    if s[0]=='L': return b['L1']+b['dz']*(int(s[1:])-1)
    if s[0]=='H': return b['L1']+b['dz']*int(s[1:])-b['h']
    return {'S0':b['S0'],'B':b['zb'],'G':48.4}[s]
PT={'A':('xw','yw'),'A1':('xw1','yw'),'B':('xs0','yw'),'C':('xs0','ys'),'D':('xs1','ys'),'E':('xs1','yc'),'F':('xs2','yc'),'G':('xs2','ys'),'H':('xs3','ys'),'I':('xs3','yw'),'J':('xe','yw'),'J1':('xe1','yw')}
O={
'tour:1112':['C L4 2385 28.5','C L3 2381 239','C L2 2377.5 447.5','C L1 2372.5 656.5','C S0 2371 709','D L4 2576 40.5','D L3 2571.5 245','D L2 2567 454','D L1 2562.5 661','D S0 2561 712','G L1 3439 694','G S0 3437 740','G L2 3449 506','G L3 3454 311','G L4 3459 119','A L1 1444 685','A B 1447.5 831','A1 L2 1460 498.5','A1 L3 1460 310','A1 L4 1460 122.5','A1 H1 1461 542.5','A1 H2 1460 353'],
'kid:1942':['A1 L2 955.3 1020','A1 L3 964.7 870','A1 L4 975.3 724.7','A1 L5 986.7 582','A1 L6 998 446.7','A1 L7 1008.7 312','A1 L8 1019.3 184.7','A1 L9 1031.3 56','C L1 1678.7 1148','C L2 1679.3 980','C L3 1680 818.7','C L4 1680.7 661','C L5 1681.3 512','C L6 1682.7 368','C L7 1684.7 230','C L8 1687.3 96.7','D L2 1838.7 983','D L5 1834 520','D L8 1828.7 110','G L2 2560 1004','G L3 2548 856.7','G L4 2536.7 716.7','G L5 2523.3 580','G L6 2512 448','H L2 2688 1003','H L3 2676 863','H L4 2663.3 722','H L5 2651 588.7','H L6 2640 460','J1 L2 3058 1061','J1 L3 3043.3 941.3','J1 L4 3029.3 825.3','J1 L5 3014.7 712','J1 L6 3000 601.3','J1 L7 2985.3 493.3','J1 L8 2970.7 386.7','J1 L9 2956.7 278.7'],
'drone1:282':['H L1 2919 621','H L2 2935 439.5','H L3 2952.4 247.4','H L4 2970 48.4','G L1 2744.5 608','G L2 2758 430.5','G L3 2772 243.7','H G 2888.5 963.5','G G 2719.5 938.4','I B 2977.8 702.8','I S0 2984.7 612.5','A L1 1503.7 427.4','A B 1505.8 526','A1 L2 1507.9 296','A1 L3 1496 159.5','A1 L4 1489.5 20','E B 2037.9 641'],
'drone1:278':['J L1 1909 1079','J B 1919 1186','J1 L2 1896 942','J1 L3 1891.5 806','J1 L4 1886 671.5','J1 L5 1882 534.6','J1 L6 1877.7 396','J1 L7 1873 257.7','J1 L8 1868.5 117','H L1 1655.4 1119','H L2 1647.7 947.7','H L3 1640.8 774.6','H L4 1634.6 600','H L5 1628.5 427','G L1 1546 1123','G L2 1540 947.7','G L3 1533 769','G L4 1527 590','G L5 1520.8 410','G L6 1515.4 224.6','G G 1559 1469','F B 1498.5 1270.8','F S0 1498 1171'],
'oct23:946':['G L1 1347.6 773.3','G L2 1347.6 493','G L3 1350.5 203','G S0 1343.8 845.7','G G 1326.7 1331','H L1 1601 774.3','H L2 1606.7 487.6','H L3 1610.5 194.3','H S0 1598 846.7','H G 1586.7 1338','I S0 1736 892','I B 1731.4 1031.4','J L1 2987.6 814.3','J B 2986.7 1037','J1 L2 2968.6 535','J1 L3 2980 249.5','J1 H1 2966.7 603.8','J1 H2 2978 317','D L1 85.7 771','D L2 89.5 501','D L3 88.6 228.6','D S0 81 839'],
'tour:1110':['C L1 1052 871.3','C L2 1062.6 665','C H1 1058 715.7','C L3 1065 467','C L4 1072 267.8','C L5 1077.4 78','G L1 1943.5 967','G S0 1943.5 1007','G L2 1943.5 819','G L3 1945.2 674','G L4 1945.2 527.8','G L5 1945.2 382.6','G L6 1945.2 234.8','G L7 1946 88.7','J L1 2267.8 1032','J B 2270.4 1115.7','J1 L2 2256.5 923.5','J1 L3 2256.5 813','J1 L4 2256.5 706','J1 L5 2256.5 596.5','J1 L6 2256.5 488.7','J1 L7 2256.5 380.9','J1 L8 2256.5 272'],
}
EYE={'kid:1942':49.95,'tour:1110':49.9,'oct23:946':49.95}
INIT={'drone1:282':[205,-45,75,102,-14,39.3,0],'drone1:278':[172,-32,60,62,-3,39.3,0],'oct23:946':[208,-12,49.9,100,10,39,0]}
def raw(u,v):
    F=1080/math.tan(math.radians(55.5)/2); x,y=(u-1920)/F,(v-1080)/F; r=x*x+y*y; k=1-.08*r+.01*r*r; return x*k*F+1920,y*k*F+1080
def obs(f): return [(p,l,*(raw(float(u),float(v)) if f.startswith('oct') else (float(u),float(v)))) for p,l,u,v in (s.split() for s in O[f])]
def pnp(f,b,c0,fov=True):
    fr=[0,1,2,3,4,6]+([5] if fov else [])
    def r(x):
        c=np.array(c0,float); c[fr]=x; e=[]
        for p,l,u,v in obs(f): e+=list(proj(c,[b[PT[p][0]],b[PT[p][1]],lev(b,l)])-[u,v])
        return e
    s=least_squares(r,np.array(c0,float)[fr],loss='soft_l1',f_scale=6,x_scale=[1,1,1,1,1,1]+([1] if fov else [])); c=np.array(c0,float); c[fr]=s.x; return c,np.sqrt(np.mean(np.array(r(s.x))**2))
if __name__=='__main__':
    fs=list(O); cams={f:np.array(c) for f,c in json.load(open('ba.json'))['c'].items()} if '-c' in sys.argv else {}
    cams.pop('oct23:946',None)
    for f in fs:
        if f in cams: continue
        best=None
        for t in ([P0[f]] if f in P0 else [[INIT[f][0]+dx,INIT[f][1]+dy,INIT[f][2],INIT[f][3]+da,INIT[f][4],INIT[f][5],0] for dx in(-12,0,12) for dy in (-10,5) for da in (-12,0,12)]):
            c,e=pnp(f,B0,t,f not in P0 or f.startswith('oct'))
            if best is None or e<best[1]: best=(c,e)
        cams[f]=best[0]; print(f,'init rms %.1f'%best[1],best[0].round(2))
    K=[n for n in N if n not in fixed]
    fr={f:([0,1,2,3,4,6]+([5] if not f.startswith('tour') and not f.startswith('kid') else [])) for f in fs}
    def unpack(x):
        b=dict(B0); 
        for i,n in enumerate(K): b[n]=x[i]
        i=len(K); cs={}
        for f in fs: c=np.array(cams[f],float); c[fr[f]]=x[i:i+len(fr[f])]; i+=len(fr[f]); cs[f]=c
        return b,cs
    def res(x):
        b,cs=unpack(x); e=[]
        for f in fs:
            q=OB[f]; c=cs[f]; X=np.array([[b[PT[p][0]],b[PT[p][1]],lev(b,l)] for p,l,_,_ in q])-c[:3]; Q=X@basis(c[3],c[4],c[6]).T; F=1080/math.tan(math.radians(c[5])/2); e+=[(Q[:,:2]/np.maximum(Q[:,2:],.1)*F+[1920,1080]-UV[f]).ravel()]
        e+=[np.array([(cs[f][2]-EYE[f])*30 for f in EYE if f in cs]+[(cs[f][5]-39)*8 for f in cs if f[:3] in('oct','dro')])]
        return np.concatenate(e)
    OB={f:obs(f) for f in fs}; UV={f:np.array([[u,v] for _,_,u,v in OB[f]]) for f in fs}
    x0=np.array([B0[n] for n in K]+sum([list(np.array(cams[f])[fr[f]]) for f in fs],[]))
    from scipy.sparse import lil_matrix
    nb=len(K); nr=2*sum(len(O[f]) for f in fs)+len(EYE)+len([f for f in fs if f[:3] in('oct','dro')]); J=lil_matrix((nr,len(x0)),dtype=int); r0=0; i=nb
    for f in fs: m=2*len(O[f]); J[r0:r0+m,:nb]=1; J[r0:r0+m,i:i+len(fr[f])]=1; r0+=m; i+=len(fr[f])
    J[r0:,:]=1
    s=least_squares(res,x0,loss='soft_l1',f_scale=3,jac_sparsity=J,x_scale='jac',max_nfev=150); b,cs=unpack(s.x)
    for f in fs:
        r=np.array([proj(cs[f],[b[PT[p][0]],b[PT[p][1]],lev(b,l)])-[u,v] for p,l,u,v in obs(f)]); n=np.hypot(*r.T); i=np.argsort(-n)[:4]; print(f,'rms %.2f'%np.sqrt((n**2).mean()),cs[f].round(3).tolist(),[(O[f][j],r[j].round(1).tolist()) for j in i if n[j]>4])
        if f in P0: print('    was',np.round(P0[f],3).tolist())
    print({n:round(float(b[n]),3) for n in N}); json.dump({'b':{n:float(b[n]) for n in N},'c':{f:list(map(float,cs[f])) for f in fs}},open('ba.json','w'))
