import os; os.environ["OPENBLAS_NUM_THREADS"]=os.environ["OMP_NUM_THREADS"]="1"
import numpy as np, sys, json, math
from scipy.optimize import least_squares
W_,H_,FOV,K1,K2=640,360,55.5,-.08,.01; F=H_/2/math.tan(math.radians(FOV)/2)
def proj(c,P):
    a,b,r=np.radians(c[3:6]); f=np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)]); u0=np.array([np.sin(a)*np.sin(r),-np.cos(a)*np.sin(r),np.cos(r)]); s=np.cross(f,u0); s/=np.linalg.norm(s); M=np.stack([s,-np.cross(s,f),f]); q=(P-c[:3])@M.T; z=np.maximum(q[:,2],.1); xy=q[:,:2]/z[:,None]; r2=(xy**2).sum(1)[:,None]; return xy*(1+K1*r2+K2*r2*r2)*F+[W_/2,H_/2]
D=-50.42; LZ=43.9; LX=97.86; J=98.80
S={
 1524:((95.3,-206.8,-62,8,41.68),[(130+x/3,y/3,*p) for x,y,p in [(228,290,(LX,-210.27,LZ)),(588,455,(LX,-213.945,LZ)),(748,535,(LX,-217.695,LZ)),(840,575,(LX,-221.37,LZ)),(870,418,(98.28,-224.6,47.25)),(812,315,(98.46,-224.75,49.45)),(620,355,(98.7,-215.82,45.5)),(762,440,(98.7,-219.5,45.5)),(243,770,(J,-210.93,41.63)),(430,752,(J,-213.1,41.63))]]),
 1526:((95.6,-208.6,-50,17,41.66),[(x/3,y/3,*p) for x,y,p in [(305,285,(LX,-210.27,LZ)),(910,590,(LX,-213.945,LZ)),(1157,695,(LX,-217.695,LZ)),(300,985,(J,-210.93,41.63)),(690,1000,(J,-213.1,41.63)),(985,495,(98.7,-215.82,45.5))]]),
 1528:((95.2,-214.6,-75,5,41.6),[(x/3,y/3,*p) for x,y,p in [(293,222,(LX,-217.695,LZ)),(503,362,(LX,-221.37,LZ)),(585,190,(98.28,-224.6,47.25)),(250,620,(J,-218.4,41.63)),(355,625,(J,-220.6,41.63)),(540,45,(98.46,-224.75,49.45)),(722,410,(98.28,-237.4,47.25))]]),
 1522:((94.6,-203.6,-72,6,41.72),[(x/3,y/3,*p) for x,y,p in [(128,197,(LX,-210.27,LZ)),(382,355,(LX,-213.945,LZ)),(501,432,(LX,-217.695,LZ)),(573,470,(LX,-221.37,LZ)),(600,335,(98.28,-224.6,47.25)),(565,235,(98.46,-224.75,49.45)),(105,605,(J,-210.93,41.63)),(690,445,(98.28,-237.4,47.25))]])}
out=json.load(open('p2.json'))
for s,(g,obs) in S.items():
    o=np.array(obs); uv,P=o[:,:2],o[:,2:]; c0=np.array([g[0],g[1],g[4],g[2],g[3],0.])
    fn=lambda c:np.concatenate([(proj(c,P)-uv).ravel(),[(c[2]-g[4])/.08,c[5]/2]]); best=None
    for dy in (-20,-8,0,8,20):
        q=c0.copy(); q[3]+=dy; r=least_squares(fn,q,loss='soft_l1',f_scale=2,x_scale=[1,1,.3,5,5,3])
        if best is None or r.cost<best.cost: best=r
    c=best.x; e=proj(c,P)-uv; print(s,np.round(c,2),'rms',round(float(np.sqrt((e**2).mean())),2)); print('   ',np.round(e,1).tolist()); out[str(s)]=[round(float(v),3) for v in (c[0],c[1],c[2],c[3],c[4],FOV,c[5])]
json.dump(out,open('p2.json','w'),indent=0)
