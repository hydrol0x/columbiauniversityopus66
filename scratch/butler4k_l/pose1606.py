from up import *
from scipy.optimize import least_squares
F.lens('tour'); F.size(3840,2160); c0=np.array(F.cam('tour','1606'),float); k=1.0248
Lp=lambda x,y:(x*k,y*k); Rp=lambda x,y:(2500+(x-1268.5)*k,y*k)
# unknown world values: name -> (guess, sigma)
U={'fas':(48.25,.02),'rule':(47.53,.06),'uh':(46.47,.3),'lh':(44.13,.3),'sh':(45.75,.3),'bh':(45.33,.3),'dh':(45.30,.3),
 'w1r':(-234.225,.04),'w2l':(-232.505,.04),'w2r':(-231.355,.04),'s1l':(-220.27,.04),'s1r':(-218.93,.04),'s2l':(-217.47,.04),'s2r':(-216.13,.04),'br':(-222.19,.04),'dl':(-226.78,.1),'dr':(-224.68,.1)}
N=list(U); 
# points: pixel, x plane, y (name/number/None), z (name/None)
P=[(Rp(1290,30),39.65,None,'fas'),(Rp(2576,135),39.65,None,'fas'),(Lp(0,107),39.52,None,'rule'),(Lp(1268,130),39.52,None,'rule'),(Rp(1268,190),39.52,None,'rule'),(Rp(2576,283),39.52,None,'rule'),
 (Lp(170,320),39.5,'w1r','uh'),(Lp(503,325),39.5,'w2l','uh'),(Lp(749,330),39.5,'w2r','uh'),(Lp(673,1112),39.5,'w2r',None),(Lp(700,798),39.5,'w2r','lh'),(Lp(107,786),39.5,'w1r','lh'),
 (Rp(1793,522),39.5,'s1l','sh'),(Rp(2055,538),39.5,'s1r','sh'),(Rp(1822,1063),39.5,'s1l',None),(Rp(2297,554),39.5,'s2l','sh'),(Rp(2543,570),39.5,'s2r','sh'),(Rp(2340,1072),39.5,'s2l',None),(Rp(1418,607),39.5,'br','bh'),
 ((1723,593),39.5,'dl','dh'),((2154,609),39.5,'dr','dh'),((1698,1448),39.5,'dl',None),((2147,1455),39.5,'dr',None)]
def res(q,full=False):
    c=q[:6]; cam=[c[0],c[1],c[2],c[3],c[4],55.5,c[5]]; val=dict(zip(N,q[6:])); r=[]; fr=v.basis(cam[3],cam[4],cam[6]); f=v.focal(55.5)
    for (u,w),x,y,z in P:
        d=np.array([(u-1920)/f,(w-1080)/f,1.])@fr; t=(x-cam[0])/d[0]; p=np.array(cam[:3])+t*d; s=t/f     # metres per pixel
        if y: r.append((p[1]-val[y])/s/3)
        if z: r.append((p[2]-val[z])/s/3)
    return np.array(r+[(val[n]-U[n][0])/U[n][1] for n in N])
q0=np.concatenate([[c0[0],c0[1],c0[2],c0[3],c0[4],c0[6]],[U[n][0] for n in N]]); s=least_squares(res,q0,x_scale=[1,1,1,1,1,1]+[.1]*len(N),loss='soft_l1')
c=s.x[:6]; cam=[*c[:5],55.5,c[5]]; print('pose',np.round(cam,3),'was',c0,'cost',round(s.cost,2)); print({n:round(a,3) for n,a in zip(N,s.x[6:])}); print(np.round(res(s.x)*3,1)[:40])
np.save('cam1606.npy',np.array(cam))
