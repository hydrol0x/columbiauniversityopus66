import numpy as np,json,cv2,sys
from scipy.optimize import least_squares
sys.path.insert(0,'/home/user/columbiauniversityopus66/tools'); import video_match as v
W,H=1920,1080; f=H/2/np.tan(np.radians(55.5/2)); B=json.load(open('ba.json'))
G={'ventE':(9.0,240.35,68.6),'ventP':(-12.5,236.4,71.85),'g1':(45.05,232.3,64.9),'g2':(58.45,232.3,64.9),'g3':(72.5,230.2,65.05),'pavch':(-2.7,236.4,67.1),'gm':(.45,235.8,61.55),'d1':(-18.6,229.6,62.0),'d2':(-12.45,229.6,62.0),'d3':(-6.5,229.6,62.0)}
O=[('ventE',620,542,469),('ventP',620,100,397),('g1',620,1385,445),('g2',620,1762,433),('gm',620,285,592),('pavch',620,248,474),('ventP',622,171,144),('ventE',622,612,197),('pavch',622,328,219),('gm',622,376,330),('g1',622,1510,141),
 ('g1',618,730,119),('g2',618,1040,193),('g3',618,1320,229),('ventP',630,1484,172),('pavch',630,1637,187),('d3',630,1466,310),('d2',630,1379,345),('d1',630,1316,374),('gm',630,1700,280),('d3',624,543,28),('d2',624,455,52),('d1',624,387,72)]
cams={k:(v.basis(c[3],c[4],c[6]),np.array(c[:3])) for k,c in B.items()}; o=np.array([20,230,55.])
def inv(p,X):     # survey -> reconstruction
    R=cv2.Rodrigues(p[:3])[0]; return (X-o-p[3:6])@R/ p[6]+o
def res(p):
    r=[]
    for n,s,u,w in O: R,C=cams[str(s)]; y=R@(inv(p,np.array(G[n]))-C); r+=[y[0]/y[2]*f+W/2-u,y[1]/y[2]*f+H/2-w]
    return np.array(r)
q=least_squares(res,[0,0,0,0,0,0,1.],loss='soft_l1',f_scale=4,x_scale=[.01,.01,.01,1,1,1,.01]); p=q.x; e=res(p).reshape(-1,2)
print('rot',np.degrees(p[:3]).round(2),'t',p[3:6].round(2),'s %.4f'%p[6]); [print(a[0],a[1],k.round(1)) for a,k in zip(O,e)]
R=cv2.Rodrigues(p[:3])[0]; fwd=lambda X:p[6]*(X-o)@R.T+o+p[3:6]
def tocam(r,c):
    fw=r[2]; yaw=np.degrees(np.arctan2(fw[1],fw[0])); pit=np.degrees(np.arcsin(fw[2])); b0=v.basis(yaw,pit,0); up=-r[1]; roll=np.degrees(np.arctan2(up@b0[0],up@-b0[1])); q=min((np.abs(v.basis(yaw,pit,k)-r).max(),k) for k in (roll,-roll)); return [*c,yaw,pit,55.5,q[1]]
out={}
for k,(r,c) in cams.items(): out[k]=[round(float(z),4) for z in tocam(r@R.T,fwd(c[None])[0])]; print(k,np.round(out[k],2))
json.dump(out,open('cams.json','w')); P=np.load('bapts.npy'); Y=np.hstack([fwd(P[:,:3]),P[:,3:]]); np.save('ptsal.npy',Y)
for nm,(x0,x1,z0,z1) in dict(russell=(35,66,42,50),tower=(23,29,46,60),main=(8,19,42,54),pav=(-21,-4,42,54),mainW=(-44,-24,42,54),thompson=(-84,-56,40,52),hm=(-115,-90,40,50)).items():
    k=(Y[:,0]>x0)&(Y[:,0]<x1)&(Y[:,2]>z0)&(Y[:,2]<z1)&(Y[:,1]>222)&(Y[:,1]<244); print(nm,k.sum(),'y percentiles',np.percentile(Y[k,1],[5,20,50,80,95]).round(2) if k.sum()>3 else '')
