# camera of the January 2026 street photograph (Library of Congress 23616) from the surveyed outline and the storeys measured on the campus side
import numpy as np, json
from scipy.optimize import least_squares
A4=(105.44,-261.28);A5=(117.18,-261.32);A6=(117.23,-244.45)
S=lambda t:(A5[0]-t,-261.32+t*.0034); E=lambda t:(117.18+t*.003,-261.32+t)
def proj(p,c):
    x,y,z,yaw,pit,roll,f,cx0,cy0=c; d=np.array(p,float)-[x,y,z]; cy,sy,cp,sp=np.cos(yaw),np.sin(yaw),np.cos(pit),np.sin(pit)
    F=np.array([cy*cp,sy*cp,sp]);R=np.array([sy,-cy,0]);U=np.cross(R,F); X,Y,Z=d@R,d@U,d@F; cr,sr=np.cos(roll),np.sin(roll); u=X/Z*f;v=-Y/Z*f; return np.array([512+cx0+u*cr-v*sr,317.5+cy0+u*sr+v*cr]),Z
Z1,H=51.93,2.878
pts=[((*A5,47.25),(177,102.5)),((*A6,47.25),(319.5,132.8))]
vert=[(A6,52,320.3),(A6,56,320.8),(A5,54,178),(A5,42,176),(A4,54,54),(A4,50,52.8)]
cols=dict(E1=[(228.5,50.3,0),(229,14.8,1)],E2=[(252.5,62.5,0),(253,29,1)],E3=[(273.5,71.3,0),(274,39.7,1)],E4=[(291.7,78.5,0),(292.5,49.5,1),(293,19.2,2)],S1=[(143,36.3,0)],S2=[(114.5,39,0)],S3=[(86.5,42.2,0)])
names=list(cols)
def res(q,full=0):
    c=q[:9]; r=[q[7]*.02,q[8]*.02]
    for p,uv in pts: r+=list(proj(p,c)[0]-uv)
    for p,z,u in vert: r.append(proj((*p,z),c)[0][0]-u)
    for n,t in zip(names,q[9:16]):
        for u,v,k in cols[n]: b=(E if n[0]=='E' else S)(t); r+=list((proj((*b,Z1+k*H),c)[0]-(u,v))*2)
    return np.array(r)
best=None
for x0,y0 in ((140,-285),(150,-280),(135,-295),(145,-270)):
    for f0 in (700,1000):
        yaw=np.arctan2(-255-y0,110-x0); s=least_squares(res,[x0,y0,39.8,yaw-.5,.05,0,f0,0,0,4,7,10,13,3,6,9],loss='soft_l1',f_scale=2,x_scale=[5,5,1,.1,.1,0.05,200,50,50]+[1]*7,max_nfev=4000)
        if best is None or s.cost<best.cost: best=s
q=best.x; print('cost',best.cost,'cam',q[:9].round(3),'cols',dict(zip(names,q[9:].round(2)))); print(res(q).round(1).tolist()); np.save('cam26.npy',q[:9])
