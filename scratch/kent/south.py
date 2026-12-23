import sys,json,numpy as np
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
from scipy.optimize import least_squares
B=json.load(open('ba.json')); G=B['G']
XM,YM=86.4,-80.45; r=.05
def W(s,t,z): return [55.1+(0 if t=='k' else r),YM+s*(8.375 if t=='k' else G[t]),G[z]]
Wp=[(W(1,'w1','zC'),2358,1638.5),(W(1,'w2','zC'),2374.5,1640),(W(1,'w3','zC'),2383,1640.3),(W(-1,'w3','zC'),2417.5,1643.5),(W(-1,'w2','zC'),2426,1644.3),(W(-1,'w1','zC'),2444,1646),
 (W(1,'w1','zB'),2358,1668.5),(W(1,'w2','zB'),2374.5,1670),(W(1,'w3','zB'),2383,1671),(W(-1,'w3','zB'),2417.5,1675),(W(-1,'w2','zB'),2426,1676),(W(-1,'w1','zB'),2444,1678),
 (W(1,'w1','zA'),2359,1673.5),(W(1,'w2','zA'),2374,1675),(W(-1,'w2','zA'),2427,1680.2),(W(-1,'w1','zA'),2444,1682),(W(1,'w1','z0'),2359,1737.5),(W(1,'w2','z0'),2374,1739.5),(W(-1,'w2','z0'),2427,1746.5),(W(-1,'w1','z0'),2444,1749),
 (W(1,'w1','zF'),2358.5,1584.5),(W(1,'w2','zF'),2375.5,1585.7),(W(-1,'w2','zF'),2426,1590),(W(-1,'w1','zF'),2444.5,1591.3),(W(1,'w1','zG'),2358,1579.5),(W(1,'w2','zG'),2376,1580.5),(W(-1,'w2','zG'),2426,1584),(W(-1,'w1','zG'),2444,1585.3),
 (W(-1,'w2','zE'),2426,1628),(W(-1,'w1','zE'),2444,1630)]
Sp=[('Ao','zC',2463.5,1647),('Ai','zC',2489,1645),('Ao','zB',2463.5,1676.3),('Ai','zB',2489,1674.6),('Ao','zA',2463.5,1681.7),('Ai','zA',2489,1680),('Bo','zC',2499,1644.5),('Bi','zC',2534,1642.4),('Bo','zA',2499,1679.3),('Bi','zA',2534,1677.3),('Bi','zB',2534,1671.7),
 ('Co','zC',2542,1641.7),('Ci','zC',2568,1640),('Co','zB',2542,1671.3),('Ci','zB',2568,1669.3),('Co','zA',2542,1677),('Ci','zA',2568,1675),('Co','z0',2543,1742.7),('Ci','z0',2567.5,1741),('Ao','zF',2462,1590.5),('Ai','zF',2489,1589),('Bo','zF',2498,1588.5),('Co','zF',2541,1586.5),('Ci','zF',2567,1585.3),('Ao','zG',2462,1584.7),('Ai','zG',2489,1583.5),('Co','zG',2540.5,1580.7),('Ci','zG',2567,1579.7)]
ex=[('pier1',2597,1600),('pier2',2627.5,1600),('pier3',2656.5,1600),('G',2672,1600)]
names=['Ao','Ai','Bo','Bi','Co','Ci','ys']
def P(q,X):
    X=np.atleast_2d(X); d=(X-q[:3])@v.basis(q[3],q[4],q[5]).T; return d[:,:2]/d[:,2:]*q[6]*1000+[2086,1651]
def split(q): return q[:7],dict(zip(names,q[7:]))
def res(q,full=False):
    c,S=split(q); X=[p for p,_,_ in Wp]+[[55.1,-88.85,G['zC']],[55.1,-72.1,53]]; uv=[(a,b) for _,a,b in Wp]+[(2453.3,np.nan),(2348.5,np.nan)]
    for t,z,a,b in Sp: X.append([XM-S[t],S['ys']+r,G[z]]); uv.append((a,b))
    e=np.nan_to_num(P(c,X)-np.array(uv)); return e if full else np.append(e.ravel(),[(S['ys']+88.85)*3,(c[5])*2])
q0=[-125,-230,85,35,-7,0,5.2]+[G[n] for n in names[:-1]]+[-88.85]
best=None
for x,y in ((-125,-230),(-110,-250),(-140,-210),(-120,-200)):
    q0[0:2]=[x,y]; q0[3]=np.degrees(np.arctan2(-80-y,70-x)); s=least_squares(res,q0,loss='soft_l1',x_scale='jac',max_nfev=400)
    if best is None or s.cost<best.cost: best=s
c,S=split(best.x); e=res(best.x,True); print('cost',best.cost,'cam',np.round(c,2)); print({k:round(a,2) for k,a in S.items()}); print('rms',np.sqrt((e**2).mean()),'max',np.abs(e).max())
json.dump(list(map(float,best.x)),open('south_cam.json','w'))
def ray(u,w): d=np.array([(u-2086)/c[6]/1000,(w-1651)/c[6]/1000,1])@v.basis(c[3],c[4],c[5]); return d
def onS(u,w,y): d=ray(u,w); t=(y-c[1])/d[1]; p=c[:3]+d*t; return np.round([XM-p[0],p[2]],2)
for n,u,w in ex: print(n,onS(u,w,S['ys']))
if __name__=='__main__' and len(sys.argv)>1:
    import cv2
    img=cv2.imread('ph/3c18690u.tif',0); x0,x1,z0,z1,ppm=[float(a) for a in sys.argv[2:7]]; dp=float(sys.argv[7]) if len(sys.argv)>7 else 0; w=int((x1-x0)*ppm); h=int((z1-z0)*ppm); A,Z=np.meshgrid(x0+(np.arange(w)+.5)/ppm,z1-(np.arange(h)+.5)/ppm)
    uv=P(c,np.stack([A,np.full_like(A,S['ys']+dp),Z],-1).reshape(-1,3)).reshape(h,w,2).astype(np.float32); o=cv2.cvtColor(cv2.remap(img,uv[...,0],uv[...,1],cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)
    for k in range(int(np.ceil(x0)),int(x1)+1): X=int((k-x0)*ppm); cv2.line(o,(X,0),(X,10),(0,0,255),1); cv2.putText(o,'%.1f'%(XM-k),(X+2,20),0,.35,(0,0,255),1)
    for k in range(int(np.ceil(z0)),int(z1)+1): Y=int((z1-k)*ppm); cv2.line(o,(0,Y),(w if k%5==0 else 12,Y),(0,0,255),1); cv2.putText(o,str(k),(2,Y-2),0,.4,(0,0,255),1)
    cv2.imwrite(sys.argv[1],o)
